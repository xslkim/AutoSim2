"""Preview-only 80 m margin surroundings for BJ06 H05 `tiancun` (`[-18080, 920, -16920, 2080]`).

Responsibilities:
  1. Extend ground apron, Hanhe Rd (`旱河路`) north corridor & north-of-Y=2000 residential blocks across
     `Y in [2000.0, 2078.8]` so `Ref_W21_facade` (`(-17662.6, 1963.1)` looking `28.77°`, only `36.9 m < 75 m`
     south of `Y = 2000`) achieves `100%` 76 m ground-ray coverage (`0` misses).
  2. Call `build_jingliang_plaza_world(..., clip_y_max=2078.8)` at its **exact unshifted OSM `w679644066`
     footprint** in north cell `[-18, 2]` (never shifting Jingliang Plaza into `[-18, 1]`).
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
    asphalt = ir.mat("TC_C_Asphalt", "#4c4f55", kind="asphalt", rough=0.84)
    apron = ir.mat("TC_C_Apron", "#8a8780", rough=0.84)
    res_cream = ir.mat("TC_C_ResCream", "#d2cbbd", rough=0.72)
    res_glass = ir.mat("TC_C_ResGlass", "#374a57", kind="facade_glass", rough=0.10)

    north_band = sbox(-18078.0, 2000.02, -17380.0, 2078.8)
    west_band = sbox(-18078.0, 1880.0, -18000.02, 2000.02)
    outer = north_band.union(west_band)

    # 1. Outer Ground Apron across North (`Y in [2000, 2078.8]`) & West (`X in [-18078, -18000]`) 80 m margins
    _emit_ctx(root, sbox(-18078.0, 1880.0, -17380.0, 2078.8), -0.20, -0.02, apron, outer)
    _emit_ctx(root, sbox(-18078.0, 1880.0, -17380.0, 2078.8), -0.02, 0.14, apron, outer)

    # 2. Hanhe Rd North Continuation (`Y in [2000, 2078.8]`) & Tiancun Rd West Continuation (`X in [-18078, -18000]`)
    _emit_ctx(root, sbox(-17928.0, 2000.02, -17874.0, 2078.8), -0.06, 0.145, asphalt, north_band)
    _emit_ctx(root, sbox(-18078.0, 1964.5, -18000.02, 1988.8), -0.06, 0.145, asphalt, west_band)

    # 3. True-Coordinate Jingliang Plaza (`w679644066` in `[-18, 2]`, southern portion inside 80 m margin!)
    build_jingliang_plaza_world(ir, root, scope_origin_xy=(ox, oy), clip_y_max=2078.5)

    # 4. North Neighbor Residential Slabs (`景宜里 w1326209059`, `w1326209058` & north of Tiancun Rd in `[-18, 2]`)
    for pts_n, zh_n in (
        ([(-18018.24, 2003.65), (-17959.95, 2003.37), (-17959.88, 2018.27), (-18018.17, 2018.55)], 20.0),
        ([(-18016.16, 2034.81), (-17957.86, 2034.53), (-17957.80, 2049.42), (-18016.09, 2049.71)], 20.0),
        ([(-17675.0, 2018.0), (-17560.0, 2014.0), (-17560.0, 2034.0), (-17675.0, 2038.0)], 31.0),
        ([(-17540.0, 2012.0), (-17450.0, 2008.0), (-17450.0, 2028.0), (-17540.0, 2032.0)], 28.0),
    ):
        pn = Polygon(pts_n)
        _emit_ctx(root, pn, 0.14, zh_n, res_cream, north_band)
        _emit_ctx(root, pn.buffer(-0.20), 4.0, zh_n - 1.5, res_glass, north_band)
