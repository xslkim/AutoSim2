"""Hongda side of Rongjing station, the S10 bicycle bays and curb drain.

Only the three bays between the existing R10 tree pits are repainted.
The lock heads, post tilt and split castings use scenic estimates. T runs
southeast along Hongda; D measures inward from the actual R10 curb face.
"""

from __future__ import annotations

from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r10_hongda as hd
from . import a1_r28_hongda as curb
from . import a1_r34_side as return_wall
from .a1_r06_life import _Part
from .a1_r06_surfaces import _field
from .a1_r13_mall import _retain
from .a1_r25_verge import _surface

_ROAD = "beijing_roads"
_TILE = "r42_marked_bays"
_POST = "r42_worn_caps"
_LOCK = "r42_powder_blue"
_IRON = "r26_cast_iron"
_SEAL = "r05_rubber"
_RING = "r22_garden_face"
_START, _END = 72.0, 114.0
_BAYS = tuple((x + 1.07, y - 1.07) for x, y in zip(hd.PITS[:3], hd.PITS[1:4]))
_DRAIN = 82.96
_LEAN = {80: -0.018, 90: -0.024, 92: 0.164, 94: -0.019, 100: 0.012, 106: -0.028}
_ICON = (76.19, 94.37, 100.34)
_W, _H = 4096, 512
_B = radians(hd.HD_BRG)
_BASIS = np.array([[sin(_B), cos(_B)], [cos(_B), -sin(_B)]])


def _xy(t, d):
    return hd._line_point(hd.ORIGIN, hd.HD_BRG, t, curb._offset(t, 1.0) + d)


def _td(xyz):
    td = (np.asarray(xyz)[:, :2] - hd.ORIGIN) @ _BASIS
    td[:, 1] -= np.array([curb._offset(q, 1.0) for q in td[:, 0]])
    return td


def _symbols():
    """Stencil bicycle and alignment arrow on the masonry chart."""
    a = Image.new("L", (_W, _H))
    pen = ImageDraw.Draw(a)

    def px(t, d):
        return round((t - 71.5) * _W / 43), round((d + 0.05) * _H / 5)

    for t in (*_ICON, 91.8):

        def p(x, y):
            return px(t - x, 1.706 + y)

        for x in (-0.352, 0.352):
            pen.ellipse([p(x + 0.178, -0.263), p(x - 0.178, 0.093)], outline=255, width=4)
        for points in (
            [(-0.352, -0.085), (-0.114, 0.142), (0.222, 0.14), (0.005, -0.084), (-0.352, -0.085)],
            [(0.352, -0.085), (0.181, 0.237), (0.32, 0.237)],
            [(0.005, -0.084), (-0.164, 0.237)],
            [(-0.241, 0.237), (-0.068, 0.237)],
        ):
            pen.line([p(*q) for q in points], fill=245, width=4)
        pen.line([p(0.757, 0.239), p(0.757, -0.274)], fill=238, width=5)
        pen.line([p(0.635, -0.122), p(0.757, -0.274), p(0.879, -0.122)], fill=238, width=5)
    return a


def _markings():
    """Bake directly into the sidewalk, with gaps at damaged brick ends."""
    paint = _symbols()
    pen = ImageDraw.Draw(paint)
    rng = Random(41229)
    for j, (a, b) in enumerate(_BAYS):
        left, right = round((a - 71.5) * _W / 43), round((b - 71.5) * _W / 43)
        front, back = round(0.57 * _H / 5), round(2.40 * _H / 5)
        pen.line(
            ((left, front), (right, front), (right, back), (left, back), (left, front)),
            fill=255,
            width=8,
            joint="curve",
        )
        for y in (front, back):
            for i in range(5 + j):
                x = rng.randrange(left + 17, right - 23)
                k = rng.randrange(3, 15)
                pen.polygon(
                    [(x, y - 5), (x + k, y - 5), (x + k // 2, y + rng.randrange(1, 6)), (x - 3, y + 1)],
                    fill=rng.randrange(4, 120),
                )
    return np.asarray(paint, dtype="f") / 255.0


def _pavers(scene, root):
    """Continuous brick bond. Preserve the through-route and existing tactile strip."""
    rng = np.random.default_rng(42117)
    t = 71.5 + (np.arange(_W, dtype="f")[None, :] + 0.5) * (43.0 / _W)
    d = -0.05 + (np.arange(_H, dtype="f")[:, None] + 0.5) * (5.0 / _H)

    def u(w, h):
        return _field(rng, _W, _H, w, h)

    fine = rng.standard_normal((_H, _W), dtype="f")
    stain, chips = u(92, 10), u(1310, 154)
    # Half-lap grey pavers, with imperfect joints and a worn-out repaint.
    row = (d + 0.0008 * chips) / 0.122
    col = (t + 0.0014 * chips) / 0.242 + (np.floor(row) % 2) * 0.5
    brick = rng.normal(0, 5.0, (48, 196)).astype("f")
    tone = brick[np.floor(row).astype(int) % 48, np.floor(col).astype(int) % 196]
    edge = np.minimum(0.122 * np.abs((row + 0.5) % 1.0 - 0.5), 0.242 * np.abs((col + 0.5) % 1.0 - 0.5))
    groove = np.clip(1.1 - edge * 103.0 + 0.115 * chips, 0.0, 1.0)
    dirt = 0.7 * np.exp(-np.maximum(d - 0.32, 0.0) * 5.3)
    stain = stain + dirt

    # Real bases and pit rings interrupt the wear field. Old lock stains
    # run parallel to the curb, not through the tactile guidance band.
    def radial(t0, d0, rx, ry):
        return np.exp(-(((t - t0) / rx) ** 2 + ((d - d0) / ry) ** 2))

    for x in range(76, 114, 2):
        stain += radial(x, 3.88 if x in (84, 90) else 4.08, 0.208, 0.211) * 2.7
    for x in hd.PITS[:4]:
        margin = np.maximum(abs(t - x), abs(d - 1.42))
        stain += 1.97 * np.exp(-np.square((margin - 0.61) / 0.154))
    for a, b in _BAYS:
        for j in range(1, int((b - a) / 0.85)):
            x0 = a + 0.85 * j
            x = slice(max(0, round((x0 - 71.75) * _W / 43)), round((x0 - 71.25) * _W / 43))
            stain[:, x] += 2.74 * np.exp(-(((t[:, x] - x0) / 0.142) ** 2 + ((d - 1.018) / 0.161) ** 2))
    # Several narrow swept tyre arcs at the turning end of a marked bay.
    for x in (78.26, 86.03, 90.35, 98.82, 105.95):
        r = np.hypot(t - x, d - 2.56)
        stain += 0.95 * np.exp(-np.square((r - 1.48) * 20)) * (d < 2.59)
    fleck = np.clip((chips + 0.68 * fine + 0.18 * stain - 1.42) * 1.94, 0.0, 1.0)
    paint = _markings() * np.clip(0.965 - 0.136 * stain - 0.672 * groove - 0.71 * fleck, 0.0, 1.0)
    grain = 4.8 * fine + 4.7 * chips
    diffuse = 117.0 + tone + grain - 5.9 * stain - 23.0 * groove - 4.5 * fleck
    rgb = diffuse[:, :, None] * np.array((1.0, 0.984, 0.975), dtype="f")
    rgb += paint[:, :, None] * np.array((103.0, 105.0, 99.0), dtype="f")
    relief = 0.035 * fine + 0.07 * chips - 0.78 * groove - 0.092 * fleck + 0.12 * paint
    _surface(scene, root, _TILE, rgb, relief, 192.0 + 8 * chips + 17 * groove - 51 * paint, 0.38)
    scene["materials"][_TILE].update(
        detail_id="r16_mineral_1_mask",
        detail_normal_id="r16_mineral_1_nrm",
        detail_uv=[43.0 / 1.71, 5.0 / 1.71],
        roughness=0.77,
    )


def _posts(scene, root):
    """Four keyed variants of weathered adhesive stripes on dark steel posts."""
    w, h = 1024, 256
    rng = np.random.default_rng(42104)
    x = (np.arange(w, dtype="f")[None, :] + 0.5) / w * 4
    z = 0.234 + (0.851 - 0.234) * (1.0 - (np.arange(h, dtype="f")[:, None] + 0.5) / h)
    dirt = _field(rng, w, h, 35, 6)
    pits = rng.standard_normal((h, w), dtype="f")
    rubbed = _field(rng, w, h, 238, 85)
    layer = ((z > 0.384) & (z < 0.471)) | ((z > 0.646) & (z < 0.748))
    torn = np.clip(1.8 * (rubbed + 0.57 * pits + 0.61 * dirt - 1.915), 0.0, 1.0)
    lap = np.exp(-(((x % 1.0 - 0.539) / 0.009) ** 2))
    coat = layer * (1.0 - torn)
    steel = 40.0 + 4.6 * pits + 6.0 * rubbed + 10.0 * dirt + 55.0 * torn - 12.0 * lap
    base = np.stack((steel - 3.0, steel, steel + 2.0), axis=2)
    tape = (
        np.array([202.0, 164.0, 58.0], dtype="f") + (14.0 * dirt + 11.0 * rubbed + 6.0 * pits)[:, :, None]
    )
    rgb = base + (tape - base) * coat[:, :, None]
    _surface(
        scene,
        root,
        _POST,
        rgb,
        0.11 * coat + 0.025 * pits + 0.028 * rubbed - 0.129 * torn,
        143.0 + 14 * dirt + 9 * pits - 55 * coat + 37 * torn,
        0.46,
    )
    scene["materials"][_POST].update(metallic=0.23, roughness=0.51, specular=0.46)
    scene["materials"][_LOCK] = dict(
        scene["materials"]["r13_azure"], base_color=[0.18, 0.507, 0.831], metallic=0.22, roughness=0.426
    )


def _bollard(mb, t):
    """Keep the original base and R34 socket. A kink starts above the flange."""
    # The two end-on R10 car bumpers project into the original footings.
    # Move only the corresponding feet, keeping the tactile band clear.
    origin = _xy(t, 3.88 if t in (84, 90) else 4.08)
    if t in (84, 90):
        mb.add_cylinder(*origin, 0.159, 0.145, 0.144, 0.075, "metal_dark", segments=12)
    lean = _LEAN.get(t, 0.0)

    def vertex(z, r, j):
        theta = tau * j / 16
        u = (z - 0.234) / (0.851 - 0.234)
        dx = lean * u
        x, y = hd._line_point(origin, hd.HD_BRG, dx, 0.185 * dx)
        return (x + r * cos(theta), y + r * sin(theta), z)

    profile = (
        (0.233, 0.081),
        (0.259, 0.085),
        (0.274, 0.082),
        (0.38, 0.082),
        (0.388, 0.084),
        (0.469, 0.084),
        (0.475, 0.082),
        (0.64, 0.082),
        (0.648, 0.084),
        (0.746, 0.084),
        (0.751, 0.082),
        (0.818, 0.081),
        (0.83, 0.077),
    )
    for (z, r), (zz, rr) in zip(profile, profile[1:]):
        v, V = (z - 0.234) / 0.617, (zz - 0.234) / 0.617
        for j in range(16):
            u = ((t // 2) % 4 + j / 16.0) * 0.25
            mb.add_quad(
                vertex(z, r, j),
                vertex(z, r, j + 1),
                vertex(zz, rr, j + 1),
                vertex(zz, rr, j),
                _POST,
                uvs=((u, v), (u + 1 / 64, v), (u + 1 / 64, V), (u, V)),
            )
    x, y, _ = vertex(0.831, 0.0, 0)
    mb.add_cylinder(x, y, 0.828, 0.077, 0.069, 0.012, _SEAL, segments=16)
    mb.add_cylinder(x, y, 0.839, 0.068, 0.063, 0.008, _IRON, segments=16)
    mb.add_cylinder(x, y, 0.846, 0.039, 0.035, 0.006, "metal_dark", segments=12)


def _lock(mb, t, seed):
    """Blue parking head with a recessed dark receiver and raised rim."""
    x, y = _xy(t, 1.021)
    a = hd.HD_BRG + 3.4 * sin(seed * 17.26)
    # The visible head sits nearly flush, like the blue dots in S10.
    mb.add_box(x, y, 0.159, 0.151, 0.136, 0.0045, _LOCK, bearing_deg=a)
    mb.add_cylinder(x, y, 0.163, 0.063, 0.057, 0.0045, _LOCK, segments=12)
    mb.add_cylinder(x, y, 0.167, 0.033, 0.031, 0.002, _IRON, segments=12)
    mb.add_cylinder(x, y, 0.168, 0.022, 0.021, 0.0015, _SEAL, segments=10)
    for k in (-1, 1):
        xx, yy = hd._line_point((x, y), a, k * 0.058, k * 0.05)
        mb.add_cylinder(xx, yy, 0.1634, 0.006, 0.005, 0.0018, "r15_satin", segments=6)


def _inlet(mb):
    """Two castings, interrupted slots, hinges and a shared curbside gutter lip."""
    p = curb._at(mb, _DRAIN, 1.0, -0.279)
    p.box(0.0, 0.0, 0.013, 1.715, 0.472, 0.005, _IRON)
    for side in (-1, 1):
        cx = 0.416 * side
        p.box(cx, 0.0, 0.017, 0.811, 0.42, 0.003, _SEAL)
        for j in range(14):
            p.box(cx + (j - 6.5) * 0.056, 0.0, 0.019, 0.018, 0.417, 0.006, _IRON)
        for y in (-0.209, 0.0, 0.209):
            p.box(cx, y, 0.02, 0.816, 0.014, 0.007, _IRON)
        for dx in (-0.403, 0.403):
            p.box(cx + dx, 0.0, 0.019, 0.021, 0.399, 0.007, _IRON)
            for y in (-0.116, 0.116):
                x0, y0, z0 = p.p(cx + dx, y, 0.025)
                mb.add_cylinder(x0, y0, z0, 0.008, 0.007, 0.003, "metal_dark", segments=8)
        for k in range(2):
            p.box(cx + 0.244 - 0.488 * k, -0.228, 0.017, 0.088, 0.024, 0.012, "metal_dark")


def _pit(mb, t):
    # Keep the original R10 ring (.605 to .685, top .187) and tree unchanged.
    # Narrow granite coping sits on the existing upper course. Each segment
    # has its own chipped corner, joint and subtle slope.
    rng = Random(42107 + int(t * 4))
    for side in range(4):
        p = _Part(mb, hd.street_edge(t, 1.0, 1.42), 0.0, hd.HD_BRG + 90 * side)
        for j in range(3):
            a = -0.6 + j * 0.4 + 0.002
            b = a + 0.394
            top = rng.uniform(0.193, 0.199)
            profile = (
                (0.608, 0.186),
                (0.608, top - 0.004),
                (0.615, top),
                (0.673, top),
                (0.681, top - 0.005),
                (0.681, 0.186),
            )
            rings = [[p.p(t, d, z) for d, z in profile] for t in (a, b)]
            mb.add_loft(rings, _RING, cap_start=True, cap_end=True, uv_scale_m=0.84, flip=True)


def _remove(mb, positions, slots):
    xyz = [None] + [f"v {x * 100:.3f} {y * 100:.3f} {z * 100:.3f}" for x, y, z in mb._verts]
    out = Counter()
    for slot in slots:
        faces = mb._faces_by_mat[slot]
        use = positions(slot, faces)
        for face, chosen in zip(faces, use):
            if chosen:
                out[(slot, *(xyz[v] for v, _, _ in face))] += 1
    return out


def _road_cut():
    source = MeshBuilder()
    hd.add_carriageway(source)
    td = _td(source._verts)
    z = np.asarray(source._verts)[:, 2]

    def select(mat, faces):
        ids = np.asarray(faces)[:, :, 0] - 1
        t, d = td[ids].mean(axis=1).T
        h = z[ids]
        if mat in ("road_marking_white", "sign_channel_blue"):
            return (t > 74) & (t < 111) & (d > 0.42) & (d < 2.45) & (h.min(1) > 0.161) & (h.max(1) < 0.169)
        base = (
            ((np.abs(t - 84) < 0.151) | (np.abs(t - 90) < 0.151))
            & (np.abs(d - 4.08) < 0.151)
            & (h.min(1) > 0.1599)
            & (h.max(1) < 0.2341)
        )
        return base | (
            (t > 75) & (t < 113) & (np.abs(d - 4.08) < 0.102) & (h.min(1) > 0.2339) & (h.max(1) > 0.2341)
        )

    return _remove(
        source,
        select,
        [
            "road_marking_white",
            "sign_channel_blue",
            "metal_dark",
            "road_marking_yellow",
            "metal_silver_clad",
        ],
    )


def _orphan_cut(offset):
    """R34 added bolts at T70–74, before the first actual R10 post."""
    source = MeshBuilder()
    e, n = [v + q * offset for v, q in zip(return_wall.ST_CENTER, return_wall.FWD)]
    f = return_wall._Elevation(source, e, n, return_wall.ST_BRG, return_wall.FWD, return_wall.RIGHT)
    return_wall._fixings(f, offset)
    td = _td(source._verts)

    def select(slot, faces):
        t, d = td[np.asarray(faces)[:, :, 0] - 1].mean(1).T
        return (t < 74.5) & (t > 69.5) & (np.abs(d - 4.08) < 0.20)

    return _remove(source, select, source.materials_used)


def _kit_cut():
    source = MeshBuilder()
    curb._drain(curb._at(source, _DRAIN, 1.0, -0.236))
    for t in _ICON:
        curb._bike(curb._at(source, t, 1.0, 1.674))
    return _remove(source, lambda slot, faces: [True] * len(faces), source.materials_used)


def _rechart(mb):
    key = "r15_walk_brick"
    faces = mb._faces_by_mat[key]
    ids = np.asarray(faces)[:, :, 0] - 1
    td = _td(mb._verts)
    centers = td[ids].mean(1)
    mask = (
        (centers[:, 0] > _START) & (centers[:, 0] < _END) & (centers[:, 1] > 0.0) & (centers[:, 1] < 4.53)
    )
    if mask.sum() != 28:
        raise ValueError("R42 expected fourteen sidewalk panels")
    new = []
    for f, chosen in zip(faces, mask):
        if chosen:
            row = []
            for v, _, n in f:
                t, d = td[v - 1]
                mb._uvs.append(((t - 71.5) / 43.0, 1.0 - (d + 0.05) / 5.0))
                row.append((v, len(mb._uvs), n))
            new.append(tuple(row))
    mb._faces_by_mat[key] = [f for f, c in zip(faces, mask) if not c]
    mb._faces_by_mat[_TILE] = new
    return len(new)


def finish_sidewalk(scene, folder):
    """Rebuild the affected R10, R28 and R34 details, without any new actors."""
    if scene.get("r42_sidewalk"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    records = {}
    buffers = {}
    for uid, cut in (
        (_ROAD, _road_cut()),
        (curb._ID, _kit_cut()),
        (return_wall._BIKES, _orphan_cut(scene["r20_station"]["offset_u_m"])),
    ):
        mb = MeshBuilder(uid)
        count = sum(cut.values())
        _retain(mb, (root / specs[uid]["obj_path"]).read_text("utf8"), cut)
        if any(cut.values()):
            raise ValueError(f"{uid} missing {sum(cut.values())} curb triangles")
        records[uid] = dict(retained=mb.triangle_count, removed=count)
        buffers[uid] = mb
    road, kit = buffers[_ROAD], buffers[curb._ID]
    panels = _rechart(road)
    (root / "textures").mkdir(exist_ok=True, parents=True)
    _pavers(scene, root)
    _posts(scene, root)
    posts = [t for t in range(76, 114, 2) if t not in (86, 88)]
    for t in posts:
        _bollard(kit, t)
    for t in (70.0, 72.0, 74.0):
        x, y = hd.street_edge(t, 1.0, 4.08)
        kit.add_cylinder(x, y, 0.159, 0.143, 0.141, 0.010, _IRON, segments=12)
        kit.add_cylinder(x, y, 0.168, 0.088, 0.085, 0.004, "r15_frame", segments=12)
    locks = []
    for a, b in _BAYS:
        for j in range(1, int((b - a) / 0.85)):
            t = a + 0.85 * j
            _lock(kit, t, j)
            locks.append(t)
    _inlet(kit)
    for t in hd.PITS[:4]:
        _pit(kit, t)

    for uid, mb in buffers.items():
        path = f"meshes/{uid}_r42_sidewalk.obj"
        if len(mb.materials_used) > 60 or set(mb.materials_used) - scene["materials"].keys():
            raise ValueError(f"R42 material binding on {uid}")
        mb.export_obj(root / path)
        specs[uid].update(obj_path=path, materials=mb.materials_used)
        records[uid]["added"] = mb.triangle_count - records[uid]["retained"]
        if uid not in scene.setdefault("r42_meshes", []):
            scene["r42_meshes"].append(uid)

    # Hold the wide shots unchanged. This additional vehicle-height view
    # aligns the crooked tree, the adjacent blue marks and the drain in S10.
    original = next(v for v in scene["cameras"] if v["id"] == "SideWalk")
    scene["cameras"].append(
        dict(
            original,
            id="BayStripe",
            position_en_m=[*_xy(90.26, -5.86), 0.0],
            height_above_surface_m=2.73,
            bearing_deg=260.0,
            pitch_deg=-1.0,
            hfov_deg=85.9,
            description="S10 curb, marked bays and split inlet; approximate car-camera view",
        )
    )
    scene["r42_sidewalk"] = dict(
        meshes=records,
        panels=panels,
        posts=len(posts),
        lock_heads=len(locks),
        pits=4,
        drain_t=_DRAIN,
        measured=False,
    )
