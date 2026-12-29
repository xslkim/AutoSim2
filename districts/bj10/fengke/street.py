"""BJ10 F03 `fengke` — Verified bullnose divider islands, straight N-S brick-red slow belt, stop line & main-road right-turn path.

Key BJ10 Revisions (`docs/parallel/BJ10.md` & `outputs/beijing_local/BJ09/acceptance.md`, checked against `BD_006 F03-YZ-F/R` & `BD_005 F03-WH-F/R`):
  1. Strictly retains `F03_RIGHT_TURN_PATH` on the Fengke Rd **southbound main carriageway** (`[-14180, -9889.35] -> [-14111.6, -9950.0]`),
     never substituting the auxiliary/slow lane, while preserving the exact `14.00 m` two-way `X = -15000.0` seam with F04 `fengtai-abp`.
  2. Reconciles the T-junction pavement layout with `F03-YZ-F/R` (`2021-04`) and `F03-WH-F/R` (`2021-04`):
       - Keeps the west brick-red non-motorized slow/bike belt (`FK_S_AsphaltBikeRed`) running **straight N-S** across the
         T-junction mouth (`[sb_w - W_DIV - 3.15, sb_w - W_DIV - 0.12]`), framed by continuous solid white east/west edge
         lines and white bicycle pavement markings, removing the unverified curved red corner ribbons onto Waihuan West Rd.
       - Places the N-S white zebra crosswalk immediately **west** of the straight brick-red slow belt (`F03-YZ-F` & `F03-WH-F`),
         connecting the NW and SW granite curb ramps directly.
       - Adds the Waihuan West Rd EB approach solid white stop line (`X = -14134.8`), solid white approach divider line,
         yellow no-stopping corner curb paint, and the north-curb rectangular brick-red non-motorized scooter parking bay
         (`X in [-14146.2, -14135.8]`) seen on the right of `F03-YZ-F`.
       - Enhances the rounded granite bullnose island heads (`Y = -9905.8` & `Y = -9867.2`) with gridded stone paver aprons
         around the grounded arched twin-arm boulevard lampposts and bare soil beds behind the paved tips (`F03-YZ-R`).
"""

from __future__ import annotations

import math
from random import Random

from shapely.geometry import LineString, Point, Polygon, box as shapely_box
from shapely.ops import unary_union

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

OX, OY = -14112.6, -9518.7

FK_WY = (-10000.0, -9945.0, -9886.31, -9750.0, -9616.45, -9598.88, -9518.70, -9349.24, -9000.0)
FK_SB_CX = (-14105.121, -14110.13, -14115.10, -14124.50, -14131.79, -14131.20, -14131.00, -14126.64, -14118.45)
FK_NB_CX = (-14088.814, -14093.78, -14099.29, -14109.70, -14116.20, -14116.10, -14116.05, -14112.40, -14102.00)

W_MAIN = 11.10
W_DIV = 2.70
W_SERVICE = 5.80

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

# Verified right-turn vehicle trajectory (Waihuan West Rd EB -> Fengke Rd SB main carriageway) — preserved strictly on main road!
F03_RIGHT_TURN_PATH = (
    (-14180.0, -9889.35),
    (-14150.0, -9889.05),
    (-14135.0, -9889.10),
    (-14127.0, -9890.20),
    (-14121.0, -9893.40),
    (-14116.8, -9898.80),
    (-14115.2, -9908.00),
    (-14113.4, -9928.00),
    (-14111.6, -9950.00),
)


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


def waihuan_strip(scope, pts: tuple[tuple[float, float], ...], off_n: float, off_s: float, z0: float, z1: float, mat: int, clip_x_min: float = -15000.0) -> None:
    poly = _waihuan_poly(pts, off_n, off_s, clip_x_min=clip_x_min)
    scope.extrude_shapely(poly, z0, z1, mat, top_mat=mat)


def _rect_poly(wx0: float, wx1: float, wy0: float, wy1: float) -> Polygon:
    x0, y0 = w2l(min(wx0, wx1), min(wy0, wy1))
    x1, y1 = w2l(max(wx0, wx1), max(wy0, wy1))
    return shapely_box(x0, y0, x1, y1)


def _line_poly(world_pts: list[tuple[float, float]], half_w: float) -> Polygon:
    return LineString([w2l(px, py) for px, py in world_pts]).buffer(half_w, cap_style="flat", join_style="mitre")


def _draw_chevron_gore(root, wx_left_fn, wx_right_fn, wy0: float, wy1: float, point_south: bool, mat: int) -> None:
    """Crisp white channelization gore border + 45-deg V-chevron bars (`F03-YZ-R`, `F03-WH-F` & `F03-WH-R`)."""
    n_seg = max(4, int(abs(wy1 - wy0) / 1.8))
    ys_g = [wy0 + k * (wy1 - wy0) / n_seg for k in range(n_seg + 1)]
    for fn in (wx_left_fn, wx_right_fn):
        for ya, yb in zip(ys_g, ys_g[1:]):
            p0 = w2l(fn(ya), ya)
            p1 = w2l(fn(yb), yb)
            root.beam((*p0, 0.0036), (*p1, 0.0036), 0.13, 0.0032, mat)
    y_flat = wy1 if point_south else wy0
    root.beam((*w2l(wx_left_fn(y_flat), y_flat), 0.0036), (*w2l(wx_right_fn(y_flat), y_flat), 0.0036), 0.13, 0.0032, mat)
    y_cur = wy0 + 1.4
    while y_cur <= wy1 - 1.4:
        xl = wx_left_fn(y_cur) + 0.12
        xr = wx_right_fn(y_cur) - 0.12
        if xr - xl > 0.42:
            xm = 0.5 * (xl + xr)
            dy_v = -0.65 * (xr - xl) if point_south else 0.65 * (xr - xl)
            pm = w2l(xm, y_cur + dy_v)
            pl = w2l(xl, y_cur)
            pr = w2l(xr, y_cur)
            root.beam((*pl, 0.0036), (*pm, 0.0036), 0.22, 0.0032, mat)
            root.beam((*pr, 0.0036), (*pm, 0.0036), 0.22, 0.0032, mat)
        y_cur += 2.25


def _draw_bike_stencil(root, wx: float, wy: float, point_south: bool, mat: int) -> None:
    """Simple crisp white non-motorized bicycle + directional arrow stencil on the brick-red slow belt (`F03-WH-R`)."""
    lx, ly = w2l(wx, wy)
    sgn = -1.0 if point_south else 1.0
    for dy_w in (-0.42, 0.42):
        root.cylinder((lx, ly + dy_w, 0.0020), (lx, ly + dy_w, 0.0038), 0.24, mat, 10)
    root.beam((lx - 0.04, ly - 0.42, 0.0038), (lx + 0.18, ly + 0.02, 0.0038), 0.07, 0.002, mat)
    root.beam((lx + 0.18, ly + 0.02, 0.0038), (lx - 0.04, ly + 0.42, 0.0038), 0.07, 0.002, mat)
    root.beam((lx - 0.22, ly + 0.35, 0.0038), (lx + 0.24, ly + 0.35, 0.0038), 0.07, 0.002, mat)
    ay0 = ly + sgn * 1.15
    ay1 = ly + sgn * 2.05
    root.beam((lx, ay0, 0.0038), (lx, ay1, 0.0038), 0.12, 0.002, mat)
    root.prism([(lx - 0.26, ay1), (lx + 0.26, ay1), (lx, ay1 + sgn * 0.48)], 0.0015, 0.0039, mat)


def build_street(ir, root) -> None:
    ir.skip_osm_way(126858727)
    rng = Random(290403)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"FK_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#53565b", rough=0.83, kind="asphalt")
    asphalt_service = mat("AsphaltService", "#5b5e64", rough=0.84, kind="asphalt")
    asphalt_bike_red = mat("AsphaltBikeRed", "#88473d", rough=0.80, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#474a4f", rough=0.79, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#404348", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#292a2c", rough=0.56)
    subgrade = mat("Subgrade", "#44423e", rough=0.92)
    apron_conc = mat("LotApron", "#7a7771", rough=0.85)
    sidewalk_paver = mat("SidewalkPaver", "#96928b", rough=0.78)
    island_paver = mat("IslandPaver", "#9f9b93", rough=0.74)
    island_joint = mat("IslandJoint", "#7c7870", rough=0.82)
    ramp_granite = mat("RampGranite", "#89857e", rough=0.77)
    curb_granite = mat("CurbGranite", "#918e87", rough=0.76)
    curb_no_stop_yel = mat("CurbNoStopYellow", "#cfa02e", rough=0.66, kind="paint")
    winter_turf = mat("WinterDryGrass", "#8d7a58", rough=0.90)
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

    # 1. Subgrade base strictly below road datum (`Z in [-0.36, -0.008]`)
    box_w(-14385.0, -14000.2, -10000.0, -9000.0, -0.36, -0.008, subgrade)
    box_w(-15000.0, -14385.0, -9998.0, -9710.0, -0.36, -0.008, subgrade)

    # 2. Unified Shapely 2D Road Network (`Z = 0.00 m`)
    ys = list(FK_WY)
    poly_sb = _ribbon_poly(lambda wy: interp_fk(FK_SB_CX, wy), 0.5 * W_MAIN, ys)
    poly_nb = _ribbon_poly(lambda wy: interp_fk(FK_NB_CX, wy), 0.5 * W_MAIN, ys)
    poly_ws = _ribbon_poly(lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - 0.5 * W_SERVICE, 0.5 * W_SERVICE, ys)
    poly_es = _ribbon_poly(lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + 0.5 * W_SERVICE, 0.5 * W_SERVICE, ys)

    # Waihuan West Rd + smooth right-in/right-out T-junction throat onto Fengke SB main carriageway (unbroken central median!)
    poly_waihuan_core = _waihuan_poly(WAIHUAN_PTS, 0.5 * W_WAIHUAN, -0.5 * W_WAIHUAN, clip_x_min=-15000.0)
    t_throat_pts = [
        w2l(-14145.5, -9879.2),
        w2l(-14133.0, -9876.2),
        w2l(interp_fk(FK_SB_CX, -9869.0) - 0.5 * W_MAIN, -9869.0),
        w2l(interp_fk(FK_SB_CX, -9869.0) + 0.35, -9869.0),
        w2l(interp_fk(FK_SB_CX, -9904.2) + 0.35, -9904.2),
        w2l(interp_fk(FK_SB_CX, -9904.2) - 0.5 * W_MAIN, -9904.2),
        w2l(-14127.8, -9899.6),
        w2l(-14134.5, -9896.2),
        w2l(-14145.5, -9893.7),
    ]
    poly_t_throat = Polygon(t_throat_pts).buffer(0)
    poly_waihuan = unary_union([poly_waihuan_core, poly_t_throat])

    # Intersecting cross streets along Waihuan West Rd
    p_gc_s1 = _line_poly([(-14896.62, -10000.0), (-14897.11, -9881.65), (-14894.60, -9808.70), (-14893.2, -9720.0)], 6.0)
    p_gc_s1_box = _rect_poly(-14908.0, -14886.0, -9893.0, -9870.0)
    p_kj_sb = _line_poly([(-14735.5, -9720.0), (-14733.92, -9886.87), (-14729.6, -10000.0)], 5.0)
    p_kj_nb = _line_poly([(-14720.2, -10000.0), (-14724.78, -9887.52), (-14729.5, -9720.0)], 5.0)
    p_kj_box = _rect_poly(-14748.0, -14710.0, -9899.0, -9875.5)
    p_mid_br = _line_poly([(-14573.04, -9888.33), (-14573.04, -9867.64), (-14575.79, -9832.85), (-14582.5, -9740.0)], 4.8)
    p_rd9_sb = _line_poly([(-14436.0, -9720.0), (-14432.96, -9889.12), (-14429.8, -10000.0)], 4.6)
    p_rd9_nb = _line_poly([(-14419.5, -10000.0), (-14422.46, -9889.18), (-14426.0, -9720.0)], 4.6)
    p_rd9_box = _rect_poly(-14440.0, -14415.5, -9900.0, -9878.0)

    cross_polys = [p_gc_s1, p_gc_s1_box, p_kj_sb, p_kj_nb, p_kj_box, p_rd9_sb, p_rd9_nb, p_rd9_box]
    for wy_cross in (-9608.0, -9348.0):
        cross_polys.append(_rect_poly(-14378.0, -14000.2, wy_cross - 10.5, wy_cross + 10.5))
        sb_c = interp_fk(FK_SB_CX, wy_cross)
        nb_c = interp_fk(FK_NB_CX, wy_cross)
        cross_polys.append(_rect_poly(sb_c - 0.5 * W_MAIN - W_DIV - W_SERVICE - 5.5, nb_c + 0.5 * W_MAIN + W_DIV + W_SERVICE + 5.5, wy_cross - 15.5, wy_cross + 15.5))

    drive_throats = [
        p_mid_br,
        _rect_poly(-14998.5, -14991.5, -9856.0, -9832.0),
        _rect_poly(-14953.0, -14943.0, -9900.0, -9868.0),
        _rect_poly(-14929.0, -14920.0, -9875.0, -9852.0),
        _rect_poly(-14830.0, -14820.0, -9904.0, -9884.0),
        _rect_poly(-14824.0, -14815.0, -9884.0, -9866.0),
        _rect_poly(-14656.0, -14645.0, -9906.0, -9868.0),
        _rect_poly(-14478.0, -14467.0, -9906.0, -9870.0),
        _rect_poly(-14316.0, -14306.0, -9906.0, -9872.0),
        _rect_poly(-14222.0, -14211.0, -9905.0, -9872.0),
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

    # 2b. Brick-Red Non-Motorized Bike / Slow Belt (`红色慢行带`, `Z = 0.0012 m`, verified against `F03-YZ-F/R` & `F03-WH-F/R`!)
    red_polys = []
    for wy_r0, wy_r1 in ((-9518.0, -9486.0), (-9448.0, -9426.0), (-9374.0, -9360.0)):
        ym = 0.5 * (wy_r0 + wy_r1)
        ec_outer = interp_fk(FK_NB_CX, ym) + 0.5 * W_MAIN + W_DIV + W_SERVICE
        red_polys.append(_rect_poly(ec_outer - 2.45, ec_outer - 0.12, wy_r0, wy_r1).intersection(service_road_poly))

    # Straight N-S brick-red slow/bike belt along Fengke Rd SB west slow lane (`Y = -9996 .. -9624`),
    # continuing straight across the Waihuan T-mouth (`F03-YZ-F`, `F03-WH-F`, `F03-WH-R`) without curving west onto Waihuan,
    # PLUS the dedicated north-curb brick-red scooter parking box (`X in [-14146.2, -14135.8]`) seen on the right of `F03-YZ-F`:
    ys_w_red = [-9996.0, -9945.0, -9905.0, -9886.31, -9868.0, -9750.0, -9624.0]
    p_fk_west_red = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - 3.15,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - 0.12,
        ys_w_red,
    )
    p_scooter_bay_red = Polygon([
        w2l(-14146.2, -9879.45),
        w2l(-14135.8, -9877.15),
        w2l(-14135.8, -9879.55),
        w2l(-14146.2, -9881.80),
    ]).buffer(0)
    red_t_union = unary_union([p_fk_west_red, p_scooter_bay_red]).intersection(all_road_poly.buffer(-0.08))
    red_polys.append(red_t_union)
    root.extrude_shapely(unary_union(red_polys), -0.02, 0.0012, asphalt_bike_red, top_mat=asphalt_bike_red)

    # White rectangular frame around the north-curb scooter parking bay (`F03-YZ-F` right foreground!)
    bay_corners = [(-14146.2, -9879.48), (-14135.8, -9877.20), (-14135.8, -9879.55), (-14146.2, -9881.80), (-14146.2, -9879.48)]
    for (bx0, by0), (bx1, by1) in zip(bay_corners, bay_corners[1:]):
        root.beam((*w2l(bx0, by0), 0.0036), (*w2l(bx1, by1), 0.0036), 0.11, 0.003, paint_white)

    # White bicycle directional stencils on the straight N-S brick-red slow belt (`F03-WH-R` beside bullnose!)
    for wy_st in (-9910.2, -9863.2):
        wx_st = interp_fk(FK_SB_CX, wy_st) - 0.5 * W_MAIN - W_DIV - 1.63
        _draw_bike_stencil(root, wx_st, wy_st, point_south=True, mat=paint_white)

    # 3. Unbroken Central Median, Rounded Bullnose West Divider Islands (`F03-YZ-R` & `F03-WH-R`), Sidewalks & `LotApron`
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

    # West Main-Service Divider (`wdiv_curb`) split cleanly across the T-junction mouth `Y in [-9905.8, -9867.2]`
    # with semicircular granite bullnose heads + gridded stone paver aprons (`F03-YZ-R` & `F03-WH-R`!)
    t_div_gap = _rect_poly(-14140.0, -14105.0, -9905.8, -9867.2)
    s_nose_cx = interp_fk(FK_SB_CX, -9905.8) - 0.5 * W_MAIN - 0.5 * W_DIV
    n_nose_cx = interp_fk(FK_SB_CX, -9867.2) - 0.5 * W_MAIN - 0.5 * W_DIV
    s_bullnose = Point(*w2l(s_nose_cx, -9905.8)).buffer(0.5 * W_DIV - 0.04, quad_segs=16)
    n_bullnose = Point(*w2l(n_nose_cx, -9867.2)).buffer(0.5 * W_DIV - 0.04, quad_segs=16)
    wdiv_raw = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN,
        ys,
    ).difference(t_div_gap)
    wdiv_curb = unary_union([wdiv_raw, s_bullnose, n_bullnose]).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)

    p_nose_paver = unary_union([
        _rect_poly(-14130.0, -14110.0, -9911.8, -9904.4),
        _rect_poly(-14132.0, -14112.0, -9868.6, -9861.2),
    ]).intersection(wdiv_curb.buffer(-0.18))
    wdiv_turf = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV + 0.24,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - 0.24,
        ys,
    ).difference(_rect_poly(-14140.0, -14105.0, -9911.9, -9861.1)).difference(all_road_poly.buffer(0.32)).intersection(apron_clip)

    root.extrude_shapely(unary_union([ediv_curb, wdiv_curb]), -0.01, 0.16, curb_granite, top_mat=curb_granite)
    root.extrude_shapely(p_nose_paver, 0.16, 0.166, island_paver, top_mat=island_paver)
    # Transverse stone paver joints on the south & north bullnose island aprons (`F03-YZ-R` foreground detail!)
    for wy_jt in (-9911.0, -9910.0, -9909.0, -9908.0, -9907.0, -9906.0, -9868.0, -9867.0, -9866.0, -9865.0, -9864.0, -9863.0):
        cx_jt = interp_fk(FK_SB_CX, wy_jt) - 0.5 * W_MAIN - 0.5 * W_DIV
        box_w(cx_jt - 1.02, cx_jt + 1.02, wy_jt - 0.025, wy_jt + 0.025, 0.165, 0.1675, island_joint)
    root.extrude_shapely(ediv_turf, 0.0, 0.185, winter_turf, top_mat=winter_turf)
    root.extrude_shapely(wdiv_turf, 0.0, 0.185, hedge_soil, top_mat=hedge_soil)

    for wy_t in range(-9550, -9368, 16):
        wy_f = float(wy_t)
        ex_c = interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + 0.5 * W_DIV
        box_w(ex_c - 0.72, ex_c + 0.72, wy_f - 0.72, wy_f + 0.72, 0.16, 0.192, curb_granite)
        box_w(ex_c - 0.56, ex_c + 0.56, wy_f - 0.56, wy_f + 0.56, 0.16, 0.196, hedge_soil)

    # Sidewalks along Fengke Rd, Waihuan West Rd, N-S cross streets + broadened SW/NW T-junction corner aprons (`Z = 0.15 m`)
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
    sw_t_corners = poly_t_throat.buffer(5.4, join_style="round").intersection(_rect_poly(-14152.0, -14125.0, -9912.0, -9862.0))
    sw_cross = unary_union([p_gc_s1.buffer(3.2), p_kj_sb.buffer(3.2), p_kj_nb.buffer(3.2), p_rd9_sb.buffer(3.0), p_rd9_nb.buffer(3.0)]).difference(all_road_poly)
    sidewalk_union = unary_union([sw_east, sw_west, sw_wh_n, sw_wh_s, sw_t_corners, sw_cross]).difference(all_road_poly.buffer(0.06)).intersection(tile_clip)
    root.extrude_shapely(sidewalk_union, -0.01, 0.15, sidewalk_paver, top_mat=sidewalk_paver)

    # Yellow no-stopping painted curb edge along the NW & SW T-junction throat corners (`F03-YZ-F` right curb!)
    for curb_pts in (
        [(-14147.0, -9879.1), (-14133.5, -9876.1), (-14129.0, -9872.0)],
        [(-14147.0, -9893.8), (-14134.8, -9896.3), (-14129.2, -9899.2)],
    ):
        for (cx0, cy0), (cx1, cy1) in zip(curb_pts, curb_pts[1:]):
            root.beam((*w2l(cx0, cy0), 0.152), (*w2l(cx1, cy1), 0.152), 0.22, 0.015, curb_no_stop_yel)

    tactile_union = unary_union([
        _gap_poly(
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.85,
            lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 2.20,
            ys,
        ),
        _gap_poly(
            lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 2.20,
            lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 1.85,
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

    raw_apron = unary_union([
        _gap_poly(lambda wy: -14375.0, lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 4.5, ys),
        _gap_poly(lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 4.5, lambda wy: -14000.4, ys),
        _rect_poly(-14999.5, -14130.0, -9996.0, -9725.0),
    ])
    road_exclusion = unary_union([all_road_poly.buffer(0.18), sidewalk_union.buffer(0.04), ediv_curb, wdiv_curb, med_curb_poly, kj_med, r9_med])
    clean_apron = raw_apron.difference(road_exclusion).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Black Wrought-Iron Anti-Glare Fence down Fengke Rd Central Median (unbroken across Y=-9886.31!)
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
            if (-9592.0 <= wy0 <= -9430.0) or (-9935.0 <= wy0 <= -9840.0):
                for kp in range(1, 8):
                    t = kp / 8.0
                    px, py = x0_l + t * (x1_l - x0_l), y0_l + t * (y1_l - y0_l)
                    root.box((px, py, 0.88), (0.018, 0.018, 0.82), fence_black)

    # 5. Waihuan West Rd Markings, Stop Line, Zebra Crosswalk West of Straight Red Belt & White V-Chevron Gores (`F03-YZ-F/R`, `F03-WH-F/R`)
    wh_cross_xs = (-14897.1, -14729.0, -14427.7)
    for i_w in range(len(WAIHUAN_PTS) - 1):
        x0, y0 = WAIHUAN_PTS[i_w]
        x1, y1 = WAIHUAN_PTS[i_w + 1]
        seg_l = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / seg_l, (y1 - y0) / seg_l
        nx_w, ny_w = -uy, ux
        s = 2.0
        max_s = seg_l - (24.0 if i_w == len(WAIHUAN_PTS) - 2 else 2.0)
        while s + 4.2 < max_s:
            xm = x0 + ux * (s + 2.1)
            if not any(abs(xm - cx_j) < 16.0 for cx_j in wh_cross_xs):
                xa, ya = w2l(x0 + ux * s, y0 + uy * s)
                xb, yb = w2l(x0 + ux * (s + 4.2), y0 + uy * (s + 4.2))
                root.beam((xa, ya, 0.0034), (xb, yb, 0.0034), 0.15, 0.003, paint_yellow)
                for side_s in (-6.55, -4.55, 4.55, 6.55):
                    if xm > -14210.0 and abs(side_s) > 6.0:
                        continue
                    px0 = max(-14999.7, x0 + ux * s + nx_w * side_s)
                    px1 = max(-14999.7, x0 + ux * (s + 7.5) + nx_w * side_s)
                    ea = w2l(px0, y0 + uy * s + ny_w * side_s)
                    eb = w2l(px1, y0 + uy * min(max_s, s + 7.5) + ny_w * side_s)
                    root.beam((*ea, 0.0032), (*eb, 0.0032), 0.12, 0.003, paint_white)
            s += 9.0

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

    # Waihuan EB approach solid white centerline (`X in [-14151.5, -14134.8]`) & crisp EB stop line (`X = -14134.8`, `F03-YZ-F`!):
    root.beam((*w2l(-14151.5, -9886.65), 0.0036), (*w2l(-14134.8, -9886.50), 0.0036), 0.15, 0.003, paint_white)
    quad_w(-14135.22, -14134.80, -9893.20, -9886.45, 0.0036, paint_white)

    # N-S white zebra crosswalk placed immediately WEST of the straight N-S brick-red slow belt (`F03-YZ-F` & `F03-WH-F`!):
    for kz in range(9):
        zy = -9895.6 + kz * 2.15
        red_w_edge = interp_fk(FK_SB_CX, zy + 0.5) - 0.5 * W_MAIN - W_DIV - 3.15
        quad_w(red_w_edge - 3.85, red_w_edge - 0.45, zy, zy + 1.05, 0.0036, paint_white)

    # Right-turn arrow on Waihuan EB approach lane (`X = -14145, Y = -9889.0`, before stop line!)
    quad_w(-14147.8, -14143.4, -9889.18, -9888.86, 0.0036, paint_white)
    quad_w(-14143.7, -14143.4, -9890.15, -9888.86, 0.0036, paint_white)
    root.prism([w2l(-14144.3, -9890.15), w2l(-14142.8, -9890.15), w2l(-14143.55, -9891.25)], 0.0, 0.0036, paint_white)

    # Dashed lane-merge guide across T-junction mouth (`X = sb_west_edge`) + continuous solid white borders of straight red slow belt!
    for km in range(6):
        my_a = -9902.5 + km * 5.6
        sb_edge = interp_fk(FK_SB_CX, my_a) - 0.5 * W_MAIN
        quad_w(sb_edge - 0.08, sb_edge + 0.08, my_a, my_a + 2.7, 0.0036, paint_white)
    for red_off in (-0.12, -3.15):
        y_r0 = -9905.5
        while y_r0 < -9867.5:
            y_r1 = min(-9867.5, y_r0 + 3.2)
            x_r0 = interp_fk(FK_SB_CX, y_r0) - 0.5 * W_MAIN - W_DIV + red_off
            x_r1 = interp_fk(FK_SB_CX, y_r1) - 0.5 * W_MAIN - W_DIV + red_off
            root.beam((*w2l(x_r0, y_r0), 0.0036), (*w2l(x_r1, y_r1), 0.0036), 0.12, 0.003, paint_white)
            y_r0 = y_r1

    # White V-chevron channelization gores (`白色导流线`, directly seen in `F03-YZ-R`, `F03-WH-F` & `F03-WH-R`!)
    _draw_chevron_gore(
        root,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV + 0.15,
        lambda wy: (interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV + 0.30)
        + ((wy - (-9882.0)) / 13.2) * (W_DIV - 0.45),
        -9882.0,
        -9868.8,
        point_south=True,
        mat=paint_white,
    )
    _draw_chevron_gore(
        root,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV + 0.15,
        lambda wy: (interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - 0.15)
        - ((wy - (-9904.2)) / 10.7) * (W_DIV - 0.45),
        -9904.2,
        -9893.5,
        point_south=False,
        mat=paint_white,
    )

    wh_r1 = root.child((*w2l(-14940.0, -9873.0), 0.0), -0.193)
    worn_tracks(wh_r1, -55.0, 95.0, (-3.3, -1.6, 1.6, 3.3), asphalt_wear, seed=28047)
    wh_r2 = root.child((*w2l(-14240.0, -9887.8), 0.0), 0.009)
    worn_tracks(wh_r2, -90.0, 108.0, (-3.3, -1.6, 1.6, 3.3), asphalt_wear, seed=28048)

    for wx_m, wy_m in (
        (-14962.0, -9871.2), (-14922.0, -9878.5), (-14276.0, -9890.8), (-14215.0, -9889.5),
        (-14124.8, -9885.0), (-14111.5, -9504.0), (-14118.2, -9488.0), (-14105.0, -9509.0), (-14103.6, -9472.0),
    ):
        lx_m, ly_m = w2l(wx_m, wy_m)
        iron_cover(root, lx_m, ly_m, cast_iron, drain_pit)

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
            if off < 0 and -9904.5 <= ym <= -9868.0:
                continue
            quad_w(sb_c + off - 0.065, sb_c + off + 0.065, wy0, wy1, 0.0034, paint_white)
        ec_bike = nb_c + 0.5 * W_MAIN + W_DIV + W_SERVICE - 2.45
        quad_w(ec_bike - 0.06, ec_bike + 0.06, wy0 + 1.2, wy1 - 1.2, 0.0034, paint_white)
        wc_bike = sb_c - 0.5 * W_MAIN - W_DIV - 3.15
        if not (-9905.5 <= ym <= -9867.5):
            quad_w(wc_bike - 0.06, wc_bike + 0.06, wy0 + 1.2, wy1 - 1.2, 0.0034, paint_white)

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
