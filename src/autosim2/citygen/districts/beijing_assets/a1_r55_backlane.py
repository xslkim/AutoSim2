"""Sparse winter trees on the back half of the station promenade.

P03b shows the gap between the station and the office towers. Planting and
heights here are estimates. The through path, cycle bays, three lamps and
station tactile route retain their existing alignments. All positions are in
the Rongjing frame, in metres.
"""

from math import cos, sin, pi, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r41_needles as pine
from .a1_r06_greenery import _point
from .a1_r09_environment import share_smooth_vertices
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal, _tree_pit
from .a1_r29_portrait import _compact
from .a1_r54_clump import _FAN
from .roads_streetscape import RJ_BRG

_ID = "R55_BackLane"
# Station side of the s=116.6..123.3 route. The existing R17 cycle bay
# runs from r=98.12 to r=105.83, the continuous tactile route starts at s=132.58.
# Each broadleaf record gives s, r, leader height, lateral reach and habit.
_BARE = (
    (129.46, 95.31, 9.65, 2.73, "open"),
    (126.69, 115.94, 10.72, 1.94, "upright"),
    (129.03, 125.57, 8.88, 2.76, "open"),
    (128.22, 158.14, 9.87, 2.16, "upright"),
    (133.56, 185.73, 10.72, 2.86, "open"),
)
_CEDARS = ((128.14, 109.21, 5.33, 1.47), (128.36, 141.72, 5.34, 1.46))


def _pit(mb, s, r):
    xy = _point(s, r)
    # Top of soil .167 on the .160 paving and occasional .1616 granite band.
    _tree_pit(mb, *xy, 0.16, RJ_BRG)
    return (*xy, 0.143)


def _spray(mb, rng, point, a, span, rise, thick):
    """Alternating dormant tips with several upright terminal spurs."""
    u = rng.uniform
    b = _shift(point, a + u(-0.28, 0.31), span * 0.41, rise * 0.54)
    c = _shift(point, a, span, rise)
    _wood(mb, [point, b, c], [thick, thick * 0.69, thick * 0.43], 3, rng.random())
    for j, p in enumerate((point, b, b, c, c)):
        turn = a + (-1) ** j * u(0.28, 1.42)
        length = u(0.184, 0.525)
        elevation = u(0.245, 1.411)
        tip = _shift(p, turn, cos(elevation) * length, sin(elevation) * length)
        _terminal(mb, p, tip, min(0.011, thick * (0.59 - 0.075 * j)))
        if j == 2 or j == 3:
            fork = tuple(x * 0.43 + y * 0.57 for x, y in zip(p, tip))
            _terminal(mb, fork, _shift(fork, turn + 0.99, 0.143, 0.196), 0.0047)


def _limb(mb, rng, start, az, spread, rise, width, upright):
    u = rng.uniform
    bend = u(-0.46, 0.34)
    axis = [start]
    for t in (0.16, 0.35, 0.54, 0.69, 0.84, 1.0):
        yaw = az + bend * (1.0 - t) + u(-0.083, 0.091)
        span = spread * t ** (0.79 if upright else 0.67)
        lift = rise * t - spread * 0.109 * sin(t * pi)
        axis.append(_shift(start, yaw, span, lift))
    _wood(mb, axis, [width * f for f in (1.14, 0.96, 0.87, 0.77, 0.62, 0.44, 0.218)], 6, rng.random())
    for j, src in enumerate(axis[1:]):
        direction = az + (-1) ** j * u(0.48, 1.32)
        reach = u(0.25, 0.65) if upright else u(0.264, 0.771)
        gain = u(0.76, 1.391) if upright else u(0.34, 1.06)
        elbow = _shift(src, direction + 0.22, reach * 0.56, gain * 0.367)
        end = _shift(src, direction, reach, gain)
        root = min(width * (0.49 - 0.04 * j), 0.046)
        _wood(mb, [src, elbow, end], [root, root * 0.74, root * 0.446], 4, rng.random())
        for side, p in enumerate((elbow, end, end)):
            yaw = direction + (-1) ** side * u(0.43, 1.27)
            span = u(0.14, 0.34) if upright else u(0.22, 0.49)
            rise = u(0.22, 0.61)
            _spray(mb, rng, p, yaw, span, rise, min(root * 0.5, 0.021))


def _bare(mb, rng, s, r, height, reach, habit):
    root = _pit(mb, s, r)
    u = rng.uniform
    upright = habit == "upright"
    size = u(0.145, 0.187)
    angle = u(0.0, tau)
    lean = u(0.135, 0.329)
    first = u(2.58, 3.11)
    # A rough foot under a short, weathered whitewash band. One continuous
    # surface, split at the old coating seam without a second trunk skin.
    nodes = [
        _shift(root, angle, x, z)
        for x, z in (
            (0.0, 0.0),
            (0.0, 0.158),
            (0.0, u(0.817, 1.01)),
            (0.013, 1.62),
            (lean * 0.456, 2.22),
            (lean, first),
        )
    ]
    for i in range(1, 7):
        t = i / 6
        end = height - (1.81 if upright else 2.32)
        rise = t * (end - first)
        nodes.append(_shift(nodes[5], angle + sin(t * 5.0) * 0.53, lean * t + u(-0.087, 0.088), rise))
    radii = [
        size * x for x in (1.53, 1.18, 0.98, 0.977, 0.958, 1.024, 0.92, 0.796, 0.66, 0.54, 0.419, 0.28)
    ]
    start = len(mb._faces_by_mat.get("r09_bark", ()))
    _wood(mb, nodes, radii, 9, rng.random(), True)
    fs = mb._faces_by_mat["r09_bark"]
    mb._faces_by_mat.setdefault("r34_old_lime", []).extend(fs[start + 36 : start + 72])
    del fs[start + 36 : start + 72]
    phase = u(0.0, tau)
    for i, base in enumerate(nodes[5:]):
        t = i / 6
        theta = phase + 2.39996 * i + u(-0.29, 0.29)
        span = reach * u(0.61, 0.93) * (1.0 - 0.64 * t**3)
        up = (height - base[2] - 1.39) * (0.61 + 0.38 * t if upright else 0.362 + 0.531 * t)
        _limb(mb, rng, base, theta, span, max(0.64, up), size * (0.57 - 0.28 * t), upright)


def _cedar(wood, leaves, rng, s, r, height, radius):
    root = _pit(wood, s, r)
    u = rng.uniform
    phase = u(0.0, tau)
    top = _shift(root, phase, 0.143, height)
    _wood(wood, [root, top], [0.127, 0.012], 7, rng.random())
    for j in range(32):
        t = 0.167 + 0.798 * (j + u(0.21, 0.66)) / 32
        start = tuple(a + (b - a) * t for a, b in zip(root, top))
        az = phase + 2.39996 * j + u(-0.36, 0.39)
        span = radius * (1.0 - 0.87 * t**2.6) * u(0.599, 0.932)
        lift = u(0.18, 0.496)
        joint = _shift(start, az, span * 0.49, lift * 0.31)
        end = _shift(joint, az + u(-0.26, 0.34), span * 0.51, lift * 0.69)
        _wood(wood, [start, joint, end], [0.038 - 0.026 * t, 0.018 - 0.007 * t, 0.005], 4, rng.random())
        for i, branch in enumerate((joint, end, end, joint)):
            pitch = 0.617 + 0.39 * t + u(-0.23, 0.26)
            a = az + (-1) ** i * u(0.32, 1.2)
            size = radius * (0.576 - 0.22 * t) * u(0.88, 1.21)
            shade = rng.choice((0, 1, 2, 3)) if i in (0, 3) else rng.choice((2, 3, 4, 4, 5, 6))
            pine._sprig(leaves, rng, branch, a, pitch, size, shade, (-1) ** i)
    # The same folded geometry and UVs as the small R54 cypress atlas.
    leaves._faces_by_mat[_FAN] = leaves._faces_by_mat.pop(pine._NEEDLES)
    faces = np.asarray(leaves._faces_by_mat[_FAN]) - 1
    pts = np.asarray(leaves._verts)[faces[:, :, 0]]
    g = np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0])
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    for idx, normal in zip(faces[:, 0, 2], g):
        n = leaves._normals[idx]
        v = n + normal * max(0.0, 0.19 - np.dot(n, normal))
        leaves._normals[idx] = tuple(v / np.linalg.norm(v))


def finish_backlane(scene, folder):
    if scene.get("r55_backlane") or not scene.get("r54_clump"):
        return
    wood = MeshBuilder(_ID)
    for i, tree in enumerate(_BARE):
        _bare(wood, Random(55201 + i), *tree)
    cards = []
    for i, tree in enumerate(_CEDARS):
        chunk = MeshBuilder(f"{_ID}_Cedar_{i}")
        _cedar(wood, chunk, Random(55241 + i), *tree)
        cards.append(chunk)
    wood._faces_by_mat["r34_limb"] = wood._faces_by_mat.pop("r09_bark")
    template = next(a for a in scene["vegetation"] if a["id"] == "R17_WinterGardens")
    for mb in (wood, *cards):
        uid = mb.name
        mats = mb.materials_used
        if not set(mats) <= scene["materials"].keys():
            raise ValueError("Missing back lane planting material")
        if mb is not wood and np.ptp(mb._verts, axis=0).max() > 5.35:
            raise ValueError("Oversized masked group in station lane")
        share_smooth_vertices(mb)
        _compact(mb)
        path = f"meshes/{uid}.obj"
        mb.export_obj(Path(folder) / path)
        scene["custom_meshes"].append(
            dict(id=uid, category="vegetation", source="generated", obj_path=path, materials=mats)
        )
        scene["vegetation"].append(dict(template, id=uid, mesh_id=uid, material=mats[0], tags=[_ID]))
        for tag in ("r55_meshes", "r09_import_normals"):
            scene.setdefault(tag, []).append(uid)
    scene["nanite_meshes"].append(_ID)
    scene["r55_backlane"] = dict(
        broadleaf=len(_BARE),
        evergreen=len(cards),
        solid=wood.triangle_count,
        masked=sum(m.triangle_count for m in cards),
        measured=False,
    )
    cam = next(c for c in scene["cameras"] if c["id"] == "OuterRacks")
    scene["cameras"].append(
        dict(
            cam,
            id="BackLane",
            position_en_m=[*_point(121.26, 59.12), 0.0],
            height_above_surface_m=1.73,
            bearing_deg=142.83,
            pitch_deg=3.37,
            hfov_deg=61.16,
            description="Southwest promenade from the gap beyond the bike racks",
        )
    )
