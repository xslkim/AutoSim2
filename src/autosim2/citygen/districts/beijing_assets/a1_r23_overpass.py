"""Rongjing East Street footbridge. Local s increases NE, r towards A1.

The S01..S07 views constrain the silhouette and cladding. Lift equipment,
panel sizes and service details are visual estimates. Keep the rail viaduct,
the surrounding streets, the existing stair treads and garden untouched.
"""
from __future__ import annotations

from collections import Counter
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.texture_gen import load_cjk_font
from .a1_r05_bridge import add_a1_r05_bridge
from .a1_r06_greenery import _point
from .a1_r09_environment import share_smooth_vertices
from .a1_r13_mall import _retain
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, bearing_right_en
from .street_life import _add_tube_3d


_STREET = "beijing_street_furniture"
_BRIDGE = "R23_Overpass"
_WINDOWS = "R23_LiftGlass"
_SIGN = "r23_lift_sign"
_GLASS = "r23_shaft_glass"
_ALLOY = "r23_weathered_alloy"
_MESH = "r23_pier_mesh"
_FOLD = "r23_soffit"
_RUST = "r23_guard_end"
_PLATE = "r15_frame"
_BRUSH = "r15_satin"
_LIGHT = "r22_hans_aluminium"
_LINER = "r17_seal"
_TRIM = "r17_bright"
_CAST = "r15_rail_pier"
_STONE = "r15_grey_band"
_LAMP = "r09_mall_line"
_DECK = 6.208
_GROUND = .16
_LIFT = 102.03
_TOE = 84.94
_RISE = .168


def _p(s, r, z):
    return (*_point(s, r), z)


def _box(mb, s, r, z, length, width, h, mat, bottom=False):
    mb.add_box(*_point(s, r), z, length, width, h, mat, bearing_deg=RJ_BRG,
               bottom=bottom, uv_scale_m=1.86)


def _pipe(mb, p, q, radius, mat=_LIGHT, sides=10):
    _add_tube_3d(mb, _p(*p), _p(*q), radius, mat, sides=sides)


def _rake(mb, s, r, z, run, rise, width, h, mat):
    rings = [[_p(x, r+dr, height+dz) for dr, dz in
              ((width/2, 0.), (-width/2, 0.), (-width/2, h), (width/2, h))]
             for x, height in ((s, z), (s+run, z+rise))]
    mb.add_loft(rings, mat, cap_start=True, cap_end=True, uv_scale_m=1.86)


def _street(spec, src):
    """Remove exact old bridge faces. Keep other furniture and slot ordering.

    Match the original R07 bridge by material and all three ordered OBJ
    positions. In particular, never crop by a rectangular world-space box
    across the traffic lanes, lamps, signage, stairs and planting.
    """
    ref = MeshBuilder()
    add_a1_r05_bridge(ref, r07=True)
    positions = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in ref._verts]
    xyz = np.asarray(ref._verts)
    r = (xyz[:, :2]-RJ_ORIGIN) @ np.asarray(bearing_right_en(RJ_BRG))
    remove = Counter()
    for key, faces in ref._faces_by_mat.items():
        if key in {"sidewalk_paver", "warm_wood", "tree_bark", "water_canal",
                   "bj_leaf_masked_dark", "bj_leaf_masked_green", "r05_moped_wine",
                   "lantern_red", "white_plaster_aged"}:
            continue
        # Existing directory and low stair-side garden. Its green winter
        # cover and planting in R22 reference the same steel and soil edges.
        for tri in faces:
            i = tri[0][0]-1
            if 14.25 < r[i] < 16.42 and xyz[i, 2] < 2.75:
                continue
            remove[(key, *(positions[v-1] for v, _, _ in tri))] += 1
    mb = MeshBuilder(_STREET)
    for key in spec["materials"]:
        mb._faces_by_mat[key] = []
    _retain(mb, src, remove)
    if any(remove.values()):
        raise ValueError("Original footbridge does not match the selected street mesh")
    # Retain the original opaque spandrel finish on the machinery enclosures.
    # The glazed part of the hoistway is hollow and imported independently.
    for y in (-21., 19.):
        _box(mb, _LIFT, y, 9.149, 2.611, 2.611, .263, "curtain_wall_blue", True)
        _box(mb, _LIFT, y, 9.409, 2.706, 2.706, .091, "office_facade_dark", True)
    if not all(mb._faces_by_mat.values()) or mb.materials_used != spec["materials"]:
        raise ValueError("Lost an original street furniture binding")
    return mb


def _sign():
    """Original small lift nameplate, common to the two landings."""
    im = Image.new("RGB", (1024, 192), "#163852")
    pen = ImageDraw.Draw(im)
    ink = "#edf2ee"
    pen.rounded_rectangle((21, 21, 172, 171), 12, outline=ink, width=6)
    for x, y, dy in ((64, 47, 20), (126, 67, -20)):
        pen.line([(x-14, y+dy), (x, y), (x+14, y+dy)], fill=ink, width=6)
    for x in (65, 96, 127):
        pen.ellipse((x-8, 81, x+8, 97), fill=ink)
        pen.rounded_rectangle((x-11, 101, x+11, 129), 5, fill=ink)
        for dx in (-6, 6):
            pen.line((x+dx, 127, x+dx, 147), fill=ink, width=7)
    pen.text((221, 94), "无障碍电梯", fill=ink, anchor="lm", font=load_cjk_font(96))
    pen.line((756, 36, 756, 156), fill="#99b6bc", width=2)
    pen.text((872, 94), "LIFT", fill=ink, anchor="mm", font=load_cjk_font(66))
    return im


def _pier_maps():
    """Seamless bronze expanded-metal jacket on the two round supports."""
    rng = np.random.default_rng(2304)
    v, u = np.mgrid[0:768, 0:768]/768.
    a, b = 16.*u+21.*v, 16.*u-21.*v
    d = np.minimum(abs(a-np.rint(a)), abs(b-np.rint(b)))
    relief = np.clip((.176-d)*14, 0., 1.)
    patina = 5*np.cos(tau*(3*u+v))+3*np.sin(tau*(9*v-u))
    luma = 63.+54.*relief+10.*np.exp(-((d-.123)*24)**2)+patina+rng.normal(0, 3.3, d.shape)
    rgb = np.clip(luma[:, :, None]*np.array([1.071, .974, .864]), 0, 255).astype("uint8")
    x, y = [(np.roll(relief, 1, i)-np.roll(relief, -1, i))*.243 for i in (1, 0)]
    normal = np.dstack((x, y, np.sqrt(1.-x*x-y*y)))
    return Image.fromarray(rgb), Image.fromarray(np.uint8(127.5+127.5*normal))


def _materials(scene, root):
    mats = scene["materials"]
    def bind(key, image, srgb=True):
        path = f"textures/{key}.png"
        image.save(root/path, compress_level=2)
        scene["textures"].append(dict(id=key, path=path, srgb=srgb, source="generated"))
        return key
    rgb, nrm = _pier_maps()
    mats[_MESH] = dict(mats[_BRUSH], texture_id=bind(_MESH, rgb),
                       normal_texture_id=bind(_MESH+"_nrm", nrm, False),
                       roughness_texture_id=None, metallic=.394, roughness=.472)
    mats[_SIGN] = dict(mats["sign_blue"], texture_id=bind(_SIGN, _sign()),
                       base_color=[1., 1., 1.], uv_scale=[1., 1.], metallic=.09,
                       roughness=.396, source="generated")
    mats[_ALLOY] = dict(mats[_BRUSH], texture_tint_linear=[1.11, 1.052, .988],
                        metallic=.377, roughness=.418)
    mats[_FOLD] = dict(mats[_BRUSH], texture_tint_linear=[.67, .722, .76],
                       metallic=.308, roughness=.527)
    mats[_RUST] = dict(mats["r15_oxide"], texture_tint_linear=[1.026, 1.115, 1.18])
    mats[_GLASS] = dict(mats["r15_corridor"], base_color=[.463, .596, .62],
                        opacity=.378, metallic=.321, specular=.795, roughness=.083)


def _pane(glass, r, side, front, offset, a, b, bottom, top, mat=_GLASS):
    """Single outward-facing pane. No coincident back or opaque backing."""
    def p(d, z):
        x, y = (side*offset, d) if front else (d, side*offset)
        return _p(_LIFT+x, r+y, z)
    glass.add_quad(p(a, bottom), p(b, bottom), p(b, top), p(a, top), mat,
                   uvs=((0., 0.), (1., 0.), (1., 1.), (0., 1.)),
                   flip=side > 0 if front else side < 0)


def _landing(mb, glass, r, side, floor):
    """Centre-opening landing doors with narrow vision panels and call plate."""
    z = floor
    def box(d, v, h, depth, width, height, mat):
        _box(mb, _LIFT+side*d, r+v, z+h, depth, width, height, mat, True)
    box(1.345, 0., -.032, .344, 1.83, .049, _ALLOY)
    for d in (1.31, 1.36, 1.438):
        box(d, 0., .017, .013, 1.54, .005, _LINER)
    for sign in (-1, 1):
        box(1.29, sign*.837, .004, .204, .151, 2.352, _PLATE)
        box(1.389, sign*.838, .017, .044, .136, 2.332, _ALLOY)
        box(1.344, sign*.755, .016, .076, .016, 2.274, _LINER)
        # Stainless kick plates and glazed safety strip in each moving leaf.
        mid = .374*sign
        box(1.285, mid, .028, .076, .741, .565, _BRUSH)
        box(1.285, mid, 1.919, .076, .741, .323, _BRUSH)
        for hand in (-1, 1):
            box(1.285, mid+hand*.303, .593, .076, .135, 1.326, _BRUSH)
            box(1.296, mid+hand*.226, .593, .047, .021, 1.326, _LINER)
        for h in (.595, 1.897):
            box(1.289, mid, h, .045, .446, .022, _LINER)
        _pane(glass, r, side, True, 1.296, mid-.217, mid+.217, z+.614, z+1.898,
              "arch_glass_clear")
        box(1.33, mid, .033, .015, .731, .067, _PLATE)
        box(1.307, mid, 1.325, .009, .422, .021, "guardrail_white")
    box(1.289, 0., 2.243, .211, 1.552, .121, _ALLOY)
    box(1.305, 0., 2.365, .164, 1.84, .404, _PLATE)
    mb.add_textured_panel(*_p(_LIFT+side*1.398, r, z+2.536), 1.585, .297,
                          RJ_BRG+(180. if side < 0 else 0.), _SIGN, _ALLOY, .043)
    # Separate floor direction indicator and recessed push plate.
    box(1.398, 0., 2.259, .021, .373, .086, _LINER)
    for hand in (-1, 1):
        _pipe(mb, (_LIFT+side*1.416, r+hand*.053, z+2.302-.019*side),
              (_LIFT+side*1.416, r, z+2.302+.019*side), .007, _LAMP, 6)
    for width, depth, mat in ((.118, 1.418, _PLATE), (.093, 1.43, _BRUSH)):
        box(depth, -.837*side, .979, .014, width, .29, mat)
    for k, mat in enumerate((_LINER, _LAMP)):
        _pipe(mb, (_LIFT+(1.437+.008*k)*side, r-.837*side, z+1.116),
              (_LIFT+(1.445+.008*k)*side, r-.837*side, z+1.116), .033-.011*k, mat, 12)
    if side > 0:
        # Inside the existing paved apron, clear of r=16.65 tactile route.
        _box(mb, _LIFT+1.88, r, .157, .48, 1.59, .009, "tactile_paving_yellow")
        for k in range(5):
            _box(mb, _LIFT+1.546+.018*k, r, .157, .008, 1.71, .008, _PLATE)


def _cab(mb, glass, r, z):
    """Glazed through-car parked on one landing. Visible ropes start at its roof."""
    def box(x, y, h, depth, width, height, mat):
        _box(mb, _LIFT+x, r+y, z+h, depth, width, height, mat, True)
    box(0., 0., -.061, 2.016, 1.756, .15, _PLATE)
    box(0., 0., .089, 1.91, 1.684, .019, _STONE)
    box(0., 0., 2.277, 2.024, 1.758, .114, _BRUSH)
    box(0., 0., 2.25, 1.57, 1.26, .032, _LAMP)
    box(0., 0., 2.393, 1.32, 1.8, .098, _PLATE)
    for side in (-1, 1):
        for hand in (-1, 1):
            box(hand*.933, side*.835, .089, .122, .087, 2.189, _LIGHT)
            box(side*.976, hand*.358, .107, .045, .711, 2.145, _BRUSH)
        box(0., side*.845, .095, 1.828, .062, .574, _BRUSH)
        box(0., side*.845, 2.042, 1.828, .062, .235, _LIGHT)
        _pane(glass, r, side, False, .848, -.896, .896, z+.667, z+2.047,
              "arch_glass_clear")
        _pipe(mb, (_LIFT-.928, r+side*.788, z+1.12),
              (_LIFT+.928, r+side*.788, z+1.12), .021, _LIGHT)
        for dx in (-.336, .336):
            box(dx, side*.95, .059, .114, .072, 2.405, _PLATE)
            for h in (.27, 1.89):
                box(dx, side*.934, h, .143, .22, .13, _LIGHT)
    for k in range(5):
        offset = (k-2)*.078
        _pipe(mb, (_LIFT+offset, r, z+2.48), (_LIFT+offset, r, 9.19),
              .016, _PLATE, 8)


def _lift(mb, glass, r):
    """Corner steel, interior rails, counterweight and external dry glazing."""
    x = _LIFT
    _box(mb, x, r, .116, 2.773, 2.785, .044, _CAST)
    _box(mb, x, r, .153, 2.572, 2.573, .019, _LINER)
    # Shaft rails and intermittent brackets sit clear of the cab windows.
    for sign in (-1, 1):
        for dx in (-.336, .336):
            _box(mb, x+dx, r+sign*1.077, .172, .056, .073, 8.97, _ALLOY)
            _box(mb, x+dx, r+sign*1.136, .172, .125, .046, 8.97, _PLATE)
            for level in (.323, 1.693, 3.16, 4.671, 6.143, 7.603, 9.042):
                _box(mb, x+dx, r+sign*1.168, level, .192, .244, .07, _ALLOY)
        for d in (-1, 1):
            _box(mb, x+d*1.202, r+sign*1.202, .16, .16, .16, 9.27, _FOLD)
            _box(mb, x+d*1.28, r+sign*1.198, .16, .024, .185, 9.24, _BRUSH)
            _box(mb, x+d*1.196, r+sign*1.28, .16, .186, .023, 9.24, _BRUSH)
    # The north car is on the bridge and the station-side car at grade.
    high = r < 0
    _cab(mb, glass, r, _DECK if high else _GROUND)
    weight = .583 if high else 6.498
    _box(mb, x+.737, r-.986, weight, .352, .144, 1.964, _PLATE)
    for j in range(9):
        _box(mb, x+.737, r-1.06, weight+.104+.196*j, .311, .029, .163, _BRUSH)
    for j in (-1, 1):
        _pipe(mb, (x+.737+.08*j, r-.986, weight+1.945),
              (x+.737+.08*j, r-.986, 9.232), .019, _PLATE)
    # Horizontal levels align with the two sets of doors and both sills.
    for front in (True, False):
        for side in (-1, 1):
            def frame(d, offset, z, thick, width, h, material):
                a, b = (side*d, offset) if front else (offset, side*d)
                l, w = (thick, width) if front else (width, thick)
                _box(mb, x+a, r+b, z, l, w, h, material, True)
            floor = _GROUND if side > 0 else _DECK
            cuts = (-1.32, -.914, 0., .914, 1.32) if front else (-1.32, -.44, .44, 1.32)
            levels = (.16, .381, 1.721, 2.909, 4.54, 6.156, 7.602, 8.964, 9.15)
            for lower, upper in zip(levels, levels[1:]):
                door = front and floor-.059 <= lower < floor+2.7
                for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
                    if door and a >= -.914 and b <= .914:
                        continue
                    if lower < .34 or lower > 8.96:
                        frame(1.306, (a+b)/2, lower, .081, b-a-.008, upper-lower, _BRUSH)
                    else:
                        _pane(glass, r, side, front, 1.319, a+.008, b-.008,
                              lower+.024, upper-.019)
                    frame(1.274, (a+b)/2, lower-.001, .111, b-a-.005, .044, _PLATE)
                    frame(1.341, (a+b)/2, lower+.006, .042, b-a-.004, .048, _LIGHT)
                for a in cuts:
                    if door and a == 0.:
                        continue
                    frame(1.287, a, lower+.042, .092, .049, upper-lower-.042, _PLATE)
                    frame(1.343, a, lower+.049, .031, .035, upper-lower-.049, _ALLOY)
            for h in (.34, 2.909, 6.14, 8.962):
                if front and ((side > 0 and h == .34) or (side < 0 and h == 6.14)):
                    continue
                frame(1.207, 0., h-.035, .117, 2.34, .107, _FOLD)
                frame(1.263, 0., h-.026, .063, 2.344, .021, _ALLOY)
            for j in range(5):
                frame(1.341, 0., 9.185+.042*j, .075, 2.44, .012, _ALLOY)
    for side in (-1, 1):
        _landing(mb, glass, r, side, _GROUND if side > 0 else _DECK)
    _box(mb, x, r, 9.498, 2.833, 2.833, .186, _ALLOY, True)
    _box(mb, x, r, 9.684, 2.913, 2.913, .074, _LIGHT, True)
    _box(mb, x, r, 9.758, 2.71, 2.71, .036, _PLATE)
    for k in range(6):
        _box(mb, x-.995+k*.398, r, 9.79, .018, 2.66, .021, _BRUSH)


def _island(mb, r):
    """Low capsule kerb and corrugated crash rail in the old 1.38 m strip."""
    # Walk the rail counterclockwise in ENU. The two closed semicircular end
    # caps have different finishes at the lap between galvanized and old steel.
    path = []
    for sign in (-1, 1):
        for j in range(19):
            a = pi*(.5-j/18)
            c, v = sign*cos(a), sign*sin(a)
            path.append((99.+sign*3.05, c, v))
    def pt(i, radius, z):
        s, x, y = path[i]
        return _p(s+x*radius, r+y*radius, z)
    profile = ((.538, .397), (.612, .401), (.641, .423), (.642, .476),
               (.562, .548), (.559, .571), (.64, .646), (.64, .703),
               (.618, .729), (.542, .729))
    for i in range(len(path)):
        mb.add_quad(pt(i-1, .69, .014), pt(i, .69, .014),
                    pt(i, .69, .177), pt(i-1, .69, .177), _STONE)
        mb.add_quad(pt(i-1, .69, .177), pt(i, .69, .177),
                    pt(i, .663, .201), pt(i-1, .663, .201), _CAST)
        mb.add_triangle(_p(99., r, .201), pt(i-1, .663, .201), pt(i, .663, .201),
                        _CAST, uv_scale_m=2.6)
        end = i not in (0, 19)
        for k, ((w, z), (W, Z)) in enumerate(zip(profile, profile[1:])):
            mat = _RUST if 3 <= i <= 14 else (_BRUSH if k in (0, 4) else _ALLOY)
            mb.add_quad(pt(i-1, w, z), pt(i, w, z), pt(i, W, Z), pt(i-1, W, Z),
                        mat, uv_scale_m=.87)
        # Folded zinc backplate. Do not see through the reverse of the rail
        # when looking down into the little island from above.
        mb.add_quad(pt(i, .544, .397), pt(i-1, .544, .397),
                    pt(i-1, .544, .727), pt(i, .544, .727), _FOLD)
        if end and i%19 in (8, 9, 10, 11):
            mb.add_quad(pt(i-1, .649, .489), pt(i, .649, .489),
                        pt(i, .649, .636), pt(i-1, .649, .636),
                        "road_marking_yellow" if i%2 else "guardrail_white")
    for sign in (-1, 1):
        for j in range(6):
            s = 99.-2.69+j*1.076
            y = r+sign*.495
            _box(mb, s, y, .201, .184, .152, .031, _FOLD)
            _box(mb, s, y, .232, .092, .088, .441, _PLATE)
            _box(mb, s, y, .673, .104, .097, .024, _LIGHT)
            _box(mb, s, r+sign*.558, .51, .133, .082, .084, _BRUSH)
            for z in (.449, .675):
                _pipe(mb, (s, r+sign*.629, z), (s, r+sign*.654, z),
                      .022, _TRIM, 6)
        _box(mb, 99.+sign*3.49, r, .201, .095, .125, .466, _FOLD)
    for k in (-1, 1):
        _box(mb, 99.+k*1.719, r, .201, .012, 1.315, .002, _PLATE)


def _pier(mb, r):
    _island(mb, r)
    def drum(z, radius, h, mat):
        mb.add_cylinder(*_point(99., r), z, radius, radius, h, mat, segments=52,
                        uv_scale_m=pi*radius, cap_bottom=True)
    drum(.2, .532, .187, _STONE)
    drum(.386, .496, .097, _BRUSH)
    drum(.482, .464, 4.315, _MESH)
    # Slender helical bindings on the expanded mesh jacket, with band clamps
    # hiding the longitudinal unit joints. The diameter stays under 1 metre.
    for j in range(9):
        a = j*tau/9
        def hook(t, dz):
            yaw = a+t*6.47
            return _p(99.+.47*cos(yaw), r+.47*sin(yaw), .472+t*4.281+dz)
        for k in range(53):
            lo, hi = k/53, (k+1)/53
            mb.add_quad(hook(lo, 0.), hook(lo, .019), hook(hi, .019), hook(hi, 0.), _FOLD)
    for i in range(10):
        drum(.502+i*.468, .476, .023, _FOLD)
    drum(4.763, .492, .092, _BRUSH)
    _box(mb, 99., r, 4.835, 1.344, 1.087, .092, _LINER, True)
    _box(mb, 99., r, 4.92, 3.07, 1.068, .316, _FOLD, True)
    for z in (4.897, 5.187):
        _box(mb, 99., r, z, 3.12, 1.12, .044, _ALLOY, True)
    for sign in (-1, 1):
        for k in range(7):
            x = 99.+(k-3)*.469
            _box(mb, x, r+sign*.54, 4.939, .03, .038, .248, _ALLOY)
        _box(mb, 99.+sign*1.033, r, 5.223, .775, .942, .223, _PLATE, True)


def _deck(mb):
    # Continuous box girder and suspended transverse folds. Leave both
    # stairheads and both opposite lift thresholds open at each landing.
    _box(mb, 99., -1., 5.427, 3.192, 42.6, .639, _FOLD, True)
    _box(mb, 99., -1., 6.063, 3.399, 42.6, .145, _STONE, True)
    for i in range(284):
        r = -22.3+(i+.5)*.15
        _box(mb, 99., r, 5.318, 3.269, .044, .122, _FOLD, True)
        _box(mb, 99., r-.009, 5.307, 3.271, .069, .011, _BRUSH, True)
    for side in (-1, 1):
        x = 99.+side*1.636
        _box(mb, x, -1., 5.323, .102, 42.62, .752, _PLATE, True)
        # Folded-metal fascia in the S03 view. Alternating bright arrises
        # read as thin folds along a single deep section in the wide view.
        for i in (range(17, 267) if side > 0 else range(284)):
            r = -22.3+i*.15
            for k, (v, w, a, b) in enumerate(((.0, .024, .042, .13),
                                               (.024, .068, .13, .13),
                                               (.068, .094, .13, .042))):
                u0, u1 = x+side*a, x+side*b
                mb.add_quad(_p(u0, r+v, 5.339), _p(u1, r+w, 5.339),
                            _p(u1, r+w, 6.061), _p(u0, r+v, 6.061),
                            _ALLOY if k == 1 else _FOLD, flip=side > 0)
        for h, w, z, mat in ((.047, .206, 5.288, _BRUSH), (.028, .214, 5.335, _ALLOY),
                             (.099, .165, 6.048, _ALLOY), (.043, .217, 6.141, _TRIM)):
            _box(mb, x+.05*side, -1., z, w, 37.5 if side > 0 else 42.612, h, mat, True)
        for j in range(10):
            if side < 0 or j not in (0, 9):
                _box(mb, x+.119*side, -21.6+j*4.573, 5.345, .039, .048, .698, _BRUSH)
        # Thin pickets interrupted by heavier posts and a rounded grab rail.
        rail = 99.+side*1.609
        for z, w, h in ((.036, .135, .135), (.214, .048, .047), (1.03, .047, .041)):
            _box(mb, rail, -1., _DECK+z, w, 37.68, h, _ALLOY, True)
        _pipe(mb, (rail, -19.84, _DECK+1.202), (rail, 17.84, _DECK+1.202), .042, _LIGHT, 14)
        for j in range(261):
            y = -19.84+j*37.68/260
            post = j%10 == 0
            w = .063 if post else .024
            _box(mb, rail, y, _DECK+.135, w, w, 1.061 if post else .91, _LIGHT)
            if post:
                _box(mb, rail, y, _DECK, .196, .154, .061, _FOLD)
        y = -1.+side*21.216
        _box(mb, 99., y, _DECK, 3.401, .127, .135, _BRUSH)
        _pipe(mb, (97.3, y, _DECK+1.202), (100.7, y, _DECK+1.202), .042, _LIGHT, 14)
        for j in range(25):
            w = .069 if j%8 == 0 else .027
            _box(mb, 97.33+j*3.34/24, y, _DECK+.132, w, w, 1.072, _LIGHT)
        for h in (.218, 1.027):
            _box(mb, 99., y, _DECK+h, 3.389, .06, .042, _ALLOY)


def _stairs(mb, r):
    """Use the original 36 terracotta steps and their intermediate landing."""
    half = _GROUND+18*_RISE
    mid = _TOE+6.18
    _box(mb, mid, r, .123, .927, 1.249, .226, _STONE)
    _box(mb, mid, r, .349, .536, .758, half-.679, _CAST)
    _box(mb, mid, r, half-.516, .773, 2.29, .195, _FOLD, True)
    _box(mb, mid, r, half-.331, 1.56, 2.294, .325, _BRUSH, True)
    _box(mb, mid, r, half-.011, 1.559, 2.283, .011, _STONE)
    # Attention strip and slotted drain stop before the approach to the stairs.
    _box(mb, _TOE-.504, r, .157, .441, 2.143, .009, "tactile_paving_yellow")
    _box(mb, _TOE-.097, r, .159, .115, 2.267, .005, _LINER)
    for i in range(38):
        _box(mb, _TOE-.097, r-1.112+i*.06, .164, .119, .032, .004, _BRUSH)
    for side in (-1, 1):
        y = r+side*1.154
        _box(mb, mid, y, half-.322, 1.572, .115, .529, _FOLD, True)
        for s in (mid-.78, mid+.78):
            _box(mb, s, y, half-.349, .189, .168, .593, _ALLOY, True)
            for z in (-.228, .149):
                _pipe(mb, (s, y+side*.077, half+z), (s, y+side*.111, half+z),
                      .037, _BRUSH, 6)
        for k in range(1, 11):
            _box(mb, mid-.78+k*1.56/11, r+side*1.101, half+.149,
                 .028, .028, 1.013, _LIGHT)
        _box(mb, mid, r+side*1.101, half+.225, 1.56, .044, .053, _ALLOY)
        _box(mb, _TOE+.591, y, .144, 1.252, .197, .248, _STONE)
    for flight in (0, 1):
        start = _TOE+flight*6.96
        z = _GROUND+flight*18*_RISE
        _rake(mb, start, r, z-.288, 5.4, 18*_RISE, 2.283, .29, _FOLD)
        for j in range(18):
            x, top = start+.3*j, z+(j+1)*_RISE
            # Rolled silver nosings, dark anti-slip inserts and recessed joints.
            _box(mb, x+.028, r, top, .068, 2.171, .008, _ALLOY)
            _box(mb, x-.003, r, top-.041, .008, 2.158, .047, _BRUSH)
            for k in (0, 1):
                _box(mb, x+.023+.022*k, r, top+.008, .013, 2.13, .003, _LINER)
            for q in (-1, 1):
                _box(mb, x+.027, r+q*.947, top+.008, .059, .081, .004, _TRIM)
        for side in (-1, 1):
            edge = r+side*1.154
            _rake(mb, start, edge, z-.32, 5.4, 3.024, .119, .532, _FOLD)
            for dz in (-.315, .179):
                _rake(mb, start, edge, z+dz, 5.4, 3.024, .162, .049, _ALLOY)
            _rake(mb, start, r+side*1.101, z+.225, 5.4, 3.024, .051, .053, _LIGHT)
            for j in range(37):
                post = j%6 == 0
                w = .055 if post else .024
                x, y, h = start+j*.15, r+side*1.101, z+j*_RISE/2
                _box(mb, x, y, h+.187, w, w, .983, _LIGHT)
                if post:
                    _box(mb, x, y, h+.177, .083, .081, .091, _BRUSH)
                    _pipe(mb, (x, y, h+.828), (x, r+side*.997, h+.893), .016, _ALLOY, 7)
        for j in range(0, 19, 3):
            x, h = start+.3*j, z+j*_RISE
            _box(mb, x, r, h-.05, .055, .055, 1.034, _ALLOY)
            if j < 18:
                _box(mb, x+.033, r, h+_RISE, .133, .119, .021, _BRUSH)
    for offset, h, radius in ((0., .998, .033), (-.997, .916, .031), (.997, .916, .031),
                              (-1.101, 1.192, .038), (1.101, 1.192, .038)):
        y = r+offset
        pts = [(_TOE-.219, _GROUND+h-.235), (_TOE-.219, _GROUND+h-.083),
               (_TOE-.191, _GROUND+h-.027), (_TOE-.131, _GROUND+h),
               (_TOE, _GROUND+h), (_TOE+5.4, half+h), (_TOE+6.96, half+h),
               (97.30, _DECK+h), (97.519, _DECK+h)]
        if abs(offset) < 1.08:
            pts += [(97.57, _DECK+h-.035), (97.57, _DECK+h-.163)]
        else:
            outside = (offset > 0) == (r > 0)
            dy = (1 if offset > 0 else -1)*(.115 if outside else .059)
            _pipe(mb, (97.519, y, _DECK+h), (97.392, y+dy, _DECK+1.202), radius, _LIGHT)
        for (x, z), (X, Z) in zip(pts, pts[1:]):
            _pipe(mb, (x, y, z), (X, y, Z), radius, _LIGHT, 12)


def _build():
    solid, glass = MeshBuilder(_BRIDGE), MeshBuilder(_WINDOWS)
    for r in (-21., 19.):
        _lift(solid, glass, r)
        _stairs(solid, r)
    for y in (-10.92, 10.92):
        _pier(solid, y)
    _deck(solid)
    share_smooth_vertices(solid)
    return solid, glass


def finish_overpass(scene, folder):
    """Replace the R05 crossing only. All coordinates remain absolute ENU."""
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _BRIDGE in specs:
        return
    root = Path(folder)
    spec = specs[_STREET]
    street = _street(spec, (root/spec["obj_path"]).read_text(encoding="utf-8"))
    solid, glass = _build()
    _materials(scene, root)
    template = next(p for p in scene["props"] if p.get("mesh_id") == _STREET)
    for mb in (street, solid, glass):
        if len(mb.materials_used) > 60 or set(mb.materials_used)-scene["materials"].keys():
            raise ValueError(f"Invalid R23 bridge material slots for {mb.name}")
        name = mb.name+"_r23" if mb is street else mb.name
        path = f"meshes/{name}.obj"
        mb.export_obj(root/path)
        if mb is street:
            spec["obj_path"] = path
        else:
            scene["custom_meshes"].append(dict(id=mb.name, obj_path=path, category="prop",
                                              materials=mb.materials_used, source="generated"))
            scene["props"].append(dict(template, id=mb.name, mesh_id=mb.name,
                                       tags=[_BRIDGE], cast_shadow=mb is solid,
                                       material_overrides={}))
        for field in ("r23_meshes", "r09_import_normals"):
            ids = scene.setdefault(field, [])
            if mb.name not in ids:
                ids.append(mb.name)
    scene.setdefault("nanite_meshes", []).append(_BRIDGE)
    for y, z in ((19., _GROUND), (-21., _DECK)):
        scene.setdefault("r09_local_lights", []).append(dict(
            position_en_m=list(_p(_LIFT, y, z+2.091)), radius_m=2.61, kelvin=4080, lumens=355))
