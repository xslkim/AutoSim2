"""Rongjing refuges and Hongda crossing paint, using existing geometry only.

S02 shows pale, narrow flags running along the island and separate darker
curb stones. P01 shows fractured thermoplastic on the approach hatching.
Joint pitch, dirt and paint loss are scenic estimates. All maps are generated.
"""

from __future__ import annotations

from collections import Counter
from math import radians, sin, cos
from pathlib import Path

import numpy as np

from .a1_r06_surfaces import _field
from .a1_r25_verge import _surface
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point

_FLAGS = "r45_refuge_flags"
_KERB = "r25_kerbstone"
_COVER = "r45_refuge_lid"
_PAINT = "r45_zebra"
_HATCH = "r45_hatching"
_CROSS = "r25_crossing"
_MEDIAN = "R13_Median"
_TIP = "R19_Frontage"
_BRIDGE = "R36_Divider"
_EAST = "beijing_street_furniture"
# Start/end of straight section, centre, half width, curb, first transverse
# expansion joint, pitch, number of stones between tangent points.
_RUNS = (
    (136.71, 144.80, 0.0, 1.56, 0.117, 137.16, 1.2, 9),
    (53.97, 101.83, 0.45, 0.97, 0.117, 54.42, 1.2, 51),
    (71.24, 131.82, 8.12, 0.712, 0.109, 71.42, 1.17, 65),
    (185.06, 193.195, 0.0, 0.99, 0.115, 186.86, 1.14, 9),
)
_WELLS = (56.4, 78.2, 96.2, 139.6)
_B = radians(RJ_BRG)
_AXES = np.array(((sin(_B), cos(_B)), (cos(_B), -sin(_B))))


def _unit(x):
    return np.clip(x, 0.0, 1.0)


def _bounds(index):
    a, b, _, r, *_ = _RUNS[index]
    return (
        a - r - 0.16,
        b - a + r + (r if index != 3 else 0.0) + 0.32,
        (3.6 if index in (0, 3) else 2.32 if index == 1 else 1.78),
    )


def _edge(index, s, y):
    """Joint phase along the straight, around both ends and up the taper."""
    a, b, _, radius, _, _, _, count = _RUNS[index]
    ds = s - np.clip(s, a, b)
    length = b - a
    if index == 3:
        radius = np.interp(s, (185.06, 186.66, 193.195), (0.99, 1.42, 1.56)).astype("f")
    angle = np.arctan2(ds, np.abs(y))
    # The eastern half of the signal island has ten existing radial joints.
    curve = (5 if index == 0 else 3 if index == 1 else 2) * angle * (2.0 / np.pi)
    phase = np.clip((s - a) / length, 0.0, 1.0) * count + curve
    return radius - np.hypot(ds, y), phase


def _strip(index, rng):
    """One chart per island, shared across the R13 / R19 mesh boundary."""
    a, b, c, radius, kerb, first, pitch, _ = _RUNS[index]
    left, length, width = _bounds(index)
    w, h = 4096, 256
    s = left + (np.arange(w, dtype="f")[None, :] + 0.5) * (length / w)
    y = ((np.arange(h, dtype="f")[:, None] + 0.5) / h - 0.5) * width
    d, phase = _edge(index, s, y)
    dust = _field(rng, w, h, 157, 13)
    chips = _field(rng, w, h, 1260, 131)
    fine = rng.standard_normal((h, w), dtype="f")
    # Match the transverse expansion bars already in the source, halving
    # the stones between them. A cut half-course falls on alternate rows.
    course = (0.289, 0.284, 0.3015, 0.279)[index]
    row = (y + 0.00085 * chips) / course
    alt = (np.floor(row) % 2) * 0.5
    x = (s - first + 0.00084 * chips) / (0.5 * pitch) + alt
    dist = np.minimum(abs((x + 0.5) % 1.0 - 0.5) * 0.5 * pitch, abs((row + 0.5) % 1.0 - 0.5) * course)
    tone = rng.normal(0.0, 5.4, (24, 148)).astype("f")
    tint = tone[np.floor(row).astype(int) % 24, np.floor(x).astype(int) % 148]
    front = d < kerb + 0.003
    joint = abs((phase + 0.5) % 1.0 - 0.5) * 0.91
    dist = np.where(front, joint, dist)
    tint = np.where(
        front, -12.0 + rng.normal(0.0, 6.0, 88).astype("f")[np.floor(phase).astype(int) % 88], tint
    )
    # Resolve the narrowest joints on the two long charts with a subpixel
    # bevel instead of losing them when the footprint straddles two pixels.
    texel = max(length / w, width / h)
    profile = np.where(front, 0.009, 0.005)
    groove = _unit((profile + 0.67 * texel - dist + 0.0018 * chips) / (0.87 * texel))
    chip = _unit(1.36 * chips + 0.71 * fine + 0.9 * groove - 2.49)
    shoulder = np.exp(-(((dist - 0.017) / 0.007) ** 2))
    soot = 0.57 * np.exp(-abs(d - kerb) / 0.065) + 0.49 * np.exp(-abs(d) / 0.031)
    soot += 0.117 * dust + 0.14 * chip
    # Recesses around signal feet, cast service covers and lamp sockets.
    feet = (
        ((144.11, 0.0, 0.185), (139.6, 0.5, 0.207)),
        (
            (56.4, 0.5, 0.207),
            (78.2, 0.5, 0.207),
            (96.2, 0.5, 0.207),
            (60.0, 0.0, 0.292),
            (92.0, 0.0, 0.292),
        ),
        ((81.6, 8.12, 0.257), (111.76, 8.12, 0.257), (129.88, 8.12, 0.207)),
        ((187.24, 0.0, 0.147), (189.05, 0.0, 0.147), (190.86, 0.0, 0.147), (192.67, 0.0, 0.147)),
    )
    for sx, sy, r in feet[index]:
        gap = np.hypot(s - sx, y + c - sy) - r
        soot += 0.99 * np.exp(-abs(gap) / 0.061) + 0.273 * np.exp(-((gap / 0.227) ** 2))
    value = (
        148.0 + tint + 5.2 * fine + 4.5 * chips - 29.0 * soot - 57.0 * groove + 6.0 * shoulder - 17.0 * chip
    )
    rgb = np.stack((value + 4.0 * soot + 1.0, value - 0.8, value - 6.0 * soot - 4.0), axis=2)
    height = 0.066 * fine + 0.073 * chips - 0.79 * groove - 0.2 * chip + 0.064 * shoulder
    rough = 187.0 + 18.0 * soot + 11.0 * groove + 9.0 * chips
    return rgb, height, rough


def _flags(scene, root):
    rng = np.random.default_rng(45071)
    bands = [_strip(i, rng) for i in range(4)]
    _surface(scene, root, _FLAGS, *(np.concatenate(parts) for parts in zip(*bands)), 0.39)


def _lid(scene, root):
    # Preserve the actual 20-sided casting: chart only its existing upper face.
    h = w = 256
    rng = np.random.default_rng(45085)
    y, x = (np.indices((h, w), dtype="f") + 0.5) * (0.4 / w) - 0.2
    r = np.hypot(x, y)
    grain = rng.standard_normal((h, w), dtype="f")
    spots = _field(rng, w, h, 28, 32)
    roll = np.exp(-(((r - 0.166) / 0.004) ** 2))
    groove = np.exp(-(((r - 0.147) / 0.003) ** 2))
    ribs = _unit(
        (0.006 - np.minimum(abs((x + y) % 0.036 - 0.018), abs((x - y) % 0.036 - 0.018))) * 437.0
    ) * (r < 0.137)
    holes = _unit((0.009 - np.hypot(y, abs(x) - 0.107)) * 746.0)
    value = 81.0 + 6.1 * grain + 8.3 * spots + 26.0 * roll - 32.0 * groove + 26.0 * ribs - 56.0 * holes
    rgb = np.stack((value + 4.0, value, value - 5.0), axis=2)
    _surface(
        scene,
        root,
        _COVER,
        rgb,
        0.09 * grain + 0.31 * roll - 0.32 * groove + 0.47 * ribs - 0.74 * holes,
        171.0 + 10.0 * grain - 22.0 * ribs,
        0.41,
    )
    scene["materials"][_COVER].update(metallic=0.37, roughness=0.67)


def _wear(rng, dist, load):
    """Peel back chips at paint edges, with larger connected scabs under tyres."""
    h, w = dist.shape
    grit = rng.standard_normal((h, w), dtype="f")
    dust = _field(rng, w, h, w // 54, h // 34)
    scab = _field(rng, w, h, w // 9, h // 6)
    sand = _field(rng, w, h, w // 2, h // 2)
    edge = np.exp(-dist / 0.032)
    worn = _unit(load * (0.86 + 0.19 * dust + 0.186 * scab))
    lift = 0.72 * scab + 0.58 * sand + 0.21 * grit + 0.26 * dust + 0.84 * edge + 1.11 * worn
    gap = _unit((lift - 1.97) * 2.8)
    # Short branching cracks appear primarily in the worn film.
    root = abs(_field(rng, w, h, w // 23, h // 18) + 0.09 * sand)
    crack = _unit((0.116 - root) * 14.0) * _unit(0.7 * scab + 0.82 * worn + 0.32 * edge - 0.34)
    peel = np.maximum(gap, crack)
    film = 179.0 + 5.3 * grit + 4.3 * dust - 13.0 * edge - 24.0 * worn + 3.0 * sand
    value = film + (74.0 + 6.0 * grit + 4.7 * dust - film) * peel
    rgb = np.stack((value + 0.9, value, value - 2.6 + peel * 3.0), axis=2)
    relief = 0.066 * grit + 0.097 * sand - 0.63 * peel - 0.117 * edge
    return rgb, relief, 166.0 + 6.0 * grit + 22.0 * peel + 10.0 * edge - 13.0 * worn


def _paint(scene, root):
    rng = np.random.default_rng(45031)
    groups = []
    # R25 uses four 28 x 6.8 m charts, with each stop bar in its own stripe bank.
    w, h = 2048, 256
    r = ((np.arange(w, dtype="f")[None, :] + 0.5) / w - 0.5) * 28.0
    s = (np.arange(h, dtype="f")[:, None] + 0.5) / h * 6.8 - 0.8
    for row in range(4):
        hd = row >= 2
        local = r + (8.2 if hd else 12.4)
        dist = np.minimum(abs(abs((local + 0.45) % 0.9 - 0.45) - 0.225), np.minimum(abs(s), abs(4.4 - s)))
        dist = np.where(s > 4.65, abs(abs(s - (5.0 if hd else 5.2)) - (0.20 if hd else 0.21)), dist)
        load = np.zeros((h, w), dtype="f")
        for sign in (-1, 1):
            for axis in (1.85, 5.53) if hd else (3.28, 6.13, 8.98):
                drift = 0.064 * np.sin(0.85 * s + rng.uniform(0.0, 6.0)) + rng.uniform(-0.059, 0.059)
                track = abs(r - sign * axis + drift) - rng.uniform(0.749, 0.834)
                strength = 0.94 if (sign < 0) == bool(row % 2) else 0.71
                load += strength * np.exp(-((track / 0.228) ** 2))
        groups.append(_wear(rng, dist, load + 0.164 * (s > 4.65)))
    _surface(scene, root, _PAINT, *(np.concatenate(parts) for parts in zip(*groups)), 0.30)
    # Preserve the existing road UVs and section ID. Discard only the
    # superseded texture records which are no longer referenced anywhere.
    mats = scene["materials"]
    keys = ("texture_id", "normal_texture_id", "roughness_texture_id", "detail_id", "detail_normal_id")
    before = {mats[_CROSS].get(k) for k in keys}
    mats[_CROSS] = mats.pop(_PAINT)
    live = {m.get(k) for m in mats.values() for k in keys}
    scene["textures"][:] = [t for t in scene["textures"] if t["id"] not in before - live]
    # P01 short anti-entry hatch and the two edge lines. Generate once in
    # road coordinates to avoid repeating the same chip on every diagonal.
    w, h = 1024, 512
    x = 144.0 + 10.0 * (np.arange(w, dtype="f")[None, :] + 0.5) / w
    y = 4.0 * ((np.arange(h, dtype="f")[:, None] + 0.5) / h - 0.5)
    t = x - 146.114 - (1.59 - y) * (1.17 / 3.18)
    edge = abs(abs((t + 0.6895) % 1.379 - 0.6895) * 0.9385 - 0.1785)
    edge = np.where(abs(y) > 1.58, abs(abs(y) - 1.641) - 0.058, edge)
    load = 0.31 + 0.46 * np.exp(-(((abs(y) - 1.37) / 0.22) ** 2))
    _surface(scene, root, _HATCH, *_wear(rng, abs(edge), load), 0.33)


def _chart(uid, key, xyz):
    s, r, z = xyz.T
    top = np.ptp(z) < 0.0001
    if key == "r11_worn_paint" and uid == _TIP and top and z[0] > 0.025:
        return _HATCH, np.column_stack(((s - 144.0) / 10.0, 0.5 - r / 4.0))
    if key == "concrete_dark" and uid == _MEDIAN and top and abs(z[0] - 0.193) < 0.0001:
        x = min(_WELLS, key=lambda t: abs(t - s.mean()))
        if np.max(abs(s - x)) < 0.184 and np.max(abs(r - 0.50)) < 0.184:
            return _COVER, np.column_stack((0.5 + (s - x) / 0.4, 0.5 - (r - 0.50) / 0.4))
    if uid == _EAST:
        if (
            s.min() < 184.069
            or s.max() > 193.196
            or abs(r).max() > 1.561
            or key not in ("curb_granite", "sidewalk_paver")
        ):
            return None
        index = 3
    else:
        if key not in ("stone_paving_flagstone", "r13_sandstone"):
            return None
        # Lamp foundations also use R13 sandstone. They start at grade.
        if key == "r13_sandstone" and (z.min() < 0.161 or z.max() > 0.1811):
            return None
        if uid == _BRIDGE:
            index = 2
        elif uid == _TIP:
            index = 0
        elif s.min() > 135.149:
            index = 0
        elif s.min() > 52.999 and s.max() < 102.801:
            index = 1
        else:
            return None
    y = r - _RUNS[index][2]
    if top:
        left, length, width = _bounds(index)
        return _FLAGS, np.column_stack(((s - left) / length, 1.0 - (index + 0.5 + y / width) / 4.0))
    # The two side courses use R25's continuous dirty toe and sanded lip.
    # Follow arclength so vertical joints meet the joints on the crown.
    phase = _edge(index, s, y)[1]
    if np.ptp(phase) < 0.0001:
        phase = y / 0.91
    h = (z - z.min()) / np.ptp(z)
    depth = 0.177 * h if z.min() < 0.02 else 0.192 + 0.018 * h
    return _KERB, np.column_stack((phase / 12.0, 1.0 - (depth + 0.02) / 0.72))


def _project(text, uid):
    """Edit only selected vt records and face material assignments. Keep
    all position, normal and face records in their original precision.
    """
    head, *parts = text.split("\nusemtl ")
    lines = head.splitlines()
    xyz = np.array([line.split()[1:] for line in lines if line.startswith("v ")], dtype=float) * 0.01
    xyz[:, :2] = (xyz[:, :2] - RJ_ORIGIN) @ _AXES
    vt = [j for j, line in enumerate(lines) if line.startswith("vt ")]
    groups = {}
    counts = Counter()
    changed = set()
    targets = {
        "stone_paving_flagstone",
        "r13_sandstone",
        "curb_granite",
        "sidewalk_paver",
        "concrete_dark",
        "r11_worn_paint",
    }
    for group in parts:
        key, *faces = group.splitlines()
        if key not in targets:
            groups.setdefault(key, []).extend(faces)
            continue
        for face in faces:
            if not face.startswith("f "):
                raise ValueError(f"Unexpected island face in {uid}")
            ids = [q.split("/") for q in face.split()[1:]]
            chart = _chart(uid, key, xyz[[int(c[0]) - 1 for c in ids]])
            dest = key
            if chart is not None:
                dest, uv = chart
                for item, (u, v) in zip(ids, uv):
                    i = int(item[1]) - 1
                    if i in changed:
                        raise ValueError(f"Shared island UV on {uid}")
                    lines[vt[i]] = f"vt {u:.8f} {v:.8f}"
                    changed.add(i)
                counts[dest] += 1
            groups.setdefault(dest, []).append(face)
    if sum(counts.values()) != {_MEDIAN: 354, _TIP: 136, _BRIDGE: 224, _EAST: 98}[uid]:
        raise ValueError(f"Unexpected A1 island triangles in {uid}: {counts}")
    for key, faces in groups.items():
        lines.append("usemtl " + key)
        lines.extend(faces)
    return "\n".join(lines) + "\n", list(groups), dict(counts)


def finish_crosswear(scene, folder):
    """Rechart the original islands. No new scene actors or painted overlays."""
    if scene.get("r45_crosswear"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    results = {}
    for uid in (_MEDIAN, _TIP, _BRIDGE, _EAST):
        source = root / specs[uid]["obj_path"]
        results[uid] = _project(source.read_text("utf8"), uid)
    (root / "textures").mkdir(exist_ok=True, parents=True)
    _flags(scene, root)
    _lid(scene, root)
    _paint(scene, root)
    report = {}
    for uid, (text, slots, counts) in results.items():
        if len(slots) > 60 or set(slots) - scene["materials"].keys():
            raise ValueError(f"Unbound island materials on {uid}")
        path = f"meshes/{uid}_r45_crosswear.obj"
        (root / path).write_text(text, encoding="utf8", newline="\n")
        specs[uid].update(obj_path=path, materials=slots)
        if uid not in scene.setdefault("r45_meshes", []):
            scene["r45_meshes"].append(uid)
        report[uid] = counts
    original = next(c for c in scene["cameras"] if c["id"] == "IslandBox")
    scene["cameras"].append(
        dict(
            original,
            id="IslandStone",
            position_en_m=[*_line_point(RJ_ORIGIN, RJ_BRG, 148.8, -4.61), 0.0],
            height_above_surface_m=2.40,
            bearing_deg=184.4,
            pitch_deg=-13.8,
            hfov_deg=84.0,
            description="Curved refuge joints and worn approach stripes, estimated S02 return",
        )
    )
    scene["r45_crosswear"] = dict(recharted=report, crossings=4, measured=False)
