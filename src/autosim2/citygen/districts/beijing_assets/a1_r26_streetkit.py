"""Near-field street fixtures at Hongda Middle Road and the shelter.

The old station-side posts and bins supply all locations. Door graphics,
metalwork, fastenings and wear are original scenic details, not a survey of
municipal equipment. The station, road, bike stands and trees stay untouched.
"""
from __future__ import annotations

from collections import Counter
from math import cos, hypot, pi, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r05_forecourt as forecourt
from . import a1_r19_frontage as frontage
from . import street_life
from .a1_r06_life import _Part
from .a1_r06_surfaces import _cast, _field, _normal
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r10_hongda import street_edge
from .a1_r11_shelter import _text
from .a1_r13_mall import _retain
from .roads_streetscape import HD_BRG, RJ_BRG, RJ_ORIGIN, _along_s


KIT, FRONT, LIFE = "R26_StreetKit", "R19_Frontage", "beijing_street_life"
BLUE, GREY = "r26_recovery", "r26_residual"
POST, PANEL, IRON = "r26_reflector", "r26_folded_steel", "r26_cast_iron"
BRIGHT, FRAME, SEAL = "r15_satin", "r15_frame", "r05_rubber"
BIN = street_edge(30.31, 1., .719)
BUS = frontage.xy(51.8, 18.4)


def _retained(spec, root, offset):
    """Match the original fixtures by material and all three OBJ positions.

    Restrict the search to the legacy generators. The new warning sign in
    R24, the cycle parking and the R25 surfaces never enter this candidate set.
    """
    old = MeshBuilder()
    front = spec["id"] == FRONT
    if front:
        frontage._posts(old)
    else:
        forecourt._plaza(old, offset)
        street_life._add_recycling_trash_bin(old, *BUS, .16, RJ_BRG)

    def part(p, mat):
        x, y = BIN if front else BUS
        if hypot(p[0]-x, p[1]-y) < (.50 if front else .62):
            return True
        return (not front and mat in ("metal_dark", "road_marking_yellow") and
                _along_s(p, RJ_ORIGIN, RJ_BRG) > 156.7)

    points = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in old._verts]
    remove = Counter((mat, *(points[i-1] for i, _, _ in f))
                     for mat, faces in old._faces_by_mat.items() for f in faces
                     if all(part(old._verts[i-1], mat) for i, _, _ in f))
    if sum(remove.values()) != (156 if front else 3510):
        raise ValueError("The Hongda street fixture reference topology changed")
    mesh = MeshBuilder(spec["id"])
    _retain(mesh, (root/spec["obj_path"]).read_text(encoding="utf-8"), remove)
    if any(remove.values()):
        raise ValueError(f"{mesh.name} unmatched original street fixtures")
    return mesh


def _door(blue):
    """Small, unbranded powder-coat graphics on each removable door."""
    sheet = Image.new("RGB", (512, 1024), "#afb3b1")
    draw = ImageDraw.Draw(sheet)
    ink = "#225e99" if blue else "#444d52"
    light = "#e4e6df"
    draw.rectangle((0, 15, 511, 100), ink)
    draw.rectangle((0, 109, 511, 116), ink)
    draw.rounded_rectangle((163, 254, 349, 440), 31, ink)
    if blue:
        # Returnable bottle and a folded sheet.
        draw.polygon(((265, 291), (311, 291), (338, 319), (338, 398), (265, 398)), light)
        draw.line(((310, 291), (310, 319), (336, 319)), ink, width=5)
        draw.rounded_rectangle((190, 326, 247, 405), radius=9, fill=light)
        draw.polygon(((190, 341), (202, 309), (202, 287), (235, 287),
                      (235, 309), (247, 340)), light)
        draw.rectangle((200, 279, 237, 289), light)
        draw.rectangle((191, 353, 246, 366), ink)
    else:
        draw.polygon(((197, 306), (316, 306), (303, 406), (210, 406)), light)
        draw.rounded_rectangle((190, 290, 322, 301), 4, light)
        draw.rectangle((233, 279, 279, 295), light)
        for x in (235, 256, 277):
            draw.line((x, 324, x, 387), ink, width=6)
    _text(draw, (256, 510), "可回收物" if blue else "其他垃圾", 67, ink, "mm")
    _text(draw, (256, 586), "RECYCLABLES" if blue else "OTHER WASTE", 24, ink, "mm", False)
    return np.asarray(sheet, dtype="f")


def _finish(key):
    post = key == POST
    w, h = (2048, 1024) if post else ((512, 1024) if key in (BLUE, GREY) else (1024, 1024))
    rng = np.random.default_rng(260529 + (BLUE, GREY, POST, PANEL, IRON).index(key))
    x = (np.arange(w, dtype="f")[None, :]+.5)/w
    y = (np.arange(h, dtype="f")[:, None]+.5)/h

    def field(nx, ny):
        return _field(rng, w, h, nx, ny)

    grain, grit = field(w//2, h//2), field(w//6, h//6)
    dust = np.maximum(0., field(53, 6) + .31*grit)
    dabs = field(35, 27)
    foot = np.clip((y-.73)*4.+.075*dabs, 0., 1.)
    runs = np.clip(field(w//7, 6)-.31, 0., 1.67)
    scratches = np.clip((field(w//15, h//2)-1.98)*3., 0., 1.)
    if post:
        # Four different wear patterns. Bands correspond to the proud
        # reflective sleeves in the geometry, including narrow unpainted rims.
        z = .812 - y*.606
        amber = np.zeros_like(z)
        for level in (.34, .542, .727):
            amber += ((z > level) & (z < level+.068)).astype("f")
        surface = np.array([46., 49., 49.], dtype="f") + amber[..., None]*[174., 120., 5.]
        chipped = np.clip((grain*.55 + grit*.69 + dabs*.33 + foot*.54 - 1.78)*2.2, 0., 1.)
        variation = 4.3*grain + 4.5*grit + 3.7*dabs + 26.*foot - 4.*dust
        rgb = surface + variation[..., None]
        rgb += (106.-rgb)*np.maximum(chipped, scratches*.64)[..., None]
        rough = 147.-53.*amber+49.*foot+26.*chipped+7.*grain
        height = .19*grain+.16*grit-.66*chipped+1.13*amber
    else:
        iron = key == IRON
        if key in (BLUE, GREY):
            base = _door(key == BLUE)
        else:
            base = np.array([78., 74., 67.] if iron else [92., 96., 94.], dtype="f")
        edge = np.minimum(np.minimum(x, 1.-x), np.minimum(y, 1.-y))
        exposed = np.clip((.014-edge)*91.+.26*grit, 0., 1.)
        debris = np.clip(grit+.39*dabs+foot-1.42, 0., 1.)
        light = ((9.1 if iron else 2.4)*grain + 4.3*grit + 3.1*dabs
                 + 2.6*field(17, 491) - 4.8*runs - 19.*foot - 20.*debris
                 + 18.*exposed + 26.*scratches)
        rgb = base + light[..., None] + (foot*dust)[..., None]*[9., 4., -1.]
        rough = (203. if iron else 127.) + 11.*grit + 36.*foot + 14.*debris - 22.*exposed
        height = (.62 if iron else .149)*grain + .13*grit - .6*debris - .5*scratches
    return rgb, _normal(height, .18), np.repeat(rough[..., None], 3, axis=2)


def _materials(scene, root):
    mats = scene["materials"]
    for key, metal in ((BLUE, .23), (GREY, .23), (POST, .12), (PANEL, .46), (IRON, .43)):
        mat = mats[key] = dict(mats[FRAME], metallic=metal, uv_scale=[1., 1.],
                               texture_tint_linear=[1.]*3)
        for suffix, slot, data in zip(("paint", "normal", "rough"),
                ("texture_id", "normal_texture_id", "roughness_texture_id"), _finish(key)):
            name = key+"_"+suffix
            path = f"textures/{name}.png"
            Image.fromarray(_cast(data)).save(root/path, compress_level=1)
            scene["textures"].append(dict(id=name, path=path, source="generated",
                                          srgb=suffix=="paint"))
            mat[slot] = name


def _press(p, x, y, rows, mat):
    """Horizontal radiused-rectangle sections, with softened shoulders and hem."""
    rings = []
    for z, length, depth, radius in rows:
        ring = []
        for k, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(5):
                t = (k+j/4)*pi*.5
                ring.append(p.p(x + a*(length*.5-radius)+radius*cos(t),
                                y + b*(depth*.5-radius)+radius*sin(t), z))
        rings.append(ring)
    p.mb.add_loft(rings, mat, cap_start=True, cap_end=True, uv_scale_m=.66)


def _bin(mb, at, bearing):
    """A hood and two recessed mouths with angled stainless return chutes."""
    p = _Part(mb, at, 0., bearing+180.)
    _press(p, 0., 0., ((.157, .732, .334, .028), (.174, .738, .342, .031),
                         (.223, .738, .342, .031), (.235, .72, .325, .024)), IRON)
    _press(p, 0., 0., ((.226, .728, .315, .028), (.243, .78, .343, .034),
                         (.835, .78, .343, .034), (.864, .786, .352, .036)), FRAME)
    _press(p, 0., 0., ((.846, .788, .353, .036), (.857, .791, .361, .036),
                         (.87, .791, .361, .036), (.885, .768, .344, .031)), BRIGHT)
    # Keep the opening genuinely recessed. Only the back wall closes it.
    p.box(0., .124, .874, .753, .052, .179, SEAL)
    _press(p, 0., 0., ((1.031, .793, .362, .035), (1.044, .829, .397, .046),
                         (1.056, .832, .398, .047)), FRAME)
    _press(p, 0., 0., ((1.055, .828, .392, .041), (1.061, .844, .411, .052),
                         (1.077, .844, .411, .052), (1.105, .817, .39, .057),
                         (1.122, .765, .349, .069), (1.127, .719, .299, .081)), BRIGHT)
    for x in (-.37, 0., .37):
        w = .051 if x else .035
        _press(p, x, 0., ((.863, w+.023, .343, .014), (.894, w, .337, .012),
                          (1.025, w, .347, .012), (1.053, w+.02, .361, .013)), BRIGHT)
    for side in (-1., 1.):
        x = side*.182
        p.box(x, -.17, .255, .358, .014, .582, SEAL)
        p.box(x, -.177, .26, .35, .016, .573, BRIGHT)
        # Local -Y is the street face. Lettering runs from left to right.
        mb.add_quad(*(p.p(x+u, -.1856, z) for u, z in
                      ((-.171, .265), (.171, .265), (.171, .827), (-.171, .827))),
                    BLUE if side < 0 else GREY,
                    uvs=((0., 0.), (1., 0.), (1., 1.), (0., 1.)))
        for z in (.291, .718):
            p.link(BRIGHT, (side*.351, -.184, z), (side*.351, -.184, z+.068), .008, n=10)
            p.link(FRAME, (side*.351, -.184, z+.029), (side*.351, -.184, z+.034), .009, n=10)
        p.link(BRIGHT, (x-side*.121, -.184, .715), (x-side*.121, -.195, .715), .014, n=12)
        p.box(x-side*.121, -.196, .71, .003, .003, .011, SEAL)
        for j in range(3):
            p.box(x, -.188, .3+.014*j, .143, .008, .004, FRAME)
            p.box(x, -.191, .304+.014*j, .145, .004, .002, BRIGHT)
        for a, b, z, Z, key in ((-.164, -.109, .885, .915, BRIGHT),
                                 (-.109, .075, .915, .891, SEAL)):
            mb.add_quad(p.p(x-.155, a, z), p.p(x-.155, b, Z), p.p(x+.155, b, Z),
                        p.p(x+.155, a, z), key, uv_scale_m=.41, flip=True)
        for z in (.26, .807, 1.065):
            p.link(BRIGHT, (side*.387, .027, z), (side*.397, .027, z), .009, n=8)
        p.box(side*.39, .012, .621, .004, .148, .069, IRON)
        for j in range(4):
            p.box(side*.392, .012, .625+j*.016, .007, .151, .004, BRIGHT)


def _post(mb, i, xy):
    """Bolted baseplate, dirty film edges and a shallow radiused top cap."""
    lean = -.068 if i == 4 else .013*sin(i*1.84)
    for z, r, r2, height, mat in ((.159, .098, .098, .027, IRON),
                (.186, .098, .084, .011, FRAME), (.197, .073, .067, .024, SEAL)):
        mb.add_cylinder(*xy, z, r, r2, height, mat, segments=20)
    for j in range(3):
        a = tau*j/3.+i*.136
        mb.add_cylinder(xy[0]+.084*cos(a), xy[1]+.084*sin(a), .186, .009, .009,
                        .012, BRIGHT, segments=6)
    def pt(z, rad, j):
        u = (z-.206)/.606
        a = j*tau/18.
        return xy[0]+lean*u+rad*cos(a), xy[1]-.48*lean*u+rad*sin(a), z
    rings = [(.206, .064), (.242, .064), (.25, .061)]
    for z in (.34, .542, .727):
        rings.extend(((z-.002, .06), (z, .062), (z+.068, .062), (z+.07, .06)))
    rings.extend(((.802, .06), (.809, .054), (.812, .048)))
    for (a, r), (b, s) in zip(rings, rings[1:]):
        for j in range(18):
            u = ((i % 4)+j/18.)*.25
            v, V = (a-.206)/.606, (b-.206)/.606
            mb.add_quad(pt(a, r, j), pt(a, r, j+1), pt(b, s, j+1), pt(b, s, j),
                        POST, uvs=((u, v), (u+1/72, v), (u+1/72, V), (u, V)))
    for j in range(18):
        mb.add_triangle(pt(.812, .048, j), pt(.812, .048, j+1), pt(.812, 0., 0), FRAME)


def _back(mb, s):
    """A pair of folded access sheets behind the two surviving R15 crossbars."""
    p = _Part(mb, frontage.xy(s, 34.1), 0., RJ_BRG)
    for side in (-1., 1.):
        x = .504*side
        p.box(x, .055, 1.012, .999, .013, 1.364, SEAL)
        p.box(x, .063, 1.019, .984, .013, 1.351, FRAME)
        mb.add_quad(*(p.p(x+u, .0705, z) for u, z in
                      ((.485, 1.031), (-.485, 1.031), (-.485, 2.36), (.485, 2.36))),
                    PANEL, uvs=((0., 0.), (1., 0.), (1., 1.), (0., 1.)))
        for sign in (-1., 1.):
            p.box(x+sign*.488, .074, 1.018, .011, .013, 1.347, FRAME)
            for z in (1.061, 1.634, 2.309):
                u = x+sign*.456
                p.link(FRAME, (u, .069, z), (u, .078, z), .0125, n=12)
                p.link(BRIGHT, (u, .077, z), (u, .082, z), .0075, n=6)
        for z in (1.24, 1.88):
            p.box(side*.991, .076, z, .047, .018, .136, BRIGHT)
            p.link(FRAME, (side*1.012, .087, z), (side*1.012, .087, z+.141), .013, n=10)
        for z in (1.158, 2.127):
            for x1 in (.105, .901):
                p.box(side*x1, .08, z+.01, .052, .046, .056, FRAME)
                p.link(BRIGHT, (side*x1, .138, z+.036), (side*x1, .149, z+.036), .01, n=6)
        # Anchor plates outside the existing posts, in the concrete footings.
        p.box(side*1.092, 0., .273, .206, .231, .016, FRAME)
        for x1 in (1.017, 1.167):
            for y1 in (-.082, .082):
                p.link(BRIGHT, (side*x1, y1, .288), (side*x1, y1, .304), .012, n=6)
        p.box(side*1.092, .07, .311, .031, .007, .546, FRAME)
        for y1 in (-.215, .216):
            p.box(side*1.194, y1, 2.501, .014, .046, .107, FRAME)
    p.box(0., .244, 2.501, 2.401, .017, .039, FRAME)
    p.box(0., .252, 2.495, 2.404, .014, .011, BRIGHT)
    _press(p, 0., 0., ((2.593, 2.397, .493, .029), (2.606, 2.389, .49, .036),
                       (2.617, 2.332, .456, .037)), FRAME)


def _grate(mb, xy, az):
    """Quarter castings inside the existing R10 granite. Keep the root flare
    and the original earth visible through a 1.04 m centre and narrow slots.
    """
    p = _Part(mb, xy, 0., az)
    for k in range(4):
        a = pi*.5*k
        c, s = cos(a), sin(a)
        def pt(x, y, z):
            return p.p(c*x-s*y, s*x+c*y, z)

        def web(u, v, left, right, height):
            def ends(t, f, z):
                x = .519/hypot(1., t)
                X = x+f*(.596-x)
                return pt(X, t*X, z)
            rings = [[ends(t, f, z) for f, z in
                      ((left, .165), (left, height), (right, height), (right, .165))]
                     for t in (u, v)]
            mb.add_loft(rings, IRON, cap_start=True, cap_end=True, uv_scale_m=.34)

        for i in range(28):
            t = -1. + (i+.5)/14
            # Outer bars and inner ring described in the same tapered frame.
            span = .596 - .519/hypot(1., t)
            left, right = .019/span, 1.-.022/span
            u, v = t-.5/14, t+.5/14
            web(u, v, 0., left, .186)
            web(u, v, right, 1., .186)
            web(t-.017, t+.017, left-.011, right+.011, .183)
            if abs(t) > .52:
                web(u, v, .464, .536, .181)
        # Tie bolts and corner splice at the interface between quarter panels.
        pos = pt(.537, .537, .172)
        mb.add_cylinder(*pos, .041, .038, .016, FRAME, segments=12)
        mb.add_cylinder(*pt(.537, .537, .188), .018, .017, .005, BRIGHT, segments=6)
        p.link(IRON, (.52*c-.52*s, .52*s+.52*c, .174),
               (.596*c-.596*s, .596*s+.596*c, .174), .011, n=6)
        # Segmented bevel along the existing square kerb. Surface gaps expose
        # the old stone and a narrow dark line, not the surrounding paving.
        for j in range(3):
            y0 = -.595+j*.397
            y1 = y0+.391
            profile = ((.604, .182), (.606, .19), (.618, .195), (.673, .195),
                       (.683, .188), (.683, .18))
            rings = [[pt(x, y, z) for x, z in profile] for y in (y0, y1)]
            mb.add_loft(rings, "r22_garden_face", cap_start=True, cap_end=True,
                        uv_scale_m=.65)


def _fixtures():
    mb = MeshBuilder(KIT)
    _bin(mb, BIN, HD_BRG-8.)
    _bin(mb, BUS, RJ_BRG)
    for i in range(23):
        t = 23.+2*i
        xy = frontage.xy(157.96, t) if t <= 45. else street_edge(t, 1., 4.08)
        _post(mb, i, xy)
    for s in (151.65, 154.15):
        _back(mb, s)
    for s in (34., 48.):
        _grate(mb, frontage.xy(s, 16.25), RJ_BRG)
    for t in (28., 42.):
        _grate(mb, street_edge(t, 1., 1.42), HD_BRG)
    _smooth(mb)
    share_smooth_vertices(mb)
    return mb


def finish_streetkit(scene, folder):
    """Add after R25, reading the current OBJ paths including the R24 fixtures."""
    root = Path(folder)
    specs = {s["id"]: s for s in scene["custom_meshes"]}
    if KIT in specs:
        return
    offset = scene["r20_station"]["offset_u_m"]
    front = _retained(specs[FRONT], root, offset)
    life = _retained(specs[LIFE], root, offset)
    fixtures = _fixtures()
    _materials(scene, root)
    for mb in (front, life, fixtures):
        missing = set(mb.materials_used) - scene["materials"].keys()
        if missing:
            raise ValueError(f"Missing materials for {mb.name}: {missing}")
        rel = f"meshes/{mb.name}_r26_kit.obj"
        mb.export_obj(root / rel)
        if mb is fixtures:
            actor = next(a for a in scene["props"] if a.get("mesh_id") == LIFE)
            scene["custom_meshes"].append(dict(id=KIT, obj_path=rel, category="prop",
                materials=mb.materials_used, source="generated"))
            scene["props"].append(dict(actor, id=KIT, mesh_id=KIT, material_overrides={},
                                       tags=[KIT], cast_shadow=True))
            scene.setdefault("r09_import_normals", []).append(KIT)
        else:
            specs[mb.name].update(obj_path=rel, materials=mb.materials_used)
        ids = scene.setdefault("r26_meshes", [])
        if mb.name not in ids:
            ids.append(mb.name)
