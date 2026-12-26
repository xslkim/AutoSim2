"""Low industrial and office skyline beyond the existing A1 approach roads.

Only the first street block is a location reference. The distant parcels
and bends are scenic perspective buffers within the R16 ground plane.
NorthRoad stands northwest of the station and looks southeast.
"""
from math import atan2, cos, degrees, radians, sin
from pathlib import Path
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r15_district import far_tree
from .a1_r18_skyline import _Frame
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point

_ID = "R21_Horizon"
_PLANTING = "R21_HorizonTrees"
_GREY, _DARK, _LIGHT = "r12_satin", "office_facade_dark", "office_facade_light"

# s, r, length, width, floors, facade family and optional rotation from RJ.
_LOTS = (
    (642,-112,45,28,12,0),(684,-52,45,32,7,1),(728,-87,28,36,9,2),
    (672,108,30,32,11,1),(687,40,40,26,5,2),(725,63,29,31,10,0),
    (744,31,23,23,6,1),(770.8,8.5,14,15,8,2),
    (120,-510,36,42,6,0),(110,-564,30,36,10,2),
    (197,-557,27,33,9,1),(174,-616,20,24,8,0),
    (236,-554,28,31,12,2),(77,-515,28,34,9,1),
    (221,599,26,43,8,2),(141,615,31,36,9,1),
    (113,667,31,32,7,0),(177,689,34,31,10,1),
    (205,731,32,23,8,0),(257,619,24,40,11,2),
    (790.6,-16.85,33,9.8,5,0,-47.),(809.5,-42.,17,9.8,9,1,-62.),
)


def _campus(mb):
    for i, (s, r, l, w, floors, style, *rotation) in enumerate(_LOTS):
        # At the far turn the last two narrow blocks follow the outer
        # tangent. Their rear roof edges remain inside the ground plane.
        bearing = RJ_BRG+(rotation[0] if rotation else 0.)
        frame = _Frame(mb, s, r, bearing)
        box = frame.box
        skin = (_LIGHT, "office_facade_warm", "white_plaster_aged", _GREY)[i % 4]
        glass = ("bj_office_stone_glass", "bj_curtain_wall_blue", "bj_tower_grid_grey")[style]
        box(0., 0., -.064, l, w, 4.164, _DARK)
        box(0., 0., 4.1, l+.36, w+.36, .58, skin)
        floor = (3.92, 3.66, 4.08)[style]
        h = 4.68+(floors-1)*floor
        if style == 0:
            # Broad masonry spines with windows recessed under each slab.
            box(0., 0., 4.68, l-.24, w-.31, h-4.68, glass)
            for k in range(1, floors):
                box(0., 0., 4.68+k*floor-.49, l+.24, w+.2, .49, skin)
            for side in (-1, 1):
                box(side*(l*.5-1.1), 0., -.058, 1.84, w+.49, h+.698, skin)
        elif style == 1:
            # A taller recessed block with a darker penthouse and a solid
            # service stair. Divide the short elevations as well.
            box(0., 0., 4.68, l, w, h-4.68, glass)
            box(.231*l, 0., 4.68, l*.154, w+.64, h-4.19, skin)
            for k in range(3, floors, 3):
                box(0., 0., 4.37+k*floor, l+.46, w+.37, .33, _GREY)
            for j in range(2):
                box(0., (.154+j*.202)*w, 4.68, l+.43, .78, h-4.68, skin)
        else:
            # Low research buildings have long continuous strips of glazing.
            for k in range(floors-1):
                z = 4.68+k*floor
                box(0., 0., z, l-.52, w-.47, floor-1.36, "bj_office_window_glass")
                box(0., 0., z+floor-1.36, l+.18, w+.18, 1.36, skin)
            box(0., -.24*w, 4.68, l+.58, 1.94, h-4.32, _GREY)
        box(0., 0., h, l+.59, w+.55, .62, skin)
        roof = h+.62
        if style == 1:
            box(-.075*l, .032*w, roof, .71*l, .77*w, 3.25, _DARK)
            box(-.075*l, .032*w, roof+3.25, .74*l, .79*w, .37, _GREY)
            roof += 3.62
        x = (-.169 if i % 2 else .065)*l
        width = (.19+.025*(i % 3))*w
        height = 1.93+.46*(i % 5)
        box(x, -.14*w, roof, .32*l, width, height, _GREY)
        box(x, -.14*w, roof+height, .34*l, width+.45, .24, _DARK)
        # Separate stacks have a different setback from the lift overrun.
        for j in range(1+i % 3):
            u = (-.23+.132*j)*l
            box(u, .217*w, roof, .11*l, .18*w, 1.15+.36*j, _DARK)
            box(u, .217*w, roof+1.15+.36*j, .11*l+.16, .18*w+.12, .21, _LIGHT)


def _axes():
    # Match the last R09 road segment exactly at the seam. Include the
    # gentle Hongda jog on the southern approach, not the station bearing.
    a = radians(.5)
    yield 689., 0., 0., 108., 65., 14.
    yield 169.-533.*sin(a), -533.*cos(a), -90.5, 109., 64., 10.
    x, y = 169.+573.*sin(a), 573.*cos(a)
    yield x, y, degrees(atan2(y-453., x-177.)), 129., 64., 9.5


def _screen(mb, trees, axis, seed):
    s, r, heading, radius, angle, half = axis
    a = radians(heading)
    length = radius*radians(angle)
    rng = Random(seed)
    divided = half > 12

    def pt(t, right=0.):
        theta = a-t/radius
        x = s+radius*sin(a)-(radius+right)*sin(theta)
        y = r-radius*cos(a)+(radius+right)*cos(theta)
        return _line_point(RJ_ORIGIN, RJ_BRG, x, y)

    # Use concentric arcs so even the first and last cuts stay square.
    def strip(left, right, base, top, mat):
        def cross(t):
            return (*pt(t, left), top), (*pt(t, right), top)
        l, q = cross(0.)
        for i in range(1, 25):
            p, b = cross(length*i/24)
            mb.add_quad(q, b, p, l, mat, uv_scale_m=4.)
            if top-base > .032:
                mb.add_quad((*l[:2], base), (*p[:2], base), p, l, mat, flip=True)
                mb.add_quad((*b[:2], base), (*q[:2], base), q, b, mat, flip=True)
            l, q = p, b

    z = .018 if divided else .015
    strip(-half, half, -.061, z, "asphalt_road")
    if divided:
        strip(-1.6, 1.6, z, .2, "curb_granite")
        strip(-1.3, 1.3, .2, .26, "median_grass")
        strip(-.61, .61, .26, .71, "foliage_dark")
        for k in range(12):
            t = 4.+k*9.8
            far_tree(trees, *pt(t), .71, rng.uniform(6.5, 9.6), rng.uniform(.8, 1.35))
    # Soft verges, with a hedge behind the pedestrian path and irregular
    # gaps between winter crowns. All tree roots stay outside the lanes.
    verge = 5.6 if divided else 2.66
    for sign in (-1, 1):
        def band(u, w, low, high, mat):
            strip(sign*u-w/2, sign*u+w/2, low, high, mat)
        band(half+verge/2, verge, -.064, .16, "sidewalk_paver")
        band(half+verge+1.32, 2.64, -.064, .108, "median_grass")
        band(half+verge+1.47, 1.49, .108, 1.22, "foliage_dark")
        band(10.42 if divided else 7.2, .17, z, z+.007, "road_marking_white")
        band(1.85 if divided else .27, .16, z, z+.007, "road_marking_yellow")
        count = 15 if sign > 0 else 11
        for j in range(count):
            t = (j+rng.uniform(.21, .84))*length/count
            pos = sign*(half+verge*.53+rng.uniform(-.37, .36))
            far_tree(trees, *pt(t, pos), .15, rng.uniform(8.2, 13.9), rng.uniform(2.5, 3.54))
        for j in range(4):
            t = (j+.34)*length/4
            h = 8.9 if divided else 7.35
            p = pt(t, sign*(half+.42))
            mb.add_cylinder(*p, .16, .123, .067, h, "metal_dark", segments=6)
            bearing = RJ_BRG+heading-angle*t/length
            q = _line_point(p, bearing, 0., -sign*1.27)
            mb.add_box(*q, h+.043, .121, 2.57, .143, _GREY, bearing_deg=bearing, bottom=True)
            q = _line_point(p, bearing, 0., -sign*2.53)
            mb.add_box(*q, h-.054, .39, .88, .16, _DARK, bearing_deg=bearing, bottom=True)


def finish_horizon(scene, folder):
    """Append only distant context. Keep masked foliage separate from buildings."""
    if any(row["id"] == _ID for row in scene["custom_meshes"]):
        return
    mb, trees = MeshBuilder(_ID), MeshBuilder(_PLANTING)
    _campus(mb)
    for j, axis in enumerate(_axes()):
        _screen(mb, trees, axis, 21470+j)
    # Small winter poplars in the wedge between the two offset roof lines.
    for s, r, height, radius in ((775., -3.5, 12.8, 1.64), (771.6, -4.6, 9.3, 1.37)):
        far_tree(trees, *_line_point(RJ_ORIGIN, RJ_BRG, s, r), -.06, height, radius)
    for mesh, section, category, parent in (
            (mb, "buildings", "building", "beijing_etown_buildings"),
            (trees, "vegetation", "vegetation", "beijing_trees")):
        missing = set(mesh.materials_used)-scene["materials"].keys()
        if missing:
            raise ValueError(f"Missing horizon materials: {sorted(missing)}")
        actor = next(a for a in scene[section] if a.get("mesh_id") == parent)
        path = f"meshes/{mesh.name}.obj"
        mesh.export_obj(Path(folder)/path)
        scene["custom_meshes"].append(dict(id=mesh.name, obj_path=path, category=category,
                                           source="generated", materials=mesh.materials_used))
        scene[section].append(dict(actor, id=mesh.name, mesh_id=mesh.name, source="generated",
                                   tags=["distant_campus"], material_overrides={}))
        for key in ("r21_meshes", "r09_import_normals"):
            scene.setdefault(key, []).append(mesh.name)
    scene.setdefault("nanite_meshes", []).append(_ID)
