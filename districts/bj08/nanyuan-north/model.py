"""BJ08 New Cell F06 `nanyuan-north` (`[-6, -10]`, World ENU meters `[-6000, -10000, -5000, -9000]`, origin=(0,0,0)).

Implements the five required BJ08 entrypoints:
  - `build_road(ir, root)`
  - `build_blocks(ir, root)`
  - `build_greenery(ir, root)`
  - `build_traffic(ir, root)`
  - `build_context(ir, root)`

Spatial & Topological Fidelity (`docs/parallel/BJ08.md` & `configs/beijing_bj08.json`):
  1. Connects 1:1 at `Y = -10000.0` (`a="F01", b="F06"`) across all four carriageways (extended 15 m south before
     clipping to `Y >= -10000.0` so oblique curb offsets `± width / (2 * |cos(bearing)|)` match `F01` to < 1 mm):
       - `ny-w-aux`  (`w241796385`, oneway SB): `X = -5226.331`, `bearing = 177.84 deg`, `width = 7.0 m`
       - `ny-w-main` (`w241796384`, oneway SB): `X = -5214.996`, `bearing = 177.84 deg`, `width = 11.0 m`
       - `ny-e-main` (`w1066694618 -> w1302654954`, oneway NB): `X = -5184.319`, `bearing = 357.78 deg`, `width = 11.0 m`
       - `ny-e-aux`  (`w886109586 -> w886109587`, oneway NB): `X = -5174.800`, `bearing = 358.24 deg`, `width = 6.0 m`
  2. Verifies and models the key OSM corridor transitions northward (~490 m in-tile to `Y = -9510`):
       - `Y ≈ -9849`: `久敬庄路` (`w1302654955 / w1302654956 / w1316305893`) junction where `w1066694618` hands off
         to `w1302654954` and `w886109586` hands off to `w886109587`.
       - `Y ≈ -9812..-9796`: `通久路` (`w1029540326` EB & `w152637089` WB) dual-carriageway signalized arterial crossing.
       - `Y = -9699.25 -> -9677.44`: `w1302654953` northbound main-to-auxiliary `trunk_link` slip diverge (`Route_03`!).
       - `Y ≈ -9560..-9526`: Northern at-grade split (`远端分流`: `w47609813` WNW branch, `w1066681102` E link, west
         main/aux convergence at `(-5240.16, -9526.22)`, and surface continuation `w1066681101 / w241796386 / w886109588`
         to `Y = -9505`), strictly staying at ground level `Z = 0.00 m` without crossing into unverified elevated layers.
  3. Models `国际电商大厦` (`OSM w1025443574`) on its exact 16-vertex OSM world footprint (`[-5552.34..-5359.55,
     -9605.85..-9481.12]`, ZERO translation toward Nanyuan Rd!) while lining Nanyuan Rd with realistic East & West
     commercial/residential street walls, 4 clear `storefront.display` bays, continuous tree rows, and seam-safe traffic.
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import LineString, Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.storefront import display as storefront_display
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian

# Tile bounds in World ENU meters (`origin = (0, 0, 0)`)
X_MIN, Y_MIN, X_MAX, Y_MAX = -6000.0, -10000.0, -5000.0, -9000.0

# Corridor Y stations from Y = -10000.0 south seam to Y = -9505.0 northern split continuation
WY_N = (
    -10000.0, -9940.0, -9848.93, -9812.0, -9796.5,
    -9699.25, -9677.44, -9570.0, -9543.0, -9527.0, -9505.0,
)

# West Auxiliary (`w241796385`, oneway SB, width 7.0 m; converges with West Main at Y = -9526.22)
CX_WA = (
    -5226.331, -5228.595, -5232.016, -5233.373, -5233.988,
    -5237.650, -5238.480, -5242.560, -5243.500, -5240.350, -5241.550,
)
# West Main (`w241796384 -> w241796386`, oneway SB, width 11.0 m)
CX_WM = (
    -5214.996, -5217.260, -5220.702, -5222.691, -5223.571,
    -5228.940, -5230.140, -5236.020, -5237.634, -5240.162, -5240.760,
)
# East Main (`w1066694618 -> w1302654954 -> w1066681101`, oneway NB, width 11.0 m)
CX_EM = (
    -5184.319, -5186.642, -5190.167, -5191.636, -5192.217,
    -5195.957, -5196.800, -5200.960, -5202.000, -5202.583, -5203.440,
)
# East Auxiliary (`w886109586 -> w886109587 -> w886109588`, oneway NB, width 6.0 m, keeping ~1.0 m curbed divider)
CX_EA = (
    -5174.800, -5177.120, -5180.650, -5182.120, -5182.700,
    -5186.440, -5187.280, -5191.440, -5192.480, -5193.080, -5193.940,
)

W_WA, W_WM, W_EM, W_EA = 7.00, 11.00, 11.00, 6.00

SEAM_BEARINGS = {"wa": 177.84, "wm": 177.84, "em": 357.78, "ea": 358.24}

# Exact 16-vertex OSM polygon for `国际电商大厦` (`w1025443574`, NEVER translated!)
ECOMMERCE_TOWER_PTS = [
    (-5552.34, -9582.30), (-5475.38, -9605.85), (-5455.94, -9542.71), (-5359.55, -9570.66),
    (-5361.89, -9526.93), (-5366.29, -9519.67), (-5374.32, -9512.44), (-5374.07, -9508.29),
    (-5465.01, -9481.12), (-5473.57, -9481.90), (-5479.01, -9485.26), (-5483.15, -9488.11),
    (-5492.99, -9488.11), (-5501.81, -9494.06), (-5544.30, -9559.27), (-5552.34, -9582.30),
]


def interp_n(table: tuple[float, ...], wy: float) -> float:
    if wy <= WY_N[0]:
        slope = (table[1] - table[0]) / (WY_N[1] - WY_N[0])
        return table[0] + (wy - WY_N[0]) * slope
    if wy >= WY_N[-1]:
        slope = (table[-1] - table[-2]) / (WY_N[-1] - WY_N[-2])
        return table[-1] + (wy - WY_N[-1]) * slope
    for i in range(len(WY_N) - 1):
        y0, y1 = WY_N[i], WY_N[i + 1]
        if y0 <= wy <= y1:
            t = (wy - y0) / (y1 - y0)
            return table[i] + t * (table[i + 1] - table[i])
    return table[-1]


def _lane_poly(table: tuple[float, ...], width: float, south_bearing_deg: float) -> Polygon:
    """Extend lane 15 m south of Y=-10000 along exact seam bearing before flat-buffering & tile clipping."""
    rad = math.radians(south_bearing_deg)
    ux, uy = math.sin(rad), math.cos(rad)
    if uy < 0:
        ux, uy = -ux, -uy
    dx_n = ux / uy  # dX per +1 m in Y at Y = -10000.0
    pts = [(table[0] - 15.0 * dx_n, -10015.0)]
    for wy, cx in zip(WY_N, table):
        pts.append((cx, wy))
    return LineString(pts).buffer(0.5 * width, cap_style="flat", join_style="mitre")


def _gap_poly(left_fn, right_fn, y_list: list[float]) -> Polygon:
    pts_a = [(left_fn(wy), wy) for wy in y_list]
    pts_b = [(right_fn(wy), wy) for wy in reversed(y_list)]
    return Polygon(pts_a + pts_b).buffer(0)


def _box_w(scope, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, mat: int, margin: float = 0.2) -> None:
    xa = max(X_MIN + margin, min(x0, x1))
    xb = min(X_MAX - margin, max(x0, x1))
    ya = max(Y_MIN + margin, min(y0, y1))
    yb = min(Y_MAX - margin, max(y0, y1))
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _quad_w(scope, x0: float, x1: float, y0: float, y1: float, z: float, mat: int) -> None:
    xa = max(X_MIN + 0.1, min(x0, x1))
    xb = min(X_MAX - 0.1, max(x0, x1))
    ya = max(Y_MIN + 0.02, min(y0, y1))
    yb = min(Y_MAX - 0.1, max(y0, y1))
    if xb - xa < 1e-4 or yb - ya < 1e-4:
        return
    scope.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), mat)


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def build_road(ir, root) -> None:
    rng = Random(280406)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"NYN_R_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4c4f54", rough=0.83, kind="asphalt")
    asphalt_brt = mat("AsphaltBRT", "#464a50", rough=0.81, kind="asphalt")
    asphalt_aux = mat("AsphaltAux", "#54575c", rough=0.84, kind="asphalt")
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

    tile_clip = shapely_box(X_MIN, Y_MIN, X_MAX, Y_MAX)
    apron_clip = shapely_box(X_MIN + 0.5, Y_MIN + 0.35, X_MAX - 0.5, Y_MAX - 0.5)

    # 1. Subgrade base strictly below road datum (`Z in [-0.36, -0.008]`)
    _box_w(root, -5620.0, -5002.0, -9999.9, -9440.0, -0.36, -0.008, subgrade, margin=0.05)

    # 2. Unified 2D Shapely Road Network (`Z = 0.00 m`)
    ys_ext = [-10012.0, *WY_N]
    p_wa = _lane_poly(CX_WA, W_WA, SEAM_BEARINGS["wa"])
    p_wm = _lane_poly(CX_WM, W_WM, SEAM_BEARINGS["wm"])
    p_em = _lane_poly(CX_EM, W_EM, SEAM_BEARINGS["em"])
    p_ea = _lane_poly(CX_EA, W_EA, SEAM_BEARINGS["ea"])
    p_brt = _gap_poly(
        lambda wy: interp_n(CX_WM, wy) + 0.5 * W_WM - 0.1,
        lambda wy: interp_n(CX_EM, wy) - 0.5 * W_EM + 0.1,
        ys_ext,
    )

    # Cross & Diverge Roads from `source.sqlite`:
    #   A) `久敬庄路` (`w1302654955 + w1302654956 + w1316305893` around Y ≈ -9849)
    p_jiujing = LineString([(-5235.0, -9849.6), (-5190.17, -9848.79), (-5182.05, -9850.77), (-5002.0, -9895.3)]).buffer(5.2, cap_style="flat")
    p_jiujing_flare = shapely_box(-5238.0, -9857.5, -5172.0, -9841.5)

    #   B) `通久路` (`w1029540326` EB at Y ≈ -9812 & `w152637089` WB at Y ≈ -9796, primary dual-carriageway cross arterial!)
    p_tongjiu_eb = LineString([
        (-5572.34, -9827.04), (-5270.92, -9816.11), (-5233.37, -9813.62),
        (-5191.64, -9810.84), (-5132.41, -9810.91), (-5077.56, -9817.05), (-5000.0, -9846.8),
    ]).buffer(5.5, cap_style="flat")
    p_tongjiu_wb = LineString([
        (-5000.0, -9828.8), (-5066.92, -9801.47), (-5106.10, -9794.30),
        (-5160.26, -9794.81), (-5192.22, -9795.94), (-5233.99, -9797.42), (-5573.49, -9809.41),
    ]).buffer(5.5, cap_style="flat")
    p_tongjiu_box = shapely_box(-5246.0, -9821.0, -5170.0, -9788.0)

    #   C) `w1302654953` NB `trunk_link` main-to-aux slip diverge (`(-5195.96, -9699.25) -> (-5187.61, -9677.44)`)
    p_slip_nb = LineString([(-5195.96, -9704.0), (-5192.0, -9689.0), (-5187.28, -9674.0)]).buffer(4.2, cap_style="flat")
    p_slip_sb = shapely_box(-5246.0, -9556.0, -5232.0, -9522.0)

    #   D) Northern At-Grade Diverge (`Y ≈ -9560..-9526`: `w47609813` WNW branch past `国际电商大厦`, `w1066681102`, `w1025407187`)
    p_diverge_wnw = LineString([(-5202.58, -9527.91), (-5240.16, -9526.22), (-5560.0, -9433.4)]).buffer(5.6, cap_style="flat")
    p_diverge_box = shapely_box(-5248.0, -9540.0, -5188.0, -9514.0)
    p_diverge_ne = LineString([(-5195.23, -9513.15), (-5185.72, -9507.62), (-5140.0, -9384.0)]).buffer(4.5, cap_style="flat")

    main_poly = unary_union([p_wm, p_em, p_tongjiu_eb, p_tongjiu_wb, p_tongjiu_box]).intersection(tile_clip)
    brt_poly = p_brt.difference(main_poly).intersection(tile_clip)
    aux_poly = unary_union([
        p_wa, p_ea, p_jiujing, p_jiujing_flare, p_slip_nb, p_slip_sb,
        p_diverge_wnw, p_diverge_box, p_diverge_ne,
    ]).difference(unary_union([main_poly, brt_poly])).intersection(tile_clip)
    all_road_poly = unary_union([main_poly, brt_poly, aux_poly]).intersection(tile_clip)

    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(brt_poly, -0.05, 0.0, asphalt_brt, top_mat=asphalt_brt)
    root.extrude_shapely(aux_poly, -0.05, 0.0, asphalt_aux, top_mat=asphalt_aux)

    # Red non-motorized bicycle strip along East Aux (`ny-e-aux`)
    red_aux = _gap_poly(
        lambda wy: interp_n(CX_EA, wy) + 0.35,
        lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA - 0.12,
        [-9999.5, -9856.0],
    ).union(
        _gap_poly(
            lambda wy: interp_n(CX_EA, wy) + 0.35,
            lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA - 0.12,
            [-9786.0, -9540.0],
        )
    ).intersection(aux_poly)
    root.extrude_shapely(red_aux, -0.02, 0.0014, asphalt_bike_red, top_mat=asphalt_bike_red)

    # 3. Curbs, Main-Service Dividers (`Z = 0.15 m`, exact 1:1 match at Y = -10000.0!), Sidewalks & Subtracted `LotApron`
    div_segs_w = ([-10000.0, -9858.0], [-9787.0, -9557.0])
    div_segs_e = ([-10000.0, -9858.0], [-9787.0, -9703.0], [-9673.0, -9541.0])
    div_segs_m = ([-10000.0, -9858.0], [-9787.0, -9541.0])

    wdiv_curb = unary_union([
        _gap_poly(lambda wy: interp_n(CX_WA, wy) + 0.5 * W_WA, lambda wy: interp_n(CX_WM, wy) - 0.5 * W_WM, s)
        for s in div_segs_w
    ]).difference(all_road_poly.buffer(0.03)).intersection(tile_clip)
    ediv_curb = unary_union([
        _gap_poly(
            lambda wy: interp_n(CX_EM, wy) + 0.5 * W_EM,
            lambda wy: max(interp_n(CX_EM, wy) + 0.5 * W_EM + 0.85, interp_n(CX_EA, wy) - 0.5 * W_EA),
            s,
        )
        for s in div_segs_e
    ]).difference(all_road_poly.buffer(0.03)).intersection(tile_clip)
    cmed_curb = unary_union([
        _gap_poly(lambda wy: interp_n(CX_WM, wy) + 0.5 * W_WM, lambda wy: interp_n(CX_WM, wy) + 0.5 * W_WM + 2.10, s)
        for s in div_segs_m
    ]).difference(main_poly.buffer(0.03)).intersection(tile_clip)

    # Tongjiu Rd E-W landscaped divider outside the Nanyuan Rd intersection box
    tj_med = unary_union([
        LineString([(-5570.0, -9818.2), (-5248.0, -9805.8)]).buffer(2.2, cap_style="flat"),
        LineString([(-5168.0, -9802.8), (-5072.0, -9809.2), (-5002.0, -9837.5)]).buffer(2.2, cap_style="flat"),
    ]).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)

    all_div_curb = unary_union([wdiv_curb, ediv_curb, cmed_curb, tj_med])
    root.extrude_shapely(all_div_curb, -0.01, 0.15, curb_granite, top_mat=curb_granite)
    div_soil = all_div_curb.buffer(-0.22).intersection(apron_clip)
    if not div_soil.is_empty:
        root.extrude_shapely(div_soil, 0.0, 0.175, hedge_soil, top_mat=hedge_soil)

    ys = list(WY_N)
    sw_west = _gap_poly(
        lambda wy: interp_n(CX_WA, wy) - 0.5 * W_WA - 3.8,
        lambda wy: interp_n(CX_WA, wy) - 0.5 * W_WA,
        ys,
    )
    sw_east = _gap_poly(
        lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA,
        lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA + 4.4,
        ys,
    )
    sw_tj = unary_union([p_tongjiu_eb.buffer(3.6), p_tongjiu_wb.buffer(3.6), p_diverge_wnw.buffer(3.5)]).difference(all_road_poly)
    sw_union = unary_union([sw_west, sw_east, sw_tj]).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    root.extrude_shapely(sw_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    tactile_e = _gap_poly(
        lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA + 1.55,
        lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA + 1.90,
        ys,
    ).intersection(sw_union.buffer(-0.20))
    root.extrude_shapely(tactile_e, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    # Subtracted Parcel `LotApron` (`0.0 m2` road overlap, strictly north of Y = -9999.65!)
    raw_apron = shapely_box(-5580.0, -9999.6, -5020.0, -9450.0)
    clean_apron = raw_apron.difference(
        unary_union([all_road_poly.buffer(0.18), sw_union.buffer(0.04), all_div_curb])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Road Wear, Crack Seals, Patches, Manholes & Multi-Section Markings (`Main`, `Offset`, `Route_03`!)
    nb_yaw = math.pi * 0.5 + 0.039
    for wx_r, wy_r, sd in ((-5189.0, -9880.0, 28061), (-5198.0, -9660.0, 28062), (-5228.0, -9720.0, 28063)):
        r_sc = root.child((wx_r, wy_r, 0.0), nb_yaw)
        worn_tracks(r_sc, -120.0, 130.0, (-3.65, 0.0, 3.65), asphalt_wear, seed=sd)
    crack_seals(
        root.child((-5188.0, -9900.0, 0.0), nb_yaw),
        ((-35.0, -1.9, 18.0, -1.6), (8.0, 1.5, 52.0, 1.8), (-15.0, 3.4, 30.0, 3.1)),
        tar_seam,
        seed=28064,
    )
    for _ in range(28):
        wy_p = rng.uniform(-9988.0, -9535.0)
        wx_p = interp_n(rng.choice((CX_EM, CX_WM)), wy_p) + rng.uniform(-4.6, 4.6)
        _box_w(root, wx_p - 0.9, wx_p + 0.9, wy_p - 2.6, wy_p + 2.6, 0.0, 0.0011, asphalt_patch)
    for wx_m, wy_m in ((-5186.5, -9902.0), (-5194.2, -9705.0), (-5228.8, -9704.0), (-5198.5, -9635.0)):
        iron_cover(root, wx_m, wy_m, cast_iron, drain_pit)

    junction_zones = ((-9859.0, -9786.0), (-9542.0, -9512.0))
    for k_seg in range(55):
        wy_a = -9998.0 + k_seg * 9.0
        wy_b = wy_a + 3.8
        if wy_b > -9508.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if any(ja <= ym <= jb for ja, jb in junction_zones):
            continue
        em_c = interp_n(CX_EM, ym)
        wm_c = interp_n(CX_WM, ym)
        for off in (-1.83, 1.83):
            _quad_w(root, em_c + off - 0.075, em_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
            _quad_w(root, wm_c + off - 0.075, wm_c + off + 0.075, wy_a, wy_b, 0.0034, paint_faded)
        _quad_w(root, em_c - 6.10, em_c - 5.94, wy_a, wy_b, 0.0034, paint_gore)
        _quad_w(root, wm_c + 5.94, wm_c + 6.10, wy_a, wy_b, 0.0034, paint_gore)

    for k_ed in range(25):
        wy0 = -9999.5 + k_ed * 19.6
        wy1 = min(-9508.0, wy0 + 19.6)
        ym = 0.5 * (wy0 + wy1)
        if any(ja <= ym <= jb for ja, jb in junction_zones):
            continue
        em_c = interp_n(CX_EM, ym)
        wm_c = interp_n(CX_WM, ym)
        ea_c = interp_n(CX_EA, ym)
        _quad_w(root, em_c - 5.38, em_c - 5.23, wy0, wy1, 0.0034, paint_white)
        _quad_w(root, wm_c + 5.23, wm_c + 5.38, wy0, wy1, 0.0034, paint_white)
        if not (-9704.0 <= ym <= -9672.0):
            _quad_w(root, em_c + 5.23, em_c + 5.38, wy0, wy1, 0.0034, paint_white)
            _quad_w(root, ea_c + 0.30, ea_c + 0.43, wy0 + 0.8, wy1 - 0.8, 0.0034, paint_faded)

    # Stop lines & pedestrian zebra crosswalks at Jiujingzhuang Rd (`Y=-9859`), Tongjiu Rd (`Y=-9786`), & North Diverge (`Y=-9543`)!
    for wy_cw, is_south_side in ((-9859.0, True), (-9786.0, False), (-9543.5, True)):
        em_c = interp_n(CX_EM, wy_cw)
        ea_c = interp_n(CX_EA, wy_cw)
        wm_c = interp_n(CX_WM, wy_cw)
        wa_c = interp_n(CX_WA, wy_cw)
        if is_south_side:
            _quad_w(root, em_c - 5.3, em_c + 5.3, wy_cw - 3.2, wy_cw - 2.75, 0.0036, paint_white)
            _quad_w(root, ea_c - 2.8, ea_c + 2.8, wy_cw - 3.2, wy_cw - 2.75, 0.0036, paint_white)
        else:
            _quad_w(root, wm_c - 5.3, wm_c + 5.3, wy_cw + 2.75, wy_cw + 3.2, 0.0036, paint_white)
            _quad_w(root, wa_c - 3.2, wa_c + 3.2, wy_cw + 2.75, wy_cw + 3.2, 0.0036, paint_white)
        xz = wa_c - 3.1
        while xz + 0.50 <= ea_c + 2.7:
            _quad_w(root, xz, xz + 0.50, wy_cw - 1.75, wy_cw + 1.75, 0.0036, paint_white)
            xz += 1.04

    # `Route_03` (`w1302654953`) Slip Diverge V-Gore (`Y in [-9689, -9673.2]`) & Far-End Diverge Nose (`Y = -9540`) + Yellow Crash Barrels!
    g_tip, g_base = -9689.0, -9673.2
    xi0 = interp_n(CX_EM, g_tip) + 5.35
    xi1 = interp_n(CX_EM, g_base) + 5.45
    xo1 = interp_n(CX_EA, g_base) - 2.95
    root.prism([(xi0, g_tip), (xi0 + 0.16, g_tip), (xi1 + 0.16, g_base), (xi1, g_base)], 0.0, 0.0036, paint_white)
    root.prism([(xi0, g_tip), (xi0 + 0.16, g_tip), (xo1, g_base), (xo1 - 0.16, g_base)], 0.0, 0.0036, paint_white)
    for kv in range(4):
        yv = g_tip + 3.2 + kv * 3.0
        u = (yv - g_tip) / (g_base - g_tip)
        xa_v = xi0 + u * (xi1 - xi0) + 0.18
        xb_v = xi0 + u * (xo1 - xi0) - 0.18
        if xb_v > xa_v + 0.20:
            _quad_w(root, xa_v, xb_v, yv, yv + 0.22, 0.0036, paint_white)

    for wx_b, wy_b in ((interp_n(CX_EM, -9673.0) + 5.85, -9673.0), (interp_n(CX_WM, -9556.5) - 6.2, -9556.5)):
        for ring_i in range(4):
            z_r0 = ring_i * 0.23
            root.cylinder((wx_b, wy_b, z_r0), (wx_b, wy_b, z_r0 + 0.21), 0.40, barrel_yellow, segments=14)
            root.cylinder((wx_b, wy_b, z_r0 + 0.21), (wx_b, wy_b, z_r0 + 0.23), 0.37, barrel_black, segments=14)
        root.cylinder((wx_b, wy_b, 0.42), (wx_b, wy_b, 0.56), 0.406, paint_gore, segments=14)

    # 5. White Round-Arch Median Guardrail continuing seamlessly from Y = -9999.0 northward to Y = -9546.0!
    panel_len = 3.00
    n_panels = int((-9546.0 - (-9999.0)) / panel_len)
    for p_idx in range(n_panels):
        wy0 = -9999.0 + p_idx * panel_len
        wy1 = wy0 + panel_len
        ym_p = 0.5 * (wy0 + wy1)
        if (-9862.5 <= ym_p <= -9782.5) or (-9546.0 <= ym_p):
            continue
        wx0 = interp_n(CX_EM, wy0) - 5.58
        wx1 = interp_n(CX_EM, wy1) - 5.58
        root.box((wx0, wy0, 0.045), (0.34, 0.22, 0.09), rail_base)
        root.cylinder((wx0, wy0, 0.09), (wx0, wy0, 1.06), 0.036, rail_white, segments=8)
        if p_idx % 2 == 0:
            root.box((wx0 + 0.14, wy0, 0.36), (0.07, 0.09, 0.68), rail_white)
            root.box((wx0 + 0.145, wy0, 0.58), (0.074, 0.094, 0.10), paint_gore)
        root.beam((wx0, wy0, 0.18), (wx1, wy1, 0.18), 0.045, 0.045, rail_white)
        root.beam((wx0, wy0, 0.98), (wx1, wy1, 0.98), 0.050, 0.050, rail_white)
        n_hoops = 7
        for h_i in range(n_hoops):
            tm = (h_i + 0.5) / n_hoops
            mx, my = wx0 + tm * (wx1 - wx0), wy0 + tm * (wy1 - wy0)
            root.box((mx, my, 0.56), (0.026, 0.24, 0.74), rail_white)


def build_blocks(ir, root) -> None:
    p = {
        "ec_glass": ir.mat("NYN_B_EcomGlass", "#334c60", kind="facade_glass", rough=0.07, metal=0.25),
        "ec_stone": ir.mat("NYN_B_EcomStone", "#d4cfc6", kind="stone", rough=0.58),
        "ec_trim": ir.mat("NYN_B_EcomTrim", "#424952", kind="metal", rough=0.38, metal=0.48),
        "sign_red": ir.mat("NYN_B_SignRed", "#be2e26", kind="paint", rough=0.40),
        "sign_blue": ir.mat("NYN_B_SignBlue", "#1858a8", kind="paint", rough=0.36),
        "sign_green": ir.mat("NYN_B_SignGreen", "#1f6840", kind="paint", rough=0.42),
        "sign_white": ir.mat("NYN_B_SignWhite", "#f0efe9", kind="paint", rough=0.34),
        "res_coral": ir.mat("NYN_B_ResCoral", "#c47967", kind="plain", rough=0.74),
        "res_ivory": ir.mat("NYN_B_ResIvory", "#dfd8cb", kind="plain", rough=0.72),
        "res_white": ir.mat("NYN_B_ResWhite", "#e6e2d9", kind="plain", rough=0.70),
        "res_sand": ir.mat("NYN_B_ResSand", "#cfc3b0", kind="plain", rough=0.72),
        "res_trim": ir.mat("NYN_B_ResTrim", "#b3aea3", kind="plain", rough=0.76),
        "res_plinth": ir.mat("NYN_B_ResPlinth", "#5a5854", kind="stone", rough=0.82),
        "res_glass": ir.mat("NYN_B_ResGlass", "#374b5a", kind="facade_glass", rough=0.10),
        "shop_frame": ir.mat("NYN_B_ShopFrame", "#272b30", kind="metal", rough=0.40, metal=0.42),
        "shop_glass": ir.mat("NYN_B_ShopGlass", "#4c6675", kind="glass", rough=0.08),
        "shop_wall": ir.mat("NYN_B_ShopWall", "#3b3631", kind="plain", rough=0.80),
        "shop_light": ir.mat("NYN_B_ShopLight", "#f2dfc0", kind="plain", rough=0.40, emit=0.54),
        "shop_shelf": ir.mat("NYN_B_ShopShelf", "#c9bea9", kind="plain", rough=0.65),
        "shop_ochre": ir.mat("NYN_B_ShopOchre", "#d89b32", kind="paint", rough=0.48),
        "cat_steel": ir.mat("NYN_B_CatSteel", "#737b84", kind="metal", rough=0.42, metal=0.66),
        "cat_insul": ir.mat("NYN_B_CatInsul", "#7c3b2e", kind="plain", rough=0.36),
        "cat_wire": ir.mat("NYN_B_CatWire", "#25292d", kind="metal", rough=0.36, metal=0.74),
    }

    # 1. `国际电商大厦` (`OSM w1025443574`) on its EXACT 16-vertex OSM world footprint (`[-5552..-5359, -9606..-9481]`)!
    #    Strictly ZERO translation toward Nanyuan Rd! Stepped 16 m podium + 46 m glazed headquarters tower wings!
    ec_poly = Polygon(ECOMMERCE_TOWER_PTS).buffer(0)
    root.extrude_shapely(ec_poly, 0.14, 16.5, p["ec_stone"], top_mat=p["ec_stone"])
    ec_upper = ec_poly.buffer(-4.5)
    if not ec_upper.is_empty:
        root.extrude_shapely(ec_upper, 16.5, 45.5, p["ec_glass"], top_mat=p["ec_stone"])
        for fz in range(20, 45, 4):
            ring = ec_upper.buffer(0.22).difference(ec_upper.buffer(-0.3))
            root.extrude_shapely(ring, float(fz) - 0.18, float(fz) + 0.18, p["ec_stone"], top_mat=p["ec_stone"])
    # Rooftop sign facing SE toward Nanyuan Rd & `w47609813` (`Offset` & `Route_03` true setback landmark!)
    root.box((-5398.0, -9552.0, 47.0), (26.0, 0.6, 2.8), p["ec_trim"], local_yaw=0.28)
    root.text_3d("国际电商大厦", (-5397.5, -9552.5, 47.1), 1.65, p["sign_red"], local_yaw=0.28, max_width=23.0, bold=True, depth=0.10)

    # 2. Dual-Wire Trolleybus Overhead Catenary continuing smoothly from F01 (`Y=-9998` to `Y=-9545`)
    mast_ys = (-9972.0, -9928.0, -9884.0, -9862.0, -9782.0, -9738.0, -9694.0, -9648.0, -9600.0, -9552.0)
    for wy in mast_ys:
        mx = interp_n(CX_EM, wy) - 6.05
        root.cylinder((mx, wy, 0.0), (mx, wy, 7.52), 0.13, p["cat_steel"], segments=10, r2=0.085)
        root.beam((mx - 5.2, wy, 6.18), (mx + 6.8, wy, 6.18), 0.075, 0.09, p["cat_steel"])
        root.beam((mx, wy, 7.10), (mx + 5.6, wy, 6.21), 0.035, 0.035, p["cat_steel"])
        root.beam((mx, wy, 7.10), (mx - 4.4, wy, 6.21), 0.035, 0.035, p["cat_steel"])
        for tr_dx in (2.85, -3.65):
            root.beam((mx + tr_dx - 0.45, wy, 5.72), (mx + tr_dx + 0.45, wy, 5.72), 0.032, 0.032, p["cat_insul"])
            root.cylinder((mx + tr_dx, wy, 5.72), (mx + tr_dx, wy, 6.18), 0.020, p["cat_steel"], segments=6)
    wire_ys = (-9999.5, *mast_ys)
    for tr_dx in (2.85, -3.65):
        for y0, y1 in zip(wire_ys, wire_ys[1:]):
            x0, x1 = interp_n(CX_EM, y0) - 6.05 + tr_dx, interp_n(CX_EM, y1) - 6.05 + tr_dx
            for pdx in (-0.30, 0.30):
                root.cylinder((x0 + pdx, y0, 5.56), (x1 + pdx, y1, 5.56), 0.014, p["cat_wire"], segments=5, caps=False)

    # 3. East & West Corridor Street-Wall Buildings (`Y in [-9994, -9535]`, pausing at Jiujingzhuang Rd & Tongjiu Rd!)
    def street_block(wx0: float, wx1: float, wy0: float, wy1: float, n_fl: int, body_m: int, shop_base: int = 0, podium: bool = True, fascia_m: int | None = None):
        z_g = 3.70 if (shop_base > 0 or podium) else 0.45
        fh = 2.95
        z_top = z_g + n_fl * fh
        face_east = wx1 < -5205.0
        _box_w(root, wx0, wx1, wy0, wy1, 0.0, 0.45, p["res_plinth"])
        if shop_base > 0:
            _box_w(root, wx0 + 3.10, wx1, wy0, wy1, 0.45, z_g, p["shop_wall"])
            _box_w(root, wx0, wx0 + 3.10, wy0, wy1, z_g - 0.24, z_g, p["res_plinth"])
            _quad_v(root, wx0 + 0.30, wy1 - 0.6, wx0 + 0.30, wy0 + 0.6, 0.18, z_g - 0.26, p["shop_glass"])
            tones = (p["sign_red"], p["shop_ochre"], p["sign_blue"], p["res_white"])
            n_sh = 2
            sp = (wy1 - wy0 - 2.0) / n_sh
            for si in range(n_sh):
                by_c = wy0 + 1.0 + (si + 0.5) * sp
                storefront_display(
                    root.child((wx0 + 0.55, by_c, 0.16), -math.pi * 0.5),
                    3.20,
                    shop_base + si,
                    p["shop_frame"],
                    p["shop_light"],
                    p["shop_shelf"],
                    tones,
                    clear_depth=2.20,
                )
                _box_w(root, wx0 - 0.10, wx0 + 0.35, by_c - 0.46 * sp, by_c + 0.46 * sp, z_g - 0.78, z_g - 0.04, p["sign_red"] if si == 0 else p["sign_green"])
        elif podium:
            _box_w(root, wx0 + 0.25, wx1 - 0.25, wy0 + 0.25, wy1 - 0.25, 0.45, z_g, p["shop_wall"])
            fm = fascia_m if fascia_m is not None else (p["sign_blue"] if not face_east else p["sign_red"])
            if face_east:
                _box_w(root, wx1 - 0.32, wx1 + 0.10, wy0, wy1, z_g - 0.80, z_g - 0.05, fm)
                _quad_v(root, wx1 - 0.16, wy0 + 0.8, wx1 - 0.16, wy1 - 0.8, 0.45, z_g - 0.82, p["shop_glass"])
            else:
                _box_w(root, wx0 - 0.10, wx0 + 0.32, wy0, wy1, z_g - 0.80, z_g - 0.05, fm)
                _quad_v(root, wx0 + 0.16, wy1 - 0.8, wx0 + 0.16, wy0 + 0.8, 0.45, z_g - 0.82, p["shop_glass"])

        _box_w(root, wx0 + 0.12, wx1 - 0.12, wy0 + 0.12, wy1 - 0.12, z_g, z_top, body_m)
        if face_east:
            _box_w(root, wx1 - 3.2, wx1, wy0, wy1, z_g, z_top + 0.35, p["res_coral"])
        else:
            _box_w(root, wx0, wx0 + 3.2, wy0, wy1, z_g, z_top + 0.35, p["res_coral"])
        _box_w(root, wx0 - 0.18, wx1 + 0.18, wy0 - 0.18, wy1 + 0.18, z_top, z_top + 0.35, p["res_trim"])

        n_cx = max(3, int((wx1 - wx0 - 3.0) / 4.2))
        dx_c = (wx1 - wx0 - 3.0) / n_cx
        n_wy = max(3, int((wy1 - wy0 - 2.4) / 4.0))
        dy_w = (wy1 - wy0 - 2.4) / n_wy
        for fi in range(n_fl):
            fz0 = z_g + fi * fh
            _box_w(root, wx0 - 0.06, wx1 + 0.06, wy0 - 0.08, wy1 + 0.08, fz0 + fh - 0.18, fz0 + fh, p["res_trim"])
            for ky in range(n_wy):
                yw = wy0 + 1.2 + (ky + 0.5) * dy_w
                if face_east:
                    _quad_v(root, wx1 + 0.14, yw - 0.85, wx1 + 0.14, yw + 0.85, fz0 + 0.75, fz0 + 2.25, p["res_glass"])
                else:
                    _quad_v(root, wx0 - 0.14, yw + 0.85, wx0 - 0.14, yw - 0.85, fz0 + 0.75, fz0 + 2.25, p["res_glass"])
            for ci in range(n_cx):
                cx_w = wx0 + 1.5 + (ci + 0.5) * dx_c
                _quad_v(root, cx_w - 1.15, wy0 - 0.14, cx_w + 1.15, wy0 - 0.14, fz0 + 0.75, fz0 + 2.25, p["res_glass"])
                _quad_v(root, cx_w + 1.15, wy1 + 0.14, cx_w - 1.15, wy1 + 0.14, fz0 + 0.75, fz0 + 2.25, p["res_glass"])

    # East-side blocks (`X > interp_n(CX_EA, wy) + 8.5`): 4 `storefront.display` bays (`0` blocked!)
    street_block(-5167.5, -5122.0, -9991.0, -9954.0, 6, p["res_ivory"], shop_base=1)
    street_block(-5169.5, -5124.0, -9944.0, -9906.0, 7, p["res_white"], podium=True, fascia_m=p["sign_green"])
    street_block(-5171.8, -5126.0, -9896.0, -9864.0, 5, p["res_sand"], shop_base=3)
    # North of Tongjiu Rd (`Y > -9782`)
    street_block(-5174.5, -5125.0, -9778.0, -9742.0, 7, p["res_white"], podium=True, fascia_m=p["sign_blue"])
    street_block(-5176.8, -5128.0, -9730.0, -9696.0, 8, p["res_ivory"], podium=True, fascia_m=p["sign_red"])
    street_block(-5179.5, -5130.0, -9670.0, -9628.0, 8, p["res_sand"], podium=True, fascia_m=p["sign_green"])
    street_block(-5182.5, -5134.0, -9616.0, -9552.0, 9, p["ec_stone"], podium=True, fascia_m=p["sign_blue"])
    street_block(-5180.0, -5130.0, -9498.0, -9462.0, 9, p["res_ivory"], podium=False)

    # West-side blocks (`X < interp_n(CX_WA, wy) - 8.5`, preserving view corridor toward `国际电商大厦` in NW!)
    street_block(-5294.0, -5240.0, -9991.0, -9952.0, 6, p["res_white"], podium=True)
    street_block(-5296.0, -5242.0, -9942.0, -9902.0, 7, p["res_ivory"], podium=True, fascia_m=p["sign_blue"])
    street_block(-5298.0, -5244.0, -9892.0, -9862.0, 5, p["res_sand"], podium=True)
    street_block(-5302.0, -5246.0, -9778.0, -9738.0, 7, p["res_ivory"], podium=True)
    street_block(-5305.0, -5249.0, -9726.0, -9686.0, 8, p["res_white"], podium=True, fascia_m=p["sign_green"])
    street_block(-5308.0, -5253.0, -9672.0, -9626.0, 6, p["res_sand"], podium=True)
    # Low 2F commercial pavilion at `Y in [-9610, -9578]` so `国际电商大厦` (`46 m` behind at `X=-5360`) stands out!
    street_block(-5296.0, -5256.0, -9608.0, -9578.0, 2, p["ec_stone"], podium=True, fascia_m=p["sign_blue"])


def build_greenery(ir, root) -> None:
    pole_white = ir.mat("NYN_G_PoleWhite", "#e8ebe6", kind="paint", rough=0.32, metal=0.20)
    dark_trim = ir.mat("NYN_G_DarkTrim", "#2b3036", kind="metal", rough=0.44, metal=0.48)
    lamp_emit = ir.mat("NYN_G_LampEmit", "#f7efd8", rough=0.25, emit=0.72)
    lantern_red = ir.mat("NYN_G_LanternRed", "#c92a22", kind="paint", rough=0.38, emit=0.20)
    sign_blue = ir.mat("NYN_G_SignBlue", "#1858a8", kind="paint", rough=0.34)
    sign_green = ir.mat("NYN_G_SignGreen", "#1f6840", kind="paint", rough=0.40)
    sign_white = ir.mat("NYN_G_SignWhite", "#f0efe9", kind="paint", rough=0.34)
    shelter_glass = ir.mat("NYN_G_ShelterGlass", "#5d7884", kind="glass", rough=0.12)
    bark = ir.mat("NYN_G_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("NYN_G_Twig", "#6f6456", rough=0.84)
    lime = ir.mat("NYN_G_Lime", "#e4e2da", rough=0.82)
    curb = ir.mat("NYN_G_TreeCurb", "#8f8c85", rough=0.76)
    hedge_mats = (
        ir.mat("NYN_G_Hedge0", "#3a422b", kind="leaf", rough=0.85),
        ir.mat("NYN_G_Hedge1", "#485034", kind="leaf", rough=0.82),
        ir.mat("NYN_G_Hedge2", "#585e3e", kind="leaf", rough=0.79),
    )
    pine_mats = (
        ir.mat("NYN_G_Pine0", "#223426", kind="leaf", rough=0.82),
        ir.mat("NYN_G_Pine1", "#2e4431", kind="leaf", rough=0.79),
        ir.mat("NYN_G_Pine2", "#3a543b", kind="leaf", rough=0.76),
    )

    def twin_lamp(wx: float, wy: float):
        p = root.child((wx, wy, 0.15), 0.038)
        p.box((0.0, 0.0, 0.04), (0.34, 0.34, 0.08), dark_trim)
        p.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 10.6), 0.125, pole_white, 10, r2=0.068)
        for s in (-1.0, 1.0):
            p.cylinder((0.0, 0.0, 9.95), (s * 0.95, 0.0, 10.65), 0.038, pole_white, 8, r2=0.032)
            p.cylinder((s * 0.95, 0.0, 10.65), (s * 2.15, 0.0, 11.05), 0.032, pole_white, 8, r2=0.026)
            p.box((s * 2.28, 0.0, 11.06), (0.44, 0.18, 0.07), dark_trim)
            p.box((s * 2.28, 0.0, 11.01), (0.38, 0.14, 0.024), lamp_emit)
            p.cylinder((s * 0.42, 0.0, 5.75), (s * 0.42, 0.0, 6.18), 0.16, lantern_red, 8)

    # 1. Twin-arm avenue lampposts along East & West dividers
    for wy_l in (-9980.0, -9934.0, -9888.0, -9770.0, -9724.0, -9662.0, -9612.0, -9562.0):
        twin_lamp(interp_n(CX_EM, wy_l) + 5.98, wy_l)
        twin_lamp(interp_n(CX_WM, wy_l) - 6.65, wy_l)

    # 2. Overhead Directional Sign Gantries & Signal Masts (`Main`, `Offset`, `Route_03` key navigation landmarks!)
    def sign_gantry(wx_p: float, wy_p: float, arm_dx: float, face_south: bool, line1: str, line2: str):
        root.cylinder((wx_p, wy_p, 0.15), (wx_p, wy_p, 6.65), 0.15, dark_trim, 10, r2=0.12)
        root.beam((wx_p, wy_p, 6.25), (wx_p + arm_dx, wy_p, 6.25), 0.14, 0.14, dark_trim)
        cx_b = wx_p + 0.55 * arm_dx
        dy_f = -0.12 if face_south else 0.12
        yaw_t = 0.0 if face_south else math.pi
        root.box((cx_b, wy_p + 0.5 * dy_f, 5.95), (4.80, 0.08, 2.10), sign_blue)
        root.text_3d(line1, (cx_b, wy_p + dy_f, 6.35), 0.34, sign_white, local_yaw=yaw_t, max_width=4.4, bold=True, depth=0.03)
        root.text_3d(line2, (cx_b, wy_p + dy_f, 5.58), 0.30, sign_white, local_yaw=yaw_t, max_width=4.4, bold=True, depth=0.03)

    # Gantry 1 in `Main` (`eye=-9920` looking North toward Jiujingzhuang Rd & Tongjiu Rd)
    sign_gantry(interp_n(CX_EM, -9872.0) + 5.98, -9872.0, -7.6, True, "↑ 南苑路  南四环", "← 通久路   久敬庄路 →")
    # Gantry 2 in `Route_03` (`eye=-9720` looking North toward Y=-9699 slip & Y=-9560 diverge)
    sign_gantry(interp_n(CX_EM, -9665.0) + 5.98, -9665.0, -7.6, True, "↑ 南苑路主路  木樨园", "← 大红门南路   辅路 ↱")
    # Gantry 3 in `Offset` (`eye=-9680` looking South toward Tongjiu Rd & Heyi)
    sign_gantry(interp_n(CX_WM, -9745.0) - 6.65, -9745.0, 7.6, False, "↑ 南苑路  和义  五环", "← 久敬庄路   通久路 →")

    # Traffic signal gantries at Tongjiu Rd major intersection (`Y = -9821` & `-9787`)
    for wx_s, wy_s, sdx in ((interp_n(CX_EM, -9822.0) + 5.8, -9822.0, -7.2), (interp_n(CX_WM, -9786.0) - 6.2, -9786.0, 7.2)):
        root.cylinder((wx_s, wy_s, 0.15), (wx_s, wy_s, 6.10), 0.13, dark_trim, 10)
        root.beam((wx_s, wy_s, 5.85), (wx_s + sdx, wy_s, 5.85), 0.12, 0.12, dark_trim)
        for kf in (0.45, 0.82):
            root.box((wx_s + sdx * kf, wy_s, 5.75), (0.32, 0.24, 0.88), dark_trim)

    # Roadside bus stop shelters (`Y = -9915` East & `Y = -9718` West) + Street-name plates (`南苑路 / 通久路 / 久敬庄路`)
    for wx_sh, wy_sh, yaw_sh in ((interp_n(CX_EA, -9908.0) + 3.9, -9908.0, -math.pi * 0.5 + 0.038), (interp_n(CX_WA, -9718.0) - 4.3, -9718.0, math.pi * 0.5 + 0.038)):
        sh_s = root.child((wx_sh, wy_sh, 0.15), yaw_sh)
        sh_s.box((0.0, 0.0, 2.74), (8.8, 1.50, 0.10), dark_trim)
        sh_s.box((0.0, -0.05, 2.81), (8.6, 1.40, 0.04), shelter_glass)
        for px in (-3.9, -1.3, 1.3, 3.9):
            sh_s.cylinder((px, 0.42, 0.0), (px, 0.42, 2.72), 0.055, dark_trim, 8)
        for bx in (-2.6, 0.0, 2.6):
            sh_s.box((bx, 0.42, 1.40), (2.1, 0.10, 1.70), sign_green)

    # 3. Divider Winter Hedges & Continuous Rows of Roadside Street Trees in Granite Tree Pits!
    for hy0, hy1 in ((-9994.0, -9862.0), (-9782.0, -9550.0)):
        ym = 0.5 * (hy0 + hy1)
        span = hy1 - hy0
        root.box((interp_n(CX_WM, ym) + 6.55, ym, 0.46), (1.35, span, 0.62), hedge_mats[0], local_yaw=0.04)
        root.box((interp_n(CX_WM, ym) - 6.65, ym, 0.44), (1.20, span, 0.56), hedge_mats[1], local_yaw=0.04)
        hx0, hy_f = interp_n(CX_WM, hy0) + 6.55, hy0
        hedge_fringe(root.child((hx0, hy_f, 0.17), math.pi * 0.5 + 0.04), Random(28601), twig, hedge_mats, min(60.0, span), 1.35, 0.62)

    for idx, wy_t in enumerate(range(-9988, -9532, 14)):
        wy_f = float(wy_t)
        if (-9862.0 <= wy_f <= -9783.0) or (-9704.0 <= wy_f <= -9672.0):
            continue
        fine = (-9925.0 <= wy_f <= -9865.0) or (-9740.0 <= wy_f <= -9655.0)
        ex = interp_n(CX_EA, wy_f) + 4.15
        wx = interp_n(CX_WA, wy_f) - 4.45
        root.box((ex, wy_f, 0.165), (1.32, 1.32, 0.04), curb)
        root.box((wx, wy_f, 0.165), (1.32, 1.32, 0.04), curb)
        winter_street_tree(root.child((ex, wy_f, 0.16)), Random(28700 + idx), bark, twig, scale=0.95, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime)
        winter_street_tree(root.child((wx, wy_f, 0.16)), Random(28800 + idx), bark, twig, scale=0.98, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime)
        # West divider tree colonnade
        wdx = interp_n(CX_WM, wy_f) - 6.65
        winter_street_tree(root.child((wdx, wy_f + 4.0, 0.16)), Random(28850 + idx), bark, twig, scale=0.88, lime=lime)

    # Trees along WNW diverge road `w47609813` & evergreen cypresses framing `国际电商大厦` plaza
    for idx_c, (px, py) in enumerate(((-5352.0, -9562.0), (-5355.0, -9532.0), (-5250.0, -9780.0), (-5170.0, -9780.0))):
        evergreen_cypress(root.child((px, py, 0.15)), Random(28910 + idx_c), bark, pine_mats, height=7.0, radius=1.55)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="NYN_T_")
    brt_blue = ir.mat("NYN_T_BrtBlue", "#1a5fb4", kind="paint", rough=0.26, metal=0.20)

    nb_yaw = math.pi * 0.5 + 0.040
    sb_yaw = -math.pi * 0.5 + 0.040

    # Strictly keep >= 20 m clear of Y = -10000.0 seam (`wy >= -9978.0`), clear of `Main` (-5187,-9920),
    # `Offset` (-5230,-9680), `Route_03` (-5195,-9720), and off the `path-1` / `path-2` centerlines where possible!
    cars_nb = (
        (interp_n(CX_EM, -9886.0) + 3.65, -9886.0, "pearl", False),
        (interp_n(CX_EM, -9868.0) - 3.65, -9868.0, "charcoal_car", True),
        (interp_n(CX_EM, -9756.0) + 3.65, -9756.0, "silver_warm", False),
        (interp_n(CX_EM, -9682.0) + 3.70, -9682.0, "pearl", False),       # Entering `w1302654953` slip in `Route_03`!
        (interp_n(CX_EM, -9646.0) - 3.65, -9646.0, "charcoal_car", True), # Ahead in `Route_03`!
        (interp_n(CX_EA, -9895.0) - 1.10, -9895.0, "bone", False),
        (interp_n(CX_EA, -9658.0) - 1.10, -9658.0, "pearl", False),
    )
    for wx, wy, col, tall in cars_nb:
        car(root.child((wx, wy, 0.0), nb_yaw), m, m[col], tall=tall)

    cars_sb = (
        (interp_n(CX_WM, -9956.0) - 3.65, -9956.0, "pearl", False),
        (interp_n(CX_WM, -9892.0) + 3.65, -9892.0, "silver_warm", True),
        (interp_n(CX_WM, -9726.0) - 3.65, -9726.0, "pearl", False),       # Ahead in `Offset`!
        (interp_n(CX_WM, -9752.0) + 3.65, -9752.0, "charcoal_car", True), # Ahead in `Offset`!
        (interp_n(CX_WA, -9710.0) - 1.20, -9710.0, "bone", False),
    )
    for wx, wy, col, tall in cars_sb:
        car(root.child((wx, wy, 0.0), sb_yaw), m, m[col], tall=tall)

    # Cross-traffic on Tongjiu Rd (`Y ≈ -9812` EB & `-9796` WB) & BRT1 trolleybuses in central busway!
    car(root.child((-5155.0, -9811.2, 0.0), -0.05), m, m["pearl"], tall=False)
    car(root.child((-5262.0, -9798.4, 0.0), math.pi - 0.04), m, m["charcoal_car"], tall=True)
    bus(root.child((interp_n(CX_EM, -9876.0) - 9.2, -9876.0, 0.0), nb_yaw), m, brt_blue, m["pearl"], brt_blue, length=11.8)
    bus(root.child((interp_n(CX_WM, -9738.0) + 9.2, -9738.0, 0.0), sb_yaw), m, brt_blue, m["pearl"], brt_blue, length=11.8)

    # Non-motorized cyclists & pedestrians on sidewalks
    for wx_c, wy_c, cyaw, rcol in (
        (interp_n(CX_EA, -9890.0) + 1.5, -9890.0, nb_yaw, "ink"),
        (interp_n(CX_EA, -9688.0) + 1.5, -9688.0, nb_yaw, "clay"),
        (interp_n(CX_WA, -9720.0) - 1.8, -9720.0, sb_yaw, "ink"),
    ):
        cycle(root.child((wx_c, wy_c, 0.0), cyaw), m, m["blue"], electric=True, rider=m[rcol], summer=False, basket=True)

    for pidx, (wx_p, wy_p, pyaw, coat, tr) in enumerate((
        (interp_n(CX_EA, -9906.0) + 3.6, -9906.0, math.pi, "ink", "denim"),
        (interp_n(CX_EA, -9882.0) + 5.2, -9882.0, nb_yaw, "clay", "ink"),
        (interp_n(CX_WA, -9716.0) - 4.0, -9716.0, 0.0, "red", "ink"),
        (interp_n(CX_EA, -9660.0) + 5.2, -9660.0, sb_yaw, "sage", "denim"),
    )):
        pedestrian(root.child((wx_p, wy_p, 0.15), pyaw), m, m[coat], m[tr], index=pidx, winter=True)


def build_context(ir, root) -> None:
    """Preview-only 76 m southward continuation across Y = -10000 (`wy in [-10076, -10000]`), zero core duplication!"""
    asphalt = ir.mat("NYN_Ctx_Asphalt", "#4c4f54", kind="asphalt", rough=0.84)
    apron = ir.mat("NYN_Ctx_Apron", "#77746e", rough=0.85)
    wall = ir.mat("NYN_Ctx_Wall", "#dfd8cb", rough=0.73)
    coral = ir.mat("NYN_Ctx_Coral", "#c37b69", rough=0.75)

    s_ys = [-10076.0, -10000.0]
    for c0, sl, hw in (
        (-5226.331, 0.0377, 3.5),
        (-5214.996, 0.0377, 5.5),
        (-5184.319, 0.0388, 5.5),
        (-5174.800, 0.0307, 3.0),
    ):
        pts_l = [(c0 + (-10000.0 - wy) * sl - hw, wy) for wy in s_ys]
        pts_r = [(c0 + (-10000.0 - wy) * sl + hw, wy) for wy in reversed(s_ys)]
        root.prism(pts_l + pts_r, -0.05, 0.0, asphalt, cap_bottom=False, cap_top=True)

    root.box((-5200.0, -10038.0, -0.18), (220.0, 75.8, 0.34), apron)
    root.box((-5145.0, -10025.0, 10.5), (44.0, 32.0, 21.0), wall)
    root.box((-5268.0, -10025.0, 10.5), (52.0, 32.0, 21.0), coral)
