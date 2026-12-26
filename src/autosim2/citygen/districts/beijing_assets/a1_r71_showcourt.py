"""North Hongda showroom edge, viewed on the way back to A1.

The white blades, open entrance and shallow fence are based on S11. Graphic
motifs and text are original scenic artwork. The gate and all parked vehicles
keep their own positions. All coordinates are R11 Hongda t/d metres.
"""
from math import cos, pi, sin
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from ...mesh_builder import MeshBuilder
from . import a1_r11_showroom as hall
from .a1_r11_shelter import _text
from .a1_r13_mall import _retain
from .a1_r15_station import _texture
from .a1_r44_docks import _signatures

_ORIGINAL = "beijing_etown_buildings"
_ID = "R71_ShowCourt"
_COAT = "r71_enamel"
_INK = "r71_blade_ink"
_BRUSH = "r37_arcade_satin"
_JOINT = "portal_metal_dark"
_BLUE = "r71_blue_ceramic"
_BASE = "r25_kerbstone"
_FRAME = "r15_frame"


def _remove(scene, root):
    """The two original feet overlap the grass kerb and the pickets."""
    ref = MeshBuilder()
    street = hall._Street(ref)
    street.sign(-81.982, -15.201, False)
    street.sign(-49.284, -15.204, True)
    drop = _signatures(ref)
    if sum(drop.values()) != 584:
        raise ValueError("Unexpected R11 sign inventory")
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _ORIGINAL)
    main = MeshBuilder(_ORIGINAL)
    _retain(main, (root/spec["obj_path"]).read_text("utf8"), drop)
    if any(drop.values()) or not main.triangle_count:
        raise ValueError("R11 pylon signature mismatch")
    path = "meshes/R71_CourtFacade.obj"
    main.export_obj(root/path)
    spec.update(obj_path=path, materials=main.materials_used)
    items = scene.setdefault("r71_meshes", [])
    if _ORIGINAL not in items:
        items.append(_ORIGINAL)


def _print(scene, root):
    """Muted enamel panels, rolled aluminium and two unbranded signs."""
    rng = np.random.default_rng(71126)
    y, x = np.mgrid[:512, :512].astype("f")
    u, v = (x+.5)/512., (y+.5)/512.

    def noise(rows, cols):
        a = rng.normal(size=(rows, cols)).astype("f")
        return np.asarray(Image.fromarray(a).resize((512, 512), Image.Resampling.BICUBIC))

    edge = np.minimum(np.minimum(u, 1.-u), np.minimum(v, 1.-v))
    dust = np.exp(-37.*edge)
    fleck = noise(512, 512)
    water = np.maximum(0., noise(4, 108)-1.1) * np.exp(-v*2.5)
    levels = (2.3*noise(7, 25) + 1.94*fleck - 7.9*dust - 11.*water)
    rgb = np.array([210., 212., 208.]) + levels[..., None]
    rough = np.clip(114.+38.*water+16.*dust+11.2*noise(4, 98)+7.1*fleck, 75., 192.)
    dx = .007*np.sin(2*pi*u)*np.sin(pi*v)**2 + fleck*.002
    dy = .005*np.sin(2*pi*v)*np.sin(pi*u)**2 + noise(512, 512)*.003
    normal = np.stack((127.5+127.5*dx, 127.5+127.5*dy, 255.-71.*(dx**2+dy**2)), axis=2)
    mats = scene["materials"]
    mats[_COAT] = dict(mats[_BRUSH], base_color=[1., 1., 1.], metallic=.157,
        specular=.411, roughness=.442,
        texture_id=_texture(scene, root, _COAT+"_rgb", rgb, True),
        normal_texture_id=_texture(scene, root, _COAT+"_nrm", normal),
        roughness_texture_id=_texture(scene, root, _COAT+"_rough",
                                      np.repeat(rough[..., None], 3, axis=2)))
    mats[_INK] = dict(mats[_BRUSH], base_color=[.102, .156, .187], metallic=.47, roughness=.364)
    mats[_BLUE] = dict(mats[_BRUSH], base_color=[.081, .281, .401], metallic=.187, roughness=.236)
    for high in (0, 1):
        name = "r71_court_text_"+str(high)
        label, en = ("汽车展厅", "SHOWROOM") if high else ("服务接待", "SERVICE")
        graphic = Image.new("RGB", (768, 320), "#213644")
        g = ImageDraw.Draw(graphic)
        g.line((28, 26, 740, 26), "#87b2b8", 5)
        _text(g, (384, 126), label, 144, "#f6f6ed", "mm")
        _text(g, (384, 250), en, 58, "#bfdae0", "mm", bold=False)
        _texture(scene, root, name, np.asarray(graphic), True)
        mats[name] = dict(mats["r11_stop_guide"], texture_id=name,
                          roughness=.434, emissive_strength=.092)


def _pylon(mb, t, d, high):
    width, height = (1.691, 6.65) if high else (1.336, 5.04)
    half = width*.5
    box = hall._Street(mb).box
    # Soil level .208. The narrower foot stays clear of both kerbs.
    box(t, d, .157, .659, width+.052, .219, _BASE)
    box(t, d, .376, .474, width+.021, .067, _BRUSH)
    box(t, d, .443, .331, width-.042, height-.475, _INK)
    rows = (.469, 1.167, 2.31, 3.654, 5.233, height-.046) if high else (
        .469, 1.018, 1.795, 2.898, 3.777, height-.046)
    # Cover plates stop at the darker inset core. Each plate has its
    # own weathering chart and the horizontal breaks remain open.
    for side in (-1, 1):
        for a, b in zip(rows, rows[1:]):
            box(t+side*.18, d, a+.006, .038, width-.041, b-a-.012,
                _COAT, bottom=True, uv=width)
            box(t, d+side*(half-.009), a+.006, .398, .018, b-a-.012,
                _BRUSH, bottom=True, uv=1.064)
        box(t, d+side*(half-.032), .455, .026, .022, height-.501, _JOINT)
        for dd in (-.44, .44):
            mb.add_cylinder(*hall._xy(t+side*.263, d+dd*width), .376,
                            .019, .019, .029, _FRAME, segments=6)
    box(t, d, height-.046, .422, width+.019, .046, _BRUSH, True)
    box(t, d, height-.018, .389, width-.042, .024, _COAT)
    # Narrow double-sided caption with a discreet reveal. The upper emblem
    # uses two folded fins and a milled roundel, without a brand wordmark.
    y = 1.738 if high else 1.411
    panel = "r71_court_text_"+str(int(high))
    for sign in (-1, 1):
        bearing = (hall.HD_BRG+(180 if sign < 0 else 0)) % 360.
        mb.add_textured_panel(*hall._xy(t+sign*.212, d), y, width*.789, width*.329,
                              bearing, panel, _BRUSH, .032)
        h = height - (.745 if high else .657)
        radius = .282 if high else .218
        # Build in a right-handed plane facing the chosen direction.
        def at(u, v, depth):
            return hall._p(t+sign*depth, d-sign*u, h+v)

        # A full return at both edges joins the face to the enamel case.
        for j in range(36):
            a, b = j*pi/18., (j+1)*pi/18.
            rings = ((radius*.79, .194), (radius*.801, .232),
                     (radius*.905, .268), (radius, .257), (radius, .196))
            for k, ((r0, z0), (r1, z1)) in enumerate(zip(rings, rings[1:])):
                def point(angle, r, z):
                    return at(cos(angle)*r, sin(angle)*r, z)

                mb.add_quad(point(a, r0, z0), point(a, r1, z1),
                            point(b, r1, z1), point(b, r0, z0),
                            _BRUSH if k == 1 else (_BLUE if high else _INK))

        def relief(outline, height, material):
            forms = [[at(x, y, depth) for x, y in outline] for depth in (.197, height)]
            mb.add_loft(forms, material, cap_end=True, uv_scale_m=.43)

        for direction in (-1., 1.):
            for j in range(3 if not high else 2):
                a, b = radius+.018, half - .088 - j*.064
                y0 = .082 - j*.057
                z = y0+.028
                quad = [(x*direction, yy) for x, yy in
                        ((a, y0), (b, z), (b, z+.03), (a, y0+.041))]
                relief(quad if direction > 0 else quad[::-1], .254, _INK)
        # Parallel enamel slashes inset into the brushed perimeter.
        for j in (-1, 1):
            quad = [(radius*(x-.081*j), radius*(z+.17*j))
                    for x, z in ((-.479, -.286), (.311, .088),
                                 (.479, .286), (-.311, -.088))]
            relief(quad, .224, _BLUE if high else _INK)


def _skirts(mb):
    """Separate low ceramic skirting, stainless brackets and lifting eyes.

    The existing 2.64 m fence leaves a narrow space between its pickets
    and the hard edge of the grass. Hang short kick plates between posts.
    """
    box = hall._Street(mb).box
    rng = Random(7144)
    for start, end in ((-114.57, -97.3), (-87.87, -24.35)):
        panels = round((end-start)/2.64)
        length = (end-start)/panels
        for j in range(panels):
            center = start+(j+.5)*length
            z = .352+rng.uniform(-.006, .006)
            # Fence front is -16.086. Kerb top is .261, grass top is .208.
            box(center, -16.067, z, length-.195, .043, .316, _COAT, True, uv=length)
            box(center, -16.056, z+.311, length-.192, .047, .022, _BRUSH, True)
            box(center, -16.07, z-.019, length-.21, .041, .019, _INK, True)
            for side in (-1., 1.):
                t = center+side*(length*.5-.148)
                box(t, -16.09, z+.159, .043, .094, .034, _BRUSH, True)
                box(t, -16.041, z+.16, .024, .01, .022, _FRAME, True)
        # Sleeves and caps on the existing front rail. No projecting spikes.
        for j in range(panels+1):
            t = start+j*length
            box(t, -16.112, .321, .132, .157, .057, _FRAME, True)
            box(t, -16.112, 1.37, .128, .145, .022, _BRUSH, True)
            if j in (0, panels):
                box(t, -16.028, 1.03, .088, .033, .196, _INK, True)
                box(t, -16.009, 1.044, .066, .009, .163, "road_marking_yellow", True)


def finish_showcourt(scene, folder):
    if scene.get("r71_showcourt") or not scene.get("r70_westmast"):
        return
    root = Path(folder)
    _remove(scene, root)
    _print(scene, root)
    mb = MeshBuilder(_ID)
    _pylon(mb, -81.982, -15.19, False)
    _pylon(mb, -49.284, -14.983, True)
    _skirts(mb)
    if not set(mb.materials_used) <= scene["materials"].keys():
        raise ValueError("Missing forecourt finish")
    path = "meshes/"+_ID+".obj"
    mb.export_obj(root/path)
    scene["custom_meshes"].append(dict(id=_ID, category="prop", materials=mb.materials_used,
                                       obj_path=path, source="generated"))
    model = next(a for a in scene["props"] if a["id"] == "R43_Pickup")
    scene["props"].append(dict(model, id=_ID, mesh_id=_ID,
                               tags=["Hongda", "showroom_edge"], material=mb.materials_used[0]))
    for key in ("r71_meshes", "r09_import_normals", "nanite_meshes"):
        scene.setdefault(key, []).append(_ID)
    ref = next(c for c in scene["cameras"] if c["id"] == "Flyover")
    scene["cameras"].append(dict(
        ref, id="ShowCourt", position_en_m=[*hall._xy(-89.45, -10.95), 0.],
        focus_id=_ID, height_above_surface_m=1.742, bearing_deg=128.9,
        pitch_deg=3.157, hfov_deg=74.35, description="Showroom entrance and enamel sign"))
    scene["r71_showcourt"] = dict(estimated=True, removed=584, blades=2, panels=31,
                                  triangles=mb.triangle_count)
