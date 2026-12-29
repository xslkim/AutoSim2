"""Preview-only 80 m margin surroundings for BJ11 H03 `shangdi-ten` (`[-14080, 14920, -12920, 16080]`).

Includes:
  - West 80 m band (`X = -14079..-14000.02`): Shangdi 10th St & Shangdi West Rd continuation.
  - East 80 m band (`X = -12999.98..-12921`): distant east horizon blocks.
  - South 80 m band (`Y = 14921..14999.98`): exact preview continuation of frozen `H02` Information Rd dual
    carriageways (`info-n-sb` & `info-n-nb`), central median hedge, sidewalks, winter trees, and flanking
    buildings so single-tile render `BJ11_H03_02` (`eye = [-13513.4, 15020.0]` looking SSE `156.66 deg`)
    has seamless road continuity and `0` 76m downward ray misses across `Y < 15000`!
"""

from __future__ import annotations

from random import Random
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, box as sbox

from beijing_assets.foliage import winter_street_tree
from street import ORIGIN, P10_0, T10, N10, _offset_corridor, _offset_edge

CTX_BOX = sbox(-14079.0, 14921.0, -12921.0, 16079.0)


def _emit_ctx(root, geom, z0: float, z1: float, mat: int, clip_geom) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_geom).intersection(CTX_BOX)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    asphalt = ir.mat("SD10_C_Asphalt", "#3d4046", kind="asphalt", rough=0.84)
    apron = ir.mat("SD10_C_Apron", "#85827b", rough=0.84)
    curb = ir.mat("SD10_C_Curb", "#908d86", rough=0.76)
    hedge = ir.mat("SD10_C_Hedge", "#2b432b", kind="leaf", rough=0.82)
    paint_w = ir.mat("SD10_C_PaintW", "#e6e3d8", kind="paint", rough=0.58)
    bldg_dark = ir.mat("SD10_C_Dark", "#464b52", rough=0.66)
    bldg_grey = ir.mat("SD10_C_Grey", "#83888e", rough=0.68)
    bark = ir.mat("SD10_C_Bark", "#5e564c", rough=0.88)
    twig = ir.mat("SD10_C_Twig", "#706659", rough=0.84)
    lime = ir.mat("SD10_C_Lime", "#e3e2da", rough=0.82)

    west_band = sbox(-14079.0, 15200.0, -14000.02, 15780.0)
    east_band = sbox(-12999.98, 15600.0, -12921.0, 15950.0)
    south_band = sbox(-13720.0, 14921.0, -13220.0, 14999.98)

    # 1. West 80 m preview (Shangdi 10th St + Shangdi West Rd)
    _emit_ctx(root, west_band, -0.18, -0.02, apron, west_band)
    sd10_w = LineString([(-14078.0, 15531.3), (-13999.5, 15555.5)]).buffer(10.5, cap_style=2)
    sdw_w = LineString([(-14007.32, 15482.94), (-14021.62, 15548.85), (-14053.40, 15686.81)]).buffer(8.0, cap_style=2)
    _emit_ctx(root, sd10_w.union(sdw_w), -0.06, 0.0, asphalt, west_band)
    _emit_ctx(root, Polygon([(-14072.0, 15568.0), (-14005.0, 15586.0), (-14015.0, 15636.0), (-14075.0, 15618.0)]), 0.14, 34.0, bldg_dark, west_band)

    # 2. East 80 m preview
    _emit_ctx(root, east_band, -0.18, -0.02, apron, east_band)
    _emit_ctx(root, Polygon([(-12995.0, 15810.0), (-12925.0, 15830.0), (-12925.0, 15868.0), (-12995.0, 15848.0)]), 0.14, 26.0, bldg_grey, east_band)

    # 3. South 80 m preview (`Y = 14921..14999.98`, matching frozen H02 Information Rd dual carriageways for `BJ11_H03_02`!)
    _emit_ctx(root, south_band, -0.24, -0.03, apron, south_band)
    h02_w_pts = [(-13468.42, 14920.2), (-13502.868, 15000.0)]
    h02_e_pts = [(-13451.90, 14920.2), (-13486.822, 15000.0)]
    w_ctx = _offset_corridor(h02_w_pts, -8.60, 5.00, flat_start_y=True)
    e_ctx = _offset_corridor(h02_e_pts, -5.00, 8.60, flat_start_y=True)
    m_ctx = Polygon(_offset_edge(h02_w_pts, 5.00) + list(reversed(_offset_edge(h02_e_pts, -5.00)))).buffer(0)
    sd8_ctx = LineString([(-13680.0, 14970.4), (-13613.38, 15000.0)]).buffer(5.2, cap_style=2)
    cy_ctx = LineString([(-13286.03, 14914.75), (-13321.17, 15000.0)]).buffer(5.5, cap_style=2)

    roads_s = w_ctx.union(e_ctx).union(sd8_ctx).union(cy_ctx)
    _emit_ctx(root, roads_s, -0.06, 0.0, asphalt, south_band)
    _emit_ctx(root, south_band.difference(roads_s.buffer(0.08)).difference(m_ctx.buffer(0.05)), -0.02, 0.145, apron, south_band)
    _emit_ctx(root, m_ctx, -0.02, 0.16, curb, south_band)
    _emit_ctx(root, m_ctx.buffer(-0.45), 0.16, 0.85, hedge, south_band)
    # Dashed lane lines in south preview for `BJ11_H03_02`
    w_div = LineString(_offset_edge(h02_w_pts, -0.15))
    for d0 in (10.0, 22.0, 34.0, 46.0, 58.0, 70.0):
        seg = LineString([w_div.interpolate(d0), w_div.interpolate(d0 + 3.6)]).buffer(0.07, cap_style=2)
        _emit_ctx(root, seg, 0.002, 0.004, paint_w, south_band)

    # Flanking H02 buildings in south preview (`w910420378`, `w910420377`, `w751785062`)
    _emit_ctx(root, Polygon([(-13603.9, 14984.4), (-13593.4, 14960.8), (-13538.6, 14985.5), (-13549.4, 14999.7)]), 0.14, 34.0, bldg_grey, south_band)
    _emit_ctx(root, Polygon([(-13635.7, 14970.3), (-13610.4, 14922.0), (-13587.4, 14927.1), (-13610.4, 14981.2)]), 0.14, 34.0, bldg_dark, south_band)
    _emit_ctx(root, Polygon([(-13448.0, 14988.0), (-13426.0, 14938.0), (-13396.0, 14951.0), (-13418.0, 14999.5)]), 0.14, 28.0, bldg_grey, south_band)

    for idx, (tx, ty) in enumerate(((-13510.2, 14992.0), (-13503.0, 14976.0), (-13495.8, 14960.0), (-13471.5, 14991.0), (-13464.5, 14975.0))):
        winter_street_tree(root.child((tx - ox, ty - oy, 0.15)), Random(63920 + idx), bark, twig, scale=1.02, lime=lime)

    for idx, s_w in enumerate((-160.0, -185.0)):
        wx_t = P10_0[0] + s_w * T10[0] + 12.1 * N10[0]
        wy_t = P10_0[1] + s_w * T10[1] + 12.1 * N10[1]
        if wx_t >= -14072.0:
            winter_street_tree(root.child((wx_t - ox, wy_t - oy, 0.15)), Random(63900 + idx), bark, twig, scale=0.96)
