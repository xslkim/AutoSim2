"""Distant, visually inferred Yizhuang context. All dimensions are in RJ metres."""
from __future__ import annotations

from collections.abc import Callable
from math import cos, radians, sin, tau
from random import Random

from autosim2.citygen.mesh_builder import MeshBuilder, Vec2


# Clear of the existing R06 parcels and all three avenue corridors. The long
# side of each low building follows the industrial street it fronts. Higher
# secondary volumes are set back a block to keep the station silhouette legible.
_LOTS = (
    # Rongjing northeast, through the opening beneath the footbridge.
    (286, -33, 49, 16, 13), (353, -36, 49, 21, 16),
    (332, 31, 55, 15, 12), (405, 43, 54, 26, 18),
    (456, -44, 51, 32, 21), (470, 37, 45, 25, 13),
    (523, -44, 54, 33, 29), (551, 44, 62, 33, 18),
    (612, -49, 65, 44, 19), (631, 46, 55, 32, 27),
    (430, -127, 39, 46, 49), (482, -103, 36, 41, 56),
    (433, 142, 46, 32, 39), (499, 100, 35, 44, 54),
    # The approach beyond Ronghua, southwest of the mall.
    (-263, 35, 56, 20, 16), (-291, -32, 48, 16, 13),
    (-343, 43, 57, 30, 22), (-367, -47, 64, 36, 17),
    (-423, 35, 57, 22, 19), (-450, -49, 48, 38, 25),
    (-493, 66, 44, 47, 43), (-257, 120, 41, 39, 42),
    (-332, -129, 43, 37, 39), (-392, -100, 54, 36, 31),
    # Hongda north and south. The elevated line is to the west of this road.
    (206, -296, 45, 56, 18), (134, -288, 24, 51, 15),
    (129, -363, 35, 52, 26), (201, -370, 31, 50, 21),
    (217, -452, 42, 53, 29), (125, -436, 38, 48, 19),
    (57, -328, 44, 43, 42), (286, -289, 54, 39, 38),
    (204, 272, 26, 50, 15), (131, 318, 12, 39, 13),
    (141, 426, 33, 57, 16), (223, 433, 44, 61, 21),
    (134, 503, 37, 59, 22), (206, 512, 25, 56, 17),
    (75, 428, 46, 45, 44), (288, 406, 41, 40, 47),
    # Staggered second rows behind the campus rather than a skyline wall.
    (-205, -254, 49, 38, 32), (-71, -312, 50, 33, 26),
    (-202, 286, 54, 34, 35), (-68, 341, 56, 29, 28),
    (350, -238, 47, 44, 27), (398, 259, 48, 48, 33),
)


def add_context(mb: MeshBuilder, xy: Callable[[float, float], Vec2], bearing: float, winter_branches=False) -> None:
    """Continue the road surface and roadside layers outside the playable block."""
    rng = Random(901847)
    grey, light = "concrete_medium", "office_facade_light"
    dark, green = "foliage_dark", "foliage_green"

    def box(s, r, z, length, width, height, material, uv=3.8):
        mb.add_box(*xy(s, r), z, length, width, height, material,
                   bearing_deg=bearing, uv_scale_m=uv)

    # Pale industrial blocks with horizontal glazing, plant rooms and roof caps.
    # Opaque facade maps retain their window grid at long viewing distances.
    for i, (s, r, length, width, h) in enumerate(_LOTS):
        skin = (light, "white_plaster_aged", "office_facade_warm", light)[i % 4]
        box(s, r, -.065, length, width, 3.865, grey)
        if h <= 22:
            n = max(2, round((h-3.8)/3.85))
            step = (h-3.8)/n
            for k in range(n):
                z = 3.8 + k*step
                box(s, r, z, length, width, step*.43, skin)
                box(s, r, z+step*.43, length-.34, width-.34, step*.57,
                    "bj_office_window_glass", 3.)
            for edge in (-1, 1):
                box(s+edge*(length/2-.71), r, 3.8, 1.18, width-.06, h-3.8, skin)
        else:
            facade = ("bj_tower_grid_grey", "bj_office_stone_glass",
                      "bj_curtain_wall_blue", "bj_office_stone_glass")[i % 4]
            box(s, r, 3.8, length, width, h-3.8, facade, 4.1)
            box(s+length*.22, r, 3.8, 1.46, width+.44, h-3.8, skin)
        box(s, r, h, length+.42, width+.42, .68, skin)
        box(s-length*.13, r+width*.1, h+.68, length*.37, width*.5,
            rng.uniform(1.4, 3.1), grey)

    # Continue the two most visible approaches past the original abrupt mesh
    # edges, preserving the existing lane widths and keeping the axes open.
    for near, far in ((360., 689.), (-260., -538.)):
        center, span = (near+far)*.5, abs(far-near)
        box(center, 0., -.061, span, 28., .079, "asphalt_road", 5.)
        box(center, 0., .018, span, 3.2, .182, "curb_granite")
        box(center, 0., .20, span, 2.6, .06, "median_grass")
        box(center, 0., .26, span, 1.22, .45, dark)
        for side in (-1, 1):
            box(center, side*16.8, -.061, span, 5.6, .221, "sidewalk_paver")
            box(center, side*1.85, .018, span, .15, .007, "road_marking_yellow")
            box(center, side*10.42, .018, span, .17, .007, "road_marking_white")
            box(center, side*20.95, -.061, span, 2.69, .17, "median_grass")
        for j in range(8):
            # Slender stems on the landscaped median only, outside existing roads.
            pos = near+(1 if far > near else -1)*(24.+j*33.)
            box(pos, 0., .71, .106, .106, 7.85, "metal_dark")
            for side in (-1, 1):
                box(pos, side*1.48, 8.43, .094, 3., .094, "metal_silver_clad")
                box(pos, side*2.89, 8.34, .42, 1.05, .22, "metal_dark")

    # Hongda continues through the narrow gap between the two pre-existing
    # southern parcels. A shallow alignment shift keeps both frontages clear.
    delta = radians(90.+bearing-147.8)
    def hd(t, right=0.):
        return xy(169.+t*sin(delta)-right*cos(delta), t*cos(delta)+right*sin(delta))

    for points, width in (([hd(-260.), hd(-533.)], 20.),
                          ([hd(280.), hd(290.), xy(178., 324.), xy(182., 347.),
                            xy(182., 394.), xy(177., 453.), hd(573.)], 19.)):
        mb.add_ribbon_strip(points, width, -.061, .015, "asphalt_road", uv_scale_m=5.)
        for side in (-1, 1):
            mb.add_ribbon_strip(points, .18, .015, .022, "road_marking_yellow",
                                offset_right_m=.27*side)
            mb.add_ribbon_strip(points, .17, .015, .022, "road_marking_white",
                                offset_right_m=7.2*side)

    # Irregular, opaque crowns at long range. Two interlocking masses with
    # independent tilts avoid the repeated round silhouette of a single sphere.
    def tree(s, r, z, height, radius):
        x, y = xy(s, r)
        if winter_branches:
            from .a1_r15_district import far_tree
            return far_tree(mb,x,y,z,height,radius)
        mb.add_cylinder(x, y, z, .145, .081, height*.66, "tree_bark",
                        segments=5, cap_top=False)
        phase = rng.random()*tau
        for k in range(2):
            phi = phase + k*2.56
            cx, cy = x+cos(phi)*k*radius*.58, y+sin(phi)*k*radius*.58
            rw = radius*(1.-.34*k)
            rings = []
            for u, w in ((.37,.52), (.63,1.), (.94,.45)):
                ring = []
                for j in range(5):
                    a = phi+j*tau/5.+u*.29
                    v = rw*w*rng.uniform(.81, 1.12)
                    ring.append((cx+v*cos(a), cy+v*sin(a),
                                 z+height*(u-.065*k+rng.uniform(-.062,.062))))
                rings.append(ring)
            mb.add_loft(rings, dark if rng.random() < .46 else green,
                        cap_start=True, cap_end=True, uv_scale_m=1.8)

    # Extend only the distant portions of the tree lines. The near rows are
    # part of the separate street tree mesh and remain untouched.
    for side in (-1, 1):
        for start, stop, step in ((251., 678., 10.), (-238., -534., -10.)):
            for j in range(int((stop-start)/step)):
                s = start+step*j+rng.uniform(-1.4, 1.4)
                r = side*rng.uniform(16.1, 17.6)
                tree(s, r, .15, rng.uniform(7.5, 11.4), rng.uniform(2.6, 3.8))
        for start, stop, step in ((-189., -524., -10.), (247., 567., 10.)):
            for j in range(int((stop-start)/step)):
                t = start+step*j+rng.uniform(-1.2, 1.2)
                if 282. < t < 404.:
                    continue
                s = 169.+t*sin(delta)+side*rng.uniform(12.6, 13.6)
                if t >= 404.:
                    s += max(0., 8.-.077*(t-404.))
                width = rng.uniform(2.3, 3.4)
                if side > 0 and -263. < t < -210.:
                    # Narrow planting strip beside the R06 north parcel.
                    s, width = 178.62, 1.64
                tree(s, t, -.063, rng.uniform(7.1, 10.8), width)

    # Staggered deeper planting gives a dark base behind the lighter street
    # trees, with gaps at the campus entrances and the glazing left visible.
    for a, b, r in ((257., 302., 23.), (302., 370., -20.6),
                    (384., 443., 23.), (447., 498., -24.),
                    (533., 621., -23.), (-319., -241., 21.),
                    (-443., -326., -23.), (-514., -452., 26.)):
        for j in range(int((b-a)/8.)):
            s = a+4.+8*j+rng.uniform(-.92, .92)
            tree(s, r, -.063, rng.uniform(8.6, 13.4), rng.uniform(2.2, 3.0))

    # Narrow upright trees only on new planted islands, between lighting poles.
    # No furniture is placed on a carriageway or over the crossing sight lines.
    for start, direction in ((360., 1.), (-260., -1.)):
        for j in range(7):
            for offset in (8., 16.):
                tree(start+direction*(offset+j*33.), 0., .7,
                     rng.uniform(6.2, 9.3), rng.uniform(.77, 1.06))
