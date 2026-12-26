"""Crossing camera. Confirm lead car halt, clearance and go on green."""
import json
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from autosim2.citygen.districts.beijing_assets.a1_r32_stop import START,END,FOLLOW,stop_rows
from autosim2.citygen.ue_scripts import a1_intervals as it,a1_motion
from a1_check_motion import SCENE


def verify(path,actual=None):
    s=json.loads(Path(path).read_bytes())
    props={a["id"]:a for a in s["props"]}
    b=props[FOLLOW]
    obj=next(m["obj_path"] for m in s["custom_meshes"] if m["id"]==b["mesh_id"])
    top=max(float(l.split()[3]) for l in (Path(path).parent/obj).read_text("utf8").splitlines()
            if l.startswith("v "))/100.+b["position_en_m"][2]
    rows=np.array(stop_rows(s)[START:END])
    assert len(rows)==504
    v=np.linalg.norm(np.diff(rows[:,1:3],axis=0),axis=1)*24
    stopped=np.flatnonzero(v<.0001)
    assert len(stopped)>150
    t=(START+stopped[-1]+1)/24.
    assert it.signals(t)[0]=="green"
    nearest=1.e6
    for w in s["r08_walkers"]:
        if not w.get("r21_cross"):
            continue
        pos=np.array([a1_motion.sample(w,f/24.)["torso"][:2] for f in range(START,END)])
        nearest=min(nearest,float(np.min(np.linalg.norm(rows[:,1:3]-pos,axis=1))))
    adjacent=1.e6
    for c in s["r06_traffic"]:
        if c["id"]==FOLLOW:
            continue
        xy=props[c["id"]]["position_en_m"]
        pos=np.array([it.position(c,f/24.,xy)[:2] for f in range(START,END)])
        adjacent=min(adjacent,float(np.linalg.norm(rows[:,1:3]-pos,axis=1).min()))
    pan=float(abs(np.diff(rows[:,4:],axis=0)).max()*24)
    assert pan<11 and nearest>3 and adjacent>2.3 and rows[:,3].min()-top>.16
    err=None
    if actual:
        captured=np.array(json.loads(Path(actual).read_bytes()))
        err=float(np.max(abs(rows-captured[:,:6])))
        assert err<.002
    return dict(frames=len(rows),roof_clearance_m=float(rows[:,3].min()-top),
                closest_pedestrian=nearest,closest_car=adjacent,stopped_s=len(stopped)/24.,
                depart_s=t,signal=it.signals(t)[0],pan_deg_s=pan,pose_error=err)


if __name__=="__main__":
    print(json.dumps(verify(SCENE,sys.argv[1] if len(sys.argv)>1 else None),indent=2))
