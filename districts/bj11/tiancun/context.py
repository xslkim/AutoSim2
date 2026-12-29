"""Preview-only 80 m margin surroundings for BJ11 H05 `tiancun` (`[-18080, 920, -16920, 2080]`).

Includes:
  1. Northern Tiancun Rd / Hanhe Rd 80 m preview + unshifted Jingliang Plaza (`w679644066` in `[-18, 2]`).
  2. Western Fushi Rd 80 m preview (`X in [-18078.5, -18000.02], Y in [1480, 1780]`): exact preview continuation
     of `H04 fushi-brt` ground dual carriageways (`fs-east` & `fs-west`), under-bridge pier reserve, sidewalks,
     elevated viaduct (`Z = 6.76..9.56 m`, portal piers at `-18012, -18044, -18076`, BRT4 station `-18014..-18000`),
     and flanking blocks so single-tile renders `BJ11_H05_01` & `BJ11_H05_02` (looking WNW `294.66 deg` across
     `X = -18000`) have seamless visual continuity and `0` 76m downward ray misses!
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from jingliang_plaza import build_jingliang_plaza_world
from landmark import build_fushi_viaduct_span, landmark_palette
from street import FS_COS_EB, FS_COS_WB, ORIGIN, corridor_band_x, y_interp

CTX_BOX = sbox(-18079.0, 921.0, -16921.0, 2079.0)


def _emit_ctx(root, geom, z0: float, z1: float, mat: int, clip_geom) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(clip_geom).intersection(CTX_BOX)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    asphalt = ir.mat("TC_C_Asphalt", "#3d4046", kind="asphalt", rough=0.84)
    apron = ir.mat("TC_C_Apron", "#8a8780", rough=0.84)
    brick_red = ir.mat("TC_C_BrickRed", "#a88378", rough=0.78)
    curb_g = ir.mat("TC_C_Curb", "#9c9890", rough=0.74)
    med_paver = ir.mat("TC_C_MedPaver", "#7d7a74", rough=0.83)
    res_cream = ir.mat("TC_C_ResCream", "#d2cbbd", rough=0.72)
    res_stone = ir.mat("TC_C_ResStone", "#a7a094", rough=0.70)
    res_glass = ir.mat("TC_C_ResGlass", "#374a57", kind="facade_glass", rough=0.10)

    north_band = sbox(-18078.0, 2000.02, -17380.0, 2078.8)
    west_band = sbox(-18078.0, 1880.0, -18000.02, 2000.02)
    outer = north_band.union(west_band)

    # 1. Northern Tiancun Rd / Hanhe Rd Preview + Jingliang Plaza (`100%` preserved!)
    _emit_ctx(root, sbox(-18078.0, 1880.0, -17380.0, 2078.8), -0.22, -0.025, apron, outer)
    hanhe_n = sbox(-17928.0, 2000.02, -17874.0, 2078.8)
    tc_w = sbox(-18078.0, 1964.8, -18000.02, 1988.5)
    _emit_ctx(root, hanhe_n, -0.06, 0.0, asphalt, north_band)
    _emit_ctx(root, tc_w, -0.06, 0.0, asphalt, west_band)
    ctx_roads = hanhe_n.union(tc_w)
    _emit_ctx(root, sbox(-18078.0, 1880.0, -17380.0, 2078.8).difference(ctx_roads.buffer(0.06)), -0.02, 0.145, apron, outer)

    build_jingliang_plaza_world(ir, root, scope_origin_xy=(ox, oy), clip_y_max=2078.5)

    for pts_n, nfl_n in (
        ([(-18018.24, 2003.65), (-17959.95, 2003.37), (-17959.88, 2018.27), (-18018.17, 2018.55)], 6),
        ([(-18016.16, 2034.81), (-17957.86, 2034.53), (-17957.80, 2049.42), (-18016.09, 2049.71)], 6),
        ([(-17675.0, 2018.0), (-17560.0, 2014.0), (-17560.0, 2034.0), (-17675.0, 2038.0)], 9),
        ([(-17540.0, 2012.0), (-17450.0, 2008.0), (-17450.0, 2028.0), (-17540.0, 2032.0)], 8),
    ):
        pn = Polygon(pts_n)
        _emit_ctx(root, pn, 0.14, 3.8, res_stone, north_band)
        for fi in range(nfl_n - 1):
            zf = 3.8 + fi * 3.0
            _emit_ctx(root, pn, zf, zf + 1.0, res_cream, north_band)
            _emit_ctx(root, pn.buffer(-0.22), zf + 1.0, zf + 2.7, res_glass, north_band)
            _emit_ctx(root, pn, zf + 2.7, zf + 3.0, res_stone, north_band)

    # 2. Western Fushi Rd 80 m Preview (`X = -18078.5..-18000.02`, matching `H04 fushi-brt` for `BJ11_H05_01/02`!)
    west_fushi = sbox(-18078.5, 1480.0, -18000.02, 1775.0)
    _emit_ctx(root, west_fushi, -0.24, -0.025, apron, west_fushi)

    h04_wb_g = [(-18129.78, 1689.91), (-18000.0, 1630.322)]
    h04_eb_g = [(-18172.33, 1668.08), (-18000.0, 1589.441)]
    h04_wb_v = [(-18113.58, 1670.58), (-18000.0, 1617.776)]
    h04_eb_v = [(-18118.24, 1659.87), (-18000.0, 1604.975)]

    wb_c = corridor_band_x(h04_wb_g, -14.80, 1.20, FS_COS_WB)
    eb_c = corridor_band_x(h04_eb_g, -7.20, 5.40, FS_COS_EB)
    cross_c = sbox(-18027.5, 1580.0, -18016.5, 1650.0)
    roads_fw = wb_c.union(eb_c).union(cross_c)
    _emit_ctx(root, roads_fw, -0.06, 0.0, asphalt, west_fushi)

    med_fw = Polygon(
        [(wx, y_interp(h04_eb_g, wx) + 5.40 / FS_COS_EB) for wx in (-18079.0, -18000.0)]
        + [(wx, y_interp(h04_wb_g, wx) - 14.80 / FS_COS_WB) for wx in (-18000.0, -18079.0)]
    ).difference(cross_c.buffer(0.4))
    _emit_ctx(root, med_fw, -0.02, 0.18, curb_g, west_fushi)
    _emit_ctx(root, med_fw.buffer(-0.28), 0.16, 0.19, med_paver, west_fushi)

    sw_fw = corridor_band_x(h04_wb_g, 1.20, 6.10, FS_COS_WB).union(corridor_band_x(h04_eb_g, -12.20, -7.20, FS_COS_EB)).difference(roads_fw.buffer(0.05))
    _emit_ctx(root, sw_fw, -0.02, 0.15, brick_red, west_fushi)
    _emit_ctx(root, west_fushi.difference(roads_fw.buffer(0.06)).difference(med_fw.buffer(0.02)).difference(sw_fw.buffer(0.02)), -0.02, 0.145, apron, west_fushi)

    p_ctx = landmark_palette(ir, prefix="TC_CL_")
    build_fushi_viaduct_span(root, p_ctx, h04_wb_v, h04_eb_v, -18078.5, -18000.02, west_fushi)

    bent_yaw = math.radians(-24.8)
    for wx_b in (-18012.0, -18044.0, -18072.0):
        yc_v = 0.5 * (y_interp(h04_wb_v, wx_b) + y_interp(h04_eb_v, wx_b))
        b_sc = root.child((wx_b - ox, yc_v - oy, 0.0), bent_yaw)
        for py_off in (-8.80, -0.45):
            b_sc.box((0.0, py_off, 2.92), (1.65, 1.55, 5.52), p_ctx["conc_pier"])
        b_sc.box((0.0, 0.0, 6.20), (1.85, 23.8, 1.12), p_ctx["conc_beam"])

    # Preview flanking blocks in H04 (`X = -18075..-18004`)
    for bx, by, zh in ((-18020.0, 1706.0, 30.0), (-18012.0, 1668.5, 22.0), (-18054.0, 1582.0, 16.0), (-18026.0, 1546.0, 32.0)):
        _emit_ctx(root, sbox(bx - 13.0, by - 6.0, bx + 13.0, by + 6.0), 0.14, zh, res_cream, west_fushi)
