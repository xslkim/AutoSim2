"""Grounded local wayfinding, two fare-entry lanes and the foyer light balance.

Sign artwork and internal passenger-flow states are scenic approximations.
They do not represent current operating instructions from the transit agency.
"""
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r11_shelter import _text
from .a1_r13_mall import _retain, _xy
from .a1_r26_concourse import _Hall, _p, ST_BRG
from .roads_streetscape import RJ_BRG
from .street_life import _add_tube_3d


def _bridge_print(reverse):
    h,w = 1440,1024
    y,x = np.ogrid[:h,:w]
    rng=np.random.default_rng(304+reverse)
    shade=1-.16*y/h-.14*(x/w)**3
    edge=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    shade += rng.normal(0,.008,(1,w))
    shade = shade+rng.normal(0,.012,(h,w))-.16*np.exp(-edge/22.)
    sun=np.array([183,41,39]) if not reverse else np.array([166,37,35])
    im=Image.fromarray((shade[...,None]*sun).clip(0,255).astype("uint8"))
    d=ImageDraw.Draw(im)
    white,amber,red=(251,240,216),(237,189,117),(144,30,31)
    d.line((72,97,954,97),amber,5)
    _text(d,(73,165),"北京亦庄",49,white)
    _text(d,(950,165),"YIZHUANG  /  BEIJING",32,amber,"rm",False)
    _text(d,(69,342),"荣京东街",138,white)
    _text(d,(73,478),"RONGJING DONGJIE",54,white,bold=False)
    d.rectangle((75,591,954,595),amber)
    _text(d,(72,698),"人行过街天桥" if not reverse else "无障碍电梯",78,white)
    _text(d,(75,804),"文明出行   礼让行人" if not reverse else "请优先照顾有需要的乘客",42,white,bold=False)
    for a in [120,795]:
        d.rectangle((a,955,a+114,1206),outline=amber,width=7)
        d.rectangle((a+17,980,a+97,1183),outline=amber,width=3)
        d.line((a+57,980,a+57,1183),amber,3)
    d.line((235,981,795,981),amber,6)
    d.line((235,1030,795,1030),amber,13)
    for i in range(27):
        a=249+20*i
        d.line((a,981,a,1030),amber,3)
    for a in (317,717):
        d.rectangle((a,1030,a+14,1205),amber)
    d.line((77,1207,951,1207),amber,5)
    for a in range(420,605,42):
        d.polygon(((a,1187),(a+20,1187),(a+30,1132),(a+15,1132)),white)
    d.rounded_rectangle((77,1267,949,1350),6,white)
    _text(d,(111,1306),"地铁亦庄线",36,red)
    _text(d,(912,1306),"荣京东街站  A1",36,red,"rm")
    return im


def _lanes():
    """Two inward lanes. Keep the original stop display deeper in the booth."""
    im=Image.new("RGB",(1480,220),(12,15,16))
    d=ImageDraw.Draw(im)
    for i,c in enumerate((330,1110)):
        for y in range(36,191,7):
            for x in range(c-70,c+71,7):
                a=(y-36)/7
                b=abs(x-c)/7
                on=(0<=a<=12 and abs(b-min(a,9))<2.35 or a>=3 and b<2)
                d.ellipse((x-3,y-3,x+3,y+3),(23,253,123) if on else (17,35,27))
        _text(d,(c+113,90),"进站",51,"#75edb2")
        _text(d,(c+113,147),"ENTRY",28,"#80dfa9",bold=False)
    d.line((740,29,740,190),"#394343",3)
    return im


def _service():
    im=Image.new('RGB',(1536,128),(89,23,37))
    d=ImageDraw.Draw(im)
    _text(d,(50,58),"乘 客 服 务 中 心",73,"#f9ebe4")
    _text(d,(1487,67),"Customer Service",61,"#eedcdf","rm",False)
    return im


def _register(scene,folder):
    mats=scene["materials"]
    for key,im in (("r30_avenue",_bridge_print(False)),("r30_lift",_bridge_print(True)),
                   ("r30_service",_service()),("r30_entry",_lanes())):
        rel=f"textures/{key}.png"
        im.save(folder/rel,compress_level=3)
        scene["textures"].append(dict(id=key,path=rel,srgb=True,source="generated"))
        led=key=="r30_entry"
        mats[key]=dict(mats["r28_area"],texture_id=key,emissive_strength=1.32 if led else 0.,
                       emissive_color=[.86,1.,.93] if led else [0.]*3,emissive_textured=led,
                       roughness=.29 if led else .48)
    mats["foyer_escalator_bright_deck"].update(base_color=[.40,.44,.46],
            metallic=.47,roughness=.315,emissive_strength=0.,emissive_color=[0.,0.,0.])
    mats["foyer_daylight_well"].update(emissive_strength=.36,base_color=[.59,.68,.71])
    mats["foyer_ceiling_warm"].update(emissive_strength=1.07)
    mats["bj_sign_foyer_wayfinding"].update(emissive_strength=1.27)


def _directory():
    mb=MeshBuilder("R30_Directory")
    satin,frame="r15_satin","foyer_gunmetal_dark"
    for sign,art in ((-1,"r30_avenue"),(1,"r30_lift")):
        def panel(x,z,w,h,d,mat):
            mb.add_box(*_xy(96.22+x,15.30+sign*d),z,w,.023,h,mat,
                       bearing_deg=RJ_BRG,bottom=True)
        panel(0.,1.145,.987,1.375,.197,frame)
        mb.add_textured_panel(*_xy(96.22,15.30+sign*.214),1.831,.934,1.323,
                              RJ_BRG+sign*90,art,frame,.012)
        for side in (-1,1):
            panel(side*.476,1.153,.018,1.356,.213,satin)
            panel(0.,1.823+side*.667,.934,.016,.213,satin)
            for z in (1.21,2.46):
                x=96.22+side*.476
                _add_tube_3d(mb,(*_xy(x,15.30+sign*.224),z),
                    (*_xy(x,15.30+sign*.229),z),.007,frame,sides=8)
    return mb


def _concourse(spec,folder):
    # Physically replace only the four diagonal bars on the two active card readers.
    cross=MeshBuilder()
    old=_Hall(cross,None)
    for y in (-1.54,-.76):
        for side in (-1,1):
            old.tube((4.601,y-side*.031,1.262),(4.601,y+side*.031,1.328),
                     .007,"r18_signal_red_edge")
    pos=[f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x,y,z in cross._verts]
    remove=Counter((mat,*(pos[i-1] for i,_,_ in face))
        for mat,faces in cross._faces_by_mat.items() for face in faces)
    mb=MeshBuilder(spec["id"])
    _retain(mb,(folder/spec["obj_path"]).read_text("utf8"),remove)
    if not remove or any(remove.values()):
        raise RuntimeError("Unexpected topology on the entry gates")
    hall=_Hall(mb,None)
    for y in (-1.54,-.76):
        top=(4.601,y,1.334)
        for dv,z in ((0,1.257),(-.035,1.297),(.035,1.297)):
            hall.tube(top,(4.601,y+dv,z),.008,"r18_signal_green_edge")
    mb.add_textured_panel(*_p(5.804,-1.52,2.4),1.48,.22,ST_BRG+180,
        "r30_entry","foyer_plinth_kickplate",.009)
    for i in range(14):
        x=8.15+i*5.10/14
        z=.96+i*2.94/14
        hall.box(x+.004,.18,z+.105,.032,.797,.019,"r28_bronze")
        for side in (-1,1):
            hall.box(x+.16,.18+side*.382,z+.106,.327,.024,.02,"r28_bronze")
    mb.add_textured_panel(*_p(6.324,.55,2.613),1.78,.149,ST_BRG+180,
                            "r30_service","foyer_booth_burgundy",.009)
    hall.box(6.303,.494,1.768,.188,.73,.012,"r15_satin")
    hall.box(6.315,.127,1.772,.121,.139,.138,"foyer_gunmetal_dark")
    for j in range(5):
        hall.box(6.252,.127,1.812+.013*j,.006,.094,.005,"r15_satin")
    hall.tube((6.332,.123,1.904),(6.32,.123,2.03),.006,"r15_satin")
    hall.tube((6.32,.123,2.03),(6.26,.123,2.054),.006,"r15_satin")
    hall.tube((6.26,.123,2.054),(6.228,.123,2.061),.014,"foyer_gunmetal_dark")
    for i in range(5):
        x=8.68+.48*i
        hall.box(x,.851,1.47,.026,.029,2.19,"r15_satin")
    for z in (1.51,2.56,3.58):
        hall.box(9.65,.846,z,2.403,.024,.031,"r15_satin")
    return mb


def finish_directory(scene,folder):
    ids=scene.setdefault("r30_meshes",[])
    if "R30_Directory" in ids:
        return
    root=Path(folder)
    _register(scene,root)
    spec=next(m for m in scene["custom_meshes"] if m["id"]=="R26_Concourse")
    entry=next(x for x in scene["props"] if x.get("mesh_id")==spec["id"])
    shift=np.asarray(entry["position_en_m"])
    for light in scene["r09_local_lights"]:
        if np.linalg.norm(light["position_en_m"]-shift-_p(5,0,2)) < 9.:
            light["lumens"]=round(light["lumens"]*.69,1)
            light["kelvin"]=max(4520,light["kelvin"])
    hall=_concourse(spec,root)
    case=_directory()
    for mb in (hall,case):
        rel=f"meshes/{mb.name}_r30.obj"
        mb.export_obj(root/rel)
        ids.append(mb.name)
        if mb is hall:
            spec.update(obj_path=rel,materials=mb.materials_used)
        else:
            scene["custom_meshes"].append(dict(spec,id=mb.name,obj_path=rel,materials=mb.materials_used))
            scene["props"].append(dict(entry,id=mb.name,mesh_id=mb.name,position_en_m=[0.,0.,0.],
                material=mb.materials_used[0],tags=[mb.name],material_overrides={}))
            scene["r09_import_normals"].append(mb.name)
    template=next(v for v in scene["cameras"] if v["id"]=="MallAcross")
    for name,x,y,z,b,p,f,ref in (
            ("MallFrame",40.35,-5.54,2.51,137.62,2.16,107.28,"S06"),
            ("BridgeLane",90.12,9.45,2.53,63.9,1.9,81.3,"S03")):
        scene["cameras"].append(dict(template,id=name,position_en_m=[*_xy(x,y),0.],
            height_above_surface_m=z,bearing_deg=b,pitch_deg=p,hfov_deg=f,
            description=ref+" estimated roadway viewpoint"))
