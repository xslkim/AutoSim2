"""Validate stationary-character head channels and reported UE world transforms."""
import json
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from autosim2.citygen.ue_scripts import a1_r30_attention as attention
from a1_check_motion import SCENE, capture_samples


def check(s, report=None):
    expected = s["r30_waiters"]
    riders={"ScooterStop","ScooterPhone"}
    required=set(attention._BEATS)
    if not s.get("r64_cornerlife"):
        required.discard("CornerRider")
    if not s.get("r61_sidelife"):
        required.discard("LaneBench")
    if not s.get("r59_commuters"):
        required-={"RouteShow","RouteListen"}
    if not s.get("r49_commuters"):
        required.discard("SideWait")
    if not s.get("r36_meeting"):
        required-={"MeetGuest","MeetGuide","MeetCycle"}
    if not s.get("r33_scooters"):
        required-=riders
    assert {w["role"] for w in expected}==required and len(expected)==len(required)
    observed = {}
    if report:
        raw = json.loads(Path(report).read_bytes())
        observed = raw["wait_samples"]
        assert set(observed)==set(map(str,capture_samples(raw))), "Missing or unexpected head samples"
        assert observed.keys()==raw["motion_samples"].keys()
        for r in observed.values():
            assert set(r)=={w["head_id"] for w in expected}
    props = {a["id"]:a for a in s["props"]}
    speed=pos_err=rot_err=0.
    for w in expected:
        pivot = np.array(w["pivot_en_m"])*[100,-100,100]
        assert props[w["head_id"]]["position_en_m"]==w["pivot_en_m"]
        poses=np.array([attention.angles(w,i/24.) for i in range(1153)])
        assert np.max(abs(poses[0]-poses[-1]))<1.e-8
        change=poses-poses[0]
        assert np.max(abs(change))>4 and np.max(abs(change[:504]))>3.5, w
        for axis,v in enumerate(("pitch_range_deg","yaw_range_deg")):
            lo,hi=w[v]
            assert lo<=change[:,axis].min()<=change[:,axis].max()<=hi, w
        speed=max(speed,float(np.max(np.linalg.norm(np.diff(poses,axis=0),axis=-1))*24))
        for key,frame in observed.items():
            pose=frame[w["head_id"]]
            pos_err=max(pos_err,float(np.linalg.norm(np.array(pose[:3])-pivot)))
            angles=pose[3:]-np.array([*poses[int(key)],0])
            rot_err=max(rot_err,float(np.max(abs((angles+180)%360-180))))
    assert speed<75 and pos_err<.08 and rot_err<.1,(speed,pos_err,rot_err)
    return dict(roles=len(expected),frames=1153,peak_deg_s=speed,ue_samples=len(observed),
                max_cm=pos_err,max_deg=rot_err)


if __name__=="__main__":
    print(json.dumps(check(json.loads(SCENE.read_bytes()),sys.argv[1] if len(sys.argv)>1 else None),indent=2))
