"""Preview-only 80 m margin surroundings for BJ13 H05 `tiancun` (`[-18080, 920, -16920, 2080]`).

Includes:
  1. Northern Tiancun Rd / Hanhe Rd 80 m preview + unshifted Jingliang Plaza (`w679644066` in `[-18, 2]`).
  2. Western Fushi Rd 80 m preview (`X in [-18079.2, -18000.02]`): synchronized with `BJ13 H04 fushi-brt`
     (dual ground carriageways, bullnose `#845850` central separator island, portal piers with rainwater downspouts,
     north & south pedestrian overpass transverse bridges, upper 3-flight south stair + under-stair paved apron,
     WB bike-lane white guardrail, and road-clear multi-story **windowed** preview buildings for `BJ11_H05_01/02`).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from jingliang_plaza import build_jingliang_plaza_world
from landmark import ST_WX0, ST_WY0, ST_YAW, build_fushi_viaduct_span, landmark_palette
from street import FS_COS_EB, FS_COS_WB, ORIGIN, corridor_band_x, y_interp

CTX_BOX = sbox(-18079.4, 921.0, -16921.0, 2079.0)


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
    med_paver = ir.mat("TC_C_MedPaver", "#845850", rough=0.82)
    fence_w = ir.mat("TC_C_FenceWhite", "#eaede9", rough=0.34, metal=0.18, kind="paint")
    res_cream = ir.mat("TC_C_ResCream", "#d2cbbd", rough=0.72)
    res_warm = ir.mat("TC_C_ResWarm", "#c5b6a2", rough=0.73)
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

    # 2. Western Fushi Rd 80 m Preview (`X = -18079.2..-18000.02`, matching `BJ13 H04 fushi-brt` for `BJ11_H05_01/02`)
    west_fushi = sbox(-18079.2, 1480.0, -18000.02, 1775.0)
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
        [(wx, y_interp(h04_eb_g, wx) + 5.40 / FS_COS_EB) for wx in (-18079.5, -18000.0)]
        + [(wx, y_interp(h04_wb_g, wx) - 14.80 / FS_COS_WB) for wx in (-18000.0, -18079.5)]
    ).difference(cross_c.buffer(0.4))
    _emit_ctx(root, med_fw, -0.02, 0.18, curb_g, west_fushi)
    _emit_ctx(root, med_fw.buffer(-0.28), 0.16, 0.192, med_paver, west_fushi)

    sw_fw = corridor_band_x(h04_wb_g, 1.20, 6.10, FS_COS_WB).union(corridor_band_x(h04_eb_g, -12.20, -7.20, FS_COS_EB)).difference(roads_fw.buffer(0.05))
    _emit_ctx(root, sw_fw, -0.02, 0.15, brick_red, west_fushi)
    _emit_ctx(root, west_fushi.difference(roads_fw.buffer(0.06)).difference(med_fw.buffer(0.02)).difference(sw_fw.buffer(0.02)), -0.02, 0.145, apron, west_fushi)

    for x0_g, x1_g in ((-18065.0, -18031.0), (-18015.0, -18001.2)):
        g_band = corridor_band_x([(x0_g, y_interp(h04_wb_g, x0_g)), (x1_g, y_interp(h04_wb_g, x1_g))], -3.88, -3.82, FS_COS_WB)
        _emit_ctx(root, g_band, 0.12, 0.80, fence_w, west_fushi)

    p_ctx = landmark_palette(ir, prefix="TC_CL_")
    build_fushi_viaduct_span(root, p_ctx, h04_wb_v, h04_eb_v, -18079.2, -18000.02, west_fushi)

    bent_yaw = math.radians(-24.8)
    for wx_b in (-18012.0, -18044.0, -18072.0):
        yc_v = 0.5 * (y_interp(h04_wb_v, wx_b) + y_interp(h04_eb_v, wx_b))
        b_sc = root.child((wx_b - ox, yc_v - oy, 0.0), bent_yaw)
        for py_off in (-8.80, -0.45):
            b_sc.box((0.0, py_off, 2.92), (1.65, 1.55, 5.52), p_ctx["conc_pier"])
            b_sc.cylinder((0.88, py_off - 0.82, 0.18), (0.88, py_off - 0.82, 5.56), 0.05, p_ctx["drain_pipe"], 8)
        b_sc.box((0.0, 0.0, 6.20), (1.85, 23.8, 1.12), p_ctx["conc_beam"])
        if abs(wx_b - (-18012.0)) < 0.5:
            b_sc.box((0.0, 16.8, 6.18), (1.75, 14.5, 1.05), p_ctx["conc_parapet"])
            b_sc.cylinder((0.0, 23.6, 0.15), (0.0, 23.6, 6.15), 0.58, p_ctx["walk_white"], 12)
            b_sc.box((0.0, 17.8, 6.56), (2.60, 12.6, 0.26), p_ctx["walk_white"])

    # Preview `H04` South Transverse Overpass Bridge, Upper 3-Flight Stair & Under-Stair Apron (`X < -18000.0`)
    st_sc = root.child((ST_WX0 - ox, ST_WY0 - oy, 0.0), ST_YAW)
    st_sc.box((0.10, 10.4, 5.65), (2.35, 22.8, 0.54), p_ctx["walk_white"])
    st_sc.box((0.10, 1.08, 2.75), (0.88, 0.96, 5.20), p_ctx["walk_white"])
    st_sc.beam((1.55, 0.0, 5.80), (15.50, 0.0, 2.15), 1.84, 0.45, p_ctx["walk_white"])
    st_sc.box((11.8, 0.0, 0.16), (9.2, 2.0, 0.04), p_ctx["under_paver"])
    for s_col, h_col in ((1.35, 5.4), (7.50, 3.6), (14.60, 1.7)):
        st_sc.box((s_col, 0.0, 0.5 * h_col + 0.14), (0.56, 0.62, h_col), p_ctx["walk_white"])

    # Road-clear multi-story windowed preview blocks in H04 (`X = -18078..-18004`) closing `BJ11_H05_01/02` western horizon!
    safe_west = west_fushi.difference(roads_fw.buffer(5.5))
    for bx, by, nfl_w, col_w in (
        (-18020.0, 1706.0, 10, res_warm),
        (-18012.0, 1668.5, 7, res_cream),
        (-18065.0, 1696.0, 8, res_warm),
        (-18054.0, 1580.0, 4, res_cream),
        (-18026.0, 1546.0, 10, res_cream),
        (-18066.0, 1570.0, 9, res_warm),
    ):
        pw_b = sbox(bx - 12.0, by - 6.0, bx + 12.0, by + 6.0).intersection(safe_west)
        if pw_b.is_empty:
            continue
        _emit_ctx(root, pw_b, 0.14, 3.8, res_stone, west_fushi)
        for fi_w in range(nfl_w - 1):
            zfw = 3.8 + fi_w * 3.0
            _emit_ctx(root, pw_b, zfw, zfw + 1.0, col_w, west_fushi)
            ins_w = pw_b.buffer(-0.22)
            if not ins_w.is_empty:
                _emit_ctx(root, ins_w, zfw + 1.0, zfw + 2.7, res_glass, west_fushi)
            _emit_ctx(root, pw_b, zfw + 2.7, zfw + 3.0, res_stone, west_fushi)
