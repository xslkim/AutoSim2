"""Deterministic skin detail in metres, and the automotive lacquer assignment.

Keep the existing character UVs, eyelid positions and moving actor bindings.
The fine maps are independent of directional light and the weather profile.
"""
from pathlib import Path

import numpy as np
from PIL import Image

from .a1_r14_commuters import _face_map


def face_maps(style):
    rng=np.random.default_rng(251812+style)
    n=1024
    def field(w,h):
        f=Image.fromarray(rng.standard_normal((h,w),dtype=np.float32))
        return np.asarray(f.resize((n,n),Image.Resampling.BICUBIC))
    y,z=np.meshgrid(np.linspace(-.096,.096,n,dtype=np.float32),
                    np.linspace(.79,.518,n,dtype=np.float32))
    d=np.abs(y)
    def fall(u,v,w,h):
        return np.exp(-((d-u)/w)**2-((z-v)/h)**2)
    def clamp(a):
        return np.clip(a,0.,1.)
    # Suppress fine relief on the tiny UV strip used for the back of the head.
    face=clamp((.077-d)*90.)*clamp((z-.548)*52.)*clamp((.77-z)*58.)
    cheek=fall(.048,.64,.02,.025)
    nose=fall(.0,.64,.013,.021)
    lids=fall(.029,.666,.021,.009)
    forehead=fall(.006,.708,.032,.021)
    seam=(.5939,.6012,.5941)[style]+.0022*(d/.019)**2-.0007*np.cos(360*y)
    mouth=np.exp(-((z-seam)/.0062)**2-(d/.019)**4)
    drape=fall(.018,.61,.004,.013)
    crease=fall(.031,.657-.22*(d-.026),.013,.0009)
    for k in range(3):
        crease+=.31*fall(.018,.7005+k*.005+.0025*np.sin(62*y+style)+.0007*np.cos(234*y),
                          .023,.00083)
    grain=field(n,n)
    small=field(357,441)
    blotch=field(39,49)
    stubble=(.65,.00,1.)[style]*(fall(.013,.571,.042,.016)+.61*fall(.006,.607,.014,.004))
    pores=clamp((small*.72+grain*.46-1.)*1.53)*(.45+.4*cheek+.45*nose)
    hairs=clamp((grain+.43*small-1.25)*2.)*stubble
    specks=clamp((field(138,171)-2.13)*1.65)*cheek
    relief=face*(.028*grain+.042*small-.173*pores-.39*crease+.089*hairs+.056*blotch)
    relief+=mouth*.113*np.sin(y*7350+np.sin(z*1621)+blotch*1.4)
    gy,gx=np.gradient(relief)
    vector=np.stack((-gx,gy,np.ones_like(gx)),axis=-1)
    vector/=np.linalg.norm(vector,axis=2,keepdims=True)
    rough=clamp(.573-.081*forehead-.169*nose-.047*cheek-.156*mouth-.063*lids
                +.071*stubble+.023*small+.014*grain+.017*blotch)
    rgb=_face_map(style)
    rgb+=((2.51*blotch-10*pores-35*hairs-34*specks-8*crease-6*drape)*face)[...,None]
    rgb+=((.61*blotch+.37*field(12,20))*face)[...,None]*[2.52,-.79,-.43]
    rgb+=(cheek+.74*nose)[...,None]*[4.26,-1.42,-1.51]
    def im(a):
        return Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8))
    return im(rgb),im(127.5+127.5*vector),im(255.*rough)


def finish_surfaces(scene,folder):
    if scene.get("r25_finishes"):
        return
    materials=scene["materials"]
    for i in range(3):
        keys=[]
        for tag,im in zip(("_diffuse","_n","_r"),face_maps(i)):
            key=f"r25_skin_{i}"+tag
            rel=f"textures/{key}.png"
            im.save(Path(folder)/rel, compress_level=2)
            scene["textures"].append(dict(id=key,path=rel,srgb=tag=="_diffuse",source="generated"))
            keys.append(key)
        materials[f"r14_face_{i}"].update(r25_finish="skin",texture_id=keys[0],
            normal_texture_id=keys[1],roughness_texture_id=keys[2],specular=.337)
        materials[f"r14_eyes_{i}"].update(roughness=.168,specular=.46)
    marked=[]
    for key,m in materials.items():
        if m.get("texture_id")!="r22_clearcoat":
            continue
        assert m["roughness_texture_id"]=="r22_clearcoat_r"
        shade=key.removeprefix("r22_r12_auto_")
        m.update(r25_finish="lacquer",specular=.482,
                 metallic={"white":.19,"silver":.498,"pearl":.29,"black":.221}.get(shade,.354))
        marked.append(key)
    assert len(marked)>=9,marked
    scene["r25_finishes"]=dict(faces=3,paint=sorted(marked))
