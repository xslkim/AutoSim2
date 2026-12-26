"""Dry winter paving for A1. Authored colour, roughness and tangent normal maps.

Stone sizes and wear are scenic estimates. No photographs, projected shadows,
height offsets, new surface layers or changes to the road/architecture materials.
"""
from __future__ import annotations

from math import sqrt
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from .roads_streetscape import (ST_CENTER,ST_BRG,RJ_ORIGIN,RJ_BRG,
                               _along_s,_signed_right_offset)

PLAZA="r15_a1_court"
WALK="r15_walk_brick"
PAVER="r15_sidewalk"
STONE="r15_flame_granite"
EDGE="r15_grey_band"
SLOTS={"a1_forecourt_herringbone_m2":PLAZA,
       "sidewalk_brick_herringbone":WALK,
       "sidewalk_paver":PAVER,
       "a1_plaza_band_granite_m2":STONE,
       "stone_paving_flagstone":EDGE}
# Width, height, metres in each direction, nominal sRGB of dry aggregate.
LAYOUT={PLAZA:(4096,4096,38.4,38.4,(145,138,125)),
        WALK:(4096,4096,25.6,25.6,(115,105,92)),
        PAVER:(2048,2048,14.4,14.4,(156,153,146)),
        STONE:(2048,1024,12.8,6.4,(168,166,161))}


def _coords(pts,station):
    o,b=(ST_CENTER,ST_BRG) if station else (RJ_ORIGIN,RJ_BRG)
    return [(_along_s(p,o,b),_signed_right_offset(p,o,b)) for p in pts]


def _uv(key,pts):
    """Keep neighbouring triangles continuous, even across the old UV islands."""
    if key==PLAZA:
        # One atlas covers the entire L-shaped A1 plaza without a single repeat.
        return [((s+86.2)/38.4,1.-(r+12.)/38.4) for s,r in _coords(pts,True)]
    if key==WALK:
        return [((s-r)/(25.6*sqrt(2)),-(s+r)/(25.6*sqrt(2))) for s,r in _coords(pts,False)]
    if key==PAVER:
        return [(s/14.4,-r/14.4) for s,r in _coords(pts,False)]
    z=round(pts[0][2],4)
    sr=_coords(pts,key==STONE or z in (.1612,.1616))
    sx,sy=zip(*sr)
    x0,y0=min(sx),min(sy)
    dx,dy=max(sx)-x0,max(sy)-y0
    if key==STONE and abs(z-.1632)>.00001 and max(dx,dy)<.81 and min(dx,dy)>.00001:
        # Existing 793 mm slabs are separated by 7 mm of actual mortar.
        # Give each a whole private cut of the atlas, clear of synthetic joints.
        seed=round(100*x0)*251+round(100*y0)*53
        i,j=(seed*83)%16,(seed//16)%16
        def local(x,y):
            a,b=(x-x0)/dx,(y-y0)/dy
            if dy>dx:
                a,b=b,1.-a
            return (i+.017+.966*a)/16,1.-(j+.036+.928*b)/16
        return [local(x,y) for x,y in sr]
    # The original long divider strips are unsegmented. Cut them at 800 mm.
    if dy>dx:
        return [(y/12.8,(x-x0)/6.4) for x,y in sr]
    return [(x/12.8,-(y-y0)/6.4) for x,y in sr]


def _remap(text):
    """Only edit UV indices on horizontal upward faces of existing paving slots."""
    lines=text.splitlines()
    vertices=[]
    active=None
    output=[]
    slots=[]
    charts=[]
    n_uv=0
    current=None
    # R13 roads are in centimetres, with normals and UVs in separate blocks.
    for line in lines:
        if line.startswith("v "):
            vertices.append(tuple(float(v)*.01 for v in line.split()[1:]))
        elif line.startswith("vt "):
            n_uv+=1
        if line.startswith("usemtl "):
            active=line[7:].strip()
            continue
        if not line.startswith("f "):
            output.append(line)
            continue
        material=active
        if active in SLOTS:
            ids=[s.split("/") for s in line.split()[1:]]
            pts=[vertices[int(i)-1] for i,_,_ in ids]
            a,b,c=pts[:3]
            cross=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if (cross>1.e-10 and .1599<=a[2]<=.164 and
                    all(p[2]==a[2] for p in pts)):
                material=SLOTS[active]
                uv=_uv(material,pts)
                start=n_uv+len(charts)+1
                charts.extend(f"vt {u:.8f} {v:.8f}" for u,v in uv)
                line="f "+" ".join(f"{i}/{start+k}/{n}" for k,(i,_,n) in enumerate(ids))
        if material!=current:
            current=material
            output.append("usemtl "+material)
            if material not in slots:
                slots.append(material)
        output.append(line)
    if not charts:
        raise ValueError("Missing A1 paving surfaces in road OBJ")
    first=next(i for i,line in enumerate(output) if line.startswith(("vn ","usemtl ")))
    output[first:first]=charts
    return "\n".join(output)+"\n",slots


def _marks(layout,seed):
    """Scattered mineral losses, short shoe scuffs and a few repaired joints."""
    w,h,sx,sy,_=layout
    rng=Random(seed)
    marks=Image.new("L",(w,h))
    draw=ImageDraw.Draw(marks)
    ppm=w/sx
    for _ in range(round(sx*sy*.55)):
        x,y=rng.randrange(15,w-15),rng.randrange(15,h-15)
        for _ in range(rng.randrange(2,10)):
            a=x+rng.gauss(0,ppm*.056)
            b=y+rng.gauss(0,ppm*.048)
            r=rng.uniform(.003,.015)*ppm
            draw.ellipse((a-r,b-r*.6,a+r,b+r*.6),fill=rng.randrange(27,155))
    for _ in range(round(sx*sy*.19)):
        x,y=rng.randrange(31,w-31),rng.randrange(31,h-31)
        dx,dy=rng.uniform(.035,.16)*ppm,rng.uniform(-.08,.06)*ppm
        draw.line([(x,y),(x+dx*.4,y+.58*dy),(x+dx,y+dy)],
                  fill=rng.randrange(24,84),width=max(1,round(.006*ppm)))
    # Short branching fissures meander independently rather than forming a grid.
    for _ in range(round(sx*sy*.017)):
        x,y=rng.randrange(71,w-71),rng.randrange(71,h-71)
        path=[(x,y)]
        for _ in range(rng.randrange(4,13)):
            x+=rng.uniform(.019,.043)*ppm
            y+=rng.uniform(-.022,.017)*ppm
            path.append((x,y))
        draw.line(path,fill=rng.randrange(61,126),width=1)
    return np.asarray(marks)


def _walked(x,y,cloud):
    # The worn fan comes from the step toe, splits towards the curb and turns
    # south-west towards the bike row. No occlusion or light-direction effects.
    u=x-86.2
    v=y-12.
    run=np.maximum(0.,-u-64.)
    lane=v-.29*run+.245*cloud
    fan=np.exp(-(lane/(2.63+.14*run))**2-((run-4.)/13.)**2)
    side=np.exp(-((u+65.4+.056*v+.22*cloud)/1.61)**2-((v-11.)/8.4)**2)
    return np.minimum(1.,fan+side*.86)


def _pattern(key,x,y,tone):
    """Return individual stone identity, distances to the two nearest joints."""
    if key in (PLAZA,WALK):
        # A repeating four-cell lattice gives a true 200 x 100 mm herringbone.
        ax,ay=x*10,y*10
        i,j=np.floor(ax).astype(np.int32),np.floor(ay).astype(np.int32)
        fu,fv=ax-i.astype("f"),ay-j.astype("f")
        order=(i+j)%4
        pair=order%2
        horiz=order<2
        wide=np.where(horiz,fu,fv)+pair.astype("f")
        thin=np.where(horiz,fv,fu)
        idx=tone[(j-(~horiz)*pair)%tone.shape[0],(i-horiz*pair)%tone.shape[1]]
        return idx,.1*np.minimum(wide,2-wide),.1*np.minimum(thin,1-thin)
    a,b=(.8,.4) if key==STONE else (.4,.3)
    j=np.floor(y/b).astype(np.int32)
    u=x/a+(.5*(j%2).astype("f") if key==PAVER else 0.)
    i=np.floor(u).astype(np.int32)
    fu,fv=u-i.astype("f"),y/b-j.astype("f")
    idx=tone[j%tone.shape[0],i%tone.shape[1]]
    return idx,a*np.minimum(fu,1-fu),b*np.minimum(fv,1-fv)


def _field(rng,w,h,gx,gy):
    grid=rng.standard_normal((gy,gx),dtype=np.float32)
    image=Image.fromarray(np.pad(grid,2,mode="wrap"))
    def sample(lo,hi):
        box=(2.,2.+gy*lo/h,gx+2.,2.+gy*hi/h)
        return np.asarray(image.resize((w,hi-lo),Image.Resampling.BICUBIC,box=box))
    return sample


def _cast(x):
    return np.clip(x+.5,0,255).astype(np.uint8)


def _maps(key):
    # Chunk the maps so temporary fields do not stack up at 4K resolution.
    w,h,sx,sy,color=LAYOUT[key]
    seed=15500+list(LAYOUT).index(key)
    rng=np.random.default_rng(seed)
    step=sx/w
    nx,ny=(16,16) if key==STONE else (36,48) if key==PAVER else (round(sx*10),round(sy*10))
    tones=np.clip(rng.standard_normal((ny,nx),dtype=np.float32),-2.25,2.25)
    # Occasional replacement stones, with a different aggregate batch.
    change=rng.random((ny,nx),dtype=np.float32)
    tones[change<.012]-=1.87
    tones[change>.989]+=1.52
    broad,medium,grain,pores=[_field(rng,w,h,max(3,round(sx/k)),max(3,round(sy/k)))
                               for k in (3.22,.69,.097,.025)]
    rub=_marks(LAYOUT[key],seed+47)
    rgb=np.empty((h,w,3),np.uint8)
    rough=np.empty((h,w),np.uint8)
    height=np.empty((h,w),np.float32)
    x=(np.arange(w,dtype="f")[None,:]+.5)*step
    for row in range(0,h,128):
        end=min(row+128,h)
        span=np.s_[row:end]
        y=(np.arange(row,end,dtype="f")[:,None]+.5)*step
        cloud,dust,fine,pore=[f(row,end) for f in (broad,medium,grain,pores)]
        speck=rng.standard_normal((end-row,w),dtype=np.float32)
        brick,u,v=_pattern(key,x,y,tones)
        wear=_walked(x,y,cloud) if key==PLAZA else np.clip(.32+.27*cloud-.18*dust,0,1)
        # Pixel-integrated mortar with imperfections at the paver corners.
        split=np.minimum(u,v)
        chips=np.clip((-pore+.36*speck-1.29)*.65,0.,1.)
        corner=np.clip(1.-(u+v)/.021,0.,1.)
        edge=split-.00245-.0012*corner-.0042*chips-.00069*fine
        grout=np.clip(.5-edge/step,0.,1.)
        bevel=np.clip(1.-np.maximum(edge,0.)/.006,0.,1.)*(1.-grout)
        # Dried grit remains longer between and along the edges of the units.
        lodged=np.exp(-split/.012)*np.clip(.47+.21*fine+.15*dust,.04,1.)
        rubs=rub[span].astype("f")/255.
        stain=np.clip(.61*fine-.84*dust-.35*cloud-1.12,0.,1.4)
        if key==STONE:
            variation=7.3*brick+3*cloud+4*dust+4*fine+8.8*speck+6*pore
            variation+=10*np.maximum(speck-1.22,0.)-18*np.maximum(-speck-1.1,0.)
        else:
            variation=7.6*brick+8.7*cloud+5.5*dust+3.6*fine+5.3*speck+3.9*pore
            variation+=7.1*wear-12.*stain-4.2*chips
        variation+=3.*bevel-14.*lodged-43*rubs-(45.-6.5*wear)*grout
        warm=1.7*dust+1.33*brick+1.18*fine
        for c,bias in enumerate((.85,0.,-1.)):
            rgb[span,:,c]=_cast(color[c]+variation+bias*warm)
        rough[span]=_cast(213+4.1*brick+5*speck+6*dust+4*pore+
                          16*grout+9*lodged-42*wear-12*rubs)
        # Heights are used only to derive tangent normals. Geometry remains flat.
        height[span]=(.00032*brick+.00021*speck+.00028*pore+.00045*fine-
                      .0048*grout-.0019*bevel-.0015*rubs-.00041*chips)
    normal=np.empty_like(rgb)
    for row in range(0,h,128):
        end=min(row+128,h)
        part=height[row:end]
        dx=(np.roll(part,1,1)-np.roll(part,-1,1))*(.64/step)
        dy=(height[np.arange(row-1,end-1)]-height[np.arange(row+1,end+1)%h])*(.64/step)
        unit=127./np.sqrt(1+dx*dx+dy*dy)
        for c,value in enumerate((dx,dy,1.)):
            normal[row:end,:,c]=_cast(128.+unit*value)
    return rgb,normal,rough


def _materials(scene,folder):
    m=scene["materials"]
    tex={t["id"]:t for t in scene["textures"]}
    for key in LAYOUT:
        mat=dict(m["sidewalk_paver"],base_color=[1.]*3,uv_scale=[1.,1.],
                 texture_tint_linear=[1.]*3,roughness=.81,metallic=0.,
                 specular=.31,source="generated")
        for field,tag,data in zip(("texture_id","normal_texture_id","roughness_texture_id"),
                                  ("_base","_nrm","_rough"),_maps(key)):
            tid=key+tag
            rel=f"textures/{tid}.png"
            Image.fromarray(data).save(folder/rel,compress_level=1)
            tex[tid]=dict(id=tid,path=rel,srgb=field=="texture_id",source="generated")
            mat[field]=tid
        m[key]=mat
    m[EDGE]=dict(m[STONE],texture_tint_linear=[.59,.61,.64])
    scene["textures"][:]=tex.values()


def finish_stone(scene,folder):
    """Run after R13 median and other changes to the roads OBJ."""
    root=Path(folder)
    road=next(m for m in scene["custom_meshes"] if m["id"]=="beijing_roads")
    dest="meshes/R15_Paving.obj"
    if road["obj_path"]==dest:
        return
    result,slots=_remap((root/road["obj_path"]).read_text(encoding="utf8"))
    _materials(scene,root)
    if set(slots)-scene["materials"].keys():
        raise ValueError("Paving OBJ has an unbound material")
    (root/dest).write_text(result,encoding="utf8",newline="\n")
    road.update(obj_path=dest,materials=slots)
    ids=scene.setdefault("r15_meshes",[])
    if road["id"] not in ids:
        ids.append(road["id"])
