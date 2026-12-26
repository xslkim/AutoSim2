"""Solid winter shoots on selected existing trees. No new pits or billboards.

Recreate the source wood in memory only to locate the old pruning heads and
the irregular stem profile. All new geometry is a single, separate actor.
"""
from math import atan2, cos, pi, radians, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r21_street_trees as avenue
from .a1_r06_greenery import _point
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal, add_street_tree
from .roads_streetscape import RJ_BRG, HD_BRG, _stable_seed


_ID = "R29_WinterShoots"


def _selected():
    # (name, origin, street bearing, side, typical run, active heads, band)
    # At 94 the original branches are tight against the R23 stair stringer.
    for s, run, count, band in ((24,3.94,12,True),(38,3.58,10,False),(94,1.46,0,True)):
        name = f"bj:rongjing:tree_nw:s{s}"
        rng = Random(_stable_seed(name))
        poplar = rng.random()<.30
        h = rng.uniform(8.8,11.2) if poplar else rng.uniform(7.2,9.8)
        r = rng.uniform(2,2.5) if poplar else rng.uniform(2.5,3.3)
        xy = _point(s,-16.25)
        m = MeshBuilder()
        add_street_tree(m,name,*xy,.16,h,r,"poplar" if poplar else "scholar",False)
        yield m,xy,RJ_BRG,-1,run,count,band
    # SideCourt: this is the original small deciduous tree by the side door.
    xy = _point(101.7,49.65)
    m = MeshBuilder()
    add_street_tree(m,"bj:a1:r05:mall:101.7",*xy,.16,5.4+101.7%2.65,1.94+49.65%.62,
                    "scholar",False)
    yield m,xy,RJ_BRG,1,1.67,5,False
    pits = {p.xy:p for p in avenue._pits()}
    for xy,side,run,count,band in (
            (_point(34.,16.25),1,3.09,11,False),
            (_point(48.,16.25),1,3.83,9,True),
            (_point(52.,-16.25),-1,3.55,6,False),
            (_point(80.,-16.25),-1,2.51,4,False),
            (avenue.street_edge(-84.,1.,1.42),1,4.94,15,True),
            (avenue.street_edge(-70.,1.,1.42),1,3.67,10,False),
            (avenue.street_edge(-64.5,-1.,1.39),-1,3.86,11,True),
            (avenue.street_edge(-39.,-1.,1.39),-1,3.28,6,False)):
        pit = pits[xy]
        m = MeshBuilder()
        avenue._stem(m, Random(_stable_seed(f"r21:{pit.xy}")), pit)
        avenue._clearance(m,0,pit)
        yield m,xy,pit.bearing,side,run,count,band


def _section(tris,z):
    """Intersect the real bark triangles with a plane through the trunk."""
    a,b = tris,np.roll(tris,-1,axis=1)
    keep = (a[:,:,2]<=z)&(b[:,:,2]>z)
    a,b = a[keep],b[keep]
    d = b-a
    pts = a+d*((z-a[:,2])/d[:,2])[:,None]
    centre = pts[:,:2].mean(0)
    x,y = (pts[:,:2]-centre).T
    angles = np.arctan2(y,x)
    radii = np.hypot(x,y)
    if len(pts)<8 or radii.max()>.32:
        raise ValueError("Not a single trunk cross section")

    def point(a,d=0.):
        r = np.interp(a,angles,radii,period=tau)+d
        return (centre[0]+r*cos(a),centre[1]+r*sin(a),z)
    return point


def _collar(mb,tris,az,band,rng):
    # Pruning callus. Roll the weathered lip toward a recessed, oval scar.
    h = rng.uniform(1.78,1.92)
    w = rng.uniform(.045,.075)
    rings = []
    for k,(radius,depth) in enumerate(((1.21,-.022),(1.,.019),(.77,.031),(.58,.009),(.07,.006))):
        ring=[]
        for j in range(12):
            a = j*tau/12.
            v = radius*(1.+.084*sin(3*a+.5))
            z = h+w*1.57*v*sin(a)
            ring.append(_section(tris,z)(az+w*6.4*v*cos(a),depth))
        rings.append(ring)
        if k:
            mat=("r09_bark","r09_bark","dark_wood","r29_scar")[k-1]
            for i in range(12):
                mb.add_quad(rings[-2][i-1],rings[-2][i],ring[i],ring[i-1],mat)
    if not band:
        return
    # A single faded woven pest trap, with a folded lap and a slim buckle.
    h=rng.uniform(1.405,1.51)
    strips=[]
    for k,(rise,off) in enumerate(((0.,-.005),(.004,.011),(.014,.008),(.087,.008),
                                  (.092,.012),(.096,-.005))):
        ring=[]
        for j in range(24):
            a = j*tau/24.
            ring.append(_section(tris,h+rise+.012*cos(2*a+.31))(a,off))
        strips.append(ring)
        if k:
            for j in range(24):
                mb.add_quad(strips[-2][j-1],strips[-2][j],ring[j],ring[j-1],
                            "r29_wrap" if k==3 else "dark_wood")
    for lo,hi,mat,offset in ((.009,.09,"r29_wrap",.015),(.042,.063,"r12_satin",.022)):
        for j in range(3):
            a=az-.19+.13*j
            mb.add_quad(*[_section(tris,h+t)(theta,offset) for theta,t in
                          ((a,lo),(a+.13,lo),(a+.13,hi),(a,hi))],mat)


def _twigs(mb,start,a,pitch,length,down,rng):
    """One secondary spray. Forks emerge from alternating buds on real wood."""
    u = rng.uniform
    pts=[start]
    bend=u(-.5,.5)
    for j in range(1,4):
        t=j/3.
        p=pitch+t*(-.54 if down else .29)
        pts.append(_shift(pts[-1],a+bend*t+u(-.14,.14),cos(p)*length/3.,sin(p)*length/3.))
    _wood(mb,pts,[.019,.015,.011,.0065],3,rng.random())
    hand=rng.choice((-1,1))
    for k in range(4):
        origin=pts[(1,2,3,3)[k]]
        b=a+hand*(-1)**k*u(.38,1.03)
        p=u(-1.45,-.28) if down else u(.23,1.39)
        span=u(.26,.67)*length
        d=_shift(origin,b,.54*span*cos(p),.54*span*sin(p))
        e=_shift(d,b+u(-.36,.36),.46*span*cos(p),.46*span*sin(p))
        _wood(mb,[origin,d],[.009,.0061],3,rng.random())
        _terminal(mb,d,e,.0066)
        _terminal(mb,d,_shift(d,b+u(.54,1.52),u(.071,.239),
                              u(.054,.267)*(-1 if down else 1)),.0054)
        if down and k==3 and u(0,1)<.3:
            pod=_shift(e,b,.014,-.133)
            _terminal(mb,e,pod,.0038)
            for j in range(2):
                avenue._leaf(mb,rng,pod,b+j*2.76,u(.073,.116),True)


def _head(mb,start,az,length,rise,pendant,rng):
    """A winding extension and off-axis, successively finer shoots."""
    u=rng.uniform
    bend=u(-.61,.61)
    droop=u(.39,.67) if pendant else u(-.38,.16)
    points=[start]
    for j in range(1,6):
        t=j/5
        a=az+bend*(1.-t)+.088*sin(t*13+az)
        points.append(_shift(start,a,length*t,rise*t+droop*sin(pi*t)))
    _wood(mb,points,[.038,.031,.025,.018,.014,.009],5,rng.random())
    for i,j in enumerate((2,3,5,5)):
        down = pendant and i!=2
        a=az+(-1)**i*u(.37,1.42) if j<5 or i==3 else az+u(-.31,.21)
        pitch=u(-.58,.13) if down else u(.42,1.19)
        _twigs(mb,points[j],a,pitch,u(.62,1.09),down,rng)


def _extend(mb,old,xy,bearing,side,run,count,band):
    rng=Random(_stable_seed(f"canopy:{xy}"))
    faces=np.array(old._faces_by_mat["r09_bark"])[:,:,0]-1
    tris=np.array(old._verts)[faces]
    ctr=tris.mean(1)
    trunk=tris[ctr[:,2]<2.95]
    yaw=radians(90.-bearing)
    _collar(mb,trunk,yaw+side*2.37,band,rng)
    if not count:
        return
    edge=np.linalg.norm(tris-np.roll(tris,1,axis=1),axis=2)
    dist=np.linalg.norm(ctr[:,:2]-xy,axis=1)
    # Only start on branches of substantial diameter; no hanging geometry.
    usable=(dist<2.34)&(ctr[:,2]>3.62)&(edge.min(1)>.025)&(edge.max(1)>.115)
    # At -70 m the Flyover camera sees the blue letters through the lower fork.
    above_name = xy==avenue.street_edge(-70.,1.,1.42)
    if above_name:
        usable &= ctr[:,2]>5.62
    knots=ctr[usable]
    if len(knots)<count:
        raise ValueError("Insufficient crown nodes")
    initial=len(mb._verts)
    h=ctr[:,2].max()
    phase=rng.uniform(0,tau)
    joins=[]
    for j in range(count):
        az=phase+j*2.39996+rng.uniform(-.38,.43)
        low=j%4==0
        z=(4.94 if low else rng.uniform(.53,.79)*h)
        goal=np.asarray(_shift((*xy,z),az,rng.uniform(.65,1.44),0.))
        start=knots[np.argmin(np.sum((knots-goal)**2,axis=1))]
        reach=run*rng.uniform(.62,1.)-.61
        target=np.array(_shift((*xy,0.),az,reach,0.))
        delta=target[:2]-start[:2]
        length=max(.51,np.linalg.norm(delta))
        direction=atan2(delta[1],delta[0])
        fall=low and start[2]>4.42 and not above_name
        rise=rng.uniform(.23,.85) if fall else max(.92,(h-start[2])*rng.uniform(.41,.94))
        joins.append((len(mb._verts)-initial,start))
        _head(mb,start,direction,length,rise,fall,rng)
    # Deform whole attached runs continuously, raising branches over lanes,
    # narrowing beside the rail deck, stairs and the shop glazing.
    xyz=np.array(mb._verts[initial:])
    raw=xyz.copy()
    along=np.array([cos(yaw),sin(yaw)])
    across=side*np.array([sin(yaw),-cos(yaw)])
    a=(xyz[:,:2]-xy)@along
    d=(xyz[:,:2]-xy)@across
    back=1.87 if bearing==HD_BRG and side>0 else min(3.32,run+.3)
    if xy==_point(48.,16.25):
        back=2.11
    for vec,offset,negative,positive in (
        (along,a,2.65 if xy==avenue.street_edge(-84.,1.,1.42) else run+.2,run+.24),
        (across,d,run+.16,back)):
        cap=np.where(offset<0,negative,positive)
        u=np.maximum(0.,abs(offset)-.66*cap)
        xyz[:,:2]-=(np.sign(offset)*(u-.34*cap*np.tanh(u/(.34*cap))))[:,None]*vec
    clearance=np.clip((-d-.79)/1.25,0.,1.)
    xyz[:,2]+=clearance*np.maximum(0.,5.24-xyz[:,2])
    # Leave every junction embedded at the original bark, even on the most
    # strongly foreshortened crown. Ease out over the first internodes.
    for j,(i,start) in enumerate(joins):
        end=joins[j+1][0] if j+1<len(joins) else len(xyz)
        p=raw[i:end]
        blend=np.clip((np.linalg.norm(p-start,axis=1)-.048)/.52,0.,1.)
        xyz[i:end]=p+(xyz[i:end]-p)*blend[:,None]
    mb._verts[initial:]=list(map(tuple,xyz.tolist()))


def finish_canopy(scene,folder):
    if not scene.get("r21_trees") or any(m["id"]==_ID for m in scene["custom_meshes"]):
        return
    mb=MeshBuilder(_ID)
    for args in _selected():
        _extend(mb,*args)
    m=scene["materials"]
    m["r29_wrap"]=dict(m["r17_old_stem"],base_color=[.353,.376,.274],roughness=.92)
    m["r29_scar"]=dict(m["dark_wood"],base_color=[.109,.079,.061],roughness=.94)
    if set(mb.materials_used)-m.keys():
        raise ValueError("Canopy requires the winter wood palette")
    path="meshes/"+_ID+".obj"
    mb.export_obj(Path(folder)/path)
    scene["custom_meshes"].append(dict(id=_ID,category="vegetation",obj_path=path,
                                      materials=mb.materials_used,source="generated"))
    src=next(x for x in scene["vegetation"] if x.get("mesh_id")=="R21_Avenue")
    scene["vegetation"].append(dict(src,id=_ID,mesh_id=_ID,tags=["winter_wood"]))
    # Keep the fine silhouette as opaque geometry at its original resolution.
    for key in ("r29_meshes","r09_import_normals"):
        scene.setdefault(key,[]).append(_ID)
