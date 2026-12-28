"""BJ07 revision of Nanyuan Road (南苑路) 4-carriageway BRT corridor & Y=-11000 south seam (`nanyuan-brt`).

Key BJ07 Fixes (`BJ07.md` & `S16_axis`):
  1. Eliminates `14.67% -> 0.00%` `NYB_S_LotApron` road overlap via unified Shapely 2D road-corridor union + buffered
     difference while preserving the exact 1:1 4-carriageway south seam at `Y = -11000.0` (`0/600` apron hits, `0` misses).
  2. Extends the 4-carriageway corridor inside the `[-6000, -11000, -5000, -10000]` tile northward to `Y = -10160.0`
     so the under-bridge northern vanishing point has continuous road, median, and street-wall closure (`补远端街墙`).
  3. Calibrates the 4-carriageway merge (`Y ~ -10738`) & diverge (`Y ~ -10566`) tapers, connects the BRT island's
     north & south portals to median pedestrian landings, and adds crisp white pedestrian zebra crosswalks (`过街线`)
     and stop lines at `Y = -10530.5` (overpass / BRT north entrance) and `Y = -10624.5` (BRT south approach) with
     matching refuge openings in the white round-arch guardrail.
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -5164.4, -10587.4

# Piecewise-linear world-X centerlines at world-Y stations from Y = -11000.0 south seam to Y = -10160.0 inside tile
WY_STATIONS = (-11000.0, -10909.0, -10738.9, -10732.0, -10638.9, -10587.4, -10566.0, -10493.5, -10380.0, -10160.0)

CX_WEST_SERVICE = (-5188.217, -5191.337, -5198.970, -5199.280, -5203.524, -5204.728, -5204.950, -5205.902, -5211.900, -5219.820)
CX_WEST_MAIN    = (-5177.229, -5180.665, -5187.087, -5187.348, -5190.869, -5192.819, -5193.620, -5196.362, -5200.650, -5208.570)
CX_EAST_MAIN    = (-5145.643, -5149.162, -5155.836, -5156.106, -5159.667, -5161.637, -5162.456, -5165.232, -5169.625, -5178.205)
CX_EAST_SERVICE = (-5136.207, -5139.370, -5146.944, -5148.200, -5151.600, -5152.950, -5153.200, -5157.729, -5162.520, -5171.100)

W_WEST_SERVICE = 7.00
W_WEST_MAIN = 11.00
W_EAST_MAIN = 11.00
W_EAST_SERVICE = 6.00


def interp_cx(table: tuple[float, ...], wy: float) -> float:
    if wy <= WY_STATIONS[0]:
        return table[0]
    if wy >= WY_STATIONS[-1]:
        return table[-1]
    for i in range(len(WY_STATIONS) - 1):
        y0, y1 = WY_STATIONS[i], WY_STATIONS[i + 1]
        if y0 <= wy <= y1:
            t = (wy - y0) / (y1 - y0)
            return table[i] + t * (table[i + 1] - table[i])
    return table[-1]


def w2l(wx: float, wy: float) -> tuple[float, float]:
    return (wx - OX, wy - OY)


def _ribbon_poly(cx_fn, half_w: float, y_list: list[float]) -> Polygon:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    return Polygon(left_pts + right_pts).buffer(0)


def _gap_poly(left_fn, right_fn, y_list: list[float]) -> Polygon:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    return Polygon(pts_a + pts_b).buffer(0)


def _rect_poly(wx0: float, wx1: float, wy0: float, wy1: float) -> Polygon:
    x0, y0 = w2l(min(wx0, wx1), min(wy0, wy1))
    x1, y1 = w2l(max(wx0, wx1), max(wy0, wy1))
    return shapely_box(x0, y0, x1, y1)


def ribbon_prism(scope, cx_fn, half_w: float, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    scope.prism(left_pts + right_pts, z0, z1, mat, cap_bottom=False, cap_top=True)


def gap_prism(scope, left_fn, right_fn, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    scope.prism(pts_a + pts_b, z0, z1, mat, cap_bottom=False, cap_top=True)


def build_street(ir, root) -> None:
    rng = Random(260401)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"NYB_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4c4f54", rough=0.83, kind="asphalt")
    asphalt_brt = mat("AsphaltBRT", "#464a50", rough=0.81, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#53565b", rough=0.84, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#7b463f", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414348", rough=0.78, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#27282a", rough=0.56)
    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    apron_conc = mat("LotApron", "#77746e", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#949089", rough=0.78)
    sidewalk_alt = mat("SidewalkAlt", "#86827b", rough=0.80)
    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    hedge_soil = mat("HedgeSoil", "#3f372e", rough=0.91)
    paint_white = mat("PaintWhite", "#e4e1d7", rough=0.60, kind="paint")
    paint_faded = mat("PaintWhiteFaded", "#bfbcb2", rough=0.68, kind="paint")
    paint_gore = mat("PaintGoreYellow", "#d8a532", rough=0.58, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    rail_white = mat("ArchRailWhite", "#ebecee", rough=0.34, metal=0.18, kind="paint")
    rail_base = mat("ArchRailBase", "#4f5256", rough=0.72, metal=0.20)
    barrel_yellow = mat("CrashBarrelYellow", "#e6b122", rough=0.45, kind="paint")
    barrel_black = mat("CrashBarrelBlack", "#25272a", rough=0.65)
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f20", rough=0.90)

    tile_clip = _rect_poly(-6000.0, -5000.0, -11000.0, -10000.0)
    apron_clip = _rect_poly(-5999.5, -5000.4, -10999.65, -10000.4)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa = max(-5999.8, min(wx0, wx1)) - OX
        xb = min(-5000.2, max(wx0, wx1)) - OX
        ya = max(-11000.0, min(wy0, wy1)) - OY
        yb = min(-10000.2, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def quad_w(wx0: float, wx1: float, wy0: float, wy1: float, z: float, m: int) -> None:
        xa = max(-5999.8, min(wx0, wx1)) - OX
        xb = min(-5000.2, max(wx0, wx1)) - OX
        ya = max(-11000.0, min(wy0, wy1)) - OY
        yb = min(-10000.2, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Subgrade ground seal strictly inside [-6000, -11000, -5000, -10000]
    box_w(-5380.0, -5002.0, -11000.0, -10150.0, -0.36, -0.008, subgrade)

    # 2. Unified Shapely 2D 4-Carriageway Road Network (`Z = 0.00 m`, exact 1:1 South seam at Y = -11000.000!)
    ys = list(WY_STATIONS)
    p_ws = _ribbon_poly(lambda wy: interp_cx(CX_WEST_SERVICE, wy), 0.5 * W_WEST_SERVICE, ys)
    p_wm = _ribbon_poly(lambda wy: interp_cx(CX_WEST_MAIN, wy), 0.5 * W_WEST_MAIN, ys)
    p_em = _ribbon_poly(lambda wy: interp_cx(CX_EAST_MAIN, wy), 0.5 * W_EAST_MAIN, ys)
    p_es = _ribbon_poly(lambda wy: interp_cx(CX_EAST_SERVICE, wy), 0.5 * W_EAST_SERVICE, ys)
    p_brt = _gap_poly(
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
        lambda wy: interp_cx(CX_EAST_MAIN, wy) - 0.5 * W_EAST_MAIN,
        ys,
    )
    # Calibrated East & West main-to-service merge/diverge throats (`四幅汇入与分流喉口`)
    p_em_throat = _gap_poly(
        lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN - 0.25,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE + 0.25,
        [-10742.0, -10638.9, -10587.4, -10566.0],
    )
    p_wm_throat = _gap_poly(
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE - 0.25,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN + 0.25,
        [-10632.0, -10612.0],
    )
    # Cross residential branch streets (`Y = -10909`, `-10730`, `-10494`, `-10360`)
    branches = []
    for wy_br in (-10909.0, -10494.0, -10360.0):
        branches.append(_rect_poly(-5365.0, interp_cx(CX_WEST_SERVICE, wy_br) - 3.0, wy_br - 4.4, wy_br + 4.4))
    for wy_ebr in (-10908.8, -10730.0, -10493.6, -10360.0):
        branches.append(_rect_poly(interp_cx(CX_EAST_SERVICE, wy_ebr) + 2.6, -5003.0, wy_ebr - 4.2, wy_ebr + 4.2))

    main_poly = unary_union([p_wm, p_em]).intersection(tile_clip)
    brt_poly = p_brt.difference(main_poly).intersection(tile_clip)
    serv_poly = unary_union([p_ws, p_es, p_em_throat, p_wm_throat, *branches]).difference(unary_union([main_poly, brt_poly])).intersection(tile_clip)
    all_road_poly = unary_union([main_poly, brt_poly, serv_poly]).intersection(tile_clip)

    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(brt_poly, -0.05, 0.0, asphalt_brt, top_mat=asphalt_brt)
    root.extrude_shapely(serv_poly, -0.05, 0.0, asphalt_service, top_mat=asphalt_service)

    # Red non-motorized warning band along East Service diverge & branch mouths
    red_serv = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.4,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE - 0.12,
        [-10566.0, -10500.0],
    ).intersection(serv_poly)
    root.extrude_shapely(red_serv, -0.02, 0.0014, asphalt_bike_red, top_mat=asphalt_bike_red)

    # 3. Sidewalks, Main-Service Dividers (`Z = 0.15 m`, exact match at Y = -11000.0!) & Subtracted `LotApron` (`0.00%` overlap!)
    wdiv_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN,
            seg_ys,
        )
        for seg_ys in ([-11000.0, -10914.5], [-10903.5, -10633.0], [-10611.0, -10534.5], [-10526.5, -10500.0], [-10488.0, -10366.0], [-10354.0, -10160.0])
    ]).difference(all_road_poly.buffer(0.03)).intersection(tile_clip)
    wdiv_soil = wdiv_curb.buffer(-0.24).intersection(apron_clip)

    cmed_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 2.10,
            seg_ys,
        )
        for seg_ys in ([-11000.0, -10915.0], [-10903.0, -10665.0])
    ]).intersection(tile_clip)
    cmed_soil = _gap_poly(
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 0.22,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 1.88,
        [-10999.6, -10915.3],
    ).intersection(apron_clip)

    ediv_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN,
            lambda wy: max(interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.85, interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE),
            seg_ys,
        )
        for seg_ys in ([-11000.0, -10914.5], [-10903.5, -10742.5], [-10566.0, -10534.5], [-10526.5, -10499.0], [-10488.0, -10366.0], [-10354.0, -10160.0])
    ]).intersection(tile_clip)
    ediv_soil = ediv_curb.buffer(-0.20).intersection(apron_clip)

    root.extrude_shapely(unary_union([wdiv_curb, cmed_curb, ediv_curb]), -0.01, 0.15, curb_granite, top_mat=curb_granite)
    soil_union = unary_union([g for g in (wdiv_soil, cmed_soil, ediv_soil) if not g.is_empty])
    if not soil_union.is_empty:
        root.extrude_shapely(soil_union, 0.0, 0.175, hedge_soil, top_mat=hedge_soil)

    sw_west = _gap_poly(
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.8,
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE,
        ys,
    ).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    sw_east = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 4.4,
        ys,
    ).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    root.extrude_shapely(sw_west, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)
    root.extrude_shapely(sw_east, -0.01, 0.15, sidewalk_alt, top_mat=sidewalk_alt)

    tactile_east = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 1.55,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 1.90,
        ys,
    ).intersection(sw_east.buffer(-0.20))
    root.extrude_shapely(tactile_east, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    # Subtracted Parcel `LotApron` (`14.67% -> 0.00%` road overlap, strictly north of Y = -10999.65!)
    raw_apron = unary_union([
        _gap_poly(
            lambda wy: -5365.0,
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.6,
            ys,
        ),
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 4.2,
            lambda wy: -5004.0,
            ys,
        ),
    ])
    clean_apron = raw_apron.difference(
        unary_union([all_road_poly.buffer(0.18), sw_west.buffer(0.04), sw_east.buffer(0.04), wdiv_curb, ediv_curb, cmed_curb])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Shared `beijing_assets.road` Wear, Crack Seals, Asphalt Patches & Manhole Covers
    nb_yaw = math.pi * 0.5 + 0.039
    road_nb = root.child((*w2l(-5161.64, -10587.4), 0.0), nb_yaw)
    worn_tracks(road_nb, -135.0, 220.0, (-3.65, 0.0, 3.65, 8.3), asphalt_wear, seed=26041)
    crack_seals(
        road_nb,
        (
            (-36.0, -2.1, 14.0, -1.8),
            (6.0, 1.4, 48.0, 1.7),
            (-18.0, 4.2, 26.0, 3.9),
            (28.0, -3.4, 72.0, -3.1),
        ),
        tar_seam,
        seed=26042,
    )
    for _ in range(28):
        wy_p = rng.uniform(-10720.0, -10360.0)
        wx_p = interp_cx(CX_EAST_MAIN, wy_p) + rng.uniform(-4.8, 8.5)
        pw, pl = rng.uniform(1.1, 2.4), rng.uniform(2.8, 8.2)
        box_w(wx_p - 0.5 * pw, wx_p + 0.5 * pw, wy_p - 0.5 * pl, wy_p + 0.5 * pl, 0.0, 0.0012, asphalt_patch)

    for wx_m, wy_m in ((-5160.2, -10574.0), (-5157.8, -10561.5), (-5165.4, -10552.0), (-5153.2, -10578.0)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # 5. Calibrated 4-Carriageway Lane Markings, Merge/Diverge Tapers, Crash Barrels & Pedestrian Zebra Crosswalks (`过街线`!)
    crosswalk_ys = (-10624.5, -10530.5)
    for k_seg in range(92):
        wy_a = -10996.0 + k_seg * 9.0
        wy_b = wy_a + 3.8
        if wy_b > -10164.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if any(abs(ym - cy) < 5.5 for cy in crosswalk_ys):
            continue
        em_c = interp_cx(CX_EAST_MAIN, ym)
        wm_c = interp_cx(CX_WEST_MAIN, ym)
        for off in (-1.83, 1.83):
            quad_w(em_c + off - 0.075, em_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
            quad_w(wm_c + off - 0.075, wm_c + off + 0.075, wy_a, wy_b, 0.0034, paint_faded)
        # Dedicated BRT lane amber-yellow outer dashed markings south & north of island station
        if ym < -10628.0 or ym > -10524.0:
            quad_w(em_c - 6.10, em_c - 5.94, wy_a, wy_b, 0.0034, paint_gore)
            quad_w(wm_c + 5.94, wm_c + 6.10, wy_a, wy_b, 0.0034, paint_gore)

    for k_ed in range(41):
        wy0 = -10998.0 + k_ed * 20.3
        wy1 = min(-10164.0, wy0 + 20.3)
        ym = 0.5 * (wy0 + wy1)
        if any(abs(ym - cy) < 5.5 for cy in crosswalk_ys):
            continue
        em_c = interp_cx(CX_EAST_MAIN, ym)
        es_c = interp_cx(CX_EAST_SERVICE, ym)
        quad_w(em_c - 5.38, em_c - 5.23, wy0, wy1, 0.0034, paint_white)
        if ym > -10564.0 or ym < -10744.0:
            quad_w(em_c + 5.23, em_c + 5.38, wy0, wy1, 0.0034, paint_white)
            quad_w(es_c + 0.30, es_c + 0.43, wy0 + 1.0, wy1 - 1.0, 0.0034, paint_faded)

    # Pedestrian Zebra Crosswalks (`过街线`) & Stop Lines at BRT North Portal / Overpass Stair (`Y = -10530.5`) & South Portal (`Y = -10624.5`)!
    for wy_cw, is_north in ((-10530.5, True), (-10624.5, False)):
        em_c = interp_cx(CX_EAST_MAIN, wy_cw)
        es_c = interp_cx(CX_EAST_SERVICE, wy_cw)
        wm_c = interp_cx(CX_WEST_MAIN, wy_cw)
        ws_c = interp_cx(CX_WEST_SERVICE, wy_cw)
        # Stop lines for NB (south of crosswalk) & SB (north of crosswalk)
        quad_w(em_c - 5.30, em_c + 5.30, wy_cw - 3.60, wy_cw - 3.15, 0.0036, paint_white)
        quad_w(es_c - 2.80, es_c + 2.80, wy_cw - 3.60, wy_cw - 3.15, 0.0036, paint_white)
        quad_w(wm_c - 5.30, wm_c + 5.30, wy_cw + 3.15, wy_cw + 3.60, 0.0036, paint_white)
        # E-W zebra stripes across East Main, East Service, BRT throat, West Main & West Service
        x_min = ws_c - 3.10
        x_max = es_c + 2.75
        xz = x_min
        while xz + 0.52 <= x_max:
            # Skip median island footprints at north crosswalk
            if not (is_north and -5175.0 <= xz <= -5169.5):
                quad_w(xz, xz + 0.50, wy_cw - 1.85, wy_cw + 1.85, 0.0036, paint_white)
            xz += 1.04

    # Calibrated 4-Carriageway Diverge V-Gore (`Y in [-10583.5, -10566.2]`, `S16_axis` right!) & South Merge V-Gore (`Y in [-10742.0, -10726.0]`)
    gore_tip_y, gore_base_y = -10583.5, -10566.2
    x_in0 = interp_cx(CX_EAST_MAIN, gore_tip_y) + 5.35
    x_in1 = interp_cx(CX_EAST_MAIN, gore_base_y) + 5.45
    x_out1 = interp_cx(CX_EAST_SERVICE, gore_base_y) - 2.95
    root.prism([w2l(x_in0, gore_tip_y), w2l(x_in0 + 0.16, gore_tip_y), w2l(x_in1 + 0.16, gore_base_y), w2l(x_in1, gore_base_y)], 0.0, 0.0036, paint_white)
    root.prism([w2l(x_in0, gore_tip_y), w2l(x_in0 + 0.16, gore_tip_y), w2l(x_out1, gore_base_y), w2l(x_out1 - 0.16, gore_base_y)], 0.0, 0.0036, paint_white)
    for kv in range(4):
        yv = gore_tip_y + 3.8 + kv * 3.2
        u = (yv - gore_tip_y) / (gore_base_y - gore_tip_y)
        xa_v = x_in0 + u * (x_in1 - x_in0) + 0.18
        xb_v = x_in0 + u * (x_out1 - x_in0) - 0.18
        if xb_v > xa_v + 0.25:
            quad_w(xa_v, xb_v, yv, yv + 0.22, 0.0036, paint_white)
    # Dashed diverge guide line leading vehicles smoothly from main outer lane into East Service road
    for kd in range(5):
        yd = -10608.0 + kd * 5.0
        xd = interp_cx(CX_EAST_MAIN, yd) + 5.32
        quad_w(xd - 0.07, xd + 0.07, yd, yd + 2.4, 0.0035, paint_white)

    # South 4-carriageway merge gore (`Y in [-10742.0, -10726.0]`)
    m_base_y, m_tip_y = -10742.0, -10726.5
    xm_in0 = interp_cx(CX_EAST_MAIN, m_base_y) + 5.40
    xm_out0 = interp_cx(CX_EAST_SERVICE, m_base_y) - 2.95
    xm_tip = interp_cx(CX_EAST_MAIN, m_tip_y) + 5.35
    root.prism([w2l(xm_in0, m_base_y), w2l(xm_in0 + 0.16, m_base_y), w2l(xm_tip + 0.16, m_tip_y), w2l(xm_tip, m_tip_y)], 0.0, 0.0036, paint_white)
    root.prism([w2l(xm_out0, m_base_y), w2l(xm_out0 + 0.16, m_base_y), w2l(xm_tip + 0.16, m_tip_y), w2l(xm_tip, m_tip_y)], 0.0, 0.0036, paint_white)

    # Yellow crash-attenuator barrels (`黄色防撞桶`) at East diverge nose `(-5156.55, -10566.6)` AND BRT island south nose `(-5173.95, -10617.2)`
    for wx_b, wy_b, rad_b in ((-5156.55, -10566.6, 0.43), (-5173.95, -10617.2, 0.38)):
        bx_l, by_l = w2l(wx_b, wy_b)
        for ring_i in range(4):
            z_r0 = ring_i * 0.23
            root.cylinder((bx_l, by_l, z_r0), (bx_l, by_l, z_r0 + 0.21), rad_b, barrel_yellow, segments=14)
            root.cylinder((bx_l, by_l, z_r0 + 0.21), (bx_l, by_l, z_r0 + 0.23), rad_b - 0.03, barrel_black, segments=14)
        root.cylinder((bx_l, by_l, 0.42), (bx_l, by_l, 0.56), rad_b + 0.006, paint_gore, segments=14)

    # 6. White Round-Arch Median Guardrail (`白色圆拱护栏`) separating NB Main & BRT lane — pausing cleanly at the two crosswalks!
    panel_len = 3.00
    n_panels = int((-10385.0 - (-10655.0)) / panel_len)
    for p_idx in range(n_panels):
        wy0 = -10655.0 + p_idx * panel_len
        wy1 = wy0 + panel_len
        ym_p = 0.5 * (wy0 + wy1)
        if any(abs(ym_p - cy) < 3.4 for cy in crosswalk_ys):
            continue  # Open pedestrian crosswalk refuge gap!
        wx0 = interp_cx(CX_EAST_MAIN, wy0) - 5.56
        wx1 = interp_cx(CX_EAST_MAIN, wy1) - 5.56
        p0x, p0y = w2l(wx0, wy0)
        p1x, p1y = w2l(wx1, wy1)
        root.box((p0x, p0y, 0.045), (0.34, 0.22, 0.09), rail_base)
        root.cylinder((p0x, p0y, 0.09), (p0x, p0y, 1.06), 0.036, rail_white, segments=8)
        if p_idx % 2 == 0:
            root.box((p0x + 0.14, p0y, 0.36), (0.07, 0.09, 0.68), rail_white)
            root.box((p0x + 0.145, p0y, 0.58), (0.074, 0.094, 0.10), paint_gore)
        root.beam((p0x, p0y, 0.18), (p1x, p1y, 0.18), 0.045, 0.045, rail_white)
        root.beam((p0x, p0y, 0.98), (p1x, p1y, 0.98), 0.050, 0.050, rail_white)
        n_hoops = 7
        for h_i in range(n_hoops):
            t_a = (h_i + 0.18) / n_hoops
            t_b = (h_i + 0.82) / n_hoops
            tm = 0.5 * (t_a + t_b)
            ax, ay = p0x + t_a * (p1x - p0x), p0y + t_a * (p1y - p0y)
            bx, by = p0x + t_b * (p1x - p0x), p0y + t_b * (p1y - p0y)
            mx, my = p0x + tm * (p1x - p0x), p0y + tm * (p1y - p0y)
            if wy0 >= -10618.0 and wy1 <= -10515.0:
                root.cylinder((ax, ay, 0.18), (ax, ay, 0.88), 0.015, rail_white, segments=6)
                root.cylinder((bx, by, 0.18), (bx, by, 0.88), 0.015, rail_white, segments=6)
                root.cylinder((ax, ay, 0.88), (mx, my, 0.95), 0.015, rail_white, segments=6)
                root.cylinder((mx, my, 0.95), (bx, by, 0.88), 0.015, rail_white, segments=6)
            else:
                root.box((mx, my, 0.56), (0.026, 0.24, 0.74), rail_white)
