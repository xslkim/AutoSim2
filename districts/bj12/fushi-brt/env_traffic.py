"""Dense park trees, street-corner signals/streetlamps & seam-clear traffic stream (`bj12/fushi-brt`).

BJ12 Upgrades (`先处理 H04 两个旧车位 (-18011,1592.702)、(-18007.5,1627.659)。沿真实车道移出跨界检测走廊并检查新车位与前后车，不减车流`):
  1. Relocates WB car `(-18007.5, 1627.659)` (`v = -5.55`) along true `WB_GROUND_PTS` lane tangent (`155.34 deg`) to
     `wx = -18033.5, v = -5.55` (`33.5 m` west of `X = -18000`, clear of `fs-west` seam corridor, `BJ12_H04_02`, and `-18022.5` crosswalk).
  2. Relocates EB car `(-18011.0, 1592.702)` (`v = -1.6`) along true `EB_GROUND_PTS` lane tangent (`-24.53 deg`) to
     `wx = -18038.5, v = +2.65` (`38.5 m` west of `X = -18000`, clear of `fs-east` seam corridor & `BJ12_H04_01`, with `15.5 m`
     longitudinal spacing from `EB-2` at `-18054.0`), preserving all `11` motor vehicles (`7` WB + `1` bus + `3` EB).
  3. Adds the yellow-post bus stop sign (`黄杆公交站牌`, `H04-ND-F`) and south pine/evergreen clumps flanking the south stair.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import EB_GROUND_PTS, ORIGIN, WB_GROUND_PTS, y_interp


def _signal_gantry(root, galv: int, dark: int, red_emit: int, blue_mat: int, white_mat: int, wx: float, wy: float, yaw: float) -> None:
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.4), 0.13, galv, 10)
    sc.beam((0.0, 0.0, 6.1), (0.0, -8.2, 6.1), 0.15, 0.15, galv)
    sc.box((-0.12, -1.8, 5.75), (0.06, 1.85, 0.62), blue_mat)
    sc.text_3d("阜石路", (-0.16, -1.8, 5.75), 0.24, white_mat, local_yaw=-math.pi * 0.5, max_width=1.6, bold=True, depth=0.02)
    for y_sig in (-3.6, -6.8):
        sc.box((-0.10, y_sig, 6.1), (0.16, 0.36, 0.92), dark)
        sc.cylinder((-0.19, y_sig, 6.36), (-0.22, y_sig, 6.36), 0.10, red_emit, 10)


def _sidewalk_lamp(root, pole_mat: int, emit_mat: int, wx: float, wy: float, yaw: float) -> None:
    ox, oy, _ = ORIGIN
    if not (-18995.0 <= wx <= -18002.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.2), 0.10, pole_mat, 10, r2=0.06)
    sc.cylinder((0.0, 0.0, 8.7), (0.0, -1.9, 9.45), 0.04, pole_mat, 8, r2=0.028)
    sc.box((0.0, -2.0, 9.47), (0.24, 0.46, 0.08), pole_mat)
    sc.box((0.0, -2.0, 9.42), (0.16, 0.36, 0.02), emit_mat)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    cos_wb = math.cos(math.radians(24.66))
    cos_eb = math.cos(math.radians(24.53))
    wb_yaw = math.radians(-24.66)
    eb_yaw = math.radians(-24.53)

    bark = ir.mat("FSB_E_Bark", "#5b5248", rough=0.88)
    twig = ir.mat("FSB_E_Twig", "#6e6457", rough=0.84)
    pine_mats = (
        ir.mat("FSB_E_Pine0", "#2d422c", kind="leaf", rough=0.82),
        ir.mat("FSB_E_Pine1", "#3a5438", kind="leaf", rough=0.79),
        ir.mat("FSB_E_Pine2", "#4a6646", kind="leaf", rough=0.76),
    )
    galv = ir.mat("FSB_E_Galv", "#aeb4bc", kind="metal", rough=0.35, metal=0.68)
    dark = ir.mat("FSB_E_Dark", "#25292e", rough=0.48)
    sign_blue = ir.mat("FSB_E_SignBlue", "#1c5ba8", kind="paint", rough=0.34)
    sign_red = ir.mat("FSB_E_SignRed", "#c83026", kind="paint", rough=0.34)
    sign_yellow = ir.mat("FSB_E_SignYellow", "#deb026", kind="paint", rough=0.36)
    sign_white = ir.mat("FSB_E_SignWhite", "#f1f1ec", kind="paint", rough=0.34)
    red_sig = ir.mat("FSB_E_RedSig", "#e62c22", rough=0.25, emit=1.1)
    lamp_emit = ir.mat("FSB_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. Dense North Parkland Tree Belt & Evergreens behind Overpass (`H04-PT-F`!)
    for idx, wx_t in enumerate(range(-18145, -18035, 11)):
        wy_t = y_interp(WB_GROUND_PTS, float(wx_t)) + 8.6 / cos_wb
        near = -18105 <= wx_t <= -18036
        winter_street_tree(
            root.child((float(wx_t) - ox, wy_t - oy, 0.15)),
            Random(64100 + idx),
            bark,
            twig,
            scale=1.02 if near else 0.92,
            fine_branches=near,
            trunk_sides=12 if near else 9,
        )
    for idx2, wx_t2 in enumerate(range(-18138, -18040, 14)):
        wy_t2 = y_interp(WB_GROUND_PTS, float(wx_t2)) + 12.8 / cos_wb
        winter_street_tree(root.child((float(wx_t2) - ox, wy_t2 - oy, 0.15)), Random(64160 + idx2), bark, twig, scale=1.08, fine_branches=True, trunk_sides=10)

    for idx, (wx_p, v_p, ht_p) in enumerate((
        (-18096.0, 9.8, 6.2), (-18086.0, 10.6, 5.8), (-18072.0, 9.5, 6.8),
        (-18060.0, 10.2, 7.2), (-18046.0, 9.6, 6.6), (-18015.0, 10.5, 7.0),
    )):
        wy_p = y_interp(WB_GROUND_PTS, wx_p) + v_p / cos_wb
        evergreen_cypress(root.child((wx_p - ox, wy_p - oy, 0.15)), Random(64200 + idx), bark, pine_mats, height=ht_p, radius=1.55)

    for idx_ne, (wx_ne, wy_ne) in enumerate(((-18017.5, 1656.0), (-18010.5, 1648.5), (-18006.5, 1642.0))):
        winter_street_tree(root.child((wx_ne - ox, wy_ne - oy, 0.15)), Random(64280 + idx_ne), bark, twig, scale=0.96, fine_branches=True, trunk_sides=10)

    # 2. Opposite-Side (South) Red-Brick Sidewalk Trees & Evergreens behind South Straight Stair (`H04-ND-F/R` right!)
    for idx, wx_st in enumerate((-18155.0, -18130.0, -18105.0, -18080.0, -18056.0, -18036.0)):
        wy_st = y_interp(EB_GROUND_PTS, wx_st) - 10.2 / cos_eb
        winter_street_tree(
            root.child((wx_st - ox, wy_st - oy, 0.15)),
            Random(64300 + idx),
            bark,
            twig,
            scale=0.98,
            fine_branches=(-18085.0 <= wx_st <= -18035.0),
            trunk_sides=10,
        )
    for idx_sp, (wx_sp, v_sp, ht_sp) in enumerate(((-18021.0, -12.6, 5.4), (-18010.5, -12.8, 5.8), (-18003.5, -12.7, 5.6))):
        wy_sp = y_interp(EB_GROUND_PTS, wx_sp) + v_sp / cos_eb
        evergreen_cypress(root.child((wx_sp - ox, wy_sp - oy, 0.15)), Random(64360 + idx_sp), bark, pine_mats, height=ht_sp, radius=1.35)

    # Yellow-post bus stop flag beside south stair (`南侧人行道黄杆公交站牌`, `BD_009 H04-ND-F`!)
    bs_sc = root.child((-18003.2 - ox, y_interp(EB_GROUND_PTS, -18003.2) - 7.95 / cos_eb - oy, 0.15), eb_yaw)
    bs_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.55), 0.042, sign_yellow, 8)
    bs_sc.box((0.0, 0.0, 2.15), (0.06, 0.52, 0.76), sign_white)
    bs_sc.box((0.0, 0.0, 2.44), (0.065, 0.52, 0.18), sign_red)

    # 3. Streetlamps, Signal Gantry & Corner Regulatory Sign
    for wx_lm in (-18098.0, -18058.0, -18014.0):
        _sidewalk_lamp(root, galv, lamp_emit, wx_lm, y_interp(WB_GROUND_PTS, wx_lm) + 1.85 / cos_wb, wb_yaw)

    _signal_gantry(root, galv, dark, red_sig, sign_blue, sign_white, -18015.5, y_interp(WB_GROUND_PTS, -18015.5) + 1.8 / cos_wb, wb_yaw)

    cn_sc = root.child((-18031.2 - ox, y_interp(WB_GROUND_PTS, -18031.2) + 2.3 / cos_wb - oy, 0.15), wb_yaw)
    cn_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.3), 0.055, galv, 8)
    cn_sc.cylinder((-0.03, 0.0, 2.45), (0.04, 0.0, 2.45), 0.28, sign_red, 14)
    cn_sc.cylinder((-0.04, 0.0, 2.45), (0.05, 0.0, 2.45), 0.21, sign_white, 14)
    cn_sc.box((0.0, 0.0, 3.05), (0.22, 0.22, 0.56), dark)


def build_traffic(ir, root) -> None:
    """Grounded 11-vehicle stream with both `X = -18000` seam corridors 100% clear (`0` cars deleted!)."""
    ox, oy, _ = ORIGIN
    cos_wb = math.cos(math.radians(24.66))
    cos_eb = math.cos(math.radians(24.53))
    tm = traffic_palette(ir, prefix="FSB_T_")

    wb_yaw = math.radians(155.34)
    eb_yaw = math.radians(-24.53)

    # 1. Oncoming Westbound Stream on `Z = 0.00 m` Auxiliary Asphalt (`7` cars; `-18007.5` moved along outer lane to `-18033.5`!)
    wb_fleet = (
        (-18049.5, -8.95, "pearl", False, None),
        (-18052.2, -12.65, "charcoal_car", False, None),
        (-18037.5, -9.05, "blue", False, tm["sun"]),
        (-18032.0, -12.55, "charcoal_car", True, None),
        (-18033.5, -5.55, "charcoal_car", True, None),
        (-18015.0, -8.95, "pearl", True, None),
        (-18014.2, -12.60, "slate", False, None),
    )
    for wx_c, v_off, col_k, is_tall, taxi_g in wb_fleet:
        wy_c = y_interp(WB_GROUND_PTS, wx_c) + v_off / cos_wb
        car(root.child((wx_c - ox, wy_c - oy, 0.0), wb_yaw), tm, tm[col_k], tall=is_tall, taxi_gold=taxi_g)

    bus(root.child((-18024.2 - ox, 1663.2 - oy, 0.0), math.radians(-20.0)), tm, tm["blue"], tm["bone"], tm["blue"], length=10.8)

    # Eastbound `fs-east` Stream (`3` cars; `-18011.0` moved along EB inner lane tangent to `-18038.5`!)
    for wx_e, v_e, col_e in (
        (-18035.5, -1.85, "silver_warm"),
        (-18054.0, 2.45, "pearl"),
        (-18038.5, 2.65, "charcoal_car"),
    ):
        wy_e = y_interp(EB_GROUND_PTS, wx_e) + v_e / cos_eb
        car(root.child((wx_e - ox, wy_e - oy, 0.0), eb_yaw), tm, tm[col_e], tall=False)

    # 2. Sidewalk Parked Shared-Bike Row (`H04-PT-F`!)
    for wx_bk, v_bk, col_bk, yaw_bk in (
        (-18083.5, 2.05, "sun", 1.15),
        (-18071.5, 2.05, "blue", 1.25),
        (-18046.5, 2.15, "sun", 1.10),
        (-18045.2, 2.15, "sun", 1.10),
        (-18043.9, 2.15, "blue", 1.12),
        (-18042.6, 2.15, "sun", 1.08),
        (-18041.3, 2.15, "pearl", 1.10),
        (-18040.0, 2.15, "sun", 1.12),
    ):
        wy_bk = y_interp(WB_GROUND_PTS, wx_bk) + v_bk / cos_wb
        cycle(root.child((wx_bk - ox, wy_bk - oy, 0.15), yaw_bk), tm, tm[col_bk], electric=False, rider=None)

    # 3. Bike-Lane E-Bike Rider & Sidewalk Pedestrians (strictly off `walk.json` trajectory & `X = -18000` seam!)
    cycle(root.child((-18034.0 - ox, y_interp(WB_GROUND_PTS, -18034.0) - 1.6 / cos_wb - oy, 0.0), wb_yaw),
          tm, tm["charcoal_car"], electric=True, rider=tm["ink"], summer=False)
    pedestrian(root.child((-18037.0 - ox, y_interp(WB_GROUND_PTS, -18037.0) + 2.8 / cos_wb - oy, 0.15), wb_yaw),
               tm, tm["clay"], tm["denim"], index=1, winter=True)
    pedestrian(root.child((-18046.0 - ox, y_interp(EB_GROUND_PTS, -18046.0) - 9.0 / cos_eb - oy, 0.15), eb_yaw),
               tm, tm["ink"], tm["denim"], index=3, winter=True)
