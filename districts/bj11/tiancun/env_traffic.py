"""BJ11 H05 `tiancun`: Northern Tiancun Rd Environment/Traffic + Independent Fushi Rd Curb Trees, Signals & Grounded Traffic.

BJ11 Upgrades:
  1. Preserves all northern Tiancun Rd central median hedges, curved twin-arm lamps, sidewalk trees, delivery
     e-bikes, and parked/driving cars (`Y ≈ 1950..1995`).
  2. Adds Fushi Rd (`X = -17996..-17856`) north & south sidewalk winter trees, avenue streetlights, Yuquan Rd
     cantilever traffic signals, and grounded lane-tangent vehicles & cyclists framing `BJ11_H05_01..03` while
     keeping `X in [-18000, -17981]` seam probes and all 3 camera eyes 100% unobstructed (`crossings = []`).
"""

from __future__ import annotations

import math
from random import Random
from shapely.geometry import Point

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import (
    FS_COS_EB,
    FS_COS_WB,
    FS_EB_GROUND_PTS,
    FS_WB_GROUND_PTS,
    ORIGIN,
    TC_EB_PTS,
    TC_WB_PTS,
    build_fushi_corridor_polys,
    y_interp,
    y_tc,
)


def _twin_arm_lamp(root, white_mat: int, emit_mat: int, wx: float, wy: float, yaw: float) -> None:
    ox, oy, _ = ORIGIN
    p = root.child((wx - ox, wy - oy, 0.19), yaw)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.8), 0.12, white_mat, 10, r2=0.068)
    for side in (-1.0, 1.0):
        p.cylinder((0.0, 0.0, 9.2), (0.0, side * 1.95, 10.15), 0.042, white_mat, 8, r2=0.028)
        p.box((0.0, side * 2.05, 10.16), (0.20, 0.42, 0.07), white_mat)
        p.box((0.0, side * 2.05, 10.11), (0.16, 0.34, 0.02), emit_mat)


def _fushi_side_lamp(root, pole_mat: int, emit_mat: int, wx: float, wy: float, reach_yaw: float) -> None:
    ox, oy, _ = ORIGIN
    p = root.child((wx - ox, wy - oy, 0.15), reach_yaw)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 8.8), 0.11, pole_mat, 10, r2=0.065)
    p.cylinder((0.0, 0.0, 8.4), (2.0, 0.0, 9.1), 0.042, pole_mat, 8, r2=0.028)
    p.box((2.1, 0.0, 9.12), (0.46, 0.22, 0.08), pole_mat)
    p.box((2.1, 0.0, 9.07), (0.38, 0.16, 0.02), emit_mat)


def _fushi_signal_mast(root, pole_mat: int, dark_mat: int, red_m: int, grn_m: int, wx: float, wy: float, arm_yaw: float) -> None:
    ox, oy, _ = ORIGIN
    s = root.child((wx - ox, wy - oy, 0.15), arm_yaw)
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.2), 0.13, pole_mat, 10, r2=0.10)
    s.cylinder((0.0, 0.0, 5.85), (5.5, 0.0, 5.90), 0.085, pole_mat, 8, r2=0.065)
    for xa in (2.6, 4.7):
        s.box((xa, -0.10, 5.58), (0.26, 0.20, 0.68), dark_mat)
        s.box((xa, -0.21, 5.76), (0.15, 0.04, 0.15), red_m)
        s.box((xa, -0.21, 5.40), (0.15, 0.04, 0.15), grn_m)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    tc_yaw = math.atan2(1963.5 - 1969.5, -17555.0 - (-17675.0))
    fs_road_union, _, _, _, _, _ = build_fushi_corridor_polys()
    fs_clear = fs_road_union.buffer(1.10)

    bark = ir.mat("TC_E_Bark", "#5c5349", rough=0.88)
    twig = ir.mat("TC_E_Twig", "#6f6558", rough=0.84)
    lime = ir.mat("TC_E_LimeWhite", "#e4e3dc", rough=0.82)
    soil = ir.mat("TC_E_Soil", "#423a30", rough=0.93)
    hedge_mats = (
        ir.mat("TC_E_Hedge0", "#2f4022", kind="leaf", rough=0.84),
        ir.mat("TC_E_Hedge1", "#48582a", kind="leaf", rough=0.80),
        ir.mat("TC_E_HedgeTip", "#6b472b", kind="leaf", rough=0.78),
    )
    pine_mats = (
        ir.mat("TC_E_Pine0", "#213323", kind="leaf", rough=0.82),
        ir.mat("TC_E_Pine1", "#2d432f", kind="leaf", rough=0.79),
        ir.mat("TC_E_Pine2", "#39533b", kind="leaf", rough=0.76),
    )
    white_pole = ir.mat("TC_E_WhitePole", "#eaebe6", kind="paint", rough=0.32, metal=0.18)
    galv_pole = ir.mat("TC_E_GalvPole", "#a6adb5", kind="metal", rough=0.36, metal=0.65)
    sig_dark = ir.mat("TC_E_SigDark", "#212429", rough=0.52)
    sig_red = ir.mat("TC_E_SigRed", "#d9322a", rough=0.30, emit=0.80)
    sig_grn = ir.mat("TC_E_SigGrn", "#28b862", rough=0.30, emit=0.80)
    lamp_emit = ir.mat("TC_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. Northern Tiancun Rd Environment (`100%` preserved!)
    for k_seg in range(11):
        xa = -17864.0 + k_seg * 34.0
        xb = xa + 33.6
        ya = 0.5 * (y_tc(TC_EB_PTS, xa) + 1.55 + y_tc(TC_WB_PTS, xa) - 6.35)
        yb = 0.5 * (y_tc(TC_EB_PTS, xb) + 1.55 + y_tc(TC_WB_PTS, xb) - 6.35)
        seg_yaw = math.atan2(yb - ya, xb - xa)
        seg_len = math.hypot(xb - xa, yb - ya)
        hsc = root.child((xa - ox, ya - oy, 0.20), seg_yaw)
        hsc.box((0.5 * seg_len, 0.0, 0.36), (seg_len, 1.55, 0.72), hedge_mats[0])
        hsc.box((0.5 * seg_len, 0.0, 0.68), (seg_len - 0.1, 1.32, 0.16), hedge_mats[1])
        if -17710.0 <= xa <= -17580.0:
            hedge_fringe(hsc, Random(65100 + k_seg), twig, hedge_mats, seg_len, 1.55, 0.74)

    for wx_l in (-17845.0, -17805.0, -17765.0, -17725.0, -17685.0, -17644.0, -17604.0, -17564.0):
        wy_l = 0.5 * (y_tc(TC_EB_PTS, wx_l) + 1.55 + y_tc(TC_WB_PTS, wx_l) - 6.35)
        _twin_arm_lamp(root, white_pole, lamp_emit, wx_l, wy_l, tc_yaw)

    for idx, wx_t in enumerate(range(-17855, -17520, 11)):
        wy_n = y_tc(TC_WB_PTS, float(wx_t)) + 9.05
        if wy_n <= 1993.5:
            near_n = -17675 <= wx_t <= -17585
            tsc = root.child((float(wx_t) - ox, wy_n - oy, 0.15))
            tsc.box((0.0, 0.0, 0.015), (1.10, 1.10, 0.03), soil)
            winter_street_tree(tsc, Random(65200 + idx), bark, twig, scale=1.08 if near_n else 0.96, fine_branches=near_n, trunk_sides=14 if near_n else 9)
        if not (-17702 <= wx_t <= -17688):
            wy_s = y_tc(TC_EB_PTS, float(wx_t)) - 9.15
            near_s = -17780 <= wx_t <= -17640
            stsc = root.child((float(wx_t) - ox, wy_s - oy, 0.15))
            stsc.box((0.0, 0.0, 0.015), (1.10, 1.10, 0.03), soil)
            winter_street_tree(stsc, Random(65300 + idx), bark, twig, scale=1.04 if near_s else 0.95, fine_branches=near_s, trunk_sides=12 if near_s else 9)

    evergreen_cypress(root.child((-17631.0 - ox, 1978.5 - oy, 0.15)), Random(65401), bark, pine_mats, height=7.8, radius=1.75)
    for ks_p in range(14):
        wx_sh = -17662.0 + ks_p * 5.8
        wy_sh = y_tc(TC_WB_PTS, wx_sh) + 11.4
        if wy_sh <= 1996.0:
            root.cylinder((wx_sh - ox, wy_sh - oy, 0.45), (wx_sh - ox, wy_sh - oy, 1.15), 0.62, hedge_mats[ks_p % 2], 10, r2=0.50)

    # 2. Southern Fushi Rd (`X = -17994..-17854`) Sidewalk Winter Trees, Streetlights & Yuquan Rd Signal Masts!
    for idx_f, wx_ft in enumerate(range(-17992, -17854, 13)):
        if -17923 <= wx_ft <= -17878:
            continue
        wy_fn = y_interp(FS_WB_GROUND_PTS, float(wx_ft)) + 3.85 / FS_COS_WB
        if not fs_clear.contains(Point(float(wx_ft), wy_fn)):
            ntsc = root.child((float(wx_ft) - ox, wy_fn - oy, 0.15))
            ntsc.box((0.0, 0.0, 0.015), (1.05, 1.05, 0.03), soil)
            winter_street_tree(ntsc, Random(65600 + idx_f), bark, twig, scale=1.02, fine_branches=(wx_ft <= -17925), trunk_sides=12, lime=lime)

        wy_fs = y_interp(FS_EB_GROUND_PTS, float(wx_ft)) - 9.85 / FS_COS_EB
        if not fs_clear.contains(Point(float(wx_ft), wy_fs)):
            stsc = root.child((float(wx_ft) - ox, wy_fs - oy, 0.15))
            stsc.box((0.0, 0.0, 0.015), (1.05, 1.05, 0.03), soil)
            winter_street_tree(stsc, Random(65700 + idx_f), bark, twig, scale=1.04, fine_branches=(wx_ft <= -17925), trunk_sides=12, lime=lime)

    fs_perp_s = math.radians(-114.6)
    fs_perp_n = math.radians(65.4)
    for wx_fl in (-17988.0, -17956.0, -17926.0, -17872.0):
        _fushi_side_lamp(root, galv_pole, lamp_emit, wx_fl, y_interp(FS_WB_GROUND_PTS, wx_fl) + 2.35 / FS_COS_WB, fs_perp_s)
        _fushi_side_lamp(root, galv_pole, lamp_emit, wx_fl, y_interp(FS_EB_GROUND_PTS, wx_fl) - 8.35 / FS_COS_EB, fs_perp_n)

    # Signal masts at Yuquan Rd intersection (`facing EB BJ11_H05_03` & `WB`)
    _fushi_signal_mast(root, galv_pole, sig_dark, sig_red, sig_grn, -17922.5, y_interp(FS_EB_GROUND_PTS, -17922.5) - 8.2 / FS_COS_EB, fs_perp_n)
    _fushi_signal_mast(root, galv_pole, sig_dark, sig_red, sig_grn, -17878.5, y_interp(FS_WB_GROUND_PTS, -17878.5) + 2.2 / FS_COS_WB, fs_perp_s)


def build_traffic(ir, root) -> None:
    """Grounded Tiancun Rd traffic (`100%` preserved) + seam-clear Fushi Rd vehicles framing `BJ11_H05_01..03`."""
    ox, oy, _ = ORIGIN
    tm = traffic_palette(ir, prefix="TC_T_")
    box_black = ir.mat("TC_T_DelivBlack", "#1e2024", rough=0.52)
    box_yellow = ir.mat("TC_T_DelivYellow", "#e3af24", kind="paint", rough=0.38)

    wb_yaw = math.radians(177.1)
    eb_yaw = math.radians(-2.9)

    # 1. Northern Tiancun Rd Traffic (`100%` preserved!)
    for idx_e, wx_e in enumerate((-17655.2, -17653.4, -17651.5, -17649.6, -17647.5, -17645.2, -17642.8, -17639.5, -17635.5, -17631.0)):
        wy_e = y_tc(TC_WB_PTS, wx_e) + 6.95
        ang_e = math.radians(-58.0 + (idx_e % 3) * 11.0)
        eb_sc = root.child((wx_e - ox, wy_e - oy, 0.0), ang_e)
        col_e = ("pearl", "charcoal_car", "blue", "ink")[idx_e % 4]
        cycle(eb_sc, tm, tm[col_e], electric=True, rider=None)
        eb_sc.box((-0.38, 0.0, 0.94), (0.42, 0.40, 0.38), box_black)
        eb_sc.box((-0.38, 0.0, 1.09), (0.43, 0.41, 0.07), box_yellow)

    for idx_nb, wx_nb in enumerate((-17652.0, -17648.5, -17645.0, -17641.5, -17638.0, -17634.5)):
        wy_nb = y_tc(TC_WB_PTS, wx_nb) + 9.25
        col_nb = ("sun", "blue", "silver_warm", "charcoal_car")[idx_nb % 4]
        cycle(root.child((wx_nb - ox, wy_nb - oy, 0.15), math.radians(-78.0)), tm, tm[col_nb], electric=(idx_nb % 2 == 1), rider=None)

    for idx_sb, wx_sb in enumerate((-17758.0, -17755.5, -17753.0, -17750.5, -17748.0, -17658.2, -17655.0, -17652.0, -17649.0, -17644.2)):
        wy_sb = y_tc(TC_EB_PTS, wx_sb) - 9.25
        col_sb = ("sun", "blue", "charcoal_car", "red", "pearl")[idx_sb % 5]
        cycle(root.child((wx_sb - ox, wy_sb - oy, 0.15), math.radians(82.0)), tm, tm[col_sb], electric=(idx_sb % 2 == 0), rider=None)

    cycle(root.child((-17648.5 - ox, y_tc(TC_WB_PTS, -17648.5) + 5.15 - oy, 0.0), eb_yaw),
          tm, tm["slate"], electric=False, rider=tm["olive"], summer=False)
    cycle(root.child((-17639.0 - ox, y_tc(TC_WB_PTS, -17639.0) - 4.55 - oy, 0.0), wb_yaw),
          tm, tm["pearl"], electric=True, rider=tm["ink"], summer=False)
    cycle(root.child((-17732.0 - ox, y_tc(TC_EB_PTS, -17732.0) - 5.05 - oy, 0.0), eb_yaw),
          tm, tm["blue"], electric=True, rider=tm["sun"], summer=False)

    for wx_ps, col_ps, tall_ps in (
        (-17761.0, "pearl", False),
        (-17743.0, "charcoal_car", True),
        (-17725.0, "silver_warm", False),
        (-17667.0, "slate", True),
        (-17643.0, "pearl", False),
    ):
        car(root.child((wx_ps - ox, y_tc(TC_EB_PTS, wx_ps) - 6.55 - oy, 0.0), eb_yaw), tm, tm[col_ps], tall=tall_ps)

    for wx_pn, col_pn, tall_pn in (
        (-17753.0, "silver_warm", False),
        (-17723.0, "charcoal_car", True),
        (-17601.0, "bone", False),
    ):
        car(root.child((wx_pn - ox, y_tc(TC_WB_PTS, wx_pn) + 6.55 - oy, 0.0), wb_yaw), tm, tm[col_pn], tall=tall_pn)

    car(root.child((-17649.0 - ox, y_tc(TC_EB_PTS, -17649.0) - 0.1 - oy, 0.0), eb_yaw), tm, tm["charcoal_car"], tall=False)
    car(root.child((-17630.0 - ox, y_tc(TC_EB_PTS, -17630.0) - 2.8 - oy, 0.0), eb_yaw), tm, tm["silver_warm"], tall=False)
    car(root.child((-17738.0 - ox, y_tc(TC_EB_PTS, -17738.0) - 2.8 - oy, 0.0), eb_yaw), tm, tm["blue"], tall=False, taxi_gold=tm["sun"])
    car(root.child((-17605.0 - ox, y_tc(TC_WB_PTS, -17605.0) + 1.2 - oy, 0.0), wb_yaw), tm, tm["pearl"], tall=True)
    car(root.child((-17715.0 - ox, y_tc(TC_WB_PTS, -17715.0) - 2.2 - oy, 0.0), wb_yaw), tm, tm["slate"], tall=False)

    pedestrian(root.child((-17636.0 - ox, y_tc(TC_WB_PTS, -17636.0) + 10.0 - oy, 0.15), eb_yaw), tm, tm["olive"], tm["ink"], index=1, winter=True)
    pedestrian(root.child((-17624.0 - ox, y_tc(TC_WB_PTS, -17624.0) + 9.95 - oy, 0.15), wb_yaw), tm, tm["clay"], tm["denim"], index=3, winter=True)
    pedestrian(root.child((-17734.0 - ox, y_tc(TC_EB_PTS, -17734.0) - 10.8 - oy, 0.15), eb_yaw), tm, tm["ink"], tm["denim"], index=0, winter=True)

    # 2. Southern Fushi Rd Grounded Traffic (`X >= -17980`, clear of `X = -18000` seam & `BJ11_H05_01..03` camera eyes!)
    fs_wb_yaw = 0.5 * math.pi - math.radians(294.66)
    fs_eb_yaw = 0.5 * math.pi - math.radians(114.53)

    # Westbound (`fs-west`) cars ahead of `BJ11_H05_01 (-17965, v=-6.57)` & `BJ11_H05_02 (-17957, v=-6.57)` in adjacent/downstream lanes
    car(root.child((-17979.0 - ox, y_interp(FS_WB_GROUND_PTS, -17979.0) - 12.65 / FS_COS_WB - oy, 0.0), fs_wb_yaw), tm, tm["pearl"], tall=False)
    car(root.child((-17936.0 - ox, y_interp(FS_WB_GROUND_PTS, -17936.0) - 9.10 / FS_COS_WB - oy, 0.0), fs_wb_yaw), tm, tm["charcoal_car"], tall=True)
    # Eastbound (`fs-east`) cars ahead of `BJ11_H05_03 (-17986, v=-0.96)`
    car(root.child((-17954.0 - ox, y_interp(FS_EB_GROUND_PTS, -17954.0) - 2.05 / FS_COS_EB - oy, 0.0), fs_eb_yaw), tm, tm["silver_warm"], tall=False)
    car(root.child((-17934.0 - ox, y_interp(FS_EB_GROUND_PTS, -17934.0) + 2.75 / FS_COS_EB - oy, 0.0), fs_eb_yaw), tm, tm["slate"], tall=True)

    # Cyclists inside outer protected bike lanes (`v = -1.35` on WB, `v = -5.80` on EB) & sidewalk pedestrians
    cycle(root.child((-17976.0 - ox, y_interp(FS_WB_GROUND_PTS, -17976.0) - 1.35 / FS_COS_WB - oy, 0.0), fs_wb_yaw), tm, tm["blue"], electric=True, rider=tm["ink"], summer=False)
    cycle(root.child((-17960.0 - ox, y_interp(FS_EB_GROUND_PTS, -17960.0) - 5.80 / FS_COS_EB - oy, 0.0), fs_eb_yaw), tm, tm["sun"], electric=False, rider=tm["clay"], summer=False)
    pedestrian(root.child((-17968.0 - ox, y_interp(FS_EB_GROUND_PTS, -17968.0) - 9.20 / FS_COS_EB - oy, 0.15), fs_eb_yaw), tm, tm["ink"], tm["denim"], index=2, winter=True)
