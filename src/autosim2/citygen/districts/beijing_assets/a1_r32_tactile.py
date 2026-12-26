"""A1 guidance strips. Route around the existing tree aprons and bus queue.

Lengths are visual placement estimates in the Rongjing survey frame. Only
the six original through strips are retired. The short corner returns, A1
approach, R31 road paint and all original OBJ indices stay intact.
"""

from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r15_stone import PAVER, WALK, _uv
from .a1_r25_verge import _coordinate, _surface, _TILE
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point

_SIDE = "tactile_paving_yellow"
_DOT = "r32_decision_tile"
_PATH = "meshes/R32_Guidance.obj"
_BED = 0.1565  # reaches below the shallow patch courses at the skew corner joins
_TOP = 0.1655
_SPAN = ((-260.0, -148.2), (-107.8, 153.8), (184.2, 360.0))


def _warning(scene, folder):
    """Wear on the rounded bosses follows the R25 directional tile palette."""
    y, x = (np.indices((256, 256), dtype="f") + 0.5) / 256
    edge = np.minimum(0.5 - abs(x - 0.5), 0.5 - abs(y - 0.5))
    gap = np.clip((0.023 - edge) * 97, 0, 1)
    radius = np.hypot((x * 6) % 1.0 - 0.5, (y * 6) % 1.0 - 0.5)
    bump = np.clip((0.253 - radius) * 9.0, 0, 1)
    grit = np.random.default_rng(32313).standard_normal(x.shape, dtype="f")
    value = 5 * grit + 12 * bump - 18 * np.exp(-edge / 0.049)
    rgb = np.dstack([value + c for c in (185, 148, 66)])
    rgb += (np.array([96.0, 84.0, 74.0]) - rgb) * gap[..., None] * 0.89
    _surface(
        scene, folder, _DOT, rgb, bump * 1.45 - 0.46 * gap + 0.073 * grit, 197 + 5 * grit - 33 * bump, 0.47
    )


def _pt(xy, z=None):
    if z is None:
        s, r = xy
        # The six pre-existing transverse bay stripes rise to .168 m.
        # Ease over them, returning to the exact .1662 A1 spur elevation.
        z = _TOP
        if r > 0.0:
            if 104.99 < s < 132.86 or 136.0 < s < 151.71:
                z = 0.1714
            elif 134.27 < s < 134.73:
                z = 0.1662
    return (*_line_point(RJ_ORIGIN, RJ_BRG, *xy), z)


def _join(mb, start, end, tiles, warning=False, spur=False):
    """Pair successive right and left edges. Shared cuts have no internal caps."""
    a, b = start
    c, d = end
    top = [_pt(p) for p in (a, c, d, b)]
    material = _DOT if warning else _TILE
    repeat = 1.0 if warning else tiles / 14.0
    mb.add_quad(*top, material, uvs=((0.0, 0.012), (repeat, 0.012), (repeat, 0.988), (0.0, 0.988)))
    sides = [(d, b)] if spur else [(a, c), (d, b)]
    for p, q in sides:
        mb.add_quad(_pt(p, _BED), _pt(q, _BED), _pt(q), _pt(p), _SIDE)


def _route(mb, points, start_cut, end_cut):
    """Mitred edges at each turn. Trim a single dotted tile into the corner.

    Split long runs in whole 14-tile groups for compact, continuous UVs.
    The small steering correction at the overpass does not require a stop.
    """
    pts = np.array(points)
    vec = np.diff(pts, axis=0)
    along = vec / np.linalg.norm(vec, axis=1)[:, None]
    right = np.column_stack((-along[:, 1], along[:, 0]))
    cuts = [start_cut]
    warning = set()
    for i, p in enumerate(pts[1:-1], 1):
        n0, n1 = right[i - 1 : i + 1]
        dot = n0 @ n1
        if dot < 0.979:
            cuts.append(p - 0.29 * along[i - 1] + np.outer([0.22, -0.22], n0))
            warning.add(len(cuts) - 1)
            cuts.append(p + 0.29 * along[i] + np.outer([0.22, -0.22], n1))
        else:
            cuts.append(p + np.outer([0.22, -0.22], (n0 + n1) / (1 + dot)))
    cuts.append(end_cut)
    for index, (a, b) in enumerate(zip(cuts, cuts[1:])):
        length = np.linalg.norm((b - a).mean(axis=0))
        if index in warning:
            _join(mb, a, b, 1, warning=True)
            continue
        count = max(1, round(length / 0.42))
        edge = a
        for j in range(0, count, 14):
            k = min(j + 14, count)
            nxt = b if k == count else a + (b - a) * (k / count)
            _join(mb, edge, nxt, k - j)
            edge = nxt


def _cut(s, r):
    return np.array(((s, r + 0.22), (s, r - 0.22)))


def _make(returns, spur):
    mb = MeshBuilder()
    for side in (-1, 1):
        for index, (lo, hi) in enumerate(_SPAN):
            start = returns.get((side, lo), lo)
            end = returns.get((side, hi), hi)
            r = side * 16.65
            a, b = _cut(start, r), _cut(end, r)
            points = [(start, r), (lo + 1.45, r), (lo + 2.38, side * 17.58)]
            if side < 0 or index != 1:
                points.extend(((hi - 2.36, side * 17.58), (hi - 1.43, r), (end, r)))
                _route(mb, points, a, b)
                continue
            # Stay on the building side of the grate at 34. At 48 a waiting
            # passenger almost touches the tree. Use the free boarding apron
            # here, turning back between the last cycle (60.22) and tree 62.
            points.extend(
                (
                    (40.74, 17.58),
                    (43.30, 15.02),
                    (58.66, 15.02),
                    (61.22, 17.58),
                    (80.16, 17.58),
                    (80.85, 16.89),
                    (104.0, 16.89),
                    (105.0, 16.89),
                    (125.0, 16.89),
                    (132.77, 16.75),
                )
            )
            # Join the angled A1 approach on its actual two end vertices.
            # No overlapping yellow planes or end cap across the T junction.
            left, right = [_cut(s, y - 0.22) for s, y in spur]
            points.append(left.mean(axis=0))
            _route(mb, points, a, left)
            _join(mb, left, right, 1, warning=True, spur=True)
            _route(
                mb,
                [
                    right.mean(axis=0),
                    (136.09, 16.77),
                    (141.0, 16.89),
                    (150.0, 16.89),
                    (151.64, 16.81),
                    (end, r),
                ],
                right,
                b,
            )

    # The two skew junctions do not end exactly on the nominal rectangular
    # sidewalks. Back the exposed joints underneath the strip with the same
    # paving and UV grid. The short subcourse is below all existing surfaces.
    for (side, s), end in returns.items():
        if (end - s) * (-1 if s in (-107.8, 184.2) else 1) < 0.01:
            continue
        lo, hi = sorted((s, end))
        mat = WALK if side > 0 and s in (-107.8, 153.8) else PAVER
        p, q = sorted((side * 14.32, side * 19.6))
        pts = [_pt(c, 0.1575) for c in ((lo - 0.04, q), (hi + 0.04, q), (hi + 0.04, p), (lo - 0.04, p))]
        mb.add_quad(*pts, mat, uvs=_uv(mat, pts))
    return mb


def _extract(data):
    """Select by material, elevation, both end stations and both long edges."""
    head, *raw = data.split("\nusemtl ")
    xyz = np.fromstring(head.partition("\nv ")[2].split("\nvt ", 1)[0].replace("\nv ", " "), sep=" ")
    xyz = xyz.reshape(-1, 3) * 0.01
    sr = _coordinate(xyz, RJ_ORIGIN, RJ_BRG)
    groups = {}
    returns, spur = {}, set()
    removed = {}
    for block in raw:
        name, *lines = block.splitlines()
        keep = groups.setdefault(name, [])
        if name not in (_SIDE, _TILE):
            keep.extend(lines)
            continue
        for line in lines:
            if not line.startswith("f "):
                keep.append(line)
                continue
            v = [int(t.split("/")[0]) - 1 for t in line.split()[1:]]
            s, r = sr[v].T
            z = xyz[v, 2]
            side = 1 if r.mean() > 0 else -1
            edges = np.max(abs(abs(r - side * 16.65) - 0.22)) < 0.0001
            if edges and z.min() > 0.1599 and z.max() < 0.1656:
                span = (round(s.min(), 3), round(s.max(), 3))
                if span in _SPAN:
                    key = side, span, name
                    removed[key] = removed.get(key, 0) + 1
                    continue
                if name == _TILE and 1.9 < np.ptp(s) < 3.1:
                    for end in (-148.2, -107.8, 153.8, 184.2):
                        match = s[abs(s - end) < 0.95]
                        if len(match):
                            returns[side, end] = float(match[0])
            elif name == _TILE and np.min(z) > 0.1661:
                for i in v:
                    if abs(sr[i, 0] - 134.5) < 0.23 and abs(sr[i, 1] - 16.95) < 0.03:
                        spur.add(tuple(sr[i]))
            keep.append(line)
    expected = {(k, seg, slot): n for k in (-1, 1) for seg in _SPAN for slot, n in ((_SIDE, 6), (_TILE, 2))}
    if removed != expected or len(returns) != 8 or len(spur) != 2:
        raise ValueError(f"Changed Rongjing tactile layout: {removed}, {returns}, {spur}")
    return head, groups, _make(returns, sorted(spur))


def _append(head, groups, mb):
    # R31 keeps its own extra road vertices and appends additional vt after
    # vn. Preserve all those indices, each face and the existing slot order.
    nv, nt, nn = [head.count("\n" + tag + " ") for tag in ("v", "vt", "vn")]
    pos = head.index("\nvt ")
    verts = "".join(f"\nv {x * 100:.5f} {y * 100:.5f} {z * 100:.5f}" for x, y, z in mb._verts)
    extra = [head[:pos] + verts + head[pos:]]
    extra.extend(f"vn {x:.7f} {y:.7f} {z:.7f}" for x, y, z in mb._normals)
    extra.extend(f"vt {u:.7f} {v:.7f}" for u, v in mb._uvs)
    for name, faces in mb._faces_by_mat.items():
        dst = groups.setdefault(name, [])
        dst.extend("f " + " ".join(f"{i + nv}/{t + nt}/{n + nn}" for i, t, n in face) for face in faces)
    for mat, lines in groups.items():
        extra.extend(["usemtl " + mat, *lines])
    return "\n".join(extra) + "\n"


def finish_tactile(scene, folder):
    """After R31 paving, rebuilding only the six long Rongjing strips."""
    spec = next(m for m in scene["custom_meshes"] if m["id"] == "beijing_roads")
    if spec["obj_path"] == _PATH or _TILE not in spec["materials"]:
        return
    root = Path(folder)
    head, groups, mb = _extract((root / spec["obj_path"]).read_text(encoding="utf8"))
    _warning(scene, root)
    data = _append(head, groups, mb)
    if set(groups) != set(spec["materials"]) | {_DOT}:
        raise ValueError("Unexpected road material order")
    (root / _PATH).write_text(data, encoding="utf8", newline="\n")
    spec.update(obj_path=_PATH, materials=spec["materials"] + [_DOT])
    changed = scene.setdefault("r32_meshes", [])
    if spec["id"] not in changed:
        changed.append(spec["id"])
