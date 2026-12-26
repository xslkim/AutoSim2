"""Lighting and glazing for the station portal and Han's Plaza."""
from pathlib import Path

import numpy as np
from PIL import Image

from .roads_streetscape import _line_point


def _glass_normal(folder):
    # Encode optical tilt directly. The previous height differences disappeared
    # in 8-bit quantization. A 2-D derivative of a smooth pillow keeps seams calm.
    x,y=np.meshgrid(np.linspace(-1.,1.,512),np.linspace(-1.,1.,512))
    dx = .024*x*(1-y*y)+.0026*np.cos(2*np.pi*x)
    dy = .019*y*(1-x*x)+.004*np.sin(3*np.pi*y)
    norm=np.dstack((dx,dy,np.sqrt(1-dx*dx-dy*dy)))
    pixels=np.rint(127.5*(norm+1.)).astype(np.uint8)
    assert np.ptp(pixels[:,:,0])>=4 and np.ptp(pixels[:,:,1])>=4
    path=Path(folder)/"textures/bj_tempered_glass_wave_nrm.png"
    Image.fromarray(pixels).save(path)


def finish_environment(scene,folder,cfg):
    from .a1_r09_storefront import storefront_lights
    _glass_normal(folder)
    mats=scene["materials"]
    mats["arch_glass_clear"].update(base_color=[.72,.81,.83],metallic=.29,
        specular=.79,opacity=.195,roughness=.061)
    mats["glass_frosted_plenum_transom"].update(
        texture_tint_linear=[.39,.455,.46],emissive_strength=.224)
    # Station positions are derived from the authored station basis, not GPS.
    station=next(m for m in cfg["landmarks"] if m["id"]=="rongjing_station")
    face=.40-station["length_m"]*.5
    lights=storefront_lights()
    r10=bool(cfg.get("a1_street_r10"))
    if r10:
        from .a1_r10_lobby import lobby_lights
        from .a1_r10_hongda import add_parked
        lights.extend(lobby_lights())
        add_parked(scene)
    for depth,r,z,radius,temp,lumens in (
            (1.36,0.,3.80,4.3,4900,290),
            (3.29,-2.68,3.94,4.55,4300,510),
            (3.27,1.87,3.94,4.55,4400,540),
            (6.41,-1.32,3.94,4.95,4100,690),
            (8.28,2.49,3.97,4.78,4200,540)):
        if r10 and depth<2.:
            depth,z,lumens=1.95,3.45,65.
        e,n=_line_point(station["center_en_m"],station["axis_bearing_deg"],face+depth,r)
        lights.append(dict(position_en_m=[e,n,z],radius_m=radius,kelvin=temp,lumens=lumens))
    scene["r09_local_lights"]=lights
    scene["r09_front_glass"]=True
    # Raise indirect light modestly to distinguish dark materials in shade.
    scene["lighting"].update(sky_intensity=1.94)


def share_smooth_vertices(mesh):
    """Keep per-corner UVs, preserving distinct vertices at material/normal seams."""
    vertices=[]
    for faces in mesh._faces_by_mat.values():
        mapping={}
        for i,face in enumerate(faces):
            out=[]
            for v,uv,n in face:
                pos=mesh._verts[v-1]
                key=pos,n
                if key not in mapping:
                    vertices.append(pos)
                    mapping[key]=len(vertices)
                out.append((mapping[key],uv,n))
            faces[i]=tuple(out)
    mesh._verts=vertices


def select_normals(scene):
    preserve=[m["id"] for m in scene["custom_meshes"]
              if m["id"].startswith(("R08_Figure_","R08_Car_","R08_Rim_","beijing_trees"))]
    scene["r09_import_normals"]=preserve
    scene["r09_meshes"]=preserve+["beijing_etown_buildings","rongjing_station",
                                   "r06_glazing_station","r06_glazing_mall"]
