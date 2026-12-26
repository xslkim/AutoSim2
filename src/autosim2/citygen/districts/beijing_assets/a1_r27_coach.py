"""R27. Seated winter commuters for the R20 shuttle, in vehicle-local metres.

The side panes are already single outward surfaces. Leave the R26 normal maps,
the exterior, the CC0 driver head, the wheel rig, and its animation intact.
"""

from collections import Counter
from math import cos, sin, radians
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r14_bus as bus
from . import a1_r20_shuttle as shuttle
from .a1_r13_mall import _retain
from .a1_r14_commuters import _head


# Existing R14 seat centres, seat height, original head style and coat.
_SEATS = (
    (-2.971, -0.723, 1.138, 2, "r12_jacket"),
    (-2.971, 0.249, 1.138, 1, "ped_cloth_dark"),
    (-0.961, 0.726, 1.005, 2, "r12_jacket"),
    (0.545, 0.726, 1.005, 1, "ped_cloth_dark"),
    (0.028, -0.714, 1.006, 0, "cycle_slate"),
    (2.616, 0.505, 1.046, 0, "r12_cabin"),
)


def _part(mesh):
    return bus._Part(mesh, (0.0, 0.0), 0.0, 90.0)


def _old_figures():
    """Only subtract the generated R14 bodies that survived the R20 face swap."""
    result = Counter()
    for x, y, z, style, coat in _SEATS:
        driving = x > 2
        body = MeshBuilder()
        bus._occupant(_part(body), x, y, z, style, coat, driving)
        for key, faces in body._faces_by_mat.items():
            for face in faces:
                xyz = [body._verts[v - 1] for v, _, _ in face]
                if driving and all(
                    2.485 < i < 2.795 and 0.381 < j < 0.629 and 1.522 < k < 1.895 for i, j, k in xyz
                ):
                    continue
                result[(key, *(f"v {i * 100:.3f} {j * 100:.3f} {k * 100:.3f}" for i, j, k in xyz))] += 1
    return result


_COATS = ("r12_jacket", "r18_spruce", "r18_rust", "r18_oat", "r12_jacket", "r24_navy")
# Neck-relative yaw, chin drop, stature. The two people facing down hold phones.
_POSES = (
    (-20.0, 9.0, 0.974),
    (16.0, 5.0, 0.955),
    (8.0, 27.0, 1.0),
    (29.0, -2.0, 0.981),
    (-5.0, 31.0, 1.0),
    (0.0, 0.0, 1.0),
)


def _passenger_head(p, style, index):
    """Use the same eye and face atlases as the platform crowd. Omit tiny hair
    strands behind the glazing and pitch each neck around its collar."""
    local = MeshBuilder()
    _head(_part(local), style, neck_fit=True)
    yaw, down, _ = _POSES[index]
    a, b = radians(yaw), radians(down)

    def pose(x, y, z):
        dx = cos(b) * x + sin(b) * (z - 0.513)
        return p.p(
            0.019 + cos(a) * dx - sin(a) * y,
            sin(a) * dx + cos(a) * y,
            0.513 + cos(b) * (z - 0.513) - sin(b) * x,
        )

    points = [pose(*pt) for pt in local._verts]
    for name, faces in local._faces_by_mat.items():
        if name.startswith(("r14_lock", "r14_root")):
            continue
        for tri in faces:
            p.mb.add_triangle(
                *(points[v - 1] for v, _, _ in tri), name, uvs=tuple(local._uvs[t - 1] for _, t, _ in tri)
            )


def _torso(p, index, cloth):
    collar = "r12_canvas" if index in (0, 2, 4) else "ped_cloth_dark"
    p.shell(
        cloth,
        [
            (-0.014, -0.015, 0.0, 0.157, 0.156),
            (0.048, -0.002, 0.0, 0.162, 0.182),
            (0.11, -0.011, 0.0, 0.145, 0.184),
            (0.244, -0.006, 0.0, 0.137, 0.176),
            (0.365, -0.009, 0.0, 0.151, 0.191),
            (0.421, -0.014, 0.0, 0.141, 0.19),
            (0.46, -0.008, 0.0, 0.123, 0.167),
            (0.489, 0.019, 0.0, 0.086, 0.119),
        ],
        18,
        0.83,
    )
    p.shell(
        collar,
        [
            (0.46, 0.014, 0.0, 0.118, 0.134),
            (0.489, 0.017, 0.0, 0.117, 0.128),
            (0.518, 0.021, 0.0, 0.098, 0.101),
            (0.535, 0.025, 0.0, 0.078, 0.085),
        ],
        16,
    )
    # A gathered placket and a small zip pull follow the chest profile.
    zipline = (
        (0.145, 0.0, 0.063),
        (0.129, 0.0, 0.225),
        (0.144, 0.0, 0.367),
        (0.124, 0.0, 0.444),
        (0.122, 0.0, 0.495),
    )
    for a, b in zip(zipline, zipline[1:]):
        p.link(collar, a, b, 0.006)
    p.box(0.126, -0.004, 0.432, 0.007, 0.008, 0.025, bus.TRIM)
    if index == 5:
        # Webbing follows the driver from the outer seatback to the inner hip.
        belt = (
            (-0.215, 0.183, 0.517),
            (-0.046, 0.15, 0.468),
            (0.071, 0.127, 0.436),
            (0.138, 0.067, 0.356),
            (0.143, 0.009, 0.293),
            (0.126, -0.065, 0.204),
            (0.093, -0.135, 0.102),
            (-0.014, -0.181, 0.049),
        )

        def edges(point):
            x, y, z = point
            return p.p(x, y + 0.016, z - 0.014), p.p(x, y - 0.016, z + 0.014)

        for a, b in zip(belt, belt[1:]):
            u, v = edges(a)
            w, t = edges(b)
            p.mb.add_quad(u, v, t, w, "ped_cloth_dark")
        p.box(0.132, -0.102, 0.342, 0.007, 0.069, 0.04, "r12_canvas")
        p.box(0.138, -0.102, 0.367, 0.003, 0.06, 0.009, "r24_navy")


def _sleeve(p, d, elbow, wrist, cloth):
    shoulder = (0.001, d * 0.158, 0.398)
    p.oval(cloth, *shoulder, 0.088, 0.073, 0.068, 10)
    p.link(cloth, shoulder, elbow, 0.075, 0.06, 12)
    p.oval(cloth, *elbow, 0.063, 0.062, 0.059, 10)
    p.link(cloth, elbow, wrist, 0.062, 0.036, 12)
    cuff = tuple(a + 0.795 * (b - a) for a, b in zip(elbow, wrist))
    p.link("ped_cloth_dark", cuff, wrist, 0.044, 0.039, 12)


def _hands(p, d, index, skin, cloth):
    if index == 5:
        # R14 steering rim, parameterised at the old 20 degree polygon nodes.
        a = radians(d * 60.0)
        grip = (
            2.972 + 0.082 * cos(a) - 2.616,
            0.504 + 0.171 * sin(a) - 0.505,
            1.356 + 0.15 * cos(a) - 1.046,
        )
        x, y, z = grip
        wrist = (x - 0.063, y + 0.025 * d, z - 0.041)
        _sleeve(p, d, (0.151, d * 0.185, 0.178), wrist, cloth)
        p.link(skin, wrist, (x - 0.021, y + d * 0.013, z), 0.03, 0.034, 9)
        p.oval(skin, x - 0.017, y + d * 0.013, z, 0.033, 0.028, 0.046, 10)
        # Curl the fingers over the outside of the rim and close the thumb.
        for k in range(4):
            offset = (k - 1.5) * 0.016
            u, v, w = x + 0.4 * offset, y - 0.5 * d * offset, z + 0.767 * offset
            a = (u - 0.017, v + 0.025 * d, w)
            b = (u + 0.014, v + 0.022 * d, w + 0.004)
            p.link(skin, a, b, 0.01, 0.009, 7)
            p.link(skin, b, (u + 0.023, v + 0.003 * d, w - 0.006), 0.009, 0.007, 7)
        p.link(skin, (x - 0.033, y, z + 0.009), (x - 0.011, y - 0.017 * d, z + 0.022), 0.014, 0.01, 8)
        return
    if index in (2, 4):
        wrist = (0.262, d * 0.074, 0.215)
        _sleeve(p, d, (0.119, d * 0.167, 0.171), wrist, cloth)
        p.link(skin, wrist, (0.308, d * 0.042, 0.258), 0.027, 0.023, 8)
        p.oval(skin, 0.308, d * 0.042, 0.26, 0.025, 0.017, 0.044)
        p.link(skin, (0.299, d * 0.039, 0.253), (0.297, d * 0.008, 0.281), 0.012, 0.009)
        if d > 0:
            p.box(0.311, 0.0, 0.216, 0.014, 0.075, 0.145, "ped_cloth_dark")
            p.box(0.302, 0.0, 0.226, 0.005, 0.067, 0.126, "r12_lens")
            p.box(0.319, -0.018, 0.326, 0.004, 0.02, 0.027, bus.BLACK)
    else:
        wrist = (0.239, d * 0.11, 0.125)
        _sleeve(p, d, (0.062, d * 0.168, 0.176), wrist, cloth)
        p.link(skin, wrist, (0.313, d * 0.086, 0.114), 0.026, 0.023, 9)
        p.oval(skin, 0.298, d * 0.091, 0.109, 0.059, 0.031, 0.025)


def _legs(p, d, index, ground):
    # Leg length accounts for seat heights. Rear passengers use a raised
    # platform ahead of the rear bulkhead. Both shoes end above that deck.
    knee = (0.291, d * 0.083, 0.009)
    ankle = (0.309, d * 0.085, ground + 0.083)
    p.link("ped_cloth_dark", (0.003, d * 0.079, 0.035), knee, 0.084, 0.069, 12)
    p.oval("ped_cloth_dark", *knee, 0.068, 0.071, 0.067)
    p.link("ped_cloth_dark", knee, ankle, 0.065, 0.047, 12)
    # Keep the driver's toes behind the console and over the pedal faces.
    x = 0.337 if index == 5 else 0.359
    p.shell(
        bus.BLACK,
        [
            (ground, x, d * 0.085, 0.096, 0.048),
            (ground + 0.018, x, d * 0.085, 0.101, 0.053),
            (ground + 0.064, x - 0.004, d * 0.085, 0.096, 0.051),
            (ground + 0.091, 0.317, d * 0.085, 0.056, 0.049),
        ],
        12,
        0.68,
    )


def _riders():
    mesh = MeshBuilder()
    b = _part(mesh)
    # Low rear riser behind the wheel wells, two driver's pedals.
    b.box(-2.981, 0.0, 0.548, 0.872, 1.876, 0.129, "r12_cabin")
    b.box(-2.559, 0.0, 0.676, 0.027, 1.869, 0.006, bus.TRIM)
    for d in (-1, 1):
        b.box(2.958, 0.505 + d * 0.085, 0.548, 0.18, 0.104, 0.054, bus.BLACK)
    for i, (x, y, z, style, _) in enumerate(_SEATS):
        scale = _POSES[i][2]
        p = bus._Part(mesh, (x, y), z, 90.0, scale)
        if i != 5:
            _passenger_head(p, style, i)
        cloth = _COATS[i]
        _torso(p, i, cloth)
        ground = 0.677 if i < 2 else (0.602 if i == 5 else 0.548)
        for d in (-1, 1):
            _legs(p, d, i, (ground - z) / scale)
            _hands(p, d, i, f"r14_skin_{style}", cloth)
    # Driver's horn pad and turn indicator combine with the old steering rim.
    b.oval(bus.BLACK, 2.962, 0.504, 1.359, 0.042, 0.077, 0.056, 12)
    b.link(bus.BLACK, (3.013, 0.514, 1.311), (2.99, 0.73, 1.34), 0.009)
    b.link("r12_cabin", (2.99, 0.708, 1.337), (2.984, 0.759, 1.348), 0.017)
    bus._smooth(mesh)
    bus.share_smooth_vertices(mesh)
    return mesh


def _append(target, source):
    # Do not re-smooth the R20 glazing, body return edges, or head lamp optics.
    dv, dt, dn = len(target._verts), len(target._uvs), len(target._normals)
    target._verts.extend(source._verts)
    target._uvs.extend(source._uvs)
    target._normals.extend(source._normals)
    for mat, faces in source._faces_by_mat.items():
        group = target._faces_by_mat.setdefault(mat, [])
        group.extend(tuple((v + dv, t + dt, n + dn) for v, t, n in face) for face in faces)


def finish_coach(scene, folder):
    """Update the seated figures in the existing R14 actor. No new wheel actors."""
    spec = next(t for t in scene["custom_meshes"] if t["id"] == bus.BODY)
    rel = "meshes/R27_Shuttle.obj"
    if spec["obj_path"] == rel:
        return
    folder = Path(folder)
    discard = _old_figures()
    coach = MeshBuilder(bus.BODY)
    _retain(coach, (folder / spec["obj_path"]).read_text(encoding="utf8"), discard)
    if any(discard.values()):
        raise ValueError("Expected R20 shuttle interior with the R14 seat layout")
    _append(coach, _riders())
    xyz = np.asarray(coach._verts)
    if not np.allclose([xyz.min(0), xyz.max(0)], shuttle.EXPECTED, atol=1e-5, rtol=0.0):
        raise ValueError("R27 shuttle exterior bounds changed")
    if len(coach.materials_used) > 60 or set(coach.materials_used) - scene["materials"].keys():
        raise ValueError("Invalid R27 shuttle material slots")
    coach.export_obj(folder / rel)
    spec.update(obj_path=rel, materials=coach.materials_used)
    scene.setdefault("r27_meshes", []).append(bus.BODY)
