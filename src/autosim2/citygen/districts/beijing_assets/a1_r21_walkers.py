"""Signal-linked pedestrian pairs with persistent, original clothing."""
from autosim2.citygen.ue_scripts import a1_motion


def register_walkers(scene):
    if scene.get("r21_pairs"):
        return
    walkers=scene["r08_walkers"]
    existing={w["id"]:w for w in walkers}
    props={p["id"]:p for p in scene["props"]}
    for w in walkers:
        w["r21_gesture"]=True
        for key,(e,n,z,pitch,yaw) in a1_motion.sample(w,0.).items():
            actor=props[w["id"]+"_"+key]
            actor.update(position_en_m=[e,n,z],bearing_deg=yaw,pitch_deg=pitch)
    joins={}
    for line,(s,source,scale,colour) in enumerate((
        (155.86,"R14_Walk_00",1.026,[1.27,.54,.27]),
        (182.14,"R14_Walk_01",1.044,[.58,.78,1.26]))):
        coat=source+"_coat"
        material=f"r21_cross_{line}"
        mats=scene["materials"]
        mats[material]=dict(mats[coat],texture_tint_linear=colour)
        for i,side in enumerate((-1,1)):
            who=f"R21_Walk_{line}_{i}"
            joins[who]=f"R21_Walk_{line}_{1-i}"
            w=dict(existing[source],id=who,station=s,side=side,scale=scale,
                   green_at=21.65+.22*i+.13*line,approach_at=3.15+3.2*i+1.3*line,
                   pace=((1.793,1.811),(1.816,1.840))[line][i],r21_cross=True)
            del w["r21_gesture"]
            walkers.append(w)
            for key,(e,n,z,pitch,yaw) in a1_motion.sample(w,0.).items():
                a=props[source+"_"+key]
                overrides={k:(material if v==coat else v) for k,v in a.get("material_overrides",{}).items()}
                scene["props"].append(dict(a,id=who+"_"+key,position_en_m=[e,n,z],
                    size_m=[scale]*3,bearing_deg=yaw,pitch_deg=pitch,roll_deg=0.,
                    material_overrides=overrides,tags=["R08_Walk","R21_Crossing"]))
    scene["r21_pairs"]=joins
