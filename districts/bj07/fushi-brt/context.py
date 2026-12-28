"""Preview-only 80 m east margin continuation for BJ07 H04 `fushi-brt` (`[-19080, 920, -17920, 2080]`).

Zero-overlap `Z = 0.00 m` auxiliary asphalt continuation across `X in [-18000, -17921.2]` (fixing the
`+0.145 m` cliff from BJ06!), plus transverse soffit expansion joints, eastern half of the BRT4 station box,
and opposite-side south street-front podium continuation!
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from landmark import viaduct_palette
from street import ORIGIN

EAST_CTX_BOX = sbox(-17999.98, 1480.0, -17921.2, 1740.0)


def _emit_ctx(root, geom, z0: float, z1: float, mat: int) -> None:
    ox, oy, _ = ORIGIN
    c = geom.intersection(EAST_CTX_BOX)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=mat, top_mat=mat)


def build_context(ir, root) -> None:
    ox, oy, _ = ORIGIN
    p = viaduct_palette(ir, prefix="FSB_C_")
    apron = ir.mat("FSB_C_Apron", "#8c8982", rough=0.84)
    brick = ir.mat("FSB_C_Brick", "#9b6d63", rough=0.80)
    asphalt = ir.mat("FSB_C_Asphalt", "#3c3f45", kind="asphalt", rough=0.84)

    # 1. Subgrade (`< -0.02 m`), Zero-Overlap `Z = 0.00 m` Auxiliary Road Band & Subtracted `Z = 0.15 m` Brick Sidewalks
    _emit_ctx(root, sbox(-17999.98, 1490.0, -17921.2, 1720.0), -0.22, -0.025, apron)

    dx_span = 78.8
    dy_drop = -0.459 * dx_span
    road_band = Polygon([
        (-18000.0, 1581.5),
        (-17921.2, 1581.5 + dy_drop),
        (-17921.2, 1631.7 + dy_drop),
        (-18000.0, 1631.7),
    ])
    med_band = Polygon([
        (-18000.0, 1595.4),
        (-17921.2, 1595.4 + dy_drop),
        (-17921.2, 1614.0 + dy_drop),
        (-18000.0, 1614.0),
    ])
    _emit_ctx(root, road_band.difference(med_band), -0.06, 0.0, asphalt)
    _emit_ctx(root, med_band, -0.02, 0.18, apron)
    _emit_ctx(root, sbox(-17999.98, 1490.0, -17921.2, 1720.0).difference(road_band.buffer(0.05)), -0.02, 0.15, brick)

    # 2. Seamless Continuation of Multi-Girder Viaduct, Soffit Expansion Joints & BRT4 Station Box (`X in [-18000, -17924]`)
    bent_yaw = math.radians(-24.85)
    v_sc = root.child((-18000.0 - ox, 1611.38 - oy, 0.0), bent_yaw)
    v_sc.box((36.5, 0.0, 8.30), (72.0, 26.2, 0.52), p["conc_soffit"])
    v_sc.box((36.5, 0.0, 8.03), (72.0, 0.48, 0.10), p["expansion_seam"])
    v_sc.box((36.5, 12.8, 9.05), (72.0, 0.55, 1.05), p["conc_parapet"])
    v_sc.box((36.5, -12.8, 9.05), (72.0, 0.55, 1.05), p["conc_parapet"])
    for u_rib in (-10.5, -7.5, -4.5, -1.8, 1.8, 4.5, 7.5, 10.5):
        v_sc.box((36.5, u_rib, 7.42), (72.0, 1.05, 1.28), p["conc_beam"])
    for s_j in (20.0, 52.0):
        v_sc.box((s_j, 0.0, 8.02), (0.22, 26.0, 0.12), p["expansion_seam"])
        v_sc.box((s_j, 0.0, 7.40), (0.20, 23.6, 1.30), p["expansion_seam"])

    # Eastern half of BRT4 station box & two distant pier bents
    v_sc.box((17.0, 0.2, 10.85), (34.0, 13.8, 4.45), p["brt_blue"])
    v_sc.box((17.0, 0.2, 10.80), (33.4, 14.0, 2.55), p["brt_glass"])
    for s_bent in (20.0, 52.0):
        v_sc.box((s_bent, 0.0, 6.20), (1.8, 23.6, 1.10), p["conc_beam"])
        for py in (-4.25, 4.25):
            v_sc.box((s_bent, py, 2.90), (1.6, 1.5, 5.50), p["conc_pier"])

    # Opposite-side south street-front 3F podium continuation + distant residential blocks (`W21_axis` right horizon!)
    v_sc.box((28.0, -21.0, 6.8), (44.0, 10.5, 13.2), p["res_red"])
    v_sc.box((46.0, -34.0, 17.5), (30.0, 14.0, 34.5), p["res_cream"])
    v_sc.box((40.0, 32.0, 15.0), (24.0, 12.0, 29.5), p["res_cream"])
