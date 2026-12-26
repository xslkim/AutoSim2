"""Re-seat the R07 white camera pole on the station-side R36 refuge.

P04a and S01 see opposite sides of one rising arm, two groups of equipment
and the adjacent single-head lamp. S03 is earlier. The box details and
positions are scenic estimates. This module builds static scenery only.
"""
from collections import Counter
from math import cos, sin, tau
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r07_approach import add_approach
from .a1_r13_mall import _retain, _xy
from .a1_r42_podium import _BASIS
from .roads_streetscape import RJ_BRG, RJ_ORIGIN
from .street_life import _add_tube_3d

_ID = "beijing_street_furniture"
_S, _R = 114.28, 8.12
_OLD = (118.1, 14.425)
_TIP = 1.84
_WHITE = "r54_pole_enamel"
_DARK = "portal_metal_dark"
_STEEL = "metal_silver_clad"
_BRUSH = "r42_brush"
_LENS = "r54_smoked_optic"
_EDGE = "r42_bead"


def _remove_head():
    """Match exact materials and triangle coordinates from the long R07 arm."""
    old = MeshBuilder()
    add_approach(old)
    xyz = np.asarray(old._verts)
    sr = (xyz[:, :2]-RJ_ORIGIN)@_BASIS
    keys = Counter()
    for mat, faces in old._faces_by_mat.items():
        ix = np.asarray(faces)[:, :, 0]-1
        y0 = sr[ix, 1].min(1)
        z = xyz[ix, 2]
        # Include the two buried tube end caps at the mast socket.
        cap = 6.31 if mat == "guardrail_white" else 6.05
        cut = ((abs(sr[ix, 0]-_OLD[0]).max(1) < .38) & (z.min(1) > 5.9)
               & ((y0 < 14.1) | (z.max(1) < cap)))
        for tri in ix[cut]:
            keys[(mat, *(f"v {x*100:.3f} {y*100:.3f} {h*100:.3f}" for x, y, h in xyz[tri]))] += 1
    if sum(keys.values()) != 440:
        raise ValueError("Unexpected R07 enforcement arm")
    return keys


def _seat(mesh):
    """Keep the original tapered post, cabinet, socket, shoe and six bolts."""
    xyz = np.asarray(mesh._verts)
    sr = (xyz[:, :2]-RJ_ORIGIN)@_BASIS-_OLD
    move = (abs(sr[:, 0]) < .23) & (abs(sr[:, 1]) < .275)
    if move.sum() != 444*3 or abs(xyz[move, 2].min()-.16) > .0001:
        raise ValueError("Unexpected R07 post geometry")
    for faces in mesh._faces_by_mat.values():
        active = move[np.asarray(faces)[:, :, 0]-1]
        if (active.any(1) != active.all(1)).any():
            raise ValueError("A face spans the street and post")
    xyz[move, :2] += np.subtract(_xy(_S, _R), _xy(*_OLD))
    xyz[move, 2] += .018  # 0.178 m stone apron, not the original 0.160 m walk
    mesh._verts = xyz.tolist()


def _pt(x, r, h):
    return (*_xy(_S+x, r), h)


def _z(r):
    return 6.242 + .354*(_R-r)/(_R-_TIP)


def _box(mesh, x, r, z, l, w, h, mat):
    mesh.add_box(*_xy(_S+x, r), z, l, w, h, mat, bearing_deg=RJ_BRG, bottom=True)


def _pipe(mesh, p, q, radius, mat, sides=8):
    _add_tube_3d(mesh, _pt(*p), _pt(*q), radius, mat, sides=sides)


def _arm(mesh):
    # Tapered painted tube and bolted root. The sloping strut is independent
    # of the nearby curved lamp on the same narrow island.
    def ring(r, radius):
        return [_pt(radius*cos(a), r, _z(r)-radius*sin(a))
                for a in (tau*(i+.5)/12 for i in range(12))]

    mesh.add_loft([ring(_R-.115, .092), ring(_TIP, .052)], _WHITE,
                  cap_start=True, cap_end=True)
    _pipe(mesh, (0., _R-.052, 5.953), (0., _R-1.012, _z(_R-1.012)), .041, _STEEL)
    for r, radius, w in ((_R-.155, .128, .05), (_R-1., .099, .057),
                         (4.486, .086, .092), (_TIP+.024, .061, .066)):
        _pipe(mesh, (0., r-w*.5, _z(r-w*.5)), (0., r+w*.5, _z(r+w*.5)),
              radius, _BRUSH, 12)
    for hand in (-1, 1):
        _box(mesh, hand*.13, _R, 6.131, .021, .221, .217, _EDGE)
        for level in (6.163, 6.318):
            for d in (-.073, .073):
                _pipe(mesh, (hand*.135, _R+d, level), (hand*.154, _R+d, level),
                      .019, _BRUSH, 6)
    # Existing cabinet, two rolled edges, cable gland and closing latch.
    for h in (2.368, 2.759):
        _box(mesh, -.155, _R-.235, h, .019, .034, .063, _BRUSH)
    _box(mesh, -.161, _R-.09, 2.462, .023, .034, .137, _DARK)
    _box(mesh, 0., _R-.153, 2.848, .294, .228, .018, _EDGE)
    for i in range(5):
        _box(mesh, .04, _R-.26, 2.408+.036*i, .122, .013, .014, _BRUSH)
    _pipe(mesh, (0., _R-.169, 2.323), (0., _R-.169, 2.222), .029, _DARK)
    _pipe(mesh, (0., _R-.169, 2.236), (0., _R-.083, 2.159), .018, _BRUSH)


def _head(mesh, r, angle, flash=False):
    """Folded hood, inset optical bezel and the back cover seen from S01."""
    center = _z(r)+(.235 if flash else .275)
    c, s = cos(angle), sin(angle)

    def p(d, y=0., z=0.):
        return _pt(-d*c-z*s, r+y, center-d*s+z*c)

    def case(a, b, w, h, above, mat, lip=.011):
        outline = ((-w+lip, -h), (w-lip, -h), (w, -h+lip), (w, h-lip),
                   (w-lip, h), (-w+lip, h), (-w, h-lip), (-w, -h+lip))
        mesh.add_loft([[p(d, y, above+z) for y, z in outline] for d in (a, b)],
                      mat, cap_start=True, cap_end=True, uv_scale_m=.38)

    def barrel(a, b, radius, mat):
        _add_tube_3d(mesh, p(a), p(b), radius, mat, sides=12)

    if flash:
        case(-.077, .058, .119, .089, 0., _BRUSH)
        case(.055, .071, .108, .081, 0., _DARK)
        case(.069, .076, .093, .069, 0., _EDGE)
        for d in (-.034, .034):
            case(.075, .079, .084, .028, d, _WHITE, .004)
        for j in range(4):
            case(-.096, -.075, .107, .009, -.058+.039*j, _STEEL, .004)
    else:
        case(-.236, .191, .102, .084, 0., _WHITE)
        case(-.248, -.233, .097, .078, 0., _BRUSH)
        case(-.263, -.245, .081, .066, 0., _STEEL)
        case(.189, .211, .097, .078, 0., _DARK)
        barrel(.204, .226, .069, _BRUSH)
        barrel(.224, .236, .059, _DARK)
        barrel(.235, .239, .041, _LENS)
        # A bent sheet overhangs the front lens. The cut sides leave the
        # lower half visible, with a lip just below the roof at each side.
        case(-.268, .344, .119, .012, .092, _STEEL, .004)
        for hand in (-1, 1):
            y = hand*.114
            _add_tube_3d(mesh, p(-.26, y, .081), p(.34, y, .081), .009, _EDGE, sides=6)
            _add_tube_3d(mesh, p(.027, y*.79, -.068), p(.027, y, -.068), .027, _BRUSH, sides=8)
    _box(mesh, 0., r, center-.159, .092, .088, .091, _BRUSH)
    _box(mesh, 0., r, _z(r)+.065, .156, .135, .064, _STEEL)
    arm_radius = .065 if r < 4. else .092
    _pipe(mesh, (0., r-.069, _z(r-.069)), (0., r+.069, _z(r+.069)),
          arm_radius+.008, _BRUSH, 10)


def _equipment(mesh):
    # The broad inner cluster has three small pale luminaires on a rail.
    # Farther out there are two hooded units, a separate drop and bare tip.
    _head(mesh, 5.854, .147)
    _head(mesh, 6.213, .128)
    for r in (5.044, 5.303, 5.562):
        _head(mesh, r, .173, True)
    _head(mesh, 3.107, .159)
    _head(mesh, 3.453, .123)
    for a, b in ((4.913, 6.33), (2.978, 3.584)):
        _pipe(mesh, (.074, a, _z(a)+.079), (.074, b, _z(b)+.079), .023, _STEEL)
        for r in (a+.044, b-.044):
            _pipe(mesh, (.073, r, _z(r)+.082), (0., r, _z(r)+.029), .019, _BRUSH)
    # Small rain cap and smoked dome under the outer length of the tube.
    v = 2.46
    h = _z(v)
    for z, a, b, dz, mat in ((-.166, .092, .051, .087, _STEEL),
                             (-.205, .092, .094, .041, _DARK),
                             (-.081, .046, .045, .078, _BRUSH)):
        mesh.add_cylinder(*_xy(_S, v), h+z, a, b, dz, mat, segments=12)
    mesh._add_ellipsoid(*_xy(_S, v), h-.203, .083, .083, .074, _LENS, 5, 12)


def finish_gantry(scene, folder):
    if scene.get("r54_gantry"):
        return
    if any(c["id"] == "EnforcementArm" for c in scene["cameras"]):
        raise ValueError("Duplicate EnforcementArm camera")
    root = Path(folder)
    spec = next(item for item in scene["custom_meshes"] if item["id"] == _ID)
    mesh = MeshBuilder(_ID)
    keys = _remove_head()
    _retain(mesh, (root/spec["obj_path"]).read_text("utf8"), keys)
    if any(keys.values()):
        raise ValueError("R07 enforcement arm changed")
    _seat(mesh)
    before = mesh.triangle_count
    _arm(mesh)
    _equipment(mesh)
    mats = scene["materials"]
    for key, rgb, metal, rough in (
        (_WHITE, [.882, .888, .873], .149, .325),
        (_LENS, [.082, .135, .154], .376, .112),
    ):
        mats[key] = dict(mats[_DARK], base_color=rgb, metallic=metal,
                         roughness=rough, specular=.556)
    if len(mesh.materials_used) > 64 or not set(mesh.materials_used) <= mats.keys():
        raise ValueError("Invalid R54 street furniture material slots")
    path = "meshes/R54_beijing_street_furniture.obj"
    mesh.export_obj(root/path)
    spec.update(obj_path=path, materials=mesh.materials_used)
    scene.setdefault("r54_meshes", []).append(_ID)
    base = next(c for c in scene["cameras"] if c["id"] == "StationCorner")
    scene["cameras"].append(dict(base, id="EnforcementArm", focus_id=_ID,
        position_en_m=[*_xy(119.72, -5.807), 0.], height_above_surface_m=2.433,
        bearing_deg=173.153, pitch_deg=9., hfov_deg=73.,
        description="Back of the white traffic arm, island lamp and glazed footbridge lift"))
    scene["r54_gantry"] = dict(foot_sr_m=[_S, _R], reach_m=_R-_TIP, removed_triangles=440,
                               new_triangles=mesh.triangle_count-before, measured=False)
