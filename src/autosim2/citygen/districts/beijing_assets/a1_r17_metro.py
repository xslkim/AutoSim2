"""Original six-car Yizhuang commuter set. Local metres, +X towards the lit cab.

The origin is at railhead height, midway between the two middle cars.
Only the mesh, generated materials and dimensions are registered here. The
caller selects a track and drives a single actor along the elevated alignment.
"""
from __future__ import annotations

from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.texture_gen import load_cjk_font
from .a1_r06_life import _Part
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices


MID = "R17_Metro"
PITCH, HALF, GAUGE = 18.60, 9.108, 1.435
TREAD = (GAUGE+.070)*.5  # R17 portal measures gauge between the inner rail faces.
SHELL, BELT, GLASS = "r17_carbody", "r17_rose", "r17_windows"
SCREEN, BADGE = "r17_destination", "r17_line"
TRIM, BLACK, STEEL, GREY = "r17_bright", "r17_seal", "r17_steel", "r17_chassis"
LAMP, TAIL, ROOF, WINDSCREEN = "r17_headlamp", "r17_taillamp", "r17_roof", "r17_cab_glass"


def _artwork():
    # A local, simulated matrix destination. No real fleet number or logo.
    mask=Image.new("L",(192,30))
    pen=ImageDraw.Draw(mask)
    for text,x,size in (("亦庄线",31,18),("荣京东街",133,27)):
        pen.text((x,14),text,font=load_cjk_font(size,"sans_bold"),anchor="mm",fill=255)
    pen.polygon([(63,12),(69,12),(69,9),(76,15),(69,21),(69,18),(63,18)],255)
    sign=Image.new("RGB",(768,120),"#0c1214")
    pen=ImageDraw.Draw(sign)
    for i,v in enumerate(mask.getdata()):
        if v>66:
            x,y=(i%192)*4,(i//192)*4
            pen.rectangle((x,y,x+2,y+2),fill=(255,141+v//6,38))
    badge=Image.new("RGB",(768,112),"#bd215b")
    pen=ImageDraw.Draw(badge)
    pen.text((16,51),"亦庄线",fill="white",font=load_cjk_font(86,"sans_bold"),anchor="lm")
    pen.text((307,56),"YIZHUANG LINE",fill="#fff5f7",font=load_cjk_font(55,"sans"),anchor="lm")
    yield SCREEN,sign
    yield BADGE,badge

    # Low-contrast cabin shapes and a lit ceiling behind opaque smoked glass.
    # Real view-dependent highlights come from the metallic/roughness shader.
    w,h=2048,256
    x=(np.arange(w,dtype="f")[None,:]+.5)/w
    y=(np.arange(h,dtype="f")[:,None]+.5)/h
    glow=17.*np.exp(-((y-.145)/.018)**2)+9.*np.exp(-((y-.205)/.012)**2)
    posts=(.5+.5*np.cos(tau*(x*13+y*.101)))**18
    bands=7.*np.cos(tau*(x*6+.103*y))+5.*np.sin(tau*(x*3+.171*y))
    shade=np.clip(.45+3.*(y-.66),0.,1.)
    light=45.+31.*(1.-y)+glow+bands-10.*posts-11.*shade
    light-=6.*(1.+np.sin(tau*17*x))*np.exp(-((y-.77)/.145)**2)
    rgb=np.clip(light[...,None]+np.array([-9.,2.,12.]),0.,255.)
    yield GLASS,Image.fromarray(rgb.astype("uint8"))
    x=x[:,:512]*4.
    haze=31.+32.*(1.-y)**1.38+3.*np.sin(tau*(x+.21*y))
    beam=np.exp(-((x+.48*y-.824)/.142)**2)
    edge=np.exp(-((y-.182)/.022)**2)
    cab=haze+7.*beam+4.*edge-5.*np.exp(-((y-.844)/.11)**2)
    rgb=np.clip(cab[...,None]+np.array([-9.,3.,12.]),0.,255.)
    yield WINDSCREEN,Image.fromarray(rgb.astype("uint8"))


def _materials(scene,folder):
    mats=scene["materials"]
    for name,rgb,metal,rough in (
            (SHELL,(.786,.798,.801),.52,.305),(ROOF,(.644,.663,.692),.53,.42),
            (TRIM,(.883,.887,.865),.43,.26),(STEEL,(.451,.472,.503),.69,.32),
            (GREY,(.218,.233,.249),.53,.48),(BELT,(.747,.125,.354),.23,.287),
            (BLACK,(.071,.085,.106),.15,.37),(GLASS,(.223,.287,.352),.47,.153),
            (WINDSCREEN,(.151,.218,.275),.35,.124),(SCREEN,(.078,.098,.104),.16,.30),
            (BADGE,(.747,.125,.354),.23,.287),(LAMP,(.882,.933,1.),.21,.16),
            (TAIL,(.927,.054,.044),.23,.22)):
        mat=mats[name]=dict(mats["metal_dark"],base_color=list(rgb),roughness=rough,
                    metallic=metal,specular=.67 if name in (WINDSCREEN,GLASS) else .49,
                    translucent_glass=False,opacity=1.,source="generated")
        if name in (LAMP,TAIL):
            mat.update(emissive_color=list(rgb),emissive_strength=3.4 if name==LAMP else 1.74)
    for key,im in _artwork():
        rel=f"textures/{key}.png"
        im.save(folder/rel)
        scene["textures"].append(dict(id=key,path=rel,source="generated",srgb=True))
        mats[key].update(texture_id=key,uv_scale=[1.,1.],texture_tint_linear=[1.,1.,1.],
                         emissive_textured=key==SCREEN,emissive_strength=2.8 if key==SCREEN else 0.)


def _round(p,mat,project,w,h,r,steps=3,phase=0.):
    """Radius-cornered inset in viewer-right/up coordinates."""
    def corner(x,z):
        u=.5+x/w
        if mat==GLASS:
            u=phase+x/9.1
        return project(x,z),(u,.5+z/h)
    pts=[]
    for j,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(steps+1):
            angle=(j+i/steps)*pi/2
            pts.append(corner(a*(w/2-r)+r*cos(angle),b*(h/2-r)+r*sin(angle)))
    center,uv=corner(0.,0.)
    for i,(pt,t) in enumerate(pts):
        prev,q=pts[i-1]
        p.mb.add_triangle(center,prev,pt,mat,uvs=(uv,q,t))


def _side(p,d,x,z,w,h,y,mat,r=.04,steps=3):
    def project(a,b):
        return x-d*a,d*y,z+b
    if r:
        _round(p,mat,project,w,h,r,steps,phase=.45-x/11.)
    else:
        p.mb.add_quad(*(project(a*w,b*h) for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))),
                      mat,uvs=((0.,0.),(1.,0.),(1.,1.),(0.,1.)))


def _body(p,cab):
    # Height, width at that height, finish up to the next knuckle.
    profile=((.748,1.107,GREY),(.779,1.245,STEEL),(.872,1.329,SHELL),
             (1.05,1.365,SHELL),(1.435,1.365,BELT),(1.657,1.365,TRIM),
             (1.707,1.365,STEEL),(1.797,1.365,BLACK),(2.962,1.365,SHELL),
             (3.112,1.365,TRIM),(3.178,1.349,SHELL),(3.255,1.309,SHELL),
             (3.323,1.242,ROOF),(3.379,1.124,ROOF),(3.414,.912,ROOF),
             (3.434,.613,ROOF),(3.442,0.,ROOF))

    def ring(t,y,z):
        if t<0:
            return -HALF,y,z
        if not cab:
            return HALF,y,z
        # Tuck both shoulders into the raked, gently convex front mask.
        u=y*(1.-.173*t**3)
        # Sweep the belt and roof reveal around the corner without steps.
        z+={1.707:-.031,1.797:-.085,2.962:.224,3.112:.1,3.178:.063}.get(z,0.)*t*t
        return 8.49+t*(_nose(u,z)-8.49),u,z

    ends=(-1.,0.,.375,.664,.849,.946,1.) if cab else (-1.,1.)
    for a,b in zip(ends,ends[1:]):
        for d in (-1,1):
            for (z,w,mat),(v,q,_) in zip(profile,profile[1:]):
                p.mb.add_quad(ring(a,d*w,z),ring(b,d*w,z),ring(b,d*q,v),ring(a,d*q,v),
                              mat,flip=d>0)
        p.mb.add_quad(ring(a,-1.107,.748),ring(b,-1.107,.748),
                      ring(b,1.107,.748),ring(a,1.107,.748),GREY,flip=True)
    for t in (-1.,1.):
        # Segment the nose across the car so the curved glass can sit close
        # to the underlying skin without a floating frame at the corners.
        count=10 if cab and t>0 else 1
        for (z,w,mat),(v,q,_) in zip(profile,profile[1:]):
            for i in range(count):
                a,b=-1+2*i/count,-1+2*(i+1)/count
                pt=(ring(t,w*a,z),ring(t,w*b,z),ring(t,q*b,v),ring(t,q*a,v))
                if q==0.:
                    p.mb.add_triangle(*pt[:3],mat,flip=t<0)
                else:
                    p.mb.add_quad(*pt,mat,flip=t<0)


def _nose(y,z):
    return 9.357-.114*max(0.,z-1.435)-.055*y*y-.19*max(0.,.997-z)


def _cab(p,front):
    def pt(y,z,depth=.022):
        return _nose(y,z)+depth,y,z
    def patch(mat,y,z,w,h,r,depth):
        _round(p,mat,lambda a,b:pt(a+y,b+z,depth),w,h,r,steps=4)
    # Two curved panes supported by a fine centre mullion. The visor and
    # wipers project in front of the panes and follow the nose rake.
    for d in (-1,1):
        patch(WINDSCREEN,.519*d,2.393,.984,1.072,.131,.037)
        patch(BLACK,.533*d,2.859,.906,.054,.017,.044)
        p.link(GREY,pt(d*.208,1.83,.053),pt(d*.472,2.079,.07),.021,n=7)
        p.link(BLACK,pt(d*.381,1.986,.079),pt(d*.891,2.448,.079),.019,n=7)
        patch(BLACK,.817*d,1.593,.498,.251,.106,.035)
        patch(STEEL,.826*d,1.595,.407,.172,.072,.045)
        for offset in (-.082,.082):
            patch(LAMP if front else TAIL,d*(.825+offset),1.6,.125,.114,.05,.06)
        patch(TRIM if front else TAIL,d*.836,1.457,.326,.029,.012,.048)
        patch(BLACK,d*.891,1.034,.339,.111,.045,.022)
        patch(GREY,d*.891,1.038,.28,.049,.02,.039)
        for i in range(3):
            patch(STEEL,d*.386,1.169+.052*i,.378,.018,.007,.017)
        patch(TAIL if not front else TRIM,d*.925,3.123,.14,.047,.021,.027)
    patch(BLACK,0.,3.044,1.734,.254,.084,.023)
    patch(SCREEN,0.,3.043,1.48,.212,.034,.068)
    patch(BADGE,0.,1.548,.969,.147,.016,.027)
    patch(BLACK,0.,.932,.689,.322,.088,.048)
    # Recessed plough and coupler shelf below the cab overhang.
    p.shell(GREY,[(.412,8.882,0.,.172,.783),(.48,8.911,0.,.241,.948),
                  (.703,8.957,0.,.316,1.081),(.779,8.939,0.,.324,1.095)],20,.39)
    p.box(8.368,0.,.553,1.104,1.433,.21,BLACK)
    for z in (.574,.642):
        p.box(9.219,0.,z,.069,1.627,.028,STEEL)
    p.box(9.338,0.,.789,.234,.409,.207,GREY)
    p.box(9.462,0.,.806,.031,.356,.168,STEEL)
    p.box(9.478,0.,.841,.013,.187,.08,BLACK)
    for d in (-1,1):
        p.link(GREY,(9.28,d*.363,.886),(9.394,d*.532,.831),.048)
        p.link(STEEL,(9.395,d*.532,.831),(9.429,d*.532,.835),.066,n=10)


def _sides(p,cab):
    for d in (-1,1):
        def patch(x,z,w,h,y,mat,r=.04,n=3):
            _side(p,d,x,z,w,h,y,mat,r,n)
        for x in (-6.435,-2.145,2.145,6.435):
            patch(x,2.058,1.503,2.07,1.373,BLACK,.081)
            for hand in (-1,1):
                q=x+hand*.361
                patch(q,2.056,.696,2.012,1.38,SHELL,.058,2)
                patch(q,1.546,.695,.222,1.384,BELT,0.)
                patch(q,2.396,.525,1.005,1.386,BLACK,.103)
                patch(q,2.396,.456,.929,1.392,GLASS,.086)
                patch(q,1.126,.545,.026,1.388,STEEL,0.)
                patch(x+.094*hand,1.794,.03,.097,1.389,GREY,0.)
            p.box(x,d*1.374,1.008,1.523,.052,.038,STEEL)
            p.box(x,d*1.373,3.091,1.554,.049,.038,TRIM)
            patch(x,3.058,.061,.027,1.391,TAIL,.011,2)
        windows=[(x+dx,1.221) for x in (-4.29,0.,4.29) for dx in (-.669,.669)]
        windows += [(-8.091,1.428),(7.981, .921) if cab else (8.091,1.428)]
        for x,w in windows:
            cockpit=cab and x>7.4
            patch(x,2.38,w+.078,1.08,1.374,STEEL,.098)
            patch(x,2.38,w+.045,1.053,1.38,BLACK,.09)
            patch(x,2.38,w,.993,1.385,WINDSCREEN if cockpit else GLASS,.077)
            if not cockpit:
                patch(x,2.654,w,.028,1.39,BLACK,0.)
                patch(x+.201,2.677,.121,.018,1.397,TRIM,0.)
            if abs(x)>7.4:
                patch(x,1.546,.924,.144,1.382,BADGE,0.)
        for x in (-4.29,0.,4.29):
            patch(x,2.381,.056,1.142,1.386,TRIM,0.)
            for z in (1.111,1.178,1.245,1.312):
                patch(x,z,2.632,.011,1.369,STEEL,0.)
            patch(x,1.238,.019,.369,1.372,STEEL,0.)
        patch(0.,3.025,1.51,.216,1.378,BLACK,.039)
        patch(0.,3.025,1.343,.187,1.386,SCREEN,.024)
        if cab:
            for x in (7.314,8.478):
                patch(x,1.829,.017,1.55,1.387,GREY,0.)
            patch(7.417,1.719,.062,.165,1.383,STEEL,.025)
            patch(7.416,1.718,.028,.116,1.397,BLACK,.012)
        else:
            patch(8.932,1.89,.021,1.519,1.372,STEEL,0.)
        patch(-8.932,1.89,.021,1.519,1.372,STEEL,0.)
        p.box(-.23,d*1.346,3.16,17.565,.062,.038,TRIM)
        p.box(-.23,d*1.318,.894,17.58,.049,.046,STEEL)


def _running_gear(p):
    # Two two-axle bogies. Peak tread radius is at the rail-centre contact.
    r=.352
    for center in (-6.054,6.054):
        p.box(center,0.,.513,2.573,1.741,.226,GREY)
        for d in (-1,1):
            p.box(center,d*1.018,.386,2.545,.182,.195,GREY)
            p.box(center,d*1.033,.547,1.001,.231,.191,BLACK)
            for t in (-1,1):
                p.link(STEEL,(center+t*.557,d*1.114,.49),
                       (center+t*.323,d*1.171,.762),.038)
        for x in (center-1.058,center+1.058):
            p.link(GREY,(x,-1.117,r),(x,1.117,r),.09,n=8)
            for d in (-1,1):
                profile=((-.064,.265),(-.057,.344),(0.,r),(.054,.345),(.067,.305),(.058,.241))
                rings=[[(x+rad*cos(t),d*(TREAD+y),r-rad*sin(t))
                        for t in (tau*i/20 for i in range(20))] for y,rad in profile]
                p.mb.add_loft(rings,STEEL,flip=d<0)
                p.link(GREY,(x,d*(TREAD-.064),r),(x,d*(TREAD+.058),r),.267,n=16)
                p.link(STEEL,(x,d*1.041,r),(x,d*1.163,r),.117,n=10)
    for x,l in ((-3.17,2.02),(-.875,1.92),(1.178,1.671),(3.235,1.806)):
        p.box(x,0.,.371,l,2.121,.375,GREY)
        for d in (-1,1):
            p.box(x,d*1.065,.408,l-.078,.047,.276,STEEL)
            for z in (.466,.529,.592):
                p.box(x,d*1.095,z,l*.721,.018,.024,BLACK)


def _roof(p,car):
    for x in (-5.74,5.74):
        p.shell(ROOF,[(3.387,x,0.,2.057,.992),(3.579,x,0.,1.994,.953),
                      (3.631,x,0.,1.922,.875)],20,.34)
        for d in (-1,1):
            p.box(x,d*.961,3.459,3.516,.052,.096,GREY)
            p.box(x,d*.991,3.498,3.535,.011,.014,STEEL)
            p.mb.add_cylinder(x+d*.746,0.,3.631,.542,.53,.022,GREY,segments=20)
            for j in range(-4,5):
                p.box(x+d*.746+j*.107,0.,3.653,.028,1.016-.026*j*j,.017,STEEL)
        for d in (-1,1):
            for k in range(4):
                p.box(x+d*(1.421+.111*k),0.,3.632,.062,1.408,.029,STEEL)
    p.box(0.,0.,3.44,2.062,1.209,.063,ROOF)
    for d in (-1,1):
        p.box(0.,d*.799,3.411,7.86,.065,.082,STEEL)
        p.box(d*2.586,0.,3.438,.839,1.056,.049,TRIM)
    if car%2:
        p.shell(TRIM,[(3.503,.22,0.,.296,.213),(3.567,.22,0.,.235,.178),
                      (3.606,.22,0.,.162,.104)],12,.65)


def _car(index):
    mb=MeshBuilder()
    p=_Part(mb,(0.,0.),0.,90.)
    cab=index in (0,5)
    _body(p,cab)
    _sides(p,cab)
    _running_gear(p)
    _roof(p,index)
    if cab:
        _cab(p,index==5)
    return mb


def _build():
    mb=MeshBuilder(MID)
    for index in range(6):
        part=_car(index)
        shift=PITCH*(index-2.5)
        sign=-1. if index==0 else 1.
        points=[(shift+sign*x,sign*y,z) for x,y,z in part._verts]
        for mat,faces in part._faces_by_mat.items():
            for f in faces:
                mb.add_triangle(*(points[i-1] for i,_,_ in f),mat,
                                uvs=tuple(part._uvs[k-1] for _,k,_ in f))
        if index==5:
            continue
        # Flexible walk-through diaphragms and a recessed coupler, with real
        # gaps around the tapered roof shoulders at each pair of car ends.
        center=shift+PITCH/2
        rings=[]
        for j in range(11):
            x=center+(j-5)*.039
            y=1.087+.066*(j%2)
            z=3.173+.064*(j%2)
            rings.append([(x,a,b) for a,b in ((y,.982),(y,z-.164),(y-.159,z),
                         (-y+.159,z),(-y,z-.164),(-y,.982),(-y+.092,.891),(y-.092,.891))])
        mb.add_loft(rings,BLACK)
        mb.add_box(center,0.,.654,.461,.432,.188,GREY,bottom=True)
    _smooth(mb)
    share_smooth_vertices(mb)
    return mb


def finish_metro(scene,folder):
    """Register one movable mesh with no actor, keyframes or changes to the track."""
    if any(m["id"]==MID for m in scene["custom_meshes"]):
        return
    folder=Path(folder)
    _materials(scene,folder)
    mesh=_build()
    rel=f"meshes/{MID}.obj"
    mesh.export_obj(folder/rel)
    scene["custom_meshes"].append(dict(id=MID,obj_path=rel,category="prop",
                                       materials=mesh.materials_used,source="generated"))
    for key in ("r17_meshes","r09_import_normals"):
        listing=scene.setdefault(key,[])
        if MID not in listing:
            listing.append(MID)
    scene["r17_metro"]=dict(mesh_id=MID,car_count=6,car_pitch_m=PITCH,gauge_m=GAUGE,
                            wheel_radius_m=.352,tread_offset_m=TREAD,
                            length_m=111.969,width_m=2.80,height_m=3.67)
