"""BJ13 H05 `tiancun`: Divided Tiancun Rd + Fushi Rd Slow Side-Bands & Yuquan Rd Right-Turn Receiving Segment (`H05-YS`).

BJ13 Upgrades (`按 H05-YS、Ref_W21_facade 延伸桥下可见的慢行边带和西进口右转接收段... 保留蓝色折线，对齐 H04 地面双幅和高架断面。不建假匝道`):
  1. Preserves northern Tiancun Rd (`田村路`, `Y ≈ 1972.8, 1980.4`) 100% independent of Fushi Rd (`不建假匝道`), while adding
     additional white non-motorized parking corrals & bicycle ground icons along the commercial long-wall frontage (`W21_facade`).
  2. Extends Fushi Rd under-viaduct dual carriageways & visible dark-reddish non-motorized slow side-bands (`慢行边带`,
     `#7e3b35` colored bike-lane strips + white edge lines + bicycle symbols + curbside storm-drain grates) from
     `X = -18000.0` across Yuquan Rd to `X = -17806.0` (`194 m` total eastward extent), aligned 1:1 with `H04 fushi-brt`
     (`fs-east` `1588.452 / 12.6 m`, `fs-west` `1622.840 / 16.0 m`, `#845850` bullnose separator islands).
  3. Builds the Yuquan Rd west-approach swept right-turn flare & southbound receiving segment (`西进口右转导流与南向接收段`,
     `BD_009 H05-YS-F/R` right foreground): rounded SW curb fillet, channelized right-turn guide stripes & curved arrow
     feeding into dual southbound motor receiving lanes (`X ∈ [-17922, -17903.5], Y = 1548 -> 1468`) + outer dark-red
     non-motorized receiving band + south-arm red-and-white pedestrian crossing & west red-brick sidewalk.
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-17700.0, 1960.0, 0.0)
TILE_WORLD = sbox(-18000.0, 1000.2, -17000.2, 2000.0)

# --- Northern Corridor: Tiancun Rd (`田村路`, `Y ≈ 1973, 1980`, kept completely independent!) ---
TC_EB_PTS = [
    (-18000.0, 1972.833),
    (-17910.59, 1971.80),
    (-17888.66, 1969.79),
    (-17812.24, 1965.85),
    (-17500.00, 1951.06),
    (-17380.00, 1945.38),
]

TC_WB_PTS = [
    (-18000.0, 1980.433),
    (-17918.31, 1981.60),
    (-17891.02, 1981.49),
    (-17781.64, 1977.64),
    (-17733.91, 1972.51),
    (-17604.97, 1966.01),
    (-17380.00, 1955.25),
]

# --- Southern Corridor: Fushi Rd (`阜石路`, `X = -18000.0 -> -17806.0`, `194 m` eastward extension from H04, NO fake ramps!) ---
FS_COS_WB = math.cos(math.radians(294.66 - 270.0))
FS_COS_EB = math.cos(math.radians(114.53 - 90.0))
FS_COS_V = math.cos(math.radians(24.92))

FS_WB_GROUND_PTS = [
    (-18000.000, 1630.322),
    (-17945.039, 1605.089),
    (-17911.447, 1587.712),
    (-17890.809, 1579.573),
    (-17861.539, 1565.771),
    (-17852.000, 1561.272),
    (-17806.000, 1539.840),
]

FS_EB_GROUND_PTS = [
    (-18000.000, 1589.441),
    (-17921.216, 1553.491),
    (-17911.857, 1549.282),
    (-17889.537, 1539.556),
    (-17852.000, 1521.922),
    (-17806.000, 1500.520),
]

FS_WB_VIADUCT_PTS = [
    (-18000.000, 1617.776),
    (-17900.356, 1571.456),
    (-17852.000, 1548.978),
    (-17806.000, 1527.595),
]

FS_EB_VIADUCT_PTS = [
    (-18000.000, 1604.975),
    (-17900.569, 1558.809),
    (-17852.000, 1536.286),
    (-17806.000, 1514.949),
]


def y_tc(pts: list[tuple[float, float]], wx: float) -> float:
    if wx <= pts[0][0]:
        return pts[0][1]
    if wx >= pts[-1][0]:
        return pts[-1][1]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= wx <= x1:
            t = (wx - x0) / max(1e-6, x1 - x0)
            return y0 + t * (y1 - y0)
    return pts[-1][1]


def y_interp(pts: list[tuple[float, float]], wx: float) -> float:
    ordered = sorted(pts, key=lambda p: p[0])
    if wx <= ordered[0][0]:
        return ordered[0][1]
    if wx >= ordered[-1][0]:
        return ordered[-1][1]
    for (x0, y0), (x1, y1) in zip(ordered, ordered[1:]):
        if x0 <= wx <= x1:
            t = (wx - x0) / max(1e-6, x1 - x0)
            return y0 + t * (y1 - y0)
    return ordered[-1][1]


def corridor_band_x(pts: list[tuple[float, float]], v_south: float, v_north: float, cos_seam: float) -> Polygon:
    ordered = sorted(pts, key=lambda p: p[0])
    south_edge, north_edge = [], []
    for i, (x, y) in enumerate(ordered):
        if (i == 0 or i == len(ordered) - 1) and abs(x - (-18000.0)) < 0.05:
            south_edge.append((x, y + v_south / cos_seam))
            north_edge.append((x, y + v_north / cos_seam))
            continue
        if i == 0:
            dx, dy = ordered[1][0] - x, ordered[1][1] - y
        elif i == len(ordered) - 1:
            dx, dy = x - ordered[i - 1][0], y - ordered[i - 1][1]
        else:
            dx, dy = ordered[i + 1][0] - ordered[i - 1][0], ordered[i + 1][1] - ordered[i - 1][1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        south_edge.append((x + v_south * nx, y + v_south * ny))
        north_edge.append((x + v_north * nx, y + v_north * ny))
    return Polygon(south_edge + list(reversed(north_edge)))


def band_tc(pts: list[tuple[float, float]], dy_s: float, dy_n: float) -> Polygon:
    south = [(x, y + dy_s) for x, y in pts]
    north = [(x, y + dy_n) for x, y in reversed(pts)]
    return Polygon(south + north)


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


def _draw_ebike_corral(root, wx_c: float, wy_c: float, yaw: float, length: float, width: float, mat: int, z_base: float = 0.153) -> None:
    ox, oy, _ = ORIGIN
    sc = root.child((wx_c - ox, wy_c - oy, z_base), yaw)
    hw, hl = 0.5 * width, 0.5 * length
    t = 0.08
    sc.quad((-hl, -hw, 0.0), (hl, -hw, 0.0), (hl, -hw + t, 0.0), (-hl, -hw + t, 0.0), mat)
    sc.quad((-hl, hw - t, 0.0), (hl, hw - t, 0.0), (hl, hw, 0.0), (-hl, hw, 0.0), mat)
    sc.quad((-hl, -hw, 0.0), (-hl + t, -hw, 0.0), (-hl + t, hw, 0.0), (-hl, hw, 0.0), mat)
    sc.quad((hl - t, -hw, 0.0), (hl, -hw, 0.0), (hl, hw, 0.0), (hl - t, hw, 0.0), mat)
    n_div = max(2, int(round(length / 3.0)))
    for kd in range(1, n_div):
        xd = -hl + kd * (length / n_div)
        sc.quad((xd - 0.035, -hw, 0.0), (xd + 0.035, -hw, 0.0), (xd + 0.035, hw, 0.0), (xd - 0.035, hw, 0.0), mat)


def _white_arch_guardrail_fushi(root, pts_ref: list[tuple[float, float]], xs: list[float], v_perp: float, cos_ref: float, post_mat: int, base_mat: int, z_base: float = 0.0) -> None:
    ox, oy, _ = ORIGIN
    pts = [(wx, y_interp(pts_ref, wx) + v_perp / cos_ref) for wx in xs]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.25)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-17999.2 <= px <= -17808.0):
                continue
            sc = root.child((px - ox, py - oy, z_base), yaw)
            sc.box((0.0, 0.0, 0.035), (0.28, 0.34, 0.07), base_mat)
            sc.box((0.0, 0.0, 0.44), (0.06, 0.06, 0.78), post_mat)
            if bi < nb:
                nx_p = x0 + (bi + 1) / nb * (x1 - x0)
                if -17999.2 <= nx_p <= -17808.0:
                    sc.box((0.5 * bl, 0.0, 0.78), (bl, 0.04, 0.04), post_mat)
                    sc.box((0.5 * bl, 0.0, 0.17), (bl, 0.04, 0.04), post_mat)
                    for ka in range(6):
                        ax = 0.14 + (ka + 0.5) * ((bl - 0.28) / 6.0)
                        sc.cylinder((ax - 0.10, 0.0, 0.17), (ax - 0.10, 0.0, 0.75), 0.012, post_mat, 6)
                        sc.cylinder((ax + 0.10, 0.0, 0.17), (ax + 0.10, 0.0, 0.75), 0.012, post_mat, 6)
                        sc.box((ax, 0.0, 0.75), (0.22, 0.025, 0.025), post_mat)


def _fushi_arrow_world(root, wx: float, wy: float, bearing_deg: float, mat: int, mode: str = "straight") -> None:
    """`mode`: `'straight'`, `'straight_right'`, or `'right_only'` (`专用右转箭头道`, `BD_009 H05-YS-F`)."""
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0038
    if mode in ("straight", "straight_right"):
        sc.quad((-2.1, -0.14, z), (1.05, -0.14, z), (1.05, 0.14, z), (-2.1, 0.14, z), mat)
        sc.poly3d(((1.05, -0.45, z), (2.35, 0.0, z), (1.05, 0.45, z)), mat)
    if mode == "straight_right":
        sc.quad((-0.35, -0.82, z), (0.22, -0.82, z), (0.22, -0.14, z), (-0.35, -0.14, z), mat)
        sc.poly3d(((-0.68, -0.82, z), (-0.06, -1.50, z), (0.56, -0.82, z)), mat)
    elif mode == "right_only":
        sc.quad((-2.0, -0.05, z), (0.35, -0.05, z), (0.35, 0.24, z), (-2.0, 0.24, z), mat)
        sc.quad((-0.18, -0.92, z), (0.35, -0.92, z), (0.35, 0.24, z), (-0.18, 0.24, z), mat)
        sc.poly3d(((-0.62, -0.92, z), (0.08, -1.64, z), (0.78, -0.92, z)), mat)


def _bike_symbol_world(root, wx: float, wy: float, bearing_deg: float, mat: int, z: float = 0.0038) -> None:
    """Crisp white non-motorized slow side-band bicycle ground symbol (`慢行边带自行车标`)."""
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    for xc in (-0.52, 0.52):
        for k in range(8):
            a0 = (k / 8.0) * 2.0 * math.pi
            a1 = ((k + 1) / 8.0) * 2.0 * math.pi
            r_in, r_out = 0.22, 0.29
            sc.quad(
                (xc + r_in * math.cos(a0), r_in * math.sin(a0), z),
                (xc + r_out * math.cos(a0), r_out * math.sin(a0), z),
                (xc + r_out * math.cos(a1), r_out * math.sin(a1), z),
                (xc + r_in * math.cos(a1), r_in * math.sin(a1), z),
                mat,
            )
    sc.quad((-0.50, -0.03, z), (0.04, -0.03, z), (0.24, 0.26, z), (-0.28, 0.26, z), mat)
    sc.quad((0.18, -0.04, z), (0.52, -0.04, z), (0.34, 0.38, z), (0.24, 0.38, z), mat)
    sc.quad((-0.34, 0.26, z), (-0.16, 0.26, z), (-0.16, 0.34, z), (-0.34, 0.34, z), mat)


def _curb_storm_grate_world(root, wx: float, wy: float, yaw: float, iron_mat: int, pit_mat: int) -> None:
    ox, oy, _ = ORIGIN
    if not (-17998.8 <= wx <= -17808.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    sc.box((0.0, 0.0, 0.0018), (0.76, 0.42, 0.0036), pit_mat)
    for sx in (-0.35, 0.35):
        sc.box((sx, 0.0, 0.0034), (0.05, 0.42, 0.0040), iron_mat)
    for sy in (-0.185, 0.185):
        sc.box((0.0, sy, 0.0034), (0.76, 0.05, 0.0040), iron_mat)
    for kb in range(-5, 6):
        sc.box((kb * 0.058, 0.0, 0.0036), (0.026, 0.32, 0.0040), iron_mat)


def _reflective_island_bollard(root, wx: float, wy: float, z_base: float, yellow_mat: int, black_mat: int) -> None:
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, z_base))
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.04), 0.135, black_mat, 10)
    sc.cylinder((0.0, 0.0, 0.04), (0.0, 0.0, 0.76), 0.092, yellow_mat, 10)
    for zb in (0.18, 0.38, 0.58):
        sc.cylinder((0.0, 0.0, zb), (0.0, 0.0, zb + 0.085), 0.095, black_mat, 10)


def build_fushi_corridor_polys():
    """Return `(fs_road_union, fs_med_islands, fs_n_curb, fs_n_sw, fs_s_curb, fs_s_sw)` in world ENU.

    Includes the extended `X = -18000 -> -17806` Fushi Rd dual carriageways AND the Yuquan Rd west-approach
    swept right-turn flare & widened southbound receiving segment (`西进口右转接收段`, `Y = 1554 -> 1468`)!
    """
    fs_wb_road = corridor_band_x(FS_WB_GROUND_PTS, -14.80, 1.20, FS_COS_WB)
    fs_eb_road = corridor_band_x(FS_EB_GROUND_PTS, -7.20, 5.40, FS_COS_EB)

    # Widened Yuquan Rd Southbound Receiving Segment (`X ∈ [-17921.6, -17904.0]`, `9.4 m` motor + `2.8 m` outer slow band)
    # plus Northbound Yuquan Rd (`X ∈ [-17896.0, -17881.5]`) and swept SW right-turn flare (`right_turn_flare`)!
    yuquan_sb_south = sbox(-17921.6, 1468.0, -17903.8, 1552.0)
    yuquan_sb_north = LineString([(-17910.9, 1644.0), (-17911.45, 1587.71), (-17911.86, 1549.28)]).buffer(6.5, cap_style=2)
    yuquan_nb = LineString([(-17888.5, 1468.0), (-17889.54, 1539.56), (-17890.81, 1579.57), (-17891.5, 1644.0)]).buffer(6.8, cap_style=2)

    # Swept SW right-turn flare polygon from `fs-east` south edge (`X = -17946 -> -17921.6`) into `yuquan_sb_south` west curb
    y_rt0 = y_interp(FS_EB_GROUND_PTS, -17946.0) - 7.20 / FS_COS_EB
    y_rt1 = y_interp(FS_EB_GROUND_PTS, -17930.0) - 8.60 / FS_COS_EB
    right_turn_flare = Polygon([
        (-17946.0, y_rt0 + 3.5),
        (-17946.0, y_rt0),
        (-17930.0, y_rt1),
        (-17923.5, 1541.0),
        (-17921.6, 1532.0),
        (-17912.0, 1532.0),
        (-17912.0, 1556.0),
    ]).buffer(2.2, join_style=1).buffer(-2.2, join_style=1)

    pts_xs = (-18000.0, -17945.039, -17911.447, -17890.809, -17861.539, -17852.0, -17806.0)
    north_med_edge = [(wx, y_interp(FS_WB_GROUND_PTS, wx) - 14.80 / FS_COS_WB) for wx in pts_xs]
    south_med_edge = [(wx, y_interp(FS_EB_GROUND_PTS, wx) + 5.40 / FS_COS_EB) for wx in pts_xs]
    fs_med_full = Polygon(south_med_edge + list(reversed(north_med_edge))).buffer(0)

    yuquan_cross = fs_med_full.intersection(sbox(-17914.5, 1490.0, -17884.5, 1650.0)).buffer(1.4)
    yuquan_fillets = unary_union([fs_wb_road, fs_eb_road, yuquan_sb_south, yuquan_sb_north, yuquan_nb, yuquan_cross, right_turn_flare]).intersection(
        sbox(-17936.0, 1510.0, -17874.0, 1620.0)
    ).buffer(3.2, join_style=1).buffer(-3.2, join_style=1)

    # Rounded bullnose separator-island noses at `X = -17915.2` & `-17884.2`, preserving exact `X = -18000.0` west seam!
    med_raw = fs_med_full.difference(sbox(-17915.2, 1490.0, -17884.2, 1650.0))
    seam_keep = med_raw.intersection(sbox(-18000.0, 1500.0, -17998.8, 1700.0))
    fs_med_islands = unary_union([med_raw.buffer(-0.48, join_style=1).buffer(0.48, join_style=1), seam_keep]).intersection(med_raw.buffer(0.02))

    fs_road_union = unary_union([
        fs_wb_road, fs_eb_road, yuquan_sb_south, yuquan_sb_north, yuquan_nb, yuquan_cross, yuquan_fillets, right_turn_flare
    ]).difference(fs_med_islands)

    # Continuous curbs & red-brick sidewalks wrapping smoothly around the SW right-turn receiving corner!
    yuquan_w_curb = sbox(-17921.92, 1468.0, -17921.60, 1546.0)
    yuquan_w_sw = sbox(-17926.50, 1468.0, -17921.92, 1546.0)
    flare_curb = right_turn_flare.buffer(0.32, join_style=1).difference(right_turn_flare)
    flare_sw = right_turn_flare.buffer(4.90, join_style=1).difference(right_turn_flare.buffer(0.32, join_style=1))

    fs_n_curb = corridor_band_x(FS_WB_GROUND_PTS, 1.20, 1.52, FS_COS_WB).difference(fs_road_union.buffer(0.04))
    fs_n_sw = corridor_band_x(FS_WB_GROUND_PTS, 1.52, 6.10, FS_COS_WB).difference(fs_road_union.buffer(0.05))
    fs_s_curb = unary_union([corridor_band_x(FS_EB_GROUND_PTS, -7.52, -7.20, FS_COS_EB), yuquan_w_curb, flare_curb]).difference(fs_road_union.buffer(0.04))
    fs_s_sw = unary_union([corridor_band_x(FS_EB_GROUND_PTS, -12.20, -7.52, FS_COS_EB), yuquan_w_sw, flare_sw]).difference(fs_road_union.buffer(0.05)).difference(fs_s_curb.buffer(0.01))
    return fs_road_union, fs_med_islands, fs_n_curb, fs_n_sw, fs_s_curb, fs_s_sw


def build_street(ir, root) -> None:
    rng = Random(60501)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"TC_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#3c3f45", rough=0.84, kind="asphalt")
    asphalt_sec = mat("AsphaltSec", "#43464d", rough=0.83, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#31343a", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#363940", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#232528", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_stone = mat("ApronStone", "#8b8881", rough=0.82)
    apron_fushi = mat("FushiApronConc", "#969289", rough=0.80)
    median_paver = mat("UnderBridgePaver", "#845850", rough=0.82)
    slow_red = mat("SlowBandRed", "#753934", rough=0.76, kind="paint")
    crosswalk_red = mat("CrosswalkRedPaint", "#8b3f38", rough=0.74, kind="paint")
    brick_red = mat("SidewalkRedBrick", "#a88378", rough=0.78)
    sidewalk_paver = mat("SidewalkPaver", "#98938b", rough=0.78)
    curb_granite = mat("CurbGranite", "#9c9890", rough=0.74)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e8e5da", rough=0.58, kind="paint")
    hoop_yellow = mat("HoopYellow", "#dfb028", rough=0.45, metal=0.25, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    fence_white = mat("GuardrailWhite", "#eaede9", rough=0.34, metal=0.18, kind="paint")
    fence_black = mat("MedianFenceBlack", "#23262a", rough=0.45, metal=0.45, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    # =========================================================================
    # PART A: Northern Corridor — Tiancun Rd (`田村路`, `Y ≈ 1973, 1980`, 100% preserved!)
    # =========================================================================
    emit_world_poly(root, sbox(-18000.0, 1760.0, -17380.0, 2000.0), -0.32, -0.030, subgrade)

    eb_poly = Polygon(
        [(-18000.0, 1964.833), (-17910.59, 1963.80), (-17888.66, 1961.50), (-17812.24, 1957.25), (-17500.0, 1942.46), (-17380.0, 1936.78)]
        + list(reversed([(-18000.0, 1975.433), (-17910.59, 1974.40), (-17888.66, 1971.35), (-17812.24, 1967.40), (-17500.0, 1952.61), (-17380.0, 1946.93)]))
    )
    wb_poly = Polygon(
        [(-18000.0, 1977.833), (-17918.31, 1978.90), (-17891.02, 1978.60), (-17781.64, 1971.30), (-17733.91, 1966.16), (-17604.97, 1959.66), (-17380.0, 1948.90)]
        + list(reversed([(-18000.0, 1988.433), (-17918.31, 1989.60), (-17891.02, 1989.49), (-17781.64, 1985.64), (-17733.91, 1980.51), (-17604.97, 1974.01), (-17380.0, 1963.25)]))
    )

    hanhe_box = Polygon([(-17928.0, 1780.0), (-17874.0, 1780.0), (-17874.0, 2000.0), (-17928.0, 2000.0)])
    junc_hanhe_core = sbox(-17934.0, 1956.0, -17868.0, 1993.5)
    south_branch = LineString([(-17695.0, 1953.0), (-17698.0, 1820.0)]).buffer(4.8, cap_style=2)

    tc_main = unary_union([eb_poly, wb_poly])
    sec_roads = unary_union([hanhe_box, junc_hanhe_core, south_branch])
    road_union_tc = unary_union([tc_main, sec_roads])

    med_full = Polygon(
        [(-18000.0, 1975.433), (-17910.59, 1974.40), (-17888.66, 1971.35), (-17812.24, 1967.40), (-17500.0, 1952.61), (-17380.0, 1946.93)]
        + list(reversed([(-18000.0, 1977.833), (-17918.31, 1978.90), (-17891.02, 1978.60), (-17781.64, 1971.30), (-17733.91, 1966.16), (-17604.97, 1959.66), (-17380.0, 1948.90)]))
    )
    med_polys = [med_full.intersection(sbox(xm0, 1900.0, xm1, 2000.0)) for xm0, xm1 in ((-18000.0, -17934.5), (-17867.5, -17382.0))]
    hanhe_meds = [
        sbox(-17903.5, 1785.0, -17896.5, 1954.5),
        sbox(-17903.5, 1993.8, -17897.5, 2000.0),
    ]
    all_medians = unary_union(med_polys + hanhe_meds)

    road_clean_tc = road_union_tc.difference(all_medians.buffer(0.01))
    emit_world_poly(root, tc_main.difference(all_medians.buffer(0.01)), -0.06, 0.0, asphalt)
    emit_world_poly(root, road_clean_tc.difference(tc_main), -0.06, 0.0, asphalt_sec)

    for mp in med_polys:
        emit_world_poly(root, mp, -0.02, 0.185, curb_granite)
        emit_world_poly(root, mp.buffer(-0.24), 0.16, 0.205, hedge_soil)
    for hm in hanhe_meds:
        emit_world_poly(root, hm, -0.02, 0.185, curb_granite)

    road_clip_zone = sbox(-17999.95, 1782.0, -17382.0, 1999.95)
    outer_curb_ring = road_clean_tc.buffer(0.32, join_style=1).difference(road_clean_tc).difference(all_medians.buffer(0.05)).intersection(road_clip_zone)
    outer_sw_ring = road_clean_tc.buffer(5.60, join_style=1).difference(road_clean_tc.buffer(0.32, join_style=1)).difference(all_medians.buffer(0.10)).intersection(road_clip_zone)

    emit_world_poly(root, outer_curb_ring, -0.02, 0.158, curb_granite)
    emit_world_poly(root, outer_sw_ring, -0.02, 0.150, sidewalk_paver)

    north_tac = band_tc(TC_WB_PTS, 10.20, 10.55).intersection(outer_sw_ring.buffer(-0.4))
    south_tac = band_tc(TC_EB_PTS, -10.55, -10.20).intersection(outer_sw_ring.buffer(-0.4))
    emit_world_poly(root, north_tac, 0.148, 0.154, tactile_yel)
    emit_world_poly(root, south_tac, 0.148, 0.154, tactile_yel)

    carve_out_tc = unary_union([
        road_clean_tc.buffer(0.05),
        all_medians.buffer(0.02),
        outer_curb_ring.buffer(0.01),
        outer_sw_ring.buffer(0.01),
    ])
    parcel_apron_tc = sbox(-18000.0, 1780.0, -17380.0, 2000.0).difference(carve_out_tc)
    emit_world_poly(root, parcel_apron_tc, -0.02, 0.145, apron_stone)

    tc_yaw = math.atan2(1966.01 - 1972.51, -17604.97 - (-17733.91))

    for xs0, xs1 in ((-18000.0, -17935.0), (-17866.0, -17384.0)):
        cb = sbox(xs0, 1900.0, xs1, 2000.0)
        emit_world_paint(root, band_tc(TC_WB_PTS, 4.22, 4.36).intersection(cb), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_WB_PTS, -6.10, -5.96).intersection(cb), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_EB_PTS, 1.18, 1.32).intersection(cb), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_EB_PTS, -4.56, -4.42).intersection(cb).difference(south_branch.buffer(1.2)), 0.0035, paint_white)

    wx_d = -17862.0
    while wx_d < -17392.0:
        cb_d = sbox(wx_d, 1900.0, wx_d + 3.6, 2000.0)
        emit_world_paint(root, band_tc(TC_WB_PTS, -0.95, -0.81).intersection(cb_d), 0.0035, paint_white)
        emit_world_paint(root, band_tc(TC_EB_PTS, -1.55, -1.41).intersection(cb_d), 0.0035, paint_white)
        wx_d += 9.2

    def paint_parking_band(pts_ref, v_in: float, v_out: float, x_start: float, n_stalls: int) -> None:
        x_end = x_start + n_stalls * 6.0
        cb_p = sbox(x_start, 1900.0, x_end, 2000.0)
        emit_world_paint(root, band_tc(pts_ref, v_in - 0.06, v_in + 0.06).intersection(cb_p), 0.0036, paint_white)
        emit_world_paint(root, band_tc(pts_ref, v_out - 0.06, v_out + 0.06).intersection(cb_p), 0.0036, paint_white)
        for kp in range(n_stalls + 1):
            xp = x_start + kp * 6.0
            yp0 = y_tc(pts_ref, xp) + min(v_in, v_out)
            yp1 = y_tc(pts_ref, xp) + max(v_in, v_out)
            emit_world_paint(root, sbox(xp - 0.06, yp0, xp + 0.06, yp1), 0.0036, paint_white)

    paint_parking_band(TC_EB_PTS, -7.75, -5.35, -17846.0, 22)
    paint_parking_band(TC_EB_PTS, -7.75, -5.35, -17682.0, 22)
    paint_parking_band(TC_WB_PTS, 5.40, 7.75, -17846.0, 26)
    paint_parking_band(TC_WB_PTS, 5.40, 7.75, -17616.0, 16)

    # Expanded Non-Motorized Corrals along Commercial Long-Wall Frontage (`W21_facade` / `Ref_W21_facade`!)
    _draw_ebike_corral(root, -17643.0, y_tc(TC_WB_PTS, -17643.0) + 9.25, tc_yaw, 26.0, 1.70, paint_white)
    _draw_ebike_corral(root, -17595.0, y_tc(TC_WB_PTS, -17595.0) + 9.25, tc_yaw, 24.0, 1.70, paint_white)
    _draw_ebike_corral(root, -17652.0, y_tc(TC_WB_PTS, -17652.0) + 6.75, tc_yaw, 28.0, 2.10, paint_white, z_base=0.0038)
    _draw_ebike_corral(root, -17736.0, y_tc(TC_WB_PTS, -17736.0) + 9.25, tc_yaw, 18.0, 1.65, paint_white)
    _draw_ebike_corral(root, -17752.0, y_tc(TC_EB_PTS, -17752.0) - 9.25, tc_yaw, 18.0, 1.65, paint_white)
    _draw_ebike_corral(root, -17652.0, y_tc(TC_EB_PTS, -17652.0) - 9.25, tc_yaw, 20.0, 1.65, paint_white)
    _draw_ebike_corral(root, -17606.0, y_tc(TC_EB_PTS, -17606.0) - 9.25, tc_yaw, 20.0, 1.65, paint_white)

    for wx_btc in (-17672.0, -17624.0, -17576.0):
        _bike_symbol_world(root, wx_btc, y_tc(TC_WB_PTS, wx_btc) + 5.05, 272.9, paint_white)
        _bike_symbol_world(root, wx_btc, y_tc(TC_EB_PTS, wx_btc) - 5.05, 92.9, paint_white)

    for x_zc in (-17934.0, -17868.0):
        y_mid = y_tc(TC_EB_PTS, x_zc) + 4.0
        for ky_z in range(-8, 11):
            root.quad(
                (x_zc - 2.2 - ox, y_mid + ky_z * 1.1 - oy, 0.0036),
                (x_zc + 2.2 - ox, y_mid + ky_z * 1.1 - oy, 0.0036),
                (x_zc + 2.2 - ox, y_mid + ky_z * 1.1 + 0.52 - oy, 0.0036),
                (x_zc - 2.2 - ox, y_mid + ky_z * 1.1 + 0.52 - oy, 0.0036),
                paint_white,
            )

    tc_sc = root.child((-17733.91 - ox, 1972.51 - oy, 0.0), tc_yaw)
    worn_tracks(tc_sc, 5.0, 220.0, (-3.4, 1.6, -11.5, -14.8), asphalt_wear, seed=60502)
    crack_seals(tc_sc, ((35.0, -2.1, 105.0, -1.8), (52.0, 2.8, 124.0, 3.1)), tar_seam, seed=60503)
    for mx_s, my_s in ((58.0, 5.8), (82.0, -2.5), (106.0, 6.1)):
        iron_cover(tc_sc, mx_s, my_s, cast_iron, drain_pit)

    for _ in range(12):
        wx_p = rng.uniform(-17850.0, -17500.0)
        wy_p = y_tc(TC_WB_PTS, wx_p) + rng.uniform(-4.8, 4.2)
        root.box((wx_p - ox, wy_p - oy, 0.0006), (rng.uniform(2.6, 5.6), rng.uniform(1.0, 2.0), 0.0012), asphalt_patch)

    # =========================================================================
    # PART B: Southern Corridor — Fushi Rd (`阜石路`, `X = -18000 -> -17806`, Slow Side-Bands & Right-Turn Receiving!)
    # =========================================================================
    emit_world_poly(root, sbox(-18000.0, 1420.0, -17740.0, 1740.0), -0.32, -0.030, subgrade)

    fs_road_union, fs_med_islands, fs_n_curb, fs_n_sw, fs_s_curb, fs_s_sw = build_fushi_corridor_polys()
    emit_world_poly(root, fs_road_union, -0.06, 0.0, asphalt)

    yuquan_w_tac = sbox(-17924.30, 1470.0, -17923.95, 1544.0).difference(fs_road_union.buffer(0.20))
    fs_n_tac = corridor_band_x(FS_WB_GROUND_PTS, 3.10, 3.45, FS_COS_WB).difference(fs_road_union.buffer(0.15))
    fs_s_tac = unary_union([corridor_band_x(FS_EB_GROUND_PTS, -9.65, -9.32, FS_COS_EB), yuquan_w_tac]).difference(fs_road_union.buffer(0.15))

    emit_world_poly(root, fs_n_curb, -0.02, 0.160, curb_granite)
    emit_world_poly(root, fs_n_sw, -0.02, 0.150, brick_red)
    emit_world_poly(root, fs_n_tac, 0.148, 0.154, tactile_yel)
    emit_world_poly(root, fs_s_curb, -0.02, 0.160, curb_granite)
    emit_world_poly(root, fs_s_sw, -0.02, 0.150, brick_red)
    emit_world_poly(root, fs_s_tac, 0.148, 0.154, tactile_yel)

    # Raised Dark-Reddish Central Separator Island (`#845850`) + Bullnose Curbs + Reflective Nose Bollards (`H05-YS`)
    emit_world_poly(root, fs_med_islands, -0.02, 0.180, curb_granite)
    emit_world_poly(root, fs_med_islands.buffer(-0.28), 0.16, 0.192, median_paver)
    for wx_inose in (-17916.2, -17883.2):
        nose_t = sbox(wx_inose - 0.32, 1490.0, wx_inose + 0.32, 1650.0).intersection(fs_med_islands.buffer(-0.34))
        emit_world_poly(root, nose_t, 0.190, 0.195, tactile_yel)
        _reflective_island_bollard(root, wx_inose, y_interp(FS_WB_GROUND_PTS, wx_inose) - 15.65 / FS_COS_WB, 0.192, hoop_yellow, fence_black)
        _reflective_island_bollard(root, wx_inose, y_interp(FS_EB_GROUND_PTS, wx_inose) + 6.25 / FS_COS_EB, 0.192, hoop_yellow, fence_black)

    # SW Right-Turn Corner Granite Sidewalk Bollards (`西进口右转街角防撞石柱`, `H05-YS-F` right!)
    for wx_cb, wy_cb in ((-17924.2, 1545.2), (-17922.6, 1538.5), (-17922.4, 1530.5)):
        root.cylinder((wx_cb - ox, wy_cb - oy, 0.15), (wx_cb - ox, wy_cb - oy, 0.78), 0.11, curb_granite, 10)

    fs_carve = unary_union([
        fs_road_union.buffer(0.06),
        fs_med_islands.buffer(0.02),
        fs_n_curb.buffer(0.01),
        fs_n_sw.buffer(0.01),
        fs_s_curb.buffer(0.01),
        fs_s_sw.buffer(0.01),
    ])
    fs_parcel_apron = sbox(-18000.0, 1440.0, -17740.0, 1730.0).difference(fs_carve)
    emit_world_poly(root, fs_parcel_apron, -0.02, 0.145, apron_fushi)

    # Under-viaduct black median posts (`matching H04!`) & WB north bike-lane white U-arch guardrail (`X = -17998.5 -> -17808`)
    for wx_f in range(-17996, -17808, 4):
        if -17917 <= wx_f <= -17882:
            continue
        wy_fn = y_interp(FS_WB_GROUND_PTS, float(wx_f)) - 15.15 / FS_COS_WB
        wy_fs = y_interp(FS_EB_GROUND_PTS, float(wx_f)) + 5.75 / FS_COS_EB
        is_end = wx_f in (-17920, -17880)
        pw = 0.10 if is_end else 0.07
        ph = 0.96 if is_end else 0.90
        root.box((float(wx_f) - ox, wy_fn - oy, 0.19 + 0.5 * ph), (pw, pw, ph), fence_black)
        root.box((float(wx_f) - ox, wy_fs - oy, 0.19 + 0.5 * ph), (pw, pw, ph), fence_black)

    _white_arch_guardrail_fushi(root, FS_WB_GROUND_PTS, [-17998.5, -17962.0, -17924.0], -3.85, FS_COS_WB, fence_white, fence_black, z_base=0.0)
    _white_arch_guardrail_fushi(root, FS_WB_GROUND_PTS, [-17877.0, -17842.0, -17810.0], -3.85, FS_COS_WB, fence_white, fence_black, z_base=0.0)

    # =========================================================================
    # Extended Visible Under-Viaduct Non-Motorized Slow Side-Bands (`延伸桥下可见的慢行边带`)
    # =========================================================================
    yuquan_gap = sbox(-17922.2, 1480.0, -17878.2, 1650.0)

    # 1. `fs-east` continuous colored dark-red non-motorized slow side-band (`v ∈ [-7.12, -4.48]`, west & east of Yuquan Rd)
    eb_slow_west = corridor_band_x(
        [(-17999.8, y_interp(FS_EB_GROUND_PTS, -17999.8)), (-17922.4, y_interp(FS_EB_GROUND_PTS, -17922.4))],
        -7.12, -4.48, FS_COS_EB,
    )
    eb_slow_east = corridor_band_x(
        [(-17878.0, y_interp(FS_EB_GROUND_PTS, -17878.0)), (-17807.0, y_interp(FS_EB_GROUND_PTS, -17807.0))],
        -7.12, -4.48, FS_COS_EB,
    )
    emit_world_paint(root, eb_slow_west, 0.0026, slow_red)
    emit_world_paint(root, eb_slow_east, 0.0026, slow_red)

    # 2. `fs-west` visible under-viaduct colored slow side-band (`v ∈ [-3.55, +1.12]`, east approach `-17878..-17807` & west exit `-17999.8..-17923`)
    wb_slow_west = corridor_band_x(
        [(-17999.8, y_interp(FS_WB_GROUND_PTS, -17999.8)), (-17923.0, y_interp(FS_WB_GROUND_PTS, -17923.0))],
        -3.55, 1.12, FS_COS_WB,
    )
    wb_slow_east = corridor_band_x(
        [(-17878.0, y_interp(FS_WB_GROUND_PTS, -17878.0)), (-17807.0, y_interp(FS_WB_GROUND_PTS, -17807.0))],
        -3.55, 1.12, FS_COS_WB,
    )
    emit_world_paint(root, wb_slow_west, 0.0026, slow_red)
    emit_world_paint(root, wb_slow_east, 0.0026, slow_red)

    for wx_sbk in (-17986.0, -17960.0, -17932.0, -17864.0, -17836.0, -17814.0):
        _bike_symbol_world(root, wx_sbk, y_interp(FS_EB_GROUND_PTS, wx_sbk) - 5.80 / FS_COS_EB, 114.53, paint_white)
        _bike_symbol_world(root, wx_sbk, y_interp(FS_WB_GROUND_PTS, wx_sbk) - 1.25 / FS_COS_WB, 294.66, paint_white)

    # =========================================================================
    # Yuquan Rd West-Approach Right-Turn Receiving Segment (`延伸西进口右转接收段`, `H05-YS-F/R`)
    # =========================================================================
    # Curved right-turn slow band & dual motor receiving lanes (`X ∈ [-17921.6, -17903.8]`, `Y = 1546 -> 1470`)
    rt_slow_curve = LineString([
        (-17935.0, y_interp(FS_EB_GROUND_PTS, -17935.0) - 5.85 / FS_COS_EB),
        (-17925.0, 1545.2),
        (-17920.3, 1536.0),
        (-17920.3, 1470.0),
    ]).buffer(1.22, cap_style=2).intersection(fs_road_union)
    emit_world_paint(root, rt_slow_curve, 0.0027, slow_red)

    # White solid separator between Yuquan Rd SB slow band (`X = -17921.6..-17919.0`) & SB outer motor receiving lane
    rt_bike_line = LineString([
        (-17924.2, 1544.5),
        (-17919.0, 1534.5),
        (-17919.0, 1470.0),
    ]).buffer(0.075, cap_style=2).intersection(fs_road_union)
    emit_world_paint(root, rt_bike_line, 0.0036, paint_white)

    # Swept dashed right-turn guide arc from `fs-east` right-turn lane into Yuquan Rd SB receiving lane!
    rt_guide_pts = [
        (-17923.5, 1548.2),
        (-17918.2, 1544.0),
        (-17915.2, 1538.5),
        (-17913.8, 1532.5),
    ]
    for (gx0, gy0), (gx1, gy1) in zip(rt_guide_pts, rt_guide_pts[1:]):
        mx0, my0 = gx0 + 0.15 * (gx1 - gx0), gy0 + 0.15 * (gy1 - gy0)
        mx1, my1 = gx0 + 0.72 * (gx1 - gx0), gy0 + 0.72 * (gy1 - gy0)
        emit_world_paint(root, LineString([(mx0, my0), (mx1, my1)]).buffer(0.075, cap_style=2), 0.0036, paint_white)

    # Dashed divider between the 2 southbound receiving motor lanes (`X = -17911.4`, `Y = 1472..1526`) + solid yellow center divider (`X = -17903.8`)
    yy_d = 1472.0
    while yy_d < 1525.0:
        emit_world_paint(root, sbox(-17911.48, yy_d, -17911.33, yy_d + 3.6), 0.0036, paint_white)
        yy_d += 8.6
    emit_world_paint(root, sbox(-17904.10, 1470.0, -17903.94, 1526.0), 0.0036, tactile_yel)

    # Southbound receiving arrows & bike icons on Yuquan Rd south arm (`Y = 1516, 1492`) + angled right-turn throat arrow!
    _fushi_arrow_world(root, -17920.2, 1545.5, 145.0, paint_white, mode="right_only")
    for wy_rcv in (1516.0, 1492.0):
        _fushi_arrow_world(root, -17915.2, wy_rcv, 180.0, paint_white, mode="straight")
        _fushi_arrow_world(root, -17907.6, wy_rcv, 180.0, paint_white, mode="straight")
        _bike_symbol_world(root, -17920.3, wy_rcv, 180.0, paint_white)

    # Red-and-white pedestrian crossing across the Yuquan Rd south receiving arm (`Y ∈ [1527.5, 1531.5]`)
    emit_world_paint(root, sbox(-17921.4, 1527.5, -17882.2, 1531.3).intersection(fs_road_union), 0.0029, crosswalk_red)
    xx_z = -17920.8
    while xx_z + 0.54 <= -17882.6:
        emit_world_paint(root, sbox(xx_z, 1527.7, xx_z + 0.54, 1531.1).intersection(fs_road_union), 0.0039, paint_white)
        xx_z += 1.12

    # Fushi Rd WB (`fs-west`) & EB (`fs-east`) Lane Stripes (`X = -18000 -> -17807`)
    for v_s in (-3.65, -14.55):
        emit_world_paint(root, corridor_band_x(FS_WB_GROUND_PTS, v_s - 0.075, v_s + 0.075, FS_COS_WB).difference(yuquan_gap), 0.0034, paint_white)
    for v_d in (-7.30, -10.95):
        wx_fd = -17998.0
        while wx_fd < -17810.0:
            if not (-17923.0 <= wx_fd <= -17879.0):
                seg_pts = [(wx_fd, y_interp(FS_WB_GROUND_PTS, wx_fd)), (min(-17807.0, wx_fd + 3.8), y_interp(FS_WB_GROUND_PTS, min(-17807.0, wx_fd + 3.8)))]
                emit_world_paint(root, corridor_band_x(seg_pts, v_d - 0.075, v_d + 0.075, FS_COS_WB), 0.0035, paint_white)
            wx_fd += 9.5

    for v_e in (-4.40, 5.15):
        emit_world_paint(root, corridor_band_x(FS_EB_GROUND_PTS, v_e - 0.075, v_e + 0.075, FS_COS_EB).difference(yuquan_gap), 0.0034, paint_white)

    wx_fe = -17998.0
    while wx_fe < -17962.0:
        seg_e = [(wx_fe, y_interp(FS_EB_GROUND_PTS, wx_fe)), (wx_fe + 3.8, y_interp(FS_EB_GROUND_PTS, wx_fe + 3.8))]
        emit_world_paint(root, corridor_band_x(seg_e, 0.35 - 0.07, 0.35 + 0.07, FS_COS_EB), 0.0035, paint_white)
        wx_fe += 9.5

    for v_ch in (-1.25, 1.95):
        for wx_cd in (-17960.0, -17952.0):
            seg_c = [(wx_cd, y_interp(FS_EB_GROUND_PTS, wx_cd)), (wx_cd + 3.6, y_interp(FS_EB_GROUND_PTS, wx_cd + 3.6))]
            emit_world_paint(root, corridor_band_x(seg_c, v_ch - 0.07, v_ch + 0.07, FS_COS_EB), 0.0035, paint_white)
        seg_solid = [(-17945.5, y_interp(FS_EB_GROUND_PTS, -17945.5)), (-17922.4, y_interp(FS_EB_GROUND_PTS, -17922.4))]
        emit_world_paint(root, corridor_band_x(seg_solid, v_ch - 0.075, v_ch + 0.075, FS_COS_EB), 0.0036, paint_white)

    wx_ee = -17875.0
    while wx_ee < -17810.0:
        seg_ee = [(wx_ee, y_interp(FS_EB_GROUND_PTS, wx_ee)), (min(-17807.0, wx_ee + 3.8), y_interp(FS_EB_GROUND_PTS, min(-17807.0, wx_ee + 3.8)))]
        emit_world_paint(root, corridor_band_x(seg_ee, 0.35 - 0.07, 0.35 + 0.07, FS_COS_EB), 0.0035, paint_white)
        wx_ee += 9.5

    # Authentic Red-and-White Pedestrian Crosswalks (`红白过街线`) & Full-Width White Stop Lines (`H05-YS-F/R` & `H04-ND-R`)
    fs_yaw = math.atan2(1553.491 - 1589.441, -17921.216 - (-18000.0))
    for x_zf, s_stop, v_min_s, v_max_s in (
        (-17919.2, -3.10, -25.8, -11.4),
        (-17880.8, 3.10, 8.2, 23.6),
    ):
        y_zf = 0.5 * (y_interp(FS_WB_GROUND_PTS, x_zf) + y_interp(FS_EB_GROUND_PTS, x_zf))
        zsc = root.child((x_zf - ox, y_zf - oy, 0.0), fs_yaw)
        zsc.quad((s_stop, v_min_s, 0.0038), (s_stop + 0.42, v_min_s, 0.0038), (s_stop + 0.42, v_max_s, 0.0038), (s_stop, v_max_s, 0.0038), paint_white)
        for va_band, vb_band in ((-25.6, -11.5), (8.1, 23.5)):
            zsc.quad((-2.25, va_band, 0.0029), (2.25, va_band, 0.0029), (2.25, vb_band, 0.0029), (-2.25, vb_band, 0.0029), crosswalk_red)
            vf_c = va_band + 0.28
            while vf_c + 0.54 <= vb_band:
                zsc.quad((-2.15, vf_c, 0.0039), (2.15, vf_c, 0.0039), (2.15, vf_c + 0.54, 0.0039), (-2.15, vf_c + 0.54, 0.0039), paint_white)
                vf_c += 1.12

    zmid = root.child((-17917.5 - ox, 0.5 * (y_interp(FS_WB_GROUND_PTS, -17917.5) + y_interp(FS_EB_GROUND_PTS, -17917.5)) - oy, 0.0), fs_yaw)
    for kv_m in range(-9, 7):
        vm = kv_m * 1.15
        zmid.quad((-1.8, vm, 0.0029), (1.8, vm, 0.0029), (1.8, vm + 0.50, 0.0029), (-1.8, vm + 0.50, 0.0029), paint_white if kv_m % 2 == 0 else crosswalk_red)

    for wx_aw in (-17988.0, -17946.0, -17862.0, -17830.0):
        _fushi_arrow_world(root, wx_aw, y_interp(FS_WB_GROUND_PTS, wx_aw) - 5.50 / FS_COS_WB, 294.66, paint_white, mode="straight_right" if wx_aw in (-17946.0, -17862.0) else "straight")
        _fushi_arrow_world(root, wx_aw, y_interp(FS_WB_GROUND_PTS, wx_aw) - 9.15 / FS_COS_WB, 294.66, paint_white, mode="straight")
        _fushi_arrow_world(root, wx_aw, y_interp(FS_WB_GROUND_PTS, wx_aw) - 12.75 / FS_COS_WB, 294.66, paint_white, mode="straight")

    for wx_eb_up in (-17974.0, -17856.0, -17824.0):
        _fushi_arrow_world(root, wx_eb_up, y_interp(FS_EB_GROUND_PTS, wx_eb_up) - 2.00 / FS_COS_EB, 114.53, paint_white, mode="straight_right" if wx_eb_up == -17974.0 else "straight")
        _fushi_arrow_world(root, wx_eb_up, y_interp(FS_EB_GROUND_PTS, wx_eb_up) + 2.75 / FS_COS_EB, 114.53, paint_white, mode="straight")

    for wx_ae in (-17942.0, -17928.5):
        _fushi_arrow_world(root, wx_ae, y_interp(FS_EB_GROUND_PTS, wx_ae) + 3.55 / FS_COS_EB, 114.53, paint_white, mode="straight")
        _fushi_arrow_world(root, wx_ae, y_interp(FS_EB_GROUND_PTS, wx_ae) + 0.35 / FS_COS_EB, 114.53, paint_white, mode="straight")
        _fushi_arrow_world(root, wx_ae, y_interp(FS_EB_GROUND_PTS, wx_ae) - 2.85 / FS_COS_EB, 114.53, paint_white, mode="right_only")

    # Curbside storm-drain grates along Fushi Rd (`matching H04!`)
    for wx_gr in (-17988.0, -17960.0, -17934.0, -17866.0, -17834.0):
        _curb_storm_grate_world(root, wx_gr, y_interp(FS_EB_GROUND_PTS, wx_gr) - 6.94 / FS_COS_EB, fs_yaw, cast_iron, drain_pit)
        _curb_storm_grate_world(root, wx_gr, y_interp(FS_WB_GROUND_PTS, wx_gr) + 0.94 / FS_COS_WB, fs_yaw, cast_iron, drain_pit)

    fs_sc = root.child((-18000.0 - ox, 1589.441 - oy, 0.0), fs_yaw)
    worn_tracks(fs_sc, 4.0, 188.0, (-2.0, 2.7, 24.4, 28.0, 31.6), asphalt_wear, seed=60521)
    crack_seals(fs_sc, ((16.0, -1.6, 78.0, -1.9), (24.0, 26.8, 92.0, 27.1)), tar_seam, seed=60522)
    for sx_m, sv_m in ((18.0, -2.5), (46.0, 2.1), (28.0, 26.5), (56.0, 30.2), (82.0, -3.2)):
        iron_cover(fs_sc, sx_m, sv_m, cast_iron, drain_pit)
