"""Test the walking portrait route against every rack triangle and moving actor."""
from pathlib import Path
import sys,json
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from a1_check_motion import SCENE
from autosim2.citygen.districts.beijing_assets.a1_r29_portrait_route import portrait_rows
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_BRG,RJ_ORIGIN
from autosim2.citygen.ue_scripts import a1_motion


def verify(path,actual=None):
    scene=json.loads(Path(path).read_bytes())
    rows=np.array(portrait_rows(scene))
    assert len(rows)==504 and np.array_equal(rows[:,0],np.arange(504))
    points=rows[:,1:4]
    theta=np.radians(RJ_BRG)
    basis=np.array([[np.sin(theta),np.cos(theta)],[np.cos(theta),-np.sin(theta)]])
    trail=(points[:,:2]-RJ_ORIGIN)@basis
    assert (np.diff(trail[:,0])>0.).all()
    props={a["mesh_id"]:a for a in scene["props"] if a.get("mesh_id")}
    gaps={}
    for spec in scene["custom_meshes"]:
        mid=spec["id"]
        if not (mid.startswith("R13_Bay_") or mid=="R24_Racks"):
            continue
        raw=(path.parent/spec["obj_path"]).read_text("utf8").splitlines()
        verts=np.array([list(map(float,l.split()[1:])) for l in raw if l.startswith("v ")])
        v=verts*.01+props[mid]["position_en_m"]
        v[:,:2]=(v[:,:2]-RJ_ORIGIN)@basis
        tri=np.array([[int(x.split("/")[0])-1 for x in l.split()[1:]] for l in raw if l.startswith("f ")])
        a=v[tri].min(1)
        b=v[tri].max(1)
        # Conservative swept horizontal clearance of a vertical camera operator.
        m=(b[:,0]>trail[0,0]-.8)&(a[:,0]<trail[-1,0]+.8)&(b[:,2]>.208)
        if not m.any():
            continue
        lo=a[m,:2]
        hi=b[m,:2]
        near=1.e6
        for xy in trail:
            sel=(hi[:,0]>=xy[0]-.76)&(lo[:,0]<=xy[0]+.76)
            if sel.any():
                q=np.maximum(0.,np.maximum(lo[sel]-xy,xy-hi[sel]))
                near=min(near,float(np.linalg.norm(q,axis=1).min()))
        gaps[mid]=near
    speed=np.max(np.linalg.norm(np.diff(points,axis=0),axis=1))*24.
    min_human=1.e6
    for w in scene["r08_walkers"]:
        offsets=np.array([a1_motion.sample(w,t/24.)["torso"][:2] for t in range(504)])
        min_human=min(min_human,float(np.linalg.norm(offsets-points[:,:2],axis=1).min()))
    err=None
    if actual:
        err=np.abs(rows-np.array(json.loads(Path(actual).read_bytes()))[:,:6]).max()
        assert err<.002
    result=dict(frames=len(rows),max_speed_mps=float(speed),clearance=gaps,walker_m=min_human,
                yaw_step_max_deg=float(np.max(np.abs(np.diff(rows[:,4])))),camera_err=err)
    if min(gaps.values())<.37 or min_human<.89 or speed>1.8:
        raise ValueError(result)
    return result


if __name__=="__main__":
    print(json.dumps(verify(SCENE,sys.argv[1] if len(sys.argv)>1 else None),indent=2))
