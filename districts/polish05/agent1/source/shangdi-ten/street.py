"""Polish 01 · shangdi-ten · street. Derived from frozen BJ13, unchanged ENU frame."""
from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-13800.0, 15620.0, 0.0)
TILE_WORLD = sbox(-13999.96, 15000.0, -13000.04, 15999.96)

# Shangdi 10th St (`w174581525`) primary corridor frame (`P10_0` -> `P10_1`)
P10_0 = (-13866.44, 15596.41)
P10_1 = (-13688.50, 15651.28)
_DX10, _DY10 = P10_1[0] - P10_0[0], P10_1[1] - P10_0[1]
_LEN10 = math.hypot(_DX10, _DY10)
T10 = (_DX10 / _LEN10, _DY10 / _LEN10)     # (+0.95560, +0.29467), bearing 72.86 deg
N10 = (-T10[1], T10[0])                    # (-0.29467, +0.95560), NNW left normal
YAW10 = math.atan2(T10[1], T10[0])         # 17.14 deg CCW from +X

# Exact Information Rd North Terminal Dual Carriageways (`Y = 15000.0` -> Shangdi 8th St T-junction)
INFO_N_WEST_PTS = [
    (-13502.868, 15000.0),
    (-13507.185, 15010.0),
    (-13521.230, 15040.720),
]
INFO_N_EAST_PTS = [
    (-13486.822, 15000.0),
    (-13491.186, 15010.0),
    (-13506.720, 15047.400),
]

# Shangdi 8th St (`上地八街 w26328072`, oneway=yes WSW -> ENE)
SD8_PTS = [
    (-13659.94, 14979.39),
    (-13521.23, 15040.72),
    (-13506.72, 15047.40),
    (-13371.05, 15108.61),
    (-13266.02, 15155.36),
    (-13256.35, 15160.30),
]

# Chuangye Rd north stub (`创业路 w1248847065`, oneway=yes southbound from 8th St across Y = 15000.0)
CHUANGYE_N_PTS = [
    (-13371.05, 15108.61),
    (-13333.13, 15026.76),
    (-13286.03, 14914.75),
]

# Shangdi East Rd (`上地东路`: ground segments `w174646962` south of 9th St bridge & `w26568991` north to 10th St)
SDE_SOUTH_PTS = [
    (-13169.91, 14975.55),
    (-13181.71, 14998.26),
    (-13215.07, 15067.04),
    (-13256.35, 15160.30),
    (-13271.92, 15192.72),
    (-13327.50, 15319.40),
]
SDE_NORTH_PTS = [
    (-13392.67, 15472.51),
    (-13427.98, 15555.25),
    (-13448.31, 15605.45),
    (-13464.12, 15641.93),
    (-13484.98, 15690.17),
    (-13493.12, 15708.51),
    (-13513.73, 15768.37),
]

# Shangdi West Rd (`上地西路`: eastern edge entering cell [-14, 15] and feeding Shangdi 9th St)
SDW_NB_PTS = [
    (-13815.00, 14965.00),
    (-13911.41, 15160.07),
    (-13926.94, 15197.08),
    (-13933.38, 15212.43),
    (-13937.25, 15221.64),
    (-13944.33, 15238.52),
    (-13978.22, 15362.27),
    (-13998.26, 15441.60),
    (-14007.32, 15482.94),
]
SDW_SB_PTS = [
    (-14015.55, 15441.55),
    (-13996.65, 15366.38),
    (-13977.75, 15296.05),
    (-13959.92, 15234.77),
    (-13952.99, 15216.05),
    (-13949.47, 15206.51),
    (-13923.13, 15144.55),
    (-13899.63, 15095.40),
    (-13845.00, 14981.00),
]

# OSM 8th-to-9th St residential campus connectors (`w761099642` + `w761099638` + `w761099639`)
CONN_8_9_EAST_PTS = [
    (-13371.05, 15108.61),
    (-13385.81, 15141.20),
    (-13377.05, 15145.04),
    (-13395.60, 15188.42),
    (-13456.53, 15327.00),
]
CONN_8_9_MID_PTS = [
    (-13385.81, 15141.20),
    (-13485.66, 15097.56),
    (-13566.59, 15280.61),
    (-13669.23, 15235.87),
    (-13585.54, 15051.62),
]

# Shangdi 9th St (`上地九街`, divided dual one-way carriageways)
SD9_EB_PTS = [
    (-13949.47, 15206.51),
    (-13933.38, 15212.43),
    (-13763.84, 15264.19),
    (-13634.02, 15303.28),
    (-13489.32, 15348.60),
    (-13391.61, 15380.26),
    (-13366.72, 15389.42),
]
SD9_WB_PTS = [
    (-13376.63, 15395.79),
    (-13396.96, 15388.39),
    (-13492.21, 15356.10),
    (-13636.86, 15311.36),
    (-13778.60, 15267.53),
    (-13937.25, 15221.64),
    (-13952.99, 15216.05),
]

# Information North Rd (`信息北路`, STRICTLY ONE-WAY SINGLE CARRIAGEWAYS!)
XINXI_N_WEST_ONEWAY_PTS = [
    (-13876.83, 15593.21),
    (-13870.70, 15572.90),
    (-13805.43, 15356.53),
    (-13778.60, 15267.53),
]
XINXI_N_LOOP_EAST_ONEWAY_PTS = [
    (-13876.83, 15593.21),
    (-13882.45, 15613.83),
    (-13884.53, 15636.12),
    (-13875.96, 15680.76),
    (-13851.51, 15724.62),
    (-13810.15, 15756.48),
    (-13756.28, 15770.43),
    (-13702.41, 15765.28),
    (-13651.47, 15737.91),
    (-13621.71, 15692.79),
    (-13614.90, 15671.71),
    (-13609.29, 15656.66),
    (-13551.07, 15507.88),
    (-13496.93, 15368.29),
    (-13492.21, 15356.10),
    (-13489.32, 15348.60),
]

BAIDU_BRANCH_9_10_PTS = [
    (-13748.34, 15632.83),
    (-13707.65, 15515.48),
    (-13675.83, 15423.74),
    (-13636.86, 15311.36),
    (-13634.02, 15303.28),
]

SD10_EAST_EXT_PTS = [
    (-13688.50, 15651.28),
    (-13626.97, 15668.09),
    (-13614.90, 15671.71),
    (-13512.10, 15700.77),
    (-13493.12, 15708.51),
]


def pt10(s_along: float, v_left: float) -> tuple[float, float]:
    return (P10_0[0] + s_along * T10[0] + v_left * N10[0], P10_0[1] + s_along * T10[1] + v_left * N10[1])


def _offset_edge(
    pts: list[tuple[float, float]],
    u: float,
    flat_start_y: bool = True,
    flat_end_y: bool = False,
) -> list[tuple[float, float]]:
    """Offset S->N polyline by perpendicular `u` (`u > 0` ENE, `u < 0` WSW), projecting constant-Y seam ends cleanly."""
    edge: list[tuple[float, float]] = []
    n_pts = len(pts)
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == n_pts - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy)
        if ln < 1e-9:
            continue
        nx, ny = dy / ln, -dx / ln
        if ((i == 0 and flat_start_y) or (i == n_pts - 1 and flat_end_y)) and abs(nx) > 1e-3:
            edge.append((x + u / nx, y))
        else:
            edge.append((x + u * nx, y + u * ny))
    return edge


def _offset_corridor(
    pts: list[tuple[float, float]],
    u_right: float,
    u_left: float,
    flat_start_y: bool = True,
    flat_end_y: bool = False,
) -> Polygon:
    r_edge = _offset_edge(pts, u_right, flat_start_y=flat_start_y, flat_end_y=flat_end_y)
    l_edge = _offset_edge(pts, u_left, flat_start_y=flat_start_y, flat_end_y=flat_end_y)
    return Polygon(r_edge + list(reversed(l_edge)))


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


def _arrow_world(root, wx: float, wy: float, bearing_deg: float, mat: int, turn: int = 0) -> None:
    if not (-13996.0 <= wx <= -13004.0 and 15003.5 <= wy <= 15996.0):
        return
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    a = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0038
    if turn in (0, -2):
        a.quad((-2.15, -0.13, z), (1.05, -0.13, z), (1.05, 0.13, z), (-2.15, 0.13, z), mat)
        a.poly3d(((1.05, -0.44, z), (2.40, 0.0, z), (1.05, 0.44, z)), mat)
    if turn in (-1, -2):
        if turn == -1:
            a.quad((-2.10, -0.13, z), (0.30, -0.13, z), (0.30, 0.13, z), (-2.10, 0.13, z), mat)
        a.quad((-0.30, -0.78, z), (0.28, -0.78, z), (0.28, -0.13, z), (-0.30, -0.13, z), mat)
        a.poly3d(((-0.62, -0.78, z), (-0.01, -1.46, z), (0.60, -0.78, z)), mat)
    if turn == 1:
        a.quad((-2.10, -0.13, z), (0.30, -0.13, z), (0.30, 0.13, z), (-2.10, 0.13, z), mat)
        a.quad((-0.30, 0.13, z), (0.28, 0.13, z), (0.28, 0.78, z), (-0.30, 0.78, z), mat)
        a.poly3d(((-0.62, 0.78, z), (-0.01, 1.46, z), (0.60, 0.78, z)), mat)


def _bike_symbol(scope, s_c: float, v_c: float, yaw_local: float, mat: int) -> None:
    b = scope.child((s_c, v_c, 0.0), yaw_local)
    z = 0.0038
    for wx in (-0.52, 0.52):
        pts_o = [(wx + 0.34 * math.cos(a), 0.34 * math.sin(a), z) for a in (i * math.tau / 12 for i in range(12))]
        b.poly3d(pts_o, mat)
    b.quad((-0.52, -0.04, z + 0.0002), (0.12, 0.24, z + 0.0002), (0.12, 0.31, z + 0.0002), (-0.52, 0.03, z + 0.0002), mat)
    b.quad((-0.10, -0.04, z + 0.0002), (0.52, -0.04, z + 0.0002), (0.46, 0.32, z + 0.0002), (-0.04, 0.26, z + 0.0002), mat)
    b.quad((1.15, -0.08, z), (2.05, -0.08, z), (2.05, 0.08, z), (1.15, 0.08, z), mat)
    b.poly3d(((2.05, -0.26, z), (2.65, 0.0, z), (2.05, 0.26, z)), mat)


def _lane_arrow(scope, s_c: float, v_c: float, yaw_local: float, mat: int, turn: int = 0) -> None:
    a = scope.child((s_c, v_c, 0.0), yaw_local)
    z = 0.0038
    a.quad((-2.40, -0.14, z), (1.20, -0.14, z), (1.20, 0.14, z), (-2.40, 0.14, z), mat)
    a.poly3d(((1.20, -0.46, z), (2.65, 0.0, z), (1.20, 0.46, z)), mat)
    if turn < 0:
        a.quad((-0.45, -0.78, z), (0.15, -0.78, z), (0.15, -0.14, z), (-0.45, -0.14, z), mat)
        a.poly3d(((-0.75, -0.78, z), (-0.15, -1.48, z), (0.45, -0.78, z)), mat)


def _crosswalk_diamond(scope, s_c: float, v_c: float, mat: int) -> None:
    z = 0.0038
    hl, hw, t = 1.75, 0.78, 0.14
    pts_out = ((s_c - hl, v_c, z), (s_c, v_c - hw, z), (s_c + hl, v_c, z), (s_c, v_c + hw, z))
    pts_in = ((s_c - hl + 0.34, v_c, z), (s_c, v_c - hw + t, z), (s_c + hl - 0.34, v_c, z), (s_c, v_c + hw - t, z))
    for k in range(4):
        kn = (k + 1) % 4
        scope.poly3d((pts_out[k], pts_out[kn], pts_in[kn], pts_in[k]), mat)


def _white_median_guardrail_world(root, pts: list[tuple[float, float]], post_mat: int, base_mat: int) -> None:
    """Crisp white central metal guardrail along Shangdi 9th St, open across the Chuangye North Rd T-junction (`BD_010 H03-JJ-F`)."""
    ox, oy, _ = ORIGIN
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 1.0:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.40)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            sc = root.child((px - ox, py - oy, 0.0), yaw)
            sc.box((0.0, 0.0, 0.032), (0.28, 0.34, 0.064), base_mat)
            sc.box((0.0, 0.0, 0.48), (0.065, 0.065, 0.90), post_mat)
            if bi < nb:
                sc.box((0.5 * bl, 0.0, 0.86), (bl, 0.045, 0.048), post_mat)
                sc.box((0.5 * bl, 0.0, 0.18), (bl, 0.040, 0.040), post_mat)
                for kp in range(1, 7):
                    xp = kp * (bl / 7.0)
                    sc.cylinder((xp, 0.0, 0.18), (xp, 0.0, 0.84), 0.015, post_mat, 6)


def build_road_corridors():
    """Return `(main_roads, branch_roads, road_union, med_info_poly)` in world ENU."""
    info_w_carr = _offset_corridor(INFO_N_WEST_PTS, -8.60, 5.00, flat_start_y=True)
    info_e_carr = _offset_corridor(INFO_N_EAST_PTS, -5.00, 8.60, flat_start_y=True)
    med_raw = Polygon(
        _offset_edge(INFO_N_WEST_PTS, 5.00, flat_start_y=True)
        + list(reversed(_offset_edge(INFO_N_EAST_PTS, -5.00, flat_start_y=True)))
    ).buffer(0)

    sd8_poly = LineString(SD8_PTS).buffer(5.20, cap_style=2, join_style=2)
    # Campus gate driveway throat on north side of Shangdi 8th St (`(-13448, 15083)`)
    sd8_north_gate_throat = LineString([(-13443.5, 15076.5), (-13449.0, 15088.8)]).buffer(3.8, cap_style=2)
    junc_info_8th = unary_union([info_w_carr, info_e_carr, sd8_poly]).intersection(
        sbox(-13542.0, 15028.0, -13484.0, 15062.0)
    ).buffer(3.2, join_style=1).buffer(-3.2, join_style=1)
    med_info_poly = med_raw.difference(sd8_poly.buffer(3.8)).difference(sbox(-13550.0, 15035.5, -13470.0, 15070.0))

    # Overlap the extension bevel. A butt joint left a 145 mm apron across the westbound lane.
    sd10_core = Polygon([pt10(-155.0, -10.40), pt10(187.25, -10.40), pt10(187.25, 10.40), pt10(-155.0, 10.40)])
    sd10_east = LineString(SD10_EAST_EXT_PTS).buffer(10.40, cap_style=2, join_style=2)
    sd10_road = unary_union([sd10_core, sd10_east])

    chuangye_n = LineString(CHUANGYE_N_PTS).buffer(5.50, cap_style=2, join_style=2)
    sde_south = LineString(SDE_SOUTH_PTS).buffer(7.00, cap_style=2, join_style=2)
    sde_north = LineString(SDE_NORTH_PTS).buffer(7.00, cap_style=2, join_style=2)
    sdw_nb = LineString(SDW_NB_PTS).buffer(6.20, cap_style=2, join_style=2)
    sdw_sb = LineString(SDW_SB_PTS).buffer(5.80, cap_style=2, join_style=2)

    conn_8_9_e = LineString(CONN_8_9_EAST_PTS).buffer(3.60, cap_style=2, join_style=2)
    conn_8_9_m = LineString(CONN_8_9_MID_PTS).buffer(3.40, cap_style=2, join_style=2)

    sd9_eb = LineString(SD9_EB_PTS).buffer(5.60, cap_style=2, join_style=2)
    sd9_wb = LineString(SD9_WB_PTS).buffer(5.60, cap_style=2, join_style=2)
    # Unified Shangdi 9th St carriageway across central-east corridor (`X >= -13645`: white central guardrail, NOT raised hedge!)
    sd9_unified_mid = Polygon(SD9_EB_PTS[2:] + list(reversed(SD9_WB_PTS[:5]))).buffer(0.2)
    sd9_openings = unary_union([
        LineString([(-13778.60, 15267.53), (-13775.80, 15260.40)]).buffer(6.5),
        LineString([(-13636.86, 15311.36), (-13634.02, 15303.28)]).buffer(7.0),
        LineString([(-13495.50, 15364.50), (-13489.32, 15348.60)]).buffer(9.2),
        sd9_unified_mid,
    ])

    xinxi_n_west = LineString(XINXI_N_WEST_ONEWAY_PTS).buffer(5.00, cap_style=2, join_style=2)
    xinxi_n_loop_only = LineString(XINXI_N_LOOP_EAST_ONEWAY_PTS[:11]).buffer(4.80, cap_style=2, join_style=2)
    # Chuangye North Rd (`创业北路`, OSM `w691135604` east leg `10th St -> 9th St T-junction (-13492, 15356)`, 13.6 m wide with bike bands!)
    chuangye_north_east = LineString(XINXI_N_LOOP_EAST_ONEWAY_PTS[10:]).buffer(6.80, cap_style=2, join_style=2)
    xinxi_n_loop_east = unary_union([xinxi_n_loop_only, chuangye_north_east])
    baidu_branch = LineString(BAIDU_BRANCH_9_10_PTS).buffer(5.20, cap_style=2, join_style=2)

    junc_west_flare = Polygon([pt10(-21.0, -16.2), pt10(-1.0, -16.2), pt10(-1.0, 16.2), pt10(-21.0, 16.2)])
    junc_south_flare = Polygon([pt10(116.5, -16.4), pt10(130.5, -16.4), pt10(130.5, -10.2), pt10(116.5, -10.2)])
    junc_east_throat = Polygon([pt10(177.5, 10.2), pt10(188.5, 10.2), pt10(188.5, 16.2), pt10(177.5, 16.2)])
    junc_xinxi_10_e = LineString([(-13614.90, 15671.71), (-13609.29, 15656.66)]).buffer(8.4)
    # Crisp rounded granite corner curb fillets at Chuangye North Rd × Shangdi 9th St T-junction (`BD_010 H03-JJ-F/R`!)
    junc_9th_t = unary_union([sd9_eb, sd9_wb, sd9_unified_mid, chuangye_north_east]).intersection(
        sbox(-13525.0, 15338.0, -13462.0, 15386.0)
    ).buffer(4.6, join_style=1).buffer(-4.6, join_style=1)

    south_turn_fillets = unary_union([
        sd8_poly, sd8_north_gate_throat, chuangye_n, sde_south, sde_north, sd10_east,
        sd9_eb, sd9_wb, sd9_openings, xinxi_n_west, xinxi_n_loop_east, baidu_branch, junc_9th_t,
    ]).buffer(2.6, join_style=1).buffer(-2.6, join_style=1).difference(sbox(-13540.0, 14995.0, -13460.0, 15035.5))

    main_roads = unary_union([
        sd10_road, info_w_carr, info_e_carr, junc_info_8th,
        sd9_eb, sd9_wb, sd9_openings, chuangye_north_east, junc_9th_t,
    ]).difference(med_info_poly)
    branch_roads = unary_union([
        sd8_poly, sd8_north_gate_throat, chuangye_n, sde_south, sde_north, sdw_nb, sdw_sb,
        conn_8_9_e, conn_8_9_m, sd9_eb, sd9_wb, sd9_openings,
        xinxi_n_west, xinxi_n_loop_east, baidu_branch,
        junc_west_flare, junc_south_flare, junc_east_throat, junc_xinxi_10_e,
        south_turn_fillets,
    ]).difference(med_info_poly)
    road_union = unary_union([main_roads, branch_roads])
    return main_roads, branch_roads, road_union, med_info_poly


def build_street(ir, root) -> None:
    rng = Random(60301)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SD10_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#3b3e44", rough=0.84, kind="asphalt")
    asphalt_lot = mat("AsphaltLot", "#474a50", rough=0.83, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#31343a", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#36393f", rough=0.79, kind="asphalt")
    bike_red = mat("BikeLaneDarkRed", "#6f3c37", rough=0.80, kind="asphalt")
    tar_seam = mat("TarSeam", "#232528", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#87847d", rough=0.82)
    sidewalk_paver = mat("SidewalkPaver", "#948e86", rough=0.79)
    brick_red = mat("SidewalkBrickRed", "#976a5f", rough=0.80)
    curb_granite = mat("CurbGranite", "#908d86", rough=0.75)
    median_hedge = mat("MedianHedge", "#2b432b", rough=0.82, kind="leaf")
    median_soil = mat("MedianSoil", "#41392f", rough=0.92)
    frost_cloth = mat("WinterFrostClothGreen", "#21483b", rough=0.74)
    canvas5 = mat("SD05_WinterFabric", "#45736c", rough=.91)
    fold5 = mat("SD05_Tie", "#335951", rough=.85)
    frost_trim = mat("WinterFrostClothFrame", "#19382e", rough=0.68)

    paint_white = mat("WhiteLine", "#e8e5da", rough=0.58, kind="paint")
    paint_yellow = mat("YellowLine", "#daa42e", rough=0.58, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    fence_white = mat("GuardrailWhite", "#ecefeb", rough=0.34, metal=0.18, kind="paint")
    fence_base = mat("GuardrailBase", "#26282b", rough=0.82)
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    emit_world_poly(root, TILE_WORLD, -0.32, -0.030, subgrade)

    main_roads, branch_roads, road_union, med_info_poly = build_road_corridors()
    emit_world_poly(root, main_roads, -0.06, 0.0, asphalt)
    emit_world_poly(root, branch_roads.difference(main_roads), -0.06, 0.0, asphalt_lot)

    # Matching east dark-red non-motorized bike band on `info-n-nb` (`Y = 15000..15034`, matching H02 `H02-LJ`)
    east_bike_band = _offset_corridor(INFO_N_EAST_PTS, 5.30, 8.54, flat_start_y=True).intersection(
        sbox(-13550.0, 15000.0, -13450.0, 15034.2)
    )
    emit_world_paint(root, east_bike_band, 0.0022, bike_red)

    # Attested dark-red non-motorized bicycle bands along BOTH sides of Chuangye North Rd (`创业北路`, `BD_010 H03-JJ-F/R`!)
    cy_n_line = LineString(XINXI_N_LOOP_EAST_ONEWAY_PTS[10:-1])
    sd9_throat_gap = LineString(SD9_WB_PTS).buffer(7.2).union(LineString(SD9_EB_PTS).buffer(7.2)).union(
        sbox(-13520.0, 15340.0, -13470.0, 15370.0)
    )
    for side_cy in ("left", "right"):
        cy_bk = cy_n_line.parallel_offset(5.48, side_cy).buffer(1.22, cap_style=2).intersection(road_union).difference(sd9_throat_gap)
        emit_world_paint(root, cy_bk, 0.0022, bike_red)

    med_info_safe = med_info_poly.difference(road_union.buffer(0.06))
    emit_world_poly(root, med_info_safe, -0.02, 0.16, curb_granite)
    emit_world_poly(root, med_info_safe.buffer(-0.34), 0.16, 0.20, median_soil)
    emit_world_poly(root, med_info_safe.buffer(-0.52), 0.20, 0.88, median_hedge)

    sd9_med_band = Polygon(SD9_EB_PTS + list(reversed(SD9_WB_PTS))).buffer(0).difference(road_union.buffer(0.10))
    emit_world_poly(root, sd9_med_band, -0.02, 0.16, curb_granite)
    emit_world_poly(root, sd9_med_band.buffer(-0.30), 0.16, 0.78, median_hedge)

    sw_10th = []
    for sn0, sn1 in ((-115.0, -18.0), (-2.0, 64.2), (74.8, 178.0), (188.0, 250.0)):
        sw_10th.append(Polygon([pt10(sn0, 10.40), pt10(sn1, 10.40), pt10(sn1, 16.00), pt10(sn0, 16.00)]))
    for ss0, ss1 in ((-115.0, -18.0), (-2.0, 117.5), (129.5, 250.0)):
        sw_10th.append(Polygon([pt10(ss0, -16.00), pt10(ss1, -16.00), pt10(ss1, -10.40), pt10(ss0, -10.40)]))

    lot_world = Polygon([pt10(58.0, 15.80), pt10(178.0, 15.80), pt10(178.0, 32.50), pt10(58.0, 32.50)])
    ramp_world = Polygon([pt10(64.2, 10.40), pt10(74.8, 10.40), pt10(74.8, 16.00), pt10(64.2, 16.00)])

    south_net_core = unary_union([
        _offset_corridor(INFO_N_WEST_PTS, -8.60, 5.00),
        _offset_corridor(INFO_N_EAST_PTS, -5.00, 8.60),
        LineString(SD8_PTS).buffer(5.20, cap_style=2),
        LineString(CHUANGYE_N_PTS).buffer(5.50, cap_style=2),
        LineString(SDE_SOUTH_PTS).buffer(7.00, cap_style=2),
        LineString(SDE_NORTH_PTS).buffer(7.00, cap_style=2),
        LineString(SD9_EB_PTS).buffer(5.60, cap_style=2),
        LineString(SD9_WB_PTS).buffer(5.60, cap_style=2),
        LineString(XINXI_N_WEST_ONEWAY_PTS).buffer(5.00, cap_style=2),
        LineString(XINXI_N_LOOP_EAST_ONEWAY_PTS[:11]).buffer(4.80, cap_style=2),
        LineString(XINXI_N_LOOP_EAST_ONEWAY_PTS[10:]).buffer(6.80, cap_style=2),
        LineString(BAIDU_BRANCH_9_10_PTS).buffer(5.20, cap_style=2),
        road_union.intersection(sbox(-13530.0, 15335.0, -13460.0, 15390.0)),
    ])
    south_curb_ring = south_net_core.buffer(0.34).difference(road_union.buffer(0.06)).difference(
        unary_union(sw_10th + [lot_world, ramp_world, med_info_poly]).buffer(0.10)
    )
    south_walk_ring = south_net_core.buffer(3.85).difference(south_net_core.buffer(0.34)).difference(
        road_union.buffer(0.08)
    ).difference(unary_union(sw_10th + [lot_world, ramp_world, med_info_poly]).buffer(0.10))
    south_tactile_ring = south_net_core.buffer(2.25).difference(south_net_core.buffer(1.92)).difference(
        road_union.buffer(0.50)
    ).intersection(sbox(-13650.0, 15000.0, -13320.0, 15160.0))

    emit_world_poly(root, south_curb_ring, -0.02, 0.155, curb_granite)
    emit_world_poly(root, south_walk_ring, -0.02, 0.148, brick_red)
    emit_world_paint(root, south_tactile_ring, 0.151, tactile_yel)

    carve_out = unary_union([
        road_union.buffer(0.08),
        unary_union(sw_10th).buffer(0.02),
        south_curb_ring.buffer(0.02),
        south_walk_ring.buffer(0.02),
        med_info_poly.buffer(0.02),
        sd9_med_band.buffer(0.02),
        lot_world.buffer(0.02),
        ramp_world.buffer(0.02),
    ])
    parcel_apron = sbox(-13999.6, 15000.0, -13080.0, 15940.0).difference(carve_out)
    emit_world_poly(root, parcel_apron, -0.02, 0.145, apron_stone)

    # 4. Crisp Road Markings on Information Rd North End, Shangdi 8th/9th St & One-Way Information North Rd
    z_mw = 0.0036
    nb_bike_sep = LineString(_offset_edge(INFO_N_EAST_PTS, 5.20)).intersection(sbox(-13550.0, 15000.0, -13450.0, 15035.5))
    emit_world_paint(root, nb_bike_sep.buffer(0.075, cap_style=2), z_mw, paint_white)
    nb_div_line = LineString(_offset_edge(INFO_N_EAST_PTS, 0.15))
    for d0 in (1.5, 9.5, 17.5):
        p_a = nb_div_line.interpolate(d0)
        p_b = nb_div_line.interpolate(d0 + 3.6)
        emit_world_paint(root, LineString([p_a, p_b]).buffer(0.07, cap_style=2), z_mw, paint_white)
    p_s0 = nb_div_line.interpolate(24.5)
    p_s1 = nb_div_line.interpolate(35.2)
    emit_world_paint(root, LineString([p_s0, p_s1]).buffer(0.075, cap_style=2), z_mw, paint_white)
    stop_nb_l = LineString(_offset_edge(INFO_N_EAST_PTS, -4.85)).interpolate(35.2)
    stop_nb_r = LineString(_offset_edge(INFO_N_EAST_PTS, 8.40)).interpolate(35.2)
    emit_world_paint(root, LineString([stop_nb_l, stop_nb_r]).buffer(0.20, cap_style=2), z_mw, paint_white)
    for ku_z in range(-4, 8):
        cl_z = LineString(_offset_edge(INFO_N_EAST_PTS, ku_z * 1.05 + 0.35))
        emit_world_paint(root, LineString([cl_z.interpolate(36.3), cl_z.interpolate(40.2)]).buffer(0.25, cap_style=2), z_mw + 0.0002, paint_white)
    _arrow_world(root, -13495.953, 15015.155, 337.445, paint_white, turn=-1)
    _arrow_world(root, -13491.243, 15017.111, 337.445, paint_white, turn=-1)
    _arrow_world(root, -13499.885, 15024.621, 337.445, paint_white, turn=-1)
    _arrow_world(root, -13495.175, 15026.577, 337.445, paint_white, turn=-1)

    sb_bike_sep = LineString(_offset_edge(INFO_N_WEST_PTS, -5.20)).intersection(sbox(-13550.0, 15000.0, -13450.0, 15033.0))
    emit_world_paint(root, sb_bike_sep.buffer(0.075, cap_style=2), z_mw, paint_white)
    sb_div_line = LineString(_offset_edge(INFO_N_WEST_PTS, -0.15))
    for d0 in (1.5, 9.5, 17.5, 25.5):
        p_a = sb_div_line.interpolate(d0)
        p_b = sb_div_line.interpolate(d0 + 3.6)
        emit_world_paint(root, LineString([p_a, p_b]).buffer(0.07, cap_style=2), z_mw, paint_white)
    for ku_w in range(-7, 5):
        cl_w = LineString(_offset_edge(INFO_N_WEST_PTS, ku_w * 1.05 - 0.25))
        emit_world_paint(root, LineString([cl_w.interpolate(32.5), cl_w.interpolate(36.3)]).buffer(0.25, cap_style=2), z_mw + 0.0002, paint_white)
    _arrow_world(root, -13507.2, 15014.5, 156.5, paint_white, turn=0)
    _arrow_world(root, -13511.8, 15012.6, 156.5, paint_white, turn=0)
    _arrow_world(root, -13502.5, 15004.0, 156.6, paint_white, turn=0)
    _arrow_world(root, -13507.1, 15002.1, 156.6, paint_white, turn=0)

    sd8_cl = LineString(SD8_PTS)
    d8 = 12.0
    while d8 < sd8_cl.length - 12.0:
        pa, pb = sd8_cl.interpolate(d8), sd8_cl.interpolate(min(sd8_cl.length, d8 + 4.0))
        if not (-13536.0 <= pa.x <= -13492.0):
            emit_world_paint(root, LineString([pa, pb]).buffer(0.07, cap_style=2), z_mw, paint_white)
        d8 += 10.0
    for d_cw in (137.0, 183.5):
        p_cw = sd8_cl.interpolate(d_cw)
        for kv_8 in range(-4, 5):
            ang8 = math.radians(66.1)
            nx8, ny8 = -math.cos(ang8), math.sin(ang8)
            tx8, ty8 = math.sin(ang8), math.cos(ang8)
            cx8 = p_cw.x + kv_8 * 1.05 * nx8
            cy8 = p_cw.y + kv_8 * 1.05 * ny8
            emit_world_paint(
                root,
                LineString([(cx8 - 1.9 * tx8, cy8 - 1.9 * ty8), (cx8 + 1.9 * tx8, cy8 + 1.9 * ty8)]).buffer(0.24, cap_style=2),
                z_mw + 0.0002,
                paint_white,
            )
    _arrow_world(root, -13548.0, 15027.2, 66.2, paint_white, turn=-2)
    _arrow_world(root, -13468.0, 15064.6, 66.0, paint_white, turn=0)
    _arrow_world(root, -13405.0, 15093.2, 66.0, paint_white, turn=-2)

    for pts_ow, brg_ow in ((XINXI_N_WEST_ONEWAY_PTS, 163.0), (XINXI_N_LOOP_EAST_ONEWAY_PTS[10:], 159.3)):
        ow_cl = LineString(pts_ow)
        dow = 16.0
        while dow < ow_cl.length - 26.0:
            pa, pb = ow_cl.interpolate(dow), ow_cl.interpolate(min(ow_cl.length, dow + 4.0))
            emit_world_paint(root, LineString([pa, pb]).buffer(0.07, cap_style=2), z_mw, paint_white)
            # Last 40 m of the east approach are exclusively right/left guidance.
            if int(dow) % 60 < 12 and (brg_ow != 159.3 or dow + 7.5 < ow_cl.length - 40.):
                pm = ow_cl.interpolate(dow + 7.5)
                _arrow_world(root, pm.x, pm.y, brg_ow, paint_white, turn=0)
            dow += 11.0

    # Chuangye North Rd × Shangdi 9th St T-Junction Markings & White Central Guardrail (`BD_010 H03-JJ-F/R` & `BJ13_H03_01/02`!)
    # (a) Solid white bike-lane lines on both sides of Chuangye North Rd (`u = ±4.22 m`) + approach solid divider & stop line
    for side_c in ("left", "right"):
        cy_sep = cy_n_line.parallel_offset(4.22, side_c).buffer(0.075, cap_style=2).difference(sd9_throat_gap)
        emit_world_paint(root, cy_sep, z_mw, paint_white)
    cy_sol = LineString([cy_n_line.interpolate(cy_n_line.length - 36.0), cy_n_line.interpolate(cy_n_line.length - 12.5)]).buffer(0.075, cap_style=2)
    emit_world_paint(root, cy_sol, z_mw, paint_white)
    ang_cy = math.radians(159.3)
    tx_cy, ty_cy = math.sin(ang_cy), math.cos(ang_cy)
    nx_cy, ny_cy = -math.cos(ang_cy), math.sin(ang_cy)
    # Stop line + left/right turn arrows inside the two Chuangye North Rd motor approach lanes (`BJ13_H03_01` foreground!)
    emit_world_paint(
        root,
        LineString([(-13497.4 - 4.15 * nx_cy, 15369.5 - 4.15 * ny_cy), (-13497.4 + 4.15 * nx_cy, 15369.5 + 4.15 * ny_cy)]).buffer(0.20, cap_style=2),
        z_mw, paint_white,
    )
    _arrow_world(root, -13500.2 - 2.05 * nx_cy, 15376.8 - 2.05 * ny_cy, 159.3, paint_white, turn=-1)
    _arrow_world(root, -13500.2 + 2.05 * nx_cy, 15376.8 + 2.05 * ny_cy, 159.3, paint_white, turn=1)
    # North leg zebra crosswalk across Chuangye North Rd (`(-13495.8, 15365.5)`, `H03-JJ-F` foreground & `H03-JJ-R` center!)
    for kv_cy in range(-6, 7):
        cx_z = -13495.8 + kv_cy * 1.01 * nx_cy
        cy_z = 15365.5 + kv_cy * 1.01 * ny_cy
        emit_world_paint(
            root,
            LineString([(cx_z - 2.65 * tx_cy, cy_z - 2.65 * ty_cy), (cx_z + 2.65 * tx_cy, cy_z + 2.65 * ty_cy)]).buffer(0.25, cap_style=2),
            z_mw + 0.0002, paint_white,
        )

    # (b) Shangdi 9th St Double-Yellow Centerline, Bike-Lane White Lines, West/East Zebra Crosswalks & White Central Guardrail!
    ang9 = math.radians(72.6)
    tx9, ty9 = math.sin(ang9), math.cos(ang9)
    nx9, ny9 = -math.cos(ang9), math.sin(ang9)
    for seg_9 in (
        LineString([(-13624.0, 15310.7), (-13514.2, 15345.0)]),
        LineString([(-13469.5, 15359.0), (-13375.0, 15388.6)]),
    ):
        for s_dy in ("left", "right"):
            emit_world_paint(root, seg_9.parallel_offset(0.16, s_dy).buffer(0.065, cap_style=2), z_mw, paint_yellow)
    _white_median_guardrail_world(root, [(-13622.0, 15311.3), (-13515.0, 15344.8)], fence_white, fence_base)
    _white_median_guardrail_world(root, [(-13469.0, 15359.2), (-13378.0, 15387.7)], fence_white, fence_base)

    # Outer bike-lane solid white lines & motor-lane dashed lines on Shangdi 9th St (`H03-JJ-F/R`)
    sd9_n_bk = LineString(SD9_WB_PTS[:5]).parallel_offset(2.65, "right").buffer(0.075, cap_style=2).difference(sbox(-13516.0, 15340.0, -13468.0, 15375.0))
    sd9_s_bk = LineString(SD9_EB_PTS[2:]).parallel_offset(2.65, "right").buffer(0.075, cap_style=2)
    emit_world_paint(root, sd9_n_bk.union(sd9_s_bk), z_mw, paint_white)

    # West (`(-13511.5, 15345.9)`) & East (`(-13472.2, 15358.2)`) zebra crosswalks across Shangdi 9th St (`H03-JJ-F/R`!)
    for cx9_0, cy9_0 in ((-13511.5, 15345.9), (-13472.2, 15358.2)):
        for kv_9 in range(-8, 9):
            px_9 = cx9_0 + kv_9 * 1.06 * nx9
            py_9 = cy9_0 + kv_9 * 1.06 * ny9
            emit_world_paint(
                root,
                LineString([(px_9 - 2.1 * tx9, py_9 - 2.1 * ty9), (px_9 + 2.1 * tx9, py_9 + 2.1 * ty9)]).buffer(0.25, cap_style=2),
                z_mw + 0.0002, paint_white,
            )

    # Winter frost-cloth green hedge box along NW `数码科技广场` curb of Shangdi 9th St (`BD_010 H03-JJ-R` left!)
    nw9_frost = LineString([(-13602.0, 15328.0), (-13521.0, 15353.4)]).buffer(0.50, cap_style=2).difference(road_union.buffer(0.38))
    emit_world_poly(root, nw9_frost, 0.15, 0.88, frost_cloth)

    # 5. Local Scope along Shangdi 10th St (`s10`: +X eastbound 72.86 deg, +Y NNW toward Huihuang Plaza)
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    emit_world_poly(root, lot_world, -0.02, 0.135, asphalt_lot)
    s10.box((69.5, 10.52, 0.011), (10.6, 0.24, 0.024), curb_granite)
    ramp_pts = [
        (64.2, 10.64, 0.024), (74.8, 10.64, 0.024), (74.8, 15.82, 0.135), (64.2, 15.82, 0.135),
        (64.2, 10.64, -0.05), (74.8, 10.64, -0.05), (74.8, 15.82, -0.05), (64.2, 15.82, -0.05),
    ]
    s10.mesh(ramp_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), asphalt_lot)

    # Synchronized Forecourt Perpendicular Parking Stalls (`v = 22.4`, `v in [20.0, 24.8]`, `2.6 m` bays `s = 77.0..149.8`),
    # keeping >= 1.40 m walkway/plinth clearance behind the `辉煌国际广场` monument wall & 3 flagpoles (`v <= 18.65`)!
    for kp_h in range(29):
        sp_h = 77.0 + kp_h * 2.6
        s10.box((sp_h, 22.4, 0.136), (0.10, 4.8, 0.004), paint_white)
    s10.box((113.4, 20.0, 0.136), (72.9, 0.10, 0.004), paint_white)

    for sn0, sn1 in ((-115.0, -18.0), (-2.0, 64.2), (74.8, 178.0), (188.0, 250.0)):
        ln_s = sn1 - sn0
        cm_s = 0.5 * (sn0 + sn1)
        s10.box((cm_s, 10.55, 0.075), (ln_s, 0.30, 0.155), curb_granite)
        s10.box((cm_s, 13.35, 0.072), (ln_s, 5.30, 0.148), sidewalk_paver)
        s10.box((cm_s, 13.85, 0.148), (ln_s - 0.6, 0.34, 0.006), tactile_yel)

    for ss0, ss1 in ((-115.0, -18.0), (-2.0, 117.5), (129.5, 250.0)):
        ln_s = ss1 - ss0
        cm_s = 0.5 * (ss0 + ss1)
        s10.box((cm_s, -10.55, 0.075), (ln_s, 0.30, 0.155), curb_granite)
        s10.box((cm_s, -13.35, 0.072), (ln_s, 5.30, 0.148), sidewalk_paver)
        s10.box((cm_s, -13.85, 0.148), (ln_s - 0.6, 0.34, 0.006), tactile_yel)

    for vh_c in (-11.05, 11.05):
        segs = ((-95.0, -20.0), (2.0, 53.0), (63.5, 116.5), (131.0, 176.5), (190.0, 245.0)) if vh_c < 0 else (
            (-95.0, -20.0), (2.0, 53.0), (76.5, 176.5), (190.0, 245.0)
        )
        for hs0, hs1 in segs:
            hlen = hs1 - hs0
            hmid = 0.5 * (hs0 + hs1)
            if vh_c>0 and hs0>0:
                # Return at the existing curb cuts. A flexible cover below the steel fence behind.
                n=round(hlen/.48)
                for i in range(n):
                    l=hs0+hlen*i/n;r=hs0+hlen*(i+1)/n
                    height=.39+.027*math.sin(i*.64)+.014*math.sin(2*i)
                    s10.box(((l+r)*.5,vh_c,.153+height/2),(r-l,1.02,height),canvas5)
                    a=vh_c-.532-.013*math.sin(i*1.2)
                    b=vh_c-.532-.013*math.sin((i+1)*1.2)
                    s10.quad((l,a,.161),(r,b,.161),(r,b-.005,.153+height),(l,a-.011,.146+height),canvas5)
                    if i%6==0:
                        s10.box((l,vh_c,.351),(.034,1.116,.418),fold5)
                    if i%2:
                        s10.beam((l,a-.006,.2),(l+.18,a-.003,.398),.012,.011,fold5)
                continue
            s10.box((hmid, vh_c, 0.53), (hlen, 1.04, 0.76), frost_cloth)
            s10.box((hmid, vh_c, 0.915), (hlen + 0.04, 1.08, 0.03), frost_trim)
            # A flexible canvas face: alternating taut edges and shallow folds.
            if vh_c>0 and hs1>60 and hs0<180:
                n=max(2,round(hlen/.39))
                for i in range(n):
                    x=hs0+hlen*i/n
                    u=hs0+hlen*(i+1)/n
                    ya=vh_c-.55-.016*math.sin(i*1.37)
                    yb=vh_c-.55-.016*math.sin((i+1)*1.37)
                    za=.87+.025*math.cos(i*.97)
                    zb=.87+.025*math.cos((i+1)*.97)
                    s10.quad((x,ya,.165),(u,yb,.165),(u,yb-.026,zb),(x,ya-.026,za),frost_cloth)
                    if i%9==0:
                        s10.box((x,ya-.023,.55),(.021,.054,.736),frost_trim)
            n_posts = max(2, int(round(hlen / 3.2)))
            for kp_f in range(n_posts + 1):
                xp_f = hs0 + kp_f * (hlen / n_posts)
                s10.box((xp_f, vh_c, 0.53), (0.05, 1.09, 0.77), frost_trim)

    z_m = 0.0035
    for s_y0, s_y1 in ((-115.0, -16.0), (2.0, 54.4), (61.4, 248.0)):
        for vy_off in (-0.18, 0.18):
            s10.quad((s_y0, vy_off - 0.065, z_m), (s_y1, vy_off - 0.065, z_m),
                     (s_y1, vy_off + 0.065, z_m), (s_y0, vy_off + 0.065, z_m), paint_yellow)
    sd10_e_cl = LineString(SD10_EAST_EXT_PTS[2:])
    emit_world_paint(root, sd10_e_cl.parallel_offset(0.18, "left").buffer(0.065, cap_style=2), z_m, paint_yellow)
    emit_world_paint(root, sd10_e_cl.parallel_offset(0.18, "right").buffer(0.065, cap_style=2), z_m, paint_yellow)

    s10.quad((54.1, -10.2, z_m), (54.48, -10.2, z_m), (54.48, -0.12, z_m), (54.1, -0.12, z_m), paint_white)
    s10.quad((61.15, 0.12, z_m), (61.53, 0.12, z_m), (61.53, 10.2, z_m), (61.15, 10.2, z_m), paint_white)

    v_z = -9.6
    while v_z <= 9.2:
        s10.quad((55.0, v_z, z_m + 0.0002), (60.5, v_z, z_m + 0.0002),
                 (60.5, v_z + 0.46, z_m + 0.0002), (55.0, v_z + 0.46, z_m + 0.0002), paint_white)
        v_z += 1.10

    for ks_b in range(10):
        sx_b = 118.6 + ks_b * 1.05
        s10.quad((sx_b, -13.2, z_m + 0.0002), (sx_b + 0.52, -13.2, z_m + 0.0002),
                 (sx_b + 0.52, -10.5, z_m + 0.0002), (sx_b, -10.5, z_m + 0.0002), paint_white)

    for s_b0, s_b1 in ((-115.0, 54.0), (61.5, 64.2), (74.8, 248.0)):
        s10.quad((s_b0, 6.93, z_m), (s_b1, 6.93, z_m), (s_b1, 7.07, z_m), (s_b0, 7.07, z_m), paint_white)
    for s_b0, s_b1 in ((-115.0, 54.0), (61.5, 117.5), (129.5, 248.0)):
        s10.quad((s_b0, -7.07, z_m), (s_b1, -7.07, z_m), (s_b1, -6.93, z_m), (s_b0, -6.93, z_m), paint_white)

    s10.quad((28.0, -3.57, z_m), (54.1, -3.57, z_m), (54.1, -3.43, z_m), (28.0, -3.43, z_m), paint_white)
    s10.quad((61.5, 3.43, z_m), (88.0, 3.43, z_m), (88.0, 3.57, z_m), (61.5, 3.57, z_m), paint_white)
    for vd_l in (-3.50, 3.50):
        sd_cur = -108.0
        while sd_cur < 245.0:
            in_solid = (25.0 <= sd_cur <= 63.0) if vd_l < 0 else (52.0 <= sd_cur <= 90.0)
            if not in_solid:
                s10.quad((sd_cur, vd_l - 0.07, z_m), (sd_cur + 3.6, vd_l - 0.07, z_m),
                         (sd_cur + 3.6, vd_l + 0.07, z_m), (sd_cur, vd_l + 0.07, z_m), paint_white)
            sd_cur += 9.0

    for s_dm, v_dm in ((37.5, -1.85), (37.5, -5.25), (76.5, 1.85), (76.5, 5.25)):
        _crosswalk_diamond(s10, s_dm, v_dm, paint_white)

    _lane_arrow(s10, 45.5, -1.85, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 45.5, -5.25, 0.0, paint_white, turn=0)
    # H03-SJ-F and SD_02_axis show no painted pair immediately beyond the crossing.
    _lane_arrow(s10, 102.0, -1.85, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 102.0, -5.25, 0.0, paint_white, turn=-1)
    _lane_arrow(s10, 146.0, -1.85, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 146.0, -5.25, 0.0, paint_white, turn=0)

    _lane_arrow(s10, 73.5, 1.85, math.pi, paint_white, turn=0)
    _lane_arrow(s10, 86.0, 5.25, math.pi, paint_white, turn=-1)
    _lane_arrow(s10, 110.0, 1.85, math.pi, paint_white, turn=0)
    _lane_arrow(s10, 110.0, 5.25, math.pi, paint_white, turn=0)

    _bike_symbol(s10, 65.5, -8.65, 0.0, paint_white)
    _bike_symbol(s10, 145.0, -8.65, 0.0, paint_white)
    _bike_symbol(s10, 67.5, 8.65, math.pi, paint_white)
    _bike_symbol(s10, 145.0, 8.65, math.pi, paint_white)

    worn_tracks(s10, -90.0, 240.0, (-5.2, -1.75, 1.75, 5.2), asphalt_wear, seed=60302)
    crack_seals(
        s10,
        ((38.0, -4.2, 88.0, -3.9), (62.0, -1.2, 118.0, -1.5), (52.0, 2.4, 108.0, 2.1)),
        tar_seam,
        seed=60303,
    )
    for ms, mv in ((49.5, -5.6), (74.0, -2.4), (68.0, 9.2), (105.0, -5.1)):
        iron_cover(s10, ms, mv, cast_iron, drain_pit)

    for _ in range(16):
        sp = rng.uniform(-60.0, 235.0)
        vp = rng.uniform(-6.4, 6.4)
        s10.box((sp, vp, 0.0006), (rng.uniform(2.4, 5.8), rng.uniform(1.0, 2.0), 0.0012), asphalt_patch)
