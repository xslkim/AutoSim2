"""Dry-weather asphalt and worn thermoplastic paint around Rongjing / Hongda.

S07–09 and S11 inform the relative polish and colour of the different lanes.
The repair locations are scenic estimates. All maps are generated from numbers.
"""
from __future__ import annotations

from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from .a1_r06_surfaces import _cast, _field, _normal
from .a1_r10_hongda import ORIGIN, cross
from .roads_streetscape import (
    HD_BRG, INT_HONGDA_S, RJ_BRG, RJ_ORIGIN, _along_s, _line_point,
    _signed_right_offset,
)


# A single repeat spans the entire approach visible from each hero camera.
# Hongda uses a normalized lateral coordinate through its tapered section.
_RJ = "r11_rongjing_asphalt"
_HD = "r11_hongda_asphalt"
_PAINT = "r11_worn_paint"
_DOMAIN = {_RJ: (-9., 224., 14.), _HD: (-122., 272., 10.)}
_COVERS = ((-101.3, -5.04), (-66.1, 2.56), (-31.7, -1.35),
           (43.75, 5.46), (79.4, -2.33), (121.31, 4.84))


def _remap(mb, source, choose):
    """Keep geometry, triangle winding and lane boundaries exactly as authored."""
    keep = []
    for face in mb._faces_by_mat.get(source, ()):
        vertices = [mb._verts[i-1] for i, _, _ in face]
        z = vertices[0][2]
        if any(abs(p[2]-z) > 1.e-6 for p in vertices) or mb._normals[face[0][2]-1][2] < .99:
            keep.append(face)
            continue
        target = choose(vertices, z)
        if target is None:
            keep.append(face)
            continue
        key, uvs = target
        for (_, tex, _), uv in zip(face, uvs):
            mb._uvs[tex-1] = uv
        mb._faces_by_mat.setdefault(key, []).append(face)
    if keep:
        mb._faces_by_mat[source] = keep
    else:
        mb._faces_by_mat.pop(source, None)


def _road_uv(points, z):
    if abs(z-.018) < .0001:
        key, origin, angle = _RJ, RJ_ORIGIN, RJ_BRG
    elif abs(z-.015) < .0001:
        key, origin, angle = _HD, ORIGIN, HD_BRG
    else:
        return None
    start, length, half = _DOMAIN[key]
    uv = []
    for p in points:
        s = _along_s(p, origin, angle)
        d = _signed_right_offset(p, origin, angle)
        center, width = cross(s) if key == _HD else (0., half)
        # Reject the small fillet aprons and the other north/south arterial.
        if abs(abs(d-center)-width) > .005:
            return None
        uv.append(((s-start)/length, .5-.5*(d-center)/width))
    return key, uv


def _paint_uv(points, z):
    if not .0185 < z < .028:
        return None
    # Use district coordinates even for adjacent zebra stripes, avoiding the
    # same chip at the beginning of every dash. Stop bars wear through faster.
    sr = [(_along_s(p, RJ_ORIGIN, RJ_BRG), _signed_right_offset(p, RJ_ORIGIN, RJ_BRG))
          for p in points]
    if all(abs(abs(s-INT_HONGDA_S)-15.6) < .24 for s, _ in sr):
        uv = [(.24+(abs(s-INT_HONGDA_S)-15.6)*.21, (abs(r)-3.28)/2.85) for s, r in sr]
    elif all(abs(abs(_along_s(p, ORIGIN, HD_BRG))-19.6) < .21 for p in points):
        uv = [(.21+(abs(_along_s(p, ORIGIN, HD_BRG))-19.6)*.20,
               (abs(_signed_right_offset(p, ORIGIN, HD_BRG))-1.85)/3.7) for p in points]
    else:
        uv = [(s/9.7+r*.013, .5-r/5.3+s*.017) for s, r in sr]
    return _PAINT, uv


def add_wear(mb):
    """Run once on the road mesh, after R06 drains, dry leaves and covers."""
    _remap(mb, "asphalt_road", _road_uv)
    _remap(mb, "road_marking_white", _paint_uv)

    # Hongda only. Rongjing already has the R06 castings and curb grates.
    for i, (t, lateral) in enumerate(_COVERS):
        c, half = cross(t)
        p = _line_point(ORIGIN, HD_BRG, t, c+half*lateral/10.)
        angle = HD_BRG + (14., -34., 55., 6., 61., -11.)[i]
        for k, (rad, mat) in enumerate(((.416, "concrete_dark"), (.375, "r05_rubber"),
                                        (.348, "metal_dark"), (.318, "asphalt_dark"),
                                        (.284, "metal_dark"))):
            mb.add_cylinder(*p, .015+k*.0018, rad, rad, .0018, mat, segments=32)
        for side in (-1, 1):
            mb.add_box(*_line_point(p, angle, side*.268), .024, .032, .075, .0025,
                       "r05_rubber", bearing_deg=angle)
            for j in range(-3, 4):
                span = .205-.009*j*j
                mb.add_box(*_line_point(p, angle, side*.097, j*.052), .024,
                           span, .014, .004, "asphalt_dark", bearing_deg=angle+side*26.)

    # Install a few low trapezoidal reflectors midway between 4.5 m dashes.
    for side, distance, subset in (
        (1, 4.70, (10, 11, 12, 15, 16, 18, 19, 20, 21)),
        (1, 7.55, (12, 13, 14, 15, 18, 19, 21)),
        (-1, 4.70, (8, 10, 11, 12, 15, 16, 18, 19)),
        (-1, 7.55, (9, 10, 11, 15, 16, 17, 20)),
    ):
        first = -103.8 if side > 0 else -85.8
        for j in subset:
            s = first+j*10.5+7.5
            if s > 132.:
                continue
            p = _line_point(RJ_ORIGIN, RJ_BRG, s, side*distance)
            rings = [[(*_line_point(p, RJ_BRG, dx, dy), h)
                      for dx, dy in ((-a, b), (a, b), (a, -b), (-a, -b))]
                     for a, b, h in ((.056, .058, .018), (.038, .047, .034))]
            mb.add_loft(rings, "concrete_medium", cap_end=True)
            for direction in (-1, 1):
                mb.add_box(*_line_point(p, RJ_BRG, direction*.048), .023, .012,
                           .073, .008, "guardrail_white", bearing_deg=RJ_BRG)


def _repairs(key, w, h):
    """Mill cuts, utility reinstatement and a few branching sealed cracks."""
    image = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(image)
    start, span, half = _DOMAIN[key]
    rng = Random(11658 if key == _RJ else 11570)

    def px(s, r):
        return round((s-start)*w/span), round((r+half)*h/(2*half))

    # Length, lateral position and roughness vary by repair date. Narrow
    # utility cuts cross tracks, older patches follow the milling machine.
    if key == _RJ:
        cuts = [(12.6,-5.56,3.6,.84), (26.7,7.23,.33,5.52), (38.6,-9.88,5.8,.48),
                (71.3,3.44,2.87,1.24), (87.4,-3.11,1.54,1.04),
                (104.6,12.21,4.2,.52), (118.2,-6.56,.39,5.72),
                (136.9,8.23,2.4,1.32), (166.43,1.51,.38,8.23),
                (176.34,-2.96,3.8,1.24), (198.2,-7.6,1.96,.64)]
    else:
        cuts = [(-94.8,6.97,8.3,.47), (-86.3,-3.34,2.8,.82),
                (-54.3,2.26,.43,6.71), (-29.9,-5.87,3.24,1.92),
                (26.4,-3.84,.31,5.84), (58.9,4.83,4.16,.82),
                (90.7,-1.79,1.83,1.29), (133.8,6.74,5.11,.37)]
    for s, r, length, width in cuts:
        corner = rng.uniform(-.11, .11)
        points = [px(s+length*x+y*corner+rng.uniform(-.04,.04), r+y*width+.05*x)
                  for x,y in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
        draw.polygon(points, fill=rng.randrange(48, 129), outline=194)
    for _ in range(51 if key == _RJ else 34):
        s, r = rng.uniform(start+1., start+span-5.), rng.uniform(-half+.85, half-.85)
        points = [px(s, r)]
        slope = rng.uniform(-.026, .026)
        for _ in range(rng.randrange(7, 28)):
            s += rng.uniform(.045, .145)
            r += slope+rng.uniform(-.054, .054)
            points.append(px(s, r))
        draw.line(points, fill=rng.randrange(86, 181), width=1)
    return np.asarray(image, dtype="f")/194.


def _asphalt_maps(key, r13=False):
    """Two independent lane-aligned fields, baked once per build in ENU metres."""
    main = key == _RJ
    w, h = 4096, 1024 if main else 512
    start, span, half = _DOMAIN[key]
    rng = np.random.default_rng(11717 if main else 11832)

    def field(nx, ny):
        return _field(rng, w, h, nx, ny)

    x = (np.arange(w, dtype="f")[None, :]+.5)*span/w+start
    y = (np.arange(h, dtype="f")[:, None]+.5)*(2*half)/h-half
    stone = rng.standard_normal((h, w), dtype="f")
    grain = field(1500, h//2)
    slow = field(22, 6)
    drift = .047*field(15, 5)+.028*field(44, 11)
    # S07/08: broad, slightly polished paths on dry aggregate. The streaks
    # fade towards the centre of the junction where the movements overlap.
    tracks = np.zeros_like(stone)
    centres = (3.28, 6.13, 8.98) if main else (1.85, 5.53)
    for side in (-1., 1.):
        for axis in centres:
            for offset in (-.79, .79):
                d = y-side*axis-offset-drift
                tracks += (.68*np.exp(-(d/.34)**2)+.32*np.exp(-(d/.69)**2))
    cross_axis = INT_HONGDA_S if main else 0.
    tracks *= (.98-.59*np.exp(-((x-cross_axis)/9.)**2))*np.clip(.91+.15*slow, .44, 1.19)
    lane = np.abs(y-drift)
    edge = np.exp(-((lane-half+.24)/.49)**2)
    if not main:
        # S11: darker repaired edge just inside the cycle margin.
        edge += .85*np.exp(-((lane-7.04)/.16)**2)
    rubber = np.zeros_like(tracks)
    for side in (-1., 1.):
        stop = cross_axis-side*(15.6 if main else 19.6)
        for axis in centres:
            length = rng.uniform(4., 10.)
            fade = np.exp(-((x-stop+side*length*.6)/length)**2)
            rubber += fade*np.exp(-((y-side*axis)/1.21)**4)
    film = np.zeros_like(stone)
    if main:
        # The shelter at s=46 faces a separated cycle track. Keep the deposit
        # in the outer motor lane, and do not create an unobserved bus bay.
        for pos, off, a, b in ((45.26,8.95,3.4,.49), (49.5,9.25,1.35,.34),
                               (44.1,9.33,.86,.24), (145.9,6.2,1.38,.39)):
            film += np.exp(-((x-pos)/a)**2-((y-off)/b)**2)
        film *= np.clip(.74+.31*field(201, 76), 0., 1.)
    patch = _repairs(key, w, h)
    noise = 9.3*stone+8.9*grain+3.7*slow+3.8*field(158, 48)+2.5*field(25, 189)
    value = (80.5+noise-8.2*tracks-3.8*rubber-6.1*edge-10.8*film-16.5*patch)
    rough = (187.+8.*grain+6.*slow-29.*tracks-8.*rubber-29.*film-18.*patch)
    height = .72*stone+.41*grain-.42*patch
    if r13:
        # The 4096-wide field represents a long road. Individual samples cover
        # several cm. At that scale only broad patches and tyre deposits should
        # survive, while the roughness field carries the aggregate sparkle.
        shift = field(41, 19)
        noise = 2.55*stone+2.65*grain+2.87*slow+1.61*field(158,48)+1.85*field(25,189)
        value = (77.+noise-6.15*tracks-4.3*rubber-9.*edge-14.*film-19.*patch)
        rough = 166.+6.*grain+5.*shift-29.*tracks-6.*rubber-28.*film-16.*patch
        height = .23*stone+.105*grain-.37*patch
    return (np.clip(value, 44., 128.)[..., None]+np.array([1., 1., 2.], dtype="f"),
            _normal(height, .133), np.clip(rough, 106., 224.))


def _paint_maps():
    """Worn paint keeps its original outline, with exposed aggregate in flecks."""
    rng = np.random.default_rng(11412)
    grain = rng.standard_normal((512, 1024), dtype="f")
    pits = _field(rng, 1024, 512, 306, 143)
    stain = _field(rng, 1024, 512, 11, 8)
    # The stop bars sample this strip of the atlas across each pair of tyre
    # paths. Other markings use the whole field in world coordinates.
    u = np.arange(1024, dtype="f")[None, :]/1024.
    v = np.arange(512, dtype="f")[:, None]/512.
    wear = np.exp(-((u-.225)/.061)**4)*np.exp(-((np.abs(v-.5)-.242)/.087)**2)
    missing = np.clip((pits+.47*grain+.48*stain-1.23+.84*wear)*2.85, 0., 1.)
    base = 181.+grain*10.-stain*7.-missing*91.-wear*17.
    return (base[..., None]+np.array([4., 1., -6.], dtype="f"),
            _normal(grain*.25-missing, .145), 158.+missing*36.+grain*7.)


def finish_pavement(scene, folder, r13=False):
    """Register these three materials before R06 enumerates opaque mesh slots."""
    folder = Path(folder)
    (folder/"textures").mkdir(exist_ok=True)
    mats, textures = scene["materials"], scene["textures"]
    for name in (_RJ, _HD, _PAINT):
        source = "road_marking_white" if name == _PAINT else "asphalt_road"
        mat = mats[name] = dict(mats[source], uv_scale=[1., 1.],
                                texture_tint_linear=[1., 1., 1.], source="generated")
        arrays = _paint_maps() if name == _PAINT else _asphalt_maps(name,r13)
        for suffix, field, pixels in zip(("base", "nrm", "rough"),
                                         ("texture_id", "normal_texture_id", "roughness_texture_id"),
                                         arrays):
            key = (name.replace("r11_","r13_") if r13 else name)+"_"+suffix
            rel = "textures/"+key+".png"
            Image.fromarray(_cast(pixels)).convert("RGB").save(folder/rel, compress_level=1)
            textures[:] = [t for t in textures if t["id"] != key]
            textures.append(dict(id=key, path=rel, source="generated", srgb=field == "texture_id"))
            mat[field] = key
