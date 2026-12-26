"""Selective winter planting for the mall return and bridge-side gardens.

The strip layout is in the R05 Rongjing coordinate frame. Crowns, brush and
wind screens are scenic estimates. Only procedural geometry and maps are used.
"""
from __future__ import annotations

from collections import Counter
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _evergreen, _point
from .a1_r09_environment import share_smooth_vertices
from .a1_r09_trees import _shift, _wood
from .roads_streetscape import RJ_BRG, _stable_seed

_FAN="r17_winter_spray"
_DRY="r17_straw"
_RUSSET="r17_old_stem"
_NET="r17_wind_screen"
_SEAM="r17_binding"
_ID="R17_WinterGardens"


def _selection():
    """Recreate only the R05/06/13 conifers being exchanged, without tree pits."""
    mb=MeshBuilder()
    roots=[]
    for s,r,h,w,habit in (
        (105.,24.1,4.64,1.64,1),(101.9,27.4,5.75,1.86,0),
        (96.8,34.7,5.33,1.92,2),(87.6,32.8,4.12,1.74,0),
        (103.8,46.6,6.05,2.04,1)):
        seed=_stable_seed(f"bj:a1:r05:mall:{s}:r06")
        _evergreen(mb,Random(seed),*_point(s,r),.16,(5.4+s%2.65)*.88,(1.94+r%.62)*.66)
        roots.append((s,r,.16,h,w,habit))
    for s,r,oldh,oldw,h,w,habit in ((104.1,28.45,5.9,1.98,3.54,1.36,2),
                                   (92.2,32.5,5.12,1.65,5.26,1.68,1)):
        seed=_stable_seed(f"bj:r06:south:{s}:{r}:r06")
        _evergreen(mb,Random(seed),*_point(s,r),.16,oldh*.88,oldw*.66)
        roots.append((s,r,.16,h,w,habit))
    # First three of the five R13 beds. Consume the original random stream
    # for complete trees to recover their exact, independently shifted bases.
    rng=Random(130218)
    for s,r,batch in (
        (108.1,54.6,[(-2.51,5.6,1.72,4.63,1.78,0),(1.32,7.3,2.45,6.75,2.46,1)]),
        (110.6,66.6,[(-2.47,10.4,2.93,8.2,2.54,2),(.84,7.7,2.,5.91,2.22,0),
                     (3.45,5.15,1.65,4.02,1.72,1)]),
        (108.4,84.8,[(-4.6,6.05,1.78,4.81,1.97,0),(-1.,8.94,2.75,8.06,2.55,1),
                     (3.52,9.8,3.28,6.71,2.49,0)])):
        for off,oh,ow,h,w,habit in batch:
            u,v=s+rng.uniform(-.6,.6),r+off
            _evergreen(mb,rng,*_point(u,v),.353,oh,ow)
            roots.append((u,v,.353,h,w,habit))
    return mb,roots


def _prune(source,dest,old):
    """Stream the current OBJ, preserving all unrelated faces and adjusted trees.

    MeshBuilder groups triangles by material and may weld vertices. Matching
    the three ordered centimetre positions avoids assumptions about OBJ indices.
    """
    xyz=[f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}".encode("ascii") for x,y,z in old._verts]
    points=set(xyz)
    remaining={b"usemtl "+mat.encode():Counter(tuple(xyz[v-1] for v,_,_ in f)
               for f in faces) for mat,faces in old._faces_by_mat.items()}
    matched={}
    vi=0
    group=None
    count=0
    for line in source:
        if line.startswith(b"v "):
            vi+=1
            raw=line.rstrip()
            if raw in points:
                matched[str(vi).encode()]=raw
        elif line.startswith(b"usemtl "):
            group=remaining.get(line.rstrip())
        elif group and line.startswith(b"f "):
            fields=line.split()
            first=matched.get(fields[1].partition(b"/")[0])
            if first is not None:
                key=(first,matched.get(fields[2].partition(b"/")[0]),
                     matched.get(fields[3].partition(b"/")[0]))
                if group[key]:
                    group[key]-=1
                    count+=1
                    continue
        dest.write(line)
    if count!=old.triangle_count:
        raise ValueError(f"R17 selected evergreen faces {count}/{old.triangle_count}")
    return count


def _atlas():
    """Six branching sprays of scale foliage and two small-leaved boxwood twigs."""
    page=Image.new("RGBA",(2048,1024))
    for slot,base in enumerate(((63,90,68),(85,109,71),(77,104,81),(89,103,66),
                                (64,86,59),(98,114,78),(104,119,74),(84,99,59))):
        rng=Random(17100+slot)
        u=rng.uniform
        im=Image.new("RGBA",(512,512),base+(0,))
        draw=ImageDraw.Draw(im)
        def col(k):
            return tuple(min(255,round(c*k)) for c in base)+(255,)
        def step(p,a,l):
            return p[0]+sin(a)*l,p[1]-cos(a)*l
        def blade(start,angle,length,tint):
            tip=step(start,angle,length)
            shoulder=step(start,angle,length*.58)
            w=length*(.29 if slot>5 else u(.084,.143))
            for side in (-1,1):
                edge=step(shoulder,angle+side*pi*.5,w)
                draw.polygon((start,edge,tip),fill=col(tint*(1+side*.083)))
        def shoot(root,a,length,tint):
            end=step(root,a,length)
            draw.line([root,end],fill=col(tint*.7),width=4)
            n=9 if slot>=6 else 15
            for i in range(n):
                f=i/n
                p=step(root,a,length*f)
                sign=1 if i%2 else -1
                blade(p,a+sign*u(.31,1.04)*(1-.45*f),
                      u(.27,.56)*length*(1-.53*f),tint*u(.67,1.28)*(.9+.26*f))
            blade(end,a,.25*length,tint*1.23)
        a=u(-.06,.06)
        root=(255.,496.)
        draw.line([root,step(root,a,434)],fill=(97,81,58,255),width=8)
        for i in range(22):
            f=i/22
            p=step(root,a,426*f)
            b=a+(-1 if i%2 else 1)*(1.29-.53*f+u(-.2,.17))
            length=(158+37*sin(pi*f)-133*f**3)*u(.81,1.06)
            draw.line([p,step(p,b,length)],fill=col(.65),width=5)
            for j in range(10):
                t=j/10
                start=step(p,b,length*t)
                yaw=b+(-1 if j%2 else 1)*u(.27,1.07)*(1-.6*t)
                shoot(start,yaw,u(42,87)*(1.-.52*t),(.76+.31*f)*u(.81,1.2))
        draw.rectangle((0,0,511,511),outline=base+(0,),width=7)
        page.paste(im,(512*(slot%4),512*(slot//4)))
    return page


def _fan(mb,rng,base,a,pitch,length,width,slot):
    """A rolled and bowed spray with a lifted tip and two drooping flanks."""
    c,s=cos(a),sin(a)
    rise,run=sin(pitch),cos(pitch)
    roll=rng.uniform(-.94,.94)
    flex=rng.uniform(.034,.157)
    drift=rng.uniform(-.094,.094)
    def xyz(t,d):
        side=d*width*.5
        fold=-abs(side)*.44+length*flex*(t*t-.52*t)
        y=side*cos(roll)-fold*sin(roll)+length*drift*t*t
        up=side*sin(roll)+fold*cos(roll)
        x=(t-.046)*length*run-rise*up
        z=(t-.046)*length*rise+run*up
        return base[0]+c*x-s*y,base[1]+s*x+c*y,base[2]+z
    def uv(t,d):
        return (.5-.5*d+slot%4)*.25,(t+1-slot//4)*.5
    for t,b in ((0.,.54),(.54,1.)):
        for d in (-1,0):
            chart=((t,d),(b,d),(b,d+1),(t,d+1))
            mb.add_quad(*(xyz(*p) for p in chart),_FAN,uvs=tuple(uv(*p) for p in chart))


def _tree(mb,index,s,r,z,h,radius,habit):
    """Irregular leaders, varied crown openings and non-level rising boughs."""
    rng=Random(170092+index*311)
    u=rng.uniform
    origin=(*_point(s,r),z)
    a=u(0,tau)
    bend=u(.104,.293)
    basal=.035+.014*h
    def axis(t):
        return _shift(origin,a+.31*sin(5*t),bend*(t+.25*sin(t*7)),t*h)
    main=(0.,.076,.233,.46,.68,.866,.939)
    _wood(mb,[axis(t) for t in main],[basal*v for v in (1.39,1.,.88,.63,.39,.17,.048)],
          8,u(0,1),True)
    # The two spreading habits have several unequal trunks rather than an apex.
    leaders=[]
    forks=(4,3,2)[habit]
    for j in range(forks):
        yaw=a+j*tau/forks+u(-.42,.42)
        start=axis(.155+u(-.04,.068))
        stop=u(.59,.85)
        tip=_shift(axis(stop),yaw,radius*u(.29,.53),0.)
        elbow=_shift(axis(.38),yaw,radius*u(.128,.262),0.)
        _wood(mb,[start,elbow,tip],[basal*.51,basal*.34,.009],5,u(0,1))
        leaders.append((elbow,tip,yaw))
    def tuft(q,yaw,size):
        for j in range(5):
            angle=yaw+2.399*j+u(-.54,.54)
            pitch=u(.25,1.39) if j else u(.99,1.46)
            l=size*u(.69,1.21)
            _fan(mb,rng,q,angle,pitch,l,l*u(.72,1.17),rng.choice((0,1,2,4,5)))
    for root,tip,yaw in leaders:
        tuft(tip,yaw,radius*.37)
    # Vary shade, pitch, branch span and open sectors in the projected silhouette.
    n=(41,48,39)[habit]
    for j in range(n):
        t=(j+rng.random())/n
        yaw=a+j*2.39996+u(-.33,.33)
        height=(.264,.184,.166)[habit]+t*(.611,.688,.737)[habit]
        height+=u(-.036,.034)
        origin_b=axis(height)
        outline=(.75+.22*sin(t*pi)-.48*t**4,
                 .87+.17*sin(t*pi)-.51*t**3,
                 .93-.5*t-.19*t**3)[habit]
        span=radius*outline*(1+.088*cos(3*yaw+a)+.084*sin(5*yaw))*u(.79,1.07)
        drop=u(-.053,.139)*span
        middle=_shift(origin_b,yaw,span*.395,drop)
        split=_shift(middle,yaw+u(-.31,.31),span*.27,span*u(.038,.22))
        _wood(mb,[origin_b,middle,split],[basal*(.33-.18*t),.016,.007],4,u(0,1))
        # Inner sprays close the centre without an opaque ball or cone.
        _fan(mb,rng,middle,yaw+u(-.75,.75),u(.76,1.39),span*.61,span*.54,rng.choice((0,2,4)))
        if habit==2 or t>.59:
            _fan(mb,rng,split,yaw+2.65,u(.73,1.34),span*.57+.21,span*.57+.089,
                 rng.choice((0,2,3,4)))
        for side in (-1,1):
            b=yaw+side*u(.26,1.17)
            end=_shift(split,b,span*u(.079,.196),span*u(-.026,.16))
            _wood(mb,[split,end],[.013,.003],3,u(0,1))
            scale=span*u(.29,.445)+.127
            for k in range(4):
                tilt=(u(-.39,.32),u(.32,.83),u(.9,1.39),u(.24,1.09))[k]
                ang=b+(-.43+.34*k)+u(-.63,.67)
                l=scale*u(.78,1.2)
                _fan(mb,rng,end,ang,tilt,l,l*u(.69,1.09),
                     rng.choice((0,2,4) if k==0 else (1,2,3,4,5)))
    tuft(axis(.897),a,h*.112)
    tuft(axis(.924),a+1.8,h*.098)


def _scrub(mb,rng,root,w):
    """Winter boxwood with ochre stems showing through the uneven top."""
    u=rng.uniform
    start=rng.random()*tau
    for j in range(6):
        a=start+j*2.399+u(-.27,.27)
        height=w*u(.28,.54)
        fork=_shift(root,a,w*u(.12,.29),height)
        _wood(mb,[root,fork],[.012,.004],3,u(0.,1.))
        for k in range(2):
            tip=a+(-1 if k else 1)*u(.14,1.17)
            l=w*u(.44,.83)
            _fan(mb,rng,fork,tip,u(.38,1.41),l,.84*l,6+rng.randrange(2))


def _tussock(mb,rng,root,h):
    """Arched dry blades, grouped individually at gaps along planting edges."""
    u=rng.uniform
    for i in range(rng.randrange(8,16)):
        angle=i*2.399+u(-.25,.25)
        start=_shift(root,angle,u(.007,.052),0.)
        length=h*u(.42,1.14)
        t=angle+pi*.5
        mid=_shift(start,angle,.27*length,.66*length)
        tip=_shift(mid,angle,.45*length,u(.03,.36)*length)
        mat=_DRY if rng.random()>.35 else _RUSSET
        edge1,edge2=_shift(mid,t,.009,0.),_shift(mid,t,-.009,0.)
        mb.add_quad(_shift(start,t,.005,0.),_shift(start,t,-.005,0.),edge2,edge1,mat)
        mb.add_triangle(edge1,edge2,tip,mat)


def _guard(mb,rng,s0,s1,r,ground,high):
    """Small runs of dark green winter windbreak, laced to spaced steel stakes."""
    n=round((s1-s0)/1.73)
    pitch=(s1-s0)/n
    for i in range(n+1):
        s=s0+pitch*i
        mb.add_cylinder(*_point(s,r+.017),ground,.018,.016,high+.064,_SEAM,segments=6)
        if i==n:
            break
        sag=rng.uniform(.012,.046)
        billow=rng.uniform(.019,.057)
        def corner(j,k):
            f=j/6.
            t=(0.,.049,.51,.96,1.)[k]
            bow=sin(pi*f)
            u=s+f*pitch
            v=r-bow*billow*(.24+sin(pi*t))-.005*sin(j*3)*sin(pi*t)
            level=ground+.044+t*(high-.044)-sag*bow*t+.006*sin(3*j)*t
            return (*_point(u,v),level)
        for j in range(6):
            for k in range(4):
                mb.add_quad(corner(j,k),corner(j+1,k),corner(j+1,k+1),corner(j,k+1),
                            _SEAM if k in (0,3) else _NET,uv_scale_m=1.)


def _beds(mb):
    """Stay within the existing stone borders and two short kerbside pockets."""
    rng=Random(171914)
    u=rng.uniform
    # Match the R06 and R13 bed dimensions. Do not put ground cover at the
    # base of stand-alone trees that have a paved pit instead of an open bed.
    for s,r,length,span,across in (
            (104.9,24.45,3.05,1.82,True),(101.9,27.5,3.54,1.9,True),
            (89.1,32.66,7.3,2.14,False),(96.9,34.72,4.5,1.94,True),
            (102.24,47.85,8.4,1.56,True),(100.,55.36,4.9,1.82,True),
            (108.1,54.6,8.15,3.1,True),(110.6,66.6,9.3,3.15,True),
            (108.4,84.8,12.2,3.2,True)):
        def bedp(a,b):
            x,y=(s+b,r+a) if across else (s+a,r+b)
            return (*_point(x,y),.356)
        for i in range(round(length*1.24)):
            off=u(-.5,.5)*(length-1.05)
            _scrub(mb,rng,bedp(off,span*u(-.19,.19)),u(.52,1.01))
        for i in range(round(length*1.62)):
            center=u(-.5,.5)*(length-1.07)
            side=(.5*span-.33)*rng.choice((-1,1))
            for j in range(rng.randint(2,5)):
                _tussock(mb,rng,bedp(center+u(-.21,.21),side+u(-.09,.09)),u(.187,.43))
    # R06 planter boxes on the retail apron. Leave the gaps at the entry doors.
    for s,r in ((35.,29.),(62.,31.)):
        _guard(mb,rng,s-7.63,s+7.63,r-1.435,.166,.704)
        for j in range(18):
            x=s+u(-7.21,7.21)
            _scrub(mb,rng,(*_point(x,r+u(-.71,.56)),.68),u(.233,.49))
            _tussock(mb,rng,(*_point(x,r-1.168),.429),u(.35,.67))
    # Small wind-screened kerb beds flanking the bus stop, between the kerb
    # and the tree pits. Keep the 16.65 tactile strip and boarding lane free.
    for x0,x1 in ((25.6,31.4),(35.6,39.6),(65.1,72.),(75.8,80.1)):
        length=x1-x0
        mid=(x0+x1)*.5
        mb.add_box(*_point(mid,14.966),.16,length,.841,.169,"curb_granite",bearing_deg=RJ_BRG)
        mb.add_box(*_point(mid,14.966),.329,length-.145,.71,.012,"r10_soil",bearing_deg=RJ_BRG)
        _guard(mb,rng,x0,x1,14.536,.165,.691)
        for j in range(round(length*2.7)):
            x=u(x0+.29,x1-.29)
            _scrub(mb,rng,(*_point(x,14.99),.339),u(.358,.589))
            _tussock(mb,rng,(*_point(x,15.17),.339),u(.226,.47))


def _bind(scene,folder):
    m=scene["materials"]
    path="textures/"+_FAN+".png"
    _atlas().save(folder/path,compress_level=2)
    scene["textures"][:]=[t for t in scene["textures"] if t["id"]!=_FAN]
    scene["textures"].append(dict(id=_FAN,path=path,source="generated",srgb=True))
    m[_FAN]=dict(m["r09_leaf"],texture_id=_FAN,masked=True,two_sided=True,
                 texture_tint_linear=[1.09,1.07,.99],roughness=.845,specular=.18)
    for key,color in ((_NET,[.116,.351,.295]),(_SEAM,[.104,.264,.235]),
                      (_DRY,[.646,.534,.35]),(_RUSSET,[.486,.363,.257])):
        m[key]=dict(m["ped_cloth_dark"],base_color=color,metallic=0.,roughness=.85,
                    specular=.2,two_sided=True,source="generated")


def finish_evergreen(scene,folder):
    """Postprocess the active tree mesh, preserving any preceding portal edits."""
    if scene["materials"].get("r15_bare",{}).get("texture_id")!="r15_twigs":
        return
    root=Path(folder)
    trees=next(m for m in scene["custom_meshes"] if m["id"]=="beijing_trees")
    target="meshes/R17_RetainedTrees.obj"
    if trees["obj_path"]==target:
        return
    old,roots=_selection()
    with (root/trees["obj_path"]).open("rb") as src,(root/target).open("wb") as dst:
        _prune(src,dst,old)
    mb=MeshBuilder(_ID)
    for i,record in enumerate(roots):
        _tree(mb,i,*record)
    _beds(mb)
    _bind(scene,root)
    missing=set(mb.materials_used)-scene["materials"].keys()
    if missing:
        raise ValueError(f"Missing evergreen materials {missing}")
    share_smooth_vertices(mb)
    path=f"meshes/{_ID}.obj"
    mb.export_obj(root/path)
    trees["obj_path"]=target
    scene["custom_meshes"].append(dict(id=_ID,category="vegetation",source="generated",
                                     obj_path=path,materials=mb.materials_used))
    actor=next(p for p in scene["vegetation"] if p.get("mesh_id")==trees["id"])
    scene["vegetation"].append(dict(actor,id=_ID,mesh_id=_ID,tags=["R17_WinterGardens"]))
    for key in ("r17_meshes","r09_import_normals"):
        ids=scene.setdefault(key,[])
        for name in (trees["id"],_ID):
            if name not in ids:
                ids.append(name)
