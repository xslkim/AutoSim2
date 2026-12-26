"""Check the six-car station approach and compare with UE actor samples."""
from argparse import ArgumentParser
import json
from math import atan2, degrees, dist, sin, cos, radians, hypot
from pathlib import Path
from a1_check_motion import SCENE, read, require
from autosim2.citygen.ue_scripts.a1_arrival import relative_cm, sample
from autosim2.citygen.ue_scripts.a1_playback import dolly_key
from autosim2.citygen.districts.beijing_assets.roads_streetscape import ST_BRG, ST_CENTER, _line_point


def check(scene, report=None):
    spec=scene["r17_metro"]
    offset=spec.get("station_offset_u",0.)
    last=round(spec["period_s"]*24)
    reset=round(24*(spec["period_s"]-spec["phase_s"]))
    pose=[sample(spec,f/24.) for f in range(last+1)]
    require(pose[0]==pose[-1],"Train loop not closed")
    require(max(abs(a) for _,_,a in pose)<1.1,"Unreasonable acceleration")
    require(min(v for _,v,_ in pose)>=0.,"Reversing movement")
    require(min(u for u,_,_ in pose)-56.>-290. and max(u for u,_,_ in pose)+56.<57.+offset,"Train off track")
    step=[u[0]-v[0] for v,u in zip(pose,pose[1:])]
    require([i+1 for i,delta in enumerate(step) if delta<0]==[reset],"Wrong reset key")
    require(max(step)<.50,"Train position discontinuity")
    cam=next(c for c in scene["cameras"] if c["id"]=="Crossing")
    travel,turn=scene["dolly_delta"]
    k=dolly_key(reset,last)
    eye=_line_point(cam["position_en_m"],58.3,travel*k)
    yaw=cam["bearing_deg"]+turn*k
    # Restart offscreen. At the outgoing pose both cabs must be inside the station.
    margin=180.
    for x in (-56.,56.):
        require(abs(pose[reset-1][0]+x-offset)<57.5,"Car still outside at reset")
        for y in (-1.4,1.4):
            e,n=_line_point(ST_CENTER,ST_BRG,spec["start_u"]+x,spec["right_m"]+y)
            bearing=degrees(atan2(e-eye[0],n-eye[1]))
            angle=abs((bearing-yaw+180.)%360.-180.)
            margin=min(margin,angle-cam["hfov_deg"]/2)
    require(margin>2.,"Reset visible from Crossing")
    actor=next(p for p in scene["props"] if p["id"]==spec["id"])
    require(actor["bearing_deg"]==ST_BRG and spec["right_m"]==2.12,"Wrong train alignment")
    def expected(f):
        return (*_line_point(ST_CENTER, ST_BRG, pose[f][0],2.12),8.24)
    e,n,z=actor["position_en_m"]
    errors=[]
    for f in range(last+1):
        dx,dy=relative_cm(spec,f/24.)
        errors.append(dist((e+dx*.01,n-dy*.01,z),expected(f)))
    require(max(errors)<1e-5,"Local train coordinate mismatch")
    out=dict(total_positions=last+1,reset_frame=reset,lead_clearance_deg=margin,
             maximum_speed_mps=max(v for _,v,_ in pose),maximum_acceleration_mps2=max(abs(a) for _,_,a in pose),
             maximum_step_m=max(step),stopped_frames=sum(v==0. for _,v,_ in pose))
    if report:
        start,stop=report["sequence_start_frame"],report["sequence_end_frame_exclusive"]
        frames={int(f):v for f,v in report["metro_samples"].items()}
        require(set(frames)==({start,stop-1}|{f for f in range(start,stop) if f%12==0}),"Incomplete samples")
        differences=[]
        for f,v in frames.items():
            e,n,z=expected(f)
            differences.append(dist((100*e,-100*n,100*z),v))
        require(max(differences)<.1,"UE train deviates from analytic path")
        out.update(ue_samples=len(differences),ue_max_delta_cm=max(differences))
        if "metro_glazing" in report and scene.get("r60_train_glass"):
            panes={int(f):v for f,v in report["metro_glazing"].items()}
            require(set(panes)==set(range(start,stop)), "Incomplete train glass samples")
            require(all(0.<=pos<=.05 and 0.<=rot<=.01 for pos,rot in panes.values()),
                    "Glazing offset or rotation outside tolerance")
            out.update(glazing_frames=len(panes),glass_max_cm=max(p[0] for p in panes.values()),
                       glass_max_deg=max(p[1] for p in panes.values()))
    return out


if __name__=="__main__":
    ap=ArgumentParser()
    ap.add_argument("--scene",type=Path,default=SCENE)
    ap.add_argument("report",nargs="?",type=Path)
    args=ap.parse_args()
    print(json.dumps(check(read(args.scene),read(args.report) if args.report else None),indent=2))
