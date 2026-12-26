"""R69 Han's Plaza entrance graphics, winter thresholds and door hardware.

S06 and S07 establish the two entrances and the red surround. Graphics,
door markings and finishes below canopy level are original scenic details.
All marks use the existing s axis and the exterior face of the R09 glazing.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r09_storefront import FRONT, _Face
from .a1_r11_shelter import _text
from .a1_r13_mall import _panel, _xy
from .a1_r15_station import _texture
from .a1_r37_arcade import ALLOY, CHAMPAGNE, SEAM
from .roads_streetscape import RJ_BRG

_ID = "R69_EntrySigns"
_IVORY = "#f6f0db"
_COPPER = "#d4b78e"
_INK = "#182830"
_RUBY = "#a21e29"
_DARK = "r69_ribbed_mat"


def _directory(red):
    """A graphic substitute for the abstract horizontal strokes on R10 piers."""
    paper = Image.new("RGB", (512, 960), _INK)
    g = ImageDraw.Draw(paper)
    color = _RUBY if red else "#346367"
    g.rectangle((0, 0, 512, 168), color)
    _text(g, (36, 61), "大族广场", 67, _IVORY)
    _text(g, (39, 129), "HAN’S PLAZA", 32, _IVORY, bold=False)
    _text(g, (36, 246), "1F", 85, _IVORY)
    _text(g, (156, 232), "首层导引", 41, _IVORY)
    _text(g, (158, 275), "DIRECTORY", 24, _COPPER, bold=False)
    # In street view, the cafe has the smallest s. The service desk
    # is straight ahead inside each entry. No invented floor schedules.
    for i, (name, en, direction) in enumerate((
        ("服务台", "Information", 0),
        ("器物美学", "Homeware", 1 if red else -1),
        ("咖啡", "Coffee", 1),
    )):
        y = 404 + 157*i
        g.line((37, y-71, 475, y-71), "#627375", 2)
        _text(g, (38, y-18), name, 43, _IVORY)
        _text(g, (41, y+33), en, 28, _COPPER, bold=False)
        arrow = [(-21, 0), (21, 0), (3, -18), (21, 0), (3, 18)]
        if not direction:
            arrow = [(y0, -x0) for x0, y0 in arrow]
        else:
            arrow = [(direction*x0, y0) for x0, y0 in arrow]
        g.line([(426+x0, y+y0) for x0, y0 in arrow], _IVORY, 6)
    g.rectangle((36, 813, 476, 815), fill=_COPPER)
    _text(g, (40, 878), "北京  ·  亦庄", 32, _IVORY)
    _text(g, (470, 878), "YIZHUANG", 23, _COPPER, "rm", bold=False)
    return paper


def _vinyl(red, tag):
    ink = _RUBY if red else "#265459"
    if tag:
        im = Image.new("RGB", (192, 256), ink)
        g = ImageDraw.Draw(im)
        g.rectangle((5, 5, 186, 250), outline=_IVORY, width=3)
        _text(g, (96, 94), "拉", 123, _IVORY, "mm")
        _text(g, (96, 201), "PULL", 44, _IVORY, "mm")
    else:
        im = Image.new("RGB", (1024, 96), "#e0dcd0")
        g = ImageDraw.Draw(im)
        g.rectangle((0, 81, 1024, 93), fill=ink)
        for x in (49, 577):
            _text(g, (x, 41), "大族广场", 48, ink)
            _text(g, (x+208, 44), "HAN’S PLAZA", 26, _INK, bold=False)
        for x in (483, 511, 539):
            g.polygon([(x-8, 41), (x, 31), (x+8, 41), (x, 51)], ink)
    return im


def _graphics(scene, root):
    for red in (True, False):
        for key, art, glow in (
            ("directory", _directory(red), .247),
            ("vinyl", _vinyl(red, False), .049),
            ("pull", _vinyl(red, True), .023),
        ):
            mat = f"r69_{key}_{int(red)}"
            _texture(scene, root, mat, np.asarray(art), True)
            scene["materials"][mat] = dict(
                scene["materials"]["r11_stop_guide"], texture_id=mat,
                emissive_strength=glow, roughness=.364 if key == "directory" else .474)


def _letters(f, s, half, red):
    for side in (-1, 1):
        t = s + side*(half+.65)
        # The old brass tabs end at d=.3585. The bevel overlaps the case,
        # with its face proud of the old tabs, inside the vestibule.
        f.box(t, .354, .969, .668, .050, 1.254, ALLOY, True)
        f.box(t, .325, .986, .646, .012, 1.221, SEAM, True)
        _panel(f, t, .315, 1., .622, 1.191, f"r69_directory_{int(red)}")
        f.box(t, .313, 2.202, .636, .03, .014, CHAMPAGNE, True)

    step = half/4.
    for k in range(8):
        center = s - half + step*(k+.5)
        sign = 1 if k % 2 == 0 else -1
        pull = center + sign*(step*.5-.138)
        # Safety print on the old frosted band, behind the existing pull.
        _panel(f, center, -.034, 1.284, step-.094, .086, f"r69_vinyl_{int(red)}")
        _panel(f, pull-sign*.126, -.012, 1.485, .101, .134, f"r69_pull_{int(red)}")
        # Spring closer, its folded shoe, and a row of small fasteners.
        f.box(center, -.093, 2.503, .25, .025, .055, ALLOY, True)
        for side in (-1, 1):
            f.box(center + side*.102, -.108, 2.519, .01, .006, .01, SEAM)
            x = center + side*(step*.5-.117)
            f.box(x, -.064, .266, .087, .014, .058, CHAMPAGNE, True)
        f.box(center, -.049, .364, step-.115, .022, .008, ALLOY, True)


def _ribbed_mat(scene, root):
    # A 6.5 m brush insert. Fibres flatten on curved tracks leading to the
    # two middle pairs of door leaves. Tiny grains catch the winter light.
    rng = np.random.default_rng(693710)
    h, w = 512, 2048
    z, t = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (t+.5)/w - .5
    z = (z+.5)/h

    def noise(rows, cols):
        a = rng.normal(size=(rows, cols)).astype("f")
        return np.asarray(Image.fromarray(a).resize((w, h), Image.Resampling.BICUBIC))

    grit = noise(h, w)
    track = np.zeros_like(z)
    for a, b, c in ((-.2, .12, .03), (.185, .086, -.025), (.03, .072, -.021)):
        track += np.exp(-np.square((t - a - c*z) / b))
    track = np.clip(track * (.58 + .18*noise(6, 29)), 0, 1)
    ribs = np.maximum(0, np.cos(z*54.*np.pi))**4
    grit_mask = np.clip(grit-1.97, 0., 1.)
    edge = np.exp(-40.*np.minimum(z, 1.-z))
    level = (6.1*noise(14, 48)+9.5*grit+5.*noise(208, 130)-16*ribs+6*edge
             + track*(12+4.*noise(17, 67))+grit_mask*(.72+edge)*41.)
    tone = np.array([50., 53., 54.], dtype="f")+level[..., None]*[1., .92, .83]
    height = grit * (1.4 - .53*track) - 8.*ribs
    dy, dx = np.gradient(height)
    normal = np.stack((-dx*.103, dy*.126, np.ones_like(z)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    gloss = np.clip(.86+.081*grit-.181*track+.08*ribs, .49, .976)
    mats = scene["materials"]
    mats[_DARK] = dict(
        mats[ALLOY], base_color=[1., 1., 1.], metallic=0., specular=.26, roughness=.76,
        texture_id=_texture(scene, root, _DARK+"_rgb", tone, True),
        normal_texture_id=_texture(scene, root, _DARK+"_nrm", (1.+normal)*127.5),
        roughness_texture_id=_texture(scene, root, _DARK+"_rough",
                                      np.repeat((255*gloss)[..., None], 3, axis=2)),
    )


def _threshold(f, c, half):
    # The central leaves have a recessed brush mat between aluminium
    # strips. Leave side leaves, outer fixed lights and visitors clear.
    span = 1.25*half
    front, rear = -1.644, -.103
    f.box(c, (front+rear)/2., .160, span+.076, rear-front+.057, .009, SEAM)
    for sign in (-1, 1):
        f.box(c+sign*(span/2.+.016), (front+rear)/2., .169,
              .036, rear-front, .009, ALLOY)
    for depth in (front-.013, rear+.013):
        f.box(c, depth, .169, span+.068, .028, .009, ALLOY)
        f.box(c, depth, .178, span+.038, .006, .0015, SEAM)
    # Four physical sections share a continuous grain rather than tiling.
    for i in range(4):
        x = c+span*(.5-i*.25)
        x0, x1 = x-.004, x-span*.25+.004
        uv = ((i*.25, 0.), ((i+1)*.25, 0.), ((i+1)*.25, 1.), (i*.25, 1.))
        pts = [(*f.at(t, d), .177) for t, d in (
            (x0, front), (x1, front), (x1, rear), (x0, rear))]
        f.mb.add_quad(*pts, _DARK, uvs=uv)
        if i:
            f.box(x, (front+rear)/2., .169, .008, rear-front, .009, ALLOY)


def finish_entrysigns(scene, folder):
    if scene.get("r69_entrysigns") or not scene.get("r68_singlehead"):
        return
    root = Path(folder)
    _graphics(scene, root)
    _ribbed_mat(scene, root)
    mb = MeshBuilder(_ID)
    face = _Face(mb, _xy, RJ_BRG, FRONT)
    for center, half, red in ((71., 5.21, True), (46., 4.52, False)):
        _letters(face, center, half, red)
        _threshold(face, center, half)
    if not set(mb.materials_used) <= scene["materials"].keys():
        raise ValueError("Unregistered entry finish")
    path = "meshes/"+_ID+".obj"
    mb.export_obj(root/path)
    scene["custom_meshes"].append(dict(
        id=_ID, obj_path=path, materials=mb.materials_used,
        category="prop", source="generated"))
    actor = next(a for a in scene["props"] if a["id"] == "R43_Pickup")
    scene["props"].append(dict(actor, id=_ID, mesh_id=_ID, tags=[_ID],
                               material=mb.materials_used[0]))
    for reg in ("r69_meshes", "r09_import_normals", "nanite_meshes"):
        scene.setdefault(reg, []).append(_ID)
    camera = next(c for c in scene["cameras"] if c["id"] == "ShopEntry")
    scene["cameras"].append(dict(
        camera, id="EntryDetail", focus_id=_ID,
        position_en_m=[*_xy(74.95, 36.08), 0.], height_above_surface_m=1.681,
        bearing_deg=155.5, pitch_deg=-5.3, hfov_deg=70.4,
        description="Door markings, brush threshold and service desk in the red entrance"))
    scene["r69_entrysigns"] = dict(
        estimated=True, graphics="scenic", door_leaves=16, directories=4,
        thresholds=2, triangles=mb.triangle_count)
