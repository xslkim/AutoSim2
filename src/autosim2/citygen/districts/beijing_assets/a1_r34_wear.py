"""Dry, traffic-polished asphalt for the Rongjing / Hongda approaches.

R31 already carries seals, drop-outs and a paired tyre sweep. Reuse that
trajectory in road metres. Change the finish on the original pavement only,
never the ribbons, drains, thermoplastic, guidance tiles or geometry.
"""

from math import cos, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image

from . import a1_r31_paving as roads
from .a1_r06_surfaces import _field
from .a1_r10_hongda import cross
from .roads_streetscape import HD_BRG, INT_HONGDA_S, INT_RONGHUA_S, RJ_BRG

_RJ, _HD = roads._RJ, roads._HD
_STEMS = {_RJ: "r34_rongjing", _HD: "r34_hongda"}


def _ramp(x):
    v = np.clip(x, 0.0, 1.0)
    return v * v * (3.0 - 2.0 * v)


def _junction(key, x, y):
    """Intersect two through flows on the upper deck, with weaker turns.

    The arc centres and amounts of wear are visual estimates, not new
    traffic trajectories. Fade before the limit lines rather than drawing
    continuous dark turn guides through the junction.
    """
    zero = INT_HONGDA_S if key == _RJ else 0.0
    sl = slice(*np.searchsorted(x[0], (zero - 23.0, zero + 23.0)))
    u = x[:, sl] - zero
    angle = radians(HD_BRG - RJ_BRG)
    c, s = cos(angle), sin(angle)
    if key == _HD:
        a, b = c * u - s * y, s * u + c * y
        other = np.zeros_like(a)
    else:
        a, b = u, y
        lateral = abs(-s * u + c * y + 0.113 * np.sin(y * 0.41 + u * 0.12))
        d = np.minimum(abs(lateral - 1.85), abs(lateral - 5.53))
        other = 0.175 * np.exp(-(((d - 0.793) / 0.487) ** 2))
    curves = np.zeros_like(other)
    for sx, sy, volume in ((1.0, 1.0, 0.79), (-1.0, -1.0, 0.55), (-1.0, 1.0, 1.0), (1.0, -1.0, 0.64)):
        # Right turn from the outside lanes; broad left turn from the inner
        # lanes. Their centres are at the intersections of the offset normals.
        for dx, dy, radius, w in ((15.95, 19.40, 10.42, 0.44), (14.95, 13.52, 16.8, 0.26)):
            p, q = dx - sx * a, dy - sy * b
            radial = np.hypot(p, q) - radius
            sweep = np.exp(-(((abs(radial) - 0.784) / 0.332) ** 2))
            curves += volume * w * sweep * _ramp((p + 1.2) / 4.1) * _ramp((q + 1.2) / 4.1)
    return sl, other, curves


def _tracks(key, rng, x, y, caps):
    """Recover R31 wheel pairs directly. Recompute the smooth longitudinal
    envelopes every ~29 cm but retain full transverse and crossing resolution.
    """
    seal, patch = roads._joints(key, caps, rng)
    protected = (seal > 0.0) | (patch > 0.007)
    del seal, patch
    height = protected.shape[0]
    sparse = x.reshape(1, -1, 4).mean(2)
    buff, resin, oil = roads._tyres(key, sparse, y, rng, (height, sparse.size))

    # Straight crossing tracks in R31 are constant along the cross street.
    # Remove that term here and resample in the true slightly skewed frame.
    if key == _RJ:
        for centre in roads._AXES[_HD]:
            gap = abs(abs(sparse - INT_HONGDA_S) - centre) - 0.79
            buff -= 0.58 * np.exp(-((gap / 0.273) ** 2))
    return protected, np.maximum(0.0, buff), resin, oil


def _surface(key, rgb, rough, caps):
    cut, length, h = roads._CUT[key]
    half = roads._DOMAIN[key][2]
    w = roads._RUN * 2
    hd = key == _HD
    x = (np.arange(w, dtype="f")[None, :] + 0.5) * length / roads._RUN + cut - length
    y = (np.arange(h, dtype="f")[:, None] + 0.5) * (2.0 * half) / h - half
    old = np.random.default_rng(31288 + int(hd))
    protect, *signals = _tracks(key, old, x, y, caps)
    rng = np.random.default_rng(34821 + int(hd))
    # The second Hongda chart is normalized to 10 m at the road edge.
    # Recover physical tyre separation where the station frontage tapers.
    width = (np.array([cross(t)[1] for t in x[0]], dtype="f")[None, :] / 10.0) if hd else 1.0
    drift = _field(rng, w, h, 67, 15)
    swept = _field(rng, w, h, 193, h // 6)
    grit = _field(rng, w, h, 617, h // 3)
    # Keep the extra memory for the two 4096-wide asphalt sheets modest.
    # All random fields are drawn before splitting the work into bands.
    for i in range(0, h, 48):
        rows = slice(i, min(i + 48, h))
        n = len(y[rows])
        fields = [
            np.asarray(Image.fromarray(a[rows]).resize((w, n), Image.Resampling.BILINEAR)) for a in signals
        ]
        _band(
            key,
            x,
            y[rows],
            width,
            rgb[rows],
            rough[rows],
            protect[rows],
            *fields,
            drift[rows],
            swept[rows],
            grit[rows],
        )
    return rgb, rough


def _band(key, x, y, width, rgb, rough, protect, buff, resin, oil, drift, swept, grit):
    hd = key == _HD
    gap = np.minimum.reduce([abs(abs(y) - axis) for axis in roads._AXES[key]])
    # Never touch the adjoining two-wheeler lanes. Keep the divider dust
    # intact, including the islands in front of the pedestrian crossing.
    bound, inner = (7.115, 0.57) if hd else (10.31, 1.927)
    motor = _ramp((bound - abs(y)) / 0.24) * _ramp((abs(y) - inner) / 0.31)
    if not hd:
        throat = _ramp((12.0 - abs(x - INT_HONGDA_S)) / 3.0)
        motor = motor + throat * (1.0 - motor) * _ramp((bound - abs(y)) / 0.24)
    sl, other, curves = _junction(key, x, y)
    # Brake polishing gradually builds up ahead of the four stop bars.
    # The old narrow oil and rubber deposits remain darker than dry gravel.
    junctions = ((0.0, 19.6),) if hd else ((INT_HONGDA_S, 15.6), (INT_RONGHUA_S, 20.5))
    braking = np.zeros_like(rough, dtype="f")
    junction = np.zeros_like(x)
    for centre, limit in junctions:
        approach = (centre - x) * np.sign(y) - limit
        braking += _ramp((approach + 2.1) / 5.0) * _ramp((29.0 - approach) / 22.0)
        junction += _ramp((limit + 1.1 - abs(centre - x)) / 8.5)
    del approach
    # Independently weathered short sections along the wheel tracks, with a
    # broader halo of abraded chippings. Avoid both repeated lanes and baked
    # highlights: bright glints should move with the sun and the camera.
    distance = abs(gap * width - 0.789)
    halo = np.exp(-((distance / (0.365 + 0.039 * np.clip(drift, -1.4, 1.4))) ** 2))
    # At a junction, lane centres spread into the turning envelopes. Merge
    # cuts instead of adding independent, equally strong orthogonal tracks.
    polish = (0.61 * buff + 0.51 * halo) * (1.0 - 0.69 * junction) + junction * 0.226
    polish[:, sl] += (other + curves) * (1.0 - 0.64 * polish[:, sl])
    polish *= np.clip(0.94 + 0.216 * drift + 0.154 * swept + 0.076 * grit, 0.39, 1.38)
    polish = np.clip(polish, 0.0, 1.16)
    # Protect every traced repair, cover and saw cut at the original sample.
    # Also leave the deepest old tar and lubricants undisturbed.
    openness = motor * _ramp((rough.astype("f") - 112.0) / 31.0)
    openness[protect] = 0.0
    matte = _ramp((distance - 0.361) / 0.33) * (1.0 - junction)
    delta = (
        6.6 * matte + 2.2 * drift + 2.9 * grit - polish * (38.0 + 8.1 * braking) - 5.5 * resin - 3.2 * oil
    )
    # Keep a dry, granular floor even where several worn sweeps intersect.
    revised = rough.astype("f") + openness * delta
    low = np.minimum(rough, 116.0)
    rough[:] = np.clip(np.rint(revised), low, 238.0)
    # Sparse light aggregate without a monochrome pair of black skid marks.
    colour = openness * (
        polish * (2.76 + 0.91 * swept) + matte * 0.83 + 1.24 * drift + 0.94 * grit - 2.86 * braking * resin
    )
    for i in range(3):
        rgb[:, :, i] = np.clip(rgb[:, :, i].astype("f") + np.rint(colour), 0.0, 255.0)


def _load(root, tex, key, mode):
    with Image.open(root / tex["path"]) as im:
        rows = np.asarray(im.convert(mode))
    h = roads._CUT[key][2]
    if rows.shape[:2] != (2 * h, roads._W):
        raise ValueError(f"Unexpected R31 asphalt chart: {tex['id']}")
    # Discard only the duplicate gutter samples. The central joint and both
    # true road ends are restored by R31 packing after the finish is applied.
    return np.concatenate((rows[:h, roads._PAD : -roads._PAD], rows[h:, roads._PAD : -roads._PAD]), axis=1)


def finish_wear(scene, folder):
    """Update existing material bindings; leave all OBJ and paint untouched."""
    if not scene.get("r31_paving"):
        return
    mats = scene["materials"]
    if mats[_RJ]["texture_id"] == _STEMS[_RJ] + "_base":
        return
    root = Path(folder)
    source = {t["id"]: t for t in scene["textures"]}
    replaced = set()
    for key, tag in _STEMS.items():
        mat = mats[key]
        old_rgb, old_rough = mat["texture_id"], mat["roughness_texture_id"]
        rgb = _load(root, source[old_rgb], key, "RGB")
        rough = _load(root, source[old_rough], key, "L")
        caps = roads._ironwork(root, scene) if key == _RJ else roads._COVERS
        rgb, rough = _surface(key, rgb, rough, caps)
        base = np.stack([roads._pack(rgb[:, :, i]) for i in range(3)], axis=-1)
        for attr, suffix, data in (
            ("texture_id", "_base", base),
            ("roughness_texture_id", "_rough", roads._pack(rough)),
        ):
            tid = tag + suffix
            rel = "textures/" + tid + ".png"
            Image.fromarray(data).save(root / rel, compress_level=1)
            scene["textures"].append(dict(id=tid, path=rel, source="generated", srgb=attr == "texture_id"))
            mat[attr] = tid
        replaced.update((old_rgb, old_rough))
    attrs = ("texture_id", "normal_texture_id", "roughness_texture_id", "detail_id", "detail_normal_id")
    live = {spec.get(k) for spec in mats.values() for k in attrs}
    scene["textures"][:] = [t for t in scene["textures"] if t["id"] not in replaced - live]
    changed = scene.setdefault("r34_meshes", [])
    if "beijing_roads" not in changed:
        changed.append("beijing_roads")
