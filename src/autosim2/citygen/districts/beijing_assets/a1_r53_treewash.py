"""Station-side whitewash and rooted collars at the four Hongda parking pits.

The kerb chainages are R48's. Brush heights and weathering are estimates from
the winter views. The old paint is replaced in place, never covered by a shell.
"""

from math import tau
from pathlib import Path

import numpy as np
from PIL import Image

from . import a1_r27_grove as grove
from .a1_r06_surfaces import _field, _normal
from .a1_r10_hongda import street_edge
from .a1_r25_verge import _write
from .a1_r34_bark import _ease, _source_rings

_AVENUE = "R21_Avenue"
_OLD = "r49_abraded_lime"
_LIME = "r53_brush_lime"
_SOIL = 0.167
# R48 chainage, height above soil, loss bias, expected separate R34 root count.
_TREES = (
    (67.25, 0.973, 0.09, 5),
    (82.37, 1.114, -0.026, 4),
    (97.5, 1.028, 0.027, 7),
    (112.0, 0.923, 0.15, 6),
)
_ROWS = 17
_SIDES = 28
_W, _H, _PAD = 512, 1024, 12


def _flare(fields, stem, rings, rng, roots):
    """Widen the lowest flutes into asymmetrical buttresses below the soil."""
    cols = np.arange(_SIDES)
    centre = rings.mean(1)
    delta = rings[:, :, :2] - centre[:, None, :2]
    widths = np.linalg.norm(delta, axis=2)
    # Carry a few large flutes past the soil plane. In between, draw in the
    # lower skirt. The lowest row is buried all around, even at a hollow.
    row = np.array([0.148, 0.161, 0.171, 0.185, 0.211, 0.254, 0.307, 0.389])[:, None]
    f = np.clip((0.46 - row) / 0.29, 0.0, 1.0)
    taper = f**2 * (0.21 + 0.79 * np.exp(-np.maximum(row - _SOIL, 0.0) / 0.042))
    relief = np.zeros((8, _SIDES))
    start = rng.uniform(0.0, _SIDES)
    for i in range(roots):
        at = start + i * _SIDES / roots + rng.uniform(-0.52, 0.52)
        d = cols - at + rng.uniform(-1.3, 1.3) * (1.0 - f)
        spread = rng.uniform(1.01, 1.27) + 0.77 * (1.0 - f)
        peak = np.exp((np.cos(d * tau / _SIDES) - 1.0) / ((tau / _SIDES * spread) ** 2))
        relief += taper * peak * rng.uniform(0.064, 0.212)
    # Smooth the old bark lobes where the trunk fans into the soil.
    r = widths[:8]
    base = r + 0.22 * f * (np.roll(r, 1, axis=1) + np.roll(r, -1, axis=1) - 2.0 * r)
    radius = base * (1.0 - 0.131 * f) + relief
    delta[:8] *= (np.minimum(radius, 0.532) / widths[:8])[:, :, None]
    rings[:8, :, :2] = delta[:8] + centre[:8, None, :2]
    rings[:8, :, 2] = row + (rings[:8, :, 2] - centre[:8, None, 2]) * (1.0 - f)
    # Preserve the original seam above the root swell. Every UV duplicate
    # shares the same position and radial normal in the R34 trunk chart.
    pairs = stem.reshape(-1, _SIDES, 2, 3, 3)
    ids = pairs[:8, :, 0, 0, :].reshape(-1, 3)
    du = np.roll(rings, -1, axis=1) - np.roll(rings, 1, axis=1)
    normal = np.cross(du, np.gradient(rings, axis=0))
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    for (vi, _, ni), p, n in zip(ids, rings[:8].reshape(-1, 3), normal[:8].reshape(-1, 3)):
        fields[0][vi] = "v %.3f %.3f %.3f" % tuple(p * 100.0)
        fields[2][ni] = "vn %.5f %.5f %.5f" % tuple(n)


def _tile(rng, old, u0, levels, old_v, height, loss):
    """Wrap a single circumference. Restore the original bark at the upper join."""
    w, h = _W - 2 * _PAD, _H
    u = (np.arange(w, dtype="f")[None, :] + 0.5) / w
    z = 1.0 - (np.arange(h, dtype="f")[:, None] + 0.5) / h
    # Slightly stretch the chart around the soil lip so broad root sweeps
    # get their own texture area rather than stretching a single texel.
    v = np.interp(levels, [0.14, 0.177, 0.302, 1.92], [0.016, 0.091, 0.199, 0.975])
    if np.min(np.diff(v)) <= 0 or v[-1] > 0.98:
        raise ValueError("Invalid Hongda collar chart")
    above = np.interp(z, v, levels).astype("f") - _SOIL
    rows = np.minimum(
        old[0].shape[0] - 1, ((1.0 - np.interp(z, v, old_v)) * old[0].shape[0]).astype(int)
    )
    cols = ((u0 + u) % 1.0 * old[0].shape[1]).astype(int)
    wood, rind, rough = (a[rows, cols] for a in old)

    def noise(x, y):
        return _field(rng, w, h, x, y)

    plate = noise(26, 18)
    grain = noise(124, 227)
    grit = noise(334, 544)
    stain = noise(9, 11)
    stroke = noise(83, 9)
    # Interrupted vertical clefts. Dark bark shows through in their cores,
    # while lime clings to the ridges and to the edges of the peeling plates.
    t = (
        29.0 * u
        + 0.51 * noise(7, 6)
        + 0.27 * noise(23, 18)
        + 0.111 * plate
        + 0.052 * grain
        + 0.025 * grit
    )
    d = abs(t - np.rint(t))
    crack = np.exp(-((d / 0.076) ** 2)) * _ease(0.43 + 0.58 * noise(33, 27) + 0.21 * grain)
    # Secondary scales follow shorter diagonal fractures between the clefts.
    chip = _ease((0.14 - abs(noise(25, 20) + 0.13 * grain)) * 7.0) * _ease(
        0.55 + 0.52 * plate + 0.24 * grit
    )
    crack = np.maximum(crack, 0.57 * chip)
    flakes = _ease(
        (0.32 * plate + 0.31 * noise(50, 61) + 0.23 * grain + 0.143 * grit + 0.072 * stain + loss - 0.40)
        * 2.3
    )
    lip = height + 0.018 * noise(13, 1) + 0.012 * noise(44, 2) + 0.008 * stroke + 0.005 * grit
    edge = _ease((lip - above) / 0.016 + 0.5)
    mud = _ease((0.224 - above + 0.069 * stain + 0.019 * grain) / 0.223)
    bare = _ease((above - 0.056 + 0.028 * stroke + 0.029 * plate) / 0.062)
    film = (
        edge
        * bare
        * np.clip(
            0.949 - 0.68 * flakes - 0.84 * crack - 0.19 * mud + 0.042 * grain + 0.047 * stroke, 0.0, 1.0
        )
    )
    chalk = 222.0 + 7.0 * plate + 8.0 * stain + 5.0 * stroke + 5.0 * grit - 34.0 * crack - 41.0 * mud
    pigment = chalk[:, :, None] + np.array([2.0, 1.0, -5.0], dtype="f")
    wet = _ease((0.113 - above + 0.018 * grain) / 0.128)
    wood *= (1.0 - 0.29 * wet)[:, :, None]
    rgb = wood + (pigment - wood) * film[:, :, None]
    # Keep fissures registered across albedo, normal and roughness. Flatten
    # the microrelief in the filled areas, retaining larger bark structure.
    relief = 0.15 * grain + 0.083 * grit + 0.34 * plate - 0.96 * crack - 0.32 * flakes + 0.24 * film
    n = _normal(relief, 0.54)
    blend = _ease((height + 0.126 - above) / 0.087)[:, :, None]
    normal = rind + (n - rind) * blend * (0.41 + 0.37 * film[:, :, None])
    normal -= 128.0
    normal = 128.0 + 127.0 * normal / np.linalg.norm(normal, axis=2, keepdims=True)
    finish = rough[:, :, 0] + film * 19.0 - wet * 30.0 + blend[:, :, 0] * (6.0 * grain + 10.0 * crack)

    def guard(a):
        return np.concatenate([a[:, -_PAD:], a, a[:, :_PAD]], axis=1)

    return v, (guard(rgb), guard(normal), guard(finish))


def _maps(scene, root):
    lookup = {i["id"]: i["path"] for i in scene["textures"]}
    maps = []

    # R49's mask extends above the new brush line on the bent tree.
    # Recover the original wood from R34's two strengths of the same
    # pigment (23% and 85%) to prevent a ghost edge under the fresh coat.
    def load(slot, channel):
        with Image.open(root / lookup[scene["materials"][slot][channel]]) as im:
            return np.asarray(im.convert("RGB"), dtype="f")

    thin = load("r34_weathered", "texture_id")
    thick = load("r34_wash", "texture_id")
    maps.append(thin - (0.23 / 0.62) * (thick - thin))
    for channel in ("normal_texture_id", "roughness_texture_id"):
        maps.append(load(_OLD, channel))
    return maps


def finish_treewash(scene, folder):
    if scene.get("r53_treewash") or not scene.get("r49_crossingtrees") or not scene.get("r48_sidebays"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _AVENUE)
    fields, _, groups = grove._read(root / spec["obj_path"])
    xyz = np.asarray([r[2:].split() for r in fields[0]], dtype=float) * 0.01
    old = groups[_OLD]
    centres = xyz[old[:, :, 0], :2].mean(1)
    roots = groups["r09_bark"]
    base = xyz[roots[:, :, 0]]
    short = base[:, :, 2].max(1) < 0.54
    keep = np.ones(len(roots), dtype=bool)
    mid = base[:, :, :2].mean(1)
    low = np.zeros(len(old), dtype=bool)
    maps = _maps(scene, root)
    tiles = []
    section = []
    for k, (t, height, loss, count) in enumerate(_TREES):
        pit = street_edge(t, 1.0, 1.42)
        ids = np.flatnonzero(np.linalg.norm(centres - pit, axis=1) < 1.05)
        inside = short & (np.linalg.norm(mid - pit, axis=1) < 0.59)
        if len(ids) != 1680 or np.count_nonzero(inside) != 56 * count:
            raise ValueError(f"Unexpected R49 collar at {t}")
        keep[inside] = False
        stem = old[ids]
        rings = _source_rings(stem, _SIDES, xyz)
        rng = np.random.default_rng(530321 + k)
        _flare(fields, stem, rings, rng, count)
        # Decode the original ring chart so its upper boundary blends back
        # into the unmodified R49 normal map and trunk surface.
        chart = np.array([fields[1][j][3:].split() for j in stem[::56, 0, 1]], dtype=float)
        levels = rings[: _ROWS + 1, :, 2].mean(1)
        v, tile = _tile(rng, maps, chart[0, 0], levels, chart[: _ROWS + 1, 1], height, loss)
        tiles.append(tile)
        low[ids[: 56 * _ROWS]] = True
        painted = stem[: 56 * _ROWS]
        uv = fields[1]
        # Pad each circumference so bilinear filtering wraps each stem separately.
        start = len(uv)
        for level in v:
            for i in range(_SIDES + 1):
                u = (k * _W + _PAD + i * (_W - 2 * _PAD) / _SIDES) / (_W * len(_TREES))
                uv.append(f"vt {u:.7f} {level:.7f}")
        corners = np.arange(start, len(uv)).reshape(-1, _SIDES + 1)
        quads = np.stack(
            [corners[:-1, :-1], corners[:-1, 1:], corners[1:, 1:], corners[1:, :-1]], axis=2
        )
        painted[:, :, 1] = quads[:, :, (0, 1, 2, 0, 2, 3)].reshape(-1, 3)
        section.append(painted)
    groups[_OLD] = old[~low]
    groups[_LIME] = np.concatenate(section)
    groups["r09_bark"] = roots[keep]
    rgb, normal, roughness = (np.concatenate(a, axis=1) for a in zip(*tiles))
    mats = scene["materials"]
    mats[_LIME] = dict(
        mats[_OLD],
        texture_id=_write(scene, root, _LIME + "_base", rgb, True),
        normal_texture_id=_write(scene, root, _LIME + "_nrm", normal),
        roughness_texture_id=_write(scene, root, _LIME + "_rough", roughness),
    )
    path = "meshes/R53_Avenue.obj"
    grove._write(root / path, _AVENUE, fields, groups)
    spec.update(obj_path=path, materials=list(groups))
    scene.setdefault("r53_meshes", []).append(_AVENUE)
    scene["r53_treewash"] = dict(
        stems=len(_TREES),
        painted_faces=len(groups[_LIME]),
        triangle_delta=len(groups["r09_bark"]) - len(roots),
        measured=False,
    )
    camera = next(c for c in scene["cameras"] if c["id"] == "BayGround")
    scene["cameras"].append(
        dict(
            camera,
            id="Whitewash",
            position_en_m=[*street_edge(83.36, 1.0, -1.89), 0.0],
            height_above_surface_m=1.58,
            bearing_deg=254.44,
            pitch_deg=-10.6,
            hfov_deg=54.0,
            description="Whitewashed Hongda tree at the station cycle bays",
        )
    )
