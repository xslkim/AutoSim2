"""Fine crossing guides at Rongjing East Street and Hongda Middle Road.

Observed cues in S09 and P06 are a broken transverse white line on the
cycle margin and a small service cover. Number, sizes and exact locations
are estimates. All charts are original and use physical road coordinates.
"""

from collections import Counter
from math import cos, sin, tau
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r06_surfaces import _field
from .a1_r13_mall import _retain, _xy
from .a1_r25_verge import _surface
from .a1_r45_crosswear import _wear
from .roads_streetscape import INT_HONGDA_S

_GUIDES = "r53_cycle_guides"
_IRON = "r53_inspection_cover"
_LID = (165.2, -7.75)
_HALF = 0.067
_STRIDE = 2.45
_SPAN = 1.10
_PER_EDGE = 11


def _paint(scene, root):
    """Pack 22 independent strokes in four columns with real filtering margins."""
    rng = np.random.default_rng(53395)
    w, h = 256, 64
    along = ((np.arange(w, dtype="f")[None, :] + 0.5) / w - 0.5) * 1.24
    across = ((np.arange(h, dtype="f")[:, None] + 0.5) / h - 0.5) * 0.24
    edge = np.minimum(abs(abs(along) - 0.5 * _SPAN), abs(abs(across) - _HALF))
    banks = []
    for row in range(8):
        tiles = []
        for col in range(4):
            idx = (row * 4 + col) % (2 * _PER_EDGE)
            side = 1.0 if idx < _PER_EDGE else -1.0
            r = _STRIDE * (idx % _PER_EDGE - 5) + along
            lane = np.minimum.reduce([abs(abs(r) - c) for c in (3.28, 6.13, 8.98)])
            tyre = np.exp(-(((lane - 0.79) / 0.26) ** 2))
            stress = 0.44 + rng.uniform(0.0, 0.2) + tyre * (0.55 + 0.075 * side)
            rgb, relief, rough = _wear(rng, edge, stress)
            # Aged traces sit well below the brightness of the wider zebra bars.
            stain = _field(rng, w, h, 14, 5)
            rgb = 75.0 + (rgb - 75.0) * (0.66 + 0.071 * stain[..., None])
            tiles.append((rgb, relief, rough + 5.0))
        banks.append(tuple(np.concatenate(parts, axis=1) for parts in zip(*tiles)))
    _surface(
        scene, root, _GUIDES, *(np.concatenate(parts) for parts in zip(*banks)), 0.29
    )


def _casting(scene, root):
    """Cast diamond tread and paired lifting eyes below a burnished rim."""
    rng = np.random.default_rng(53117)
    n = 512
    x = ((np.arange(n, dtype="f") + 0.5) / n - 0.5) * 0.92
    y = x[:, None]
    x = x[None, :]
    r = np.hypot(x, y)
    grit = rng.standard_normal((n, n), dtype="f")
    scale = _field(rng, n, n, 18, 18)
    chips = _field(rng, n, n, 129, 129)
    grid = np.minimum(abs((x + y) % 0.047 - 0.0235), abs((x - y) % 0.047 - 0.0235))
    tread = np.clip((0.006 - grid) * 450.0, 0.0, 1.0) * (r < 0.305) * (r > 0.083)
    edge = np.exp(-(((r - 0.361) / 0.0075) ** 2))
    inner = np.exp(-(((r - 0.325) / 0.004) ** 2)) + np.exp(
        -(((r - 0.082) / 0.004) ** 2)
    )
    eye = np.clip((0.018 - np.hypot(abs(x) - 0.242, 0.69 * y)) * 330.0, 0.0, 1.0)
    seal = np.clip((r + 0.002 * chips - 0.389) * 310.0, 0.0, 1.0)
    rust = np.clip(0.51 * scale + 0.31 * chips, 0.0, 1.0) * (1.0 - seal)
    value = (
        72.0
        + 6.2 * grit
        + 4.5 * chips
        + 16.0 * tread
        + 28.0 * edge
        + 21.0 * inner
        - 41.0 * eye
        - 19.0 * seal
    )
    rgb = np.stack(
        [value + 14.0 * rust + 1.5, value - rust, value - 13.0 * rust], axis=-1
    )
    relief = (
        0.071 * grit
        + 0.069 * chips
        + 0.37 * tread
        + 0.31 * inner
        - 1.05 * eye
        - 0.23 * seal
    )
    rough = (
        165.0
        + 5.2 * grit
        + 16.0 * rust
        - 35.0 * tread
        - 36.0 * edge
        - 21.0 * inner
        + 24.0 * seal
    )
    _surface(scene, root, _IRON, rgb, relief, rough, 0.49)
    scene["materials"][_IRON].update(metallic=0.53, specular=0.44)


def _strokes(mb):
    for idx in range(2 * _PER_EDGE):
        # The 20.8 m clear width between the zebra lines includes both
        # narrow cycle margins. The road chart ends at r = +/-14 m.
        s = INT_HONGDA_S + (-7.32 if idx < _PER_EDGE else 7.32)
        r = _STRIDE * (idx % _PER_EDGE - 5)
        row, col = divmod(idx, 4)
        xyz, uv = [], []
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            a, b = i * _SPAN * 0.5, j * _HALF
            xyz.append((*_xy(s + b, r + a), 0.0216))
            uv.append(((col + 0.5 + a / 1.24) / 4, 1.0 - (row + 0.5 + b / 0.24) / 8))
        mb.add_quad(*xyz, _GUIDES, uvs=tuple(uv))


def _cover(mb):
    # Positive winding in ENU. The lateral coordinate on this road increases
    # to the right. A recessed annulus separates the lid from the frame.
    centre, base = (*_xy(*_LID), 0.0226), (0.5, 0.5)
    rings = []
    for radius, z in (
        (0.341, 0.0226),
        (0.345, 0.0197),
        (0.353, 0.0197),
        (0.357, 0.0238),
        (0.381, 0.0238),
        (0.389, 0.0212),
        (0.427, 0.0208),
        (0.443, 0.0181),
    ):
        layer = []
        for i in range(64):
            t = i * tau / 64
            d = radius + (
                0.004 * sin(13.0 * t) + 0.0028 * cos(7.0 * t) if radius > 0.42 else 0.0
            )
            x, y = d * cos(t), -d * sin(t)
            pos = (*_xy(_LID[0] + x, _LID[1] + y), z)
            layer.append((pos, (0.5 + x / 0.92, 0.5 - y / 0.92)))
        rings.append(layer)
    for j in range(64):
        i = (j + 1) % 64
        a, b = rings[0][j], rings[0][i]
        mb.add_triangle(centre, a[0], b[0], _IRON, uvs=(base, a[1], b[1]))
        for lo, hi in zip(rings, rings[1:]):
            pts, uv = zip(lo[j], hi[j], hi[i], lo[i])
            mb.add_quad(*pts, _IRON, uvs=uv)


def finish_guides(scene, folder):
    if scene.get("r53_guides") or not scene.get("r52_drywear"):
        return
    root = Path(folder)
    road = next(m for m in scene["custom_meshes"] if m["id"] == "beijing_roads")
    mb = MeshBuilder(road["id"])
    _retain(mb, (root / road["obj_path"]).read_text("utf8"), Counter())
    _paint(scene, root)
    _casting(scene, root)
    _strokes(mb)
    _cover(mb)
    for key, n in ((_GUIDES, 44), (_IRON, 960)):
        tris = mb._faces_by_mat[key]
        if (
            len(tris) != n
            or min(mb._normals[k - 1][2] for tri in tris for _, _, k in tri) < 0.42
        ):
            raise ValueError(f"Check crossing guide geometry and winding for {key}")
    rel = "meshes/R53_beijing_roads_guides.obj"
    mb.export_obj(root / rel)
    road.update(obj_path=rel, materials=mb.materials_used)
    scene.setdefault("r53_meshes", []).append(road["id"])
    ref = next(c for c in scene["cameras"] if c["id"] == "CrossingWide")
    scene["cameras"].append(
        dict(
            ref,
            id="CrossingAngle",
            position_en_m=[*_xy(166.2, -12.45), 0.0],
            height_above_surface_m=2.52,
            bearing_deg=187.6,
            pitch_deg=-3.91,
            hfov_deg=92.6,
            description="P06 view estimate from Hongda across the cycle margins to A1 and the lift",
        )
    )
    scene["cameras"].append(
        dict(
            ref,
            id="CycleGuide",
            position_en_m=[*_xy(169.7, -9.9), 0.0],
            height_above_surface_m=1.72,
            bearing_deg=210.6,
            pitch_deg=-13.4,
            hfov_deg=80.5,
            description="Service cover and cycle crossing marks from the approach",
        )
    )
    scene["r53_guides"] = dict(
        strokes=2 * _PER_EDGE, span_m=_SPAN, cover_sr=list(_LID), measured=False
    )
