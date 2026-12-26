"""Uneven winter cypresses on the Hongda showroom approach.

Use the original R11 chainages and the existing R54 spray atlas. Lateral
spacing, silhouettes and branch heights within the grass strip are estimates.
"""

from math import cos, radians, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r11_showroom as road
from . import a1_r41_needles as pine
from .a1_r06_greenery import add_street_tree
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal
from .a1_r17_evergreen import _prune
from .a1_r27_grove import _write
from .a1_r34_bark import _combine
from .a1_r54_clump import _FAN
from .a1_r59_canopy import _axes, _groups

_BASE = "beijing_trees"
_WOOD = "R71_RoadWood"
_AZ = radians(road.HD_BRG)
_AXES = np.array([[sin(_AZ), cos(_AZ)], [cos(_AZ), -sin(_AZ)]])
# R11 index: depth, leader height, lower skirt, reach, lean along the road.
# Stagger the trunks on either side of the existing clipped hedge. The
# support around -54.5 m needs a clear strip at the back of the planting.
_CROWNS = {
    2: (18.13, 4.17, 0.91, 1.51, -0.23),
    3: (16.31, 5.03, 1.16, 1.34, 0.28),
    4: (18.47, 3.27, 0.68, 1.15, -0.12),
    5: (16.22, 3.46, 0.94, 1.36, 0.25),
    6: (18.15, 5.18, 0.84, 1.55, -0.28),
    7: (16.32, 4.27, 1.19, 1.44, -0.13),
    8: (16.13, 3.54, 0.78, 1.19, 0.22),
    9: (18.03, 4.58, 1.08, 1.46, 0.14),
}


def _previous():
    """Recover the exact old trunk and leaf faces from R11's own RNG stream."""
    old = MeshBuilder()
    plots = {}

    def capture(_, name, x, y, z, h, r, style, pit, bearing):
        if not name.startswith("bj:r11:evergreen:"):
            return
        key = int(name.split(":")[-1])
        if key in _CROWNS:
            plots[key] = float(((np.array([x, y]) - road.ORIGIN) @ _AXES)[0])
            add_street_tree(old, name, x, y, z, h, r, style, pit, bearing)

    road.add_tree_belt(MeshBuilder(), capture)
    if plots.keys() != _CROWNS.keys() or old.triangle_count != 7080:
        raise ValueError("Unexpected R11 Hongda planting")
    return old, plots


def _mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def _crown(wood, key, t):
    d, h, skirt, radius, lean = _CROWNS[key]
    rng = Random(710501 + key)
    u = rng.uniform
    phase = u(0.0, tau)
    leaves = MeshBuilder(f"R71_RoadPine_{key:02d}")
    # Piecewise linear stem. Branch bases interpolate the very same segments
    # as the bark, including the small second bend near the top.
    knots = [
        road._p(
            t + lean * f**1.4 + 0.043 * sin(10 * f),
            d + 0.061 * sin(8 * f),
            0.126 + f * h,
        )
        for f in np.linspace(0.0, 1.0, 10)
    ]
    trunk = 0.049 + 0.012 * h
    sizes = [
        trunk * w for w in (1.42, 1.0, 0.9, 0.82, 0.72, 0.61, 0.46, 0.35, 0.21, 0.065)
    ]
    _wood(wood, knots, sizes, 7, rng.random(), True)

    def axis(f):
        piece = min(8, int(f * 9))
        return _mix(knots[piece], knots[piece + 1], f * 9 - piece)

    def sprays(root, angle, pitch, size, count, light):
        for j in range(count):
            az = angle + (j - (count - 1) * 0.5) * 0.77 + u(-0.21, 0.21)
            rise = pitch + u(-0.193, 0.217) + 0.242 * (j == 1)
            slot = rng.choice((2, 3, 4, 4, 5, 5, 6) if light else (1, 2, 2, 3, 4))
            pine._sprig(
                leaves, rng, root, az, rise, size * u(0.84, 1.16), slot, (-1) ** j
            )

    # Splayed lower branches and upright upper fans. The open sector is
    # different on each crown, with one or two long boughs on the far side.
    count = round(23 + 4.3 * (h - skirt))
    for i in range(count):
        f = (i + u(0.1, 0.91)) / count
        a = phase + i * 2.39996 + u(-0.284, 0.321)
        bias = cos(a - phase + 0.39)
        if bias < -0.67 and 0.11 < f < 0.75 and rng.random() < 0.46:
            continue
        origin = axis(skirt / h + (0.968 - skirt / h) * f)
        profile = 0.76 + 0.13 * sin(f * 4.44) - 0.48 * f**1.45
        reach = radius * profile * u(0.73, 1.0) * (1 + bias * 0.183)
        # Crowns on the path side spread along the kerb, not over it.
        outward = cos(a + _AZ)
        if d < 17.0:
            reach *= 1 - 0.29 * max(0.0, -outward)
        turn = a + u(-0.37, 0.41)
        bend = _shift(origin, a, 0.53 * reach, reach * (0.21 * f + u(-0.21, 0.13)))
        end = _shift(bend, turn, 0.47 * reach, u(0.02, 0.17) + 0.11 * f)
        _wood(
            wood,
            [origin, bend, end],
            [0.031 - 0.019 * f, 0.013, 0.005],
            4,
            rng.random(),
        )
        size = radius * u(0.466, 0.562) * (1 - 0.41 * f**2)
        pitch = 0.383 + 0.731 * f + u(-0.19, 0.16)
        sprays(bend, a, pitch + 0.34, size, 2, False)
        for side in (-1, 1):
            stem = _mix(bend, end, u(0.03, 0.69))
            yaw = a + side * u(0.78, 1.32)
            fork = _shift(stem, yaw, reach * u(0.18, 0.32), u(-0.05, 0.13))
            _terminal(wood, stem, fork, 0.011)
            sprays(fork, yaw, pitch, size, 2, side > 0 or f > 0.35)
        sprays(end, turn, pitch + 0.074, size, 3, True)
    for i, f in enumerate((0.871, 0.935, 0.981, 1.0)):
        sprays(
            axis(f),
            phase + i * 2.11,
            0.969 + i * 0.116,
            radius * (0.47 - 0.041 * i),
            4,
            True,
        )
    if key in (2, 4, 8):
        # A few untrimmed leaders break through the rounded shoulders.
        end = _shift(knots[-1], phase, 0.095, radius * 0.22)
        _terminal(wood, knots[-1], end, 0.008)
        sprays(end, phase, 1.14, 0.33 * radius, 3, True)

    # The two-sided shader flips the back of the fold. Follow the crown
    # envelope on the exposed side, relative to each triangle's winding.
    points = np.array(leaves._verts).reshape(-1, 12, 3)
    radial = points.mean(1) - knots[0]
    radial[:, 2] = 0.45 + 0.69 * (radial[:, 2] / h) ** 3
    radial /= np.linalg.norm(radial, axis=1, keepdims=True)
    a, b, c = points.reshape(-1, 4, 3, 3).transpose(2, 0, 1, 3)
    face = np.cross(b - a, c - a)
    face /= np.linalg.norm(face, axis=2, keepdims=True)
    facing = np.sum(face * radial[:, None, :], axis=2, keepdims=True)
    normals = 0.35 * face + np.tanh(4.15 * facing) * radial[:, None, :]
    normals /= np.linalg.norm(normals, axis=2, keepdims=True)
    if not np.isfinite(normals).all() or np.min(np.sum(normals * face, axis=2)) < 0.29:
        raise ValueError("Inverted winter cypress normal")
    leaves._normals = list(map(tuple, normals.reshape(-1, 3).tolist()))
    leaves._faces_by_mat[_FAN] = leaves._faces_by_mat.pop(pine._NEEDLES)
    return leaves


def _cells(leaves, lighting):
    """Split the larger sun-plane bounds without separating the folds."""
    cuts, light = _axes(lighting)
    for m in leaves:
        fields, groups = [["v 0 0 0"], [None], [None]], {}
        _combine(m, fields, groups)
        points = np.asarray([p[2:].split() for p in fields[0]], float) * 0.01
        tri = groups[_FAN]
        span = np.ptp(points[1:], axis=0)
        count = 2 if np.prod(span @ light + 0.25) > 19.8 else 1
        for i, cell in enumerate(_groups(fields, points, tri, count, cuts, light)):
            size = np.ptp(points[cell[:, :, 0]], axis=(0, 1))
            yield f"{m.name}_{i}", fields, cell, size


def finish_roadpine(scene, folder):
    if scene.get("r71_roadpine") or not scene.get("r70_privetlight"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    old, plots = _previous()
    wood = MeshBuilder(_WOOD)
    leaves = [_crown(wood, k, t) for k, t in plots.items()]
    cells = list(_cells(leaves, scene["lighting"]))
    if (
        _WOOD in specs
        or any(name in specs for name, *_ in cells)
        or any(c["id"] == "RoadPine" for c in scene["cameras"])
    ):
        raise ValueError("R71 road pine ID already in use")
    widths = [size for *_, size in cells]
    xyz = np.vstack([m._verts for m in [wood, *leaves]])
    td = (xyz[:, :2] - road.ORIGIN) @ _AXES
    edge = float(td[:, 1].min())
    if edge < 14.68 or np.any((abs(td[:, 0] + 54.5) < 1.4) & (td[:, 1] > 19.04)):
        raise ValueError("Hongda planting left its clear strip")
    if max(np.max(w) for w in widths) > 5.8 or xyz[:, 2].max() > 6.02:
        raise ValueError("Check Hongda crown bounds")
    actor = next(a for a in scene["vegetation"] if a["mesh_id"] == _BASE)
    leaf_faces = sum(m.triangle_count for m in leaves)
    if not actor["cast_shadow"] or not scene["materials"][_FAN].get("masked"):
        raise ValueError("Expected shadowed Hongda trees and masked sprays")
    if (
        sum(len(tri) for _, _, tri, _ in cells) != leaf_faces
        or leaf_faces + wood.triangle_count > 18500
    ):
        raise ValueError("Incomplete or excessive Hongda crown geometry")
    spec = specs[_BASE]
    rel = "meshes/R71_RetainedTrees.obj"
    with (root / spec["obj_path"]).open("rb") as src, (root / rel).open("wb") as dest:
        removed = _prune(src, dest, old)
    spec["obj_path"] = rel
    changed = scene.setdefault("r71_meshes", [])
    changed.append(_BASE)

    def register(uid, slots):
        path = f"meshes/{uid}.obj"
        scene["custom_meshes"].append(
            dict(spec, id=uid, obj_path=path, materials=slots)
        )
        scene["vegetation"].append(
            dict(
                actor,
                id=uid,
                mesh_id=uid,
                material=slots[0],
                material_overrides={},
                tags=["street_trees"],
            )
        )
        changed.append(uid)
        scene["r09_import_normals"].append(uid)
        return root / path

    wood.export_obj(register(_WOOD, wood.materials_used))
    scene["nanite_meshes"].append(_WOOD)
    for uid, fields, tri, _ in cells:
        _write(register(uid, [_FAN]), uid, fields, {_FAN: tri})
    view = next(c for c in scene["cameras"] if c["id"] == "Flyover")
    scene["cameras"].append(
        dict(
            view,
            id="RoadPine",
            position_en_m=[*road._xy(-91.71, 12.99), 0.0],
            bearing_deg=road.HD_BRG + 13.81,
            height_above_surface_m=1.777,
            pitch_deg=2.97,
            hfov_deg=68.0,
            description="Winter cypress group from the Hongda footway",
        )
    )
    scene["r71_roadpine"] = dict(
        estimated=True,
        trees=len(plots),
        removed=removed,
        wood=wood.triangle_count,
        leaves=leaf_faces,
        leaf_cells=len(cells),
        edge_d_m=round(edge, 3),
        max_leaf_bounds_m=np.max(widths, axis=0).round(3).tolist(),
    )
