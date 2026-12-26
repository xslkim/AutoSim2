"""Dormant lateral shoots and worn brush lines on the two Hongda corner trees.

Preserve the R49 canopy, bole and branches. The winter species, age of the
pruning cuts and loss of lime are estimates from the opposing crossing views.
Lengths in metres. No image reference is used by the generation process.
"""

from math import atan2, cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r27_grove as grove
from . import a1_r34_bark as bark
from . import a1_r47_avenue as avenue
from . import a1_r49_crossingtrees as corner
from . import a1_r53_treewash as wash
from .a1_r10_hongda import street_edge
from .a1_r10_winter import _terminal
from .a1_r25_verge import _write

_SOURCE = "R21_Avenue"
_LIME = "r64_pier_lime"
_X, _Y, _Z = avenue._ALONG, avenue._INWARD, avenue._UP

# Parent limb, actual ring on that limb, reach along the pavement, reach
# toward the station, and lift. Keep the lamp-side leader and the top of
# the crown clear. The older fan by the van has more horizontal growth.
_SPURS = {
    28: (
        (0, 4, 1.31, 0.89, 0.63),
        (0, 6, 0.9, -0.61, 0.31),
        (1, 4, -0.61, 1.12, 0.31),
        (1, 6, 0.29, 1.29, 0.17),
        (2, 3, 1.13, -0.11, 0.77),
        (2, 6, -0.91, -0.21, 0.38),
        (3, 4, 0.87, 0.74, 0.71),
        (4, 5, -0.76, 0.95, 0.32),
        (5, 4, 0.65, 0.82, 0.29),
    ),
    42: (
        (0, 5, -0.77, 1.08, 0.54),
        (1, 4, 1.38, -0.64, 0.33),
        (1, 5, 0.54, 0.97, 0.77),
        (2, 4, 0.96, 1.1, 0.22),
        (3, 4, -1.21, 0.59, 0.46),
        (4, 5, -0.69, -0.55, 0.53),
        (5, 4, 0.38, 0.57, 0.93),
    ),
}


def _source(soil, xyz, faces, t):
    """Match complete ordered triangles, including every divided R49 leader.

    No face index is stable across versions of the avenue. The spatial
    query only selects candidates. Validate the paired bole rings and
    reproduce the entire R49 crown attachment surface before using it.
    """
    v = xyz[faces[:, :, 0]]
    selected = np.flatnonzero(np.linalg.norm(v[:, :, :2].mean(1) - soil, axis=1) < 4.5)
    stem = faces[selected[:1680]]
    rings = bark._source_rings(stem, 28, xyz)
    if len(rings) != 31 or np.linalg.norm(rings[0, :, :2].mean(0) - soil) > 0.032:
        raise ValueError(f"Unexpected Hongda tree pit at {t}")
    mb = MeshBuilder()
    corner._crown(mb, t, rings)
    ids = np.asarray(mb._faces_by_mat[corner._BARE])[:, :, 0] - 1
    expected = np.asarray(mb._verts)[ids]
    grown = faces[selected[1680:]]
    actual = xyz[grown[:, :, 0]]
    if actual.shape != expected.shape or not np.allclose(actual, expected, atol=0.000013, rtol=0.0):
        raise ValueError(f"R49 branch order or geometry changed at {t}")
    arms = [bark._source_rings(rows, 9, xyz) for rows in grown[560:].reshape(-1, 162, 3, 3)]
    return selected[:1680], rings, arms


def _cut(mb, start, direction, width):
    """A small angled pruning collar with a rolled rim of living bark."""
    axis = avenue._unit(direction)
    side = avenue._unit(np.cross(_Z, axis))
    up = np.cross(axis, side)
    phi = np.arange(9) * tau / 9.0
    normal = np.cos(phi)[:, None] * side + np.sin(phi)[:, None] * up
    rings = []
    for d, r in ((0.0, 0.99), (0.48, 1.19), (0.87, 0.87), (1.0, 0.78)):
        rings.append(
            start + d * direction + width * r * normal * (1.0 + 0.09 * np.sin(3.0 * phi + d))[:, None]
        )
    bark._stitch(mb, np.asarray(rings), corner._BARE, 0.1, [0.47, 0.57, 0.63, 0.66])
    centre = start + direction
    inside = centre + 0.56 * width * normal - 0.014 * axis
    for i in range(9):
        j = (i + 1) % 9
        mb.add_quad(
            tuple(rings[-1][i]),
            tuple(rings[-1][j]),
            tuple(inside[j]),
            tuple(inside[i]),
            "dark_wood",
            uv_scale_m=0.54,
        )
        mb.add_triangle(
            tuple(inside[i]), tuple(inside[j]), tuple(centre - 0.012 * axis), "r29_scar", uv_scale_m=0.24
        )


def _sprig(mb, rng, origin, yaw, pitch, length, radius):
    """Interrupted, alternately spaced forks. Keep the low tips transparent."""
    u = rng.uniform
    pts = [origin]
    for turn, up, frac in ((-0.11, 0.04, 0.43), (0.26, -0.081, 0.32), (0.08, 0.31, 0.25)):
        pts.append(corner._extend(pts[-1], yaw + turn + u(-0.17, 0.17), pitch + up, length * frac))
    corner.trees._wood(mb, pts, radius * np.array([1.0, 0.74, 0.46, 0.24]), 3, rng.random())
    side = rng.choice((-1.0, 1.0))
    for i in (1, 2, 3):
        for sign in (side, -side):
            if sign != side and rng.random() < 0.28:
                continue
            start = pts[i] * 0.917 + pts[i - 1] * 0.083
            heading = yaw + sign * u(0.39, 1.35)
            tip = corner._extend(start, heading, pitch + u(-0.19, 0.61), length * u(0.28, 0.63))
            r = radius * (0.63 - 0.102 * i)
            _terminal(mb, start, tuple(tip), r)
            if rng.random() < 0.59:
                bud = 0.47 * start + 0.53 * tip
                _terminal(
                    mb,
                    bud,
                    tuple(corner._extend(bud, heading - sign * 0.84, pitch + 0.55, length * 0.23)),
                    0.48 * r,
                )
        side = -side


def _lateral(mb, rng, ring, delta, i):
    """An asymmetric, weight-bearing shoulder and a lighter epicormic fan."""
    start = ring.mean(0)
    radius = np.linalg.norm(ring - start, axis=1).mean()
    yaw = atan2(delta[1], delta[0])
    side = np.array([-sin(yaw), cos(yaw), 0.0])
    u = rng.uniform
    reach = u(0.116, 0.262)
    sag = u(0.053, 0.164)
    curve = [start]
    for f in (0.148, 0.286, 0.457, 0.629, 0.834, 1.0):
        bend = sin(f * (tau * 0.5)) * (reach + 0.036 * sin(8.03 * f + i))
        curve.append(start + f * delta + side * bend - _Z * sag * sin(3.23 * f))
    r = min(0.046, radius * 0.688)
    avenue._branch(mb, rng, curve, r * np.array([1.0, 1.049, 0.81, 0.68, 0.52, 0.34, 0.21]), 6)
    sign = 1 if i % 2 else -1
    for k in (2, 4, 5, 6):
        pitch = u(0.22, 1.13) if k in (2, 5) else u(-0.31, 0.61)
        heading = yaw + sign * (u(0.63, 1.27) if k != 6 else u(0.19, 0.42))
        _sprig(mb, rng, curve[k], heading, pitch, u(0.468, 0.78), min(0.015, r * (0.61 - 0.052 * k)))
        sign = -sign


def _growth(mb, t, rings, arms):
    rng = Random(640032 + t)
    for i, (parent, k, x, y, z) in enumerate(_SPURS[t]):
        _lateral(mb, rng, arms[parent][k], x * _X + y * _Y + z * _Z, i)
    # Street-facing old saw cuts below the first whorl. Regrowth emerges
    # from the swelling underneath, including the torn end of the short spur.
    cuts = (
        ((-7, -0.242, -0.166, 0.082, 0.069), (-2, 0.263, -0.25, 0.183, 0.081))
        if t == 28
        else ((-4, -0.156, -0.249, 0.146, 0.063),)
    )
    for k, x, y, z, r in cuts:
        start = rings[k].mean(0)
        d = x * _X + y * _Y + z * _Z
        _cut(mb, start, d, r)
        if k != -7:
            _sprig(mb, rng, start + 0.72 * d, atan2(d[1], d[0]) + 0.77, 0.75, 0.51, 0.012)


def _chalk(fields, stem, rings, index, maps):
    """Retain root flare and all vertex normals. Change only the UV chart.

    The two deepest rows sit under the soil. Begin under the soil lip on
    row 2 and finish well above the paint on row 17 at the old bark seam.
    """
    rows = stem[112:952].copy()
    uv = fields[1]
    old = np.asarray([uv[k][3:].split() for k in stem[112:1008:56, 0, 1]], float)
    levels = rings[2:18, :, 2].mean(1)
    rng = np.random.default_rng(640529 + index)
    # Looser lime, particularly on the older crossing trunk. The old
    # fissures remain exposed between irregular streaks on the ridges.
    v, tile = wash._tile(
        rng, maps, old[0, 0], levels, old[:, 1], (0.942, 1.031)[index], (0.262, 0.164)[index]
    )
    # Winter spray and chalk abrasion are stronger here than in the
    # sheltered parking pits. Keep the new lip, mute only the pale ridges
    # and preserve the original bark across the top texture boundary.
    rgb, normal, rough = tile
    z = 1.0 - (np.arange(wash._H, dtype="f") + 0.5) / wash._H
    low = bark._ease((np.interp(z, v, levels) - 1.385) / -0.187)[:, None, None]
    muted = rgb - (0.484 - 0.091 * index) * low * np.maximum(0.0, rgb - 108.0)
    first = len(uv)
    for value in v:
        for j in range(29):
            u = (index * wash._W + wash._PAD + j * (wash._W - 2 * wash._PAD) / 28.0) / (2 * wash._W)
            uv.append(f"vt {u:.7f} {value:.7f}")
    chart = np.arange(first, len(uv)).reshape(-1, 29)
    panels = np.stack((chart[:-1, :-1], chart[:-1, 1:], chart[1:, 1:], chart[1:, :-1]), axis=-1)
    rows[:, :, 1] = panels[:, :, (0, 1, 2, 0, 2, 3)].reshape(-1, 3)
    return rows, (muted, normal, rough)


def finish_intersectiontrees(scene, folder):
    if scene.get("r64_intersectiontrees") or not scene.get("r53_treewash"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _SOURCE)
    fields, _, groups = grove._read(root / spec["obj_path"])
    xyz = np.asarray([r[2:].split() for r in fields[0]], dtype=float) * 0.01
    original = sum(map(len, groups.values()))
    bare = groups[corner._BARE]
    keep = np.ones(len(bare), bool)
    mb = MeshBuilder("R64_Shoots")
    paint = []
    tiles = []
    maps = wash._maps(scene, root)
    for index, t in enumerate((28, 42)):
        ids, rings, arms = _source(street_edge(t, 1.0, 1.42), xyz, bare, t)
        _growth(mb, t, rings, arms)
        rows, tile = _chalk(fields, bare[ids], rings, index, maps)
        keep[ids[112:952]] = False
        paint.append(rows)
        tiles.append(tile)
    if mb.triangle_count > 5000 or _SOURCE not in scene["nanite_meshes"]:
        raise ValueError("Unexpected street-tree draw budget")
    groups[corner._BARE] = bare[keep]
    groups[_LIME] = np.concatenate(paint)
    bark._combine(mb, fields, groups)
    rgb, normal, rough = (np.concatenate(a, axis=1) for a in zip(*tiles))
    mats = scene["materials"]
    mats[_LIME] = dict(
        mats[corner._BARE],
        texture_id=_write(scene, root, _LIME + "_base", rgb, True),
        normal_texture_id=_write(scene, root, _LIME + "_nrm", normal),
        roughness_texture_id=_write(scene, root, _LIME + "_rough", rough),
    )
    path = "meshes/R64_IntersectionTrees.obj"
    count = grove._write(root / path, _SOURCE, fields, groups)
    if count != original + mb.triangle_count or not set(groups) <= mats.keys():
        raise ValueError("Inconsistent R64 street tree faces")
    spec.update(obj_path=path, materials=list(groups))
    scene.setdefault("r64_meshes", []).append(_SOURCE)
    scene["r64_intersectiontrees"] = dict(
        estimated=True,
        stems=2,
        pruning_cuts=3,
        lateral_branches=sum(map(len, _SPURS.values())),
        triangle_delta=mb.triangle_count,
    )
    view = next(c for c in scene["cameras"] if c["id"] == "StationScreen")
    scene["cameras"].append(
        dict(
            view,
            id="TreeSignal",
            position_en_m=[*street_edge(18.5, 1.0, -7.8), 0.0],
            height_above_surface_m=1.764,
            bearing_deg=182.8,
            pitch_deg=8.4,
            hfov_deg=69.0,
            description="Hongda signal trees, pruning joints and weathered lime",
        )
    )
