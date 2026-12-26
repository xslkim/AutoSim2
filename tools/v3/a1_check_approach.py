"""Numerical clearance check in the Hongda road frame, with optional UE camera comparison."""
import json
from pathlib import Path
import math
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"src"))
from autosim2.citygen.districts.beijing_assets.a1_r28_approach import approach_rows, START, END, FOLLOW
from autosim2.citygen.districts.beijing_assets.a1_r28_hongda import _offset, _CENTER, _CYCLE, ORIGIN, HD_BRG
from autosim2.citygen.ue_scripts import a1_intervals as it
from a1_check_motion import SCENE


def verify(path, actual=None):
    s=json.loads(Path(path).read_bytes())
    rows=np.array(approach_rows(s)[START:END])
    assert len(rows)==504 and np.array_equal(rows[:,0],np.arange(START,END))
    props={p["id"]:p for p in s["props"]}
    meshes={m["id"]:m for m in s["custom_meshes"]}
    az=math.radians(HD_BRG)
    base=np.array([[math.sin(az),math.cos(az)],[math.cos(az),-math.sin(az)]])
    sample=np.arange(0,1153)/24.
    rails=[]
    for (a,b,count),frac,shift in ((_CENTER,0.,0.),(_CYCLE,.747,.079)):
        t=np.linspace(a,b,count+1)
        rails.append((t,np.array([_offset(x,frac)+shift for x in t])))
    gap=[100.,100.]
    when=[-1,-1]
    owner=["",""]
    clear=1.e6
    for c in s["r06_traffic"]:
        prop=props[c["id"]]
        pos=np.array([it.position(c,t,prop["position_en_m"])[:3] for t in sample])
        if c["id"]!=FOLLOW:
            clear=min(clear,float(np.linalg.norm(rows[:,1:3]-pos[START:END,:2],axis=1).min()))
        if c.get("axis")!="HD":
            continue
        local=(pos[:,:2]-ORIGIN)@base
        # The two road profiles have straight short fence panels. At every shot
        # height the car rectangle encloses the complete body incl. mirrors.
        obj=Path(path).parent/meshes[prop["mesh_id"]]["obj_path"]
        head=obj.read_text("utf8").split("usemtl ",1)[0]
        xyz=np.array([list(map(float,l.split()[1:])) for l in head.splitlines() if l.startswith("v ")])*.01
        if c["id"]==FOLLOW:
            assert rows[:,3].min()-xyz[:,2].max()-prop["position_en_m"][2]>.19
        half_l,half_w=np.max(np.abs(xyz[xyz[:,2]<=1.015,:2]),axis=0)
        u,v=np.meshgrid(np.linspace(-half_l,half_l,81),np.array([-half_w,half_w]))
        mask=(local[:,0]>21.)&(local[:,0]<112.)
        turn=np.radians(pos[mask,2,None])
        x=local[mask,0,None]+np.cos(turn)*u.ravel()+np.sin(turn)*v.ravel()
        y=local[mask,1,None]+np.sin(turn)*u.ravel()-np.cos(turn)*v.ravel()
        for k,(t,r) in enumerate(rails):
            dist=(1.-2.*k)*(y-np.interp(x,t,r))-.191
            valid=(x>=t[0]-.19)&(x<=t[-1]+.19)
            dist[~valid]=1.e6
            if dist.min()<gap[k]:
                gap[k]=float(dist.min())
                idx=np.unravel_index(dist.argmin(),dist.shape)[0]
                when[k]=int(np.where(mask)[0][idx])
                owner[k]=c["id"]
    speed=np.linalg.norm(np.diff(rows[:,1:4],axis=0),axis=1)*24.
    slew=np.abs(np.diff(rows[:,4:],axis=0)).max()*24.
    assert min(gap)>.07 and clear>3.9 and speed.max()<11.3 and slew<23.
    err=None
    if actual:
        recorded=np.asarray(json.loads(Path(actual).read_bytes()))
        assert np.array_equal(recorded[:,0],rows[:,0])
        err=float(np.max(np.abs(rows-recorded[:,:6])))
        assert err<.002
    return dict(frames=len(rows),max_speed=float(speed.max()),max_pan=float(slew),nearest_other_origin=clear,
                minimum_margin_m=gap,closest_frame=when,vehicle=owner,ue_pose_max_error=err)


if __name__=="__main__":
    print(json.dumps(verify(SCENE,sys.argv[1] if len(sys.argv)>1 else None),indent=2))
