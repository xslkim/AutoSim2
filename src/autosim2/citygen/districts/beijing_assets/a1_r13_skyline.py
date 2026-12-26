"""GR plaza seen over the station and over the lip of the viaduct.

Curtain wall layout is architectural inference. One seeded atlas covers four
elevations without repeated floors; no photographic imagery is embedded.
"""
from math import radians, cos, sin
from pathlib import Path

import numpy as np
from PIL import Image

from .a1_r06_surfaces import _cast, _field


def add_shaft(mb, name, x, y, length, width, low, top, bearing):
    """Recess the slab edge behind mullions and align it with each office floor."""
    a = radians(bearing)
    u, v = (sin(a),cos(a)), (-cos(a),sin(a))
    def corner(i, j):
        return (x+length*u[0]*i/2+width*v[0]*j/2, y+length*u[1]*i/2+width*v[1]*j/2)
    corners = [corner(-1,-1), corner(1,-1), corner(1,1), corner(-1,1)]
    phase = int(name[-1])
    n = round((top-low)/3.85)
    for face, p in enumerate(corners):
        q = corners[(face+1) % 4]
        start = ((face+phase) % 4)/4
        end = start+.25
        z = ((phase+face*3) % 5)/32
        if phase == 2:
            start, end = end, start
        mb.add_quad((*p,low),(*q,low),(*q,top),(*p,top),"bj_tower_gr_darkglass",
                    uvs=((start,z),(end,z),(end,z+n/32),(start,z+n/32)))
    mb.add_quad(*( (*p,top) for p in corners ),"concrete_dark")
    for f in range(1,n):
        h = low+f*(top-low)/n
        mb.add_box(x,y,h-.081,length+.155,width+.155,.122,"portal_metal_dark",
                   bearing_deg=bearing,bottom=True)
        mb.add_box(x,y,h+.041,length+.172,width+.172,.061,"metal_silver_clad",
                   bearing_deg=bearing)


def _office():
    # Panel pitch is 1.25 to 1.50 m, with 3.8m between floors. Office
    # partitions and blinds span neighbouring modules in uneven groups.
    rng = np.random.default_rng(130726)
    w,h = 4096,2048
    rgb = np.empty((h,w,3),np.uint8)
    rough = np.empty((h,w),np.uint8)
    normals = np.full_like(rgb,128)
    normals[:,:,2]=255
    for j in range(32):
        ys = slice(j*64,(j+1)*64)
        for side in range(4):
            finish = rng.uniform(-6,6)
            floor = np.array([48,69,82]) + finish + 8*(1-j/32)
            bay, end = 0, 0
            for col in range(24):
                if col==end:
                    bay = int(rng.integers(2,6))
                    end += bay
                    shade = rng.choice([0,0,0,5,11,17,27,35,46])
                    warm = rng.random()<.13
                    lamp = rng.random()<.19
                    color = np.array([27,21,15] if warm else [14,18,21])
                    value = floor + rng.uniform(-6,5)
                left = side*1024 + round(col*1024/24)
                right = side*1024 + round((col+1)*1024/24)
                xs = slice(left,right)
                pane = np.broadcast_to(value,(64,right-left,3)).copy()
                pane += rng.uniform(-3,3)
                pane[:14] *= .80
                pane[:2] = [90,101,103]
                pane[14:18] *= .64
                pane[18:24] *= .90
                pane[55:] *= .82
                if lamp:
                    pane[24:26,4:-4] += [88,77,56] if warm else [64,70,66]
                if shade:
                    pane[16:16+shade] += color*1.3
                    pane[16:16+shade:3] += 4.
                    pane[16+shade:18+shade] *= .86
                if rng.random()<.27:
                    pane[47:57,6:-7] *= .83
                    pane[53:59,1:-1] *= .90
                pane[:,0:2] *= .59
                pane[:,2:3] += 21
                rgb[ys,xs] = _cast(pane)
                rough[ys,xs] = int(rng.uniform(24,48))
                rough[j*64:j*64+14,xs] = 55
                rough[ys,left:left+3] = 99
                # Soft pressure bowing within each insulated glass panel.
                normals[ys,xs,0] = _cast(128+rng.normal()*.69+np.linspace(-1.36,1.36,right-left))
                normals[ys,xs,1] = _cast(128+rng.normal()*.54+np.linspace(-1.83,1.83,64)[:,None])
    for i in range(3):
        rgb[:,:,i] = _cast(rgb[:,:,i]+1.16*_field(rng,w,h,724,352))
    return rgb,normals,rough


def finish_skyline(scene, folder):
    mats=scene["materials"]
    gr=mats["bj_tower_gr_darkglass"]
    gr.update(uv_scale=[1.,1.],metallic=.34,specular=.69,texture_tint_linear=[.80,.92,1.015])
    for k, field, pixels in zip(("base","nrm","rough"),
                               ("texture_id","normal_texture_id","roughness_texture_id"),_office()):
        tid="r13_gr_"+k
        fn="textures/"+tid+".png"
        Image.fromarray(pixels).convert("RGB").save(Path(folder)/fn,compress_level=1)
        scene["textures"].append(dict(id=tid,path=fn,source="generated",srgb=k=="base"))
        gr[field]=tid
    mats["bj_tower_gr_frame_white"].update(texture_tint_linear=[.53,.555,.55],roughness=.39)
