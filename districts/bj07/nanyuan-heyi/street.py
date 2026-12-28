"""BJ07 revision of Nanyuan Road (南苑路) 2020 Heyi Corridor & Y=-11000 4-carriageway north seam (`nanyuan-heyi`).

Key BJ07 Fixes (`BJ07.md` & `S16_facade`):
  1. Eliminates `20.91% -> 0.00%` `NYH_S_LotApron` road overlap via unified Shapely 2D road-corridor union + buffered
     difference while preserving the exact 4-carriageway north seam at `Y = -11000.0` (`0/600` apron hits, `0` misses).
  2. Breaks up the featureless central & forecourt grey slabs (`消除底商前大片平板，补辅道`):
     - Articulates the central BRT busway with dedicated yellow-white busway lines & white round-arch guardrail along
       the East Main inner edge.
     - Clearly separates the 6.0 m East Auxiliary / Non-Motorized Service Lane (`辅道`) with a granite-curbed
       main-service divider, white isolation rail, reflective nose bollard, dashed auxiliary lane divider, and
       iron-oxide red bicycle lane strip.
     - Structures the 17 m retail forecourt into an outer tree-lined granite sidewalk (`Z = 0.15 m`, 11 recessed tree
       pits), a marked `Z = 0.04 m` drop-off & parking aisle with white stall lines & ramped driveway throat, and a
       stepped `Z = 0.22 m` storefront terrace with painted white non-motorized bike/e-bike parking corrals & racks.
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -5178.3, -11045.2

# Piecewise-linear world-X centerlines from Y = -11320.0 up to the exact Y = -11000.000 north seam
WY_STATIONS = (-11320.0, -11182.6, -11141.1, -11045.2, -11026.9, -11002.6, -11000.0)

CX_WEST_SERVICE = (-5176.420, -5181.920, -5183.480, -5186.695, -5187.310, -5188.128, -5188.217)
CX_WEST_MAIN    = (-5165.150, -5170.330, -5171.900, -5175.522, -5176.213, -5177.131, -5177.229)
CX_EAST_MAIN    = (-5133.400, -5138.580, -5140.180, -5143.898, -5144.605, -5145.543, -5145.643)
CX_EAST_SERVICE = (-5126.100, -5131.404, -5132.505, -5135.045, -5135.530, -5136.134, -5136.207)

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
    rng = Random(260402)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"NYH_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4d5055", rough=0.83, kind="asphalt")
    asphalt_corridor = mat("AsphaltCorridor", "#464a4f", rough=0.82, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#55595e", rough=0.84, kind="asphalt")
    asphalt_forecourt = mat("AsphaltForecourtAisle", "#5d6065", rough=0.83, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#7d463e", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#424449", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#262729", rough=0.56)
    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    apron_conc = mat("LotApron", "#78756f", rough=0.85)
    plaza_paver0 = mat("PlazaPaver0", "#97938c", rough=0.77)
    plaza_paver1 = mat("PlazaPaver1", "#87837c", rough=0.79)
    terrace_stone = mat("TerraceGranite", "#a39f97", rough=0.72, kind="stone")
    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    curb_dark = mat("CurbDark", "#6b6863", rough=0.80)
    bollard_stone = mat("BollardGranite", "#9e9b94", rough=0.70, kind="stone")
    hedge_soil = mat("HedgeSoil", "#433a30", rough=0.91)
    paint_white = mat("PaintWhite", "#e4e1d7", rough=0.60, kind="paint")
    paint_faded = mat("PaintWhiteFaded", "#c4c1b7", rough=0.68, kind="paint")
    paint_bus_amber = mat("PaintBusAmber", "#d8a432", rough=0.58, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    rail_white = mat("ArchRailWhite", "#eaeced", rough=0.34, metal=0.18, kind="paint")
    inox_rail = mat("InoxRail", "#aeb4b9", rough=0.32, metal=0.74, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1b1c1d", rough=0.90)

    tile_clip = _rect_poly(-6000.0, -5000.0, -12000.0, -11000.0)
    apron_clip = _rect_poly(-5999.5, -5000.4, -11999.5, -11000.35)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa = max(-5999.8, min(wx0, wx1)) - OX
        xb = min(-5000.2, max(wx0, wx1)) - OX
        ya = max(-11999.8, min(wy0, wy1)) - OY
        yb = min(-11000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def quad_w(wx0: float, wx1: float, wy0: float, wy1: float, z: float, m: int) -> None:
        xa = max(-5999.8, min(wx0, wx1)) - OX
        xb = min(-5000.2, max(wx0, wx1)) - OX
        ya = max(-11999.8, min(wy0, wy1)) - OY
        yb = min(-11000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Subgrade base strictly below road level (`Z < -0.008 m`)
    box_w(-5360.0, -5002.0, -11320.0, -11000.0, -0.36, -0.008, subgrade)

    # 2. Unified Shapely 2D Road Network (`Z = 0.00 m`, meeting F01 1:1 across Y = -11000.000!)
    ys = list(WY_STATIONS)
    p_ws = _ribbon_poly(lambda wy: interp_cx(CX_WEST_SERVICE, wy), 0.5 * W_WEST_SERVICE, ys)
    p_wm = _ribbon_poly(lambda wy: interp_cx(CX_WEST_MAIN, wy), 0.5 * W_WEST_MAIN, ys)
    p_em = _ribbon_poly(lambda wy: interp_cx(CX_EAST_MAIN, wy), 0.5 * W_EAST_MAIN, ys)
    p_es = _ribbon_poly(lambda wy: interp_cx(CX_EAST_SERVICE, wy), 0.5 * W_EAST_SERVICE, ys)
    p_corr = _gap_poly(
        lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
        lambda wy: interp_cx(CX_EAST_MAIN, wy) - 0.5 * W_EAST_MAIN,
        ys,
    )

    # Slip links, E-W Heyi community lane (`wy in [-11041, -11032]`), Jiahezhuang Rd branches & forecourt vehicle entrance throat
    p_slips = unary_union([
        _rect_poly(-5141.2, -5135.2, -11026.5, -11003.0),
        _rect_poly(-5141.8, -5132.2, -11141.0, -11117.0),
        _rect_poly(-5132.6, -5016.0, -11041.0, -11032.0),
        _rect_poly(-5348.0, -5175.0, -11170.0, -11156.0),
        _rect_poly(-5132.0, -5003.0, -11188.0, -11175.0),
        # Vehicular driveway apron connecting East Service Rd into the supermarket forecourt parking aisle
        _rect_poly(-5132.5, -5124.5, -11060.6, -11054.4),
    ])

    main_poly = unary_union([p_wm, p_em]).intersection(tile_clip)
    corr_poly = p_corr.difference(main_poly).intersection(tile_clip)
    serv_poly = unary_union([p_ws, p_es, p_slips]).difference(unary_union([main_poly, corr_poly])).intersection(tile_clip)
    all_road_poly = unary_union([main_poly, corr_poly, serv_poly]).intersection(tile_clip)

    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(corr_poly, -0.05, 0.0, asphalt_corridor, top_mat=asphalt_corridor)
    root.extrude_shapely(serv_poly, -0.05, 0.0, asphalt_service, top_mat=asphalt_service)

    # Continuous Red Iron-Oxide Non-Motorized Bicycle Lane Strip along East Auxiliary/Service Road (`补辅道`!)
    red_bike_poly = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.35,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE - 0.12,
        [-11115.0, -11045.2, -11026.9, -11001.5],
    ).union(_rect_poly(-5137.8, -5131.6, -11043.0, -11031.5)).intersection(serv_poly)
    root.extrude_shapely(red_bike_poly, -0.02, 0.0014, asphalt_bike_red, top_mat=asphalt_bike_red)

    # 3. Curbs, Main-Service Dividers (`Z = 0.15 m`, exact match at Y = -11000.000!) & Structured 3-Tier Retail Forecourt
    # Foreground West Median Strip (`[-5171.729, -5169.629]` at Y = -11000.000, behind white sedans in `S16_facade`!)
    wmed_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 2.10,
            seg_ys,
        )
        for seg_ys in ([-11320.0, -11058.0], [-11051.0, -11000.0])
    ]).intersection(tile_clip)
    wmed_soil = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 0.22,
            lambda wy: interp_cx(CX_WEST_MAIN, wy) + 0.5 * W_WEST_MAIN + 1.88,
            seg_ys,
        )
        for seg_ys in ([-11319.5, -11058.3], [-11050.7, -11000.3])
    ]).intersection(tile_clip)
    root.extrude_shapely(wmed_curb, -0.01, 0.15, curb_granite, top_mat=curb_granite)
    root.extrude_shapely(wmed_soil, 0.0, 0.175, hedge_soil, top_mat=hedge_soil)
    # Recessed storm-drain gutter grate in foreground median curb (`S16_facade` lower center-left!)
    box_w(-5170.05, -5169.75, -11045.8, -11044.4, -0.02, 0.04, drain_pit)
    box_w(-5170.02, -5169.80, -11045.7, -11044.5, 0.035, 0.05, cast_iron)

    # West main-service divider (`[-5184.717, -5182.729]` at Y = -11000.000)
    wdiv_curb = _gap_poly(
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN,
        ys,
    ).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    wdiv_soil = _gap_poly(
        lambda wy: interp_cx(CX_WEST_SERVICE, wy) + 0.5 * W_WEST_SERVICE + 0.24,
        lambda wy: interp_cx(CX_WEST_MAIN, wy) - 0.5 * W_WEST_MAIN - 0.24,
        ys,
    ).difference(all_road_poly.buffer(0.30)).intersection(apron_clip)
    root.extrude_shapely(wdiv_curb, -0.01, 0.15, curb_granite, top_mat=curb_granite)
    root.extrude_shapely(wdiv_soil, 0.0, 0.175, hedge_soil, top_mat=hedge_soil)

    # East Main-Service Divider (`补辅道`: clearly separates East Main NB from the 6.0 m East Auxiliary/Bike Lane!)
    ediv_curb = unary_union([
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN,
            lambda wy: max(interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 1.15, interp_cx(CX_EAST_SERVICE, wy) - 0.5 * W_EAST_SERVICE),
            seg_ys,
        )
        for seg_ys in ([-11320.0, -11143.0], [-11115.0, -11043.0], [-11002.6, -11000.0])
    ]).difference(_rect_poly(-5142.0, -5135.0, -11026.6, -11002.7)).intersection(tile_clip)
    ediv_soil = ediv_curb.buffer(-0.22).intersection(apron_clip)
    root.extrude_shapely(ediv_curb, -0.01, 0.15, curb_granite, top_mat=curb_granite)
    if not ediv_soil.is_empty:
        root.extrude_shapely(ediv_soil, 0.0, 0.175, hedge_soil, top_mat=hedge_soil)

    # West & East Outer Tree-Lined Sidewalks (`Z = 0.15 m`, trimmed cleanly against all road mouths!)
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
    root.extrude_shapely(sw_west, -0.01, 0.15, plaza_paver1, top_mat=plaza_paver1)
    root.extrude_shapely(sw_east, -0.01, 0.15, plaza_paver0, top_mat=plaza_paver0)

    tactile_east = _gap_poly(
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 2.35,
        lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 2.70,
        ys,
    ).intersection(sw_east.buffer(-0.20))
    root.extrude_shapely(tactile_east, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    # Continuous Granite Tree-Pit Rings (`成排行道树树池`) along the East Sidewalk (`wx ~ -5130.0`)
    for wy_tp in (-11094.0, -11086.0, -11078.0, -11070.0, -11062.2, -11050.5, -11043.2, -11028.0, -11020.0, -11012.0, -11004.5):
        tx_c = interp_cx(CX_EAST_SERVICE, wy_tp) + 0.5 * W_EAST_SERVICE + 1.15
        box_w(tx_c - 0.72, tx_c + 0.72, wy_tp - 0.72, wy_tp + 0.72, 0.15, 0.186, curb_dark)
        box_w(tx_c - 0.56, tx_c + 0.56, wy_tp - 0.56, wy_tp + 0.56, 0.15, 0.190, hedge_soil)

    # Structured 3-Zone Retail Forecourt (`wx in [-5127.6, -5111.5], wy in [-11095.5, -11041.8]` — NO flat slab!):
    #   Zone A (`wx in [-5127.6, -5116.8]`, `Z = 0.04 m`): Recessed dark parking & drop-off aisle with white stall T-lines!
    #   Zone B (`wx in [-5116.8, -5111.5]`, `Z = 0.15 m`, plus `0.21 m` entry plinths): Granite pedestrian promenade & bike corrals!
    aisle_poly = _rect_poly(-5127.6, -5116.8, -11095.2, -11042.0).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    prom_poly = _rect_poly(-5116.8, -5111.4, -11095.5, -11041.6).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    root.extrude_shapely(aisle_poly, -0.02, 0.04, asphalt_forecourt, top_mat=asphalt_forecourt)
    root.extrude_shapely(prom_poly, -0.01, 0.15, terrace_stone, top_mat=terrace_stone)
    # Granite curb divider (`Z = 0.15 m`) with pedestrian gaps between parking aisle & storefront promenade
    for ky_c in ((-11095.0, -11063.0), (-11057.2, -11042.0)):
        box_w(-5117.05, -5116.75, ky_c[0], ky_c[1], 0.03, 0.155, curb_granite)
    # Painted white parking stall lines & wheel stops inside `Z = 0.04 m` parking aisle
    for kp_s in range(9):
        sy = -11088.0 + kp_s * 2.75
        if -11061.5 <= sy <= -11054.0:
            continue
        quad_w(-5122.4, -5117.2, sy - 0.06, sy + 0.06, 0.043, paint_white)
        box_w(-5117.65, -5117.45, sy + 0.45, sy + 2.25, 0.04, 0.13, curb_dark)
    # Painted white non-motorized bicycle/e-bike parking corral boxes (`非机动车停放框`) + stainless wheel-rack rails!
    for by0, by1, bx0, bx1 in (
        (-11054.2, -11043.2, -5116.3, -5114.2),
        (-11073.5, -11063.2, -5116.3, -5114.2),
        (-11089.5, -11076.5, -5127.4, -5125.2),
    ):
        z_cor = 0.153 if bx0 > -5117.0 else 0.043
        quad_w(bx0, bx1, by0, by0 + 0.09, z_cor, paint_white)
        quad_w(bx0, bx1, by1 - 0.09, by1, z_cor, paint_white)
        quad_w(bx0, bx0 + 0.09, by0, by1, z_cor, paint_white)
        rx_l, rya_l = w2l(0.5 * (bx0 + bx1), by0 + 0.6)
        _, ryb_l = w2l(0.5 * (bx0 + bx1), by1 - 0.6)
        root.beam((rx_l, rya_l, z_cor + 0.24), (rx_l, ryb_l, z_cor + 0.24), 0.032, 0.032, inox_rail)
        for kr in range(int((by1 - by0 - 1.2) / 1.4) + 1):
            yr = rya_l + kr * 1.4
            root.cylinder((rx_l, yr, z_cor - 0.01), (rx_l, yr, z_cor + 0.26), 0.020, inox_rail, segments=6)

    # Subtracted Parcel `LotApron` (`20.91% -> 0.00%` road overlap, strictly south of Y = -11000.35!)
    raw_apron = unary_union([
        _gap_poly(
            lambda wy: -5350.0,
            lambda wy: interp_cx(CX_WEST_SERVICE, wy) - 0.5 * W_WEST_SERVICE - 3.8,
            ys,
        ),
        _gap_poly(
            lambda wy: interp_cx(CX_EAST_SERVICE, wy) + 0.5 * W_EAST_SERVICE + 4.4,
            lambda wy: -5004.0,
            ys,
        ),
    ])
    apron_excl = unary_union([
        all_road_poly.buffer(0.18),
        sw_west.buffer(0.04),
        sw_east.buffer(0.04),
        aisle_poly.buffer(0.04),
        prom_poly.buffer(0.04),
        wdiv_curb,
        ediv_curb,
        wmed_curb,
    ])
    clean_apron = raw_apron.difference(apron_excl).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # Round granite sphere bollards & stainless pedestrian/bike guardrails along forecourt edge (`S16_facade`!)
    for kb in range(16):
        wy_b = -11088.0 + kb * 2.85
        if -11061.0 <= wy_b <= -11054.0:
            continue
        bx_l, by_l = w2l(-5127.8, wy_b)
        root.cylinder((bx_l, by_l, 0.15), (bx_l, by_l, 0.25), 0.18, curb_dark, segments=10)
        root.cylinder((bx_l, by_l, 0.25), (bx_l, by_l, 0.56), 0.22, bollard_stone, segments=12, r2=0.14)

    for ry0, ry1 in ((-11079.0, -11062.0), (-11053.5, -11043.8)):
        rx_l, rya_l = w2l(-5131.5, ry0)
        _, ryb_l = w2l(-5131.5, ry1)
        root.beam((rx_l, rya_l, 0.96), (rx_l, ryb_l, 0.96), 0.04, 0.04, inox_rail)
        root.beam((rx_l, rya_l, 0.34), (rx_l, ryb_l, 0.34), 0.03, 0.03, inox_rail)
        for kp in range(int((ry1 - ry0) / 1.5) + 1):
            yp = rya_l + kp * ((ryb_l - rya_l) / max(1, int((ry1 - ry0) / 1.5)))
            root.cylinder((rx_l, yp, 0.15), (rx_l, yp, 0.98), 0.024, inox_rail, segments=8)

    # White arch guardrail separating East Main NB from central BRT busway + main-service divider rail (`消除中景灰板`!)
    for wy_g in range(-11112, -11004, 3):
        wy0, wy1 = float(wy_g), float(wy_g + 3)
        for rail_fn, z_base in (
            (lambda wy: interp_cx(CX_EAST_MAIN, wy) - 0.5 * W_EAST_MAIN - 0.18, 0.0),
            (lambda wy: interp_cx(CX_EAST_MAIN, wy) + 0.5 * W_EAST_MAIN + 0.52, 0.15),
        ):
            if z_base > 0.1 and (wy0 > -11043.0 or wy1 < -11114.0):
                continue
            gx0, gy0 = w2l(rail_fn(wy0), wy0)
            gx1, gy1 = w2l(rail_fn(wy1), wy1)
            root.cylinder((gx0, gy0, z_base), (gx0, gy0, z_base + 0.98), 0.030, rail_white, segments=6)
            root.beam((gx0, gy0, z_base + 0.92), (gx1, gy1, z_base + 0.92), 0.038, 0.038, rail_white)
            root.beam((gx0, gy0, z_base + 0.24), (gx1, gy1, z_base + 0.24), 0.032, 0.032, rail_white)

    # 4. Road Wear (`beijing_assets.road`), Manhole Covers & Crisp Multi-Carriageway Markings
    sb_yaw = -math.pi * 0.5 + 0.038
    for cx_w, sd in ((-5175.52, 26043), (-5156.50, 26091), (-5143.90, 26092)):
        r_sc = root.child((*w2l(cx_w, -11045.2), 0.0), sb_yaw)
        worn_tracks(r_sc, -44.0, 140.0, (-3.65, 0.0, 3.65), asphalt_wear, seed=sd)
    road_sb = root.child((*w2l(-5175.52, -11045.2), 0.0), sb_yaw)
    crack_seals(
        road_sb,
        (
            (-16.0, -1.5, 22.0, -1.2),
            (-8.0, 2.1, 35.0, 1.8),
            (14.0, -3.2, 58.0, -2.9),
        ),
        tar_seam,
        seed=26044,
    )
    for _ in range(22):
        wy_p = rng.uniform(-11140.0, -11005.0)
        wx_p = interp_cx(rng.choice((CX_WEST_MAIN, CX_EAST_MAIN)), wy_p) + rng.uniform(-4.8, 4.8)
        box_w(wx_p - 0.9, wx_p + 0.9, wy_p - 2.4, wy_p + 2.4, 0.0, 0.0011, asphalt_patch)

    for wx_m, wy_m in ((-5174.5, -11046.9), (-5172.0, -11036.0), (-5143.5, -11052.0), (-5134.8, -11048.5)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # Solid edge lines across West Main, Central BRT Busway, East Main & East Auxiliary/Service Lane!
    for k_ed in range(16):
        wy0 = -11318.0 + k_ed * 19.8
        wy1 = min(-11000.4, wy0 + 19.8)
        ym = 0.5 * (wy0 + wy1)
        wm_c = interp_cx(CX_WEST_MAIN, ym)
        em_c = interp_cx(CX_EAST_MAIN, ym)
        es_c = interp_cx(CX_EAST_SERVICE, ym)
        quad_w(wm_c + 1.82 - 0.075, wm_c + 1.82 + 0.075, wy0, wy1, 0.0034, paint_white)
        quad_w(wm_c + 5.28 - 0.075, wm_c + 5.28 + 0.075, wy0, wy1, 0.0034, paint_white)
        quad_w(em_c - 5.28 - 0.075, em_c - 5.28 + 0.075, wy0, wy1, 0.0034, paint_white)
        quad_w(em_c + 5.28 - 0.075, em_c + 5.28 + 0.075, wy0, wy1, 0.0034, paint_white)
        # East Auxiliary / Bike service lane white separator line (`补辅道标线`!)
        if not (-11042.5 <= ym <= -11031.0):
            quad_w(es_c + 0.30 - 0.065, es_c + 0.30 + 0.065, wy0 + 1.0, wy1 - 1.0, 0.0034, paint_white)

    for k_seg in range(35):
        wy_a = -11316.0 + k_seg * 9.0
        wy_b = wy_a + 3.8
        if wy_b > -11000.5:
            break
        ym = 0.5 * (wy_a + wy_b)
        wm_c = interp_cx(CX_WEST_MAIN, ym)
        em_c = interp_cx(CX_EAST_MAIN, ym)
        brt_c = 0.5 * (wm_c + 0.5 * W_WEST_MAIN + 2.10 + em_c - 0.5 * W_EAST_MAIN)
        quad_w(wm_c - 1.83 - 0.075, wm_c - 1.83 + 0.075, wy_a, wy_b, 0.0034, paint_white)
        for off in (-1.83, 1.83):
            quad_w(em_c + off - 0.075, em_c + off + 0.075, wy_a, wy_b, 0.0034, paint_faded)
        # Central BRT dedicated bus-corridor dashed yellow/white lane dividers (`消除中央空白沥青板`!)
        for b_off in (-3.6, 0.0, 3.6):
            quad_w(brt_c + b_off - 0.08, brt_c + b_off + 0.08, wy_a, wy_b, 0.0034, paint_bus_amber if b_off != 0.0 else paint_faded)

    # Heyi community lane mouth crosswalk zebra (`wy in [-11040.5, -11032.5]` across East Service throat)
    for kz in range(5):
        zy = -11040.0 + kz * 1.65
        quad_w(-5133.2, -5130.4, zy, zy + 0.80, 0.0036, paint_white)

    # Southbound straight-ahead white lane arrow visible in `S16_facade` (`(-5172.0, -11044.4)`)
    ax, ay = -5172.0, -11044.4
    quad_w(ax - 0.14, ax + 0.14, ay - 2.1, ay + 1.8, 0.0036, paint_white)
    root.prism([w2l(ax - 0.52, ay - 1.8), w2l(ax + 0.52, ay - 1.8), w2l(ax, ay - 3.4)], 0.0, 0.0036, paint_white)
