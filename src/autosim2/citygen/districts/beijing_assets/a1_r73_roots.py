"""Close the two exposed Hongda branch unions and restore the winter bed.

The street-side trees have collars attached to the old stem. Rebuild only
the few rings at the first fork. The soil, dormant grass and root traces in
the neighbouring bed are procedural, with estimated seasonal colours.
"""

from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r11_showroom as road
from . import a1_r27_grove as grove
from . import a1_r71_roadpine as conifer
from . import a1_r72_curbtree as curb
from .a1_r06_surfaces import _field
from .a1_r09_trees import _shift, _wood
from .a1_r17_evergreen import _prune
from .a1_r25_verge import _surface
from .a1_r32_roots import _leaf
from .a1_r34_bark import _source_rings

_BED = "R73_WinterSward"
_MAT = "r73_hongda_loam"
_BELT = "beijing_trees"
_X0, _X1 = -108.0, -26.0
_D0, _D1 = 14.4845, 26.9595
_Z = 0.143


def _bridge(fields, xyz, stem, leader):
    """A continuous 14-to-11 transition with exact boundary positions.

    The old loops were centred on the same knot, but their axes diverged.
    Use the last full ring below and the second intact ring above it. Walk
    both boundaries in angle order so every original edge is used once.
    """
    low, knot = _source_rings(stem, 14, xyz)
    first, _, high = _source_rings(leader, 11, xyz)
    a, b, c = low.mean(0), knot.mean(0), high.mean(0)
    if np.linalg.norm(b - first.mean(0)) > 0.012 or not a[2] < b[2] < c[2]:
        raise ValueError("Unrecognised Hongda fork")
    bottom = stem[::2, 0]
    upper = leader[-21::2, 2]

    def resample(arr):
        return np.stack(
            [
                np.interp(np.arange(14) / 14, np.arange(11) / 11, v, period=1.0)
                for v in arr.T
            ],
            axis=1,
        )

    i = min(
        range(11),
        key=lambda j: np.linalg.norm(low - a - resample(np.roll(high - c, j, axis=0))),
    )
    upper = np.roll(upper, i, axis=0)
    crown = resample(xyz[upper[:, 0]] - c)
    points, uv, normals = fields

    def read(src, ids):
        return np.array([src[k][3:].split() for k in ids], float)

    n0 = read(normals, bottom[:, 2])
    n1 = resample(read(normals, upper[:, 2]))
    u0, v0 = read(uv, [bottom[0, 1]])[0]
    rings = []
    for j in range(8):
        f = j / 7.0
        if j in (0, 7):
            ids = bottom if not j else upper
            ring = [(int(p), int(n)) for p, _, n in ids]
        else:
            centre = (1 - f) ** 2 * a + 2 * f * (1 - f) * b + f * f * c
            delta = (1 - f) * (low - a) + f * crown
            radius = 1.0 + 0.174 * sin(f * tau * 0.5) ** 2
            normal = (1 - f) * n0 + f * n1
            normal /= np.linalg.norm(normal, axis=1, keepdims=True)
            ring = []
            for p, n in zip(centre + radius * delta, normal):
                points.append("v %.3f %.3f %.3f" % tuple(p * 100.0))
                normals.append("vn %.5f %.5f %.5f" % tuple(n))
                ring.append((len(points) - 1, len(normals) - 1))
        row = []
        for k, (p, n) in enumerate([*ring, ring[0]]):
            uv.append(f"vt {u0 + k / len(ring):.7f} {v0 + f * 0.211:.7f}")
            row.append((p, len(uv) - 1, n))
        rings.append(row)
    tris = []
    for lo, hi in zip(rings, rings[1:]):
        i = j = 0
        while i + 1 < len(lo) or j + 1 < len(hi):
            if (i + 1) * (len(hi) - 1) <= (j + 1) * (len(lo) - 1):
                tris.append((lo[i], lo[i + 1], hi[j]))
                i += 1
            else:
                tris.append((lo[i], hi[j + 1], hi[j]))
                j += 1
    return np.asarray(tris, dtype=np.int64)


def _repair(root, spec):
    fields, _, groups = grove._read(root / spec["obj_path"])
    xyz = np.asarray([p[2:].split() for p in fields[0]], float) * 0.01
    wood, limb = groups["r34_wash"], groups["r09_bark"]
    keep = np.ones(len(wood), bool)
    remain = np.ones(len(limb), bool)
    added = []
    for t, (count, _) in curb._FORKS.items():
        point = road._xy(t, 11.42)
        lower = curb._at(wood, xyz, point)
        upper = curb._at(limb, xyz, point)
        if len(lower) != 112 or len(upper) != count:
            raise ValueError(f"R72 tree profile changed at {t}")
        cut = lower[-28:]
        lift = upper[228:272]
        added.append(_bridge(fields, xyz, wood[cut], limb[lift]))
        keep[cut] = False
        remain[lift] = False
    groups["r34_wash"] = np.concatenate([wood[keep], *added])
    groups["r09_bark"] = limb[remain]
    rel = "meshes/R73_HongdaForks.obj"
    grove._write(root / rel, curb._SOURCE, fields, groups)
    spec.update(obj_path=rel, materials=list(groups))
    return sum(map(len, added))


def _roots():
    plots = []

    def add(_, name, x, y, z, h, r, style, pit, bearing):
        if style == "cypress":
            t, d = (np.array([x, y]) - road.ORIGIN) @ conifer._AXES
            key = int(name.split(":")[-1])
            if key in conifer._CROWNS:
                d = conifer._CROWNS[key][0]
            plots.append((float(t), float(d)))

    road.add_tree_belt(MeshBuilder(), add)
    if len(plots) != 14:
        raise ValueError("Unexpected R11 tree belt")
    return plots


def _ground_maps(scene, root, plots):
    """One continuous metre-space chart, including the two piers.

    Keep the dense detail in the material. Only the closest grass and
    curled leaves need physical height above the exposed mulch.
    """
    w, h, pad = 4096, 512, 8
    rng = np.random.default_rng(738041)
    x = (np.arange(w, dtype="f")[None, :] + 0.5 - pad) * (
        (_X1 - _X0) / (w - 2 * pad)
    ) + _X0
    y = (np.arange(h, dtype="f")[:, None] + 0.5 - pad) * (
        (_D1 - _D0) / (h - 2 * pad)
    ) + _D0

    def noise(nx, ny):
        return _field(rng, w, h, nx, ny)

    def unit(t):
        return np.clip(t, 0.0, 1.0)

    broad = noise(41, 9)
    turf = noise(177, 29)
    scale = noise(686, 106)
    grain = rng.standard_normal((h, w), dtype="f")
    crumbs = noise(1947, 338)
    edge = y - 14.623
    hedge = np.zeros_like(broad)
    for lo, hi, d in (
        (-117, -91, 16.85),
        (-88, -61, 17.09),
        (-58, -27, 16.87),
        (-113, -69, 25.59),
        (-64, -25, 25.42),
    ):
        run = unit(np.minimum(x - lo, hi - x) + 0.66)
        hedge += run * np.exp(-(((y - d + 0.033 * turf) / 0.57) ** 2))
    trunk = np.zeros_like(broad)
    contact = np.zeros_like(broad)
    for t, d in plots:
        section = abs(x[0] - t) < 2.2
        sq = (x[:, section] - t) ** 2 + (y - d) ** 2
        trunk[:, section] += np.exp(-sq / 0.81)
        contact[:, section] += np.exp(-sq / 0.047)
    pier = np.zeros_like(broad)
    for t in (-86.485, -54.485):
        pier += np.exp(-(((x - t) / 1.37) ** 4) - ((y - 21.945) / 1.74) ** 4)
    # Worn foot traffic across the two hedge breaks exposes a little loam.
    breaks = np.exp(-(((x + 89.51 + 0.19 * turf) / 0.76) ** 2)) + np.exp(
        -(((x + 59.47 + 0.16 * turf) / 0.66) ** 2)
    )
    bare = 0.26 * broad + 0.21 * turf + 0.14 * scale + 0.12 * crumbs
    bare = unit(
        0.24
        + bare
        + 0.63 * hedge
        + 0.71 * trunk
        + 0.58 * pier
        + 0.61 * breaks
        + 0.52 * unit((0.29 - edge + 0.06 * turf) / 0.25)
    )
    occlusion = unit(
        0.32 * hedge
        + 0.14 * trunk
        + 0.54 * contact
        + 0.42 * pier
        + 0.28 * np.exp(-np.maximum(0.0, edge) * 12.0)
    )
    # Directional frost-yellow blades and sunken brown needles. Each stroke
    # follows a local grain; mix short, broken fragments with longer blades.
    count = 178000
    a = rng.integers(5, w - 5, count)
    b = rng.integers(5, h - 5, count)
    angle = turf[b, a] * 1.64 + rng.normal(0.18, 0.92, count)
    length = rng.uniform(0.64, 4.23, count)
    gain = rng.uniform(-0.74, 1.04, count)
    marks = np.zeros_like(bare)
    for f in (0.0, 0.34, 0.68, 1.0):
        col = a + np.rint(np.cos(angle) * length * f).astype(int)
        row = b + np.rint(np.sin(angle + 0.39 * f) * length * f).astype(int)
        marks[row, col] = gain * (0.54 + 0.54 * f)
    yellow = unit(0.31 + 0.18 * broad + 0.24 * scale + 0.49 * marks)
    value = 5.1 * turf + 4.2 * scale + 5.9 * crumbs + 7.2 * grain + 28.0 * marks
    rgb = np.stack(
        (
            87 + 22 * yellow + 6 * bare,
            99 + 16 * yellow - 20 * bare,
            70 + 14 * yellow - 9 * bare,
        ),
        axis=-1,
    )
    rgb += value[:, :, None]
    # Larger pieces collect under the dripline and against the edging.
    litter = Image.new("L", (w, h))
    brush = ImageDraw.Draw(litter)
    scatter = Random(73048)
    for i in range(4100):
        col = scatter.randrange(w)
        row = scatter.randrange(h) if i % 3 == 0 else scatter.randint(13, 132)
        if i % 4 == 1:
            row = scatter.randint(14, 20)
        a = scatter.random() * tau
        dl = scatter.uniform(1.1, 3.0)
        dx, dy = cos(a) * dl, sin(a) * dl
        brush.polygon(
            [
                (col - dx, row - dy),
                (col - 0.54 * dy, row + 0.54 * dx),
                (col + dx, row + dy),
                (col + 0.29 * dy, row - 0.29 * dx),
            ],
            fill=scatter.randint(64, 242),
        )
    leaves = np.asarray(litter, dtype="f") / 255.0
    fill = np.stack(
        (89 + 84 * leaves + 3 * grain, 57 + 69 * leaves, 41 + 33 * leaves), axis=-1
    )
    rgb += (fill - rgb) * unit(leaves[:, :, None] * 1.32)
    rgb *= 1.0 - occlusion[:, :, None]
    # Feather the ends into the two retained portions of the R11 lawn.
    blend = unit(np.minimum(x - _X0, _X1 - x) / 1.99)
    rgb = (
        np.array([61.0, 97.0, 46.0], dtype="f")
        + (rgb - np.array([61.0, 97.0, 46.0], dtype="f")) * blend[:, :, None]
    )
    relief = (
        0.34 * crumbs
        + 0.39 * scale
        + 0.26 * grain
        + 0.82 * marks
        + 0.77 * leaves
        - 0.51 * bare
    ) * blend
    rough = 215 + 8 * grain + 7 * crumbs - 18 * occlusion - 11 * leaves
    _surface(scene, root, _MAT, rgb, relief, rough, 0.37)
    scene["materials"][_MAT].update(specular=0.154, roughness=0.897)
    return pad / w, pad / h


def _bed(mb, root, spec, padding):
    """Remove only the two top triangles. Preserve the edges, the original
    lawn beyond the working interval, the opposite pavement and every tree."""
    old = MeshBuilder()
    road._Street(old).box(
        -71.0, 20.722, 0.012, 99.5, 12.475, 0.131, "median_grass", uv=2.2
    )
    old._faces_by_mat["median_grass"] = old._faces_by_mat["median_grass"][-2:]
    rel = "meshes/R73_RetainedTrees.obj"
    with (root / spec["obj_path"]).open("rb") as src, (root / rel).open("wb") as dst:
        _prune(src, dst, old)
    spec["obj_path"] = rel
    u, v = padding
    for a, b, m in (
        (-120.75, _X0, "median_grass"),
        (_X0, _X1, _MAT),
        (_X1, -21.25, "median_grass"),
    ):
        mb.add_quad(
            road._p(a, _D1, _Z),
            road._p(b, _D1, _Z),
            road._p(b, _D0, _Z),
            road._p(a, _D0, _Z),
            m,
            uvs=((u, v), (1 - u, v), (1 - u, 1 - v), (u, 1 - v)),
        )


def _litter(mb, plots):
    rng = Random(73256)
    u = rng.uniform
    for t, d in plots:
        root = road._p(t, d, _Z)
        for i in range(4):
            yaw = i * 2.39996 + u(-0.49, 0.49)
            start = _shift(root, yaw, 0.039, 0.162)
            mid = _shift(root, yaw, 0.139, 0.037)
            bend = _shift(root, yaw + 0.13, 0.227, 0.005)
            tip = _shift(root, yaw + u(-0.21, 0.34), u(0.32, 0.52), -0.018)
            _wood(
                mb,
                [start, mid, bend, tip],
                [0.049, 0.034, 0.015, 0.003],
                5,
                rng.random(),
            )
    # A few tufts lift the front of the material above the stone edge.
    for i in range(143):
        t = u(-106.8, -27.1) if i % 3 == 0 else u(-92.3, -61.7)
        d = u(14.761, 16.31) if i % 3 else u(14.764, 15.07)
        for j in range(rng.randint(2, 5)):
            base = road._p(t + u(-0.081, 0.081), d + u(-0.033, 0.033), _Z - 0.0012)
            if not j:
                _leaf(mb, rng, base, u(0.0, tau), u(0.046, 0.103))
            angle = u(0.0, tau)
            end = _shift(base, angle, u(0.018, 0.067), u(0.025, 0.079))
            mid = _shift(base, angle, 0.017, 0.035)
            left = _shift(mid, angle + pi * 0.5, 0.0037, 0.0)
            right = _shift(mid, angle - pi * 0.5, 0.0037, 0.0)
            mat = "r17_old_stem" if rng.random() < 0.63 else "r17_straw"
            mb.add_triangle(base, left, right, mat)
            mb.add_triangle(left, end, right, mat)


def finish_roots(scene, folder):
    if scene.get("r73_roots") or not scene.get("r72_curbtree"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _BED in specs or _MAT in scene["materials"]:
        raise ValueError("R73 winter bed assets already present")
    joined = _repair(root, specs[curb._SOURCE])
    trees = _roots()
    padding = _ground_maps(scene, root, trees)
    mb = MeshBuilder(_BED)
    _bed(mb, root, specs[_BELT], padding)
    _litter(mb, trees)
    if mb.triangle_count > 5400 or any(
        scene["materials"][k].get("masked") for k in mb.materials_used
    ):
        raise ValueError("Winter bed must stay within its solid geometry budget")
    path = f"meshes/{_BED}.obj"
    mb.export_obj(root / path)
    scene["custom_meshes"].append(
        dict(specs[_BELT], id=_BED, obj_path=path, materials=mb.materials_used)
    )
    actor = next(a for a in scene["vegetation"] if a["mesh_id"] == _BELT)
    scene["vegetation"].append(
        dict(
            actor,
            id=_BED,
            mesh_id=_BED,
            material=_MAT,
            material_overrides={},
            tags=["winter_earth"],
        )
    )
    scene["nanite_meshes"].append(_BED)
    scene["r09_import_normals"].append(_BED)
    scene.setdefault("r73_meshes", []).extend((curb._SOURCE, _BELT, _BED))
    scene["r73_roots"] = dict(
        estimated=True,
        joins=2,
        joined_faces=joined,
        old_faces=144,
        trees=len(trees),
        bed_m=[_X0, _X1],
        ground_faces=mb.triangle_count,
    )
