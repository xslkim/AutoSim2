"""Winter road finish based on P06 and S07/S09/S11. Procedural data only.

The R11 UV axes follow chainage and normalized carriageway width. Keep the
existing geometry and mineral maps. Edge film, repairs and tread polish use
separate masks so a dry shoulder stays matte even at low winter sun angles.
"""
from pathlib import Path
from collections import Counter

import numpy as np
from PIL import Image, ImageDraw

from .a1_r06_surfaces import _cast, _field
from .a1_r11_pavement import _DOMAIN, _RJ, _HD, _COVERS, _PAINT
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, INT_HONGDA_S


def _ironwork(folder, scene):
    # The caps have 24 wedges meeting at the centre. Recover the surveyed
    # mesh positions from the actual generator output, without replaying a
    # random stream shared with the placement of the leaves.
    road=next(m for m in scene["custom_meshes"] if m["id"]=="beijing_roads")
    coords=Counter()
    with (folder/road["obj_path"]).open(encoding="utf8") as f:
        for line in f:
            if not line.startswith("v "):
                continue
            _,x,y,z=line.split()
            if abs(float(z)-3.3)<.0001:
                coords[float(x)*.01,float(y)*.01]+=1
    a=np.deg2rad(RJ_BRG)
    transform=np.array([[np.sin(a),np.cos(a)],[np.cos(a),-np.sin(a)]])
    centres=[(np.array(q)-RJ_ORIGIN)@transform for q,n in coords.items() if n==24]
    return [(x,y) for x,y in centres if -8.<x<214. and abs(y)<13.85]


def _marks(w,h,main,caps,rng):
    begin,span,half=_DOMAIN[_RJ if main else _HD]
    def coord(x,y):
        return round((x-begin)*w/span),round((y+half)*h/(2*half))
    patch=Image.new("L",(w,h))
    draw=ImageDraw.Draw(patch)
    for x,y in caps:
        radius=rng.uniform(.52,.72)
        shape=rng.choice([2.1,2.8,6.])
        # A slightly rectangular cold repair around a circular cover.
        angles=np.linspace(0.,2*np.pi,46)
        xx=np.cos(angles)
        yy=np.sin(angles)
        rad=(np.abs(xx)**shape+np.abs(yy)**shape)**(-1/shape)
        rad*=radius*rng.uniform(.955,1.044,len(angles))
        path=[coord(x+a,y+b) for a,b in zip(xx*rad,yy*rad)]
        draw.polygon(path,fill=int(rng.integers(68,125)),outline=177)
        draw.ellipse((coord(x-.444,y-.444),coord(x+.444,y+.444)),fill=231)
        # A few radial lines in the reinstated shoulder.
        for side in (-1,1):
            end=coord(x+side*.41,y)
            off=rng.uniform(-.04,.04)
            for j in range(int(rng.integers(3,11))):
                tip=coord(x+side*(.51+.098*j),y+off*j+rng.uniform(-.05,.05))
                draw.line([end,tip],fill=int(rng.integers(83,156)),width=1)
                end=tip
    # Discontinuous join between the resurfaced lanes. A fine crack on
    # the outer edge and a paler filled strip can be seen along Hongda.
    edges=[(6.,141.5,10.28),(22.,143.,-10.19),(191.,214.,-4.93)] if main else [
            (21.7,135.,-7.69),(25.,142.,7.63),(-81.,-26.,-7.71),(-46.,-19.,7.66)]
    for sta,end,base in edges:
        wander=0.
        prev=coord(sta,base)
        for x in np.arange(sta,end,.123):
            wander=.94*wander+rng.normal(0,.014)
            y=base+wander+.053*np.sin(.35*x)
            pt=coord(x,y)
            if rng.random()>.072:
                draw.line([prev,pt],fill=int(rng.integers(75,180)),width=1 if main else 2)
            prev=pt
    return np.asarray(patch,dtype="f")/255.


def _layer(folder,scene,mat,field,tag,suffix,update):
    old=next(t for t in scene["textures"] if t["id"]==mat[field])
    with Image.open(folder/old["path"]) as im:
        a=np.asarray(im.convert("RGB"),dtype="f")
    update(a)
    name="r22_"+tag+"_"+suffix
    rel="textures/"+name+".png"
    Image.fromarray(_cast(a+.5)).save(folder/rel,compress_level=1)
    scene["textures"].append(dict(old,id=name,path=rel))
    mat[field]=name


def _grade(folder,scene,main,caps):
    key=_RJ if main else _HD
    tag="rongjing" if main else "hongda"
    seed=22110+int(main)
    rng=np.random.default_rng(seed)
    w,h=4096,1024 if main else 512
    start,length,half=_DOMAIN[key]
    def noise(nx,ny):
        return _field(rng,w,h,nx,ny)
    x=(np.arange(w,dtype="f")[None,:]+.5)*length/w+start
    y=(np.arange(h,dtype="f")[:,None]+.5)*half*2/h-half
    patch=_marks(w,h,main,caps,rng)
    # Buffed, flowing trajectories in the bearing of each carriageway.
    # At the intersection Hongda runs perpendicular over the visible RJ UVs.
    wander=.095*noise(21,8)+.028*noise(127,18)
    fine=noise(1627,h//2)
    cloud=noise(133,39)
    lane=abs(y+wander)
    axis=(3.28,6.13,8.98) if main else (1.85,5.53)
    polish=np.zeros_like(fine)
    stain=np.zeros_like(fine)
    delta=x-(INT_HONGDA_S if main else 0.)
    for j,d in enumerate(axis):
        offset=.792+.06*np.sin(x*.273-j)
        path=np.exp(-((np.abs(lane-d)-offset)/.29)**2)
        polish+=path*(.49+.41*np.exp(-((delta-14.)/18.)**2))
        for sign in (-1,1):
            stop=(15.6 if main else 19.6)+2.18
            for i in range(4):
                length=rng.uniform(.6,2.08)
                pt=sign*(stop+i*6.12)+rng.uniform(-.57,.57)
                dust=np.exp(-((delta+pt)/length)**2)
                where=sign*d+rng.uniform(-.24,.24)
                stain+=dust*np.exp(-((y-where)/.36)**2)
    if main:
        cross=np.exp(-(delta/9.9)**8)
        polish*=1.-.55*cross
        for d in (1.85,5.53):
            polish+=.68*cross*np.exp(-((abs(abs(delta+.45*wander)-d)-.798)/.36)**2)
    else:
        patch-=.26*np.exp(-((lane-7.43)/.129)**4)*np.clip((x-18.)/5.,0.,1.)
    stain*=np.clip(.38+.35*cloud+.17*fine,0.,1.04)
    polish*=np.clip(.96+.17*cloud+.09*fine,.38,1.16)
    # Accumulation at rail feet, shoulders and the curb drain. Suppress
    # deposits in the open junction and across the zebra approaches.
    side=np.abs(y+.19*wander)
    extent=np.clip((abs(delta)-(18.8 if main else 19.6))/1.55,0,1)
    rail=(np.exp(-((side-(10.42 if main else .28))/.214)**2)+
          .62*np.exp(-((side-(1.598 if main else 7.41))/.196)**2))
    edge=np.exp(-((side-half+.134)/.224)**2)
    silt=(.98*edge+rail*1.12)*extent*np.clip(.79+.41*cloud+.14*fine,.04,1.19)
    seam=np.clip((.182-(half-side))/.189,0.,1.)*extent
    # Tones differ by paving pass. Remain close to a neutral dry aggregate.
    oxidized=(np.clip((side-(10.4 if main else 7.52))*12.,0.,1.)*extent)
    oxidized+=.56*np.exp(-((side-(4.69 if main else 3.77))/.093)**2)*extent
    age=np.clip(noise(18,10)*.39+.19*cloud+.085*fine,-1.2,1.2)
    value=3.5*age-27.*patch-15.7*stain-4.9*polish+4.8*oxidized-22.*seam
    mat=scene["materials"][key]
    def color(a):
        for i,(cool,mud) in enumerate(((-4.6,22.),(-2.6,15.),(.4,6.))):
            a[:,:,i]=np.clip(a[:,:,i]+value+cool+mud*silt,28.,132.)
    def rough(a):
        a[:]=np.clip(a+(-29.*patch-27.*stain-13.*polish+18.*silt
                       +12.*oxidized+6.9*age+1.8*fine)[:,:,None],96.,229.)
    _layer(folder,scene,mat,"texture_id",tag,"base",color)
    _layer(folder,scene,mat,"roughness_texture_id",tag,"rough",rough)
    return len(caps)


def finish_road(scene,folder):
    if scene.get("r22_road"):
        return
    folder=Path(folder)
    caps=_ironwork(folder,scene)
    info={"rj_caps":_grade(folder,scene,True,caps),
          "hd_caps":_grade(folder,scene,False,_COVERS)}
    # Old road paint is markedly less luminous than station signs or fresh
    # guide markings. Preserve its existing UVs, chips and normal texture.
    mat=scene["materials"][_PAINT]
    mat["texture_tint_linear"]=[.849,.861,.895]
    amber=scene["materials"]["road_marking_yellow"]
    amber.update(base_color=[.649,.444,.118],roughness=.697,specular=.32)
    scene["materials"]["r05_road_fence"].update(
        base_color=[.525,.483,.352],roughness=.535,metallic=.23)
    scene["r22_road"]=info
