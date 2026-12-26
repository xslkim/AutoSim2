"""Winter foliage and fabric on the recessed retail forecourt.

S06/S07 resolve the street-side windbreaks and a low planted silhouette.
Plant species, shoots and pruning are estimates. Reuse the existing leaf
atlas, all 32 R58 root locations and the original planting boundaries.
"""

from math import atan2, cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r48_planters as wraps
from . import a1_r58_plazaedge as edge
from . import a1_r60_hedgerow as privet
from .a1_r06_greenery import _point
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal
from .a1_r17_evergreen import _tussock
from .a1_r21_street_trees import _leaf
from .a1_r27_grove import _read
from .a1_r31_rails import _AXES
from .a1_r62_privetbank import _LEAF
from .roads_streetscape import RJ_ORIGIN

_BROWN = "r69_court_bronze"
_OLD = tuple(edge._ID + "_Shrubs_" + str(i) for i in range(2))
_BED = "R69_CourtWood"
_FRONT = "R69_Windward"


def _windward(root, specs):
    """The roughness-mapped PBR master is single-sided in the renderer.

    R48's inner surface faces the shops. Add its outward skin 3 mm toward
    the street. Keep the original charts, bow, folds, curb gaps and seams.
    """
    lining = MeshBuilder(_FRONT)
    counts = {}
    for mid in wraps._RUNS:
        fields, sr, groups = _read(root / specs[mid]["obj_path"])
        cells = groups[wraps._CLOTH]
        n = np.asarray([fields[2][j][3:].split() for j in cells[:, 0, 2]], float)
        front = cells[n[:, :2] @ _AXES[:, 1] > 0.9]
        counts[mid] = len(front)
        for tri in front:
            xyz, uv = [], []
            for i, j, _ in tri[::-1]:
                s, r = sr[i]
                z = float(fields[0][i].rsplit(" ", 1)[1]) * 0.01
                xyz.append((*_point(s, r - 0.003), z))
                uv.append(tuple(map(float, fields[1][j][3:].split())))
            lining.add_triangle(*xyz, wraps._CLOTH, uvs=uv)
    if (
        list(counts.values()) != [706, 48, 120, 120, 48]
        or lining.triangle_count != 1042
    ):
        raise ValueError("R48 windbreak spans changed")
    return lining


def _crowns(root, specs):
    """Recover six forks per stool from the R58 triangular stem sections."""
    for mid, count in zip(_OLD, (12, 20)):
        fields, _, groups = _read(root / specs[mid]["obj_path"])
        if (
            len(groups[wraps._LEAF]) != count * 96
            or len(groups["r09_bark"]) != count * 36
        ):
            raise ValueError("Unexpected R58 root layout")
        v = np.asarray([q[2:].split() for q in fields[0]], float) * 0.01
        rings = v[groups["r09_bark"][::2, :, 0]].reshape(count, 6, 3, 3, 3)
        roots = rings[:, :, :, 0].mean(2)
        ends = rings[:, :, :, 2].mean(2)
        if (
            np.max(np.ptp(roots, axis=1)) > 0.00002
            or np.max(abs(roots[:, :, 2] - 0.433)) > 0.00002
        ):
            raise ValueError("R58 stems no longer share the same foot")
        yield from zip(roots.mean(1), ends)


def _shape(mesh, start, s, r, masked):
    """Fit a complete shrub to the soil, never crop individual leaf cards.

    Both meshes use the same continuous map. The plinth extends between
    s=15.68 and 17.04, so even the tips miss the directory at either end.
    """
    p = np.asarray(mesh._verts[start:])
    sr = (p[:, :2] - RJ_ORIGIN) @ _AXES
    left, right = (15.04, 15.60) if s < edge._SIGN else (17.12, 22.40)
    for col, center, lo, hi in ((0, s, left, right), (1, r, 27.81, 29.23)):
        d = sr[:, col] - center
        limit = np.where(d > 0, hi - center, center - lo)
        # Leave the basal axis and first third of each branch unchanged.
        over = np.maximum(0.0, (abs(d) / limit - 0.36) / 0.64)
        sr[:, col] += np.sign(d) * limit * 0.64 * (np.tanh(over) - over)
    p[:, :2] = sr @ _AXES.T + RJ_ORIGIN
    mesh._verts[start:] = p.tolist()
    # MeshBuilder allocates one normal per triangle in generation order.
    tri = p.reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    if masked:
        # Follow the actual fold. Keep the diffuse field facing partly up,
        # without flipping the outward orientation on rolled tips.
        sky = np.array([0.0, 0.0, 1.0])
        n = 0.52 * n + sky - np.minimum(n[:, 2:], 0.0) * n
        n /= np.linalg.norm(n, axis=1, keepdims=True)
    if not np.isfinite(n).all() or len(mesh._normals) != len(mesh._verts) // 3:
        raise ValueError("Invalid R69 shrub chart")
    mesh._normals[start // 3 :] = n.tolist()


def _shrub(wood, leaves, rng, foot, forks):
    u = rng.uniform
    s, r = (foot[:2] - RJ_ORIGIN) @ _AXES
    rear = r > edge._R
    limit = 1.129 if rear else 0.964
    limit += 0.085 * sin(s * 3.14) + 0.066 * cos(5.3 * s + 2.18 * r) + u(-0.055, 0.073)
    if s < 17.54:
        limit -= 0.071
    warm = (17.5 < s < 18.32 and not rear) or (20.6 < s < 21.28 and rear)
    first = len(wood._verts), len(leaves._verts)
    for j, knot in enumerate(forks):
        a = atan2(knot[1] - foot[1], knot[0] - foot[0])
        elbow = _shift(knot, a + u(-0.62, 0.62), u(0.034, 0.087), u(0.045, 0.116))
        _wood(wood, [foot, knot, elbow], [0.012, 0.0051, 0.0031], 3, rng.random())
        # Stagger the old, inward-facing leaves, the taller peripheral
        # fans and the smaller tips that break the top of the canopy.
        for jx, delta in enumerate((-0.83, 0.37, 1.78)):
            origin = knot if jx == 0 else elbow
            top = max(0.13, limit - origin[2])
            rise = top * (u(0.61, 0.82) if not jx else u(0.79, 1.16))
            span = u(0.113, 0.243) + 0.17 * rise
            yaw = a + delta + u(-0.57, 0.39)
            privet._spray(
                leaves,
                rng,
                origin,
                yaw,
                rise,
                u(0.107, 0.201),
                span,
                rng.randrange(7),
                True,
            )
            group = leaves._faces_by_mat[privet._LEAF]
            if (warm and rng.random() < 0.72) or (not jx and rng.random() < 0.36):
                leaves._faces_by_mat.setdefault(_BROWN, []).extend(group[-8:])
                del group[-8:]
        if j % 3 == 0 or (rear and rng.random() < 0.23):
            # A few bare forks extend beyond the clippings. Short spurs
            # and curled dry leaves are actual tapered geometry.
            tip = _shift(
                elbow,
                a + 0.56,
                u(0.031, 0.13),
                max(0.09, limit - elbow[2] + u(-0.11, 0.112)),
            )
            _wood(wood, [elbow, tip], [0.0041, 0.0026], 3, rng.random())
            for d in (-1.0, 1.0):
                end = _shift(tip, a + d * 1.18, u(0.041, 0.081), u(0.039, 0.093))
                _terminal(wood, tip, end, 0.0027)
                if rng.random() < 0.47:
                    _leaf(wood, rng, end, a + d, u(0.037, 0.066), True)
    # Lateral shoots follow the soil edge below the older stools. Leave
    # some legs exposed where the grasses emerge or the directory begins.
    if not rear and 17.55 < s < 22.1:
        basal = Random(round(10000 * s))
        forward = atan2(-_AXES[1, 1], -_AXES[0, 1])
        for side in (-1, 1):
            yaw = forward + side * basal.uniform(0.46, 1.34)
            joint = _shift(
                foot, yaw, basal.uniform(0.088, 0.147), basal.uniform(0.043, 0.085)
            )
            _wood(wood, [foot, joint], [0.008, 0.0039], 3, basal.random())
            for turn in (-0.63, 0.53):
                privet._spray(
                    leaves,
                    basal,
                    joint,
                    yaw + turn,
                    basal.uniform(0.162, 0.254),
                    basal.uniform(0.083, 0.166),
                    basal.uniform(0.139, 0.222),
                    basal.randrange(7),
                    True,
                )
    _shape(wood, first[0], s, r, False)
    _shape(leaves, first[1], s, r, True)


def _floor(wood, rng):
    """Soil lies 147 mm below the lip. Keep the flush paths entirely bare."""
    u = rng.uniform
    for x, y in (
        (15.32, 28.3),
        (17.51, 28.05),
        (18.31, 28.97),
        (19.33, 28.09),
        (19.71, 28.47),
        (20.28, 28.54),
        (21.41, 28.94),
        (22.11, 28.13),
    ):
        for j in range(3):
            p = (*_point(x + u(-0.071, 0.071), y + u(-0.054, 0.054)), 0.435)
            _tussock(wood, rng, p, u(0.223, 0.367))
    # Small wind pockets trapped at the inner edge and on a few coping
    # stones. Keep each folded leaf in contact with the correct surface.
    litter = 0
    for i in range(15):
        s = rng.choice((15.28, 17.56, 18.83, 19.28, 20.57, 21.73, 22.13))
        r = edge._R + rng.choice((-0.59, -0.55, 0.60, 0.28))
        for _ in range(rng.randrange(6, 13)):
            x, y = s + u(-0.125, 0.125), r + u(-0.04, 0.04)
            _leaf(
                wood, rng, (*_point(x, y), 0.439), u(0.0, tau), u(0.036, 0.089), False
            )
            litter += 1
    for i in (0, 2, 4, 6):
        x = edge._A + 0.1965 + (i + 0.43) * (edge._B - edge._A - 0.393) / 7
        for _ in range(rng.randint(2, 5)):
            p = (*_point(x + u(-0.17, 0.17), edge._R - 0.841 + u(-0.021, 0.021)), 0.586)
            _leaf(wood, rng, p, u(0.0, tau), u(0.035, 0.063), False)
            litter += 1
    return litter


def _publish(scene, root, specs, mb, solid):
    mid = mb.name
    slots = mb.materials_used
    if not mb.triangle_count or set(slots) - scene["materials"].keys():
        raise ValueError("Missing court materials on " + mid)
    if any(bool(scene["materials"][k].get("masked")) == solid for k in slots):
        raise ValueError("Mixed shadow treatment on " + mid)
    if mid not in _OLD and mid in specs:
        raise ValueError("Unexpected court mesh " + mid)
    path = f"meshes/{mid}_r69.obj"
    mb.export_obj(root / path)
    source = next(a for a in scene["vegetation"] if a["id"] == _OLD[0])
    if mid in _OLD:
        actor = next(a for a in scene["vegetation"] if a["id"] == mid)
        specs[mid].update(obj_path=path, materials=slots)
        actor["material"] = slots[0]
    else:
        scene["custom_meshes"].append(
            dict(specs[_OLD[0]], id=mid, obj_path=path, materials=slots)
        )
        scene["vegetation"].append(
            dict(source, id=mid, mesh_id=mid, material=slots[0], tags=["R69", "Mall"])
        )
        scene["r09_import_normals"].append(mid)
    if solid:
        scene["nanite_meshes"].append(mid)
    scene.setdefault("r69_meshes", []).append(mid)
    sr = (np.asarray(mb._verts)[:, :2] - RJ_ORIGIN) @ _AXES
    return dict(
        triangles=mb.triangle_count, extent_sr_m=np.ptp(sr, axis=0).round(4).tolist()
    )


def finish_courtwinter(scene, folder):
    if scene.get("r69_courtwinter") or not scene.get("r68_singlehead"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if any(c["id"] == "CourtWinter" for c in scene["cameras"]):
        raise ValueError("Duplicate court camera")
    scene["materials"][_BROWN] = dict(
        scene["materials"][_LEAF],
        texture_tint_linear=[1.49, 0.722, 0.443],
        roughness=0.889,
    )
    rng = Random(690813)
    cloth = _windward(root, specs)
    wood = MeshBuilder(_BED)
    leaves = [
        MeshBuilder(mid)
        for mid in (*_OLD, *(f"R69_CourtTips_{i}" for i in range(2, 6)))
    ]
    bases = list(_crowns(root, specs))
    for foot, forks in bases:
        x = (foot[:2] - RJ_ORIGIN) @ _AXES[:, 0]
        cell = np.searchsorted([16.36, 18.31, 19.32, 20.22, 21.24], x)
        _shrub(wood, leaves[cell], rng, foot, forks)
    litter = _floor(wood, rng)
    report = {}
    for mb in (cloth, wood, *leaves):
        solid = mb in (wood, cloth)
        if not solid:
            mb._faces_by_mat[_LEAF] = mb._faces_by_mat.pop(privet._LEAF)
        info = _publish(scene, root, specs, mb, solid)
        if not solid and max(info["extent_sr_m"]) > 1.72:
            raise ValueError("Oversized court leaf cell")
        report[mb.name] = info
    scene["r69_courtwinter"] = dict(
        estimated=True,
        roots=len(bases),
        dry_leaves=litter,
        masked_cells=len(leaves),
        windward_mm=3,
        meshes=report,
    )
    ref = next(c for c in scene["cameras"] if c["id"] == "PlazaEdge")
    scene["cameras"].append(
        dict(
            ref,
            id="CourtWinter",
            position_en_m=[*_point(17.94, 24.91), 0.0],
            height_above_surface_m=1.625,
            bearing_deg=151.35,
            pitch_deg=-5.6,
            hfov_deg=81.9,
            focus_id=edge._ID,
            description="Tapered winter shoots below the lobby directory",
        )
    )
