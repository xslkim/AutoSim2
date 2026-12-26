"""Check trajectories, stop lines, signal states, and hidden resets in the default shot."""
import math
import numpy as np
from a1_check_motion import require
from autosim2.citygen.ue_scripts import a1_intervals as clock, a1_playback as play
from autosim2.citygen.districts.beijing_assets.roads_streetscape import RJ_ORIGIN,RJ_BRG


def check_intersection(scene):
    t=np.arange(1153)/24.
    theta=math.radians(RJ_BRG)
    basis=np.array([[math.sin(theta),math.cos(theta)],[math.cos(theta),-math.sin(theta)]])
    props={a["id"]:a for a in scene["props"]}
    cars=scene["r06_traffic"]
    routes=[]
    half=[]
    crossing={"RJ":0,"HD":0}
    occluded=0
    margin=180.
    accel=0.
    wheels=scene["r08_wheels"]+scene["r17_wheels"]
    active=scene.get("r18_signals")
    if active:
        for s in range(48):
            require(clock.indicators(s,bool(scene.get("r21_pairs")))<=active.keys(),"Missing signal lamps")
        require({k for k,v in active.items() if props[v]["position_en_m"][2]>-10}==clock.indicators(0,bool(scene.get("r21_pairs"))),
                "Signal state mismatch at rest")
    for car in cars:
        mid=car["id"]
        plan=car["plan"]
        axis=car["axis"]
        bus=mid==scene["r14_bus"]["id"]
        rider=car.get("kind")=="rider"
        require(sum(w["car"]==mid for w in wheels)==(2 if rider else 4),"Missing wheels on "+mid)
        length,width=(3.68,1.18) if bus else (1.05,.41) if rider else (2.42,1.11)
        half.append((length,width))
        cuts=clock.keyframes(car,1152)
        cut=round(plan["cut"]*24)
        require([f for f,_,hold in cuts if hold]==[cut-1] and any(f==cut for f,_,_ in cuts),"Unkeyed wrap")
        q=np.array([clock.progress(plan,time) for time in t])
        require(abs(q[-1]-q[0])<1.e-5 and np.all(np.nonzero(np.diff(q)<-.001)[0]==[cut-1]),"Open track")
        slope=np.diff(q)*24.
        accel=max(accel,float(np.abs(np.diff(slope)[:cut-2]).max()*24.),
                  float(np.abs(np.diff(slope)[cut:]).max()*24.))
        stop=np.where((q[:-1]+length<0.)&(q[1:]+length>=0.))[0]
        require(len(stop)==1,mid+" stop-line count")
        require(clock.signals(t[stop[0]+1])[0 if axis=="RJ" else 1]=="green",mid+" crossed on red/amber")
        crossing[axis]+=1
        xy=np.array([clock.position(car,time,props[mid]["position_en_m"])[:3] for time in t])
        points=(xy[:,:2]-RJ_ORIGIN)@basis
        # Exact planar support of the oriented vehicle along the street axes.
        phi=np.radians(xy[:,2]+props[mid]["bearing_deg"]-RJ_BRG)
        fwd=np.stack((np.cos(phi),np.sin(phi)),axis=1)
        right=np.stack((-np.sin(phi),np.cos(phi)),axis=1)
        routes.append((points,fwd,right))
        if axis=="HD":
            qpos=q-19.6
            r=car["lane"]+np.array([clock.bend(car["lane"],u) for u in qpos])
            c=np.array([clock.bend(0,u) for u in qpos])
            require(np.all(r-width>c) and np.all(r+width<c+7.47*(1+.238*c/6.1)),mid+" outside its carriageway")
        for f in (cut-1,cut):
            k=play.dolly_key(f,1152)
            eye=np.array([111.+16.8*k,-13.])
            behind=axis=="HD" and f==cut-1
            if behind:
                occluded+=1
            for dx in (-length,length):
                for dy in (-width,width):
                    vector=points[f]+fwd[f]*dx+right[f]*dy-eye
                    ray=RJ_BRG+math.degrees(math.atan2(vector[1],vector[0]))
                    m=abs((ray-122.-13.1*k+180)%360.-180.)-38.5
                    if behind:
                        # The opaque station volume extends longitudinally
                        # behind the lobby. The ray must cross its footprint.
                        at=eye[0]+(80.-eye[1])*vector[0]/vector[1]
                        require(vector[1]>94. and 138.5<at<157.,mid+" exposed on the station side")
                    else:
                        margin=min(margin,m)
    nearest=999.
    for i,(p,f,r) in enumerate(routes):
        for j,(other,a,b) in enumerate(routes[:i]):
            delta=p-other
            near=(np.abs(delta)<9.).all(axis=1)
            if not np.any(near):
                continue
            def dot(x,y): return np.abs(np.sum(x[near]*y[near],axis=1))
            def gap(axis):
                return (dot(delta,axis)-dot(f,axis)*half[i][0]-dot(r,axis)*half[i][1]
                        -dot(a,axis)*half[j][0]-dot(b,axis)*half[j][1])
            clearance=np.maximum.reduce([gap(axis) for axis in (a,b,f,r)])
            require(clearance.min()>0.05,cars[i]["id"]+" vs "+cars[j]["id"]+" collision")
            nearest=min(nearest,float(clearance.min()))
    require(margin>0 and accel<3.5,"Visible reset or harsh braking")
    return dict(green_crossings=crossing,vehicles=len(cars),min_separating_axis_clearance_m=nearest,
                max_acceleration_mps2=accel,wrap_outside_horizontal_fov_deg=margin,
                station_occluded_exits=occluded)
