"""Dormant avenue trees for the Rongjing pilot. Coordinates are ENU metres.

Keep every mapped root and evergreen. Grow the woody crowns as tapered
three-dimensional branches, with fewer and thicker small shoots at distance.
"""
from __future__ import annotations

from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r09_trees import (
    _quality, _shift, _wood, _cross, _unit, add_street_tree as _summer,
    finish_trees as _bind_bark,
)
from .roads_streetscape import (
    RJ_BRG, RJ_ORIGIN, _along_s, _signed_right_offset, _stable_seed, _line_point,
)


def finish_trees(scene, folder):
    """Register materials before the common scene finalizer enumerates the slots."""
    _bind_bark(scene,folder)
    mats=scene["materials"]
    rng=np.random.default_rng(10731)

    def noise(w,h):
        f=rng.standard_normal((h,w)).astype(np.float32)
        return np.array(Image.fromarray(f).resize((512,512),Image.Resampling.BICUBIC))

    def register(key,base,colour,field,scale):
        pix=np.clip(np.asarray(colour)+field[:,:,None],0,255).astype("uint8")
        rel="textures/"+key+".png"
        Image.fromarray(pix).save(Path(folder)/rel,compress_level=2)
        scene["textures"].append(dict(id=key,path=rel,srgb=True,source="generated"))
        mats[key]=dict(mats[base],texture_id=key,texture_tint_linear=[1.,1.,1.],
                       uv_scale=[scale,scale],roughness=.92,specular=.15,
                       roughness_texture_id=None,source="generated")

    # Broken vertical ridges expose the older bark under the lime wash.
    # The relief remains the CC0 trunk normal, independent of pigment.
    ridges=noise(141,19)+.69*noise(48,23)+.44*noise(284,110)
    chips=np.maximum(0,-ridges-1.18)
    register("r10_lime","r09_bark",(193,194,187),
             8*noise(25,9)+8*ridges+5*noise(512,512)-74*chips,1.22)
    gravel=8*noise(28,28)+4*noise(9,9)+6*noise(146,146)+12*noise(512,512)
    u,v=np.meshgrid(np.linspace(-1,1,512),np.linspace(-1,1,512))
    # Contact darkening only within a few centimetres of the root and kerb.
    contact=29*np.exp(-5.6*(u*u+v*v))+17*np.maximum(abs(u),abs(v))**20
    register("r10_soil","tree_bark",(130,124,111),gravel-contact,1.)


def _tree_pit(mb,x,y,z,az):
    # Flush square kerb with an exposed soil bed. The parent sidewalk is
    # continuous, so the inset is relative to the stone lip, not below grade.
    mb.add_box(x,y,z-.038,1.222,1.222,.045,"r10_soil",bearing_deg=az,uv_scale_m=1.22)
    for d in (-1,1):
        for s,r,l,w in ((d*.645,0,.08,1.37),(0,d*.645,1.21,.08)):
            mb.add_box(*_line_point((x,y),az,s,r),z-.04,l,w,.067,
                       "curb_granite",bearing_deg=az)


def _trunk(mb,root,fork,h,radius,a,lean,leaders,q,rng):
    # The lower trunk is nearly upright. The old pruning bend is above the
    # whitewash, before several unequal scaffolds diverge at different heights.
    wash=rng.uniform(.99,1.19)
    knee=fork*rng.uniform(.60,.77)
    trunk=[_shift(root,a,off,height) for height,off in (
        (-.036,0),(.107,.008),(.34,.019),(wash,.032),(knee,.002))]
    widths=[1.52,1.27,1.07,1.,1.02]
    for i in range(leaders):
        t=i/(leaders-1)
        z=fork+t*(h-fork)*.46
        reach=lean*(.66+.43*t)
        point=_shift(root,a,reach,z)
        trunk.append(_shift(point,a+1.57,.077*sin(i*1.68+a),0))
        widths.append(.95-.65*t)
    sides=(7,10,13)[q]
    old=len(mb._faces_by_mat.get("r09_bark",()))
    _wood(mb,trunk,[r*radius for r in widths],sides,rng.random(),True)
    # Use adjacent rings of the same mesh, without overlapping two coincident
    # cylinders. Keep the dirt-stained flare and the buttresses exposed.
    bark=mb._faces_by_mat["r09_bark"]
    band=sides*2*(2 if sides>=8 else 1)
    lo=old+band
    hi=old+3*band
    mb._faces_by_mat.setdefault("r10_lime",[]).extend(bark[lo:hi])
    del bark[lo:hi]
    if q:
        for i in range(3+q):
            a1=a+i*2.40
            _wood(mb,[_shift(root,a1,.051,.27),_shift(root,a1,radius*1.11,.077),
                      _shift(root,a1,rng.uniform(.28,.455),-.008)],
                  [radius*.42,radius*.40,.028],5,rng.random())
        # Old pruned stems leave short collars where the trunk changes course.
        for j in range(q):
            angle=a+2.9-j*1.7
            node=trunk[4+j]
            out=_shift(node,angle,radius*1.22,.079)
            tip=_shift(out,angle,.007,.006)
            _wood(mb,[node,_shift(node,angle,radius*.93,.055),out,tip],
                  [.060,.048,.035,.003],7,rng.random())
    return trunk[5:]


def _terminal(mb,base,tip,r):
    """A final taper. Oval or flat cards would vanish when seen edge-on."""
    axis=_unit(tuple(y-x for x,y in zip(base,tip)))
    arm=_unit(_cross(axis,(0.,1.,0.) if abs(axis[1])<.85 else (1.,0.,0.)))
    side=_cross(axis,arm)
    rim=[tuple(base[j]+r*(arm[j]*u+side[j]*v) for j in range(3))
         for u,v in ((1.,0.),(-.5,.866),(-.5,-.866))]
    for i in range(3):
        mb.add_triangle(rim[i-1],rim[i],tip,"r09_bark",uv_scale_m=1.8)


def _fan(mb,start,a,extent,up,q,rng,pendant):
    """Grow small shoots from alternate nodes, including short dormant spurs."""
    u=rng.uniform
    minimum=(.012,.0086,.0056)[q]
    bend=u(-.42,.42)
    mid=_shift(start,a+bend,.51*extent,.44*up)
    end=_shift(start,a,extent,up)
    _wood(mb,[start,mid,end],[minimum*1.84,minimum*1.39,minimum],(3,3,4)[q],rng.random())
    count=(3,3,4)[q]
    for i in range(count):
        origin=mid if i==0 else end
        # A strong continuing shoot, a crossing side fork and shorter spurs.
        az=a+(-1. if i%2 else 1.)*u(.26,1.08)*(1.4 if i>=2 else 1.)
        size=u(.34,.63) if i<2 else u(.21,.39)
        tilt=u(.40,1.27) if not pendant else u(-.92,.61)
        span=size*cos(tilt)
        rise=size*sin(tilt)
        tip=_shift(origin,az,span,rise)
        if not q:
            _terminal(mb,origin,tip,minimum*1.21)
            continue
        node=_shift(origin,az+u(-.31,.31),.58*span,rise*.49)
        _wood(mb,[origin,node],[minimum*1.39,minimum*.83],3,rng.random())
        _terminal(mb,node,tip,minimum*.86)
        if q==2 or rng.random()<.43:
            _terminal(mb,node,_shift(node,az+u(.67,1.62),u(.072,.19),
                      u(.087,.226)*(-1 if pendant else 1)),minimum*.73)
        if q==2 and i==1 and rng.random()<.24:
            # A few dried pods survive on short dangling stalks.
            pod=_shift(node,az,.034,-.072)
            _terminal(mb,node,pod,.0041)
            mb._add_ellipsoid(*pod,.013,.014,.017,"dark_wood",3,4)


def _leader(mb,root,a,t,run,rise,rad,q,rng,ascending):
    """One tapered leader with staggered side branches and an open interior."""
    u=rng.uniform
    twist=u(-.37,.37)
    lateral=(4,4,5)[q]
    points=[root]
    widths=[rad]
    for i in range(1,lateral+2):
        f=i/(lateral+1)
        az=a+(1-f)*twist+.077*sin(f*10+a)
        points.append(_shift(root,az,run*f**.89,rise*(.86*f+.14*f*f)))
        widths.append(rad*(1-.81*f))
    _wood(mb,points,widths,(5,6,8)[q],rng.random())
    # Tiered branching: the oldest low laterals bend sideways, new extension
    # shoots remain upright. None of the outer endpoints are connected back.
    hand=rng.choice((-1.,1.))
    for j in range(lateral):
        p=points[2+j]
        f=(j+1)/lateral
        az=a+hand*(-1)**j*u(.46,1.25)*(1-.34*f)
        level=ascending or t>.68 or f>.71
        reach=u(.33,.75) if level else u(.65,1.12)
        dz=u(.61,1.20) if level else u(.10,.74)
        bend=u(-.41,.41)
        first=_shift(p,az+bend,reach*.36,dz*.33)
        center=_shift(p,az-.23*bend,reach*.71,dz*.56)
        end=_shift(p,az,reach,dz)
        size=max(.021,min(rad*.53,widths[j+2]*.91))
        _wood(mb,[p,first,center,end],[size,.82*size,.61*size,.39*size],
              (4,5,5)[q],rng.random())
        for k in range((3,4,4)[q]):
            base=(center,end,first,end)[k]
            direction=az+(-1)**k*u(.24,1.28)
            pendant=not level and k==0 and rng.random()<.55
            rise2=u(.19,.68) if not pendant else u(-.19,.15)
            extent=u(.17,.41) if level else u(.25,.54)
            _fan(mb,base,direction,extent,rise2,q,rng,pendant)


def add_street_tree(mb: MeshBuilder, tree_id: str, cx: float, cy: float, z0: float,
                    height=8.4, canopy_radius=2.6, style="scholar", with_pit=True,
                    pit_bearing=RJ_BRG):
    """R09-compatible replacement. Retain evergreens and all original pit centres."""
    mall=tree_id.startswith("bj:a1:r05:mall:")
    if style=="cypress" or (mall and float(tree_id.split(":")[-1]) in
                            (105.,101.9,96.8,87.6,103.8)):
        _summer(mb,tree_id,cx,cy,z0,height,canopy_radius,style,with_pit,pit_bearing)
        return
    if with_pit:
        _tree_pit(mb,cx,cy,z0,pit_bearing)
    s=_along_s((cx,cy),RJ_ORIGIN,RJ_BRG)
    r=_signed_right_offset((cx,cy),RJ_ORIGIN,RJ_BRG)
    q=2 if tree_id=="bj:hongda:tree_sw:s-84" else _quality(tree_id,s,r)
    rng=Random(_stable_seed(tree_id+":winter"))
    u=rng.uniform
    # The commercial frontage has narrower, more upright crowns. The
    # Hongda avenue has older, more spreading and bent scaffolds.
    avenue=tree_id.startswith("bj:rongjing:")
    upright=style=="poplar" or (avenue and 10<s<95)
    h=height*(u(1.14,1.26) if upright and r>0 else u(.96,1.06))
    if tree_id.endswith("tree_sw:s28"):
        h=min(h,7.16)
    w=canopy_radius*(.73 if upright else 1.)
    if 83<s<107 and -22<r<-14:
        w=min(w,1.58)
    if mall:
        w=min(w,1.74)
    fork=max(2.52,min(3.52,h*u(.284,.354)))
    radius=max(.111,min(.193,h*u(.014,.019) if upright else h*u(.019,.023)))
    lean=u(.116,.319) if upright else u(.31,.637)
    phase=u(0,tau)
    leaders=(4,5,6)[q]+rng.randint(0,1)
    nodes=_trunk(mb,(cx,cy,z0),fork,h,radius,phase,lean,leaders,q,rng)
    for i,root in enumerate(nodes):
        t=i/(leaders-1)
        a=phase+2.39996*i+u(-.31,.31)
        span=w*u(.423,.697)*(1-.84*t**3)
        crown=h-fork
        level=.49+.34*t+u(-.065,.045)
        if upright:
            level+=.064
        rise=max(.92,z0+fork+crown*level-root[2]-.79)
        rad=radius*(.52-.24*t)*u(.89,1.09)
        _leader(mb,root,a,t,span,rise,rad,q,rng,upright)
