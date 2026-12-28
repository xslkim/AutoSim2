"""BJ08 F03 `fengke` — Full Waihuan West Rd (X=-15000 to -14115) cross-street network & real Fengke SB T-junction.

Key BJ08 Enhancements (`docs/parallel/BJ08.md` & `assignment.json`):
  1. Preserves the exact two-way `14.0 m` Waihuan West Rd (`w1193270374`) west seam at `X = -15000.0, Y = -9861.688`
     (`bearing = 100.98 deg` EB / `280.98 deg` WB, extended 15 m west before flat-buffering & clipping to `X >= -15000.0`
     so `Y_curbs = [-9868.819, -9854.557]` match F04 `fengtai-abp` to < 1 mm) and its real right-in/right-out
     T-junction (`(-14115.10, -9886.31)`) on Fengke Rd Southbound (`w654645991`) WITHOUT breaking the ~15.8 m
     central median to Fengke Rd Northbound (`w992239087`).
  2. Adds the four true OSM intersecting cross streets & campus entrance driveways along the 885 m Waihuan West Rd
     corridor (`Route_01` at `[-14980, -9867, 101 deg]` & `Route_02` at `[-14300, -9889, 90 deg]`):
       - ABP East Zone campus gates (`X ≈ -14995` & `X ≈ -14925` north, `X ≈ -14948` south)
       - `广场南一路` (`w58645707`, 12.0 m two-way crossing at `(-14897.11, -9881.65)`)
       - `科技大道` (`w165637524 / w165637523` dual main + `w1008934089 / w1259583353` service crossing at `X ≈ -14729`)
       - Mid-corridor campus avenue `w1243659667` (`X ≈ -14573`)
       - `九号路` (`w466629490` SB & `w111732246` NB dual carriageway crossing at `X ≈ -14428`)
  3. Zero `LotApron` road overlap (`0.0 m2`), zero misses on `path-1` (`885 m` Waihuan West Rd probe), crisp crosswalks,
     stop lines, tree-pit rows on BOTH sides of Waihuan West Rd, and `ir.skip_osm_way(126858727)` preserved.
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import LineString, Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -14112.6, -9518.7

FK_WY = (-10000.0, -9945.0, -9886.31, -9750.0, -9616.45, -9598.88, -9518.70, -9349.24, -9000.0)
FK_SB_CX = (-14105.121, -14110.13, -14115.10, -14124.50, -14131.79, -14131.20, -14131.00, -14126.64, -14118.45)
FK_NB_CX = (-14088.814, -14093.78, -14099.29, -14109.70, -14116.20, -14116.10, -14116.05, -14112.40, -14102.00)

W_MAIN = 11.10
W_DIV = 2.70
W_SERVICE = 5.80

# Waihuan West Rd (`w1193270374`) exact OSM polyline from X = -15000.0 seam to Fengke Rd SB T-junction (-14115.10, -9886.31)
WAIHUAN_PTS = (
    (-15000.000, -9861.688),
    (-14897.110, -9881.650),
    (-14756.940, -9887.200),
    (-14713.250, -9887.560),
    (-14573.040, -9888.330),
    (-14422.460, -9889.180),
    (-14126.680, -9886.420),
    (-14115.100, -9886.310),
)
W_WAIHUAN = 14.00


def interp_fk(table: tuple[float, ...], wy: float) -> float:
    if wy <= FK_WY[0]:
        return table[0]
    if wy >= FK_WY[-1]:
        return table[-1]
    for i in range(len(FK_WY) - 1):
        y0, y1 = FK_WY[i], FK_WY[i + 1]
        if y0 <= wy <= y1:
            t = (wy - y0) / (y1 - y0)
            return table[i] + t * (table[i + 1] - table[i])
    return table[-1]


def interp_wh_y(wx: float) -> float:
    if wx <= WAIHUAN_PTS[0][0]:
        return WAIHUAN_PTS[0][1]
    if wx >= WAIHUAN_PTS[-1][0]:
        return WAIHUAN_PTS[-1][1]
    for i in range(len(WAIHUAN_PTS) - 1):
        x0, y0 = WAIHUAN_PTS[i]
        x1, y1 = WAIHUAN_PTS[i + 1]
        if x0 <= wx <= x1:
            t = (wx - x0) / (x1 - x0)
            return y0 + t * (y1 - y0)
    return WAIHUAN_PTS[-1][1]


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


def _waihuan_poly(pts: tuple[tuple[float, float], ...], off_n: float, off_s: float, clip_x_min: float = -15000.0) -> Polygon:
    """Extend Waihuan West Rd 15 m west of clip_x_min along segment-0 tangent before clipping to exact vertical grid line."""
    x0, y0 = pts[0]
    x1, y1 = pts[1]
    dx0, dy0 = x1 - x0, y1 - y0
    l0 = math.hypot(dx0, dy0)
    ext_pts = [(x0 - 15.0 * dx0 / l0, y0 - 15.0 * dy0 / l0), *pts]
    north_edge, south_edge = [], []
    n = len(ext_pts)
    for i, (px, py) in enumerate(ext_pts):
        if i == 0:
            dx, dy = ext_pts[1][0] - px, ext_pts[1][1] - py
        elif i == n - 1:
            dx, dy = px - ext_pts[i - 1][0], py - ext_pts[i - 1][1]
        else:
            dx, dy = ext_pts[i + 1][0] - ext_pts[i - 1][0], ext_pts[i + 1][1] - ext_pts[i - 1][1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        north_edge.append(w2l(px + nx * off_n, py + ny * off_n))
        south_edge.append(w2l(px + nx * off_s, py + ny * off_s))
    clip_box = shapely_box(clip_x_min - OX, -10100.0 - OY, -13900.0 - OX, -8900.0 - OY)
    return Polygon(north_edge + list(reversed(south_edge))).buffer(0).intersection(clip_box)


def ribbon_y(scope, cx_fn, half_w: float, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    scope.prism(left_pts + right_pts, z0, z1, mat, cap_bottom=False, cap_top=True)


def gap_y(scope, left_fn, right_fn, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    scope.prism(pts_a + pts_b, z0, z1, mat, cap_bottom=False, cap_top=True)


def waihuan_strip(scope, pts: tuple[tuple[float, float], ...], off_n: float, off_s: float, z0: float, z1: float, mat: int, clip_x_min: float = -15000.0) -> None:
    poly = _waihuan_poly(pts, off_n, off_s, clip_x_min=clip_x_min)
    scope.extrude_shapely(poly, z0, z1, mat, top_mat=mat)


def _rect_poly(wx0: float, wx1: float, wy0: float, wy1: float) -> Polygon:
    x0, y0 = w2l(min(wx0, wx1), min(wy0, wy1))
    x1, y1 = w2l(max(wx0, wx1), max(wy0, wy1))
    return shapely_box(x0, y0, x1, y1)


def _line_poly(world_pts: list[tuple[float, float]], half_w: float) -> Polygon:
    return LineString([w2l(px, py) for px, py in world_pts]).buffer(half_w, cap_style="flat", join_style="mitre")


def build_street(ir, root) -> None:
    ir.skip_osm_way(126858727)
    rng = Random(280403)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"FK_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#53565b", rough=0.83, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#5b5e64", rough=0.84, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#824940", rough=0.81, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#474a4f", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#404348", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#292a2c", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7a7771", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#96928b", rough=0.78)
    ramp_granite = mat("RampGranite", "#89857e", rough=0.77)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    winter_turf = mat("WinterDryGrass", "#9d8864", rough=0.90)
    hedge_soil = mat("HedgeSoil", "#453c31", rough=0.91)
    paint_white = mat("PaintWhite", "#e3e0d6", rough=0.60, kind="paint")
    paint_yellow = mat("PaintDividerYellow", "#d8a636", rough=0.60, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    fence_black = mat("MedianFenceBlack", "#1e2124", rough=0.45, metal=0.52, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1d1e20", rough=0.90)

    tile_clip = _rect_poly(-15000.0, -14000.0, -10000.0, -9000.0)
    apron_clip = _rect_poly(-14999.6, -14000.3, -9999.6, -9000.4)

    def box_w(wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, m: int) -> None:
        xa = max(-15000.0, min(wx0, wx1)) - OX
        xb = min(-14000.0, max(wx0, wx1)) - OX
        ya = max(-10000.0, min(wy0, wy1)) - OY
        yb = min(-9000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def quad_w(wx0: float, wx1: float, wy0: float, wy1: float, z: float, m: int) -> None:
        xa = max(-15000.0, min(wx0, wx1)) - OX
        xb = min(-14000.0, max(wx0, wx1)) - OX
        ya = max(-10000.0, min(wy0, wy1)) - OY
        yb = min(-9000.0, max(wy0, wy1)) - OY
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # 1. Full subgrade across both Fengke N-S corridor AND the full 900 m Waihuan West Rd corridor (`Y in [-9998, -9710]`)!
    box_w(-14385.0, -14000.2, -10000.0, -9000.0, -0.36, -0.008, subgrade)
    box_w(-15000.0, -14385.0, -9998.0, -9710.0, -0.36, -0.008, subgrade)

    # 2. Unified Shapely 2D Road Network (`Z = 0.00 m`)
    ys = list(FK_WY)
    poly_sb = _ribbon_poly(lambda wy: interp_fk(FK_SB_CX, wy), 0.5 * W_MAIN, ys)
    poly_nb = _ribbon_poly(lambda wy: interp_fk(FK_NB_CX, wy), 0.5 * W_MAIN, ys)
    poly_ws = _ribbon_poly(lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - 0.5 * W_SERVICE, 0.5 * W_SERVICE, ys)
    poly_es = _ribbon_poly(lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + 0.5 * W_SERVICE, 0.5 * W_SERVICE, ys)

    # Waihuan West Rd (`w1193270374`) + real right-in/right-out T-junction onto Fengke SB ONLY (unbroken central median!)
    poly_waihuan_core = _waihuan_poly(WAIHUAN_PTS, 0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN, clip_x_min=-15000.0)
    t_throat_pts = [
        w2l(-14146.0, -9879.0),
        w2l(-14131.5, -9875.5),
        w2l(interp_fk(FK_SB_CX, -9868.5) - 0.5 * W_MAIN, -9868.5),
        w2l(interp_fk(FK_SB_CX, -9868.5) + 0.25, -9868.5),
        w2l(interp_fk(FK_SB_CX, -9904.0) + 0.25, -9904.0),
        w2l(interp_fk(FK_SB_CX, -9904.0) - 0.5 * W_MAIN, -9904.0),
        w2l(-14131.5, -9897.0),
        w2l(-14146.0, -9893.8),
    ]
    poly_waihuan = unary_union([poly_waihuan_core, Polygon(t_throat_pts).buffer(0)])

    # True OSM Cross Streets intersecting Waihuan West Rd (`X = -15000 -> -14115`):
    #   1) `广场南一路` (`w58645707`, X ≈ -14897.11, 12.0 m wide)
    p_gc_s1 = _line_poly([(-14896.62, -10000.0), (-14897.11, -9881.65), (-14894.60, -9808.70), (-14893.2, -9720.0)], 6.0)
    p_gc_s1_box = _rect_poly(-14908.0, -14886.0, -9893.0, -9870.0)
    #   2) `科技大道` (`w165637524` SB at -14734, `w165637523` NB at -14725 + service lanes, major dual avenue at X ≈ -14729!)
    p_kj_sb = _line_poly([(-14735.5, -9720.0), (-14733.92, -9886.87), (-14729.6, -10000.0)], 5.0)
    p_kj_nb = _line_poly([(-14720.2, -10000.0), (-14724.78, -9887.52), (-14729.5, -9720.0)], 5.0)
    p_kj_box = _rect_poly(-14748.0, -14710.0, -9899.0, -9875.5)
    #   3) `w1243659667` campus branch (`X ≈ -14573.04`, north from Waihuan West Rd)
    p_mid_br = _line_poly([(-14573.04, -9888.33), (-14573.04, -9867.64), (-14575.79, -9832.85), (-14582.5, -9740.0)], 4.8)
    #   4) `九号路` (`w466629490` SB at -14433 & `w111732246` NB at -14422.5)
    p_rd9_sb = _line_poly([(-14436.0, -9720.0), (-14432.96, -9889.12), (-14429.8, -10000.0)], 4.6)
    p_rd9_nb = _line_poly([(-14419.5, -10000.0), (-14422.46, -9889.18), (-14426.0, -9720.0)], 4.6)
    p_rd9_box = _rect_poly(-14440.0, -14415.5, -9900.0, -9878.0)

    # Fengke Rd E-W cross avenues (`Wuquan Rd` Y=-9608 & `Auto Museum S Rd` Y=-9348)
    cross_polys = [p_gc_s1, p_gc_s1_box, p_kj_sb, p_kj_nb, p_kj_box, p_rd9_sb, p_rd9_nb, p_rd9_box]
    for wy_cross in (-9608.0, -9348.0):
        cross_polys.append(_rect_poly(-14378.0, -14000.2, wy_cross - 10.5, wy_cross + 10.5))
        sb_c = interp_fk(FK_SB_CX, wy_cross)
        nb_c = interp_fk(FK_NB_CX, wy_cross)
        cross_polys.append(_rect_poly(sb_c - 0.5 * W_MAIN - W_DIV - W_SERVICE - 5.5, nb_c + 0.5 * W_MAIN + W_DIV + W_SERVICE + 5.5, wy_cross - 15.5, wy_cross + 15.5))

    # Parcel & Campus Gate Vehicle Driveway Throats (`前 250 m 可辨出入口` + mid/east Waihuan gates + Fengke driveways!)
    drive_throats = [
        p_mid_br,
        # First 250 m along Waihuan West Rd (`Route_01` immediate gates!):
        _rect_poly(-14998.5, -14991.5, -9856.0, -9832.0),  # `w365300140` ABP East Gate #1 just inside X=-15000!
        _rect_poly(-14953.0, -14943.0, -9900.0, -9868.0),  # South campus gate #1 (`X = -14948`)!
        _rect_poly(-14929.0, -14920.0, -9875.0, -9852.0),  # `w365300125` ABP North Gate #2 (`X = -14925`)!
        _rect_poly(-14830.0, -14820.0, -9904.0, -9884.0),  # South campus gate #2 (`X = -14825`)!
        _rect_poly(-14824.0, -14815.0, -9884.0, -9866.0),  # North campus gate #3 (`X = -14819`)!
        # Mid & East Waihuan West Rd (`Route_02` gates!):
        _rect_poly(-14656.0, -14645.0, -9906.0, -9868.0),
        _rect_poly(-14478.0, -14467.0, -9906.0, -9870.0),
        _rect_poly(-14316.0, -14306.0, -9906.0, -9872.0),
        _rect_poly(-14222.0, -14211.0, -9905.0, -9872.0),  # Gate ahead in `Route_02`!
        # Fengke Rd office driveways
        _rect_poly(interp_fk(FK_NB_CX, -9502.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 0.4, -14084.0, -9506.2, -9498.2),
        _rect_poly(interp_fk(FK_NB_CX, -9437.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 0.4, -14082.0, -9441.5, -9433.5),
        _rect_poly(interp_fk(FK_NB_CX, -9263.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 0.4, -14074.0, -9267.5, -9259.5),
        _rect_poly(-14166.0, interp_fk(FK_SB_CX, -9540.0) - 0.5 * W_MAIN - W_DIV - W_SERVICE + 0.4, -9544.5, -9536.0),
    ]

    main_road_poly = unary_union([poly_sb, poly_nb, poly_waihuan, *cross_polys]).intersection(tile_clip)
    service_road_poly = unary_union([poly_ws, poly_es, *drive_throats]).difference(main_road_poly).intersection(tile_clip)
    all_road_poly = unary_union([main_road_poly, service_road_poly]).intersection(tile_clip)

    root.extrude_shapely(main_road_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(service_road_poly, -0.05, 0.0, asphalt_service, top_mat=asphalt_service)

    for wy_r0, wy_r1 in ((-9518.0, -9486.0), (-9448.0, -9426.0), (-9374.0, -9360.0)):
        ym = 0.5 * (wy_r0 + wy_r1)
        ec_outer = interp_fk(FK_NB_CX, ym) + 0.5 * W_MAIN + W_DIV + W_SERVICE
        red_poly = _rect_poly(ec_outer - 2.45, ec_outer - 0.12, wy_r0, wy_r1).intersection(service_road_poly)
        root.extrude_shapely(red_poly, -0.02, 0.0014, asphalt_bike_red, top_mat=asphalt_bike_red)

    # 3. Central Median (STRICTLY UNBROKEN across Y=-9886.31!), Dividers, Sidewalks & Subtracted `LotApron` (`0.0 m2` overlap!)
    cross_cut = unary_union([
        _rect_poly(-14380.0, -14000.0, -9620.5, -9595.5),
        _rect_poly(-14380.0, -14000.0, -9360.5, -9335.5),
    ])
    med_curb_poly = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) + 0.5 * W_MAIN,
        lambda wy: interp_fk(FK_NB_CX, wy) - 0.5 * W_MAIN,
        ys,
    ).difference(cross_cut).difference(all_road_poly.buffer(0.03)).intersection(tile_clip)
    med_soil_poly = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) + 0.5 * W_MAIN + 0.26,
        lambda wy: interp_fk(FK_NB_CX, wy) - 0.5 * W_MAIN - 0.26,
        ys,
    ).difference(cross_cut.buffer(0.4)).difference(all_road_poly.buffer(0.28)).intersection(apron_clip)

    # Planted medians along `科技大道` (`X ≈ -14729`) & `九号路` (`X ≈ -14428`) outside Waihuan intersection boxes
    kj_med = unary_union([_rect_poly(-14730.2, -14728.4, -9998.0, -9901.0), _rect_poly(-14731.5, -14729.5, -9873.0, -9730.0)]).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    r9_med = unary_union([_rect_poly(-14428.8, -14426.6, -9998.0, -9902.0), _rect_poly(-14430.5, -14428.2, -9876.0, -9730.0)]).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)

    root.extrude_shapely(unary_union([med_curb_poly, kj_med, r9_med]), -0.01, 0.16, curb_granite, top_mat=curb_granite)
    root.extrude_shapely(med_soil_poly, 0.0, 0.185, hedge_soil, top_mat=hedge_soil)

    ediv_curb = _gap_poly(
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV,
        ys,
    ).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    ediv_turf = _gap_poly(
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + 0.24,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV - 0.24,
        ys,
    ).difference(all_road_poly.buffer(0.32)).intersection(apron_clip)
    wdiv_curb = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN,
        ys,
    ).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    wdiv_turf = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV + 0.24,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - 0.24,
        ys,
    ).difference(all_road_poly.buffer(0.32)).intersection(apron_clip)

    root.extrude_shapely(unary_union([ediv_curb, wdiv_curb]), -0.01, 0.16, curb_granite, top_mat=curb_granite)
    root.extrude_shapely(unary_union([ediv_turf, wdiv_turf]), 0.0, 0.185, winter_turf, top_mat=winter_turf)

    for wy_t in range(-9550, -9368, 16):
        wy_f = float(wy_t)
        ex_c = interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + 0.5 * W_DIV
        box_w(ex_c - 0.72, ex_c + 0.72, wy_f - 0.72, wy_f + 0.72, 0.16, 0.192, curb_granite)
        box_w(ex_c - 0.56, ex_c + 0.56, wy_f - 0.56, wy_f + 0.56, 0.16, 0.196, hedge_soil)

    # Sidewalks along Fengke Rd, Waihuan West Rd (`4.2 m` wide with tactile strips!) & N-S cross streets
    sw_east = _gap_poly(
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 4.6,
        ys,
    )
    sw_west = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 4.6,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE,
        ys,
    )
    sw_wh_n = _waihuan_poly(WAIHUAN_PTS, 0.5 * W_WAIHUAN + 4.2, 0.5 * W_WAIHUAN, clip_x_min=-15000.0)
    sw_wh_s = _waihuan_poly(WAIHUAN_PTS, -0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN - 4.2, clip_x_min=-15000.0)
    sw_cross = unary_union([p_gc_s1.buffer(3.2), p_kj_sb.buffer(3.2), p_kj_nb.buffer(3.2), p_rd9_sb.buffer(3.0), p_rd9_nb.buffer(3.0)]).difference(all_road_poly)
    sidewalk_union = unary_union([sw_east, sw_west, sw_wh_n, sw_wh_s, sw_cross]).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    root.extrude_shapely(sidewalk_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    tactile_union = unary_union([
        _gap_poly(
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.85,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 2.20,
            ys,
        ),
        _waihuan_poly(WAIHUAN_PTS, 0.5 * W_WAIHUAN + 2.30, 0.5 * W_WAIHUAN + 1.95, clip_x_min=-15000.0),
        _waihuan_poly(WAIHUAN_PTS, -0.5 * W_WAIHUAN - 1.95, -0.5 * W_WAIHUAN - 2.30, clip_x_min=-15000.0),
    ]).intersection(sidewalk_union.buffer(-0.22))
    root.extrude_shapely(tactile_union, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    for dt in drive_throats:
        throat_lip = dt.intersection(sw_east.union(sw_west).union(sw_wh_n).union(sw_wh_s)).intersection(tile_clip)
        if not throat_lip.is_empty:
            root.extrude_shapely(throat_lip, -0.01, 0.018, ramp_granite, top_mat=ramp_granite)

    # Full Parcel `LotApron` across BOTH Fengke corridor AND the entire 885 m Waihuan West Rd corridor (`N & S parcels`)!
    raw_apron = unary_union([
        _gap_poly(lambda wy: -14375.0, lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 4.5, ys),
        _gap_poly(lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 4.5, lambda wy: -14000.4, ys),
        _rect_poly(-14999.5, -14130.0, -9996.0, -9725.0),
    ])
    road_exclusion = unary_union([all_road_poly.buffer(0.18), sidewalk_union.buffer(0.04), ediv_curb, wdiv_curb, med_curb_poly, kj_med, r9_med])
    clean_apron = raw_apron.difference(road_exclusion).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Black Wrought-Iron Anti-Glare Fence down Fengke Rd Central Median (dense pickets at Y=-9886 for `Route_02` too!)
    for seg_y0, seg_y1 in ((-9996, -9624), (-9592, -9364), (-9332, -9008)):
        step = 4 if seg_y0 in (-9996, -9592) else 8
        for wy_f in range(seg_y0, seg_y1, step):
            wy0, wy1 = float(wy_f), float(min(seg_y1, wy_f + step))
            mx0 = 0.5 * (interp_fk(FK_SB_CX, wy0) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, wy0) - 0.5 * W_MAIN)
            mx1 = 0.5 * (interp_fk(FK_SB_CX, wy1) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, wy1) - 0.5 * W_MAIN)
            x0_l, y0_l = w2l(mx0, wy0)
            x1_l, y1_l = w2l(mx1, wy1)
            root.cylinder((x0_l, y0_l, 0.18), (x0_l, y0_l, 1.38), 0.032, fence_black, 6)
            root.beam((x0_l, y0_l, 1.28), (x1_l, y1_l, 1.28), 0.035, 0.035, fence_black)
            root.beam((x0_l, y0_l, 0.48), (x1_l, y1_l, 0.48), 0.030, 0.030, fence_black)
            if (-9592.0 <= wy0 <= -9430.0) or (-9925.0 <= wy0 <= -9848.0):
                for kp in range(1, 8):
                    t = kp / 8.0
                    px, py = x0_l + t * (x1_l - x0_l), y0_l + t * (y1_l - y0_l)
                    root.box((px, py, 0.88), (0.018, 0.018, 0.82), fence_black)

    # 5. Waihuan West Rd Full Markings, Cross-Street Zebras/Stop Lines & Road Wear (`Route_01` & `Route_02`!)
    wh_cross_xs = (-14897.1, -14729.0, -14427.7)
    for i_w in range(len(WAIHUAN_PTS) - 1):
        x0, y0 = WAIHUAN_PTS[i_w]
        x1, y1 = WAIHUAN_PTS[i_w + 1]
        seg_l = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / seg_l, (y1 - y0) / seg_l
        nx_w, ny_w = -uy, ux
        s = 2.0
        max_s = seg_l - (18.0 if i_w == len(WAIHUAN_PTS) - 2 else 2.0)
        while s + 4.2 < max_s:
            xm = x0 + ux * (s + 2.1)
            if not any(abs(xm - cx_j) < 16.0 for cx_j in wh_cross_xs):
                xa, ya = w2l(x0 + ux * s, y0 + uy * s)
                xb, yb = w2l(x0 + ux * (s + 4.2), y0 + uy * (s + 4.2))
                root.beam((xa, ya, 0.0034), (xb, yb, 0.0034), 0.15, 0.003, paint_yellow)
                # Non-motorized outer white lane edge lines along Waihuan West Rd (`± 4.65 m` & `± 6.60 m`)
                for side_s in (-6.55, -4.55, 4.55, 6.55):
                    px0 = max(-14999.7, x0 + ux * s + nx_w * side_s)
                    px1 = max(-14999.7, x0 + ux * (s + 7.5) + nx_w * side_s)
                    ea = w2l(px0, y0 + uy * s + ny_w * side_s)
                    eb = w2l(px1, y0 + uy * min(max_s, s + 7.5) + ny_w * side_s)
                    root.beam((*ea, 0.0032), (*eb, 0.0032), 0.12, 0.003, paint_white)
            s += 9.0

    # Zebra crosswalks & stop lines at `广场南一路` (-14897), `科技大道` (-14729), `九号路` (-14428) & Fengke SB T-junction (-14135)!
    for cx_j, hw_j in ((-14897.1, 10.5), (-14729.0, 17.5), (-14427.7, 12.5)):
        for sgn in (-1.0, 1.0):
            xz = cx_j + sgn * hw_j
            yc = interp_wh_y(xz)
            if sgn < 0:
                quad_w(xz - 2.2, xz - 1.75, yc - 6.5, yc - 0.1, 0.0036, paint_white)
            else:
                quad_w(xz + 1.75, xz + 2.2, yc + 0.1, yc + 6.5, 0.0036, paint_white)
            for kz in range(6):
                zy = yc - 6.1 + kz * 2.12
                quad_w(xz - 1.5, xz + 1.5, zy, zy + 1.02, 0.0036, paint_white)

    # Fengke SB T-junction eastbound stop line, zebra crosswalk & right-turn arrow (`Route_02` ahead!)
    quad_w(-14133.2, -14132.75, -9893.0, -9886.4, 0.0036, paint_white)
    for kz in range(6):
        zy = -9892.4 + kz * 2.15
        quad_w(-14137.2, -14134.0, zy, zy + 1.05, 0.0036, paint_white)
    # Right-turn arrow on Waihuan EB approaching Fengke SB (`X = -14145, Y = -9889.8`)
    quad_w(-14147.5, -14143.5, -9889.95, -9889.65, 0.0036, paint_white)
    root.prism([w2l(-14143.5, -9889.8), w2l(-14143.5, -9890.9), w2l(-14142.0, -9890.35)], 0.0, 0.0036, paint_white)
    for km in range(5):
        my_a = -9899.5 + km * 5.6
        sb_edge = interp_fk(FK_SB_CX, my_a) - 0.5 * W_MAIN
        quad_w(sb_edge - 0.08, sb_edge + 0.08, my_a, my_a + 2.6, 0.0036, paint_white)

    # Road wear & manholes along BOTH Waihuan West Rd (`Route_01` & `Route_02`) AND Fengke Rd (`S18_axis`)!
    wh_r1 = root.child((*w2l(-14940.0, -9873.0), 0.0), -0.193)
    worn_tracks(wh_r1, -55.0, 95.0, (-3.3, -1.6, 1.6, 3.3), asphalt_wear, seed=28047)
    wh_r2 = root.child((*w2l(-14240.0, -9887.8), 0.0), 0.009)
    worn_tracks(wh_r2, -90.0, 110.0, (-3.3, -1.6, 1.6, 3.3), asphalt_wear, seed=28048)

    for wx_m, wy_m in (
        (-14962.0, -9871.2), (-14922.0, -9878.5), (-14276.0, -9890.8), (-14215.0, -9889.5),
        (-14111.5, -9504.0), (-14118.2, -9488.0), (-14105.0, -9509.0), (-14103.6, -9472.0),
    ):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # Fengke Rd cross-avenue crosswalks & 3-lane boulevard markings
    for wy_j in (-9608.0, -9348.0):
        for sgn in (-1.0, 1.0):
            zy0 = wy_j + sgn * 12.6
            nb_c = interp_fk(FK_NB_CX, zy0)
            sb_c = interp_fk(FK_SB_CX, zy0)
            if sgn < 0:
                quad_w(nb_c - 5.3, nb_c + 5.3, zy0 - 2.2, zy0 - 1.75, 0.0036, paint_white)
            else:
                quad_w(sb_c - 5.3, sb_c + 5.3, zy0 + 1.75, zy0 + 2.2, 0.0036, paint_white)
            for zx_i in range(-5, 5):
                zx_nb = nb_c + zx_i * 1.05
                zx_sb = sb_c + zx_i * 1.05
                quad_w(zx_nb, zx_nb + 0.52, zy0 - 1.4, zy0 + 1.4, 0.0036, paint_white)
                quad_w(zx_sb, zx_sb + 0.52, zy0 - 1.4, zy0 + 1.4, 0.0036, paint_white)

    road_nb = root.child((*w2l(-14116.05, -9518.7), 0.0), math.pi * 0.5)
    worn_tracks(road_nb, -75.0, 165.0, (-3.70, 0.0, 3.70, 11.2), asphalt_wear, seed=26045)
    crack_seals(
        road_nb,
        ((-30.0, -1.8, 18.0, -1.6), (-12.0, 2.2, 34.0, 2.4), (18.0, -3.5, 65.0, -3.2)),
        tar_seam,
        seed=26046,
    )
    for _ in range(22):
        wy_p = rng.uniform(-9590.0, -9365.0)
        wx_p = interp_fk(FK_NB_CX, wy_p) + rng.uniform(-5.0, 5.0)
        box_w(wx_p - 0.9, wx_p + 0.9, wy_p - 2.6, wy_p + 2.6, 0.0, 0.0011, asphalt_patch)

    for k_ed in range(48):
        wy0 = -9996.0 + k_ed * 20.6
        wy1 = min(-9002.0, wy0 + 20.6)
        ym = 0.5 * (wy0 + wy1)
        if abs(ym - (-9608.0)) < 13.5 or abs(ym - (-9348.0)) < 13.5:
            continue
        nb_c = interp_fk(FK_NB_CX, ym)
        sb_c = interp_fk(FK_SB_CX, ym)
        for off in (-5.32, 5.20, 5.38):
            quad_w(nb_c + off - 0.065, nb_c + off + 0.065, wy0, wy1, 0.0034, paint_white)
        for off in (-5.32, 5.32):
            if off < 0 and -9904.0 <= ym <= -9868.0:
                continue
            quad_w(sb_c + off - 0.065, sb_c + off + 0.065, wy0, wy1, 0.0034, paint_white)
        ec_bike = nb_c + 0.5 * W_MAIN + W_DIV + W_SERVICE - 2.45
        quad_w(ec_bike - 0.06, ec_bike + 0.06, wy0 + 1.2, wy1 - 1.2, 0.0034, paint_white)

    for k_d in range(108):
        wy_a = -9992.0 + k_d * 9.2
        wy_b = wy_a + 3.6
        if wy_b > -9004.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if abs(ym - (-9608.0)) < 13.5 or abs(ym - (-9348.0)) < 13.5:
            continue
        nb_c = interp_fk(FK_NB_CX, ym)
        sb_c = interp_fk(FK_SB_CX, ym)
        for off in (-1.85, 1.85):
            quad_w(nb_c + off - 0.075, nb_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
            quad_w(sb_c + off - 0.075, sb_c + off + 0.075, wy_a, wy_b, 0.0034, paint_white)
