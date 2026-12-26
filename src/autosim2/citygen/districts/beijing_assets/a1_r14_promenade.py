"""Winter pedestrian flows through the front apron, stores and bike access.
Use the calibrated 48 second gait with a smooth turnaround and no resets.
"""
from math import hypot, atan2, degrees

from autosim2.citygen.ue_scripts import a1_motion
from .a1_r06_life import _road
from .roads_streetscape import RJ_BRG

# Start and end in road coordinates, coat pattern, body scale, phase, offset, tint.
ROUTES=(
    (143.6,33.8,144.55,59.9,1,.950,.42,1.75,(.35,.76,.85)),
    (141.8,34.0,142.84,59.9,0,1.023,.28,1.96,(.93,.83,.45)),
    (138.0,58.4,137.3,31.8,2,.993,.21,5.31,(.53,.11,.095)),
    (152.15,59.2,149.73,37.2,0,.981,.64,4.93,(.45,.65,.51)),
    (118.0,35.1,129.5,57.3,2,1.015,.34,3.91,(.18,.23,.23)),
    (133.2,59.1,122.1,36.5,1,.969,.79,2.2,(.68,.78,1.6)),
    (41.5,24.5,68.4,26.3,2,1.036,.52,5.45,(.33,.34,.55)),
    (81.4,33.69,56.2,33.82,0,.985,.11,4.42,(.62,.77,.39)),
    (82.4,37.6,56.7,36.9,1,.930,.83,4.28,(.74,.21,.44)),
    (32.4,37.38,54.1,37.07,2,.993,.27,1.65,(.75,.44,.136)),
)
COATS=("r12_parka","r12_wool","r12_fleece")


def extras(period):
    for i,(sx,sy,ex,ey,style,scale,phase,offset,tint) in enumerate(ROUTES):
        length=hypot(ex-sx,ey-sy)
        speed=length/(period*.5-1.96)
        yield dict(id=f"R14_Walk_{i:02d}",loop_s=period,style=style,scale=scale,
                   speed_mps=speed,period_s=min(1.125-i%4*.028,1.195*scale/speed),
                   offset_s=offset,phase=phase,length_m=length,z=.166,
                   bearing=(RJ_BRG+degrees(atan2(ey-sy,ex-sx)))%360,
                   start_en=list(_road(sx,sy))),tint


def add_promenade(scene):
    mats=scene["materials"]
    for w,tint in extras(scene["r12_loop_s"]):
        scene["r08_walkers"].append(w)
        key=w["id"]
        coat=COATS[w["style"]]
        name=key+"_coat"
        mats[name]=dict(mats[coat],texture_tint_linear=list(tint))
        for part,(e,n,z,pitch,heading) in a1_motion.sample(w,0.).items():
            mid=f"R08_Figure_{w['style']}_{part}"
            slots=next(m["materials"]for m in scene["custom_meshes"] if m["id"]==mid)
            scene["props"].append(dict(id=key+"_"+part,category="props",kind="mesh",
                                       mesh_id=mid,position_en_m=[e,n,z],size_m=[w["scale"]]*3,
                                       bearing_deg=heading,pitch_deg=pitch,roll_deg=0.,
                                       material="concrete_light",material_overrides={coat:name} if coat in slots else {},
                                       cast_shadow=True,source="generated",tags=["R08_Walk","R14_Walk"]))
    scene["r14_promenade"]=len(ROUTES)
