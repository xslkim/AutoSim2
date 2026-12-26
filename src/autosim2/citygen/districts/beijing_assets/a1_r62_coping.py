"""Weather the exposed coping of the Yizhuang viaduct and track the train.

S01/S02 inform the relationship of the surfaces to the station. Stains and
construction details are estimates, generated without reading any photographs.
"""
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np
from PIL import Image

from . import a1_r15_rail as rail, a1_r24_girder as girder
from .a1_r06_surfaces import _cast, _field, _normal

_PITCH = 4.20
_PANELS = 24
_LENGTH = _PITCH * _PANELS


def _weather():
    """One continuous 100.8 m strip. The reveals are already modelled in R15."""
    rng = np.random.default_rng(620612)
    w, h = 4096, 192
    x = (np.arange(w,dtype="f")+.5)[None,:]/w * _LENGTH
    z = 7.72 + (1.-(np.arange(h,dtype="f")+.5)[:,None]/h)*1.73
    def field(nx,ny):
        return _field(rng,w,h,nx,ny)

    def peak(x, width):
        return np.exp(-(x/width)**2)

    t = x/_PITCH
    cell = np.floor(t).astype(int)
    gap = (t-np.rint(t))*_PITCH
    # Small variations in the casting and drying, not alternating stripes.
    shading = np.array([3,1,-1,-6,0,-4,-2,-5,-4,3,2,1,0,-3,-4,-7,-5,3,-1,0,2,0,-4,0],dtype="f")[cell]
    grit = rng.standard_normal((h,w),dtype="f")
    chips = field(1243,76)
    broad = field(57,5)
    cloud = field(238,11)
    chalk = field(427,3)
    lines = field(1452,3)
    flaw = np.clip((chips-.94)*2.05,0.,1.)*np.clip(.5+.54*cloud,0.,1.)
    joint = peak(gap+.003*chips,.027)
    flow = np.clip(.58*lines+.76*chalk+.21*grit,0.,2.1)
    drain = peak(gap-.045*chalk,.094+.073*np.clip(1.+cloud,0.,1.7))
    from_top = np.exp(-np.maximum(0.,9.356-z)/np.maximum(.085,.49+.22*chalk))
    weather = (11.2+16.8*flow)*from_top + (7.+8.*flow)*drain
    efflorescence = 5.7*np.clip(.69*chalk+.47*lines-.8,0.,2.)
    recess = np.zeros((h,w),dtype="f")
    for ledge in (8.145,8.545,8.945):
        recess += peak(z-ledge,.046)
        weather += (7.2+6.2*flow)*peak(z-ledge+.073,.076)
        efflorescence += peak(z-ledge+.114,.058)*np.clip(7.*chalk-2.5,0.,11.)
    # Runoff carries the soot from the rail edge to the drip below the lowest fold.
    weather += (16.+6.8*flow)*peak(z-7.785,.091)
    wear = 4.7*grit + 4.8*chips + 2.9*cloud + 4.2*broad - 16.*flaw
    luma = 183.+shading+wear+efflorescence-weather-40.*recess-50.*joint
    luma += 9.*peak(z-9.405,.026) + 7.*peak(gap-.043,.015)
    tint = np.clip(weather*.033,0.,1.)
    base = np.stack((luma+3.6+tint*1.6, luma+1., luma-4.-tint*3.4),axis=2)
    rough = 205.+6.*chips + 2.*grit - .71*weather + 4.*flaw + 8.*joint
    bump = .23*grit+.48*chips-.82*flaw-2.9*joint+.119*cloud-.026*weather
    return base,_normal(bump,.117),np.repeat(rough[...,None],3,axis=2)


def _rechart(scene,root):
    """Rewrite only the unshared UVs. Do not re-quantize the R48 box or pier."""
    spec = next(m for m in scene["custom_meshes"] if m["id"]==girder.BRIDGE)
    source = (root/spec["obj_path"]).read_text(encoding="utf8").splitlines()
    uv_lines = [i for i,line in enumerate(source) if line.startswith("vt ")]
    taken,other = set(),set()
    active = False
    for line in source:
        if line.startswith("usemtl "):
            active = line[7:]==girder.PARAPET
        if line.startswith("f "):
            (taken if active else other).update(int(v.split("/")[1])-1 for v in line.split()[1:])
    if len(taken) != 10248 or taken & other:
        raise ValueError("Check the R48 parapet layout before changing UVs")
    # Three adjacent R24 charts share this larger sheet. The visible physical
    # joints still occur every 4.2 m. Preserve the special station end cuts.
    for index in taken:
        i = uv_lines[index]
        _,u,v = source[i].split()
        source[i] = f"vt {float(u)/3.:.7f} {v}"
    rel = "meshes/yizhuang_viaduct_r62_coping.obj"
    (root/rel).write_text("\n".join(source)+"\n",encoding="utf8",newline="\n")
    spec.update(obj_path=rel)
    scene.setdefault("r62_meshes",[]).append(spec["id"])
    return len(taken)


def train_rows(scene):
    """Fourteen seconds on a virtual dolly outside the elevated line."""
    if not scene.get("r60_train_glass"):
        raise ValueError("Train pass requires the R60 train and window pair")
    rows = []
    for i in range(336):
        t = i/335.
        k = t*t*(3.-2.*t)
        lead = max(0.,(t-.39)/.61)
        pan = lead*lead*(3.-2.*lead)
        u = -158.7 + 59.*t
        d = 16.2+7.8*k
        z = 10.85+1.75*k
        eye = rail._xy(u,d)
        aim = rail._xy(u+1.37+21.8*pan,2.12)
        e,n = np.asarray(aim)-eye
        bearing = degrees(atan2(e,n))%360.
        pitch = degrees(atan2(10.53-z-1.84*pan,hypot(e,n)))
        rows.append([i,*[round(float(v),6) for v in (*eye,z,bearing,pitch)]])
    return rows


def finish_coping(scene,folder):
    if scene.get("r62_coping") or not scene.get("r60_carriages"):
        return
    root = Path(folder)
    mat = scene["materials"][girder.PARAPET]
    for field,suffix,data in zip(("texture_id","normal_texture_id","roughness_texture_id"),
                                 ("tone","normal","rough"),_weather()):
        key = "r62_coping_"+suffix
        path = "textures/"+key+".png"
        Image.fromarray(_cast(data)).save(root/path,compress_level=1)
        scene["textures"].append(dict(id=key,path=path,source="generated",srgb=suffix=="tone"))
        mat[field] = key
    mat["specular"] = .293
    count = _rechart(scene,root)
    ref = next(c for c in scene["cameras"] if c["id"]=="CarriageGlass")
    _,e,n,z,b,p = train_rows(scene)[184]
    scene["cameras"].append(dict(ref,id="RailApproach",position_en_m=[e,n,0.],
        height_above_surface_m=z,bearing_deg=b,pitch_deg=p,hfov_deg=55.2,
        description="Yizhuang carriages behind the separated coping panels"))
    scene["r62_coping"] = dict(uvs=count,chart_m=_LENGTH,pitch_m=_PITCH,estimated=True)
