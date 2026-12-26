"""A1 regression check for the neck pivots and the walking camera."""
from math import dist
from pathlib import Path
import json
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"src"))
from autosim2.citygen.ue_scripts import a1_motion as motion, a1_intervals
from autosim2.citygen.ue_scripts.a1_r21_gesture import _joint
from autosim2.citygen.ue_scripts.a1_r23_gaze import PIVOT
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_BRG,RJ_ORIGIN
from autosim2.citygen.districts.beijing_assets.a1_r23_walk import crossing_rows


def require(ok,message):
    if not ok:
        raise AssertionError(message)


def verify(scene):
    props={a["id"]:a for a in scene["props"]}
    people={w["id"]:w for w in scene["r08_walkers"]}
    frames=np.array(crossing_rows()[528:1032])
    dt=frames[:,0]/24.
    a=np.radians(RJ_BRG)
    basis=np.array([[np.sin(a),np.cos(a)],[np.cos(a),-np.sin(a)]])
    route=(frames[:,1:3]-RJ_ORIGIN)@basis
    require(len(frames)==504 and np.all(np.diff(route[:,1])>0.),"walking camera dropped frames")
    require(route[:,0].min()>179.4 and route[:,0].max()<183.8,"outside zebra")
    require("PED_green" in a1_intervals.indicators(dt[np.flatnonzero(abs(route[:,1])<14.8)[0]],True),
            "first crossing step not on green")
    max_seam=max_neck=max_change=max_pitch=max_yaw=0.
    clearance=1000.
    for w in people.values():
        partner=people[scene["r21_pairs"].get(w["id"],w["id"])]
        dest=motion.sample(partner,0.)["head"]
        last=None
        for tick in range(1153):
            pose=motion.sample(w,tick/24.)
            body,head=pose["torso"],pose["head"]
            require(set(pose)==set(motion.parts(w)) and len(pose)==12+bool(w.get("r29_lids"))+2*bool(w.get("r36_gaze")),"incomplete rig")
            require(w["id"]+"_head" in props,"actor missing")
            max_neck=max(max_neck, dist(_joint(body,-PIVOT,0.,w["scale"]),head[:3]))
            max_pitch=max(max_pitch,abs(head[3]-body[3]))
            max_yaw=max(max_yaw,abs(head[4]-body[4]))
            if last is not None:
                max_change=max(max_change,abs(head[4]-last))
            if 528<=tick<1032:
                clearance=min(clearance,dist(body[:2],frames[tick-528,1:3]))
            last=head[4]
        max_seam=max(max_seam,dist(dest[:4],head[:4]),abs((dest[4]-head[4]+180)%360-180))
    require(max_seam<.001 and max_neck<.0001 and max_change<22.,"head pose discontinuity")
    require(max_pitch<16. and max_yaw<39.,"excessive neck motion")
    require(clearance>.85,"camera intersects a walker")
    nearest=1000.
    for car in scene["r06_traffic"]:
        mid=car["id"]
        actor=props[mid]
        bike=car.get("kind")=="rider"
        bus=mid==scene["r14_bus"]["id"]
        length,width=(3.68,1.18) if bus else (1.05,.41) if bike else (2.42,1.11)
        path=np.array([a1_intervals.position(car,t,actor["position_en_m"])[:3] for t in dt])
        center=(path[:,:2]-RJ_ORIGIN)@basis
        yaw=np.radians(path[:,2]+actor["bearing_deg"]-RJ_BRG)
        forward=np.column_stack((np.cos(yaw),np.sin(yaw)))
        right=np.column_stack((-np.sin(yaw),np.cos(yaw)))
        d=route-center
        distances=np.hypot(np.maximum(0.,abs((d*forward).sum(1))-length),
                           np.maximum(0.,abs((d*right).sum(1))-width))
        nearest=min(nearest,float(distances.min()))
    require(nearest>.95,"walking camera too close to a vehicle")
    return dict(people=len(people),neck_error_m=max_neck,max_yaw_step_deg=max_change,
                max_relative_pitch_deg=max_pitch,max_relative_yaw_deg=max_yaw,
                camera_to_vehicle_m=nearest,camera_to_walker_m=clearance)


if __name__=="__main__":
    data=ROOT/"outputs/a1/day/city_ir/beijing/yizhuang_ronghua_01/scene.json"
    result=verify(json.loads(data.read_bytes()))
    print(json.dumps(result,indent=2))
