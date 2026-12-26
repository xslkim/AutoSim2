"""Rongjing and Hongda dry wearing course and scuffed crossing film.

Condition the existing two road charts and four sets of stop bars in metres.
The same wheel paths drive the dark rub on binder and missing thermoplastic.
Keep R31 overlap and mineral detail, repairs and existing normal maps.
No additional road surfaces. Wear and optical response are scenic estimates.
"""

from pathlib import Path

import numpy as np
from PIL import Image

from . import a1_r31_paving as paving
from .a1_r06_surfaces import _field
from .a1_r13_mall import _xy
from .a1_r25_verge import _CROSS
from .a1_r34_wear import _load, _ramp
from .roads_streetscape import INT_HONGDA_S, INT_RONGHUA_S


def _tracks(key, t, r):
    """Distance along road from junction and signed transverse offset, in m."""
    hd = key == paving._HD
    # Independent centreline drift within each approach. Keep metre-space
    # continuity between the paint UVs (transverse U) and asphalt (axial U).
    out = np.zeros(np.broadcast_shapes(t.shape, r.shape), dtype="f")
    for side in (-1, 1):
        for i, axis in enumerate(paving._AXES[key]):
            phase = 1.37 * side + 2.49 * i + 0.47 * hd
            drift = 0.111 * np.sin(t * 0.136 + phase) + 0.037 * np.sin(t * 0.399 + 2.1 * phase)
            tyre = abs(r - side * axis + drift) - (0.788 + 0.013 * i)
            load = 0.76 + 0.14 * np.sin(t * 0.205 + phase) + 0.09 * np.sin(t * 0.616 - phase)
            stop = (t * side + (19.6 if hd else 15.6)) / 4.15
            load += 0.32 * np.exp(-(stop**2))
            out += load * np.exp(-((tyre / (0.214 + 0.028 * i)) ** 2))
    # Existing R52 arcs take precedence in the centre of the intersection.
    out *= _ramp((abs(t) - (10.2 if hd else 6.5)) / 3.7)
    if not hd:
        out *= _ramp((abs(t + INT_HONGDA_S - INT_RONGHUA_S) - 18.0) / 4.4)
    return out


def _asphalt(key, rgb, rough):
    hd = key == paving._HD
    cut, length, h = paving._CUT[key]
    half = paving._DOMAIN[key][2]
    w = 2 * paving._RUN
    x = (np.arange(w, dtype="f")[None, :] + 0.5) * length / paving._RUN + cut - length
    t = x if hd else x - INT_HONGDA_S
    r = (np.arange(h, dtype="f")[:, None] + 0.5) * (2 * half / h) - half
    # Keep road-edge silt, cycle lanes and gullies free of motor traffic rub.
    rng = np.random.default_rng(65029 + hd)
    band = _ramp(((7.36 if hd else 10.4) - abs(r)) / 0.45)
    traffic = _tracks(key, t, r)
    age = _field(rng, w, h, round(2 * length / 6.5), round(2 * half / 1.61))
    rub = _field(rng, w, h, round(2 * length / 1.13), round(2 * half / 0.196))
    # Subdued, interrupted rubber marks. The exposed dark seams, aggregate
    # and utility cuts should remain identifiable in their original positions.
    contact = traffic * np.clip(0.94 + 0.27 * rub + 0.23 * age, 0.12, 1.39)
    tone = 2.33 * age + 1.45 * rub - 6.9 * contact - 0.59
    tone *= band * _ramp((rgb[:, :, 1].astype("f") - 45.0) / 19.0)
    for channel in rgb.transpose(2, 0, 1):
        channel[:] = np.rint(np.clip(channel + tone, 0, 255))
    # Dry binder. Preserve the roughness ordering of the previous seals and
    # contact patches but curb the low tail on the polished intersection.
    src = rough.astype("f")
    dry = 199.0 + 0.475 * (src - 148.0)
    dry += band * (3.6 * age + 2.4 * rub - 3.43 * contact)
    rough[:] = np.rint(np.clip(dry, 173.0, 242.0))


def _paint(rgb, rough):
    """Film loss near edges, lifted scales and rubber transfer at stop bars."""
    h, w = 256, 2048
    if rgb.shape != (4 * h, w, 3) or rough.shape != rgb.shape[:2]:
        raise ValueError("Expected four R25 crossing charts")
    rng = np.random.default_rng(65112)
    r = ((np.arange(w, dtype="f")[None, :] + 0.5) / w - 0.5) * 28.0
    u = (np.arange(h, dtype="f")[:, None] + 0.5) * 6.8 / h - 0.8
    for row in range(4):
        hd = row >= 2
        sl = slice(row * h, (row + 1) * h)
        t = (1 if row % 2 else -1) * (u + (14.6 if hd else 10.4))
        path = _tracks(paving._HD if hd else paving._RJ, t, r)
        stripe = (r + (8.2 if hd else 12.4) + 0.45) % 0.9 - 0.45
        edge = np.minimum(abs(abs(stripe) - 0.225), np.minimum(abs(u), abs(u - 4.4)))
        bar = abs(abs(u - (5.0 if hd else 5.2)) - (0.20 if hd else 0.21))
        lip = np.exp(-np.where(u > 4.65, bar, edge) / 0.048)
        # Larger, isolated areas of missing film resolve from across the road.
        # Fine grain and the relief of the R45 paint are retained underneath.
        cloud = _field(rng, w, h, 36, 8)
        scuff = _field(rng, w, h, 230, 32)
        sand = _field(rng, w, h, 791, 168)
        contact = np.clip(path * (1.02 + 0.22 * cloud + 0.18 * scuff), 0.0, 1.35)
        scale = 0.70 * scuff + 0.33 * sand + 0.35 * cloud + 1.09 * contact + 0.88 * lip
        loss = _ramp((scale - 1.81) * 2.1)
        film = _ramp((rgb[sl, :, 1].astype("f") - 90.0) / 44.0)
        tint = -16.9 * contact - 5.0 * lip + 5.8 * cloud + 2.4 * scuff - 1.7
        for k, channel in enumerate(rgb[sl].transpose(2, 0, 1)):
            paint = channel + tint
            exposed = (72.0 + 2.0 * k) + 5.5 * sand + 3.7 * cloud
            revised = paint + (exposed - paint) * loss
            channel[:] = np.rint(np.clip(channel + film * (revised - channel), 0, 255))
        src = rough[sl].astype("f")
        dry = 196.0 + 0.86 * (src - 166.0) + 4.5 * cloud - 5.0 * contact + 12.0 * loss
        rough[sl] = np.rint(np.clip(dry, 164.0, 230.0))


def _repack(pixels):
    if pixels.ndim == 2:
        return paving._pack(pixels)
    return np.stack([paving._pack(ch) for ch in pixels.transpose(2, 0, 1)], axis=2)


def finish_roadpatina(scene, folder):
    if scene.get("r65_roadpatina") or not scene.get("r59_reseal"):
        return
    root = Path(folder)
    source = {t["id"]: t for t in scene["textures"]}
    old = set()
    report = {}
    channels = (("texture_id", "RGB", "base"), ("roughness_texture_id", "L", "rough"))
    for key, label in ((paving._RJ, "rj"), (paving._HD, "hd"), (_CROSS, "zebra")):
        mat = scene["materials"][key]
        charts = []
        for attr, mode, _ in channels:
            tex = source[mat[attr]]
            if key == _CROSS:
                with Image.open(root / tex["path"]) as im:
                    charts.append(np.array(im.convert(mode)))
            else:
                charts.append(_load(root, tex, key, mode))
        rgb, rough = charts
        prior = float(rough.mean())
        if key == _CROSS:
            _paint(rgb, rough)
            mat["specular"] = 0.247
        else:
            _asphalt(key, rgb, rough)
            mat["specular"] = 0.225
        report[key] = dict(
            mean_roughness=[round(v / 255.0, 4) for v in (prior, float(rough.mean()))],
            specular=mat["specular"],
        )
        for (attr, _, suffix), arr in zip(channels, charts):
            old.add(mat[attr])
            name = f"r65_{label}_{suffix}"
            path = f"textures/{name}.png"
            Image.fromarray(arr if key == _CROSS else _repack(arr)).save(root / path, compress_level=1)
            scene["textures"].append(dict(source[mat[attr]], id=name, path=path))
            mat[attr] = name
    used = {v for m in scene["materials"].values() for v in m.values() if isinstance(v, str)}
    scene["textures"][:] = [t for t in scene["textures"] if t["id"] not in old - used]
    template = next(c for c in scene["cameras"] if c["id"] == "StreetFront")
    scene["cameras"].append(dict(
        template, id="RoadGrazing", position_en_m=[*_xy(159.4, -8.0), 0.0],
        height_above_surface_m=1.08, bearing_deg=171.0, pitch_deg=-10.7,
        hfov_deg=77.0, focus_id="beijing_roads",
        description="A1 crossing toward the station, low view of dry binder and stopping traffic wear",
    ))
    scene["r65_roadpatina"] = dict(materials=report, estimated=True)
