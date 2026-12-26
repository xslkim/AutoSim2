"""The A1 garden between the southwest end of the steps and the parking aisle.

A single existing R22 stone pocket. The grouped dark evergreens, bare crowns
and muted ground follow P04a, S02 and S09. Species, sizes and planting details
are scenic estimates. All surface maps are procedural or existing R41 assets.
"""

from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r22_plants as garden
from . import a1_r41_needles as pine
from .a1_r06_greenery import _point
from .a1_r06_surfaces import _field
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal
from .a1_r21_street_trees import _leaf
from .a1_r25_verge import _surface
from .a1_r27_grove import _read, _write
from .a1_r34_bark import _combine
from .a1_r44_docks import _signatures

_INDEX = 5
_BED = garden._BEDS[_INDEX]
_STONE = garden._ID
_GREEN = "R27_Foliage_1_05"
_SOIL = "r52_bed_loam"
_BRONZE = "r52_bed_bronze"
_REED = "r52_bed_stem"
_MULCH = "r52_bed_mulch"
# Coordinates within the clipped bed. +x follows increasing r. The long
# face next to the station is at y=-1.14. Keep both ends open to circulation.
_CEDAR = (-1.24, 0.16)
_SAPLING = (0.67, 0.14)
# x, y and the reach of each separate group. Leave a hollow at the base
# of the taller stems and some exposed earth along the near kerb.
_BUSHES = (
    (-2.11, -0.03, 0.38),
    (-1.92, 0.37, 0.27),
    (-1.62, -0.38, 0.36),
    (-1.05, -0.45, 0.31),
    (-0.68, 0.53, 0.28),
    (-0.37, 0.34, 0.38),
    (-0.14, -0.31, 0.51),
    (0.19, -0.43, 0.34),
    (0.42, 0.52, 0.32),
    (1.02, 0.48, 0.36),
    (1.47, 0.22, 0.52),
    (1.72, -0.35, 0.43),
    (2.02, 0.38, 0.32),
    (2.23, -0.12, 0.32),
)


def _soil_height(x, y):
    """The eight original triangles form a shallow octagonal pyramid."""
    a, b = 0.5 * _BED.length - 0.118, 0.5 * _BED.width - 0.118
    diag = a + b - _BED.chamfer + 0.586 * 0.118
    u, v = abs(x), abs(y)
    f = np.maximum(np.maximum(u / a, v / b), (u + v) / diag)
    return garden._SOIL_Z + 0.018 * (1.0 - f)


def _base(x, y):
    return _BED.point(x, y, _soil_height(x, y) - 0.015)


def _materials(scene, root):
    """Mineral crumbs, damp shade under shrubs, and compacted earth by stone."""
    w, h = 1024, 512
    rng = np.random.default_rng(521570)
    x = ((np.arange(w, dtype="f")[None, :] + 0.5) / w - 0.5) * 6.0
    y = (0.5 - (np.arange(h, dtype="f")[:, None] + 0.5) / h) * 2.5
    grain = rng.standard_normal((h, w), dtype="f")
    gravel = _field(rng, w, h, 373, 186)
    clod = _field(rng, w, h, 87, 41)
    stain = _field(rng, w, h, 13, 8)
    needles = _field(rng, w, h, 180, 412)
    edge = np.clip((_soil_height(x, y) - 0.315) * -980.0 + 1.25, 0.0, 1.0)
    shade = np.zeros_like(stain)
    for a, b, scale in ((*_CEDAR, 0.51), (*_SAPLING, 0.31), *_BUSHES):
        d = ((x - a) ** 2 + (y - b) ** 2) / scale**2
        shade = np.maximum(shade, np.exp(-1.63 * d))
    damp = np.clip(
        0.29 + 0.31 * stain + 0.13 * clod + 0.45 * shade + 0.32 * edge, 0.0, 1.0
    )
    chips = np.maximum(0.0, gravel + 0.39 * grain - 1.31)
    debris = np.maximum(0.0, needles + 0.23 * grain - 1.24)
    value = (
        113.0
        + 10.0 * grain
        + 7.0 * gravel
        + 6.0 * clod
        + 4.0 * stain
        + 22.0 * chips
        - 34.0 * shade
        - 23.0 * edge
        - 19.0 * damp
    )
    rgb = np.stack(
        [
            value + 17.0 * debris,
            value - 14.0 + 10.0 * debris,
            value - 26.0 + 3.0 * debris,
        ],
        axis=2,
    )
    bump = 0.17 * grain + 0.21 * gravel + 0.39 * clod + 0.48 * chips + 0.18 * debris
    rough = 224.0 + 7.0 * grain - 42.0 * damp + 5.0 * gravel
    _surface(scene, root, _SOIL, rgb, bump, rough, 0.43)
    mats = scene["materials"]
    mats[_SOIL].update(specular=0.19)
    mats[_BRONZE] = dict(mats[pine._NEEDLES], texture_tint_linear=[1.31, 0.746, 0.438])
    mats[_REED] = dict(mats["r17_old_stem"], base_color=[0.504, 0.378, 0.224])
    mats[_MULCH] = dict(mats["r21_sienna"], base_color=[0.316, 0.233, 0.151])


def _previous():
    # Retire the old foliage, stems and litter exactly once. The stonework,
    # other beds, parking paint and neighbouring conifers stay in their cells.
    mb = MeshBuilder()
    garden._carpet(mb, Random(220000 + _INDEX), _BED, _INDEX)
    mb._faces_by_mat["r25_spindle"] = mb._faces_by_mat.pop("r17_winter_spray")
    rim = MeshBuilder()
    garden._rim(rim, _BED)
    rim._faces_by_mat = {garden._LOAM: rim._faces_by_mat[garden._LOAM]}
    return _signatures(mb) + _signatures(rim)


def _earth(mb):
    # Same points, winding and taper as R22. Each facet now samples one
    # continuous UV field, including the shade cast at the stem locations.
    a, b = 0.5 * _BED.length - 0.118, 0.5 * _BED.width - 0.118
    c = _BED.chamfer - 0.586 * 0.118
    perimeter = (
        (-a + c, b),
        (a - c, b),
        (a, b - c),
        (a, c - b),
        (a - c, -b),
        (c - a, -b),
        (-a, c - b),
        (-a, b - c),
    )
    for i, corner in enumerate(perimeter):
        pts = ((0.0, 0.0), perimeter[i - 1], corner)
        mb.add_triangle(
            *(_BED.point(x, y, _soil_height(x, y)) for x, y in pts),
            _SOIL,
            uvs=tuple((0.5 + x / 6.0, 0.5 + y / 2.5) for x, y in pts),
        )


def _shoot(wood, rng, base, az, pitch, span):
    """Tapered forks on the woody tips, with open spaces between the buds."""
    bank = rng.uniform(-1.29, 1.29)
    bend = rng.uniform(-0.14, 0.17)
    width = rng.uniform(0.32, 0.51) * span
    sign = rng.choice((-1, 1))
    reach = span * cos(pitch)
    rise = span * sin(pitch)
    mid = _shift(base, az + bank * 0.24, 0.52 * reach, 0.43 * rise)
    tip = _shift(mid, az + bend, 0.48 * reach, 0.57 * rise)
    _wood(wood, [base, mid, tip], [0.0039, 0.0031, 0.0021], 3, 0.31)
    for d in (-1, 1):
        yaw = az + sign * d * (0.98 + 0.4 * bank)
        origin = mid if d < 0 else tip
        end = _shift(
            origin, yaw, width * (0.82 + d * 0.19), span * (0.29 + 0.22 * bend)
        )
        _wood(wood, [origin, end], [0.0032, 0.0018], 3, 0.27)
        _terminal(
            wood, end, _shift(end, yaw + 0.83 * d, width * 0.49, span * 0.18), 0.0017
        )
    _terminal(wood, tip, _shift(tip, az - 0.52, width * 0.27, span * 0.258), 0.0023)


def _coppice(wood, rng):
    """A low deciduous multi-stem tree, with open forks and dormant shoots."""
    u = rng.uniform
    root = _base(*_SAPLING)
    leaders = (
        (
            (0.60, 0.12, 0.56),
            (0.43, 0.14, 1.23),
            (0.53, 0.04, 1.99),
            (0.35, 0.13, 2.61),
        ),
        (
            (0.72, 0.21, 0.52),
            (0.89, 0.28, 1.06),
            (1.15, 0.21, 1.61),
            (1.27, 0.38, 2.04),
        ),
        (
            (0.66, 0.06, 0.46),
            (0.79, -0.045, 0.93),
            (0.70, -0.24, 1.27),
            (0.78, -0.34, 1.69),
        ),
    )
    for i, parts in enumerate(leaders):
        axis = [root] + [_BED.point(x, y, z) for x, y, z in parts]
        factor = (1.0, 0.69, 0.53)[i]
        _wood(
            wood,
            axis,
            [r * factor for r in (0.053, 0.038, 0.025, 0.014, 0.0045)],
            8,
            rng.random(),
            True,
        )
        for j in range(11 - i):
            level = 1 + j % 3
            f = u(0.12, 0.95)
            # _wood inserts a curved ring between each pair of trunk nodes.
            # Seat lateral forks on that centreline, including the bent half.
            a, b = axis[level : level + 2]
            c, d = axis[level - 1], axis[min(level + 2, len(axis) - 1)]
            knot = tuple((9 * (y + z) - q - w) / 16 for q, y, z, w in zip(c, a, b, d))
            a, b, f = (a, knot, 2 * f) if f < 0.5 else (knot, b, 2 * f - 1.0)
            start = tuple(p + (q - p) * f for p, q in zip(a, b))
            yaw = j * 2.399 + 2.19 * i + u(-0.19, 0.27)
            run = u(0.163, 0.42) * factor**0.44
            high = u(0.227, 0.534)
            mid = _shift(start, yaw + 0.151, run * 0.54, 0.37 * high)
            fork = _shift(mid, yaw - 0.114, run * 0.46, 0.63 * high)
            _wood(
                wood,
                [start, mid, fork],
                [0.013 * factor, 0.0065 * factor, 0.003],
                4,
                rng.random(),
            )
            for d in (-1, 1):
                a = yaw + d * u(0.36, 1.27)
                end = _shift(fork, a, u(0.043, 0.147), u(0.095, 0.244))
                _wood(wood, [fork, end], [0.0051, 0.0037], 3, 0.43)
                _shoot(wood, rng, end, a, u(0.81, 1.44), u(0.167, 0.358))
                if rng.random() < 0.28:
                    for k in range(rng.randint(1, 4)):
                        _leaf(wood, rng, end, a + 2.399 * k, u(0.039, 0.072), True)
        _shoot(wood, rng, axis[-1], i * 2.398, 1.34, u(0.187, 0.32))
    # A few short root buttresses, tapering under the crowned soil.
    for j in range(5):
        a = j * 2.4
        start = (*root[:2], root[2] + 0.073)
        bend = _shift(start, a, u(0.041, 0.085), -0.042)
        end = _shift(bend, a + 0.284, u(0.066, 0.155), -0.032)
        _wood(wood, [start, bend, end], [0.026, 0.018, 0.004], 5, rng.random())


def _shrub(wood, leaves, rng, index, x, y, scale):
    """Lift the outer branches, keep the inner ones low and brown."""
    u = rng.uniform
    start = _base(x, y)
    phase = u(0.0, tau)
    bronze = index in (1, 4, 7, 9, 12)
    for j in range(7):
        a = phase + 2.4 * j + u(-0.31, 0.31)
        axis = _shift(start, a, scale * u(0.16, 0.37), scale * u(0.37, 0.719))
        tip = _shift(axis, a + 0.35, scale * u(0.127, 0.286), scale * u(0.067, 0.303))
        _wood(wood, [start, axis, tip], [0.009, 0.005, 0.002], 3, rng.random())
        for k in range(4):
            origin = axis if k == 0 else tip
            side = a + (k - 2) * 0.975 + u(-0.3, 0.3)
            size = scale * u(0.457, 0.868)
            pine._sprig(
                leaves,
                rng,
                origin,
                side,
                u(0.317, 1.295),
                size,
                6 + rng.randrange(2),
                (-1) ** (k + j),
            )
            if bronze or (k == 0 and rng.random() < 0.57):
                branch = leaves._faces_by_mat[pine._NEEDLES]
                leaves._faces_by_mat.setdefault(_BRONZE, []).extend(branch[-4:])
                del branch[-4:]


def _sedges(mb, rng):
    """Dry grasses curl outward rather than rising as a continuous hedge."""
    u = rng.uniform
    for x, y, scale in (
        (-2.28, 0.22, 0.23),
        (-1.93, -0.48, 0.19),
        (-0.72, -0.657, 0.27),
        (-0.28, 0.656, 0.26),
        (0.73, -0.45, 0.32),
        (1.15, -0.527, 0.235),
        (1.68, 0.575, 0.33),
        (2.18, -0.52, 0.214),
    ):
        for j in range(3):
            root = _base(x + u(-0.092, 0.096), y + u(-0.08, 0.074))
            garden._tussock(mb, rng, root, scale * u(0.65, 1.12))
            a = u(0.0, tau)
            bend = _shift(root, a, 0.067, scale * 0.86)
            tip = _shift(bend, a, u(0.04, 0.106), scale * u(0.33, 0.91))
            _wood(mb, [root, bend], [0.003, 0.0022], 3, 0.52)
            _terminal(mb, bend, tip, 0.0023)
            for k in range(6):
                jx = a + 2.4 * k
                p = _shift(tip, jx, 0.008, -0.017)
                end = _shift(p, jx, 0.019, 0.045)
                rim = _shift(p, jx + pi * 0.5, 0.005, 0.013)
                mb.add_triangle(tip, rim, end, _REED)


def _litter(mb, rng):
    """Folded, curled leaves trapped at the inner stone lip and on a few caps."""
    u = rng.uniform

    def leaf(x, y, z, angle, length):
        color = rng.choice((_MULCH, _MULCH, "r21_husk", "r21_copper", "r21_sienna"))
        width = length * u(0.181, 0.32)
        curl = u(0.047, 0.193) * length

        def p(t, v, elev):
            return _BED.point(
                x + length * t * cos(angle) - width * v * sin(angle),
                y + length * t * sin(angle) + width * v * cos(angle),
                z + elev,
            )

        base, mid, end = p(-0.5, 0.0, curl * 0.46), p(0.0, 0.0, 0.0), p(0.5, 0.0, curl)
        for side in (-1, 1):
            left = p(-0.228, side * 0.65, curl * 0.51)
            edge = p(0.071, side, curl * 0.72)
            mb.add_triangle(base, left, mid, color)
            mb.add_triangle(mid, left, edge, color)
            mb.add_triangle(mid, edge, end, color)

    # Irregular wind pockets with visible mineral ground in between.
    for x, y in (
        (-2.31, -0.26),
        (-1.16, -0.856),
        (-0.61, 0.52),
        (0.38, -0.81),
        (0.966, -0.75),
        (1.43, 0.682),
        (2.38, 0.21),
    ):
        for _ in range(rng.randint(11, 22)):
            a, b = x + rng.gauss(0.0, 0.17), y + rng.gauss(0.0, 0.089)
            z = _soil_height(a, b)
            if z > 0.3166:
                leaf(a, b, z + 0.00023, u(0.0, tau), u(0.039, 0.098))
    # The top chamfer leaves a 127 mm flat shelf. Avoid the mortar joints.
    for a in (-1.75, -1.57, -0.841, -0.051, 0.174, 1.06, 1.485, 1.63, 1.826):
        leaf(a, u(-1.081, -1.051), 0.3667, u(-0.61, 0.55), u(0.042, 0.072))


def _plant():
    wood, leaves = MeshBuilder(), MeshBuilder()
    _earth(wood)
    rng = Random(521148)
    x, y = _CEDAR
    pine._tree(wood, leaves, 520, _BED.s - y, _BED.r + x, _base(x, y)[2], 2.09, 0.71, 0)
    _coppice(wood, rng)
    for i, group in enumerate(_BUSHES):
        _shrub(wood, leaves, rng, i, *group)
    _sedges(wood, rng)
    _litter(wood, rng)
    # R41 bends normals upward on folded two-sided sprigs. On the undersides
    # keep that soft response within the hemisphere of the geometric normal.
    pts = np.asarray(leaves._verts)
    faces = np.concatenate(list(leaves._faces_by_mat.values())) - 1
    pos = pts[faces[:, :, 0]]
    n = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    for i, g in zip(faces[:, 0, 2], n):
        old = leaves._normals[i]
        dot = np.dot(g, old)
        if dot < 0.14:
            v = old + g * (0.18 - dot)
            leaves._normals[i] = tuple(v / np.linalg.norm(v))
    return wood, leaves


def finish_winterbed(scene, folder):
    """Retain the R27 shadow boundary and every unrelated planting triangle."""
    if scene.get("r52_winterbed") or not scene.get("r41_needles"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    (root / "textures").mkdir(exist_ok=True, parents=True)
    _materials(scene, root)
    remove = _previous()
    before = sum(remove.values())
    wood, leaves = _plant()
    if leaves.triangle_count > 4800 or wood.triangle_count > 9800:
        raise ValueError("R52 winter bed budget")
    for uid, addition in ((_STONE, wood), (_GREEN, leaves)):
        spec = specs[uid]
        # Retain the original six-decimal UV strings of the R48 textiles.
        # MeshBuilder's ordinary OBJ export would round them to five decimals.
        fields, _, groups = _read(root / spec["obj_path"])
        for mat, faces in list(groups.items()):
            keep = np.ones(len(faces), bool)
            for i, indices in enumerate(faces[:, :, 0]):
                sig = (mat, *(fields[0][v] for v in indices))
                if remove[sig]:
                    keep[i] = False
                    remove[sig] -= 1
            if keep.any():
                groups[mat] = faces[keep]
            else:
                del groups[mat]
        if uid == _GREEN and groups:
            raise ValueError("Unexpected planting left in the R27 leaf cell")
        _combine(addition, fields, groups)
        if set(groups) - scene["materials"].keys() or len(groups) > 60:
            raise ValueError("R52 winter bed materials")
        path = f"meshes/{uid}_r52_bed.obj"
        _write(root / path, uid, fields, groups)
        spec.update(obj_path=path, materials=list(groups))
        scene.setdefault("r52_meshes", []).append(uid)
    if any(remove.values()):
        raise ValueError("R52 garden source no longer matches")
    scene["r52_winterbed"] = dict(
        removed=before,
        wood=wood.triangle_count,
        masked=leaves.triangle_count,
        triangle_delta=wood.triangle_count + leaves.triangle_count - before,
        measured=False,
    )
    view = next(cam for cam in scene["cameras"] if cam["id"] == "StationCut")
    scene["cameras"].append(
        dict(
            view,
            id="WinterBed",
            position_en_m=[*_point(119.90, 54.10), 0.0],
            height_above_surface_m=1.62,
            bearing_deg=218.6,
            pitch_deg=-0.85,
            hfov_deg=66.0,
            description="Across the fifth stone bed between A1 and the parking aisle",
        )
    )
