"""Wheel-centred finish charts. All pivots and tyre contact vertices stay fixed."""
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np
from PIL import Image

from .a1_r06_surfaces import _cast, _normal
from .a1_r08_cars import _radius
from .a1_r13_mall import _xy
from .a1_r29_auto import _CUT, _DARK, _DISC, _STEEL


def _coatings(scene,root):
    """Index the barrel, wheel centre and turned face in the same local chart."""
    w=512
    rng=np.random.default_rng(631005)
    y,x=(np.mgrid[:w,:w].astype("f")+.5)/(w*.5)-1.
    r=np.hypot(x,y)*.254
    grain=rng.standard_normal(r.shape,dtype="f")
    theta=np.arctan2(y,x)
    def arc(a,width):
        return np.exp(-((r-a)/width)**2)
    def smooth(z):
        return np.clip(z,0.,1.)

    radial=np.sin(3481.*r)+.58*np.sin(1574.*r)
    lip=arc(.031,.0018)+arc(.027,.0012)+arc(.057,.0013)
    # Five recessed fasteners around the shallow spun-metal centre disk.
    cap=smooth((.0306-r)/.0014)
    metal=arc(.0233,.0013)+.69*arc(.0196,.0009)
    dust=smooth((.131-r)/.084)*(.52+.14*np.sin(5.*theta+4.11*r)+.09*grain)
    brushed=4.23*radial+2.9*grain
    cast=181.+brushed-43.*dust-26.*lip+13.*arc(.221,.004)
    centre=80.+8.*np.cos(theta*2.)+brushed+31.*metal-24.*lip
    metal_rgb=cast*(1.-cap)+cap*centre
    rgb=np.stack([metal_rgb-3.+4.*dust,metal_rgb,metal_rgb+2.7-7.*dust],axis=-1)
    turned=68.+20.*dust+5.*grain+5.*radial+36.*lip+14.*cap
    relief=.16*grain+.28*radial+.83*metal-1.78*lip
    mould=59.+brushed*.41-10.*dust+6.*lip
    dark=mould*(1.-cap)+cap*centre
    satin=np.stack([dark-.7,dark,dark+2.8],axis=-1)
    ids={}
    def new(name,channel,data):
        key="r63_"+name+"_"+channel
        path="textures/"+key+".png"
        data=_cast(data)
        if data.ndim==2:
            data=np.repeat(data[...,None],3,axis=2)
        Image.fromarray(data).save(root/path,compress_level=1)
        scene["textures"].append(dict(id=key,path=path,source="generated",srgb=channel=="tone"))
        return key
    normal=new("machine","normal",_normal(relief,.119))
    for name,src,base,rough,metallic in (
        ("cast",_STEEL,rgb,turned,.777),
        ("inlay",_DARK,satin,turned+32.,.482),
        ("edge",_CUT,rgb+17.,turned-7.,.823),
    ):
        key="r63_rim_"+name
        scene["materials"][key]=dict(scene["materials"][src],texture_id=new(name,"tone",base),
            normal_texture_id=normal,roughness_texture_id=new(name,"rough",rough),
            texture_tint_linear=[1.]*3,uv_scale=[1.,1.],metallic=metallic,base_color=[1.]*3)
        ids[src]=key
    ids["metal_dark"]=ids[_DARK]
    ids["metal_silver_clad"]=ids[_STEEL]
    # The existing bolt circle on the brake disc must stay in rotor UV space.
    disc=scene["materials"][_DISC]
    scene["materials"]["r63_honed_disc"]=dict(disc,texture_tint_linear=[.666,.641,.623],
        roughness=.485,metallic=.714)
    ids[_DISC]="r63_honed_disc"
    return ids


def _face_chart(spec,root,mapping):
    mid=spec["id"]
    side=1 if mid.endswith("_L") else -1
    rows=(root/spec["obj_path"]).read_text(encoding="utf8").splitlines()
    pos=np.array([list(map(float,line.split()[1:])) for line in rows if line.startswith("v ")])*.01
    uv=[i for i,line in enumerate(rows) if line.startswith("vt ")]
    changed={}
    slot=None
    radius=_radius("_SUV_" in mid)
    if abs(np.hypot(pos[:,0],pos[:,2]).max()-radius)>.00001:
        raise ValueError("Check wheel contact radius")
    for index,line in enumerate(rows):
        if line.startswith("usemtl "):
            slot=line[7:]
            rows[index]="usemtl "+mapping.get(slot,slot)
        elif line.startswith("f ") and (slot in mapping or slot.startswith("r61_radial_")):
            if slot==_DISC:
                continue
            for corner in line.split()[1:]:
                i,j,_=map(int,corner.split("/"))
                cell=uv[j-1]
                if slot.startswith("r61_radial_"):
                    # OBJ V increases from the bottom. View each wheel from outside.
                    _,u,v=rows[cell].split()
                    u=1.-float(u) if side>0 else float(u)
                    v=1.-float(v)
                else:
                    x,y,z=pos[i-1]
                    # A slight depth term preserves nonzero texel coverage at returns.
                    u=.5+(x+side*y*.014)/.508
                    v=.5+(z+side*y*.019)/.508
                vt=f"vt {u:.6f} {v:.6f}"
                if changed.setdefault(cell,vt)!=vt:
                    raise ValueError("Overlapping wheel charts on "+mid)
    for cell,value in changed.items():
        rows[cell]=value
    if len(changed)<3000:
        raise ValueError("Incomplete wheel finish")
    path="meshes/R63_"+mid+".obj"
    (root/path).write_text("\n".join(rows)+"\n",encoding="utf8",newline="\n")
    spec.update(obj_path=path,materials=[mapping.get(m,m) for m in spec["materials"]])
    if len(spec["materials"])!=len(set(spec["materials"])):
        raise ValueError("Merged rim slots on "+mid)
    return len(changed)


def finish_lathe(scene,folder):
    if scene.get("r63_lathe") or not scene.get("r61_tyrework"):
        return
    root=Path(folder)
    mapping=_coatings(scene,root)
    # On the older pattern, the individual channels also use R22 satin.
    # Keep their own slot, so they remain a slim recess in the ten-spoke rim.
    for name in ("metal_dark","metal_silver_clad"):
        key="r63_"+name+"_wheel"
        scene["materials"][key]=dict(scene["materials"][mapping[name]])
        mapping[name]=key
    variants={}
    for spec in scene["custom_meshes"]:
        mid=spec["id"]
        if mid.startswith(("R08_Rim_","R22_Rim_")):
            variants[mid]=_face_chart(spec,root,mapping)
            scene.setdefault("r63_meshes",[]).append(mid)
    assert len(variants)==12
    scene["r63_lathe"]=dict(variants=len(variants),charts=sum(variants.values()))
    near=next(a for a in scene["props"] if a["id"]=="R39_North_00_FR")
    eye=_xy(175.31,35.63)
    e,n=np.asarray(near["position_en_m"][:2])-eye
    ref=next(c for c in scene["cameras"] if c["id"]=="SaloonSide")
    scene["cameras"].append(dict(ref,id="HubDetail",position_en_m=[*eye,0.],
        height_above_surface_m=.685,bearing_deg=degrees(atan2(e,n))%360.,
        pitch_deg=degrees(atan2(-.261,hypot(e,n))),hfov_deg=48.,
        focus_id=near["id"],description="Front wheel, hub, rim and brakes in shade"))
