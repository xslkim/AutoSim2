"""BJ11 H03 `shangdi-ten`: Information Rd Y=15000 North Connection, 8th/9th St OSM Turns, One-Way Information North Rd & 10th St Corridor.

BJ11 Upgrades (`向南补信息路接入，从 Y=15000 接 w25659856 (-13521.23,15040.72) 与 w25659843 (-13506.72,15047.4)，按底图明确转向衔接八街、九街到十街；区分信息北路单行，不把两幅直铺到十街`):
  1. Sub-millimeter `Y = 15000.0` south seam alignment with frozen `H02 shangdi-five`:
     - `info-n-sb` (`w25659856`): `X in [-13512.235, -13497.422]` (center `-13504.829`, `156.66 deg`, width `13.6 m`)
       connecting NNW to Shangdi 8th St T-junction `(-13521.23, 15040.72)`.
     - `info-n-nb` (`w25659843`): `X in [-13492.277, -13477.439]` (center `-13484.858`, `336.44 deg`, width `13.6 m`)
       connecting NNW to Shangdi 8th St T-junction `(-13506.72, 15047.40)`, separated by the `5.145 m` granite-curbed
       central median green island (`Y = 15000.0 .. 15035.2`).
  2. Explicit OSM turn network between 8th St, 9th St, and 10th St (NO fake straight dual carriageway across 8th-to-10th St!):
     - Shangdi 8th St (`上地八街 w26328072`, `oneway=yes` WSW->ENE) from `(-13613.38, 15000.0)` through Information Rd
       T-junction and Chuangye Rd north stub (`w1248847065`) to Shangdi East Rd (`(-13256.35, 15160.30)`).
     - Shangdi East Rd (`上地东路`: `w174646962` south ground segment to `(-13327.50, 15319.40)` and `w26568991` north
       ground segment `(-13392.67, 15472.51) -> (-13493.12, 15708.51)` into Shangdi 10th St; `w26569006` `bridge=yes`
       span left unbuilt pending elevation evidence), Shangdi West Rd (`上地西路` west margin), and OSM 8th-to-9th St
       campus residential connectors (`w761099642 / w761099638` stopping at OSM node `(-13456.53, 15327.00)`).
     - Shangdi 9th St (`上地九街`) divided dual one-way carriageways (`w201288040` EB & `w174647329` WB).
     - Strictly single-carriageway one-way Information North Rd (`信息北路`): west leg `w174649370` (`oneway=yes`
       southbound `(-13876.83, 15593.21) -> (-13778.60, 15267.53)`) and north loop / east leg `w691135604`
       (`oneway=yes` clockwise loop & southbound `(-13614.90, 15671.71) -> (-13489.32, 15348.60)`), plus two-way
       central branch `w366767330` (`(-13748.34, 15632.83) -> (-13634.02, 15303.28)`).
  3. Preserves Shangdi 10th St (`w174581525`) full corridor (`X = -14000.0` to `(-13493.12, 15708.51)`), crosswalks,
     hollow warning diamonds, directional arrows, and frost-cloth hedges with `0.00 m^2` apron overlap.
"""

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
# Matches frozen H02 north seam at Y = 15000.0 to 0.000 m and 0.00 deg, then curves smoothly to exact OSM nodes!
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
# 1) West leg `w174649370`: oneway=yes southbound from Shangdi 10th St to Shangdi 9th St
XINXI_N_WEST_ONEWAY_PTS = [
    (-13876.83, 15593.21),
    (-13870.70, 15572.90),
    (-13805.43, 15356.53),
    (-13778.60, 15267.53),
]
# 2) North loop & East leg `w691135604`: oneway=yes clockwise around Huihuang & southbound from 10th St to 9th St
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

# Central two-way campus connector (`w366767330`, Shangdi 10th St <-> Shangdi 9th St between Baidu & Digital Tech Plaza)
BAIDU_BRANCH_9_10_PTS = [
    (-13748.34, 15632.83),
    (-13707.65, 15515.48),
    (-13675.83, 15423.74),
    (-13636.86, 15311.36),
    (-13634.02, 15303.28),
]

# Shangdi 10th St east extension from `s = 180` (`P10_1`) to Shangdi East Rd (`-13493.12, 15708.51`)
SD10_EAST_EXT_PTS = [
    (-13688.50, 15651.28),
    (-13626.97, 15668.09),
    (-13614.90, 15671.71),
    (-13512.10, 15700.77),
    (-13493.12, 15708.51),
]


def pt10(s_along: float, v_left: float) -> tuple[float, float]:
    return (P10_0[0] + s_along * T10[0] + v_left * N10[0], P10_0[1] + s_along * T10[1] + v_left * N10[1])


def _offset_edge(pts: list[tuple[float, float]], u: float, flat_start_y: bool = True, flat_end_y: bool = False) -> list[tuple[float, float]]:
    """Offset S->N polyline by perpendicular `u` (`u > 0` ENE, `u < 0` WSW), projecting `Y = 15000` start onto constant Y."""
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


def _offset_corridor(pts: list[tuple[float, float]], u_right: float, u_left: float, flat_start_y: bool = True) -> Polygon:
    r_edge = _offset_edge(pts, u_right, flat_start_y=flat_start_y)
    l_edge = _offset_edge(pts, u_left, flat_start_y=flat_start_y)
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
    """World-ENU thermoplastic directional arrow (`turn`: 0=straight, -1=right, +1=left, -2=straight+right)."""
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
    """Crisp white thermoplastic non-motorized bicycle & directional arrow marking (`SD_02_axis` right & left!)."""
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
    """Standard 5 m elongated thermoplastic directional lane arrow (`turn`: 0=straight, -1=straight+right)."""
    a = scope.child((s_c, v_c, 0.0), yaw_local)
    z = 0.0038
    a.quad((-2.40, -0.14, z), (1.20, -0.14, z), (1.20, 0.14, z), (-2.40, 0.14, z), mat)
    a.poly3d(((1.20, -0.46, z), (2.65, 0.0, z), (1.20, 0.46, z)), mat)
    if turn < 0:
        a.quad((-0.45, -0.78, z), (0.15, -0.78, z), (0.15, -0.14, z), (-0.45, -0.14, z), mat)
        a.poly3d(((-0.75, -0.78, z), (-0.15, -1.48, z), (0.45, -0.78, z)), mat)


def _crosswalk_diamond(scope, s_c: float, v_c: float, mat: int) -> None:
    """Hollow white thermoplastic pedestrian-crossing warning diamond (`BD_004 H03-SJ-R`!)."""
    z = 0.0038
    hl, hw, t = 1.75, 0.78, 0.14
    pts_out = ((s_c - hl, v_c, z), (s_c, v_c - hw, z), (s_c + hl, v_c, z), (s_c, v_c + hw, z))
    pts_in = ((s_c - hl + 0.34, v_c, z), (s_c, v_c - hw + t, z), (s_c + hl - 0.34, v_c, z), (s_c, v_c + hw - t, z))
    for k in range(4):
        kn = (k + 1) % 4
        scope.poly3d((pts_out[k], pts_out[kn], pts_in[kn], pts_in[k]), mat)


def build_road_corridors():
    """Return `(main_roads, branch_roads, road_union, med_info_poly)` in world ENU."""
    # 1. Information Rd North Terminal (`Y = 15000.0` -> Shangdi 8th St T-junction)
    info_w_carr = _offset_corridor(INFO_N_WEST_PTS, -8.60, 5.00, flat_start_y=True)
    info_e_carr = _offset_corridor(INFO_N_EAST_PTS, -5.00, 8.60, flat_start_y=True)
    med_raw = Polygon(
        _offset_edge(INFO_N_WEST_PTS, 5.00, flat_start_y=True)
        + list(reversed(_offset_edge(INFO_N_EAST_PTS, -5.00, flat_start_y=True)))
    ).buffer(0)

    # Shangdi 8th St (`w26328072`, oneway=yes WSW -> ENE) + smooth T-junction throat at Information Rd
    sd8_poly = LineString(SD8_PTS).buffer(5.20, cap_style=2, join_style=2)
    junc_info_8th = unary_union([info_w_carr, info_e_carr, sd8_poly]).intersection(
        sbox(-13542.0, 15028.0, -13484.0, 15062.0)
    ).buffer(3.2, join_style=1).buffer(-3.2, join_style=1)
    # Trim central median island cleanly south of the T-junction (`Y = 15000.0 .. 15035.2`)
    med_info_poly = med_raw.difference(sd8_poly.buffer(3.8)).difference(sbox(-13550.0, 15035.5, -13470.0, 15070.0))

    # 2. Shangdi 10th St (`w174581525`): exact `s10` box through Huihuang + east curve to Shangdi East Rd
    sd10_core = Polygon([pt10(-155.0, -10.40), pt10(186.0, -10.40), pt10(186.0, 10.40), pt10(-155.0, 10.40)])
    sd10_east = LineString(SD10_EAST_EXT_PTS).buffer(10.40, cap_style=2, join_style=2)
    sd10_road = unary_union([sd10_core, sd10_east])

    # 3. Connecting Turn Network (8th St -> Chuangye / Shangdi East / Shangdi West / 9th St -> One-Way Information North Rd -> 10th St)
    chuangye_n = LineString(CHUANGYE_N_PTS).buffer(5.50, cap_style=2, join_style=2)
    sde_south = LineString(SDE_SOUTH_PTS).buffer(7.00, cap_style=2, join_style=2)
    sde_north = LineString(SDE_NORTH_PTS).buffer(7.00, cap_style=2, join_style=2)
    sdw_nb = LineString(SDW_NB_PTS).buffer(6.20, cap_style=2, join_style=2)
    sdw_sb = LineString(SDW_SB_PTS).buffer(5.80, cap_style=2, join_style=2)

    conn_8_9_e = LineString(CONN_8_9_EAST_PTS).buffer(3.60, cap_style=2, join_style=2)
    conn_8_9_m = LineString(CONN_8_9_MID_PTS).buffer(3.40, cap_style=2, join_style=2)

    sd9_eb = LineString(SD9_EB_PTS).buffer(4.30, cap_style=2, join_style=2)
    sd9_wb = LineString(SD9_WB_PTS).buffer(4.30, cap_style=2, join_style=2)
    # Median openings on Shangdi 9th St at Information North Rd west/east legs & central Baidu branch
    sd9_openings = unary_union([
        LineString([(-13778.60, 15267.53), (-13775.80, 15260.40)]).buffer(6.5),
        LineString([(-13636.86, 15311.36), (-13634.02, 15303.28)]).buffer(6.5),
        LineString([(-13492.21, 15356.10), (-13489.32, 15348.60)]).buffer(6.8),
    ])

    # Strictly ONE-WAY SINGLE CARRIAGEWAYS for Information North Rd (`信息北路`, 10.0 m / 9.6 m wide, NOT dual carriageway!)
    xinxi_n_west = LineString(XINXI_N_WEST_ONEWAY_PTS).buffer(5.00, cap_style=2, join_style=2)
    xinxi_n_loop_east = LineString(XINXI_N_LOOP_EAST_ONEWAY_PTS).buffer(4.80, cap_style=2, join_style=2)
    baidu_branch = LineString(BAIDU_BRANCH_9_10_PTS).buffer(5.20, cap_style=2, join_style=2)

    junc_west_flare = Polygon([pt10(-21.0, -16.2), pt10(-1.0, -16.2), pt10(-1.0, 16.2), pt10(-21.0, 16.2)])
    junc_south_flare = Polygon([pt10(116.5, -16.4), pt10(130.5, -16.4), pt10(130.5, -10.2), pt10(116.5, -10.2)])
    junc_east_throat = Polygon([pt10(177.5, 10.2), pt10(188.5, 10.2), pt10(188.5, 16.2), pt10(177.5, 16.2)])
    junc_xinxi_10_e = LineString([(-13614.90, 15671.71), (-13609.29, 15656.66)]).buffer(8.0)

    # Smooth curb fillets at 8th/9th/East Rd intersections (excluding Y < 15030 so Y = 15000 seam median stays crisp!)
    south_turn_fillets = unary_union([
        sd8_poly, chuangye_n, sde_south, sde_north, sd10_east,
        sd9_eb, sd9_wb, sd9_openings, xinxi_n_west, xinxi_n_loop_east, baidu_branch,
    ]).buffer(2.6, join_style=1).buffer(-2.6, join_style=1).difference(sbox(-13540.0, 14995.0, -13460.0, 15035.5))

    main_roads = unary_union([sd10_road, info_w_carr, info_e_carr, junc_info_8th]).difference(med_info_poly)
    branch_roads = unary_union([
        sd8_poly, chuangye_n, sde_south, sde_north, sdw_nb, sdw_sb,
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
    tar_seam = mat("TarSeam", "#232528", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#87847d", rough=0.82)
    sidewalk_paver = mat("SidewalkPaver", "#948e86", rough=0.79)
    brick_red = mat("SidewalkBrickRed", "#976a5f", rough=0.80)
    curb_granite = mat("CurbGranite", "#908d86", rough=0.75)
    median_hedge = mat("MedianHedge", "#2b432b", rough=0.82, kind="leaf")
    median_soil = mat("MedianSoil", "#41392f", rough=0.92)
    frost_cloth = mat("WinterFrostClothGreen", "#21483b", rough=0.74)
    frost_trim = mat("WinterFrostClothFrame", "#19382e", rough=0.68)

    paint_white = mat("WhiteLine", "#e8e5da", rough=0.58, kind="paint")
    paint_yellow = mat("YellowLine", "#daa42e", rough=0.58, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # 1. Subgrade across full cell [-14, 15] strictly below Z = -0.02 m
    emit_world_poly(root, TILE_WORLD, -0.32, -0.030, subgrade)

    # 2. Construct & Emit All Z = 0.00 m Road Corridors (`0.00 m^2` overlap guaranteed!)
    main_roads, branch_roads, road_union, med_info_poly = build_road_corridors()
    emit_world_poly(root, main_roads, -0.06, 0.0, asphalt)
    emit_world_poly(root, branch_roads.difference(main_roads), -0.06, 0.0, asphalt_lot)

    # Information Rd North Terminal Central Median Island (`Y = 15000.0 .. 15035.2`) & Shangdi 9th St Median Strip
    med_info_safe = med_info_poly.difference(road_union.buffer(0.06))
    emit_world_poly(root, med_info_safe, -0.02, 0.16, curb_granite)
    emit_world_poly(root, med_info_safe.buffer(-0.34), 0.16, 0.20, median_soil)
    emit_world_poly(root, med_info_safe.buffer(-0.52), 0.20, 0.88, median_hedge)

    sd9_med_band = Polygon(SD9_EB_PTS + list(reversed(SD9_WB_PTS))).buffer(0).difference(road_union.buffer(0.10))
    emit_world_poly(root, sd9_med_band, -0.02, 0.16, curb_granite)
    emit_world_poly(root, sd9_med_band.buffer(-0.30), 0.16, 0.78, median_hedge)

    # 3. Sidewalks & Curbs along Information Rd North End, Shangdi 8th St, Shangdi 9th St & Information North Rd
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
        LineString(SD9_EB_PTS).buffer(4.30, cap_style=2),
        LineString(SD9_WB_PTS).buffer(4.30, cap_style=2),
        LineString(XINXI_N_WEST_ONEWAY_PTS).buffer(5.00, cap_style=2),
        LineString(XINXI_N_LOOP_EAST_ONEWAY_PTS).buffer(4.80, cap_style=2),
        LineString(BAIDU_BRANCH_9_10_PTS).buffer(5.20, cap_style=2),
    ])
    south_curb_ring = south_net_core.buffer(0.34).difference(road_union.buffer(0.06)).difference(
        unary_union(sw_10th + [lot_world, ramp_world, med_info_poly]).buffer(0.10)
    )
    south_walk_ring = south_net_core.buffer(3.85).difference(south_net_core.buffer(0.34)).difference(
        road_union.buffer(0.08)
    ).difference(unary_union(sw_10th + [lot_world, ramp_world, med_info_poly]).buffer(0.10))
    south_tactile_ring = south_net_core.buffer(2.25).difference(south_net_core.buffer(1.92)).difference(
        road_union.buffer(0.50)
    ).intersection(sbox(-13650.0, 15000.5, -13320.0, 15160.0))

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
    parcel_apron = sbox(-13999.6, 15000.2, -13080.0, 15940.0).difference(carve_out)
    emit_world_poly(root, parcel_apron, -0.02, 0.145, apron_stone)

    # 4. Crisp Road Markings on Information Rd North End (`BJ11_H03_01` & `BJ11_H03_02`), Shangdi 8th/9th St & One-Way Information North Rd!
    z_mw = 0.0036
    # Information Rd Northbound (`info-n-nb`, `w25659843`, `Y = 15000 -> 15047.4`):
    # Solid white bike-lane line (`u = +5.20`), dashed->solid motor-lane divider (`u = +0.15`), stop line & crosswalk!
    nb_bike_sep = LineString(_offset_edge(INFO_N_EAST_PTS, 5.20)).intersection(sbox(-13550.0, 15000.3, -13450.0, 15035.5))
    emit_world_paint(root, nb_bike_sep.buffer(0.075, cap_style=2), z_mw, paint_white)
    nb_div_line = LineString(_offset_edge(INFO_N_EAST_PTS, 0.15))
    for d0 in (1.5, 9.5, 17.5):
        p_a = nb_div_line.interpolate(d0)
        p_b = nb_div_line.interpolate(d0 + 3.6)
        emit_world_paint(root, LineString([p_a, p_b]).buffer(0.07, cap_style=2), z_mw, paint_white)
    # Solid approach lane divider + transverse stop line + zebra crosswalk at 8th St T-junction
    p_s0 = nb_div_line.interpolate(24.5)
    p_s1 = nb_div_line.interpolate(35.2)
    emit_world_paint(root, LineString([p_s0, p_s1]).buffer(0.075, cap_style=2), z_mw, paint_white)
    stop_nb_l = LineString(_offset_edge(INFO_N_EAST_PTS, -4.85)).interpolate(35.2)
    stop_nb_r = LineString(_offset_edge(INFO_N_EAST_PTS, 8.40)).interpolate(35.2)
    emit_world_paint(root, LineString([stop_nb_l, stop_nb_r]).buffer(0.20, cap_style=2), z_mw, paint_white)
    for ku_z in range(-4, 8):
        cl_z = LineString(_offset_edge(INFO_N_EAST_PTS, ku_z * 1.05 + 0.35))
        emit_world_paint(root, LineString([cl_z.interpolate(36.3), cl_z.interpolate(40.2)]).buffer(0.25, cap_style=2), z_mw + 0.0002, paint_white)
    # Northbound T-junction turn arrows (`336.44 deg`: inner lane right-turn onto one-way EB 8th St, outer motor lane right-turn!)
    _arrow_world(root, -13490.8, 15017.5, 336.8, paint_white, turn=-1)
    _arrow_world(root, -13486.2, 15019.4, 336.8, paint_white, turn=-1)
    _arrow_world(root, -13496.6, 15030.8, 337.2, paint_white, turn=-1)
    _arrow_world(root, -13492.0, 15032.7, 337.2, paint_white, turn=-1)

    # Information Rd Southbound (`info-n-sb`, `w25659856`, `Y = 15040.7 -> 15000.0`, visible in `BJ11_H03_02`!):
    sb_bike_sep = LineString(_offset_edge(INFO_N_WEST_PTS, -5.20)).intersection(sbox(-13550.0, 15000.3, -13450.0, 15033.0))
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

    # Shangdi 8th St (`w26328072`, one-way WSW -> ENE `66.1 deg`): dashed lane line + eastbound straight/right-turn arrows!
    sd8_cl = LineString(SD8_PTS)
    d8 = 12.0
    while d8 < sd8_cl.length - 12.0:
        pa, pb = sd8_cl.interpolate(d8), sd8_cl.interpolate(min(sd8_cl.length, d8 + 4.0))
        if not (-13536.0 <= pa.x <= -13492.0):
            emit_world_paint(root, LineString([pa, pb]).buffer(0.07, cap_style=2), z_mw, paint_white)
        d8 += 10.0
    # Crosswalk across 8th St west of Information Rd T-junction (`X ≈ -13533`) & east (`X ≈ -13492`)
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

    # Strictly ONE-WAY Markings on Information North Rd (`信息北路`, `w174649370` & `w691135604` southbound `~161 deg`)
    for pts_ow, brg_ow in ((XINXI_N_WEST_ONEWAY_PTS, 163.0), (XINXI_N_LOOP_EAST_ONEWAY_PTS[10:], 159.3)):
        ow_cl = LineString(pts_ow)
        dow = 16.0
        while dow < ow_cl.length - 16.0:
            pa, pb = ow_cl.interpolate(dow), ow_cl.interpolate(min(ow_cl.length, dow + 4.0))
            emit_world_paint(root, LineString([pa, pb]).buffer(0.07, cap_style=2), z_mw, paint_white)
            if int(dow) % 60 < 12:
                pm = ow_cl.interpolate(dow + 7.5)
                _arrow_world(root, pm.x, pm.y, brg_ow, paint_white, turn=0)
            dow += 11.0

    # 5. Local Scope along Shangdi 10th St (`s10`: +X eastbound 72.86 deg, +Y NNW toward Huihuang Plaza)
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    # Huihuang International Plaza Forecourt Surface Parking Lot (`Z = 0.135 m`) & Smooth Sloped Driveway Ramp (`Z = 0.024 -> 0.135 m`)
    emit_world_poly(root, lot_world, -0.02, 0.135, asphalt_lot)
    s10.box((69.5, 10.52, 0.011), (10.6, 0.24, 0.024), curb_granite)
    ramp_pts = [
        (64.2, 10.64, 0.024), (74.8, 10.64, 0.024), (74.8, 15.82, 0.135), (64.2, 15.82, 0.135),
        (64.2, 10.64, -0.05), (74.8, 10.64, -0.05), (74.8, 15.82, -0.05), (64.2, 15.82, -0.05),
    ]
    s10.mesh(ramp_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), asphalt_lot)
    for kp_h in range(18):
        sp_h = 77.0 + kp_h * 5.2
        s10.box((sp_h, 20.5, 0.136), (0.10, 4.8, 0.004), paint_white)

    # North & South Granite Curbs, Sidewalks & Dark-Green Winter Frost-Cloth Hedge Boxes (`SD_02_axis` & `H03-SJ`!)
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
            s10.box((hmid, vh_c, 0.53), (hlen, 1.04, 0.76), frost_cloth)
            s10.box((hmid, vh_c, 0.915), (hlen + 0.04, 1.08, 0.03), frost_trim)
            n_posts = max(2, int(round(hlen / 3.2)))
            for kp_f in range(n_posts + 1):
                xp_f = hs0 + kp_f * (hlen / n_posts)
                s10.box((xp_f, vh_c, 0.53), (0.05, 1.09, 0.77), frost_trim)

    # 6. Shangdi 10th St Double-Yellow Centerline, Crosswalk, Hollow Diamonds, Directional Arrows & Bike Symbols!
    z_m = 0.0035
    for s_y0, s_y1 in ((-115.0, -16.0), (2.0, 54.4), (61.4, 248.0)):
        for vy_off in (-0.18, 0.18):
            s10.quad((s_y0, vy_off - 0.065, z_m), (s_y1, vy_off - 0.065, z_m),
                     (s_y1, vy_off + 0.065, z_m), (s_y0, vy_off + 0.065, z_m), paint_yellow)
    # Continue double-yellow centerline along curved east extension of Shangdi 10th St (`(-13610, 15673) -> (-13502, 15704)`)
    sd10_e_cl = LineString(SD10_EAST_EXT_PTS[2:])
    emit_world_paint(root, sd10_e_cl.parallel_offset(0.18, "left").buffer(0.065, cap_style=2), z_m, paint_yellow)
    emit_world_paint(root, sd10_e_cl.parallel_offset(0.18, "right").buffer(0.065, cap_style=2), z_m, paint_yellow)

    s10.quad((54.1, -10.2, z_m), (54.48, -10.2, z_m), (54.48, -0.12, z_m), (54.1, -0.12, z_m), paint_white)
    s10.quad((61.15, 0.12, z_m), (61.53, 0.12, z_m), (61.53, 10.2, z_m), (61.15, 10.2, z_m), paint_white)

    v_z = -9.6
    while v_z <= 9.2:
        s10.quad((55.0, v_z, z_m + 0.0002), (60.5, v_z, z_m + 0.0002),
                 (60.5, v_z + 0.54, z_m + 0.0002), (55.0, v_z + 0.54, z_m + 0.0002), paint_white)
        v_z += 1.04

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
    _lane_arrow(s10, 74.0, -1.85, 0.0, paint_white, turn=0)
    _lane_arrow(s10, 74.0, -5.25, 0.0, paint_white, turn=0)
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
