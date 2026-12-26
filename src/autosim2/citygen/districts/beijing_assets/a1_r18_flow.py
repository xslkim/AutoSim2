"""A repeatable signal cycle for the A1 demo. All times are authored, not surveyed."""
from math import cos, sin, radians, dist
from .roads_streetscape import RJ_BRG, HD_BRG, _line_point
from .a1_r12_traffic import NORTH_QUEUE
from autosim2.citygen.ue_scripts.a1_intervals import progress


# Each lane has an ordered departure group. Gaps are seconds at the line.
# Keep the drive car (#02) on a constant-speed part of the path for all 21 s.
FLOWS={
   -8.98: (7.13, (31,32,12,33,34,35), (2.,5.8,11.1,15.)),
   -6.13: (6.29, (10,2,28,5,29,30), (2.9,7.6,10.95,15.9)),
   -3.28: (7.20, (11,13,25,3,26,37,27), (.85,4.8,8.45,11.3,15.12)),
    3.28: (7.71, (8,4,16,15,36,1,0), (1.8,5.15,8.17,12.84,16.18)),
    6.13: (7.26, (7,14,20,19,18,17), (1.17,6.1,10.44,14.94)),
    8.98: (6.91, (24,23,9,6,22,21), (2.92,6.79,12.4,16.05)),
    12.59: (5.36, (38,), (9.18,)), 12.48:(4.97,(39,),(14.9,))
}


def _main(lane,index,v,passes):
    if lane>10. or index>=2:
        crossing=passes[index if lane>10. else index-2]
        return dict(speed=v, **{"pass":crossing}, cut=round(24.*(crossing+(20.4 if lane>0 else 24.)))/24.)
    stop=29.5+3.4*index+.16*abs(lane)
    depart=-8.23+1.71*index+(abs(lane)-3.)*.106
    return dict(hold=-3.75-7.48*index,stop=stop,depart=depart,ramp=3.75,
                cut=(7. if lane>0 else 23.)+.75*index,speed=v)


def _set(car,plan,at,sign,props,axles,axis):
    a=radians(props[car["id"]]["bearing_deg"])
    start=at+sign*progress(plan,0.)
    delta=sign*(start-car["start_s"])
    for key in [car["id"]]+[w["id"] for w in axles if w["car"]==car["id"]]:
        xyz=props[key]["position_en_m"]
        props[key]["position_en_m"]=[xyz[0]+delta*sin(a),xyz[1]+delta*cos(a),xyz[2]]
    car.update(velocity_en_mps=[plan["speed"]*sin(a),plan["speed"]*cos(a)],
               wrap_s=plan["cut"],plan=plan,start_s=start,axis=axis,line=at,sign=sign)


def finish_flow(scene):
    if scene.get("r18_flow"):
        return
    actors={a["id"]:a for a in scene["props"]}
    fleet=scene["r06_traffic"]
    axles=scene["r08_wheels"]
    for lane,(v,order,passes) in FLOWS.items():
        for index,i in enumerate(order):
            car=fleet[i]
            assert car["lane"]==lane,(i,lane,car["lane"])
            sign=1 if lane>0 else -1
            _set(car,_main(lane,index,v,passes),169.-15.6*sign,sign,actors,
                 axles+scene["r17_wheels"],"RJ")
    for i,(u,lane,_) in enumerate(NORTH_QUEUE):
        name=f"R12_Queue_{i:02d}"
        for code in ("FL","FR","BL","BR"):
            wheel=name+"_"+code
            rad=actors[wheel]["position_en_m"][2]-actors[name]["position_en_m"][2]
            axles.append(dict(id=wheel,car=name,radius_m=rad))
        entry=dict(id=name,lane=lane,start_s=u)
        # Enter from the north and brake behind the stop bar. At t=23
        # the cross-street gets green. Discharge one row at a time.
        plan=dict(hold=u+19.6,stop=54.+2.32*(i%3),depart=23.62+1.44*(i%3)+.4*(i//3),
                  speed=10.7-.4*(i//3),cut=43.+1.45*(i%3)+.55*(i//3),ramp=4.4)
        plan["cut"]=round(plan["cut"]*24.)/24.
        _set(entry,plan,-19.6,1,actors,axles,"HD")
        fleet.append(entry)
    assert len({c["id"] for c in fleet})==46
    scene.update(r18_flow=True)
