"""Road fleet finish pass. Call after the parking and waiting-car layouts.

All geometry is in car-local metres (+X forward, +Y left). A common mesh
per cabin/type keeps the traffic and parking actors lightweight. Instance
materials carry the colour and the two matched, fictitious sample plates.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .a1_r06_life import BLACK, GREY, INK, IVORY, SKIN, STEEL, MeshBuilder, _Part
from .a1_r08_cars import GLASS, LED, TAIL, build_body
from .a1_r08_walkers import _head
from .a1_r09_environment import share_smooth_vertices


PAINT = "car_paint_silver"
PLATE = "r12_sample_00"
SATIN = "r12_satin"
TRIM = "r12_cabin"
COAT = "r12_jacket"
LENS = "r12_lens"


class _BodyMesh(MeshBuilder):
    def add_loft(self, rings, material, *args, **kwargs):
        # The R09 shell is capped with a fan. Averaging its normals directly
        # into the hood and fenders produces large triangular reflections.
        # Roll the last 6 mm into the face and leave the fan nearly planar.
        if (material == PAINT and len(rings) > 30 and len(rings[0]) == 19
                and kwargs.get("cap_start") and kwargs.get("cap_end")):
            def edge(row, sign, dx, sy, sz):
                center = (max(z for _,_,z in row) + min(z for _,_,z in row))*.5
                return [(x+sign*dx, y*sy, center+(z-center)*sz) for x,y,z in row]
            rings = [edge(rings[0], -1,.006,.952,.924),
                     edge(rings[0], -1,.005,.982,.973),
                     *rings,
                     edge(rings[-1], 1,.005,.982,.973),
                     edge(rings[-1], 1,.006,.952,.924)]
        super().add_loft(rings, material, *args, **kwargs)


def _sample(i):
    """Non-registration format. The first character literally says 'sample'."""
    letters = "HYKTPGVDLFBRXC"
    n = (i*1789 + 4267) % 10000
    return f"{letters[i % len(letters)]}{n // 100:02d}{letters[(i*3+7) % len(letters)]}{n % 100:02d}"


def _draw_sample(i):
    blue = ((12, 56, 143), (15, 61, 157), (15, 67, 152))[i % 3]
    green = i % 7 in (3, 5)
    fg = (19, 38, 35) if green else (238, 245, 239)
    im = Image.new("RGB", (512, 256), blue)
    d = ImageDraw.Draw(im)
    if green:
        for y in range(256):
            a = min(1., max(0., (y-30)/202))
            d.line((0, y, 511, y), fill=(int(226-151*a), int(239-46*a), int(223-124*a)))
    d.rounded_rectangle((7, 12, 504, 243), 14, outline=fg, width=5)
    chinese = Path("C:/Windows/Fonts/msyhbd.ttc")
    if chinese.exists():
        face = ImageFont.truetype(str(chinese), 69)
        prefix = "样"
    else:
        face = ImageFont.truetype("DejaVuSans-Bold.ttf", 68)
        prefix = "S"
    font = ImageFont.truetype("arialbd.ttf" if chinese.exists() else "DejaVuSans-Bold.ttf", 92)
    # Independent glyph cells reproduce a condensed typeface without relying
    # on character widths. Stretch the texture back to plate aspect in UVs.
    def glyph(ch, x, width, face):
        left, top, right, bottom = face.getbbox(ch)
        mask = Image.new("L", (right-left, bottom-top))
        ImageDraw.Draw(mask).text((-left, -top), ch, font=face, fill=255)
        im.paste(fg, (x, 53, x+width, 206), mask.resize((width, 153), Image.Resampling.LANCZOS))

    glyph(prefix, 23, 64, face)
    serial = _sample(i)
    glyph(serial[0], 97, 48, font)
    d.ellipse((154, 114, 169, 139), fill=fg)
    for j, c in enumerate(serial[1:]):
        glyph(c, 181+63*j, 51, font)
    return im.resize((256, 128), Image.Resampling.LANCZOS)


def _materials(m):
    m[GLASS].update(roughness=.134, specular=.63, metallic=.14,
                    opacity=.322, base_color=[.145, .209, .236])
    m[SATIN] = dict(m[STEEL], base_color=[.42, .45, .47], metallic=.74, roughness=.24)
    m[TRIM] = dict(m[INK], base_color=[.29, .255, .223], roughness=.56)
    m[COAT] = dict(m[INK], base_color=[.18, .245, .315], roughness=.79)
    m[LENS] = dict(m[STEEL], base_color=[.21, .29, .38], metallic=.54, roughness=.105)
    m["r12_park_lens"] = dict(m[LENS], base_color=[.67, .71, .75])
    m["r12_park_red"] = dict(m[TAIL], base_color=[.48, .045, .025], emissive_strength=0.)
    for key, rgb, metal, rough in (
            ("black", [.082,.092,.11], .45,.239), ("silver", [.63,.665,.689], .61,.227),
            ("white", [.866,.856,.832], .27,.215), ("blue", [.165,.267,.363], .49,.203),
            ("slate", [.279,.306,.32], .59,.245), ("pearl", [.826,.837,.854], .39,.23),
            ("garnet", [.416,.113,.103], .42,.232), ("teal", [.131,.26,.28], .43,.217),
            ("sand", [.58,.548,.482], .54,.229)):
        m["r12_auto_"+key] = dict(m[PAINT], base_color=rgb, metallic=metal,
                                    roughness=rough, specular=.59)


def _plates(b):
    for sign, x in ((1, 2.378), (-1, -2.374)):
        # The R09 black registration bracket is retained below a thin rolled lip.
        b.box(x+sign*.017, 0, .412, .007, .45, .145, SATIN)
        front = x+sign*.021
        y = sign*.222
        b.mb.add_quad((front,-y,.414), (front,y,.414), (front,y,.555), (front,-y,.555),
                      PLATE, uvs=((0.,0.), (1.,0.), (1.,1.), (0.,1.)))
        for side in (-1,1):
            for z in (.431,.539):
                b.link(SATIN, (front,side*.15,z), (front+sign*.005,side*.15,z), .0065,n=8)


def _driver(b, h, style, *, aligned=False):
    y = .378
    z = h + (.036 if h > 1 else 0.) - .012*style
    # Reuse the commuter head at seated eye height, behind the wheel.
    seat=_Part(b.mb,(.285,y),z-.322,90.+(0.,-4.,3.)[style])
    if aligned:
        # Loft and facial details are authored in different local frames.
        # Build them around the origin, then transform every vertex once.
        local=MeshBuilder()
        _head(_Part(local,(0.,0.),0.,90.),style)
        points=[seat.p(*v) for v in local._verts]
        for mat,faces in local._faces_by_mat.items():
            for tri in faces:
                b.mb.add_triangle(*(points[v-1] for v,_,_ in tri),mat,
                                  uvs=tuple(local._uvs[t-1] for _,t,_ in tri))
    else:
        _head(seat,style)
    b.shell(COAT, [(h+.038,.326,y,.118,.158), (z+.146,.318,y,.111,.19),
                   (z+.183,.312,y,.089,.169), (z+.211,.298,y,.066,.078)],14)
    b.shell(TRIM, [(z+.191,.31,y,.089,.103), (z+.226,.307,y,.077,.085)],12)
    for side in (-1,1):
        shoulder = (.317,y+side*.161,z+.143)
        elbow = (.408,y+side*.192,h+.108)
        wrist = (.476,y+side*.146,h+.218+side*.02)
        b.oval(COAT,*shoulder,.068,.068,.062)
        b.link(COAT,shoulder,elbow,.067,.048,10)
        b.link(COAT,elbow,wrist,.05,.036,10)
        b.oval(SKIN,.509,wrist[1],wrist[2]+.009,.035,.034,.047,10)
        b.oval(SKIN,.486,wrist[1]-side*.021,wrist[2]+.023,.022,.017,.026)
    # Belt turns over the outboard shoulder then crosses the torso.
    belt = [(.179,y+.207,z+.25), (.32,y+.148,z+.204),
            (.42,y+.079,z+.162), (.442,y-.026,z+.099), (.429,y-.126,h+.056)]
    for a,c in zip(belt,belt[1:]):
        b.link(BLACK,a,c,.016,n=5)


def _cabin(b, h, suv):
    # Two-tone upholstery, headrest rods, steering hub and switch pads.
    for d in (-1,1):
        for x in (.227,-.902):
            y = d*.387
            b.shell(TRIM, [(h+.068,x+.065,y,.052,.173), (h+.194,x+.005,y,.055,.16),
                           (h+.238,x-.027,y,.033,.139)],10)
            for side in (-1,1):
                b.link(SATIN,(x-.071,y+side*.067,h+.22),(x-.079,y+side*.067,h+.285),.007)
            b.oval(TRIM,x-.047,y,h+.297,.056,.13,.074,10)
        b.link(GREY,(.501,.378,h+.203),(.51,.378+.139*d,h+.218),.025,.015,8)
        b.box(.485,.378+.083*d,h+.2,.014,.029,.012,SATIN)
    b.link(SATIN,(.5,.378,h+.19),(.51,.378,h+.063),.023,.014,8)
    b.oval(BLACK,.501,.378,h+.206,.038,.072,.058,12)
    b.oval(GREY,.479,.378,h+.214,.018,.051,.033,10)
    b.oval(BLACK,.714,.378,h+.12,.125,.226,.081,12)
    b.box(.655,0,h+.103,.035,.288,.136,BLACK)
    b.box(.636,0,h+.12,.005,.258,.107,LENS)
    # Interior mirror and windshield wipers. Follow the crowned R09 glass.
    roof = h + (.638 if suv else .528)
    b.link(BLACK,(.555,0,roof-.096),(.491,0,roof-.152),.015)
    b.oval(BLACK,.49,0,roof-.15,.03,.133,.046,10)
    b.oval(SATIN,.474,0,roof-.15,.019,.118,.038,10)
    def windshield(x,y):
        t = (1.176-x)/.616
        w = .826-.102*t
        return x,y,h+.022+t*(roof-h-.155)+.063*(1-(y/w)**2)
    for d in (-1,1):
        y0 = .32*d
        line = [windshield(1.117-.011*i,y0-.301+.15*i) for i in range(5)]
        for a,c in zip(line,line[1:]):
            b.link(BLACK,a,c,.009,n=5)
        b.link(GREY,windshield(1.147,y0-.214),line[2],.008,n=5)


def _fascia(b, h, suv):
    # Recessed lamp bezels and paired projector optics float just ahead of
    # the original black extrusion. Keep the R09 signature running lights.
    for d in (-1,1):
        def p(x,y,z):
            return x,d*y,z
        for j in range(2):
            x, y, z = 2.403-.002*j, .414+.09*j, h-.298
            b.link(SATIN,p(x-.014,y,z),p(x+.002,y,z),.039,.036,14)
            b.link(LENS,p(x+.002,y,z),p(x+.006,y,z),.03,.026,14)
            b.oval(LED,x+.005,d*y,z,.007,.016,.014,10)
        b.link(SATIN,p(2.397,.349,h-.333),p(2.388,.58,h-.328),.006)
        b.link(SATIN,p(2.388,.58,h-.328),p(2.326,.758,h-.293),.006)
        b.link(SATIN,p(2.326,.758,h-.293),p(2.191,.877,h-.252),.006)
        # Quarter-panel seam and mirror indicator.
        b.link(SATIN,p(.901,.958,h+.08),p(.893,1.052,h+.085),.008)
        b.link(LENS,p(.893,1.052,h+.085),p(.857,1.091,h+.084),.007)
        b.link(GREY,p(2.296,.724,.476),p(2.177,.864,.524),.005,n=5)
        b.link(GREY,p(2.177,.864,.524),p(1.849,.918,.546),.005,n=5)
        # Bumper return below the front side intakes, plus parking sensors.
        for a,c in (((2.368,.21,.248),(2.337,.589,.232)),
                    ((2.337,.589,.232),(2.236,.799,.231)),
                    ((2.236,.799,.231),(2.083,.882,.224))):
            b.link(PAINT,p(*a),p(*c),.033,.031,9)
        for x,y,z in ((2.349,.368,.576), (-2.36,.42,.484)):
            b.link(SATIN,p(x-.009,y,z),p(x+.009,y,z),.014,n=10)
        # Rear diffuser, exhaust finishers, reversing lamps and hatch seams.
        b.link(BLACK,p(-2.361,0,.29),p(-2.335,.57,.275),.053,.055,10)
        b.link(BLACK,p(-2.335,.57,.275),p(-2.184,.842,.249),.055,.029,10)
        b.link(SATIN,p(-2.395,0,.255),p(-2.365,.55,.239),.009)
        b.link(SATIN,p(-2.365,.55,.239),p(-2.222,.814,.215),.009)
        b.link(SATIN,p(-2.304,.625,.252),p(-2.381,.625,.252),.054,.05,14)
        b.link(BLACK,p(-2.378,.625,.252),p(-2.384,.625,.252),.041,n=14)
        b.link(STEEL,p(-2.399,.36,h-.169),p(-2.394,.483,h-.167),.012,n=6)
        b.link(GREY,p(-2.36,.555,h-.237),p(-2.364,.52,.377),.005,n=5)
        b.link(GREY,p(-2.364,.52,.377),p(-2.364,0,.377),.005,n=5)
    # A broad vent in the upper SUV bumper, a narrow opening on the sedan.
    z1, z2 = .574,h-.228
    b.box(2.356,0,z1,.014,.666,z2-z1,BLACK)
    for j in range(-7,8):
        y = j*.041
        if abs(y) < .068:
            continue
        b.link(GREY,(2.369,y,z1),(2.369,y*1.04,z2),.007,n=5)
    for i in range(4 if suv else 2):
        b.box(2.369,0,z1+.012+.049*i,.009,.65,.007,SATIN)
    b.box(2.371,0,z2,.012,.681,.009,SATIN)
    b.box(-2.363,0,.612,.018,.371,.028,SATIN)
    b.box(-2.376,0,.615,.013,.144,.015,BLACK)


def _body(mid, suv, style):
    mb = _BodyMesh(mid)
    b = _Part(mb,(0.,0.),0.,90.)
    h = 1.012 if suv else .906
    _cabin(b,h,suv)
    if style is not None:
        _driver(b,h,style)
    _fascia(b,h,suv)
    _plates(b)
    # build_body performs the final normal smoothing over the combined mesh.
    build_body(mb, "silver", suv, r09=True)
    # In R09 these two materials exclusively carry the former blue plate
    # and its box-built strokes. Keep the bracket and discard those faces.
    for old in ("sign_blue",IVORY):
        mb._faces_by_mat.pop(old,None)
    share_smooth_vertices(mb)
    return mb


def finish_cars(scene, folder):
    """Replace R08 body references. Keep all positions, tracks and wheel pivots."""
    root = Path(folder)
    cars = [a for a in scene["props"] if a.get("mesh_id","").startswith("R08_Car_")]
    if not cars:
        return
    live = {entry["id"] for entry in scene.get("r06_traffic", [])}
    live.update(car["id"] for car in cars if car["id"].startswith("R12_Queue_"))
    mats = scene["materials"]
    _materials(mats)
    meshes = scene["custom_meshes"]
    meshes[:] = [m for m in meshes if not m["id"].startswith("R08_Car_")]
    textures = scene["textures"]
    textures[:] = [t for t in textures if not t["id"].startswith("r12_sample_")]
    built = {}
    for i, car in enumerate(cars):
        # No atlas offset is needed. One small texture per car shares the
        # same slot and geometry on both ends, including the registration lip.
        name = f"r12_sample_{i:02d}"
        path = f"textures/{name}.png"
        _draw_sample(i).save(root/path)
        textures.append(dict(id=name, path=path, srgb=True, source="generated"))
        mats[name] = dict(mats["sign_blue"], texture_id=name, roughness=.34, metallic=.12)
        suv = "_SUV_" in car["mesh_id"]
        style = i%3 if car["id"] in live else None
        suffix = "Park" if style is None else "Drive"+str(style)
        mid = "R08_Car_"+("SUV_" if suv else "Sedan_")+"R12_"+suffix
        if mid not in built:
            mb = _body(mid, suv, style)
            path = f"meshes/{mid}.obj"
            mb.export_obj(root/path)
            meshes.append(dict(id=mid, obj_path=path, category="prop",
                               materials=mb.materials_used, source="generated"))
            built[mid] = True
        color = car["material"].removeprefix("car_paint_")
        extras = {"black":"slate", "blue":"teal", "white":"pearl", "silver":"sand"}
        if i in (9,23):
            color = "garnet"
        elif i%4 in (0,3):
            color = extras.get(color,color)
        overrides = dict(car.get("material_overrides") or {})
        overrides.update({PLATE:name, PAINT:"r12_auto_"+color})
        if style is None:
            overrides.update({LED:"r12_park_lens", TAIL:"r12_park_red"})
        else:
            overrides[COAT] = (COAT,TRIM,INK)[style]
        car.update(mesh_id=mid, material_overrides=overrides)
    for key in ("r09_meshes", "r09_import_normals"):
        ids = scene.setdefault(key, [])
        ids[:] = [n for n in ids if not n.startswith("R08_Car_")] + list(built)
