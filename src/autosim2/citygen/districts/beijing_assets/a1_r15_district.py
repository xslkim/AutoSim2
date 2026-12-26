"""Approach streets and winter planting, procedurally derived in road metres."""
from math import cos, sin, pi, tau
from random import Random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from .a1_r06_surfaces import _cast, _field
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point


def stagger(scene):
    """Break up the abreast trio visible just past the camera's lead vehicle."""
    from .a1_r12_traffic import _wrap
    layouts={13:161.6,30:139.4,33:151.5,12:123.0}
    props={p["id"]:p for p in scene["props"]}
    for index,s in layouts.items():
        car=scene["r06_traffic"][index]
        assert car["id"]==f"R06_Traffic_{index:02d}" and car["lane"]<0
        de,dn=_line_point((0.,0.),RJ_BRG,s-car["start_s"],0.)
        for mid in [car["id"]]+[w["id"] for w in scene["r08_wheels"] if w["car"]==car["id"]]:
            p=props[mid]["position_en_m"]
            props[mid]["position_en_m"]=[p[0]+de,p[1]+dn,p[2]]
        car.update(start_s=s,wrap_s=_wrap(s,car["lane"])[0])
    scene["r15_drive"]=True


def cypress(seed,lit):
    """Flat sprays of winter scale leaves with a curved leader and lighter tips."""
    g=Random(seed)
    k=1.08 if lit else .86
    im=Image.new('RGBA',(1024,1024),(59,79,53,0))
    pen=ImageDraw.Draw(im)
    def point(x,y,a,l):
        return x+l*sin(a),y-l*cos(a)
    def tint(t):
        return tuple(round(k*t*z) for z in (72,93,63))+(255,)
    def feather(x,y,a,span,shade):
        end=point(x,y,a,span)
        pen.line([(x,y),end],fill=tint(shade*.7),width=5)
        phase=g.uniform(-.25,.25)
        for j in range(17):
            u=j/17.
            v=1-u
            off=(1 if j%2 else -1)*g.uniform(.38,.75)*v**.36
            px,py=point(x,y,a,span*u)
            yaw=a+off+phase
            n=g.uniform(.19,.33)*span*(.36+v)
            tx,ty=point(px,py,yaw,n)
            cx,cy=point(px,py,yaw,n*.58)
            c=shade*g.uniform(.71,1.21)*(.81+.29*u)
            for d in (-1,1):
                edge=point(cx,cy,yaw+d*pi/2,g.uniform(3.6,6.5))
                pen.polygon([(px,py),edge,(tx,ty)],tint(c*(.89 if d<0 else 1.12)))
    def bough(x,y,a,length,shade):
        q=point(x,y,a,length)
        pen.line([(x,y),q],fill=(81,68,46,255),width=7)
        for n in range(16):
            t=n/16.
            px,py=point(x,y,a,t*length)
            delta=(1 if n%2==0 else -1)*g.uniform(.36,1.17)*(1.-t*.64)
            feather(px,py,a+delta,g.uniform(88.,164.)*(1.-.44*t),shade*g.uniform(.75,1.29))
    root=g.uniform(452,555),1003
    leader=g.uniform(-.08,.08)
    pen.line([root,point(*root,leader,945)],(102,79,55,255),width=13)
    for i in range(26):
        t=i/26.
        x,y=point(*root,leader,t*880)
        a=(1 if i%2 else -1)*g.uniform(.72,1.24)*(1.-t*.32)
        bough(x,y,a,(295+84*sin(t*pi)-241*t**3)*g.uniform(.86,1.13),.85+.32*t)
    return im


def add_edges(mb,tree):
    # Preserve the gates in the long perimeter walls and the Hongda parking
    # apron. The canopy on the east pavement is seen through the rail pillars.
    from .a1_r06_greenery import _point,_bed
    rng=Random(150001)
    for i,(s,r) in enumerate(((186.3,39.7),(186.7,47.8),(186.4,58.5),(186.1,67.6),
                       (186.6,88.4),(186.3,98.8),(186.5,109.),(186.2,118.),
                       (193.1,32.64),(203.4,32.58),(211.,33.2),(232.6,33.4),
                       (239.2,33.2),(247.5,32.2),(253.1,32.1),(262.2,32.2))):
        side=i<8
        angle=RJ_BRG+90 if side else RJ_BRG
        _bed(mb,s,r,rng.uniform(3.1,5.7),1.65,angle,grade=.03)
        tree(mb,f"bj:r15:east:{i}",*_point(s,r),.216,
             height=rng.uniform(8.4,13.9),canopy_radius=rng.uniform(2.65,3.39),
             style=("scholar","scholar","poplar","scholar","cypress")[i%5],
             with_pit=False,pit_bearing=angle)


def _glass_band():
    """Tempered glass and painted spandrels across the industrial park."""
    w,h=2048,512
    g=np.random.default_rng(150315)
    a=np.zeros((h,w,3),dtype='f')
    y=np.arange(h,dtype='f')[:,None]/h
    r=np.full((h,w),48,dtype='f')
    for i in range(24):
        k,l=round(i*w/24),round((i+1)*w/24)
        v=np.array([57,75,89])+g.uniform(-4,8)
        a[:,k:l]=((1.-y*.42)*v)[:,None,:]
        r[:,k:l]+=g.uniform(-7,9)
        if g.random()<.55:
            m=g.integers(35,462)
            a[:m,k:l]+=g.uniform(11,38)*np.array([1.,1.,.93])
            a[3:m:11,k:l]-=4
            a[m:m+8,k:l]*=.73
            r[:m,k:l]+=7
        if i%4==2:
            a[188:198,k+10:l-10]+=np.array([62,56,46])
        a[415:428,k:l]*=.52
        a[322:365,k+12:l-14]*=.89
        a[:15,k:l]*=.76
        a[:,k:k+3]=[45,54,60]
        a[:,k+3:k+5]=[114,122,126]
        r[:,k:k+5]=119
    a[151:157]*=.64
    a[157:162]=[102,115,121]
    noise=_field(g,w,h,83,46)
    a+=noise[:,:,None]*2.
    return _cast(a),_cast(r+noise*4.)


def finish_district(scene,folder,winter=True):
    stagger(scene)
    mats=scene["materials"]
    def register(im,key,srgb=True):
        path="textures/"+key+".png"
        im.save(Path(folder)/path,compress_level=1)
        scene["textures"].append(dict(id=key,path=path,source="generated",srgb=srgb))
        return key
    if winter:
        mats["r15_bare"]["texture_id"]=register(_winter_fan(),"r15_twigs")
        for name,seed in (("green",14424),("dark",25993)):
            m=mats["bj_leaf_masked_"+name]
            tex=register(cypress(seed,name=="green"),"r15_scale_"+name)
            m.update(texture_id=tex,texture_tint_linear=[1.08,1.,.94],roughness=.848)
    band,rough=_glass_band()
    glass=mats["bj_office_window_glass"]
    nrm=np.full((512,2048,3),128,dtype=np.uint8)
    nrm[:,:,2]=255
    nrm[:,:,0]=_cast(128+np.tile(np.linspace(-2.,2.,2048//24+1),24)[:2048])
    nrm[:,:,1]=_cast(128+np.linspace(-1.6,1.6,512))[:,None]
    glass.update(normal_texture_id=register(Image.fromarray(nrm),"r15_industry_nrm",False),
                 texture_id=register(Image.fromarray(band),"r15_industry"),
                 roughness_texture_id=register(Image.fromarray(rough).convert("RGB"),"r15_industry_rough",False),
                 uv_scale=[3./34.8,3./2.24],metallic=.314,specular=.69)


def _winter_fan():
    rng=Random(152903)
    page=Image.new("RGBA",(1024,1024),(77,64,54,0))
    brush=ImageDraw.Draw(page)
    def shoot(x,y,a,length,width,depth):
        end=a+rng.uniform(-.33,.33)
        u=x+length*.5*sin(a)
        v=y-length*.5*cos(a)
        e=u+length*.5*sin(end)
        n=v-length*.5*cos(end)
        color=rng.choice(((57,50,47,255),(99,82,71,255),(84,72,62,255)))
        brush.line([(x,y),(u,v),(e,n)],color,width=max(3,round(width)))
        if depth:
            side=rng.choice((-1,1))
            shoot(e,n,.73*end+rng.uniform(-.18,.22),length*rng.uniform(.56,.77),width*.64,depth-1)
            shoot(u,v,.64*end+side*rng.uniform(.31,.96),length*rng.uniform(.62,.85),width*.57,depth-1)
            if depth<=3 or rng.random()<.81:
                shoot(e,n,.71*end-side*rng.uniform(.46,.92),length*.52,width*.46,depth-1)
        elif rng.random()<.17:
            brush.ellipse((e-4,n-6,e+3,n+6),fill=(102,76,52,255))
    for k in (-1.,0.,1.):
        shoot(511.,1021.,k*.46,rng.uniform(246,296),20.,6)
    return page


def far_tree(mb,x,y,z,height,radius):
    """Winter distant LOD. Each shoot carries a forked twig silhouette."""
    from .a1_r06_greenery import _branch
    from .roads_streetscape import _add_leaf_sprig_card
    rng=Random(int(x*451+y*78))
    evergreen=rng.random()<.22
    base=(x,y,z)
    root=(x+rng.uniform(-.09,.09),y+rng.uniform(-.1,.1),z+height*(.24 if evergreen else .34))
    mb.add_cylinder(x,y,z,.138,.112,1.27,"r10_lime",segments=6,cap_top=False)
    _branch(mb,(x,y,z+1.22),root,.114,.09,5)
    phase=rng.uniform(0,tau)
    if evergreen:
        _branch(mb,root,(x,y,z+.93*height),.091,.042)
        for j in range(44):
            t=j/44
            a=phase+j*2.401
            l=(1.-t*.83)*radius*rng.uniform(.88,1.4)
            tilt=.21+t*.61
            _add_leaf_sprig_card(mb,x+cos(a)*l*.43,y+sin(a)*l*.43,
                                 root[2]+height*.66*t,a,tilt,l*1.25,l*1.77,.38,
                                 "bj_leaf_masked_dark" if j%4 else "bj_leaf_masked_green")
        return
    for j in range(7):
        a=phase+2.4*j
        h=height*rng.uniform(.145,.31)
        r=radius*rng.uniform(.17,.53)
        tip=(root[0]+r*cos(a),root[1]+r*sin(a),root[2]+h)
        _branch(mb,root,tip,.061,.042,4)
        for sign in (-1,1):
            b=a+sign*rng.uniform(.11,.64)
            tilt=rng.uniform(.74,1.43)
            length=(height*.956-tip[2]+z)*rng.uniform(.79,1.15)
            extension=min(length*.47*cos(tilt),radius*.55)
            _add_leaf_sprig_card(mb,tip[0]+cos(b)*extension,tip[1]+sin(b)*extension,
                                 tip[2]+length*.46*sin(tilt),
                                 b,tilt,min(1.77*radius,.8*length),length,.27,"r15_bare")
