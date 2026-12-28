"""BJ08 H02 `shangdi-five`: Exact X=-13000 Oblique Seam Alignment, 6th-7th St Grid & Campus Driveways.

BJ08 Upgrades:
  1. Exact `X = -13000.0` East Boundary Oblique Slicing (`先延长再裁至格界，不收缩`):
     - `sd4` (`上地四街 w26388408`): center `(-13000.0, 14073.862)`, `246.94 deg` westbound one-way,
       perp width `10.40 m` (`Y in [14068.210, 14079.514]`, `Z = 0.00 m`).
     - `chuangye` (`创业路 w25873850`): center `(-13000.0, 14283.769)`, `155.53 deg` southbound one-way
       per OSM node order (pending field sign verification), perp width `11.00 m` (`Y in [14270.491, 14297.047]`).
     - `sd5` (`上地五街 w27209719`): center `(-13000.0, 14403.108)`, `66.09 deg` eastbound one-way,
       perp width `10.40 m` (`Y in [14397.420, 14408.796]`, `Z = 0.00 m`).
  2. Preserves exact `Y = 14000.0` dual-carriageway Information Rd seam with H01 (`w22800022` & `w40367328`).
  3. Adds Shangdi 6th St (`w402093630` / `w25895783`), Shangdi 7th St (`w26152139` / `w25659820`),
     full Chuangye Rd (`w25873850` + `w1248847065`), and campus vehicle driveway throats (`车行口`) along
     Information Rd & Chuangye Rd with `0.0 m2` raised-apron road overlap.
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-13150.0, 14350.0, 0.0)
# Exact tile boundary clip [-14000.0, 14000.0, -13000.0, 15000.0] so 1 cm seam probes hit Z=0 asphalt!
TILE_WORLD = sbox(-14000.0, 14000.0, -13000.0, 15000.0)

W_SLOPE_S = -72.29 / 160.49
E_SLOPE_S = -69.71 / 160.75
W_COS = math.cos(math.radians(155.75 - 180.0))
E_COS = math.cos(math.radians(360.0 - 336.56))

# Shangdi 5th St (`w27209719`) west-of-Chuangye local axis (`P5_0 -> P5_1`)
P5_0 = (-13179.417, 14322.060)
P5_1 = (-13045.188, 14383.074)
_DX5, _DY5 = P5_1[0] - P5_0[0], P5_1[1] - P5_0[1]
_LEN5 = math.hypot(_DX5, _DY5)
T5 = (_DX5 / _LEN5, _DY5 / _LEN5)
N5 = (-T5[1], T5[0])
YAW5 = math.atan2(T5[1], T5[0])

# Shangdi 5th St east-of-Chuangye segment (`P5_1 -> P5_2`, exact 66.09 deg crossing X=-13000 at Y=14403.108!)
P5_2 = (-12918.858, 14439.080)
_DX5E, _DY5E = P5_2[0] - P5_1[0], P5_2[1] - P5_1[1]
_LEN5E = math.hypot(_DX5E, _DY5E)
T5E = (_DX5E / _LEN5E, _DY5E / _LEN5E)
N5E = (-T5E[1], T5E[0])
YAW5E = math.atan2(T5E[1], T5E[0])


def pt5(s_along: float, v_left: float) -> tuple[float, float]:
    return (P5_0[0] + s_along * T5[0] + v_left * N5[0], P5_0[1] + s_along * T5[1] + v_left * N5[1])


def emit_world_poly(root, geom, z0: float, z1: float, mat: int, clip_box=TILE_WORLD) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_box)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def emit_world_paint(root, geom, z: float, mat: int, clip_box=TILE_WORLD) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_box)
    if c.is_empty:
        return
    root.paint_shapely(translate(c, xoff=-ox, yoff=-oy), z, mat)


INFO_WEST_PTS = [
    (-13055.055, 14000.0),
    (-13074.42, 14042.99),
    (-13163.61, 14242.13),
    (-13196.17, 14314.82),
    (-13257.95, 14453.40),
    (-13315.70, 14585.90),
    (-13435.30, 14843.50),
    (-13502.868, 15000.0),
]

INFO_EAST_PTS = [
    (-13035.745, 14000.0),
    (-13057.21, 14049.50),
    (-13133.56, 14219.77),
    (-13179.42, 14322.06),
    (-13241.66, 14460.00),
    (-13301.50, 14592.70),
    (-13425.50, 14859.50),
    (-13486.822, 15000.0),
]

# Extended OSM centerlines straddling X = -13000.0 (extended >= 80 m past X = -13000 before clipping!)
SD4_EXT_LINE = LineString([
    (-13220.924, 13995.329),
    (-13074.417, 14042.985),
    (-13057.211, 14049.503),
    (-12919.985, 14107.929),
])

CHUANGYE_EXT_LINE = LineString([
    (-13333.100, 15026.800),
    (-13286.000, 14914.800),
    (-13282.574, 14908.314),
    (-13216.458, 14772.385),
    (-13165.235, 14654.610),
    (-13045.188, 14383.074),
    (-12919.985, 14107.929),
])

SD5_EAST_EXT_LINE = LineString([
    (-13045.188, 14383.074),
    (-12918.858, 14439.080),
])


def _offset_corridor(pts: list[tuple[float, float]], u_right: float, u_left: float) -> Polygon:
    """Build exact ribbon polygon between perp offsets [u_right, u_left] (u > 0 ENE, u < 0 WSW)."""
    left_side, right_side = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == len(pts) - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy)
        nx, ny = dy / ln, -dx / ln
        if i in (0, len(pts) - 1):
            cos_a = ny
            left_side.append((x + u_right / cos_a, y))
            right_side.append((x + u_left / cos_a, y))
        else:
            left_side.append((x + u_right * nx, y + u_right * ny))
            right_side.append((x + u_left * nx, y + u_left * ny))
    return Polygon(left_side + list(reversed(right_side)))


def _arrow_world(root, wx: float, wy: float, bearing_deg: float, mat: int, right_branch: bool = False) -> None:
    if not (-13996.0 <= wx <= -13004.0 and 14004.0 <= wy <= 14996.0):
        return
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0036
    sc.quad((-2.0, -0.13, z), (1.0, -0.13, z), (1.0, 0.13, z), (-2.0, 0.13, z), mat)
    sc.poly3d(((1.0, -0.44, z), (2.3, 0.0, z), (1.0, 0.44, z)), mat)
    if right_branch:
        sc.quad((-0.4, -0.76, z), (0.15, -0.76, z), (0.15, -0.13, z), (-0.4, -0.13, z), mat)
        sc.poly3d(((-0.70, -0.76, z), (-0.12, -1.42, z), (0.44, -0.76, z)), mat)


def build_street(ir, root) -> None:
    rng = Random(60201)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SD5_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#3c3f44", rough=0.84, kind="asphalt")
    asphalt_info = mat("AsphaltInfo", "#3a3d42", rough=0.84, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#32353a", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#36383d", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#232528", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    ramp_paver = mat("DrivewayPaver", "#9d9a92", rough=0.76)
    apron_lot = mat("ApronLot", "#87847d", rough=0.83)
    courtyard_asph = mat("CourtyardAsphalt", "#4d5056", rough=0.82, kind="asphalt")
    brick_red = mat("PermeableRedBrick", "#98695e", rough=0.80)
    sidewalk_grey = mat("SidewalkGrey", "#96938c", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e6e3d8", rough=0.58, kind="paint")
    paint_yellow = mat("NoParkYellow", "#d8a42e", rough=0.58, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade across [-14, 14] strictly below Z = -0.02 m
    emit_world_poly(root, TILE_WORLD, -0.32, -0.030, subgrade)

    # 2. Construct All Z = 0.00 m Road Corridors & Exact X = -13000 Oblique Extensions FIRST!
    west_carr = _offset_corridor(INFO_WEST_PTS, -8.60, 5.00)
    east_carr = _offset_corridor(INFO_EAST_PTS, -5.00, 8.60)
    med_corridor = Polygon(
        [(x + 5.00 / W_COS, y) for x, y in INFO_WEST_PTS]
        + list(reversed([(x - 5.00 / E_COS, y) for x, y in INFO_EAST_PTS]))
    )
    junc_4th = med_corridor.intersection(sbox(-13600.0, 14034.5, -13000.0, 14058.5)).buffer(1.2)
    junc_5th = med_corridor.intersection(sbox(-13600.0, 14303.5, -13000.0, 14333.5)).buffer(1.5)
    junc_6th = med_corridor.intersection(sbox(-13600.0, 14576.0, -13000.0, 14602.0)).buffer(1.5)
    junc_7th = med_corridor.intersection(sbox(-13600.0, 14835.0, -13000.0, 14876.0)).buffer(1.8)

    # Three exact X = -13000 crossing roads (`sd4` 10.4 m, `chuangye` 11.0 m, `sd5` 10.4 m) extended before clipping!
    sd4_poly = SD4_EXT_LINE.buffer(5.20, cap_style=2, join_style=2)
    chuangye_poly = CHUANGYE_EXT_LINE.buffer(5.50, cap_style=2, join_style=2)
    sd5_east_seam_poly = SD5_EAST_EXT_LINE.buffer(5.20, cap_style=2, join_style=2)

    sd5_west = LineString([(-13467.0, 14191.65), (-13333.81, 14252.79), (-13196.17, 14314.82), P5_0]).buffer(5.20, cap_style=2)
    sd5_mid_poly = Polygon([pt5(-6.0, -5.40), pt5(149.0, -5.40), pt5(149.0, 5.00), pt5(-6.0, 5.00)])
    fillet_5th_info = Polygon([(-13167.5, 14293.0), (-13155.2, 14298.8), pt5(22.0, -5.40), P5_0])
    # Flared intersection corners at Shangdi 5th St x Chuangye Rd (`(-13045.188, 14383.074)`, foreground of `Route_01`!)
    chuangye_5th_flare = Polygon([pt5(136.5, -9.2), pt5(158.0, -9.2), pt5(158.0, 9.2), pt5(136.5, 9.2)])

    # Shangdi 6th St (`w402093630` + `w25895783`), Shangdi 7th St (`w26152139` + `w25659820`) & Kaituo Rd (`w200959832`)
    sd6_line = LineString([(-13590.8, 14462.1), (-13456.6, 14524.7), (-13315.7, 14585.9), (-13301.5, 14592.7), (-13165.24, 14654.61), (-13024.6, 14714.1)])
    sd6_poly = sd6_line.buffer(5.20, cap_style=2)
    sd7_line = LineString([(-13704.0, 14723.1), (-13435.3, 14843.5), (-13425.5, 14859.5), (-13282.57, 14908.31), (-13152.4, 14947.9)])
    sd7_poly = sd7_line.buffer(7.50, cap_style=2)
    kaituo_poly = LineString([(-13220.92, 13995.33), (-13333.81, 14252.79), (-13456.6, 14524.7), (-13577.5, 14783.6)]).buffer(5.20, cap_style=2)

    # Campus vehicle access driveway throats (`车行口`, Z = 0.00 m asphalt pockets breaking curbs cleanly!)
    campus_throats = unary_union([
        # Information Rd east campus gates (`Y ~ 14195`, `Y ~ 14475`, `Y ~ 14695`)
        LineString([(-13122.0, 14195.0), (-13098.0, 14205.5)]).buffer(4.2, cap_style=2),
        LineString([(-13248.0, 14474.0), (-13222.0, 14485.0)]).buffer(4.2, cap_style=2),
        LineString([(-13352.0, 14696.0), (-13325.0, 14708.0)]).buffer(4.2, cap_style=2),
        # Information Rd west campus gates (`Y ~ 14135`, `Y ~ 14410`)
        LineString([(-13168.0, 14232.0), (-13194.0, 14221.0)]).buffer(4.0, cap_style=2),
        LineString([(-13256.0, 14418.0), (-13284.0, 14406.0)]).buffer(4.2, cap_style=2),
        # Chuangye Rd east & west campus gates (`(-13022, 14332)` for `w915670820` courtyard & `(-13098, 14500)`)
        LineString([(-13022.5, 14333.0), (-12994.0, 14345.5)]).buffer(4.0, cap_style=2),
        LineString([(-13098.0, 14500.0), (-13072.0, 14512.0)]).buffer(4.2, cap_style=2),
    ])

    info_roads = unary_union([west_carr, east_carr, junc_4th, junc_5th, junc_6th, junc_7th])
    branch_roads = unary_union([
        sd4_poly, chuangye_poly, sd5_east_seam_poly, sd5_west, sd5_mid_poly,
        fillet_5th_info, chuangye_5th_flare, sd6_poly, sd7_poly, kaituo_poly, campus_throats,
    ])
    road_union = unary_union([info_roads, branch_roads])

    emit_world_poly(root, info_roads, -0.06, 0.0, asphalt_info)
    emit_world_poly(root, branch_roads.difference(info_roads), -0.06, 0.0, asphalt)

    # 3. Sidewalks, Granite Curbs (flush to X = -13000.0!), Central Medians & Sloped Gate Ramps
    sw_polys = []
    curb_polys = []

    iw_curb_full = _offset_corridor(INFO_WEST_PTS, -8.88, -8.60).difference(road_union.buffer(0.02))
    iw_sw_full = _offset_corridor(INFO_WEST_PTS, -13.00, -8.88).difference(road_union.buffer(0.02))
    ie_curb_full = _offset_corridor(INFO_EAST_PTS, 8.60, 8.88).difference(road_union.buffer(0.02))
    ie_sw_full = _offset_corridor(INFO_EAST_PTS, 8.88, 13.00).difference(road_union.buffer(0.02))
    emit_world_poly(root, iw_curb_full, -0.02, 0.156, curb_granite)
    emit_world_poly(root, iw_sw_full, -0.02, 0.150, sidewalk_grey)
    emit_world_poly(root, ie_curb_full, -0.02, 0.156, curb_granite)
    emit_world_poly(root, ie_sw_full, -0.02, 0.150, brick_red)
    curb_polys.extend([iw_curb_full, ie_curb_full])
    sw_polys.extend([iw_sw_full, ie_sw_full])

    # Extended Curbs & Red Permeable-Brick Sidewalks on `sd4`, `chuangye`, and `sd5_east` (sliced flush at X = -13000.0!)
    for ext_ln, hw in ((SD4_EXT_LINE, 5.20), (CHUANGYE_EXT_LINE, 5.50), (SD5_EAST_EXT_LINE, 5.20)):
        c_ring = ext_ln.buffer(hw + 0.28, cap_style=2, join_style=2).difference(road_union.buffer(0.02))
        s_ring = ext_ln.buffer(hw + 3.80, cap_style=2, join_style=2).difference(ext_ln.buffer(hw + 0.28, cap_style=2, join_style=2)).difference(road_union.buffer(0.02))
        emit_world_poly(root, c_ring, -0.02, 0.155, curb_granite)
        emit_world_poly(root, s_ring, -0.02, 0.148, brick_red)
        curb_polys.append(c_ring)
        sw_polys.append(s_ring)

    # Central Median Green Islands along Information Rd (broken cleanly at 4th, 5th, 6th & 7th St!)
    med_polys = []
    for y_m0, y_m1 in ((14000.0, 14034.5), (14058.5, 14303.5), (14333.5, 14576.0), (14602.0, 14835.0), (14876.0, 15000.0)):
        mp = med_corridor.intersection(sbox(-13600.0, y_m0, -13000.1, y_m1))
        if not mp.is_empty:
            med_polys.append(mp)
            emit_world_poly(root, mp, -0.02, 0.180, curb_granite)
            emit_world_poly(root, mp.buffer(-0.28), 0.16, 0.200, hedge_soil)

    # Right-Turn Channelizing Island at 5th St East Mouth (`N02-WJ-F/R`)
    chan_island = Polygon([(-13167.2, 14306.8), (-13162.8, 14309.0), (-13166.5, 14315.2)])
    emit_world_poly(root, chan_island, -0.02, 0.150, curb_granite)
    emit_world_poly(root, chan_island.buffer(-0.22), -0.01, 0.155, brick_red)
    med_polys.append(chan_island)

    # Shangdi 5th St West-of-Chuangye Sidewalks (`s in [6..138]`, preserving `SD_03_*` foreground!)
    cp_s = Polygon([pt5(11.0, -5.68), pt5(138.0, -5.68), pt5(138.0, -5.40), pt5(11.0, -5.40)]).difference(road_union.buffer(0.02))
    sp_s = Polygon([pt5(11.0, -9.20), pt5(138.0, -9.20), pt5(138.0, -5.68), pt5(11.0, -5.68)]).difference(road_union.buffer(0.02))
    tp_s = Polygon([pt5(11.0, -7.45), pt5(138.0, -7.45), pt5(138.0, -7.12), pt5(11.0, -7.12)]).difference(road_union.buffer(0.02))
    emit_world_poly(root, cp_s, -0.02, 0.155, curb_granite)
    emit_world_poly(root, sp_s, -0.02, 0.148, brick_red)
    emit_world_poly(root, tp_s, 0.147, 0.152, tactile_yel)
    curb_polys.append(cp_s)
    sw_polys.append(sp_s)

    for s0_nw, s1_nw in ((6.0, 44.8), (62.8, 138.0)):
        cp_n = Polygon([pt5(s0_nw, 5.00), pt5(s1_nw, 5.00), pt5(s1_nw, 5.28), pt5(s0_nw, 5.28)]).difference(road_union.buffer(0.02))
        sp_n = Polygon([pt5(s0_nw, 5.28), pt5(s1_nw, 5.28), pt5(s1_nw, 8.80), pt5(s0_nw, 8.80)]).difference(road_union.buffer(0.02))
        emit_world_poly(root, cp_n, -0.02, 0.155, curb_granite)
        emit_world_poly(root, sp_n, -0.02, 0.148, brick_red)
        curb_polys.append(cp_n)
        sw_polys.append(sp_n)

    gate_ramp_world = Polygon([pt5(44.8, 5.00), pt5(62.8, 5.00), pt5(62.8, 11.55), pt5(44.8, 11.55)])
    courtyard_world = Polygon([pt5(41.0, 11.50), pt5(95.0, 11.50), pt5(95.0, 29.80), pt5(41.0, 29.80)])

    carve_out = unary_union([
        road_union.buffer(0.06),
        unary_union(curb_polys).buffer(0.01),
        unary_union(sw_polys).buffer(0.01),
        unary_union(med_polys).buffer(0.02),
        gate_ramp_world.buffer(0.02),
        courtyard_world.buffer(0.02),
    ])
    parcel_apron = TILE_WORLD.difference(carve_out)
    emit_world_poly(root, parcel_apron, -0.02, 0.140, apron_lot)

    # 4. Gaoli 2000 Sloped Gate Driveway Ramp & Flush Courtyard (`SD_detail_02` & `N02-GL-F/R`)
    s5_scope = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    s5_scope.box((53.8, 5.12, 0.011), (18.0, 0.24, 0.024), curb_granite)
    apron_pts = [
        (44.8, 5.22, 0.024), (62.8, 5.22, 0.024), (62.8, 11.52, 0.140), (44.8, 11.52, 0.140),
        (44.8, 5.22, -0.06), (62.8, 5.22, -0.06), (62.8, 11.52, -0.06), (44.8, 11.52, -0.06),
    ]
    s5_scope.mesh(apron_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), ramp_paver)
    for s_chk in (44.86, 62.74):
        chk_pts = [
            (s_chk - 0.12, 5.24, 0.150), (s_chk + 0.12, 5.24, 0.150), (s_chk + 0.12, 11.50, 0.144), (s_chk - 0.12, 11.50, 0.144),
            (s_chk - 0.12, 5.24, -0.03), (s_chk + 0.12, 5.24, -0.03), (s_chk + 0.12, 11.50, -0.03), (s_chk - 0.12, 11.50, -0.03),
        ]
        s5_scope.mesh(chk_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), curb_granite)
    for sj_ap in (49.3, 53.8, 58.3):
        s5_scope.box((sj_ap, 8.38, 0.082), (0.04, 6.1, 0.048), curb_granite)

    emit_world_poly(root, courtyard_world, -0.02, 0.140, courtyard_asph)
    for kp_in in range(5):
        s5_scope.box((54.5 + kp_in * 2.8, 18.6, 0.141), (0.10, 4.8, 0.003), paint_white)

    # 5. Information Rd Markings (`Y = 14000..15000`), 4th/5th/6th/7th St Crosswalks, and Seam Road Markings!
    junc_gaps = unary_union([junc_4th.buffer(3.0), junc_5th.buffer(4.0), junc_6th.buffer(3.5), junc_7th.buffer(4.0)])
    for u_off in (-5.80, 4.72):
        emit_world_paint(root, _offset_corridor(INFO_WEST_PTS, u_off - 0.075, u_off + 0.075).difference(junc_gaps), 0.0034, paint_white)
    for u_off in (-4.72, 5.80):
        emit_world_paint(root, _offset_corridor(INFO_EAST_PTS, u_off - 0.075, u_off + 0.075).difference(junc_gaps), 0.0034, paint_white)
    for u_d in (-2.20, 1.40):
        w_rib = _offset_corridor(INFO_WEST_PTS, u_d - 0.065, u_d + 0.065).difference(junc_gaps)
        e_rib = _offset_corridor(INFO_EAST_PTS, -u_d - 0.065, -u_d + 0.065).difference(junc_gaps)
        for y_d in range(14002, 14996, 10):
            band = sbox(-13650.0, float(y_d), -13000.1, float(y_d + 4))
            emit_world_paint(root, w_rib.intersection(band), 0.0034, paint_white)
            emit_world_paint(root, e_rib.intersection(band), 0.0034, paint_white)

    for y_zc, x_c0 in ((14032.5, -13058.0), (14299.5, -13179.0), (14335.5, -13195.0), (14572.5, -13301.0)):
        for kz in range(-6, 7):
            zx = x_c0 + kz * 1.65
            emit_world_paint(root, sbox(zx - 0.28, y_zc - 1.9, zx + 0.28, y_zc + 1.9).intersection(info_roads.buffer(-0.4)), 0.0036, paint_white)

    # 5th St East Mouth Crosswalk & Continuous Right/Left Edge Lines (`SD_03_axis` & `Route_01`!)
    for kv_z in range(-5, 5):
        vz = kv_z * 0.95 + 0.20
        s5_scope.quad((5.5, vz - 0.24, 0.0036), (9.3, vz - 0.24, 0.0036), (9.3, vz + 0.24, 0.0036), (5.5, vz + 0.24, 0.0036), paint_white)

    s5_scope.quad((11.5, -2.86, 0.0035), (138.0, -2.86, 0.0035), (138.0, -2.73, 0.0035), (11.5, -2.73, 0.0035), paint_white)
    for sa_l, sb_l in ((11.5, 43.8), (63.4, 138.0)):
        s5_scope.quad((sa_l, 2.66, 0.0035), (sb_l, 2.66, 0.0035), (sb_l, 2.78, 0.0035), (sa_l, 2.78, 0.0035), paint_white)
    for sg_d in range(45, 62, 3):
        s5_scope.quad((float(sg_d), 4.78, 0.0035), (float(sg_d + 1.4), 4.78, 0.0035),
                      (float(sg_d + 1.4), 4.90, 0.0035), (float(sg_d), 4.90, 0.0035), paint_white)

    # East-of-Chuangye 5th St (`SD5_EAST_EXT_LINE`, `66.09 deg`) edge lines (`±2.70 m`) sliced cleanly at X = -13000.0!
    cy_junc_box = chuangye_poly.buffer(3.2)
    for v_e5 in (-2.70, 2.70):
        ln_off = SD5_EAST_EXT_LINE.parallel_offset(abs(v_e5), "left" if v_e5 > 0 else "right")
        emit_world_paint(root, ln_off.buffer(0.065, cap_style=2).difference(cy_junc_box), 0.0035, paint_white)

    # Shangdi 4th St (`SD4_EXT_LINE`, `246.94 deg` westbound one-way) edge lines (`±2.70 m`) & westbound arrows
    for v_s4 in (-2.70, 2.70):
        ln_s4 = SD4_EXT_LINE.parallel_offset(abs(v_s4), "left" if v_s4 > 0 else "right")
        emit_world_paint(root, ln_s4.buffer(0.065, cap_style=2).difference(info_roads.buffer(2.5)), 0.0035, paint_white)
    _arrow_world(root, -13022.0, 14064.6, 246.94, paint_white)

    # Chuangye Rd (`CHUANGYE_EXT_LINE`, `155.53 deg` southbound one-way per OSM) edge lines (`±3.00 m`) & dashed lane line + arrows!
    cy_gaps = unary_union([sd5_mid_poly.buffer(3.0), sd5_east_seam_poly.buffer(3.0), sd6_poly.buffer(3.0), sd7_poly.buffer(3.0), campus_throats.buffer(1.0)])
    for v_cy in (-3.00, 3.00):
        ln_cy = CHUANGYE_EXT_LINE.parallel_offset(abs(v_cy), "left" if v_cy > 0 else "right")
        emit_world_paint(root, ln_cy.buffer(0.065, cap_style=2).difference(cy_gaps), 0.0035, paint_white)
    cy_center = CHUANGYE_EXT_LINE.buffer(0.06, cap_style=2).difference(cy_gaps)
    for y_cy in range(14275, 14990, 10):
        emit_world_paint(root, cy_center.intersection(sbox(-13400.0, float(y_cy), -13000.0, float(y_cy + 4))), 0.0035, paint_white)
    # Southbound (`155.53 deg`) directional arrows along Chuangye Rd north & south of 5th St (`Route_01` crossroad!)
    _arrow_world(root, -13054.5, 14403.5, 155.53, paint_white, right_branch=False)
    _arrow_world(root, -13031.5, 14353.0, 155.53, paint_white, right_branch=False)
    _arrow_world(root, -13012.0, 14310.2, 155.53, paint_white, right_branch=False)

    # Four-way zebra crosswalks at Shangdi 5th St x Chuangye Rd (`Route_01` immediate foreground!)
    for kv_c in range(-4, 5):
        vc = kv_c * 0.95
        s5_scope.quad((138.6, vc - 0.22, 0.0036), (141.8, vc - 0.22, 0.0036), (141.8, vc + 0.22, 0.0036), (138.6, vc + 0.22, 0.0036), paint_white)
    s5e_sc = root.child((P5_1[0] - ox, P5_1[1] - oy, 0.0), YAW5E)
    for kv_e in range(-4, 5):
        ve = kv_e * 0.95
        s5e_sc.quad((7.2, ve - 0.22, 0.0036), (10.4, ve - 0.22, 0.0036), (10.4, ve + 0.22, 0.0036), (7.2, ve + 0.22, 0.0036), paint_white)
    for s_ar_e in (18.0, 36.0):
        s5e_sc.quad((s_ar_e - 1.8, -0.13, 0.0036), (s_ar_e + 0.9, -0.13, 0.0036), (s_ar_e + 0.9, 0.13, 0.0036), (s_ar_e - 1.8, 0.13, 0.0036), paint_white)
        s5e_sc.poly3d(((s_ar_e + 0.9, -0.42, 0.0036), (s_ar_e + 2.2, 0.0, 0.0036), (s_ar_e + 0.9, 0.42, 0.0036)), paint_white)

    # 5th St Parking Stalls & Yellow Cross-Hatched Keep-Clear Boxes (`SD_03_axis` & `N02-GL-F/R`)
    for s_start, n_bays in ((16.0, 9), (106.5, 5)):
        s_end = s_start + n_bays * 6.0
        s5_scope.quad((s_start, -5.32, 0.0035), (s_end, -5.32, 0.0035), (s_end, -5.22, 0.0035), (s_start, -5.22, 0.0035), paint_white)
        for kp_r in range(n_bays + 1):
            sp_r = s_start + kp_r * 6.0
            s5_scope.quad((sp_r - 0.06, -5.32, 0.0035), (sp_r + 0.06, -5.32, 0.0035),
                          (sp_r + 0.06, -2.80, 0.0035), (sp_r - 0.06, -2.80, 0.0035), paint_white)

    s5_scope.quad((19.0, 4.82, 0.0035), (43.0, 4.82, 0.0035), (43.0, 4.92, 0.0035), (19.0, 4.92, 0.0035), paint_white)
    for kp_l in range(5):
        sp_l = 19.0 + kp_l * 6.0
        s5_scope.quad((sp_l - 0.06, 2.78, 0.0035), (sp_l + 0.06, 2.78, 0.0035),
                      (sp_l + 0.06, 4.92, 0.0035), (sp_l - 0.06, 4.92, 0.0035), paint_white)

    def yellow_hatch_box(s_a: float, s_b: float, v_a: float, v_b: float) -> None:
        z_y = 0.0036
        for va, vb in ((v_a, v_a + 0.10), (v_b - 0.10, v_b)):
            s5_scope.quad((s_a, va, z_y), (s_b, va, z_y), (s_b, vb, z_y), (s_a, vb, z_y), paint_yellow)
        step_h = 6.0
        cur = s_a
        while cur < s_b - 0.5:
            nxt = min(s_b, cur + step_h)
            s5_scope.quad((cur, v_a, z_y), (cur + 0.12, v_a, z_y), (cur + 0.12, v_b, z_y), (cur, v_b, z_y), paint_yellow)
            s5_scope.poly3d(((cur, v_a + 0.06, z_y), (cur + 0.14, v_a + 0.06, z_y), (nxt, v_b - 0.06, z_y), (nxt - 0.14, v_b - 0.06, z_y)), paint_yellow)
            s5_scope.poly3d(((cur, v_b - 0.06, z_y), (nxt - 0.14, v_a + 0.06, z_y), (nxt, v_a + 0.06, z_y), (cur + 0.14, v_b - 0.06, z_y)), paint_yellow)
            cur = nxt

    yellow_hatch_box(70.2, 106.2, -5.30, -2.90)
    yellow_hatch_box(63.8, 99.8, 2.84, 4.92)

    for s_ar in (16.5, 84.0, 128.0):
        s5_scope.quad((s_ar - 1.8, -0.13, 0.0036), (s_ar + 0.9, -0.13, 0.0036), (s_ar + 0.9, 0.13, 0.0036), (s_ar - 1.8, 0.13, 0.0036), paint_white)
        s5_scope.poly3d(((s_ar + 0.9, -0.42, 0.0036), (s_ar + 2.2, 0.0, 0.0036), (s_ar + 0.9, 0.42, 0.0036)), paint_white)

    worn_tracks(s5_scope, 10.0, 142.0, (-0.15,), asphalt_wear, seed=60202)
    worn_tracks(s5e_sc, 4.0, 42.0, (-0.10,), asphalt_wear, seed=60212)
    crack_seals(
        s5_scope,
        ((28.0, 1.2, 68.0, 0.9), (48.0, -1.8, 95.0, -1.5), (102.0, 0.4, 138.0, 0.7)),
        tar_seam,
        seed=60203,
    )
    iron_cover(s5_scope, 50.8, -0.35, cast_iron, drain_pit)
    iron_cover(s5_scope, 56.2, 4.35, cast_iron, drain_pit)
    for am_s, am_v, am_z in ((48.2, 9.6, 0.104), (57.2, 6.2, 0.044), (57.8, 7.3, 0.064)):
        mc = s5_scope.child((am_s, am_v, am_z))
        iron_cover(mc, 0.0, 0.0, cast_iron, drain_pit)

    for _ in range(10):
        sp = rng.uniform(15.0, 136.0)
        vp = rng.uniform(-2.3, 2.2)
        s5_scope.box((sp, vp, 0.0006), (rng.uniform(2.2, 5.2), rng.uniform(0.9, 1.8), 0.0012), asphalt_patch)
