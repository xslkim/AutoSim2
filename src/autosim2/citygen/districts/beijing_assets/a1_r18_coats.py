"""R18 individual winter layers. Keep the existing articulated R16 parts."""
from __future__ import annotations

from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np

from . import a1_r16_ped as tailor
from .a1_r13_mall import _retain

base=tailor.base
MeshBuilder=base.MeshBuilder
COATS=tailor.COATS
INK="r18_night"
RUST="r18_rust"
FLAX="r18_oat"
MOSS="r18_spruce"
MASK="r18_mask"
PAPER="r18_kraft"
SEAM="r18_binding"


def _materials(scene):
    mats=scene["materials"]
    for name,tint in ((INK,(.054,.096,.202)),(RUST,(1.06,.235,.094)),
                      (FLAX,(1.41,1.89,2.61)),(MOSS,(.121,.39,.405)),
                      ("r18_brick",(.592,.114,.113)),("r18_slate",(.24,.48,.865))):
        mats[name]=dict(mats[COATS[1]],texture_tint_linear=list(tint))
    for name,tint in ((MASK,(.85,.903,.908)),(PAPER,(.686,.472,.303)),
                      (SEAM,(.323,.21,.123)),("r18_elastic",(.637,.716,.73))):
        mats[name]=dict(mats["ped_cloth_dark"],base_color=list(tint),
                        roughness=.828,specular=.183,two_sided=True)


def _hat(p,mat,soft=False):
    """Ribbed turn-up, softly gathered crown and a small folded cloth label."""
    # Vertex rings drift towards the wearer's back. The edge clears the
    # spectacles at the temples and dips towards the ears at each side.
    sections=((.705,.084,.066),(.694,.112,.094),(.697,.119,.099),
              (.709,.122,.102),(.739,.124,.104),(.745,.123,.102),
              (.746,.117,.098),(.751,.117,.098),(.784,.111,.094),
              (.804,.102,.084),(.821,.089,.071),(.837,.064,.055),
              (.846,.042,.035),(.847,.023,.021),(.845,.004,.004))
    n=120
    def point(j,k):
        z,rx,ry=sections[k]
        t=tau*j/n
        f=(z-.694)/.153
        w=(.0015*cos(t*40) if k<=6 else
           (.003*cos(t*8+.28)+.002*sin(t*5-8*f))*f*min(1.,ry/.031))
        if soft:
            rx*=1.+.131*sin(f*3.)
            ry*=1.+.137*sin(f*3.)
        x=.014+cos(t)*(rx+w)-(.036 if soft else .021)*f*f
        y=sin(t)*(ry+w)+(.025 if soft else -.009)*f*f
        z+=(.027*cos(t)+.006*sin(t))*(1.-f)+(.014 if soft else 0.)*f
        return x,y,z
    for k in range(len(sections)-1):
        for j in range(n):
            a,b=j*3./n,(j+1)*3./n
            c,d=sections[k][0]*5.,sections[k+1][0]*5.
            p.mb.add_quad(point(j,k),point(j+1,k),point(j+1,k+1),point(j,k+1),
                          mat,uvs=((a,c),(b,c),(b,d),(a,d)))
    centre=tuple((a+b)*.5 for a,b in zip(point(0,-1),point(n//2,-1)))
    for j in range(n):
        p.mb.add_triangle(point(j,-1),point(j+1,-1),centre,mat)
    if not soft:
        for k in range(1,4):
            def edge(a,b):
                x,y,z=point(a,b)
                return x+.003,y-.002,z
            p.mb.add_quad(edge(-14,k),edge(-10,k),edge(-10,k+1),edge(-14,k+1),FLAX)


def _mask(p,mat):
    """Faceted centre seam, cheek darts and two thin elastic ear loops."""
    for d in (-1,1):
        rows=(((.062,0,.542),(.052,.03,.549),(.039,.048,.571),(.045,.055,.581)),
              ((.116,0,.548),(.104,.034,.556),(.079,.056,.578),(.055,.063,.589)),
              ((.127,0,.566),(.116,.034,.573),(.089,.056,.589),(.066,.067,.599)),
              ((.141,0,.594),(.125,.035,.596),(.102,.056,.605),(.069,.07,.613)),
              ((.144,0,.617),(.123,.032,.617),(.103,.058,.621),(.071,.071,.625)),
              ((.124,0,.652),(.114,.028,.645),(.101,.054,.636),(.07,.071,.635)))
        def v(j,k):
            x,y,z=rows[j][k]
            return x,y*d,z
        for j in range(len(rows)-1):
            for k in range(3):
                vs=(v(j,k),v(j,k+1),v(j+1,k+1),v(j+1,k))
                p.mb.add_quad(*(vs if d>0 else vs[::-1]),mat)
        for pts in ((v(1,3),(.024,d*.068,.603),(.006,d*.07,.613),(-.009,d*.071,.632)),
                    (v(-1,3),(.027,d*.077,.65),(.001,d*.079,.662),(-.013,d*.074,.646))):
            for a,b in zip(pts,pts[1:]):
                p.link("r18_elastic",a,b,.0012)


def _bag(p):
    """Paper carrier hanging by cotton cords from the idle right hand."""
    # Local coordinates of the standing right forearm, 7 degree forward pitch.
    # Build in the gravity frame to keep the bag vertical despite the wrist.
    x,y,z=.026,-.225,-.194
    def pt(a,b,c):
        return x+a,y+b,z+c
    for d in (-1,1):
        loop=[pt(a,b*d,c) for a,b,c in ((-.079,.048,-.123),(-.046,.02,-.014),
                (-.03,.006,.005),(.032,.006,.006),(.047,.017,-.008),(.086,.048,-.123))]
        for a,b in zip(loop,loop[1:]):
            p.link(SEAM,a,b,.0032,n=8)
    for d in (-1,1):
        for z0,z1,w0,w1 in ((-.394,-.164,.072,.061),(-.164,-.105,.061,.052)):
            a,b=pt(-.161,d*w0,z0),pt(.161,d*w0,z0)
            c,e=pt(.161,d*w1,z1),pt(-.161,d*w1,z1)
            p.mb.add_quad(a,b,c,e,PAPER)
            for sign in (-1,1):
                p.mb.add_quad(pt(sign*.161,d*w0,z0),pt(sign*.139,0,z0),
                              pt(sign*.139,0,z1),pt(sign*.161,d*w1,z1),PAPER)
        p.link(SEAM,pt(-.161,d*.052,-.105),pt(.161,d*.052,-.105),.0021)
    p.box(x,y,z-.394,.322,.144,.003,PAPER)
    p.box(x,y,z-.257,.298,.101,.003,SEAM)


def _accessory(mb,hat=None,mask=None,bag=False,static=None):
    extra=MeshBuilder()
    p=base.life._Part(extra,(0.,0.),0.,90.)
    if hat:
        _hat(p,hat,hat==FLAX)
    if mask:
        _mask(p,mask)
    hip=.078+.865*cos(radians(12)) if static is not None else 0.
    if extra._verts:
        base.rig._smooth(extra)
        base.share_smooth_vertices(extra)
        if static:
            # Same neck pivot used for the phone pose in R14.
            def tilt(x,y,z,off):
                c,s=cos(-.33),sin(-.33)
                return x*c-(z-off)*s,y,x*s+(z-off)*c+off
            extra._verts=[tilt(*v,.535) for v in extra._verts]
            extra._normals=[tilt(*n,0.) for n in extra._normals]
        base._append(mb,extra,(0.,0.,hip))
    if bag:
        if not static:
            raise ValueError("Carrier requires the standing phone pose")
        carrier=MeshBuilder()
        _bag(base.life._Part(carrier,(0.,0.),0.,90.))
        base._append(mb,carrier,(0.,0.,hip))


def _cut(mb,style,part,panel=None,stitched=True):
    """Re-cut the existing rings, retaining the exact shoulder and elbow sockets."""
    coat=COATS[style]
    ramp=tailor._ramp
    def shape(p):
        x,y,z=p.T
        if part=="torso":
            # Less barrel-shaped at the rib cage. Keep the pack and placket
            # on the same envelope. Suppress the baffles beneath the zip.
            waist=ramp(z,-.012,.11)*ramp(z,.41,.232)
            x=x*(1.-.057*ramp(z,.143,.278)*ramp(z,.484,.386)+.029*waist)
            y=y*(1.+.037*waist-.019*ramp(z,.232,.337)*ramp(z,.48,.405))
            if stitched:
                t=(z-.016+.015*(y/.172)**2+.003*np.sin(y*22+z*29))/.076
                seam=np.exp(-np.square((t-np.round(t))/.123))
                w=ramp(z,.009,.049)*ramp(z,.405,.352)*ramp(abs(y),.008,.053)
                scale=(.0024-.009*seam)*w
                x=x*(1.+scale/.135)
                y=y*(1.+scale/.178)
        else:
            up=part.startswith("upper")
            # Sleeve caps were rounded like rigid armour. Flatten the shoulder
            # above the biceps and pinch the frosty quilt at irregular cuffs.
            t=(z+.018+.011*y/.06+.004*np.sin(x*48))/.069
            seam=np.exp(-np.square((t-np.round(t))/.152))
            w=(ramp(z,-.269,-.221)*ramp(z,-.042,-.09) if up else
               ramp(z,-.239,-.208)*ramp(z,-.054,-.085))
            scale=(.022-.1*seam)*w if stitched else 0.
            cap=ramp(z,-.145,-.053)*ramp(z,.035,-.008) if up else 0.
            x=x*(1.+scale-cap*.102)
            y=y*(1.+scale-cap*.058)
        return np.stack((x,y,z),axis=1)
    if part=="torso":
        for mat in list(mb._faces_by_mat):
            if not mat.startswith("r14_"):
                tailor._surface(mb,mat,shape,tailor._yoke if mat==coat else None)
    else:
        side=1 if part.endswith("_l") else -1
        def cap(p,n):
            return tailor._yoke(p+[0.,.207*side,.453],n)
        tailor._surface(mb,coat,shape,cap if part.startswith("upper") else None)
    if panel:
        # Follow the woven UV courses so that the diagonal folds do not
        # produce a staircase of mis-coloured triangles across the yoke.
        groups={coat:[],panel:[]}
        for face in mb._faces_by_mat[coat]:
            v=sum(mb._uvs[t-1][1] for _,t,_ in face)/3
            z=sum(mb._verts[i-1][2] for i,_,_ in face)/3
            top=(v>1.678 or z>.45) if part=="torso" else (v>1.006 or z>.009)
            groups[panel if top else coat].append(face)
        mb._faces_by_mat.update(groups)
    tailor._compact(mb)


def finish_coats(scene,folder):
    """Change only selected mesh bindings, never the actor or motion identifiers."""
    root=Path(folder)
    actors={p["id"]:p for p in scene["props"]}
    specs={m["id"]:m for m in scene["custom_meshes"]}
    if "R18_North_torso" in specs:
        return
    _materials(scene)
    def read(mid):
        m=MeshBuilder(mid)
        _retain(m,(root/specs[mid]["obj_path"]).read_text(encoding="utf8"),Counter())
        return m
    def register(mid,mb):
        path=f"meshes/R18_{mid}.obj"
        if not set(mb.materials_used)<=scene["materials"].keys():
            raise ValueError(f"Unknown fabric in {mid}")
        mb.name=mid
        mb.export_obj(root/path)
        if mid not in specs:
            specs[mid]=dict(id=mid,source="generated",category="prop")
            scene["custom_meshes"].append(specs[mid])
        specs[mid].update(obj_path=path,materials=mb.materials_used)
        for key in ("r18_meshes","r09_import_normals"):
            ids=scene.setdefault(key,[])
            if mid not in ids:
                ids.append(mid)
    for style in range(3):
        for name in ("torso","upper_l","upper_r","lower_l","lower_r"):
            mid=f"R08_Figure_{style}_{name}"
            if mid not in specs:
                continue
            mb=read(mid)
            panel=(INK,None,"r18_slate")[style] if not name.startswith("lower") else None
            _cut(mb,style,name,panel,stitched=style!=1)
            if name=="torso":
                # R16 original is still referenced until the final register.
                for who,label,hat,mask in (
                        ("R08_Walk_00","North",RUST,None),
                        ("R08_Walk_03","Steps",None,INK),
                        ("R14_Walk_00","Companion",FLAX,None),
                        ("R14_Walk_01","Commuter",None,MASK)):
                    a=actors.get(who+"_torso")
                    if not a or a["mesh_id"]!=mid:
                        continue
                    variant=MeshBuilder()
                    base._append(variant,mb,(0.,0.,0.))
                    _accessory(variant,hat,mask)
                    a["mesh_id"]=f"R18_{label}_torso"
                    register(a["mesh_id"],variant)
            register(mid,mb)
    for index,coat,hat,mask,bag in ((1,"r18_slate",None,MASK,False),
                                   (8,"r18_brick",None,None,True),
                                   (14,None,None,None,True),
                                   (15,MOSS,INK,None,False)):
        a=actors.get(f"R14_Wait_{index:02d}")
        if not a:
            continue
        style=int(a["mesh_id"].split("_")[-1])
        mb=read(a["mesh_id"])
        _accessory(mb,hat,mask,bag,style!=0)
        if coat:
            a.setdefault("material_overrides",{})[COATS[style]]=coat
        a["mesh_id"]=f"R18_Wait_{index:02d}"
        register(a["mesh_id"],mb)
    for key,tint in (("R14_Walk_00",(.69,1.13,1.29)),("R14_Walk_01",(.58,.78,.46))):
        if key+"_coat" in scene["materials"]:
            scene["materials"][key+"_coat"]["texture_tint_linear"]=list(tint)
