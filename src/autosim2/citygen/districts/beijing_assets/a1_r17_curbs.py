"""Replace the old solid-wheel corner racks and tune dry road reflections."""
from pathlib import Path
from random import Random
from PIL import Image
from .roads_streetscape import ST_BRG, RJ_BRG, RJ_ORIGIN, HD_BRG, INT_HONGDA_S, _line_point, _st_point


def finish_curbs(scene,folder):
    root=Path(folder)
    hd=scene["materials"]["r11_hongda_asphalt"]
    hd["specular"]=.255
    old=next(t for t in scene["textures"] if t["id"]==hd["roughness_texture_id"])
    key="r17_hongda_wear"
    target="textures/"+key+".png"
    with Image.open(root/old["path"]) as src:
        src.point(lambda n:min(232,round(n*.93+29.))).save(root/target,compress_level=1)
    scene["textures"].append(dict(old,path=target,id=key))
    hd["roughness_texture_id"]=key
    template=next(a for a in scene["props"] if a["id"]=="A1_cycle_00")
    rng=Random(17889)
    center=_line_point(RJ_ORIGIN,RJ_BRG,INT_HONGDA_S)
    count=0
    for row,(o,az,facing,n,pitch) in enumerate((
        (_st_point(-27.,17.6),ST_BRG,ST_BRG+90.,9,.78),
        (_line_point(center,HD_BRG,24.,13.1),HD_BRG,HD_BRG-90.,8,.76),
        (_line_point(RJ_ORIGIN,RJ_BRG,55.,18.2),RJ_BRG,RJ_BRG-90.,7,.78))):
        for i in range(n):
            if i==(6,3,4)[row]:
                continue
            xy=_line_point(o,az,pitch*i+rng.uniform(-.026,.026))
            body=rng.choice(("r13_taxi","r13_sea","r13_taxi","r13_ink","r13_sea"))
            overrides=dict(template["material_overrides"],cycle_frame=body)
            scene["props"].append(dict(template,id=f"R17_Curb_{row}_{i}",position_en_m=[*xy,.16],
                bearing_deg=(facing+rng.uniform(-6.,6.))%360.,material_overrides=overrides,tags=["R17_Parking"]))
            count+=1
    scene["r17_curb_bikes"]=count
    scene.setdefault("r17_meshes",[]).append("beijing_street_life")
