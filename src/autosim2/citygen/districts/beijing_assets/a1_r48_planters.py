"""Cold-weather screening on the mall pavement, in Rongjing metres.

The long green band in S06 is in front of the street trees. Retain the
boarding recess, tree openings and the independent, lower S03 stair run.
Lengths and heights are visual estimates. All cloth maps are procedural.
"""

from math import pi, sin
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _point
from .a1_r06_surfaces import _field, _normal
from .a1_r25_verge import _write
from .a1_r27_grove import _read, _write as _save
from .a1_r34_bark import _combine

_ORIGINAL = "r25_winter_cloth"
_EDGE = "r25_edge_tape"
_CLOTH = "r48_viridian"
_LEAF = "r48_spindle"
_MALL = "R17_WinterGardens"
_STAIR = "R22_PocketGardens"

# Limits, original cloth line, old height from pavement, revised absolute
# hem at both ends. Short intermediate spaces receive a narrow joining flap.
_RUNS = {
    _MALL: (
        (25.60, 31.40, 14.536, 0.691, 1.06, 1.236),
        (35.60, 39.60, 14.536, 0.691, 1.229, 1.246),
        (65.10, 72.0, 14.536, 0.691, 1.19, 1.146),
        (75.80, 80.10, 14.536, 0.691, 0.947, 0.912),
        (27.37, 42.63, 27.565, 0.704, 1.031, 1.017),
        (54.37, 69.63, 29.565, 0.704, 1.055, 1.094),
    ),
    "R43_Windbreak_0": (
        (31.49, 33.13, 14.536, 0.691, 1.236, 1.218),
        (39.70, 40.63, 14.536, 0.668, 1.246, 1.179),
    ),
    "R43_Windbreak_1": ((41.8, 49.86, 19.538, 0.812, 1.167, 1.219),),
    "R43_Windbreak_2": (
        (53.47, 60.74, 19.562, 0.753, 1.211, 1.157),
        (62.88, 64.99, 14.536, 0.691, 1.176, 1.19),
    ),
    "R43_Windbreak_3": (
        (72.12, 73.087, 14.536, 0.683, 1.146, 1.028),
        (74.84, 75.71, 14.536, 0.699, 0.987, 0.947),
    ),
}
# End folds only at true openings. No new front screen across the bus stop.
_ENDS = (25.60, 33.13, 35.60, 40.63, 41.80, 49.86, 53.47, 60.74, 62.88, 73.087, 74.84, 80.10)
_JOINS = (
    (31.4, 31.49, 1.236),
    (39.6, 39.7, 1.246),
    (64.99, 65.1, 1.19),
    (72.0, 72.12, 1.146),
    (75.71, 75.8, 0.947),
)


def _fabric(scene, root):
    """Faded coated textile, with rain streaks and grit around the lower webbing."""
    rng = np.random.default_rng(48517)
    w, h = 2048, 256
    x = (np.arange(w, dtype="f")[None, :] + 0.5) / w
    v = 1.0 - (np.arange(h, dtype="f")[:, None] + 0.5) / h
    fade = _field(rng, w, h, 17, 4)
    drop = _field(rng, w, h, 127, 4)
    wash = _field(rng, w, h, 52, 9)
    scale = _field(rng, w, h, 390, 51)
    fiber = rng.standard_normal((h, w), dtype="f")
    rib = np.sin(2.0 * pi * x * 479.0 + 0.31 * drop) * np.cos(2.0 * pi * v * 87.0 + 0.35 * wash)
    streak = np.exp(-(((drop - 0.34) / 0.17) ** 2)) * np.clip(0.18 + 0.27 * wash, 0.0, 1.0)
    dust = np.clip((0.175 - v + 0.021 * fade + 0.02 * scale) * 6.3, 0.0, 1.0)
    nicks = np.clip(scale * 0.76 + 0.47 * fiber + 2.2 * dust - 2.63, 0.0, 1.0)
    scuff = np.zeros_like(fade)
    # Narrow abrasions where parkers brushed a cold, taut lower panel.
    for _ in range(19):
        sx, sy = rng.uniform(0.04, 0.96), rng.uniform(0.10, 0.34)
        width = rng.uniform(0.0029, 0.021)
        line = (x - sx) / width
        y = sy + rng.uniform(-0.025, 0.029) * line + 0.0027 * scale
        scuff += np.exp(-(line**2) - ((v - y) / 0.0059) ** 2) * np.clip(0.49 + 0.26 * fiber, 0.0, 1.0)
    weather = 4.8 * fade + 4.0 * drop + 2.8 * wash + 2.4 * scale + 2.87 * fiber + 3.1 * rib - 10.0 * streak
    wear = dust + 0.76 * scuff + 0.58 * nicks
    rgb = np.stack(
        (
            65.0 + weather + 39.0 * wear,
            127.0 + weather + 8.0 * wear,
            117.0 + weather - 4.0 * dust + 12.0 * scuff,
        ),
        axis=2,
    )
    relief = 0.34 * drop + 0.21 * scale + 0.076 * fiber + 0.146 * rib - 0.18 * scuff
    rough = 206.0 + 6.0 * fade + 4.0 * fiber + 12.0 * dust - 18.0 * scuff
    mats = scene["materials"]
    mats[_CLOTH] = dict(
        mats[_ORIGINAL],
        texture_id=_write(scene, root, _CLOTH + "_base", rgb, True),
        normal_texture_id=_write(scene, root, _CLOTH + "_nrm", _normal(relief, 0.29)),
        roughness_texture_id=_write(scene, root, _CLOTH + "_rough", rough),
        specular=0.206,
    )
    # Keep the existing cutout alpha and R44 shadow cells. The pale sunward
    # spindle tips read as winter olive rather than a line of bright rosettes.
    mats[_LEAF] = dict(mats["r25_spindle"], texture_tint_linear=[0.676, 0.763, 0.66])


def _map(s, r, t):
    return s / 11.37 + r * 0.023, 0.024 + 0.951 * t


def _folds(mb):
    """Closed short returns with a slight bow, rolled hems and a rear stake."""
    for runs in _RUNS.values():
        for a, b, r, _, za, zb in runs:
            for s, top, sign in ((a, za, -1.0), (b, zb, 1.0)):
                if s not in _ENDS:
                    continue

                def pos(x, t):
                    y = 0.016 + 0.797 * x
                    sag = 0.028 * sin(pi * x)
                    bulge = 0.013 + sin(pi * x) * (0.011 + 0.018 * sin(pi * t))
                    return (*_point(s + sign * bulge, r + y), 0.195 + t * (top - 0.195 - 0.043 * x - sag))

                for j in range(5):
                    for k, (low, high) in enumerate(
                        ((0.0, 0.035), (0.035, 0.49), (0.49, 0.971), (0.971, 1.0))
                    ):
                        ends = (
                            (j / 5.0, low),
                            ((j + 1) / 5.0, low),
                            ((j + 1) / 5.0, high),
                            (j / 5.0, high),
                        )
                        mat = _EDGE if k in (0, 3) else _CLOTH
                        mb.add_quad(
                            *(pos(x, t) for x, t in ends),
                            mat,
                            uvs=[_map(s + sign * 0.8 * x, r, t) for x, t in ends],
                        )
                mb.add_cylinder(*_point(s, r + 0.813), 0.174, 0.018, 0.017, top - 0.172, _EDGE, segments=7)
                for z in (0.244, top - 0.11):
                    mb.add_cylinder(*_point(s, r + 0.813), z, 0.021, 0.021, 0.019, "r15_frame", segments=7)
    for a, b, top in _JOINS:
        # Bridge the 90–120 mm gap between adjacent modules, around exposed posts.
        uv = ((a, 0.0), (b, 0.0), (b, 1.0), (a, 1.0))
        mb.add_quad(
            *[(*_point(x, 14.545), 0.205 + (top - 0.21) * t) for x, t in uv],
            _CLOTH,
            uvs=[_map(x, 14.536, t) for x, t in uv],
        )


def _grow(fields, xyz, groups):
    """Matching continuous displacement on woody stems and their R44 cutouts."""
    ids = np.unique(
        np.concatenate(
            [
                tri[:, :, 0].ravel()
                for k, tri in groups.items()
                if k in ("r09_bark", "r25_spindle", "r17_old_stem", "r17_straw")
            ]
        )
    )
    p = xyz[ids]
    margin = (
        (p[:, 0] > 25.18) & (p[:, 0] < 80.38) & (p[:, 1] > 14.22) & (p[:, 1] < 20.86) & (p[:, 2] < 1.27)
    )
    ids = ids[margin]
    x, y, z = xyz[ids].T
    # Preserve every root at the soil and the existing widths of the beds.
    growth = np.interp(
        x,
        [25.0, 28.0, 36.0, 41.0, 53.0, 62.0, 68.0, 72.0, 76.0, 80.5],
        [0.22, 0.45, 0.39, 0.35, 0.26, 0.32, 0.46, 0.31, 0.11, 0.08],
    )
    growth += 0.141 * np.sin(2.21 * x + 1.3 * y) + 0.101 * np.cos(3.98 * x - y) + 0.079 * np.sin(7.4 * x)
    heights = z + np.maximum(0.0, z - 0.343) * growth
    for i, old, new in zip(ids, z, heights):
        if abs(new - old) > 0.00001:
            fields[0][i] = fields[0][i].rsplit(" ", 1)[0] + f" {new * 100:.3f}"


def _orient(fields, tri):
    """Keep the R25 lighting field on the lit side of newly bent shoots."""
    verts = np.array([line[2:].split() for line in fields[0]], dtype=float)
    points = verts[tri[:, :, 0]]
    face = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    face /= np.linalg.norm(face, axis=1, keepdims=True)
    old = np.asarray([fields[2][i][3:].split() for i in tri[:, 0, 2]], dtype=float)
    facing = (face * old).sum(axis=1)
    for i in np.flatnonzero(facing < 0.095):
        n = old[i] + (0.105 - facing[i]) * face[i]
        n /= np.linalg.norm(n)
        tri[i, :, 2] = len(fields[2])
        fields[2].append(f"vn {n[0]:.5f} {n[1]:.5f} {n[2]:.5f}")


def _raise_hem(mid, fields, xyz, groups):
    """New stake caps align with the top edge, never buried halfway into a post."""
    for slot in (_ORIGINAL, _EDGE, "r15_frame", "r15_satin"):
        if slot not in groups:
            continue
        tri = groups[slot]
        pairs = np.unique(tri[:, :, :2].reshape(-1, 2), axis=0)
        if mid == _STAIR:
            if slot == _ORIGINAL:
                for i, j in pairs:
                    x, y, z = xyz[i]
                    u, v = _map(x, 14.65, (z - 0.15) / 0.72)
                    fields[1][j] = f"vt {u:.6f} {v:.6f}"
            continue
        claimed = 0
        for a, b, r, old, lo, hi in _RUNS[mid]:
            p = xyz[pairs[:, 0]]
            ok = (p[:, 0] >= a - 0.043) & (p[:, 0] <= b + 0.043) & (abs(p[:, 1] - r) < 0.119)
            ids = pairs[ok]
            claimed += len(ids)
            if len(ids) == 0:
                raise ValueError(f"Missing screen at {mid}/{a}")
            base = 0.166 if r > 24.0 else 0.165
            for i, j in ids:
                x, y, z = xyz[i]
                top = np.interp(x, [a, b], [lo, hi])
                if slot == "r15_satin":
                    h = top + (z - old)
                elif slot == "r15_frame":
                    h = z if z < 0.4 else top - 0.074 + (z - old + 0.06)
                else:
                    # Stakes have 64 mm of exposed metal above the top braid.
                    h = base + (z - base) * (top - base) / old if z < base + old else top + z - base - old
                fields[0][i] = fields[0][i].rsplit(" ", 1)[0] + f" {h * 100:.3f}"
                if slot == _ORIGINAL:
                    u, v = _map(x, r, (h - base) / (top - base))
                    fields[1][j] = f"vt {u:.6f} {v:.6f}"
        if claimed != len(pairs):
            raise ValueError(f"Unmatched screen fasteners in {mid}: {slot} ({claimed}/{len(pairs)})")
    groups[_CLOTH] = groups.pop(_ORIGINAL)


def finish_planters(scene, folder):
    """Keep all planting and shadow groups, doors and paving in their original places."""
    if scene.get("r48_planters") or not scene.get("r44_shadow"):
        return
    root = Path(folder)
    (root / "textures").mkdir(exist_ok=True)
    _fabric(scene, root)
    leaves = {f"R27_Foliage_0_{i:02d}" for i in (1, 2, 4, 7, 9)}
    leaves.update(
        k
        for mid, group in scene["r44_shadow"].items()
        if mid.startswith("R43_Windbreak_")
        for k in group["names"][1:]
    )
    # Short cells facing the bridge steps, independent of the mall screens.
    leaves.update(
        ("R44_R27_Foliage_1_01_Leaf_04", "R44_R27_Foliage_1_01_Leaf_05", "R44_R27_Foliage_1_02_Leaf_02")
    )
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    extra = 0
    for mid in (*_RUNS, _STAIR, *sorted(leaves)):
        spec = specs[mid]
        fields, grid, groups = _read(root / spec["obj_path"])
        xyz = np.column_stack((grid, [float(row.rsplit(" ", 1)[1]) * 0.01 for row in fields[0]]))
        if mid in leaves:
            _grow(fields, xyz, groups)
            groups[_LEAF] = groups.pop("r25_spindle")
            if not mid.startswith("R44_R27_Foliage_1_"):
                _orient(fields, groups[_LEAF])
        else:
            if mid != _STAIR:
                _grow(fields, xyz, groups)
            _raise_hem(mid, fields, xyz, groups)
            if mid == _MALL:
                folds = MeshBuilder("R48_Hems")
                _folds(folds)
                _combine(folds, fields, groups)
                extra = folds.triangle_count
        if not set(groups) <= scene["materials"].keys():
            raise ValueError(mid)
        path = f"meshes/{mid}_r48.obj"
        _save(root / path, mid, fields, groups)
        spec.update(obj_path=path, materials=list(groups))
        if mid not in scene.setdefault("r48_meshes", []):
            scene["r48_meshes"].append(mid)
    original = next(c for c in scene["cameras"] if c["id"] == "MallSurvey")
    scene["cameras"].append(
        dict(
            original,
            id="MallKerb",
            position_en_m=[*_point(20.25, 10.96), 0.0],
            height_above_surface_m=1.88,
            bearing_deg=99.6,
            pitch_deg=1.3,
            hfov_deg=83.5,
            description="Mall winter screens facing the service trike and pickup bays",
        )
    )
    scene["r48_planters"] = dict(
        returns=len(_ENDS),
        cells=len(leaves),
        triangle_delta=extra,
        curb_break_s=[40.67, 62.84],
        recess_opening_s=[49.90, 53.43],
        measured=False,
    )
