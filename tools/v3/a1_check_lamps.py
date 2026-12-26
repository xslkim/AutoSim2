"""Cross-check brake events against movement and the state of actual UE actors."""
import argparse
import json
from pathlib import Path
import sys
import math
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from autosim2.citygen.districts.beijing_assets.a1_r41_queue import CAR,LEAD,START,END,queue_rows
from autosim2.citygen.ue_scripts import a1_intervals as timing, a1_r41_lamps as lamps
from a1_check_motion import SCENE


def braking(plan,tick):
    # Time remaining until this car moves off, including across a wrap.
    remaining=(plan["depart"]-tick/24.)%48.
    wait=(plan["depart"]-plan["stop"])%48.
    return 0.<remaining<=wait+plan["ramp"]+1.e-9


def verify(s,report=None,route=None):
    plans={c["id"]:c["plan"] for c in s["r06_traffic"]+s["r39_north"] if "depart" in c.get("plan",{})}
    links={b["parent"]:b for b in s["r41_brakes"]}
    actors={a["id"]:a for a in s["props"]}
    assert len(links)==21 and set(links)==set(plans)
    for k,b in links.items():
        assert actors[b["id"]]["cast_shadow"] is False
        times=[lamps.enabled(b,f) for f in range(1153)]
        assert times[0]==times[-1] and sum(x!=y for x,y in zip(times,times[1:]))==2
        assert times==[braking(plans[k],f) for f in range(1153)],k
    full=np.array(queue_rows(s))
    rows=full[START:END]
    assert rows.shape==(504,6)
    speed=24*np.linalg.norm(np.diff(rows[:,1:3],axis=0),axis=1)
    assert speed.max()<7.21 and sum(speed<.0001)>160
    cams=rows[:,1:3]
    cars={c["id"]:c for c in s["r06_traffic"]}
    near=(math.inf,None)
    for k,c in cars.items():
        if k==CAR:
            continue
        pp=actors[k]["position_en_m"]
        xy=np.array([timing.position(c,f/24.,pp)[:2] for f in range(START,END)])
        near=min(near,(float(np.linalg.norm(xy-cams,axis=1).min()),k))
        if k==LEAD:
            gap=np.linalg.norm(xy-cams,axis=1)
    assert near[0]>2.45 and gap.min()>5.6
    assert START<links[LEAD]["ticks"][0]<links[LEAD]["ticks"][1]<END
    data=dict(cars=len(links),max_mps=float(speed.max()),min_distance_to_center_m=near[0],nearest=near[1],
              lead_center_m=float(gap.min()),lead_events=links[LEAD]["ticks"])
    if route:
        diff=float(np.abs(rows-np.array(json.loads(Path(route).read_bytes()))[:,:6]).max())
        assert diff<.002
        data["camera_error"]=diff
    if report:
        rep=json.loads(Path(report).read_bytes())
        a,z=rep["sequence_start_frame"],rep["sequence_end_frame_exclusive"]
        values=rep["lamp_samples"]
        must={t for b in links.values() for f in b["ticks"] for t in (f-1,f) if a<=t<z}
        assert must.issubset(map(int,values)) and len(values)>=(z-a)//12
        pos=angle=0.
        for f,observed in values.items():
            assert set(observed)==set(links)
            for k,(visible,dp,dr) in observed.items():
                assert visible==braking(plans[k],int(f)),(f,k)
                pos=max(pos,dp)
                angle=max(angle,dr)
        assert pos<.02 and angle<.01
        data.update(samples=len(values),transition_samples=len(must),cm=pos,degrees=angle)
    return data


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report",type=Path,nargs="?")
    parser.add_argument("--queue-route",type=Path)
    args=parser.parse_args()
    print(json.dumps(verify(json.loads(SCENE.read_bytes()),args.report,args.queue_route),indent=2))
