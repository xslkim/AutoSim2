"""Winter fittings on the private Rongjing scooter racks.

Re-use R37's complete, occupied assemblies to resolve the stance first. Only
then exchange the mirror hardware and selected handlebar covers. P01 and P04a
inform the silhouette and colour mix, not the individual fittings or sizes.
"""

from __future__ import annotations

from copy import copy
from math import atan2, cos, degrees, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r13_cycles as bike
from . import a1_r24_racks as racks
from . import a1_r37_bays as bays
from .a1_r06_life import _Part
from .a1_r13_cycles import ALLOY, GRAPHITE, LENS, TIRE, VINYL, _pipe
from .a1_r25_verge import _surface

# Occupied slots only, including the four R37 infills. Keep some original
# round pairs, some single mirrors and a few stripped-down electric bikes.
_KEEP = {
    (1, 0, 2),
    (1, 1, 4),
    (1, 2, 3),
    (1, 2, 10),
    (2, 0, 5),
    (2, 1, 1),
    (2, 1, 8),
    (2, 2, 5),
}
_SINGLE = {
    (1, 0, 0),
    (1, 0, 8),
    (1, 0, 11),
    (1, 0, 13),
    (1, 1, 1),
    (1, 1, 6),
    (1, 1, 10),
    (1, 2, 4),
    (1, 2, 7),
    (1, 2, 13),
    (2, 0, 0),
    (2, 0, 4),
    (2, 1, 3),
    (2, 1, 7),
    (2, 1, 12),
    (2, 2, 1),
    (2, 2, 4),
    (2, 2, 7),
}
_BARE = {(1, 0, 1), (1, 1, 2), (1, 2, 6), (1, 2, 17), (2, 0, 9), (2, 1, 2), (2, 2, 2)}
# The small raised winter bib wraps an existing padded leg shield. A
# separate soft basket liner fits inside the stock open mesh, never a bag.
_BIB = {
    (1, 0, 1),
    (1, 0, 12),
    (1, 1, 1),
    (1, 2, 2),
    (1, 2, 14),
    (2, 0, 2),
    (2, 0, 5),
    (2, 1, 3),
    (2, 1, 8),
    (2, 2, 0),
    (2, 2, 4),
}
_LINERS = {(1, 0, 3), (1, 0, 12), (1, 1, 8), (1, 2, 7), (2, 0, 9), (2, 1, 1), (2, 2, 1)}
_HEIGHT = (0.974, 1.021, 0.986, 1.018, 0.973, 0.949)
_PLAID, _BERRY, _SAGE = "r50_flannel", "r50_mulberry", "r50_sage"
_CREAM = "r30_fleece"


def _textiles(scene, root):
    """Three original half-metre swatches with stitched relief."""
    rng = np.random.default_rng(50118)
    y, x = (np.indices((512, 512), dtype="f") + 0.5) / 512
    noise = rng.normal(0.0, 1.0, x.shape).astype("f")
    weave = np.cos(tau * (x + y) * 142) * 4.5 + noise * 5.0
    a, b = np.abs((x * 4) % 1.0 - 0.5), np.abs((y * 4) % 1.0 - 0.5)
    bands = (a < 0.21) * 0.17 + (b < 0.21) * 0.17
    trim = (np.abs(a - 0.27) < 0.017) | (np.abs(b - 0.27) < 0.017)
    bias = np.minimum(abs(((x + y) * 4) % 1.0 - 0.5), abs(((x - y) * 4) % 1.0 - 0.5))
    seam = np.exp(-((bias / 0.026) ** 2))
    lift = np.sin(np.pi * bias)
    # Faded tiny printed flowers, packed in offset rows.
    u = (x * 7 + 0.5 * np.floor(y * 8)) % 1.0 - 0.5
    v = (y * 8) % 1.0 - 0.5
    rad = np.hypot(u, v)
    petal = rad < 0.166 + 0.063 * np.sin(5 * np.arctan2(v, u))
    for name, base, detail in (
        (
            _PLAID,
            (87, 112, 133),
            -bands[..., None] * (85, 90, 115) + trim[..., None] * (99, 86, 68),
        ),
        (
            _BERRY,
            (119, 60, 72),
            petal[..., None] * (75, 80, 78) + (rad < 0.055)[..., None] * (19, 20, -21),
        ),
        (_SAGE, (103, 123, 112), 0.0),
    ):
        shade = weave + lift * 9.0 - seam * 26.0
        rgb = base + shade[..., None] + detail
        _surface(
            scene,
            root,
            name,
            rgb,
            0.23 * lift - 0.29 * seam + 0.004 * weave,
            199.0 + weave + seam * 17.0,
            0.53,
        )


def _stance(stock, posed):
    """Recover the exact R37 lean and stretch without replaying random draws."""
    src, dst = np.asarray(stock._verts), np.asarray(posed._verts)
    i = np.flatnonzero((src[:, 2] > 0.2) & (src[:, 2] < 0.49))[0]
    y, z = src[i, 1:]
    v, h = dst[i, 1:]
    roll = atan2(v * z - h * y, v * y + h * z)
    j = src[:, 2].argmax()
    z = src[j, 2]
    stretch = (dst[j, 2] * cos(roll) + dst[j, 1] * sin(roll) - z) / (z - 0.49)
    return degrees(roll), stretch


def _compact(mesh):
    """Drop old fittings from the OBJ vertex, UV and normal streams too."""
    groups = mesh._faces_by_mat
    faces = np.concatenate(list(groups.values()))
    for col, attr in enumerate(("_verts", "_uvs", "_normals")):
        keep, indices = np.unique(faces[:, :, col], return_inverse=True)
        stream = getattr(mesh, attr)
        setattr(mesh, attr, [stream[i - 1] for i in keep])
        faces[:, :, col] = indices.reshape(faces.shape[:2]) + 1
    start = 0
    for mat, group in groups.items():
        stop = start + len(group)
        groups[mat] = faces[start:stop].tolist()
        start = stop
    return mesh


def _strip_mirrors(stock, h):
    """Leave the black socket boots. Retire both stems, shells and glasses."""
    mesh = copy(stock)
    mesh._faces_by_mat = dict(stock._faces_by_mat)
    vertices = np.asarray(stock._verts)
    for k, count in ((ALLOY, 48), (GRAPHITE, 200), (LENS, 200)):
        faces = mesh._faces_by_mat[k]
        _, y, z = vertices[np.asarray(faces)[:, :, 0] - 1].mean(axis=1).T
        take = (abs(y) > 0.15) & (z > h + (0.04 if k == ALLOY else 0.14))
        if take.sum() != count:
            raise ValueError(f"R13 mirror group changed: {k}")
        mesh._faces_by_mat[k] = [f for f, remove in zip(faces, take) if not remove]
    return _compact(mesh)


def _mirrors(p, style, h, key, color, rng):
    if key in _BARE or key in _KEEP:
        return
    sides = (rng.choice((-1, 1)),) if key in _SINGLE else (-1, 1)
    if key == (1, 0, 11):
        # A single left-hand mirror above the parked helmet.
        sides = (1,)
    width, height, power = rng.choice(
        ((0.071, 0.04, 0.54), (0.054, 0.05, 1.0), (0.064, 0.04, 0.72))
    )
    stem = rng.choice((GRAPHITE, ALLOY, GRAPHITE))
    shell = rng.choice((color, "r13_silver", VINYL, "r13_chalk", color))
    if key == (1, 0, 12):
        width, height, power = 0.063, 0.044, 0.69
        shell = "r13_silver"
    rise = rng.uniform(0.176, 0.284)
    for d in sides:
        x = 0.219 + d * (0.033 if style == 3 else -0.016)
        roll = rng.uniform(-0.24, 0.26)
        yaw = rng.uniform(-0.36, 0.29) * d
        tilt = rng.uniform(-0.08, 0.22)
        cx = x + rng.uniform(-0.023, 0.087)
        cy = d * rng.uniform(0.199, 0.231)
        cz = h + rise + rng.uniform(-0.021, 0.018)

        def at(u, v, w):
            a, b = v * cos(roll) - w * sin(roll), w * cos(roll) + v * sin(roll)
            q = u * cos(tilt) + b * sin(tilt)
            return (
                cx + q * cos(yaw) - a * sin(yaw),
                cy + q * sin(yaw) + a * cos(yaw),
                cz + b * cos(tilt) - u * sin(tilt),
            )

        mount = (x + 0.041, d * 0.181, h + 0.063)
        socket = at(0.004, -d * width * 0.29, -height * 0.71)
        elbow = h + 0.063 + 0.36 * (socket[2] - h - 0.063)
        _pipe(
            p,
            stem,
            [
                mount,
                (x + 0.052, d * 0.188, elbow),
                (cx + 0.009, d * 0.2, 0.56 * socket[2] + 0.44 * elbow),
                socket,
            ],
            0.0065,
            6,
        )
        p.link(
            GRAPHITE,
            socket,
            at(0.003, -d * width * 0.29, -height * 1.09),
            0.014,
            0.009,
            7,
        )

        def contour(depth, scale):
            def signed(k):
                return (1 if k >= 0 else -1) * abs(k) ** power

            return [
                at(
                    depth,
                    width * scale * signed(cos(t)),
                    height * scale * signed(sin(t)),
                )
                for t in (j * tau / 12 for j in range(12))
            ]

        rim = contour(-0.014, 0.87)
        edge = contour(-0.009, 1.0)
        p.mb.add_loft([contour(-0.016, 0.48), rim], LENS, cap_start=True)
        p.mb.add_loft([rim, contour(-0.017, 0.94), edge], GRAPHITE)
        p.mb.add_loft(
            [edge, contour(0.006, 0.98), contour(0.018, 0.76), contour(0.023, 0.32)],
            shell,
            cap_end=True,
        )


def _uv(mb, cloth):
    # Continuous local projection across sewn parts, before lean or bearing.
    # The oblique basis turns the check on the trailing folds and cuff ends.
    for face in mb._faces_by_mat[cloth]:
        for v, t, _ in face:
            x, y, z = mb._verts[v - 1]
            mb._uvs[t - 1] = (2.0 * y + 0.721 * x, 2.0 * z - 1.547 * x)


def _winter(style, cloth):
    """Keep R24's fitted lower panels and piping, replacing closed cuff ends."""
    m = racks._winter(style, cloth)
    # The first closed loft is the quilt. The final two are the old mitts.
    faces = m._faces_by_mat[cloth]
    if len(faces) != 680:
        raise ValueError("Expected R24 padded leg shield")
    m._faces_by_mat[cloth] = faces[:-200]
    faces = m._faces_by_mat[VINYL]
    x, _, z = np.asarray(m._verts)[np.asarray(faces)[:, :, 0] - 1].mean(axis=1).T
    m._faces_by_mat[VINYL] = [
        f for f, remove in zip(faces, (x < 0.114) & (z > 0.86)) if not remove
    ]
    if len(m._faces_by_mat[VINYL]) != 140:
        raise ValueError("Expected two R24 skirt seams")
    _uv(m, cloth)
    return _compact(m)


def _gauntlets(p, style, h, cloth, rng):
    """Open, lined cuffs. The elastic at the grip and the free mouth are offset."""
    trim = rng.choice((_CREAM, "r30_taupe", "r30_oxford"))
    length = rng.uniform(0.136, 0.192)
    for d in (-1, 1):
        x = 0.219 + d * (0.033 if style == 3 else -0.016)
        droop = rng.uniform(-0.052, 0.022)
        twist = rng.uniform(-0.22, 0.35)
        phase = rng.random() * tau

        def ring(dx, a, b):
            rear = max(0.0, -dx / length)
            pts = []
            for i in range(14):
                angle = i * tau / 14
                wrinkle = 1.0 + 0.056 * cos(angle * 3 + phase) + 0.031 * sin(5 * angle)
                u = a * cos(angle) * wrinkle
                v = b * sin(angle) * wrinkle
                pts.append(
                    (
                        x + dx + rear * (v * 0.23 + u * twist),
                        d * (0.223 + 0.005 * rear) + u + v * 0.096 * d,
                        h + 0.021 + droop * rear + v + 0.14 * u * d,
                    )
                )
            return pts

        mouth = ring(-length, 0.063, 0.054)
        cuff = ring(-length + 0.017, 0.074, 0.063)
        p.mb.add_loft(
            [ring(-0.076, 0.044, 0.036), ring(-length + 0.026, 0.055, 0.044), mouth],
            TIRE,
            cap_start=True,
        )
        p.mb.add_loft(
            [
                mouth,
                ring(-length - 0.004, 0.069, 0.061),
                ring(-length + 0.005, 0.075, 0.069),
                cuff,
            ],
            trim,
        )
        tube = [
            cuff,
            ring(-length + 0.031, 0.069, 0.061),
            ring(-0.082, 0.077, 0.068),
            ring(-0.038, 0.081, 0.082),
            ring(0.022, 0.086, 0.084),
            ring(0.079, 0.075, 0.07),
            ring(0.101, 0.043, 0.042),
        ]
        p.mb.add_loft(tube, cloth, cap_end=True)
        # The hand slit stays recessed from the lip. Narrow piping follows
        # the outer arm and turns over the clutch lever at the front.
        edge = [loop[1 if d > 0 else 6] for loop in tube]
        _pipe(p, trim, edge, 0.0037, 5)
        _pipe(p, trim, tube[-1] + [tube[-1][0]], 0.003, 5)


def _bib(p, h, cloth, rng):
    """A quilted chest flap with a collapsed corner and a bound perimeter."""
    rise = rng.uniform(0.121, 0.218)
    skew = rng.uniform(-0.042, 0.044)
    phase = rng.random() * tau
    loops = []
    for i in range(10):
        v = i / 9
        row = []
        for j in range(-7, 8):
            u = j / 7
            curl = v**3 * (0.014 + 0.041 * (u + 0.46) ** 2)
            fold = 0.013 * sin(2.8 * u + 4 * v + phase) + 0.009 * sin(u * 9 + phase)
            pleat = 0.012 * (i % 2) * (1.0 - u * u)
            x = 0.162 - 0.105 * v + 0.032 * u * u + fold - pleat + curl
            y = u * (0.17 - 0.025 * v + 0.013 * sin(3 * v))
            z = h - 0.072 + v * (rise + 0.072 + skew * u) + fold * 0.44 - 0.68 * curl
            row.append((x, y, z))
        reverse = [(x + 0.024, y, z - 0.002) for x, y, z in reversed(row)]
        loops.append(row + reverse)
    p.mb.add_loft(loops, cloth, flip=True)
    for loop, flip in ((loops[0], False), (loops[-1], True)):
        for j in range(14):
            p.mb.add_quad(
                loop[j], loop[j + 1], loop[-j - 2], loop[-j - 1], cloth, flip=flip
            )
    for j in (0, 14):
        _pipe(p, "r30_taupe", [loop[j] for loop in loops], 0.005, 6)
    _pipe(p, _CREAM, loops[-1][:15], 0.0065, 6)


def _liner(p, style, cloth, rng):
    """Crushed drawstring bag seated on the floor of an empty wire basket."""
    if style < 2:
        x, z, a, b, height = 0.531, 0.69, 0.109, 0.145, 0.195
    elif style in (3, 5):
        x, z, a, b, height = (
            (0.617 if style == 3 else 0.604),
            (0.598 if style == 3 else 0.591),
            0.124,
            0.163,
            0.18,
        )
    else:
        raise ValueError("Expected R13 wire basket")
    phase = rng.random() * tau
    rings = []
    for t, w in (
        (0.0, 0.81),
        (0.24, 0.86),
        (0.85, 0.94),
        (1.0, 0.98),
        (1.14, 0.92),
        (1.21, 0.68),
        (1.23, 0.54),
        (1.19, 0.47),
        (0.88, 0.51),
    ):
        loop = []
        for j in range(20):
            theta = tau * j / 20
            u, v = cos(theta), sin(theta)
            slack = 1.0 + (0.04 + 0.06 * max(0.0, t - 1.0) * 4) * sin(theta * 6 + phase)
            loop.append(
                (
                    x + a * w * u * slack,
                    b * w * v * slack,
                    z
                    + t * height
                    + 0.018 * t * (0.3 * cos(j * 5) + sin(theta * 2 + phase)),
                )
            )
        rings.append(loop)
    p.mb.add_loft(rings[:-1], cloth, cap_start=True)
    p.mb.add_loft(rings[-2:], "r30_oxford", cap_end=True)
    _pipe(p, "r30_taupe", rings[-3] + rings[-3][:1], 0.0038)
    xx, yy, zz = rings[-3][1]
    _pipe(
        p,
        _CREAM,
        (
            (xx, yy, zz),
            (xx + 0.039, yy + 0.016, zz + 0.014),
            (xx + 0.071, yy, zz - 0.003),
            (xx + 0.083, yy - 0.018, zz - 0.063),
        ),
        0.0026,
    )


def _write(scene, root, spec, mesh):
    slots = mesh.materials_used
    if len(slots) > 60 or not set(slots) <= scene["materials"].keys():
        raise ValueError(f"R50 parking material error on {mesh.name}")
    path = f"meshes/{mesh.name}_r50.obj"
    mesh.export_obj(root / path)
    spec.update(obj_path=path, materials=slots)
    scene.setdefault("r50_meshes", []).append(mesh.name)


def finish_racklife(scene, folder):
    """Exchange fittings on parked vehicles only. No changes to actors or motion."""
    if scene.get("r50_racklife") or not scene.get("r37_meshes"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    actors = {a["id"]: a for a in scene["props"]}
    _textiles(scene, root)
    templates = [bike._vehicle(i) for i in range(5)] + [bays._compact()]
    stripped = {i: _strip_mirrors(templates[i], _HEIGHT[i]) for i in range(2, 6)}
    counts = dict(
        replaced=0,
        mirrors=0,
        cuffs=0,
        bibs=0,
        liners=0,
        triangle_delta=0,
        measured=False,
    )
    for row, bay in bays._PAINT:
        out = MeshBuilder(f"R13_Bay_{row}_{bay}")
        origin = actors[out.name]["position_en_m"][:2]
        inventory = list(racks._back(row, bay)) + list(bays._INFILL.get((row, bay), ()))
        for j, (x, r, az, color, parts, _) in enumerate(
            bays._units(row, bay, templates)
        ):
            key = row, bay, j
            entry = inventory[j]
            style = entry[3]
            fitted = len(entry) > 5 and entry[5]
            h = _HEIGHT[style]
            before = sum(len(f) for m in parts for f in m._faces_by_mat.values())
            stance = _stance(templates[style], parts[0])
            rng = Random(50100 + row * 1000 + bay * 100 + j)
            cloth = rng.choice((_PLAID, _BERRY, _SAGE))
            # Distinct fabrics where consecutive machines face the same way.
            if key in {(1, 0, 13), (1, 2, 13), (2, 1, 8)}:
                cloth = _PLAID
            elif key in {(1, 2, 3), (2, 1, 4)}:
                cloth = _SAGE
            extra = MeshBuilder()
            p = _Part(extra, (0.0, 0.0), 0.0, 90.0)
            if style >= 2 and key not in _KEEP:
                parts[0] = bays._pose(stripped[style], *stance)
                _mirrors(p, style, h, key, color, rng)
                counts["replaced"] += 1
                counts["mirrors"] += 0 if key in _BARE else 1 if key in _SINGLE else 2
            if fitted:
                parts[1] = bays._pose(_winter(style, cloth), *stance)
                _gauntlets(p, style, h, cloth, rng)
                counts["cuffs"] += 2
                if key in _BIB:
                    _bib(p, h, cloth, rng)
                    counts["bibs"] += 1
            if key in _LINERS:
                lining = _SAGE if cloth == _BERRY else _PLAID
                _liner(p, style, lining, rng)
                counts["liners"] += 1
            if extra._verts:
                for fabric in (_SAGE, _PLAID, _BERRY):
                    if fabric in extra._faces_by_mat:
                        _uv(extra, fabric)
                parts.append(bays._pose(bays._finished(extra), *stance))
            counts["triangle_delta"] += (
                sum(len(f) for m in parts for f in m._faces_by_mat.values()) - before
            )
            for part in parts:
                bike._place(out, part, origin, x, r, az, color)
        _write(scene, root, specs[out.name], out)
    scene["r50_racklife"] = counts
    ref = next(cam for cam in scene["cameras"] if cam["id"] == "Racks")
    scene["cameras"].append(
        dict(
            ref,
            id="RackLife",
            position_en_m=[*racks.yard.xy(120.3, 21.62), 0.0],
            height_above_surface_m=1.57,
            bearing_deg=282.0,
            pitch_deg=-9.5,
            hfov_deg=64.0,
            description="Winter hand covers, basket liners and mirror fittings beside the A1 walk",
        )
    )
