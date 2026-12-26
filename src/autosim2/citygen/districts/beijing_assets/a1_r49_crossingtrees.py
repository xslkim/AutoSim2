"""Rongjing crossing: the two street trees between the zebra and the station.

Keep the existing R48 positions. The winter silhouette, branch habits and lime
loss are estimated from P01 and P02b. No image samples, cards or new actors.
"""

from math import atan2, cos, pi, sin
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r21_street_trees as trees
from . import a1_r27_grove as grove
from . import a1_r34_bark as bark
from . import a1_r47_avenue as avenue
from .a1_r06_surfaces import _field
from .a1_r10_hongda import street_edge
from .a1_r10_winter import _terminal
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point

_AVENUE = "R21_Avenue"
_BARE = "r34_weathered"
_LIME = "r49_abraded_lime"
_X, _Y, _Z = avenue._ALONG, avenue._INWARD, avenue._UP

# Offsets from the old upper ring. A steep, divided leader by the yellow van
# and a lower, spreading crown towards the station lettering. The occasional
# negative index starts down the neck on the existing graft below that ring.
_LEADERS = {
    28: (
        (0.04, 0.02, 0.24),
        (0.16, -0.07, 0.57),
        (0.27, -0.02, 0.93),
        (0.14, 0.04, 1.29),
        (0.22, 0.12, 1.75),
        (0.45, 0.07, 2.19),
        (0.57, -0.07, 2.67),
        (0.56, -0.21, 3.12),
        (0.73, -0.25, 3.64),
        (0.81, -0.18, 4.1),
    ),
    42: (
        (-0.11, -0.04, 0.24),
        (-0.25, -0.06, 0.54),
        (-0.27, 0.012, 0.91),
        (-0.39, 0.03, 1.21),
        (-0.46, -0.02, 1.46),
        (-0.67, 0.04, 1.84),
        (-0.84, 0.15, 2.15),
        (-0.89, 0.29, 2.49),
        (-0.83, 0.34, 2.82),
        (-0.97, 0.46, 3.12),
    ),
}
# Node, along pavement, towards station, rise, diameter fraction, elbow.
_LIMBS = {
    28: (
        (-3, 2.34, 0.34, 0.88, 0.61, 0.17),
        (0, -1.91, 0.88, 1.51, 0.61, -0.28),
        (1, 0.66, -1.67, 1.97, 0.52, 0.19),
        (2, -0.76, 1.48, 2.35, 0.5, -0.31),
        (3, -2.04, -0.75, 1.58, 0.44, 0.24),
        (4, 1.62, 0.58, 2.11, 0.45, -0.28),
        (6, -1.16, -0.57, 1.58, 0.31, 0.24),
        (7, 0.45, 0.66, 1.18, 0.21, 0.13),
    ),
    42: (
        (-2, -1.84, 0.89, 1.63, 0.62, -0.17),
        (1, 1.94, 0.51, 1.07, 0.55, 0.24),
        (2, 0.33, 1.95, 1.42, 0.54, 0.18),
        (3, -2.16, -0.63, 1.18, 0.49, -0.23),
        (4, 1.89, -1.52, 1.11, 0.39, 0.16),
        (5, -0.41, -1.42, 1.28, 0.31, -0.17),
        (7, 0.82, 0.97, 0.86, 0.24, 0.22),
    ),
}


def _winter_wash(scene, root):
    """Weather the hand-brushed coating without changing the lower trunk UVs."""
    mats = scene["materials"]
    maps = {t["id"]: t["path"] for t in scene["textures"]}

    def colour(key):
        with Image.open(root / maps[mats[key]["texture_id"]]) as image:
            return np.asarray(image.convert("RGB"), dtype="f")

    worn, paint = colour(_BARE), colour("r34_wash")
    h, w = worn.shape[:2]
    rng = np.random.default_rng(491627)
    v = 1.0 - (np.arange(h, dtype="f")[:, None] + 0.5) / h
    flecks = _field(rng, w, h, 124, 348)
    splits = _field(rng, w, h, 43, 61)
    clots = _field(rng, w, h, 11, 26)
    margin = (0.262 - v + 0.015 * clots + 0.004 * flecks) * 65.0
    cover = bark._ease(0.88 + 0.43 * clots + 0.36 * splits + 0.27 * flecks) * bark._ease(margin)
    # Salt and tyre spray stain the flared base. Keep bare wood unchanged above it.
    stain = bark._ease((0.16 - v + 0.013 * splits) / 0.105)
    surface = worn + (0.78 * cover)[:, :, None] * (paint - worn)
    surface -= stain[:, :, None] * np.array([5.0, 8.0, 11.0], dtype="f")
    uid = _LIME + "_base"
    rel = "textures/" + uid + ".png"
    Image.fromarray(np.clip(np.rint(surface), 0, 255).astype("uint8")).save(root / rel, compress_level=1)
    scene["textures"].append(dict(id=uid, path=rel, source="generated", srgb=True))
    mats[_LIME] = dict(mats[_BARE], texture_id=uid)


def _extend(p, angle, pitch, d):
    return np.array(trees._shift(p, angle, d * cos(pitch), d * sin(pitch)))


def _shoot(mb, rng, origin, angle, pitch, length, radius, pods):
    """Taper through three internodes. Include short, alternating side spurs."""
    u = rng.uniform
    a = _extend(origin, angle, pitch, 0.34 * length)
    b = _extend(a, angle + u(-0.6, 0.43), pitch + u(-0.19, 0.22), 0.36 * length)
    c = _extend(b, angle + u(-0.24, 0.36), pitch + u(-0.1, 0.41), 0.30 * length)
    width = min(0.019, radius * 0.83)
    trees._wood(mb, [origin, a, b, c], width * np.array([1.0, 0.79, 0.62, 0.45]), 3, rng.random())
    side = rng.choice((-1, 1))
    for index, (last, node) in enumerate(((origin, a), (a, b), (b, c))):
        base = 0.045 * last + 0.955 * node
        for sign in (side, -side):
            if sign == -side and rng.random() < 0.24:
                continue
            theta = angle + sign * u(0.48, 1.67)
            size = length * u(0.28, 0.62)
            tilt = pitch + u(-0.51, 0.38)
            end = _extend(base, theta, tilt, size)
            thick = width * (0.47 - 0.08 * index)
            _terminal(mb, base, end, thick)
            if rng.random() < 0.75:
                knee = base * 0.56 + end * 0.44
                tip = _extend(knee, theta - sign * 0.72, tilt + 0.2, size * 0.54)
                _terminal(mb, knee, tip, 0.51 * thick)
        side *= -1
    if pods:
        # Remnant ochre clusters hang from a real fork, with space between groups.
        start = a * 0.08 + b * 0.92
        tip = _extend(start, angle, -1.26, u(0.118, 0.251))
        _terminal(mb, start, tip, 0.0039)
        for i in range(rng.randint(3, 6)):
            q = tip * (1.0 - 0.16 * i) + start * (0.16 * i)
            trees._leaf(mb, rng, tuple(q), angle + 2.4 * i, u(0.048, 0.112), True)


def _fan(mb, rng, p, theta, reach, rise, base_radius, low):
    u = rng.uniform
    bend = u(-0.37, 0.48)
    sway = u(-0.04, 0.21)
    nodes = [p]
    for f in (0.21, 0.49, 0.76, 1.0):
        heading = theta + (1.0 - f) * bend + u(-0.094, 0.088)
        nodes.append(np.array(trees._shift(p, heading, reach * f, rise * f - sway * sin(pi * f))))
    radii = base_radius * np.array([1.0, 0.879, 0.677, 0.53, 0.39])
    trees._wood(mb, nodes, radii, 5, rng.random())
    sign = rng.choice((-1.0, 1.0))
    drift = u(0.2, 0.52)
    seeded = rng.random() < (0.59 if low else 0.27)
    for i in range(1, 5):
        heading = theta + sign * u(0.25, 1.55)
        tilt = u(-0.81, 0.04) if low and i < 3 else u(0.49, 0.99) + drift
        size = u(0.48, 0.85)
        _shoot(mb, rng, nodes[i], heading, tilt, size, radii[i], seeded and i in (2, 3))
        sign = -sign


def _limb(mb, rng, origin, delta, radius, bow, index):
    """Compression wood below the crotch, then unequal forks on both sides."""
    u = rng.uniform
    angle = atan2(delta[1], delta[0])
    lateral = np.array([-sin(angle), cos(angle), 0.0])
    upright = delta[2] > 1.64
    droop = u(0.07, 0.24) if upright else u(-0.18, 0.17)
    nodes = [origin]
    for f in (0.061, 0.146, 0.235, 0.34, 0.485, 0.62, 0.724, 0.867, 1.0):
        wave = sin(pi * f)
        sway = wave * (bow + 0.081 * sin(f * 7.31 + index) + u(-0.036, 0.043))
        nodes.append(origin + f * delta + sway * lateral - droop * wave * _Z)
    radii = radius * np.array([1.04, 1.29, 1.17, 0.95, 0.86, 0.76, 0.6, 0.48, 0.36, 0.22])
    radii[-3:] = np.maximum(radii[-3:], [0.026, 0.021, 0.014])
    avenue._branch(mb, rng, nodes, radii, 9)
    base = u(0.38, 0.65)
    for j, k in enumerate((3, 4, 6, 7, 8, 9)):
        lower = not upright and index < 4 and j in (1, 2, 4)
        rise = u(-0.28, 0.23) if lower else u(0.45, 1.04)
        theta = angle + (-1.0) ** (j + index) * u(0.52, 1.44)
        reach = u(base, 1.04) if not upright else u(0.26, 0.73)
        _fan(mb, rng, nodes[k], theta, reach, rise, min(0.79 * radii[k], u(0.027, 0.041)), lower)


def _crown(mb, t, rings):
    rng = Random(4970 + int(t))
    first = len(mb._verts)
    old = rings[-1]
    centre = old.mean(0)
    radius = np.linalg.norm(old - centre, axis=1).mean()
    axis = [centre] + [centre + x * _X + y * _Y + z * _Z for x, y, z in _LEADERS[t]]
    radii = radius * np.array([1.0, 0.996, 0.922, 0.83, 0.733, 0.62, 0.507, 0.412, 0.339, 0.24, 0.155])
    avenue._branch(mb, rng, axis, radii, 28, old)
    for i, (k, x, y, z, scale, bow) in enumerate(_LIMBS[t]):
        origin = axis[k] if k >= 0 else rings[k - 1].mean(0)
        _limb(mb, rng, origin, x * _X + y * _Y + z * _Z, radius * scale, bow, i)
    for k in (7, 8, 9, 10):
        _fan(mb, rng, axis[k], avenue._ANGLE + 2.4 * k, 0.54, 0.67, min(0.031, radii[k] * 0.85), False)

    # Lift the pavement-side growth away from the bus lane. Leave the head
    # of the crossing tree free to stretch into the sky, but the other tree
    # is pruned below the sign band with a rising contour towards the station.
    xyz = np.asarray(mb._verts[first:])
    offset = xyz - np.array([*street_edge(t, 1.0, 1.42), 0.0])
    inward = offset @ _Y
    if t == 28:
        # The backlit crown spreads across the street sight line. Keep the
        # low pruning joint fixed, and open the remaining air gaps higher up.
        stretch = bark._ease((xyz[:, 2] - 3.87) / 1.56)
        xyz += (0.31 * stretch * inward)[:, None] * _Y
        inward = inward * (1.0 + 0.31 * stretch)
    out = np.maximum(0.0, -inward - 0.71)
    limit = 0.62 + 1.67 * bark._ease((xyz[:, 2] - 4.97) / 1.35)
    rear = np.maximum(0.0, inward - 1.48)
    xyz += (out - limit * np.tanh(out / limit) - rear + 1.76 * np.tanh(rear / 1.76))[:, None] * _Y
    if t == 42:
        rise = np.maximum(0.0, xyz[:, 2] - 4.75)
        xyz[:, 2] += rise * (0.023 * (offset @ _X) + 0.019 * inward - 0.013)
    mb._verts[first:] = list(map(tuple, xyz.tolist()))


def _thicken(fields, xyz, groups, centre, t):
    """Scale the bole and its scar together above the original root flare."""
    faces = groups[_BARE]
    sel = np.linalg.norm(xyz[faces[:, :, 0], :2].mean(1) - centre, axis=1) < 4.48
    trunk = faces[sel][:1680]
    old = bark._source_rings(trunk, 28, xyz)
    spine = old.mean(1)
    if len(old) != 31 or np.linalg.norm(spine[0, :2] - centre) > 0.032:
        raise ValueError(f"Unexpected Hongda trunk at {t}")
    near = [trunk]
    for mat in ("r09_bark", "r29_scar", "dark_wood"):
        tri = groups[mat]
        pt = xyz[tri[:, :, 0]].mean(1)
        near.append(tri[(np.linalg.norm(pt[:, :2] - centre, axis=1) < 0.94) & (pt[:, 2] < 2.72)])
    pairs = np.unique(np.concatenate(near).reshape(-1, 3)[:, (0, 2)], axis=0)
    ids, ns = pairs[xyz[pairs[:, 0], 2] > 0.399].T
    v = xyz[ids]
    z = v[:, 2]
    anchor = np.stack([np.interp(z, spine[:, 2], a) for a in spine[:, :2].T], axis=1)
    amount = (0.22 if t == 28 else 0.152) * bark._ease((z - 0.40) / 0.72)
    xyz[ids, :2] += (v[:, :2] - anchor) * amount[:, None]
    # Transport normals through the varying taper. Original surface and paint
    # vertices below the flare never enter this operation.
    u = np.clip((z - 0.40) / 0.72, 0.0, 1.0)
    slope = (0.22 if t == 28 else 0.152) * 6.0 * u * (1.0 - u) / 0.72
    tangent = np.stack(
        [
            (np.interp(z + 0.012, spine[:, 2], a) - np.interp(z - 0.012, spine[:, 2], a)) / 0.024
            for a in spine[:, :2].T
        ],
        axis=1,
    )
    bend = (v[:, :2] - anchor) * slope[:, None] - tangent * amount[:, None]
    n = np.asarray([fields[2][j][3:].split() for j in ns], dtype=float)
    n[:, :2] /= 1.0 + amount[:, None]
    n[:, 2] -= (n[:, :2] * bend).sum(axis=1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    for j, (a, b, c) in zip(ns, n):
        fields[2][j] = f"vn {a:.5f} {b:.5f} {c:.5f}"
    for i in ids:
        x, y, h = xyz[i] * 100.0
        fields[0][i] = f"v {x:.3f} {y:.3f} {h:.3f}"
    return bark._source_rings(trunk, 28, xyz)


def _retire(groups, xyz, centre):
    for mat in ("r09_bark", _BARE, *trees._LEAF):
        tri = groups[mat]
        p = xyz[tri[:, :, 0]].mean(1)
        mask = np.linalg.norm(p[:, :2] - centre, axis=1) < 4.48
        if mat == _BARE:
            mask[np.flatnonzero(mask)[:1680]] = False
        else:
            mask &= p[:, 2] > 2.72
        groups[mat] = tri[~mask]


def _coatings(groups, xyz, shifted):
    # Read the two corrected pits where R48 left them. Nothing here translates
    # a tree, a parking stencil or the separate beijing_trees pit geometry.
    sites = (67.25, 82.37, 97.5, 112.0) if shifted else (73.0, 88.0, 97.5, 112.0)
    result = []
    for mat in ("r34_silver", "r34_wash", "r45_flank_lime"):
        tri = groups[mat]
        p = xyz[tri[:, :, 0], :2].mean(1)
        visible = np.zeros(len(p), dtype=bool)
        for t in sites:
            visible |= np.linalg.norm(p - street_edge(t, 1.0, 1.42), axis=1) < 1.05
        result.append(tri[visible])
        if visible.all():
            del groups[mat]
        else:
            groups[mat] = tri[~visible]
    groups[_LIME] = np.concatenate(result)
    if len(groups[_LIME]) != 1680 * 4:
        raise ValueError("Missing R48 chalk rings")


def finish_crossingtrees(scene, folder):
    if scene.get("r49_crossingtrees") or not scene.get("r47_avenue"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _AVENUE)
    fields, _, groups = grove._read(root / spec["obj_path"])
    xyz = np.asarray([row[2:].split() for row in fields[0]], dtype=float) * 0.01
    before = sum(map(len, groups.values()))
    mb = MeshBuilder("R49_CrossingTrees")
    for t in (28, 42):
        centre = street_edge(t, 1.0, 1.42)
        _retire(groups, xyz, centre)
        rings = _thicken(fields, xyz, groups, centre, t)
        _crown(mb, t, rings)
    _coatings(groups, xyz, bool(scene.get("r48_sidebays")))
    _winter_wash(scene, root)
    bark._combine(mb, fields, groups)
    path = "meshes/R49_Avenue.obj"
    count = grove._write(root / path, _AVENUE, fields, groups)
    if not set(groups) <= scene["materials"].keys() or count > before + 18000:
        raise ValueError("Unexpected crossing crown budget")
    spec.update(obj_path=path, materials=list(groups))
    if _AVENUE not in scene.setdefault("r49_meshes", []):
        scene["r49_meshes"].append(_AVENUE)
    scene["r49_crossingtrees"] = dict(crowns=2, weathered=4, triangle_delta=count - before, measured=False)
    original = next(c for c in scene["cameras"] if c["id"] == "StreetFront")
    scene["cameras"].append(
        dict(
            original,
            id="CrossingTrees",
            position_en_m=[*_line_point(RJ_ORIGIN, RJ_BRG, 159.17, -4.2), 0.0],
            height_above_surface_m=1.69,
            bearing_deg=155.4,
            pitch_deg=4.0,
            hfov_deg=55.8,
            description="Looking down the Hongda kerb across the zebra toward A1",
        )
    )
