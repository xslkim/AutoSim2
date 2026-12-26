"""Novel commuter styling over cropped CC0 MPFB head geometry. See asset notes."""
from pathlib import Path

import numpy as np
from PIL import Image

BASE=Path(__file__).resolve().parents[5]/"assets/street/A1-head-v01"


def add_head(p,style):
    from .a1_r06_life import BLACK
    mat=f"r11_face_{style}"
    with np.load(BASE/f"head_{style}.npz",allow_pickle=False) as d:
        verts=d["xyz"].astype(float)
        quads=d["face"]
        eye=d["eye"]
    # Map skin colour to millimetre bands in local face space. The nape,
    # hairline and jaw use separate UVs from the face.
    points=[tuple(t) for t in verts.tolist()]
    uv=[(.5+y/.18,(z-.52)/.26) if x>.038 else (.045,.186) for x,y,z in points]
    for i,j,k,l in quads:
        p.mb.add_quad(points[i],points[j],points[k],points[l],mat,
                      uvs=(uv[i],uv[j],uv[k],uv[l]))
    p.shell("r11_skin",[(.47,0.,0.,.057,.055),(.53,0.,0.,.048,.047),(.577,.012,0.,.043,.046)],16)
    for d in (-1,1):
        x,y,z=map(float,eye)
        y*=d
        p.oval("r11_eye",x,y,z,.0148,.0143,.0146,18)
        p.oval("r11_iris",x+.0142,y,z,.0014,.00565,.00565,16)
        p.oval(BLACK,x+.0153,y,z,.0008,.0026,.0026,12)
        p.oval("r11_eye",x+.0161,y+.0015,z+.002,.0006,.0007,.0007,8)


def _features(style):
    rng=np.random.default_rng(61112+style)
    h=w=512
    y,z=np.meshgrid(np.linspace(-.09,.09,w),np.linspace(.78,.52,h))
    d=np.abs(y)
    col=np.full((h,w,3),([184.,131.,102.],[202.,151.,122.],[191.,140.,110.])[style],float)
    def tint(mask,rgb,weight):
        a=mask[...,None]*weight
        col[:]=col*(1-a)+np.array(rgb)*a
    def oval(mid,height,rx,ry):
        return np.exp(-((d-mid)/rx)**2-((z-height)/ry)**2)
    tint(oval(.042,.637,.021,.018),[191,81,69],.23)
    tint(oval(.029,.667,.022,.014),[92,51,39],.43)
    tint(oval(.011,.621,.006,.003),[73,32,28],.52)
    brown=[49,34,28]
    brow=.681+.006*np.sin(93.*(d-.008))+.002*style
    tint(oval(.032,brow,.019,.0031)*np.clip((.057-d)/.006,0,1),brown,.99)
    tint(oval(.029,.668+.003*np.cos(95*(d-.03)),.014,.0017),brown,.73)
    lip=[.602,.609,.604][style]+.002*(d/.02)**2
    tint(oval(.006,lip,.016,.0058),[143,54,51],.59)
    tint(oval(.002,lip,.021,.0014),[54,21,21],.7)
    if style==0:
        tint(oval(.019,.571,.034,.022),[94,84,73],.28)
    col+=rng.normal(0.,3.1,(h,w,1))
    return Image.fromarray(np.clip(col,0,255).astype(np.uint8))


def finish_faces(scene,folder):
    m=scene["materials"]
    for name,colour,roughness in (
            ("r11_skin",[.705,.488,.36],.58),("r11_eye",[.76,.724,.663],.24),
            ("r11_iris",[.16,.103,.074],.245)):
        m[name]=dict(m["ped_cloth_light"],base_color=colour,metallic=0.,roughness=roughness)
    for i in range(3):
        key=f"r11_face_{i}"
        path=f"textures/{key}.png"
        _features(i).save(folder/path)
        scene["textures"].append(dict(id=key,path=path,source="generated",srgb=True))
        m[key]=dict(m["r11_skin"],texture_id=key,roughness=.54,texture_tint_linear=[1.,1.,1.],
                    uv_scale=[1.,1.],specular=.35)
