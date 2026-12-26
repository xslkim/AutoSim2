"""Bicycle return and a resting place on the passage along the station flank.

The original ten wheel positions and stops are fixed. Only the arrangement
of colours, steering angles and the furniture in the pocket are scenic.
Dimensions use the existing Rongjing coordinate frame.
"""
from math import tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

from ...mesh_builder import MeshBuilder
from .a1_r06_life import _Part
from .a1_r13_mall import _xy
from .a1_r26_streetkit import _bin, _press
from .a1_r32_roots import _leaf
from .roads_streetscape import RJ_BRG

_ROW = ((2, "azure"), (5, "taxi"), (4, "sea"), (1, "sea"), (0, "ink"),
        (7, "silver"), (6, "ink"), (5, "taxi"), (1, "sea"), (4, "azure"))
_SLAT = "r56_ash"
_BOLTS = "r15_satin"
_ID = "R56_SideBay"


def _ash(scene, root):
    """Long grain and worn patches. Three boards sampled from a common strip."""
    rng = np.random.default_rng(5698)
    w, h = 1024, 256
    def field(x, y):
        m = rng.normal(size=(y, x)).astype("f")
        return np.asarray(Image.fromarray(m).resize((w, h), Image.Resampling.BICUBIC))

    x = np.arange(w, dtype="f")[None, :]/w
    y = np.arange(h, dtype="f")[:, None]/h
    warp = .011*field(3, 5)+.0024*field(13, 11)
    knots = np.zeros((h, w), dtype="f")
    for u, v in ((.318, .257), (.875, .852), (.612, .563), (.091, .731)):
        t = ((x-u)*34)**2+((y-v)*15)**2
        warp += .012*np.exp(-t*.28)
        knots += np.exp(-t*1.82)
    lines = np.sin(tau*(y+warp)*26.)+.52*np.sin(tau*(y+warp)*65.)
    fine = field(26, 166)
    n = field(w, h)
    wear = field(7, 21)
    delta = 5*lines+6*fine+3*n+6.3*wear-43*knots
    wood = np.array([133., 85., 53.], dtype="f")+delta[..., None]
    rough = 151.-3.1*fine+2*n+13*wear
    dy, dx = np.gradient(delta*.003)
    normal = np.stack((-dx, dy, np.ones_like(dx)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    mat = dict(scene["materials"]["warm_wood"], texture_tint_linear=[1., 1., 1.])
    for attr, suffix, img in (("texture_id", "_c", wood), ("normal_texture_id", "_n", 127.5*(normal+1)),
                              ("roughness_texture_id", "_r", rough)):
        key = _SLAT+suffix
        path = f"textures/{key}.png"
        Image.fromarray(np.clip(img, 0, 255).astype("uint8")).save(root/path)
        scene["textures"].append(dict(id=key, path=path, srgb=suffix=="_c", source="generated"))
        mat[attr] = key
    scene["materials"][_SLAT] = mat


def _board(p, y, z, ordinal, back):
    # Plane the corners and inset the bolt heads. Give a slight recline to the back.
    ring = [(-.038, -.016), (-.034, -.020), (.034, -.020), (.038, -.016),
            (.038, .016), (.034, .020), (-.034, .020), (-.038, .016)]
    def point(x, w, t):
        if back:
            return p.p(x, y-t+.14*w, z+w+.14*t)
        return p.p(x, y+w, z+t)
    for i, (a, b) in enumerate(ring):
        c, d = ring[(i+1) % len(ring)]
        v = .033 + .247*(ordinal % 4)
        wrap = (0., .0057, .0737, .0794, .1114, .1171, .1851, .1908, .2228)
        t, u = wrap[i], wrap[i+1]
        left = .011+ordinal*.008
        p.mb.add_quad(point(-.942, a, b), point(-.942, c, d), point(.942, c, d), point(.942, a, b),
                      _SLAT, uvs=((left,v+t), (left,v+u), (left+.89,v+u), (left+.89,v+t)))
        for side in (-1, 1):
            end = side*.942
            p.mb.add_triangle(point(end, 0., 0.), point(end, a, b), point(end, c, d),
                              "warm_wood", flip=side < 0)
    for x in (-.693, .693):
        a = (x, y-.019, z) if back else (x, y, z+.019)
        b = (x, y-.022, z) if back else (x, y, z+.022)
        p.link(_BOLTS, a, b, .006, n=8)


def _seat(mb):
    p = _Part(mb, _xy(124.94, 76.49), .16, RJ_BRG+90.)
    dark = "r13_graphite"
    for sign in (-1, 1):
        x = sign*.693
        _press(p, x, .021, ((-.004, .205, .553, .034), (.034, .199, .547, .034),
                             (.368, .147, .486, .021), (.389, .124, .461, .018)), "r25_kerbstone")
        p.box(x, .016, .388, .109, .524, .033, dark)
        p.link(dark, (x, .217, .379), (x, .292, .91), .028, n=8)
        p.link(dark, (x, -.173, .409), (x, -.16, .654), .018, n=8)
        p.link(dark, (x, -.17, .653), (x, .237, .653), .024, n=8)
        p.link(dark, (x, .215, .653), (x, .218, .414), .018, n=8)
    p.box(0., 0., .345, 1.62, .071, .067, dark)
    for i in range(6):
        _board(p, -.213+i*.086, .44, i, False)
    for i in range(4):
        _board(p, .214+i*.012, .608+i*.086, 6+i, True)


def finish_lanekit(scene, folder):
    if scene.get("r56_lanekit") or not scene.get("r55_backlane"):
        return
    root = Path(folder)
    actors = {a["id"]: a for a in scene["props"]}
    meshes = {a["id"]: a for a in scene["custom_meshes"]}
    for i, (variant, paint) in enumerate(_ROW):
        actor = actors[f"A1_cycle_{i:02d}"]
        target = f"R30_HongdaBike_{variant}"
        overrides = dict(actor["material_overrides"], cycle_frame="r30_"+paint)
        if set(overrides)-set(meshes[target]["materials"]):
            raise ValueError("Changed bicycle slot")
        actor.update(mesh_id=target, material_overrides=overrides)
    _ash(scene, root)
    mb = MeshBuilder(_ID)
    _seat(mb)
    _bin(mb, _xy(124.94, 78.22), RJ_BRG-90.)
    rng = Random(56220)
    # Wind collects small groups behind the legs and under the low stop.
    for x, y, count in ((125.16, 75.88, 17), (124.79, 78.39, 8), (124.09, 79.77, 16),
                        (124.22, 83.01, 10), (125.69, 86.24, 11)):
        for _ in range(count):
            u, v = x+rng.gauss(0., .109), y+rng.gauss(0., .255)
            _leaf(mb, rng, (*_xy(u, v), .1619), rng.uniform(0., tau), rng.uniform(.041, .118))
    unknown = set(mb.materials_used)-scene["materials"].keys()
    if unknown:
        raise ValueError(f"Missing street furniture materials {unknown}")
    rel = f"meshes/{_ID}.obj"
    mb.export_obj(root/rel)
    scene["custom_meshes"].append(dict(id=_ID, obj_path=rel, materials=mb.materials_used,
                                        category="prop", source="generated"))
    scene["props"].append(dict(actors["R30_BikeApron"], id=_ID, mesh_id=_ID, tags=[_ID],
                               material=_SLAT, material_overrides={}))
    for key in ("r56_meshes", "r09_import_normals", "nanite_meshes"):
        scene.setdefault(key, []).append(_ID)
    source = next(c for c in scene["cameras"] if c["id"] == "BackLane")
    for name, x, y, h, angle, pitch, fov, desc in (
        ("CycleReturn", 121.12, 75.12, 1.55, 99.13, -9.8, 79.2, "Station side rest and cycle bay"),
        ("PlazaSightline", 119.218, -6.727, 2.197, 169.678, -2.079, 82.473,
         "S01 street estimate using camera boom, centre rail, lift and footbridge pier"),
    ):
        scene["cameras"].append(dict(source, id=name, position_en_m=[*_xy(x,y),0.],
                                     height_above_surface_m=h, bearing_deg=angle, pitch_deg=pitch,
                                     hfov_deg=fov, description=desc))
    scene["r56_lanekit"] = dict(bicycles=len(_ROW), variants=len(set(k for k, _ in _ROW)),
                                triangles=mb.triangle_count, measured=False)
