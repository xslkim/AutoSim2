"""A1 corridor bus shelter. Scenic public-space graphics, no route or timetable data.

Call finish_shelter before the common Nanite selection. The opaque frame and
translucent windscreen are separate meshes, authored in absolute ENU metres.
"""
from __future__ import annotations

from math import cos, sin, pi
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.texture_gen import load_cjk_font
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point
from .street_life import _add_tube_3d


_INK="#153644"
_TEAL="#136865"
_PAPER="#fff4d9"
_RED="#bc342d"
_HEADER="r11_stop_name"
_GUIDE="r11_stop_guide"
_POSTER="r11_yizhuang_poster"


def _text(draw,pos,text,size,fill,anchor="lm",bold=True):
    draw.text(pos,text,fill=fill,font=load_cjk_font(size,"sans_bold" if bold else "sans"),
              anchor=anchor)


def _bus(draw,x,y,size,light,dark):
    """Front-elevation bus pictogram, drawn from simple curves."""
    def rect(a,b,w,h,r,color):
        draw.rounded_rectangle((x+a*size,y+b*size,x+(a+w)*size,y+(b+h)*size),
                               radius=size*r,fill=color)
    rect(.15,.75,.15,.23,.052,light)
    rect(.70,.75,.15,.23,.052,light)
    rect(.08,.02,.84,.854,.148,light)
    rect(.15,.217,.70,.36,.043,dark)
    rect(.31,.089,.38,.066,.032,dark)
    for side in (.18,.70):
        rect(side,.674,.126,.124,.055,dark)


def _header():
    im=Image.new("RGB",(2048,256),_INK)
    g=ImageDraw.Draw(im)
    g.rectangle((0,0,260,256),fill=_RED)
    _bus(g,39,35,185,_PAPER,_RED)
    _text(g,(310,111),"荣 京 东 街 站",138,_PAPER)
    g.line((1266,48,1266,206),fill="#7b9ea2",width=4)
    _text(g,(1322,87),"北京  ·  亦庄",64,_PAPER)
    _text(g,(1322,175),"RONGJING DONGJIE",51,"#b9d9d6",bold=False)
    return im


def _guide():
    im=Image.new("RGB",(640,1536),_PAPER)
    g=ImageDraw.Draw(im)
    g.rectangle((0,0,640,244),fill=_RED)
    _bus(g,35,48,142,_PAPER,_RED)
    _text(g,(208,88),"公交候车",78,_PAPER)
    _text(g,(211,178),"BUS STOP",47,_PAPER,bold=False)
    _text(g,(320,355),"荣京东街站",102,_INK,"mm")
    _text(g,(320,470),"Rongjing Dongjie",45,_TEAL,"mm",False)
    g.rectangle((0,570,640,692),fill=_TEAL)
    _text(g,(42,628),"周边地标",59,_PAPER)
    _text(g,(588,636),"NEARBY",35,_PAPER,"rm",False)
    for j,(a,b) in enumerate((("大族广场","Han's Plaza"),("宏达中路","Hongda Zhonglu"),
                              ("地铁荣京东街站","Rongjing Dongjie Subway"))):
        y=715+j*169
        g.rounded_rectangle((38,y+39,97,y+98),13,fill=_RED if j==2 else _TEAL)
        g.ellipse((56,y+56,79,y+79),fill=_PAPER)
        _text(g,(127,y+51),a,59,_INK)
        _text(g,(127,y+115),b,32,_TEAL,bold=False)
        g.line((37,y+155,602,y+155),fill="#d0c4a9",width=3)
    _text(g,(320,1301),"请在盲道外候车",53,_INK,"mm")
    g.rectangle((0,1399,640,1536),fill=_INK)
    _text(g,(320,1461),"北 京    ·    亦 庄",46,_PAPER,"mm")
    return im


def _poster():
    """Original illustrated winter viaduct, train, red facade and street trees."""
    im=Image.new("RGB",(1024,1280),_PAPER)
    g=ImageDraw.Draw(im)
    g.ellipse((600,123,981,504),fill="#ea5e37")
    _text(g,(56,71),"北京   /   亦庄",39,_TEAL)
    _text(g,(46,212),"冬日",178,_INK)
    _text(g,(46,393),"亦庄",178,_TEAL)
    for j,(x,y,w) in enumerate(((0,660,127),(152,544,126),(305,592,152),
                                (480,447,99),(599,565,150),(798,520,81),(911,441,116))):
        g.rectangle((x,y,x+w,933),fill="#96bfbd" if j%2 else "#b9d3c8")
        for z in range(y+17,811,23):
            g.line((x+8,z,x+w-8,z),fill=_PAPER,width=5)
    for x in range(340,968,150):
        def pt(t,h):
            return (x+t,632-(x+t)*.17+h)
        for inset,color in ((0,_INK),(6,_PAPER)):
            g.polygon([pt(t,h) for t,h in (
                (inset,84-inset),(inset,23),(19+inset,inset),(128-inset,inset),
                (143-inset,19),(143-inset,84-inset))],fill=color)
        for k in range(4):
            a=14+30*k
            g.polygon((pt(a,19),pt(a+20,19),pt(a+20,46),pt(a,46)),fill=_TEAL)
        g.line((pt(7,61),pt(135,61)),fill=_RED,width=9)
        for s in (29,109):
            g.ellipse((pt(s-11,76),pt(s+11,100)),fill=_INK)
    for x in (223,742):
        y=781-x*.17
        g.polygon(((x-66,y-28),(x+66,y-28),(x+21,y+42),
                   (x+21,1053),(x-25,1053),(x-25,y+42)),fill=_INK)
    g.polygon(((0,732),(1024,558),(1024,616),(0,790)),fill=_INK)
    g.line((0,748,1024,574),fill="#c2d7c7",width=7)
    g.polygon(((416,837),(1024,746),(1024,1106),(416,1106)),fill=_RED)
    for x in range(431,1024,22):
        g.line((x,843-.15*(x-416),x,1095),fill="#e98557",width=6)
    g.rectangle((679,929,885,1105),fill=_INK)
    for x in range(693,881,47):
        g.rectangle((x,944,x+35,1094),fill="#f4bd62")
    # Bare trees at two scales and prints of snow across the illustration.
    def branch(x,y,angle,l,w):
        xx,yy=x+l*sin(angle),y-l*cos(angle)
        g.line((x,y,xx,yy),fill=_TEAL,width=w)
        if w>=4:
            for d in (-1,1):
                branch(xx,yy,angle+.42*d+.105,l*(.74 if d<0 else .65),int(w*.68))
    for x,l in ((123,219),(337,147),(966,110)):
        branch(x,1105,-.09,l,19)
    rng=Random(1182)
    for _ in range(111):
        x,y=rng.randrange(1024),rng.randrange(52,1056)
        if x>455 or y>519:
            r=rng.randrange(2,7)
            g.ellipse((x-r,y-r,x+r,y+r),fill=_PAPER)
    g.rectangle((0,1095,1024,1280),fill=_INK)
    _text(g,(513,1179),"出行有礼   暖意同行",84,_PAPER,"mm")
    return im


def build_shelter():
    """Fixed footprints keep the waiting pair and the R08 walk behind clear."""
    mb=MeshBuilder("R11_Shelter")
    glass=MeshBuilder("R11_ShelterGlass")
    metal="metal_silver_clad"
    dark="portal_metal_dark"
    steel="foyer_stainless_interior"
    lamp="r09_mall_line"
    base=.160
    rear=18.88

    def xy(s,r):
        return _line_point(RJ_ORIGIN,RJ_BRG,s,r)

    def box(s,r,z,l,w,h,m):
        mb.add_box(*xy(s,r),base+z,l,w,h,m,bearing_deg=RJ_BRG,bottom=True)

    def bolt(s,r,z,radius,h,m,n=8):
        mb.add_cylinder(*xy(s,r),base+z,radius,radius,h,m,segments=n,cap_bottom=True)

    def tube(p,q,radius,m,n=8):
        def en(t):
            return (*xy(*t[:2]),base+t[2])
        _add_tube_3d(mb,en(p),en(q),radius,m,n)

    def panel(s,r,z,w,h,offset,material):
        mb.add_textured_panel(*xy(s,r),base+z,w,h,(RJ_BRG+offset)%360,
                              material,dark,.019)

    # A folded metal rain hood with contrasting fascia, bracket plates,
    # service panels, strip luminaires, drip edge and rear rainwater leader.
    box(46.,18.172,2.672,7.72,2.012,.109,steel)
    box(46.,18.162,2.782,7.782,2.094,.042,metal)
    for r in (17.13,19.189):
        box(46.,r,2.606,7.804,.088,.236,dark)
        box(46.,r-.047,2.614,7.812,.021,.035,metal)
    for s in (42.14,49.86):
        box(s,18.16,2.615,.07,2.031,.238,dark)
    for j in range(12):
        s=42.496+j*.637
        box(s,18.16,2.644,.628,1.93,.028,"office_facade_light")
        if j%3!=2:
            box(s,17.67,2.61,.589,.182,.039,dark)
            box(s,17.67,2.6,.524,.114,.014,lamp)
    box(45.03,17.072,2.505,3.24,.089,.423,dark)
    panel(45.03,17.017,2.719,3.168,.396,-90,_HEADER)
    supports=(42.39,44.57,46.92,49.61)
    for s in supports:
        box(s,rear,-.019,.314,.304,.078,steel)
        box(s,rear,.059,.225,.243,.246,dark)
        box(s,rear,.302,.184,.209,.041,metal)
        box(s,rear,.333,.142,.162,2.30,steel)
        box(s,rear-.089,.33,.065,.021,2.249,metal)
        for ds in (-.123,.123):
            for dr in (-.117,.117):
                bolt(s+ds,rear+dr,.059,.019,.021,metal,6)
        box(s,18.185,2.518,.123,1.948,.117,dark)
        tube((s,18.83,2.144),(s,18.214,2.55),.047,steel)
        for dx in (-.077,.077):
            box(s+dx,rear,2.296,.022,.201,.306,metal)
    bolt(42.53,19.013,.144,.042,2.50,steel,12)
    tube((42.53,19.013,.165),(42.53,19.172,.09),.042,steel)
    for z in (.35,1.52,2.41):
        bolt(42.53,19.013,z,.049,.028,metal,12)

    # Divided windscreen with edge channels and etched safety dots. No solid
    # placeholder behind the glass. One plane per bay uses the two-sided MI.
    for a,b in zip(supports[:2],supports[1:3]):
        mid=(a+b)*.5
        span=b-a-.149
        for z in (.264,2.373):
            box(mid,rear,z,span,.092,.073,dark)
            box(mid,rear-.051,z+.012,span,.02,.026,metal)
        pts=[(*xy(s,rear),base+z) for s,z in
             ((a+.07,.325),(b-.07,.325),(b-.07,2.389),(a+.07,2.389))]
        glass.add_quad(*pts,"arch_glass_clear",uvs=((0,0),(1,0),(1,1),(0,1)),flip=True)
        for i in range(15):
            box(mid+span*(i-7)/15,rear-.009,1.19,.061,.009,.042,"white_plaster_aged")

    # Two bench bays with raised seat slats, inclined backs and rounded arms.
    for s in (42.88,44.59,46.29):
        box(s,18.423,-.013,.18,.492,.072,steel)
        for r in (18.25,18.59):
            bolt(s,r,.056,.021,.02,metal,6)
        box(s,18.46,.059,.104,.222,.323,dark)
        box(s,18.407,.371,.119,.485,.058,steel)
        tube((s,18.616,.41),(s,18.696,.848),.031,dark)
        tube((s,18.612,.65),(s,18.276,.65),.021,metal)
        for i in range(5):
            def arc(j):
                t=j*pi/10
                return s,18.276-.067*sin(t),.583+.067*cos(t)
            tube(arc(i),arc(i+1),.021,metal)
        tube((s,18.209,.586),(s,18.209,.47),.021,metal)
    box(44.585,18.43,.316,3.819,.096,.101,dark)
    for j in range(5):
        box(44.585,18.216+.095*j,.425,3.88,.082,.045,"warm_wood")
    for j in range(3):
        box(44.585,18.617+.014*j,.563+.095*j,3.88,.045,.081,"warm_wood")

    # Double-faced backlit winter poster and a separate stop name panel.
    box(48.262,rear,.24,2.48,.212,2.159,dark)
    for d in (-1,1):
        panel(48.262,rear+d*.114,1.323,1.633,2.041,90*d,_POSTER)
        for k in (-1,1):
            x=48.262+k*.854
            box(x,rear+d*.112,.281,.041,.051,2.093,metal)
            for i in range(4):
                box(x+.061*k*(i+1),rear+d*.108,.421,.024,.036,1.775,steel)
            box(x+.205*k,rear+d*.123,.359,.014,.02,1.934,lamp)
    for s in (47.323,49.18):
        box(s,rear,-.015,.188,.211,.26,dark)
        box(s,rear,.013,.234,.261,.074,steel)

    # Traffic-side guide can be read along the avenue from either direction.
    # The nearest edge is behind the tactile band at r=16.43..16.87.
    x,r=50.80,17.991
    box(x,r,-.021,.357,1.057,.122,steel)
    box(x,r,.093,.227,.905,.231,dark)
    box(x,r,.32,.189,.994,2.269,metal)
    box(x,r,2.589,.238,1.027,.053,dark)
    for d in (-1,1):
        panel(x+.105*d,r,1.456,.882,2.119,90-90*d,_GUIDE)
        box(x+d*.109,r,.345,.025,.971,.026,dark)
        for dr in (-.397,.397):
            bolt(x+.142*d,r+dr,.101,.021,.022,metal,6)
    box(x,r-.504,.334,.193,.018,2.245,dark)
    box(x,r-.516,2.203,.165,.014,.359,"lantern_red")
    return mb,glass


def finish_shelter(scene,folder):
    """Register R11 pictures, opaque structure and separately extracted glass."""
    folder=Path(folder)
    mats=scene["materials"]
    for key,make,strength in ((_POSTER,_poster,.43),(_HEADER,_header,.28),(_GUIDE,_guide,.21)):
        rel=f"textures/{key}.png"
        make().save(folder/rel,compress_level=3)
        scene["textures"].append(dict(id=key,path=rel,srgb=True,source="generated"))
        mats[key]=dict(mats["metal_silver_clad"],texture_id=key,
                       normal_texture_id=None,roughness_texture_id=None,uv_scale=[1.,1.],
                       base_color=[1.,1.,1.],texture_tint_linear=[1.,1.,1.],
                       roughness=.48,metallic=.0,specular=.29,emissive_textured=True,
                       emissive_color=[1.,.975,.922],emissive_strength=strength)
    opaque,glass=build_shelter()
    for mb in (opaque,glass):
        rel="meshes/"+mb.name+".obj"
        mb.export_obj(folder/rel)
        scene["custom_meshes"].append(dict(id=mb.name,obj_path=rel,category="prop",
                                           source="generated",materials=mb.materials_used))
        scene["props"].append(dict(id=mb.name,kind="mesh",mesh_id=mb.name,
                                   position_en_m=[0.,0.,0.],bearing_deg=90.,cast_shadow=mb is opaque,
                                   source="generated",category="props"))
