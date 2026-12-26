"""R09 avenue trees in ENU metres, with fixed, deterministic detail by parcel."""
from __future__ import annotations

from math import cos, sin, sqrt, tau
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import add_street_tree as _previous
from .a1_r09_foliage import finish_trees
from .roads_streetscape import (
    RJ_BRG, RJ_ORIGIN, _add_tree_pit, _along_s, _signed_right_offset, _stable_seed,
)

__all__ = ["add_street_tree", "finish_trees"]


def _unit(p):
    x,y,z=p
    d=sqrt(x*x+y*y+z*z)
    return (x/d,y/d,z/d)


def _cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def _shift(p,a,r,h):
    return p[0]+r*cos(a),p[1]+r*sin(a),p[2]+h


def _wood(mb, pts, radii, sides, phase, rough=False):
    """Transport a transverse ring along the axis. The PBR tile spans 1.80 m."""
    # Interpolate main stems through their actual branching knots. The small
    # twigs are deliberately left polygonal and thin enough for the silhouette.
    smooth = sides>=8
    step=tau*max(.012,radii[0] if not rough else radii[2])/(1.8*sides)
    if smooth:
        curved, taper = [], []
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            p,q=pts[max(i-1,0)],pts[min(i+2,len(pts)-1)]
            curved.extend((a,tuple((9*(y+z)-x-w)/16 for x,y,z,w in zip(p,a,b,q))))
            taper.extend((radii[i],(radii[i]+radii[i+1])*.5))
        pts=curved+[pts[-1]]
        radii=taper+[radii[-1]]
    basis = None
    prev = None
    prev_n = None
    v = 0.
    for j, ((x,y,z),radius) in enumerate(zip(pts,radii)):
        before,after=pts[max(j-1,0)],pts[min(j+1,len(pts)-1)]
        axis=_unit(tuple(b-a for a,b in zip(before,after)))
        if basis is None:
            basis=(1.,0.,0.) if abs(axis[0])<.87 else (0.,1.,0.)
        left=_unit(_cross(axis,basis))
        basis=_cross(left,axis)
        ring=[]
        normals=[]
        for i in range(sides):
            a=i*tau/sides
            swell=1+.079*sin(a*5+phase*8)+.034*cos(a*3+j*.7) if rough else 1.
            r=radius*swell
            u,w=r*cos(a),r*sin(a)
            ring.append((x+u*basis[0]+w*left[0],
                         y+u*basis[1]+w*left[1],
                         z+u*basis[2]+w*left[2]))
            if smooth:
                normals.append(mb._add_vn(tuple(cos(a)*b+sin(a)*l for b,l in zip(basis,left))))
        if prev is not None:
            v1=v+sqrt(sum((a-b)**2 for a,b in zip(before,(x,y,z))))/1.8
            for i in range(sides):
                k=(i+1)%sides
                u=phase+i*step
                mb.add_quad(prev[i],prev[k],ring[k],ring[i],"r09_bark",
                            uvs=((u,v),(u+step,v),(u+step,v1),(u,v1)))
                if smooth:
                    # MeshBuilder uses independent OBJ indices for UVs and
                    # normals. Keep the UV seam while smoothing around it.
                    faces=mb._faces_by_mat["r09_bark"]
                    for f,ns in ((-2,(prev_n[i],prev_n[k],normals[k])),
                                 (-1,(prev_n[i],normals[k],normals[i]))):
                        faces[f]=tuple((vtx,tex,n) for (vtx,tex,_),n in zip(faces[f],ns))
            v=v1
        prev,prev_n=ring,normals


def _shoot(mb, rng, root, a, tilt, scale, yellow):
    """Two bent planes per shoot, attachment at the bottom centre of its cell."""
    x,y,z=root
    c,s=cos(a),sin(a)
    rise,run=sin(tilt),cos(tilt)
    dx,dy,dz=c*run*scale,s*run*scale,rise*scale
    half=scale*rng.uniform(.33,.5)
    fold=half*rng.uniform(.14,.38)
    roll=half*rng.uniform(-.5,.5)
    base=(x-.052*dx,y-.052*dy,z-.052*dz)
    tip=(x+.948*dx,y+.948*dy,z+.948*dz)

    def wing(o,d):
        drop=fold+d*roll
        return (o[0]-d*s*half+c*rise*drop,o[1]+d*c*half+s*rise*drop,o[2]-run*drop)

    # U increases to the right when looking down the shoot from above.
    # The cells have padding on each side. OBJ V grows from the page bottom.
    u=rng.randrange(4)*.25
    v=0. if rng.random()<yellow else .5
    m=u+.125
    mb.add_quad(base,wing(base,-1),wing(tip,-1),tip,"r09_leaf",
                uvs=((m,v),(u+.25,v),(u+.25,v+.5),(m,v+.5)))
    mb.add_quad(wing(base,1),base,tip,wing(tip,1),"r09_leaf",
                uvs=((u,v),(m,v),(m,v+.5),(u,v+.5)))


def _quality(tree_id, s, r):
    if tree_id in {"bj:rongjing:tree_se:s74","bj:rongjing:tree_se:s62",
                   "bj:rongjing:tree_se:s48","bj:rongjing:tree_se:s34",
                   "bj:hongda:tree_sw:s28","bj:hongda:tree_sw:s42"}:
        return 2
    if -26<s<230 and -61<r<122:
        return 1
    return 0


def add_street_tree(mb: MeshBuilder, tree_id: str, cx: float, cy: float, z0: float,
                    height=8.4, canopy_radius=2.6, style="scholar", with_pit=True,
                    pit_bearing=RJ_BRG):
    """Preserve the mapped bases and existing conifers. Vary broadleaf habit by ID."""
    mall=tree_id.startswith("bj:a1:r05:mall:")
    if style=="cypress" or (mall and float(tree_id.split(":")[-1]) in
                            (105.,101.9,96.8,87.6,103.8)):
        _previous(mb,tree_id,cx,cy,z0,height,canopy_radius,style,with_pit,pit_bearing)
        return
    if with_pit:
        _add_tree_pit(mb,cx,cy,z0,pit_bearing)
    s=_along_s((cx,cy),RJ_ORIGIN,RJ_BRG)
    r=_signed_right_offset((cx,cy),RJ_ORIGIN,RJ_BRG)
    q=_quality(tree_id,s,r)
    rng=Random(_stable_seed(tree_id+":r09"))
    uniform=rng.uniform
    phase=uniform(0,tau)
    upright=style=="poplar"
    h=height*uniform(.94,1.04)
    w=canopy_radius*uniform(.92,1.085)*(.78 if upright else 1.)
    # Clearance at the west stairs and lift of the independent footbridge.
    if 83<s<107 and -22<r<-14:
        w=min(w,1.84)
    if tree_id.startswith("bj:hongda:tree_sw:"):
        w=min(w,2.44)
    if tree_id=="bj:hongda:tree_sw:s28":
        # Keep the end of the station's high sign clear on the Hongda approach.
        h*=.90
    if mall:
        w=min(w,1.87)
    fork=max(2.53,h*uniform(.315,.391))
    radius=min(.203,max(.111,h*uniform(.016,.021)))
    lean=uniform(.1,.35)
    origin=(cx,cy,z0-.035)
    stem=[origin,_shift(origin,phase,.024,.26),_shift(origin,phase,lean*.58,1.35)]
    sizes=[radius*1.58,radius*1.08,radius]
    leaders=(4,5,6)[q]
    for j in range(leaders):
        t=j/(leaders-1)
        z=fork+(h-fork)*(.57*t)
        p=_shift(origin,phase,lean*(.78+1.3*t),z)
        stem.append(_shift(p,phase+1.43,.11*sin(j*2.11+phase),0))
        sizes.append(radius*(.96-.75*t))
    _wood(mb,stem,sizes,(7,9,12)[q],rng.random(),True)
    if q:
        # Fluted buttresses disappear into the soil within the 1.32 m tree pit.
        for k in range(4+q):
            a=phase+k*2.4
            _wood(mb,[_shift(origin,a,.02,.45),_shift(origin,a,radius*1.3,.095),
                      _shift(origin,a,uniform(.31,.48),.015)],
                  [radius*.49,radius*.45,.028],5,rng.random())

    # Lighter tips occur in clusters on individual trees. Vary the proportion,
    # retaining a predominantly green avenue with a few olive patches.
    yellow=uniform(.035,.23) if rng.random()>.17 else uniform(.33,.65)
    span=(1.37,.924,.689)[q]*max(.78,min(1.18,w/2.54))
    for j in range(leaders):
        t=j/(leaders-1)
        a=phase+j*2.4+uniform(-.25,.25)
        base=stem[3+j]
        run=w*uniform(.52,.76)*(1-.76*t**3)
        top=z0+fork+(h-fork)*(.43+.42*t+uniform(-.045,.048))
        rise=top-base[2]
        angle=uniform(-.33,.33)
        knuckle=_shift(base,a+angle,run*.32,rise*.4)
        elbow=_shift(base,a-angle*.4,run*.73,rise*.68)
        tip=_shift(base,a,run,rise)
        rad=radius*(.52-.29*t)
        _wood(mb,[base,knuckle,elbow,tip],[rad,.81*rad,.56*rad,.27*rad],
              (4,6,8)[q],rng.random())
        for k in range((2,3,4)[q]):
            root=(elbow,tip,knuckle,tip)[k]
            b=a+(1 if k%2==0 else -1)*uniform(.62,1.48)
            length=w*uniform(.20,.42)
            dz=uniform(.20,.66) if not upright else uniform(.49,.89)
            mid=_shift(root,b+.26,length*.43,dz*.65)
            end=_shift(root,b,length,dz)
            _wood(mb,[root,mid,end],[rad*.44,rad*.27,.008],(4,5,5)[q],rng.random())
            ochre=yellow+uniform(-.065,.091)
            for m in range((2,3,4)[q]):
                start=mid if m==0 else end
                a1=b+2.4*m+uniform(-.44,.44)
                terminal=_shift(start,a1,uniform(.18,.42),uniform(-.16,.44))
                if q==2:
                    joint=_shift(start,a1-.32,.145,.11)
                    _wood(mb,[start,joint,terminal],[.013,.008,.003],4,rng.random())
                elif q:
                    _wood(mb,[start,terminal],[.012,.004],4,rng.random())
                else:
                    terminal=start
                for i in range((6,7,8)[q]):
                    anchor=terminal
                    if q==2 and i in (1,4):
                        anchor=joint
                    elif q==1 and i==1:
                        anchor=start
                    azimuth=a1+i*2.39996+uniform(-.40,.40)
                    pitch=uniform(-.49,1.13)+(.21 if upright else 0.)
                    size=span*uniform(.71,1.24)
                    _shoot(mb,rng,anchor,azimuth,pitch,size,ochre+.075*t)
        # Shorter sprays closer to the leader break up the empty central shaft
        # without adding another dense shell to the outside of the crown.
        if q and j:
            extra=Random(_stable_seed(f"{tree_id}:tip:{j}"))
            a2=a+extra.choice((-1,1))*1.38
            spur=_shift(knuckle,a2,extra.uniform(.34,.63),extra.uniform(.31,.68))
            _wood(mb,[knuckle,spur],[rad*.42,.005],5,extra.random())
            for k in range(7+2*q):
                _shoot(mb,extra,spur,a2+k*2.4,extra.uniform(-.45,1.13),
                       span*extra.uniform(.51,.86),yellow)
