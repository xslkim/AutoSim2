"""Two winter riders on the protected station-side cycleway."""
from math import sin, cos, radians
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point


def add_riders(scene):
    # The island around the footbridge supports protrudes to r=11.61. Keep
    # handlebars entirely inside [11.99, 13.11], well away from the 14 m curb.
    direction = radians(RJ_BRG)
    variants = scene["r16_rider"]["variants"]
    model = next(m for m in scene["custom_meshes"] if m["id"]=="R16_Rider")
    for i,(s,lane,speed,exit_s) in enumerate(((104.2,12.59,5.36,230.),(40.2,12.48,4.97,206.))):
        name = f"R16_Commuter_{i:02d}"
        palette = {} if not i else variants[-1]
        assert set(palette).issubset(model["materials"])
        assert set(palette.values()).issubset(scene["materials"])
        scene["props"].append(dict(id=name,category="props",kind="mesh",
            position_en_m=[*_line_point(RJ_ORIGIN,RJ_BRG,s,lane),.018],
            size_m=[1.,1.,1.], bearing_deg=RJ_BRG,pitch_deg=0.,roll_deg=0.,
            mesh_id="R16_Rider",material=model["materials"][0],
            material_overrides=palette,cast_shadow=True,
            source="generated",tags=["R06_Traffic","R16_Rider"]))
        scene["r06_traffic"].append(dict(id=name,kind="rider",start_s=s,lane=lane,
            wrap_s=(exit_s-s)/speed,
            velocity_en_mps=[speed*sin(direction),speed*cos(direction)]))
    scene["r16_rider"]["count"]=2
