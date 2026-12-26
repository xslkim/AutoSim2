"""Winter evergreens behind the pedestrian close-up, in existing R27 cells.

Match the original R25 trees exactly, retaining the plant beds and nearby
deciduous trees. Silhouettes follow the dark, uneven groups in P04a. The
individual branches are procedural and do not require image references.
"""

from collections import Counter
from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r25_evergreen as old
from .a1_r06_greenery import _point
from .a1_r09_trees import _shift, _unit, _wood
from .a1_r10_winter import _terminal
from .a1_r13_mall import _retain
from .roads_streetscape import RJ_BRG, RJ_ORIGIN


_NEEDLES = "r41_winter_sprays"
_BARK = "R17_WinterGardens"
_POCKET = "R22_PocketGardens"
_MASK = "R27_Foliage_"
# The centre of the bottom texel in an 8-pixel mip of a 512-pixel tile.
_ATTACH = 1.0 / 16.0
# The R25 records, including original trunk positions and planted heights.
_TREES = (
    (100, 105.0, 24.1, 0.16, 4.64, 1.64, 1, "0_15"),
    (101, 101.9, 27.4, 0.16, 5.75, 1.86, 0, "0_11"),
    (105, 104.1, 28.45, 0.16, 3.54, 1.36, 2, "0_16"),
    (200, 99.83, 24.07, 0.298, 4.86, 1.22, 2, "1_02"),
)


def _spray_tile(index):
    """A crooked leader with irregular lateral branchlets and open sky gaps.

    Use several branching patterns, not a solid brush-shaped perimeter. Small
    clusters retain enough pixels to survive filtering under the overpass.
    """
    rng = Random(410373 + index * 23)
    u = rng.uniform
    palette = (
        (79, 107, 86),
        (98, 121, 89),
        (74, 98, 88),
        (97, 121, 101),
        (85, 108, 76),
        (102, 119, 82),
        (118, 133, 87),
        (82, 112, 82),
    )
    rgb = palette[index]
    im = Image.new("RGBA", (512, 512), rgb + (0,))
    pen = ImageDraw.Draw(im)
    broad = index >= 6
    pine = index in (2, 3)

    def tint(gain, warm=0.0):
        return tuple(
            min(255, max(0, round(c * gain + w * warm))) for c, w in zip(rgb, (23.0, 9.0, -13.0))
        ) + (255,)

    def advance(p, a, length):
        return p[0] + length * sin(a), p[1] - length * cos(a)

    def tuft(p, a, amount):
        end = advance(p, a, u(24, 43))
        pen.line((p, end), tint(amount * 0.7, 0.46), width=3)
        for j in range(6 if broad else 19 if pine else 14):
            t = u(0.035, 0.995)
            base = (p[0] + t * (end[0] - p[0]), p[1] + t * (end[1] - p[1]))
            angle = a + (-1) ** j * u(0.087, 1.26) * (1.0 - 0.34 * t)
            size = u(17, 31) if broad else u(23, 45) if pine else u(12, 27)
            length = size * (1.0 - 0.16 * t)
            tip = advance(base, angle + u(-0.085, 0.085), length)
            mid = advance(base, angle, length * 0.54)
            width = length * (u(0.216, 0.34) if broad else u(0.041, 0.061) if pine else u(0.077, 0.118))
            bright = amount * u(0.772, 1.24)
            warm = u(-0.31, 0.54)
            for sign in (-1, 1):
                shoulder = advance(mid, angle + sign * tau * 0.25, width)
                pen.polygon((base, shoulder, tip), fill=tint(bright * (1.0 + 0.12 * sign), warm))

    p = (256.0, 506.0)
    leader = [p]
    angle = u(-0.14, 0.14)
    for j in range(12):
        f = j / 11.0
        angle = 0.52 * angle + u(-0.221, 0.218)
        q = advance(p, angle, 34.0)
        pen.line((p, q), (90, 72, 48, 255), width=max(3, 8 - j // 2))
        p = q
        leader.append(p)
        sign = (-1) ** (j + index)
        if j == index % 5 + 1 or (j < 9 and rng.random() < 0.109):
            continue
        a = sign * u(0.77, 1.354) * (1.0 - f * 0.36) + angle * 0.62
        span = u(107.0, 184.0) * (1.0 - 0.64 * f**3)
        span = min(span, max(46.0, (228.0 - sign * (p[0] - 256.0) - 6.0)))
        count = 5 if span > 106.0 else 3
        b = p
        for k in range(count):
            a = a * 0.888 + u(-0.25, 0.237)
            c = advance(b, a, span / count)
            lum = (0.687 + 0.256 * f + 0.189 * k / count) * u(0.83, 1.12)
            pen.line((b, c), tint(0.64, 0.8), width=5 if k < 2 else 4)
            for n in (-1, 1):
                if k == 0 and n < 0 and j % 2:
                    continue
                twig = a + n * u(0.32, 1.08)
                q = advance(c, twig, u(13.0, 38.0) * (1.0 - 0.41 * f))
                pen.line((c, q), tint(0.66, 0.34), width=3)
                tuft(q, twig, lum)
            b = c
        tuft(b, a, 1.04 + f * 0.12)
    tuft(p, angle, 1.215)
    # Give the thin leader short tufts of its own. Without these, a bare
    # stem can disappear below the 0.37 mask cutoff at 32 pixels per spray.
    for j, (a, b) in enumerate(zip(leader[:8], leader[1:])):
        if j and j % 3 == index % 3:
            continue
        for d in (-1, 1):
            frac = u(.28, .79) if j else .32
            base = tuple(x + (y - x) * frac for x, y in zip(a, b))
            tuft(base, d * u(.22, .83), u(.58, .84))
    for side in (-1, 1):
        tuft(leader[0], side * u(.35, .97), u(.66, .89))
        tuft(leader[0], side * u(.10, .30), u(.52, .74))
        tuft(leader[0], side * u(.98, 1.26), u(.59, .73))
        tuft(leader[1], side * u(.31, .65), u(.64, .90))
        tuft(leader[1], side * u(.85, 1.24), u(.67, .9))
    pen.rectangle((0, 0, 511, 511), outline=rgb + (0,), width=6)
    return im


def _bind(scene, root):
    atlas = Image.new("RGBA", (2048, 1024))
    for k in range(8):
        atlas.paste(_spray_tile(k), ((k % 4) * 512, (k // 4) * 512))
    rel = f"textures/{_NEEDLES}.png"
    (root / "textures").mkdir(exist_ok=True, parents=True)
    atlas.save(root / rel, compress_level=2)
    scene["textures"].append(dict(id=_NEEDLES, path=rel, srgb=True, source="generated"))
    mats = scene["materials"]
    mats[_NEEDLES] = dict(
        mats[old._FIR],
        texture_id=_NEEDLES,
        roughness=0.845,
        specular=0.183,
        texture_tint_linear=[1.027, 1.024, 0.977],
        masked=True,
        two_sided=True,
        r25_foliage=True,
    )


def _sprig(mb, rng, base, a, pitch, length, slot, flip):
    """Fold at the stem; the two lateral planes can twist independently."""
    u = rng.uniform
    c, s = cos(a), sin(a)
    run, rise = cos(pitch), sin(pitch)
    width = length * u(0.76, 1.13)
    roll = u(-1.046, 1.046)
    drift = u(-0.147, 0.147)
    tip = u(-0.29, 0.319)

    def vertex(t, lateral):
        # Pin the opaque stem to the fork in all three axes, including drift.
        side = lateral * width * 0.5
        bank = roll + t * tip
        dip = -abs(side) * 0.281
        along = (t - _ATTACH) * length
        across = side * cos(bank) - dip * sin(bank) + along * drift
        vertical = side * sin(bank) + dip * cos(bank)
        distance = along * run - vertical * rise
        return (
            base[0] + distance * c - across * s,
            base[1] + distance * s + across * c,
            base[2] + along * rise + vertical * run,
        )

    for side in (-1, 0):
        chart = ((0.0, side), (1.0, side), (1.0, side + 1), (0.0, side + 1))
        uv = tuple(((slot % 4 + 0.5 + 0.5 * d * flip) * 0.25, (1 - slot // 4 + t) * 0.5) for t, d in chart)
        mb.add_quad(*(vertex(t, d) for t, d in chart), _NEEDLES, uvs=uv)
        for tri in mb._faces_by_mat[_NEEDLES][-2:]:
            idx = tri[0][2] - 1
            nx, ny, nz = mb._normals[idx]
            mb._normals[idx] = _unit((0.47 * c + 0.26 * nx, 0.47 * s + 0.26 * ny, 0.725 + 0.22 * nz))


def _tree(wood, leaves, key, s, r, z, h, radius, habit):
    """Rise in staggered spirals off a bent trunk with gaps between boughs."""
    rng = Random(key * 719 + 41)
    u = rng.uniform
    phase = u(0.0, tau)
    root = (*_point(s, r), z)
    trunk = 0.033 + h * 0.0123
    lean = radius * u(0.048, 0.104)
    tiers = (41, 58, 46)[habit]
    bottom = (0.251, 0.119, 0.158)[habit]
    palette = ((2, 3, 2, 0), (0, 1, 0, 4), (4, 5, 0, 1))[habit]

    def axis(t):
        return _shift(root, phase + sin(5 * t) * 0.391, lean * t * (1.0 + 0.176 * sin(13.0 * t)), t * h)

    def tuft(knot, a, pitch, size, count, t):
        # Opposing rolls and varied leader lengths avoid flat axial rosettes.
        for j in range(count):
            yaw = a + (j - (count - 1) * 0.5) * 0.78 + u(-0.276, 0.276)
            lift = pitch + u(-0.255, 0.266) + (0.376 if j == 1 else 0.0)
            slot = rng.choice(palette)
            if rng.random() < 0.238 * t:
                slot = 1 if habit else 3
            _sprig(leaves, rng, knot, yaw, lift, size * u(0.736, 1.248), slot, (-1) ** (j + key))

    levels = (0.0, 0.062, 0.176, 0.296, 0.427, 0.572, 0.736, 0.884, 0.958)
    _wood(
        wood,
        [axis(t) for t in levels],
        [trunk * v for v in (1.23, 1.0, 0.885, 0.79, 0.643, 0.524, 0.38, 0.183, 0.058)],
        9,
        rng.random(),
        True,
    )
    for i in range(tiers):
        a = phase + i * 2.3999 + u(-0.387, 0.338)
        t = bottom + (0.917 - bottom) * (i + u(-0.47, 0.39)) / tiers
        if cos(a - phase - 0.418) > 0.772 and rng.random() < 0.335:
            continue
        thick = (0.91 + 0.093 * sin(4.0 * a) - 0.207 * cos(a + phase)) * (1.0 - 0.697 * t**2.3)
        reach = radius * thick * u(0.577, 0.943)
        slope = u(*((-0.178, 0.037), (0.123, 0.445), (0.061, 0.26))[habit])
        tip_angle = a + u(-0.33, 0.245)
        start = axis(t)
        bend = _shift(start, a, reach * 0.458, reach * slope)
        end = _shift(bend, tip_angle, reach * 0.517, u(0.021, 0.114) + 0.12 * t)
        _wood(wood, [start, bend, end], [trunk * (0.365 - 0.239 * t), 0.018, 0.006], 4, rng.random())
        size = radius * u(0.314, 0.392) * (1.0 - 0.237 * t)
        tilt = (0.189, 0.679, 0.42)[habit] + 0.209 * t
        for j in range(4):
            if j == 0 and rng.random() < 0.21:
                continue
            part = u(0.135, 0.261) + 0.198 * j
            p, q, amount = (start, bend, part * 2.0) if part < 0.5 else (bend, end, part * 2.0 - 1.0)
            origin = tuple(b + (c - b) * amount for b, c in zip(p, q))
            az = a + (-1) ** (j + i) * u(0.448, 1.152)
            fork = _shift(origin, az, reach * u(0.189, 0.383), u(-0.037, 0.139))
            _terminal(wood, origin, fork, 0.012)
            tuft(fork, az, tilt + u(-0.251, 0.267), size, 2 + (j % 2), t)
        tuft(end, tip_angle, tilt, size * 1.071, 3, t)
        if i % 3:
            tuft(bend, a, 0.89, size * 0.789, 2, t)
    for j, t in enumerate((0.872, 0.906, 0.941, 0.952)):
        tuft(axis(t), phase + j * 2.4, 1.135, 0.105 * h * (1.0 - 0.064 * j), 4, t)


def _removal():
    """A single crown can cross three R27 cells. Match by exact XYZ triplets."""
    mb = MeshBuilder()
    for key, s, r, z, h, radius, habit, _ in _TREES:
        old._tree(mb, key, s, r, z, h, radius, habit)
    xyz = [None] + [f"v {x * 100:.3f} {y * 100:.3f} {z * 100:.3f}" for x, y, z in mb._verts]
    return Counter(
        (slot, *(xyz[v] for v, _, _ in tri)) for slot, faces in mb._faces_by_mat.items() for tri in faces
    )


def _undergrowth(mb):
    # Retain all original broadleaf cards in the beds. Bind the adjacent
    # close-up branches to the final two matching cells of the new atlas.
    faces = mb._faces_by_mat.get(old._BOX)
    if not faces:
        return 0
    a = np.radians(RJ_BRG)
    p = np.array(mb._verts)
    grid = (p[:, :2] - RJ_ORIGIN) @ np.array([[sin(a), cos(a)], [cos(a), -sin(a)]])
    s, r = grid[np.asarray(faces)[:, :, 0] - 1].mean(1).T
    mask = (s > 97.34) & (s < 107.0) & (r > 22.53) & (r < 30.2)
    if not mask.any():
        return 0
    mb._faces_by_mat[old._BOX] = [f for f, b in zip(faces, mask) if not b]
    mb._faces_by_mat.setdefault(_NEEDLES, []).extend(f for f, b in zip(faces, mask) if b)
    if not mb._faces_by_mat[old._BOX]:
        del mb._faces_by_mat[old._BOX]
    return int(mask.sum())


def finish_needles(scene, folder):
    if scene.get("r41_needles"):
        return
    root = Path(folder)
    specs = {s["id"]: s for s in scene["custom_meshes"]}
    cut = _removal()
    removed = sum(cut.values())
    parts = {}
    ground = before = 0
    for uid in (_BARK, _POCKET, *(_MASK + code for code in ("0_11", "0_12", "0_15", "0_16", "1_02"))):
        mb = parts[uid] = MeshBuilder(uid)
        _retain(mb, (root / specs[uid]["obj_path"]).read_text("utf8"), cut)
        before += mb.triangle_count
        ground += _undergrowth(mb)
    if any(cut.values()):
        raise ValueError("R25 garden topology changed; incomplete crown match")
    for record in _TREES:
        wood = parts[_POCKET if record[0] == 200 else _BARK]
        _tree(wood, parts[_MASK + record[-1]], *record[:-1])
    _bind(scene, root)
    added = sum(x.triangle_count for x in parts.values()) - before
    for uid, mb in parts.items():
        if not mb.triangle_count or set(mb.materials_used) - scene["materials"].keys():
            raise ValueError(f"Invalid R41 foliage section {uid}")
        if uid.startswith(_MASK) and np.ptp(mb._verts, axis=0).max() > 21.0:
            raise ValueError("R41 masked foliage bounds too large")
        path = f"meshes/{uid}_r41.obj"
        mb.export_obj(root / path)
        specs[uid].update(obj_path=path, materials=mb.materials_used)
        for name in ("r41_meshes", "r09_import_normals"):
            if uid not in scene.setdefault(name, []):
                scene[name].append(uid)
    scene["r41_needles"] = dict(roots=len(_TREES), removed=removed, added=added, understory=ground)
