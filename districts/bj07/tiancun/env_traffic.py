"""Median hedge belt, curved twin-arm avenue lamps, parked curb cars & non-motorized e-bike/bicycle rows (`tiancun`, BJ07)."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import ORIGIN, TC_EB_PTS, TC_WB_PTS, y_tc


def _twin_arm_lamp(root, white_mat: int, emit_mat: int, wx: float, wy: float, yaw: float) -> None:
    """White curved twin-arm avenue lamppost in central median hedge (`W21_facade` left!)."""
    ox, oy, _ = ORIGIN
    p = root.child((wx - ox, wy - oy, 0.19), yaw)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.8), 0.12, white_mat, 10, r2=0.068)
    for side in (-1.0, 1.0):
        p.cylinder((0.0, 0.0, 9.2), (0.0, side * 1.95, 10.15), 0.042, white_mat, 8, r2=0.028)
        p.box((0.0, side * 2.05, 10.16), (0.20, 0.42, 0.07), white_mat)
        p.box((0.0, side * 2.05, 10.11), (0.16, 0.34, 0.02), emit_mat)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    tc_yaw = math.atan2(1963.5 - 1969.5, -17555.0 - (-17675.0))

    bark = ir.mat("TC_E_Bark", "#5c5349", rough=0.88)
    twig = ir.mat("TC_E_Twig", "#6f6558", rough=0.84)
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
    lamp_emit = ir.mat("TC_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. Central Median Clipped Photinia/Boxwood Hedge Belt (`W21_facade` left foreground!)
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

    # 2. North & South Sidewalk Winter Broadleaf Street Trees (pausing at `X = -17695` south branch!)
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


def build_traffic(ir, root) -> None:
    """Grounded (`Z = 0.000 m`) parking-band cars, sidewalk non-motorized parking corrals & delivery e-bikes (`tiancun`)."""
    ox, oy, _ = ORIGIN
    tm = traffic_palette(ir, prefix="TC_T_")
    box_black = ir.mat("TC_T_DelivBlack", "#1e2024", rough=0.52)
    box_yellow = ir.mat("TC_T_DelivYellow", "#e3af24", kind="paint", rough=0.38)

    wb_yaw = math.radians(177.1)   # Westbound along Tiancun Rd
    eb_yaw = math.radians(-2.9)    # Eastbound along Tiancun Rd

    # 1. Iconic Row of Parked Food-Delivery E-Bikes at North Curb (`W21_facade` right!) + North Sidewalk Corral Bikes (`非机动车停放`)
    for idx_e, wx_e in enumerate((-17655.2, -17653.4, -17651.5, -17649.6, -17647.5, -17645.2, -17642.8, -17639.5, -17635.5, -17631.0)):
        wy_e = y_tc(TC_WB_PTS, wx_e) + 6.95
        ang_e = math.radians(-58.0 + (idx_e % 3) * 11.0)
        eb_sc = root.child((wx_e - ox, wy_e - oy, 0.0), ang_e)
        col_e = ("pearl", "charcoal_car", "blue", "ink")[idx_e % 4]
        cycle(eb_sc, tm, tm[col_e], electric=True, rider=None)
        eb_sc.box((-0.38, 0.0, 0.94), (0.42, 0.40, 0.38), box_black)
        eb_sc.box((-0.38, 0.0, 1.09), (0.43, 0.41, 0.07), box_yellow)

    # Parked shared bicycles & e-bikes inside North (`Z = +0.153 m`) & South (`Main`/`Offset` right!) sidewalk corrals!
    for idx_nb, wx_nb in enumerate((-17652.0, -17648.5, -17645.0, -17641.5, -17638.0, -17634.5)):
        wy_nb = y_tc(TC_WB_PTS, wx_nb) + 9.25
        col_nb = ("sun", "blue", "silver_warm", "charcoal_car")[idx_nb % 4]
        cycle(root.child((wx_nb - ox, wy_nb - oy, 0.15), math.radians(-78.0)), tm, tm[col_nb], electric=(idx_nb % 2 == 1), rider=None)

    for idx_sb, wx_sb in enumerate((-17758.0, -17755.5, -17753.0, -17750.5, -17748.0, -17658.0, -17655.0, -17652.0, -17649.0, -17646.0)):
        wy_sb = y_tc(TC_EB_PTS, wx_sb) - 9.25
        col_sb = ("sun", "blue", "charcoal_car", "red", "pearl")[idx_sb % 5]
        cycle(root.child((wx_sb - ox, wy_sb - oy, 0.15), math.radians(82.0)), tm, tm[col_sb], electric=(idx_sb % 2 == 0), rider=None)

    # 2. Cyclist in olive-green jacket riding ahead in bike lane & oncoming white e-bike scooter (`W21_facade`!)
    cycle(root.child((-17648.5 - ox, y_tc(TC_WB_PTS, -17648.5) + 5.15 - oy, 0.0), eb_yaw),
          tm, tm["slate"], electric=False, rider=tm["olive"], summer=False)
    cycle(root.child((-17639.0 - ox, y_tc(TC_WB_PTS, -17639.0) - 4.55 - oy, 0.0), wb_yaw),
          tm, tm["pearl"], electric=True, rider=tm["ink"], summer=False)
    cycle(root.child((-17732.0 - ox, y_tc(TC_EB_PTS, -17732.0) - 5.05 - oy, 0.0), eb_yaw),
          tm, tm["blue"], electric=True, rider=tm["sun"], summer=False)

    # 3. Parked Cars inside Curbside Parking Bands (`恢复停车带`, `Z = 0.000 m`) + Active Through-Lane Traffic!
    # South carriageway (`eb_poly`) parked cars (`v = -6.55`, visible on right of `Main` & `Offset`!)
    for wx_ps, col_ps, tall_ps in (
        (-17761.0, "pearl", False),
        (-17743.0, "charcoal_car", True),
        (-17725.0, "silver_warm", False),
        (-17667.0, "slate", True),
        (-17643.0, "pearl", False),
    ):
        car(root.child((wx_ps - ox, y_tc(TC_EB_PTS, wx_ps) - 6.55 - oy, 0.0), eb_yaw), tm, tm[col_ps], tall=tall_ps)

    # North carriageway (`wb_poly`) parked cars (`v = +6.55`, west & east of `W21_facade` e-bike zone!)
    for wx_pn, col_pn, tall_pn in (
        (-17753.0, "silver_warm", False),
        (-17723.0, "charcoal_car", True),
        (-17601.0, "bone", False),
    ):
        car(root.child((wx_pn - ox, y_tc(TC_WB_PTS, wx_pn) + 6.55 - oy, 0.0), wb_yaw), tm, tm[col_pn], tall=tall_pn)

    # Active eastbound & westbound driving-lane traffic (`Z = 0.000 m`)
    car(root.child((-17649.0 - ox, y_tc(TC_EB_PTS, -17649.0) - 0.1 - oy, 0.0), eb_yaw), tm, tm["charcoal_car"], tall=False)
    car(root.child((-17630.0 - ox, y_tc(TC_EB_PTS, -17630.0) - 2.8 - oy, 0.0), eb_yaw), tm, tm["silver_warm"], tall=False)
    car(root.child((-17738.0 - ox, y_tc(TC_EB_PTS, -17738.0) - 2.8 - oy, 0.0), eb_yaw), tm, tm["blue"], tall=False, taxi_gold=tm["sun"])
    car(root.child((-17605.0 - ox, y_tc(TC_WB_PTS, -17605.0) + 1.2 - oy, 0.0), wb_yaw), tm, tm["pearl"], tall=True)
    car(root.child((-17715.0 - ox, y_tc(TC_WB_PTS, -17715.0) - 2.2 - oy, 0.0), wb_yaw), tm, tm["slate"], tall=False)

    # 4. Pedestrians on both north & south sidewalks
    pedestrian(root.child((-17636.0 - ox, y_tc(TC_WB_PTS, -17636.0) + 10.6 - oy, 0.15), eb_yaw), tm, tm["olive"], tm["ink"], index=1, winter=True)
    pedestrian(root.child((-17624.0 - ox, y_tc(TC_WB_PTS, -17624.0) + 10.9 - oy, 0.15), wb_yaw), tm, tm["clay"], tm["denim"], index=3, winter=True)
    pedestrian(root.child((-17734.0 - ox, y_tc(TC_EB_PTS, -17734.0) - 10.8 - oy, 0.15), eb_yaw), tm, tm["ink"], tm["denim"], index=0, winter=True)
