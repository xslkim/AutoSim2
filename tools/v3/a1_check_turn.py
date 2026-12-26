"""Check an on-car take against the rendered animation and the curved lane."""
import json
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from autosim2.citygen.districts.beijing_assets.a1_r36_turn import END,FOLLOW,turn_rows
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_ORIGIN,RJ_BRG
from autosim2.citygen.ue_scripts import a1_intervals as clock,a1_r36_curve as curve
from a1_check_motion import SCENE


def verify(path,actual=None):
    scene=json.loads(Path(path).read_bytes())
    props={p["id"]:p for p in scene["props"]}
    car=props[FOLLOW]
    obj=next(m["obj_path"] for m in scene["custom_meshes"] if m["id"]==car["mesh_id"])
    top=max(float(l.split()[3]) for l in (Path(path).parent/obj).read_text("utf8").splitlines()
            if l.startswith("v "))/100.+car["position_en_m"][2]
    rows=np.array(turn_rows(scene))
    assert rows.shape==(END,6) and np.array_equal(rows[:,0],np.arange(END))
    assert np.isfinite(rows).all()
    angle=np.radians(RJ_BRG)
    basis=np.array([[np.sin(angle),np.cos(angle)],[np.cos(angle),-np.sin(angle)]])
    sr=(rows[:,1:3]-RJ_ORIGIN)@basis
    follow=next(c for c in scene["r06_traffic"] if c["id"]==FOLLOW)
    rail=np.array([curve.RAIL+curve.offset(q,follow)*curve.RAIL_SHIFT/curve.SHIFT for q in sr[:,0]])
    between=np.flatnonzero(abs(sr[:,0]-scene['r36_divider']['pier_sr'][0])<1.1)
    assert len(between)>5
    pier=float(min(sr[between,1])-curve.PIER)
    edge=float(min(rail-sr[:,1]))
    match=int(np.argmin(abs(sr[:,0]-89.05)))
    assert pier>1.9 and edge>1.1 and abs(rows[match,4]-68.)<1
    clearance=float(rows[:,3].min()-top)
    other=1.e6
    for c in scene['r06_traffic']:
        if c['id']==FOLLOW:
            continue
        pos=props[c['id']]['position_en_m']
        xy=np.array([clock.position(c,f/24.,pos)[:2] for f in range(END)])
        other=min(other,float(np.min(np.linalg.norm(rows[:,1:3]-xy,axis=1))))
    speed=np.linalg.norm(np.diff(sr,axis=0),axis=1)*24
    pan=float(abs(np.diff(rows[:,4:],axis=0)).max()*24)
    assert clearance>.15 and other>2.3 and pan<18 and min(speed)>6 and max(speed)<7.5
    err=None
    if actual:
        data=np.array(json.loads(Path(actual).read_bytes()))
        assert data.shape[0]==END
        err=float(np.max(abs(rows-data[:,:6])))
        assert err<.002
    return dict(frames=END,roof_clearance_m=clearance,nearest_other_car_center_m=other,
                station_sample=match,pier_axis_m=pier,gold_centerline_m=edge,
                pan_deg_s=pan,pose_error=err)


if __name__=="__main__":
    print(json.dumps(verify(SCENE,sys.argv[1] if len(sys.argv)>1 else None),indent=2))
