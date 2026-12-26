"""Rongjing westbound approach below the viaduct.

The estimated S09 viewpoint aligns the centre rail, the station-side
signal and the overpass. The opposite arm in that panorama has two heads,
a countdown and a blue street blade. Its exact footprint is not surveyed.
Retain the eastern gantry, all pedestrian signals and the R65 side light.
"""
from math import cos, sin, tau
from pathlib import Path

from PIL import Image, ImageDraw

from ...mesh_builder import MeshBuilder
from . import a1_r18_signals as lamps
from . import roads_streetscape as road
from .a1_r11_shelter import _text
from .a1_r13_mall import _retain, _xy
from .a1_r27_coach import _append
from .a1_r44_docks import _signatures


_FRAME = "beijing_street_furniture"
_LENSES = "R18_Signal_Lenses"
_BOARD = "r70_west_blade"
_SATIN = "r15_satin"
_TRIM = "portal_metal_dark"
_BACK = "r15_frame"
_FOOT = (136.5, -14.95)
_HEADS = (-8.38, -11.16)
_CLOCK = -9.64
_EYE = (190.1219, 3.386, 2.3182, 245.3479, -2.0448, 65.7046)


def _original(scene):
    channels = ["RJ_"+c for c in lamps.COLOURS]
    channels.extend(col+"_"+segment for col in "TU" for segment in lamps.SEGMENTS)
    parts = {k: MeshBuilder(scene["r18_signals"][k]) for k in channels}
    mast = MeshBuilder(_FRAME)
    lens = MeshBuilder(_LENSES)
    road._add_traffic_signal_pole(
        mast, *_xy(road.INT_HONGDA_S-16.2, -14.95),
        road.RJ_BRG+90., road.RJ_BRG, dynamic=True)
    for arm in (3.2, 5.8, 8.3):
        for i, colour in enumerate(lamps.COLOURS):
            p = lamps._frame(-16.2, arm-14.95, 6.675-.35*i, 1., 0.)
            lamps._optic(lens, parts, p, .19, .097, "RJ_"+colour)
    lamps._digits(parts, lamps._frame(-16.2, -10.45, 6.33, 1., 0.))
    drop = {m.name: _signatures(m) for m in (mast, lens, *parts.values())}
    if sum(sum(v.values()) for v in drop.values()) != 4572:
        raise ValueError("Unexpected old signal inventory")
    return drop, {k: MeshBuilder(m.name) for k, m in parts.items()}


def _art(scene, root):
    name = "textures/"+_BOARD+".png"
    im = Image.new("RGB", (1024, 384), "#18447c")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, 1011, 371), radius=24, outline="#eef1eb", width=9)
    _text(d, (512, 140), "荣 京 东 街", 184, "#f7f4e9", "mm")
    _text(d, (512, 294), "RONGJING DONGJIE", 72, "#f5f4f0", "mm", bold=False)
    im.save(root/name)
    scene["textures"].append(dict(id=_BOARD, path=name, srgb=True, source="generated"))
    mats = scene["materials"]
    mats[_BOARD] = dict(mats["r11_stop_guide"], texture_id=_BOARD,
                        roughness=.416, emissive_strength=.065)


def _arm(mast):
    s, r = _FOOT

    def pipe(dx, dy, z, a, b, h, mat=_SATIN, n=16):
        mast.add_cylinder(*_xy(s+dx, r+dy), z, a, b, h, mat, segments=n)

    def box(x, y, z, w, length, h, mat):
        mast.add_box(*_xy(s+x, y), z, w, length, h, mat, bearing_deg=road.RJ_BRG, bottom=True)

    # Foot on the kerbside paving, service cover, cable path and split bands.
    box(0., r, .159, .434, .434, .146, "concrete_dark")
    pipe(0., 0., .305, .209, .204, .043, _TRIM, 24)
    pipe(0., 0., .348, .144, .097, 5.973, _BACK, 12)
    pipe(0., 0., 6.321, .106, .072, .043)
    for i in range(8):
        dx, dy = .175*cos(tau*i/8.), .175*sin(tau*i/8.)
        pipe(dx, dy, .348, .019, .019, .035, _SATIN, 6)
        pipe(dx, dy, .383, .011, .011, .014, _BACK, 8)
    box(.142, r, .67, .027, .112, .386, _SATIN)
    box(.157, r, .698, .009, .096, .334, _BACK)
    pipe(-.151, 0., .369, .014, .014, 5.764, _TRIM, 8)
    for z in (.518, 1.2, 2.32, 3.9, 5.38, 5.914, 6.184):
        radius = .154 - .0078*(z-.348)
        pipe(0., 0., z, radius, radius, .039)
        box(-.114, r, z+.004, .109, .052, .03, _SATIN)

    end = _HEADS[0]+.27
    box(0., (r+end)/2., 6.038, .148, end-r, .151, _BACK)
    box(-.04, (r+end)/2., 6.19, .05, end-r-.05, .029, _SATIN)
    for y in (-14.75, -12.41, -10.3, -8.68):
        box(0., y, 6.021, .174, .08, .21, _SATIN)
    # A double rail carries the blade, with the bracket behind the front print.
    mid = -13.02
    for y in (mid-.692, mid+.692):
        box(-.019, y, 5.247, .06, .046, .808, _BACK)
    for z in (5.34, 5.825):
        box(.028, mid, z, .041, 1.93, .051, _SATIN)
    mast.add_textured_panel(*_xy(s+.069, mid), 5.601, 1.978, .742,
                            road.RJ_BRG, _BOARD, _SATIN, .047)

    # Original countdown channel planes lie 146 mm forward of the datum.
    box(-.014, _CLOCK, 5.484, .274, .692, .577, _TRIM)
    box(.13, _CLOCK, 5.521, .018, .623, .507, "r18_signal_dark")
    box(.082, _CLOCK, 6.055, .472, .708, .037, _TRIM)
    for y in _HEADS:
        for z in (5.291, 5.953):
            box(-.105, y, z, .166, .184, .119, _SATIN)
        box(-.033, y, 5.036, .38, .426, 1.193, _TRIM)
        box(.16, y, 5.054, .038, .381, 1.158, "r18_signal_dark")
        for direction in (-1, 1):
            box(.152, y+.2*direction, 5.063, .039, .015, 1.137, _SATIN)
        box(0., y, 6.228, .416, .443, .026, _BACK)


def _hood(mb, center):
    # Formed visors have a thick curved lip, a short skirt and open lower half.
    def point(t, forward, radius):
        return center(radius*cos(t), radius*sin(t), forward)

    def end(t):
        return .306 + .126*max(0., sin(t))

    for i in range(20):
        a, b = (i-2)*tau/32., (i-1)*tau/32.
        aa, ab = point(a, .175, .159), point(b, .175, .159)
        ac, ad = point(b, end(b), .159), point(a, end(a), .159)
        ba, bb = point(a, .175, .151), point(b, .175, .151)
        bc, bd = point(b, end(b), .151), point(a, end(a), .151)
        for quad in ((aa, ab, ac, ad), (ba, bd, bc, bb), (ad, ac, bc, bd)):
            mb.add_quad(*quad, _TRIM)
        if not i:
            mb.add_quad(aa, ad, bd, ba, _TRIM)
        if i == 19:
            mb.add_quad(ab, bb, bc, ac, _TRIM)


def axis_rows():
    """The 27–36 s slice keeps the original R21 pedestrian clock."""
    s, r, height, angle, pitch, _ = _EYE
    e, n = _xy(s, r)
    return [[i, round(e, 6), round(n, 6), height, angle, pitch] for i in range(864)]


def finish_westmast(scene, folder):
    if scene.get("r70_westmast") or not scene.get("r69_entrysigns"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    drop, parts = _original(scene)
    mast, lens = MeshBuilder(_FRAME), MeshBuilder(_LENSES)
    _art(scene, root)
    _arm(mast)
    offset = _FOOT[0] - road.INT_HONGDA_S
    for y in _HEADS:
        for i, colour in enumerate(lamps.COLOURS):
            p = lamps._frame(offset, y, 6.03-.369*i, 1., 0.)
            lamps._optic(lens, parts, p, .199, .137, "RJ_"+colour)
            _hood(mast, p)
    lamps._digits(parts, lamps._frame(offset, _CLOCK, 5.775, 1., 0.))
    counts = {}
    for add in (mast, lens, *parts.values()):
        mid = add.name
        spec = specs[mid]
        mesh = MeshBuilder(mid)
        _retain(mesh, (root/spec["obj_path"]).read_text("utf8"), drop[mid])
        if any(drop[mid].values()) or not mesh.triangle_count:
            raise ValueError("Incomplete mast replacement "+mid)
        _append(mesh, add)
        if not set(mesh.materials_used) <= scene["materials"].keys():
            raise ValueError("Unknown signal material "+mid)
        path = "meshes/R70_"+mid+".obj"
        mesh.export_obj(root/path)
        spec.update(obj_path=path, materials=mesh.materials_used)
        scene.setdefault("r70_meshes", []).append(mid)
        counts[mid] = add.triangle_count
    camera = next(c for c in scene["cameras"] if c["id"] == "RongjingAxis")
    scene["cameras"].append(dict(
        camera, id="AxisCheck", focus_id=_FRAME, position_en_m=[*_xy(*_EYE[:2]), 0.],
        height_above_surface_m=_EYE[2], bearing_deg=_EYE[3], pitch_deg=_EYE[4],
        hfov_deg=_EYE[5], description="S09 centre rail, refuge lamp and distant stairs"))
    scene["cameras"].append(dict(
        camera, id="WestMast", focus_id=_FRAME, position_en_m=[*_xy(147.73, -8.93), 0.],
        height_above_surface_m=2.37, bearing_deg=251.67, pitch_deg=16.27,
        hfov_deg=49.24, description="Estimated two-head arm and street blade"))
    scene["r70_westmast"] = dict(
        estimated=True, eye=list(_EYE), foot_sr_m=list(_FOOT),
        head_r_m=list(_HEADS), countdown_r_m=_CLOCK, added=counts, removed=4572)
