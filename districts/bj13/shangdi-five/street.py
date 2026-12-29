"""BJ13 H02 `shangdi-five`: 5th-to-6th St Corridor, 6th St South Approach Markings, Median Noses & Campus Driveways.

BJ13 Upgrades (`BD_010 H02-LJ` & `BD_008 H02-TC`, `docs/parallel/BJ13-work.md` #2):
  1. Preserves exact Information Rd south (`Y = 14000.0`) & north (`Y = 15000.0`) dual carriageways (`8.376 m` median)
     and all 3 east `X = -13000.0` Qinghe-direction seams (`sd4`, `chuangye`, `sd5`), with ZERO new public intersections
     between Shangdi 5th St (`Y ~ 14318`) and Shangdi 6th St (`Y ~ 14590`).
  2. Upgrades Shangdi 6th St (`Y ~ 14590`) south approach & orthogonal junction (`BD_010 H02-LJ-F/R`):
     - Two longitudinal rows (`Y = 14536.0, 14555.5`) of verified 3-lane approach arrows:
       inner **Left-Turn + U-Turn compound arrow (`一左兼掉头`)**, middle **Straight arrow (`一直`)**, and outer
       **Straight + Right-Turn compound arrow (`一直右`)**;
     - Solid white approach lane dividers (`Y = 14530..14568.4`), transverse white stop lines (`Y = 14568.4` NB &
       `Y = 14610.6` SB), N/S & E/W zebra crosswalks across all 4 legs of 6th St x Information Rd, and continuous
       east-side `#6f3c37` dark-red non-motorized bicycle band (`暗红慢行带`) with white bicycle + straight arrow symbols.
  3. Sculpts recessed U-turn pockets (`中央绿带鼻端内凹掉头湾`) and rounded granite curb noses on both the south (`Y = 14552..14575.5`)
     and north (`Y = 14603.5..14627.0`) central median approaches to Shangdi 6th St (`H02-LJ-F` left & `H02-LJ-R` right).
  4. Links pedestrian walkways (`连续红砖/浅灰步行通道 + 盲道 + 转角过街坡口`) section-by-section with sloped dropped-curb
     campus vehicle gates (`园区车口下切花岗岩坡口`) along both sides of Information Rd between 5th St and 6th St.
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-13150.0, 14350.0, 0.0)
TILE_WORLD = sbox(-14000.0, 14000.0, -13000.0, 15000.0)

W_SLOPE_S = -72.29 / 160.49
E_SLOPE_S = -69.71 / 160.75
W_COS = math.cos(math.radians(155.75 - 180.0))
E_COS = math.cos(math.radians(360.0 - 336.56))

P5_0 = (-13179.417, 14322.060)
P5_1 = (-13045.188, 14383.074)
_DX5, _DY5 = P5_1[0] - P5_0[0], P5_1[1] - P5_0[1]
_LEN5 = math.hypot(_DX5, _DY5)
T5 = (_DX5 / _LEN5, _DY5 / _LEN5)
N5 = (-T5[1], T5[0])
YAW5 = math.atan2(T5[1], T5[0])

P5_2 = (-12918.858, 14439.080)
_DX5E, _DY5E = P5_2[0] - P5_1[0], P5_2[1] - P5_1[1]
_LEN5E = math.hypot(_DX5E, _DY5E)
T5E = (_DX5E / _LEN5E, _DY5E / _LEN5E)
N5E = (-T5E[1], T5E[0])
YAW5E = math.atan2(T5E[1], T5E[0])

# Local frame along `SD4_EAST_SEG` (`(-13057.211, 14049.503) -> (-12919.985, 14107.929)`, `v_left > 0` = NORTH, `v_left < 0` = SOUTH!)
P4_0 = (-13057.211, 14049.503)
P4_1 = (-12919.985, 14107.929)
_DX4, _DY4 = P4_1[0] - P4_0[0], P4_1[1] - P4_0[1]
_LEN4 = math.hypot(_DX4, _DY4)
T4 = (_DX4 / _LEN4, _DY4 / _LEN4)
N4 = (-T4[1], T4[0])
YAW4 = math.atan2(T4[1], T4[0])


def pt5(s_along: float, v_left: float) -> tuple[float, float]:
    return (P5_0[0] + s_along * T5[0] + v_left * N5[0], P5_0[1] + s_along * T5[1] + v_left * N5[1])


def pt4(d_along: float, v_left: float) -> tuple[float, float]:
    return (P4_0[0] + d_along * T4[0] + v_left * N4[0], P4_0[1] + d_along * T4[1] + v_left * N4[1])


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

SD4_EXT_LINE = LineString([
    (-13220.924, 13995.329),
    (-13074.417, 14042.985),
    (-13057.211, 14049.503),
    (-12919.985, 14107.929),
])

SD4_EAST_SEG = LineString([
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


def _offset_edge(pts: list[tuple[float, float]], u: float) -> list[tuple[float, float]]:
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
        if i in (0, n_pts - 1) and abs(nx) > 1e-3:
            edge.append((x + u / nx, y))
        else:
            edge.append((x + u * nx, y + u * ny))
    return edge


def _offset_corridor(pts: list[tuple[float, float]], u_right: float, u_left: float) -> Polygon:
    right_edge = _offset_edge(pts, u_right)
    left_edge = _offset_edge(pts, u_left)
    return Polygon(right_edge + list(reversed(left_edge)))


def x_on_polyline_at_y(pts: list[tuple[float, float]], wy: float) -> float:
    if wy <= pts[0][1]:
        return pts[0][0]
    if wy >= pts[-1][1]:
        return pts[-1][0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 <= wy <= y1:
            t = (wy - y0) / max(1e-6, y1 - y0)
            return x0 + t * (x1 - x0)
    return pts[-1][0]


def _rot_box(cx: float, cy: float, hx: float, hy: float, deg_ccw: float) -> Polygon:
    rad = math.radians(deg_ccw)
    ca, sa = math.cos(rad), math.sin(rad)
    return Polygon([
        (cx + sx * ca - sy * sa, cy + sx * sa + sy * ca)
        for sx, sy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))
    ])


def _arrow_world(root, wx: float, wy: float, bearing_deg: float, mat: int, right_branch: bool = False, left_branch: bool = False) -> None:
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
    if left_branch:
        sc.quad((-0.4, 0.13, z), (0.15, 0.13, z), (0.15, 0.76, z), (-0.4, 0.76, z), mat)
        sc.poly3d(((-0.70, 0.76, z), (-0.12, 1.42, z), (0.44, 0.76, z)), mat)


def _arrow_left_uturn_world(root, wx: float, wy: float, bearing_deg: float, mat: int) -> None:
    """Standard Beijing Left-Turn + U-Turn compound pavement arrow (`一左兼掉头`, `BD_010 H02-LJ-F` foreground left)."""
    if not (-13996.0 <= wx <= -13004.0 and 14004.0 <= wy <= 14996.0):
        return
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0036
    # Main longitudinal stem (no straight ahead tip; dedicated left + U-turn lane)
    sc.quad((-2.45, -0.14, z), (1.35, -0.14, z), (1.35, 0.14, z), (-2.45, 0.14, z), mat)
    # Forward 90-deg left-turn branch & triangle head (`+Y` in local frame = LEFT of travel direction)
    sc.quad((0.80, 0.14, z), (1.35, 0.14, z), (1.35, 0.86, z), (0.80, 0.86, z), mat)
    sc.poly3d(((0.52, 0.86, z), (1.08, 1.56, z), (1.64, 0.86, z)), mat)
    # Mid-stem 180-deg U-turn hook branch & backward-pointing triangle head
    sc.quad((-0.95, 0.14, z), (-0.45, 0.14, z), (-0.45, 1.04, z), (-0.95, 1.04, z), mat)
    sc.quad((-1.78, 0.78, z), (-0.45, 0.78, z), (-0.45, 1.04, z), (-1.78, 1.04, z), mat)
    sc.poly3d(((-1.78, 0.52, z), (-2.48, 0.91, z), (-1.78, 1.30, z)), mat)


def _bike_symbol_world(root, wx: float, wy: float, bearing_deg: float, mat: int) -> None:
    """Crisp white non-motorized bicycle + forward arrow pavement symbol (`BD_010 H02-LJ-F` right red bike lane)."""
    if not (-13996.0 <= wx <= -13004.0 and 14004.0 <= wy <= 14996.0):
        return
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0037
    # Rear & front wheel rings + frame bars + ahead arrow
    for cx_w in (-0.58, 0.58):
        sc.cylinder((cx_w, 0.0, z - 0.0005), (cx_w, 0.0, z), 0.34, mat, 14)
    sc.quad((-0.58, -0.05, z), (0.05, 0.24, z), (0.05, 0.31, z), (-0.58, 0.02, z), mat)
    sc.quad((0.05, 0.24, z), (0.58, -0.03, z), (0.58, 0.04, z), (0.05, 0.31, z), mat)
    sc.quad((-0.18, -0.04, z), (0.38, 0.28, z), (0.32, 0.34, z), (-0.24, 0.02, z), mat)
    sc.quad((1.25, -0.08, z), (2.15, -0.08, z), (2.15, 0.08, z), (1.25, 0.08, z), mat)
    sc.poly3d(((2.15, -0.26, z), (2.78, 0.0, z), (2.15, 0.26, z)), mat)


def _dropped_campus_driveway_world(
    root,
    curb_wx: float,
    curb_wy: float,
    inward_yaw_deg: float,
    width: float,
    depth: float,
    curb_mat: int,
    ramp_mat: int,
    paint_white: int,
    tactile_yel: int,
) -> Polygon:
    """Sloped dropped-curb campus vehicle gate apron linking sidewalk walkway smoothly across a campus driveway."""
    ox, oy, _ = ORIGIN
    yaw = math.radians(inward_yaw_deg)
    ca, sa = math.cos(yaw), math.sin(yaw)

    def to_w(dx_in: float, dy_lat: float) -> tuple[float, float]:
        return (curb_wx + dx_in * ca - dy_lat * sa, curb_wy + dx_in * sa + dy_lat * ca)

    ramp_poly = Polygon([
        to_w(0.0, -0.5 * width),
        to_w(depth, -0.5 * width),
        to_w(depth, 0.5 * width),
        to_w(0.0, 0.5 * width),
    ])
    if not (-13996.0 <= curb_wx <= -13004.0 and 14006.0 <= curb_wy <= 14994.0):
        return ramp_poly

    sc = root.child((curb_wx - ox, curb_wy - oy, 0.0), yaw)
    # Low 2.4 cm flush threshold curb lip at gutter
    sc.box((0.12, 0.0, 0.012), (0.24, width, 0.024), curb_mat)
    # Sloped granite-paver ramp (`Z = 0.024` at curb -> `Z = 0.142` at courtyard gate line)
    rv = [
        (0.24, -0.5 * width, 0.024), (0.24, 0.5 * width, 0.024),
        (depth, 0.5 * width, 0.142), (depth, -0.5 * width, 0.142),
        (0.24, -0.5 * width, -0.04), (0.24, 0.5 * width, -0.04),
        (depth, 0.5 * width, -0.04), (depth, -0.5 * width, -0.04),
    ]
    sc.mesh(rv, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), ramp_mat)
    # Sloped granite cheek curbs & tactile warning blisters on both pedestrian walkway edges
    for sgn in (-1.0, 1.0):
        y_ck = sgn * (0.5 * width - 0.10)
        sc.beam((0.24, y_ck, 0.040), (depth, y_ck, 0.148), 0.20, 0.06, curb_mat)
        sc.box((2.15, sgn * (0.5 * width + 0.34), 0.151), (0.65, 0.42, 0.006), tactile_yel)
    # Dashed white roadway edge guide across gate mouth + courtyard stop bar
    for ky_d in range(-3, 3):
        sc.quad((-0.18, ky_d * 1.25 + 0.15, 0.0035), (-0.06, ky_d * 1.25 + 0.15, 0.0035),
                (-0.06, ky_d * 1.25 + 0.85, 0.0035), (-0.18, ky_d * 1.25 + 0.85, 0.0035), paint_white)
    sc.box((depth + 0.45, 0.0, 0.1435), (0.14, width - 0.8, 0.003), paint_white)
    return ramp_poly


def build_street(ir, root) -> None:
    rng = Random(60201)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SD5_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#3c3f44", rough=0.84, kind="asphalt")
    asphalt_info = mat("AsphaltInfo", "#3a3d42", rough=0.84, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#32353a", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#36383d", rough=0.79, kind="asphalt")
    bike_red = mat("BikeLaneDarkRed", "#6f3c37", rough=0.80, kind="asphalt")
    tar_seam = mat("TarSeam", "#232528", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    ramp_paver = mat("DrivewayPaver", "#9d9a92", rough=0.76)
    apron_lot = mat("ApronLot", "#87847d", rough=0.83)
    courtyard_asph = mat("CourtyardAsphalt", "#585b62", rough=0.80, kind="asphalt")
    verge_grass = mat("VergeGrass", "#555941", rough=0.90)
    brick_red = mat("PermeableRedBrick", "#98695e", rough=0.80)
    sidewalk_grey = mat("SidewalkGrey", "#96938c", rough=0.78)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.75)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e6e3d8", rough=0.58, kind="paint")
    paint_yellow = mat("NoParkYellow", "#d8a42e", rough=0.58, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    emit_world_poly(root, TILE_WORLD, -0.32, -0.030, subgrade)

    west_carr = _offset_corridor(INFO_WEST_PTS, -8.60, 5.00)
    east_carr = _offset_corridor(INFO_EAST_PTS, -5.00, 8.60)
    med_corridor = Polygon(_offset_edge(INFO_WEST_PTS, 5.00) + list(reversed(_offset_edge(INFO_EAST_PTS, -5.00)))).buffer(0)

    # Recessed U-turn pockets carved into the central median noses at Shangdi 6th St (`中央绿带鼻端`, `BD_010 H02-LJ-F/R`)
    uturn_pocket_s = Polygon([
        (x_on_polyline_at_y(INFO_EAST_PTS, 14548.0) - 5.00 / E_COS, 14548.0),
        (x_on_polyline_at_y(INFO_EAST_PTS, 14557.5) - 6.45 / E_COS, 14557.5),
        (x_on_polyline_at_y(INFO_EAST_PTS, 14576.0) - 6.45 / E_COS, 14576.0),
        (x_on_polyline_at_y(INFO_EAST_PTS, 14576.0) - 4.80 / E_COS, 14576.0),
        (x_on_polyline_at_y(INFO_EAST_PTS, 14548.0) - 4.80 / E_COS, 14548.0),
    ])
    uturn_pocket_n = Polygon([
        (x_on_polyline_at_y(INFO_WEST_PTS, 14631.0) + 5.00 / W_COS, 14631.0),
        (x_on_polyline_at_y(INFO_WEST_PTS, 14621.5) + 6.45 / W_COS, 14621.5),
        (x_on_polyline_at_y(INFO_WEST_PTS, 14603.0) + 6.45 / W_COS, 14603.0),
        (x_on_polyline_at_y(INFO_WEST_PTS, 14603.0) + 4.80 / W_COS, 14603.0),
        (x_on_polyline_at_y(INFO_WEST_PTS, 14631.0) + 4.80 / W_COS, 14631.0),
    ])

    junc_4th = med_corridor.intersection(sbox(-13600.0, 14034.5, -13000.0, 14058.5)).buffer(1.2)
    junc_5th = med_corridor.intersection(sbox(-13600.0, 14303.5, -13000.0, 14333.5)).buffer(1.5)
    junc_6th = med_corridor.intersection(sbox(-13600.0, 14575.5, -13000.0, 14603.5)).buffer(1.8)
    junc_7th = med_corridor.intersection(sbox(-13600.0, 14835.0, -13000.0, 14876.0)).buffer(1.8)

    sd4_poly = SD4_EXT_LINE.buffer(5.20, cap_style=2, join_style=2)
    chuangye_poly = CHUANGYE_EXT_LINE.buffer(5.50, cap_style=2, join_style=2)
    sd5_east_seam_poly = SD5_EAST_EXT_LINE.buffer(5.20, cap_style=2, join_style=2)

    sd5_west = LineString([(-13467.0, 14191.65), (-13333.81, 14252.79), (-13196.17, 14314.82), P5_0]).buffer(5.20, cap_style=2)
    sd5_mid_poly = Polygon([pt5(-6.0, -5.40), pt5(149.0, -5.40), pt5(149.0, 5.00), pt5(-6.0, 5.00)])
    fillet_5th_info = Polygon([(-13167.5, 14293.0), (-13155.2, 14298.8), pt5(22.0, -5.40), P5_0])
    chuangye_5th_flare = Polygon([pt5(136.5, -9.2), pt5(158.0, -9.2), pt5(158.0, 9.2), pt5(136.5, 9.2)])

    # Shangdi 6th St (`w26388412`) + wide chamfered right-turn corner radii (`BD_010 H02-LJ-F/R`)
    sd6_line = LineString([(-13590.8, 14462.1), (-13456.6, 14524.7), (-13315.7, 14585.9), (-13301.5, 14592.7), (-13165.24, 14654.61), (-13024.6, 14714.1)])
    sd6_poly = unary_union([
        sd6_line.buffer(5.20, cap_style=2),
        LineString([(-13326.0, 14581.2), (-13309.0, 14571.0)]).buffer(3.2, cap_style=1),
        LineString([(-13290.0, 14597.8), (-13294.5, 14579.0)]).buffer(3.6, cap_style=1),
        LineString([(-13327.0, 14582.5), (-13323.5, 14602.0)]).buffer(3.4, cap_style=1),
        LineString([(-13291.5, 14598.8), (-13308.0, 14608.5)]).buffer(3.4, cap_style=1),
    ])
    sd7_line = LineString([(-13704.0, 14723.1), (-13435.3, 14843.5), (-13425.5, 14859.5), (-13282.57, 14908.31), (-13152.4, 14947.9)])
    sd7_poly = sd7_line.buffer(7.50, cap_style=2)
    kaituo_poly = LineString([(-13220.92, 13995.33), (-13333.81, 14252.79), (-13456.6, 14524.7), (-13577.5, 14783.6)]).buffer(5.20, cap_style=2)

    # Strictly ZERO new public streets between 5th and 6th St!
    # Campus vehicle mouths stop cleanly at the outer curb line (`u = ±8.60`) and transition onto sloped dropped-curb aprons!
    campus_curb_Specs = [
        # (curb_wx, curb_wy, inward_yaw_deg, gate_width, ramp_depth)
        (x_on_polyline_at_y(INFO_EAST_PTS, 14198.0) + 8.60 / E_COS, 14198.0, 24.5, 7.6, 4.6),
        (x_on_polyline_at_y(INFO_WEST_PTS, 14226.5) - 8.60 / W_COS, 14226.5, 204.5, 7.4, 4.6),
        (x_on_polyline_at_y(INFO_WEST_PTS, 14415.0) - 8.60 / W_COS, 14415.0, 204.5, 7.8, 4.6),
        (x_on_polyline_at_y(INFO_EAST_PTS, 14476.5) + 8.60 / E_COS, 14476.5, 24.5, 7.8, 4.6),
        (x_on_polyline_at_y(INFO_EAST_PTS, 14700.0) + 8.60 / E_COS, 14700.0, 24.5, 7.6, 4.6),
        (-13019.0, 14334.6, 24.5, 7.4, 4.2),
        (-13094.2, 14501.8, 24.5, 7.6, 4.2),
    ]

    info_roads = unary_union([west_carr, east_carr, uturn_pocket_s, uturn_pocket_n, junc_4th, junc_5th, junc_6th, junc_7th])
    branch_roads = unary_union([
        sd4_poly, chuangye_poly, sd5_east_seam_poly, sd5_west, sd5_mid_poly,
        fillet_5th_info, chuangye_5th_flare, sd6_poly, sd7_poly, kaituo_poly,
    ])
    road_union = unary_union([info_roads, branch_roads])

    emit_world_poly(root, info_roads, -0.06, 0.0, asphalt_info)
    emit_world_poly(root, branch_roads.difference(info_roads), -0.06, 0.0, asphalt)

    # Continuous Dark-Red Non-Motorized Bicycle Band along east side & west side of Information Rd (`BD_010 H02-LJ-F/R`)
    junc_gaps_all = unary_union([
        junc_4th.buffer(4.0), junc_5th.buffer(5.0), junc_6th.buffer(5.2), junc_7th.buffer(5.0),
        sd4_poly.buffer(1.2), sd6_poly.buffer(1.2), sd7_poly.buffer(1.2),
    ])
    east_bike_band = _offset_corridor(INFO_EAST_PTS, 5.86, 8.56).difference(junc_gaps_all).intersection(sbox(-14000.0, 14004.0, -13000.0, 14996.0))
    west_bike_band = _offset_corridor(INFO_WEST_PTS, -8.56, -5.86).difference(junc_gaps_all).intersection(sbox(-14000.0, 14338.0, -13000.0, 14996.0))
    emit_world_paint(root, east_bike_band, 0.0022, bike_red)
    emit_world_paint(root, west_bike_band, 0.0022, bike_red)

    for wy_bs in (14380.0, 14450.0, 14522.0, 14554.0, 14636.0):
        _bike_symbol_world(root, x_on_polyline_at_y(INFO_EAST_PTS, wy_bs) + 7.20 / E_COS, wy_bs, 336.56, paint_white)
    for wy_bs_w in (14540.0, 14632.0):
        _bike_symbol_world(root, x_on_polyline_at_y(INFO_WEST_PTS, wy_bs_w) - 7.20 / W_COS, wy_bs_w, 155.75, paint_white)

    # Build Sloped Dropped-Curb Campus Gate Aprons & Internal Courtyard Throats (`步行通道和园区车口逐段衔接`)
    campus_ramp_polys = []
    campus_courtyard_throats = []
    for c_wx, c_wy, c_yaw, c_w, c_d in campus_curb_Specs:
        rp = _dropped_campus_driveway_world(root, c_wx, c_wy, c_yaw, c_w, c_d, curb_granite, ramp_paver, paint_white, tactile_yel)
        campus_ramp_polys.append(rp)
        rad_y = math.radians(c_yaw)
        p_in0 = (c_wx + c_d * math.cos(rad_y), c_wy + c_d * math.sin(rad_y))
        p_in1 = (c_wx + (c_d + 14.0) * math.cos(rad_y), c_wy + (c_d + 14.0) * math.sin(rad_y))
        campus_courtyard_throats.append(LineString([p_in0, p_in1]).buffer(0.48 * c_w, cap_style=2))
    campus_ramps_union = unary_union(campus_ramp_polys)
    campus_throats_in_union = unary_union(campus_courtyard_throats).difference(road_union.buffer(0.2)).difference(campus_ramps_union)

    # 3. Sidewalks, Granite Curbs, 6th St Corner Plazas, Tactile Paving & 4th St South Driveway Ramp!
    sw_polys = []
    curb_polys = []

    iw_curb_full = _offset_corridor(INFO_WEST_PTS, -8.88, -8.60).difference(road_union.buffer(0.02)).difference(campus_ramps_union)
    iw_sw_full = _offset_corridor(INFO_WEST_PTS, -13.10, -8.88).difference(road_union.buffer(0.02)).difference(campus_ramps_union)
    ie_curb_full = _offset_corridor(INFO_EAST_PTS, 8.60, 8.88).difference(road_union.buffer(0.02)).difference(campus_ramps_union)
    ie_sw_full = _offset_corridor(INFO_EAST_PTS, 8.88, 13.10).difference(road_union.buffer(0.02)).difference(campus_ramps_union)
    emit_world_poly(root, iw_curb_full, -0.02, 0.156, curb_granite)
    emit_world_poly(root, iw_sw_full, -0.02, 0.150, sidewalk_grey)
    emit_world_poly(root, ie_curb_full, -0.02, 0.156, curb_granite)
    emit_world_poly(root, ie_sw_full, -0.02, 0.150, brick_red)
    curb_polys.extend([iw_curb_full, ie_curb_full])
    sw_polys.extend([iw_sw_full, ie_sw_full])

    # Continuous West & East Information Rd yellow tactile guidance strips (`步行通道盲道逐段衔接`)
    iw_tac = _offset_corridor(INFO_WEST_PTS, -11.15, -10.78).difference(road_union.buffer(0.18)).difference(campus_ramps_union.buffer(0.10))
    ie_tac = _offset_corridor(INFO_EAST_PTS, 10.78, 11.15).difference(road_union.buffer(0.18)).difference(campus_ramps_union.buffer(0.10))
    emit_world_poly(root, iw_tac, 0.148, 0.154, tactile_yel)
    emit_world_poly(root, ie_tac, 0.148, 0.154, tactile_yel)

    # Dropped south driveway ramp box on Shangdi 4th St (`BD_008 H02-TC-F/R`: `d in [30.0, 37.4], v in [-9.0, -5.20]`)
    sd4_south_ramp_poly = Polygon([pt4(30.0, -9.05), pt4(37.4, -9.05), pt4(37.4, -5.20), pt4(30.0, -5.20)])

    for ext_ln, hw in ((SD4_EXT_LINE, 5.20), (CHUANGYE_EXT_LINE, 5.50), (SD5_EAST_EXT_LINE, 5.20)):
        c_ring = ext_ln.buffer(hw + 0.28, cap_style=2, join_style=2).difference(road_union.buffer(0.02)).difference(campus_ramps_union)
        s_ring = (
            ext_ln.buffer(hw + 3.80, cap_style=2, join_style=2)
            .difference(ext_ln.buffer(hw + 0.28, cap_style=2, join_style=2))
            .difference(road_union.buffer(0.02))
            .difference(campus_ramps_union)
        )
        if ext_ln is SD4_EXT_LINE:
            c_ring = c_ring.difference(sd4_south_ramp_poly)
            s_ring = s_ring.difference(sd4_south_ramp_poly)
        emit_world_poly(root, c_ring, -0.02, 0.155, curb_granite)
        emit_world_poly(root, s_ring, -0.02, 0.148, brick_red)
        curb_polys.append(c_ring)
        sw_polys.append(s_ring)

    # Sloped dropped-curb driveway apron on 4th St south entrance (`H02-TC-F/R`)
    s4_scope = root.child((P4_0[0] - ox, P4_0[1] - oy, 0.0), YAW4)
    s4_scope.box((33.7, -5.26, 0.012), (7.4, 0.18, 0.026), curb_granite)
    s4_ramp_verts = [
        (30.0, -5.32, 0.026), (37.4, -5.32, 0.026), (37.4, -9.05, 0.142), (30.0, -9.05, 0.142),
        (30.0, -5.32, -0.04), (37.4, -5.32, -0.04), (37.4, -9.05, -0.04), (30.0, -9.05, -0.04),
    ]
    s4_scope.mesh(s4_ramp_verts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), ramp_paver)
    for d_chk in (30.08, 37.32):
        s4_scope.beam((d_chk, -5.32, 0.04), (d_chk, -9.05, 0.146), 0.20, 0.06, curb_granite)

    for side_4t in ("left", "right"):
        t4_strip = SD4_EAST_SEG.parallel_offset(7.05, side_4t).buffer(0.18, cap_style=2).difference(road_union.buffer(0.45)).difference(sd4_south_ramp_poly)
        emit_world_poly(root, t4_strip, 0.147, 0.153, tactile_yel)

    verge_4n = (
        SD4_EAST_SEG.parallel_offset(8.65, "left")
        .buffer(0.85, cap_style=2)
        .difference(road_union.buffer(2.8))
        .difference(LineString(INFO_EAST_PTS).buffer(13.25))
    )
    emit_world_poly(root, verge_4n, 0.135, 0.150, verge_grass)

    # Rounded granite-curbed evergreen median islands with sculpted U-turn pocket noses at 6th St (`BD_010 H02-LJ-F/R`)!
    med_polys = []
    for y_m0, y_m1 in ((14000.0, 14034.5), (14058.5, 14303.5), (14333.5, 14575.5), (14603.5, 14835.0), (14876.0, 15000.0)):
        mp = med_corridor.intersection(sbox(-13600.0, y_m0, -13000.1, y_m1)).difference(road_union.buffer(0.01))
        if y_m0 > 14001.0 and y_m1 < 14999.0:
            mp = mp.buffer(-0.65, join_style=1).buffer(0.65, join_style=1)
        if not mp.is_empty:
            med_polys.append(mp)
            emit_world_poly(root, mp, -0.02, 0.180, curb_granite)
            emit_world_poly(root, mp.buffer(-0.28), 0.16, 0.200, hedge_soil)

    # Shangdi 6th St x Information Rd wide corner pedestrian walkways & plaza aprons (`BD_010 H02-LJ-F/R`)
    sd6_corner_plazas = unary_union([
        Polygon([(-13356.0, 14585.0), (-13325.0, 14599.0), (-13336.0, 14626.0), (-13366.0, 14612.0)]),  # NW 弘源首著 plaza
        Polygon([(-13296.0, 14601.0), (-13264.0, 14615.0), (-13278.0, 14645.0), (-13310.0, 14628.0)]),  # NE 研华 corner plaza
        Polygon([(-13292.0, 14566.0), (-13265.0, 14578.0), (-13275.0, 14595.0), (-13300.0, 14583.0)]),  # SE 自主创新 corner plaza
        Polygon([(-13344.0, 14554.0), (-13314.0, 14567.0), (-13322.0, 14584.0), (-13352.0, 14570.0)]),  # SW corner plaza
    ]).difference(road_union.buffer(0.32))
    sd6_sw = unary_union([
        sd6_line.buffer(8.50, cap_style=2).difference(sd6_line.buffer(5.48, cap_style=2)),
        sd6_corner_plazas,
    ]).difference(road_union.buffer(0.04))
    sd6_cb = sd6_line.buffer(5.48, cap_style=2).difference(road_union.buffer(0.02))
    emit_world_poly(root, sd6_cb, -0.02, 0.155, curb_granite)
    emit_world_poly(root, sd6_sw, -0.02, 0.148, brick_red)
    curb_polys.append(sd6_cb)
    sw_polys.append(sd6_sw)

    # Tactile crosswalk landing strips at all 4 corners of 6th St x Information Rd
    for tac_6_pt in (
        (-13289.2, 14572.2), (-13294.2, 14608.0),
        (-13321.5, 14570.0), (-13327.0, 14605.8),
    ):
        emit_world_poly(root, _rot_box(tac_6_pt[0], tac_6_pt[1], 1.15, 0.28, 24.5).difference(road_union.buffer(0.15)), 0.147, 0.154, tactile_yel)

    chan_island = Polygon([(-13167.2, 14306.8), (-13162.8, 14309.0), (-13166.5, 14315.2)]).difference(road_union.buffer(0.01))
    if not chan_island.is_empty:
        emit_world_poly(root, chan_island, -0.02, 0.150, curb_granite)
        emit_world_poly(root, chan_island.buffer(-0.22), -0.01, 0.155, brick_red)
        med_polys.append(chan_island)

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

    sd4_yard_lane = unary_union([
        LineString([(-13046.5, 14069.5), (-12998.0, 14090.5)]).buffer(2.6, cap_style=2),
        LineString([(-13021.0, 14080.5), (-13031.5, 14105.0)]).buffer(2.4, cap_style=2),
    ]).difference(road_union.buffer(4.6))

    sd4_south_forecourt = (
        Polygon([pt4(15.0, -16.0), pt4(56.0, -16.0), pt4(56.0, -9.05), pt4(15.0, -9.05)])
        .difference(LineString(INFO_EAST_PTS).buffer(13.3))
        .intersection(sbox(-13999.8, 14000.3, -13001.6, 14999.8))
    )

    carve_out = unary_union([
        road_union.buffer(0.06),
        unary_union(curb_polys).buffer(0.01),
        unary_union(sw_polys).buffer(0.01),
        unary_union(med_polys).buffer(0.02),
        gate_ramp_world.buffer(0.02),
        courtyard_world.buffer(0.02),
        sd4_yard_lane.buffer(0.02),
        sd4_south_ramp_poly.buffer(0.01),
        sd4_south_forecourt.buffer(0.02),
        campus_ramps_union.buffer(0.01),
        campus_throats_in_union.buffer(0.02),
    ])
    parcel_apron = TILE_WORLD.difference(carve_out)
    emit_world_poly(root, parcel_apron, -0.02, 0.140, apron_lot)
    emit_world_poly(root, sd4_yard_lane, -0.02, 0.144, courtyard_asph)
    emit_world_poly(root, sd4_south_forecourt, -0.02, 0.142, courtyard_asph)
    emit_world_poly(root, campus_throats_in_union, -0.02, 0.142, courtyard_asph)
    emit_world_paint(root, LineString([(-13044.0, 14068.2), (-13001.0, 14086.6)]).buffer(0.05), 0.1455, paint_white)

    # Perpendicular Internal Courtyard Parking Stalls (`院内垂直车位`, `H02-TC-F/R`)
    for d_bay_s in (17.0, 19.6, 22.2, 24.8, 27.4):
        p_b0, p_b1 = pt4(d_bay_s, -9.80), pt4(d_bay_s, -14.50)
        if p_b1[0] <= -13002.0:
            emit_world_paint(root, LineString([p_b0, p_b1]).buffer(0.055, cap_style=2), 0.1438, paint_white)
    emit_world_paint(root, LineString([pt4(17.0, -9.80), pt4(27.4, -9.80)]).buffer(0.055, cap_style=2), 0.1438, paint_white)

    for d_bay_e in (42.5, 45.1, 47.7, 50.3):
        p_e0, p_e1 = pt4(d_bay_e, -9.80), pt4(d_bay_e, -14.50)
        if p_e0[0] <= -13002.2 and p_e1[0] <= -13002.2:
            emit_world_paint(root, LineString([p_e0, p_e1]).buffer(0.055, cap_style=2), 0.1438, paint_white)
    emit_world_paint(root, LineString([pt4(42.5, -9.80), pt4(50.3, -9.80)]).buffer(0.055, cap_style=2), 0.1438, paint_white)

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

    # 5. Information Rd Markings (`Y = 14000..15000` + `BD_010 H02-LJ` 6th St Solid Dividers, Arrows, Stop Lines & Crosswalks)
    junc_gaps = unary_union([junc_4th.buffer(3.0), junc_5th.buffer(4.0), junc_6th.buffer(3.8), junc_7th.buffer(4.0)])
    uturn_s_cut = sbox(-13650.0, 14547.5, -13000.1, 14576.5)
    uturn_n_cut = sbox(-13650.0, 14602.5, -13000.1, 14631.5)

    emit_world_paint(root, _offset_corridor(INFO_WEST_PTS, -5.88, -5.72).difference(junc_gaps), 0.0034, paint_white)
    emit_world_paint(root, _offset_corridor(INFO_WEST_PTS, 4.64, 4.80).difference(junc_gaps).difference(uturn_n_cut), 0.0034, paint_white)
    emit_world_paint(root, _offset_corridor(INFO_EAST_PTS, -4.80, -4.64).difference(junc_gaps).difference(uturn_s_cut), 0.0034, paint_white)
    emit_world_paint(root, _offset_corridor(INFO_EAST_PTS, 5.72, 5.88).difference(junc_gaps), 0.0034, paint_white)

    # Curved solid white inner curb-edge lines tracing the recessed 6th St U-turn pockets (`H02-LJ-F` bottom-left & `H02-LJ-R` right!)
    s_pocket_line = LineString([
        (x_on_polyline_at_y(INFO_EAST_PTS, 14547.8) - 4.72 / E_COS, 14547.8),
        (x_on_polyline_at_y(INFO_EAST_PTS, 14557.5) - 6.18 / E_COS, 14557.5),
        (x_on_polyline_at_y(INFO_EAST_PTS, 14568.4) - 6.18 / E_COS, 14568.4),
    ]).buffer(0.08, cap_style=2)
    n_pocket_line = LineString([
        (x_on_polyline_at_y(INFO_WEST_PTS, 14631.2) + 4.72 / W_COS, 14631.2),
        (x_on_polyline_at_y(INFO_WEST_PTS, 14621.5) + 6.18 / W_COS, 14621.5),
        (x_on_polyline_at_y(INFO_WEST_PTS, 14610.6) + 6.18 / W_COS, 14610.6),
    ]).buffer(0.08, cap_style=2)
    emit_world_paint(root, s_pocket_line, 0.0035, paint_white)
    emit_world_paint(root, n_pocket_line, 0.0035, paint_white)

    # Solid white approach lane dividers (`Y = 14528..14568.4` NB south of 6th St; `Y = 14610.6..14648` SB north of 6th St)
    nb6_solid_band = sbox(-13650.0, 14528.0, -13000.1, 14568.4)
    sb6_solid_band = sbox(-13650.0, 14610.6, -13000.1, 14648.0)
    for u_d in (-2.20, 1.40):
        w_rib = _offset_corridor(INFO_WEST_PTS, u_d - 0.075, u_d + 0.075).difference(junc_gaps)
        e_rib = _offset_corridor(INFO_EAST_PTS, -u_d - 0.075, -u_d + 0.075).difference(junc_gaps)
        emit_world_paint(root, e_rib.intersection(nb6_solid_band), 0.0035, paint_white)
        emit_world_paint(root, w_rib.intersection(sb6_solid_band), 0.0035, paint_white)
        for y_d in range(14001, 14996, 9):
            if 14526 <= y_d <= 14572:
                band_w = sbox(-13650.0, float(y_d), -13000.1, float(y_d + 4))
                emit_world_paint(root, w_rib.intersection(band_w), 0.0034, paint_white)
                continue
            if 14608 <= y_d <= 14650:
                band_e = sbox(-13650.0, float(y_d), -13000.1, float(y_d + 4))
                emit_world_paint(root, e_rib.intersection(band_e), 0.0034, paint_white)
                continue
            band = sbox(-13650.0, float(y_d), -13000.1, float(y_d + 4))
            emit_world_paint(root, w_rib.intersection(band), 0.0034, paint_white)
            emit_world_paint(root, e_rib.intersection(band), 0.0034, paint_white)

    # Transverse white stop lines at 6th St south approach (`Y = 14568.4`) & north approach (`Y = 14610.6`)
    xe_stop_s = x_on_polyline_at_y(INFO_EAST_PTS, 14568.4)
    emit_world_paint(
        root,
        LineString([(xe_stop_s - 6.18 / E_COS, 14568.4), (xe_stop_s + 8.48 / E_COS, 14568.4)]).buffer(0.18, cap_style=2),
        0.0036,
        paint_white,
    )
    xw_stop_n = x_on_polyline_at_y(INFO_WEST_PTS, 14610.6)
    emit_world_paint(
        root,
        LineString([(xw_stop_n - 8.48 / W_COS, 14610.6), (xw_stop_n + 6.18 / W_COS, 14610.6)]).buffer(0.18, cap_style=2),
        0.0036,
        paint_white,
    )

    # `BD_010 H02-LJ-F/R`: 6th St x Information Rd N/S (`Y = 14571.8, 14607.2`) & E/W zebra crosswalks!
    for y_zc in (14032.5, 14299.5, 14335.5, 14571.8, 14607.2):
        xc_mid = 0.5 * (x_on_polyline_at_y(INFO_WEST_PTS, y_zc) + x_on_polyline_at_y(INFO_EAST_PTS, y_zc))
        for kz in range(-13, 14):
            zx = xc_mid + kz * 1.60
            emit_world_paint(root, sbox(zx - 0.28, y_zc - 1.9, zx + 0.28, y_zc + 1.9).intersection(info_roads.buffer(-0.35)), 0.0036, paint_white)

    # E/W zebra crosswalks across the west and east legs of Shangdi 6th St (`BD_010 H02-LJ-F` left & right!)
    sd6_yaw_deg = math.degrees(math.atan2(14654.61 - 14592.70, -13165.24 - (-13301.50)))
    for cx_6w, cy_6w in ((-13330.8, 14579.2), (-13286.4, 14599.5)):
        rad6 = math.radians(sd6_yaw_deg + 90.0)
        for kz6 in range(-5, 6):
            px6 = cx_6w + kz6 * 0.96 * math.cos(rad6)
            py6 = cy_6w + kz6 * 0.96 * math.sin(rad6)
            emit_world_paint(root, _rot_box(px6, py6, 1.85, 0.24, sd6_yaw_deg).intersection(sd6_poly.buffer(-0.25)), 0.0036, paint_white)

    # Two longitudinal rows of 6th St South Approach 3-lane Arrows (`一左兼掉头 + 一直 + 一直右`, `BD_010 H02-LJ-F`!)
    for wy_ar6, u_left6 in ((14536.0, -3.10), (14555.0, -3.65)):
        xe_6 = x_on_polyline_at_y(INFO_EAST_PTS, wy_ar6)
        _arrow_left_uturn_world(root, xe_6 + u_left6 / E_COS, wy_ar6, 336.56, paint_white)
        _arrow_world(root, xe_6 + 0.45 / E_COS, wy_ar6, 336.56, paint_white)
        _arrow_world(root, xe_6 + 3.95 / E_COS, wy_ar6, 336.56, paint_white, right_branch=True)

    # Symmetric 6th St North Approach Southbound 3-lane Arrows (`H02-LJ-R` foreground lanes!)
    for wy_sb6, u_left_sb in ((14642.0, 3.10), (14623.0, 3.65)):
        xw_6 = x_on_polyline_at_y(INFO_WEST_PTS, wy_sb6)
        _arrow_left_uturn_world(root, xw_6 + u_left_sb / W_COS, wy_sb6, 155.75, paint_white)
        _arrow_world(root, xw_6 - 0.45 / W_COS, wy_sb6, 155.75, paint_white)
        _arrow_world(root, xw_6 - 3.95 / W_COS, wy_sb6, 155.75, paint_white, right_branch=True)

    # Shangdi 6th St center double/dashed line & edge lines outside the intersection box
    sd6_junc_cut = info_roads.buffer(4.5).union(chuangye_poly.buffer(3.5))
    for v_s6 in (-2.75, 2.75):
        ln_s6 = sd6_line.parallel_offset(abs(v_s6), "left" if v_s6 > 0 else "right")
        emit_world_paint(root, ln_s6.buffer(0.065, cap_style=2).difference(sd6_junc_cut), 0.0035, paint_white)
    emit_world_paint(root, sd6_line.buffer(0.07, cap_style=2).difference(sd6_junc_cut), 0.0035, paint_yellow)

    for kv_z in range(-5, 5):
        vz = kv_z * 0.95 + 0.20
        s5_scope.quad((5.5, vz - 0.24, 0.0036), (9.3, vz - 0.24, 0.0036), (9.3, vz + 0.24, 0.0036), (5.5, vz + 0.24, 0.0036), paint_white)

    s5_scope.quad((11.5, -2.86, 0.0035), (138.0, -2.86, 0.0035), (138.0, -2.73, 0.0035), (11.5, -2.73, 0.0035), paint_white)
    for sa_l, sb_l in ((11.5, 43.8), (63.4, 138.0)):
        s5_scope.quad((sa_l, 2.66, 0.0035), (sb_l, 2.66, 0.0035), (sb_l, 2.78, 0.0035), (sa_l, 2.78, 0.0035), paint_white)
    for sg_d in range(45, 62, 3):
        s5_scope.quad((float(sg_d), 4.78, 0.0035), (float(sg_d + 1.4), 4.78, 0.0035),
                      (float(sg_d + 1.4), 4.90, 0.0035), (float(sg_d), 4.90, 0.0035), paint_white)

    cy_junc_box = chuangye_poly.buffer(3.2)
    for v_e5 in (-2.70, 2.70):
        ln_off = SD5_EAST_EXT_LINE.parallel_offset(abs(v_e5), "left" if v_e5 > 0 else "right")
        emit_world_paint(root, ln_off.buffer(0.065, cap_style=2).difference(cy_junc_box), 0.0035, paint_white)

    for v_s4 in (-2.70, 2.70):
        ln_s4 = SD4_EXT_LINE.parallel_offset(abs(v_s4), "left" if v_s4 > 0 else "right")
        emit_world_paint(root, ln_s4.buffer(0.065, cap_style=2).difference(info_roads.buffer(2.5)), 0.0035, paint_white)
    _arrow_world(root, -13022.0, 14064.6, 246.94, paint_white)

    # Verified BOTH-SIDE Parallel Parking Stalls along Shangdi 4th St (`BD_008 H02-TC-F/R`)
    sd4_n_stall_ln = SD4_EAST_SEG.parallel_offset(3.95, "left")
    for d0_4s in range(18, 60, 6):
        p_4s = sd4_n_stall_ln.interpolate(float(d0_4s + 3))
        if p_4s.x <= -13001.5:
            st_poly = _rot_box(p_4s.x, p_4s.y, 2.95, 1.05, 23.06)
            emit_world_paint(root, st_poly.exterior.buffer(0.055).difference(info_roads.buffer(2.5)), 0.0036, paint_white)

    sd4_s_stall_ln = SD4_EAST_SEG.parallel_offset(3.95, "right")
    for d0_ss in (15.5, 21.5, 38.5, 44.5, 50.5):
        p_ss = sd4_s_stall_ln.interpolate(d0_ss + 3.0)
        if p_ss.x <= -13001.8:
            ss_poly = _rot_box(p_ss.x, p_ss.y, 2.95, 1.05, 23.06)
            emit_world_paint(root, ss_poly.exterior.buffer(0.055).difference(info_roads.buffer(2.5)), 0.0036, paint_white)

    z_y4 = 0.0037
    for va4, vb4 in ((-5.08, -4.96), (-2.96, -2.84)):
        s4_scope.quad((27.8, va4, z_y4), (38.2, va4, z_y4), (38.2, vb4, z_y4), (27.8, vb4, z_y4), paint_yellow)
    for d_seg4, d_nxt4 in ((27.8, 33.0), (33.0, 38.2)):
        s4_scope.quad((d_seg4, -5.08, z_y4), (d_seg4 + 0.12, -5.08, z_y4), (d_seg4 + 0.12, -2.84, z_y4), (d_seg4, -2.84, z_y4), paint_yellow)
        s4_scope.poly3d(((d_seg4, -5.02, z_y4), (d_seg4 + 0.14, -5.02, z_y4), (d_nxt4, -2.90, z_y4), (d_nxt4 - 0.14, -2.90, z_y4)), paint_yellow)
        s4_scope.poly3d(((d_seg4, -2.90, z_y4), (d_nxt4 - 0.14, -5.02, z_y4), (d_nxt4, -5.02, z_y4), (d_seg4 + 0.14, -2.90, z_y4)), paint_yellow)
    s4_scope.quad((38.08, -5.08, z_y4), (38.20, -5.08, z_y4), (38.20, -2.84, z_y4), (38.08, -2.84, z_y4), paint_yellow)

    cy_gaps = unary_union([sd5_mid_poly.buffer(3.0), sd5_east_seam_poly.buffer(3.0), sd6_poly.buffer(3.0), sd7_poly.buffer(3.0)])
    for v_cy in (-3.00, 3.00):
        ln_cy = CHUANGYE_EXT_LINE.parallel_offset(abs(v_cy), "left" if v_cy > 0 else "right")
        emit_world_paint(root, ln_cy.buffer(0.065, cap_style=2).difference(cy_gaps), 0.0035, paint_white)
    cy_center = CHUANGYE_EXT_LINE.buffer(0.06, cap_style=2).difference(cy_gaps)
    for y_cy in range(14275, 14990, 10):
        emit_world_paint(root, cy_center.intersection(sbox(-13400.0, float(y_cy), -13000.0, float(y_cy + 4))), 0.0035, paint_white)
    _arrow_world(root, -13054.5, 14403.5, 155.53, paint_white, right_branch=False)
    _arrow_world(root, -13031.5, 14353.0, 155.53, paint_white, right_branch=False)
    _arrow_world(root, -13012.0, 14310.2, 155.53, paint_white, right_branch=False)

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
