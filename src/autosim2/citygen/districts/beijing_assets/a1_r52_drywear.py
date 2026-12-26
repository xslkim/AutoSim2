"""Dry traffic polish through A1 and winter gutter debris on the cycle tracks.

P01, P03a, P05b and S09 inform relative surface response. No image samples.
The occupied lane centres, chart cuts and paired gullies come from the model.
Localised wear and loose material are estimates. Leave road geometry alone.
"""

from pathlib import Path

import numpy as np
from PIL import Image

from . import a1_r31_paving as road
from .a1_r06_surfaces import _field
from .a1_r10_hongda import cross
from .a1_r34_wear import _junction, _load, _ramp
from .roads_streetscape import INT_HONGDA_S, RJ_BRG, RJ_ORIGIN, _line_point


def _cycle_track(hd, x, y, scale, long, fines, grit):
    """Diffuse scuffing on the outer track, soft grit banks beside the drain."""
    width = 10.0 if hd else 14.0
    margin = (width - abs(y)) * scale
    # Faint, overlapping single tracks. Deliberately avoid motor-lane wheel pairs.
    line = 1.34 if hd else 1.76
    wave = 0.114 * np.sin(x * 0.27 + y * 0.31) + 0.096 * long
    buff = np.exp(-(((margin - line * scale + wave) / 0.55) ** 2))
    buff += 0.51 * np.exp(
        -(((margin - (line - 0.49) * scale + 0.22 * wave) / 0.25) ** 2)
    )
    buff *= np.clip(0.89 + 0.21 * fines + 0.25 * long, 0.05, 1.15)
    silt = np.exp(-abs(margin - 0.12 - 0.066 * long) / 0.265)
    silt *= np.clip(0.74 + 0.41 * long + 0.33 * fines + 0.24 * grit, 0.0, 1.4)
    dark = np.zeros_like(long)
    if not hd:
        # Two castings per gully, sharing an offset lip (R24). The seal is
        # on the actual asphalt, with silt retained on the approach side.
        for station in (106.0, 119.0, 132.0, 145.0):
            i = slice(*np.searchsorted(x[0], (station - 2.8, station + 1.9)))
            u = x[:, i] - station + 0.418
            d = np.maximum(abs(u) - 0.847, abs(y - 13.68) - 0.246)
            q = np.maximum(d + 0.018 * fines[:, i], 0.0)
            dark[:, i] += np.exp(-q / 0.116)
            silt[:, i] *= _ramp(q / 0.31)
            silt[:, i] += 0.37 * np.exp(-(((q - 0.19) / 0.115) ** 2))
    return buff, silt, dark


def _junction_wear(x, y, long, fines):
    """Couple specular polish to both flow directions on the upper crossing."""
    part, through, arcs = _junction(road._RJ, x, y)
    delta = abs(x[:, part] - INT_HONGDA_S)
    d = abs(y + 0.069 * long[:, part])
    gap = np.minimum.reduce([abs(d - a) for a in road._AXES[road._RJ]])
    straight = np.exp(-(((gap - 0.80) / 0.48) ** 2))
    # The cross-flow carries the polished paths to both sides of the zebra.
    polished = np.clip(0.54 * straight + 4.65 * through + 1.05 * arcs, 0.0, 1.12)
    polished *= np.clip(0.82 + 0.18 * long[:, part] + 0.18 * fines[:, part], 0.32, 1.08)
    mask = _ramp((15.25 - delta) / 5.26)
    return part, mask, polished


def _weather(key, rgb, rough, normal, caps):
    cut, span, h = road._CUT[key]
    hd = key == road._HD
    half = road._DOMAIN[key][2]
    start, end = (-56.0, 112.0) if hd else (76.0, 216.0)
    x = (
        (np.arange(road._RUN * 2, dtype="f")[None, :] + 0.5) * span / road._RUN
        + cut
        - span
    )
    sl = slice(*np.searchsorted(x[0], (start, end)))
    x = x[:, sl]
    y = (np.arange(h, dtype="f")[:, None] + 0.5) * 2.0 * half / h - half
    scale = np.ones_like(x)
    if hd:
        scale[0] = [cross(float(t))[1] / half for t in x[0]]
    rng = np.random.default_rng(52202 + hd)
    long = _field(rng, x.size, h, 37, 27)
    fines = _field(rng, x.size, h, x.size // 6, h // 2)
    grit = rng.standard_normal((h, x.size), dtype="f")
    buff, silt, dark = _cycle_track(hd, x, y, scale, long, fines, grit)
    delta = abs(x - (0.0 if hd else INT_HONGDA_S))
    straight = _ramp((delta - (14.0 if hd else 10.0)) / 4.0)
    outer = straight * _ramp((abs(y) - (7.21 if hd else 10.43)) / 0.47)
    color = outer * (-10.4 * buff + 3.7 * long + 2.9 * fines - 22.0 * dark + 7.0 * silt)
    gloss = outer * (34.0 * buff + 22.0 * dark - 18.0 * silt - 5.0 * fines)
    flatten = 0.16 * outer * buff
    if not hd:
        part, weight, polish = _junction_wear(x, y, long, fines)
        color[:, part] += weight * (
            -10.8 * polish + 2.7 * long[:, part] + 1.74 * fines[:, part]
        )
        gloss[:, part] += weight * (44.0 * polish + 4.4 * fines[:, part])
        flatten[:, part] += 0.41 * weight * polish
    # Keep the utility patchwork and data outside the two work zones intact.
    joints, patches = road._joints(key, caps, np.random.default_rng(31288 + hd))
    fade = _ramp(np.minimum(x - start, end - x) / 6.0)
    active = fade * ((joints[:, sl] == 0.0) & (patches[:, sl] <= 0.007))
    dust = outer * silt
    shift = np.stack(
        [color + 9.0 * dust, color + 2.1 * dust, color - 7.8 * dust], axis=-1
    )
    rgb[:, sl] = np.rint(np.clip(rgb[:, sl] + shift * active[..., None], 0, 255))
    src = rough[:, sl].astype("f")
    target = np.clip(src - gloss, 107.0, 234.0)
    rough[:, sl] = np.rint(src + (target - src) * active)
    strength = np.clip(flatten * active, 0.0, 0.46)
    xy = (normal[:, sl, :2].astype("f") - 128.0) * (1.0 - strength[:, :, None])
    nz = np.sqrt(np.maximum(1.0, 127.0**2 - (xy * xy).sum(axis=2)))
    n = np.dstack((xy, nz))
    revised = np.rint(n + 128).astype("uint8")
    normal[:, sl] = np.where((strength > 0.01)[..., None], revised, normal[:, sl])
    return int(np.count_nonzero(rough[:, sl] != src))


def finish_drywear(scene, folder):
    if scene.get("r52_drywear") or not scene.get("r46_asphalt"):
        return
    root = Path(folder)
    source = {t["id"]: t for t in scene["textures"]}
    update = {}
    old = set()
    channels = (
        ("texture_id", "RGB", "base"),
        ("roughness_texture_id", "L", "rough"),
        ("normal_texture_id", "RGB", "nrm"),
    )
    for key, label in ((road._RJ, "rj"), (road._HD, "hd")):
        mat = scene["materials"][key]
        arrays = [_load(root, source[mat[k]], key, mode) for k, mode, _ in channels]
        caps = road._ironwork(root, scene) if key == road._RJ else road._COVERS
        update[label] = _weather(key, *arrays, caps)
        for (attr, mode, suffix), array in zip(channels, arrays):
            name = f"r52_{label}_dry_{suffix}"
            path = f"textures/{name}.png"
            if mode == "RGB":
                packed = np.stack(
                    [road._pack(channel) for channel in array.transpose(2, 0, 1)],
                    axis=-1,
                )
            else:
                packed = road._pack(array)
            Image.fromarray(packed).save(root / path, compress_level=1)
            old.add(mat[attr])
            scene["textures"].append(dict(source[mat[attr]], id=name, path=path))
            mat[attr] = name
    used = {
        v
        for spec in scene["materials"].values()
        for v in spec.values()
        if isinstance(v, str)
    }
    scene["textures"][:] = [t for t in scene["textures"] if t["id"] not in old - used]
    scene.setdefault("r52_meshes", []).append("beijing_roads")
    template = next(c for c in scene["cameras"] if c["id"] == "BridgeTurn")
    scene["cameras"].append(
        dict(
            template,
            id="CycleSurface",
            position_en_m=[*_line_point(RJ_ORIGIN, RJ_BRG, 148.78, 12.06), 0.0],
            height_above_surface_m=1.57,
            bearing_deg=RJ_BRG + 169.2,
            pitch_deg=-14.7,
            hfov_deg=75.0,
            description="Cycle track below the A1 bicycle racks, looking towards the footbridge",
        )
    )
    scene["r52_drywear"] = dict(samples=update, gullies=4, measured=False)
