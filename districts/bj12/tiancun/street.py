"""BJ12 H05 `tiancun`: Divided Tiancun Rd (North) + Fushi Rd Dark-Red Separator Island & Yuquan Rd West Approach (`H05-YS`).

BJ12 Upgrades (`X=-18000 处保持两条地面路和两幅高架分别接 H04，按实景补门墩雨落管、岛缘、红白过街线、停止线、弯臂信号杆和梯口关系`):
  1. Preserves northern Tiancun Rd (`田村路`, `Y ≈ 1972.8, 1980.4`), Hanhe Rd north junction, parking bands, and e-bike
     corrals 100% independent of Fushi Rd (`田村路独立于阜石路，不虚构落地匝道`).
  2. Updates Fushi Rd under-viaduct central separator island (`UnderBridgePaver`) to dark-reddish paving (`#845850`)
     with crisp granite island curbs (`岛缘`, `Z = 0.180 m`), matching `H04 fushi-brt` at `X = -18000.0`.
  3. Rebuilds `fs-east` Yuquan Rd west approach (`BD_009 H05-YS-F/R`):
     - Removes unverified metal guardrail on `fs-east` so the white solid bike-lane stripe (`最右侧非机动车道 / 慢行带`)
       and south stair toe / signal pole read cleanly as in `H05-YS-F` and `H04-ND-R`.
     - Channelizes the `fs-east` west approach (`X = -17958 -> -17922.3`) into three motor lanes (`2` through + `1` outer
       dedicated right-turn arrow lane `西进口右转`) plus outer non-motorized bike band, terminating cleanly at the
       full-width white solid stop line (`停止线`) and **red-and-white pedestrian crossing (`红白过街线`)**.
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

# --- Southern Corridor: Fushi Rd (`阜石路`, `X = -18000.0 -> -17852.0`, `148 m` eastward extension from H04!) ---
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
]

FS_EB_GROUND_PTS = [
    (-18000.000, 1589.441),
    (-17921.216, 1553.491),
    (-17911.857, 1549.282),
    (-17889.537, 1539.556),
    (-17852.000, 1521.922),
]

FS_WB_VIADUCT_PTS = [
    (-18000.000, 1617.776),
    (-17900.356, 1571.456),
    (-17852.000, 1548.978),
]

FS_EB_VIADUCT_PTS = [
    (-18000.000, 1604.975),
    (-17900.569, 1558.809),
    (-17852.000, 1536.286),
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


def _draw_ebike_corral(root, wx_c: float, wy_c: float, yaw: float, length: float, width: float, mat: int) -> None:
    ox, oy, _ = ORIGIN
    sc = root.child((wx_c - ox, wy_c - oy, 0.153), yaw)
    hw, hl = 0.5 * width, 0.5 * length
    t = 0.08
    sc.quad((-hl, -hw, 0.0), (hl, -hw, 0.0), (hl, -hw + t, 0.0), (-hl, -hw + t, 0.0), mat)
    sc.quad((-hl, hw - t, 0.0), (hl, hw - t, 0.0), (hl, hw, 0.0), (-hl, hw, 0.0), mat)
    sc.quad((-hl, -hw, 0.0), (-hl + t, -hw, 0.0), (-hl + t, hw, 0.0), (-hl, hw, 0.0), mat)
    sc.quad((hl - t, -hw, 0.0), (hl, -hw, 0.0), (hl, hw, 0.0), (hl - t, hw, 0.0), mat)
    n_div = max(2, int(round(length / 3.2)))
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
            if not (-17999.2 <= px <= -17854.0):
                continue
            sc = root.child((px - ox, py - oy, z_base), yaw)
            sc.box((0.0, 0.0, 0.035), (0.28, 0.34, 0.07), base_mat)
            sc.box((0.0, 0.0, 0.44), (0.06, 0.06, 0.78), post_mat)
            if bi < nb:
                nx_p = x0 + (bi + 1) / nb * (x1 - x0)
                if -17999.2 <= nx_p <= -17854.0:
                    sc.box((0.5 * bl, 0.0, 0.78), (bl, 0.04, 0.04), post_mat)
                    sc.box((0.5 * bl, 0.0, 0.17), (bl, 0.04, 0.04), post_mat)
                    for ka in range(6):
                        ax = 0.14 + (ka + 0.5) * ((bl - 0.28) / 6.0)
                        sc.cylinder((ax - 0.10, 0.0, 0.17), (ax - 0.10, 0.0, 0.75), 0.012, post_mat, 6)
                        sc.cylinder((ax + 0.10, 0.0, 0.17), (ax + 0.10, 0.0, 0.75), 0.012, post_mat, 6)
                        sc.box((ax, 0.0, 0.75), (0.22, 0.025, 0.025), post_mat)


def _fushi_arrow_world(root, wx: float, wy: float, bearing_deg: float, mat: int, mode: str = "straight") -> None:
    """`mode`: `'straight'`, `'straight_right'`, or `'right_only'` (`专用右转箭头道`, `BD_009 H05-YS-F`!)."""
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


def build_fushi_corridor_polys():
    """Return `(fs_road_union, fs_med_islands, fs_n_curb, fs_n_sw, fs_s_curb, fs_s_sw)` in world ENU."""
    fs_wb_road = corridor_band_x(FS_WB_GROUND_PTS, -14.80, 1.20, FS_COS_WB)
    fs_eb_road = corridor_band_x(FS_EB_GROUND_PTS, -7.20, 5.40, FS_COS_EB)

    yuquan_sb = LineString([(-17910.9, 1636.0), (-17911.45, 1587.71), (-17911.86, 1549.28), (-17910.2, 1488.0)]).buffer(6.2, cap_style=2)
    yuquan_nb = LineString([(-17888.8, 1488.0), (-17889.54, 1539.56), (-17890.81, 1579.57), (-17891.5, 1636.0)]).buffer(6.2, cap_style=2)

    north_med_edge = [(wx, y_interp(FS_WB_GROUND_PTS, wx) - 14.80 / FS_COS_WB) for wx in (-18000.0, -17945.039, -17911.447, -17890.809, -17861.539, -17852.0)]
    south_med_edge = [(wx, y_interp(FS_EB_GROUND_PTS, wx) + 5.40 / FS_COS_EB) for wx in (-18000.0, -17921.216, -17911.857, -17889.537, -17852.0)]
    fs_med_full = Polygon(south_med_edge + list(reversed(north_med_edge))).buffer(0)

    yuquan_cross = fs_med_full.intersection(sbox(-17914.5, 1500.0, -17885.5, 1650.0)).buffer(1.4)
    yuquan_fillets = unary_union([fs_wb_road, fs_eb_road, yuquan_sb, yuquan_nb, yuquan_cross]).intersection(
        sbox(-17924.0, 1515.0, -17876.0, 1618.0)
    ).buffer(2.8, join_style=1).buffer(-2.8, join_style=1)

    # Rounded east nose of the west separator island at `X = -17915.5` (`BD_009 H05-YS-F/R` crisp island nose curb!)
    fs_med_islands = fs_med_full.difference(sbox(-17915.2, 1500.0, -17884.8, 1650.0)).buffer(-0.45, join_style=1).buffer(0.45, join_style=1)
    fs_road_union = unary_union([fs_wb_road, fs_eb_road, yuquan_sb, yuquan_nb, yuquan_cross, yuquan_fillets]).difference(fs_med_islands)

    fs_n_curb = corridor_band_x(FS_WB_GROUND_PTS, 1.20, 1.52, FS_COS_WB).difference(fs_road_union.buffer(0.04))
    fs_n_sw = corridor_band_x(FS_WB_GROUND_PTS, 1.52, 6.10, FS_COS_WB).difference(fs_road_union.buffer(0.05))
    fs_s_curb = corridor_band_x(FS_EB_GROUND_PTS, -7.52, -7.20, FS_COS_EB).difference(fs_road_union.buffer(0.04))
    fs_s_sw = corridor_band_x(FS_EB_GROUND_PTS, -12.20, -7.52, FS_COS_EB).difference(fs_road_union.buffer(0.05))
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
    # Dark-reddish under-bridge separator island paver (`暗红分隔岛`, `BD_009 H05-YS`!)
    median_paver = mat("UnderBridgePaver", "#845850", rough=0.82)
    crosswalk_red = mat("CrosswalkRedPaint", "#8b3f38", rough=0.74, kind="paint")
    brick_red = mat("SidewalkRedBrick", "#a88378", rough=0.78)
    sidewalk_paver = mat("SidewalkPaver", "#98938b", rough=0.78)
    curb_granite = mat("CurbGranite", "#9c9890", rough=0.74)
    hedge_soil = mat("HedgeSoil", "#41392f", rough=0.92)

    paint_white = mat("WhiteLine", "#e8e5da", rough=0.58, kind="paint")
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

    _draw_ebike_corral(root, -17643.0, y_tc(TC_WB_PTS, -17643.0) + 9.25, tc_yaw, 24.0, 1.65, paint_white)
    _draw_ebike_corral(root, -17736.0, y_tc(TC_WB_PTS, -17736.0) + 9.25, tc_yaw, 18.0, 1.65, paint_white)
    _draw_ebike_corral(root, -17752.0, y_tc(TC_EB_PTS, -17752.0) - 9.25, tc_yaw, 18.0, 1.65, paint_white)
    _draw_ebike_corral(root, -17652.0, y_tc(TC_EB_PTS, -17652.0) - 9.25, tc_yaw, 20.0, 1.65, paint_white)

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
    # PART B: Southern Corridor — Fushi Rd (`阜石路`, `X = -18000 -> -17852`, `BD_009 H05-YS`!)
    # =========================================================================
    emit_world_poly(root, sbox(-18000.0, 1420.0, -17750.0, 1740.0), -0.32, -0.030, subgrade)

    fs_road_union, fs_med_islands, fs_n_curb, fs_n_sw, fs_s_curb, fs_s_sw = build_fushi_corridor_polys()
    emit_world_poly(root, fs_road_union, -0.06, 0.0, asphalt)

    fs_n_tac = corridor_band_x(FS_WB_GROUND_PTS, 3.10, 3.45, FS_COS_WB).difference(fs_road_union.buffer(0.15))
    fs_s_tac = corridor_band_x(FS_EB_GROUND_PTS, -9.65, -9.32, FS_COS_EB).difference(fs_road_union.buffer(0.15))

    emit_world_poly(root, fs_n_curb, -0.02, 0.160, curb_granite)
    emit_world_poly(root, fs_n_sw, -0.02, 0.150, brick_red)
    emit_world_poly(root, fs_n_tac, 0.148, 0.154, tactile_yel)
    emit_world_poly(root, fs_s_curb, -0.02, 0.160, curb_granite)
    emit_world_poly(root, fs_s_sw, -0.02, 0.150, brick_red)
    emit_world_poly(root, fs_s_tac, 0.148, 0.154, tactile_yel)

    # Raised Dark-Reddish Central Separator Island (`暗红分隔岛`) + Crisp Granite Island Curbs (`岛缘`, `H05-YS`!)
    emit_world_poly(root, fs_med_islands, -0.02, 0.180, curb_granite)
    emit_world_poly(root, fs_med_islands.buffer(-0.28), 0.16, 0.192, median_paver)

    fs_carve = unary_union([
        fs_road_union.buffer(0.06),
        fs_med_islands.buffer(0.02),
        fs_n_curb.buffer(0.01),
        fs_n_sw.buffer(0.01),
        fs_s_curb.buffer(0.01),
        fs_s_sw.buffer(0.01),
    ])
    fs_parcel_apron = sbox(-18000.0, 1440.0, -17760.0, 1730.0).difference(fs_carve)
    emit_world_poly(root, fs_parcel_apron, -0.02, 0.145, apron_fushi)

    # Under-viaduct black median posts (`matching H04!`) & WB north bike-lane white U-arch guardrail (`fs-east` has NO metal guardrail per `H05-YS`!)
    for wx_f in range(-17996, -17856, 4):
        if -17917 <= wx_f <= -17883:
            continue
        wy_f = y_interp(FS_WB_GROUND_PTS, float(wx_f)) - 15.10 / FS_COS_WB
        root.box((float(wx_f) - ox, wy_f - oy, 0.62), (0.07, 0.07, 0.90), fence_black)

    _white_arch_guardrail_fushi(root, FS_WB_GROUND_PTS, [-17998.5, -17962.0, -17924.0], -3.85, FS_COS_WB, fence_white, fence_black, z_base=0.0)
    _white_arch_guardrail_fushi(root, FS_WB_GROUND_PTS, [-17877.0, -17856.0], -3.85, FS_COS_WB, fence_white, fence_black, z_base=0.0)

    # Fushi Rd WB (`fs-west`) & EB (`fs-east`) Lane Stripes
    yuquan_gap = sbox(-17922.2, 1500.0, -17878.2, 1650.0)
    for v_s in (-3.65, -14.55):
        emit_world_paint(root, corridor_band_x(FS_WB_GROUND_PTS, v_s - 0.075, v_s + 0.075, FS_COS_WB).difference(yuquan_gap), 0.0034, paint_white)
    for v_d in (-7.30, -10.95):
        wx_fd = -17998.0
        while wx_fd < -17856.0:
            if not (-17923.0 <= wx_fd <= -17879.0):
                seg_pts = [(wx_fd, y_interp(FS_WB_GROUND_PTS, wx_fd)), (min(-17853.0, wx_fd + 3.8), y_interp(FS_WB_GROUND_PTS, min(-17853.0, wx_fd + 3.8)))]
                emit_world_paint(root, corridor_band_x(seg_pts, v_d - 0.075, v_d + 0.075, FS_COS_WB), 0.0035, paint_white)
            wx_fd += 9.5

    # Eastbound `fs-east` West-Approach Channelization (`西进口多股机动车道 + 外侧专用右转箭头道 + 最南侧非机动慢行带`, `BD_009 H05-YS-F`!)
    for v_e in (-4.40, 5.15):
        emit_world_paint(root, corridor_band_x(FS_EB_GROUND_PTS, v_e - 0.075, v_e + 0.075, FS_COS_EB).difference(yuquan_gap), 0.0034, paint_white)

    # Upstream dashed divider (`X = -17998 -> -17962`, `v = +0.35`, matching `H04` at `X = -18000`!)
    wx_fe = -17998.0
    while wx_fe < -17962.0:
        seg_e = [(wx_fe, y_interp(FS_EB_GROUND_PTS, wx_fe)), (wx_fe + 3.8, y_interp(FS_EB_GROUND_PTS, wx_fe + 3.8))]
        emit_world_paint(root, corridor_band_x(seg_e, 0.35 - 0.07, 0.35 + 0.07, FS_COS_EB), 0.0035, paint_white)
        wx_fe += 9.5

    # West-approach 3-motor-lane channelization (`X = -17960 -> -17922.4`: dashed `-17960..-17946`, solid `-17946..-17922.4` at `v = -1.25` & `v = +1.95`!)
    for v_ch in (-1.25, 1.95):
        for wx_cd in (-17960.0, -17952.0):
            seg_c = [(wx_cd, y_interp(FS_EB_GROUND_PTS, wx_cd)), (wx_cd + 3.6, y_interp(FS_EB_GROUND_PTS, wx_cd + 3.6))]
            emit_world_paint(root, corridor_band_x(seg_c, v_ch - 0.07, v_ch + 0.07, FS_COS_EB), 0.0035, paint_white)
        seg_solid = [(-17945.5, y_interp(FS_EB_GROUND_PTS, -17945.5)), (-17922.4, y_interp(FS_EB_GROUND_PTS, -17922.4))]
        emit_world_paint(root, corridor_band_x(seg_solid, v_ch - 0.075, v_ch + 0.075, FS_COS_EB), 0.0036, paint_white)

    # East of Yuquan Rd (`X = -17877 -> -17854`)
    for wx_ee in (-17875.0, -17865.5):
        seg_ee = [(wx_ee, y_interp(FS_EB_GROUND_PTS, wx_ee)), (min(-17853.0, wx_ee + 3.8), y_interp(FS_EB_GROUND_PTS, min(-17853.0, wx_ee + 3.8)))]
        emit_world_paint(root, corridor_band_x(seg_ee, 0.35 - 0.07, 0.35 + 0.07, FS_COS_EB), 0.0035, paint_white)

    # Colored red anti-skid bike-lane approach patch just west of the stop line (`v in [-7.12, -4.52]`, `X = -17934..-17922.4`, `H05-YS-F`!)
    bike_red_patch = corridor_band_x(
        [(-17934.0, y_interp(FS_EB_GROUND_PTS, -17934.0)), (-17922.4, y_interp(FS_EB_GROUND_PTS, -17922.4))],
        -7.12,
        -4.52,
        FS_COS_EB,
    )
    emit_world_paint(root, bike_red_patch, 0.0028, crosswalk_red)

    # Authentic Red-and-White Pedestrian Crosswalks (`红白过街线`) & Full-Width White Stop Lines (`停止线`, `BD_009 H05-YS-F/R` & `H04-ND-R`!)
    fs_yaw = math.atan2(1553.491 - 1589.441, -17921.216 - (-18000.0))
    for x_zf, s_stop, v_min_s, v_max_s in (
        (-17919.2, -3.10, -25.8, -11.4),
        (-17880.8, 3.10, 8.2, 23.6),
    ):
        y_zf = 0.5 * (y_interp(FS_WB_GROUND_PTS, x_zf) + y_interp(FS_EB_GROUND_PTS, x_zf))
        zsc = root.child((x_zf - ox, y_zf - oy, 0.0), fs_yaw)
        # Stop line strictly across approaching carriageway (`fs-east` on west, `fs-west` on east)
        zsc.quad((s_stop, v_min_s, 0.0038), (s_stop + 0.42, v_min_s, 0.0038), (s_stop + 0.42, v_max_s, 0.0038), (s_stop, v_max_s, 0.0038), paint_white)
        # Separate red-and-white crosswalk carpets across `fs-east` (`v in [-25.8, -11.4]`) & `fs-west` (`v in [8.0, 23.6]`)
        for va_band, vb_band in ((-25.6, -11.5), (8.1, 23.5)):
            zsc.quad((-2.25, va_band, 0.0029), (2.25, va_band, 0.0029), (2.25, vb_band, 0.0029), (-2.25, vb_band, 0.0029), crosswalk_red)
            vf_c = va_band + 0.28
            while vf_c + 0.54 <= vb_band:
                zsc.quad((-2.15, vf_c, 0.0039), (2.15, vf_c, 0.0039), (2.15, vf_c + 0.54, 0.0039), (-2.15, vf_c + 0.54, 0.0039), paint_white)
                vf_c += 1.12

    # Dashed red-and-white intersection under-bridge pedestrian guide across central opening (`H05-YS-F/R` left!)
    zmid = root.child((-17917.5 - ox, 0.5 * (y_interp(FS_WB_GROUND_PTS, -17917.5) + y_interp(FS_EB_GROUND_PTS, -17917.5)) - oy, 0.0), fs_yaw)
    for kv_m in range(-9, 7):
        vm = kv_m * 1.15
        zmid.quad((-1.8, vm, 0.0029), (1.8, vm, 0.0029), (1.8, vm + 0.50, 0.0029), (-1.8, vm + 0.50, 0.0029), paint_white if kv_m % 2 == 0 else crosswalk_red)

    # Directional lane arrows visible in `BJ11_H05_01 / 02` (WB) & `BJ11_H05_03` / `H05-YS-F` (EB 3-lane west approach with dedicated outer right-turn arrow!)
    for wx_aw in (-17988.0, -17946.0):
        _fushi_arrow_world(root, wx_aw, y_interp(FS_WB_GROUND_PTS, wx_aw) - 5.50 / FS_COS_WB, 294.66, paint_white, mode="straight_right" if wx_aw > -17960 else "straight")
        _fushi_arrow_world(root, wx_aw, y_interp(FS_WB_GROUND_PTS, wx_aw) - 9.15 / FS_COS_WB, 294.66, paint_white, mode="straight")
        _fushi_arrow_world(root, wx_aw, y_interp(FS_WB_GROUND_PTS, wx_aw) - 12.75 / FS_COS_WB, 294.66, paint_white, mode="straight")

    _fushi_arrow_world(root, -17974.0, y_interp(FS_EB_GROUND_PTS, -17974.0) - 2.00 / FS_COS_EB, 114.53, paint_white, mode="straight_right")
    _fushi_arrow_world(root, -17974.0, y_interp(FS_EB_GROUND_PTS, -17974.0) + 2.75 / FS_COS_EB, 114.53, paint_white, mode="straight")

    for wx_ae in (-17942.0, -17928.5):
        _fushi_arrow_world(root, wx_ae, y_interp(FS_EB_GROUND_PTS, wx_ae) + 3.55 / FS_COS_EB, 114.53, paint_white, mode="straight")
        _fushi_arrow_world(root, wx_ae, y_interp(FS_EB_GROUND_PTS, wx_ae) + 0.35 / FS_COS_EB, 114.53, paint_white, mode="straight")
        _fushi_arrow_world(root, wx_ae, y_interp(FS_EB_GROUND_PTS, wx_ae) - 2.85 / FS_COS_EB, 114.53, paint_white, mode="right_only")

    fs_sc = root.child((-18000.0 - ox, 1589.441 - oy, 0.0), fs_yaw)
    worn_tracks(fs_sc, 4.0, 146.0, (-2.0, 2.7, 24.4, 28.0, 31.6), asphalt_wear, seed=60521)
    crack_seals(fs_sc, ((16.0, -1.6, 78.0, -1.9), (24.0, 26.8, 92.0, 27.1)), tar_seam, seed=60522)
    for sx_m, sv_m in ((18.0, -2.5), (46.0, 2.1), (28.0, 26.5), (56.0, 30.2)):
        iron_cover(fs_sc, sx_m, sv_m, cast_iron, drain_pit)
