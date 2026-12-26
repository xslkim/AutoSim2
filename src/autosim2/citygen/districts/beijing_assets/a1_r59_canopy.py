"""Tighten shadow bounds at the retail court without changing any leaf.

R57's highest non-Nanite page-overlap warnings came from two long planting
runs, the cedars on the return and the high cards of three forecourt trees.
Keep the cutout materials, shadows and actor transforms. A small fixed split
budget limits the primitive count. All positions are in ENU metres.
"""

from math import cos, radians, sin
from pathlib import Path

import numpy as np

from .a1_r06_greenery import _point
from .a1_r27_grove import _read, _write
from .roads_streetscape import RJ_BRG

# Counts per source material. Separate the understorey from the top of
# the cedars so neither inherits the other material's culling volume.
_BUDGET = {
    "R27_Foliage_0_07": {"r48_spindle": 3},
    "R27_Foliage_0_20": {"r25_spindle": 3, "r25_needles": 5},
    "R44_R43_CourtTree_2_Leaf_01": {"r22_thin_twigs": 3},
    "R44_R43_CourtTree_3_Leaf_04": {"r22_thin_twigs": 3},
    "R44_R43_CourtTree_0_Leaf_01": {"r22_thin_twigs": 3},
    "R27_Foliage_0_03": {"r25_spindle": 3},
}


def _charts(fields, tri):
    """The OBJ uses separate indices, even at the fold of a single spray.

    Reconnect equal position/UV pairs only for the partition. The actual
    vertex, UV and normal strings are copied verbatim by the OBJ writer.
    """
    seen = {}
    parent = list(range(len(tri)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, face in enumerate(tri.tolist()):
        for vi, ti, _ in face:
            j = seen.setdefault((fields[0][vi], fields[1][ti]), i)
            if j != i:
                parent[find(j)] = find(i)
    return np.unique([find(i) for i in range(len(tri))], return_inverse=True)[1].ravel()


def _axes(lighting):
    a, b = radians(lighting["sun_azimuth_deg"]), radians(lighting["sun_elevation_deg"])
    sun = np.array([[cos(a), -sin(a), 0.0], [-sin(a) * sin(b), -cos(a) * sin(b), cos(b)]])
    road = radians(RJ_BRG)
    cuts = np.vstack((np.eye(3), sun, [[sin(road), cos(road), 0.0], [cos(road), -sin(road), 0.0]]))
    return cuts, abs(sun).T


def _groups(fields, points, tri, count, cuts, light):
    """Optimise projected bounding boxes with a short lookahead.

    This heuristic ranks candidates by peak, mean and triangle-weighted
    area. UE's actual page count also depends on camera and clipmap level.
    """
    chart = _charts(fields, tri)
    mass = np.bincount(chart)
    if len(mass) < count:
        raise ValueError("Insufficient independent leaf charts")
    corners = points[tri[:, :, 0]]
    low = np.full((len(mass), 3), np.inf)
    high = -low.copy()
    np.minimum.at(low, chart, corners.min(axis=1))
    np.maximum.at(high, chart, corners.max(axis=1))

    def cost(span):
        # Conservative sun-plane rectangle with a border allowance. Include
        # surface area to discourage thin slabs facing other light angles.
        sun = np.prod(span @ light + 0.25, axis=-1)
        x, y, z = np.moveaxis(span, -1, 0)
        return 0.68 * sun + 0.16 * (x * y + x * z + y * z)

    def partition(ids, k):
        if k == 1:
            return [ids]
        ids = np.sort(ids)
        projected = (low[ids] + high[ids]) @ cuts.T
        order = ids[np.argsort(projected, axis=0, kind="stable").T]
        lo, hi = low[order], high[order]
        # Prefix and suffix bounds evaluate every gap without cutting cards.
        left = (np.maximum.accumulate(hi, axis=1) - np.minimum.accumulate(lo, axis=1))[:, :-1]
        right = (
            np.maximum.accumulate(hi[:, ::-1], axis=1) - np.minimum.accumulate(lo[:, ::-1], axis=1)
        )[:, -2::-1]
        a, b = cost(left), cost(right)
        fraction = np.cumsum(mass[order], axis=1)[:, :-1] / mass[ids].sum()
        candidates = []
        for n in range(1, k):
            m = k - n
            # Peak draw, sum of bounds and triangle-weighted area. Penalise
            # oversized children and avoid making tiny outlier-only batches.
            score = (
                0.39 * np.maximum(a / n, b / m)
                + 0.27 * (a + b) / k
                + 0.34 * (fraction * a / n + (1.0 - fraction) * b / m)
            )
            score += 6.0 * (
                np.maximum(0.0, left.max(-1) - 5.3 * n**0.46) ** 2
                + np.maximum(0.0, right.max(-1) - 5.3 * m**0.46) ** 2
            )
            score[(fraction < 0.42 * n / k) | (fraction > 1.0 - 0.42 * m / k)] = np.inf
            score[:, : n - 1] = np.inf
            score[:, len(ids) - m :] = np.inf
            for i, j in enumerate(score.argmin(axis=1)):
                if np.isfinite(score[i, j]):
                    candidates.append((score[i, j], n, i, j + 1))

        best, answer = np.inf, None
        for _, n, i, j in sorted(candidates)[: 5 if k > 2 else 1]:
            children = partition(order[i, :j], n) + partition(order[i, j:], k - n)
            spans = np.array([high[t].max(0) - low[t].min(0) for t in children])
            areas = cost(spans)
            weight = [mass[t].sum() for t in children]
            score = 0.39 * areas.max() + 0.27 * areas.mean() + 0.34 * np.average(areas, weights=weight)
            score += 6.0 * max(0.0, spans.max() - 5.3) ** 2
            if score < best:
                best, answer = score, children
        if answer is None:
            raise ValueError("Insufficient independent leaf charts")
        return answer

    cells = partition(np.arange(len(mass)), count)
    owner = np.full(len(mass), -1)
    for i, cell in enumerate(cells):
        owner[cell] = i
    if np.any(owner < 0) or sum(map(len, cells)) != len(mass):
        raise ValueError("Invalid leaf chart partition")
    for i in range(count):
        yield tri[owner[chart] == i]


def finish_canopy(scene, folder):
    if scene.get("r59_canopy") or not scene.get("r56_shelterbelt"):
        return
    root = Path(folder)
    by_id = {spec["id"]: spec for spec in scene["custom_meshes"]}
    cuts, light = _axes(scene["lighting"])
    records = {}
    for mid, budget in _BUDGET.items():
        spec = by_id[mid]
        (actor,) = [a for a in scene["vegetation"] if a.get("mesh_id") == mid]
        if (
            mid in scene["nanite_meshes"]
            or mid not in scene["r09_import_normals"]
            or not actor["cast_shadow"]
            or actor.get("material_overrides")
            or any(not scene["materials"][key].get("masked") for key in budget)
        ):
            raise ValueError("Unexpected leaf settings: " + mid)
        fields, _, groups = _read(root / spec["obj_path"])
        if set(groups) != set(budget):
            raise ValueError("Unexpected leaf materials: " + mid)
        points = np.asarray([v[2:].split() for v in fields[0]], dtype=float) * 0.01
        original = sum(map(len, groups.values()))
        cells = [
            {key: g}
            for key, n in budget.items()
            for g in _groups(fields, points, groups[key], n, cuts, light)
        ]
        names = []
        total = 0
        largest = 0.0
        for i, cell in enumerate(cells):
            name = f"R59_{mid}_{i:02d}" if i else mid
            names.append(name)
            path = f"meshes/{name}_r59_cards.obj"
            total += _write(root / path, name, fields, cell)
            mat, tri = next(iter(cell.items()))
            size = np.ptp(points[tri[:, :, 0]], axis=(0, 1))
            largest = max(largest, float(size.max()))
            if not i:
                spec.update(obj_path=path, materials=[mat])
                actor["material"] = mat
            else:
                scene["custom_meshes"].append(dict(spec, id=name, obj_path=path, materials=[mat]))
                scene["vegetation"].append(dict(actor, id=name, mesh_id=name, material=mat))
                scene["r09_import_normals"].append(name)
            scene.setdefault("r59_meshes", []).append(name)
        if total != original:
            raise ValueError("Lost leaf triangles: " + mid)
        records[mid] = dict(names=names, triangles=total, largest_span_m=round(largest, 3))
    scene["r59_canopy"] = records
    cam = next(c for c in scene["cameras"] if c["id"] == "MallPlaneTree")
    scene["cameras"].append(
        dict(
            cam,
            id="CanopyCheck",
            position_en_m=[*_point(40.47, 38.66), 0.0],
            height_above_surface_m=1.795,
            bearing_deg=302.5,
            pitch_deg=30.86,
            hfov_deg=84.2,
            description="Backlit winter leaf clusters on the forecourt above the pickup bays",
        )
    )
