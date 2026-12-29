"""Preview-only 80 m east margin continuation for BJ12 H04 `fushi-brt` (`[-19080, 920, -17920, 2080]`).

Includes `Z = 0.00 m` dual auxiliary asphalt continuation across `X in [-18000, -17921.2]`, dark-reddish
under-bridge separator island (`#845850`), island-seated twin-column piers (`py in (-8.80, -0.45)`), and single-tile
preview of the eastern lower flight, red-brick buffer pad, staggered U-barriers & curved-arm signal lamp of the
South 3-Flight Straight Stair (`H04-ND` / `H05-YS`) for `BJ12_H04_01`.
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from landmark import ST_WX0, ST_WY0, ST_YAW, emit_south_stair_eastern_toe, emit_south_stair_lower_flight_clipped, viaduct_palette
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
    med_red = ir.mat("FSB_C_UnderBridgeRed", "#845850", rough=0.82)
    brick = ir.mat("FSB_C_Brick", "#a88378", rough=0.78)
    asphalt = ir.mat("FSB_C_Asphalt", "#3c3f45", kind="asphalt", rough=0.84)
    white_pole = ir.mat("FSB_C_WhitePole", "#e6e8ea", kind="metal", rough=0.36, metal=0.25)
    sig_dark = ir.mat("FSB_C_SigDark", "#23272c", rough=0.46)
    sig_red = ir.mat("FSB_C_SigRed", "#df2c22", rough=0.25, emit=1.0)

    # 1. Subgrade (`< -0.02 m`), Zero-Overlap `Z = 0.00 m` Auxiliary Road Band, Dark-Red Island & Brick Sidewalks
    _emit_ctx(root, sbox(-17999.98, 1490.0, -17921.2, 1720.0), -0.22, -0.025, apron)

    dx_span = 78.8
    dy_drop = -0.4563 * dx_span
    road_band = Polygon([
        (-18000.0, 1581.527),
        (-17921.2, 1581.527 + dy_drop),
        (-17921.2, 1631.642 + dy_drop),
        (-18000.0, 1631.642),
    ])
    med_band = Polygon([
        (-18000.0, 1595.377),
        (-17921.2, 1595.377 + dy_drop),
        (-17921.2, 1614.037 + dy_drop),
        (-18000.0, 1614.037),
    ])
    _emit_ctx(root, road_band.difference(med_band), -0.06, 0.0, asphalt)
    _emit_ctx(root, med_band, -0.02, 0.180, apron)
    _emit_ctx(root, med_band.buffer(-0.28), 0.16, 0.190, med_red)
    _emit_ctx(root, sbox(-17999.98, 1490.0, -17921.2, 1720.0).difference(road_band.buffer(0.05)), -0.02, 0.150, brick)

    # 2. Preview of Eastern Lower Flight, Red-Brick Pad, Staggered U-Barriers & Curved-Arm Signal Lamp (`BJ12_H04_01`!)
    emit_south_stair_lower_flight_clipped(root, p, EAST_CTX_BOX, x_side="east_ctx")
    emit_south_stair_eastern_toe(root, p, EAST_CTX_BOX)

    st_sc = root.child((ST_WX0 - ox, ST_WY0 - oy, 0.0), ST_YAW)
    st_sc.cylinder((18.80, 1.72, 0.15), (18.80, 1.72, 9.20), 0.11, white_pole, 10, r2=0.065)
    st_sc.cylinder((18.80, 1.72, 8.65), (18.80, 3.65, 9.55), 0.045, white_pole, 8, r2=0.030)
    st_sc.box((18.70, 1.72, 5.15), (0.16, 0.34, 0.88), sig_dark)
    st_sc.cylinder((18.59, 1.72, 5.42), (18.56, 1.72, 5.42), 0.095, sig_red, 8)
    st_sc.box((18.70, 1.72, 3.45), (0.16, 0.32, 0.72), sig_dark)

    # 3. Seamless Continuation of Multi-Girder Viaduct, Island-Seated Portal Piers & BRT4 Station Box (`X in [-18000, -17924]`)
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

    v_sc.box((17.0, 0.2, 10.85), (34.0, 13.8, 4.45), p["brt_blue"])
    v_sc.box((17.0, 0.2, 10.80), (33.4, 14.0, 2.55), p["brt_glass"])
    for s_bent in (22.0, 54.0):
        v_sc.box((s_bent, 0.0, 6.20), (1.8, 23.8, 1.10), p["conc_beam"])
        for py in (-8.80, -0.45):
            v_sc.box((s_bent, py, 2.90), (1.6, 1.5, 5.50), p["conc_pier"])

    v_sc.box((28.0, -21.0, 6.8), (44.0, 10.5, 13.2), p["res_red"])
    v_sc.box((46.0, -34.0, 17.5), (30.0, 14.0, 34.5), p["res_cream"])
    v_sc.box((40.0, 32.0, 15.0), (24.0, 12.0, 29.5), p["res_cream"])
