"""The station track uses positive station-local right, on the A1 side."""
from math import radians, sin, cos
from .roads_streetscape import ST_CENTER, ST_BRG, _line_point


def add_arrival(scene):
    spec=scene["r17_metro"]
    az=radians(ST_BRG)
    spec.update(id="R17_Inbound",start_u=-228.,stop_u=-.35,cruise_s=8.,brake_s=24.,
                forward_en=[sin(az),cos(az)],right_m=2.12,rail_z_m=8.24)
    from autosim2.citygen.ue_scripts.a1_arrival import sample
    spec.update(period_s=scene["r12_loop_s"],phase_s=6.)
    start=_line_point(ST_CENTER,ST_BRG,sample(spec,0.)[0],spec["right_m"])
    model=next(m for m in scene["custom_meshes"] if m["id"]==spec["mesh_id"])
    scene["props"].append(dict(id=spec["id"],kind="mesh",category="props",
        position_en_m=[*start,spec["rail_z_m"]],size_m=[1.,1.,1.],
        bearing_deg=ST_BRG,pitch_deg=0.,roll_deg=0.,mesh_id=spec["mesh_id"],
        material=model["materials"][0],material_overrides={},cast_shadow=True,
        source="generated",tags=["R17_Metro"]))
