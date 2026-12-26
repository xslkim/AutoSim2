"""Offline check for the A1 plaza route, moving actors and entrance geometry."""
import json
from pathlib import Path
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
from autosim2.citygen.ue_scripts import a1_motion
from autosim2.citygen.districts.beijing_assets.a1_r26_plaza import plaza_rows
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_BRG,RJ_ORIGIN

a=np.radians(RJ_BRG)
basis=np.array([[np.sin(a),np.cos(a)],[np.cos(a),-np.sin(a)]])


def rj(v):
    return (v[:,:2]-RJ_ORIGIN)@basis


def entrance_boxes(folder,scene,mid):
    """Conservative per-triangle bounds in route coordinates, centimetres to metres."""
    spec=next(item for item in scene["custom_meshes"] if item["id"]==mid)
    prop=next(item for cat in ("landmarks","props","roads","buildings")
              for item in scene[cat] if item.get("mesh_id")==mid)
    assert prop.get("bearing_deg",90.)==90. and not prop.get("pitch_deg")
    head,*parts=(folder/spec["obj_path"]).read_text("utf8").split("\nusemtl ")
    pts=np.array([list(map(float,row.split()[1:])) for row in head.splitlines() if row.startswith("v ")])
    pts=pts*.01*np.array(prop.get("size_m",[1.,1.,1.]))+prop["position_en_m"]
    pts[:,:2]=rj(pts)
    for g in parts:
        mat,*rows=g.splitlines()
        idx=np.array([[int(n.split("/")[0])-1 for n in row.split()[1:]]
                      for row in rows if row.startswith("f ")])
        if not len(idx):
            continue
        t=pts[idx]
        lo,hi=t.min(axis=1),t.max(axis=1)
        valid=(hi>=[147.75,30.8,.31]).all(axis=1)&(lo<=[149.4,56.3,2.74]).all(axis=1)
        if np.any(valid):
            yield mat,lo[valid],hi[valid]


def check(path):
    scene=json.loads(path.read_bytes())
    rows=np.array(plaza_rows())
    assert len(rows)==504 and np.array_equal(rows[:,0],np.arange(504))
    sr=rj(rows[:,1:3])
    assert (np.diff(sr[:,1])>0).all()
    body_dist={}
    for w in scene["r08_walkers"]:
        torso=np.array([a1_motion.sample(w,t/24.)["torso"][:2] for t in range(len(rows))])
        body_dist[w["id"]]=float(np.linalg.norm(torso-rows[:,1:3],axis=1).min())
    for prop in scene["props"]:
        if prop["id"].startswith(("R23_Visitor_","R14_Wait_")):
            body_dist[prop["id"]]=float(np.linalg.norm(rows[:,1:3]-prop["position_en_m"][:2],axis=1).min())
    assert min(body_dist.values())>1.05
    # Eye line follows five 12 cm treads. Permit a transition below knee height.
    floors=.16+.12*np.sum(sr[:,1,None]>=48.99+.36*np.arange(5),axis=1)
    assert np.count_nonzero(np.diff(floors))==5
    h=rows[:,3]-floors
    assert h.max()<1.756 and h.min()>1.48
    positions=np.c_[sr,rows[:,3]]
    obstacles=0
    scope=["rongjing_station","r06_glazing_station","beijing_street_furniture",
           "beijing_street_life","beijing_roads","R24_GirderDrain","R24_Racks"]
    scope.extend(m["id"] for m in scene["custom_meshes"] if m["id"].startswith("R26_"))
    for name in scope:
        for mat,lo,hi in entrance_boxes(path.parent,scene,name):
            obstacles+=len(lo)
            for j in range(0,len(lo),256):
                a,b=lo[None,j:j+256,:],hi[None,j:j+256,:]
                pen=(positions[:,None,:]+[.33,.33,.19]>=a).all(axis=2)
                pen&=(positions[:,None,:]-[.33,.33,1.312]<=b).all(axis=2)
                if np.any(pen):
                    k,t=np.argwhere(pen)[0]
                    raise ValueError((name,mat,int(k),positions[k],a[0,t],b[0,t]))
    speed=np.linalg.norm(np.diff(positions,axis=0),axis=1)*24
    pan=float(np.max(np.abs(np.diff(rows[:,4:],axis=0)))*24)
    assert speed.max()<1.55 and pan<11.
    return dict(frames=len(rows),max_speed_m_s=float(speed.max()),max_angle_step_deg_s=pan,
                eye_m=[float(h.min()),float(h.max())],nearest_actor_m=min(body_dist.values()),
                tested_meshes=scope,obstacle_faces=obstacles,treads=5)


if __name__=="__main__":
    path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/"outputs/a1/day/city_ir/beijing/yizhuang_ronghua_01/scene.json"
    print(json.dumps(check(path),indent=2))
