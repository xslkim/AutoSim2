"""Rongjing winter conifers, clipped shrubs and textile windbreaks.

R17 and R22 retain their planting pockets. The canopies and botanical plates
are scenic estimates made from procedural branches and small alpha stencils.
No photo textures. Units in the street and tree frames are metres.
"""
from __future__ import annotations

from collections import Counter
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r17_evergreen as verge
from . import a1_r22_plants as pocket
from .a1_r06_greenery import _point
from .a1_r06_surfaces import _cast, _field, _normal
from .a1_r09_environment import share_smooth_vertices
from .a1_r09_trees import _shift, _unit, _wood
from .a1_r10_winter import _terminal
from .a1_r13_mall import _retain
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _along_s


_ATLAS = "r25_sprig_atlas"
_FIR, _BOX = "r25_needles", "r25_spindle"
_CLOTH, _BRAID = "r25_winter_cloth", "r25_edge_tape"

# Match R22 at the roots. The last field selects the crown architecture.
_ROOTS = (
    (99.83, 24.07, 4.86, 1.22, .091, 2),
    (106.02, 32.45, 4.76, 1.298, .104, 1),
    (107.12, 34.62, 6.33, 1.625, .133, 0),
    (106.18, 36.32, 3.47, 1.07, .092, 2),
    (107.43, 41.53, 3.11, 1.02, .120, 1),
    (106.91, 45.05, 5.83, 1.63, .123, 2),
    (107.42, 46.96, 3.86, 1.24, .086, 0),
)


def _stencils():
    """Two cypress hues, pine and juniper fans, clipped boxwood and spindle.

    The undercolour extends into transparent pixels to protect fine tips when
    filtered. Fork lengths, gaps, ageing and needle directions vary per spray.
    """
    page = Image.new("RGBA", (2048, 1024))
    palette = ((92, 115, 96), (119, 136, 104), (95, 118, 109),
               (120, 138, 111), (99, 119, 87), (133, 142, 104),
               (136, 148, 83), (103, 132, 87))
    for i, rgb in enumerate(palette):
        rng = Random(25104+i)
        u = rng.uniform
        broad = i >= 6
        im = Image.new("RGBA", (512, 512), rgb + (0,))
        draw = ImageDraw.Draw(im)

        def tint(gain, amber=0.):
            return tuple(max(0, min(255, round(v*gain + d*amber)))
                         for v, d in zip(rgb, (29., 10., -7.))) + (255,)

        def point(p, a, length):
            return p[0]+sin(a)*length, p[1]-cos(a)*length

        def blade(p, a, length, bright):
            q = point(p, a, length)
            middle = point(p, a, length*.54)
            width = length * (u(.256, .369) if broad else u(.064, .128))
            tip = point(q, a+pi*.5, u(-.14, .14)*length)
            warm = u(-.16, .6) if broad else u(-.36, .26)
            for sign in (-1., 1.):
                cross = a + sign*pi*.5
                edge = point(middle, cross, width)
                shoulder = point(point(p, a, length*.77), cross, width*.756)
                heel = point(point(p, a, length*.27), cross, width*.681)
                draw.polygon((p, heel, edge, shoulder, tip),
                             fill=tint(bright*(1.+sign*.148), warm))
            if broad:
                draw.line((p, tip), fill=tint(bright*1.09), width=1)

        def shoot(start, angle, length, lum):
            end = point(start, angle, length)
            draw.line((start, end), fill=(118, 98, 68, 255), width=3)
            n = 7 if broad else 16
            for k in range(n):
                t = k/n
                pos = point(start, angle, t*length)
                a = angle + (-1)**k*u(.51, 1.15)*(1.-.57*t)
                blade(pos, a, u(.39, .68)*length*(1.-.31*t),
                      lum*u(.74, 1.32)*(.91+.18*t))
            blade(end, angle, .42*length, lum*1.17)

        root = 254., 497.
        direction = u(-.139, .139)
        tip = point(root, direction, 414.)
        draw.line((root, tip), fill=(113, 89, 59, 255), width=7)
        count = 14 if broad else 19+i%3
        for j in range(count):
            f = j/count
            p = point(root, direction, (16.+385.*f))
            a = direction + (-1)**j * (1.09-.38*f+u(-.166, .126))
            span = (151.+49.*sin(f*pi)-109.*f**3) * u(.78, 1.02)
            draw.line((p, point(p, a, span)), fill=tint(.68), width=5)
            for m in range(8):
                t = (m+u(.04, .8))*.125
                q = point(p, a, span*t)
                yaw = a + (-1)**m*u(.37, 1.02)*(1.-.34*t)
                length = u(51., 79.)*(1.-.28*t)*(1.-.24*f*f)
                shoot(q, yaw, length, (.805+.36*f)*u(.81, 1.11))
        shoot(tip, direction, 44., 1.27)
        draw.rectangle((0, 0, 511, 511), outline=rgb+(0,), width=6)
        page.paste(im, (512*(i % 4), 512*(i // 4)))
    return page


def _screen_maps():
    """3.2 m of faded scrim. Thread, compression folds, tide line and a lap seam."""
    w, h = 2048, 512
    rng = np.random.default_rng(253016)
    x = (np.arange(w, dtype="f")[None, :]+.5)/w
    y = (np.arange(h, dtype="f")[:, None]+.5)/h

    def field(a, b):
        return _field(rng, w, h, a, b)

    fine = field(w//3, h//3)
    drift = field(6, 3)
    fold = field(47, 2) + .61*field(131, 6) + .38*field(16, 3)
    warp = np.cos((x*451+drift*.35)*tau)
    weft = np.sin((y*116+.28*drift)*tau)
    threads = (warp+weft)*.5 + warp*weft*.57
    seam = np.exp(-(((x*2.+.5+.004*drift) % 1.-.5)/.008)**2)
    fade = np.clip(1.-y*3.2, 0., 1.)
    dirt = np.clip(y*4.8-3.76 + .09*fold, 0., 1.)
    tone = 8.*fold + 5.*drift + 4.*fine + 8.*threads - 16.*seam + 13.*fade
    rgb = np.array([67., 101., 93.], dtype="f")+tone[..., None]
    rgb += dirt[..., None]*np.array([12., -5., -12.], dtype="f")
    normal = _normal(.39*threads + .23*fine + 3.8*fold + 3.2*seam, .206)
    return _cast(rgb), _cast(normal)


def _materials(scene, root):
    m = scene["materials"]
    maps = _screen_maps()
    for key, im, srgb in ((_ATLAS, _stencils(), True), (_CLOTH, Image.fromarray(maps[0]), True),
                          (_CLOTH+"_n", Image.fromarray(maps[1]), False)):
        path = f"textures/{key}.png"
        im.save(root/path, compress_level=1)
        scene["textures"].append(dict(id=key, path=path, source="generated", srgb=srgb))
    for key, tint in ((_FIR, [1.13, 1.128, 1.072]), (_BOX, [1.18, 1.11, .964])):
        m[key] = dict(m["r09_leaf"], texture_id=_ATLAS, masked=True, two_sided=True,
                      roughness=.799, specular=.218, texture_tint_linear=tint,
                      r25_foliage=True)
    m[_CLOTH] = dict(m[verge._NET], texture_id=_CLOTH, normal_texture_id=_CLOTH+"_n",
                     base_color=[1.]*3, roughness=.893)
    m[_BRAID] = dict(m[verge._SEAM], base_color=[.079, .167, .129], roughness=.777)


def _sprig(mb, rng, p, angle, pitch, length, width, slot):
    """Short paired, folded leaf cards with a continuous outward lighting field."""
    material = _BOX if slot >= 6 else _FIR
    first = len(mb._faces_by_mat.get(verge._FAN, ()))
    verge._fan(mb, rng, p, angle, pitch, length, width, slot)
    stash = mb._faces_by_mat[verge._FAN]
    faces = stash[first:]
    del stash[first:]
    outward = cos(angle), sin(angle)
    # The complex branch has its own volume. Avoid the alternating solid black
    # and white facets produced by using a tiny folded card as a flat mirror.
    for f in faces:
        idx = f[0][2]-1
        x, y, z = mb._normals[idx]
        mb._normals[idx] = _unit((.56*outward[0]+.43*x,
                                  .56*outward[1]+.43*y, .62+.36*z))
    mb._faces_by_mat.setdefault(material, []).extend(faces)


def _tree(mb, i, s, r, z, h, radius, habit):
    """Three habits. Open pine tiers, upright cypress fans, spreading juniper."""
    rng = Random(250612+i*1297)
    u = rng.uniform
    root = (*_point(s, r), z)
    phase = u(0., tau)
    lean = u(.049, .123)*radius
    thick = .031 + h*.013
    h *= u(.967, 1.031)
    main = (0., .073, .229, .346, .551, .704, .826, .938)
    tone = (i*5+i//3) % 4
    palettes = ((0, 2, 3), (1, 4, 5), (0, 1, 4), (2, 3, 4))

    def axis(t):
        return _shift(root, phase + .43*sin(5.4*t), lean*(t+.12*sin(11.*t)), t*h)

    def bud(tip, a, size, n, elevation, level):
        for j in range(n):
            yaw = a + u(-.37, .37) + (j%3-1)*1.08
            pitch = elevation + u(-.22, .17) + (.52 if j > 2 else .0)
            l = size*u(.72, 1.19)
            slot = rng.choice(palettes[tone])
            if rng.random() < .23 + .22*level:
                slot = rng.choice((1, 3, 5) if level > .57 else (0, 2, 4))
            _sprig(mb, rng, tip, yaw, pitch, l, l*u(.72, .984), slot)

    _wood(mb, [axis(t) for t in main],
          [thick*v for v in (1.31, 1., .871, .728, .572, .347, .171, .047)],
          9, rng.random(), True)
    for j in range((2, 5, 3)[habit]):
        a = phase + j*2.3999 + u(-.57, .36)
        start = axis(u(.143, .264))
        mid = _shift(axis(.43), a, radius*u(.14, .282), 0.)
        tip = _shift(axis(u(.606, .845)), a+.13, radius*u(.31, .59), 0.)
        _wood(mb, [start, mid, tip], [thick*.54, thick*.309, .012], 5, rng.random())
        bud(tip, a, radius*u(.282, .392), 5, .974, .86)
        for f in (.283, .612):
            p = tuple(a0*(1.-f)+a1*f for a0, a1 in zip(mid, tip))
            bud(p, a, radius*u(.266, .367), 3, .53, .59)

    # Non-uniform gaps between whorls, with one open sector in each crown.
    heights = ((.29, .376, .489, .623, .706, .801, .892),
               (.128, .226, .319, .416, .496, .579, .674, .755, .824, .889),
               (.167, .237, .364, .475, .554, .692, .796, .855))
    for k, t in enumerate(heights[habit]):
        n = rng.randint(4, 6)
        sector = phase + k*2.392 + u(-.67, .46)
        for j in range(n):
            a = sector + tau*j/n + u(-.361, .299)
            if cos(a-phase-.53) > .81 and rng.random() < .56:
                continue
            base = axis(t+u(-.041, .045))
            profile = (.82+.23*sin(t*pi)-.84*t**4,
                       1.06-.581*t-.299*t**3, .76+.29*sin(t*pi)-.645*t**3)[habit]
            length = profile*radius*u(.682, .914)*(1.+.072*sin(a*4.+phase))
            rise = ((-.124, .094), (.195, .486), (.04, .274))[habit]
            joint = _shift(base, a+u(-.236, .21), .393*length, length*u(*rise))
            end = _shift(joint, a, length*.394, length*u(.017, .223))
            _wood(mb, [base, joint, end], [thick*(.389-.238*t), .016, .006],
                  4, rng.random())
            size = min(1.083, radius*.382 + .114)*u(.84, 1.09)*(1.-.258*t)
            bud(joint, a, size*1.23, 3, (.17, .77, .45)[habit], t)
            for d in (-1, 1):
                b = a + d*u(.411, .91)
                start = joint if d < 0 and rng.random() < .43 else end
                fork = _shift(start, b, length*u(.117, .245), u(-.067, .121))
                _terminal(mb, start, fork, .009)
                bud(fork, b, size, rng.randint(3, 5), (.255, .822, .439)[habit], t)
            # Off-axis tips puncture the silhouette. Avoid flat stacked fans.
            bud(end, a, size*.913, 3, u(.07, .54), t)
    bud(axis(.927), phase, .095*h, 7, 1.017, 1.)
    bud(axis(.864), phase+2., .129*h, 6, .862, .93)


def _existing_beds(root, spec, old):
    """Subtract exact crown triangles. Keep the young deciduous trees and their
    roots, stone edges, soil, straw and other groundcover at the original XYZ.
    """
    positions = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in old._verts]
    remove = Counter((key, *(positions[i-1] for i, _, _ in f))
                     for key, group in old._faces_by_mat.items() for f in group)
    mb = MeshBuilder(spec["id"])
    _retain(mb, (root/spec["obj_path"]).read_text(encoding="utf-8"), remove)
    if any(remove.values()):
        raise ValueError(f"{mb.name} could not match all evergreen components")
    return mb


def _screens(mb):
    """Continuous cloth UVs across the original folds and narrow edge binding."""
    is_pocket = mb.name == pocket._ID
    cloth = pocket._NET if is_pocket else verge._NET
    mb._faces_by_mat[_CLOTH] = mb._faces_by_mat.pop(cloth)
    mb._faces_by_mat[_BRAID] = mb._faces_by_mat.pop(verge._SEAM)
    for face in mb._faces_by_mat[_CLOTH]:
        for i, j, _ in face:
            pt = mb._verts[i-1]
            s = _along_s(pt, RJ_ORIGIN, RJ_BRG)
            top = .861 if is_pocket else .702
            mb._uvs[j-1] = s/3.2, .036 + .928*(pt[2]-.162)/(top-.162)
    # A raised stitched hem, turned down around the post at each end.
    # Reuse existing stakes by putting fasteners only on their centres.
    if not is_pocket:
        for a, b, r, high in ((25.6, 31.4, 14.536, .691), (35.6, 39.6, 14.536, .691),
                              (65.1, 72., 14.536, .691), (75.8, 80.1, 14.536, .691),
                              (27.37, 42.63, 27.565, .704), (54.37, 69.63, 29.565, .704)):
            n = round((b-a)/1.73)
            for j in range(n+1):
                x = a+j*(b-a)/n
                for z in (.221, high-.059):
                    mb.add_box(*_point(x, r-.002), z, .052, .037, .031,
                               "r15_frame", bearing_deg=RJ_BRG, bottom=True)
                mb.add_cylinder(*_point(x, r+.017), high+.045, .022, .02, .027,
                                "r15_satin", segments=7)


def _hedges(mb):
    """Expose an uneven line of broad leaves above the cold-weather screens."""
    rng = Random(258187)
    u = rng.uniform
    if mb.name == pocket._ID:
        runs = [(84.61, 95.35, 15.096, .912, .208)]
    else:
        runs = [(a+.18, b-.18, 14.963, .333, .521) for a, b in
                ((25.6, 31.4), (35.6, 39.6), (65.1, 72.), (75.8, 80.1))]
        for x, r in ((35., 29.), (62., 31.)):
            for i in (-1, 1):
                runs.append((x-7.13, x+7.13, r+i*.61, .696, .314))
    for a, b, r, z, height in runs:
        n = round((b-a)*4.94)
        for i in range(n):
            x = a+(b-a)*(i+u(.13, .9))/n
            root = (*_point(x, r+u(-.126, .126)), z)
            direction = u(0., tau)
            h = height*(.962+.128*sin(x*1.83)+.089*sin(7.07*x))*u(.886, 1.132)
            p = _shift(root, direction, u(.018, .086), h*.56)
            _wood(mb, [root, p], [.012, .005], 3, rng.random())
            for j in range(4):
                yaw = direction+1.67*j+u(-.4, .31)
                scale = max(.207, h*.675)*u(.82, 1.21)
                _sprig(mb, rng, p, yaw, u(.34, 1.393), scale, .86*scale, 6+rng.randrange(2))


def _build(root, spec):
    old = MeshBuilder()
    if spec["id"] == pocket._ID:
        roots = []
        for i, (s, r, h, w, lean, habit) in enumerate(_ROOTS):
            pocket._juniper(old, Random(22731+i), (*_point(s, r), .298), h, w, lean)
            roots.append((s, r, .298, h, w, habit))
        old._faces_by_mat[pocket._PINE] = old._faces_by_mat.pop(verge._FAN)
        mb = _existing_beds(root, spec, old)
        mb._faces_by_mat[_BOX] = mb._faces_by_mat.pop(pocket._MOSS)
        start = 200
    else:
        _, roots = verge._selection()
        for i, record in enumerate(roots):
            verge._tree(old, i, *record)
        mb = _existing_beds(root, spec, old)
        mb._faces_by_mat[_BOX] = mb._faces_by_mat.pop(verge._FAN)
        start = 100
    _screens(mb)
    _hedges(mb)
    for i, record in enumerate(roots):
        _tree(mb, start+i, *record)
    mb._faces_by_mat.pop(verge._FAN, None)
    share_smooth_vertices(mb)
    return mb


def finish_evergreen(scene, folder):
    """Rebind just the two garden meshes after R24. Leave all other actors alone."""
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _FIR in specs[pocket._ID]["materials"]:
        return
    _materials(scene, root)
    for key in (verge._ID, pocket._ID):
        mb = _build(root, specs[key])
        missing = set(mb.materials_used) - scene["materials"].keys()
        if missing:
            raise ValueError(f"Missing winter garden materials {missing}")
        path = f"meshes/{key}_r25.obj"
        mb.export_obj(root/path)
        specs[key].update(obj_path=path, materials=mb.materials_used)
        # Keep the alpha silhouettes and the imported spray normals at distance.
        if key in scene.get("nanite_meshes", ()):
            scene["nanite_meshes"].remove(key)
        for field in ("r25_meshes", "r09_import_normals"):
            ids = scene.setdefault(field, [])
            if key not in ids:
                ids.append(key)
