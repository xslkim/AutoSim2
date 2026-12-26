"""Station approach asphalt in road metres. No decal or collision geometry.

S03 suggests a narrow transverse utility cut in the outside lane. Positions
and ages are scenic estimates. All inputs are the existing procedural atlases.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from ...ue_scripts import a1_r36_curve as curve
from . import a1_r31_paving as road
from .a1_r06_surfaces import _field
from .a1_r10_hongda import cross
from .a1_r34_wear import _junction, _load, _ramp
from .a1_r36_divider import _fence
from .roads_streetscape import INT_HONGDA_S, RJ_BRG, RJ_ORIGIN, _line_point

_RJ, _HD = road._RJ, road._HD
# Chainage, transverse centre, length and width in metres, skew, fresh binder.
_CUTS = {
    _RJ: (
        (95.68, 10.31, 0.83, 2.48, 0.084, 1.0),
        (119.7, 5.03, 3.75, 0.54, -0.041, 0.62),
        (168.23, 2.09, 1.35, 0.65, 0.13, 0.46),
        (217.18, -4.26, 2.54, 0.58, -0.06, 0.56),
    ),
    _HD: (
        (34.95, -4.12, 2.57, 0.96, 0.025, 0.82),
        (72.2, 5.25, 0.87, 2.09, -0.044, 0.64),
        (-37.9, 1.36, 3.76, 0.61, 0.081, 0.42),
    ),
}


def _filings(key, x, y, scale, rng):
    """Milled edges and tapered sealant. Supersample fractures in small windows."""
    h, w = len(y), x.size
    dx, dy = float(x[0, 1] - x[0, 0]), float(y[1, 0] - y[0, 0])
    fill, seal = np.zeros((2, h, w), dtype="f")
    for tx, ty, length, width, skew, age in _CUTS[key]:
        i = slice(*np.searchsorted(x[0], [tx - length * 0.5 - 2.0, tx + length * 0.5 + 2.0]))
        j = slice(*np.searchsorted(y[:, 0], [ty - width - 2.0, ty + width + 2.0]))
        t = x[:, i] - tx
        v = (y[j] - ty) * scale[:, i]
        u = t - skew * v
        n, m = v.shape
        grit = _field(rng, m, n, max(4, m // 2), max(4, n // 2))
        # Weathered, slightly chipped corners. Thin bitumen at the perimeter.
        a = abs(u) - length * 0.5
        b = abs(v) - width * 0.5
        edge = np.maximum(np.maximum(a, b), 0.707 * (a + b + 0.084)) + 0.019 * grit
        fill[j, i] = age * _ramp(0.5 - edge / 0.087)
        seal[j, i] = np.exp(-((edge / 0.044) ** 2)) * np.clip(0.76 + 0.19 * grit, 0.2, 1.0)
        # A few hairline offshoots from one edge. Widths below atlas pitch
        # contribute fractional coverage, even when the path changes direction.
        image = Image.new("L", (4 * m, 4 * n))
        draw = ImageDraw.Draw(image)
        start = np.array([tx + 0.5 * length, ty + 0.23 * width])

        def split(point, angle, count, weight):
            def pixel(p):
                return (
                    round(4 * ((p[0] - x[0, i.start]) / dx + 0.5)),
                    round(4 * ((p[1] - y[j.start, 0]) / dy + 0.5)),
                )

            drift = 0.0
            for step in range(count):
                drift = 0.63 * drift + rng.normal(0, 0.40)
                a = angle + drift
                q = point + rng.uniform(0.043, 0.112) * np.array([np.cos(a), np.sin(a)])
                if step == count // 3 and count > 10:
                    split(q, a - 1.14, 8, 117)
                if rng.random() > 0.084:
                    fade = (1.0 - 0.65 * step / count) * rng.uniform(0.69, 1.0)
                    draw.line(
                        (pixel(point), pixel(q)),
                        fill=round(weight * fade),
                        width=2 if step < count * 0.72 else 1,
                    )
                point = q

        split(start, rng.uniform(-0.28, 0.31), 21, 248)
        split([tx - 0.51 * length, ty - 0.16 * width], 3.49, 12, 183)
        hair = np.asarray(image.resize((m, n), Image.Resampling.BOX), dtype="f") / 255.0
        np.maximum(seal[j, i], hair, out=seal[j, i])
    return fill, seal


def _bend(x, y, rgb, rough, drift, sweep):
    """Remove the stale R31 wheel paths and rail dust from the R36 diversion."""
    shift = np.array([curve.offset(s) for s in x[0]], dtype="f")[None, :]
    rail = curve.RAIL + np.array([_fence(s) for s in x[0]], dtype="f")[None, :]
    change = _ramp(shift / 0.87) * _ramp((y - 7.74) / 0.6) * _ramp((rail + 0.44 - y) / 0.31)
    # Retain the existing high-frequency grit but remove the long, pale band
    # formerly separating the cycle path. The new dust follows the rail posts.
    dust = np.exp(-(((y - rail) / 0.221) ** 2)) * np.clip(0.9 + 0.32 * sweep + 0.24 * drift, 0.1, 1.4)
    changed = np.s_[np.flatnonzero(y[:, 0] > 7.7)[0] :, :]
    for data, value in zip((*rgb.transpose(2, 0, 1), rough), (76.0, 78.0, 80.0, 184.0)):
        sample = data[changed]
        low = np.asarray(
            Image.fromarray(sample.astype("uint8")).filter(ImageFilter.GaussianBlur(1.45)), dtype="f"
        )
        target = value + 2.93 * drift[changed] + 2.17 * sweep[changed] + sample - low
        target += dust[changed] * {76.0: 16.0, 78.0: 11.0, 80.0: 5.0, 184.0: 14.0}[value]
        sample += (target - sample) * change[changed]
    return shift, rail


def _traffic(key, x, y, scale, shift, drift, sweep, rng):
    """Use the shifted lane centre and preserve real wheel gauge on the taper."""
    rolling = np.zeros_like(drift)
    stop = 0.0 if key == _HD else INT_HONGDA_S
    for side in (-1.0, 1.0):
        approach = (stop - x) * side - (19.6 if key == _HD else 15.6)
        for axis in road._AXES[key]:
            rows = slice(*np.searchsorted(y[:, 0], [side * axis - 2.4, side * axis + 3.2]))
            phase = rng.uniform(0.0, 6.0)
            centre = axis * side + 0.086 * np.sin(x * 0.17 + phase) + 0.056 * np.cos(x * 0.32 - phase)
            if key == _RJ and axis == curve.LANE and side > 0:
                centre += shift
            lateral = (y[rows] - centre) * scale
            gap = abs(lateral) - (0.795 + 0.052 * np.cos(0.18 * x + phase))
            wheel = np.exp(-((gap / 0.281) ** 2))
            halo = np.exp(-((gap / 0.54) ** 2))
            # Unequal contact and broken fine streaks inside a broader sweep.
            rubber = np.exp(-(((gap + 0.063 * np.sin(0.65 * x - phase)) / 0.126) ** 2))
            braking = np.exp(-(((approach - 6.0) / 8.5) ** 2))
            tone = np.clip(
                0.73 + 0.16 * np.sin(0.18 * x + phase) + 0.22 * drift[rows] + 0.28 * sweep[rows], 0.03, 1.34
            )
            amount = (0.42 * wheel + 0.35 * halo + 0.23 * rubber) * tone * (1.0 + 0.41 * braking)
            rolling[rows] += amount
    if key == _RJ:
        # Old albedo has a square lattice of superposed tyre tracks. Allow
        # the turn arcs to blend with it without stacking straight tracks.
        part, through, turn = _junction(key, x, y)
        openness = _ramp((13.0 - abs(x[:, part] - stop)) / 5.0)
        rolling[:, part] += openness * (0.35 * through + 1.62 * turn - 0.69 * rolling[:, part])
    return rolling


def _apply(key, rgb, rough, caps):
    cut, span, h = road._CUT[key]
    half = road._DOMAIN[key][2]
    dx = span / road._RUN
    hd = key == _HD
    lo, hi = (-72.0, 160.0) if hd else (27.0, 253.0)
    sl = slice(round((lo - cut + span) / dx), round((hi - cut + span) / dx))
    x = (np.arange(sl.start, sl.stop, dtype="f")[None, :] + 0.5) * dx + cut - span
    y = (np.arange(h, dtype="f")[:, None] + 0.5) * (2.0 * half) / h - half
    scale = np.ones_like(x)
    if hd:
        scale[0] = [cross(s)[1] / 10.0 for s in x[0]]
    before = rgb[:, sl].astype("f")
    value = before.copy()
    finish = rough[:, sl].astype("f")
    rng = np.random.default_rng(46015 + hd)
    drift = _field(rng, x.size, h, 38, 19)
    sweep = _field(rng, x.size, h, 136, h // 3)
    grit = _field(rng, x.size, h, x.size // 3, h // 2)
    shift, rail = (0.0, 7.26) if hd else _bend(x, y, value, finish, drift, sweep)
    tracks = _traffic(key, x, y, scale, shift, drift, sweep, rng)
    patch, seam = _filings(key, x, y, scale, rng)
    # Respect the original R31 saw cuts, covers and traceable utility work.
    old, repairs = road._joints(key, caps, np.random.default_rng(31288 + hd))
    weight = _ramp((np.minimum(x - lo, hi - x)) / 8.0)
    margin = abs(y)
    edge = np.where(y > 0, rail, 7.26 if hd else curve.RAIL)
    active = _ramp((edge - margin - 0.095) / 0.29)
    if hd:
        active *= _ramp((margin - 0.46) / 0.32)
    else:
        junction = _ramp((12.0 - abs(x - INT_HONGDA_S)) / 3.0)
        active *= np.maximum(junction, _ramp((margin - 1.91) / 0.39))
        # Suppress old crosshatching at the junction to let curved movements read.
        value += (np.array([72.0, 74.0, 76.0], dtype="f") - value) * (0.30 * junction * active)[:, :, None]
        finish += (170.0 - finish) * 0.36 * junction * active
    # Contrast varies more in diffuse light than in direct specular highlights.
    # Avoid adding a second deep polish over the existing R34 roughness valleys.
    colour = active * (1.57 * drift + 1.83 * sweep + 1.28 * grit + 1.65 - (9.8 + 1.8 * grit) * tracks)
    colour += patch * (-12.5 + 2.94 * grit) - 17.0 * seam
    value += colour[:, :, None]
    finish += active * (
        3.4 * drift + 4.5 * sweep + 2.38 * grit + 3.8 - tracks * np.clip((finish - 127.0) * 0.79, 0.0, 40.0)
    )
    finish += patch * (-16.0 + 4.2 * grit) - 19.0 * seam
    alpha = weight * _ramp((edge + 0.38 - margin) / 0.28)
    alpha[(old[:, sl] > 0.0) | (repairs[:, sl] > 0.007)] = 0.0
    out = before + (np.clip(value, 43.0, 138.0) - before) * alpha[:, :, None]
    rgb[:, sl] = np.rint(out)
    src = rough[:, sl].astype("f")
    rough[:, sl] = np.rint(src + (np.clip(finish, 116.0, 235.0) - src) * alpha)


def finish_asphalt(scene, folder):
    """Keep both road charts, their detail scale and all geometry unchanged."""
    if scene.get("r46_asphalt") or not scene.get("r36_divider"):
        return
    root = Path(folder)
    source = {t["id"]: t for t in scene["textures"]}
    replaced = set()
    for key, stem in ((_RJ, "r46_rongjing"), (_HD, "r46_hongda")):
        mat = scene["materials"][key]
        rgb = _load(root, source[mat["texture_id"]], key, "RGB")
        rough = _load(root, source[mat["roughness_texture_id"]], key, "L")
        _apply(key, rgb, rough, road._ironwork(root, scene) if key == _RJ else road._COVERS)
        base = np.stack([road._pack(rgb[:, :, i]) for i in range(3)], axis=2)
        for attr, suffix, data in (
            ("texture_id", "_base", base),
            ("roughness_texture_id", "_rough", road._pack(rough)),
        ):
            uid = stem + suffix
            path = "textures/" + uid + ".png"
            Image.fromarray(data).save(root / path, compress_level=1)
            replaced.add(mat[attr])
            scene["textures"].append(dict(id=uid, path=path, srgb=attr == "texture_id", source="generated"))
            mat[attr] = uid
    attrs = ("texture_id", "normal_texture_id", "roughness_texture_id", "detail_id", "detail_normal_id")
    live = {m.get(k) for m in scene["materials"].values() for k in attrs}
    scene["textures"][:] = [t for t in scene["textures"] if t["id"] not in replaced - live]
    original = next(c for c in scene["cameras"] if c["id"] == "BridgeTurn")
    scene["cameras"].append(
        dict(
            original,
            id="RoadCourse",
            position_en_m=[*_line_point(RJ_ORIGIN, RJ_BRG, 90.46, 10.48), 0.0],
            height_above_surface_m=1.61,
            bearing_deg=RJ_BRG - 2.8,
            pitch_deg=-9.4,
            hfov_deg=80.0,
            description="Outside wheel paths and transverse repair at the footbridge bend",
        )
    )
    if "beijing_roads" not in scene.setdefault("r46_meshes", []):
        scene["r46_meshes"].append("beijing_roads")
    scene["r46_asphalt"] = dict(
        repairs=sum(map(len, _CUTS.values())), outer_r=curve.LANE + curve.SHIFT, measured=False
    )
