"""BJ13 H05 `tiancun`: Organized Non-Motorized Parking, Wheel Racks, Streetlamps & Seam-Clear Traffic (`W21_facade` / `H05-YS`).

BJ13 Upgrades (`商业长墙入口需要真实进深、玻璃分格、灯箱层次和非机动车停放... 延伸桥下可见的慢行边带和西进口右转接收段`):
  1. Expands organized non-motorized parking (`非机动车停放`) along the Tiancun Rd commercial long wall (`W21_facade`):
     - Stainless-steel bicycle wheel-rack bars & blue `P 非机动车停放区` parking signposts inside the north sidewalk
       white corrals (strictly outside all `6 / 6` `shop_display` clearance apertures).
     - Full frontage curbside delivery e-bikes (`黑黄外卖配送箱`) + commuter scooters & shared bicycles parked neatly inside
       both curbside & sidewalk corrals.
  2. Adds cyclists & right-turning vehicle along the extended Fushi Rd under-viaduct slow side-bands & Yuquan Rd
     southbound right-turn receiving lane (`vehicles = 18 >= 17` BJ12 baseline, `X = -18000` seam corridors 100% clear).
"""

from __future__ import annotations

import math
from random import Random
from shapely.geometry import Point

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from landmark import ST_WX0, ST_WY0, ST_YAW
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


def _curved_arm_signal_lamp(
    root,
    pole_mat: int,
    emit_mat: int,
    dark_mat: int,
    red_m: int,
    grn_m: int,
    wx: float,
    wy: float,
    reach_yaw: float,
    with_signals: bool = True,
) -> None:
    """Tall white curved-arm streetlamp pole with mounted twin vehicular & pedestrian traffic signal heads (`弯臂信号杆`, `H05-YS`)."""
    ox, oy, _ = ORIGIN
    p = root.child((wx - ox, wy - oy, 0.15), reach_yaw)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 8.5), 0.115, pole_mat, 10, r2=0.070)
    p.cylinder((0.0, 0.0, 8.20), (0.65, 0.0, 9.05), 0.055, pole_mat, 8, r2=0.044)
    p.cylinder((0.65, 0.0, 9.05), (1.55, 0.0, 9.52), 0.044, pole_mat, 8, r2=0.035)
    p.cylinder((1.55, 0.0, 9.52), (2.35, 0.0, 9.72), 0.035, pole_mat, 8, r2=0.028)
    p.box((2.46, 0.0, 9.74), (0.48, 0.22, 0.08), pole_mat)
    p.box((2.46, 0.0, 9.69), (0.38, 0.16, 0.02), emit_mat)
    if with_signals:
        p.box((0.0, -0.18, 4.95), (0.24, 0.22, 0.92), dark_mat)
        p.cylinder((0.0, -0.30, 5.24), (0.0, -0.33, 5.24), 0.095, red_m, 8)
        p.cylinder((0.0, -0.30, 4.66), (0.0, -0.33, 4.66), 0.095, grn_m, 8)
        p.box((0.20, 0.0, 3.25), (0.20, 0.24, 0.64), dark_mat)
        p.cylinder((0.31, 0.0, 3.42), (0.34, 0.0, 3.42), 0.080, red_m, 8)
        p.cylinder((0.31, 0.0, 3.08), (0.34, 0.0, 3.08), 0.080, grn_m, 8)


def _fushi_signal_mast(root, pole_mat: int, dark_mat: int, red_m: int, grn_m: int, wx: float, wy: float, arm_yaw: float) -> None:
    ox, oy, _ = ORIGIN
    s = root.child((wx - ox, wy - oy, 0.15), arm_yaw)
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.2), 0.13, pole_mat, 10, r2=0.10)
    s.cylinder((0.0, 0.0, 5.65), (1.4, 0.0, 6.02), 0.092, pole_mat, 8, r2=0.078)
    s.cylinder((1.4, 0.0, 6.02), (5.6, 0.0, 6.06), 0.078, pole_mat, 8, r2=0.062)
    for xa in (2.7, 4.8):
        s.box((xa, -0.10, 5.74), (0.26, 0.20, 0.72), dark_mat)
        s.box((xa, -0.21, 5.93), (0.15, 0.04, 0.15), red_m)
        s.box((xa, -0.21, 5.55), (0.15, 0.04, 0.15), grn_m)


def _bike_rack_and_sign(root, wx: float, wy: float, yaw: float, length: float, galv_m: int, blue_m: int, white_m: int, with_sign: bool = True) -> None:
    """Emit stainless-steel wheel-stopper rack & municipal `P 非机动车` parking signpost inside sidewalk corral."""
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    sc.beam((-0.5 * length, 0.36, 0.06), (0.5 * length, 0.36, 0.06), 0.04, 0.04, galv_m)
    n_hoops = max(3, int(round(length / 1.1)))
    for kh in range(n_hoops):
        xh = -0.5 * length + 0.45 + kh * ((length - 0.90) / max(1, n_hoops - 1))
        sc.cylinder((xh - 0.12, 0.36, 0.04), (xh - 0.12, 0.10, 0.34), 0.015, galv_m, 6)
        sc.cylinder((xh + 0.12, 0.36, 0.04), (xh + 0.12, 0.10, 0.34), 0.015, galv_m, 6)
        sc.beam((xh - 0.12, 0.10, 0.34), (xh + 0.12, 0.10, 0.34), 0.03, 0.03, galv_m)
    if with_sign:
        px_s = -0.5 * length - 0.45
        sc.cylinder((px_s, 0.25, 0.0), (px_s, 0.25, 2.35), 0.038, galv_m, 8)
        sc.box((px_s, 0.25, 2.08), (0.06, 0.46, 0.58), blue_m)
        sc.box((px_s, 0.25, 2.08), (0.066, 0.40, 0.50), white_m)
        sc.box((px_s, 0.25, 2.16), (0.072, 0.34, 0.30), blue_m)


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
    galv_pole = ir.mat("TC_E_GalvPole", "#c4c9cf", kind="metal", rough=0.34, metal=0.55)
    sign_blue = ir.mat("TC_E_SignBlue", "#1c58a8", kind="paint", rough=0.36)
    sig_dark = ir.mat("TC_E_SigDark", "#212429", rough=0.52)
    sig_red = ir.mat("TC_E_SigRed", "#d9322a", rough=0.30, emit=0.85)
    sig_grn = ir.mat("TC_E_SigGrn", "#28b862", rough=0.30, emit=0.85)
    lamp_emit = ir.mat("TC_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. Northern Tiancun Rd Environment + Stainless Wheel-Stopper Racks & Non-Motorized Parking Signs (`W21_facade`)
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
    # Gapped cleanly around mall vestibule entrances (`-17656..-17648`, `-17620..-17610`, `-17584..-17574`)!
    for ks_p in range(16):
        wx_sh = -17665.0 + ks_p * 6.0
        if (-17656.5 <= wx_sh <= -17647.5) or (-17619.5 <= wx_sh <= -17610.5) or (-17583.5 <= wx_sh <= -17574.5):
            continue
        wy_sh = y_tc(TC_WB_PTS, wx_sh) + 11.3
        if wy_sh <= 1996.0:
            root.cylinder((wx_sh - ox, wy_sh - oy, 0.45), (wx_sh - ox, wy_sh - oy, 1.12), 0.58, hedge_mats[ks_p % 2], 10, r2=0.48)

    # Stainless bicycle wheel racks & `P` signposts inside north & south sidewalk corrals (`y = y_tc + 9.25`, `3 m` clear of `shop_display`!)
    _bike_rack_and_sign(root, -17644.0, y_tc(TC_WB_PTS, -17644.0) + 9.35, tc_yaw, 14.0, galv_pole, sign_blue, white_pole, with_sign=True)
    _bike_rack_and_sign(root, -17596.0, y_tc(TC_WB_PTS, -17596.0) + 9.35, tc_yaw, 14.0, galv_pole, sign_blue, white_pole, with_sign=True)
    _bike_rack_and_sign(root, -17652.0, y_tc(TC_EB_PTS, -17652.0) - 9.35, tc_yaw + math.pi, 14.0, galv_pole, sign_blue, white_pole, with_sign=False)

    # 2. Southern Fushi Rd (`X = -17998..-17810`) Trees, White Curved-Arm Signal Lamp & Cantilever Masts
    for idx_f, wx_ft in enumerate(range(-17986, -17810, 13)):
        if -17926 <= wx_ft <= -17878:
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

    # Trees along Yuquan Rd southbound receiving west sidewalk (`X = -17924.8, Y = 1484..1520`)
    for idx_y, wy_yt in enumerate((1518.0, 1502.0, 1486.0)):
        ytsc = root.child((-17924.8 - ox, wy_yt - oy, 0.15))
        ytsc.box((0.0, 0.0, 0.015), (1.05, 1.05, 0.03), soil)
        winter_street_tree(ytsc, Random(65800 + idx_y), bark, twig, scale=0.98, fine_branches=True, trunk_sides=10, lime=lime)

    fs_perp_s = math.radians(-114.6)
    fs_perp_n = math.radians(65.4)

    ca_st, sa_st = math.cos(ST_YAW), math.sin(ST_YAW)
    wx_st_lamp = ST_WX0 + 18.80 * ca_st - 1.72 * sa_st
    wy_st_lamp = ST_WY0 + 18.80 * sa_st + 1.72 * ca_st
    _curved_arm_signal_lamp(root, white_pole, lamp_emit, sig_dark, sig_red, sig_grn, wx_st_lamp, wy_st_lamp, fs_perp_n, with_signals=True)

    for wx_fl in (-17988.0, -17956.0, -17925.5, -17872.0, -17838.0):
        _curved_arm_signal_lamp(root, white_pole, lamp_emit, sig_dark, sig_red, sig_grn, wx_fl, y_interp(FS_WB_GROUND_PTS, wx_fl) + 2.35 / FS_COS_WB, fs_perp_s, with_signals=(wx_fl == -17925.5))
        if wx_fl < -17992.0:
            continue
        _curved_arm_signal_lamp(root, white_pole, lamp_emit, sig_dark, sig_red, sig_grn, wx_fl, y_interp(FS_EB_GROUND_PTS, wx_fl) - 8.25 / FS_COS_EB, fs_perp_n, with_signals=(wx_fl == -17925.5))

    _fushi_signal_mast(root, galv_pole, sig_dark, sig_red, sig_grn, -17921.8, y_interp(FS_EB_GROUND_PTS, -17921.8) - 8.15 / FS_COS_EB, fs_perp_n)
    _fushi_signal_mast(root, galv_pole, sig_dark, sig_red, sig_grn, -17878.5, y_interp(FS_WB_GROUND_PTS, -17878.5) + 2.2 / FS_COS_WB, fs_perp_s)


def build_traffic(ir, root) -> None:
    """Grounded Tiancun Rd traffic (`13` cars + organized non-motorized clusters) + Fushi Rd & Yuquan Rd receiving traffic (`5` cars, `18 >= 17`)."""
    ox, oy, _ = ORIGIN
    tm = traffic_palette(ir, prefix="TC_T_")
    box_black = ir.mat("TC_T_DelivBlack", "#1e2024", rough=0.52)
    box_yellow = ir.mat("TC_T_DelivYellow", "#e3af24", kind="paint", rough=0.38)
    box_blue = ir.mat("TC_T_DelivBlue", "#2266b8", kind="paint", rough=0.38)

    wb_yaw = math.radians(177.1)
    eb_yaw = math.radians(-2.9)

    # 1. Curbside Delivery E-Bike Cluster along Commercial Long-Wall Frontage (`W21_facade` foreground & mid-ground!)
    deliv_xs = (
        -17664.0, -17661.8, -17655.2, -17653.4, -17651.5, -17649.6, -17647.5,
        -17645.2, -17642.8, -17639.5, -17635.5, -17631.0, -17626.5, -17622.5,
    )
    for idx_e, wx_e in enumerate(deliv_xs):
        wy_e = y_tc(TC_WB_PTS, wx_e) + 6.85
        ang_e = math.radians(-58.0 + (idx_e % 3) * 11.0)
        eb_sc = root.child((wx_e - ox, wy_e - oy, 0.0), ang_e)
        col_e = ("pearl", "charcoal_car", "blue", "ink")[idx_e % 4]
        cycle(eb_sc, tm, tm[col_e], electric=True, rider=None)
        eb_sc.box((-0.38, 0.0, 0.94), (0.42, 0.40, 0.38), box_black)
        eb_sc.box((-0.38, 0.0, 1.09), (0.43, 0.41, 0.07), box_yellow if idx_e % 3 != 2 else box_blue)

    # 2. Organized Sidewalk Non-Motorized Corrals (`西侧 + 东侧商业人行道白框停放区`, aligned to wheel-stopper racks!)
    sidewalk_nb_xs = (
        -17650.5, -17648.2, -17645.8, -17643.5, -17641.2, -17638.8, -17636.5,
        -17602.5, -17600.0, -17597.5, -17595.0, -17592.5, -17590.0,
    )
    for idx_nb, wx_nb in enumerate(sidewalk_nb_xs):
        wy_nb = y_tc(TC_WB_PTS, wx_nb) + 9.25
        col_nb = ("sun", "blue", "silver_warm", "charcoal_car", "pearl")[idx_nb % 5]
        cycle(root.child((wx_nb - ox, wy_nb - oy, 0.15), math.radians(-82.0 + (idx_nb % 2) * 6.0)), tm, tm[col_nb], electric=(idx_nb % 2 == 1), rider=None)

    for idx_sb, wx_sb in enumerate((-17758.0, -17755.5, -17753.0, -17750.5, -17748.0, -17658.2, -17655.0, -17652.0, -17649.0, -17644.2, -17610.0, -17606.5, -17603.0)):
        wy_sb = y_tc(TC_EB_PTS, wx_sb) - 9.25
        col_sb = ("sun", "blue", "charcoal_car", "red", "pearl")[idx_sb % 5]
        cycle(root.child((wx_sb - ox, wy_sb - oy, 0.15), math.radians(82.0)), tm, tm[col_sb], electric=(idx_sb % 2 == 0), rider=None)

    cycle(root.child((-17648.5 - ox, y_tc(TC_WB_PTS, -17648.5) + 5.15 - oy, 0.0), eb_yaw),
          tm, tm["slate"], electric=False, rider=tm["olive"], summer=False)
    cycle(root.child((-17639.0 - ox, y_tc(TC_WB_PTS, -17639.0) - 4.55 - oy, 0.0), wb_yaw),
          tm, tm["pearl"], electric=True, rider=tm["ink"], summer=False)
    cycle(root.child((-17732.0 - ox, y_tc(TC_EB_PTS, -17732.0) - 5.05 - oy, 0.0), eb_yaw),
          tm, tm["blue"], electric=True, rider=tm["sun"], summer=False)

    # 3. Northern Tiancun Rd Motor Vehicles (`13` cars preserved 100%!)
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
    pedestrian(root.child((-17615.0 - ox, y_tc(TC_WB_PTS, -17615.0) + 11.4 - oy, 0.15), math.radians(87.0)), tm, tm["ink"], tm["olive"], index=2, winter=True)
    pedestrian(root.child((-17734.0 - ox, y_tc(TC_EB_PTS, -17734.0) - 10.8 - oy, 0.15), eb_yaw), tm, tm["ink"], tm["denim"], index=0, winter=True)

    # 4. Southern Fushi Rd & Yuquan Rd Southbound Right-Turn Receiving Traffic (`5` cars, `X = -18000` seam 100% clear!)
    fs_wb_yaw = 0.5 * math.pi - math.radians(294.66)
    fs_eb_yaw = 0.5 * math.pi - math.radians(114.53)

    car(root.child((-17979.0 - ox, y_interp(FS_WB_GROUND_PTS, -17979.0) - 12.65 / FS_COS_WB - oy, 0.0), fs_wb_yaw), tm, tm["pearl"], tall=False)
    car(root.child((-17936.0 - ox, y_interp(FS_WB_GROUND_PTS, -17936.0) - 9.10 / FS_COS_WB - oy, 0.0), fs_wb_yaw), tm, tm["charcoal_car"], tall=True)
    car(root.child((-17954.0 - ox, y_interp(FS_EB_GROUND_PTS, -17954.0) + 0.35 / FS_COS_EB - oy, 0.0), fs_eb_yaw), tm, tm["silver_warm"], tall=False)
    car(root.child((-17934.0 - ox, y_interp(FS_EB_GROUND_PTS, -17934.0) + 3.55 / FS_COS_EB - oy, 0.0), fs_eb_yaw), tm, tm["slate"], tall=True)
    # Right-turned vehicle on Yuquan Rd southbound receiving lane (`西进口右转接收段`, `Z = 0.00 m` asphalt!)
    car(root.child((-17915.2 - ox, 1506.0 - oy, 0.0), -0.5 * math.pi), tm, tm["bone"], tall=False)

    # Parked bicycle beside south stair eastern under-stair anti-intrusion rail (`H05-YS-F` right!)
    ca_st, sa_st = math.cos(ST_YAW), math.sin(ST_YAW)
    wx_st_bk = ST_WX0 + 18.6 * ca_st - 1.22 * sa_st
    wy_st_bk = ST_WY0 + 18.6 * sa_st + 1.22 * ca_st
    cycle(root.child((wx_st_bk - ox, wy_st_bk - oy, 0.15), ST_YAW), tm, tm["red"], electric=False, rider=None)

    # Cyclists riding along the extended under-viaduct slow side-bands & right-turn receiving bike band!
    cycle(root.child((-17976.0 - ox, y_interp(FS_WB_GROUND_PTS, -17976.0) - 1.35 / FS_COS_WB - oy, 0.0), fs_wb_yaw), tm, tm["blue"], electric=True, rider=tm["ink"], summer=False)
    cycle(root.child((-17956.0 - ox, y_interp(FS_EB_GROUND_PTS, -17956.0) - 5.80 / FS_COS_EB - oy, 0.0), fs_eb_yaw), tm, tm["sun"], electric=False, rider=tm["clay"], summer=False)
    cycle(root.child((-17920.3 - ox, 1516.0 - oy, 0.0), -0.5 * math.pi), tm, tm["pearl"], electric=True, rider=tm["olive"], summer=False)
    pedestrian(root.child((-17968.0 - ox, y_interp(FS_EB_GROUND_PTS, -17968.0) - 9.20 / FS_COS_EB - oy, 0.15), fs_eb_yaw), tm, tm["ink"], tm["denim"], index=2, winter=True)
