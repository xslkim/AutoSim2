"""Station registration trial. Keep RJ/HD and the streetscape fixed.

The measured point is the front of the station, 61 m from its local
origin. The variable is a translation along the existing track; the
station, glazing, step nosing, light pools and camera offsets travel
together. Traffic, pier, parking racks and both bridges stay surveyed
in the original world frame. Views from the street remain fixed.
"""
from math import atan2, degrees, hypot
from autosim2.citygen.ue_scripts import a1_motion
from .roads_streetscape import (RJ_ORIGIN,RJ_BRG,ST_BRG,ST_CENTER,
    _line_point,_along_s,_signed_right_offset)

OFFSET_M=-12.70
ATTACHED=("A1","fit64","fit72","right2m","Reverse","Hall","StepsNear","StepOut")
# Stay outside the six cabinets, two event boards and stair inclines.
ROUTES={
    "R08_Walk_03":(147.07,46.79,147.12,32.93),
    "R14_Walk_00":(143.60,31.87,144.55,46.8),
    "R14_Walk_01":(141.80,31.94,142.84,46.8),
    "R14_Walk_02":(138.,46.01,137.30,26.35),
    "R14_Walk_03":(151.90,46.60,149.44,35.51),
}


def shift(item,offset):
    e,n,z=item["position_en_m"]
    item["position_en_m"]=[*_line_point((e,n),ST_BRG,offset),z]


def promenade(scene):
    props={p["id"]:p for p in scene["props"]}
    for w in scene["r08_walkers"]:
        if w["id"] not in ROUTES:
            continue
        x,y,u,v=ROUTES[w["id"]]
        distance=hypot(u-x,v-y)
        # Allow a more leisurely step to suit the shorter walk to the doors.
        speed=distance/(scene["r12_loop_s"]*.5-1.96)
        w.update(length_m=distance,start_en=list(_line_point(RJ_ORIGIN,RJ_BRG,x,y)),
            bearing=(RJ_BRG+degrees(atan2(v-y,u-x)))%360.,speed_mps=speed,
            period_s=min(1.275,1.135/speed))
        for key,(e,n,z,pitch,yaw) in a1_motion.sample(w,0.).items():
            a=props[w["id"]+"_"+key]
            a.update(position_en_m=[e,n,z],bearing_deg=yaw,pitch_deg=pitch)


def finish_station_move(scene,offset=OFFSET_M):
    if scene.get("r20_station"):
        return
    moved=[]
    for actor in scene["landmarks"]+scene["props"]:
        key=actor["id"]
        # A lens is seated in its own opaque, shadow-casting housing.
        # Avoid detached circular shadows when the off-camera mast is culled.
        if key=="R18_Signal_Lenses":
            actor["cast_shadow"]=False
        if key in ("rongjing_station","r06_glazing_station") or key.startswith("R10_Park_"):
            shift(actor,offset)
            moved.append(key)
    lights=[]
    for i,lamp in enumerate(scene["r09_local_lights"]):
        pos=lamp["position_en_m"]
        if (abs(_signed_right_offset(pos,ST_CENTER,ST_BRG))<10. and
                abs(_along_s(pos,ST_CENTER,ST_BRG))<61.):
            shift(lamp,offset)
            lights.append(i)
    for cam in scene["cameras"]:
        if cam["id"] in ATTACHED:
            shift(cam,offset)
    assert len(lights)==5 and len(moved)==27,(lights,moved)
    promenade(scene)
    scene["r20_station"]=dict(offset_u_m=offset,lights=lights,moved=moved,
        walkers=list(ROUTES),local_views=list(ATTACHED),
        evidence=["P01","P02a","P02b","P06","S02"],measured=False)
    scene.setdefault("r20_meshes",[]).extend(["beijing_roads","beijing_street_life"])
