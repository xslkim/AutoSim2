"""Preview-only 80 m margin surroundings for BJ12 H03 `shangdi-ten` (`[-14080, 14920, -12920, 16080]`).

BJ12 Fix (`BJ11_H03_02 可见横槛，联合 info-n-sb 平整。处理单段铺装与相邻背景的高差，保留 Y=15000 真实双幅接口`):
  - Uses `flat_end_y=True` at `Y = 15000.0` on `h02_w_pts` & `h02_e_pts` inside `south_band` (`Y = 14921..15000.0`),
    eliminating the angled `+0.145 m` triangular apron ridge across `info-n-sb` in single-tile `BJ11_H03_02` while
    leaving `core` (`Y >= 15000.0`) 100% untouched.
  - Continues granite curbs, red-brick sidewalks, yellow tactile strip, bike-lane lines, and articulated flanking
    office facades across `Y < 15000.0` so `BJ11_H03_02` single-tile preview matches joint `info-n-sb`.
"""

from __future__ import annotations

from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from street import ORIGIN, P10_0, T10, N10, _offset_corridor, _offset_edge

CTX_BOX = sbox(-14079.0, 14921.0, -12921.0, 16079.0)


def _emit_ctx(root, geom, z0: float, z1: float, mat: int, clip_geom) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_geom).intersection(CTX_BOX)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def _emit_ctx_bldg(root, poly: Polygon, floors: int, wall_m: int, glass_m: int, trim_m: int, clip_geom) -> None:
    _emit_ctx(root, poly, 0.14, 1.05, trim_m, clip_geom)
    _emit_ctx(root, poly.buffer(-0.18), 1.05, 3.35, glass_m, clip_geom)
    _emit_ctx(root, poly, 3.35, 3.90, wall_m, clip_geom)
    fh = 3.65
    for fi in range(max(1, floors - 1)):
        zf = 3.90 + fi * fh
        _emit_ctx(root, poly, zf, zf + 1.05, wall_m, clip_geom)
        _emit_ctx(root, poly.buffer(-0.18), zf + 1.05, zf + fh - 0.18, glass_m, clip_geom)
        _emit_ctx(root, poly, zf + fh - 0.18, zf + fh, trim_m, clip_geom)
    zt = 3.90 + max(1, floors - 1) * fh
    _emit_ctx(root, poly.buffer(0.12), zt, zt + 0.50, trim_m, clip_geom)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    asphalt = ir.mat("SD10_C_Asphalt", "#3b3e44", kind="asphalt", rough=0.84)
    bike_red = ir.mat("SD10_C_BikeRed", "#6f3c37", kind="asphalt", rough=0.80)
    apron = ir.mat("SD10_C_Apron", "#87847d", rough=0.82)
    brick_red = ir.mat("SD10_C_BrickRed", "#976a5f", rough=0.80)
    curb = ir.mat("SD10_C_Curb", "#908d86", rough=0.75)
    hedge = ir.mat("SD10_C_Hedge", "#2b432b", kind="leaf", rough=0.82)
    paint_w = ir.mat("SD10_C_PaintW", "#e8e5da", kind="paint", rough=0.58)
    tactile_y = ir.mat("SD10_C_TactileY", "#d2a134", kind="paint", rough=0.65)
    bldg_dark = ir.mat("SD10_C_Dark", "#464b52", rough=0.66)
    bldg_grey = ir.mat("SD10_C_Grey", "#8c9298", rough=0.64)
    bldg_warm = ir.mat("SD10_C_Warm", "#a69b8a", rough=0.66)
    bldg_glass = ir.mat("SD10_C_Glass", "#2c3e4a", kind="facade_glass", rough=0.09, metal=0.20)
    bark = ir.mat("SD10_C_Bark", "#5e564c", rough=0.88)
    twig = ir.mat("SD10_C_Twig", "#706659", rough=0.84)
    lime = ir.mat("SD10_C_Lime", "#e3e2da", rough=0.82)
    pine_mats = (
        ir.mat("SD10_C_Pine0", "#223425", kind="leaf", rough=0.82),
        ir.mat("SD10_C_Pine1", "#2e4431", kind="leaf", rough=0.79),
    )

    west_band = sbox(-14079.0, 15200.0, -14000.02, 15780.0)
    east_band = sbox(-12999.98, 15600.0, -12921.0, 15950.0)
    # Flush south preview up to Y = 14999.999 (`0.000 m` height jump at Y = 15000.0!)
    south_band = sbox(-13720.0, 14921.0, -13220.0, 14999.999)

    # 1. West 80 m preview (Shangdi 10th St + Shangdi West Rd)
    _emit_ctx(root, west_band, -0.18, -0.02, apron, west_band)
    sd10_w = LineString([(-14078.0, 15531.3), (-13999.5, 15555.5)]).buffer(10.5, cap_style=2)
    sdw_w = LineString([(-14007.32, 15482.94), (-14021.62, 15548.85), (-14053.40, 15686.81)]).buffer(8.0, cap_style=2)
    _emit_ctx(root, sd10_w.union(sdw_w), -0.06, 0.0, asphalt, west_band)
    _emit_ctx_bldg(
        root,
        Polygon([(-14072.0, 15568.0), (-14005.0, 15586.0), (-14015.0, 15636.0), (-14075.0, 15618.0)]),
        9, bldg_dark, bldg_glass, curb, west_band,
    )

    # 2. East 80 m preview
    _emit_ctx(root, east_band, -0.18, -0.02, apron, east_band)
    _emit_ctx_bldg(
        root,
        Polygon([(-12995.0, 15810.0), (-12925.0, 15830.0), (-12925.0, 15868.0), (-12995.0, 15848.0)]),
        7, bldg_grey, bldg_glass, curb, east_band,
    )

    # 3. South 80 m preview (`Y = 14921..14999.999`): exact constant-Y seam projection (`flat_end_y=True`)!
    _emit_ctx(root, south_band, -0.32, -0.03, apron, south_band)
    h02_w_pts = [(-13468.42, 14920.2), (-13502.868, 15000.0)]
    h02_e_pts = [(-13451.90, 14920.2), (-13486.822, 15000.0)]
    w_ctx = _offset_corridor(h02_w_pts, -8.60, 5.00, flat_start_y=True, flat_end_y=True)
    e_ctx = _offset_corridor(h02_e_pts, -5.00, 8.60, flat_start_y=True, flat_end_y=True)
    m_ctx = Polygon(
        _offset_edge(h02_w_pts, 5.00, flat_start_y=True, flat_end_y=True)
        + list(reversed(_offset_edge(h02_e_pts, -5.00, flat_start_y=True, flat_end_y=True)))
    ).buffer(0)
    sd8_ctx = LineString([(-13680.0, 14970.4), (-13613.38, 15000.0)]).buffer(5.2, cap_style=2)
    cy_ctx = LineString([(-13286.03, 14914.75), (-13321.17, 15000.0)]).buffer(5.5, cap_style=2)

    roads_s = unary_union([w_ctx, e_ctx, sd8_ctx, cy_ctx])
    _emit_ctx(root, roads_s, -0.06, 0.0, asphalt, south_band)

    # Matching granite curbs, red-brick sidewalks & yellow tactile paving across Y = 15000.0!
    w_curb = _offset_corridor(h02_w_pts, -8.94, -8.60, flat_start_y=True, flat_end_y=True).difference(roads_s.buffer(0.02))
    w_walk = _offset_corridor(h02_w_pts, -12.45, -8.94, flat_start_y=True, flat_end_y=True).difference(roads_s.buffer(0.02))
    w_tact = _offset_corridor(h02_w_pts, -10.85, -10.52, flat_start_y=True, flat_end_y=True).difference(roads_s.buffer(0.10))
    e_curb = _offset_corridor(h02_e_pts, 8.60, 8.94, flat_start_y=True, flat_end_y=True).difference(roads_s.buffer(0.02))
    e_walk = _offset_corridor(h02_e_pts, 8.94, 12.45, flat_start_y=True, flat_end_y=True).difference(roads_s.buffer(0.02))
    e_bike = _offset_corridor(h02_e_pts, 5.30, 8.54, flat_start_y=True, flat_end_y=True)

    _emit_ctx(root, e_bike, 0.001, 0.0022, bike_red, south_band)
    _emit_ctx(root, w_curb.union(e_curb), -0.02, 0.155, curb, south_band)
    _emit_ctx(root, w_walk.union(e_walk), -0.02, 0.148, brick_red, south_band)
    _emit_ctx(root, w_tact, 0.149, 0.152, tactile_y, south_band)

    carve_s = unary_union([roads_s.buffer(0.04), m_ctx.buffer(0.03), w_curb, w_walk, e_curb, e_walk])
    _emit_ctx(root, south_band.difference(carve_s), -0.02, 0.145, apron, south_band)
    _emit_ctx(root, m_ctx.difference(roads_s.buffer(0.04)), -0.02, 0.16, curb, south_band)
    _emit_ctx(root, m_ctx.buffer(-0.48), 0.16, 0.86, hedge, south_band)

    # Continuous southbound & northbound bike-lane solid lines + motor-lane dashed lines in south preview
    for pts_ln, u_bk in ((h02_w_pts, -5.20), (h02_e_pts, 5.20)):
        bk_ln = LineString(_offset_edge(pts_ln, u_bk, flat_start_y=True, flat_end_y=True)).buffer(0.075, cap_style=2)
        _emit_ctx(root, bk_ln, 0.002, 0.0038, paint_w, south_band)
    for pts_ln, u_dv in ((h02_w_pts, -0.15), (h02_e_pts, 0.15)):
        dv_ln = LineString(_offset_edge(pts_ln, u_dv, flat_start_y=True, flat_end_y=True))
        for d0 in (8.0, 18.0, 28.0, 38.0, 48.0, 58.0, 68.0, 78.0):
            seg = LineString([dv_ln.interpolate(d0), dv_ln.interpolate(min(dv_ln.length, d0 + 3.6))]).buffer(0.07, cap_style=2)
            _emit_ctx(root, seg, 0.002, 0.0038, paint_w, south_band)

    # Articulated flanking H02 office buildings in south preview (`BJ11_H03_02` left & right!)
    _emit_ctx_bldg(
        root,
        Polygon([(-13603.9, 14984.4), (-13593.4, 14960.8), (-13538.6, 14985.5), (-13549.4, 15000.2), (-13590.7, 14988.1)]).difference(carve_s.buffer(0.5)),
        9, bldg_grey, bldg_glass, curb, south_band,
    )
    _emit_ctx_bldg(
        root,
        Polygon([(-13548.0, 14986.0), (-13524.0, 14932.0), (-13490.0, 14947.0), (-13514.0, 14998.5)]).difference(carve_s.buffer(1.4)),
        8, bldg_grey, bldg_glass, curb, south_band,
    )
    _emit_ctx_bldg(
        root,
        Polygon([(-13448.0, 14988.0), (-13426.0, 14938.0), (-13396.0, 14951.0), (-13418.0, 14999.5)]).difference(carve_s.buffer(1.0)),
        7, bldg_warm, bldg_glass, curb, south_band,
    )

    for idx, (tx, ty) in enumerate((
        (-13512.0, 14992.0), (-13504.5, 14975.0), (-13497.0, 14958.0), (-13489.5, 14941.0),
        (-13472.5, 14991.0), (-13465.2, 14974.0), (-13458.0, 14957.0),
    )):
        winter_street_tree(root.child((tx - ox, ty - oy, 0.15)), Random(63920 + idx), bark, twig, scale=1.02, lime=lime)
    for idx_c, (cx_m, cy_m) in enumerate(((-13492.4, 14994.0), (-13484.2, 14975.0), (-13476.0, 14956.0))):
        evergreen_cypress(root.child((cx_m - ox, cy_m - oy, 0.18)), Random(63950 + idx_c), bark, pine_mats, height=6.2, radius=1.25)

    for idx, s_w in enumerate((-160.0, -185.0)):
        wx_t = P10_0[0] + s_w * T10[0] + 12.1 * N10[0]
        wy_t = P10_0[1] + s_w * T10[1] + 12.1 * N10[1]
        if wx_t >= -14072.0:
            winter_street_tree(root.child((wx_t - ox, wy_t - oy, 0.15)), Random(63900 + idx), bark, twig, scale=0.96)
