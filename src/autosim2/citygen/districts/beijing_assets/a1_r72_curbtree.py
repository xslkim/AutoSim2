"""Winter street trees between the showroom crossing and Hongda viaduct.

The two existing trunks carry R29 collars and R32 bark chips. Repaint their
actual bark triangles, and extend only the free sectors of the old crown.
Branch lengths and winter weathering are estimates in the Hongda frame.
"""

from math import atan2, cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r11_showroom as road
from . import a1_r27_grove as grove
from . import a1_r34_bark as bark
from . import a1_r47_avenue as avenue
from . import a1_r53_treewash as wash
from . import a1_r64_intersectiontrees as corner
from .a1_r09_trees import _wood
from .a1_r25_verge import _write
from .a1_r27_coach import _append
from .a1_r32_roots import _leaf

_SOURCE = "R21_Avenue"
_OLD = "r34_wash"
_COAT = "r72_curb_lime"
_WOOD = "R72_HongdaSpurs"
_X, _Y, _Z = avenue._ALONG, avenue._INWARD, avenue._UP
_AXES = np.stack((_X[:2], _Y[:2]), axis=1)
# Existing R21 eight-sided boughs in growth order within these two trees.
# The R34 bark replacement leaves the first 228 root and stub faces in place.
_FORKS = {
    -84: (5645, (536, 1190, 1850, 2501, 3152)),
    -70: (5277, (492, 1218, 1959, 2709, 3411)),
}
# Bough, internode and signed extension along, across and up. A wide low
# arm on the near crown, a narrower, more upright crown at the next pit.
_ARMS = {
    -84: (
        (0, 6, -0.86, 1.29, 1.01),
        (1, 8, 0.78, -2.01, 1.32),
        (2, 8, -0.21, 0.71, 2.16),
        (3, 9, 1.63, -1.95, 1.67),
        (4, 6, -0.15, -1.62, 2.57),
        (3, 6, 2.18, 0.72, 0.86),
    ),
    -70: (
        (0, 5, 1.85, 0.24, 1.48),
        (2, 6, 0.69, 1.59, 0.54),
        (3, 9, 0.51, -1.91, 1.53),
        (4, 6, 1.26, 0.57, 2.09),
    ),
}


def _at(tri, xyz, root):
    p = xyz[tri[:, 0, 0], :2]
    return np.flatnonzero(np.sum((p - root) ** 2, axis=1) < 6.2**2)


def _anchors(groups, xyz, t):
    root = road._xy(t, 11.42)
    stem = _at(groups[_OLD], xyz, root)
    source = groups["r09_bark"]
    ids = _at(source, xyz, root)
    expected, starts = _FORKS[t]
    if len(stem) != 336 or len(ids) != expected or np.any(np.diff(ids) != 1):
        raise ValueError(f"R21 Hongda tree layout changed at {t}")
    rings = bark._source_rings(groups[_OLD][stem], 14, xyz)
    if np.linalg.norm(rings[0, :, :2].mean(0) - root) > 0.01:
        raise ValueError("Unexpected Hongda stem position")
    arms = [bark._source_rings(source[ids[i : i + 192]], 8, xyz) for i in starts]
    leader = bark._source_rings(source[ids[228 : starts[0]]], 11, xyz)
    for i, arm in enumerate(arms):
        if np.linalg.norm(arm[0].mean(0) - leader[2 * i].mean(0)) > 0.017:
            raise ValueError("R21 branch no longer joined to original leader")
    stub = bark._source_rings(source[ids[186:228]], 7, xyz)
    return stem, rings, arms, stub


def _wash(fields, tris, rings, idx, maps):
    """Use the original R34 circumference and preserve the old upper seam."""
    rows = tris[28:252].copy()
    old = np.array([fields[1][j][3:].split() for j in tris[28:280:28, 0, 1]], float)
    levels = rings[1:10, :, 2].mean(1)
    v, tile = wash._tile(
        np.random.default_rng(720730 + idx),
        maps,
        old[0, 0],
        levels,
        old[:, 1],
        (0.917, 1.021)[idx],
        (0.198, 0.312)[idx],
    )
    rgb, normal, rough = tile
    # Soot-softened chalk on the street side, a deeper stain at the root.
    # Fade the change out before the upper and lower chart seams.
    height = np.interp(1.0 - (np.arange(wash._H) + 0.5) / wash._H, v, levels)
    fade = bark._ease((1.42 - height) / 0.21) * bark._ease((height - 0.16) / 0.16)
    rgb -= (0.281 + 0.039 * idx) * fade[:, None, None] * np.maximum(0.0, rgb - 103.0)
    uv = fields[1]
    start = len(uv)
    for y in v:
        for j in range(15):
            x = (idx * wash._W + wash._PAD + j * (wash._W - 2 * wash._PAD) / 14.0) / (
                2 * wash._W
            )
            uv.append(f"vt {x:.7f} {y:.7f}")
    chart = np.arange(start, len(uv)).reshape(-1, 15)
    panels = np.stack(
        (chart[:-1, :-1], chart[:-1, 1:], chart[1:, 1:], chart[1:, :-1]), axis=-1
    )
    rows[:, :, 1] = panels[:, :, (0, 1, 2, 0, 2, 3)].reshape(-1, 3)
    return rows, (rgb, normal, rough)


def _clear(points):
    """Buffer the lamp at -88, the running lane and R71 cypress skirts."""
    p = np.asarray(points)
    t, d = ((p[:, :2] - road.ORIGIN) @ _AXES).T
    return (
        t.min() > -87.43
        and d.max() < 14.46
        and p[:, 2].min() > 3.05
        and p[:, 2].max() < 10.65
        and not np.any((d < 10.57) & (p[:, 2] < 4.88))
    )


def _lateral(mb, rng, start, angle, span, rise, width, weeping):
    u = rng.uniform
    sway = u(-0.46, 0.43)
    points = [start]
    for f in (0.29, 0.51, 0.82, 1.0):
        yaw = angle + (1.0 - f) * sway + 0.08 * sin(10 * f)
        lift = rise * f + (0.12 if weeping else -0.09) * sin(pi * f)
        points.append(
            start + span * f * np.array([cos(yaw), sin(yaw), 0.0]) + lift * _Z
        )
    _wood(
        mb, points, width * np.array([1.0, 0.844, 0.672, 0.434, 0.26]), 4, rng.random()
    )
    side = rng.choice((-1, 1))
    for j in (1, 2, 3, 4):
        theta = angle + side * u(0.23, 1.31)
        pitch = u(-1.14, -0.23) if weeping and j < 4 else u(0.1, 1.23)
        corner._sprig(
            mb, rng, points[j], theta, pitch, u(0.41, 0.81), width * (0.68 - 0.084 * j)
        )
        side *= -1


def _arm(mb, ring, delta, rng, index):
    """Join the cross-section, then grow alternating tips on a curved elbow."""
    start = ring.mean(0)
    width = 0.784 * np.mean(np.linalg.norm(ring - start, axis=1))
    yaw = atan2(delta[1], delta[0])
    side = np.array([-sin(yaw), cos(yaw), 0.0])
    u = rng.uniform
    bow = u(-0.27, 0.24)
    sweep = 0.37 if delta[2] < 1.55 else -0.16
    joints = [start]
    for f in (0.078, 0.167, 0.293, 0.461, 0.58, 0.736, 0.83, 0.93, 1.0):
        wave = sin(pi * f)
        offset = bow + 0.09 * sin(11.0 * f + index) + u(-0.038, 0.038)
        joints.append(start + f * delta + wave * (offset * side + sweep * _Z))
    widths = width * np.array(
        [1.0, 1.18, 1.06, 0.86, 0.74, 0.63, 0.51, 0.39, 0.32, 0.21]
    )
    avenue._branch(mb, rng, joints, widths, 7)
    kept = 0
    for j in (3, 4, 6, 7, 8, 9):
        # Regrowth is rooted in the parent wood. Reject a whole spray if
        # it crosses a clearance envelope, never cut or squash a twig.
        side = (-1) ** (j + index)
        for attempt in range(4):
            branch = MeshBuilder()
            angle = yaw + side * ((-1) ** attempt) * u(0.29, 1.39)
            weeping = j < 8 and delta[2] < 1.64 and (j + index) % 3 != 0
            reach = u(0.56, 0.92) * (1.0 - 0.121 * attempt)
            rise = u(-0.48, 0.11) if weeping else u(0.32, 0.81)
            _lateral(
                branch,
                rng,
                joints[j],
                angle,
                reach,
                rise,
                min(0.029, 0.77 * widths[j]),
                weeping,
            )
            if _clear(branch._verts):
                _append(mb, branch)
                kept += 1
                break
    return kept


def _fringe(mb, t, rng):
    # R32 already built the damp and dry pits, chips and a road-side
    # windrow. A few curled leaves catch at the opposite stone lip.
    for sign in (-1, 1):
        for i in range(9 if t == -84 else 6):
            x = sign * rng.uniform(0.27, 0.49)
            d = 11.42 + rng.uniform(0.401, 0.515)
            _leaf(
                mb,
                rng,
                road._p(t + x, d, 0.1691),
                rng.uniform(0.0, tau),
                rng.uniform(0.057, 0.082),
            )


def _buds(mb, t, stub, arms):
    # The older stub just above the first fork resprouts in short fans.
    # Keep the lower, pedestrian-height cut bare. Long dormant shoots trail
    # from the outer shoulder on the other side of the nearer crown.
    rng = Random(722003 + t)
    count = 0
    for base, first, number, reach, pitch in (
        (stub[2], 0.35, 7 if t == -84 else 3, 0.61, 1.23),
        (arms[0][9], -0.49, 6, 0.71, -0.78 if t == -84 else 0.49),
        (arms[4][9], 1.98, 7 if t == -84 else 4, 0.91, 0.75),
    ):
        for i in range(number):
            fan = MeshBuilder()
            origin = 0.52 * base.mean(0) + 0.48 * base[(3 * i) % len(base)]
            angle = first + 2.4 * i + rng.uniform(-0.18, 0.21)
            corner._sprig(
                fan,
                rng,
                origin,
                angle,
                pitch + rng.uniform(-0.26, 0.32),
                reach * rng.uniform(0.64, 1.22),
                rng.uniform(0.006, 0.012),
            )
            if _clear(fan._verts):
                _append(mb, fan)
                count += 1
    return count


def finish_curbtree(scene, folder):
    if scene.get("r72_curbtree") or not scene.get("r71_roadpine"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    if (
        _WOOD in specs
        or _COAT in mats
        or any(c["id"] == "CurbTree" for c in scene["cameras"])
    ):
        raise ValueError("R72 tree assets already present")
    spec = specs[_SOURCE]
    fields, _, groups = grove._read(root / spec["obj_path"])
    xyz = np.array([p[2:].split() for p in fields[0]], float) * 0.01
    count = sum(map(len, groups.values()))
    mb = MeshBuilder(_WOOD)
    keep = np.ones(len(groups[_OLD]), bool)
    paint, tiles = [], []
    maps = wash._maps(scene, root)
    shoots = buds = 0
    for i, t in enumerate(_ARMS):
        ids, rings, arms, stub = _anchors(groups, xyz, t)
        rows, tile = _wash(fields, groups[_OLD][ids], rings, i, maps)
        keep[ids[28:252]] = False
        paint.append(rows)
        tiles.append(tile)
        rng = Random(720048 + t)
        first = len(mb._verts)
        for j, (parent, k, x, y, z) in enumerate(_ARMS[t]):
            shoots += _arm(mb, arms[parent][k], x * _X + y * _Y + z * _Z, rng, j)
        buds += _buds(mb, t, stub, arms)
        if not _clear(mb._verts[first:]):
            raise ValueError(f"Occupied Hongda clearance at {t}")
        _fringe(mb, t, rng)
    if (
        mb.triangle_count > 15600
        or shoots < 39
        or any(mats[m].get("masked") for m in mb.materials_used)
    ):
        raise ValueError("Unexpected Hongda twig budget")
    groups[_OLD] = groups[_OLD][keep]
    groups[_COAT] = np.concatenate(paint)
    rgb, normal, rough = (np.concatenate(a, axis=1) for a in zip(*tiles))
    mats[_COAT] = dict(
        mats[_OLD],
        texture_id=_write(scene, root, _COAT + "_base", rgb, True),
        normal_texture_id=_write(scene, root, _COAT + "_nrm", normal),
        roughness_texture_id=_write(scene, root, _COAT + "_rough", rough),
    )
    path = "meshes/R72_Avenue.obj"
    if grove._write(root / path, _SOURCE, fields, groups) != count:
        raise ValueError("Changed the Hongda trunk face count")
    spec.update(obj_path=path, materials=list(groups))
    path = f"meshes/{_WOOD}.obj"
    mb.export_obj(root / path)
    scene["custom_meshes"].append(
        dict(spec, id=_WOOD, obj_path=path, materials=mb.materials_used)
    )
    actor = next(a for a in scene["vegetation"] if a["mesh_id"] == _SOURCE)
    scene["vegetation"].append(
        dict(actor, id=_WOOD, mesh_id=_WOOD, tags=["winter_wood"])
    )
    scene["r09_import_normals"].append(_WOOD)
    scene["nanite_meshes"].append(_WOOD)
    scene.setdefault("r72_meshes", []).extend((_SOURCE, _WOOD))
    scene["r72_curbtree"] = dict(
        estimated=True,
        trees=2,
        chainage_m=list(_ARMS),
        repainted=len(groups[_COAT]),
        arms=sum(map(len, _ARMS.values())),
        shoots=shoots,
        spur_fans=buds,
        triangles=mb.triangle_count,
    )
    cam = next(c for c in scene["cameras"] if c["id"] == "NorthRoad")
    scene["cameras"].append(
        dict(
            cam,
            id="CurbTree",
            position_en_m=[*road._xy(-96.55, 11.52), 0.0],
            height_above_surface_m=1.781,
            bearing_deg=132.42,
            pitch_deg=11.22,
            hfov_deg=74.0,
            description="Hongda footway, winter crown and weathered trunk beside the streetlight",
        )
    )
