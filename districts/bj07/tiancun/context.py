"""Preview-only 80 m margin surroundings for BJ07 H05 `tiancun` (`[-18080, 920, -16920, 2080]`).

Zero-overlap `Z = 0.00 m` preview asphalt for Hanhe Rd north (`Y in [2000, 2078.8]`) & Tiancun Rd west
(`X in [-18078, -18000]`), fenestrated north neighbor residential slabs, and unshifted Jingliang Plaza
(`w679644066` strictly in north neighbor cell `[-18, 2]`).
"""

from __future__ import annotations

from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from jingliang_plaza import build_jingliang_plaza_world
from street import ORIGIN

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
    res_cream = ir.mat("TC_C_ResCream", "#d2cbbd", rough=0.72)
    res_stone = ir.mat("TC_C_ResStone", "#a7a094", rough=0.70)
    res_glass = ir.mat("TC_C_ResGlass", "#374a57", kind="facade_glass", rough=0.10)

    north_band = sbox(-18078.0, 2000.02, -17380.0, 2078.8)
    west_band = sbox(-18078.0, 1880.0, -18000.02, 2000.02)
    outer = north_band.union(west_band)

    # 1. Subgrade (`< -0.02 m`), Zero-Overlap `Z = 0.00 m` Preview Asphalt & Subtracted `Z = 0.145 m` Outer Apron
    _emit_ctx(root, sbox(-18078.0, 1880.0, -17380.0, 2078.8), -0.22, -0.025, apron, outer)
    hanhe_n = sbox(-17928.0, 2000.02, -17874.0, 2078.8)
    tc_w = sbox(-18078.0, 1964.8, -18000.02, 1988.5)
    _emit_ctx(root, hanhe_n, -0.06, 0.0, asphalt, north_band)
    _emit_ctx(root, tc_w, -0.06, 0.0, asphalt, west_band)
    ctx_roads = hanhe_n.union(tc_w)
    _emit_ctx(root, sbox(-18078.0, 1880.0, -17380.0, 2078.8).difference(ctx_roads.buffer(0.06)), -0.02, 0.145, apron, outer)

    # 2. True-Coordinate Jingliang Plaza (`w679644066` in `[-18, 2]`, southern portion inside 80 m margin!)
    build_jingliang_plaza_world(ir, root, scope_origin_xy=(ox, oy), clip_y_max=2078.5)

    # 3. North Neighbor Residential Slabs (`景宜里` & north of Tiancun Rd in `[-18, 2]`, true per-floor recessed glass!)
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
