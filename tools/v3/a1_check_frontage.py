"""Independent R20 station alignment checks on the final generated scene."""
from pathlib import Path
import argparse
import json
import math
from a1_check_motion import SCENE, require, motion
from autosim2.citygen.districts.beijing_assets.roads_streetscape import (
    ST_CENTER, ST_BRG, RJ_BRG, RJ_ORIGIN, _line_point, _along_s, _signed_right_offset)


def audit(scene):
    spec=scene["r20_station"]
    shift=spec["offset_u_m"]
    station=_line_point(ST_CENTER,ST_BRG,shift)
    actors={a["id"]:a for a in scene["landmarks"]+scene["props"]}
    origin=_line_point((0.,0.),ST_BRG,shift)
    for key in ("rongjing_station","r06_glazing_station"):
        require(math.dist(actors[key]["position_en_m"][:2],origin)<1.e-5,
                "Misaligned "+key)
    require(abs(scene["r17_metro"]["station_offset_u"]-shift)<1.e-5,"train registration")
    require(len(spec["lights"])==5,"station light count")
    for i in spec["lights"]:
        eye=scene["r09_local_lights"][i]["position_en_m"]
        require(abs(_signed_right_offset(eye,station,ST_BRG))<6. and
                -61.<_along_s(eye,station,ST_BRG)<-48., "lamp outside lobby")
    distances={}
    for cam in scene["cameras"]:
        name=cam["id"]
        if name in ("TwinCrown","Refuge","StreetFront","Signal","StationLink","Crossing"):
            target=_line_point(station,ST_BRG,-61.)
            dx,dy=[a-b for a,b in zip(target,cam["position_en_m"])]
            yaw=math.degrees(math.atan2(dx,dy))
            diff=(yaw-cam["bearing_deg"]+180.)%360.-180.
            distances[name]=dict(distance_m=round(math.hypot(dx,dy),3),
                horizontal_margin_deg=round(cam["hfov_deg"]*.5-abs(diff),2))
    require(distances["StreetFront"]["horizontal_margin_deg"]>3.,"lost A1 from the street")
    # Include arms and footwear. Test only the five pedestrian rigs on the direct
    # approaches to the entrance, in the station's translated local coordinates.
    closest=1.e4
    for w in scene["r08_walkers"]:
        if w["id"] not in spec["walkers"]:
            continue
        for tick in range(1153):
            for xyz in motion.sample(w,tick/24.).values():
                local=_along_s(xyz,station,ST_BRG)
                closest=min(closest,-64.-local)
    require(closest>.31,"pedestrian enters stair geometry")
    return dict(offset_m=shift,step_clearance_m=round(closest,3),views=distances,
                frame_count=1153,frontage_walkers=len(spec["walkers"]))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("scene",type=Path,nargs="?",default=SCENE)
    args=parser.parse_args()
    print(json.dumps(audit(json.loads(args.scene.read_bytes())), indent=2))
