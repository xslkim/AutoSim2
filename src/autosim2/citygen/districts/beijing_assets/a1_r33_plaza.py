"""Dry winter foot traffic, old water marks and parking wear on the A1 plaza.

The base UVs still sample the R15 brick/stone, normals and roughness. R16's
second sample carries local changes of albedo and polish. No offset planes,
projected shadows or marks on the road, stairs or tactile guidance strips.
"""

from collections import Counter
from math import cos, sin, sqrt
from pathlib import Path

import numpy as np
from PIL import Image

from .a1_r06_surfaces import _cast, _field, _normal
from .a1_r15_stone import PLAZA, STONE, WALK
from .a1_r25_verge import _coordinate
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _st_point

_PATH = "meshes/R33_Plaza.obj"
_SIDE = "r33_side_court"
_BAND = "r33_stone_bands"
_PPM = 24
_N = 64 * _PPM
_LOW = np.array((96.0, 14.0))


def _rj(p):
    return _coordinate(np.asarray(p), RJ_ORIGIN, RJ_BRG)


def _wheel_points(folder, mesh):
    """Use lowest actual tyre vertices, including the gaps between bikes."""
    with (folder / mesh["obj_path"]).open("rb") as f:
        data = f.read().partition(b"\nv ")[2].partition(b"\nvt ")[0]
    v = np.fromstring(data.replace(b"\nv ", b" "), sep=" ").reshape(-1, 3)
    return v[v[:, 2] < 1.5, :2] * 0.01


def _ground(scene, folder, rng):
    """A single 64 m square centred on the occupied forecourt.

    Mask units are R16 linear samples. A change of 18/255 corresponds to
    approximately ten percent in linear reflectance and four in roughness.
    """

    def noise(n):
        return _field(rng, _N, _N, n, n)

    cloud, mud, fine = noise(19), noise(106), noise(402)
    axis = (np.arange(_N, dtype="f") + 0.5) / _PPM
    s = axis[None, :] + 96.0
    r = axis[:, None] + 14.0
    age = 3.8 * cloud + 3.3 * mud + 1.9 * fine

    # All stamps are truncated to their footprint in this scalar map. Drift
    # their edges into the surrounding brickwork, not regular gradients.
    def mark(x, y, w, h, amount, angle=0.0, rim=False):
        c, t = cos(angle), sin(angle)
        a, b = 2.45 * (abs(c * w) + abs(t * h)), 2.45 * (abs(t * w) + abs(c * h))
        i, j = int((x - 96.0) * _PPM), int((y - 14.0) * _PPM)
        u, v = int(a * _PPM) + 1, int(b * _PPM) + 1
        xs, ys = slice(max(i - u, 0), i + u + 1), slice(max(j - v, 0), j + v + 1)
        x0, y0 = s[:, xs] - x, r[ys] - y
        dist = ((c * x0 + t * y0) / w) ** 2 + ((c * y0 - t * x0) / h) ** 2
        local = mud[ys, xs] + 0.56 * fine[ys, xs]
        if rim:
            radial = np.sqrt(dist) + 0.075 * local + 0.092 * cloud[ys, xs]
            wet = np.clip((1.0 - radial) * 6.0, 0.0, 1.0)
            shape = 0.47 * wet + 0.73 * np.exp(-(((radial - 0.96) / 0.093) ** 2))
        else:
            shape = np.exp(-dist)
        age[ys, xs] += amount * shape * np.clip(0.96 + 0.21 * local, 0.22, 1.48)

    # R20 moved the stairs. Keep the worn fan at the actual landing and
    # follow the two outward paths towards the crossing and cycle compound.
    offset = scene.get("r20_station", {}).get("offset_u_m", -12.70)
    x, y = _rj([_st_point(-64.21 + offset, 0.15)])[0]
    mark(x, y - 0.71, 7.9, 0.72, -21.0)
    mark(x + 0.35, y - 4.1, 4.8, 5.4, 13.0)
    mark(x - 6.1, y - 9.7, 9.1, 1.47, -18.0, 0.89)
    mark(x + 5.9, y - 10.3, 1.89, 9.2, -15.0, 0.62)
    mark(135.8, 30.0, 1.27, 10.3, -16.0, 0.06)
    mark(117.3, 26.4, 11.0, 1.1, -11.0)
    mark(124.3, 46.2, 0.72, 7.4, -12.0)
    # A few unrelated dried drips, puddle fringes, shoe rubs and a cleaner
    # central walking lane by the five side-court parking spaces.
    for p in (
        (117.8, 34.0, 0.93, 0.39, -31.0, -0.37),
        (110.35, 44.3, 1.05, 0.27, -21.0, 0.82),
        (122.47, 42.32, 0.45, 0.34, -22.0, -0.1),
        (124.34, 22.7, 0.66, 0.36, -24.0, -0.28),
        (143.28, 28.72, 0.69, 0.33, -31.0, 0.92),
        (153.84, 37.9, 0.61, 0.36, -17.0, 0.27),
        (141.61, 44.97, 0.42, 0.23, -15.0, -0.42),
        (131.24, 56.5, 0.3, 0.61, -23.0, 0.04),
    ):
        mark(*p, rim=True)
    mark(120.9, 45.6, 1.66, 13.4, 11.0, -0.075)
    rnd = rng.uniform
    for _ in range(129):
        a, b = rnd(113.0, 154.0), rnd(23.0, 54.0)
        mark(a, b, rnd(0.08, 0.24), rnd(0.027, 0.062), rnd(-35.0, -11.0), rnd(-1.5, 1.5))

    specs = {m["id"]: m for m in scene["custom_meshes"]}
    for prop in scene["props"]:
        key = prop["id"]
        if key.startswith("R13_Bay_"):
            # R13 compound actors are ENU offsets at yaw zero. Accumulated
            # tyre and kickstand marks sit under parked vehicles only.
            pts = _wheel_points(folder, specs[prop["mesh_id"]])
            pts = _rj(pts + prop["position_en_m"][:2])
            x, y = pts.mean(axis=0)
            mark(x, y, np.ptp(pts[:, 0]) * 0.54, 0.97, -25.0)
            for point in np.unique(np.round(pts, 1), axis=0):
                mark(*point, 0.081, rnd(0.14, 0.31), rnd(-47.0, -14.0), rnd(-0.21, 0.18))
            for _ in range(9):
                px, py = rng.choice(pts)
                mark(px + 0.15, py + 0.24, 0.09, 0.066, -43.0, rim=True)
        elif key.startswith("R22_Park_"):
            x, y = _rj([prop["position_en_m"][:2]])[0]
            if key.endswith(("_FL", "_FR", "_BL", "_BR")):
                mark(x, y, 0.41, 0.135, -46.0)
                if x > 113.0:
                    mark(x + 1.49, y, 1.43, 0.112, rnd(-28.0, -18.0), rnd(-0.064, 0.061))
            else:
                mark(x, y, 2.6, 1.02, -21.0)
                for _ in range(4):
                    mark(
                        x + rnd(-1.4, 1.46),
                        y + rnd(-0.55, 0.55),
                        rnd(0.06, 0.23),
                        rnd(0.09, 0.17),
                        rnd(-56.0, -31.0),
                        rnd(-0.7, 0.7),
                        True,
                    )
    # The vacant fourth bay is still polished where a front axle used to
    # pivot. Traces delivered from the aisle fade at the rubber wheel stops.
    for y in (44.41, 45.99):
        mark(111.0, y, 0.24, 0.38, -28.0)
        mark(113.57, y, 2.09, 0.125, -26.0, -0.035)
        mark(115.95, y - 0.22, 1.02, 0.11, -18.0, -0.26)
    mark(111.66, 45.33, 0.23, 0.12, -38.0, -0.3, True)
    # Short, discontinuous water stains below the pocket gardens and cabinet
    # plinths. No shadow baked across the aisle or around the tile perimeter.
    for x, y, run in (
        (108.16, 34.3, 1.3),
        (108.78, 43.5, 2.84),
        (115.33, 56.5, 2.16),
        (127.22, 65.86, 2.44),
        (125.18, 73.0, 1.33),
    ):
        mark(x, y, 0.147, run, -35.0)
        mark(x + 0.13, y + run * 0.46, 0.27, 0.66, -22.0, 0.21, True)
    for x, y, run in ((143.72, 28.65, 1.37), (145.8, 26.29, 0.96), (147.99, 26.42, 0.71)):
        mark(x, y, run, 0.16, -39.0)
    # Fade where the separately authored sidewalk and Hongda apron begin.
    fade = np.clip(
        np.minimum(np.minimum(s - 97.0, 154.32 - s), np.minimum(r - 14.26, 77.7 - r)) * 0.58, 0, 1
    )
    return np.clip(age * fade, -102.0, 40.0)


def _resample(field, w, h, world):
    # Map independent R15 UV frames back to the same physical surface.
    origin, right, down = world
    u, v = (right - origin) * _PPM / w, (down - origin) * _PPM / h
    x, y = (origin - _LOW) * _PPM
    image = Image.fromarray(field)
    return np.asarray(
        image.transform(
            (w, h), Image.Transform.AFFINE, (u[0], v[0], x, u[1], v[1], y), Image.Resampling.BILINEAR
        )
    )


def _bind(scene, root, rng, mat, source, field, scale):
    # Preserve the 4K base and high-frequency normal. A second weak normal
    # provides subtle per-stone slope rather than scaling up R16 quartz pits.
    def write(name, pixels):
        path = f"textures/{name}.png"
        # Like the original R15 roughness maps, linear masks use one channel.
        Image.fromarray(_cast(pixels)).save(root / path, compress_level=1)
        scene["textures"].append(dict(id=name, path=path, source="generated", srgb=False))
        return name

    normal = "r33_paver_normal"
    if not any(t["id"] == normal for t in scene["textures"]):
        grain = rng.standard_normal((512, 512), dtype="f")
        write(normal, _normal(grain, 0.021))
    name = "r33_entry_wear" if mat == PLAZA else mat + "_wear"
    grain = rng.standard_normal(field.shape, dtype="f") * 5.8
    mask = write(name, 127.5 + field + grain * (field != 0.0))
    scene["materials"][mat] = dict(
        scene["materials"][source], detail_id=mask, detail_normal_id=normal, detail_uv=list(scale)
    )


def _partition(triangle):
    """Subdivide only the long walk faces and interpolate their original UVs."""
    poly = list(triangle)
    for axis, sign, limit in ((0, 1.0, 96.0), (1, -1.0, 78.0)):
        left, right = [], []
        for a, b in zip(poly[-1:] + poly[:-1], poly):
            u, v = sign * (a[axis] - limit), sign * (b[axis] - limit)
            if u * v < 0.0:
                point = a + (b - a) * u / (u - v)
                left.append(point)
                right.append(point)
            if v >= 0:
                left.append(b)
            if v <= 0:
                right.append(b)
        if len(right) > 2:
            yield WALK, right
        poly = left
    if len(poly) > 2:
        yield _SIDE, poly


def _rewrite(data, field, rng):
    head, *blocks = data.split("\nusemtl ")
    names = [b.split("\n", 1)[0] for b in blocks]
    groups = {k: [] for k in names + [_SIDE, _BAND]}
    xyz = (
        np.fromstring(head.partition("\nv ")[2].partition("\nvt ")[0].replace("\nv ", " "), sep=" ").reshape(
            -1, 3
        )
        * 0.01
    )
    sr = _rj(xyz)
    uv = np.array([line.split()[1:] for line in head.splitlines() if line.startswith("vt ")], dtype=float)
    added, tex = [], []
    band = np.zeros((1024, 1024), dtype="f")
    reuse = Counter()

    # Atlas cells hold the existing physical slabs, including their private
    # half-centimetre mortar joints. R15 chooses among 16x16 source tiles.
    # Integer UV shifts select independent weather masks for repeated cuts.
    def stone(tile, xy):
        i, j = (tile.mean(0) * 16).astype(int)
        k = reuse[i, j]
        if k >= 16:
            raise ValueError("Exhausted A1 stone variants")
        reuse[i, j] += 1
        a, b = k % 4, k // 4
        col, row = (16 * a + i) * 16, (16 * b + 15 - j) * 16
        y, x = np.indices((16, 16))
        uv0 = np.stack(((x + 0.5 + col) / 256.0 - a, 1.0 + b - (y + 0.5 + row) / 256.0), axis=-1)
        pt = xy[0] + (uv0 - tile[0]) @ np.linalg.solve(tile[1:] - tile[0], xy[1:] - xy[0])
        ix, iy = np.moveaxis(np.clip((pt - _LOW) * _PPM, 0, _N - 1).astype(int), -1, 0)
        edge = np.minimum(np.minimum(x, 15 - x), np.minimum(y, 15 - y))
        flow = rng.uniform(-0.5, 0.7) * np.sin(x * 0.41 + y * 0.27)
        tone = rng.normal(-8.0, 8.0)
        if rng.random() < 0.036:
            tone -= 20.0
        band[row : row + 16, col : col + 16] = (
            field[iy, ix] * 1.14 + tone - 20.0 * np.exp(-edge * 0.76) * (1.0 + flow)
        )
        return a, -b

    def face(slot, ids, chart):
        items = []
        for (i, _, n), (u, v) in zip(ids, chart):
            tex.append(f"vt {u:.8f} {v:.8f}")
            items.append(f"{i}/{len(uv) + len(tex)}/{n}")
        groups[slot].append("f " + " ".join(items))

    first = True
    for block in blocks:
        name, *lines = block.splitlines()
        if name not in (STONE, WALK, PLAZA):
            groups[name].extend(lines)
            continue
        for line in lines:
            if not line.startswith("f "):
                groups[name].append(line)
                continue
            ids = np.array([list(map(int, p.split("/"))) for p in line.split()[1:]])
            ix = ids[:, 0] - 1
            xy, chart = sr[ix], uv[ids[:, 1] - 1]
            if name == STONE and abs(xyz[ix[0], 2] - 0.1632) > 0.00001:
                if first:
                    shift = stone(chart, xy)
                    cell = (chart.mean(0) * 16).astype(int)
                elif not np.array_equal(cell, (chart.mean(0) * 16).astype(int)):
                    raise ValueError("Split paving stone")
                first = not first
                face(_BAND, ids, chart + shift)
            elif name == PLAZA:
                face(PLAZA, ids, chart + (1.0, 0.0))
            elif name == WALK and np.ptp(xy[:, 0]) > 80.0 and xy[:, 0].max() > 96.0:
                tri = np.column_stack((xy, xyz[ix], chart))
                for slot, poly in _partition(tri):
                    corners = []
                    for x, y, e, n, z, u, v in poly:
                        added.append(f"v {e * 100:.6f} {n * 100:.6f} {z * 100:.6f}")
                        corners.append((len(xyz) + len(added), 0, ids[0, 2]))
                    for j in range(1, len(corners) - 1):
                        sel = [0, j, j + 1]
                        face(
                            slot,
                            [corners[i] for i in sel],
                            np.array([poly[i][-2:] for i in sel]) + (0.0, 4.0 if slot == _SIDE else 0.0),
                        )
            else:
                groups[name].append(line)
    if not first or not reuse or not groups[_SIDE]:
        raise ValueError("Missing forecourt paving")
    idx = head.index("\nvt ")
    lines = [head[:idx], *added, head[idx + 1 :], *tex]
    for slot, faces in groups.items():
        lines.extend(["usemtl " + slot, *faces])
    return "\n".join(lines) + "\n", band


def finish_plaza(scene, folder):
    """Run after R32 guidance. Only touch the pedestrian paving top faces."""
    spec = next(m for m in scene["custom_meshes"] if m["id"] == "beijing_roads")
    if spec["obj_path"] == _PATH or PLAZA not in spec["materials"]:
        return
    root = Path(folder)
    rng = np.random.default_rng(33491)
    field = _ground(scene, root, rng)
    data, band = _rewrite((root / spec["obj_path"]).read_text(encoding="utf8"), field, rng)
    # UV axes follow the rotated brick bond. OBJ v becomes 1-v on import.
    walk = np.array(((76.8, 76.8), (179.2, -25.6), (179.2, 179.2))) / sqrt(2.0)
    court = _rj([_st_point(x, y) for x, y in ((-124.6, -12.0), (-47.8, -12.0), (-124.6, 26.4))])
    _bind(scene, root, rng, _SIDE, WALK, _resample(field, 2048, 2048, walk), (0.25, 0.25))
    _bind(scene, root, rng, PLAZA, PLAZA, _resample(field, 2048, 1024, court), (0.5, 1.0))
    _bind(scene, root, rng, _BAND, STONE, band, (0.25, 0.25))
    (root / _PATH).write_text(data, encoding="utf8", newline="\n")
    spec.update(obj_path=_PATH, materials=spec["materials"] + [_SIDE, _BAND])
    changed = scene.setdefault("r33_meshes", [])
    if spec["id"] not in changed:
        changed.append(spec["id"])
