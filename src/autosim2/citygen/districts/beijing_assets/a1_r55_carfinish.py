"""Weathered moving traffic and a two-tone taxi on the Rongjing approach.

R22 body UVs measure six metres front to rear and two metres vertically.
The grille, number plates, window glass and tyre walls have separate slots.
"""

from pathlib import Path

import numpy as np
from PIL import Image

from .a1_r13_mall import _xy
from .a1_r14_bodywork import AXLE, PAINT
from .roads_streetscape import RJ_BRG

_SIZE = (1024, 512)


def _clip(a):
    return np.clip(a, 0., 1.)


def _bell(x):
    return np.exp(-x*x)


def _pigment(rgb):
    c = np.asarray(rgb, dtype=np.float32)
    return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055)**2.4)


def _flank(age):
    """Low films, spray from individual wheels, residual water at the handles."""
    rng = np.random.default_rng(55819 + age)
    w, h = _SIZE
    x = np.linspace(-3., 3., w, dtype=np.float32)[None, :]
    z = np.linspace(2., 0., h, dtype=np.float32)[:, None]

    def noise(cols, rows):
        g = rng.standard_normal((rows, cols), dtype=np.float32)
        return np.asarray(Image.fromarray(g).resize(_SIZE, Image.Resampling.BICUBIC))

    sand = noise(w, h)
    wash = noise(443, 13)
    cloud = noise(19, 8)
    band = _clip((.61-z+.037*cloud-.033*x)*2.7)
    fender = np.zeros((h, w), np.float32)
    for axle in (AXLE, -AXLE):
        trailing = axle-x
        arch = np.hypot(trailing, z-.352)
        fender += _bell((arch-.462)/.095)*_clip(trailing+.56)
        fender += _bell((trailing-.62+.28*z)/.31)*_bell((z-.25)/.20)
    spray = _clip(.52*band+.65*fender)
    flecks = _clip((sand+.35*noise(270, 89)-1.48)*1.5)*spray
    runs = np.zeros_like(spray)
    for handle in (-1.013, -.016):
        for dx in (-.082, .059):
            dr = .756-z
            runs += _bell((x-handle-dx+.042*dr+.002*cloud)/.008)*_clip(dr*29)*_clip(1.-2.6*dr)
    mist = _clip(spray*(.49+.123*cloud+.093*wash+.094*sand)+.19*runs+.44*flecks)
    film = mist*(.15, .48, .84)[age]
    # Turn long highlights slightly at each door pressing, keeping the roof smooth.
    fold = _bell((z-.374+.027*x)/.026)*_clip((1.-np.abs(x))*6.)
    edge = sum(_bell((x-t)/.024) for t in (-1.14, -.21, .91))*_clip((.91-z)*8.)
    field = .014*noise(19, 10)+.005*sand+.073*film+.139*fold-.097*edge
    dy, dx = np.gradient(field)
    normal = np.stack((-dx, dy, np.ones_like(dx)), axis=2)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    base = .231+.008*cloud+.009*sand+.30*film
    top = (.106, .161, .206)[age]+.009*cloud+.003*wash+.006*sand+.472*film+.06*runs
    weight = .947-.049*age-.821*film
    mask = np.stack((base, top, weight), axis=2)
    shine = .965+.006*cloud+.009*sand+.004*wash
    return x, z, normal*.5+.5, mask, shine[..., None], film[..., None]


def _taxi(x, z):
    # Gold belt wraps round the bumpers. Burgundy roof, sill and bonnet.
    upper = .799-.016*x-.092*_clip((np.abs(x)-1.48)*1.35)
    lower = .387+.034*_clip((np.abs(x)-1.67)*1.82)
    band = _clip((z-lower)*190)*_clip((upper-z)*190)
    wine = _pigment([.516, .113, .099])
    gold = _pigment([.957, .675, .201])
    color = wine+band[..., None]*(gold-wine)
    # A tiny paired chevron and checker ribbon, symmetric in both doors' UVs.
    logo = (np.abs(np.abs(x-.183)+.79*np.abs(z-.593)-.067)<.017)
    checks = (np.abs(x-.45)<.17) & (np.abs(z-.595)<.04)
    parity = (np.floor((x-.28)/.043)+np.floor((z-.555)/.04)) % 2
    ink = logo | (checks & (parity == 1))
    return np.where(ink[..., None], _pigment([.35, .10, .09]), color)


def finish_carfinish(scene, folder):
    if scene.get("r55_carfinish") or not scene.get("r35_enamel"):
        return
    mats = scene["materials"]
    props = {a["id"]: a for a in scene["props"]}
    paints = set(scene["r25_finishes"]["paint"])
    jobs = {}
    for entry in scene["r06_traffic"]:
        car = props[entry["id"]]
        old = car.get("material_overrides", {}).get(PAINT)
        if old not in paints or "_Drive" not in car["mesh_id"]:
            continue
        taxi = "_Cab_" in car["mesh_id"]
        shade = "cab" if taxi else old.removeprefix("r22_r12_auto_")
        group = jobs.setdefault(shade, [])
        group.append((car, old))
    if len(jobs.get("cab", [])) != 1:
        raise ValueError("Expected one active taxi on the Rongjing route")

    def put(key, a, srgb=False):
        name = "r55_"+key
        path = "textures/"+name+".png"
        if srgb:
            a = np.where(a <= .0031308, a*12.92, 1.055*a**(1/2.4)-.055)
        im = Image.fromarray(np.rint(_clip(a)*255).astype(np.uint8))
        im.save(Path(folder)/path, compress_level=2)
        scene["textures"].append(dict(id=name, path=path, srgb=srgb, source="generated"))
        return name

    # Vary condition among vehicles of the same colour. Keep one set per
    # used combination, with a shared packed mask and normal for each age.
    groups = [[], [], []]
    for k, (shade, cars) in enumerate(sorted(jobs.items())):
        for i, pair in enumerate(cars):
            state = 1 if shade == "cab" else (k+i) % len(groups)
            groups[state].append((shade, *pair))
    for state, members in enumerate(groups):
        x, z, normal, mask, bright, film = _flank(state)
        n = put(f"flank_{state}_n", normal)
        m = put(f"flank_{state}_mask", mask)
        for shade, actor, old in members:
            key = f"r55_body_{shade}_{state}"
            if key not in mats:
                paint = mats[old]
                color = _taxi(x, z) if shade == "cab" else _pigment(paint["base_color"])
                dust = np.asarray([.268, .231, .19], dtype=np.float32)
                base = color*bright
                value = base+.49*film*(dust-base)
                tex = put(f"finish_{shade}_{state}", value, True)
                mats[key] = dict(paint, texture_id=tex, normal_texture_id=n,
                                 roughness_texture_id=m, r25_finish="enamel")
            actor["material_overrides"][PAINT] = key
    # At the far end of the street a second rig takes over without a cut.
    # Carry only the new body paint across the handoff, leaving wheel rigs alone.
    handoffs = 0
    for rig in scene["r27_extensions"]:
        for part in rig["parts"]:
            finish = props[part["base"]].get("material_overrides", {}).get(PAINT, "")
            if finish.startswith("r55_body_"):
                props[part["id"]]["material_overrides"][PAINT] = finish
                handoffs += 1
    taxi = jobs["cab"][0][0]
    scene["cameras"].append(dict(
        next(c for c in scene["cameras"] if c["id"] == "CoverApproach"),
        id="TaxiBelt", position_en_m=[*_xy(144.64, -13.32), 0.],
        bearing_deg=RJ_BRG+56., height_above_surface_m=1.38, pitch_deg=-6.7,
        hfov_deg=67., description="Rongjing taxi, winter film and the Hongda crossing",
    ))
    scene["r55_carfinish"] = dict(taxi=taxi["id"], conditions=list(map(len, groups)),
                                  shades=sorted(jobs), size=list(_SIZE), handoffs=handoffs)
