"""BJ10 New Cell Revision F06 `nanyuan-north` (`[-6, -10]`, World ENU `[-6000, -10000, -5000, -9000]`, origin=(0,0,0)).

Implements the five required entrypoints:
  - `build_road(ir, root)`
  - `build_blocks(ir, root)`
  - `build_greenery(ir, root)`
  - `build_traffic(ir, root)`
  - `build_context(ir, root)`

Key BJ10 Revisions (`docs/parallel/BJ10.md` & `outputs/beijing_local/BJ09/acceptance.md`, cross-checked against
`BD_006 F06-DK-F/R`, `BD_005 F06-JJ-F/R`, and `BD_005 F06-BF-F/R` — unified `2023-01` restoration epoch):
  1. Preserves exact 1:1 `Y = -10000.0` 4-carriageway seam with F01 `nanyuan-brt` (`ny-w-aux`, `ny-w-main`,
     `ny-e-main`, `ny-e-aux` at `X = -5174.800`, width `6.00 m`) and full dual-guardrail Central BRT corridor.
  2. Explicitly distinguishes the **East-mouth north branch (`通久路东口北支`)** vs **open diagonal SE mouth (`久敬庄路斜口`)**
     in the selected **`2023-01`** street-view epoch (`F06-DK-F` & `F06-DK-R`):
     - Retains the underlying East-mouth north-branch roadbed east of `X = -5167.2` as a temporarily enclosed road
       corridor (never permanently erasing the planned road alignment for other epochs), separated by the `2023-01`
       construction hoarding plinth (`Z = 0.15 m`, `0.0 m2` asphalt overlap).
     - Erects the `2023-01` dark-green corrugated steel construction hoarding (`深绿彩钢施工围挡`) + low white/cyan
       isolation barriers across the closed East-mouth north-branch throat (`X ≈ -5168.8, Y in [-9803.2, -9780.0]`),
       turning SE as `2.65 m` silver-grey sheet-metal construction hoarding (`银灰彩钢施工围挡`, `F06-DK-F` right &
       `F06-DK-R` center) along the north sidewalk of the open diagonal `久敬庄路`, with the tall silver HV lattice
       transmission tower (`(-5108.0, -9808.5)`) rising behind the hoarding (`F06-DK-R`).
     - Models the **open diagonal SE mouth (`久敬庄路斜口`, `(-5176.5, -9813.2) -> (-5135.0, -9825.5) -> (-5001.0, -9881.5)`)**
       with active `2023-01` yellow center divider line, WNW stop line, East-throat N-S zebra crosswalk, dual-curb
       brick-red non-motorized bike strips, orange-yellow curbstones, and the SE-corner light-brick compound wall
       featuring a fan-shaped blue-and-white landscape mural (`F06-DK-F` left).
     - Places all East-mouth vehicles and e-bikes strictly within the `2023-01` drivable open diagonal alignment
       (relocating BJ09's `(-5152.0, -9811.2)` car out of the hoarded-off north branch onto the open diagonal mouth).
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import LineString, Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.storefront import display as storefront_display
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian

X_MIN, Y_MIN, X_MAX, Y_MAX = -6000.0, -10000.0, -5000.0, -9000.0
EPOCH_SELECTED = "2023-01"

# Full-tile N-S corridor stations from Y = -10000.0 south seam to Y = -9001.0 north boundary (`Z = 0.00 m` ground level!)
WY_N = (
    -10000.0, -9940.0, -9848.93, -9812.0, -9796.5,
    -9699.25, -9677.44, -9570.0, -9543.0, -9527.0,
    -9377.0, -9220.0, -9106.0, -9001.0,
)

WY_WA_S = (-10000.0, -9940.0, -9848.93, -9812.0, -9796.5, -9699.25, -9677.44, -9570.0, -9543.0, -9526.2)
CX_WA_S = (-5226.331, -5228.595, -5232.016, -5233.373, -5233.988, -5237.650, -5238.480, -5242.560, -5243.500, -5244.200)

CX_WM = (
    -5214.996, -5217.260, -5220.702, -5222.691, -5223.571,
    -5228.940, -5230.140, -5236.020, -5237.634, -5240.162,
    -5244.250, -5244.580, -5244.840, -5245.100,
)
CX_EM = (
    -5184.319, -5186.642, -5190.167, -5191.636, -5192.217,
    -5195.957, -5196.800, -5200.960, -5202.000, -5202.583,
    -5208.550, -5214.200, -5218.530, -5222.400,
)
CX_EA = (
    -5174.800, -5177.120, -5180.650, -5182.120, -5182.700,
    -5186.440, -5187.280, -5191.440, -5192.480, -5193.080,
    -5199.050, -5203.200, -5206.500, -5210.200,
)

W_WA, W_WM, W_EM, W_EA = 7.00, 11.00, 11.00, 6.00
SEAM_BEARINGS = {"wa": 177.84, "wm": 177.84, "em": 357.78, "ea": 358.24}

# `2023-01` East-mouth construction hoarding & open diagonal Jiujingzhuang Rd control polylines (`F06-DK-F/R`):
JIUJING_DIAG_OPEN_PTS = [
    (-5177.5, -9813.2),
    (-5158.0, -9817.6),
    (-5135.0, -9825.5),
    (-5075.0, -9850.5),
    (-5001.0, -9881.5),
]
HOARD_GREEN_NORTH_BRANCH_PTS = [
    (-5170.2, -9780.0),
    (-5169.1, -9788.5),
    (-5168.7, -9803.2),
]
HOARD_SILVER_DIAG_NORTH_PTS = [
    (-5168.7, -9803.2),
    (-5156.0, -9808.8),
    (-5135.0, -9816.2),
    (-5075.0, -9841.2),
    (-5005.0, -9870.5),
]
SE_MURAL_WALL_PTS = [
    (-5167.2, -9825.2),
    (-5153.5, -9828.6),
    (-5136.0, -9835.2),
]

# Exact 16-vertex OSM polygon for `国际电商大厦` (`w1025443574`, NEVER translated!)
ECOMMERCE_TOWER_PTS = [
    (-5552.34, -9582.30), (-5475.38, -9605.85), (-5455.94, -9542.71), (-5359.55, -9570.66),
    (-5361.89, -9526.93), (-5366.29, -9519.67), (-5374.32, -9512.44), (-5374.07, -9508.29),
    (-5465.01, -9481.12), (-5473.57, -9481.90), (-5479.01, -9485.26), (-5483.15, -9488.11),
    (-5492.99, -9488.11), (-5501.81, -9494.06), (-5544.30, -9559.27), (-5552.34, -9582.30),
]


def _interp_series(ys_ref: tuple[float, ...], xs_ref: tuple[float, ...], wy: float) -> float:
    if wy <= ys_ref[0]:
        slope = (xs_ref[1] - xs_ref[0]) / (ys_ref[1] - ys_ref[0])
        return xs_ref[0] + (wy - ys_ref[0]) * slope
    if wy >= ys_ref[-1]:
        slope = (xs_ref[-1] - xs_ref[-2]) / (ys_ref[-1] - ys_ref[-2])
        return xs_ref[-1] + (wy - ys_ref[-1]) * slope
    for i in range(len(ys_ref) - 1):
        y0, y1 = ys_ref[i], ys_ref[i + 1]
        if y0 <= wy <= y1:
            t = (wy - y0) / (y1 - y0)
            return xs_ref[i] + t * (xs_ref[i + 1] - xs_ref[i])
    return xs_ref[-1]


def interp_n(table: tuple[float, ...], wy: float) -> float:
    if len(table) == len(WY_WA_S):
        return _interp_series(WY_WA_S, table, wy)
    return _interp_series(WY_N, table, wy)


def _lane_poly(ys_ref: tuple[float, ...], xs_ref: tuple[float, ...], width: float, south_bearing_deg: float) -> Polygon:
    """Extend lane 15 m south of Y=-10000 along exact seam bearing before flat-buffering & tile clipping."""
    rad = math.radians(south_bearing_deg)
    ux, uy = math.sin(rad), math.cos(rad)
    if uy < 0:
        ux, uy = -ux, -uy
    dx_n = ux / uy
    pts = [(xs_ref[0] - 15.0 * dx_n, -10015.0)]
    for wy, cx in zip(ys_ref, xs_ref):
        pts.append((cx, wy))
    return LineString(pts).buffer(0.5 * width, cap_style="flat", join_style="mitre")


def _gap_poly(left_fn, right_fn, y_list: list[float]) -> Polygon:
    pts_a = [(left_fn(wy), wy) for wy in y_list]
    pts_b = [(right_fn(wy), wy) for wy in reversed(y_list)]
    return Polygon(pts_a + pts_b).buffer(0)


def _offset_polyline(pts: list[tuple[float, float]], off_left: float) -> list[tuple[float, float]]:
    out = []
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - px, pts[1][1] - py
        elif i == n - 1:
            dx, dy = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        ln = math.hypot(dx, dy)
        nx, ny = -dy / ln, dx / ln
        out.append((px + nx * off_left, py + ny * off_left))
    return out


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


def _arch_guardrail_run(root, x_fn, y0: float, y1: float, rail_white: int, rail_base: int, paint_gore: int) -> None:
    panel_len = 3.00
    n_panels = max(1, int(round((y1 - y0) / panel_len)))
    dy = (y1 - y0) / n_panels
    for p_idx in range(n_panels):
        wy0 = y0 + p_idx * dy
        wy1 = wy0 + dy
        wx0 = x_fn(wy0)
        wx1 = x_fn(wy1)
        root.box((wx0, wy0, 0.045), (0.34, 0.22, 0.09), rail_base)
        root.cylinder((wx0, wy0, 0.09), (wx0, wy0, 1.06), 0.036, rail_white, segments=8)
        if p_idx % 4 == 0:
            root.box((wx0 + 0.12, wy0, 0.36), (0.06, 0.08, 0.66), rail_white)
            root.box((wx0 + 0.125, wy0, 0.58), (0.064, 0.084, 0.10), paint_gore)
        root.beam((wx0, wy0, 0.18), (wx1, wy1, 0.18), 0.045, 0.045, rail_white)
        root.beam((wx0, wy0, 0.98), (wx1, wy1, 0.98), 0.050, 0.050, rail_white)
        for h_i in range(6):
            tm = (h_i + 0.5) / 6.0
            mx, my = wx0 + tm * (wx1 - wx0), wy0 + tm * (wy1 - wy0)
            root.box((mx, my, 0.56), (0.024, 0.24, 0.74), rail_white)


def build_road(ir, root) -> None:
    rng = Random(290406)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"NYN_R_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4c4f54", rough=0.83, kind="asphalt")
    asphalt_brt = mat("AsphaltBRT", "#45494f", rough=0.81, kind="asphalt")
    asphalt_aux = mat("AsphaltAux", "#54575c", rough=0.84, kind="asphalt")
    asphalt_enclosed = mat("AsphaltNorthBranchEnclosed", "#5e6063", rough=0.88, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#7b463f", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#414348", rough=0.78, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3c3e43", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#27282a", rough=0.56)
    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    apron_conc = mat("LotApron", "#7c7870", rough=0.86)
    park_ground = mat("ParkEarth", "#6d6555", rough=0.92)
    sidewalk_paver = mat("SidewalkPaver", "#949089", rough=0.78)
    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    curb_orange = mat("CurbWarnOrange", "#c68934", rough=0.68, kind="paint")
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

    # 1. Subgrade base across full 1000 m N-S corridor (`Z in [-0.36, -0.008]`)
    _box_w(root, -5660.0, -5001.0, -9999.9, -9000.5, -0.36, -0.008, subgrade, margin=0.05)

    # 2. Unified 2D Shapely Road Network (`Z = 0.00 m`, epoch `2023-01` verified via `BD_006 F06-DK-F/R`):
    ys_ext = [-10012.0, *WY_N]
    p_wa = _lane_poly(WY_WA_S, CX_WA_S, W_WA, SEAM_BEARINGS["wa"])
    p_wm = _lane_poly(WY_N, CX_WM, W_WM, SEAM_BEARINGS["wm"])
    p_em = _lane_poly(WY_N, CX_EM, W_EM, SEAM_BEARINGS["em"])
    p_ea = _lane_poly(WY_N, CX_EA, W_EA, SEAM_BEARINGS["ea"])

    p_brt = _gap_poly(
        lambda wy: interp_n(CX_WM, wy) + 0.5 * W_WM - 0.08,
        lambda wy: interp_n(CX_EM, wy) - 0.5 * W_EM + 0.08,
        ys_ext,
    )

    # A) Tongjiu Rd West (`X <= -5171.5`, open two-way arterial) + unified Nanyuan Rd intersection box (`[-5245, -5171.2]`):
    p_tongjiu_w_eb = LineString([
        (-5572.34, -9827.04), (-5270.92, -9816.11), (-5233.37, -9813.62), (-5173.5, -9811.2),
    ]).buffer(5.6, cap_style="flat")
    p_tongjiu_w_wb = LineString([
        (-5173.5, -9795.4), (-5233.99, -9797.42), (-5573.49, -9809.41),
    ]).buffer(5.6, cap_style="flat")
    p_tongjiu_box = shapely_box(-5245.0, -9820.2, -5171.2, -9789.0)

    # B) East Mouth — Explicit separation between:
    #    (i) Open Diagonal SE Mouth (`久敬庄路斜口`, active drivable road in `2023-01`, `F06-DK-F` & `F06-DK-R`),
    #        plus the preserved OSM southern slip (`w260653`, `(-5181.5, -9850.77) -> (-5135.0, -9862.5) -> (-5001.0, -9895.5)`).
    #    (ii) Hoarded-Off East-Mouth North Branch (`通久路东延北支`, `w1029540326 / w152637089` east of `X = -5166.5`),
    #         retained as an underlying enclosed roadbed behind the `2023-01` hoarding plinth (so temporary construction
    #         closure is NEVER misrepresented as permanent road deletion across all epochs!).
    p_jiujing_diag_open = LineString(JIUJING_DIAG_OPEN_PTS).buffer(6.2, cap_style="flat", join_style="round")
    p_east_open_throat = Polygon([
        (-5179.0, -9822.0), (-5170.5, -9803.6), (-5156.0, -9810.5),
        (-5132.0, -9833.5), (-5152.0, -9856.5), (-5177.5, -9846.0),
    ]).buffer(0)
    p_jiujing_se_osm = LineString([(-5181.5, -9850.77), (-5135.0, -9862.5), (-5001.0, -9895.5)]).buffer(4.6, cap_style="flat")

    # Raised `Z = 0.15 m` hoarding & north-curb sidewalk exclusion strip (`0.0 m2` overlap between hoarding and `Z = 0` asphalt!)
    p_hoard_strip = unary_union([
        LineString(HOARD_GREEN_NORTH_BRANCH_PTS).buffer(2.15, cap_style="square", join_style="mitre"),
        LineString(HOARD_SILVER_DIAG_NORTH_PTS).buffer(2.20, cap_style="flat", join_style="mitre"),
    ])

    p_north_branch_eb_raw = LineString([(-5165.8, -9809.5), (-5132.41, -9810.91), (-5077.56, -9817.05), (-5000.0, -9848.5)]).buffer(5.4, cap_style="flat")
    p_north_branch_wb_raw = LineString([(-5000.0, -9830.0), (-5066.92, -9801.47), (-5106.10, -9794.30), (-5165.8, -9794.8)]).buffer(5.4, cap_style="flat")

    # C) Slip & Northern Diverge (`F06-BF-F/R`):
    p_slip_nb = LineString([(-5195.96, -9703.5), (-5192.0, -9689.0), (-5187.28, -9674.5)]).buffer(4.2, cap_style="flat")
    p_dahongmen_nw = LineString([
        (-5243.50, -9545.5), (-5246.20, -9527.5), (-5262.0, -9520.2), (-5360.0, -9491.8), (-5500.05, -9450.89), (-5565.0, -9432.0),
    ]).buffer(5.2, cap_style="flat", join_style="round")
    p_sb_diverge_tie = LineString([(-5240.8, -9518.0), (-5243.8, -9535.0), (-5243.5, -9550.0)]).buffer(4.0, cap_style="flat")
    p_north_sb_slip = LineString([(-5284.0, -9095.0), (-5252.21, -9331.16), (-5244.25, -9377.05)]).buffer(4.0, cap_style="flat")
    p_north_nb_slip = LineString([(-5208.55, -9373.67), (-5201.81, -9327.28)]).buffer(3.8, cap_style="flat")
    p_ne_branch = LineString([(-5195.23, -9513.15), (-5185.72, -9507.62), (-5109.02, -9298.58)]).buffer(4.4, cap_style="flat")

    main_poly = unary_union([p_wm, p_em, p_tongjiu_w_eb, p_tongjiu_w_wb, p_tongjiu_box]).difference(p_hoard_strip).intersection(tile_clip)
    brt_poly = p_brt.difference(main_poly).intersection(tile_clip)
    open_aux_poly = unary_union([
        p_wa, p_ea, p_jiujing_diag_open, p_east_open_throat, p_jiujing_se_osm, p_slip_nb,
        p_dahongmen_nw, p_sb_diverge_tie, p_north_sb_slip, p_north_nb_slip, p_ne_branch,
    ]).difference(unary_union([main_poly, brt_poly, p_hoard_strip])).intersection(tile_clip)

    # Underlying enclosed north-branch roadbed preserved behind the `2023-01` construction hoarding:
    enclosed_north_branch_poly = unary_union([p_north_branch_eb_raw, p_north_branch_wb_raw]).difference(
        unary_union([main_poly, brt_poly, open_aux_poly, p_hoard_strip.buffer(0.25), p_jiujing_diag_open.buffer(2.5)])
    ).intersection(tile_clip)

    all_road_poly = unary_union([main_poly, brt_poly, open_aux_poly, enclosed_north_branch_poly]).intersection(tile_clip)

    root.extrude_shapely(main_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(brt_poly, -0.05, 0.0, asphalt_brt, top_mat=asphalt_brt)
    root.extrude_shapely(open_aux_poly, -0.05, 0.0, asphalt_aux, top_mat=asphalt_aux)
    if not enclosed_north_branch_poly.is_empty:
        root.extrude_shapely(enclosed_north_branch_poly, -0.05, 0.0, asphalt_enclosed, top_mat=asphalt_enclosed)

    # Brick-red non-motorized bike strips along East Aux AND along BOTH curbs of the open diagonal `久敬庄路` (`F06-DK-F` & `F06-DK-R`!)
    diag_n_red = LineString(_offset_polyline(JIUJING_DIAG_OPEN_PTS[1:], 4.75)).buffer(1.25, cap_style="flat")
    diag_s_red = LineString(_offset_polyline(JIUJING_DIAG_OPEN_PTS[1:], -4.75)).buffer(1.25, cap_style="flat")
    east_throat_bike_box = shapely_box(-5175.8, -9821.0, -5171.8, -9816.2)
    red_aux = unary_union([
        _gap_poly(lambda wy: interp_n(CX_EA, wy) + 0.35, lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA - 0.12, [-9999.5, -9856.0]),
        _gap_poly(lambda wy: interp_n(CX_EA, wy) + 0.35, lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA - 0.12, [-9786.0, -9520.0]),
        _gap_poly(lambda wy: interp_n(CX_EA, wy) + 0.35, lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA - 0.12, [-9502.0, -9005.0]),
        diag_n_red,
        diag_s_red,
        east_throat_bike_box,
    ]).intersection(open_aux_poly.buffer(-0.06))
    root.extrude_shapely(red_aux, -0.02, 0.0014, asphalt_bike_red, top_mat=asphalt_bike_red)

    # 3. Curbs, Main-Service Dividers & Planted Central BRT Median Islands (`F06-JJ-F` & `F06-BF-F`!)
    div_segs_w = ([-10000.0, -9821.5], [-9787.5, -9548.0])
    div_segs_e = ([-10000.0, -9856.0], [-9844.0, -9821.5], [-9787.5, -9704.5], [-9673.5, -9376.0], [-9325.0, -9002.0])
    div_segs_brt = ([-9996.0, -9822.0], [-9787.0, -9540.0], [-9510.0, -9005.0])

    wdiv_curb = unary_union([
        _gap_poly(lambda wy: interp_n(CX_WA_S, wy) + 0.5 * W_WA, lambda wy: interp_n(CX_WM, wy) - 0.5 * W_WM, s)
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
        _gap_poly(
            lambda wy: interp_n(CX_WM, wy) + 0.5 * W_WM + 0.35,
            lambda wy: interp_n(CX_WM, wy) + 0.5 * W_WM + 1.85,
            s,
        )
        for s in div_segs_brt
    ]).difference(main_poly.buffer(0.05)).intersection(tile_clip)

    tj_med = unary_union([
        LineString([(-5570.0, -9818.2), (-5247.0, -9805.8)]).buffer(2.1, cap_style="flat"),
        LineString([(-5162.0, -9802.4), (-5072.0, -9809.2), (-5002.0, -9839.0)]).buffer(1.8, cap_style="flat"),
    ]).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)

    all_div_curb = unary_union([wdiv_curb, ediv_curb, cmed_curb, tj_med])
    root.extrude_shapely(all_div_curb, -0.01, 0.15, curb_granite, top_mat=curb_granite)
    div_soil = all_div_curb.buffer(-0.22).intersection(apron_clip)
    if not div_soil.is_empty:
        root.extrude_shapely(div_soil, 0.0, 0.175, hedge_soil, top_mat=hedge_soil)

    # Continuous East & West Sidewalks + Diagonal Mouth Sidewalks & `2023-01` Hoarding Plinth (`Z = 0.15 m`)
    ys_full = list(WY_N)
    ys_wa = list(WY_WA_S)
    sw_west_s = _gap_poly(lambda wy: interp_n(CX_WA_S, wy) - 0.5 * W_WA - 3.8, lambda wy: interp_n(CX_WA_S, wy) - 0.5 * W_WA, ys_wa)
    sw_west_n = _gap_poly(lambda wy: interp_n(CX_WM, wy) - 0.5 * W_WM - 4.2, lambda wy: interp_n(CX_WM, wy) - 0.5 * W_WM, [-9526.0, -9377.0, -9106.0, -9001.0])
    sw_east = _gap_poly(lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA, lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA + 4.4, ys_full)
    sw_branches = unary_union([
        p_tongjiu_w_eb.buffer(3.5), p_tongjiu_w_wb.buffer(3.5),
        p_jiujing_diag_open.buffer(3.4), p_jiujing_se_osm.buffer(3.0),
        p_dahongmen_nw.buffer(3.4), p_hoard_strip,
    ]).difference(all_road_poly)
    sw_union = unary_union([sw_west_s, sw_west_n, sw_east, sw_branches]).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    root.extrude_shapely(sw_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    # Orange-yellow painted curbstones along BOTH curbs of the open diagonal `久敬庄路` (`F06-DK-F` foreground!)
    for off_curb in (6.32, -6.32):
        c_pts = _offset_polyline(JIUJING_DIAG_OPEN_PTS[1:4], off_curb)
        for (cx0, cy0), (cx1, cy1) in zip(c_pts, c_pts[1:]):
            root.beam((cx0, cy0, 0.152), (cx1, cy1, 0.152), 0.20, 0.016, curb_orange)

    tactile_e = _gap_poly(
        lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA + 1.55,
        lambda wy: interp_n(CX_EA, wy) + 0.5 * W_EA + 1.90,
        ys_full,
    ).intersection(sw_union.buffer(-0.20))
    root.extrude_shapely(tactile_e, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    raw_apron = shapely_box(-5650.0, -9999.6, -5002.0, -9001.0)
    clean_apron = raw_apron.difference(
        unary_union([all_road_poly.buffer(0.18), sw_union.buffer(0.04), all_div_curb])
    ).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.135, apron_conc, top_mat=apron_conc)
    park_patch = shapely_box(-5162.0, -9905.0, -5005.0, -9050.0).intersection(clean_apron.buffer(-0.8))
    if not park_patch.is_empty:
        root.extrude_shapely(park_patch, 0.135, 0.145, park_ground, top_mat=park_ground)

    # 4. Road Wear, Crack Seals, Manholes & Markings (including active `2023-01` diagonal mouth markings!)
    nb_yaw = math.pi * 0.5 + 0.036
    for wx_r, wy_r, sd in ((-5189.0, -9880.0, 29061), (-5198.0, -9660.0, 29062), (-5228.0, -9720.0, 29063), (-5208.0, -9420.0, 29065)):
        r_sc = root.child((wx_r, wy_r, 0.0), nb_yaw)
        worn_tracks(r_sc, -114.0, 140.0, (-3.65, 0.0, 3.65), asphalt_wear, seed=sd)
    crack_seals(
        root.child((-5188.0, -9900.0, 0.0), nb_yaw),
        ((-35.0, -1.9, 18.0, -1.6), (8.0, 1.5, 52.0, 1.8), (-15.0, 3.4, 30.0, 3.1)),
        tar_seam,
        seed=29064,
    )
    for _ in range(34):
        wy_p = rng.uniform(-9988.0, -9040.0)
        wx_p = interp_n(rng.choice((CX_EM, CX_WM)), wy_p) + rng.uniform(-4.6, 4.6)
        _box_w(root, wx_p - 0.9, wx_p + 0.9, wy_p - 2.6, wy_p + 2.6, 0.0, 0.0011, asphalt_patch)
    for wx_m, wy_m in ((-5186.5, -9902.0), (-5194.2, -9705.0), (-5228.8, -9704.0), (-5201.0, -9560.0), (-5207.0, -9420.0)):
        iron_cover(root, wx_m, wy_m, cast_iron, drain_pit)

    # Active `2023-01` markings on the open diagonal `久敬庄路` (`F06-DK-F` & `F06-DK-R`!) — ZERO active markings inside hoarded north branch!
    diag_mark_pts = [(-5167.2, -9815.4), (-5135.0, -9825.5), (-5075.0, -9850.5), (-5005.0, -9879.8)]
    for (mx0, my0), (mx1, my1) in zip(diag_mark_pts, diag_mark_pts[1:]):
        root.beam((mx0, my0, 0.0036), (mx1, my1, 0.0036), 0.15, 0.003, paint_gore)
    for off_ln in (3.45, -3.45):
        e_pts = _offset_polyline(diag_mark_pts, off_ln)
        for (ex0, ey0), (ex1, ey1) in zip(e_pts, e_pts[1:]):
            root.beam((ex0, ey0, 0.0035), (ex1, ey1, 0.0035), 0.12, 0.003, paint_white)
    # WNW approach stop line on open diagonal mouth (`X ≈ -5167.2`, `F06-DK-F`!) + East-throat N-S zebra crosswalk (`F06-DK-R`!)
    root.beam((-5168.4, -9811.4, 0.0036), (-5167.2, -9815.3, 0.0036), 0.38, 0.003, paint_white)
    yz_e = -9820.4
    while yz_e + 0.55 <= -9804.0:
        _quad_w(root, -5175.4, -5172.0, yz_e, yz_e + 0.55, 0.0036, paint_white)
        yz_e += 1.12

    junction_zones = ((-9821.0, -9787.0),)
    for k_seg in range(110):
        wy_a = -9998.0 + k_seg * 9.0
        wy_b = wy_a + 3.8
        if wy_b > -9006.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if any(ja <= ym <= jb for ja, jb in junction_zones):
            continue
        em_c = interp_n(CX_EM, ym)
        wm_c = interp_n(CX_WM, ym)
        brt_w = wm_c + 0.5 * W_WM + 2.25
        brt_e = em_c - 0.5 * W_EM - 0.55
        brt_mid = 0.5 * (brt_w + brt_e)
        for off in (-1.83, 1.83):
            _quad_w(root, em_c + off - 0.075, em_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
            _quad_w(root, wm_c + off - 0.075, wm_c + off + 0.075, wy_a, wy_b, 0.0034, paint_faded)
        _quad_w(root, brt_mid - 0.08, brt_mid + 0.08, wy_a, wy_b, 0.0035, paint_gore)
        _quad_w(root, brt_e - 0.14, brt_e, wy_a, wy_b + 1.4, 0.0035, paint_gore)
        _quad_w(root, brt_w, brt_w + 0.14, wy_a, wy_b + 1.4, 0.0035, paint_gore)

    for k_ed in range(50):
        wy0 = -9999.5 + k_ed * 19.8
        wy1 = min(-9005.0, wy0 + 19.8)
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

    for wy_cw, is_south_side, full_across in ((-9821.0, True, True), (-9787.5, False, True), (-9868.0, False, False), (-9545.0, False, False)):
        em_c = interp_n(CX_EM, wy_cw)
        ea_c = interp_n(CX_EA, wy_cw)
        wm_c = interp_n(CX_WM, wy_cw)
        wa_c = interp_n(CX_WA_S, wy_cw) if wy_cw <= -9527.0 else (wm_c - 8.5)
        if is_south_side:
            _quad_w(root, em_c - 5.3, em_c + 5.3, wy_cw - 3.0, wy_cw - 2.55, 0.0036, paint_white)
            _quad_w(root, ea_c - 2.8, ea_c + 2.8, wy_cw - 3.0, wy_cw - 2.55, 0.0036, paint_white)
        else:
            _quad_w(root, wm_c - 5.3, wm_c + 5.3, wy_cw + 2.55, wy_cw + 3.0, 0.0036, paint_white)
            if wy_cw <= -9530.0:
                _quad_w(root, wa_c - 3.2, wa_c + 3.2, wy_cw + 2.55, wy_cw + 3.0, 0.0036, paint_white)
        if full_across:
            xz = wa_c - 3.1
            while xz + 0.50 <= ea_c + 2.7:
                _quad_w(root, xz, xz + 0.50, wy_cw - 1.70, wy_cw + 1.70, 0.0036, paint_white)
                xz += 1.04
        else:
            for c_mid, hw_c in ((wm_c, 5.1), (em_c, 5.1)):
                xz = c_mid - hw_c
                while xz + 0.50 <= c_mid + hw_c:
                    _quad_w(root, xz, xz + 0.50, wy_cw - 1.55, wy_cw + 1.55, 0.0036, paint_white)
                    xz += 1.04

    for wy_ar in (-9861.0, -9832.0, -9537.0):
        for lx_off in (-3.6, 0.0, 3.6):
            ax_c = interp_n(CX_WM, wy_ar) + lx_off
            _quad_w(root, ax_c - 0.14, ax_c + 0.14, wy_ar, wy_ar + 4.2, 0.0036, paint_white)
            root.prism([(ax_c - 0.45, wy_ar + 0.9), (ax_c + 0.45, wy_ar + 0.9), (ax_c, wy_ar - 0.4)], 0.0, 0.0036, paint_white)
            bx_c = interp_n(CX_EM, wy_ar - 6.0) + lx_off
            _quad_w(root, bx_c - 0.14, bx_c + 0.14, wy_ar - 10.2, wy_ar - 6.0, 0.0036, paint_white)
            root.prism([(bx_c - 0.45, wy_ar - 6.9), (bx_c + 0.45, wy_ar - 6.9), (bx_c, wy_ar - 5.6)], 0.0, 0.0036, paint_white)

    g_tip, g_base = -9689.0, -9673.5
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

    for wx_b, wy_b in ((interp_n(CX_EM, -9673.2) + 5.85, -9673.2), (interp_n(CX_WM, -9548.5) - 6.1, -9548.5)):
        for ring_i in range(4):
            z_r0 = ring_i * 0.23
            root.cylinder((wx_b, wy_b, z_r0), (wx_b, wy_b, z_r0 + 0.21), 0.40, barrel_yellow, segments=14)
            root.cylinder((wx_b, wy_b, z_r0 + 0.21), (wx_b, wy_b, z_r0 + 0.23), 0.37, barrel_black, segments=14)
        root.cylinder((wx_b, wy_b, 0.42), (wx_b, wy_b, 0.56), 0.406, paint_gore, segments=14)

    # 5. DUAL-SIDE White Round-Arch BRT Guardrails (`双侧白色圆拱护栏`)
    for y_s0, y_s1 in ((-9999.0, -9871.0), (-9865.0, -9822.0), (-9786.0, -9548.0), (-9542.0, -9008.0)):
        _arch_guardrail_run(root, lambda wy: interp_n(CX_EM, wy) - 5.58, y_s0, y_s1, rail_white, rail_base, paint_gore)
        _arch_guardrail_run(root, lambda wy: interp_n(CX_WM, wy) + 5.58, y_s0, y_s1, rail_white, rail_base, paint_gore)


def build_blocks(ir, root) -> None:
    p = {
        "ec_glass": ir.mat("NYN_B_EcomGlass", "#2c3e4d", kind="facade_glass", rough=0.07, metal=0.26),
        "ec_stone": ir.mat("NYN_B_EcomWarmStone", "#dfd2bc", kind="stone", rough=0.60),
        "ec_trim": ir.mat("NYN_B_EcomTrim", "#424952", kind="metal", rough=0.38, metal=0.48),
        "silo_silver": ir.mat("NYN_B_SiloSilver", "#aeb6be", kind="metal", rough=0.35, metal=0.52),
        "sign_red": ir.mat("NYN_B_SignRed", "#be2e26", kind="paint", rough=0.40),
        "sign_blue": ir.mat("NYN_B_SignBlue", "#1858a8", kind="paint", rough=0.36),
        "sign_green": ir.mat("NYN_B_SignGreen", "#1f6840", kind="paint", rough=0.42),
        "sign_white": ir.mat("NYN_B_SignWhite", "#f0efe9", kind="paint", rough=0.34),
        "res_ivory": ir.mat("NYN_B_ResIvory", "#e1d9ca", kind="plain", rough=0.72),
        "res_sand": ir.mat("NYN_B_ResSand", "#d3c6b2", kind="plain", rough=0.72),
        "res_grey": ir.mat("NYN_B_IndGrey", "#c5c6c4", kind="plain", rough=0.74),
        "res_trim": ir.mat("NYN_B_ResTrim", "#9f9a90", kind="plain", rough=0.76),
        "res_plinth": ir.mat("NYN_B_ResPlinth", "#5a5854", kind="stone", rough=0.82),
        "res_glass": ir.mat("NYN_B_ResGlass", "#344756", kind="facade_glass", rough=0.10),
        "wall_white": ir.mat("NYN_B_CompoundWhite", "#e4e5e2", kind="plain", rough=0.68),
        "wall_coping": ir.mat("NYN_B_WallCoping", "#54585d", kind="stone", rough=0.75),
        "wall_mesh_dk": ir.mat("NYN_B_DustWallDark", "#3a3e40", kind="plain", rough=0.86),
        "hoard_green": ir.mat("NYN_B_ParkHoardGreen", "#245c3f", kind="paint", rough=0.56),
        "hoard_silver": ir.mat("NYN_B_ConstHoardSilver", "#bfc4c8", kind="metal", rough=0.46, metal=0.44),
        "hoard_cyan": ir.mat("NYN_B_BarrierCyan", "#4b8c7c", kind="paint", rough=0.48),
        "mural_blue": ir.mat("NYN_B_MuralPorcelainBlue", "#7b93a8", kind="plain", rough=0.45),
        "pier_brick": ir.mat("NYN_B_PierBuffBrick", "#cbb99f", kind="stone", rough=0.72),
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

    # 1. `国际电商大厦` (`OSM w1025443574`) on its EXACT 16-vertex OSM world footprint!
    ec_poly = Polygon(ECOMMERCE_TOWER_PTS).buffer(0)
    root.extrude_shapely(ec_poly, 0.14, 18.5, p["ec_stone"], top_mat=p["ec_stone"])
    for kz_ec in range(3):
        z0_b = 4.2 + kz_ec * 4.4
        band_ring = ec_poly.buffer(0.08).difference(ec_poly.buffer(-0.45))
        root.extrude_shapely(band_ring, z0_b, z0_b + 2.5, p["ec_glass"], top_mat=p["ec_stone"])
    ec_upper = ec_poly.buffer(-6.0)
    if not ec_upper.is_empty:
        root.extrude_shapely(ec_upper, 18.5, 44.5, p["ec_glass"], top_mat=p["ec_stone"])
        for fz in range(22, 44, 4):
            ring = ec_upper.buffer(0.22).difference(ec_upper.buffer(-0.3))
            root.extrude_shapely(ring, float(fz) - 0.18, float(fz) + 0.18, p["ec_stone"], top_mat=p["ec_stone"])
    root.box((-5398.0, -9552.0, 46.0), (26.0, 0.6, 2.8), p["ec_trim"], local_yaw=0.28)
    root.text_3d("国际电商大厦", (-5397.5, -9552.5, 46.1), 1.65, p["sign_red"], local_yaw=0.28, max_width=23.0, bold=True, depth=0.10)

    root.cylinder((-5284.0, -9624.0, 0.14), (-5284.0, -9624.0, 15.8), 11.5, p["silo_silver"], segments=24)
    root.cylinder((-5284.0, -9624.0, 15.8), (-5284.0, -9624.0, 16.3), 11.8, p["ec_trim"], segments=24)
    _box_w(root, -5318.0, -5288.0, -9636.0, -9612.0, 0.14, 13.5, p["ec_stone"])

    # 2. Full-Corridor Central Trolleybus Overhead Catenary (`Y = -9998 .. -9015`)
    mast_ys = tuple(float(y) for y in range(-9976, -9010, 44) if not (-9822 <= y <= -9786))
    for wy in mast_ys:
        mx = 0.5 * (interp_n(CX_WM, wy) + 0.5 * W_WM + interp_n(CX_EM, wy) - 0.5 * W_EM)
        root.box((mx, wy, 0.08), (0.46, 0.46, 0.22), p["res_plinth"])
        root.cylinder((mx, wy, 0.15), (mx, wy, 7.55), 0.13, p["cat_steel"], segments=10, r2=0.085)
        root.beam((mx - 5.8, wy, 6.18), (mx + 5.8, wy, 6.18), 0.075, 0.09, p["cat_steel"])
        root.beam((mx, wy, 7.12), (mx + 5.2, wy, 6.21), 0.035, 0.035, p["cat_steel"])
        root.beam((mx, wy, 7.12), (mx - 5.2, wy, 6.21), 0.035, 0.035, p["cat_steel"])
        for tr_dx in (-3.25, 3.25):
            root.beam((mx + tr_dx - 0.45, wy, 5.72), (mx + tr_dx + 0.45, wy, 5.72), 0.032, 0.032, p["cat_insul"])
            root.cylinder((mx + tr_dx, wy, 5.72), (mx + tr_dx, wy, 6.18), 0.020, p["cat_steel"], segments=6)
    wire_ys = (-9999.5, *mast_ys, -9004.0)
    for tr_dx in (-3.25, 3.25):
        for y0, y1 in zip(wire_ys, wire_ys[1:]):
            mx0 = 0.5 * (interp_n(CX_WM, y0) + 0.5 * W_WM + interp_n(CX_EM, y0) - 0.5 * W_EM) + tr_dx
            mx1 = 0.5 * (interp_n(CX_WM, y1) + 0.5 * W_WM + interp_n(CX_EM, y1) - 0.5 * W_EM) + tr_dx
            for pdx in (-0.30, 0.30):
                root.cylinder((mx0 + pdx, y0, 5.56), (mx1 + pdx, y1, 5.56), 0.014, p["cat_wire"], segments=5, caps=False)

    # 3. `2023-01` East-Mouth North-Branch Construction Hoarding + Open Diagonal Mouth Walls (`BD_006 F06-DK-F/R`!):
    #    A) Dark-green corrugated construction hoarding closing the East-mouth north branch (`X ≈ -5168.8, Y in [-9803.2, -9780.0]`),
    #       with white steel trim, engineering notice boards, and low white/cyan metal safety railings on the `Z = 0.15 m` plinth:
    for (hx0, hy0), (hx1, hy1) in zip(HOARD_GREEN_NORTH_BRANCH_PTS, HOARD_GREEN_NORTH_BRANCH_PTS[1:]):
        seg_l = math.hypot(hx1 - hx0, hy1 - hy0)
        n_b = max(1, int(round(seg_l / 3.6)))
        for kb in range(n_b):
            ta, tb = kb / n_b, (kb + 1) / n_b
            ax, ay = hx0 + ta * (hx1 - hx0), hy0 + ta * (hy1 - hy0)
            bx, by = hx0 + tb * (hx1 - hx0), hy0 + tb * (hy1 - hy0)
            mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
            root.box((ax, ay, 1.42), (0.14, 0.14, 2.58), p["sign_white"])
            root.beam((ax, ay, 1.42), (bx, by, 1.42), 0.10, 2.48, p["hoard_green"])
            root.beam((ax, ay, 2.68), (bx, by, 2.68), 0.14, 0.06, p["sign_white"])
            if kb % 2 == 1:
                root.box((mx - 0.09, my, 1.56), (0.04, 1.65, 0.85), p["sign_white"])
                root.box((mx - 0.11, my, 1.56), (0.02, 1.45, 0.68), p["hoard_cyan"])
            # Front low white/cyan metal isolation railing (`F06-DK-R` left-center!)
            root.box((ax - 1.15, ay, 0.62), (0.05, 0.05, 0.94), p["sign_white"])
            root.beam((ax - 1.15, ay, 1.02), (bx - 1.15, by, 1.02), 0.04, 0.04, p["sign_white"])
            root.beam((ax - 1.15, ay, 0.28), (bx - 1.15, by, 0.28), 0.04, 0.04, p["hoard_cyan"])
            for kp in range(1, 7):
                u = kp / 7.0
                root.box((ax - 1.15 + u * (bx - ax), ay + u * (by - ay), 0.65), (0.02, 0.02, 0.72), p["hoard_cyan"])

    #    B) Continuous `2.65 m` silver-grey sheet-metal construction hoarding along the NORTH sidewalk of the open diagonal
    #       `久敬庄路` (`F06-DK-F` right & `F06-DK-R` center, separating open diagonal mouth from closed north branch!):
    for (sx0, sy0), (sx1, sy1) in zip(HOARD_SILVER_DIAG_NORTH_PTS, HOARD_SILVER_DIAG_NORTH_PTS[1:]):
        seg_l = math.hypot(sx1 - sx0, sy1 - sy0)
        n_b = max(1, int(round(seg_l / 4.0)))
        for kb in range(n_b):
            ta, tb = kb / n_b, (kb + 1) / n_b
            ax, ay = sx0 + ta * (sx1 - sx0), sy0 + ta * (sy1 - sy0)
            bx, by = sx0 + tb * (sx1 - sx0), sy0 + tb * (sy1 - sy0)
            root.box((ax, ay, 1.44), (0.14, 0.14, 2.60), p["ec_trim"])
            root.beam((ax, ay, 0.26), (bx, by, 0.26), 0.18, 0.24, p["res_plinth"])
            root.beam((ax, ay, 1.52), (bx, by, 1.52), 0.09, 2.34, p["hoard_silver"])
            root.beam((ax, ay, 2.70), (bx, by, 2.70), 0.13, 0.06, p["ec_trim"])

    #    C) SE-corner light-brick compound wall with fan-shaped blue-white porcelain landscape mural (`F06-DK-F` left foreground!):
    for idx_m, ((wx0, wy0), (wx1, wy1)) in enumerate(zip(SE_MURAL_WALL_PTS, SE_MURAL_WALL_PTS[1:])):
        root.box((wx0, wy0, 1.45), (0.44, 0.44, 2.62), p["wall_white"])
        root.beam((wx0, wy0, 0.36), (wx1, wy1, 0.36), 0.28, 0.44, p["res_plinth"])
        root.beam((wx0, wy0, 1.54), (wx1, wy1, 1.54), 0.22, 1.96, p["wall_white"])
        root.beam((wx0, wy0, 2.56), (wx1, wy1, 2.56), 0.30, 0.10, p["wall_coping"])
        if idx_m == 0:
            mx_f, my_f = 0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1)
            yaw_f = math.atan2(wy1 - wy0, wx1 - wx0)
            fan = root.child((mx_f, my_f, 1.62), yaw_f)
            fan.prism([(-1.35, 0.14), (1.35, 0.14), (1.95, 0.14), (-1.95, 0.14)], -0.35, 0.42, p["sign_white"])
            fan.box((0.0, 0.15, 0.06), (2.75, 0.04, 0.72), p["mural_blue"])
            fan.box((0.0, 0.165, 0.06), (2.35, 0.03, 0.50), p["sign_white"])

    # 4. Open Roadside Compound Walls & Park Hoarding (`F06-JJ-F/R` & `F06-BF-F/R`)
    def build_east_park_wall(y0: float, y1: float, green_panel: bool = True):
        step = 6.0
        yc = y0
        while yc + step <= y1:
            x0 = interp_n(CX_EA, yc) + 0.5 * W_EA + 4.45
            x1 = interp_n(CX_EA, yc + step) + 0.5 * W_EA + 4.45
            xm, ym = 0.5 * (x0 + x1), yc + 0.5 * step
            root.box((x0, yc, 1.32), (0.46, 0.46, 2.40), p["pier_brick"])
            root.box((x0, yc, 2.56), (0.54, 0.54, 0.10), p["wall_coping"])
            root.beam((x0, yc, 0.36), (x1, yc + step, 0.36), 0.28, 0.46, p["res_plinth"])
            panel_m = p["hoard_green"] if green_panel else p["wall_white"]
            root.beam((x0, yc, 1.48), (x1, yc + step, 1.48), 0.14, 1.82, panel_m)
            root.beam((x0, yc, 2.42), (x1, yc + step, 2.42), 0.24, 0.08, p["wall_coping"])
            if not green_panel and int(abs(yc)) % 18 == 0:
                root.box((xm - 0.10, ym, 1.52), (0.04, 3.2, 0.92), p["sign_blue"])
            yc += step

    def build_west_compound_wall(y0: float, y1: float, dark_dust_mesh: bool = False):
        step = 6.0
        yc = y0
        while yc + step <= y1:
            ref_t = CX_WA_S if yc <= -9527.0 else CX_WM
            hw_r = (0.5 * W_WA + 3.85) if yc <= -9527.0 else (0.5 * W_WM + 4.25)
            x0 = interp_n(ref_t, yc) - hw_r
            x1 = interp_n(ref_t, yc + step) - hw_r
            xm, ym = 0.5 * (x0 + x1), yc + 0.5 * step
            if dark_dust_mesh:
                root.box((x0, yc, 1.50), (0.20, 0.20, 2.75), p["ec_trim"])
                root.beam((x0, yc, 1.52), (x1, yc + step, 1.52), 0.12, 2.65, p["wall_mesh_dk"])
            else:
                root.box((x0, yc, 1.40), (0.42, 0.42, 2.55), p["wall_white"])
                root.box((x0, yc, 2.70), (0.50, 0.50, 0.09), p["wall_coping"])
                root.beam((x0, yc, 1.42), (x1, yc + step, 1.42), 0.20, 2.45, p["wall_white"])
                root.beam((x0, yc, 2.66), (x1, yc + step, 2.66), 0.28, 0.08, p["wall_coping"])
                if int(abs(yc)) % 18 == 0:
                    root.box((xm + 0.12, ym, 1.55), (0.04, 3.4, 0.96), p["sign_blue"])
                    root.box((xm + 0.13, ym, 1.55), (0.03, 3.1, 0.76), p["sign_white"])
            yc += step

    build_east_park_wall(-9918.0, -9860.0, green_panel=True)
    build_east_park_wall(-9780.0, -9706.0, green_panel=True)
    build_east_park_wall(-9670.0, -9522.0, green_panel=False)
    build_east_park_wall(-9496.0, -9030.0, green_panel=True)

    build_west_compound_wall(-9922.0, -9828.0, dark_dust_mesh=False)
    build_west_compound_wall(-9780.0, -9616.0, dark_dust_mesh=False)
    build_west_compound_wall(-9616.0, -9548.0, dark_dust_mesh=True)
    build_west_compound_wall(-9502.0, -9035.0, dark_dust_mesh=False)

    # High-voltage steel lattice transmission towers:
    #   1) SW open greenbelt (`(-5316, -9906)`, seen in `F06-JJ-R` right & `F06-DK-F` west horizon!)
    #   2) East-mouth north-branch enclosed wedge (`(-5108, -9808.5)`, prominently seen above hoarding in `F06-DK-R` upper-right!)
    def build_lattice_pylon(tx: float, ty: float, top_h: float = 34.0):
        for sx, sy in ((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0)):
            root.beam((tx + sx * 3.2, ty + sy * 3.2, 0.14), (tx + sx * 1.1, ty + sy * 1.1, 0.70 * top_h), 0.16, 0.16, p["cat_steel"])
            root.beam((tx + sx * 1.1, ty + sy * 1.1, 0.70 * top_h), (tx + sx * 0.45, ty + sy * 0.45, top_h), 0.12, 0.12, p["cat_steel"])
        for hz_r, hw_t, arm_w in ((0.29, 2.4, 0.0), (0.53, 1.60, 6.0), (0.72, 1.06, 7.4), (0.90, 0.66, 5.6)):
            hz = hz_r * top_h
            root.box((tx, ty, hz), (2 * hw_t, 2 * hw_t, 0.16), p["cat_steel"])
            if arm_w > 0.0:
                root.beam((tx - arm_w, ty, hz), (tx + arm_w, ty, hz), 0.14, 0.22, p["cat_steel"])

    build_lattice_pylon(-5316.0, -9906.0, top_h=34.0)
    build_lattice_pylon(-5108.0, -9808.5, top_h=37.0)

    # 5. Low-Key Warm Cream/Sand Commercial & Set-Back Buildings (`4` unobstructed `storefront.display` bays preserved)
    def low_commercial_block(wx0: float, wx1: float, wy0: float, wy1: float, n_fl: int, body_m: int, shop_base: int = 0, fascia_m: int | None = None):
        z_g = 3.65 if shop_base > 0 else 3.45
        fh = 3.15
        z_top = z_g + n_fl * fh
        _box_w(root, wx0, wx1, wy0, wy1, 0.0, 0.42, p["res_plinth"])
        if shop_base > 0:
            _box_w(root, wx0 + 3.10, wx1, wy0, wy1, 0.42, z_g, p["shop_wall"])
            _box_w(root, wx0, wx0 + 3.10, wy0, wy1, z_g - 0.24, z_g, p["res_plinth"])
            _quad_v(root, wx0 + 0.30, wy1 - 0.6, wx0 + 0.30, wy0 + 0.6, 0.18, z_g - 0.26, p["shop_glass"])
            tones = (p["shop_ochre"], p["sign_blue"], p["sign_green"], p["res_ivory"])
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
                _box_w(root, wx0 - 0.08, wx0 + 0.32, by_c - 0.46 * sp, by_c + 0.46 * sp, z_g - 0.72, z_g - 0.04, p["sign_green"] if si == 0 else p["sign_blue"])
        else:
            _box_w(root, wx0 + 0.20, wx1 - 0.20, wy0 + 0.20, wy1 - 0.20, 0.42, z_g, p["res_plinth"])
            if fascia_m is not None:
                _box_w(root, wx0 - 0.10, wx1 + 0.10, wy0 - 0.10, wy1 + 0.10, z_g - 0.55, z_g, fascia_m)

        _box_w(root, wx0 + 0.10, wx1 - 0.10, wy0 + 0.10, wy1 - 0.10, z_g, z_top, body_m)
        _box_w(root, wx0 - 0.22, wx1 + 0.22, wy0 - 0.22, wy1 + 0.22, z_top, z_top + 0.42, p["res_trim"])

        n_cx = max(3, int((wx1 - wx0 - 2.4) / 4.4))
        dx_c = (wx1 - wx0 - 2.4) / n_cx
        n_wy = max(3, int((wy1 - wy0 - 2.4) / 4.2))
        dy_w = (wy1 - wy0 - 2.4) / n_wy
        for fi in range(n_fl):
            fz0 = z_g + fi * fh
            _box_w(root, wx0 - 0.06, wx1 + 0.06, wy0 - 0.06, wy1 + 0.06, fz0 + fh - 0.16, fz0 + fh, p["res_trim"])
            for ky in range(n_wy):
                yw = wy0 + 1.2 + (ky + 0.5) * dy_w
                _quad_v(root, wx0 - 0.12, yw + 0.95, wx0 - 0.12, yw - 0.95, fz0 + 0.72, fz0 + 2.30, p["res_glass"])
                _quad_v(root, wx1 + 0.12, yw - 0.95, wx1 + 0.12, yw + 0.95, fz0 + 0.72, fz0 + 2.30, p["res_glass"])
            for ci in range(n_cx):
                cx_w = wx0 + 1.2 + (ci + 0.5) * dx_c
                _quad_v(root, cx_w - 1.15, wy0 - 0.12, cx_w + 1.15, wy0 - 0.12, fz0 + 0.72, fz0 + 2.30, p["res_glass"])
                _quad_v(root, cx_w + 1.15, wy1 + 0.12, cx_w - 1.15, wy1 + 0.12, fz0 + 0.72, fz0 + 2.30, p["res_glass"])

    low_commercial_block(-5167.2, -5132.0, -9991.0, -9963.0, 3, p["res_ivory"], shop_base=1)
    low_commercial_block(-5168.5, -5134.0, -9957.0, -9931.0, 4, p["res_sand"], shop_base=3)
    low_commercial_block(-5286.0, -5243.0, -9990.0, -9952.0, 4, p["res_ivory"])

    # Set-back SE block (`诚盛德电商大厦`, south of the open diagonal `久敬庄路` so it never blocks the diagonal corridor!)
    low_commercial_block(-5118.0, -5048.0, -9916.0, -9868.0, 4, p["ec_stone"], fascia_m=p["ec_trim"])
    low_commercial_block(-5392.0, -5318.0, -9886.0, -9755.0, 3, p["res_ivory"])
    low_commercial_block(-5395.0, -5305.0, -9442.0, -9335.0, 4, p["res_sand"], fascia_m=p["sign_blue"])
    low_commercial_block(-5398.0, -5308.0, -9318.0, -9205.0, 4, p["res_ivory"])
    low_commercial_block(-5115.0, -5052.0, -9695.0, -9632.0, 4, p["res_sand"])
    low_commercial_block(-5122.0, -5058.0, -9465.0, -9395.0, 5, p["res_ivory"])
    low_commercial_block(-5135.0, -5072.0, -9245.0, -9165.0, 6, p["res_grey"])
    low_commercial_block(-5355.0, -5295.0, -9155.0, -9065.0, 6, p["ec_stone"])
    low_commercial_block(-5145.0, -5082.0, -9115.0, -9030.0, 7, p["res_ivory"])


def build_greenery(ir, root) -> None:
    pole_white = ir.mat("NYN_G_PoleWhite", "#e8ebe6", kind="paint", rough=0.32, metal=0.20)
    pole_silver = ir.mat("NYN_G_PoleSilver", "#b4bbc2", kind="metal", rough=0.36, metal=0.55)
    wood_pole = ir.mat("NYN_G_UtilPole", "#7f7970", kind="stone", rough=0.80)
    dark_trim = ir.mat("NYN_G_DarkTrim", "#2b3036", kind="metal", rough=0.44, metal=0.48)
    cabinet_box = ir.mat("NYN_G_CabinetGrey", "#cfd3d6", kind="metal", rough=0.48, metal=0.25)
    lamp_emit = ir.mat("NYN_G_LampEmit", "#f7efd8", rough=0.25, emit=0.72)
    lantern_red = ir.mat("NYN_G_LanternRed", "#c92a22", kind="paint", rough=0.38, emit=0.20)
    sig_red = ir.mat("NYN_G_SigRed", "#db3026", rough=0.32, emit=0.68)
    sign_blue = ir.mat("NYN_G_SignBlue", "#1858a8", kind="paint", rough=0.34)
    sign_green = ir.mat("NYN_G_SignGreen", "#1f6840", kind="paint", rough=0.40)
    sign_white = ir.mat("NYN_G_SignWhite", "#f0efe9", kind="paint", rough=0.34)
    shelter_glass = ir.mat("NYN_G_ShelterGlass", "#5d7884", kind="glass", rough=0.12)
    bark = ir.mat("NYN_G_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("NYN_G_Twig", "#6f6456", rough=0.84)
    lime = ir.mat("NYN_G_Lime", "#e4e2da", rough=0.82)
    curb = ir.mat("NYN_G_TreeCurb", "#8f8c85", rough=0.76)
    hedge_mats = (
        ir.mat("NYN_G_Hedge0", "#3e4a2b", kind="leaf", rough=0.85),
        ir.mat("NYN_G_Hedge1", "#525e36", kind="leaf", rough=0.82),
        ir.mat("NYN_G_Hedge2", "#686e42", kind="leaf", rough=0.79),
    )
    pine_mats = (
        ir.mat("NYN_G_Pine0", "#223426", kind="leaf", rough=0.82),
        ir.mat("NYN_G_Pine1", "#2e4431", kind="leaf", rough=0.79),
        ir.mat("NYN_G_Pine2", "#3a543b", kind="leaf", rough=0.76),
    )

    def twin_lamp(wx: float, wy: float):
        p = root.child((wx, wy, 0.15), 0.036)
        p.box((0.0, 0.0, -0.04), (0.38, 0.38, 0.18), dark_trim)
        p.cylinder((0.0, 0.0, 0.06), (0.0, 0.0, 10.6), 0.125, pole_white, 10, r2=0.068)
        for s in (-1.0, 1.0):
            p.cylinder((0.0, 0.0, 9.95), (s * 0.95, 0.0, 10.65), 0.038, pole_white, 8, r2=0.032)
            p.cylinder((s * 0.95, 0.0, 10.65), (s * 2.15, 0.0, 11.05), 0.032, pole_white, 8, r2=0.026)
            p.box((s * 2.28, 0.0, 11.06), (0.44, 0.18, 0.07), dark_trim)
            p.box((s * 2.28, 0.0, 11.01), (0.38, 0.14, 0.024), lamp_emit)
            p.cylinder((s * 0.44, 0.0, 5.75), (s * 0.44, 0.0, 6.22), 0.18, lantern_red, 10)

    # 1. Twin-arm white boulevard lampposts with paired red Chinese lanterns (`F06-JJ-F`, `F06-BF-F`, `F06-DK-R`!)
    for wy_l in range(-9980, -9020, 44):
        wy_f = float(wy_l)
        if -9822.0 <= wy_f <= -9786.0:
            continue
        twin_lamp(interp_n(CX_EM, wy_f) + 5.95, wy_f)
        if wy_f <= -9548.0:
            twin_lamp(interp_n(CX_WM, wy_f) - 6.60, wy_f)
        else:
            twin_lamp(interp_n(CX_WM, wy_f) - 6.25, wy_f)

    # Twin-arm streetlight & utility poles along the open diagonal `久敬庄路` (`F06-DK-F` & `F06-DK-R`!)
    for dx_d, dy_d in ((-5164.5, -9826.2), (-5132.0, -9837.5), (-5095.0, -9852.5)):
        twin_lamp(dx_d, dy_d)
    for ux_d, uy_d in ((-5144.0, -9810.5), (-5116.0, -9821.5), (-5169.5, -9794.0)):
        root.cylinder((ux_d, uy_d, 0.12), (ux_d, uy_d, 9.6), 0.11, wood_pole, 8, r2=0.075)
        root.beam((ux_d - 0.75, uy_d, 9.0), (ux_d + 0.75, uy_d, 9.0), 0.06, 0.08, dark_trim)

    # East-mouth pedestrian/bicycle signal posts at the hoarding corner & SE mural corner (`F06-DK-F` & `F06-DK-R`!)
    for px_s, py_s in ((-5169.2, -9803.6), (-5167.8, -9824.2)):
        root.box((px_s, py_s, 0.08), (0.32, 0.32, 0.22), dark_trim)
        root.cylinder((px_s, py_s, 0.15), (px_s, py_s, 4.10), 0.085, pole_silver, 10)
        root.box((px_s - 0.14, py_s, 3.45), (0.24, 0.24, 0.82), dark_trim)
        root.cylinder((px_s - 0.25, py_s, 3.68), (px_s - 0.28, py_s, 3.68), 0.08, sig_red, 8)
    # Red-white striped warning post on the East divider nose (`F06-DK-R` left foreground!)
    nx_p, ny_p = interp_n(CX_EM, -9821.8) + 5.95, -9821.8
    for kr in range(6):
        root.cylinder((nx_p, ny_p, 0.15 + kr * 0.18), (nx_p, ny_p, 0.15 + (kr + 1) * 0.18), 0.075, lantern_red if kr % 2 == 0 else sign_white, 10)

    for wy_u in range(-9910, -9050, 38):
        wy_uf = float(wy_u)
        if -9858.0 <= wy_uf <= -9784.0 or -9545.0 <= wy_uf <= -9505.0:
            continue
        ex_u = interp_n(CX_EA, wy_uf) + 6.8
        root.cylinder((ex_u, wy_uf, 0.12), (ex_u, wy_uf, 9.8), 0.11, wood_pole, 8, r2=0.075)
        root.beam((ex_u - 0.85, wy_uf, 9.2), (ex_u + 0.85, wy_uf, 9.2), 0.06, 0.08, dark_trim)

    # 2. Silver Horizontal Signal Gantries & Overhead Blue Guide Signs (`F06-JJ-F`, `F06-BF-F`, `F06-DK-R`)
    def silver_signal_gantry(wx_p: float, wy_p: float, arm_dx: float):
        root.box((wx_p, wy_p, 0.08), (0.48, 0.48, 0.24), dark_trim)
        root.cylinder((wx_p, wy_p, 0.18), (wx_p, wy_p, 6.45), 0.145, pole_silver, 12, r2=0.115)
        root.beam((wx_p, wy_p, 6.08), (wx_p + arm_dx, wy_p, 6.08), 0.13, 0.15, pole_silver)
        for kf in (0.36, 0.66, 0.94):
            root.box((wx_p + arm_dx * kf, wy_p, 6.00), (0.28, 0.22, 0.96), dark_trim)
        root.cylinder((wx_p + arm_dx * 0.51, wy_p - 0.08, 6.08), (wx_p + arm_dx * 0.51, wy_p - 0.12, 6.08), 0.34, pole_silver, 14)

    silver_signal_gantry(interp_n(CX_EM, -9823.5) + 5.90, -9823.5, -8.8)
    silver_signal_gantry(interp_n(CX_WM, -9823.5) - 6.35, -9823.5, 8.8)
    silver_signal_gantry(interp_n(CX_WM, -9786.0) - 6.35, -9786.0, 8.8)
    silver_signal_gantry(interp_n(CX_EM, -9550.0) + 5.90, -9550.0, -8.4)
    silver_signal_gantry(interp_n(CX_WM, -9550.0) - 6.30, -9550.0, 8.4)
    # East diagonal mouth signal cantilever at hoarding corner (`F06-DK-R` upper-left!)
    root.box((-5169.4, -9788.8, 0.08), (0.46, 0.46, 0.24), dark_trim)
    root.cylinder((-5169.4, -9788.8, 0.18), (-5169.4, -9788.8, 6.25), 0.14, pole_silver, 10, r2=0.11)
    root.beam((-5169.4, -9788.8, 5.88), (-5169.4, -9797.5, 5.88), 0.12, 0.14, pole_silver)
    for dy_s in (-3.6, -6.8):
        root.box((-5169.4, -9788.8 + dy_s, 5.82), (0.24, 0.26, 0.92), dark_trim)

    def sign_gantry(wx_p: float, wy_p: float, arm_dx: float, face_south: bool, line1: str, line2: str):
        root.box((wx_p, wy_p, 0.08), (0.48, 0.48, 0.24), dark_trim)
        root.cylinder((wx_p, wy_p, 0.18), (wx_p, wy_p, 6.65), 0.15, pole_silver, 10, r2=0.12)
        root.beam((wx_p, wy_p, 6.25), (wx_p + arm_dx, wy_p, 6.25), 0.14, 0.14, pole_silver)
        cx_b = wx_p + 0.55 * arm_dx
        dy_f = -0.12 if face_south else 0.12
        yaw_t = 0.0 if face_south else math.pi
        root.box((cx_b, wy_p + 0.5 * dy_f, 5.95), (4.80, 0.08, 2.10), sign_blue)
        root.text_3d(line1, (cx_b, wy_p + dy_f, 6.35), 0.34, sign_white, local_yaw=yaw_t, max_width=4.4, bold=True, depth=0.03)
        root.text_3d(line2, (cx_b, wy_p + dy_f, 5.58), 0.30, sign_white, local_yaw=yaw_t, max_width=4.4, bold=True, depth=0.03)

    sign_gantry(interp_n(CX_EM, -9854.0) + 5.98, -9854.0, -7.6, True, "↑ 南苑路  南四环", "← 通久路   久敬庄路 ↱")
    sign_gantry(interp_n(CX_EM, -9665.0) + 5.98, -9665.0, -7.6, True, "↑ 南苑路主路  木樨园", "← 大红门南路   东辅路 ↱")
    sign_gantry(interp_n(CX_WM, -9738.0) - 6.60, -9738.0, 7.6, False, "↑ 南苑路  和义  五环", "← 久敬庄路   通久路 →")

    for wy_bs in (-9970.0, -9824.0, -9784.0, -9650.0, -9551.0, -9380.0):
        bx_s = interp_n(CX_WM, wy_bs) + 5.75
        root.cylinder((bx_s, wy_bs, 0.15), (bx_s, wy_bs, 2.55), 0.04, pole_silver, 8)
        root.box((bx_s, wy_bs, 2.22), (0.58, 0.06, 0.78), sign_blue)
    for sx_n, sy_n, s_txt in (
        (-5253.5, -9533.0, "大红门南路"),
        (-5167.0, -9825.8, "久敬庄路"),
        (-5246.5, -9821.5, "通久路"),
    ):
        root.cylinder((sx_n, sy_n, 0.15), (sx_n, sy_n, 2.75), 0.042, pole_silver, 8)
        root.box((sx_n, sy_n, 2.38), (1.05, 0.06, 0.32), sign_blue)
        root.text_3d(s_txt, (sx_n, sy_n - 0.05, 2.38), 0.16, sign_white, local_yaw=0.0, max_width=0.95, bold=True, depth=0.015)

    root.box((interp_n(CX_WM, -9873.5) - 6.1, -9873.5, 0.85), (0.72, 1.15, 1.45), cabinet_box)

    for wx_sh, wy_sh, yaw_sh in ((interp_n(CX_EA, -9914.0) + 3.9, -9914.0, -math.pi * 0.5 + 0.036), (interp_n(CX_WA_S, -9718.0) - 4.3, -9718.0, math.pi * 0.5 + 0.036)):
        sh_s = root.child((wx_sh, wy_sh, 0.15), yaw_sh)
        sh_s.box((0.0, 0.0, 2.74), (8.8, 1.50, 0.10), dark_trim)
        sh_s.box((0.0, -0.05, 2.81), (8.6, 1.40, 0.04), shelter_glass)
        for px in (-3.9, -1.3, 1.3, 3.9):
            sh_s.cylinder((px, 0.42, 0.0), (px, 0.42, 2.72), 0.055, dark_trim, 8)
        for bx in (-2.6, 0.0, 2.6):
            sh_s.box((bx, 0.42, 1.40), (2.1, 0.10, 1.70), sign_green)

    # 3. Median Hedges, Spherical Shrub Mounds, Roadside Trees & Open Diagonal Mouth Trees (`F06-DK-F/R`)
    for hy0, hy1 in ((-9992.0, -9824.0), (-9784.0, -9550.0), (-9508.0, -9015.0)):
        n_st = max(2, int(math.ceil((hy1 - hy0) / 24.0)))
        ys_h = [hy0 + k * (hy1 - hy0) / n_st for k in range(n_st + 1)]
        pts_l = [(interp_n(CX_WM, y) + 0.5 * W_WM + 0.52, y) for y in ys_h]
        pts_r = [(interp_n(CX_WM, y) + 0.5 * W_WM + 1.68, y) for y in reversed(ys_h)]
        root.prism(pts_l + pts_r, 0.17, 0.78, hedge_mats[0], cap_bottom=False, cap_top=True)

    for idx_b, wy_sb in enumerate(range(-9986, -9552, 16)):
        wy_sf = float(wy_sb)
        if -9824.0 <= wy_sf <= -9784.0:
            continue
        wx_sb = interp_n(CX_WM, wy_sf) - 6.60
        hm = hedge_mats[(idx_b + 1) % 3]
        root.cylinder((wx_sb, wy_sf, 0.17), (wx_sb, wy_sf, 1.15), 0.78, hm, 10, r2=0.52)
        if not (-9705.0 <= wy_sf <= -9672.0) and not (-9857.0 <= wy_sf <= -9843.0):
            ex_sb = interp_n(CX_EM, wy_sf) + 5.95
            root.cylinder((ex_sb, wy_sf + 6.0, 0.17), (ex_sb, wy_sf + 6.0, 0.92), 0.45, hedge_mats[0], 8, r2=0.34)

    for idx, wy_t in enumerate(range(-9988, -9020, 14)):
        wy_f = float(wy_t)
        if (-9824.0 <= wy_f <= -9783.0) or (-9544.0 <= wy_f <= -9510.0):
            continue
        fine = (-9925.0 <= wy_f <= -9825.0) or (-9740.0 <= wy_f <= -9545.0)
        if not (-9858.0 <= wy_f <= -9843.0) and not (-9704.0 <= wy_f <= -9672.0):
            ex = interp_n(CX_EA, wy_f) + 4.15
            root.box((ex, wy_f, 0.165), (1.32, 1.32, 0.04), curb)
            winter_street_tree(root.child((ex, wy_f, 0.16)), Random(29700 + idx), bark, twig, scale=0.98, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime)
        wx = (interp_n(CX_WA_S, wy_f) - 4.45) if wy_f <= -9535.0 else (interp_n(CX_WM, wy_f) - 6.85)
        root.box((wx, wy_f, 0.165), (1.32, 1.32, 0.04), curb)
        winter_street_tree(root.child((wx, wy_f, 0.16)), Random(29800 + idx), bark, twig, scale=1.06, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime)
        if wy_f <= -9552.0:
            wdx = interp_n(CX_WM, wy_f) - 6.60
            winter_street_tree(root.child((wdx, wy_f + 7.0, 0.16)), Random(29850 + idx), bark, twig, scale=0.90, lime=lime)
        if wy_f >= -9915.0 and idx % 2 == 0 and not (-9865.0 <= wy_f <= -9782.0):
            px_e1 = interp_n(CX_EA, wy_f) + 12.5 + (idx % 3) * 3.5
            winter_street_tree(root.child((px_e1, wy_f + 3.5, 0.15)), Random(29900 + idx), bark, twig, scale=1.12)
            px_w1 = wx - 9.0 - (idx % 3) * 3.2
            winter_street_tree(root.child((px_w1, wy_f - 3.0, 0.15)), Random(29960 + idx), bark, twig, scale=1.08)

    # White-limed roadside winter trees along the south sidewalk & behind north hoarding of diagonal `久敬庄路` (`F06-DK-F` & `F06-DK-R`!)
    for idx_d, (dx_t, dy_t, sc_d) in enumerate((
        (-5158.5, -9830.5, 1.02), (-5144.0, -9835.8, 0.96), (-5126.0, -9843.0, 1.00), (-5106.0, -9851.5, 0.94),
        (-5162.0, -9791.0, 1.05), (-5146.0, -9793.5, 1.08), (-5126.0, -9804.0, 1.00),
    )):
        winter_street_tree(root.child((dx_t, dy_t, 0.15)), Random(29610 + idx_d), bark, twig, scale=sc_d, fine_branches=(idx_d < 3), lime=lime)

    for idx_c, (px, py) in enumerate((
        (-5352.0, -9562.0), (-5355.0, -9532.0), (-5262.0, -9508.0), (-5278.0, -9502.0),
        (-5158.0, -9774.0), (-5152.0, -9750.0), (-5160.0, -9648.0), (-5164.0, -9575.0),
        (-5256.0, -9834.0), (-5264.0, -9776.0),
    )):
        evergreen_cypress(root.child((px, py, 0.15)), Random(28910 + idx_c), bark, pine_mats, height=6.8, radius=1.60)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="NYN_T_")
    brt_blue = ir.mat("NYN_T_BrtBlue", "#1a5fb4", kind="paint", rough=0.26, metal=0.20)
    brt_green = ir.mat("NYN_T_BusGreen", "#3d8b40", kind="paint", rough=0.30, metal=0.16)

    nb_yaw = math.pi * 0.5 + 0.038
    sb_yaw = -math.pi * 0.5 + 0.038
    diag_ese_yaw = -0.36
    diag_wnw_yaw = math.pi - 0.36

    # All vehicles strictly within `2023-01` drivable roads (`ZERO` vehicles inside the hoarded-off East-mouth north branch!),
    # >= 22 m clear of Y = -10000.0 seam, clear of cameras, and OFF `path-1` / `path-2`:
    cars_nb = (
        (interp_n(CX_EM, -9862.0) + 3.65, -9862.0, "pearl", False),
        (interp_n(CX_EM, -9834.0) - 3.65, -9834.0, "charcoal_car", True),
        (interp_n(CX_EM, -9756.0) + 3.65, -9756.0, "silver_warm", False),
        (interp_n(CX_EM, -9682.0) + 3.70, -9682.0, "pearl", False),
        (interp_n(CX_EM, -9646.0) - 3.65, -9646.0, "charcoal_car", True),
        (interp_n(CX_EM, -9515.0) + 3.65, -9515.0, "silver_warm", False),
        (interp_n(CX_EM, -9435.0) - 3.65, -9435.0, "pearl", True),
        (interp_n(CX_EA, -9875.0) - 1.10, -9875.0, "bone", False),
        (interp_n(CX_EA, -9658.0) - 1.10, -9658.0, "pearl", False),
        (interp_n(CX_EA, -9490.0) - 1.10, -9490.0, "silver_warm", False),
    )
    for wx, wy, col, tall in cars_nb:
        car(root.child((wx, wy, 0.0), nb_yaw), m, m[col], tall=tall)

    cars_sb = (
        (interp_n(CX_WM, -9956.0) - 3.65, -9956.0, "pearl", False),
        (interp_n(CX_WM, -9856.0) + 3.65, -9856.0, "silver_warm", True),
        (interp_n(CX_WM, -9726.0) - 3.65, -9726.0, "pearl", False),
        (interp_n(CX_WM, -9752.0) + 3.65, -9752.0, "charcoal_car", True),
        (interp_n(CX_WM, -9518.0) - 3.65, -9518.0, "charcoal_car", False),
        (interp_n(CX_WM, -9445.0) + 3.65, -9445.0, "pearl", True),
        (interp_n(CX_WA_S, -9710.0) - 1.20, -9710.0, "bone", False),
    )
    for wx, wy, col, tall in cars_sb:
        car(root.child((wx, wy, 0.0), sb_yaw), m, m[col], tall=tall)

    # White sedan turning NW onto `大红门南路` (`F06-BF-R`), WB car on `通久路` West, AND active traffic strictly on the
    # open diagonal `久敬庄路` SE mouth (`F06-DK-R` right side cars + `F06-DK-F` delivery e-bike & shared bike!):
    car(root.child((-5256.0, -9522.5, 0.0), math.radians(164.0)), m, m["pearl"], tall=False)
    car(root.child((-5262.0, -9798.4, 0.0), math.pi - 0.04), m, m["charcoal_car"], tall=True)
    car(root.child((-5146.5, -9823.2, 0.0), diag_ese_yaw), m, m["pearl"], tall=False)
    car(root.child((-5156.0, -9816.4, 0.0), diag_wnw_yaw), m, m["charcoal_car"], tall=True)

    bus(root.child((interp_n(CX_EM, -9842.0) - 8.4, -9842.0, 0.0), nb_yaw), m, brt_blue, m["pearl"], brt_blue, length=11.8)
    bus(root.child((interp_n(CX_WM, -9738.0) + 10.6, -9738.0, 0.0), sb_yaw), m, brt_green, m["pearl"], brt_green, length=11.8)
    bus(root.child((interp_n(CX_EM, -9485.0) - 8.4, -9485.0, 0.0), nb_yaw), m, brt_blue, m["pearl"], brt_blue, length=11.8)

    for wx_c, wy_c, cyaw, rcol, bcol in (
        (interp_n(CX_EA, -9870.0) + 1.5, -9870.0, nb_yaw, "ink", "blue"),
        (interp_n(CX_EA, -9688.0) + 1.5, -9688.0, nb_yaw, "clay", "blue"),
        (interp_n(CX_WA_S, -9720.0) - 1.8, -9720.0, sb_yaw, "ink", "blue"),
        (-5147.8, -9815.6, diag_wnw_yaw, "ink", "red"),  # Delivery e-bike on north red strip of open diagonal mouth (`F06-DK-F`!)
    ):
        cycle(root.child((wx_c, wy_c, 0.0), cyaw), m, m[bcol], electric=True, rider=m[rcol], summer=False, basket=True)
    # Parked blue-white shared bike beside the silver-grey construction hoarding on north sidewalk (`F06-DK-F` right!)
    cycle(root.child((-5149.2, -9812.6, 0.15), diag_wnw_yaw + 0.15), m, m["blue"], electric=False, rider=None, basket=True)

    for pidx, (wx_p, wy_p, pyaw, coat, tr) in enumerate((
        (interp_n(CX_EA, -9912.0) + 3.6, -9912.0, math.pi, "ink", "denim"),
        (interp_n(CX_EA, -9868.0) + 5.2, -9868.0, nb_yaw, "clay", "ink"),
        (-5170.0, -9805.2, sb_yaw, "ink", "ink"),
        (interp_n(CX_WA_S, -9716.0) - 4.0, -9716.0, 0.0, "red", "ink"),
        (interp_n(CX_EA, -9660.0) + 5.2, -9660.0, sb_yaw, "sage", "denim"),
    )):
        pedestrian(root.child((wx_p, wy_p, 0.15), pyaw), m, m[coat], m[tr], index=pidx, winter=True)


def build_context(ir, root) -> None:
    """Preview-only 76 m southward (`[-10076, -10000]`) & northward (`[-9000, -8924]`) margin continuation, zero core overlap!"""
    asphalt = ir.mat("NYN_Ctx_Asphalt", "#4c4f54", kind="asphalt", rough=0.84)
    apron = ir.mat("NYN_Ctx_Apron", "#7c7870", rough=0.85)
    wall = ir.mat("NYN_Ctx_Wall", "#dfd8cb", rough=0.73)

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
    root.box((-5145.0, -10028.0, 7.5), (40.0, 30.0, 15.0), wall)
    root.box((-5268.0, -10028.0, 7.5), (44.0, 30.0, 15.0), wall)

    root.box((-5230.0, -8962.0, -0.025), (48.0, 75.8, 0.05), asphalt)
    root.box((-5230.0, -8962.0, -0.18), (240.0, 75.8, 0.32), apron)
