"""Replace the four conspicuous fan-shaped firs behind the Hongda works.

R28 planted them as distant trees. Their lower trunks remain untouched and
new boughs follow the two existing stem axes. The silhouette and winter species
are estimates. The station-side trees do not need to be pruned for this view.
"""

from collections import Counter
from math import cos, sin, tau
from pathlib import Path
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r28_industrial as yard
from . import a1_r41_needles as pine
from . import a1_r54_clump as cypress
from .a1_r06_greenery import _point
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal
from .a1_r13_mall import _retain

_WOOD = "R65_YardTimber"
_TIP = "R65_YardUpper"
# R28 sequence and R32 spatial split. Several fragments were as small as
# one triangle, so selection must be checked over the union of seven cells.
_GROUPS = {
    0: ("R32_Grove_0_05", "R28_YardTrees"),
    2: ("R32_Grove_0_07", _TIP),
    4: ("R32_Grove_0_09", "R32_Grove_0_03"),
    5: ("R32_Grove_0_10", "R32_Grove_0_04"),
}
_PLOTS = ((194.0, 43.8), (193.7, 54.8), (194.6, 64.5), (194.0, 88.3), (193.5, 99.2), (194.0, 110.8))


def _signature(mb):
    verts = [None] + [f"v {x * 100:.3f} {y * 100:.3f} {z * 100:.3f}" for x, y, z in mb._verts]
    return Counter(
        (key, *(verts[i] for i, _, _ in t)) for key, faces in mb._faces_by_mat.items() for t in faces
    )


def _mix(p, q, t):
    return tuple(a + (b - a) * t for a, b in zip(p, q))


def _ring(mb, corner):
    # Lower ring on the old five-sided upper leader. Average its five
    # distinct radii instead of using the nominal plot centre.
    faces = mb._faces_by_mat["tree_bark"][-10::2]
    ends = [mb._verts[f[corner][0] - 1] for f in faces]
    return tuple(sum(p) / len(ends) for p in zip(*ends))


def _canopy(wood, lower, upper, key, stem, radius):
    """Unbalanced whorls and off-axis tips, joined at real wooden forks."""
    rng = Random(650071 + key)
    u = rng.uniform
    low, high = _ring(stem, 0), _ring(stem, 2)
    phase = u(0.0, tau)
    upright = key in (2, 4)
    tiers = {0: 33, 2: 43, 4: 37, 5: 30}[key]
    palette = (1, 2, 3, 3, 4, 5) if upright else (0, 2, 2, 3, 4)
    size = {0: 1.334, 2: 1.281, 4: 1.287, 5: 1.317}[key]
    heart = Random(key * 2471 + 360)

    def tips(mb, p, az, pitch, length, count):
        for k in range(count):
            yaw = az + (k - (count - 1) * 0.5) * 0.867 + u(-0.29, 0.27)
            slope = pitch + u(-0.234, 0.246) + (0.27 if k == 1 else 0.0)
            slot = rng.choice(palette)
            pine._sprig(mb, rng, p, yaw, slope, length * u(0.804, 1.163), slot, (-1) ** (k + key))

    for j in range(tiers):
        # An open sector between mature boughs on the leeward side.
        t = (j + u(0.31, 0.71)) / tiers
        az = phase + j * 2.39996 + u(-0.384, 0.307)
        if 0.14 < t < 0.84 and cos(az - phase - 0.34) > 0.79 and rng.random() < 0.49:
            continue
        leaves = lower if t < 0.51 else upper
        origin = _mix(low, high, t)
        shape = (1.0 - 0.71 * t**1.4) if upright else (0.89 + 0.198 * sin(3.7 * t) - 0.49 * t * t)
        reach = radius * shape * (0.93 + 0.133 * cos(az - phase)) * u(0.556, 0.853)
        droop = u(-0.391, -0.11) if t < 0.64 else u(-0.12, 0.09)
        roll = u(-0.378, 0.364)
        elbow = _shift(origin, az + roll, reach * 0.453, droop)
        end = _shift(elbow, az, reach * 0.547, 0.22 * t + u(-0.113, 0.189))
        _wood(wood, [origin, elbow, end], [0.043 - 0.019 * t, 0.023, 0.007], 4, rng.random())
        lift = (0.38 if upright else 0.107) + 0.394 * t
        scale = size * (1.0 - 0.268 * t) * u(0.855, 1.058)
        tips(leaves, elbow, az, lift + 0.24, scale * 0.87, 2)
        for side in (-1, 1):
            v = u(0.08, 0.82)
            root = _mix(elbow, end, v)
            turn = az + side * u(0.677, 1.304)
            fork = _shift(root, turn, u(0.224, 0.506) * shape, u(-0.074, 0.185))
            _terminal(wood, root, fork, 0.014)
            tips(leaves, fork, turn, lift, scale, 2 + (j + side) % 3 // 2)
        tips(leaves, end, az + roll * 0.51, lift + u(-0.21, 0.15), scale, 3)
        # Upward sprays on a few inner forks interrupt the empty central
        # axis without closing the bright gaps between outer branches.
        if not upright or j % 3 == 1:
            anchor = _mix(origin, elbow, heart.uniform(0.23, 0.63))
            for side in (-1, 1):
                pine._sprig(
                    leaves,
                    heart,
                    anchor,
                    az + side * 0.73,
                    heart.uniform(0.76, 1.256),
                    scale * heart.uniform(0.816, 1.175),
                    heart.choice(palette),
                    side,
                )
    for j, t in enumerate((0.887, 0.948, 1.0)):
        tips(upper, _mix(low, high, t), phase + j * 2.406, 1.061, 0.856 * size, 4)
    if upright:
        # Same 4x2 atlas layout. The taller two have narrower dark scales.
        for mb in (lower, upper):
            mb._faces_by_mat[cypress._FAN] = mb._faces_by_mat.pop(pine._NEEDLES)


def finish_treeoutline(scene, folder):
    if scene.get("r65_treeoutline") or not scene.get("r64_intersectiontrees"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _TIP in specs or _WOOD in specs or any(c["id"] == "SignGap" for c in scene["cameras"]):
        raise ValueError("Occupied R65 tree identifiers")
    wood = MeshBuilder(_WOOD)
    cells = {uid: MeshBuilder(uid) for pair in _GROUPS.values() for uid in pair}
    expected = Counter()
    rng = Random(28251)
    for key, (s, r) in enumerate(_PLOTS):
        h, radius = rng.uniform(8.83, 14.2), rng.uniform(2.43, 3.31)
        if key not in _GROUPS:
            continue
        stem = MeshBuilder()
        yard.far_tree(stem, *_point(s, r), 0.12, h, radius)
        expected.update(_signature(stem))
        lower, upper = _GROUPS[key]
        _canopy(wood, cells[lower], cells[upper], key, stem, radius)
    # Check every old face and recover the original trunks from disk with
    # their UVs and normals. The small, formerly isolated leaf fragments
    # become the upper canopy cells. No duplicate or empty actor survives.
    for uid in cells:
        if uid == _TIP:
            continue
        text = (root / specs[uid]["obj_path"]).read_text("utf8")
        m = MeshBuilder()
        _retain(m, text, Counter())
        actual = _signature(m)
        if actual - expected:
            raise ValueError("Unexpected neighbouring geometry on " + uid)
        expected.subtract(actual)
        foliage = Counter({k: n for k, n in actual.items() if k[0].startswith("bj_leaf_masked_")})
        _retain(wood, text, foliage)
    if any(expected.values()):
        raise ValueError("Incomplete R28 fir signature")
    leaf_faces = sum(m.triangle_count for m in cells.values())
    if leaf_faces > 6900 or wood.triangle_count > 3800:
        raise ValueError("Hongda foliage exceeded budget")
    actor = next(a for a in scene["vegetation"] if a["id"] == yard._TREES)
    for mb in (*cells.values(), wood):
        uid = mb.name
        slots = mb.materials_used
        if not slots or any(
            bool(scene["materials"][k].get("masked")) != (mb is not wood) for k in slots
        ):
            raise ValueError("Inconsistent R65 bark and foliage slots")
        if uid not in specs:
            specs[uid] = dict(id=uid, category="vegetation", source="generated")
            scene["custom_meshes"].append(specs[uid])
            scene["vegetation"].append(dict(actor, id=uid, mesh_id=uid, material=slots[0]))
            scene["r09_import_normals"].append(uid)
            if mb is wood:
                scene["nanite_meshes"].append(uid)
        path = f"meshes/{uid}_r65.obj"
        mb.export_obj(root / path)
        specs[uid].update(obj_path=path, materials=slots)
        scene.setdefault("r65_meshes", []).append(uid)
    # The north footway runs from r=-19.60 to -14.32, alongside the
    # existing tactile band. Keep an eye height of 1.61 m over the paving.
    view = next(c for c in scene["cameras"] if c["id"] == "StreetFront")
    scene["cameras"].append(
        dict(
            view,
            id="SignGap",
            position_en_m=[*_point(100.54, -18.38), 0.0],
            bearing_deg=115.24,
            height_above_surface_m=1.77,
            pitch_deg=3.71,
            hfov_deg=52.8,
            description="Station lettering from the north sidewalk, west of the tree at chainage 108",
        )
    )
    scene["r65_treeoutline"] = dict(
        estimated=True,
        trees=4,
        wood=wood.triangle_count,
        foliage=leaf_faces,
        retained_stems=4,
        walk_s_m=[98.35, 102.45],
        walk_r_m=-18.38,
    )
