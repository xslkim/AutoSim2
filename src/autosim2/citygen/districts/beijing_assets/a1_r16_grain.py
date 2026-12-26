"""Two-band surface materials. Keep street-scale tracks independent of the aggregate."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from .a1_r06_surfaces import _field, _cast, _normal


def _grain(seed, stone):
    rng=np.random.default_rng(seed)
    w=512
    def field(k):
        return _field(rng,w,w,k,k)
    sand=field(470)
    chips=field(219)
    quartz=np.clip((field(151)+.25*sand-.77)*1.97,0,1)
    pits=np.clip((-chips-.32*sand-.79)*2.1,0,1)
    value=128.+22.*sand+15.*chips+47.*quartz-45.*pits+8.*field(83)
    power=.57 if stone else 1.
    # Linear mask, neutral .5. Both the mean and high-mip normal are neutral
    # so the detail naturally disappears with pixel footprint at a distance.
    mask=127.5+power*(value-value.mean())
    height=power*(chips+.35*sand+.52*quartz-.75*pits)
    return mask, _normal(height,.151)


def _long_repairs(root,scene):
    """Asymmetric wheel paths and irregular sealed edges. Road-local UV only."""
    mid="r11_rongjing_asphalt"
    mat=scene["materials"][mid]
    rng=np.random.default_rng(16089)
    w,h=4096,1024
    tex=Image.new("L",(w,h))
    draw=ImageDraw.Draw(tex)
    def point(s,r):
        return (round((s+9)*w/224),round((r+14)*h/28))
    for begin,end,offset in ((-6.,28.,-4.19),(15.,61.,9.94),(62.,102.,-7.41),
                             (77.,120.,1.96),(108.,126.,9.89),(112.,147.,-9.61),
                             (122.,149.,5.08),(173.,191.,-4.06)):
        r=offset
        line=[point(begin,r)]
        for s in np.arange(begin,end,.145):
            r+=(offset-r)*.021+rng.normal(0,.016)
            p=point(s,r)
            if rng.random()<.94:
                draw.line([line[-1],p],fill=int(rng.integers(112,218)),width=1 if rng.random()<.8 else 2)
            line.append(p)
            if rng.random()<.031:
                q=p
                width=rng.uniform(-.11,.11)
                for k in range(1,int(rng.integers(4,14))):
                    dest=point(s+k*.069+rng.normal(0,.022),r+k*width+rng.normal(0,.012))
                    draw.line([q,dest],fill=128,width=1)
                    q=dest
    tar=np.asarray(tex,dtype="f")/255.
    Y=np.linspace(-14,14,h,dtype="f")[:,None]
    X=np.linspace(-9,215,w,dtype="f")[None,:]
    dust=np.exp(-((abs(Y)-13.64)/.37)**2)*np.clip(.5+.42*_field(rng,w,h,186,59),0.,1.)
    dark=np.zeros_like(tar)
    for j,d in enumerate((3.28,6.13,8.98,-3.28,-6.13,-8.98)):
        offset=.095*np.sin(X*.113+2.2*j)+.044*np.cos(X*.53+1.4*j)
        pct=.32+.68*np.exp(-((X-(150 if d>0 else 189))/15.)**2)
        dark+=pct*np.exp(-((np.abs(Y-d-offset)-.805)/.23)**2)
    for attr,suffix in (("texture_id","base"),("roughness_texture_id","rough")):
        spec=next(t for t in scene["textures"] if t["id"]==mat[attr])
        src=np.asarray(Image.open(root/spec["path"]).convert("RGB"),dtype="f")
        if suffix=="base":
            src+=(-34.*tar+16.*dust-10.*dark)[...,None]
            src[:,:,2]-=7.*dust
        else:
            src+=(-47.*tar+24.*dust-10.*dark)[...,None]
        name="r16_road_"+suffix
        rel="textures/"+name+".png"
        Image.fromarray(_cast(src)).save(root/rel,compress_level=1)
        scene["textures"].append(dict(spec,id=name,path=rel))
        mat[attr]=name


def finish_grain(scene,folder):
    if scene.get("r16_grain"):
        return
    root=Path(folder)
    _long_repairs(root,scene)
    for stone,ids in enumerate((
        {"r11_rongjing_asphalt":(224.,28.),"r11_hongda_asphalt":(272.,20.)},
        {"r15_a1_court":(38.4,38.4),"r15_walk_brick":(25.6,25.6),
         "r15_sidewalk":(14.4,14.4),"r15_flame_granite":(12.8,6.4),"r15_grey_band":(12.8,6.4)}
    )):
        base="r16_mineral_"+str(stone)
        for suffix,array in zip(("_mask","_nrm"),_grain(16007+stone,stone)):
            key=base+suffix
            rel="textures/"+key+".png"
            Image.fromarray(_cast(array)).convert("RGB").save(root/rel,compress_level=1)
            scene["textures"].append(dict(id=key,path=rel,srgb=False,source="generated"))
        for key,(u,v) in ids.items():
            spec=scene["materials"][key]
            spec.update(detail_id=base+"_mask",detail_normal_id=base+"_nrm",
                        detail_uv=[u/1.71,v/1.71])
    scene["r16_grain"]=True
