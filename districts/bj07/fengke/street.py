"""BJ07 revision of Fengke Road (丰科路) Boulevard & Waihuan West Road (外环西路) Real T-Junction (`fengke`).

Fixes BJ06 `27.27%` Apron overlap (`FK_S_LotApron` crossing Wuquan Rd, Auto Museum S Rd & Waihuan West Rd)
and BJ06 Waihuan sidewalk overrun across Fengke SB:
  - Builds a unified 2D Shapely road network (`Z = 0.00 m`) covering Fengke NB/SB 3-lane main carriageways,
    east/west non-motorized & auxiliary lanes, Wuquan Rd (`Y=-9608`), Auto Museum S Rd (`Y=-9348`), office driveway
    throats, and Waihuan West Rd (`w1193270374`) from the exact `X = -15000.0, Y = -9861.688` seam to its real
    right-in/right-out T-junction (`-14115.10, -9886.31`) on Fengke SB (`w654645991`) WITHOUT crossing the
    unbroken ~15.8 m central median to Fengke NB (`w992239087`).
  - Subtracts buffered road + sidewalk + divider polygons from `FK_S_LotApron` (`27.27% -> 0.00%`) and trims all
    sidewalks/dividers cleanly at junction mouths with dropped granite curb ramps and cycle-lane red pavement bands.
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -14112.6, -9518.7

# Fengke Rd world-Y stations from South boundary Y = -10000.0 to North boundary Y = -9000.0
FK_WY = (-10000.0, -9945.0, -9886.31, -9750.0, -9616.45, -9598.88, -9518.70, -9349.24, -9000.0)
# Southbound 3-lane main (`w1266347469 -> w654645991`, width = 11.1 m)
FK_SB_CX = (-14105.121, -14110.13, -14115.10, -14124.50, -14131.79, -14131.20, -14131.00, -14126.64, -14118.45)
# Northbound 3-lane main (`w992239087 -> w1167293766 -> w1167293768`, width = 11.1 m; at -9518.7 right lane centers on -14112.6)
FK_NB_CX = (-14088.814, -14093.78, -14099.29, -14109.70, -14116.20, -14116.10, -14116.05, -14112.40, -14102.00)

W_MAIN = 11.10
W_DIV = 2.70
W_SERVICE = 5.80

# Waihuan West Rd (`w1193270374`) exact OSM polyline from X = -15000.0 seam to Fengke Rd SB junction (-14115.10, -9886.31)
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
    north_edge = []
    south_edge = []
    n = len(pts)
    for i, (px, py) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - px, pts[1][1] - py
        elif i == n - 1:
            dx, dy = px - pts[i - 1][0], py - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length, dx / length
        if i == 0 and abs(px - clip_x_min) < 1e-3:
            cos_a = dx / length
            north_edge.append(w2l(clip_x_min, py + off_n / cos_a))
            south_edge.append(w2l(clip_x_min, py + off_s / cos_a))
        else:
            north_edge.append(w2l(px + nx * off_n, py + ny * off_n))
            south_edge.append(w2l(px + nx * off_s, py + ny * off_s))
    return Polygon(north_edge + list(reversed(south_edge))).buffer(0)


def ribbon_y(scope, cx_fn, half_w: float, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    left_pts = [w2l(cx_fn(wy) - half_w, wy) for wy in y_list]
    right_pts = [w2l(cx_fn(wy) + half_w, wy) for wy in reversed(y_list)]
    scope.prism(left_pts + right_pts, z0, z1, mat, cap_bottom=False, cap_top=True)


def gap_y(scope, left_fn, right_fn, y_list: list[float], z0: float, z1: float, mat: int) -> None:
    pts_a = [w2l(left_fn(wy), wy) for wy in y_list]
    pts_b = [w2l(right_fn(wy), wy) for wy in reversed(y_list)]
    scope.prism(pts_a + pts_b, z0, z1, mat, cap_bottom=False, cap_top=True)


def waihuan_strip(scope, pts: tuple[tuple[float, float], ...], off_n: float, off_s: float, z0: float, z1: float, mat: int, clip_x_min: float = -15000.0) -> None:
    """Build offset strip along Waihuan West Rd polyline with exact X = clip_x_min vertical seam cut."""
    poly = _waihuan_poly(pts, off_n, off_s, clip_x_min=clip_x_min)
    scope.extrude_shapely(poly, z0, z1, mat, top_mat=mat)


def _rect_poly(wx0: float, wx1: float, wy0: float, wy1: float) -> Polygon:
    x0, y0 = w2l(min(wx0, wx1), min(wy0, wy1))
    x1, y1 = w2l(max(wx0, wx1), max(wy0, wy1))
    return shapely_box(x0, y0, x1, y1)


def build_street(ir, root) -> None:
    # Explicitly mark underground subway station `w126858727` (`layer=-2`) skipped!
    ir.skip_osm_way(126858727)
    rng = Random(260403)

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

    # 1. Subgrade base below road level (`Z < -0.008 m`)
    box_w(-14385.0, -14000.2, -10000.0, -9000.0, -0.36, -0.008, subgrade)
    box_w(-15000.0, -14385.0, -9945.0, -9815.0, -0.36, -0.008, subgrade)

    # 2. Unified Shapely 2D Road Network (`Z = 0.00 m`)
    ys = list(FK_WY)
    poly_sb = _ribbon_poly(lambda wy: interp_fk(FK_SB_CX, wy), 0.5 * W_MAIN, ys)
    poly_nb = _ribbon_poly(lambda wy: interp_fk(FK_NB_CX, wy), 0.5 * W_MAIN, ys)
    poly_ws = _ribbon_poly(lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - 0.5 * W_SERVICE, 0.5 * W_SERVICE, ys)
    poly_es = _ribbon_poly(lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + 0.5 * W_SERVICE, 0.5 * W_SERVICE, ys)

    # Waihuan West Rd (`w1193270374`) + real right-in / right-out T-junction throat onto Fengke SB ONLY!
    # Stops strictly at `FK_SB` east curb (`-14109.55`), keeping central median (`[-14109.55, -14104.84]`) 100% unbroken!
    poly_waihuan_core = _waihuan_poly(WAIHUAN_PTS, 0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN, clip_x_min=-15000.0)
    t_throat_pts = [
        w2l(-14144.0, -9879.2),
        w2l(-14131.5, -9876.5),
        w2l(interp_fk(FK_SB_CX, -9869.0) - 0.5 * W_MAIN, -9869.0),
        w2l(interp_fk(FK_SB_CX, -9869.0) + 0.20, -9869.0),
        w2l(interp_fk(FK_SB_CX, -9903.5) + 0.20, -9903.5),
        w2l(interp_fk(FK_SB_CX, -9903.5) - 0.5 * W_MAIN, -9903.5),
        w2l(-14131.5, -9896.2),
        w2l(-14144.0, -9893.6),
    ]
    poly_waihuan = unary_union([poly_waihuan_core, Polygon(t_throat_pts).buffer(0)])

    # Cross avenues (`Wuquan Rd` Y=-9608 & `Auto Museum S Rd` Y=-9348) with flared junction corners
    cross_polys = []
    for wy_cross in (-9608.0, -9348.0):
        cross_polys.append(_rect_poly(-14378.0, -14000.2, wy_cross - 10.5, wy_cross + 10.5))
        sb_c = interp_fk(FK_SB_CX, wy_cross)
        nb_c = interp_fk(FK_NB_CX, wy_cross)
        cross_polys.append(_rect_poly(sb_c - 0.5 * W_MAIN - W_DIV - W_SERVICE - 5.5, nb_c + 0.5 * W_MAIN + W_DIV + W_SERVICE + 5.5, wy_cross - 15.5, wy_cross + 15.5))

    # Parcel vehicle driveway throats (`坡口/园区出入口`) into East & West office complexes
    drive_throats = [
        _rect_poly(interp_fk(FK_NB_CX, -9502.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 0.4, -14084.0, -9506.2, -9498.2),
        _rect_poly(interp_fk(FK_NB_CX, -9437.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 0.4, -14082.0, -9441.5, -9433.5),
        _rect_poly(interp_fk(FK_NB_CX, -9263.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 0.4, -14074.0, -9267.5, -9259.5),
        _rect_poly(-14166.0, interp_fk(FK_SB_CX, -9540.0) - 0.5 * W_MAIN - W_DIV - W_SERVICE + 0.4, -9544.5, -9536.0),
        _rect_poly(-14166.0, interp_fk(FK_SB_CX, -9348.0) - 0.5 * W_MAIN - W_DIV - W_SERVICE + 0.4, -9355.0, -9341.0),
        # Waihuan West Rd parcel entrances
        _rect_poly(-14658.0, -14644.0, -9882.0, -9866.0),
        _rect_poly(-14480.0, -14466.0, -9883.0, -9868.0),
    ]

    main_road_poly = unary_union([poly_sb, poly_nb, poly_waihuan, *cross_polys]).intersection(tile_clip)
    service_road_poly = unary_union([poly_ws, poly_es, *drive_throats]).difference(main_road_poly).intersection(tile_clip)
    all_road_poly = unary_union([main_road_poly, service_road_poly]).intersection(tile_clip)

    root.extrude_shapely(main_road_poly, -0.05, 0.0, asphalt, top_mat=asphalt)
    root.extrude_shapely(service_road_poly, -0.05, 0.0, asphalt_service, top_mat=asphalt_service)

    # Dedicated Iron-Oxide Red Non-Motorized Cycle-Lane Zones (`非机动车道彩色铺装`, `S18_axis` right foreground & conflict mouths!)
    for wy_r0, wy_r1 in ((-9518.0, -9486.0), (-9448.0, -9426.0), (-9374.0, -9360.0)):
        ym = 0.5 * (wy_r0 + wy_r1)
        ec_outer = interp_fk(FK_NB_CX, ym) + 0.5 * W_MAIN + W_DIV + W_SERVICE
        red_poly = _rect_poly(ec_outer - 2.45, ec_outer - 0.12, wy_r0, wy_r1).intersection(service_road_poly)
        root.extrude_shapely(red_poly, -0.02, 0.0014, asphalt_bike_red, top_mat=asphalt_bike_red)

    # 3. Central Median (Unbroken across Y=-9886.31!), Main-Service Dividers, Sidewalks & Subtracted `LotApron` (`0.00%` overlap!)
    cross_cut = unary_union([
        _rect_poly(-14380.0, -14000.0, -9620.5, -9595.5),
        _rect_poly(-14380.0, -14000.0, -9360.5, -9335.5),
    ])
    # Central median: strictly unbroken across Waihuan T-junction `Y=-9886.31`!
    med_curb_poly = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) + 0.5 * W_MAIN,
        lambda wy: interp_fk(FK_NB_CX, wy) - 0.5 * W_MAIN,
        ys,
    ).difference(cross_cut).difference(all_road_poly.buffer(0.03)).intersection(tile_clip)
    med_soil_poly = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) + 0.5 * W_MAIN + 0.26,
        lambda wy: interp_fk(FK_NB_CX, wy) - 0.5 * W_MAIN - 0.26,
        ys,
    ).difference(cross_cut.buffer(0.4)).difference(all_road_poly.buffer(0.28)).intersection(tile_clip)
    root.extrude_shapely(med_curb_poly, -0.01, 0.16, curb_granite, top_mat=curb_granite)
    root.extrude_shapely(med_soil_poly, 0.0, 0.185, hedge_soil, top_mat=hedge_soil)

    # East & West Main-Service Dividers (`S18_axis` right foreground tan winter grass + recessed dark tree-pit rings!)
    ediv_curb = _gap_poly(
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV,
        ys,
    ).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    ediv_turf = _gap_poly(
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + 0.24,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV - 0.24,
        ys,
    ).difference(all_road_poly.buffer(0.32)).intersection(tile_clip)

    wdiv_curb = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN,
        ys,
    ).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    wdiv_turf = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV + 0.24,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - 0.24,
        ys,
    ).difference(all_road_poly.buffer(0.32)).intersection(tile_clip)

    root.extrude_shapely(unary_union([ediv_curb, wdiv_curb]), -0.01, 0.16, curb_granite, top_mat=curb_granite)
    root.extrude_shapely(unary_union([ediv_turf, wdiv_turf]), 0.0, 0.185, winter_turf, top_mat=winter_turf)

    # Recessed soil tree pits along East & West dividers (`S18_axis` foreground detail!)
    for wy_t in range(-9550, -9368, 16):
        wy_f = float(wy_t)
        ex_c = interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + 0.5 * W_DIV
        box_w(ex_c - 0.72, ex_c + 0.72, wy_f - 0.72, wy_f + 0.72, 0.16, 0.192, curb_granite)
        box_w(ex_c - 0.56, ex_c + 0.56, wy_f - 0.56, wy_f + 0.56, 0.16, 0.196, hedge_soil)

    # East, West & Waihuan Sidewalks trimmed cleanly against `all_road_poly` (never blocking Fengke SB or T-junction!)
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
    sw_wh_n = _waihuan_poly(WAIHUAN_PTS, 0.5 * W_WAIHUAN + 3.5, 0.5 * W_WAIHUAN, clip_x_min=-15000.0)
    sw_wh_s = _waihuan_poly(WAIHUAN_PTS, -0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN - 3.5, clip_x_min=-15000.0)
    sidewalk_union = unary_union([sw_east, sw_west, sw_wh_n, sw_wh_s]).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    root.extrude_shapely(sidewalk_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    tactile_east = _gap_poly(
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.85,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 2.20,
        ys,
    ).intersection(sidewalk_union.buffer(-0.25))
    root.extrude_shapely(tactile_east, 0.15, 0.154, tactile_yellow, top_mat=tactile_yellow)

    # Low dropped-curb transition aprons (`坡口`, Z = 0.018 m, non-Apron stone) at office driveway mouths
    for dt in drive_throats:
        throat_lip = dt.intersection(sw_east.union(sw_west).union(sw_wh_n)).intersection(tile_clip)
        if not throat_lip.is_empty:
            root.extrude_shapely(throat_lip, -0.01, 0.018, ramp_granite, top_mat=ramp_granite)

    # Parcel `LotApron` strictly differenced against `all_road_poly.buffer(0.18)` + sidewalks + dividers -> `0.00%` road overlap!
    raw_apron = unary_union([
        _gap_poly(
            lambda wy: -14375.0,
            lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 4.5,
            ys,
        ),
        _gap_poly(
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 4.5,
            lambda wy: -14000.4,
            ys,
        ),
        _rect_poly(-14720.0, -14375.0, -9876.0, -9828.0),
    ])
    road_exclusion = unary_union([all_road_poly.buffer(0.18), sidewalk_union.buffer(0.04), ediv_curb, wdiv_curb, med_curb_poly])
    clean_apron = raw_apron.difference(road_exclusion).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Black Wrought-Iron Anti-Glare Fence down the center of the Fengke Rd Median (`S18_axis` prominent left fence!)
    for seg_y0, seg_y1 in ((-9996, -9624), (-9592, -9364), (-9332, -9008)):
        step = 4 if seg_y0 == -9592 else 8
        for wy_f in range(seg_y0, seg_y1, step):
            wy0, wy1 = float(wy_f), float(min(seg_y1, wy_f + step))
            mx0 = 0.5 * (interp_fk(FK_SB_CX, wy0) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, wy0) - 0.5 * W_MAIN)
            mx1 = 0.5 * (interp_fk(FK_SB_CX, wy1) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, wy1) - 0.5 * W_MAIN)
            x0_l, y0_l = w2l(mx0, wy0)
            x1_l, y1_l = w2l(mx1, wy1)
            root.cylinder((x0_l, y0_l, 0.18), (x0_l, y0_l, 1.38), 0.032, fence_black, 6)
            root.beam((x0_l, y0_l, 1.28), (x1_l, y1_l, 1.28), 0.035, 0.035, fence_black)
            root.beam((x0_l, y0_l, 0.48), (x1_l, y1_l, 0.48), 0.030, 0.030, fence_black)
            if -9592.0 <= wy0 <= -9430.0:
                for kp in range(1, 8):
                    t = kp / 8.0
                    px, py = x0_l + t * (x1_l - x0_l), y0_l + t * (y1_l - y0_l)
                    root.box((px, py, 0.88), (0.018, 0.018, 0.82), fence_black)

    # 5. Waihuan West Rd Markings & Real T-Junction (`-14115.10, -9886.31`) Stop Line, Crosswalk & Merge Guides!
    for i_w in range(len(WAIHUAN_PTS) - 1):
        x0, y0 = WAIHUAN_PTS[i_w]
        x1, y1 = WAIHUAN_PTS[i_w + 1]
        seg_l = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / seg_l, (y1 - y0) / seg_l
        nx_w, ny_w = -uy, ux
        # White edge lines along Waihuan West Rd
        if i_w < len(WAIHUAN_PTS) - 2:
            for side_s in (-6.55, 6.55):
                ea = w2l(max(-14999.6, x0 + nx_w * side_s), y0 + ny_w * side_s)
                eb = w2l(max(-14999.6, x1 + nx_w * side_s), y1 + ny_w * side_s)
                root.beam((*ea, 0.0032), (*eb, 0.0032), 0.13, 0.003, paint_white)
        s = 2.0
        max_s = seg_l - (18.0 if i_w == len(WAIHUAN_PTS) - 2 else 2.0)
        while s + 4.0 < max_s:
            xa, ya = w2l(x0 + ux * s, y0 + uy * s)
            xb, yb = w2l(x0 + ux * (s + 4.0), y0 + uy * (s + 4.0))
            root.beam((xa, ya, 0.0034), (xb, yb, 0.0034), 0.15, 0.003, paint_yellow)
            s += 9.0
    # T-junction eastbound stop line + pedestrian zebra across Waihuan mouth (`X = -14132.5`) + right-turn merge dashes
    quad_w(-14133.2, -14132.8, -9893.0, -9886.4, 0.0036, paint_white)
    for kz in range(6):
        zy = -9892.4 + kz * 2.15
        quad_w(-14136.8, -14134.0, zy, zy + 1.05, 0.0036, paint_white)
    for km in range(5):
        my_a = -9899.5 + km * 5.6
        sb_edge = interp_fk(FK_SB_CX, my_a) - 0.5 * W_MAIN
        quad_w(sb_edge - 0.08, sb_edge + 0.08, my_a, my_a + 2.6, 0.0036, paint_white)

    # Crosswalk zebras & stop lines at Wuquan Rd (`Y=-9608`) and Auto Museum S Rd (`Y=-9348`)
    for wy_j in (-9608.0, -9348.0):
        for sgn in (-1.0, 1.0):
            zy0 = wy_j + sgn * 12.6
            nb_c = interp_fk(FK_NB_CX, zy0)
            sb_c = interp_fk(FK_SB_CX, zy0)
            # Stop lines
            if sgn < 0:
                quad_w(nb_c - 5.3, nb_c + 5.3, zy0 - 2.2, zy0 - 1.75, 0.0036, paint_white)
            else:
                quad_w(sb_c - 5.3, sb_c + 5.3, zy0 + 1.75, zy0 + 2.2, 0.0036, paint_white)
            # E-W zebra stripes across NB & SB carriageways
            for zx_i in range(-5, 5):
                zx_nb = nb_c + zx_i * 1.05
                zx_sb = sb_c + zx_i * 1.05
                quad_w(zx_nb, zx_nb + 0.52, zy0 - 1.4, zy0 + 1.4, 0.0036, paint_white)
                quad_w(zx_sb, zx_sb + 0.52, zy0 - 1.4, zy0 + 1.4, 0.0036, paint_white)

    # 6. Road Wear (`beijing_assets.road`), Manhole Covers, Non-Motorized Lane Dividers & 3-Lane Boulevard Markings
    road_nb = root.child((*w2l(-14116.05, -9518.7), 0.0), math.pi * 0.5)
    worn_tracks(road_nb, -75.0, 165.0, (-3.70, 0.0, 3.70, 11.2), asphalt_wear, seed=26045)
    crack_seals(
        road_nb,
        (
            (-30.0, -1.8, 18.0, -1.6),
            (-12.0, 2.2, 34.0, 2.4),
            (18.0, -3.5, 65.0, -3.2),
        ),
        tar_seam,
        seed=26046,
    )
    for _ in range(22):
        wy_p = rng.uniform(-9590.0, -9365.0)
        wx_p = interp_fk(FK_NB_CX, wy_p) + rng.uniform(-5.0, 5.0)
        box_w(wx_p - 0.9, wx_p + 0.9, wy_p - 2.6, wy_p + 2.6, 0.0, 0.0011, asphalt_patch)
    for wx_m, wy_m in ((-14111.5, -9504.0), (-14118.2, -9488.0), (-14105.0, -9509.0), (-14103.6, -9472.0)):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

    # White solid edge lines + dedicated East non-motorized bike-lane separation line (`S18_axis` right!)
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
        # Continuous bike-lane separator line along East & West service/non-motorized lanes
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
