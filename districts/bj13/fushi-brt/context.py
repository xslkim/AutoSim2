"""Preview-only 80 m east margin continuation for BJ13 H04 `fushi-brt` (`[-19080, 920, -17920, 2080]`).

Builds directly on Role 1's pre-staged `res_red` relocation off `fs-east`:
  1. Previews the eastern under-stair paved apron & anti-intrusion rail, lower straight flight, trench drain,
     red-brick buffer pad, staggered U-barriers, sloped granite transition ramp onto the south sidewalk, and white
     curved-arm signal lamp of the South 3-Flight Straight Stair (`H04-ND` / `H05-YS`) for `BJ12_H04_01`.
  2. Previews `fs-east` & `fs-west` lane markings, rounded separator-island nose, rainwater downspouts, and Yuquan Rd
     red-and-white pedestrian crossing (`X = -17921.2`).
  3. Replaces all un-windowed background boxes (`u = 32.0` & `u = -34.0`) with articulated, multi-story windowed
     under-viaduct distant streetwalls (`龙徽1910` 2F red-brick pavilion + set-back windowed north/south apartments),
     strictly clipped outside `road_band.buffer(5.5)` so zero background geometry ever obstructs any roadway!
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from landmark import (
    ST_WX0,
    ST_WY0,
    ST_YAW,
    emit_south_stair_eastern_toe,
    emit_south_stair_lower_flight_clipped,
    emit_south_stair_under_apron,
    viaduct_palette,
)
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

    # 2. Preview of Eastern Under-Stair Apron, Lower Flight, Trench Drain, Red-Brick Pad, Sloped Sidewalk Ramp & Signal Lamp (`BJ12_H04_01`)
    paint_w = ir.mat("FSB_C_PaintW", "#e8e5da", kind="paint", rough=0.58)
    cross_r = ir.mat("FSB_C_CrossRed", "#8b3f38", kind="paint", rough=0.74)
    emit_south_stair_under_apron(root, p, EAST_CTX_BOX, x_side="east_ctx")
    emit_south_stair_lower_flight_clipped(root, p, EAST_CTX_BOX, x_side="east_ctx")
    emit_south_stair_eastern_toe(root, p, EAST_CTX_BOX)

    st_sc = root.child((ST_WX0 - ox, ST_WY0 - oy, 0.0), ST_YAW)
    st_sc.cylinder((18.80, 1.72, 0.15), (18.80, 1.72, 9.20), 0.11, white_pole, 10, r2=0.065)
    st_sc.cylinder((18.80, 1.72, 8.65), (18.80, 3.65, 9.55), 0.045, white_pole, 8, r2=0.030)
    st_sc.box((18.70, 1.72, 5.15), (0.16, 0.34, 0.88), sig_dark)
    st_sc.cylinder((18.59, 1.72, 5.42), (18.56, 1.72, 5.42), 0.095, sig_red, 8)
    st_sc.box((18.70, 1.72, 3.45), (0.16, 0.32, 0.72), sig_dark)

    # Preview `fs-east` lane lines, colored bike approach & red-white Yuquan Rd stop line (`X in [-18000, -17921.5]`)
    eb_yaw = math.atan2(dy_drop, dx_span)
    eb_ctx = root.child((-18000.0 - ox, 1588.452 - oy, 0.0), eb_yaw)
    for v_ln in (-3.6, 5.6):
        eb_ctx.quad((0.5, v_ln - 0.07, 0.0034), (76.0, v_ln - 0.07, 0.0034), (76.0, v_ln + 0.07, 0.0034), (0.5, v_ln + 0.07, 0.0034), paint_w)
    for s_d in range(4, 44, 10):
        eb_ctx.quad((float(s_d), 1.0 - 0.07, 0.0035), (float(s_d + 3.8), 1.0 - 0.07, 0.0035), (float(s_d + 3.8), 1.0 + 0.07, 0.0035), (float(s_d), 1.0 + 0.07, 0.0035), paint_w)
    for v_ch in (-0.6, 2.5):
        eb_ctx.quad((46.0, v_ch - 0.07, 0.0035), (76.2, v_ch - 0.07, 0.0035), (76.2, v_ch + 0.07, 0.0035), (46.0, v_ch + 0.07, 0.0035), paint_w)
    eb_ctx.quad((64.0, -5.8, 0.0028), (76.2, -5.8, 0.0028), (76.2, -3.7, 0.0028), (64.0, -3.7, 0.0028), cross_r)
    eb_ctx.quad((76.2, -5.8, 0.0038), (76.6, -5.8, 0.0038), (76.6, 5.6, 0.0038), (76.2, 5.6, 0.0038), paint_w)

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
            v_sc.cylinder((s_bent + 0.86, py - 0.80, 0.22), (s_bent + 0.86, py - 0.80, 5.55), 0.052, p["drain_pipe"], 8)

    # 4. Road-Clear (`difference(road_band.buffer(6.0))`) Windowed Under-Viaduct Distant Streetwalls (`不挡路面`!)
    ctx_safe_zone = EAST_CTX_BOX.difference(road_band.buffer(6.0))

    def _ctx_windowed_block(s_c: float, u_c: float, sl: float, ul: float, n_fl: int, wall_m: int, roof_m: int) -> None:
        ca, sa = math.cos(bent_yaw), math.sin(bent_yaw)
        hs, hu = 0.5 * sl, 0.5 * ul
        corners = [
            (-18000.0 + (s_c + ds) * ca - (u_c + du) * sa, 1611.38 + (s_c + ds) * sa + (u_c + du) * ca)
            for ds, du in ((-hs, -hu), (hs, -hu), (hs, hu), (-hs, hu))
        ]
        poly = Polygon(corners).intersection(ctx_safe_zone)
        if poly.is_empty or poly.area < 6.0:
            return
        _emit_ctx(root, poly, 0.14, 3.60, p["res_stone"])
        for fi in range(n_fl - 1):
            zf = 3.60 + fi * 3.00
            _emit_ctx(root, poly, zf, zf + 1.00, wall_m)
            ins = poly.buffer(-0.22)
            if not ins.is_empty:
                _emit_ctx(root, ins, zf + 1.00, zf + 2.70, p["res_glass"])
            _emit_ctx(root, poly, zf + 2.70, zf + 3.00, p["res_stone"])
        zh = 3.60 + (n_fl - 1) * 3.00
        _emit_ctx(root, poly.buffer(0.12).intersection(ctx_safe_zone), zh, zh + 0.52, roof_m)

    # North side: 2F terracotta-red `龙徽1910` brick pavilion (`u = 28.0`) + Role 1's relocated `u = 46.0` block & 8F apartment (`Main` / `Audit_H04_PT`)
    _ctx_windowed_block(30.0, 28.5, 34.0, 10.5, 2, p["park_brick"], p["roof_slate"])
    _ctx_windowed_block(28.0, 46.0, 44.0, 11.5, 5, p["res_red"], p["res_stone"])
    _ctx_windowed_block(56.0, 38.0, 28.0, 12.5, 8, p["res_warm"], p["res_stone"])
    # South side: 3F community retail podium (`u = -34.0`) + 10F windowed `中昊家园` residential slab (`u = -50.0`, framing `BJ12_H04_01`)
    _ctx_windowed_block(40.0, -34.5, 34.0, 11.0, 3, p["res_red"], p["res_stone"])
    _ctx_windowed_block(46.0, -51.0, 38.0, 13.5, 10, p["res_cream"], p["res_stone"])
