"""Rongjing A1 square. Four original, schematic public-space prints.

Retain the R05 position. The modest yaw towards Hongda and the frame
dimensions are scenic estimates, not survey measurements. No photo pixels
or external artwork enter the prints.
"""
from collections import Counter
from math import cos, pi, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r05_forecourt as court
from . import a1_r15_rail as rail
from . import a1_r26_streetkit as kit
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r11_shelter import _bus, _text
from .a1_r13_mall import _retain
from .roads_streetscape import RJ_BRG


NAME = "R28_Notice"
CENTER = court.xy(152.9, 34.1)
AZ = RJ_BRG + 24.
INK, TEAL, JADE = "#183640", "#10615d", "#36937f"
PAPER, OAT, GOLD, RED = "#f9f6e9", "#f3ecd9", "#e5b648", "#ae422f"
BLUE = "#175885"
FRAME, EDGE, STEEL, SEAL = "r28_bronze", "r26_folded_steel", "r15_satin", "r05_rubber"
MAP, PARK, SQUARE, WALK = ("r28_"+x for x in ("area", "parking", "square", "walk"))


def _remove(spec, folder):
    """Match whole source triangles. Never crop unrelated objects by extent."""
    mid = spec["id"]
    old = MeshBuilder()
    if mid == kit.LIFE:
        court._plaza(old)
        count = 260
    elif mid == "yizhuang_viaduct":
        rail._equipment(old)
        count = 288
    else:
        for s in (151.65, 154.15):
            kit._back(old, s)
        count = 3784
    # Only the legacy board geometry in these three local generators.
    az = radians(RJ_BRG)
    a = np.array([[sin(az), cos(az)], [cos(az), -sin(az)]])
    sr = (np.asarray(old._verts)[:, :2] - CENTER) @ a
    hit = np.all(abs(sr) < (2.55, .31), axis=1)
    pos = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x,y,z in old._verts]
    remove = Counter((mat, *(pos[i-1] for i,_,_ in f)) for mat, fs in old._faces_by_mat.items()
                     for f in fs if all(hit[i-1] for i,_,_ in f))
    if sum(remove.values()) != count:
        raise ValueError(f"{mid} unexpected original notice topology")
    out = MeshBuilder(mid)
    _retain(out, (folder/spec["obj_path"]).read_text(encoding="utf8"), remove)
    if any(remove.values()):
        raise ValueError(f"{mid} missing original notice faces")
    return out


def _sheet(title, sub, color, number):
    im = Image.new("RGB", (1536, 1024), PAPER)
    g = ImageDraw.Draw(im)
    g.rectangle((0,0,1535,159), color)
    g.rectangle((0,159,1535,168), GOLD)
    g.rounded_rectangle((40,31,141,131), 10, PAPER)
    _text(g,(91,80),number,57,color,"mm")
    _text(g,(180,80),title,79,PAPER)
    _text(g,(1491,56),"北京亦庄   /   荣京东街",37,PAPER,"rm")
    _text(g,(1491,110),sub,26,"#c5dfda","rm",False)
    return im, g


def _footer(g, title, right, color=INK):
    g.rectangle((0,943,1536,1024), color)
    _text(g,(45,980),title,35,PAPER)
    _text(g,(1490,981),right,28,PAPER,"rm",False)


def _dot(g,x,y,n,ink=TEAL):
    g.ellipse((x-27,y-27,x+27,y+27),ink,outline=PAPER,width=4)
    _text(g,(x,y-2),str(n),29,PAPER,"mm")


def _area():
    """Schematic in the district's s/r frame. Up the page is northwest."""
    im,g = _sheet("荣京东街片区图","NEIGHBOURHOOD MAP",INK,"01")
    g.rectangle((36,201,1087,907),"#dfe8d4")
    for x,w in ((53,153),(220,224),(458,173),(643,176),(935,136)):
        for y,h in ((220,122),(357,108),(591,163),(766,119)):
            g.rounded_rectangle((x,y,x+w,y+h),13,"#d1d4c8",outline="#c3cabb",width=2)
            g.rectangle((x+12,y+13,x+w-14,y+41),"#e5e3d8")
            g.rectangle((x+12,y+42,x+39,y+h-13),"#e5e3d8")
    for xy in (((878,201),(878,907)),((36,527),(1087,527))):
        for w,c in ((102,"#b9c4b6"),(96,"#fffef6"),(4,"#deb661")):
            g.line(xy,c,width=w)
    # Yizhuang Line runs immediately west of Hongda Middle Road.
    g.line(((795,202),(795,906)),BLUE,width=13)
    g.rounded_rectangle((746,714,843,898),12,BLUE)
    _text(g,(795,770),"A1",41,PAPER,"mm")
    _text(g,(795,844),"地铁",34,PAPER,"mm")
    g.rounded_rectangle((55,606,331,866),24,"#e7c896")
    g.rounded_rectangle((78,623,300,774),15,"#efe2c4")
    _text(g,(191,709),"大族广场",38,INK,"mm")
    g.rectangle((521,435,551,624),TEAL)
    g.rectangle((514,440,569,463),JADE)
    g.rectangle((514,597,569,620),JADE)
    _text(g,(328,521),"荣 京 东 街",42,INK,"mm")
    for j,t in enumerate("宏达中路"):
        _text(g,(878,268+50*j),t,38,INK,"mm")
    g.rounded_rectangle((586,593,745,660),10,JADE)
    _text(g,(665,625),"停车区",32,PAPER,"mm")
    for x,y,n in ((352,617,1),(536,415,2),(778,713,3),(156,820,4)):
        _dot(g,x,y,n)
    g.line(((787,656),(691,713),(566,713)),RED,width=5)
    g.rounded_rectangle((485,681,687,749),12,RED)
    _text(g,(586,712),"您在这里",34,PAPER,"mm")
    g.ellipse((758,629,816,687),RED,outline=PAPER,width=5)
    g.ellipse((778,649,796,667),PAPER)
    # North is clockwise from the top of the diagram by 31.7 degrees.
    g.ellipse((64,226,178,340),PAPER)
    g.polygon(((144,245),(115,308),(114,286),(92,295)),INK)
    _text(g,(187,247),"北",29,INK)
    _text(g,(1127,246),"地标索引",44,TEAL)
    for i,(title,sub) in enumerate((("公交候车区","BUS STOP"),("人行天桥","FOOTBRIDGE"),
                                    ("地铁 A1 口","SUBWAY"),("大族广场","HAN’S PLAZA"))):
        y=351+123*i
        _dot(g,1154,y,i+1)
        _text(g,(1200,y-3),title,37,INK)
        _text(g,(1200,y+43),sub,24,TEAL,bold=False)
        g.line((1120,y+78,1491,y+78),"#c6d4c8",width=2)
    g.line((1123,851,1180,851),BLUE,width=12)
    _text(g,(1199,851),"地铁亦庄线",34,INK)
    _footer(g,"荣京东街站   A1 口   ·   站前广场","位置示意图   /   非等比例绘制")
    return im


def _bicycle(g,x,y,r,ink):
    def pt(a,b):
        return round(x+a*r), round(y+b*r)
    def line(points,c,w):
        g.line([pt(*v) for v in points],c,width=round(r*w),joint="curve")
    for u in (-1.59,1.59):
        g.ellipse([pt(u-1,-1),pt(u+1,1)],PAPER,outline=INK,width=round(r*.115))
        for j in range(7):
            a=pi*j/7
            line(((u-.9*cos(a),-.9*sin(a)),(u+.9*cos(a),.9*sin(a))),"#91aba2",.019)
    line(((-1.59,0),(-.34,-1.23),(.025,0),(-1.59,0)),ink,.145)
    line(((-.34,-1.23),(-.41,-1.56)),ink,.125)
    line(((-.78,-1.59),(-.03,-1.59)),INK,.154)
    line(((.025,0),(1.07,-1.32),(1.59,0)),ink,.144)
    line(((1.07,-1.32),(.97,-1.9),(.62,-1.95)),INK,.10)
    g.polygon([pt(1.22,-1.79),pt(2.2,-1.79),pt(2.05,-1.29),pt(1.31,-1.29)],ink)
    g.ellipse([pt(-.21,-.23),pt(.25,.23)],INK)
    line(((.02,0),(.22,.35),(.49,.35)),INK,.07)


def _parking():
    im,g=_sheet("文明骑行   有序停放","BICYCLE PARKING",TEAL,"02")
    g.rounded_rectangle((38,201,827,909),24,"#dceadf")
    g.ellipse((523,252,709,438),GOLD)
    for j,(x,h,w) in enumerate(((60,184,101),(184,231,73),(271,185,98),
                                 (396,324,110),(539,137,96),(663,226,140))):
        g.rectangle((x,614-h,x+w,614),"#afcebe" if j%2 else "#c7ddce")
    g.rectangle((38,605,827,800),"#bad5c6")
    g.polygon(((144,655),(785,655),(744,745),(89,745)),PAPER,outline=JADE,width=6)
    _bicycle(g,442,568,122,JADE)
    _text(g,(430,842),"车入位   ·   路畅通",54,TEAL,"mm")
    for i,(a,b,c) in enumerate((("入栏停放","请将车辆停在划线区域内","同向摆放，留出取车空间"),
                              ("让出盲道","保持人行通道和坡道畅通","不在地铁出入口停车"),
                              ("下车推行","通过站前广场时请慢行","留意身边的老人和儿童"))):
        y=250+236*i
        _dot(g,904,y,i+1)
        _text(g,(965,y-2),a,52,INK)
        _text(g,(965,y+68),b,34,TEAL,bold=False)
        _text(g,(965,y+118),c,34,TEAL,bold=False)
        if i!=2:
            g.line((878,y+176,1484,y+176),"#aec9bb",width=3)
    _footer(g,"站前广场   /   非机动车停放提示","请在指定区域内停放车辆",TEAL)
    return im


def _square():
    im,g=_sheet("地铁荣京东街站","STATION FORECOURT",BLUE,"A1")
    g.rectangle((37,200,1499,686),"#d7e7e6")
    g.ellipse((1151,235,1340,424),"#f5cc74")
    for i in range(3):
        x=98+i*125
        g.rectangle((x,259+37*i,x+104,597),"#9fc0c4")
        for j in range(4):
            g.rectangle((x+11+22*j,277+37*i,x+19+22*j,563),"#bcd6d3")
    g.rectangle((38,557,1497,685),"#b5d4c7")
    g.rectangle((380,325,1159,637),"#994a39")
    for j in range(49):
        x=395+15.5*j
        g.rectangle((x,331,x+7,630),"#b46648")
    g.rectangle((622,459,904,633),INK)
    g.rectangle((655,523,874,637),"#647e82")
    _text(g,(767,488),"荣 京 东 街",36,PAPER,"mm")
    for k in range(4):
        g.rectangle((602-k*14,625+12*k,927+k*14,633+12*k),PAPER)
    # A foreshortened guideway entering the red louvred station.
    g.polygon(((628,435),(879,435),(1149,202),(426,202)),INK)
    g.polygon(((657,416),(856,416),(1065,202),(501,202)),"#8eaaac")
    g.polygon(((712,416),(774,416),(807,202),(669,202)),INK)
    g.rectangle((1065,474,1329,541),BLUE)
    _text(g,(1196,506),"A1  出入口",39,PAPER,"mm")
    for x in (1080,1315):
        g.rectangle((x,541,x+6,649),INK)
    for x in (206,1376):
        g.rectangle((x-7,452,x+7,643),INK)
        g.ellipse((x-74,362,x+74,525),JADE)
    for i,(title,sub) in enumerate((("地铁亦庄线","YIZHUANG LINE"),("站前广场","STATION SQUARE"),
                                    ("宏达中路","HONGDA ZHONGLU"))):
        x=61+490*i
        _text(g,(x,782),title,51,INK)
        _text(g,(x,849),sub,29,BLUE,bold=False)
        if i:
            g.line((x-39,746,x-39,875),"#a5bdb5",width=3)
    _footer(g,"荣京东街   ×   宏达中路","进站请留意现场导向标识",BLUE)
    return im


def _walk():
    im,g=_sheet("广场步行导览","WALKING GUIDE",INK,"02")
    g.rectangle((43,207,1493,541),"#e2e8db")
    g.line((188,375,1349,375),TEAL,width=12)
    for i,(a,b) in enumerate((("大族广场","商业街区"),("公交站","候车区"),("人行天桥","过街通道"),
                              ("停车区","非机动车"),("地铁站","A1 口"))):
        x=190+289*i
        g.ellipse((x-40,335,x+40,415),PAPER,outline=TEAL,width=8)
        g.ellipse((x-16,359,x+16,391),RED if i==4 else JADE)
        _text(g,(x,275),a,45,INK,"mm")
        _text(g,(x,470),b,36,TEAL,"mm",False)
    for i,(head,lines) in enumerate((("公交换乘",("沿荣京东街步行至候车区","请按站牌提示排队候车")),
                                     ("骑行接驳",("取车时请留意往来行人","离开停车区后再骑行")))):
        x=44+740*i
        g.rounded_rectangle((x,597,x+704,885),18,OAT)
        if i==0:
            _bus(g,x+31,662,154,BLUE,OAT)
        else:
            _bicycle(g,x+109,764,32,TEAL)
        _text(g,(x+224,664),head,46,INK)
        for j,line in enumerate(lines):
            _text(g,(x+224,740+53*j),line,32,TEAL,bold=False)
    _footer(g,"荣京东街南侧   ·   步行与接驳","沿街地标示意   /   非等比例绘制")
    return im


def _prints(scene, folder):
    """Unlit paper in a semi-gloss protective sleeve, with edge dust."""
    mats = scene["materials"]
    mats[FRAME] = dict(mats[EDGE], texture_tint_linear=[.24,.20,.17], roughness=.52)
    mats["r28_stool"] = dict(mats["r20_transit_blue"], base_color=[.275,.614,.771],
                             metallic=0., roughness=.54, specular=.32)
    for i,(key,art) in enumerate(((MAP,_area),(PARK,_parking),(SQUARE,_square),(WALK,_walk))):
        rgb = np.array(art(), dtype=np.float32)
        h,w = rgb.shape[:2]
        rng = np.random.default_rng(280491+i)
        y, x = np.ogrid[0:h,0:w]
        edge = np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
        dust = np.exp(-edge/13.) * (11.+4.*rng.normal(size=(h,w)))
        fleck = rng.normal(size=(h,w))*1.13
        rgb += (fleck-dust)[...,None]
        rel = f"textures/{key}.png"
        Image.fromarray(rgb.clip(0,255).astype("uint8")).save(folder/rel,compress_level=3)
        scene["textures"].append(dict(id=key,path=rel,srgb=True,source="generated"))
        mats[key] = dict(mats["metal_silver_clad"], texture_id=key, texture_tint_linear=[1.]*3,
                         base_color=[1.]*3, roughness=.39, specular=.39, metallic=0.,
                         roughness_texture_id=None, normal_texture_id=None, uv_scale=[1.,1.],
                         emissive_strength=0., emissive_textured=False)


def _face(p, x, side, material):
    """+Y looks towards the junction. Image right reverses on that side."""
    p.box(x,side*.075,.951,2.067,.018,1.402,SEAL)
    p.box(x,side*.086,.960,2.048,.019,1.384,EDGE)
    p.mb.add_quad(*(p.p(x-side*u,side*.098,z) for u,z in
                    ((-1.012,.977),(1.012,.977),(1.012,2.326),(-1.012,2.326))),
                  material,uvs=((0.,0.),(1.,0.),(1.,1.),(0.,1.)))
    for k in (-1,1):
        u = x+k*1.023
        p.box(u,side*.098,.947,.026,.023,1.408,FRAME)
        p.box(x+k*1.009,side*.105,.979,.004,.007,1.342,STEEL)
        # Hinges on the left as seen by the reader, latches on the right.
        if k == side:
            for z in (1.132,1.989):
                p.box(u,side*.108,z,.044,.016,.129,EDGE)
                p.link(FRAME,(u,side*.122,z-.006),(u,side*.122,z+.135),.011,n=10)
                p.link(STEEL,(u,side*.122,z+.038),(u,side*.122,z+.048),.012,n=10)
        else:
            for z in (1.247,2.054):
                p.link(STEEL,(u,side*.106,z),(u,side*.119,z),.0115,n=12)
                p.box(u,side*.119,z-.0011,.011,.003,.0022,SEAL)
    for z in (.951,2.324):
        p.box(x,side*.099,z,2.024,.024,.028,FRAME)
        p.box(x,side*.109,z+.013,2.02,.006,.004,STEEL)


def _case(mb,x,front,road):
    p = _Part(mb,_Part(mb,CENTER,0.,AZ).p(x,0.,0.)[:2],0.,AZ)
    for k in (-1,1):
        u=k*1.104
        kit._press(p,u,0.,((.158,.252,.285,.03),(.252,.244,.279,.03),
                           (.272,.211,.248,.026)), "concrete_dark")
        kit._press(p,u,0.,((.269,.214,.247,.027),(.288,.214,.247,.027),
                           (.294,.198,.229,.026)), EDGE)
        for i in (-1,1):
            for j in (-1,1):
                p.link(STEEL,(u+i*.079,j*.091,.288),(u+i*.079,j*.091,.311),.012,n=6)
        kit._press(p,u,0.,((.285,.117,.153,.012),(.339,.117,.153,.012),
                           (.35,.107,.141,.009),(2.508,.107,.141,.009)),FRAME)
        p.box(u+k*.054,0.,.35,.007,.086,2.115,EDGE)
        for side in (-1,1):
            p.box(u,side*.072,.354,.063,.009,2.122,FRAME)
            for z in (.389,1.094,2.269):
                p.link(EDGE,(u,side*.076,z),(u,side*.083,z),.009,n=8)
        for z in (1.032,2.239):
            p.box(k*1.047,0.,z,.087,.17,.093,EDGE)
        for side in (-1,1):
            p.link(FRAME,(u,side*.053,2.374),(u,side*.191,2.512),.016,n=8)
    # Separate powder-coated spine, two access leaves, drainage and drip cap.
    kit._press(p,0.,0.,((.874,2.041,.123,.018),(.891,2.081,.147,.019),
                        (2.388,2.081,.147,.019),(2.41,2.049,.13,.017)),FRAME)
    p.box(0.,0.,2.414,2.145,.108,.061,EDGE)
    for sign in (-1,1):
        p.box(0.,sign*.075,.883,2.078,.047,.067,FRAME)
        p.box(0.,sign*.083,2.355,2.075,.06,.055,FRAME)
        for i in range(6):
            p.box(-.865+i*.346,sign*.1,.903,.076,.005,.009,SEAL)
    _face(p,0.,-1,front)
    _face(p,0.,1,road)
    kit._press(p,0.,0.,((2.487,2.354,.425,.026),(2.501,2.398,.496,.03),
                        (2.563,2.398,.496,.03),(2.581,2.37,.479,.027),
                        (2.617,2.289,.332,.022)),FRAME)
    for sign in (-1,1):
        p.box(0.,sign*.244,2.494,2.346,.018,.021,EDGE)
        p.box(0.,sign*.251,2.492,2.339,.011,.008,STEEL)


def _stool(mb):
    """Small moulded blue stool beside the outer leg, off the main walking line."""
    at = _Part(mb,CENTER,0.,AZ).p(2.927,-.069,0.)
    p = _Part(mb,at[:2],0.,AZ-18.)
    blue = "r28_stool"
    for i in (-1,1):
        for j in (-1,1):
            rings = []
            for z,r,s in ((.161,.148,.027),(.184,.145,.027),(.428,.113,.024),
                          (.495,.102,.041)):
                rings.append([p.p(i*r+x*s,j*r+y*s,z) for x,y in
                              ((1,.78),(.78,1),(-.78,1),(-1,.78),(-1,-.78),
                               (-.78,-1),(.78,-1),(1,-.78))])
            mb.add_loft(rings,blue,cap_start=True,cap_end=True)
        p.box(.109*i,0.,.419,.025,.227,.082,blue)
        p.box(0.,.109*i,.419,.227,.025,.082,blue)
    kit._press(p,0.,0.,((.486,.285,.285,.032),(.497,.304,.304,.036),
                        (.534,.304,.304,.036),(.547,.284,.284,.032)),blue)
    kit._press(p,0.,0.,((.547,.083,.027,.012),(.548,.076,.02,.009)),SEAL)


def finish_notice(scene,folder):
    """After R27. Keep all original OBJ files for older builds."""
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    if NAME in specs:
        return
    retained = [_remove(specs[mid],root) for mid in (kit.LIFE,"yizhuang_viaduct",kit.KIT)]
    notice = MeshBuilder(NAME)
    _case(notice,-1.226,MAP,WALK)
    _case(notice,1.226,PARK,SQUARE)
    _stool(notice)
    _smooth(notice)
    share_smooth_vertices(notice)
    _prints(scene,root)
    for mb in (*retained,notice):
        if not set(mb.materials_used) <= scene["materials"].keys():
            raise ValueError(f"Missing material on {mb.name}")
        rel = f"meshes/{mb.name}_r28_notice.obj"
        mb.export_obj(root/rel)
        if mb is notice:
            template = next(p for p in scene["props"] if p.get("mesh_id")==kit.LIFE)
            scene["custom_meshes"].append(dict(id=NAME,obj_path=rel,materials=mb.materials_used,
                                                category="prop",source="generated"))
            scene["props"].append(dict(template,id=NAME,mesh_id=NAME,material_overrides={},
                                       tags=[NAME],cast_shadow=True))
            scene.setdefault("r09_import_normals",[]).append(NAME)
        else:
            specs[mb.name].update(obj_path=rel, materials=mb.materials_used)
        ids = scene.setdefault("r28_meshes",[])
        if mb.name not in ids:
            ids.append(mb.name)
