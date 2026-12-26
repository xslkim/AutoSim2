"""Verify the camera stays over a single car across the R27 channel change."""
import json
from pathlib import Path
import sys

import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from autosim2.citygen.districts.beijing_assets.a1_r31_retail import START, END, FOLLOW, retail_rows
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_BRG,RJ_ORIGIN
from autosim2.citygen.ue_scripts import a1_intervals, a1_r27_traffic
from a1_check_motion import SCENE


def verify(path, actual=None):
    s=json.loads(Path(path).read_bytes())
    p={a["id"]:a for a in s["props"]}
    c={a["id"]:a for a in s["r06_traffic"]}
    obj=next(m["obj_path"] for m in s["custom_meshes"] if m["id"]==p[FOLLOW]["mesh_id"])
    top=max(float(l.split()[3]) for l in (Path(path).parent/obj).read_text("utf8").splitlines()
            if l.startswith("v "))/100.+p[FOLLOW]["position_en_m"][2]
    generated=np.array(retail_rows(s)[START:END])
    assert len(generated)==504
    steps=np.diff(generated[:,1:4],axis=0)*24.
    jerk=float(np.max(np.linalg.norm(np.diff(steps,axis=0),axis=1)))
    pan=float(np.max(abs(np.diff(generated[:,4:],axis=0)))*24.)
    nearest=1.e6
    for uid,v in c.items():
        if uid==FOLLOW:
            continue
        loc=np.array([a1_intervals.position(v,i/24.,p[uid]["position_en_m"])[:2] for i in range(START,END)])
        nearest=min(nearest,float(np.min(np.linalg.norm(generated[:,1:3]-loc,axis=1))))
    for rig in s["r27_extensions"]:
        v=c[rig["source"]]
        if v["id"]==FOLLOW:
            continue
        pos=np.array([a1_r27_traffic.transform(v,rig["parts"][0],p,a1_r27_traffic.state(v,rig,i))[:3]
                      for i in range(START,END)])
        valid=pos[:,2]>-100
        distance=np.linalg.norm(generated[:,1:3]-pos[:,:2]*[.01,-.01],axis=1)
        nearest=min(nearest,float(distance[valid].min(initial=1.e6)))
    a=np.deg2rad(RJ_BRG)
    coords=(generated[:,1:3]-RJ_ORIGIN)@np.array([[np.sin(a),np.cos(a)],[np.cos(a),-np.sin(a)]])
    samples=[int(np.argmin(abs(coords[:,0]-t))) for t in (40.35,-24.8)]
    assert jerk<.001 and pan<12. and nearest>2.15 and generated[:,3].min()-top>.25
    err=None
    if actual:
        recorded=np.array(json.loads(Path(actual).read_bytes()))
        err=float(np.max(abs(generated-recorded[:,:6])))
        assert err<.002
    return dict(frames=len(generated),roof_m=top,nearest_vehicle_m=nearest,max_pan_deg_s=pan,
                velocity_jump_mps=jerk,reference_frames=samples,at_reference=coords[samples].tolist(),
                actual_pose_max_error=err)


if __name__=="__main__":
    print(json.dumps(verify(SCENE,sys.argv[1] if len(sys.argv)>1 else None),indent=2))
