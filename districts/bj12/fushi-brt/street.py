"""Fushi Rd (阜石路 G109) Auxiliary Carriageways, Dark-Red Separator Island, Arrows & Guardrails (`bj12/fushi-brt`).

BJ12 Upgrades (`用 H04-ND 和 H05-YS 配对修天桥南直梯、地面西进口与桥下分隔`):
  1. Updates the under-viaduct raised central separator island surface (`UnderBridgePaver`) to the dark-reddish
     paving tone (`#845850`) attested across `BD_009 H05-YS-F/R` and `H04-ND-F`, matching `H05 tiancun` at `X = -18000`.
  2. Adds eastbound approach lane directional arrows (`直行` + `直行右转`) and non-motorized bike-lane ground markings
     along `fs-east` (`X = -18014.5`, visible in `BJ12_H04_01` and attested in `BD_009 H04-ND-F`).
  3. Preserves `0.0 m^2` raised-apron road overlap, north ramp-toe curbs/bollards/guardrails (`H04-PT`), and exact
     `X = -18000` dual ground carriageways (`fs-east` `1588.452 / 12.6 m`, `fs-west` `1622.840 / 16.0 m`).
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
    # Dark-reddish under-bridge separator island paver (`暗红分隔岛`, `BD_009 H05-YS` & `H04-ND`!)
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

    road_union = unary_union([wb_road, eb_road, cross_e, cross_w] + branch_polys)
    emit_world_poly(root, road_union, -0.06, 0.0, asphalt)

    # Widened North Pedestrian Sidewalk (`u in [1.48, 6.10]`, `Z = +0.150 m`, crisp granite curb `Z = +0.160 m`)
    n_curb = corridor_band_x(WB_GROUND_PTS, 1.20, 1.52, cos_wb).difference(road_union.buffer(0.03))
    n_sw = corridor_band_x(WB_GROUND_PTS, 1.52, 6.10, cos_wb).difference(road_union.buffer(0.03))
    n_tac = corridor_band_x(WB_GROUND_PTS, 3.10, 3.45, cos_wb).difference(road_union.buffer(0.08))

    s_curb = corridor_band_x(EB_GROUND_PTS, -7.52, -7.20, cos_eb).difference(road_union.buffer(0.03))
    s_sw = corridor_band_x(EB_GROUND_PTS, -12.20, -7.52, cos_eb).difference(road_union.buffer(0.03))
    s_tac = corridor_band_x(EB_GROUND_PTS, -9.65, -9.32, cos_eb).difference(road_union.buffer(0.08))

    emit_world_poly(root, n_curb, -0.02, 0.160, curb_granite)
    emit_world_poly(root, n_sw, -0.02, 0.150, brick_red)
    emit_world_poly(root, n_tac, 0.148, 0.154, tactile_yel)
    emit_world_poly(root, s_curb, -0.02, 0.160, curb_granite)
    emit_world_poly(root, s_sw, -0.02, 0.150, brick_red)
    emit_world_poly(root, s_tac, 0.148, 0.154, tactile_yel)

    med_islands = med_full.difference(unary_union([cross_e, cross_w]).buffer(0.05))
    emit_world_poly(root, med_islands, -0.02, 0.180, curb_granite)
    emit_world_poly(root, med_islands.buffer(-0.28), 0.16, 0.190, median_paver)

    # Roadside Park Earth/Turf Strip (`u in [6.15, 16.5]`, `X = -18150..-18032`, `H04-PT-F` warm park ground behind sidewalk!)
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

    for wx_f in range(-18240, -18002, 4):
        if (-18029 <= wx_f <= -18015) or (-18163 <= wx_f <= -18149):
            continue
        wy_f = y_interp(WB_GROUND_PTS, float(wx_f)) - 15.10 / cos_wb
        root.box((float(wx_f) - ox, wy_f - oy, 0.62), (0.07, 0.07, 0.90), fence_black)

    # Bike-Lane White U-Arch Guardrail starting at `X = -18065.0` (matches `W21_axis` & opens `Audit_H04_PT` foreground!)
    _white_arch_guardrail(root, [-18065.0, -18048.0, -18031.0], -3.85, fence_white, fence_black, z_base=0.0)
    _white_arch_guardrail(root, [-18015.0, -18001.5], -3.85, fence_white, fence_black, z_base=0.0)

    # Sidewalk Curb-Edge White Safety Fence & Orange Safety Drums at Overpass Ramp Toe (`H04-PT-F` center!)
    _white_arch_guardrail(root, [-18063.5, -18050.0], 1.68, fence_white, fence_black, z_base=0.15)
    wb_yaw = math.atan2(1630.322 - 1689.91, -18000.0 - (-18129.78))
    for wx_dr, v_dr in ((-18058.5, 1.85), (-18057.7, 1.85), (-18053.2, 1.85), (-18052.4, 1.85)):
        wy_dr = y_interp(WB_GROUND_PTS, wx_dr) + v_dr / cos_wb
        dsc = root.child((wx_dr - ox, wy_dr - oy, 0.15))
        dsc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.68), 0.24, drum_orange, 10)
        dsc.cylinder((0.0, 0.0, 0.28), (0.0, 0.0, 0.40), 0.245, paint_white, 10)

    # Yellow U-Shaped Steel Bike-Stopper Hoops along Sidewalk Back Edge (`H04-PT-F` left!)
    for wx_hp in range(-18090, -18062, 4):
        wy_hp = y_interp(WB_GROUND_PTS, float(wx_hp)) + 5.75 / cos_wb
        hsc = root.child((float(wx_hp) - ox, wy_hp - oy, 0.15), wb_yaw)
        hsc.cylinder((-0.36, 0.0, 0.0), (-0.36, 0.0, 0.52), 0.028, hoop_yellow, 8)
        hsc.cylinder((0.36, 0.0, 0.0), (0.36, 0.0, 0.52), 0.028, hoop_yellow, 8)
        hsc.box((0.0, 0.0, 0.52), (0.76, 0.055, 0.055), hoop_yellow)

    # Grey Granite Curb Bollard Posts around the `-18024.5` North Side-Street Corner (`H04-PT-R` right!)
    for wx_bl, v_bl in ((-18031.5, 1.75), (-18030.2, 2.55), (-18029.6, 3.65), (-18017.8, 1.75), (-18016.0, 1.75)):
        wy_bl = y_interp(WB_GROUND_PTS, wx_bl) + v_bl / cos_wb
        root.cylinder((wx_bl - ox, wy_bl - oy, 0.15), (wx_bl - ox, wy_bl - oy, 0.78), 0.11, curb_granite, 10)

    # Lane Markings, `H04-PT-F` Foreground Turn Arrow, & Transverse Passage Zebra Crosswalk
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

    # Westbound right/turn lane arrow at `X = -18075` (`H04-PT-F` foreground asphalt!) & `X = -18011` (`BJ12_H04_02`!)
    ar_sc = root.child((-18075.5 - ox, y_interp(WB_GROUND_PTS, -18075.5) - 5.45 / cos_wb - oy, 0.0), wb_yaw + math.pi)
    ar_sc.quad((-2.2, -0.14, 0.0037), (1.1, -0.14, 0.0037), (1.1, 0.14, 0.0037), (-2.2, 0.14, 0.0037), paint_white)
    ar_sc.poly3d(((1.1, -0.45, 0.0037), (2.4, 0.0, 0.0037), (1.1, 0.45, 0.0037)), paint_white)
    ar_sc.quad((-0.3, 0.14, 0.0037), (0.3, 0.14, 0.0037), (0.3, 0.95, 0.0037), (-0.3, 0.95, 0.0037), paint_white)
    ar_sc.poly3d(((-0.65, 0.95, 0.0037), (0.0, 1.55, 0.0037), (0.65, 0.95, 0.0037)), paint_white)

    for v_e in (-4.40, 5.15):
        emit_world_paint(root, corridor_band_x(EB_GROUND_PTS, v_e - 0.075, v_e + 0.075, cos_eb).difference(passage_gap), 0.0034, paint_white)
    wx_ed = -18320.0
    while wx_ed < -18004.0:
        if not (-18031.0 <= wx_ed <= -18017.0):
            seg_e = [(wx_ed, y_interp(EB_GROUND_PTS, wx_ed)), (min(-18000.5, wx_ed + 3.8), y_interp(EB_GROUND_PTS, min(-18000.5, wx_ed + 3.8)))]
            emit_world_paint(root, corridor_band_x(seg_e, 0.35 - 0.07, 0.35 + 0.07, cos_eb), 0.0035, paint_white)
        wx_ed += 9.5

    # Eastbound directional arrows along `fs-east` approaching south overpass stair (`BD_009 H04-ND-F`, visible in `BJ12_H04_01`!)
    for wx_ea in (-18046.0, -18012.5):
        _lane_arrow_world(root, wx_ea, y_interp(EB_GROUND_PTS, wx_ea) + 2.75 / cos_eb, 114.53, paint_white, right_turn=False)
        _lane_arrow_world(root, wx_ea, y_interp(EB_GROUND_PTS, wx_ea) - 2.00 / cos_eb, 114.53, paint_white, right_turn=(wx_ea > -18020.0))

    zc_sc = root.child((-18022.5 - ox, y_interp(WB_GROUND_PTS, -18022.5) - oy, 0.0), wb_yaw)
    zc_sc.quad((3.60, -14.5, 0.0036), (3.98, -14.5, 0.0036), (3.98, 0.9, 0.0036), (3.60, 0.9, 0.0036), paint_white)
    for kv_z in range(-28, 1):
        vz_c = kv_z * 1.15
        zc_sc.quad((-2.2, vz_c, 0.0036), (2.2, vz_c, 0.0036), (2.2, vz_c + 0.54, 0.0036), (-2.2, vz_c + 0.54, 0.0036), paint_white)
    # Side-street crosswalk across the `-18024.5` north branch (`H04-PT-R` right foreground!)
    for kb_z in range(-4, 5):
        zc_sc.quad((kb_z * 1.05 - 2.0, 2.2, 0.0036), (kb_z * 1.05 - 1.5, 2.2, 0.0036),
                   (kb_z * 1.05 - 1.5, 5.4, 0.0036), (kb_z * 1.05 - 2.0, 5.4, 0.0036), paint_white)

    wb_sc = root.child((-18129.78 - ox, 1689.91 - oy, 0.0), wb_yaw)
    worn_tracks(wb_sc, 4.0, 134.0, (-5.5, -9.1, -12.7), asphalt_wear, seed=60402)
    crack_seals(wb_sc, ((35.0, -6.2, 95.0, -5.9), (48.0, -9.8, 112.0, -10.1)), tar_seam, seed=60403)
    for sx_m, sv_m in ((44.0, -7.2), (58.0, -5.4), (82.0, -8.8), (105.0, -2.0)):
        iron_cover(wb_sc, sx_m, sv_m, cast_iron, drain_pit)

    for _ in range(12):
        wx_p = rng.uniform(-18220.0, -18008.0)
        wy_p = y_interp(WB_GROUND_PTS, wx_p) - rng.uniform(4.5, 13.5) / cos_wb
        root.box((wx_p - ox, wy_p - oy, 0.0006), (rng.uniform(2.5, 5.4), rng.uniform(1.0, 2.0), 0.0012), asphalt_patch)
