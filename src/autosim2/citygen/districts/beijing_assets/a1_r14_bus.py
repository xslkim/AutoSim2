"""Original compact electric shuttle for the Rongjing outer lane.

Vehicle-local metres, X forward and Y left. The cream and teal graphics echo
the A1 stop. Neither the vehicle nor the destination display claims to document
an operator, a timetable, or a bus identifiable in the reference panoramas.
"""
from __future__ import annotations

from math import cos, hypot, pi, radians, sin, tau
from pathlib import Path

from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.texture_gen import load_cjk_font
from .a1_r06_life import _Part, BLACK, GREY, STEEL, SKIN
from .a1_r08_cars import _wheel, GLASS, LED, TAIL
from .a1_r08_walkers import _head, _smooth
from .a1_r09_environment import share_smooth_vertices


CAR = "R06_Traffic_22"
AXLE, TRACK = 2.02, .878
BODY = "R14_Shuttle"
WHITE, TEAL, MINT = "r14_porcelain", "r14_teal", "r14_mint"
SEAT, GRAB, TINT = "r14_seat", "r14_grab", "r14_tinted"
SIGN, BADGE = "r14_bus_led", "r14_bus_type"
AMBER, TRIM, LENS = "cycle_amber", "r12_satin", "r12_lens"
UV = ((0., 0.), (1., 0.), (1., 1.), (0., 1.))


def _graphics():
    # Render a low-resolution amber matrix with a small unlit gap per diode.
    mask = Image.new("L", (256, 32))
    pen = ImageDraw.Draw(mask)
    for x, label, size in ((43, "亦庄接驳", 20), (178, "荣京东街站", 29)):
        pen.text((x, 15), label, 255, font=load_cjk_font(size, "sans_bold"), anchor="mm")
    pen.polygon([(92,14),(98,14),(98,10),(104,16),(98,22),(98,18),(92,18)], 255)
    led = Image.new("RGB", (1024, 128), "#111717")
    pen = ImageDraw.Draw(led)
    for i, strength in enumerate(mask.getdata()):
        if strength > 61:
            x, y = 4*(i % 256), 4*(i//256)
            pen.rectangle((x, y, x+2, y+2), (255, 139+strength//6, 39))
    badge = Image.new("RGB", (1024, 160), "#f0efe8")
    pen = ImageDraw.Draw(badge)
    pen.ellipse((14,16,142,144), fill="#096b70")
    pen.line(((37,79),(64,104),(112,54)), fill="#b2edbd", width=14)
    pen.text((168,71), "亦庄接驳", "#144c56", font=load_cjk_font(115, "sans_bold"), anchor="lm")
    pen.text((661,44), "纯电动", "#166b72", font=load_cjk_font(61, "sans_bold"), anchor="lm")
    pen.text((666,112), "ELECTRIC   014", "#184557", font=load_cjk_font(41, "sans"), anchor="lm")
    return {SIGN: led, BADGE: badge}


def _materials(scene, folder):
    mats = scene["materials"]
    for key, color, metal, rough in (
            (WHITE, [.94,.936,.91], .25, .25), (TEAL, [.048,.415,.444], .33, .24),
            (MINT, [.48,.795,.627], .29, .27), (SEAT, [.185,.325,.425], .05, .56),
            (GRAB, [.941,.619,.129], .13, .33)):
        mats[key] = dict(mats["r12_auto_white"], base_color=color, metallic=metal, roughness=rough)
    mats[TINT] = dict(mats[GLASS], base_color=[.145,.233,.259], opacity=.39)
    for key, im in _graphics().items():
        rel = f"textures/{key}.png"
        im.save(folder/rel)
        scene["textures"].append(dict(id=key, path=rel, source="generated", srgb=True))
        mats[key] = dict(mats[WHITE], texture_id=key, uv_scale=[1.,1.], metallic=.12,
                         texture_tint_linear=[1.,1.,1.], emissive_textured=key==SIGN,
                         emissive_strength=2.3 if key==SIGN else 0.)


def _corners(length=3.55, width=1.015, rad=.205):
    for i, (dx,dy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(7):
            a = (i+j/6)*pi/2
            yield (dx*(length-rad)+rad*cos(a), dy*(width-rad)+rad*sin(a))


def _shell(b, radius):
    mb = b.mb
    ring = list(_corners())
    # Rounded shoulders and wheel wells. Both flanks are cut along the
    # actual wheel envelopes, with a returned black arch into the floor.
    b.box(0., 0., .195, 6.75, 1.417, .338, GREY)
    b.box(0., 0., .492, 6.808, 1.429, .056, "r12_cabin")
    for a,c in ((-3.404,-2.535), (-1.505,1.505), (2.535,3.404)):
        for d in (-1,1):
            b.box((a+c)/2, d*.851, .492, c-a, .273, .056, "r12_cabin")
    arch = radius+.063
    for axle in (-AXLE, AXLE):
        b.box(axle, 0., .473, 1.039, 1.37, .13, GREY)
        b.link(GREY, (axle,-.846,radius), (axle,.846,radius), .095, n=12)
        for d in (-1, 1):
            b.box(axle, d*.848, .855, 1.031, .307, .03, BLACK)
    for d in (-1,1):
        edges = [(-3.345,.257)]
        for x in (-AXLE, AXLE):
            edges.append((x-arch-.018,.245))
            edges.extend((x-arch*cos(pi*i/24),radius+arch*sin(pi*i/24)) for i in range(25))
            edges.append((x+arch+.018,.245))
        edges.append((3.345,.257))
        for (x,z), (u,v) in zip(edges, edges[1:]):
            def band(mat, h, k, top, end, y=1.015):
                mb.add_quad((x,d*y,h),(u,d*y,k),(u,d*y,end),(x,d*y,top),mat,flip=d>0)
            band(TEAL, z, v, .909, .909)
            mb.add_quad((x,d*1.015,z), (u,d*1.015,v),
                        (u,d*.725,v), (x,d*.725,z), BLACK, flip=d>0)
            if max(z,v) > .30:
                b.link(BLACK, (x,d*1.016,z), (u,d*1.016,v), .018, n=6)
        for z0,z1,mat in ((.909,.956,MINT),(.956,1.147,WHITE),(1.147,1.21,BLACK)):
            mb.add_quad((-3.345,d*1.015,z0),(3.345,d*1.015,z0),
                        (3.345,d*1.015,z1),(-3.345,d*1.015,z1),mat,flip=d>0)
        # Hinges, service doors, amber side markers and rear intake slots.
        for x in (-2.927,-1.418,-.06,1.362,2.63):
            if d<0 and x>2.5:
                continue
            b.box(x, d*1.016, .275, .009, .006, .607, GREY)
            b.box(x+.077, d*1.021, .813, .093, .009, .018, TRIM)
        for x in (-3.196,-1.353,1.347,3.222):
            b.box(x, d*1.021, .372, .093, .012, .04, AMBER)
        for a,c in ((-3.316,-2.531),(-1.514,1.513),(2.537,3.302)):
            b.box((a+c)/2, d*1.012, .25, c-a, .024, .053, GREY)
        for i in range(10):
            b.box(-2.916, d*1.024, .452+.029*i, .493, .012, .012, BLACK)
    # End caps have continuous round corners and a recessed windscreen.
    for i, (a,c) in enumerate(zip(ring,ring[1:]+ring[:1])):
        for z,t,mat in ((.257,.443,TEAL),(.443,.505,MINT),(.505,1.094,WHITE),
                        (1.094,1.21,BLACK),(1.21,2.49,BLACK),(2.49,2.795,BLACK)):
            if i in (6,20) and z<2.49:
                continue
            if i in (13,27) and z==1.21:
                mat = GLASS if i==27 else TINT
            mb.add_quad((*a,z),(*c,z),(*c,t),(*a,t),mat)
    roof = [[(x,y,z) for x,y in _corners(l,w,.205)]
            for z,l,w in ((2.795,3.55,1.015),(2.855,3.535,1.003),
                          (2.899,3.483,.952),(2.922,3.385,.86))]
    mb.add_loft(roof,WHITE,cap_start=True,cap_end=True)
    b.shell(WHITE,[(2.922,-.672,0.,1.681,.785),(3.021,-.687,0.,1.621,.77),
                   (3.084,-.73,0.,1.531,.725)],24,.28)
    for x in (-1.456,-.632):
        mb.add_cylinder(x, 0., 3.084, .353, .345, .019, GREY, segments=28)
        for j in range(-5,6):
            b.box(x+.053*j, 0., 3.103, .018, .673-.01*j*j, .012, TRIM)
    for j in range(9):
        b.box(.004+.077*j,0.,3.084,.042,.961,.016,TRIM)
    b.box(1.855,0.,2.922,.84,.775,.039,WHITE)
    b.box(1.855,0.,2.961,.73,.673,.021,LENS)


def _windows(b):
    # Right-hand boarding doors. Fixed and opening upper panes are distinct
    # from the lower panes, with black compression seals and bright catches.
    mb = b.mb
    for d in (-1,1):
        cuts = (-3.345,-2.574,-1.37,-.336,.777,1.649,2.496,3.345)
        for i,(a,c) in enumerate(zip(cuts,cuts[1:])):
            door = d<0 and i in (2,6)
            mid = (a+c)/2
            if door:
                b.box(mid,-1.028,.24,c-a,.026,.97,BLACK)
                b.box(mid,-1.044,.255,c-a,.012,.052,TEAL)
                b.box(mid,-1.048,.36,c-a-.107,.011,.539,LENS)
                b.box(mid,-1.047,1.012,c-a-.069,.011,.034,AMBER)
                b.box(mid,-1.044,.28,.045,.046,2.214,BLACK)
                for x in (a+.10,c-.10):
                    b.link(GRAB,(x,-.958,.754),(x,-.958,1.716),.017)
            for lo,hi,mat in ((1.21,2.171,TINT),(2.195,2.49,GLASS)):
                mb.add_quad((a,d*1.01,lo),(c,d*1.01,lo),(c,d*1.01,hi),
                            (a,d*1.01,hi),mat,flip=d>0)
            b.box(mid,d*1.01,2.171,c-a,.035,.024,BLACK)
            b.box(mid,d*1.026,2.194,.146,.014,.017,TRIM)
        for x in cuts:
            b.box(x, d*1.009, 1.176, .063, .065, 1.323, BLACK)
        b.box(-.17,d*1.022,2.683,5.962,.016,.044,TEAL)
        for x in (-3.194, 3.194):
            b.box(x,d*1.019,2.615,.101,.018,.053,AMBER)
        # Small side graphic in the white belt, and destination above the
        # centre windows. Keep the opening joint of the rear door visible.
        u = .491 if d<0 else -.014
        for x, y, z, w, h, mat in ((u,1.018,.974,1.007,.152,BADGE),
                                   (1.458,1.042,2.51,1.82,.24,SIGN)):
            a, c = x+d*w/2, x-d*w/2
            mb.add_quad((a,d*y,z),(c,d*y,z),(c,d*y,z+h),(a,d*y,z+h),mat,uvs=UV)


def _ends(b, plate):
    for sign in (1,-1):
        def slab(x,y,z,l,w,h,m):
            b.box(sign*x,y,z,l,w,h,m)
        for z,w,h,x,m in ((2.519,1.593,.22,3.562,SIGN),(.387,.446,.142,3.598,plate)):
            slab(x-.013,0.,z-.014,.024,w+.038,h+.028,BLACK)
            y = sign*w/2
            b.mb.add_quad((sign*x,-y,z), (sign*x,y,z), (sign*x,y,z+h),
                          (sign*x,-y,z+h),m,uvs=UV)
        slab(3.565,0.,.286,.041,1.52,.066,GREY)
        slab(3.554,0.,1.139,.018,1.598,.073,BLACK)
        if sign>0:
            slab(3.557,0.,.759,.018,1.552,.237,TEAL)
            slab(3.571,0.,.959,.013,1.216,.017,TRIM)
            slab(3.577,0.,.758,.012,.235,.116,WHITE)
            for y in (-.58,.158):
                b.link(BLACK,(3.567,y,1.168),(3.574,y+.085,1.376),.016)
                b.link(BLACK,(3.582,y-.166,1.328),(3.582,y+.372,1.454),.014)
        else:
            for j in range(7):
                slab(3.563,0.,.611+.046*j,.027,1.126,.024,GREY)
            slab(3.563,0.,2.466,.028,.671,.025,TAIL)
        for d in (-1,1):
            if sign>0:
                slab(3.581,d*.615,.56,.045,.375,.217,BLACK)
                slab(3.606,d*.615,.59,.013,.33,.074,LED)
                slab(3.607,d*.615,.703,.015,.334,.027,AMBER)
                slab(3.584,d*.656,.371,.027,.199,.062,LENS)
                # High stalks and split mirror glasses above the low fences.
                b.link(BLACK,(3.312,d*.997,2.399),(3.531,d*1.109,2.374),.023)
                b.link(BLACK,(3.531,d*1.109,2.374),(3.565,d*1.113,2.159),.022)
                b.shell(GREY,[(1.939,3.568,d*1.109,.048,.048),
                              (1.97,3.568,d*1.109,.057,.065),
                              (2.197,3.568,d*1.109,.055,.062)],12,.49)
                slab(3.51,d*1.11,1.971,.014,.089,.206,LENS)
            else:
                slab(3.566,d*.711,.512,.039,.146,.572,BLACK)
                for j,mat in enumerate((LED,TAIL,AMBER,TAIL)):
                    slab(3.59,d*.711,.542+.132*j,.019,.106,.092,mat)
            slab(3.56,d*.709,2.757,.025,.128,.028,AMBER if sign>0 else TAIL)


def _occupant(b, x, y, z, style, coat, drive=False):
    # The walker's scalp and face lofts are emitted in head-local space.
    # Apply a single seat transform to those lofts and the ear/neck details.
    local = MeshBuilder()
    _head(_Part(local,(0.,0.),0.,90.),style)
    seat = _Part(b.mb,(x+.026,y),z,90. if drive else (78.,98.,86.)[style])
    points = [seat.p(*v) for v in local._verts]
    for mat, faces in local._faces_by_mat.items():
        for face in faces:
            b.mb.add_triangle(*(points[v-1] for v,_,_ in face),mat)
    b.shell(coat,[(z,x+.008,y,.13,.162),(z+.271,x+.012,y,.138,.195),
                  (z+.432,x+.01,y,.123,.195),(z+.51,x+.028,y,.088,.088)],12)
    for d in (-1,1):
        elbow=(x+.126, y+d*.186, z+.17)
        hand=(x+.346,y+d*.13,z+(.316 if drive else .116))
        b.link(coat,(x+.014,y+d*.161,z+.399),elbow,.067,.059)
        b.link(coat,elbow,hand,.055,.042)
        b.oval(SKIN,*hand,.057,.034,.04)
        b.link(GREY,(x,y+d*.083,z+.041),(x+.323,y+d*.076,z+.007),.08,.067)
        b.link(GREY,(x+.323,y+d*.076,z+.007),(x+.342,y+d*.079,z-.357),.059,.046)
        b.oval(BLACK,x+.399,y+d*.079,z-.379,.114,.058,.048)


def _salon(b):
    for d in (-1,1):
        y=d*.518
        b.link(GRAB,(-3.36,y,2.176),(3.346,y,2.176),.017)
        for x in (-2.551,-1.316,-.246,1.382,2.521 if d<0 else 2.157):
            b.link(GRAB,(x,y,.548),(x,y,2.169),.018)
            b.link(TRIM,(x,y,2.176),(x,y,2.796),.017)
        for i in range(8):
            x=-2.39+i*.60
            b.link(GREY,(x,y,2.176),(x,y,2.039),.014)
            for u in (-1,1):
                b.link(GRAB,(x,y,2.042),(x+u*.075,y,1.948),.012)
            b.link(GRAB,(x-.075,y,1.948),(x+.075,y,1.948),.012)
    rows = ((-2.971,-.723,1.138,2),(-2.971,-.241,1.138,None),
            (-2.971,.249,1.138,1),(-2.971,.721,1.138,None),
            (-1.695,.725,1.097,None),(-.961,.726,1.005,2),(-.179,.72,1.005,None),
            (.545,.726,1.005,1),(1.302,.721,1.107,None),
            (.028,-.714,1.006,0),(.823,-.705,1.006,None),
            (2.616,.505,1.046,0))
    for i,(x,y,z,person) in enumerate(rows):
        driver=i==len(rows)-1
        base = .885 if abs(x+AXLE)<.50 else .548
        b.box(x,y,base,.134,.224,z-base-.062,TRIM)
        b.shell(SEAT,[(z-.081,x,y,.209,.203),(z-.023,x,y,.224,.213),
                      (z,x,y,.197,.201)],12,.39)
        b.shell(SEAT,[(z-.064,x-.19,y,.056,.211),(z+.419,x-.231,y,.048,.201),
                      (z+.544,x-.228,y,.041,.168)],12,.46)
        b.link(GRAB,(x-.227,y-.166,z+.541),(x-.227,y+.166,z+.541),.018)
        if person is not None:
            _occupant(b,x,y,z,person,("r12_jacket","r12_cabin","ped_cloth_dark",
                                      "ped_cloth_light","cycle_slate")[i%5], driver)
    b.box(3.272,.415,.541,.415,.904,.741,GREY)
    b.box(3.238,.451,1.264,.447,.901,.079,BLACK)
    b.link(GREY,(3.193,.504,1.193),(2.971,.504,1.354),.038)
    points=[(2.972+.082*cos(t),.504+.171*sin(t),1.356+.15*cos(t)) for t in
            (i*tau/18 for i in range(18))]
    for i,p in enumerate(points):
        b.link(BLACK,points[i-1],p,.018)
        if i%6==0:
            b.link(GREY,(2.971,.504,1.354),p,.015)


def _vehicles(radius, plate):
    body = MeshBuilder(BODY)
    b = _Part(body,(0.,0.),0.,90.)
    _shell(b,radius)
    _windows(b)
    _ends(b,plate)
    _salon(b)
    yield body
    for side, name in ((1,"L"),(-1,"R")):
        rim = MeshBuilder("R14_TransitRim_"+name)
        _wheel(rim,radius,side)
        b = _Part(rim,(0.,0.),0.,90.)
        b.link(TRIM,(0.,side*.109,0.),(0.,side*.133,0.),.207,n=32)
        b.link(STEEL,(0.,side*.133,0.),(0.,side*.153,0.),.083,.075,n=16)
        for i in range(8):
            dx, dz = cos(i*tau/8), sin(i*tau/8)
            for r,a,mat in ((.102,.013,STEEL),(.166,.025,GREY)):
                b.link(mat,(r*dx,side*.132,r*dz),(r*dx,side*.141,r*dz),a,n=8)
        yield rim


def finish_bus(scene, folder):
    """Replace one existing actor and four rims with no new transforms or tracks."""
    if scene.get("r14_bus"):
        return
    folder = Path(folder)
    traffic = next(c for c in scene["r06_traffic"] if c["id"]==CAR)
    wheels = [w for w in scene["r08_wheels"] if w["car"]==CAR]
    if (traffic["lane"]!=8.98 or traffic["start_s"]!=11.5 or traffic["wrap_s"]<=21.
            or scene["r12_loop_s"]!=48. or {w["id"][-2:] for w in wheels}!={"FL","FR","BL","BR"}):
        raise ValueError("R14 bus requires the R12 outer-lane trajectory and four original pivots")
    props = {p["id"]:p for p in scene["props"]}
    car = props[CAR]
    plate = car["material_overrides"].get("r12_sample_00","r12_sample_22")
    # 117 revolutions per lap, matching the established wheel_pitch exactly.
    radius = hypot(*traffic["velocity_en_mps"])*scene["r12_loop_s"]/(117*tau)
    _materials(scene, folder)
    for mesh in _vehicles(radius,plate):
        _smooth(mesh)
        share_smooth_vertices(mesh)
        rel = f"meshes/{mesh.name}.obj"
        missing = set(mesh.materials_used)-scene["materials"].keys()
        if missing:
            raise ValueError(f"Missing bus materials {missing}")
        mesh.export_obj(folder/rel)
        scene["custom_meshes"].append(dict(id=mesh.name, obj_path=rel, category="prop",
                                           materials=mesh.materials_used, source="generated"))
        for key in ("r09_import_normals","r14_meshes"):
            scene.setdefault(key,[]).append(mesh.name)
    car.update(mesh_id=BODY, material_overrides={}, material=WHITE)
    e,n,z = car["position_en_m"]
    a = radians(car["bearing_deg"])
    for wheel in wheels:
        uid = wheel["id"]
        x = AXLE if uid[-2]=="F" else -AXLE
        y = TRACK if uid[-1]=="L" else -TRACK
        wheel.update(axle_m=AXLE, track_m=TRACK, radius_m=radius)
        props[uid].update(mesh_id="R14_TransitRim_"+uid[-1],
                          position_en_m=[e+x*sin(a)-y*cos(a), n+x*cos(a)+y*sin(a), z+radius])
    scene["r14_bus"] = dict(id=CAR, wheelbase_m=2*AXLE, track_width_m=2*TRACK,
                            radius_m=radius, wheel_turns_per_loop=117, source="generated")
