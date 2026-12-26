"""Street name and street vendor's seat, Hongda Middle Road, R74.

Keep the original R19 post centre. The photo landmarks constrain a plausible
camera, not surveyed control points. All graphics and ageing are generated.
"""
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_life import _Part
from .a1_r06_surfaces import _normal
from .a1_r10_hongda import street_edge
from .a1_r11_showroom import _xy
from .a1_r11_shelter import _text
from .a1_r19_frontage import HD_BRG, STREET, INOX, xy
from .a1_r26_streetkit import _press
from .a1_r27_grove import _read, _write
from .roads_streetscape import RJ_BRG, RJ_ORIGIN

NAME = "R74_HongdaBlade"
SEAT = "R74_ApronSeat"
OLD = "R19_Frontage"
AT = street_edge(25.08, 1., .79)
FILM = "r74_hongda_film"
RIM = "r74_rolled_lip"
POST = "r74_post_enamel"
GRIT = "r74_brake_dust"
SEAL = "r05_rubber"


def _unbolt(scene, root):
    spec = next(m for m in scene["custom_meshes"] if m["id"] == OLD)
    fields, grid, groups = _read(root/spec["obj_path"])
    a = np.deg2rad(RJ_BRG)
    origin = (np.array(AT)-RJ_ORIGIN) @ np.array([[sin(a), cos(a)], [cos(a), -sin(a)]])
    kept, removed = {}, {}
    for mat, tri in groups.items():
        near = np.linalg.norm(grid[tri[:, :, 0]]-origin, axis=2) < .82
        if not (near.all(1) == near.any(1)).all():
            raise ValueError("Hongda post shares geometry with island")
        mask = near.all(1)
        if mask.any():
            removed[mat] = int(mask.sum())
        if (~mask).any():
            kept[mat] = tri[~mask]
    if removed != {INOX: 128, "r13_ochre": 54, STREET: 4}:
        raise ValueError(removed)
    rel = f"meshes/{OLD}_r74.obj"
    _write(root/rel, OLD, fields, kept)
    spec.update(obj_path=rel, materials=list(kept))
    return sum(removed.values())


def _sheet(scene, root):
    # Brush streaks follow rain down the enamel. A narrow band of deposits
    # collects at the return lip. Dirt also varies the specular width.
    mats = scene["materials"]
    for name, colour, rough, metal in (
            (RIM, [.565, .575, .535], .37, .72),
            (POST, [.827, .672, .275], .42, .22),
            (GRIT, [.322, .29, .207], .72, .17)):
        mats[name] = dict(mats[INOX], base_color=colour, roughness=rough,
                          metallic=metal, specular=.47)
    w, h = 1536, 512
    plate = Image.new("RGB", (w, h), "#2a7966")
    g = ImageDraw.Draw(plate)
    g.rounded_rectangle((23, 22, w-24, h-23), 50, outline="#e7ecd8", width=12)
    for x in (127, w-127):
        g.polygon([(x, 149), (x+49, 247), (x, 346), (x-49, 247)], fill="#d7e8cb")
        g.polygon([(x, 181), (x+25, 246), (x-25, 246)], fill="#4f917e")
        g.line((x-16, 365, x+16, 365), width=6, fill="#ecedd9")
    _text(g, (768, 186), "宏 达 中 路", 209, "#f4f4dd", "mm")
    _text(g, (768, 383), "HONGDA   ZHONGLU", 84, "#e2edda", "mm", False)
    rng = np.random.default_rng(7405)

    def field(cols, rows):
        samples = rng.normal(size=(rows, cols)).astype("f")
        return np.asarray(Image.fromarray(samples).resize((w, h), Image.Resampling.BICUBIC))

    y = np.linspace(0., 1., h, dtype="f")[:, None]
    stain = (.45*np.exp(-y*22) + .95*np.exp(-(1-y)*21))
    wash = field(33, 12)
    streaks = field(390, 4)
    grit = np.clip(stain*(.54+.17*wash+.23*streaks), 0, 1)
    grain = field(w, h)
    value = 1.002+.021*wash+.015*streaks+.016*grain-.28*grit
    paint = np.array(plate)*value[:, :, None] + grit[:, :, None]*[23., 10., -7.]
    rough = 94.+12.*wash+7.*streaks+7.*grain+79.*grit
    profile = .008*grain+.038*grit+.014*wash+.024*(np.array(plate)[:, :, 0] > 180)
    for key, data, srgb in ((FILM, paint, True), (FILM+"_rough", rough, False),
                            (FILM+"_nrm", _normal(profile, .9), False)):
        path = "textures/"+key+".png"
        Image.fromarray(np.rint(data).clip(0, 255).astype("uint8")).convert("RGB").save(
            root/path, compress_level=2)
        scene["textures"].append(dict(id=key, path=path, srgb=srgb, source="generated"))
    mats[FILM] = dict(mats[STREET], texture_id=FILM, roughness_texture_id=FILM+"_rough",
                      normal_texture_id=FILM+"_nrm", emissive_strength=.022, metallic=.09, specular=.425)


def _pressing(p, side):
    """Paired rounded plates, two steel folds and separate rivets."""
    def section(y, w, h, r):
        out = []
        for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(6):
                theta = (k+j/5)*pi*.5
                x = sx*(w-r)+r*cos(theta)
                z = sz*(h-r)+r*sin(theta)
                out.append((p.p(-side*x, side*y, 2.905+z), (.5+x/(2*w), .5+z/(2*h))))
        return out

    outer = [section(*row) for row in (
        (.052, .75, .247, .049), (.056, .759, .256, .058),
        (.098, .759, .256, .058), (.104, .754, .251, .053),
        (.104, .744, .241, .043), (.101, .741, .238, .04))]
    p.mb.add_loft([[v for v, uv in row] for row in outer], RIM, cap_start=True)
    last = outer[-1]
    for (a, u), (b, v) in zip(last, last[1:]+last[:1]):
        p.mb.add_triangle(p.p(0., side*.101, 2.905), a, b, FILM,
                          uvs=((.5, .5), u, v))
    for x in (-.677, .677):
        for z in (2.727, 3.083):
            p.link(INOX, (x, side*.101, z), (x, side*.104, z), .008, .005, 8)
    for z in (2.724, 3.049):
        p.box(0., side*.046, z, .362, .021, .038, INOX)
        for x in (-.093, .093):
            p.link(INOX, (x, side*.026, z+.019), (x, side*.04, z+.019), .011, n=8)


def _blade():
    m = MeshBuilder(NAME)
    p = _Part(m, AT, 0., HD_BRG-5.)
    # The new centre tube terminates between the two skins. The metal foot
    # has a bolted collar above a square of repaired paving.
    _press(p, 0., 0., ((.158, .329, .319, .035), (.163, .326, .315, .031),
                      (.166, .317, .304, .028)), "r34_weathered")
    for bottom, a, b, height, mat in (
            (.166, .136, .136, .012, GRIT), (.178, .133, .125, .021, INOX),
            (.199, .091, .069, .023, GRIT), (.222, .069, .056, .048, POST),
            (.270, .054, .048, 1.112, POST), (1.382, .048, .046, 1.299, POST),
            (2.681, .046, .046, .395, INOX), (.251, .062, .06, .016, GRIT),
            (.897, .0527, .0527, .012, GRIT), (1.377, .05, .05, .011, INOX),
            (2.57, .048, .048, .01, POST)):
        m.add_cylinder(*AT, bottom, a, b, height, mat, segments=24)
    for i in range(4):
        a = (i+.571)*pi*.5
        pt = p.p(.106*cos(a), .106*sin(a), 0.)[:2]
        m.add_cylinder(*pt, .199, .016, .016, .003, GRIT, segments=12)
        m.add_cylinder(*pt, .202, .012, .012, .012, INOX, segments=6)
        m.add_cylinder(*pt, .214, .007, .006, .006, RIM, segments=8)
    for side in (-1, 1):
        _pressing(p, side)
    return m


def _chair():
    m = MeshBuilder(SEAT)
    p = _Part(m, xy(156.04, 26.34), 0., HD_BRG-14.)
    blue = "r28_stool"
    for a in (-1, 1):
        for b in (-1, 1):
            _press(p, a*.136, b*.136, ((.16, .051, .051, .009),
                                      (.176, .054, .054, .01)), SEAL)
            p.mb.add_loft([[p.p(a*d+x*s, b*d+y*s, z) for x, y in
                            ((1, .73), (.73, 1), (-.73, 1), (-1, .73),
                             (-1, -.73), (-.73, -1), (.73, -1), (1, -.73))]
                           for z, d, s in ((.176, .136, .027), (.19, .135, .027),
                                          (.399, .111, .025), (.478, .104, .036))],
                          blue, cap_start=True, cap_end=True)
        p.box(.109*a, 0., .385, .023, .22, .091, blue)
        p.box(0., .109*a, .385, .22, .023, .091, blue)
    _press(p, 0., 0., ((.469, .286, .286, .028), (.479, .304, .304, .037),
                      (.507, .304, .304, .037), (.519, .286, .286, .03)), blue)
    _press(p, 0., 0., ((.519, .085, .024, .011), (.52, .076, .018, .008)), SEAL)
    return m


def finish_hongdablade(scene, folder):
    """P02b fit from pole, bin, roof and two axle pairs. Reuse no panorama pixels."""
    if scene.get("r74_hongdablade"):
        return
    root = Path(folder)
    original = next(a for a in scene["props"] if a["id"] == OLD)
    removed = _unbolt(scene, root)
    _sheet(scene, root)
    additions = scene.setdefault("r74_meshes", [])
    additions.append(OLD)
    for m in (_blade(), _chair()):
        if not set(m.materials_used) <= scene["materials"].keys():
            raise ValueError(m.materials_used)
        rel = f"meshes/{m.name}.obj"
        m.export_obj(root/rel)
        scene["custom_meshes"].append(dict(id=m.name, obj_path=rel, category="prop",
            materials=m.materials_used, source="generated"))
        scene["props"].append(dict(original, id=m.name, mesh_id=m.name, source="generated",
            tags=["R74", "Hongda"], material=m.materials_used[0], material_overrides={}))
        additions.append(m.name)
        scene["nanite_meshes"].append(m.name)
    view = next(c for c in scene["cameras"] if c["id"] == "HongdaName")
    for key, t, d, z, angle, pitch, fov in (
            ("HongdaBlade", 20.452, 5.08, 2.52, 190.794, -.95, 87.767),
            ("BladeEdge", 23.68, 7.24, 2.105, 215.35, 10.1, 52.)):
        scene["cameras"].append(dict(view, id=key, position_en_m=[*_xy(t, d), 0.],
            height_above_surface_m=z, bearing_deg=angle, pitch_deg=pitch, hfov_deg=fov,
            focus_id=NAME, description="Hongda Middle Road blade and service apron"))
    scene["r74_hongdablade"] = dict(replaced=removed, seat_sr_m=[156.04, 26.34],
        film=FILM, post_xy=list(AT), estimated=True)
