"""Verify the uncut 48 s forecourt walk in the built IR and in the UE camera report."""
from pathlib import Path
import json
import re
import sys
import cv2
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from a1_check_motion import SCENE
from autosim2.citygen.districts.beijing_assets.a1_r40_forecourt import forecourt_rows
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_ORIGIN,RJ_BRG
from autosim2.citygen.ue_scripts import a1_motion


def _obstacles(path,actor,basis,trail):
    # The released static meshes have triangular OBJ faces. Test the horizontal
    # footprint of geometry from shin to head height at 25 mm resolution.
    header,sep,faces=path.read_text("utf8").partition("\nusemtl ")
    assert sep and all(abs(v)<.001 for v in (actor.get("pitch_deg",0.),actor.get("roll_deg",0.)))
    lines=header.split("\nvt ",1)[0].splitlines()
    vertices=np.fromstring(" ".join(l[2:] for l in lines if l.startswith("v ")),sep=" ").reshape(-1,3)*.01
    vertices*=np.array(actor["size_m"])
    pos=actor["position_en_m"]
    b=np.radians(90-actor["bearing_deg"])
    ax,ay=np.cos(b),np.sin(b)
    vertices[:,:2] = (vertices[:,:2]@[[ax,ay],[-ay,ax]]+pos[:2]-RJ_ORIGIN)@basis
    vertices[:,2]+=pos[2]
    box=np.array([trail.min(0)-2,trail.max(0)+2])
    near=np.all((vertices[:,:2]>box[0]-1)&(vertices[:,:2]<box[1]+1),axis=1)
    if not np.any(near):
        return 1.e6,0,0
    tri=np.array(re.findall(r"^f (\d+)/\S+ (\d+)/\S+ (\d+)/\S+",faces,re.M),dtype=np.int32)-1
    assert len(tri)==faces.count("\nf ")
    v=vertices[tri]
    lo=v.min(1)
    hi=v.max(1)
    within=((hi[:,:2]>box[0])&(lo[:,:2]<box[1])).all(1)&(hi[:,2]>.212)&(lo[:,2]<2.08)
    if not within.any():
        return 1.e6,0,0
    scale=40.
    size=np.ceil(scale*(box[1]-box[0])).astype(int)+1
    mask=np.ones((size[1],size[0]),np.uint8)
    flat=np.rint((v[within,:,:2]-box[0])*scale).astype(np.int32)
    for pts in flat:
        cv2.fillConvexPoly(mask,pts,0)
    gap=cv2.distanceTransform(mask,cv2.DIST_L2,5)
    px=np.rint((trail-box[0])*scale).astype(int)
    distances=gap[px[:,1],px[:,0]]/scale
    k=int(distances.argmin())
    return round(float(distances[k]),4),k,int(within.sum())


def verify(path, actual=None):
    scene=json.loads(Path(path).read_bytes())
    rows=np.asarray(forecourt_rows())
    angle=np.radians(RJ_BRG)
    basis=np.array([[np.sin(angle),np.cos(angle)],[np.cos(angle),-np.sin(angle)]])
    trail=(rows[:,1:3]-RJ_ORIGIN)@basis
    assert rows.shape==(1152,6) and np.array_equal(rows[:,0],np.arange(len(rows)))
    step=np.linalg.norm(np.diff(trail,axis=0),axis=1)
    pan=float(np.max(abs(np.diff(rows[:,4:],axis=0))))*24
    assert max(step)*24<1.83 and 60<sum(step)<78 and pan<26.5
    people={}
    for w in scene["r08_walkers"]:
        pos=np.asarray([a1_motion.sample(w,f/24.)["torso"][:2] for f in range(len(rows))])
        people[w["id"]]=float(np.min(np.linalg.norm(pos-rows[:,1:3],axis=1)))
    for w in scene["r30_waiters"]:
        people[w["id"]]=float(np.linalg.norm(rows[:,1:3]-w["pivot_en_m"][:2],axis=1).min())
    nearest=min(people,key=people.get)
    assert people[nearest]>1.0,(people[nearest],nearest)
    actors={a["id"]:a for key in ("props","landmarks","buildings","vegetation","roads") for a in scene.get(key,())}
    meshes={a["id"]:a for a in scene["custom_meshes"]}
    checks={}
    for key in actors:
        if not (key.startswith(("R13_Bay_","R30_Covers_")) or key in (
                "R19_Service","R28_Notice","R19_Frontage","R24_Racks","R26_StreetKit",
                "R22_PocketGardens","R22_SideCourt","R32_TreeBases","yizhuang_line_viaduct",
                "rongjing_station","beijing_street_life","beijing_street_furniture",
                "beijing_guardrails","R21_Avenue","R23_Overpass","R24_GirderDrain")):
            continue
        actor=actors[key]
        spec=meshes[actor["mesh_id"]]
        checks[key]=_obstacles(Path(path).parent/spec["obj_path"],actor,basis,trail)
    closest,uid=min((t,k) for k,t in checks.items())
    assert len(checks)>=26 and closest[0]>.57,sorted((v,k) for k,v in checks.items())[:6]
    err=None
    if actual:
        captured=np.asarray(json.loads(Path(actual).read_bytes()))
        assert len(captured)==len(rows)
        err=float(abs(rows-captured[:,:6]).max())
        assert err<.002
    return dict(frames=len(rows),path_m=float(sum(step)),pan_deg_s=pan,
                peak_speed_m_s=24*float(max(step)),nearest_person=nearest,
                person_m=people[nearest],nearest_static=uid,clearance_m=closest[0],
                static_frame=closest[1],meshes=len(checks),faces=sum(t[2] for t in checks.values()),
                camera_error=err)


if __name__=="__main__":
    print(json.dumps(verify(SCENE,sys.argv[1] if len(sys.argv)>1 else None),indent=2))
