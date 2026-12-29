"""Fushi Rd (阜石路 G109) Auxiliary Carriageways, Rounded Separator-Island Noses, Drainage & Markings (`bj13/fushi-brt`).

BJ13 Upgrades (`按 H04-ND、H04-PT 从南梯下口做至人行道，与 H05 核分界，补梯下铺面、平台收口、排水、分隔带端头与桥下远端街墙`):
  1. Sculpted bullnose granite separator-island ends (`分隔带端头`) flanking both under-viaduct transverse openings
     (`cross_e` at `X = -18028..-18016` & `cross_w` at `X = -18161..-18151`), complete with dropped yellow tactile
     crosswalk cut-throughs, yellow-black reflective end bollards, and reinforced black fence terminal end-posts.
  2. Curbside storm-drain grates (`路缘雨水箅子`) every ~20 m along `fs-east` south gutter and `fs-west` north gutter,
     plus twin round cast-iron manhole covers attested in `BD_009 H04-ND-R` (`fs-east`) and `BD_005 H04-PT-R` (`fs-west`).
  3. Non-motorized bicycle ground markings in both outer slow side-bands and WB approach arrows (`BJ12_H04_02`), while
     preserving `0.0 m^2` raised-apron road overlap, north `Z = 0.150 m` sidewalk (`2079`-pt `walk.json`), and exact
     `X = -18000.0` dual ground carriageways (`fs-east` `1588.452 / 12.6 m`, `fs-west` `1622.840 / 16.0 m`).
"""

from __future__ import annotations

import math
from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

ORIGIN = (-18100.0, 1650.0, 0.0)
TILE_WORLD = sbox(-18999.8, 1000.2, -18000.0, 1999.8)

WB_GROUND_PTS = [
    (-18000.0, 1630.322),
    (-18129.78, 1689.91),
    (-18168.05, 1704.33),
    (-18208.88, 1717.67),
    (-18285.25, 1733.08),
    (-18360.0, 1738.6),
]

EB_GROUND_PTS = [
    (-18360.0, 1704.4),
    (-18289.47, 1698.08),
    (-18231.51, 1686.13),
    (-18172.33, 1668.08),
    (-18000.0, 1589.441),
]

WB_VIADUCT_PTS = [
    (-18000.0, 1617.776),
    (-18113.58, 1670.58),
    (-18158.78, 1687.78),
    (-18204.38, 1703.10),
    (-18267.00, 1717.89),
    (-18360.0, 1730.8),
]

EB_VIADUCT_PTS = [
    (-18360.0, 1718.9),
    (-18268.32, 1706.01),
    (-18206.87, 1691.32),
    (-18162.32, 1677.11),
    (-18118.24, 1659.87),
    (-18000.0, 1604.975),
]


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


def corridor_band_x(pts: list[tuple[float, float]], v_south: float, v_north: float, cos_end: float) -> Polygon:
    ordered = sorted(pts, key=lambda p: p[0])
    south_edge, north_edge = [], []
    for i, (x, y) in enumerate(ordered):
        if i == len(ordered) - 1 and abs(x - (-18000.0)) < 0.05:
            south_edge.append((x, y + v_south / cos_end))
            north_edge.append((x, y + v_north / cos_end))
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


def _white_arch_guardrail(root, xs: list[float], v_perp: float, post_mat: int, base_mat: int, z_base: float = 0.0) -> None:
    ox, oy, _ = ORIGIN
    cos_wb = math.cos(math.radians(294.66 - 270.0))
    pts = [(wx, y_interp(WB_GROUND_PTS, wx) + v_perp / cos_wb) for wx in xs]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.25)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-18998.0 <= px <= -18000.8):
                continue
            sc = root.child((px - ox, py - oy, z_base), yaw)
            sc.box((0.0, 0.0, 0.035), (0.28, 0.34, 0.07), base_mat)
            sc.box((0.0, 0.0, 0.44), (0.06, 0.06, 0.78), post_mat)
            if bi < nb:
                nx_p = x0 + (bi + 1) / nb * (x1 - x0)
                if nx_p <= -18000.8:
                    sc.box((0.5 * bl, 0.0, 0.78), (bl, 0.04, 0.04), post_mat)
                    sc.box((0.5 * bl, 0.0, 0.17), (bl, 0.04, 0.04), post_mat)
                    for ka in range(6):
                        ax = 0.14 + (ka + 0.5) * ((bl - 0.28) / 6.0)
                        sc.cylinder((ax - 0.10, 0.0, 0.17), (ax - 0.10, 0.0, 0.75), 0.012, post_mat, 6)
                        sc.cylinder((ax + 0.10, 0.0, 0.17), (ax + 0.10, 0.0, 0.75), 0.012, post_mat, 6)
                        sc.box((ax, 0.0, 0.75), (0.22, 0.025, 0.025), post_mat)


def _lane_arrow_world(root, wx: float, wy: float, bearing_deg: float, mat: int, right_turn: bool = False) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0037
    sc.quad((-2.15, -0.14, z), (1.08, -0.14, z), (1.08, 0.14, z), (-2.15, 0.14, z), mat)
    sc.poly3d(((1.08, -0.45, z), (2.38, 0.0, z), (1.08, 0.45, z)), mat)
    if right_turn:
        sc.quad((-0.34, -0.84, z), (0.22, -0.84, z), (0.22, -0.14, z), (-0.34, -0.14, z), mat)
        sc.poly3d(((-0.68, -0.84, z), (-0.06, -1.52, z), (0.56, -0.84, z)), mat)


def _bike_symbol_world(root, wx: float, wy: float, bearing_deg: float, mat: int) -> None:
    """Crisp white non-motorized lane bicycle ground marking (`慢行带自行车标`)."""
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    sc = root.child((wx - ox, wy - oy, 0.0), yaw)
    z = 0.0037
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
    """Recessed cast-iron curbside storm-drain grate (`路缘铸铁雨水箅子`, `Z = 0.001..0.005 m`)."""
    ox, oy, _ = ORIGIN
    if not (-18998.0 <= wx <= -18001.2):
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
    """Yellow-and-black striped reflective island nose warning bollard (`分隔带鼻端黄黑警示防撞柱`)."""
    ox, oy, _ = ORIGIN
    if not (-18998.0 <= wx <= -18000.6):
        return
    sc = root.child((wx - ox, wy - oy, z_base))
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.04), 0.135, black_mat, 10)
    sc.cylinder((0.0, 0.0, 0.04), (0.0, 0.0, 0.76), 0.092, yellow_mat, 10)
    for zb in (0.18, 0.38, 0.58):
        sc.cylinder((0.0, 0.0, zb), (0.0, 0.0, zb + 0.085), 0.095, black_mat, 10)


def build_street_corridor_polys():
    """Return `(road_union, med_islands, n_curb, n_sw, s_curb, s_sw)` for `H04 fushi-brt`."""
    cos_wb = math.cos(math.radians(294.66 - 270.0))
    cos_eb = math.cos(math.radians(114.53 - 90.0))

    wb_road = corridor_band_x(WB_GROUND_PTS, -14.80, 1.20, cos_wb)
    eb_road = corridor_band_x(EB_GROUND_PTS, -7.20, 5.40, cos_eb)

    branch_polys = []
    for xb_m in (-18024.5, -18285.25):
        yb_m = y_interp(WB_GROUND_PTS, xb_m)
        branch_polys.append(LineString([(xb_m, yb_m - 2.0), (xb_m + 14.0, yb_m + 48.0)]).buffer(5.6, cap_style=2))
    ys_br = y_interp(EB_GROUND_PTS, -18023.0)
    branch_polys.append(LineString([(-18023.0, ys_br + 2.0), (-18037.0, ys_br - 46.0)]).buffer(5.2, cap_style=2))

    north_med_edge = sorted(corridor_band_x(WB_GROUND_PTS, -15.05, -14.80, cos_wb).exterior.coords[:len(WB_GROUND_PTS)], key=lambda p: p[0])
    south_med_edge = sorted(corridor_band_x(EB_GROUND_PTS, 5.40, 5.65, cos_eb).exterior.coords[:len(EB_GROUND_PTS)], key=lambda p: p[0])
    med_full = Polygon(south_med_edge + list(reversed(north_med_edge)))

    cross_e = med_full.intersection(sbox(-18027.5, 1500.0, -18016.5, 1750.0)).buffer(0.6)
    cross_w = med_full.intersection(sbox(-18161.0, 1500.0, -18151.0, 1750.0)).buffer(0.6)

    # Rounded bullnose granite separator-island ends (`分隔带端头圆弧倒角`), preserving exact `X = -18000.0` east seam edge!
    med_raw = med_full.difference(unary_union([cross_e, cross_w]).buffer(0.05))
    seam_keep = med_raw.intersection(sbox(-18001.2, 1500.0, -18000.0, 1750.0))
    med_rounded = med_raw.buffer(-0.48, join_style=1).buffer(0.48, join_style=1)
    med_islands = unary_union([med_rounded, seam_keep]).intersection(med_raw.buffer(0.02))

    road_union = unary_union([wb_road, eb_road, cross_e, cross_w] + branch_polys).difference(med_islands)
    n_curb = corridor_band_x(WB_GROUND_PTS, 1.20, 1.52, cos_wb).difference(road_union.buffer(0.03))
    n_sw = corridor_band_x(WB_GROUND_PTS, 1.52, 6.10, cos_wb).difference(road_union.buffer(0.03))
    s_curb = corridor_band_x(EB_GROUND_PTS, -7.52, -7.20, cos_eb).difference(road_union.buffer(0.03))
    s_sw = corridor_band_x(EB_GROUND_PTS, -12.20, -7.52, cos_eb).difference(road_union.buffer(0.03))
    return road_union, med_islands, n_curb, n_sw, s_curb, s_sw


def build_street(ir, root) -> None:
    rng = Random(60401)
    ox, oy, _ = ORIGIN

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"FSB_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#3c3f45", rough=0.84, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#32353b", rough=0.73, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#363940", rough=0.79, kind="asphalt")
    tar_seam = mat("TarSeam", "#232528", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("ApronConc", "#969289", rough=0.80)
    park_turf = mat("ParkLawnSoil", "#625c4b", rough=0.88)
    median_paver = mat("UnderBridgePaver", "#845850", rough=0.82)
    brick_red = mat("SidewalkRedBrick", "#a88378", rough=0.78)
    curb_granite = mat("CurbGranite", "#9c9890", rough=0.74)

    paint_white = mat("WhiteLine", "#e8e5da", rough=0.58, kind="paint")
    hoop_yellow = mat("HoopYellow", "#dfb028", rough=0.45, metal=0.25, kind="paint")
    drum_orange = mat("SafetyDrumOrange", "#d94b2b", rough=0.48, kind="paint")
    tactile_yel = mat("TactileYellow", "#d2a134", rough=0.65, kind="paint")
    fence_white = mat("GuardrailWhite", "#eaede9", rough=0.34, metal=0.18, kind="paint")
    fence_black = mat("MedianFenceBlack", "#23262a", rough=0.45, metal=0.45, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1f2022", rough=0.90)

    cos_wb = math.cos(math.radians(294.66 - 270.0))
    cos_eb = math.cos(math.radians(114.53 - 90.0))

    emit_world_poly(root, sbox(-18380.0, 1460.0, -18000.0, 1860.0), -0.32, -0.030, subgrade)

    road_union, med_islands, n_curb, n_sw, s_curb, s_sw = build_street_corridor_polys()
    emit_world_poly(root, road_union, -0.06, 0.0, asphalt)

    # Widened North Pedestrian Sidewalk (`u in [1.52, 6.10]`, `Z = +0.150 m`, crisp granite curb `Z = +0.160 m`)
    n_tac = corridor_band_x(WB_GROUND_PTS, 3.10, 3.45, cos_wb).difference(road_union.buffer(0.08))
    s_tac = corridor_band_x(EB_GROUND_PTS, -9.65, -9.32, cos_eb).difference(road_union.buffer(0.08))

    emit_world_poly(root, n_curb, -0.02, 0.160, curb_granite)
    emit_world_poly(root, n_sw, -0.02, 0.150, brick_red)
    emit_world_poly(root, n_tac, 0.148, 0.154, tactile_yel)
    emit_world_poly(root, s_curb, -0.02, 0.160, curb_granite)
    emit_world_poly(root, s_sw, -0.02, 0.150, brick_red)
    emit_world_poly(root, s_tac, 0.148, 0.154, tactile_yel)

    # Bullnose Granite Separator Islands + `#845850` Dark-Reddish Paving + Tactile Nose Warning Strips (`分隔带端头`)
    emit_world_poly(root, med_islands, -0.02, 0.180, curb_granite)
    emit_world_poly(root, med_islands.buffer(-0.28), 0.16, 0.190, median_paver)

    for wx_nose in (-18162.4, -18149.6, -18028.9, -18015.1):
        nose_strip = sbox(wx_nose - 0.32, 1500.0, wx_nose + 0.32, 1760.0).intersection(med_islands.buffer(-0.34))
        emit_world_poly(root, nose_strip, 0.188, 0.194, tactile_yel)
        wy_nb = y_interp(WB_GROUND_PTS, wx_nose) - 15.65 / cos_wb
        wy_sb = y_interp(EB_GROUND_PTS, wx_nose) + 6.25 / cos_eb
        _reflective_island_bollard(root, wx_nose, wy_nb, 0.190, hoop_yellow, fence_black)
        _reflective_island_bollard(root, wx_nose, wy_sb, 0.190, hoop_yellow, fence_black)

    # Roadside Park Earth/Turf Strip (`u in [6.15, 16.5]`, `X = -18160..-18033`)
    park_band = corridor_band_x(WB_GROUND_PTS, 6.15, 16.50, cos_wb).intersection(sbox(-18160.0, 1650.0, -18033.0, 1780.0))

    carve_out = unary_union([
        road_union.buffer(0.06),
        n_curb.buffer(0.01),
        n_sw.buffer(0.01),
        s_curb.buffer(0.01),
        s_sw.buffer(0.01),
        med_islands.buffer(0.02),
    ])
    park_clean = park_band.difference(carve_out)
    emit_world_poly(root, park_clean, -0.02, 0.148, park_turf)
    parcel_apron = sbox(-18360.0, 1480.0, -18000.0, 1840.0).difference(carve_out).difference(park_clean)
    emit_world_poly(root, parcel_apron, -0.02, 0.145, apron_conc)

    # Under-viaduct separator-island perimeter posts + reinforced terminal end-posts at all 4 island noses
    wb_yaw = math.atan2(1630.322 - 1689.91, -18000.0 - (-18129.78))
    eb_yaw = math.atan2(1589.441 - 1668.08, -18000.0 - (-18172.33))
    for wx_f in range(-18240, -18002, 4):
        if (-18029 <= wx_f <= -18015) or (-18163 <= wx_f <= -18149):
            continue
        wy_fn = y_interp(WB_GROUND_PTS, float(wx_f)) - 15.15 / cos_wb
        is_end = wx_f in (-18164, -18148, -18032, -18012)
        pw = 0.10 if is_end else 0.07
        ph = 0.96 if is_end else 0.90
        root.box((float(wx_f) - ox, wy_fn - oy, 0.19 + 0.5 * ph), (pw, pw, ph), fence_black)
        if wx_f >= -18148:
            wy_fs = y_interp(EB_GROUND_PTS, float(wx_f)) + 5.75 / cos_eb
            root.box((float(wx_f) - ox, wy_fs - oy, 0.19 + 0.5 * ph), (pw, pw, ph), fence_black)

    # Bike-Lane White U-Arch Guardrail starting at `X = -18065.0`
    _white_arch_guardrail(root, [-18065.0, -18048.0, -18031.0], -3.85, fence_white, fence_black, z_base=0.0)
    _white_arch_guardrail(root, [-18015.0, -18001.5], -3.85, fence_white, fence_black, z_base=0.0)

    # Sidewalk Curb-Edge White Safety Fence & Orange Safety Drums at North Overpass Ramp Toe (`H04-PT-F`)
    _white_arch_guardrail(root, [-18063.5, -18050.0], 1.68, fence_white, fence_black, z_base=0.15)
    for wx_dr, v_dr in ((-18058.5, 1.85), (-18057.7, 1.85), (-18053.2, 1.85), (-18052.4, 1.85)):
        wy_dr = y_interp(WB_GROUND_PTS, wx_dr) + v_dr / cos_wb
        dsc = root.child((wx_dr - ox, wy_dr - oy, 0.15))
        dsc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.68), 0.24, drum_orange, 10)
        dsc.cylinder((0.0, 0.0, 0.28), (0.0, 0.0, 0.40), 0.245, paint_white, 10)

    # Yellow U-Shaped Steel Bike-Stopper Hoops along Sidewalk Back Edge (`H04-PT-F`)
    for wx_hp in range(-18090, -18062, 4):
        wy_hp = y_interp(WB_GROUND_PTS, float(wx_hp)) + 5.75 / cos_wb
        hsc = root.child((float(wx_hp) - ox, wy_hp - oy, 0.15), wb_yaw)
        hsc.cylinder((-0.36, 0.0, 0.0), (-0.36, 0.0, 0.52), 0.028, hoop_yellow, 8)
        hsc.cylinder((0.36, 0.0, 0.0), (0.36, 0.0, 0.52), 0.028, hoop_yellow, 8)
        hsc.box((0.0, 0.0, 0.52), (0.76, 0.055, 0.055), hoop_yellow)

    # Grey Granite Curb Bollard Posts around North & South Passage Corners (`H04-PT-R` & `H04-ND-R`)
    for wx_bl, v_bl in ((-18031.5, 1.75), (-18030.2, 2.55), (-18029.6, 3.65), (-18017.8, 1.75), (-18016.0, 1.75)):
        wy_bl = y_interp(WB_GROUND_PTS, wx_bl) + v_bl / cos_wb
        root.cylinder((wx_bl - ox, wy_bl - oy, 0.15), (wx_bl - ox, wy_bl - oy, 0.78), 0.11, curb_granite, 10)
    for wx_sbl, v_sbl in ((-18017.5, -7.85), (-18029.2, -7.85)):
        wy_sbl = y_interp(EB_GROUND_PTS, wx_sbl) + v_sbl / cos_eb
        root.cylinder((wx_sbl - ox, wy_sbl - oy, 0.15), (wx_sbl - ox, wy_sbl - oy, 0.78), 0.11, curb_granite, 10)

    # Lane Markings, Non-Motorized Bicycle Symbols, & Transverse Passage Zebra Crosswalk
    passage_gap = sbox(-18029.5, 1500.0, -18016.0, 1750.0)
    for v_s in (-3.65, -14.55):
        emit_world_paint(root, corridor_band_x(WB_GROUND_PTS, v_s - 0.075, v_s + 0.075, cos_wb).difference(passage_gap), 0.0034, paint_white)

    for v_d in (-7.30, -10.95):
        wx_d = -18320.0
        while wx_d < -18004.0:
            if not (-18031.0 <= wx_d <= -18017.0):
                seg_pts = [(wx_d, y_interp(WB_GROUND_PTS, wx_d)), (min(-18000.5, wx_d + 3.8), y_interp(WB_GROUND_PTS, min(-18000.5, wx_d + 3.8)))]
                emit_world_paint(root, corridor_band_x(seg_pts, v_d - 0.075, v_d + 0.075, cos_wb), 0.0035, paint_white)
            wx_d += 9.5

    # Westbound lane arrows at `X = -18075.5` (`H04-PT-F`) & `X = -18009.5` (`BJ12_H04_02` foreground!)
    ar_sc = root.child((-18075.5 - ox, y_interp(WB_GROUND_PTS, -18075.5) - 5.45 / cos_wb - oy, 0.0), wb_yaw + math.pi)
    ar_sc.quad((-2.2, -0.14, 0.0037), (1.1, -0.14, 0.0037), (1.1, 0.14, 0.0037), (-2.2, 0.14, 0.0037), paint_white)
    ar_sc.poly3d(((1.1, -0.45, 0.0037), (2.4, 0.0, 0.0037), (1.1, 0.45, 0.0037)), paint_white)
    ar_sc.quad((-0.3, 0.14, 0.0037), (0.3, 0.14, 0.0037), (0.3, 0.95, 0.0037), (-0.3, 0.95, 0.0037), paint_white)
    ar_sc.poly3d(((-0.65, 0.95, 0.0037), (0.0, 1.55, 0.0037), (0.65, 0.95, 0.0037)), paint_white)

    _lane_arrow_world(root, -18008.5, y_interp(WB_GROUND_PTS, -18008.5) - 5.45 / cos_wb, 294.66, paint_white, right_turn=True)
    _lane_arrow_world(root, -18008.5, y_interp(WB_GROUND_PTS, -18008.5) - 9.15 / cos_wb, 294.66, paint_white, right_turn=False)

    for v_e in (-4.40, 5.15):
        emit_world_paint(root, corridor_band_x(EB_GROUND_PTS, v_e - 0.075, v_e + 0.075, cos_eb).difference(passage_gap), 0.0034, paint_white)
    wx_ed = -18320.0
    while wx_ed < -18004.0:
        if not (-18031.0 <= wx_ed <= -18017.0):
            seg_e = [(wx_ed, y_interp(EB_GROUND_PTS, wx_ed)), (min(-18000.5, wx_ed + 3.8), y_interp(EB_GROUND_PTS, min(-18000.5, wx_ed + 3.8)))]
            emit_world_paint(root, corridor_band_x(seg_e, 0.35 - 0.07, 0.35 + 0.07, cos_eb), 0.0035, paint_white)
        wx_ed += 9.5

    for wx_ea in (-18046.0, -18012.5):
        _lane_arrow_world(root, wx_ea, y_interp(EB_GROUND_PTS, wx_ea) + 2.75 / cos_eb, 114.53, paint_white, right_turn=False)
        _lane_arrow_world(root, wx_ea, y_interp(EB_GROUND_PTS, wx_ea) - 2.00 / cos_eb, 114.53, paint_white, right_turn=(wx_ea > -18020.0))

    # Non-motorized slow side-band bicycle icons (`慢行带自行车标`)
    for wx_bw in (-18072.0, -18040.0, -18008.0):
        _bike_symbol_world(root, wx_bw, y_interp(WB_GROUND_PTS, wx_bw) - 1.25 / cos_wb, 294.66, paint_white)
    for wx_be in (-18044.0, -18010.0):
        _bike_symbol_world(root, wx_be, y_interp(EB_GROUND_PTS, wx_be) - 5.80 / cos_eb, 114.53, paint_white)

    zc_sc = root.child((-18022.5 - ox, y_interp(WB_GROUND_PTS, -18022.5) - oy, 0.0), wb_yaw)
    zc_sc.quad((3.60, -14.5, 0.0036), (3.98, -14.5, 0.0036), (3.98, 0.9, 0.0036), (3.60, 0.9, 0.0036), paint_white)
    for kv_z in range(-28, 1):
        vz_c = kv_z * 1.15
        zc_sc.quad((-2.2, vz_c, 0.0036), (2.2, vz_c, 0.0036), (2.2, vz_c + 0.54, 0.0036), (-2.2, vz_c + 0.54, 0.0036), paint_white)
    for kb_z in range(-4, 5):
        zc_sc.quad((kb_z * 1.05 - 2.0, 2.2, 0.0036), (kb_z * 1.05 - 1.5, 2.2, 0.0036),
                   (kb_z * 1.05 - 1.5, 5.4, 0.0036), (kb_z * 1.05 - 2.0, 5.4, 0.0036), paint_white)

    # Curbside Storm-Drain Grates (`路缘排水雨水口`) & Attested Twin Round Manholes (`H04-ND-R` & `H04-PT-R`)
    for wx_gn in (-18185.0, -18145.0, -18105.0, -18068.0, -18040.0, -18007.5):
        _curb_storm_grate_world(root, wx_gn, y_interp(WB_GROUND_PTS, wx_gn) + 0.94 / cos_wb, wb_yaw, cast_iron, drain_pit)
    for wx_gs in (-18180.0, -18140.0, -18100.0, -18062.0, -18036.0, -18007.0):
        _curb_storm_grate_world(root, wx_gs, y_interp(EB_GROUND_PTS, wx_gs) - 6.94 / cos_eb, eb_yaw, cast_iron, drain_pit)

    wb_sc = root.child((-18129.78 - ox, 1689.91 - oy, 0.0), wb_yaw)
    worn_tracks(wb_sc, 4.0, 134.0, (-5.5, -9.1, -12.7), asphalt_wear, seed=60402)
    crack_seals(wb_sc, ((35.0, -6.2, 95.0, -5.9), (48.0, -9.8, 112.0, -10.1)), tar_seam, seed=60403)
    for sx_m, sv_m in ((44.0, -7.2), (58.0, -5.4), (82.0, -8.8), (105.0, -2.0), (113.0, -6.4), (113.3, -8.1)):
        iron_cover(wb_sc, sx_m, sv_m, cast_iron, drain_pit)

    eb_sc = root.child((-18172.33 - ox, 1668.08 - oy, 0.0), eb_yaw)
    worn_tracks(eb_sc, 10.0, 182.0, (-2.0, 2.7), asphalt_wear, seed=60412)
    for sx_e, sv_e in ((128.0, -2.2), (168.5, -2.3), (168.8, -3.9)):
        iron_cover(eb_sc, sx_e, sv_e, cast_iron, drain_pit)

    for _ in range(12):
        wx_p = rng.uniform(-18220.0, -18008.0)
        wy_p = y_interp(WB_GROUND_PTS, wx_p) - rng.uniform(4.5, 13.5) / cos_wb
        root.box((wx_p - ox, wy_p - oy, 0.0006), (rng.uniform(2.5, 5.4), rng.uniform(1.0, 2.0), 0.0012), asphalt_patch)
