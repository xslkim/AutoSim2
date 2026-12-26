"""R08 commuters on clear routes through the plaza and behind the bike stands."""
from pathlib import Path

from autosim2.citygen.ue_scripts import a1_motion
from .a1_r08_walkers import build_parts
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point

# Local s, r, heading relative to the avenue, span, outfit, scale,
# walking speed, gait cycle, initial time, stride phase.
PATHS = (
    (107.4,21.65,  0.,26.,0,1.045,1.14,1.10,1.40,.22),
    (135.3,17.30, 90.,27.,2, .994,1.15,1.04,4.56,.71),
    (133.4,28.10,180.,26.,1, .958,1.00,1.08,6.20,.08),
    (147.0,59.40,270.,26.,2,1.029,1.20,1.02,2.64,.47),
    ( 64.5,21.25,180.,26.,0, .996,1.05,1.13,5.91,.89),
    ( 83.5,18.38,180.,22.,1, .942,1.03,1.07, .42,.65),
)


def walkers(loop_s=0.):
    for i,(s,r,heading,span,style,scale,speed,period,offset,phase) in enumerate(PATHS):
        if loop_s:
            speed=span/(loop_s/2.-.66-1.30)
            period=min(period,1.208*scale/speed)
        yield dict(loop_s=loop_s or 45.6,id=f"R08_Walk_{i:02d}", style=style, scale=scale, speed_mps=speed,
                   period_s=period, offset_s=offset, phase=phase, length_m=span, z=.166,
                   bearing=(RJ_BRG+heading)%360,
                   start_en=list(_line_point(RJ_ORIGIN,RJ_BRG,s,r)))


def add_walkers(scene, folder, r09=False):
    meshes, props = scene["custom_meshes"], scene["props"]
    meshes[:] = [m for m in meshes if not m["id"].startswith("R08_Figure_")]
    props[:] = [p for p in props if not p["id"].startswith("R08_Walk_")]
    scene["r08_walkers"] = specs = list(walkers(scene.get("r12_loop_s",0.)))
    for style in sorted({w['style'] for w in specs}):
        factory=build_parts
        if "r12_denim" in scene["materials"]:
            from .a1_r12_clothing import build_parts as factory
        parts = factory(style,detailed="r11_skin" in scene["materials"])
        assert set(parts) == set(a1_motion.PARTS)
        for part,mb in parts.items():
            mid = f"R08_Figure_{style}_{part}"
            path = f"meshes/{mid}.obj"
            if r09:
                from .a1_r09_environment import share_smooth_vertices
                share_smooth_vertices(mb)
            mb.export_obj(Path(folder)/path)
            meshes.append(dict(id=mid,obj_path=path,category="prop",
                               materials=mb.materials_used,source="generated"))
    for w in specs:
        for part,(e,n,z,pitch,heading) in a1_motion.sample(w,0.).items():
            props.append(dict(id=w['id']+"_"+part,category="props",kind="mesh",
                              mesh_id=f"R08_Figure_{w['style']}_{part}",
                              position_en_m=[e,n,z],size_m=[w['scale']]*3,
                              bearing_deg=heading,pitch_deg=pitch,roll_deg=0.,
                              material="concrete_light",material_overrides={},
                              cast_shadow=True,source="generated",tags=["R08_Walk"]))
