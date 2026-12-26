"""Han's Plaza, scenic dimensions in Rongjing street coordinates.

This final IR pass retains the original ground-floor lobby, shop interiors,
forecourt, surrounding buildings and separate translucent actor. The graphics
and the tower glazing maps are drawn from scratch; no photographs are loaded.
"""
from collections import Counter
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.texture_gen import load_cjk_font
from .a1_r09_storefront import _Face, DARK, SILVER, STEEL, PALE, SLATE, STRIP, BRASS
from .a1_r09_curtain import _edges, _gallery, LEVELS, BACK
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point
from .station_viaduct import _add_3d_channel_text

OPAQUE = "beijing_etown_buildings"
GLASS = "r06_glazing_mall"
COAT = "r13_hans_coating"
IGU = "r13_hans_igu"
EDGE = "r13_hans_edge"
NAME = "r13_hans_name"
SEAM = "r13_hans_seam"
LED = "r13_hans_display"
WALL = "r13_hans_sheet"
POSTER = "r13_hans_window"
TOWER = "r13_hans_tower"


def _xy(s, r):
    return _line_point(RJ_ORIGIN, RJ_BRG, s, r)


def _old_faces():
    """Subtract by exact material and triangle coordinates, never by face ID.

    Replaying the source geometry also leaves the storefront and the original
    paving untouched, including the pillars and the four forecourt bollards.
    """
    from .a1_r07_mall import add_a1_r07_mall
    from .a1_r09_storefront import add_storefront
    from .buildings import _add_hans_plaza_tower

    def signature(m):
        points = [None] + [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x,y,z in m._verts]
        return Counter((key, *(points[v] for v,_,_ in tri))
                       for key,faces in m._faces_by_mat.items() for tri in faces)

    m = MeshBuilder()
    add_a1_r07_mall(m,_xy,RJ_BRG,r09=True,r10=True)
    _add_3d_channel_text(m,*_xy(83.3,40.46),17.66,328.3,"大族广场",8.7,1.51,.18,"white_plaster")
    _add_hans_plaza_tower(m,"bj_hans_plaza_t1",*_xy(65.,103.),42.,28.,110.,147.8,
                          "bj_tower_hans_bluegrey",1.)
    _add_hans_plaza_tower(m,"bj_hans_plaza_t2",*_xy(10.,67.),38.,26.,92.,147.8,
                          "bj_tower_hans_bluegrey_light",-1.)
    remove = signature(m)
    kept = MeshBuilder()
    add_storefront(kept,_xy,RJ_BRG,r10=True)
    def box(s,r,z,l,w,h,mat,underside=False,uv=4.):
        kept.add_box(*_xy(s,r),z,l,w,h,mat,bearing_deg=RJ_BRG,bottom=underside,uv_scale_m=uv)
    box(61,59,4.65,65,37,.42,SILVER,True)
    box(61,38.49,.015,63.8,7.4,.141,"plaza_granite_light",uv=2.)
    for s in (35.,56.,60.,84.):
        box(s,35.18,.156,.25,.25,.89,SILVER)
    return remove - signature(kept)


def _retain(mesh, text, remove):
    """Read MeshBuilder's triangular OBJ and compact referenced indices."""
    head, *groups = text.split("\nusemtl ")
    pos, uv, normal = [None], [None], [None]
    for line in head.splitlines():
        if line.startswith("v "):
            pos.append(line)
        elif line.startswith("vt "):
            uv.append(line)
        elif line.startswith("vn "):
            normal.append(line)
    indices = [{},{},{}]
    targets = (mesh._verts,mesh._uvs,mesh._normals)

    def lookup(k, index):
        if index not in indices[k]:
            line = (pos,uv,normal)[k][index]
            coords = tuple(map(float,line.split()[1:]))
            targets[k].append(tuple(x*.01 for x in coords) if k==0 else coords)
            indices[k][index] = len(targets[k])
        return indices[k][index]

    for group in groups:
        key, *lines = group.splitlines()
        for line in lines:
            if not line.startswith("f "):
                continue
            tri = [tuple(map(int, p.split("/"))) for p in line.split()[1:]]
            sig = (key,*(pos[p[0]] for p in tri))
            if remove[sig]:
                remove[sig] -= 1
                continue
            mesh._faces_by_mat.setdefault(key,[]).append(
                tuple(tuple(lookup(k,j) for k,j in enumerate(p)) for p in tri))


def _ad():
    """An original four-panel winter skyline campaign for the panoramic LED."""
    w,h = 2048,384
    y,x = np.mgrid[0:h,0:w].astype(np.float32)
    x,y = x/w,y/h
    rgb = np.zeros((h,w,3),np.float32) + [17,21,45]
    for cx,cy,sx,sy,color in (
            (.055,.67,.08,.36,[32,55,94]),(.218,.53,.058,.32,[89,28,109]),
            (.322,.55,.064,.32,[177,66,50]),(.43,.57,.071,.43,[135,37,92]),
            (.594,.77,.064,.5,[15,83,159]),(.692,.6,.046,.31,[128,43,113]),
            (.834,.35,.067,.33,[114,49,43]),(.968,.8,.05,.49,[46,60,96])):
        rgb += np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)[...,None]*color
    ridge = .759 + .113*np.sin(31*x) + .046*np.sin(63*x+.2)
    for i in range(10):
        height = ridge + .014*i*np.cos(56*x+i*.1)
        rgb += np.exp(-np.abs(y-height)*108)[...,None]*[22,19,21]
    rng = np.random.default_rng(1306)
    im = Image.fromarray(np.clip(rgb,0,255).astype("uint8"))
    d = ImageDraw.Draw(im)
    for _ in range(480):
        a,b = int(rng.integers(w)),int(rng.integers(h))
        r = int(rng.integers(1,4))
        color = ((225,174,129),(128,169,211),(213,118,140))[r-1]
        d.ellipse((a-r,b-r,a+r,b+r),fill=color)
    for i in range(84):
        a = i*25
        b = int(333+32*sin(i*.22)-rng.integers(10,55))
        d.rectangle((a,b,a+24,383),fill=(26,23,47))
        for u in range(a+5,a+23,7):
            for v in range(b+7,381,11):
                if rng.random() < .28:
                    d.rectangle((u,v,u+2,v+4),fill=(228,162,119))
    for a in (285,1218):
        for i in range(36):
            t = i*pi/18
            r = 109 + 22*cos(6*t)
            p = a+r*cos(t),177+r*sin(t)
            d.line((a+19*cos(t),177+19*sin(t),*p),fill=(254,193,142),width=2)
            d.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),fill=(255,230,174))
    for a,cap,sub,size in ((575,"冬日光影","亦庄  ·  城市之夜",86),(1532,"大族广场","荣 京 东 街",78)):
        d.text((a,138),cap,anchor="lm",font=load_cjk_font(size,"sans_bold"),fill=(255,244,223))
        d.text((a+3,229),sub,anchor="lm",font=load_cjk_font(34,"sans_bold"),fill=(247,221,206))
    return im


def _poster():
    im = Image.new("RGB",(384,640),(226,214,182))
    d = ImageDraw.Draw(im)
    d.ellipse((58,198,380,520),fill=(201,93,53))
    d.polygon([(0,340),(251,475),(384,413),(384,640),(0,640)],fill=(56,90,91))
    for x,y,w,h,col in ((231,507,96,238,(232,219,197)),(115,558,116,157,(48,52,64))):
        d.ellipse((x-w//2,y-h*.73,x+w//2,y),fill=col)
        d.polygon([(x-w*.36,y-h*.62),(x-w*.15,y-h*.8),(x-w*.18,y-h),
                   (x+w*.18,y-h),(x+w*.15,y-h*.8),(x+w*.36,y-h*.62)],fill=col)
    d.text((30,31),"器物之美",font=load_cjk_font(62,"sans_bold"),fill=(38,53,53))
    d.text((33,123),"冬季陈列   /   生活美学",font=load_cjk_font(25,"sans_bold"),fill=(56,75,70))
    return im


def _skin():
    """A single facade sheet with 28 bays by 24 floors, not a repeated decal."""
    rng = np.random.default_rng(8913)
    im = Image.new("RGB",(28*64,24*84))
    d = ImageDraw.Draw(im)
    for j in range(24):
        for i in range(28):
            a,b = i*64,j*84
            v = 14*sin(j*.69+i*.12) - .87*j + 5*cos(i*.665) + rng.normal(0,4)
            def tint(u):
                return tuple(int(x+v+u) for x in (85,144,183))
            d.rectangle((a,b,a+63,b+83),fill=tint(-28))
            d.rectangle((a+1,b+1,a+62,b+19),fill=tint(-15))
            d.rectangle((a+1,b+21,a+62,b+82),fill=tint(2))
            if rng.random()<.23:
                drop = int(rng.integers(26,76))
                d.rectangle((a+2,b+21,a+61,b+drop),fill=tint(16))
                for k in range(23,drop,4):
                    d.line((a+2,b+k,a+61,b+k),fill=tint(8))
            elif rng.random()<.19:
                d.line((a+12,b+26,a+47,b+26),fill=(210,214,197),width=2)
                d.line((a+20,b+34,a+44,b+34),fill=tint(31))
            if i%4==0:
                d.line((a+1,b+2,a+1,b+80),fill=tint(18))
            d.line((a+2,b+80,a+61,b+80),fill=tint(14))
    return im.resize((2048,2048),Image.Resampling.LANCZOS)


def _materials(scene,folder):
    m = scene["materials"]
    def metal(name,rgb,rough,reflect,light=0.):
        m[name] = dict(m[SILVER],base_color=rgb,metallic=reflect,roughness=rough,
                       emissive_color=rgb,emissive_strength=light)
    metal(EDGE,[.46,.55,.60],.22,.58)
    metal(COAT,[.31,.463,.548],.123,.54,.11)
    metal(NAME,[.975,.946,.847],.27,.18,1.06)
    metal(SEAM,[.093,.13,.163],.38,.56)
    metal(WALL,[.716,.731,.728],.365,.44)
    for i,rgb in enumerate(([.15,.63,.94],[.14,.82,.76],[.96,.68,.27],
                            [.96,.32,.17],[.89,.21,.44],[.565,.39,.863])):
        metal("r13_prism_"+str(i),rgb,.24,.14,.92)
    m[IGU] = dict(m["arch_glass_clear"],base_color=[.45,.635,.744],
                  metallic=.53,specular=.97,roughness=.083,opacity=.515)
    for key,draw,power in ((LED,_ad,.73),(POSTER,_poster,.235),(TOWER,_skin,0.)):
        path = f"textures/{key}.png"
        draw().save(folder/path)
        scene["textures"].append(dict(id=key,path=path,source="generated",srgb=True))
        m[key] = dict(m[SILVER],texture_id=key,texture_tint_linear=[1.,1.,1.],
                      metallic=.06 if power else .40,specular=.57 if power else .83,
                      roughness=.37 if power else .128,emissive_color=[1.,1.,1.],
                      emissive_textured=bool(power),emissive_strength=power)


def _panel(face,t,d,z,w,h,mat):
    # Along both facades increasing t runs to the viewer's left.
    p = [(*face.at(t+u*w,d),z+v*h) for u,v in ((.5,0),(-.5,0),(-.5,1),(.5,1))]
    face.mb.add_quad(*p,mat,uvs=((0.,0.),(1.,0.),(1.,1.),(0.,1.)))


def _screen(mb):
    f = _Face(mb,_xy,RJ_BRG,39.7)
    for s in (32.,38.,44.4,50.8,56.8):
        f.box(s,-.137,14.92,.118,.31,4.51,SLATE)
    f.box(44.4,-.51,14.71,27.61,.536,4.956,SEAM,True)
    f.box(44.4,-.79,14.811,27.37,.047,4.746,DARK)
    _panel(f,44.4,-.822,14.896,27.19,4.582,LED)
    for s in (37.6025,44.4,51.1975):
        f.box(s,-.831,14.88,.032,.035,4.612,SEAM)
    for z in (14.752,19.582):
        f.box(44.4,-.726,z,27.55,.177,.041,EDGE,True)


def _logo(face,t,d,z,radius):
    def p(i,r,depth):
        a = i*pi/3
        return (*face.at(t-r*radius*sin(a),d-depth),z+r*radius*cos(a))
    origin = (*face.at(t,d-.21),z)
    for i in range(6):
        j = i+1
        face.mb.add_triangle(origin,p(j,1,.21),p(i,1,.21),SEAM)
        face.mb.add_quad(p(i,1,.21),p(j,1,.21),p(j,1,0.),p(i,1,0.),EDGE)
        # Six bevelled translucent-looking shards in an original prism device.
        a,b = i+.025,j-.025
        mat = "r13_prism_"+str(i)
        face.mb.add_quad(p(a,.79,.226),p(a+.39,.36,.233),
                         p(b+.39,.36,.233),p(b,.79,.226),mat)
        face.mb.add_triangle(p(a,.79,.23),p(b,.79,.23),p(i+.52,.88,.23),mat)
        face.mb.add_triangle(p(a+.43,.28,.232),p(i+.92,.068,.234),
                             p(b+.43,.28,.232),mat)


def _showcases(mb):
    front = _Face(mb,_xy,RJ_BRG,41.45)
    side = _Face(mb,_xy,RJ_BRG,92.6,True)
    # Channel letters mounted on the two fasciae. Door hardware and sightlines
    # into the R10 vestibules remain unobstructed.
    _add_3d_channel_text(mb,*front.at(71.,-2.085),4.06,328.3,"大族广场",4.46,.682,.056,NAME,EDGE,"lantern_red")
    for f,t,caption in ((front,57.6,"器物美学"),(front,34.3,"咖啡"),
                        (side,51.3,"生活美学"),(side,60.8,"咖啡"),(side,70.3,"器物")):
        f.box(t,-.418,4.064,5.02,.142,.445,SEAM,True)
        f.box(t,-.493,4.086,4.89,.024,.021,BRASS)
        _add_3d_channel_text(mb,*f.at(t,-.469),4.302,f.bearing-90.,
                             caption,3.64,.45,.026,STRIP,EDGE,SEAM)
    for f,t in ((front,54.17),(side,48.12),(side,66.95)):
        # Suspended seasonal print beside the glazed jamb, with a thin bronze
        # extrusion outside the artwork. The bases of the displays stay open.
        f.box(t,.303,1.385,.822,.063,1.348,BRASS,True)
        _panel(f,t,.267,1.415,.765,1.284,POSTER)
        for u in (-.284,.284):
            f.drum(t+u,.305,2.733,.006,.006,1.24,STEEL,6)
    # Narrow folded tags in front of the three display islands.
    for t,d,z in ((55.438,1.02,1.18),(57.6,1.59,1.004),(59.762,1.02,1.444)):
        front.box(t,d-.306,z,.188,.047,.077,BRASS)
        front.box(t,d-.33,z+.006,.181,.006,.063,PALE)
        for dz in (.023,.045):
            front.box(t,d-.334,z+dz,.135,.004,.005,SEAM)
    _arrangements(front)


def _arrangements(front):
    """Winter branches in selected R09 vases, track lights and label rails."""
    from .a1_r06_life import _Part
    mb = front.mb
    for i,(t,d,z) in enumerate(((55.251,1.02,1.715),(57.787,1.59,1.539),(59.575,1.02,1.909))):
        sprig = _Part(mb,front.at(t,d),z,RJ_BRG)
        # Brushed rim and a dark inset hide the original flat top cap.
        front.drum(t,d,z,.065,.066,.008,BRASS,18)
        front.drum(t,d,z+.008,.049,.049,.002,SEAM,18)
        for j in range(3):
            x = (.135+.041*i)*(j-1)+.037*sin(3*i+j)
            y = .091*cos(j*4+i)
            h = (.39,.565,.293)[(j+i)%3]
            bottom = (.011*j-.012,0.,.009)
            kink = (x*.61,y*.6,h*.41)
            tip = (x,y,h)
            sprig.link("dark_wood",bottom,kink,.0055,.004)
            sprig.link("dark_wood",kink,tip,.004,.0015)
            for k in range(4):
                a = .13+k*.22
                root = tuple((1-a)*p+a*q for p,q in zip(kink,tip))
                u = root[0]+(-1)**k*(.058+.018*sin(j+k))
                v = root[1]+.038*cos(2*k+i)
                end = (u,v,root[2]+.092)
                sprig.link("warm_wood",root,end,.003,.0017,5)
                sprig.oval(("wing_room_kiosk_ochre","lantern_red","warm_wood")[(i+j)%3],
                           *end,.012,.012,.016,6)
                sprig.link("foliage_dark",root,(u+.019,v,end[2]-.03),.011,.001,5)
        front.drum(t,.748,3.819,.019,.019,.093,SEAM,8)
        front.drum(t,.748,3.66,.069,.052,.161,SEAM,12)
        front.drum(t,.748,3.65,.058,.059,.01,STRIP,12)
    for side in (-1,1):
        t = 57.6 + side*2.07
        for j in range(4):
            z = .624+j*.619
            front.box(t,4.818,z,3.62,.021,.031,BRASS)
            for n in (-1,0,1):
                front.box(t+n*1.177,4.795,z+.03,.192,.015,.076,PALE)
                front.box(t+n*1.177,4.784,z+.066,.137,.011,.011,SLATE)


def _wall(mb,glass,line,grid,side=False,start=True,short=False):
    f = _Face(mb,_xy,RJ_BRG,line,side)
    g = _Face(glass,_xy,RJ_BRG,line,side)
    span = grid[-1]-grid[0]
    mid = (grid[-1]+grid[0])*.5
    levels = (4.325,8.,11.80) if short else LEVELS
    for i,t in enumerate(grid):
        if i==0 and not start:
            continue
        f.box(t,.027,levels[0],.043,.105,levels[-1]-levels[0],SEAM)
        f.box(t,-.024,levels[0],.023,.031,levels[-1]-levels[0],EDGE)
    for k,(lo,hi) in enumerate(zip(levels,levels[1:])):
        y = (hi-lo-.354)/3.
        f.box(mid,.052,lo,span,.09,.358,COAT)
        for j in range(4):
            z = lo+.335+y*j
            f.box(mid,.029,z-.014,span,.088,.028,EDGE)
        for i,(a,b) in enumerate(zip(grid,grid[1:])):
            for j in range(3):
                z = lo+.335+y*j
                _panel(g,(a+b)*.5,0.,z+.012,b-a-.038,y-.024,IGU)
            if ((i//2+2*k)%7 in (1,4)) and not short:
                drop = (.58,1.39,2.83,3.54)[(i//3+k)%4]
                f.box((a+b)*.5,.372,hi-.271-drop,b-a-.078,.032,drop,"r09_mall_shade")
                f.box((a+b)*.5,.359,hi-.29-drop,b-a-.07,.071,.042,EDGE)


def _podium(mb,glass):
    front = _Face(mb,_xy,RJ_BRG,39.7)
    east = _Face(mb,_xy,RJ_BRG,41.19)
    station = _Face(mb,_xy,RJ_BRG,93.,True)
    box = east.box
    box(58.29,21.06,5.07,58.32,29.5,15.53,BACK)
    box(29.055,17.15,5.07,.11,37.3,15.53,WALL)
    box(90.20,35.74,5.07,5.6,.14,15.53,BACK)
    front.box(44.4,.383,4.92,30.8,.834,.15,EDGE,True)
    for z in LEVELS[1:]:
        box(61.,17.953,z-.234,63.81,35.716,.234,PALE,True)
        front.box(44.4,.815,z-.234,30.61,1.54,.234,PALE,True)
    box(61.,17.905,20.60,64.135,35.946,.148,EDGE)
    front.box(44.4,.733,20.60,30.924,1.585,.212,SILVER,True)
    _wall(mb,glass,39.7,_edges(29.,(39.,9),(53.,12),(59.8,6)))
    _wall(mb,glass,41.19,_edges(59.8,(62.2,2),(79.8,15),(93.,11)))
    _wall(mb,glass,59.8,[39.70,41.19],True,False)
    _wall(mb,glass,93.,_edges(41.19,(58.,14)),True,False)
    _gallery(front,(30.5,39.,46.,53.,59.39),7.8)
    _gallery(east,(62.2,71.,79.8,87.42),6.31)
    _gallery(station,(47.74,55.8,65.7,74.92),5.55,side=True)
    station.drum(43.06,1.62,5.07,.315,.315,15.53,PALE,16)
    # The white return is set back past the glazed corner. Narrow recessed
    # ribbons leave the pale cladding legible without a blank 30 m flank.
    for i in range(16):
        a = 58.+i*19/16
        t = a+19/32
        for k,(lo,hi) in enumerate(zip(LEVELS,LEVELS[1:])):
            window = k<2 and i not in (0,7,8,15)
            for j in range(4):
                if window and j in (1,2):
                    continue
                z = lo+j*(hi-lo)/4
                station.box(t,.09,z,19/16,.065,(hi-lo)/4,SLATE)
                station.box(t,-.019,z+.009,19/16-.016,.123,(hi-lo)/4-.018,WALL)
            if window:
                station.box(t,.135,lo+1.293,19/16-.02,.081,2.59,COAT)
                station.box(t,.046,lo+1.294,19/16,.119,.054,EDGE)
                station.box(a,.065,lo+1.29,.048,.11,2.59,SEAM)
    for k in range(1,12):
        station.box(67.5,-.097,5.07+k*(15.53/12),19.,.056,.021,EDGE)
    for t in (79.,83.42,87.65):
        box(t,-.27,17.04,.073,.56,1.25,EDGE)
    for z in (17.12,18.17):
        box(83.32,-.563,z,9.01,.046,.047,SLATE)
    _add_3d_channel_text(mb,*_xy(83.32,40.6),17.66,328.3,"大族广场",9.19,1.87,.119,NAME,EDGE,SLATE)
    for z in (17.19,18.22):
        box(90.11,-.164,z,1.47,.34,.108,EDGE)
    _logo(east,90.11,-.334,17.67,1.743)
    _screen(mb)
    _showcases(mb)
    # Low glazed connector between the two buildings.
    link = _Face(mb,_xy,RJ_BRG,43.80)
    link.box(20.3,5.53,4.325,17.4,8.14,7.47,BACK)
    _wall(mb,glass,43.8,_edges(11.60,(29.,14)),short=True)
    for z in (4.19,7.92,11.8):
        link.box(20.3,4.8,z,17.48,9.97,.132,EDGE,True)
    for t in (11.66,28.94):
        link.box(t,.78,4.32,.112,1.52,7.48,COAT)


def _tower(mb,s,r,w,depth,base,floors,offset):
    """Broad bowed street elevation and a recessed, shaded service spine."""
    rise = 3.72
    top = base + rise*floors
    def box(a,b,z,l,d,h,mat,under=False):
        mb.add_box(*_xy(a,b),z,l,d,h,mat,bearing_deg=RJ_BRG,bottom=under)
    # A shallow glass curve is made of vertical facets. The side faces share
    # the end points. The slight convex bow changes actual sky reflections.
    def front(u):
        return s+(u-.5)*w, r-1.28*(1-(2*u-1)**2)
    def right(u):
        return s+w*.5,r+depth*u
    def rear(u):
        return s+w*(.5-u),r+depth
    def left(u):
        return s-w*.5,r+depth*(1-u)
    def pt(fn,u,z):
        return (*_xy(*fn(u)),z)
    for fn,count in ((front,28),(right,20),(rear,28),(left,20)):
        for i in range(count):
            a,b = i/count,(i+1)/count
            p = [pt(fn,t,z) for t,z in ((b,base),(a,base),(a,top),(b,top))]
            u,v = offset+1-b*count/28,offset+1-a*count/28
            mb.add_quad(*p,TOWER,uvs=((u,0.),(v,0.),(v,floors/24),(u,floors/24)))
            x,y = fn(a)
            box(x,y,base,.048,.048,top-base,EDGE)
            if fn is front:
                # Close the curved soffit below the projected glass and cap
                # the projecting crown above it, including the two end bays.
                for z,flip in ((base,True),(top,False)):
                    edge = [pt(front,b,z),pt(front,a,z),
                            (*_xy(s+(a-.5)*w,r+.14),z),(*_xy(s+(b-.5)*w,r+.14),z)]
                    mb.add_quad(*edge,EDGE,flip=flip)
                # Thin horizontal rain fins follow the change of angle.
                for k in range(1,floors):
                    z = base+rise*k
                    q = [(*_xy(x,y-d),z+dz) for x,y,d,dz in (
                        (*fn(b),.064,-.022),(*fn(a),.064,-.022),
                        (*fn(a),.064,.022),(*fn(b),.064,.022))]
                    mb.add_quad(*q,EDGE)
    for k in range(1,floors):
        z = base+rise*k
        for d in (-1,1):
            box(s+d*w*.5,r+depth*.5,z,.173,depth,.064,EDGE,True)
    # Louver blades only mask the narrow rear edge visible in the oblique
    # street view, leaving the main blue elevation uninterrupted.
    box(s+w*.5+.315,r+depth-3.34,base,.72,6.52,top-base-.48,COAT)
    for k in range(floors*3):
        box(s+w*.5+.517,r+depth-3.34,base+k*rise/3,1.29,6.82,.091,SILVER,True)
    box(s,r+depth*.5,top-.73,w-.17,depth-.16,.806,EDGE)
    box(s,r+depth*.63,top+.076,w*.44,depth*.365,1.78,SEAM)
    for k in range(6):
        box(s,r+depth*.63,top+.21+k*.273,w*.44+.22,depth*.365+.19,.075,EDGE)


def _towers(mb):
    # The primary glazed slab rises over the screen. The wing to its west
    # is lower and set off by a recess between the two street elevations.
    f = _Face(mb,_xy,RJ_BRG,0.)
    f.box(47.,83.62,.0,42.,13.16,20.733,BACK)
    f.box(27.43,69.01,.0,2.94,15.92,20.733,COAT)
    _tower(mb,47.,61.,42.,29.2,20.734,24,0.)
    f.box(-2.66,61.02,0.,28.56,29.8,11.95,COAT)
    for i in range(22):
        f.box(-16.91+i*1.354,46.073,.0,.089,.151,11.95,EDGE)
    for z in (4.29,8.09,11.78):
        f.box(-2.66,61.02,z,28.96,30.28,.151,EDGE,True)
    _tower(mb,-2.66,46.12,28.56,29.8,11.95,22,.35714)


def upgrade_mall(scene,folder, *, partition=False):
    """Final R13 hook. Preserve all actor IDs, transform data and other parcels."""
    root = Path(folder)
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    if "R14_Hans" in specs or LED in specs[OPAQUE]["materials"]:
        return
    remove = _old_faces()
    mb,glass = MeshBuilder(OPAQUE),MeshBuilder(GLASS)
    for mesh in (mb,glass):
        _retain(mesh,(root/specs[mesh.name]["obj_path"]).read_text(encoding="utf-8"),remove)
    if sum(remove.values()):
        raise ValueError(f"Original Han's Plaza layout has changed ({sum(remove.values())} unmatched faces)")
    # Split the mall at the generator boundary. This keeps the other
    # district lots and mall below the 64-section Nanite limit independently.
    mall = MeshBuilder("R14_Hans") if partition else mb
    _podium(mall,glass)
    _towers(mall)
    generated=[mb,glass]
    if partition:
        actor=next(a for a in scene["buildings"] if a["mesh_id"]==OPAQUE)
        scene["buildings"].append(dict(actor,id=mall.name,mesh_id=mall.name,
                                       tags=["hans_plaza"],source="generated"))
        spec=specs[mall.name]=dict(specs[OPAQUE],id=mall.name,source="generated")
        scene["custom_meshes"].append(spec)
        scene["nanite_meshes"].append(mall.name)
        scene.setdefault("r14_meshes",[]).extend((OPAQUE,mall.name))
        generated.append(mall)
    _materials(scene,root)
    for mesh in generated:
        spec = specs[mesh.name]
        if partition and len(mesh.materials_used)>64:
            raise ValueError(f"{mesh.name} exceeds UE Nanite material limit")
        missing = set(mesh.materials_used)-scene["materials"].keys()
        if missing:
            raise ValueError(f"Unregistered Han's Plaza finishes: {missing}")
        suffix = "r14" if partition else "r13"
        spec["obj_path"] = f"meshes/{mesh.name}_{suffix}.obj"
        mesh.export_obj(root/spec["obj_path"])
        spec["materials"] = mesh.materials_used
        names = scene.setdefault("r13_meshes",[])
        if mesh.name not in names:
            names.append(mesh.name)
