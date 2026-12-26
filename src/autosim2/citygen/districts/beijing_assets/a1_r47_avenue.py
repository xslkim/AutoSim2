"""Bare roadside crowns on the station side of Hongda.

The six existing pits, paint lines, low pruning scars and root flares stay in
place. New solid wood grows from the actual top ring of each R34 trunk. Heights,
pruning and reach are visual estimates. All lengths are in metres.
"""

from math import atan2, cos, pi, radians, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r21_street_trees as avenue
from . import a1_r27_grove as grove
from . import a1_r34_bark as bark
from .a1_r10_hongda import HD_BRG, street_edge
from .a1_r10_winter import _terminal

_ID = "R21_Avenue"
_ANGLE = radians(90.0 - HD_BRG)
_ALONG = np.array([cos(_ANGLE), sin(_ANGLE), 0.0])
_INWARD = np.array([sin(_ANGLE), -cos(_ANGLE), 0.0])
_UP = np.array([0.0, 0.0, 1.0])
# From the centre of the first live fork, in the local frame of the kerb.
# Each main limb has a different attachment level, reach, rise and elbow.
# The trees at the van and the stair are kept open over the station signs.
_SCAFFOLDS = {
    28: ((0, -1.84, 0.55, 1.64), (1, 0.82, -1.21, 1.65), (2, 1.36, 1.01, 1.49), (4, -0.71, 0.43, 1.16)),
    42: (
        (0, 0.89, 1.25, 1.66),
        (1, -1.91, -0.11, 1.4),
        (2, 1.91, -0.78, 1.05),
        (3, -0.72, -1.51, 1.64),
        (4, -0.55, 1.21, 1.67),
    ),
    73: (
        (0, 0.48, 0.95, 1.97),
        (1, 1.52, -0.08, 0.99),
        (2, -1.36, -0.47, 1.82),
        (3, 0.13, -1.6, 1.33),
        (5, -0.81, 0.17, 1.35),
    ),
    88: (
        (0, 0.32, -0.53, 2.29),
        (1, -1.59, 0.32, 1.81),
        (2, 2.58, -0.39, 0.75),
        (3, 0.88, 1.38, 1.92),
        (5, -0.96, -1.23, 1.51),
    ),
    97.5: (
        (0, 2.21, 0.62, 1.42),
        (1, -2.19, 0.77, 0.68),
        (2, 0.43, -1.47, 1.64),
        (3, -0.54, 1.86, 1.95),
        (4, 1.73, -0.37, 1.05),
    ),
    112: ((0, -0.75, 0.24, 2.87), (1, 0.41, -1.47, 2.63), (3, 1.35, 0.96, 2.21), (5, -1.38, -0.55, 1.62)),
}


def _unit(p):
    return p / np.linalg.norm(p)


def _branch(mb, rng, points, radii, count, base=None):
    """Parallel-transport bark around crooks. Preserve the whole root ring."""
    points = np.asarray(points)
    tangent = np.gradient(points, axis=0)
    basis = base[0] - points[0] if base is not None else _ALONG
    rings = []
    phase = rng.uniform(0.0, tau)
    theta = np.arange(count) * tau / count
    for k, (p, d, r) in enumerate(zip(points, tangent, radii)):
        if base is not None and not k:
            rings.append(base)
            continue
        axis = _unit(d)
        if abs(axis @ _unit(basis)) > 0.964:
            basis = _INWARD if abs(axis @ _INWARD) < 0.93 else _UP
        side = _unit(np.cross(axis, basis))
        basis = np.cross(side, axis)
        ridge = 1.0 + 0.054 * np.sin(3.0 * theta + phase + 0.43 * k) + 0.025 * np.cos(5.0 * theta - phase)
        rings.append(
            p + r * ridge[:, None] * (np.cos(theta)[:, None] * basis + np.sin(theta)[:, None] * side)
        )
    rings = np.array(rings)
    # The upper, unpainted section of R34 has the same fissures as the bole.
    # A narrowing U chart keeps those fissures the same size on smaller wood.
    length = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    slot = "r34_weathered"
    start = len(mb._uvs)
    bark._stitch(mb, rings, slot, 0.0, 0.348 + 0.61 * length / max(2.7, length[-1]))
    scale = min(1.0, tau * radii[0] / 1.05)
    off = rng.random()
    mb._uvs[start:] = [(off + u * scale, v) for u, v in mb._uvs[start:]]


def _spray(mb, rng, point, heading, pitch, size, limit=0.018):
    """Alternating dormant spurs, a crooked extension and a subordinate split."""
    u = rng.uniform

    def step(p, yaw, elevation, length):
        return avenue._shift(p, yaw, cos(elevation) * length, sin(elevation) * length)

    a = step(point, heading, pitch, size * 0.31)
    b = step(a, heading + u(-0.63, 0.63), pitch + u(-0.33, 0.21), size * 0.38)
    c = step(b, heading + u(-0.31, 0.42), pitch + u(-0.15, 0.28), size * 0.31)
    radius = min(limit, u(0.009, 0.015))
    avenue._wood(
        mb,
        [point, a, b, c],
        [radius, radius * 0.77, min(0.0063, radius * 0.63), min(0.0045, radius * 0.49)],
        3,
        rng.random(),
    )
    sign = rng.choice((-1, 1))
    for parent, angle, scale in ((a, 0.81, 0.58), (b, -1.12, 0.49), (c, 0.22, 0.42)):
        az = heading + angle * sign * u(0.74, 1.5)
        ang = pitch + u(-0.45, 0.45)
        span = size * scale * u(0.67, 1.25)
        tip = step(parent, az, ang, span * 0.64)
        end = step(tip, az + u(-0.47, 0.52), ang + 0.23, span * 0.36)
        thick = min(0.0056, radius * 0.49)
        # Embed the distal split inside the parent taper, not at its open tip.
        knot = tuple(0.43 * x + 0.57 * y for x, y in zip(parent, tip))
        _terminal(mb, parent, tip, thick)
        _terminal(mb, knot, end, thick * 0.36)
        if rng.random() < 0.71:
            _terminal(mb, parent, step(parent, az + sign * 1.32, ang + 0.26, span * 0.55), 0.76 * thick)
    # Small remaining seed husks under selected twigs, no leaf cards.
    if rng.random() < 0.19:
        bud = step(b, heading, -1.42, u(0.058, 0.122))
        _terminal(mb, b, bud, 0.0034)
        for j in range(rng.randint(2, 4)):
            avenue._leaf(mb, rng, bud, heading + 2.12 * j, u(0.035, 0.072), True)


def _secondary(mb, rng, start, azimuth, span, rise, pendant, parent_radius):
    u = rng.uniform
    points = [tuple(start)]
    bend = u(-0.37, 0.43)
    for t in (0.24, 0.55, 0.78, 1.0):
        offset = bend * (1.0 - t) + u(-0.13, 0.13)
        points.append(avenue._shift(start, azimuth + offset, span * t, rise * t - 0.11 * sin(t * pi)))
    radius = min(u(0.022, 0.036), 0.81 * parent_radius)
    widths = [radius, radius * 0.89, radius * 0.71, min(radius * 0.63, 0.014), min(0.010, radius * 0.54)]
    avenue._wood(mb, points, widths, 5, rng.random())
    for j in range(1, 5):
        angle = azimuth + (-1.0) ** j * u(0.23, 1.39)
        pitch = u(-0.92, 0.22) if pendant and j < 4 else u(0.39, 1.38)
        _spray(mb, rng, points[j], angle, pitch, u(0.38, 0.78), 0.91 * widths[j])


def _reach(mb, rng, start, delta, radius, level):
    """Swollen collar, spreading elbow, upright extension and alternate forks."""
    u = rng.uniform
    az = atan2(delta[1], delta[0])
    side = np.array([-sin(az), cos(az), 0.0])
    flat = delta[2] < 1.45
    elbow = u(-0.27, 0.29)
    bow = u(0.14, 0.33) if not flat else u(-0.15, 0.12)
    points = [start]
    for t in (0.065, 0.136, 0.234, 0.38, 0.52, 0.65, 0.79, 0.91, 1.0):
        wave = sin(t * pi)
        broad = elbow * wave + 0.071 * sin(t * tau + level) * wave
        points.append(start + delta * t + side * broad - _UP * (bow * wave) + side * wave * u(-0.05, 0.05))
    radii = radius * np.array([1.09, 1.28, 1.11, 0.95, 0.85, 0.7, 0.56, 0.41, 0.33, 0.235])
    radii[-2:] = np.maximum(radii[-2:], [0.021, 0.016])
    _branch(mb, rng, points, radii, 9)
    for j, k in enumerate((3, 5, 6, 8, 9)):
        low = flat and j < 3
        theta = az + (-1.0) ** (j + level) * u(0.48, 1.45)
        reach = u(0.32, 0.83) if j < 4 else u(0.25, 0.58)
        rise = u(-0.25, 0.42) if low else u(0.42, 1.19)
        _secondary(mb, rng, points[k], theta, reach, rise, low, radii[k])
    # Old pruning often leaves short side shoots below the new growing tips.
    _spray(mb, rng, points[4], az + 1.35, u(0.5, 1.26), u(0.52, 1.08))


def _crown(mb, pit, t, ring):
    rng = Random(47000 + int(10 * t))
    u = rng.uniform
    base = ring.mean(axis=0)
    radius = np.linalg.norm(ring - base, axis=1).mean()
    # Offset of the apical leader. Distinct asymmetric growth habits per pit.
    lean = {28: 0.29, 42: -0.71, 73: 0.35, 88: -1.06, 97.5: 0.61, 112: 0.47}[t]
    height = pit.height - base[2] - 1.15
    start = len(mb._verts)
    axis = [base]
    for f in (0.087, 0.188, 0.29, 0.417, 0.553, 0.704, 0.854, 1.0):
        dx = lean * f + 0.15 * sin(4.3 * f) * (-1 if t == 88 else 1) + u(-0.063, 0.062)
        dy = 0.23 * sin(6.8 * f + t * 0.3) * f + u(-0.052, 0.063)
        axis.append(base + _ALONG * dx + _INWARD * dy + _UP * f * height)
    radii = radius * np.array([1.0, 0.98, 0.86, 0.72, 0.61, 0.46, 0.31, 0.21, 0.147])
    _branch(mb, rng, axis, radii, 28, ring)
    for level, (index, x, y, z) in enumerate(_SCAFFOLDS[t]):
        r = radius * (0.69 - 0.08 * level)
        _reach(mb, rng, axis[index], _ALONG * x + _INWARD * y + _UP * z, r, level)
    for i in (5, 6, 7, 8):
        _secondary(mb, rng, axis[i], _ANGLE + 2.4 * i, u(0.31, 0.84), u(0.36, 0.84), False, radii[i])
    # The roadway lies on the negative transverse side at all six locations.
    # Limit overhang continuously so the seams and new branch junctions stay joined.
    xyz = np.asarray(mb._verts[start:])
    local = xyz - np.array([*pit.xy, 0.0])
    across = local @ _INWARD
    outer = np.maximum(0.0, -across - 0.68)
    reach = 0.68 + 1.05 * bark._ease((xyz[:, 2] - 5.0) / 1.28)
    inner = np.maximum(0.0, across - 1.42)
    xyz += (outer - reach * np.tanh(outer / reach) - inner + 1.55 * np.tanh(inner / 1.55))[
        :, None
    ] * _INWARD
    mb._verts[start:] = list(map(tuple, xyz.tolist()))


def _crook(fields, stem, xyz, t):
    """Turn the upper stem toward the S10 sight line, keeping all paint intact."""
    if t == 88:
        amplitude, lo, span = -0.946, 2.29, 1.73
    elif t == 97.5:
        amplitude, lo, span = 0.55, 2.61, 1.84
    else:
        return
    # Apply a horizontal shear above the last old pruning scar. Transport
    # normals by its inverse transpose, also on the duplicated UV seam.
    data = np.unique(stem.reshape(-1, 3)[:, (0, 2)], axis=0)
    vi, ni = data[xyz[data[:, 0], 2] > lo].T
    q = np.clip((xyz[vi, 2] - lo) / span, 0.0, 1.0)
    xyz[vi] += amplitude * bark._ease(q)[:, None] * _ALONG
    normals = np.asarray([fields[2][i][3:].split() for i in ni], dtype=float)
    normals[:, 2] -= (normals @ _ALONG) * 6.0 * amplitude * q * (1.0 - q) / span
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    for i, j, n in zip(vi, ni, normals):
        x, y, z = 100.0 * xyz[i]
        fields[0][i] = f"v {x:.3f} {y:.3f} {z:.3f}"
        fields[2][j] = f"vn {n[0]:.5f} {n[1]:.5f} {n[2]:.5f}"


def finish_avenue(scene, folder):
    if scene.get("r47_avenue") or not scene.get("r45_bays"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _ID)
    fields, _, groups = grove._read(root / spec["obj_path"])
    xyz = np.array([line[2:].split() for line in fields[0]], dtype=float) * 0.01
    pits = {pit.xy: pit for pit in avenue._pits()}
    trees = {t: pits[street_edge(t, 1.0, 1.42)] for t in _SCAFFOLDS}
    before = sum(map(len, groups.values()))
    # Fully separated R21 crowns: the widest is 4.19 m from its pit and
    # adjacent pits are at least 9.5 m apart. The high stubs start above 2.92 m.
    for slot in ("r09_bark", "r34_limb", "r22_thin_twigs", *avenue._LEAF):
        tri = groups[slot]
        centres = xyz[tri[:, :, 0]].mean(axis=1)
        chosen = np.zeros(len(centres), dtype=bool)
        for pit in trees.values():
            chosen |= np.sum((centres[:, :2] - pit.xy) ** 2, axis=1) < 4.48**2
        groups[slot] = tri[~(chosen & (centres[:, 2] > 2.72))]
    mb = MeshBuilder("R47_Crowns")
    for t, pit in trees.items():
        items = []
        for mat in (*bark._FINISH, "r45_flank_lime"):
            faces = groups[mat]
            centre = xyz[faces[:, :, 0], :2].mean(1)
            items.append(faces[np.linalg.norm(centre - pit.xy, axis=1) < 1.05])
        stem = np.concatenate(items)
        if len(stem) != 1680:
            raise ValueError(f"Unexpected trunk rings at Hongda {t}")
        _crook(fields, stem, xyz, t)
        ring = bark._source_rings(stem, 28, xyz)[-1]
        _crown(mb, pit, t, ring)
    bark._combine(mb, fields, groups)
    after = sum(map(len, groups.values()))
    if after > before or set(groups) != set(spec["materials"]):
        raise ValueError(f"Avenue budget exceeded: {after} vs {before}")
    path = "meshes/R47_Avenue.obj"
    grove._write(root / path, _ID, fields, groups)
    spec.update(obj_path=path, materials=list(groups))
    if _ID not in scene.setdefault("r47_meshes", []):
        scene["r47_meshes"].append(_ID)
    scene["r47_avenue"] = dict(
        crowns=len(trees), solid_faces=mb.triangle_count, triangle_delta=after - before, measured=False
    )
    original = next(c for c in scene["cameras"] if c["id"] == "KerbSurvey")
    scene["cameras"].append(
        dict(
            original,
            id="WinterCrown",
            position_en_m=[*street_edge(93.7, 1.0, -9.06), 0.0],
            height_above_surface_m=1.83,
            bearing_deg=266.34,
            pitch_deg=15.2,
            hfov_deg=82.4,
            description="Hongda parking row, forked winter canopy and station stair",
        )
    )
