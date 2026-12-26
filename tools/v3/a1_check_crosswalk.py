"""Validate the crossed pedestrian tracks and their exchanges every 1/24 s."""
from math import dist, radians
import numpy as np
from a1_check_motion import require, motion, joint
from autosim2.citygen.ue_scripts import a1_intervals
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_ORIGIN,RJ_BRG


def gap(a,b):
    return abs((a-b+180.)%360.-180.)


def check(scene):
    dt=np.arange(1153)/24.
    people={w["id"]:w for w in scene["r08_walkers"]}
    pairs=scene["r21_pairs"]
    props={p["id"]:p for p in scene["props"]}
    tracks={}
    speed=0.
    max_gap=0.
    seam=0.
    angle=0.
    error=0.
    path_margin=999.
    first_steps={}
    a=radians(RJ_BRG)
    frame=np.array([[np.sin(a),np.cos(a)],[np.cos(a),-np.sin(a)]])
    alternates = scene.get("r38_crossers",{}).get("pairs",{})
    if alternates:
        from a1_check_exchange import verify
        verify(scene)
    for name,twin in pairs.items():
        w=people[name]
        require(pairs[twin]==name and name!=twin,"Unpaired pedestrian")
        poses=[motion.sample(w,t) for t in dt]
        other=motion.sample(people[twin],0.)
        for key in other:
            one,two=(props[x+"_"+key] for x in (name,twin))
            fields = (("size_m",) if alternates.get(name)==twin else ("material_overrides","size_m","mesh_id"))
            for field in fields:
                require(one[field]==two[field],"Mismatched actor appearance")
            require(dist(one["position_en_m"],poses[0][key][:3])<1.e-6,"Wrong start")
            seam=max(seam,dist(poses[-1][key][:3],other[key][:3]))
            angle=max(angle,gap(poses[-1][key][4],other[key][4]),gap(poses[-1][key][3],other[key][3]))
            steps=np.diff(np.array([p[key] for p in poses]),axis=0)
            speed=max(speed,float(np.linalg.norm(steps[:,:3],axis=1).max()))
            max_gap=max(max_gap,float(abs(steps[:,4]).max()))
        for pose in poses:
            for sign,side in ((1,"_l"),(-1,"_r")):
                for parent,child,z,left in (
                    ("torso","thigh",0.,sign*.097),("thigh","shin",.435,0.),
                    ("shin","shoe",.43,0.),("torso","upper",-.453,.207*sign),
                    ("upper","lower",.305,0.)):
                    v=joint(pose[parent if parent=="torso" else parent+side],z,left,w["scale"])
                    error=max(error,dist(v,pose[child+side][:3]))
        route=(np.array([p["torso"][:2] for p in poses])-RJ_ORIGIN)@frame
        tracks[name]=route
        start=np.flatnonzero(abs(route[:,1])<14.8)[0]
        first_steps[name]=round(float(dt[start]),3)
        require("PED_green" in a1_intervals.indicators(dt[start],True),"pedestrian stepped out on red")
        crossing=abs(route[:,1])<13.9
        require(np.all(np.diff(route[crossing,1])*w["side"]<0.),"reverse crossing")
        require(abs(route[crossing,0]-w["station"]).max()<1.05,"outside zebra")
        for side in (-1,1):
            pole=np.array([153.52 if w["station"]<169. else 184.48,side*14.96])
            path_margin=min(path_margin,float(np.linalg.norm(route-pole,axis=1).min()))
    near=999.
    for car in scene["r06_traffic"]:
        mid=car["id"]
        actor=props[mid]
        bike=car.get("kind")=="rider"
        bus=mid==scene["r14_bus"]["id"]
        length,width=(3.68,1.18) if bus else (1.05,.41) if bike else (2.42,1.11)
        path=np.array([a1_intervals.position(car,t,actor["position_en_m"])[:3] for t in dt])
        center=(path[:,:2]-RJ_ORIGIN)@frame
        yaw=np.radians(path[:,2]+actor["bearing_deg"]-RJ_BRG)
        forward=np.column_stack((np.cos(yaw),np.sin(yaw)))
        right=np.column_stack((-np.sin(yaw),np.cos(yaw)))
        for who,route in tracks.items():
            d=route-center
            distance=np.hypot(np.maximum(0.,abs((d*forward).sum(1))-length),
                              np.maximum(0.,abs((d*right).sum(1))-width))
            clearance=float(distance.min())-.42
            require(clearance>.30,f"{who} vs {mid} at {distance.argmin()} clearance {clearance}")
            near=min(near,clearance)
    require(error<.0001 and seam<.0001 and angle<.001,"crossing pose seam or disconnected limbs")
    require(speed<.30 and max_gap<60. and path_margin>.7,"unstable pedestrian step or pole collision")
    return dict(count=len(pairs),max_step_m=speed,max_angle_step=max_gap,limb_error_m=error,
                pair_seam_m=seam,pair_angle_deg=angle,minimum_car_clearance_m=near,
                crossing_start_s=first_steps,signal_clearance_m=path_margin)
