"""A1 rail viaduct. Material pass and replacement storm-water goods.

The R20 track, curved box, supports and clearance stay in their original ENU
frame. Weathering and fittings are procedural scenic estimates. No photographic
pixels, signs or survey claims are included in the generated content.
"""
from __future__ import annotations

from collections import Counter
from math import cos, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r05_forecourt as yard
from . import a1_r15_rail as rail
from .a1_r06_surfaces import _cast, _field, _normal
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_mall import _retain
from .a1_r17_portal import _local


BRIDGE = "yizhuang_viaduct"
STREET = "beijing_street_life"
DRAIN = "R24_GirderDrain"
PIPE, SOCKET = "r24_limestone_pipe", "r24_socket"
CLIP, METAL, GASKET = "r15_frame", "r15_satin", "r05_rubber"
WEB, SOFFIT, PARAPET, PIER = "r24_web", "r24_soffit", "r24_cream", "r24_pier"
SUPPORT = -96.
MIXES = {rail.WEB: WEB, rail.BOTTOM: SOFFIT, rail.CREAM: PARAPET, rail.PIER: PIER}


def _old_drains(bridge):
    """Identify pipe solids in the original generators, never crop a scene.

    R05's pipes are in street_life. Its three electrical enclosures share the
    same material. R15 owns only the collars, hangers and small drain footings.
    """
    ref = MeshBuilder()
    if bridge:
        rail._pier(ref, SUPPORT)
    else:
        yard._power(ref, r07=True)
    points = _local(ref)
    points[:, 0] -= SUPPORT
    pos = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in ref._verts]
    remove = Counter()
    for key, faces in ref._faces_by_mat.items():
        v = points[np.asarray(faces)[:, :, 0] - 1]
        if bridge:
            keep = (np.abs(v[:, :, 0]) > 1.18).all(axis=1)
        else:
            keep = (np.abs(np.abs(v[:, :, 0]) - 1.35) < .5).all(axis=1)
            keep &= ((v[:, :, 2] > 5.9) | (np.abs(v[:, :, 1]) < .523)).all(axis=1)
        for face, match in zip(faces, keep):
            if match:
                remove[(key, *(pos[i - 1] for i, _, _ in face))] += 1
    if sum(remove.values()) != (768 if bridge else 2040):
        raise ValueError("Unexpected A1 drain reference topology")
    return remove


def _without_drains(root, spec):
    remove = _old_drains(spec["id"] == BRIDGE)
    mb = MeshBuilder(spec["id"])
    src = (root / spec["obj_path"]).read_text(encoding="utf-8")
    _retain(mb, src, remove)
    if sum(remove.values()):
        raise ValueError(f"{mb.name} has {sum(remove.values())} unmatched A1 drain triangles")
    if set(mb.materials_used) != set(spec["materials"]):
        raise ValueError(f"{mb.name} unexpected change to material slots")
    return mb


def _map_bridge(mb, offset):
    """Map web stains to each span's bearings; centre the pier wash on its pipe."""
    points = _local(mb)
    anchors = sorted(v for _, _, piers in rail._SPANS for v in piers)
    cuts = sorted([-290., *anchors, offset - 57.5, offset + 57.5, 210.])
    used = set()
    for key in (rail.WEB, rail.BOTTOM, rail.PIER):
        for face in mb._faces_by_mat[key]:
            if key == rail.WEB and all(points[i-1, 2] == 7.9 for i, _, _ in face):
                continue
            for idx, uv, _ in face:
                if uv in used:
                    continue
                used.add(uv)
                u, _, _ = points[idx - 1]
                s, t = mb._uvs[uv - 1]
                if key == rail.PIER:
                    pier = min(anchors, key=lambda p: abs(p - u))
                    s -= (pier % 13) / 17.
                else:
                    k = max(1, min(len(cuts)-1, int(np.searchsorted(cuts, u))))
                    a, b = cuts[k-1], cuts[k]
                    s = (u - a) / (b - a)
                mb._uvs[uv - 1] = (s, t)
    # The 70 mm bands already built into the box are elastomer joints. Keep
    # their original vertices and leave the ballast and all bearing pads alone.
    faces = mb._faces_by_mat[rail.GREY]
    pts = points[np.asarray(faces)[:, :, 0] - 1]
    zone = (pts[:, :, 2] >= 6.399) & (pts[:, :, 2] <= 7.901) & (np.abs(pts[:, :, 1]) < 5.)
    match = np.zeros(len(faces), dtype=bool)
    for pier in anchors:
        match |= (zone & (np.abs(pts[:, :, 0] - pier) < .036)).all(axis=1)
    mb._faces_by_mat[rail.GREY] = [f for f, hit in zip(faces, match) if not hit]
    mb._faces_by_mat[GASKET].extend(f for f, hit in zip(faces, match) if hit)
    mb._faces_by_mat = {MIXES.get(k, k): v for k, v in mb._faces_by_mat.items()}


def _finish(key):
    """Weathering in casting coordinates. y is measured downwards in the image."""
    seed, w, h, tone = {
        WEB: (3217, 4096, 256, 169.), SOFFIT: (3218, 4096, 512, 157.),
        PARAPET: (3219, 4096, 256, 207.), PIER: (3220, 1024, 1024, 180.),
    }[key]
    rng = np.random.default_rng(seed)
    x = (np.arange(w, dtype="f")[None, :] + .5) / w
    y = (np.arange(h, dtype="f")[:, None] + .5) / h

    def field(nx, ny):
        return _field(rng, w, h, nx, ny)

    def seam(t, width):
        return np.exp(-(((t + .5) % 1. - .5) / width)**2)

    def peak(v, width):
        return np.exp(-((v / width)**2))

    fine = rng.standard_normal((h, w), dtype="f")
    grit, pore = field(w//3, h//3), field(w//6, h//6)
    broad = field(13 if key != PIER else 5, 5)
    cloud = field(69 if key != PIER else 13, 9)
    scars = np.clip((pore - 1.44) * 3.1, 0., 1.)
    value = tone + 4.2*fine + 4.9*grit + 6.7*broad + 3.5*cloud - 22.*scars
    u = x * {WEB: 12, SOFFIT: 12, PARAPET: 8, PIER: 6}[key]
    join = seam(u + .0019*pore, .005)
    run = np.clip(.54*field(w//7, 3) + .58*field(w//28, 4) + .23*grit, 0., 1.8)
    end = np.minimum(x, 1. - x)
    wick = np.exp(-y / np.maximum(.049, .345 + .23*field(w//60, 3)))
    water = (11. + 16.*run)*wick + 8.*run*seam(u, .069)
    bloom = np.clip(field(w//16, 3) - 1.1, 0., 2.)
    if key == SOFFIT:
        # On the belly, patches and wash follow the slope from each bearing.
        # The overhang undersides use the same sheet on either side of centre.
        edge = np.minimum(y, 1. - y)
        join += .76*seam(y*3. + .003*grit, .006)
        water = (24. + 13.*run)*peak(edge, .085) + (33. + 9.*cloud)*peak(end, .057)
        water += 12.*np.clip(field(7, 41) - .49, 0., 1.55)
        value += 6.*field(31, 3) + 8.*np.clip(cloud - .6, 0., 1.6)
        value -= 19.*seam(u*2. - .19, .017)*seam(y*6. - .45, .034)
    elif key == WEB:
        # Broad soot around the collector. Narrow lime trails below weep holes.
        water += (21. + 17.*run)*peak(end - .04, .035)
        water += 19.*peak(1. - y, .084) + (22. + 14.*run)*peak(y - .238, .131)
        value += 36.*bloom*peak(y - .493, .315)
        value -= 46.*seam(u*2. + .31, .017)*peak(y - .471, .016)
        value += 6.*field(18, 22) + 3.4*field(6, 70)
    elif key == PARAPET:
        reveal = (1. - y)*1.73 + 7.72
        water *= .67
        for z in (8.145, 8.545, 8.945):
            water += 32.*peak(reveal-z, .041) + 7.*run*peak(reveal-z+.091, .065)
        water += 22.*peak(y-.954, .082) + 13.*seam(u, .027)
        value += 6.*field(23, 4) + 7.*bloom
    else:
        # Lower splashes and an irregular, faded diagonal warning band.
        z = .32 + (1. - y - .015)*5.762/.97
        join += .68*seam(z/1.18 + .0015*grit, .01)
        water += (40. + 11.*run)*np.exp(-np.maximum(0., z-.32)*1.62)
        water += (14. + 22.*run)*peak(x-.5, .059) + 19.*peak(z-5.93, .24)
        value += 17.*bloom*peak(z-3.26, 2.27)
        value -= 34.*seam(u*2.-.34, .018)*seam(z/1.18-.39, .019)
        value += 4.*field(75, 5)
    value -= 48.*join + water
    value += 8.*seam(u-.009, .006)
    height = .37*fine + .44*grit - 1.3*scars - 3.5*join + .7*pore
    offset = (5., 2., -4.) if key == PARAPET else (1., 1., 0.)
    rgb = value[..., None] + np.asarray(offset, dtype="f")
    if key == PIER:
        edge = np.clip((1.37-z + .017*cloud + .006*grit)*50., 0., 1.)
        paint = edge * np.clip(.896 + .148*cloud + .094*grit - .25*scars, 0., 1.)
        warn = np.where(((x*12. + z*1.53 + .003*pore) % 1. < .5)[..., None],
                        np.array([190., 159., 81.], dtype="f"),
                        np.array([57., 61., 61.], dtype="f"))
        rgb += (warn + (value - 157.)[..., None]*.56 - rgb)*paint[..., None]
    rough = 204. + 7.*grit + 3.*fine - .76*water + 8.*join
    return rgb, _normal(height, .15), np.repeat(rough[..., None], 3, axis=2)


def _materials(scene, root):
    mats = scene["materials"]
    for src, key in MIXES.items():
        mat = mats[key] = dict(mats[src])
        for slot, suffix, data in zip(("texture_id", "normal_texture_id", "roughness_texture_id"),
                                      ("rgb", "nrm", "rough"), _finish(key)):
            name = key + "_" + suffix
            path = f"textures/{name}.png"
            Image.fromarray(_cast(data)).save(root / path, compress_level=1)
            mat[slot] = name
            scene["textures"].append(dict(id=name, path=path, source="generated", srgb=suffix=="rgb"))
    mats[PIPE] = dict(mats["concrete_dark"], base_color=[.658, .642, .59],
                      roughness=.526, specular=.353)
    mats[SOCKET] = dict(mats[PIPE], base_color=[.48, .466, .423], roughness=.435)


def _run(mb, path, radius, mat=PIPE, bend=.0, sides=14):
    """Sweep a closed circular section through tangent elbow transitions."""
    p = np.array([rail._pt(*v) for v in path])
    line = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        back, ahead = a-b, c-b
        l, r = np.linalg.norm(back), np.linalg.norm(ahead)
        cut = min(bend, .48*l, .48*r)
        lo, hi = b + back*(cut/l), b + ahead*(cut/r)
        for t in np.linspace(0., 1., 8):
            line.append((1.-t)**2*lo + 2.*(1.-t)*t*b + t*t*hi)
    line.append(p[-1])
    direction = np.diff(line, axis=0)
    direction /= np.linalg.norm(direction, axis=1, keepdims=True)
    tangent = np.vstack((direction[:1], direction[:-1]+direction[1:], direction[-1:]))
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    axis = np.eye(3)[np.argmin(np.abs(tangent[0]))]
    rings = []
    for pt, n in zip(line, tangent):
        axis = axis-n*np.dot(axis, n)
        axis /= np.linalg.norm(axis)
        across = np.cross(n, axis)
        rings.append([tuple(pt + radius*(cos(a)*axis + sin(a)*across))
                      for a in (j*tau/sides for j in range(sides))])
    mb.add_loft(rings, mat, cap_start=True, cap_end=True)


def _downpipe(mb, sign):
    """One T head and downpipe on each end face of the north pier."""
    x = SUPPORT + sign*1.29
    box = rail._box
    for side in (-1., 1.):
        def pt(r, z):
            return x, side*r, z

        # The small return at the box corner is visible against the daylight.
        outline = [(4.44, 7.632), (4.44, 7.389), (3.12, 7.26),
                   (3.12, 6.536), (2.803, 6.536), (2.803, 6.131),
                   (2.493, 6.131), (.045, 6.083)]
        _run(mb, [pt(*v) for v in outline], .055, bend=.142)
        for z, h, r, key in ((7.527, .087, .119, SOCKET),
                             (7.507, .022, .094, CLIP), (7.481, .03, .075, PIPE)):
            mb.add_cylinder(*rail._xy(x, side*4.44), z, r, r, h, key, segments=18)
        box(mb, x, side*4.44, 7.569, .352, .305, .046, METAL)
        for r, z, height in ((3.12, 7.036, .081), (3.12, 6.701, .066), (2.803, 6.349, .071)):
            _run(mb, [pt(r, z), pt(r, z+height)], .068, SOCKET)
            _run(mb, [pt(r, z+.011), pt(r, z+.023)], .069, METAL)
        # Adjustable steel straps and drop rods on the underside of the beam.
        for r in (.741, 2.065):
            z = 6.083 + (r - .045)*.048/2.448
            _run(mb, [pt(r-.035, z-.001), pt(r+.035, z+.001)], .068, CLIP)
            box(mb, x, side*r, 6.365, .207, .15, .043, METAL)
            for delta in (-.072, .072):
                box(mb, x+delta, side*r, z-.029, .018, .041, 6.408-z, CLIP)
            box(mb, x, side*r, z-.071, .162, .043, .021, METAL)
        # Flat anchor clip behind the vertical branch, terminating in the web.
        box(mb, x, side*2.875, 6.934, .06, .494, .04, CLIP)
        _run(mb, [pt(3.12, 6.919), pt(3.12, 6.988)], .063, METAL)

    box(mb, x, 0., 5.976, .243, .296, .212, SOCKET)
    box(mb, x, 0., 6.137, .254, .316, .027, METAL)
    box(mb, x, 0., 6.02, .252, .284, .077, PIPE)
    # Offset the lower boot away from the exposed concrete shaft and land it
    # entirely between the two original grate positions.
    xf = SUPPORT + sign*1.36
    _run(mb, [(x, 0., 6.038), (x, 0., 1.568), (xf, 0., 1.354), (xf, 0., .29)],
         .073, bend=.122, sides=18)
    for z in (.739, 1.922, 3.45, 4.887, 5.801):
        xc = xf if z < 1.4 else x
        _run(mb, [(xc, 0., z), (xc, 0., z+.075)], .087, SOCKET, sides=18)
        _run(mb, [(xc, 0., z+.021), (xc, 0., z+.055)], .09, METAL, sides=18)
        span = abs(xc-SUPPORT) - .918
        box(mb, xc - sign*.5*span, 0., z+.021, span, .056, .036, CLIP)
        box(mb, xc, 0., z+.024, .067, .234, .026, CLIP)
        for y in (-.101, .101):
            mb.add_cylinder(*rail._xy(xc, y), z+.047, .013, .013, .011, METAL, segments=6)
    for z, height, r, key in ((.166, .268, .114, CLIP), (.404, .047, .122, METAL),
                               (.444, .316, .086, PIPE), (1.22, .112, .089, SOCKET),
                               (1.569, .097, .089, PIPE), (5.91, .113, .096, METAL)):
        xc = xf if z < 1.4 else x
        mb.add_cylinder(*rail._xy(xc, 0.), z, r, r, height, key, segments=18)
    box(mb, xf, 0., -.096, .294, .305, .268, rail.GREY)
    box(mb, xf, 0., .17, .27, .277, .024, METAL)


def _joint(mb, u):
    """External flexible cover, folded edges and clamp plates at the bearings."""
    box = rail._box
    for side in (-1, 1):
        # Stop each band at the acoustic reveals, retaining their recess.
        for z0, z1 in ((7.791, 8.099), (8.194, 8.499), (8.594, 8.899), (8.994, 9.364)):
            box(mb, u, side*5.176, z0, .076, .025, z1-z0, GASKET)
            for edge in (-1, 1):
                box(mb, u+edge*.053, side*5.178, z0, .037, .031, z1-z0, SOCKET)
        box(mb, u, side*4.93, 9.414, .178, .45, .037, METAL)
        box(mb, u, side*5.152, 9.346, .178, .045, .098, CLIP)
        box(mb, u, side*4.921, 7.61, .134, .226, .148, GASKET)
        # The wedge under the flange follows the original two changes in slope.
        # Cover strips are outside the rubber joint, not coplanar overlays.
        for edge in (-1., 1.):
            a = u + .049*edge
            _run(mb, [(a, side*r, z) for r, z in
                      ((2.174, 6.398), (2.329, 6.414), (2.432, 6.482),
                       (2.491, 6.581), (2.933, 7.389), (3.041, 7.458),
                       (3.144, 7.478), (4.903, 7.621))], .018, CLIP, .046, 8)
    for edge in (-1, 1):
        box(mb, u + edge*.05, 0., 6.381, .036, 4.41, .024, CLIP)


def _hardware():
    mb = MeshBuilder(DRAIN)
    for sign in (-1., 1.):
        _downpipe(mb, sign)
    for u in (-180., -148.5, SUPPORT, 82., 112.):
        _joint(mb, u)
    _smooth(mb)
    share_smooth_vertices(mb)
    return mb


def finish_girder(scene, folder):
    """Call after the R24 parking pass. Preserve all earlier OBJ and material files."""
    specs = {s["id"]: s for s in scene["custom_meshes"]}
    if DRAIN in specs:
        return
    root = Path(folder)
    street = _without_drains(root, specs[STREET])
    bridge = _without_drains(root, specs[BRIDGE])
    _map_bridge(bridge, scene["r20_station"]["offset_u_m"])
    drain = _hardware()
    _materials(scene, root)
    for mb in (street, bridge, drain):
        unknown = set(mb.materials_used) - scene["materials"].keys()
        if unknown:
            raise ValueError(f"{mb.name} missing materials {unknown}")
        rel = f"meshes/{mb.name}_r24_girder.obj"
        mb.export_obj(root / rel)
        if mb is drain:
            scene["custom_meshes"].append(dict(id=DRAIN, obj_path=rel,
                category="prop", materials=mb.materials_used, source="generated"))
            template = next(p for p in scene["props"] if p.get("mesh_id") == STREET)
            scene["props"].append(dict(template, id=DRAIN, mesh_id=DRAIN,
                tags=["viaduct", "drainage"], material_overrides={}, cast_shadow=True))
            scene.setdefault("r09_import_normals", []).append(DRAIN)
        else:
            specs[mb.name].update(obj_path=rel, materials=mb.materials_used)
        ids = scene.setdefault("r24_meshes", [])
        if mb.name not in ids:
            ids.append(mb.name)
