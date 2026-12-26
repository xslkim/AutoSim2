"""Full-length dry asphalt and thermoplastic road paint at Rongjing/Hongda.

All coordinates are road metres. Every image is synthesized from noise, marks
drawn in road space and the previous procedural pavement. No camera textures.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import a1_r25_verge as verge
from .a1_r06_surfaces import _field, _normal
from .a1_r10_hongda import cross
from .a1_r11_pavement import _COVERS, _DOMAIN, _HD, _PAINT, _RJ
from .a1_r22_road import _ironwork
from .roads_streetscape import INT_HONGDA_S, INT_RONGHUA_S, RJ_BRG, RJ_ORIGIN, _line_point

_ROAD = "beijing_roads"
_SIGNS = "beijing_street_furniture"  # The advance arrow row at s=70.5 lives here.
_LANE, _ARROW = "r31_lane", "r31_arrow"
_CUT = {_RJ: (50., 310., 512), _HD: (9., 271., 256)}
_W, _PAD = 4096, 16
_RUN = _W-2*_PAD
_AXES = {_RJ: (3.28, 6.13, 8.98), _HD: (1.85, 5.53)}
_ROWS = (INT_RONGHUA_S-46, INT_RONGHUA_S-29, INT_RONGHUA_S+29, INT_RONGHUA_S+46,
         -88., -20., 22., 36., 70.5, 92., INT_HONGDA_S-42, INT_HONGDA_S-25,
         INT_HONGDA_S+25)


def _unit(x):
    return np.clip(x, 0., 1.)


def _aggregate(scene, root):
    """At 3.75 mm per sample, angular chips have several pixels across.
    Use the existing R16 mineral master for the second normal and mask.
    """
    rng = np.random.default_rng(31051)
    n, count = 512, 122
    y, x = np.indices((n, n), dtype="f")*(count/n)
    ix, iy = x.astype(int), y.astype(int)
    centres = rng.uniform(.06, .94, (2, count, count)).astype("f")
    mineral = rng.normal(0., 1., (count, count)).astype("f")
    first = np.full_like(x, 100.)
    second = first.copy()
    rock = np.zeros_like(x)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            i, j = (ix+a) % count, (iy+b) % count
            dist = (ix+a+centres[0, j, i]-x)**2+(iy+b+centres[1, j, i]-y)**2
            rock = np.where(dist < first, mineral[j, i], rock)
            second = np.minimum(second, np.maximum(first, dist))
            first = np.minimum(first, dist)
    face = _unit((second-first)*2.1)
    grit = rng.standard_normal(x.shape, dtype="f")
    quartz = np.clip(rock, -1.4, 2.1)*face
    value = 53.*quartz+35.*face+21.*grit+13.*_field(rng, n, n, 72, 72)
    slope = .58*face+.24*quartz+.19*grit
    return (verge._write(scene, root, "r31_mineral", 127.5+value-value.mean()),
            verge._write(scene, root, "r31_mineral_nrm", _normal(slope, .256)))


def _joints(key, caps, rng):
    """Saw cuts, variable-width crack seal and milled utility trenches."""
    cut, length, height = _CUT[key]
    half = _DOMAIN[key][2]
    seal = Image.new("L", (_RUN*2, height))
    fill = Image.new("L", seal.size)
    edge, patch = ImageDraw.Draw(seal), ImageDraw.Draw(fill)

    def pt(x, y):
        return round((x-cut+length)*_RUN/length), round((y+half)*height/(2*half))

    def crack(a, b, c, d):
        wander = 0.
        prev = pt(a, b)
        for t in np.linspace(0., 1., 2+int(np.hypot(c-a, d-b)/.103)):
            wander = .91*wander+rng.normal(0., .024)
            q = pt(a+(c-a)*t+(wander if abs(c-a)<abs(d-b) else 0.),
                   b+(d-b)*t+(wander if abs(c-a)>=abs(d-b) else 0.))
            if rng.random() > .069:
                edge.line((prev, q), fill=int(rng.integers(91, 222)))
            prev = q

    sites = ((-181., 3.1, 8., 1.28), (-34., -7.9, 5., .82), (28., -6.21, 2.7, 1.16),
             (43., 9.1, 9.2, 1.62), (78.5, 12., 5.1, 3.44), (101., -5.4, 13., 2.6),
             (139., 3.51, 8.6, 1.44), (150.54, -8., 1.81, 3.4), (187., -6.2, 4., .98),
             (241., 7.6, 11., 1.94), (285., -6.98, 7.2, .89)) if key == _RJ else (
             (-188., -4.79, 4.7, .86), (-99., 1.75, 10.2, 2.7), (-53., 7.1, 9., .91),
             (-27.5, -5.98, 6., 1.8), (47., -1.79, 6.1, 1.9), (104., 4.8, 4.9, .81),
             (180.3, -8.7, 3.9, 2.04))
    for x, y, w, h in sites:
        poly = [pt(x+rng.uniform(-.048, .048)+a*w,
                   y+rng.uniform(-.046, .046)+b*h)
                for a,b in ((-.5,-.5),(-.16,-.5),(.48,-.5),(.5,-.36),(.5,.5),
                            (.35,.5),(-.49,.5),(-.5,.27))]
        patch.polygon(poly, fill=int(rng.integers(91, 211)))
        edge.line(poly+[poly[0]], fill=int(rng.integers(119, 198)))
        crack(x-.5*w, y-.5*h, x-.72*w, y-.5*h-.43)
    for side in (-1, 1):
        for k in range(11):
            x = rng.uniform(cut-length, cut+length)
            y = side*(rng.choice(_AXES[key])+rng.uniform(-1., 1.))
            if abs(x-(INT_HONGDA_S if key==_RJ else 0.)) < 24.:
                continue
            crack(x, y, x+rng.uniform(5., 42.), y+rng.normal(0., .19))
            crack(x+.24, y, x-.28, y+rng.uniform(-1.32, 1.32))
    for x, y in caps:
        scale = 1. if key == _RJ else 10./cross(x)[1]
        delta = rng.uniform(.46, .59)
        box = (pt(x-delta, y-scale*delta), pt(x+delta, y+scale*delta))
        patch.ellipse(box, fill=140)
        edge.ellipse(box, outline=159)
    return (np.asarray(seal, dtype="f")/255.,
            np.asarray(fill.filter(ImageFilter.GaussianBlur(.7)), dtype="f")/255.)


def _tyres(key, x, y, rng, shape):
    """Swept paired wheel paths, heavier gloss before the limit line.
    A few intermittent resin streaks on one tyre, not identical dark rails.
    """
    hd = key == _HD
    polish, resin, oil = (np.zeros(shape, dtype="f") for _ in range(3))
    junc = ((0., 19.6),) if hd else ((INT_HONGDA_S, 15.6), (INT_RONGHUA_S, 20.5))
    for direction in (-1., 1.):
        for axis in _AXES[key]:
            phase = rng.uniform(0., 6.)
            offset = (.093*np.sin(x*.121+phase)+.044*np.sin(x*.31-phase))
            d = y-axis*direction-offset
            swerve = .794+.04*np.cos(.17*x+phase)
            gap = abs(d)-swerve
            contact = .73*np.exp(-(gap/.233)**2)+.27*np.exp(-(gap/.539)**2)
            polish += contact*(.79+.21*np.cos(phase+.048*x))
            for centre, limit in junc:
                t = (centre-x)*direction-limit
                for sign in (-1, 1):
                    length = rng.uniform(3.2, 12.6)
                    width = rng.uniform(.073, .157)
                    stripe = np.exp(-((d-sign*swerve-.031*np.cos(x*.79))/width)**2)
                    resin += stripe*np.exp(-((t-.63*length)/(.61*length))**2)
                # Small offset drips left by the first few waiting engines.
                for k in range(4):
                    stop = rng.uniform(1.1, 3.)+k*rng.uniform(5.6, 6.4)
                    oil += np.exp(-((t-stop)/rng.uniform(.47, 1.73))**2)*np.exp(
                        -((d+rng.normal(0., .18))/rng.uniform(.15, .36))**2)
    if not hd:
        # The continuous Rongjing surface is on top in the junction.
        for axis in _AXES[_HD]:
            gap = abs(abs(x-INT_HONGDA_S)-axis)-.79
            polish += .58*np.exp(-(gap/.273)**2)
    return polish, resin, oil


def _pack(data):
    """One continuous road, split across atlas rows with genuine overlap.
    Filtering the seam sees the opposite half even at reduced mip levels.
    """
    src = np.pad(data, ((0, 0), (_PAD, _PAD)), mode="edge")
    return np.concatenate((src[:, :_W], src[:, -_W:]))


def _pavement(scene, root, key, caps, grain):
    cut, length, h = _CUT[key]
    old_start, old_length, half = _DOMAIN[key]
    w = 2*_RUN
    hd = key == _HD
    tag = "r31_hd" if hd else "r31_rj"
    rng = np.random.default_rng(31288+hd)
    x = (np.arange(w, dtype="f")[None, :]+.5)*length/_RUN+cut-length
    y = (np.arange(h, dtype="f")[:, None]+.5)*(2*half)/h-half
    seal, patch = _joints(key, caps, rng)
    buff, resin, drips = _tyres(key, x, y, rng, seal.shape)
    cloud = _field(rng, w, h, 73, 9)
    dust = _field(rng, w, h, 481, 28)
    streak = _field(rng, w, h, 159, h//2)
    gravel = rng.standard_normal(seal.shape, dtype="f")
    delta = abs(x-(0. if hd else INT_HONGDA_S))
    open_road = _unit((delta-(19. if hd else 15.5))/2.46)
    if not hd:
        open_road *= _unit((abs(x-INT_RONGHUA_S)-19.7)/2.43)
    lateral = abs(y)+.018*streak
    buff *= np.clip(.91+.24*streak+.19*dust, .19, 1.28)
    resin *= _unit(.68+.29*streak+.17*gravel)
    drips *= _unit(.53+.22*streak+.25*gravel+.18*dust)
    edge = np.exp(-((lateral-half+.124)/.262)**2)
    rail = np.exp(-((lateral-(.28 if hd else 1.85))/.227)**2)
    rail += np.exp(-((lateral-(7.47 if hd else 10.42))/.276)**2)
    silt = (edge+rail)*open_road*np.clip(.82+.39*dust+.26*streak, .04, 1.48)
    oxide = open_road*_unit((lateral-(7.46 if hd else 10.4))*10.)
    joint = np.exp(-((lateral-(3.72 if hd else 7.57))/.08)**2)*open_road
    # Keep part of the R25 close-up grit, drains and original utility joints.
    # Crop it to the actual authored metres; don't stamp it over the ends.
    mat = scene["materials"][key]
    old = next(t for t in scene["textures"] if t["id"] == mat["texture_id"])
    mask = (x[0] >= old_start) & (x[0] <= old_start+old_length)
    with Image.open(root/old["path"]) as image:
        prior = np.asarray(image.convert("L").resize((int(mask.sum()), h)), dtype="f")
    age = 3.3*cloud+2.4*dust+2.37*streak+3.1*gravel
    value = (78.+age+5.3*oxide-3.7*joint-6.9*buff-10.3*resin-15.3*drips
             -19.2*seal-12.*patch)
    value[:, mask] += (prior-72.)*.45*_unit(
        np.minimum(x[:, mask]-old_start, old_start+old_length-x[:, mask])/8.)
    rough = (184.+5.*cloud+4.6*gravel+8.*oxide+16.*silt-22.*buff-23.*resin
             -29.*drips-24.*seal-16.*patch)
    relief = .176*gravel-.47*seal-.18*patch+.05*dust
    del age, cloud, dust, streak, gravel, oxide, seal, patch, buff, resin, drips
    base = _pack(value)
    powder = _pack(silt)
    rgb = np.stack([base-2.+18.*powder, base+12.*powder, base+2.3+5.*powder], axis=2)
    mat["texture_id"] = verge._write(scene, root, tag+"_base", np.clip(rgb, 42., 137.), True)
    del rgb, base, powder
    mat["roughness_texture_id"] = verge._write(
        scene, root, tag+"_rough", _pack(np.clip(rough, 112., 224.)))
    mat["normal_texture_id"] = verge._write(
        scene, root, tag+"_nrm", _normal(_pack(relief), .144))
    # A full number of repeats between the two charts keeps the fine aggregate
    # continuous at the join. The atlas is twice the road width in V.
    mat.update(detail_id=grain[0], detail_normal_id=grain[1], specular=.37,
               detail_uv=[round(length/1.92)*_W/_RUN, 2.*round(2*half/1.92)])


def _paint(scene, root, name, edge, wear, drift, rng, tint=(3., .8, -4.)):
    """Separate the soft discoloration from missing islands of thermoplastic."""
    h, w = edge.shape
    powder = rng.standard_normal((h, w), dtype="f")
    fleck = _field(rng, w, h, w//2, h//2)
    scab = _field(rng, w, h, w//12, h//12)
    haze = _field(rng, w, h, w//60, max(4, h//42))
    stress = _unit(.57+.38*scab+.25*haze+.39*wear+.22*edge)
    flake = _unit((.74*fleck+.29*powder+.59*scab+.31*haze+
                   .76*wear+.71*edge-2.23)*2.75)*stress
    film = 179.+6.*powder+4.*fleck+3.6*haze+drift-10.*edge-21.*wear
    film += (76.+4.*powder-film)*flake
    rgb = film[..., None]+(1.-flake[..., None])*np.array(tint, dtype="f")
    rough = 157.+7.*powder-6.2*wear+21.*flake+7.*edge+5.*scab
    relief = .122*powder+.1*fleck-.38*edge-.83*flake
    verge._surface(scene, root, name, rgb, relief, rough, .215)


def _markings(scene, root, arrow):
    rng = np.random.default_rng(31002)
    # Keep all four surveyed R25 zebra/stop-bar UV islands. Stopping tyres
    # cut across multiple stripes and fade through the opposite side.
    w, h = 2048, 256
    r = ((np.arange(w, dtype="f")[None, :]+.5)/w-.5)*28.
    u = ((np.arange(h, dtype="f")[:, None]+.5)/h)*6.8-.8
    groups = []
    for row in range(4):
        hd = row >= 2
        offset = 8.2 if hd else 12.4
        stripe = (r+offset+.45) % .9-.45
        rough = _field(rng, w, h, 211, 11)
        grain = _field(rng, w, h, 852, 121)
        line = np.where(u > 4.65, abs(abs(u-(5. if hd else 5.2))-(.2 if hd else .21)),
                        np.minimum(abs(abs(stripe)-.225), np.minimum(abs(u), abs(u-4.4))))
        edge = np.exp(-line/.025)*_unit(.81+.27*grain)
        wear = np.zeros_like(edge)
        for d in (-1, 1):
            for axis in _AXES[_HD if hd else _RJ]:
                drift = .046*np.sin(.89*u+rng.uniform(0., 6.))
                gap = abs(r-d*axis-drift)-rng.uniform(.758, .834)
                strength = rng.uniform(.68, 1.02) if (d < 0)==bool(row%2) else .51
                wear += strength*(.55*np.exp(-(gap/.143)**2)+.45*np.exp(-(gap/.283)**2))
        wear *= np.clip(.89+.23*rough+.156*grain+.4*(u>4.65), .21, 1.55)
        tone = 2.85*rough+rng.normal(0., 3.)
        groups.append((edge, wear, tone))
    _paint(scene, root, "r31_zebra", *(np.concatenate(z) for z in zip(*groups)), rng)
    mats = scene["materials"]
    mats[verge._CROSS] = mats.pop("r31_zebra")
    # Each lane boundary has a different longitudinal phase and a separate
    # strip of the paint chart. The edge radius is about one centimetre.
    w, h = 2048, 512
    t = ((np.arange(h, dtype="f")[:, None]+.5)*16/h) % 1.
    band = np.exp(-abs(abs(t-.5)-.351)/.054)
    rough = _field(rng, w, h, 71, 29)
    edge = band*np.clip(.89+.23*rough, .1, 1.)
    _paint(scene, root, _LANE, edge, _unit(.18+.25*rough), 4.*rough, rng)
    # Rasterize the actual arrow triangles for the edge-distance mask.
    # Blurring their union avoids outlining internal triangulation diagonals.
    fill = np.asarray(arrow, dtype="f")/255.
    blur = np.asarray(arrow.filter(ImageFilter.GaussianBlur(1.86)), dtype="f")/255.
    edge = _unit(1.-abs(blur-.5)*2.)
    rough = _field(rng, *arrow.size, 36, 48)
    _paint(scene, root, _ARROW, edge, _unit(.21+.24*rough)*fill, 3.*rough, rng)
    # The golden rail has a weathered ochre safety line below it. Keep its
    # lower luminance, with the same exposed grey aggregate as the white paint.
    w, h = 2048, 256
    t = ((np.arange(h, dtype="f")[:, None]+.5)*8/h) % 1.
    rough = _field(rng, w, h, 133, 15)
    edge = np.exp(-abs(abs(t-.5)-.351)/.054)*_unit(.91+.24*rough)
    _paint(scene, root, "r31_amber", edge, _unit(.25+.23*rough),
           5.*rough, rng, tint=(-6., -48., -103.))
    mats[verge._AMBER] = mats.pop("r31_amber")


def _road_chart(key, x, y):
    cut, length, _ = _CUT[key]
    row = int(x.mean() > cut)
    t = (x-cut)/length+(1-row)
    if t.min() < -.00001 or t.max() > 1.00001:
        raise ValueError(f"Road triangle crosses {key} chart boundary")
    return np.column_stack(((_PAD+t*_RUN)/_W, 1.-(row+.5+y/(2.*_DOMAIN[key][2]))*.5))


def _stripe(rj, hd, z, arrow, draw, amber):
    """Project both the R07 and standard advance arrows into one chart."""
    if amber and z == 25:
        x, local = rj[:, 0], rj[:, 1]
        band = int(abs(local.mean()) > 1.)+2*(local.mean() < 0.)
        height = .0216
    elif amber and z == 21:
        x = hd[:, 0]
        side = 1 if hd[:, 3].mean() > 0 else -1
        local = hd[:, 3]-side*.028*np.asarray([cross(t)[1] for t in x])
        band = 4+int(side < 0)
        height = .0186
    elif z in (25, 27) and abs(rj[:, 1]).max() < 14.:
        x, y = rj[:, 0], rj[:, 1]
        side = 1 if y.mean() > 0 else -1
        i = int(np.argmin(abs(np.asarray(_ROWS)-x.mean())))
        j = int(np.argmin(abs(np.asarray(_AXES[_RJ])-abs(y.mean()))))
        dx = x-_ROWS[i]
        dy = y-side*_AXES[_RJ][j]
        if abs(dx).max() < 2.6 and abs(dy).max() < .9:
            row, col = divmod(i*3+j, 4)
            u = (col+.5+side*dx/5.48)/4.
            v = (row+.5+side*dy/2.)/10.
            draw.polygon([(round(a*arrow.width), round(b*arrow.height))
                          for a,b in zip(u,v)], fill=255)
            return _ARROW, np.column_stack((u, 1.-v)), .0219
        if z != 25:
            return None
        axes = (4.7, 7.55, 10.42)
        k = int(np.argmin(abs(np.asarray(axes)-abs(y.mean()))))
        local = y-side*axes[k]
        if abs(local).max() > .096:
            return None
        band = k+(3 if side < 0 else 0)
        height = .0216
    elif z in (21, 22):
        x, y = hd[:, 0], hd[:, 3]
        side = 1 if y.mean() > 0 else -1
        margin = abs(y.mean()) > 4.
        if x.mean() < 0.:
            local = y-side*(7.2 if margin else 3.7)
        else:
            width = np.asarray([cross(t)[1] for t in x])
            local = y-side*(.747 if margin else .375)*width
        band = 6+int(margin)+2*(side < 0)+4*(x.mean() < 0.)
        height = .0186
    else:
        return None
    # Thin, closely spaced ribbons have only a single UV pair across them.
    span = np.ptp(local)
    if not .102 < span < .188:
        return None
    u = x/37.83+.267*band
    v = (band+.149+.702*(local-local.min())/span)/(8. if amber else 16.)
    return (verge._AMBER if amber else _LANE), np.column_stack((u, 1.-v)), height


def _rebuild(scene, root, name, arrow):
    """Retain all existing material slots and all unrelated geometry verbatim.
    Lower matching sidewall corners together with their original paint tops.
    """
    spec = next(o for o in scene["custom_meshes"] if o["id"] == name)
    head, *groups = (root/spec["obj_path"]).read_text(encoding="utf8").split("\nusemtl ")
    lines = head.splitlines()
    keys = [k for k, line in enumerate(lines) if line.startswith("v ")]
    xyz = np.asarray([lines[k].split()[1:] for k in keys], dtype=float)*.01
    rj, hd, _ = verge._profiles(xyz)
    out = {}
    added, extra, heights = [], [], {}
    nt = head.count("\nvt ")
    draw = ImageDraw.Draw(arrow)

    def emit(slot, corners, chart):
        face = []
        for (vertex, _, normal), (u, v) in zip(corners, chart):
            added.append(f"vt {u:.8f} {v:.8f}")
            face.append(f"{vertex}/{nt+len(added)}/{normal}")
        out.setdefault(slot, []).append("f "+" ".join(face))

    def main_road(normal):
        # The only original road top is a 620 m quad. Introduce one shared
        # transverse edge at s=50. The strip stays planar with upward normals.
        for lo, hi in ((-260., 50.), (50., 360.)):
            xy = np.asarray([(lo, 14.), (hi, 14.), (hi, -14.), (lo, -14.)])
            chart = _road_chart(_RJ, xy[:, 0], xy[:, 1])
            corners = []
            for x, y in xy:
                e, n = _line_point(RJ_ORIGIN, RJ_BRG, x, y)
                extra.append(f"v {100*e:.3f} {100*n:.3f} 1.800")
                corners.append((len(keys)+len(extra), None, normal))
            for tri in ([0, 1, 2], [0, 2, 3]):
                emit(_RJ, [corners[i] for i in tri], chart[tri])

    target = ({_RJ, _HD, _PAINT, verge._CROSS, verge._AMBER} if name == _ROAD
              else {"road_marking_white"})
    for section in groups:
        slot, *faces = section.splitlines()
        keep = out.setdefault(slot, [])
        if slot not in target:
            keep.extend(faces)
            continue
        if slot == _RJ:
            if sum(line.startswith("f ") for line in faces) != 2:
                raise ValueError("Unexpected Rongjing top surface")
            main_road(faces[0].split()[1].split("/")[-1])
            continue
        for line in faces:
            if not line.startswith("f "):
                keep.append(line)
                continue
            corners = [item.split("/") for item in line.split()[1:]]
            ix = [int(item[0])-1 for item in corners]
            pts = xyz[ix]
            z = int(round(pts[0, 2]*1000))
            a, b = rj[ix], hd[ix]
            if slot == _HD:
                width = np.asarray([cross(x)[1] for x in b[:, 0]])
                emit(_HD, corners, _road_chart(_HD, b[:, 0], b[:, 3]*10./width))
                continue
            if slot == verge._CROSS:
                # North and south zebra stripes lie on the lower Hongda deck.
                height = .0189 if abs(b[:, 0].mean()) > 14.3 else .0219
                keep.append(line)
            elif name == _SIGNS and (z != 27 or np.ptp(pts[:, 2]) > .0001):
                keep.append(line)
                continue
            elif slot == _PAINT and z == 26:
                height = .022
                keep.append(line)
            else:
                item = _stripe(a, b, z, arrow, draw, slot == verge._AMBER)
                if item is None:
                    keep.append(line)
                    continue
                mat, chart, height = item
                emit(mat, corners, chart)
            for x, y, old_z in pts:
                heights[x, y, old_z] = height
                if name == _SIGNS:
                    heights[x, y, .019] = .0177
    # Repeated OBJ corners at the same XYZ have independent normals and UVs.
    for i in np.flatnonzero((xyz[:, 2] >= .0189) & (xyz[:, 2] <= .0271)):
        z = heights.get(tuple(xyz[i]))
        if z is not None:
            k = keys[i]
            lines[k] = lines[k].rsplit(" ", 1)[0]+f" {z*100.:.3f}"
    if len(out) > 60 or _ARROW not in out:
        raise ValueError(f"Unexpected R31 material set on {name}")
    lines[keys[-1]+1:keys[-1]+1] = extra
    lines.extend(added)
    # Preserve the old importer slot order and append only the new materials.
    order = list(spec["materials"])+[k for k in out if k not in spec["materials"]]
    for mat in order:
        lines.extend(["usemtl "+mat, *out[mat]])
    path = f"meshes/{name}_r31.obj"
    (root/path).write_text("\n".join(lines)+"\n", encoding="utf-8", newline="\n")
    spec.update(obj_path=path, materials=order)
    changed = scene.setdefault("r31_meshes", [])
    if name not in changed:
        changed.append(name)
    return {slot: len(out[slot]) for slot in (_RJ, _HD, _ARROW, _LANE, verge._AMBER)
            if slot in out}


def finish_paving(scene, folder):
    """Run after R30. Regenerate only the two arterial surfaces and their paint."""
    if scene.get("r31_paving"):
        return
    root = Path(folder)
    mats = scene["materials"]
    fields = ("texture_id", "normal_texture_id", "roughness_texture_id",
              "detail_id", "detail_normal_id")
    superseded = {mats[key].get(k) for key in (_RJ, _HD, verge._CROSS, verge._AMBER)
                  for k in fields}
    caps = _ironwork(root, scene)
    arrow = Image.new("L", (2048, 1024))
    result = {name: _rebuild(scene, root, name, arrow) for name in (_ROAD, _SIGNS)}
    _markings(scene, root, arrow)
    grain = _aggregate(scene, root)
    _pavement(scene, root, _RJ, caps, grain)
    _pavement(scene, root, _HD, _COVERS, grain)
    # The importer reads the entire texture manifest, including obsolete maps.
    # Only drop replaced inputs that no other material still references.
    live = {m.get(k) for m in mats.values() for k in fields}
    scene["textures"][:] = [t for t in scene["textures"] if t["id"] not in superseded-live]
    scene["r31_paving"] = result
