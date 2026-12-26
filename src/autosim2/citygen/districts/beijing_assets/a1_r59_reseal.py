"""Rongjing travel lane and central separation rail.

The R13 rail is offset from the old median. Lay down silt at the actual
shoe positions, partial resurface seams and traffic polish on this side
of the street. Locations of repairs and the lens match are estimates.
No geometry is added to the driving surface.
"""
from pathlib import Path

import numpy as np
from PIL import Image

from . import a1_r31_paving as road
from .a1_r06_surfaces import _field
from .a1_r13_mall import _xy
from .a1_r34_wear import _load, _ramp


def _binder(x, y, rng):
    """Irregular patched edges, with sparse transverse splits on older lifts."""
    lines = np.zeros((len(y), x.size), "f")
    wash = np.zeros_like(lines)
    for lo, hi, r, slope, width in (
        (18.4, 56.7, -7.29, .0024, .034),
        (30.7, 68.9, -4.46, -.0065, .046),
        (72.6, 100.4, -4.68, .0036, .03),
        (103.2, 143.7, -7.28, -.002, .054),
        (108.4, 128.7, -4.52, .0041, .041),
        (126.3, 144.1, -2.28, .002, .035),
    ):
        sl = slice(*np.searchsorted(x[0], [lo, hi]))
        t = x[0, sl] - lo
        dev = np.interp(t, np.linspace(0., hi-lo, 17), rng.normal(0., .031, 17))
        path = r + slope*t + dev + rng.normal(0., .013, t.size)
        strength = np.interp(t, np.linspace(0., hi-lo, 39), rng.uniform(.26, 1.06, 39))
        strength *= _ramp(np.minimum(t, hi-lo-t)/.73)
        dy = abs(y - path)
        lines[:, sl] += strength * np.exp(-(dy/width)**2)
        wash[:, sl] += strength * np.exp(-(dy/(width*4.1))**2)
    for mid, left, right in ((42.6, -5.76, -4.64), (112.9, -7.51, -4.41),
                             (113.48, -7.46, -5.71), (136.1, -7.69, -2.75)):
        ysl = slice(*np.searchsorted(y[:, 0], [left, right]))
        t = y[ysl, 0] - left
        dev = np.interp(t, np.linspace(0.,right-left,13), rng.normal(0., .089, 13))
        path = mid + .19*t + dev + rng.normal(0., .023, t.size)
        dx = abs(x-path[:, None])
        lines[ysl] += np.exp(-(dx/.046)**2)*_ramp(np.minimum(t,right-left-t)/.29)[:, None]
    return np.minimum(lines, 1.0), wash


def _surface(rgb, rough, caps):
    key = road._RJ
    cut, span, h = road._CUT[key]
    half = road._DOMAIN[key][2]
    xs = (np.arange(road._RUN*2, dtype="f")+.5)*span/road._RUN+cut-span
    ys = (np.arange(h, dtype="f")+.5)*2*half/h-half
    tx = slice(*np.searchsorted(xs, [9., 153.]))
    ty = slice(*np.searchsorted(ys, [-10.47, -.39]))
    x, y = xs[None, tx], ys[ty, None]
    rng = np.random.default_rng(590520)
    grain = rng.standard_normal((y.size, x.size), dtype="f")
    old = _field(rng, x.size, y.size, 31, 12)
    stain = _field(rng, x.size, y.size, 337, 71)
    finish = _field(rng, x.size, y.size, 77, 20)
    seal, wash = _binder(x, y, rng)
    down = _ramp((x-9.)/7.) * _ramp((153.-x)/8.)
    sweep = _ramp((y+10.47)/.52)*_ramp((-1.68-y)/.57)
    # The two R13 rail sections meet at s=101.76 and share a single post.
    distance = np.abs(y+1.04)
    sx = np.full_like(x, 9.)
    for a, b, count in ((-25.76,101.76,42), (101.76,134.84,11)):
        for s in np.linspace(a, b, count+1):
            sx = np.minimum(sx, np.abs(x-s))
    apron = _ramp((135.13-x)/.43)
    foot = np.exp(-((sx/.26)**4+(distance/.28)**4))*apron
    soil = np.exp(-(distance/.432)**4) * apron
    fines = (7.1+2.9*finish+3.2*grain+2.3*stain)*soil
    wheel = np.zeros_like(stain)
    for axis in road._AXES[key]:
        gap = abs(y+axis+.043*finish) - .792
        wheel += np.exp(-(gap/.294)**2)
    # Tone differences follow the construction lanes, rather than the UV
    # chart. The cold joint is smoother and darker than the older mix.
    strip = _ramp((-4.51-y-.065*finish)/.16)*_ramp((y+7.46+.061*old)/.21)
    delta = (-6.85 - 2.63*strip + 1.54*old + .92*stain - 2.1*wheel)*sweep
    delta += fines - 15.55*foot - 26.6*seal - 5.2*wash
    color = np.stack((delta+3.8*soil-1.9*sweep, delta+.86*soil-.6*sweep,
                      delta-4.58*soil+.34*sweep), axis=2)
    seams, patch = road._joints(key, caps, np.random.default_rng(31288))
    mask = down*((seams[ty, tx] == 0.) & (patch[ty, tx] <= .007))
    prior = rgb[ty, tx].astype("f")
    rgb[ty, tx] = np.rint(np.clip(prior+color*mask[..., None], 0, 255))
    gloss = (3.6+6.8*wheel-2.2*stain)*sweep + 33.*seal + 5.*wash - 14.*soil + 15.*foot
    src = rough[ty, tx].astype("f")
    rough[ty, tx] = np.rint(src+(np.clip(src-gloss, 99., 233.)-src)*mask)
    return dict(changed=int(np.count_nonzero(prior[..., 0]!=rgb[ty, tx, 0])),
                shade_change=round(float((rgb[ty, tx].astype("f")-prior).mean()), 4))


def finish_reseal(scene, folder):
    if scene.get("r59_reseal") or not scene.get("r57_medianpaint"):
        return
    root = Path(folder)
    mat = scene["materials"][road._RJ]
    source = {t["id"]: t for t in scene["textures"]}
    rgb = _load(root, source[mat["texture_id"]], road._RJ, "RGB")
    gloss = _load(root, source[mat["roughness_texture_id"]], road._RJ, "L")
    note = _surface(rgb, gloss, road._ironwork(root, scene))
    assert -10. < note["shade_change"] < -2.5
    old = set()
    for field, data in (("texture_id", rgb), ("roughness_texture_id", gloss)):
        old.add(mat[field])
        key = "r59_rj_" + field.removesuffix("_id")
        path = f"textures/{key}.png"
        arr = (np.stack([road._pack(q) for q in data.transpose(2,0,1)], axis=2)
               if data.ndim==3 else road._pack(data))
        Image.fromarray(arr).save(root/path, compress_level=1)
        scene["textures"].append(dict(source[mat[field]], id=key, path=path))
        mat[field] = key
    used = {v for spec in scene["materials"].values() for v in spec.values() if isinstance(v,str)}
    scene["textures"][:] = [t for t in scene["textures"] if t["id"] not in old-used]
    scene.setdefault("r59_meshes", []).append("beijing_roads")
    scene["r59_reseal"] = dict(note, estimated=True)
    ref = next(c for c in scene["cameras"] if c["id"]=="TwoCrossings")
    for name, x, y, z, bearing, pitch, hfov, note in (
        ("UnderRail", 141.25,-8.3,2.44,142.,-2.,90.8,
         "S02 estimate, looking across the island at the viaduct and side wall"),
        ("ShoeLine", 121.11,-2.74,1.21,85.5,-17.4,77.,
         "Rail ballast, joint repair and wear on the through lanes"),
    ):
        scene["cameras"].append(dict(ref, id=name, position_en_m=[*_xy(x,y), 0.],
            height_above_surface_m=z, bearing_deg=bearing, pitch_deg=pitch, hfov_deg=hfov, description=note))
