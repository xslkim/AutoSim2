"""Cross-check the new northbound cars, post and multiple views against UE."""
import sys
import json
from pathlib import Path
from math import radians,sin,cos
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_ORIGIN,RJ_BRG
from autosim2.citygen.ue_scripts import a1_intervals as it, a1_motion as motion
from a1_check_motion import SCENE, pose_error


def verify(scene,report=None):
    actors = {a["id"]:a for a in scene["props"]}
    fleet = scene["r39_north"]
    assert len(fleet)==3
    cams = {c["id"]:c for c in scene["cameras"]}
    bearing = radians(RJ_BRG)
    basis = np.array([[sin(bearing),cos(bearing)],[cos(bearing),-sin(bearing)]])
    origin = np.array(RJ_ORIGIN)
    post = np.array(scene["r39_post"]["position_sr"])
    def en(s,r):
        return origin+np.array([s,r])@basis

    def horizontal(cam,point):
        d = point-np.array(cams[cam]["position_en_m"][:2])
        b = radians(cams[cam]["bearing_deg"])
        depth = d@[sin(b),cos(b)]
        assert depth>1.
        return .5+.5*(d@[cos(b),-sin(b)])/depth/np.tan(radians(cams[cam]["hfov_deg"]*.5))

    columns = {}
    for key in ("PierFront","IslandBox"):
        us = [horizontal(key,en(*q)) for q in ((153.3,27.1),post,(147.31,28.75),(143.72,28.77))]
        assert 0<us[1]<us[2]<us[3]<1
        if key=="PierFront":
            assert us[0]<us[1]
        columns[key] = [round(float(v),4) for v in us]
    assert horizontal("BayAcross",en(147.31,28.75))<horizontal("BayAcross",en(143.72,28.77))<horizontal("BayAcross",en(147.51,52.4))

    # Conservative box sizes at the base of the post. Top of the warning is
    # above the traffic clearance being checked here.
    mins = {}
    position = en(*post)
    def gap(samples,angle,hx,hy):
        sn,cs = np.sin(np.radians(angle)),np.cos(np.radians(angle))
        e,n = (samples-position).T
        return float(np.min(np.hypot(np.maximum(abs(e*sn+n*cs)-hx,0.),
                                     np.maximum(abs(e*cs-n*sn)-hy,0.))))-.131
    for c in scene["r06_traffic"]:
        a = actors[c["id"]]
        samples = np.array([it.position(c,f/24.,a["position_en_m"]) for f in range(1153)])
        bus = c["id"]==scene["r14_bus"]["id"]
        size = (3.68,1.18) if bus else (1.05,.41) if c.get("kind")=="rider" else (2.42,1.11)
        mins[c["id"]] = gap(samples[:,:2],samples[:,2]+a["bearing_deg"],*size)
    for w in scene["r08_walkers"]:
        path = np.array([motion.sample(w,f/24.)["torso"][:2] for f in range(1153)])
        mins[w["id"]] = float(np.min(np.linalg.norm(path-position,axis=1)))-.42-.131
    expected = {}
    for rig in fleet:
        poses = np.asarray(rig["poses"])
        assert poses.shape==(1153,11) and np.allclose(poses[-1],poses[0],rtol=0,atol=1.e-5)
        assert rig["cut"]-1 in rig["keys"] and rig["cut"] in rig["keys"]
        mins[rig["id"]] = gap(poses[:,:2],poses[:,2],2.42,1.11)
        a = np.radians(poses[:,2])
        for j,part in enumerate(rig["parts"]):
            x,y = part["xy"]
            pe = poses[:,0]+x*np.sin(a)+y*np.cos(a)
            pn = poses[:,1]+x*np.cos(a)-y*np.sin(a)
            pitch = poses[:,2*j+1] if j else np.zeros_like(pe)
            turn = poses[:,2*j+2] if j else np.zeros_like(pe)
            row = np.column_stack((pe*100,-pn*100,np.full_like(pe,part["z"]*100),pitch,
                                   poses[:,2]-90+turn,np.zeros_like(pe)))
            actor = actors[part["id"]]
            assert np.allclose([pe[0],pn[0]],actor["position_en_m"][:2],rtol=0,atol=.001)
            expected[part["id"]] = row
    nearest = min(mins,key=mins.get)
    assert mins[nearest]>.22,(nearest,mins[nearest])
    result = dict(views=columns,post_margin_m=mins[nearest],nearest=nearest,transforms=len(expected))
    if report:
        data = json.loads(Path(report).read_bytes())
        actual = data["north_samples"]
        start,stop = data["sequence_start_frame"],data["sequence_end_frame_exclusive"]
        assert len(actual)>=(stop-start)//12
        pos = rot = 0.
        for k,snapshot in actual.items():
            ids = {part["id"] for rig in fleet if int(k)%12==0 or
                   int(k) in (start,stop-1,rig["cut"]-1,rig["cut"]) for part in rig["parts"]}
            assert ids and snapshot.keys()==ids
            for uid,row in snapshot.items():
                # UE can fold wheel pitch into +/-90 degrees and add 180
                # to both yaw and roll. Compare the resulting axes instead.
                x,y,z,pitch,yaw,_ = expected[uid][int(k)%1152]
                cm,deg = pose_error(row,(x/100.,-y/100.,z/100.,pitch,yaw+90.))
                pos = max(pos,cm)
                rot = max(rot,deg)
        assert pos<.08 and rot<.03,(pos,rot)
        result.update(samples=len(actual),max_position_cm=pos,max_rotation_deg=rot)
    return result


if __name__=="__main__":
    print(json.dumps(verify(json.loads(SCENE.read_bytes()),sys.argv[1] if len(sys.argv)>1 else None),indent=2))
