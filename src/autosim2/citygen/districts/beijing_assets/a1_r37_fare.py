"""A1 vestibule. Contact from actual stationary soles and plinths, brushed metal
readers and original interior graphics. Local coordinates follow R26, in m.
The interior and lane numbers are scenic estimates, not operating information.
"""
from collections import Counter
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder, _bearing_basis
from .a1_r11_shelter import _text
from .a1_r13_mall import _retain
from .a1_r26_concourse import (
    _FLOOR, _EDGE, _p, _Hall, _STEEL, _GUN, _SATIN, _BLUE,
    _Z, _FACE, _local, FWD, RIGHT, ST_BRG,
)


def _store(scene, root, key, data, srgb):
    path = f"textures/{key}.png"
    if isinstance(data, np.ndarray):
        data = Image.fromarray(np.clip(np.rint(data), 0, 255).astype(np.uint8))
    data.save(root/path, compress_level=2)
    scene["textures"].append(dict(id=key, path=path, srgb=srgb, source="generated"))
    return key


# Edges leave padding around the irregular floor footprint.
_X0, _Y0, _EXTENT, _SIZE = 1.39, -7.81, 16., 2048
_GATES = (-3.10, -2.32, -1.54, -.76)


def _contacts(scene, root):
    """Bake only diffuse proximity. The two bodies have fixed legs. Their
    independently animated upper parts and the nearby area lights stay dynamic.
    """
    actors = {a["id"]:a for a in scene["props"]}
    meshes = {m["id"]:m for m in scene["custom_meshes"]}
    origin = np.asarray(_p(0.,0.,0.)) + actors["R26_Concourse"]["position_en_m"]
    corners = []
    scale = _SIZE/_EXTENT

    def px(xy):
        return np.rint((np.asarray(xy)-[_X0,_Y0])*scale-.5).astype(np.int32)

    mask = np.full((_SIZE,_SIZE),255,np.uint8)
    for role in ("Exit","Reader"):
        a = actors["R23_Visitor_"+role]
        spec = meshes[a["mesh_id"]]
        verts = np.array([list(map(float,l.split()[1:])) for l in
                          (root/spec["obj_path"]).read_text("utf8").splitlines()
                          if l.startswith("v ")])*.01
        feet = verts[verts[:,2] < .012]
        assert len(feet)>32 and min(feet[:,2])>=-.001
        assert abs(a["position_en_m"][2]-_Z)<.001 and not a["pitch_deg"] and not a["roll_deg"]
        plane = np.array(_bearing_basis(a["bearing_deg"]))
        for side in (-1,1):
            sole = feet[feet[:,1]*side>0,:2]*a["size_m"][:2]
            en = sole@plane + np.asarray(a["position_en_m"][:2])-origin[:2]
            xy = en@np.array([FWD,RIGHT]).T
            hull = cv2.convexHull(px(xy))
            assert .012 < cv2.contourArea(hull)/scale**2 < .039
            cv2.fillConvexPoly(mask,hull,0)
            corners.append(xy.mean(axis=0).round(4).tolist())
    near = cv2.distanceTransform(mask,cv2.DIST_L2,5)/scale
    mask.fill(255)
    for cx,cy,w,h in ([(5.42,y,1.42,.23) for y in _GATES]+[
            (4.32,.87,.806,.806),(6.86,.62,1.11,1.98),
            (2.617,3.526,1.09,.077),(2.617,-3.526,1.09,.077),
            (7.,-5.88,10.,.21),(7.,5.78,10.,.21)]):
        cv2.rectangle(mask,tuple(px([cx-w/2,cy-h/2])),tuple(px([cx+w/2,cy+h/2])),0,-1)
    fixed = cv2.distanceTransform(mask,cv2.DIST_L2,5)/scale
    ao = (.44*np.exp(-near/.014)+.14*np.exp(-near/.089)
          +.29*np.exp(-fixed/.025)+.14*np.exp(-fixed/.18))
    return np.minimum(.62,ao),corners


def _pavers(scene, root, mb):
    # An unwrapped floor, with each physical panel receiving its own stone
    # inclusions. Traffic wears the two open gate lanes, away from the column.
    n = _SIZE
    ramp = (np.arange(n,dtype="f")+.5)*(_EXTENT/n)
    y,x = ramp[:,None]+_Y0, ramp[None,:]+_X0
    rng = np.random.default_rng(3701)
    def noise(h,w=None):
        return cv2.resize(rng.standard_normal((h,w or h),dtype="f"),(n,n),interpolation=cv2.INTER_CUBIC)
    ao,feet = _contacts(scene,root)
    ux,uy = (x-2.19)/.8,(y-.19)/.8
    joints = np.minimum(abs(ux-np.round(ux)),abs(uy-np.round(uy)))
    grout = np.clip(1.25-140*joints,0,1)
    bevel = np.clip(1.13-65*joints,0,1)
    chunks = rng.uniform(-7.,6.,(23,23)).astype("f")[np.floor(uy).astype(int)+11,np.floor(ux).astype(int)+1]
    wear = np.exp(-((x-4.61)/3.75)**2)*sum(np.exp(-((y-c)/.235)**2) for c in (-1.925,-1.145))
    quartz = noise(n)
    flecks = noise(1163)
    texture = (chunks+quartz*7.8+4.9*flecks+2.68*noise(77)
               -22*np.maximum(quartz-1.15,0)-55*grout-11*bevel-6.5*wear)
    # Scrape arcs and scuffs live in roughness as well as base colour.
    scuffs = np.zeros((n,n),np.float32)
    for i in range(570):
        pt = (int(rng.normal(402,199)),int(rng.normal(894,219)))
        cv2.ellipse(scuffs,pt,(int(rng.integers(4,20)),int(rng.integers(3,10))),
                    float(rng.uniform(0,180)),0,float(rng.uniform(17,112)),float(rng.uniform(.14,1)),1)
    scuffs = cv2.GaussianBlur(scuffs,(3,3),.57)
    rgb = ((texture-29*scuffs)[...,None]+np.array([137.,135.,128.],dtype="f"))*(1-ao[...,None])
    rough = (.378+.031*noise(42)+.029*quartz+.162*grout+.021*chunks/6
             -.085*wear+.097*scuffs+.077*ao).clip(.18,.76)
    dy,dx = np.gradient(9.6*bevel+2.2*grout-.041*texture)
    normal = np.stack((127.5+4.6*dx,127.5-4.6*dy,255-.095*(dx*dx+dy*dy)),axis=2)
    key = "r37_lobby"
    args = dict(texture_id=_store(scene,root,key,rgb,True),
                roughness_texture_id=_store(scene,root,key+"_r",np.repeat((255*rough)[:,:,None],3,2),False),
                normal_texture_id=_store(scene,root,key+"_n",normal,False))
    local = _local(mb)
    count = 0
    for old,new in ((_FLOOR,key),(_EDGE,key+"_border")):
        scene["materials"][new] = dict(scene["materials"][old],**args)
        out = []
        for tri in mb._faces_by_mat.pop(old):
            corners = []
            for vi,_,ni in tri:
                u,v,z = local[vi-1]
                uv = ((u-_FACE-_X0)/_EXTENT,1-(-v-_Y0)/_EXTENT)
                assert abs(z-_Z)<.001 and min(uv)>0 and max(uv)<1
                mb._uvs.append(uv)
                corners.append((vi,len(mb._uvs),ni))
            out.append(tuple(corners))
        mb._faces_by_mat[new] = out
        count += len(out)
    assert count==98
    return feet


def _display(active):
    im = Image.new("RGB",(432,512),"#07121c" if active else "#110f18")
    d = ImageDraw.Draw(im)
    color = "#60eebd" if active else "#ec7b66"
    d.rounded_rectangle((9,9,422,502),27,outline="#416677",width=4)
    d.rectangle((27,29,409,88),fill="#1a3444")
    _text(d,(46,59),"亦庄线",32,"#cedede")
    for i in range(3):
        d.rounded_rectangle((319+27*i,65-i*10,335+27*i,74),3,fill=color)
    if active:
        d.rounded_rectangle((117,187,268,285),radius=14,outline=color,width=11)
        d.rectangle((118,214,263,232),fill=color)
        for j in range(3):
            r = 31+j*23
            d.arc((269-r,227-r,269+r,227+r),311,409,fill=color,width=9)
    else:
        d.ellipse((137,149,295,307),outline=color,width=16)
        d.rounded_rectangle((167,218,265,238),6,fill=color)
    _text(d,(216,376),"请刷卡" if active else "暂停服务",63,color,"mm")
    _text(d,(216,452),"TAP CARD" if active else "CLOSED",30,"#c9d8dc","mm",False)
    return im


def _fixtures(scene, root, mb):
    hall = _Hall(mb,None)
    mats = scene["materials"]
    for a,b in ((True,"r37_tap"),(False,"r37_closed")):
        mats[b] = dict(mats["r30_entry"],texture_id=_store(scene,root,b,_display(a),True),
                       emissive_strength=1.77,roughness=.153,specular=.56)
    for j,y in enumerate(_GATES):
        active = j>1
        # Keep the original smoked blue bezel. Shift the legible part of the
        # LCD 1.8 mm along its surface normal, well inside the metal housing.
        def pt(u,v):
            x = 4.886+.163*(v-.5)
            return _p(x,y+.139*(u-.5),1.8188+(x-4.79)*.134)
        mb.add_quad(pt(0,0),pt(1,0),pt(1,1),pt(0,1),
                    "r37_tap" if active else "r37_closed",
                    uvs=((0,0),(1,0),(1,1),(0,1)))
        # Gaskets at the lower scanner, inclined reader screw heads and a
        # narrow contactless strip. No protrusion into either lane.
        for sign in (-1,1):
            hall.box(4.618,y+sign*.075,1.285,.009,.006,.17,_SATIN)
            hall.box(4.607,y+sign*.08,1.407,.025,.006,.061,_GUN)
            for x in (4.787,5.038):
                z = 1.8134+(x-4.79)*.134
                mb.add_cylinder(*_p(x,y+sign*.087,z),.004,.0036,.0023,_STEEL,segments=10)
        hall.box(4.616,y,1.435,.023,.153,.025,_SATIN)
        plate = Image.new("RGB",(384,180),"#17262d")
        d = ImageDraw.Draw(plate)
        d.rounded_rectangle((7,7,377,173),14,outline="#869297",width=5)
        _text(d,(89,92),"0"+str(j+1),82,"#f3ebde","mm")
        d.line((168,26,168,154),fill="#536671",width=3)
        _text(d,(268,91),"进站" if active else "停用",61,"#82dfbb" if active else "#d7bcae","mm")
        key = f"r37_gate_{j+1}"
        mats[key] = dict(mats["r30_entry"],texture_id=_store(scene,root,key,plate,True),
                         emissive_textured=False,emissive_color=[0,0,0],emissive_strength=0.,roughness=.39)
        mb.add_textured_panel(*_p(4.617,y,1.409),.132,.059,ST_BRG+180,key,_GUN,.016)
        for s in (-1,1):
            hall.tube((4.602,y+s*.07,1.420),(4.606,y+s*.07,1.420),.0028,_STEEL)
        hall.box(4.594,y,1.218,.037,.112,.01,_GUN)

    # Supply a countertop terminal, card slot, receipt tray and a fixed
    # intercom ring inside the existing customer service window.
    hall.box(6.303,.659,1.782,.132,.247,.019,_GUN)
    hall.box(6.313,.671,1.797,.052,.068,.105,_SATIN)
    hall.box(6.294,.67,1.882,.049,.249,.155,_GUN)
    price = Image.new("RGB",(485,273),"#15242a")
    d = ImageDraw.Draw(price)
    d.rectangle((9,9,475,264),outline="#3f5f64",width=5)
    _text(d,(240,90),"乘客服务",68,"#c2ded2","mm")
    _text(d,(240,189),"欢迎咨询",52,"#83d7ce","mm",False)
    key = "r37_window"
    mats[key] = dict(mats["r30_entry"],texture_id=_store(scene,root,key,price,True),
                     emissive_strength=.84,roughness=.18)
    mb.add_textured_panel(*_p(6.269,.67,1.959),.218,.125,ST_BRG+180,key,_GUN,.006)
    for i in range(3):
        hall.box(6.297,.40,1.781+i*.008,.123,.136,.006,_SATIN if i!=1 else _GUN)
    for j in range(16):
        a = j*np.pi/8
        y,z = .124+.043*np.sin(a),1.86+.043*np.cos(a)
        hall.tube((6.244,y,z),(6.251,y,z),.0031,_GUN)
    # A matte reveal and polished threshold edge break the large dark box.
    hall.box(6.269,.496,1.756,.092,.73,.014,_STEEL)
    for i in range(5):
        hall.box(6.253,.40,1.688+i*.011,.008,.119,.006,_GUN)


def finish_fare(scene, folder):
    if scene.get("r37_fare"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"]=="R26_Concourse")
    mb = MeshBuilder(spec["id"])
    _retain(mb,(root/spec["obj_path"]).read_text("utf8"),Counter())
    feet = _pavers(scene,root,mb)
    _fixtures(scene,root,mb)
    assert len(mb.materials_used)<=64 and set(mb.materials_used)<=scene["materials"].keys()
    rel = "meshes/R26_Concourse_r37.obj"
    mb.export_obj(root/rel)
    spec.update(obj_path=rel,materials=mb.materials_used)
    scene.setdefault("r37_meshes",[]).append(mb.name)
    scene["r37_fare"] = dict(contacts=feet,slots=len(mb.materials_used),readers=4)
