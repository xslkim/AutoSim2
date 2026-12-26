"""Three distinct curtain-wall treatments behind the station in P06.

All heights, mechanical screens and blind positions are visual estimates.
Coordinates follow the existing R19 tower plan, in metres.
"""
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r19_crown as old


def _facade():
    """A 96 by 32 module atlas, registered to the R19 panel spacing."""
    rng = np.random.default_rng(36411)
    rows, cols = 32, 96
    w, h = 24, 48
    bank = np.empty((rows, cols, 3), dtype=np.float32)
    blinds = np.empty((rows, cols), dtype=np.float32)
    for j in range(rows):
        i = 0
        while i < cols:
            end = min(i+int(rng.integers(2,7)),cols)
            tint = rng.choice(((51,75,87),(53,77,87),(50,72,84),(47,69,80),
                               (44,65,78),(52,73,82),(52,74,90),(57,79,87)))
            bank[j,i:end] = np.array(tint) + rng.uniform(-3,4)
            blinds[j,i:end] = rng.choice((0,0,0,0,.15,.21,.3,.67,.81))
            i = end
    y, x = np.mgrid[0:rows*h,0:cols*w]
    r, c = y//h, x//w
    u, v = (x%w+.5)/w, (y%h+.5)/h
    # Bound the vertical transitions at a fraction of the old floor contrast.
    # Small offsets tilt the reflection panel by panel, independently of tint.
    def panel():
        return rng.standard_normal((rows,cols),dtype=np.float32)[r,c]
    def noise():
        return rng.standard_normal(r.shape,dtype=np.float32)
    strip = (v<.185)
    seam = ((x%w)==0) | ((y%h)==0)
    pane = bank[r,c]+(panel()*2.44+noise()*.91)[...,None]
    pane[strip] *= [.935,.916,.927]
    shade = (v>.205) & (v<blinds[r,c])
    pane[shade] += [17.,15.,9.]
    pane[seam] *= [.55,.59,.58]
    drip = rng.standard_normal(cols*w).astype("f")
    pane += (drip[None,:]*np.maximum(.0,1.-v*1.61)*1.28)[...,None]
    # Rolling reflections reveal pane depth without baked surrounding geometry.
    sx = (panel()*.0083+.021*(u-.5)*4*v*(1.-v)+noise()*.0009)
    sy = (panel()*.0071+.014*(v-.5)*4*u*(1.-u)+noise()*.0009)
    nx = np.stack((sx,sy,np.sqrt(1.-sx*sx-sy*sy)),-1)
    rough = np.clip(.125+panel()*.022+strip*.061+seam*.196+noise()*.003,.072,.44)
    def image(a):
        return Image.fromarray(np.rint(np.clip(a,0.,255.)).astype(np.uint8))
    return image(pane), image(nx*127.5+127.5), image(rough*255.)


def _head(mb, x, y, w, d, h, floors, phase):
    old._wing(mb,x,y,w,d,h,floors,phase)
    box = old._box
    # Dark corner cut-backs either side of the bright silver return.
    base = 7.25
    cap = h-4.65
    radius = 1.72 if phase else 2.45
    if phase != 2:
        fin = x+radius+1.31
        box(mb, fin+1.27, y-.501, base, .728, .437, h-base-.483, old._EDGE)
        box(mb, fin+1.68, y-.387, base, .127, .344, h-base-.567, old._FIN)
        if not phase:
            # 3.3 m wide two-tone service strip, rising to the rolled roof edge.
            box(mb, fin-.986, y-.426, base, .376, .322, h-base-.472, "metal_silver_clad")
            for i in range(4):
                box(mb, fin+1.025+i*.162, y-.731, base, .052, .146, h-base-.659, old._FIN)
    # Small mechanical penthouses sit below the skyline. Keep a narrow,
    # dark plant band on the shoulder instead of repeating the glass crown.
    lo = x+radius+.41
    hi = x+w-radius-.2
    if phase:
        width = (hi-lo)*(.66 if phase==1 else .45)
        center = hi-.5*width
        box(mb, center, y-.082, cap+.257, width, .16, 1.171, old._EDGE)
        for i in range(7):
            box(mb, center, y-.193, cap+.313+.168*i, width, .19, .047, old._FIN)
    # The face is articulated by full-height fins. Avoid a regular rail at
    # each floor across the bright sightline from the road.
    for i in range(1,round((d-2*radius)/1.47)):
        dep = y+radius+i*1.47
        if dep >= y+d-radius:
            continue
        width = .154 if i%4==0 else .074
        box(mb,x-.083,dep,base,width,.065,cap-base,old._EDGE)


def finish_towers(scene, folder):
    if scene.get("r36_crown"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"]==old._ID)
    mesh = MeshBuilder(old._ID)
    # A higher central blade, lower rear blade, broad setback at the right.
    # Keep the existing footprint clear of the rail and the service alley.
    _head(mesh,-111.,207.5,23.5,28.,98.35,22,0)
    _head(mesh,-129.5,224.5,17.5,20.7,80.1,18,1)
    _head(mesh,-86.5,212.,11.6,21.,85.85,19,2)
    old._box(mesh,-111.5,230.,-.06,1.28,5.8,76.6,old._EDGE)
    old._box(mesh,-87.,223.,-.06,1.28,15.,80.4,old._EDGE)
    textures = {}
    for name, tag, im in zip(("texture_id","normal_texture_id","roughness_texture_id"),
                             ("albedo","n","rough"),_facade()):
        key = "r36_crown_"+tag
        rel = "textures/"+key+".png"
        im.save(root/rel,compress_level=2)
        scene["textures"].append(dict(id=key,path=rel,srgb=tag=="albedo",source="generated"))
        textures[name] = key
    for key, tint, metal, refl in ((old._BLUE,[.706,.913,1.035],.282,.475),
            (old._DARK,[.32,.432,.505],.227,.322),
            (old._SKY,[.916,1.103,1.175],.245,.418)):
        scene["materials"][key].update(**textures, texture_tint_linear=tint,
            metallic=metal, specular=refl)
    path = "meshes/R36_A1Crown.obj"
    mesh.export_obj(root/path)
    spec.update(obj_path=path, materials=mesh.materials_used)
    scene.setdefault("r36_meshes",[]).append(old._ID)
    scene["r36_crown"] = dict(heights_m=[98.35,80.1,85.85], measured=False,
                             triangle_count=mesh.triangle_count)
