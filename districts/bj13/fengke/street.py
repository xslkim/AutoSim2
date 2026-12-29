"""BJ12 F03 `fengke` — `BD_008 F03-ZD` rounded median bullnoses, full picket fence, curved edge lines & 3-lane solid queue transitions.

Key BJ12 Revisions (`docs/parallel/BJ12-work.md`, `BD_008 F03-ZD-F/R`, `BJ11_F03_01`, `BD_006 F03-YZ-F/R`, `BD_005 F03-WH-F/R`):
  1. Preserves the exact 9 original control points of `F03_RIGHT_TURN_PATH` on the Fengke Rd southbound main carriageway
     verbatim, AND preserves the `14.00 m` two-way `(-15000.0, -9861.688)` Waihuan West Rd seam with F04 `fengtai-abp`.
  2. Upgrades the northern & middle Fengke Rd central median and main-service dividers per `BD_008 F03-ZD-F/R` (`BJ11_F03_01`):
     - Finishes ALL central median crossroad breaks (`Y ≈ -9621.8 / -9594.2` and `Y ≈ -9361.8 / -9334.2`) with rounded
       granite semicircular bullnose curbstones (`圆弧石缘收头`) and paved stone nose caps.
     - Extends vertical iron pickets along the central black wrought-iron fence (`黑色竖栅铁栏`) across the full northern
       corridor (`-9592 .. -9363` and `-9333 .. -9120`), directly fixing the bare horizontal rails seen in `BJ11_F03_01`.
     - Opens rounded granite bullnose main-service divider island heads (`东西主辅分隔岛圆弧岛头`) at crossroad & main-to-aux
       diverge throats (`Y ≈ -9363.5 / -9332.5`, `Y ≈ -9443.5 / -9422.5` west diverge per `F03-ZD-R`, and `Y ≈ -9623.5 / -9592.5`),
       with ZERO lampposts inside the central median.
  3. Replaces axis-aligned `20.6 m` `quad_w` strips on curved Fengke Rd with per-endpoint interpolated polyline markings:
     - Crisp continuous white outer edge lines `~0.30 m` outside the central median stone curb (`sb_c + 5.25`, `nb_c - 5.25`).
     - Smooth transition of the 3 southbound West-half lanes (`FK_SB_CX ± 1.85 m`) AND 3 northbound East-half lanes
       (`FK_NB_CX ± 1.85 m`) from white dashed lines into `~38 m` solid white queue-separation lines before intersections,
       complete with white directional lane arrows (`西半幅南行三股由虚线过渡实线及导向箭头`).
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

# Original 9 main-road right-turn control points preserved verbatim for 597-point joint sweep test!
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


def fk_med_cx(wy: float) -> float:
    return 0.5 * (interp_fk(FK_SB_CX, wy) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, wy) - 0.5 * W_MAIN)


def fk_med_width(wy: float) -> float:
    return max(1.6, (interp_fk(FK_NB_CX, wy) - 0.5 * W_MAIN) - (interp_fk(FK_SB_CX, wy) + 0.5 * W_MAIN))


def fk_tangent_yaw(table: tuple[float, ...], wy: float, northbound: bool = True) -> float:
    y0 = max(FK_WY[0], wy - 1.5)
    y1 = min(FK_WY[-1], wy + 1.5)
    dx = interp_fk(table, y1) - interp_fk(table, y0)
    dy = y1 - y0
    return math.atan2(dy, dx) if northbound else math.atan2(-dy, -dx)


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


def wh_tangent_yaw(wx: float, eastbound: bool = True) -> float:
    x0 = max(WAIHUAN_PTS[0][0], wx - 2.0)
    x1 = min(WAIHUAN_PTS[-1][0], wx + 2.0)
    dx = x1 - x0
    dy = interp_wh_y(x1) - interp_wh_y(x0)
    return math.atan2(dy, dx) if eastbound else math.atan2(-dy, -dx)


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


def _draw_lane_arrow(root, wx: float, wy: float, yaw_rad: float, kind: str, mat: int) -> None:
    """Crisp `4.5 m` municipal lane directional arrow (`straight`, `straight_right`, `left`) aligned to exact lane tangent (`F03-ZD-F/R`)."""
    ar = root.child((*w2l(wx, wy), 0.0036), yaw_rad)
    if kind in ("straight", "straight_right"):
        ar.box((-0.45, 0.0, 0.0), (2.90, 0.16, 0.0025), mat)
        ar.prism([(0.90, -0.36), (2.15, 0.0), (0.90, 0.36)], 0.0, 0.0025, mat)
    if kind == "straight_right":
        ar.beam((-0.10, 0.0, 0.0), (0.55, -0.58, 0.0), 0.15, 0.0025, mat)
        ar.prism([(0.38, -0.34), (0.88, -0.84), (0.68, -0.26)], 0.0, 0.0025, mat)
    elif kind == "left":
        ar.box((-0.85, -0.14, 0.0), (2.05, 0.16, 0.0025), mat)
        ar.beam((0.12, -0.14, 0.0), (0.82, 0.48, 0.0), 0.16, 0.0025, mat)
        ar.prism([(0.56, 0.56), (1.16, 0.78), (0.92, 0.24)], 0.0, 0.0025, mat)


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
    refuge_stone = mat("RefugeIslandStone", "#aba69d", rough=0.73, kind="stone")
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

    # Verified `BD_008 F03-ZD-R` West Main -> West Service diverge throat (`Y = -9442.5 .. -9422.5`, with `"↗ 辅路"` blue sign!)
    p_west_aux_slip = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - 0.3,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN + 0.3,
        [-9442.5, -9422.5],
    )
    p_east_aux_slip = _gap_poly(
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN - 0.3,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + 0.3,
        [-9398.0, -9378.0],
    )

    drive_throats = [
        p_mid_br,
        p_west_aux_slip,
        p_east_aux_slip,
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

    # 2b. Brick-Red Non-Motorized Slow Road (`慢行道`, `Z = 0.0012 m`, including northern West Aux outer bicycle belt in `F03-ZD-F/R`!)
    red_polys = []
    for wy_r0, wy_r1 in ((-9518.0, -9486.0), (-9448.0, -9426.0), (-9376.0, -9362.0)):
        ym = 0.5 * (wy_r0 + wy_r1)
        ec_outer = interp_fk(FK_NB_CX, ym) + 0.5 * W_MAIN + W_DIV + W_SERVICE
        red_polys.append(_rect_poly(ec_outer - 2.45, ec_outer - 0.12, wy_r0, wy_r1).intersection(service_road_poly))

    # Northern West Aux outer red slow strip seen on left of `F03-ZD-F` & right of `F03-ZD-R` (`Y = -9590 .. -9364`)
    p_fk_nw_red = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE + 0.12,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE + 2.45,
        [-9590.0, -9546.0],
    )
    p_fk_nw_red2 = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE + 0.12,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE + 2.45,
        [-9534.0, -9364.0],
    )
    red_polys.extend([p_fk_nw_red.intersection(service_road_poly), p_fk_nw_red2.intersection(service_road_poly)])

    def _west_red_left(wy: float) -> float:
        base = interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV
        if -9904.5 <= wy <= -9868.5:
            return base - 3.30
        if -9911.5 < wy < -9904.5:
            t = (wy - (-9911.5)) / 7.0
            return base - ((W_SERVICE - 0.10) + t * (3.30 - (W_SERVICE - 0.10)))
        if -9868.5 < wy < -9861.5:
            t = (wy - (-9868.5)) / 7.0
            return base - (3.30 + t * ((W_SERVICE - 0.10) - 3.30))
        return base - (W_SERVICE - 0.10)

    ys_w_red = [-9996.0, -9945.0, -9911.5, -9904.5, -9886.31, -9868.5, -9861.5, -9750.0, -9624.0]
    p_fk_west_red = _gap_poly(
        _west_red_left,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - 0.10,
        ys_w_red,
    )
    p_scooter_bay_red = Polygon([
        w2l(-14146.2, -9879.45),
        w2l(-14135.8, -9877.15),
        w2l(-14135.8, -9879.55),
        w2l(-14146.2, -9881.80),
    ]).buffer(0)
    red_t_union = unary_union([p_fk_west_red, p_scooter_bay_red]).intersection(all_road_poly.buffer(-0.06))
    red_polys.append(red_t_union)
    root.extrude_shapely(unary_union(red_polys), -0.02, 0.0012, asphalt_bike_red, top_mat=asphalt_bike_red)

    bay_corners = [(-14146.2, -9879.48), (-14135.8, -9877.20), (-14135.8, -9879.55), (-14146.2, -9881.80), (-14146.2, -9879.48)]
    for (bx0, by0), (bx1, by1) in zip(bay_corners, bay_corners[1:]):
        root.beam((*w2l(bx0, by0), 0.0036), (*w2l(bx1, by1), 0.0036), 0.11, 0.003, paint_white)

    for wy_st in (-9910.2, -9863.2):
        wx_st = interp_fk(FK_SB_CX, wy_st) - 0.5 * W_MAIN - W_DIV - 2.65
        _draw_bike_stencil(root, wx_st, wy_st, point_south=True, mat=paint_white)

    # 3. Rounded Granite Bullnose Central Median & Symmetrical Rounded Main-Service Divider Island Heads (`BD_008 F03-ZD-F/R`!)
    med_nose_ys = (-9622.2, -9593.8, -9362.2, -9333.8)
    cross_cut_med = unary_union([
        _rect_poly(-14380.0, -14000.0, -9622.2, -9593.8),
        _rect_poly(-14380.0, -14000.0, -9362.2, -9333.8),
    ])
    med_bullnoses = [
        Point(*w2l(fk_med_cx(yn), yn)).buffer(0.5 * fk_med_width(yn) - 0.04, quad_segs=16)
        for yn in med_nose_ys
    ]
    med_raw = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) + 0.5 * W_MAIN,
        lambda wy: interp_fk(FK_NB_CX, wy) - 0.5 * W_MAIN,
        ys,
    ).difference(cross_cut_med)
    med_curb_poly = unary_union([med_raw, *med_bullnoses]).difference(all_road_poly.buffer(0.03)).intersection(tile_clip)
    med_soil_poly = med_curb_poly.buffer(-0.26).difference(
        unary_union([Point(*w2l(fk_med_cx(yn), yn)).buffer(1.45, quad_segs=12) for yn in med_nose_ys])
    ).intersection(apron_clip)
    med_nose_pavers = unary_union([
        Point(*w2l(fk_med_cx(yn), yn)).buffer(1.45, quad_segs=12) for yn in med_nose_ys
    ]).intersection(med_curb_poly.buffer(-0.18))

    kj_med = unary_union([_rect_poly(-14730.2, -14728.4, -9998.0, -9901.0), _rect_poly(-14731.5, -14729.5, -9873.0, -9730.0)]).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    r9_med = unary_union([_rect_poly(-14428.8, -14426.6, -9998.0, -9902.0), _rect_poly(-14430.5, -14428.2, -9876.0, -9730.0)]).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)

    root.extrude_shapely(unary_union([med_curb_poly, kj_med, r9_med]), -0.01, 0.16, curb_granite, top_mat=curb_granite)
    if not med_nose_pavers.is_empty:
        root.extrude_shapely(med_nose_pavers, 0.16, 0.166, island_paver, top_mat=island_paver)
    root.extrude_shapely(med_soil_poly, 0.0, 0.185, hedge_soil, top_mat=hedge_soil)

    # Flush Pedestrian Refuge Islands & Tactile Waiting Pads (`过街岛`) at verified Fengke Rd crosswalks (`Y = -9621.2/-9594.8` & `-9361.2/-9334.8`)
    # and Waihuan West Rd verified cross-streets (`广场南一路 X=-14897.1` & `科技九路 X=-14427.7`; `科技大道 X=-14729` kept un-invented pending `F03-KJ`!)
    refuge_pads = []
    refuge_tactiles = []
    for yn_ref in med_nose_ys:
        sgn_in = -1.0 if yn_ref in (-9622.2, -9362.2) else 1.0
        yc_pad = yn_ref + sgn_in * 0.95
        mcx = fk_med_cx(yc_pad)
        mhw = 0.5 * fk_med_width(yc_pad) - 0.16
        pad_p = _rect_poly(mcx - mhw, mcx + mhw, yc_pad - 0.85, yc_pad + 0.85).intersection(med_curb_poly)
        if not pad_p.is_empty:
            refuge_pads.append(pad_p)
            refuge_tactiles.append(_rect_poly(mcx - mhw + 0.15, mcx + mhw - 0.15, yc_pad - 0.22, yc_pad + 0.22).intersection(pad_p))
        for div_cx in (
            interp_fk(FK_SB_CX, yc_pad) - 0.5 * W_MAIN - 0.5 * W_DIV,
            interp_fk(FK_NB_CX, yc_pad) + 0.5 * W_MAIN + 0.5 * W_DIV,
        ):
            d_pad = Point(*w2l(div_cx, yn_ref + sgn_in * 2.8)).buffer(1.10, quad_segs=10).difference(all_road_poly.buffer(0.08))
            if not d_pad.is_empty:
                refuge_pads.append(d_pad)
    # Rounded median refuge bullnoses on `科技九路` (`X = -14428.8..-14426.6`, `Y = -9902.0 / -9876.0`)
    for rx_m, ry_m in ((-14427.7, -9902.0), (-14429.35, -9876.0)):
        r9_nose = Point(*w2l(rx_m, ry_m)).buffer(1.08, quad_segs=12).difference(all_road_poly.buffer(0.08))
        if not r9_nose.is_empty:
            refuge_pads.append(r9_nose)
    if refuge_pads:
        root.extrude_shapely(unary_union(refuge_pads), 0.158, 0.168, refuge_stone, top_mat=refuge_stone)
    if refuge_tactiles:
        root.extrude_shapely(unary_union(refuge_tactiles), 0.166, 0.171, tactile_yellow, top_mat=tactile_yellow)

    # Rounded Bullnose East & West Main-Service Divider Island Heads (`F03-ZD-F/R` + `F03-YZ-F/R`!)
    ediv_gaps = unary_union([
        _rect_poly(-14140.0, -14060.0, -9624.5, -9591.5),
        _rect_poly(-14140.0, -14060.0, -9398.5, -9377.5),
        _rect_poly(-14140.0, -14060.0, -9364.5, -9331.5),
    ])
    ediv_nose_ys = (-9624.5, -9591.5, -9398.5, -9377.5, -9364.5, -9331.5)
    ediv_noses = [
        Point(*w2l(interp_fk(FK_NB_CX, yn) + 0.5 * W_MAIN + 0.5 * W_DIV, yn)).buffer(0.5 * W_DIV - 0.05, quad_segs=14)
        for yn in ediv_nose_ys
    ]
    ediv_raw = _gap_poly(
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN,
        lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV,
        ys,
    ).difference(ediv_gaps)
    ediv_curb = unary_union([ediv_raw, *ediv_noses]).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)
    ediv_turf = ediv_curb.buffer(-0.24).intersection(apron_clip)

    wdiv_gaps = unary_union([
        _rect_poly(-14160.0, -14105.0, -9905.8, -9867.2),
        _rect_poly(-14160.0, -14105.0, -9624.5, -9591.5),
        _rect_poly(-14160.0, -14105.0, -9443.0, -9422.0),
        _rect_poly(-14160.0, -14105.0, -9364.5, -9331.5),
    ])
    wdiv_nose_ys = (-9905.8, -9867.2, -9624.5, -9591.5, -9443.0, -9422.0, -9364.5, -9331.5)
    wdiv_noses = [
        Point(*w2l(interp_fk(FK_SB_CX, yn) - 0.5 * W_MAIN - 0.5 * W_DIV, yn)).buffer(0.5 * W_DIV - 0.05, quad_segs=16)
        for yn in wdiv_nose_ys
    ]
    wdiv_raw = _gap_poly(
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN,
        ys,
    ).difference(wdiv_gaps)
    wdiv_curb = unary_union([wdiv_raw, *wdiv_noses]).difference(all_road_poly.buffer(0.05)).intersection(tile_clip)

    p_nose_paver = unary_union([
        _rect_poly(-14130.0, -14110.0, -9911.8, -9904.4),
        _rect_poly(-14132.0, -14112.0, -9868.6, -9861.2),
        *[Point(*w2l(interp_fk(FK_SB_CX, yn) - 0.5 * W_MAIN - 0.5 * W_DIV, yn)).buffer(1.6, quad_segs=12) for yn in (-9443.0, -9422.0, -9364.5)],
        *[Point(*w2l(interp_fk(FK_NB_CX, yn) + 0.5 * W_MAIN + 0.5 * W_DIV, yn)).buffer(1.6, quad_segs=12) for yn in (-9398.5, -9377.5, -9364.5)],
    ]).intersection(unary_union([wdiv_curb, ediv_curb]).buffer(-0.18))
    wdiv_turf = wdiv_curb.buffer(-0.24).difference(
        _rect_poly(-14140.0, -14105.0, -9911.9, -9861.1)
    ).intersection(apron_clip)

    root.extrude_shapely(unary_union([ediv_curb, wdiv_curb]), -0.01, 0.16, curb_granite, top_mat=curb_granite)
    if not p_nose_paver.is_empty:
        root.extrude_shapely(p_nose_paver, 0.16, 0.166, island_paver, top_mat=island_paver)
    for wy_jt in (-9911.0, -9910.0, -9909.0, -9908.0, -9907.0, -9906.0, -9868.0, -9867.0, -9866.0, -9865.0, -9864.0, -9863.0):
        cx_jt = interp_fk(FK_SB_CX, wy_jt) - 0.5 * W_MAIN - 0.5 * W_DIV
        box_w(cx_jt - 1.02, cx_jt + 1.02, wy_jt - 0.025, wy_jt + 0.025, 0.165, 0.1675, island_joint)
    root.extrude_shapely(ediv_turf, 0.0, 0.185, winter_turf, top_mat=winter_turf)
    root.extrude_shapely(wdiv_turf, 0.0, 0.185, hedge_soil, top_mat=hedge_soil)

    for wy_t in range(-9550, -9404, 16):
        wy_f = float(wy_t)
        ex_c = interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + 0.5 * W_DIV
        box_w(ex_c - 0.72, ex_c + 0.72, wy_f - 0.72, wy_f + 0.72, 0.16, 0.192, curb_granite)
        box_w(ex_c - 0.56, ex_c + 0.56, wy_f - 0.56, wy_f + 0.56, 0.16, 0.196, hedge_soil)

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

    # Verified Ground-Corner Granite Curb Ramps & Tactile Blister Pads (`地面转角`, T-junction NW/SW corners & Waihuan campus gates, outside `all_road_poly`!)
    for cx_cr, cy_cr in (
        (-14135.2, -9875.5),
        (-14134.8, -9897.2),
        (-14129.6, -9871.2),
        (-14129.8, -9900.2),
        (-14908.6, interp_wh_y(-14908.6) + 8.2),
        (-14885.6, interp_wh_y(-14885.6) + 8.2),
        (-14908.6, interp_wh_y(-14908.6) - 8.2),
        (-14885.6, interp_wh_y(-14885.6) - 8.2),
    ):
        cr_poly = Point(*w2l(cx_cr, cy_cr)).buffer(1.35, quad_segs=8).intersection(sidewalk_union.buffer(-0.08))
        if not cr_poly.is_empty:
            root.extrude_shapely(cr_poly, 0.148, 0.156, refuge_stone, top_mat=refuge_stone)
            tc_poly = Point(*w2l(cx_cr, cy_cr)).buffer(0.68, quad_segs=6).intersection(cr_poly)
            if not tc_poly.is_empty:
                root.extrude_shapely(tc_poly, 0.154, 0.159, tactile_yellow, top_mat=tactile_yellow)

    # Yellow-and-black reflective divider-end hazard markers (`已证的分隔端`, `F03-YZ-F/R` & `F03-ZD-F/R`, strictly atop stone bullnoses!)
    for yn_mk, is_w_mk in (
        (-9905.8, True), (-9867.2, True), (-9624.5, True), (-9591.5, True),
        (-9443.0, True), (-9422.0, True), (-9364.5, True), (-9331.5, True),
        (-9624.5, False), (-9591.5, False), (-9398.5, False), (-9377.5, False),
        (-9364.5, False), (-9331.5, False),
    ):
        wx_mk = (
            interp_fk(FK_SB_CX, yn_mk) - 0.5 * W_MAIN - 0.5 * W_DIV
            if is_w_mk
            else interp_fk(FK_NB_CX, yn_mk) + 0.5 * W_MAIN + 0.5 * W_DIV
        )
        lx_m, ly_m = w2l(wx_mk, yn_mk)
        root.cylinder((lx_m, ly_m, 0.16), (lx_m, ly_m, 0.82), 0.058, curb_no_stop_yel, 10)
        root.cylinder((lx_m, ly_m, 0.36), (lx_m, ly_m, 0.48), 0.060, fence_black, 10)
        root.cylinder((lx_m, ly_m, 0.62), (lx_m, ly_m, 0.74), 0.060, fence_black, 10)

    raw_apron = unary_union([
        _gap_poly(lambda wy: -14375.0, lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV - W_SERVICE - 4.5, ys),
        _gap_poly(lambda wy: interp_fk(FK_NB_CX, wy) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 4.5, lambda wy: -14000.4, ys),
        _rect_poly(-14999.5, -14130.0, -9996.0, -9725.0),
    ])
    road_exclusion = unary_union([all_road_poly.buffer(0.18), sidewalk_union.buffer(0.04), ediv_curb, wdiv_curb, med_curb_poly, kj_med, r9_med])
    clean_apron = raw_apron.difference(road_exclusion).intersection(apron_clip)
    root.extrude_shapely(clean_apron, -0.006, 0.140, apron_conc, top_mat=apron_conc)

    # 4. Black Vertical-Picket Wrought-Iron Fence down Fengke Rd Central Median (`黑色竖栅铁栏` across FULL northern corridor!)
    for seg_y0, seg_y1 in ((-9996, -9624), (-9592, -9364), (-9332, -9008)):
        step = 4 if seg_y0 in (-9996, -9592) else 6
        for wy_f in range(seg_y0, seg_y1, step):
            wy0, wy1 = float(wy_f), float(min(seg_y1, wy_f + step))
            mx0 = fk_med_cx(wy0)
            mx1 = fk_med_cx(wy1)
            x0_l, y0_l = w2l(mx0, wy0)
            x1_l, y1_l = w2l(mx1, wy1)
            root.cylinder((x0_l, y0_l, 0.18), (x0_l, y0_l, 1.38), 0.032, fence_black, 6)
            root.beam((x0_l, y0_l, 1.28), (x1_l, y1_l, 1.28), 0.035, 0.035, fence_black)
            root.beam((x0_l, y0_l, 0.36), (x1_l, y1_l, 0.36), 0.030, 0.030, fence_black)
            if (-9592.0 <= wy0 <= -9200.0) or (-9955.0 <= wy0 <= -9830.0):
                for kp in range(1, 9):
                    t = kp / 9.0
                    px, py = x0_l + t * (x1_l - x0_l), y0_l + t * (y1_l - y0_l)
                    root.box((px, py, 0.84), (0.018, 0.018, 0.96), fence_black)

    # 5. Waihuan West Rd Markings, Stop Line, Zebra Crosswalk West of Straight Red Belt & White V-Chevron Gores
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

    root.beam((*w2l(-14151.5, -9886.65), 0.0036), (*w2l(-14134.8, -9886.50), 0.0036), 0.15, 0.003, paint_white)
    quad_w(-14135.22, -14134.80, -9893.20, -9886.45, 0.0036, paint_white)

    for kz in range(9):
        zy = -9895.6 + kz * 2.15
        red_w_edge = interp_fk(FK_SB_CX, zy + 0.5) - 0.5 * W_MAIN - W_DIV - 3.30
        quad_w(red_w_edge - 3.75, red_w_edge - 0.42, zy, zy + 1.05, 0.0036, paint_white)

    quad_w(-14147.8, -14143.4, -9889.18, -9888.86, 0.0036, paint_white)
    quad_w(-14143.7, -14143.4, -9890.15, -9888.86, 0.0036, paint_white)
    root.prism([w2l(-14144.3, -9890.15), w2l(-14142.8, -9890.15), w2l(-14143.55, -9891.25)], 0.0, 0.0036, paint_white)

    for km in range(6):
        my_a = -9902.5 + km * 5.6
        sb_edge = interp_fk(FK_SB_CX, my_a) - 0.5 * W_MAIN
        quad_w(sb_edge - 0.08, sb_edge + 0.08, my_a, my_a + 2.7, 0.0036, paint_white)
    for red_off in (-0.10, -3.30):
        y_r0 = -9905.5
        while y_r0 < -9867.5:
            y_r1 = min(-9867.5, y_r0 + 3.2)
            x_r0 = interp_fk(FK_SB_CX, y_r0) - 0.5 * W_MAIN - W_DIV + red_off
            x_r1 = interp_fk(FK_SB_CX, y_r1) - 0.5 * W_MAIN - W_DIV + red_off
            root.beam((*w2l(x_r0, y_r0), 0.0036), (*w2l(x_r1, y_r1), 0.0036), 0.12, 0.003, paint_white)
            y_r0 = y_r1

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
    # V-chevron gore before the `F03-ZD-R` West Main -> West Service diverge bullnose (`Y = -9443.0`)
    _draw_chevron_gore(
        root,
        lambda wy: interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - W_DIV + 0.18,
        lambda wy: (interp_fk(FK_SB_CX, wy) - 0.5 * W_MAIN - 0.18)
        - ((wy - (-9442.4)) / 9.4) * (W_DIV - 0.50),
        -9442.4,
        -9433.0,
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
            ws_c = sb_c - 0.5 * W_MAIN - W_DIV - 0.5 * W_SERVICE
            es_c = nb_c + 0.5 * W_MAIN + W_DIV + 0.5 * W_SERVICE
            if sgn < 0:
                quad_w(nb_c - 5.26, nb_c + 5.26, zy0 - 2.2, zy0 - 1.75, 0.0036, paint_white)
                quad_w(es_c - 2.55, es_c + 2.55, zy0 - 2.2, zy0 - 1.75, 0.0036, paint_white)
            else:
                quad_w(sb_c - 5.26, sb_c + 5.26, zy0 + 1.75, zy0 + 2.2, 0.0036, paint_white)
                quad_w(ws_c - 2.55, ws_c + 2.55, zy0 + 1.75, zy0 + 2.2, 0.0036, paint_white)
            for zx_i in range(-5, 5):
                zx_nb = nb_c + zx_i * 1.05
                zx_sb = sb_c + zx_i * 1.05
                quad_w(zx_nb, zx_nb + 0.52, zy0 - 1.4, zy0 + 1.4, 0.0036, paint_white)
                quad_w(zx_sb, zx_sb + 0.52, zy0 - 1.4, zy0 + 1.4, 0.0036, paint_white)
            # Extend zebra crosswalk bars across West & East Service carriageways to connect the pedestrian refuge islands (`过街岛衔接`)
            for zx_s in range(-2, 3):
                quad_w(ws_c + zx_s * 1.02 - 0.25, ws_c + zx_s * 1.02 + 0.25, zy0 - 1.35, zy0 + 1.35, 0.0036, paint_white)
                quad_w(es_c + zx_s * 1.02 - 0.25, es_c + zx_s * 1.02 + 0.25, zy0 - 1.35, zy0 + 1.35, 0.0036, paint_white)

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

    # 6. Per-Endpoint Interpolated Smooth Longitudinal White Edge Lines (`~0.30 m` outside central median curb!)
    #    & Dashed-to-Solid 3-Lane Queue Lines + Directional Arrows (`BD_008 F03-ZD-F/R` & `BJ11_F03_01`!)
    def _draw_fk_solid_line(table: tuple[float, ...], off: float, y_a: float, y_b: float, width: float = 0.13) -> None:
        n_s = max(1, int(math.ceil((y_b - y_a) / 5.0)))
        for ks in range(n_s):
            ya = y_a + ks * (y_b - y_a) / n_s
            yb = y_a + (ks + 1) * (y_b - y_a) / n_s
            p0 = w2l(interp_fk(table, ya) + off, ya)
            p1 = w2l(interp_fk(table, yb) + off, yb)
            root.beam((*p0, 0.0034), (*p1, 0.0034), width, 0.003, paint_white)

    for seg_y0, seg_y1 in ((-9996.0, -9622.8), (-9593.2, -9362.8), (-9333.2, -9003.0)):
        # `~0.30 m` outside the central median stone curb (`0.5 * 11.10 - 0.30 = 5.25 m`)
        _draw_fk_solid_line(FK_SB_CX, 5.25, seg_y0, seg_y1, width=0.14)
        _draw_fk_solid_line(FK_NB_CX, -5.25, seg_y0, seg_y1, width=0.14)
        # East Service non-motorized white split line & West Service northern non-motorized white split line
        _draw_fk_solid_line(FK_NB_CX, 0.5 * W_MAIN + W_DIV + W_SERVICE - 2.45, seg_y0, seg_y1, width=0.12)
        if seg_y0 >= -9595.0:
            _draw_fk_solid_line(FK_SB_CX, -0.5 * W_MAIN - W_DIV - W_SERVICE + 2.45, seg_y0, seg_y1, width=0.12)

    # Outer main-carriageway edge lines (pausing cleanly across T-junction & main-to-aux diverge throats)
    for ya_e, yb_e in ((-9996.0, -9622.8), (-9593.2, -9399.0), (-9377.0, -9362.8), (-9333.2, -9003.0)):
        _draw_fk_solid_line(FK_NB_CX, 5.20, ya_e, yb_e, width=0.13)
        _draw_fk_solid_line(FK_NB_CX, 5.38, ya_e, yb_e, width=0.13)
    for ya_w, yb_w in ((-9996.0, -9905.0), (-9867.5, -9622.8), (-9593.2, -9443.5), (-9421.5, -9362.8), (-9333.2, -9003.0)):
        _draw_fk_solid_line(FK_SB_CX, -5.28, ya_w, yb_w, width=0.13)

    # Solid 3-lane queue-guide lines approaching intersections (`西半幅南行三股由虚线过渡实线` + `东半幅北行虚线转实线`):
    sb_solid_zones = ((-9593.0, -9555.0), (-9333.0, -9295.0))
    nb_solid_zones = ((-9660.0, -9623.0), (-9401.0, -9363.0))
    for off_l in (-1.85, 1.85):
        for sy0, sy1 in sb_solid_zones:
            _draw_fk_solid_line(FK_SB_CX, off_l, sy0, sy1, width=0.15)
        for ny0, ny1 in nb_solid_zones:
            _draw_fk_solid_line(FK_NB_CX, off_l, ny0, ny1, width=0.15)

    # Dashed 3-lane lines outside the solid queue zones & crossroad boxes (per-endpoint interpolated!)
    for k_d in range(108):
        wy_a = -9992.0 + k_d * 9.2
        wy_b = wy_a + 3.6
        if wy_b > -9004.0:
            break
        ym = 0.5 * (wy_a + wy_b)
        if abs(ym - (-9608.0)) < 15.2 or abs(ym - (-9348.0)) < 15.2:
            continue
        in_sb_solid = any(sy0 - 1.5 <= ym <= sy1 + 1.5 for sy0, sy1 in sb_solid_zones)
        in_nb_solid = any(ny0 - 1.5 <= ym <= ny1 + 1.5 for ny0, ny1 in nb_solid_zones)
        for off_l in (-1.85, 1.85):
            if not in_sb_solid:
                p0_s = w2l(interp_fk(FK_SB_CX, wy_a) + off_l, wy_a)
                p1_s = w2l(interp_fk(FK_SB_CX, wy_b) + off_l, wy_b)
                root.beam((*p0_s, 0.0034), (*p1_s, 0.0034), 0.15, 0.003, paint_white)
            if not in_nb_solid:
                p0_n = w2l(interp_fk(FK_NB_CX, wy_a) + off_l, wy_a)
                p1_n = w2l(interp_fk(FK_NB_CX, wy_b) + off_l, wy_b)
                root.beam((*p0_n, 0.0034), (*p1_n, 0.0034), 0.15, 0.003, paint_white)

    # White Directional Lane Arrows across the 3 Southbound (`FK_SB_CX`) & 3 Northbound (`FK_NB_CX`) lanes (`F03-ZD-F/R` & `BJ11_F03_01`!)
    for wy_ar in (-9576.0, -9562.0, -9438.0, -9392.0, -9316.0, -9302.0):
        syaw = fk_tangent_yaw(FK_SB_CX, wy_ar, northbound=False)
        scx = interp_fk(FK_SB_CX, wy_ar)
        _draw_lane_arrow(root, scx + 3.70, wy_ar, syaw, "left" if wy_ar in (-9576.0, -9562.0, -9316.0, -9302.0) else "straight", paint_white)
        _draw_lane_arrow(root, scx + 0.00, wy_ar, syaw, "straight", paint_white)
        _draw_lane_arrow(root, scx - 3.70, wy_ar, syaw, "straight_right", paint_white)

    for wy_ar in (-9646.0, -9632.0, -9485.0, -9388.0, -9372.0):
        nyaw = fk_tangent_yaw(FK_NB_CX, wy_ar, northbound=True)
        ncx = interp_fk(FK_NB_CX, wy_ar)
        _draw_lane_arrow(root, ncx - 3.70, wy_ar, nyaw, "left" if wy_ar in (-9646.0, -9632.0, -9388.0, -9372.0) else "straight", paint_white)
        _draw_lane_arrow(root, ncx + 0.00, wy_ar, nyaw, "straight", paint_white)
        _draw_lane_arrow(root, ncx + 3.70, wy_ar, nyaw, "straight_right", paint_white)
