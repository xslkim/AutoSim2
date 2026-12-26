"""Small office forecourt at the far end of the station promenade.

Estimated landscape design only. The existing R57 door, glazing and the
R55 clear route determine the positions. All coordinates are in Rongjing
metres. No changes to the through route, previous paving or tower meshes.
"""

from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r17_evergreen as garden
from .a1_r06_greenery import _point
from .a1_r06_surfaces import _field
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal
from .a1_r21_street_trees import _leaf
from .a1_r25_verge import _surface
from .a1_r43_frontcourt import _box
from .roads_streetscape import RJ_BRG

_ID = "R61_OfficeCourt"
_STONE = "r61_walk_stone"
_WOOD = "r61_oiled_ash"
_CASE = "r42_ink_metal"
_RIM = "r15_flame_granite"
_LIP = "r26_granite_band"
_METAL = "r15_satin"
_GRADE = 0.174
# s, r, length, direction of seat (s+, s-, or r-), tree height.
# A separate planting pocket sits in front of the nearer right-hand wing.
_BEDS = (
    (126.59, 199.67, 4.23, -1, 0.0),
    (114.18, 206.02, 4.89, 1, 3.57),
    (126.62, 214.16, 4.09, -1, 3.07),
    (105.75, 202.53, 5.13, 0, 3.92),
)


def _finish(scene, root):
    """One continuous stone layout. Duller margins, washed joints, worn tracks."""
    rng = np.random.default_rng(61083)
    w, h = 1024, 2048
    x = (np.arange(w, dtype="f")[None, :] + 0.5) * 16.0 / w
    y = (np.arange(h, dtype="f")[:, None] + 0.5) * 27.6 / h
    grit = rng.standard_normal((h, w), dtype="f")
    stone = _field(rng, w, h, 398, 749)
    patch = _field(rng, w, h, 18, 31)
    # 800 by 600 mm main slabs with smaller staggered perimeter setts.
    side = abs(x - 8.0) > 4.0
    course = np.floor(y / 0.6).astype(int)
    u = np.where(side, x / 0.4 + 0.5 * (course % 2), x / 0.8)
    v = y / 0.6
    tile = rng.uniform(-8.0, 8.0, (46, 41)).astype("f")[course, u.astype(int)]
    seam = np.minimum(
        np.minimum(u % 1, 1 - u % 1) * np.where(side, 0.4, 0.8), np.minimum(v % 1, 1 - v % 1) * 0.6
    )
    joint = np.clip((0.013 - seam) / 0.012, 0.0, 1.0).astype("f")
    margin = np.abs(abs(x - 8.0) - 4.0)
    cross = np.minimum(abs(y - 1.8), abs(y - 24.0))
    border = (margin < 0.149) | ((cross < 0.091) & (abs(x - 8.0) < 4.0))
    edge = (margin < 0.036) | (abs(margin - 0.123) < 0.011)
    # Scuffed fan leading to the two middle leaves of the glazed doors.
    worn = np.exp(-(((x - 8.0 + 0.22 * patch) / (0.93 + 0.042 * (27.6 - y))) ** 2))
    worn *= 0.52 + 0.48 * np.exp(-(((y - 25.0) / 3.6) ** 2))
    wet = np.clip(0.26 + 0.22 * patch + 0.13 * _field(rng, w, h, 56, 87), 0.0, 1.0)
    salt = np.maximum(0.0, stone + 0.34 * grit - 1.46)
    tone = (
        153.0
        + tile
        + 6.8 * grit
        + 4.9 * patch
        + 6.1 * stone
        - 24.0 * joint
        - 11.0 * side
        - 43.0 * border
    )
    tone += 11.0 * edge - 14.0 * wet + 8.3 * worn + 13.0 * salt

    # Grit collecting along the plant beds and the canopy drip line.
    stain = np.zeros_like(tone)
    for s, r, length, side, _ in _BEDS:
        if not side:
            continue
        dx = np.maximum(0.0, abs(x + 112.0 - s) - 0.751)
        dy = np.maximum(0.0, abs(y + 195.6 - r) - 0.5 * length)
        stain += np.exp(-((dx * dx + dy * dy) / 0.038))
    stain += 0.71 * np.exp(-(((y - 25.17) / 0.162) ** 2)) * (abs(x - 8.0) < 4.3)
    # Small clusters of heel scuffs and pale chips, with extra traffic
    # in front of the benches and within the turning area at the doors.
    marks = Image.new("L", (w, h))
    brush = ImageDraw.Draw(marks)
    scuff = Random(61292)
    for i in range(409):
        px = scuff.uniform(5.0, w - 6.0)
        py = scuff.uniform(7.0, h - 9.0)
        if i < 122:
            px = scuff.gauss(w * 0.5, w * 0.092)
            py = scuff.gauss(h * 0.882, h * 0.05)
        a = scuff.uniform(-0.88, 0.88)
        for _ in range(scuff.randint(2, 5)):
            cx, cy = px + scuff.gauss(0.0, 3.0), py + scuff.gauss(0.0, 4.0)
            size = scuff.uniform(0.94, 8.13)
            brush.line(
                (cx, cy, cx + size * sin(a), cy + size * cos(a)), fill=scuff.randint(11, 47), width=1
            )
    scars = np.asarray(marks, dtype="f")
    tone -= stain * (19.0 + 3.1 * grit + 4.8 * patch) + scars
    rgb = np.stack((tone + 3.0 - 6.0 * border, tone + 0.8, tone - 5.0 + 8.0 * border), axis=2)
    relief = 0.16 * stone + 0.09 * grit - 1.71 * joint + 0.18 * salt - 0.008 * scars
    _surface(
        scene,
        root,
        _STONE,
        rgb,
        relief,
        204.0 + 6.0 * grit - 23.0 * wet - 15.0 * worn + 21.0 * joint - 6.0 * scars**0.5 - 13.0 * stain,
        0.42,
    )

    # Longitudinal grain and oil worn off the exposed bench slats.
    w, h = 512, 128
    grain = _field(rng, w, h, 7, 102)
    drift = _field(rng, w, h, 6, 27)
    p = np.arange(h, dtype="f")[:, None]
    line = 3.4 * np.sin(0.77 * p + 0.46 * drift + 1.38 * _field(rng, w, h, 4, 5))
    value = 10.0 * grain + 6.0 * drift + line + 5.0 * rng.standard_normal((h, w), dtype="f")
    rgb = np.stack((138.0 + value, 88.0 + value * 0.79, 55.0 + value * 0.62), axis=2)
    _surface(scene, root, _WOOD, rgb, 0.18 * grain + 0.04 * drift, 163.0 + value * 0.45, 0.28)


def _apron(mb):
    # Keep the 160 mm herringbone under the new surface. The outer edges
    # taper through 14 mm over 350 mm. No vertical step on the entry path.
    xs = (112.0, 112.35, 116.12, 116.47, 123.43, 123.78, 127.65, 128.0)
    ys = (195.6, 195.95, 222.85, 223.2)

    def corner(x, y):
        low = x in (xs[0], xs[-1]) or y == ys[0] or (y == ys[-1] and not 116.47 <= x <= 123.43)
        z = 0.16 if low else _GRADE
        return (*_point(x, y), z), ((x - 112.0) / 16.0, 1.0 - (y - 195.6) / 27.6)

    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            p, uv = zip(corner(a, c), corner(a, d), corner(b, d), corner(b, c))
            # Diagonal through the inner vertex avoids a coplanar half
            # triangle on either corner of the old surface.
            if p[1][2] + p[3][2] > p[0][2] + p[2][2]:
                p = p[1:] + p[:1]
                uv = uv[1:] + uv[:1]
            mb.add_quad(*p, _STONE, uvs=uv)

    def lip(x, y):
        return (*_point(x, y), 0.16 if x in (116.12, 123.78) else _GRADE)

    # Meet the door glass at r=223.973 with a five-millimetre overlap.
    for a, b in zip(xs[2:5], xs[3:6]):
        mb.add_quad(lip(a, 223.2), lip(a, 223.978), lip(b, 223.978), lip(b, 223.2), _LIP, uv_scale_m=3.8)

    # A narrow drain intercepts the canopy drip. Ribs and sides finish
    # within 5 mm of the surrounding path, including on the centre line.
    _box(mb, 119.95, 220.77, 0.154, 8.204, 0.127, 0.022, _CASE)
    for d in (-0.062, -0.021, 0.021, 0.062):
        _box(mb, 119.95, 220.77 + d, 0.175, 8.198, 0.011, 0.003, _METAL)
    for j in range(18):
        _box(mb, 115.884 + j * 0.479, 220.77, 0.175, 0.017, 0.118, 0.0035, _METAL)
    # Recessed scraper mat and flush satin rails end before the door stile.
    _box(mb, 119.95, 222.98, 0.152, 5.67, 1.589, 0.025, _CASE)
    for i in range(28):
        y = 222.221 + i * 0.056
        _box(mb, 119.95, y, 0.176, 5.618, 0.012, 0.004, _METAL)
    for x in (117.124, 119.95, 122.776):
        _box(mb, x, 222.98, 0.175, 0.023, 1.598, 0.006, _LIP)


def _tree(mb, rng, base, height):
    """Multiple low winter leaders with broken tips, no opaque crown mass."""
    u = rng.uniform
    phase = u(0.0, tau)
    neck = _shift(base, phase, 0.054, 0.312)
    _wood(mb, [base, neck], [0.112, 0.081], 7, rng.random())
    for i in range(5):
        az = phase + i * 2.402 + u(-0.23, 0.29)
        rise = height * (0.707 if i == 0 else u(0.468, 0.657))
        reach = u(0.314, 0.751)
        axis = [neck]
        for t in (0.227, 0.489, 0.723, 1.0):
            theta = az + u(-0.114, 0.114)
            axis.append(_shift(neck, theta, reach * t**0.71, rise * t))
        _wood(mb, axis, [0.045, 0.039, 0.031, 0.022, 0.011], 5, rng.random())
        for j in range(1, 5):
            yaw = az + (-1) ** j * u(0.33, 1.66)
            p = axis[j]
            mid = _shift(p, yaw, u(0.119, 0.265), height * u(0.041, 0.107))
            end = _shift(mid, yaw + 0.211, u(0.068, 0.237), height * u(0.077, 0.124))
            _wood(mb, [p, mid, end], [0.018, 0.011, 0.0046], 4, rng.random())
            for k, point in enumerate((p, mid, mid, end, end)):
                turn = yaw + (-1) ** k * u(0.53, 1.624)
                elbow = _shift(point, turn, u(0.072, 0.161), u(0.09, 0.286))
                _wood(mb, [point, elbow], [0.0062, 0.0037], 3, rng.random())
                for side in (-1, 1):
                    direction = turn + side * u(0.316, 0.982)
                    tip = _shift(elbow, direction, u(0.072, 0.137), u(0.116, 0.306))
                    _terminal(mb, elbow, tip, 0.0034)

                    if k % 2:
                        spur = tuple(0.44 * x + 0.56 * y for x, y in zip(elbow, tip))
                        _terminal(
                            mb,
                            spur,
                            _shift(spur, direction + side * 1.21, u(0.08, 0.149), u(0.041, 0.113)),
                            0.0024,
                        )
                    if rng.random() < 0.178:
                        _leaf(mb, rng, tip, direction, u(0.047, 0.083), True)


def _bench(mb, box, pt, base, offset):
    """Slatted edge bench fixed to the stone and a pair of steel brackets."""
    for axis in (-0.819, 0.819):
        x = offset + axis
        box(x, 0.823, 0.231, 0.102, 0.288, 0.138, _CASE)
        box(x, 0.941, 0.367, 0.086, 0.479, 0.051, _CASE)
        box(x, 0.944, 0.398, 0.094, 0.473, 0.028, _METAL)
        box(x, 1.119, 0.415, 0.044, 0.039, 0.184, _CASE)
        box(x, 0.731, 0.416, 0.044, 0.039, 0.183, _CASE)
        box(x, 0.923, 0.596, 0.048, 0.432, 0.038, _WOOD)
    for j in range(6):
        r = 0.747 + j * 0.076
        box(offset, r, 0.421, 2.179, 0.067, 0.043, _WOOD)
        for axis in (-0.966, 0.966):
            mb.add_cylinder(
                *pt(offset + axis, r), base + 0.463, 0.0065, 0.0065, 0.0027, _METAL, segments=6
            )


def _island(mb, chunk, index, s, r, length, facing, height):
    # Local u runs along the rim. +d points to the seat and the clear walk.
    def pt(u, d):
        return _point(s + facing * d, r + u) if facing else _point(s + u, r - d)

    bearing = RJ_BRG + (90.0 if facing else 0.0)
    z = _GRADE if facing else 0.16

    def box(x, y, b, span, w, h, mat):
        start = len(mb._uvs)
        mb.add_box(
            *pt(x, y),
            z + b,
            span,
            w,
            h,
            mat,
            bearing_deg=bearing,
            bottom=b > 0.0,
            uv_scale_m=2.19 if mat == _WOOD else 1.79,
        )
        if mat in (_WOOD, _RIM, "r26_honed_granite"):
            # Each slat or coping gets a separate cut of its material.
            du = (1.31 * x + 0.23 * index) % 1.0
            dv = (2.17 * y + 0.756 * x + 0.52 * index) % 1.0
            across = 4.35 if mat == _WOOD else 1.0
            for k in range(start, len(mb._uvs)):
                u, v = mb._uvs[k]
                mb._uvs[k] = (du + u, dv + across * v)

    # Backing below individually jointed flamed stone pieces. Low reveal
    # and overhanging lip cast shadows above the walking surface.
    box(0.0, 0.0, -0.021, length - 0.091, 1.419, 0.302, _LIP)
    box(0.0, 0.0, 0.264, length - 0.268, 1.243, 0.049, "r43_mulch")
    count = round(length / 0.81)
    step = (length - 0.292) / count
    for side in (-1, 1):
        end = side * (length - 0.147) * 0.5
        box(end, 0.0, 0.048, 0.147, 1.493, 0.268, _RIM)
        box(end, 0.0, 0.314, 0.153, 1.526, 0.054, "r26_honed_granite")
        for j in range(count):
            a = (j + 0.5 - count * 0.5) * step
            box(a, 0.679 * side, 0.048, step - 0.007, 0.139, 0.268, _RIM)
            box(a, 0.679 * side, 0.314, step - 0.008, 0.165, 0.054, "r26_honed_granite")
    if index != 2:
        _bench(mb, box, pt, z, -0.208 if index else 0.31)

    rng = Random(61276 + index * 439)
    u = rng.uniform
    trunk = 0.667 if index == 1 else -0.846
    if height:
        _tree(mb, rng, (*pt(trunk, -0.071), z + 0.271), height)
    plants = count * 2 + 3
    for j in range(plants):
        x = ((j + 0.5) / plants - 0.5) * (length - 0.56)
        for side in (-1, 1):
            d = side * u(0.137, 0.274 if side > 0 else 0.325)
            if height and (x - trunk) ** 2 + (d + 0.071) ** 2 < 0.159:
                continue
            p = (*pt(x + u(-0.064, 0.064), d), z + 0.302)
            if rng.random() < 0.148:
                garden._tussock(mb, rng, p, u(0.22, 0.401))
                continue
            scale = u(0.307, 0.519) if index else u(0.31, 0.487)
            start = u(0.0, tau)
            colour = rng.choice((0, 1, 3, 4, 5))
            for branch in range(5):
                yaw = start + branch * 2.401 + u(-0.31, 0.29)
                q = _shift(p, yaw, scale * u(0.123, 0.321), scale * u(0.218, 0.443))
                _wood(mb, [p, q], [0.009, 0.004], 3, rng.random())
                reach = scale * u(0.637, 0.934)
                slot = colour if branch % 2 else rng.choice((0, 1, 4, 5, 6))
                garden._fan(chunk, rng, q, yaw, u(0.482, 1.405), reach, 0.892 * reach, slot)
    chunk._faces_by_mat["r48_spindle"] = chunk._faces_by_mat.pop(garden._FAN)
    # Trapped leaves are local to the edge. Nothing projects into the door.
    for _ in range(59):
        a = u(-0.41, 0.41) * length
        d = rng.choice((-1, 1)) * u(0.764, 0.926)
        _leaf(mb, rng, (*pt(a, d), z - 0.0006), u(0.0, tau), u(0.042, 0.095), False)


def _bollards(mb):
    """Recessed opal lantern behind three guards. No added light actors."""
    for s, r in ((114.93, 200.7), (125.35, 204.83), (114.95, 213.7), (125.29, 218.53)):

        def pole(b, a, c, h, mat):
            mb.add_cylinder(*_point(s, r), _GRADE + b, a, c, h, mat, segments=12)

        pole(-0.013, 0.151, 0.149, 0.064, _LIP)
        pole(0.049, 0.123, 0.123, 0.039, _METAL)
        pole(0.086, 0.091, 0.084, 0.529, _CASE)
        pole(0.614, 0.108, 0.105, 0.026, _METAL)
        pole(0.637, 0.076, 0.076, 0.106, "r37_arcade_opal")
        pole(0.739, 0.113, 0.088, 0.052, _CASE)
        for j in range(3):
            a = j * tau / 3
            _box(mb, s + 0.087 * sin(a), r + 0.087 * cos(a), _GRADE + 0.635, 0.021, 0.023, 0.111, _CASE)
            mb.add_cylinder(
                *_point(s + 0.114 * sin(a), r + 0.114 * cos(a)),
                _GRADE + 0.085,
                0.009,
                0.009,
                0.014,
                _CASE,
                segments=6,
            )


def _register(scene, root, mb, solid):
    uid = mb.name
    path = f"meshes/{uid}.obj"
    mats = mb.materials_used
    if set(mats) - scene["materials"].keys() or any(
        bool(scene["materials"][k].get("masked")) == solid for k in mats
    ):
        raise ValueError("Unexpected office forecourt material: " + uid)
    mb.export_obj(root / path)
    group = "props" if solid else "vegetation"
    template = "R43_Pickup" if solid else "R43_CourtTree_0"
    actor = next(p for p in scene[group] if p["id"] == template)
    scene["custom_meshes"].append(
        dict(
            id=uid,
            category="prop" if solid else "vegetation",
            source="generated",
            obj_path=path,
            materials=mats,
        )
    )
    scene[group].append(dict(actor, id=uid, mesh_id=uid, material=mats[0], tags=[_ID]))
    scene.setdefault("r61_meshes", []).append(uid)
    scene["nanite_meshes" if solid else "r09_import_normals"].append(uid)


def finish_officecourt(scene, folder):
    if scene.get("r61_officecourt") or not scene.get("r57_courtyard"):
        return
    root = Path(folder)
    (root / "textures").mkdir(parents=True, exist_ok=True)
    _finish(scene, root)
    court = MeshBuilder(_ID)
    _apron(court)
    _bollards(court)
    patches = []
    for i, bed in enumerate(_BEDS):
        leaves = MeshBuilder(f"{_ID}_Leaves_{i}")
        _island(court, leaves, i, *bed)
        patches.append(leaves)
    _register(scene, root, court, True)
    for patch in patches:
        _register(scene, root, patch, False)
    scene["r61_officecourt"] = dict(
        estimated=True,
        court_r_m=[195.6, 223.978],
        walk_s_m=[116.0, 124.0],
        islands=len(_BEDS),
        seats=3,
        lanterns=4,
        solid=court.triangle_count,
        masked=sum(m.triangle_count for m in patches),
    )
    cam = next(c for c in scene["cameras"] if c["id"] == "CourtEnd")
    scene["cameras"].append(
        dict(
            cam,
            id="LobbyPath",
            position_en_m=[*_point(117.47, 201.21), 0.0],
            height_above_surface_m=1.72,
            bearing_deg=148.8,
            pitch_deg=-2.18,
            hfov_deg=83.2,
            description="Estimated office entrance approach, winter beds and slatted seats",
        )
    )
