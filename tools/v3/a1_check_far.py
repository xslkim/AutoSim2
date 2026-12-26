"""Check actual take data and the full 48 s southwest continuation, including switches."""
import json
import math
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'src'))
from autosim2.citygen.ue_scripts import a1_intervals as schedule, a1_r27_traffic as far
from autosim2.citygen.ue_scripts.a1_motion import wheel_pitch
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_BRG, RJ_ORIGIN
from a1_check_motion import pose_error, SCENE, capture_samples


def check(s, report=None):
    last = 1152
    props = {p["id"]:p for p in s["props"]}
    cars = {c["id"]:c for c in s["r06_traffic"] if c.get("axis") == "RJ"}
    a = math.radians(RJ_BRG)
    basis = np.array([[math.sin(a),math.cos(a)],[math.cos(a),-math.sin(a)]])
    ticks = np.arange(last+1)
    lanes = []
    for name,c in cars.items():
        states = np.array([schedule.position(c,f/24.,props[name]["position_en_m"])[:2] for f in ticks])
        stations,lateral = ((states-RJ_ORIGIN)@basis).T
        body = 3.7 if name.endswith("_22") else 2.5
        lanes.append((stations,lateral,body))
    first = len(lanes)
    frames = {}
    if report:
        raw = json.loads(Path(report).read_bytes())
        frames = raw["far_samples"]
        assert set(frames)==set(map(str,capture_samples(raw))), "Missing or unexpected far-traffic samples"
    max_fit = max_turn = max_switch = max_cm = max_deg = 0.
    assert len(s["r27_extensions"])==16
    for rig in s["r27_extensions"]:
        c = cars[rig["source"]]
        keys = far.keyframes(c,rig,last)
        states = [far.state(c,rig,k) for k in range(last+1)]
        secs = np.array([v[0] for v in states])
        visible = np.array([v[1] for v in states])
        assert abs(secs[0]-secs[last]) < 1.e-8 and visible[0] and visible[last]
        for (f,st,hold), (g,nd,_) in zip(keys,keys[1:]):
            assert g == f+1 if hold else abs(nd[0]-st[0]-(g-f)/24.)<1.e-8
            assert np.all(visible[f:g]==st[1])
        k = round(c["plan"]["cut"]*24.)
        if c["sign"]>0:
            assert visible[k-1] and not visible[k]
            diff = schedule.seconds(c,k/24.) - secs[k-1]
        else:
            assert not visible[k-1] and visible[k]
            diff = secs[k] - schedule.seconds(c,(k-1)/24.)
        max_switch = max(max_switch,abs(diff-1./24.)*c["plan"]["speed"])
        for part in rig["parts"]:
            p = props[part["id"]]
            orig = props[part["base"]]
            assert (p["mesh_id"], p["bearing_deg"], p.get("material_overrides")) == (
                    orig["mesh_id"],orig["bearing_deg"],orig.get("material_overrides"))
            pos = np.array([far.transform(c,part,props,v) for v in states])
            xyz = pos[:,:3]*[.01,-.01,.01]
            max_fit=max(max_fit, math.dist(xyz[0],p["position_en_m"]),math.dist(xyz[0],xyz[-1]))
            if part["radius"]:
                turn = wheel_pitch(c["velocity_en_mps"],part["radius"],diff-1./24.)
                max_turn=max(max_turn, abs(turn),abs((pos[0,3]-p["pitch_deg"]+180.)%360.-180.))
            else:
                station,lateral = ((xyz[:,:2]-RJ_ORIGIN)@basis).T
                assert np.all((station >= rig["clip_s"]) == visible)
                assert np.max(station) < 38. and np.max(abs(lateral-lateral[0])) < 1.e-6
                station[~visible]=np.nan
                lanes.append((station,lateral,2.50))
            for ix, transforms in frames.items():
                f = int(ix)
                cm,deg=pose_error(transforms[p["id"]], [*xyz[f],pos[f,3],p["bearing_deg"]])
                max_cm,max_deg=max(max_cm,cm),max(max_deg,deg)
    gap = math.inf
    for j,(x,y,r) in enumerate(lanes[first:],start=first):
        for x2,y2,r2 in lanes[:j]:
            mask=np.isfinite(x+x2)&(np.abs(y-y2)<2.5)
            if mask.any():
                gap=min(gap,float(np.abs(x[mask]-x2[mask]).min()-r-r2))
    assert gap>10. and max(max_fit,max_turn,max_switch)<1.e-6 and max_cm<.08 and max_deg<.1
    return dict(vehicles=len(lanes)-first,frames=len(ticks),closest_lane_gap_m=gap,
                cyclic_or_rig_error_m=max_fit,handoff_error_m=max_switch,wheel_angle_error_deg=max_turn,
                ue_samples=len(frames),ue_cm=max_cm,ue_deg=max_deg)


if __name__ == "__main__":
    print(json.dumps(check(json.loads(SCENE.read_bytes()),sys.argv[1] if len(sys.argv)>1 else None),indent=2))
