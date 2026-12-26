"""R08 road fleet. Local X forward, Y left. Wheel pivots are axle centres."""
from math import cos, sin, radians, tau
from pathlib import Path

from .a1_r06_life import _Part, MeshBuilder, BLACK, GREY, STEEL, IVORY

GLASS = "r08_auto_glass"
LED = "r08_auto_led"
TAIL = "r08_auto_tail"
AXLE = 1.387
TRACK = .794


def add_materials(scene):
    m = scene["materials"]
    m[GLASS] = dict(m["arch_glass_clear"], base_color=[.12,.19,.24],
                    metallic=.34, normal_texture_id=None, opacity=.49)
    for key, rgb, strength in [(LED,[.83,.91,1.],1.3),(TAIL,[.86,.018,.01],.53)]:
        m[key] = dict(m[STEEL],base_color=rgb,roughness=.16,metallic=.27,
                      emissive_color=rgb,emissive_strength=strength)


def _radius(suv):
    return .361 if suv else .337


def _wheel(mb, radius, side):
    b = _Part(mb,(0.,0.),0.,90.)
    def pt(a, y, r):
        return (r*cos(a),side*y,-r*sin(a))
    def turn(profile,mat):
        rings = [[pt(tau*i/32,y+(.003*(-1)**i if abs(y)<.079 else 0),r)
                  for i in range(32)] for y,r in profile]
        mb.add_loft(rings,mat,flip=side<0)
    r = radius
    rim = .674*r
    profile = [(-.09,rim),(-.112,r-.055),(-.107,r-.018),(-.084,r)]
    for y in (-.052,0,.052):
        profile.extend([(y-.006,r),(y,r-.011),(y+.006,r)])
    turn(profile+[(.084,r),(.107,r-.018),(.112,r-.046),(.103,rim)],BLACK)
    turn([(.103,rim),(.109,rim-.008),(.105,rim-.018),(.073,rim-.019)],STEEL)
    def axis(y):
        return (0.,side*y,0.)
    b.link(GREY,axis(-.091),axis(.062),rim,n=24)
    b.link(STEEL,axis(.064),axis(.113),.071,.055,12)
    b.link(GREY,axis(.112),axis(.116),.031,n=10)
    for i in range(5):
        t = tau*i/5
        b.link(GREY,pt(t,.111,.042),pt(t,.116,.042),.008,n=5)
        for k in (-1,1):
            b.link(STEEL,pt(t,.093,.048),pt(t+.085+k*.188,.094,rim-.009),
                   .024,.013,5)


def add_wheels(scene,folder,r09=False):
    wheels = scene["r08_wheels"] = []
    built = set()
    for car in list(scene["props"]):
        if not car["id"].startswith("R06_Traffic_"):
            continue
        suv = "_SUV_" in car["mesh_id"]
        r = _radius(suv)
        e,n,z = car["position_en_m"]
        az = radians(car["bearing_deg"])
        for side,name in ((1,"L"),(-1,"R")):
            mid = "R08_Rim_"+("SUV_" if suv else "Sedan_")+name
            if mid not in built:
                mb = MeshBuilder(mid)
                _wheel(mb,r,side)
                if r09:
                    from .a1_r08_walkers import _smooth
                    from .a1_r09_environment import share_smooth_vertices
                    _smooth(mb)
                    share_smooth_vertices(mb)
                path = f"meshes/{mid}.obj"
                mb.export_obj(Path(folder)/path)
                scene["custom_meshes"].append(dict(id=mid,obj_path=path,category="prop",
                    materials=mb.materials_used,source="generated"))
                built.add(mid)
            for x,end in ((AXLE,"F"),(-AXLE,"B")):
                y = side*TRACK
                uid = "R08_Wheel_"+car["id"].split("_")[-1]+"_"+end+name
                pos = [e+x*sin(az)-y*cos(az),n+x*cos(az)+y*sin(az),z+r]
                scene["props"].append(dict(car,id=uid,mesh_id=mid,material=BLACK,
                                              position_en_m=pos,tags=["R08_Wheel"]))
                wheels.append(dict(id=uid,car=car["id"],radius_m=r))


def build_body(mb,color,suv,r09=False):
    segments=20 if r09 else 10
    b = _Part(mb,(0.,0.),0.,90.)
    paint = "car_paint_"+color
    h = 1.012 if suv else .906
    radius = _radius(suv)
    # The fenders ride above the tyre and roll into the deck and hood.
    b.pad(0,0,2.21,.89,.003,BLACK)
    b.box(0,0,.17,4.31,1.31,.52,BLACK)
    rows = [(-2.36,.586,.309),(-2.32,.74,.236),(-2.20,.872,.204),(-2.01,.914,.182)]
    arch = radius+.049
    for xc in (-AXLE,AXLE):
        rows.append((xc-arch-.023,.922,.176))
        for i in range(segments+1):
            a = tau*i/(2*segments)
            rows.append((xc-arch*cos(a),.933,radius+arch*sin(a)))
        rows.append((xc+arch+.023,.922,.176))
        if xc<0:
            rows.extend([(-.65,.914,.17),(.12,.911,.17),(.76,.916,.17)])
    rows.extend([(1.99,.912,.178),(2.16,.854,.201),(2.298,.723,.238),(2.35,.572,.291)])
    rings = []
    for x,w,z in rows:
        top = h-.19*max(0,x-1.34)-.092*max(0,-x-1.81)
        span = top-z
        lip = .018*max(0,1-abs(abs(x)-AXLE)/.73)
        side = [(w-.102,z),(w-.018,z+.012),(w,z+.165*span),
                (w-.014,z+.49*span),(w-.005,top-.23*span),
                (w-.014,top-.096*span),(w-.049,top+lip),
                (w-.112,top+.018),(w*.59,top+.038)]
        ring = side+[(0,top+.057)]+[(-y,t) for y,t in reversed(side)]
        rings.append([(x,y,t) for y,t in ring])
    mb.add_loft(rings,paint,cap_start=True,cap_end=True)
    # Continuous glasshouse with crowned glazing and progressively narrowing pillars.
    roof = h+(.638 if suv else .528)
    rear = -2.108 if suv else -1.886
    start = -1.74 if suv else -.936
    cabin = [(rear,.829,h+.008),(start-.116,.718,roof-.114),
             (start,.694,roof-.057),(start+.184,.687,roof-.022),
             (-.264,.681,roof),(.153,.685,roof-.015),(.402,.697,roof-.065),
             (.56,.724,roof-.146),(1.176,.826,h+.009)]
    def crown(row):
        x,w,z = row
        return [(x,w*u,z+.063*(1-u*u)) for u in (-1,-.88,-.62,-.32,0,.32,.62,.88,1)]
    for i,(a,c) in enumerate(zip(cabin,cabin[1:])):
        mb.add_loft([crown(a),crown(c)],GLASS if i in (0,1,6,7) else paint,
                    closed_v=False,flip=True)
    b.box(-.25,0,h-.052,2.45,1.46,.114,BLACK)
    b.box(.825,0,h+.05,.443,1.38,.059,GREY)
    for d in (-1,1):
        def p(x,y,z):
            return (x,d*y,z)
        for i,(a,c) in enumerate(zip(cabin,cabin[1:])):
            u,v = p(*a),p(*c)
            l,t = p(a[0],.833,h),p(c[0],.833,h)
            mb.add_quad(l,t,v,u,GLASS,flip=d==1)
            b.link(STEEL,l,t,.012)
            b.link(paint,u,v,.045 if i<2 else .031)
        b.link(paint,p(start-.36,.832,h),p(start,.689,roof-.046),.091,.047)
        b.link(BLACK,p(-.19,.835,h),p(-.281,.683,roof),.053,.046)
        if suv:
            b.link(BLACK,p(-1.242,.835,h),p(-1.202,.69,roof-.04),.045)
            b.link(STEEL,p(-1.53,.542,roof+.024),p(.238,.542,roof+.035),.021)
        for x in (-.902,.227):
            b.shell(GREY,[(h+.04,x,d*.387,.108,.243),
                          (h+.246,x-.061,d*.387,.076,.201)],8)
            b.oval(BLACK,x-.082,d*.387,h+.296,.078,.139,.084,6)
        for x in (-AXLE,AXLE):
            b.pad(x,d*TRACK,.187,.124,.005,BLACK)
            for j in range(segments):
                def edge(k):
                    a = k*tau/(2*segments)
                    return p(x-arch*cos(a),.926,radius+arch*sin(a))
                b.link(BLACK if suv else paint,edge(j),edge(j+1),.016,n=4)
        # Door cuts, flush handles and mirror housings.
        b.box(0,d*.892,.172,1.91,.042,.048,BLACK)
        for x in (-1.234,-.19,.912):
            line = [p(x,.917,.762 if x<-1 else .248),
                    p(x-.014,.917,h-.161),p(x,.899,h-.055),p(x,.846,h+.006)]
            for u,v in zip(line,line[1:]):
                b.link(GREY,u,v,.006,n=4)
        for x in (-1.014,-.031):
            b.oval(STEEL,x,d*.917,h-.13,.091,.017,.016,6)
        b.link(BLACK,p(.854,.819,h),p(.808,.988,h+.061),.031)
        b.oval(paint,.82,d*.985,h+.084,.087,.114,.055)
        b.oval(STEEL,.758,d*.985,h+.083,.017,.084,.039,6)
        for end,lens,z in ((1,LED,h-.289),(-1,TAIL,h-.156)):
            lamp = [p(end*x,y,z+dz) for x,y,dz in
                    ((2.35,.323,0),(2.343,.594,.007),(2.294,.744,.034),
                     (2.173,.853,.069),(2.022,.904,.103))]
            for j,(a,c) in enumerate(zip(lamp,lamp[1:])):
                b.link(BLACK if end>0 else TAIL,a,c,.052,.052 if j<3 else .014)
                def strip(q):
                    x,y,t = q
                    return (x+.034*end,y+d*.027,t+.032)
                b.link(lens,strip(a),strip(c),.016,.016 if j<3 else .007,5)
            b.link("road_marking_yellow",lamp[2],lamp[3],.023)
        b.link(TAIL,p(-2.336,.517,.329),p(-2.283,.779,.366),.019)
    b.link(TAIL,(-2.366,-.48,h-.156),(-2.366,.48,h-.156),.014)
    b.box(2.347,0,.286,.021,1.077,.236,BLACK)
    for j in range(5):
        b.box(2.363,0,.303+j*.044,.012,1.008-j*.042,.012,GREY)
    # Shaped inlets and chrome lower bumper, with separate projector lenses.
    for d in (-1,1):
        def at(x,y,z):
            return (x,d*y,z)
        for k in range(2):
            b.oval(STEEL,2.359-.011*k,d*(.409+.078*k),h-.284,.029,.032,.03,10)
            b.oval(LED,2.381-.009*k,d*(.409+.078*k),h-.284,.009,.021,.021,10)
        inlet=[at(2.354,.532,.274),at(2.269,.773,.29),
               at(2.268,.781,.462),at(2.351,.56,.492)]
        mb.add_quad(*inlet,BLACK,flip=d<0)
        for a,c in zip(inlet,inlet[1:]+inlet[:1]):
            b.link(STEEL,a,c,.008,n=5)
        for j in range(3):
            b.link(GREY,at(2.35,.56,.31+j*.04),at(2.28,.755,.32+j*.04),.009,n=5)
        b.link(LED,at(2.343,.603,.431),at(2.309,.69,.422),.012,n=6)
        b.link(BLACK,at(2.378,0,.274),at(2.342,.58,.245),.024)
        b.link(BLACK,at(2.342,.58,.245),at(2.127,.862,.217),.025)
        b.link(STEEL,at(2.387,0,.293),at(2.35,.58,.268),.009)
        b.link(STEEL,at(2.35,.58,.268),at(2.137,.862,.238),.009)
        # Side trim and B-pillar seal.
        b.link(BLACK,at(-.941,.929,.214),at(.942,.929,.214),.029)
        b.link(STEEL,at(-.931,.951,.234),at(.931,.951,.234),.008)
        b.link(BLACK,at(-.175,.837,h-.008),at(-.24,.674,roof-.025),.044)
        b.link(GREY,at(-.16,.841,h-.005),at(-.206,.696,roof-.03),.01)
        for z in (.31,.54):
            b.link(STEEL,at(2.37,.00,z),at(2.37,.494,z),.007)
    # Circular original badge and inset plates with embossed strokes.
    b.oval(BLACK,2.356,0,h-.257,.022,.062,.058,14)
    b.oval(STEEL,2.375,0,h-.257,.007,.052,.049,14)
    b.oval(GREY,2.382,0,h-.257,.005,.043,.04,14)
    for d in (-1,1):
        b.link(STEEL,(2.395,0,h-.232),(2.395,d*.03,h-.268),.006,n=5)
    for x in (-2.374,2.378):
        sign=1 if x>0 else -1
        b.box(x,0,.402,.031,.475,.167,BLACK)
        b.box(x+sign*.016,0,.414,.01,.446,.141,"sign_blue")
        b.box(x+sign*.022,0,.423,.003,.421,.003,IVORY)
        b.box(x+sign*.022,0,.547,.003,.421,.003,IVORY)
        # Short strokes on an illustrative plate, never a real registration.
        for j in range(7):
            y=(j-3)*.057
            for k in range(2):
                b.box(x+sign*.024,y-.016+k*.032,.451,.002,.005,.065,IVORY)
            for k in ((0,1,2) if j in (0,4,6) else (0,2)):
                b.box(x+sign*.024,y,.451+k*.031,.002,.031,.005,IVORY)

    b.link(GREY,(.58,.378,h+.053),(.516,.378,h+.198),.024)
    for i in range(10):
        def steer(k):
            return (.51,.378+.153*cos(tau*k/10),h+.206+.148*sin(tau*k/10))
        b.link(BLACK,steer(i),steer(i+1),.014,n=4)
    from .a1_r08_walkers import _smooth
    _smooth(mb)
