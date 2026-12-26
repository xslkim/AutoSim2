"""R16 tailoring and grooming on the existing R14 CC0 heads and R08 gait."""
from __future__ import annotations

from math import cos, radians, sin
from pathlib import Path
from random import Random

import numpy as np

from . import a1_r14_commuters as base
from .a1_r14_promenade import COATS


def _ramp(x,a,b):
    t=np.clip((x-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)


def _unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1.e-10)


def _surface(mb,mat,change,normals=None):
    """R14 has welded each material independently. Keep its UVs and hard edges."""
    faces=mb._faces_by_mat[mat]
    index=np.asarray(faces,dtype=np.int32)[:,:,0]-1
    ids,inv=np.unique(index.ravel(),return_inverse=True)
    tri=inv.reshape(index.shape)
    xyz=np.asarray([mb._verts[j] for j in ids])
    pts=change(xyz)
    for i,p in zip(ids,pts.tolist()):
        mb._verts[i]=tuple(p)
    t=pts[tri]
    f=_unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
    n=np.zeros_like(pts)
    for k in range(3):
        np.add.at(n,tri[:,k],f)
    n=_unit(n)
    if normals is not None:
        n=_unit(normals(pts,n))
    n[np.linalg.norm(n,axis=1)<.5]=[0.,0.,1.]
    start=len(mb._normals)+1
    mb._normals.extend(map(tuple,n.tolist()))
    for j,(face,ii) in enumerate(zip(faces,tri.tolist())):
        faces[j]=tuple((v,t,start+k) for (v,t,_),k in zip(face,ii))


def _yoke(p,n):
    """Single shading envelope shared by the chest and both rotating sleeve caps."""
    x,y,z=p.T
    radial=np.abs(y)
    w=_ramp(radial,.111,.158)*_ramp(z,.305,.421)
    side=np.sign(y)
    outer=np.maximum(.0,radial-.145)
    # Front and back flow over the seam before curving round to the sleeve side.
    guide=_unit(np.stack(((x+.003)/.09,side*(.24+outer/.098),
                           (z-.373)/.109),axis=1))
    return n+(guide-n)*(.86*w)[:,None]


def _sleeve(mb,side,upper,style,static):
    mat=COATS[style]
    width=(1.,.955,1.035)[style]
    bend=radians(8.5 if upper else -8.5)
    def shape(p):
        x,y,z=p.T
        h=z+.305 if upper else z
        # A flared overlap spans the elbow. End caps sit inside the adjacent
        # piece. Only the walking sleeves share the neutral 17 degree bend.
        w=_ramp(abs(h),.082,.018)
        angle=np.arctan2(y-side*.009,x)
        taper=_ramp(h,-.041,-.019) if upper else _ramp(h,.046,.022)
        radius=(.0555+.0014*np.sin(4*angle+side))*width
        radius*=(.57+.43*taper)*np.clip(np.hypot(x,y-side*.009)/.015,0.,1.)
        radius+=.0011 if upper else -.0008
        xc=radius*np.cos(angle)
        yc=radius*.961*np.sin(angle)
        x=x*(1-w)+w*xc
        y=y*(1-w)+w*(yc+side*.009)
        if not static:
            z=z+xc*np.sin(bend)*w
            x=x-(h*np.sin(bend)+xc*(1.-np.cos(bend)))*w
        if upper:
            # Fall away gently from the neck, with more fabric across the cap.
            cap=_ramp(h,.136,.271)
            x=x*(1.+.054*cap)
            y=y-side*cap*(.009+.16*np.maximum(0.,y*side))
            z=z+.005*cap-.043*cap*(side*y)
        return np.stack((x,y,z),axis=1)
    def normals(p,n):
        x,y,z=p.T
        h=z+.305 if upper else z
        q=x*cos(bend)+h*sin(bend)
        guide=_unit(np.stack((q*cos(bend),y-side*.009,q*sin(bend)),axis=1))
        blend=_ramp(np.abs(h),.068,.02)*(0.48 if static else .97)
        n=n+(guide-n)*blend[:,None]
        if upper:
            n=_yoke(p+[0.,.207*side,.453],n)
        return n
    _surface(mb,mat,shape,normals)


def _jacket(mb,style):
    def shape(p):
        x,y,z=p.T
        # Reshape the entire coat, including pockets, straps and zipper tape.
        # Finite-width rolls break the straight outline at each collar.
        a=np.arctan2(y,x)
        collar=_ramp(z,.454,.531)
        front=_ramp(x,.031,.087)
        top=_ramp(z,.282,.419)*_ramp(z,.535,.457)
        curve=np.clip(abs(y)-.077,.0,.16)
        x=x+front*(.0033*np.sin(23*z+.5*style)+.0018*np.sin(51*z))
        y=y*(1-.043*top)+.003*front*np.sin(19*z)
        z=z+.058*top*curve
        z=z+collar*(.0045*np.sin(3*a+.7)-.012*np.maximum(np.cos(a),0)**4)
        return np.stack((x,y,z),axis=1)
    for mat in list(mb._faces_by_mat):
        if not mat.startswith("r14_"):
            _surface(mb,mat,shape,_yoke if mat==COATS[style] else None)


def _expression(mb,style):
    """Move only soft facial tissue. Keep the corneas, jaw base and neck fixed."""
    def sculpt(p):
        x,y,z=p.T
        outside=_ramp(x,.061,.104)
        d=abs(y)
        mouth=(.594,.601,.594)[style]
        corner=np.exp(-((d-.02)/.013)**2-((z-mouth)/.012)**2)*outside
        cheek=np.exp(-((d-.038)/.019)**2-((z-.638)/.022)**2)*outside
        brow=np.exp(-((d-.033)/.022)**2-((z-.687)/.008)**2)*outside
        smile=(.0018,.0025,.0005)[style]+y*.028
        z=z+smile*corner+.0016*cheek+brow*y*(.035,-.029,.018)[style]
        x=x-.0017*corner+.0014*cheek
        return np.stack((x,y,z),axis=1)
    _surface(mb,f"r14_face_{style}",sculpt)
    # Offset the two eyes together instead of looking squarely through the camera.
    for face in mb._faces_by_mat[f"r14_eyes_{style}"]:
        for _,j,_ in face:
            u,v=mb._uvs[j-1]
            mb._uvs[j-1]=(u+(.019,-.024,.012)[style],v+(.012,.008,.021)[style])


def _hair(mb,style):
    """Different crown, hairline and direction of fall for the three haircuts."""
    def comb(p):
        x,y,z=p.T
        a=np.arctan2(y,x-.014)
        crown=_ramp(z,.714,.805)
        fringe=_ramp(x,.037,.09)*_ramp(z,.682,.71)*(1.-crown)
        wave=np.sin(7*a+59*z)+.48*np.sin(19*a-42*z)
        if style==0:
            # Swept fringe with a raised part over the right temple.
            fall=-.004-.007*np.sin(a*3.1+.82)+.0035*wave
            y=y+.012*crown
            z=z-.007*crown+.046*y*crown
        elif style==1:
            fall=.003*np.sin(4*a)+.002*wave
            y=y+.006*crown
            z=z-.005*crown
        else:
            fall=.009+.004*wave+.004*np.sin(3*a-.4)
            z=z-.012*crown+.0025*wave*crown
            y=y-.005*crown
        z=z+fall*fringe
        x=x+.003*fringe*np.cos(8*a+54*z)
        return np.stack((x,y,z),axis=1)
    for key in ("hair","root","lock"):
        _surface(mb,f"r14_{key}_{style}",comb)
    # Sample the actual UV rings, so the fine ends follow the new silhouette.
    contour={}
    for face in mb._faces_by_mat[f"r14_hair_{style}"]:
        for i,j,_ in face:
            u,v=mb._uvs[j-1]
            contour.setdefault(round(u*96),{})[v]=mb._verts[i-1]
    locks=base.MeshBuilder("fringe")
    p=base.life._Part(locks,(0.,0.),0.,90.)
    rng=Random(1616+style)
    for i in range(86):
        col=rng.randrange(28,69)
        drift=(1 if style==0 else (-1 if col>48 else 1) if style==1 else -1)
        path=[]
        off=rng.uniform(-.0018,.0018)
        for k,h in enumerate((.33,.24,.15,.09,.04,.017)):
            a=col+round((5-k)*.57)*drift
            x,y,z=contour[a][h]
            path.append((x+.0011,y+off,z+.0008*sin(i)))
        x,y,z=path[-1]
        drop=rng.uniform(.003,.012)*(.59 if style==1 else 1.)
        path.append((x-.001,y-.002*drift,z-drop*.48))
        path.append((x-.003,y-.004*drift,z-drop))
        base._lock(p,f"r14_{'root' if i%3 else 'lock'}_{style}",path,
                   rng.uniform(.00062,.0018),.00072)
    base.rig._smooth(locks)
    base.share_smooth_vertices(locks)
    base._append(mb,locks,(0.,0.,0.))


def _dress(parts,style,static=False):
    mb=parts["torso"]
    _jacket(mb,style)
    _expression(mb,style)
    _hair(mb,style)
    for side,d in (("_l",1),("_r",-1)):
        for name in ("upper","lower"):
            _sleeve(parts[name+side],d,name=="upper",style,static)


def _compact(mb):
    """Drop superseded per-corner normals after the local geometry edits."""
    order={}
    old=mb._normals
    new=[]
    for faces in mb._faces_by_mat.values():
        for i,face in enumerate(faces):
            output=[]
            for v,t,n in face:
                if n not in order:
                    new.append(old[n-1])
                    order[n]=len(new)
                output.append((v,t,order[n]))
            faces[i]=tuple(output)
    mb._normals=new


def _palette(scene):
    """Keep each person's colour continuous from shoulders to cuffs."""
    mats=scene["materials"]
    palette=((.79,.92,1.03),(1.04,.91,.76),(.79,.91,.94))
    for i,key in enumerate(COATS):
        mats[key]["texture_tint_linear"]=list(palette[i])
        mats[f"r14_hair_{i}"].update(roughness=.776,specular=.23,
            texture_tint_linear=([1.38,1.22,1.15],[1.2,1.12,1.06],[1.09,1.10,1.16])[i])
        mats[f"r14_face_{i}"].update(roughness=.56,specular=.285)
    # Alternate denim and knit colourways across the existing promenade routes.
    for key,src,rgb in (
            ("r16_olive",base.cut.JEANS,[.86,.77,.49]),
            ("r16_sand",base.cut.DENIM,[2.36,1.93,1.21]),
            ("r16_graphite",base.cut.JEANS,[.72,.68,.61]),
            ("r16_berry",base.cut.RED,[.61,.6,.88]),
            ("r16_plum",base.cut.RED,[.41,1.52,2.11])):
        mats[key]=dict(mats[src],texture_tint_linear=rgb)
    # Matched tints for the scalp, highlights and dark strands. Reuse every
    # texture and material slot, including the warm ends of the ponytail.
    hair_colors={}
    for i,rgb in enumerate(((1.61,1.59,1.56),(.81,.77,.84),(1.69,1.38,1.14))):
        choices=hair_colors[i]={}
        for kind in ("hair","lock","root"):
            source=f"r14_{kind}_{i}"
            key=f"r16_alt_{kind}_{i}"
            old=mats[source]
            if kind=="hair":
                mats[key]=dict(old,texture_tint_linear=list(rgb))
            else:
                col=[v*t**.455 for v,t in zip(old["base_color"],rgb)]
                mats[key]=dict(old,base_color=col)
            choices[source]=key
    slots={m["id"]:set(m["materials"]) for m in scene["custom_meshes"]}
    for actor in scene["props"]:
        if not actor["id"].startswith("R14_Walk_"):
            continue
        i=int(actor["id"].split("_")[2])
        used=slots.get(actor["mesh_id"],())
        changes=actor.setdefault("material_overrides",{})
        if "_torso" in actor["id"] and i%3!=2:
            changes.update(hair_colors[int(actor["mesh_id"].split("_")[2])])
        if base.cut.JEANS in used:
            changes[base.cut.JEANS]=("r16_graphite","r16_olive",base.cut.JEANS)[i%3]
        if base.cut.DENIM in used and i in (1,7) and "torso" not in actor["mesh_id"]:
            changes[base.cut.DENIM]="r16_sand"
        if base.cut.RED in used:
            changes[base.cut.RED]="r16_berry" if i%2 else "r16_plum"


def finish_people(scene,folder):
    """After R15 and the promenade. Preserve mesh IDs, transforms and gait tracks."""
    root=Path(folder)
    meshes={m["id"]:m for m in scene["custom_meshes"]}
    ids=scene.setdefault("r16_meshes",[])
    def put(mid,mb):
        rel=f"meshes/R16_{mid}.obj"
        _compact(mb)
        mb.export_obj(root/rel)
        meshes[mid].update(obj_path=rel,materials=mb.materials_used)
        if mid not in ids:
            ids.append(mid)
    for style in range(3):
        parts=base._parts(style,neck_fit=True)
        _dress(parts,style)
        for name,mb in parts.items():
            if name.startswith(("torso","upper","lower")):
                put(f"R08_Figure_{style}_{name}",mb)
        wait=f"R14_WaitModel_{style}"
        if wait in meshes:
            put(wait,base._standing(parts,style!=0))
    _palette(scene)
