"""Winter regrowth on the nine planted trees at the Han's Plaza forecourt.

Leave the pits, crowns, painted trunks and the R44 leaf clusters in place.
Use the original cut ends and branch triangles as the graft points. Only
the opaque growth is new. Shapes and dimensions are visual estimates.
"""

from math import atan2, cos, radians, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _point
from .a1_r09_environment import share_smooth_vertices
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal
from .a1_r27_grove import _read
from .a1_r29_canopy import _section
from .a1_r29_portrait import _compact
from .a1_r43_frontcourt import _TREES
from .roads_streetscape import RJ_BRG

_ID = "R56_Shelterbelt"
# Maximum additional spread from trunk centre, top of regrowth, and
# branch count. The two kerb trees are narrow, and the trees bracketing
# the entrance have been headed back below the raised display.
_GROWTH = (
    (1.91, 7.84, 7),
    (2.57, 9.78, 11),
    (2.16, 10.65, 8),
    (2.39, 9.05, 10),
    (1.87, 7.43, 6),
    (2.42, 9.38, 11),
    (2.01, 10.44, 8),
    (2.22, 8.88, 9),
    (1.94, 8.09, 8),
)


def _junction(mb, tris, idx, ground):
    """Grow a fluted collar across the angled seam at the primary fork."""
    trunk = tris[197:224:2, 2]
    centre = trunk.mean(axis=0)
    low = tris[196:224:2, 0].mean(axis=0)
    high = tris[453:474:2, 2].mean(axis=0)
    if np.linalg.norm(centre - tris[452:474:2, 0].mean(axis=0)) > 0.002:
        raise ValueError("Mismatched primary stem rings")
    r = np.linalg.norm(trunk - centre, axis=1).mean()
    rng = Random(56290 + idx)
    prev, v0 = None, 0.0
    phase = rng.uniform(0.0, tau)
    faces = mb._faces_by_mat.setdefault("r09_bark", [])
    start = len(faces)
    du = tau * r / (16 * 1.8)
    # Sweep across the junction in horizontal sections. Turning a tube
    # through this tight bend would fold its inner faces inside out.
    for dz, size in (
        (-0.21, 0.66),
        (-0.112, 0.973),
        (-0.037, 1.096),
        (0.034, 1.11),
        (0.097, 0.991),
        (0.156, 0.829),
        (0.223, 0.54),
    ):
        slope = low - centre if dz < 0 else high - centre
        p = centre + slope * (dz / slope[2])
        ring = []
        for j in range(16):
            a = j * tau / 16
            run = r * size * (1.0 + 0.048 * sin(5 * a + phase) + 0.024 * cos(3 * a + 2 * dz))
            ring.append(tuple(p + [run * cos(a), run * sin(a), 0.011 * cos(4 * a + phase)]))
        if prev:
            for j in range(16):
                u = phase / tau + j * du
                v = (dz + 0.21) / 1.8
                mb.add_quad(
                    prev[j - 1],
                    prev[j],
                    ring[j],
                    ring[j - 1],
                    "r09_bark",
                    uvs=((u, v0), (u + du, v0), (u + du, v), (u, v)),
                )
        prev, v0 = ring, (dz + 0.21) / 1.8

    # Share the shading normal across the seam while retaining the UV split.
    sums = {}
    for face in faces[start:]:
        for vi, _, ni in face:
            p = mb._verts[vi - 1]
            sums.setdefault(p, np.zeros(3))[:] += mb._normals[ni - 1]
    normals = {p: mb._add_vn(tuple(n / np.linalg.norm(n))) for p, n in sums.items()}
    for i in range(start, len(faces)):
        faces[i] = tuple((v, t, normals[mb._verts[v - 1]]) for v, t, _ in faces[i])

    # A few older, almost closed flush cuts below the first large knot.
    if idx not in (0, 1, 4, 7):
        return
    h = ground + rng.uniform(1.36, 1.64)
    width = rng.uniform(0.036, 0.058)
    yaw = radians(180.0 - RJ_BRG) + rng.uniform(-0.84, 0.88)
    prev = None
    for scale, d, mat in (
        (1.21, -0.016, None),
        (1.0, 0.009, "r09_bark"),
        (0.63, 0.016, "r09_bark"),
        (0.39, 0.006, "r29_scar"),
    ):
        ring = []
        for j in range(11):
            a = j * tau / 11
            size = scale * width * (1.0 + 0.105 * cos(3 * a))
            z = h + 1.56 * size * sin(a)
            point = _section(tris[:224], z)
            ring.append(point(yaw + size * cos(a) / r, d))
        if prev:
            for j in range(11):
                mb.add_quad(prev[j - 1], prev[j], ring[j], ring[j - 1], mat)
        prev = ring
    middle = _section(tris[:224], h)(yaw, 0.005)
    for j in range(11):
        mb.add_triangle(prev[j - 1], prev[j], middle, "dark_wood")


def _cuts(mb, bark, rng):
    """Roll an uneven wound margin over each existing seven-sided stub."""
    # R21._stem in R43: the two unpainted runs, six flares, then the pair
    # of three-span stubs. Extract true radii after R43 has tapered them.
    i = 8 * 2 * 14 + 6 * 2 * 2 * 6
    stubs = bark[i : i + 2 * 3 * 2 * 7].reshape(2, 3, 7, 2, 3, 3)
    for stub in stubs:
        edge = stub[2, :, 0, 0]
        end = stub[2, :, 1, 2].mean(axis=0)
        centre = edge.mean(axis=0)
        radius = np.linalg.norm(edge - centre, axis=1).mean()
        if not 0.035 < radius < 0.056 or not 0.006 < np.linalg.norm(end - centre) < 0.015:
            raise ValueError("Unexpected forecourt pruning topology")
        normal = np.cross(edge[0] - centre, edge[1] - centre)
        normal /= np.linalg.norm(normal)
        if np.dot(normal, end - centre) <= 0:
            raise ValueError("Inverted forecourt cut")
        tangent = np.cross((0.0, 0.0, 1.0), normal)
        tangent /= np.linalg.norm(tangent)
        up = np.cross(normal, tangent)
        rot = rng.uniform(0.0, tau)
        lip = rng.uniform(0.48, 0.77)
        high = rng.uniform(0.026, 0.041)
        prev = None
        # The first rim bites into the old branch and the recessed centre
        # is just beyond its tapered cap.
        for scale, depth, mat in (
            (0.66, -0.020, None),
            (1.24, 0.003, "r09_bark"),
            (1.07, high * 0.78, "r09_bark"),
            (lip, high, "r09_bark"),
            (lip * 0.76, 0.018, "r29_scar"),
            (lip * 0.41, 0.017, "dark_wood"),
        ):
            ring = []
            for j in range(11):
                a = j * tau / 11
                d = radius * scale * (1.0 + 0.114 * sin(3 * a + rot) + 0.065 * cos(5 * a - rot))
                rise = depth + 0.003 * sin(2 * a + rot) * scale
                ring.append(tuple(centre + normal * rise + d * (cos(a) * tangent + 1.13 * sin(a) * up)))
            if prev:
                for j in range(11):
                    mb.add_quad(prev[j - 1], prev[j], ring[j], ring[j - 1], mat)
            prev = ring
        for j in range(11):
            mb.add_triangle(prev[j - 1], prev[j], tuple(centre + normal * 0.015), "r29_scar")


def _spray(mb, rng, start, az, span, rise, pendant):
    """A broken leader with alternate short spurs and longer, finer tips."""
    u = rng.uniform
    turn = u(-0.61, 0.61)
    sag = u(0.13, 0.31) if pendant else u(-0.13, 0.04)
    pts = [start]
    for j in range(1, 5):
        t = j * 0.25
        a = az + (1.0 - t) * turn + u(-0.084, 0.084)
        pts.append(_shift(start, a, span * t, rise * t + sag * 4 * t * (1.0 - t)))
    _wood(mb, pts, [0.027, 0.022, 0.018, 0.012, 0.008], 5, rng.random())
    hand = rng.choice((-1, 1))
    for k, j in enumerate((1, 2, 3, 4, 4)):
        base = pts[j]
        a = az + hand * (-1) ** k * u(0.47, 1.37) if k != 4 else az + u(-0.26, 0.28)
        angle = u(-1.2, -0.36) if pendant and k != 1 else u(0.44, 1.41)
        length = u(0.33, 0.73) if k != 4 else u(0.46, 0.87)
        elbow = _shift(base, a, length * 0.56 * cos(angle), length * 0.56 * sin(angle))
        q = angle + u(-0.28, 0.17)
        end = _shift(elbow, a + u(-0.46, 0.46), length * 0.44 * cos(q), length * 0.44 * sin(q))
        _wood(mb, [base, elbow, end], [0.012, 0.008, 0.0057], 3, rng.random())
        for h in range(rng.choice((2, 3, 4))):
            b = a + (-1) ** h * u(0.36, 1.63)
            q = angle + u(-0.41, 0.52)
            run = u(0.074, 0.28)
            p = elbow if not h else end
            _terminal(mb, p, _shift(p, b, run * cos(q), run * sin(q)), 0.0048 if h else 0.006)


def _sightline(idx, x, y, z):
    """Keep shoots out of the sightlines to the elevated display and name.

    At the gaps between rows, the two trees beside the pickup and bus
    bays frame the mall sign. Protect a small margin around the panel
    along these three lines in street coordinates, independent of FOV.
    """
    if idx == 0:
        t = (y - 10.96) / (38.88 - 10.96)
        return np.any(
            (x < 20.25 + 37.75 * t + 0.13) & (z > 1.88 + 13.02 * t - 0.12) & (z < 1.88 + 17.6 * t + 0.12)
        )
    if idx in (4, 6):
        a, b = (43.10, 12.90) if idx == 4 else (42.03, 20.95)
        t = (y - b) / (40.5 - b)
        return np.any(
            (x > a + (79.31 - a) * t - 0.12)
            & (x < a + (91.64 - a) * t + 0.12)
            & (z > 1.66 + 14.63 * t - 0.12)
            & (z < 1.66 + 17.39 * t + 0.12)
        )
    return False


def _tree(mb, idx, path):
    x, y, ground, _, _, _, habit = _TREES[idx]
    centre = np.asarray(_point(x, y))
    spread, ceiling, count = _GROWTH[idx]
    rng = Random(56033 + 719 * idx)
    u = rng.uniform
    fields, _, groups = _read(path)
    v = np.asarray([line[2:].split() for line in fields[0]], dtype=float) * 0.01
    tris = v[groups["r09_bark"][:, :, 0]]
    _junction(mb, tris, idx, ground)
    _cuts(mb, tris, rng)
    woody = mb._faces_by_mat["r09_bark"]
    first_shoot = len(woody)

    # Attach to the actual thicker branches, even where the old street
    # clearance adjustment has bent the undersides of the crown upwards.
    mid = tris.mean(axis=1)
    radius = np.linalg.norm(mid[:, :2] - centre, axis=1)
    edge = np.linalg.norm(tris - np.roll(tris, 1, axis=1), axis=2)
    valid = (
        (mid[:, 2] > 4.13)
        & (mid[:, 2] < ceiling - 0.96)
        & (radius > 0.35)
        & (edge.min(axis=1) > 0.027)
        & (edge.max(axis=1) > 0.136)
    )
    knots = mid[valid]
    normals = np.cross(tris[valid, 1] - tris[valid, 0], tris[valid, 2] - tris[valid, 0])
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    phase = u(0.0, tau)
    yaw = radians(RJ_BRG)
    right = np.array([cos(yaw), -sin(yaw)])
    active = np.ones(len(knots), dtype=bool)
    grown = 0
    for j in range(12 * count):
        az = phase + 2.39996 * j + u(-0.29, 0.29)
        pendant = rng.random() < (0.47 if habit == "spreading" else 0.19)
        height = u(4.32, ceiling - 1.35) if pendant else u(4.25, ceiling - 1.67)
        goal = _shift((*centre, height), az, u(0.65, 1.51), 0.0)
        delta = np.asarray(goal[:2]) - knots[:, :2]
        side = delta / np.maximum(0.01, np.linalg.norm(delta, axis=1, keepdims=True))
        # Prefer bark faces that point outwards, then embed the shoot a
        # few millimetres into the wood instead of resting on its surface.
        score = np.sum((knots - goal) ** 2, axis=1) - 0.066 * np.sum(normals[:, :2] * side, axis=1)
        score[~active] = np.inf
        if not active.any():
            break
        i = score.argmin()
        start = knots[i] - 0.006 * normals[i]
        a = atan2(start[1] - centre[1], start[0] - centre[0]) + u(-0.54, 0.54)
        span = min(spread - np.linalg.norm(start[:2] - centre) - 0.15, u(0.69, 1.46))
        if span < 0.41:
            continue
        rise = u(-0.15, 0.44) if pendant else u(0.46, 1.79)
        if habit == "pruned" and not pendant:
            span *= 0.64
        # Keep an entire shoot or none of it. No cropped tips or floating
        # ends, no deformation of the existing bark or the R44 leaf cards.
        before = [len(g) for g in (mb._verts, mb._uvs, mb._normals, mb._faces_by_mat["r09_bark"])]
        _spray(mb, rng, tuple(start), a, span, rise, pendant)
        pts = np.asarray(mb._verts[before[0] :])
        offset = pts[:, :2] - centre
        z = pts[:, 2]
        out = np.linalg.norm(offset, axis=1).max() > spread + 0.37
        road = np.any((y + offset @ right < 14.68) & (z < 5.19))
        crosses = _sightline(idx, x + offset @ [sin(yaw), cos(yaw)], y + offset @ right, z)
        if road or out or crosses or z.min() < ground + 3.13 or z.max() > ceiling:
            for group, n in zip((mb._verts, mb._uvs, mb._normals, mb._faces_by_mat["r09_bark"]), before):
                del group[n:]
            continue
        active &= np.linalg.norm(knots - start, axis=1) > 0.39
        grown += 1
        if grown == count:
            break
    if grown < (count + 1) // 2:
        raise ValueError(f"Too few lateral branches on court tree {idx}")
    mb._faces_by_mat.setdefault("r34_limb", []).extend(woody[first_shoot:])
    del woody[first_shoot:]
    return grown


def finish_shelterbelt(scene, folder):
    if scene.get("r56_shelterbelt") or not scene.get("r43_frontcourt", {}).get("trees"):
        return
    root = Path(folder)
    meshes = {m["id"]: m for m in scene["custom_meshes"]}
    mb = MeshBuilder(_ID)
    branches = [
        _tree(mb, i, root / meshes[f"R43_CourtTree_{i}"]["obj_path"]) for i in range(len(_GROWTH))
    ]
    if not set(mb.materials_used) <= scene["materials"].keys():
        raise ValueError("Missing forecourt bark material")
    share_smooth_vertices(mb)
    _compact(mb)
    path = f"meshes/{_ID}.obj"
    mb.export_obj(root / path)
    scene["custom_meshes"].append(
        dict(
            id=_ID, category="vegetation", obj_path=path, materials=mb.materials_used, source="generated"
        )
    )
    template = next(a for a in scene["vegetation"] if a["id"] == "R43_CourtTree_0")
    scene["vegetation"].append(dict(template, id=_ID, mesh_id=_ID, material="r34_limb", tags=[_ID]))
    for k in ("r56_meshes", "r09_import_normals", "nanite_meshes"):
        scene.setdefault(k, []).append(_ID)
    scene["r56_shelterbelt"] = dict(
        trees=len(branches),
        cuts=2 * len(branches) + 4,
        laterals=sum(branches),
        triangles=mb.triangle_count,
        estimated=True,
    )
    cam = next(c for c in scene["cameras"] if c["id"] == "MallKerb")
    scene["cameras"].append(
        dict(
            cam,
            id="MallPlaneTree",
            position_en_m=[*_point(36.3, 24.42), 0.0],
            height_above_surface_m=1.79,
            bearing_deg=201.1,
            pitch_deg=18.6,
            hfov_deg=79.0,
            description="Winter pruning on the entrance court seen past the pickup bays",
        )
    )
