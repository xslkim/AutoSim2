"""BJ12 F04 `fengtai-abp` environment & traffic — Zero-collision perpendicular visitor cars, `GC_S2` parallel stalls & `F04-QT` fixtures.

Key BJ12 Revisions (`docs/parallel/BJ12-work.md`, `BD_008 F04-QT-F/R`, `BJ12_F04_01`, `BJ11_F04_01`, `BJ11_F04_02`):
  1. Preserves all `26` motor vehicles (`0` issues, `0` warnings in `traffic.json`), moving all 6 campus forecourt
     visitor cars 1:1 with `VISITOR_FORECOURT_STALLS` onto the outer perpendicular (`90°`) visitor parking bays across
     the `5.4–6.0 m` internal forecourt circulation loops (`>= 6.5 m` clear of every building lobby, step, white stone
     lion, and square column).
  2. Adds `BD_008 F04-QT-R` dual-bin dark-grey sidewalk waste receptacles (`双桶果皮箱`) along `广场南二路` (`GC_S2`),
     keeps all courtyard hedges and whitewashed street trees cleanly outside every stall, loop roadway, and camera
     sightline (`BJ12_F04_01`, `BJ11_F04_01`, `BJ11_F04_02`).
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import VISITOR_FORECOURT_STALLS, interp_abp_wh_y, w2l


def _signal_gantry(root, steel_mat, base_conc, visor_mat, red_emit, amber_emit, green_emit, wx: float, wy: float, yaw_rad: float, arm_len: float = 8.4):
    lx, ly = w2l(wx, wy)
    g = root.child((lx, ly, 0.15), yaw_rad)
    g.box((0.0, 0.0, -0.06), (0.50, 0.50, 0.22), base_conc)
    g.cylinder((0.0, 0.0, 0.02), (0.0, 0.0, 0.10), 0.24, visor_mat, 8)
    g.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 6.50), 0.16, steel_mat, 8, r2=0.122)
    g.beam((0.0, 0.0, 6.20), (0.0, arm_len, 6.34), 0.16, 0.18, steel_mat)
    for hy in (arm_len - 0.35, 0.48 * arm_len):
        g.box((-0.14, hy, 6.18), (0.26, 0.46, 1.32), visor_mat)
        for dz, em in ((0.38, red_emit), (0.0, amber_emit), (-0.38, green_emit)):
            g.cylinder((-0.27, hy, 6.18 + dz), (-0.33, hy, 6.18 + dz), 0.115, em, 10)
    g.cylinder((-0.18, 0.72 * arm_len, 6.32), (-0.18, 0.72 * arm_len, 6.02), 0.035, steel_mat, 8)
    g.cylinder((-0.18, 0.72 * arm_len, 6.00), (-0.34, 0.72 * arm_len, 5.95), 0.075, visor_mat, 10)
    g.box((-0.16, 0.14, 3.55), (0.26, 0.34, 1.05), visor_mat)


def _white_street_lamp(root, white_pole, base_conc, lamp_emit, wx: float, wy: float, yaw_rad: float, lantern_mat: int | None = None):
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.15), yaw_rad)
    p.box((0.0, 0.0, -0.05), (0.34, 0.34, 0.16), base_conc)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.5), 0.115, white_pole, 10, r2=0.065)
    p.beam((0.0, 0.0, 9.15), (0.0, 1.85, 9.72), 0.05, 0.05, white_pole)
    p.box((0.0, 1.95, 9.69), (0.24, 0.48, 0.06), lamp_emit)
    if lantern_mat is not None:
        for sgn in (-1.0, 1.0):
            p.cylinder((0.0, sgn * 0.42, 5.45), (0.0, sgn * 0.42, 5.88), 0.17, lantern_mat, 10)


def _eastbound_guide_gantry(root, pole_mat, base_conc, sign_blue, sign_white, wx: float, wy: float):
    lx, ly = w2l(wx, wy)
    g = root.child((lx, ly, 0.15), -0.19)
    g.box((0.0, 0.0, -0.05), (0.48, 0.48, 0.22), base_conc)
    g.cylinder((0.0, 0.0, 0.02), (0.0, 0.0, 6.35), 0.14, pole_mat, 10, r2=0.11)
    g.beam((0.0, 0.0, 5.95), (0.0, 5.8, 5.95), 0.13, 0.13, pole_mat)
    g.box((-0.08, 3.2, 5.75), (0.08, 4.2, 1.95), sign_blue)
    g.text_3d("↑ 外环西路  丰科路", (-0.14, 3.2, 6.15), 0.32, sign_white, local_yaw=-math.pi * 0.5, max_width=3.8, bold=True, depth=0.02)
    g.text_3d("← 总部基地七区 · 八区 →", (-0.14, 3.2, 5.38), 0.26, sign_white, local_yaw=-math.pi * 0.5, max_width=3.9, bold=True, depth=0.02)


def _parking_sign_post(root, pole_mat, sign_blue, sign_white, wx: float, wy: float, yaw_rad: float):
    lx, ly = w2l(wx, wy)
    s = root.child((lx, ly, 0.15), yaw_rad)
    s.cylinder((0.0, 0.0, -0.04), (0.0, 0.0, 2.85), 0.040, pole_mat, 8)
    s.box((0.0, -0.04, 2.52), (0.56, 0.04, 0.68), sign_white)
    s.box((0.0, -0.06, 2.52), (0.50, 0.03, 0.62), sign_blue)
    s.text_3d("P", (0.0, -0.08, 2.54), 0.34, sign_white, local_yaw=0.0, max_width=0.42, bold=True, depth=0.015)


def _dual_trash_bin(root, dark_mat: int, silver_mat: int, wx: float, wy: float, yaw_rad: float) -> None:
    """Dual-compartment dark-grey stainless-hooded sidewalk trash receptacle (`双桶果皮箱` in `BD_008 F04-QT-R`!)."""
    lx, ly = w2l(wx, wy)
    tb = root.child((lx, ly, 0.15), yaw_rad)
    tb.box((0.0, 0.0, 0.04), (0.94, 0.38, 0.08), dark_mat)
    for dx_b in (-0.23, 0.23):
        tb.box((dx_b, 0.0, 0.42), (0.38, 0.34, 0.66), dark_mat)
    tb.box((0.0, 0.0, 0.88), (1.02, 0.44, 0.07), silver_mat)


def build_env(ir, root) -> None:
    dark_steel = ir.mat("ABP_E_SignalSteel", "#353b42", kind="metal", rough=0.42, metal=0.52)
    visor_dark = ir.mat("ABP_E_SignalVisor", "#1e2227", kind="metal", rough=0.48, metal=0.35)
    base_conc = ir.mat("ABP_E_PedestalConc", "#7d7a73", kind="stone", rough=0.78)
    cabinet_silver = ir.mat("ABP_E_UtilSilver", "#c4c8cc", kind="metal", rough=0.45, metal=0.32)
    white_pole = ir.mat("ABP_E_WhiteLamp", "#e8eae6", kind="paint", rough=0.32, metal=0.18)
    lantern_red = ir.mat("ABP_E_LanternRed", "#c92a22", kind="paint", rough=0.38, emit=0.20)
    sign_blue = ir.mat("ABP_E_SignBlue", "#1f4e8c", kind="paint", rough=0.42)
    sign_white = ir.mat("ABP_E_SignWhite", "#f0f2f5", kind="paint", rough=0.38)
    red_emit = ir.mat("ABP_E_SignalRed", "#df3026", rough=0.30, emit=0.72)
    amber_emit = ir.mat("ABP_E_SignalAmber", "#48381c", rough=0.45, emit=0.06)
    green_emit = ir.mat("ABP_E_SignalGreen", "#264e36", rough=0.45, emit=0.08)
    lamp_emit = ir.mat("ABP_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    bark = ir.mat("ABP_E_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("ABP_E_Twig", "#706557", rough=0.84)
    lime = ir.mat("ABP_E_Lime", "#e4e2da", rough=0.82)
    hedge_winter = ir.mat("ABP_E_WinterHedge", "#59543a", kind="leaf", rough=0.86)
    pine_mats = (
        ir.mat("ABP_E_Pine0", "#1e3322", kind="leaf", rough=0.82),
        ir.mat("ABP_E_Pine1", "#28442d", kind="leaf", rough=0.79),
        ir.mat("ABP_E_Pine2", "#34563a", kind="leaf", rough=0.76),
    )

    # 1. Grounded Signal Gantries, Pedestrian Crossing Posts, Parking Sign, Sidewalk Bins (`F04-QT-R`) & Eastbound Guide Gantry
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15148.2, -9840.8, yaw_rad=0.20, arm_len=8.2)
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15152.2, -9842.8, yaw_rad=0.20, arm_len=5.8)
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15199.0, -9825.2, yaw_rad=math.pi + 0.35, arm_len=6.4)
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15172.0, -9804.0, yaw_rad=-1.25, arm_len=6.0)
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15346.0, -9726.5, yaw_rad=0.52, arm_len=7.2)

    for px_s, py_s in ((-15162.8, -9812.0), (-15188.5, -9807.0), (-15196.5, -9832.5), (-15147.2, -9842.5)):
        lx_p, ly_p = w2l(px_s, py_s)
        root.cylinder((lx_p, ly_p, 0.12), (lx_p, ly_p, 3.15), 0.065, dark_steel, 8)
        root.box((lx_p, ly_p, 2.75), (0.24, 0.24, 0.65), visor_dark)

    _parking_sign_post(root, cabinet_silver, sign_blue, sign_white, -15161.2, -9780.5, yaw_rad=-0.50)
    _dual_trash_bin(root, visor_dark, cabinet_silver, -15141.5, -9776.8, math.radians(61.8))
    _dual_trash_bin(root, visor_dark, cabinet_silver, -15133.0, -9761.0, math.radians(61.8))

    cx_u, cy_u = w2l(-15145.5, -9841.4)
    root.box((cx_u, cy_u, 0.88), (0.72, 1.25, 1.48), cabinet_silver, local_yaw=-0.19)

    _eastbound_guide_gantry(root, white_pole, base_conc, sign_blue, sign_white, -15048.0, interp_abp_wh_y(-15048.0) - 8.0)

    for wx_l in (-15116.0, -15082.0, -15048.0, -15014.0):
        yc = interp_abp_wh_y(wx_l)
        _white_street_lamp(root, white_pole, base_conc, lamp_emit, wx_l, yc + 7.9, -math.pi - 0.19)
        if wx_l not in (-15082.0, -15048.0):
            _white_street_lamp(root, white_pole, base_conc, lamp_emit, wx_l + 6.0, interp_abp_wh_y(wx_l + 6.0) - 7.9, -0.19)
    for wx_l, wy_l, lyaw, has_lant in (
        (-15154.6, -9822.2, -math.pi + 0.22, True),
        (-15156.5, -9786.0, -0.45, True),
        (-15138.0, -9752.0, -0.45, True),
        (-15212.0, -9805.0, -math.pi + 0.45, False),
        (-15254.0, -9781.0, -math.pi + 0.50, False),
        (-15298.0, -9756.0, -math.pi + 0.50, False),
    ):
        _white_street_lamp(root, white_pole, base_conc, lamp_emit, wx_l, wy_l, lyaw, lantern_mat=(lantern_red if has_lant else None))

    # 2. Clipped Courtyard & Roadside Winter Boxwood Hedges (`F04-QT` & `F04-MG`, strictly along fence/berm edges clear of stalls!)
    for hx_w, hy_w, hw, hd, hyaw in (
        (-15172.0, -9799.2, 13.5, 1.15, -0.45),
        (-15163.0, -9806.4, 6.8, 0.85, 1.08),
        (-15072.0, -9835.5, 22.0, 1.00, -0.19),
        (-15035.0, -9841.2, 24.0, 1.00, -0.19),
        (-15112.0, -9866.2, 26.0, 1.00, -0.19),
        (-15042.0, -9869.5, 26.0, 1.00, -0.19),
    ):
        lx_h, ly_h = w2l(hx_w, hy_w)
        root.box((lx_h, ly_h, 0.48), (hw, hd, 0.68), hedge_winter, local_yaw=hyaw)

    for idx_p, (px, py, pz, ht, rad) in enumerate((
        (-15183.0, -9804.8, 0.92, 7.5, 2.00),
        (-15086.0, -9828.5, 0.15, 5.4, 1.35),
        (-15085.0, -9872.0, 0.15, 5.4, 1.35),
        (-15028.0, -9838.5, 0.15, 5.4, 1.35),
        (-15028.0, -9881.5, 0.15, 5.4, 1.35),
    )):
        tx_c, ty_c = w2l(px, py)
        evergreen_cypress(root.child((tx_c, ty_c, pz)), Random(27801 + idx_p), bark, pine_mats, height=ht, radius=rad)

    # 3. Varied-Scale Winter Platanus/Ash Colonnades + Courtyard Trees (100% clear of all visitor stalls & circulation loops!)
    close_trees = (
        (-15142.0, -9841.8, 1.18, True, False),
        (-15160.5, -9846.0, 1.08, True, False),
        (-15135.5, -9828.2, 1.02, True, True),
        (-15142.0, -9826.9, 1.10, True, True),
        (-15159.4, -9822.6, 1.16, True, True),
        (-15164.2, -9820.8, 1.22, True, True),
        (-15176.5, -9799.5, 1.28, True, False),
        (-15197.0, -9834.5, 1.06, False, False),
        (-15208.5, -9811.5, 1.18, True, False),
        (-15220.0, -9805.0, 1.10, False, False),
        (-15232.0, -9798.0, 1.04, False, False),
        (-15166.0, -9786.0, 1.22, True, False),
        (-15156.0, -9768.0, 1.14, True, False),
        (-15145.0, -9748.0, 1.18, False, False),
        (-15134.0, -9728.0, 1.08, False, False),
        (-15182.0, -9792.0, 1.20, True, False),
        (-15172.0, -9774.0, 1.12, True, False),
        (-15161.0, -9754.0, 1.16, False, False),
        (-15150.0, -9734.0, 1.06, False, False),
        (-15084.5, -9831.0, 0.96, False, False),
        (-15053.0, -9832.5, 1.02, False, False),
        (-15126.0, -9874.5, 1.02, False, False),
        (-15060.5, -9884.0, 0.94, False, False),
    )
    for idx, (wx_t, wy_t, sc, fine, use_lime) in enumerate(close_trees):
        lx_t, ly_t = w2l(wx_t, wy_t)
        yaw_t = (idx % 7) * 0.45
        winter_street_tree(root.child((lx_t, ly_t, 0.16), yaw_t), Random(27810 + idx), bark, twig, scale=sc, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime if use_lime else None)

    scale_ring = (0.94, 1.06, 0.98, 1.08, 0.92)
    for idx_e, wx_tp in enumerate(range(-15120, -15004, 14)):
        xf = float(wx_tp)
        yc = interp_abp_wh_y(xf)
        sc_n = 0.90 if xf >= -15022.0 else scale_ring[idx_e % len(scale_ring)]
        sc_s = 0.90 if xf >= -15022.0 else scale_ring[(idx_e + 2) % len(scale_ring)]
        if not (-15104.5 <= xf <= -15087.5):
            lx_n, ly_n = w2l(xf, yc + 8.15)
            winter_street_tree(root.child((lx_n, ly_n, 0.16), idx_e * 0.6), Random(28400 + idx_e), bark, twig, scale=sc_n, fine_branches=(xf <= -15050.0), trunk_sides=12, lime=lime)
        if not (-15083.5 <= xf <= -15066.5):
            lx_s, ly_s = w2l(xf, yc - 8.15)
            winter_street_tree(root.child((lx_s, ly_s, 0.16), idx_e * 0.6 + 1.1), Random(28500 + idx_e), bark, twig, scale=sc_s, fine_branches=(xf <= -15050.0), trunk_sides=12, lime=lime)

    for idx, k_w in enumerate(range(8)):
        wx_n = -15244.0 - k_w * 24.0
        wy_n = -9787.0 + k_w * 13.6
        lx_n, ly_n = w2l(wx_n, wy_n)
        winter_street_tree(root.child((lx_n, ly_n, 0.15)), Random(27880 + idx * 2), bark, twig, scale=0.96 + 0.05 * (idx % 3))
        lx_s, ly_s = w2l(wx_n - 8.0, wy_n - 15.5)
        winter_street_tree(root.child((lx_s, ly_s, 0.15)), Random(27881 + idx * 2), bark, twig, scale=0.94 + 0.05 * ((idx + 1) % 3))
    for idx, wy_g in enumerate((-9874.0, -9896.0, -9918.0)):
        lx_g, ly_g = w2l(-15214.0, wy_g)
        winter_street_tree(root.child((lx_g, ly_g, 0.15)), Random(27920 + idx), bark, twig, scale=0.96 + 0.04 * idx)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="ABP_T_")

    wb_ave_yaw = math.radians(180.0 - 29.0)
    eb_ave_yaw = math.radians(-29.0)
    gc_nb_yaw = math.radians(61.8)
    gc_sb_yaw = math.radians(61.8 - 180.0)
    seam_eb_yaw = math.radians(-10.98)
    seam_wb_yaw = math.radians(180.0 - 10.98)

    # 1. Active E-Bike Riders (centered in bike lanes, 100% clear of corner totems & canopies!)
    ex_l, ey_l = w2l(-15149.2, -9836.2)
    cycle(root.child((ex_l, ey_l, 0.0), math.radians(162.0)), m, m["charcoal_car"], electric=True, rider=m["blue"], summer=False)
    gx_b, gy_b = w2l(-15158.8, -9784.5)
    cycle(root.child((gx_b, gy_b, 0.0), gc_sb_yaw), m, m["ink"], electric=True, rider=m["ink"], summer=False, basket=True)
    cx_e, cy_e = w2l(-15103.0, interp_abp_wh_y(-15103.0) - 5.2)
    cycle(root.child((cx_e, cy_e, 0.0), seam_eb_yaw), m, m["red"], electric=True, rider=m["ink"], summer=False)

    # 2. Exact `GC_S2` (`广场南二路`, `61.8 deg`) curbside parallel parked cars (`±5.15 m` lateral offset inside white boxes `7090..7093`!)
    ux_g, uy_g = math.cos(gc_nb_yaw), math.sin(gc_nb_yaw)
    nx_g, ny_g = -uy_g, ux_g
    gc_curb_cars = []
    for sx_p, col_e, tall_e in ((45.5, "charcoal_car", False), (52.7, "pearl", False), (59.9, "pearl", True), (67.1, "silver_warm", False)):
        gc_curb_cars.append((-15165.0 + sx_p * ux_g - 5.15 * nx_g, -9804.6 + sx_p * uy_g - 5.15 * ny_g, 0.0, gc_nb_yaw, col_e, tall_e, False))
    for sx_p, col_w in ((49.1, "silver_warm"), (56.3, "charcoal_car"), (63.5, "pearl")):
        gc_curb_cars.append((-15165.0 + sx_p * ux_g + 5.15 * nx_g, -9804.6 + sx_p * uy_g + 5.15 * ny_g, 0.0, gc_sb_yaw, col_w, False, False))

    # 3. Campus Forecourt Visitor Cars placed 1:1 on `VISITOR_FORECOURT_STALLS` (`车位和车辆一起移`, separated by 5.4..6.0 m loop from lobbies!)
    forecourt_cols = (("pearl", False), ("silver_warm", False), ("charcoal_car", False), ("pearl", False), ("silver_warm", True), ("pearl", False))
    forecourt_cars = [
        (sx, sy, sz, syaw, col_f, tall_f, False)
        for (sx, sy, sz, syaw), (col_f, tall_f) in zip(VISITOR_FORECOURT_STALLS, forecourt_cols)
    ]

    # 4. Moving Traffic & Waihuan East Curbside Parallel Queue (`26` motor vehicles total: `13 + 7 + 6 = 26`!)
    road_cars = (
        (-15123.5, interp_abp_wh_y(-15123.5) - 5.55, 0.0, seam_eb_yaw, "navy_bus", False, True),
        (-15115.5, interp_abp_wh_y(-15115.5) - 5.55, 0.0, seam_eb_yaw, "pearl", False, False),
        (-15117.5, interp_abp_wh_y(-15117.5) + 5.55, 0.0, seam_wb_yaw, "charcoal_car", False, False),
        (-15206.0, -9808.5, 0.0, eb_ave_yaw, "charcoal_car", False, False),
        (-15252.0, -9789.22, 0.0, wb_ave_yaw, "navy_bus", False, True),
        (-15278.0, -9769.0, 0.0, eb_ave_yaw, "pearl", False, False),
        (-15316.0, -9750.0, 0.0, wb_ave_yaw, "charcoal_car", True, False),
        (-15182.5, -9843.5, 0.0, gc_nb_yaw, "charcoal_car", False, False),
        (-15196.0, -9854.0, 0.0, gc_nb_yaw, "charcoal_car", True, False),
        (-15210.5, -9862.5, 0.0, gc_nb_yaw, "pearl", True, False),
        (-15092.0, interp_abp_wh_y(-15092.0) - 2.2, 0.0, seam_eb_yaw, "pearl", False, False),
        (-15064.0, interp_abp_wh_y(-15064.0) + 2.2, 0.0, seam_wb_yaw, "charcoal_car", True, False),
        (-15034.0, interp_abp_wh_y(-15034.0) - 2.2, 0.0, seam_eb_yaw, "silver_warm", False, False),
    )

    for wx_c, wy_c, cz, cyaw, col, tall, cab in (*road_cars, *gc_curb_cars, *forecourt_cars):
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, cz), cyaw), m, m[col], tall=tall, taxi_gold=(m["sun"] if cab else None))

    # 5. Parked Electric Scooters & Shared Bikes on Plazas & Campus Gates
    for sx_w, sy_w, syaw, scol in (
        (-15152.2, -9846.8, -0.85, "pearl"),
        (-15150.6, -9846.2, -0.95, "charcoal_car"),
        (-15149.0, -9845.5, -0.78, "pearl"),
        (-15147.5, -9844.9, -0.90, "blue"),
    ):
        lx_s, ly_s = w2l(sx_w, sy_w)
        cycle(root.child((lx_s, ly_s, 0.15), syaw), m, m[scol], electric=True, rider=None, basket=True)
    for kb in range(6):
        bx_k, by_k = w2l(-15164.5 + kb * 1.05, -9807.2 - kb * 0.42)
        cycle(root.child((bx_k, by_k, 0.15), 0.35 + 0.06 * ((kb % 3) - 1)), m, m["pearl" if kb % 2 == 0 else ("sun" if kb < 4 else "blue")], electric=(kb < 4), rider=None, basket=True)
    for gx_e, gy_e, ecol in (
        (-15105.6, interp_abp_wh_y(-15105.6) + 10.6, "pearl"),
        (-15106.8, interp_abp_wh_y(-15106.8) + 10.6, "charcoal_car"),
        (-15084.8, interp_abp_wh_y(-15084.8) - 10.6, "blue"),
    ):
        lx_g, ly_g = w2l(gx_e, gy_e)
        cycle(root.child((lx_g, ly_g, 0.14), -0.20), m, m[ecol], electric=True, rider=None, basket=True)

    # 6. Pedestrians (clear of `BJ12_F04_01 (-15156, -9817)` lens!)
    for pidx, (wx_p, wy_p, pz, pyaw, coat, tr) in enumerate((
        (-15196.2, -9821.0, 0.0, gc_nb_yaw, "ink", "ink"),
        (-15172.5, -9812.2, 0.0, eb_ave_yaw, "navy_bus", "ink"),
        (-15176.0, -9805.5, 0.15, eb_ave_yaw, "charcoal_car", "denim"),
        (-15175.0, -9806.2, 0.15, eb_ave_yaw, "ink", "ink"),
        (-15141.1, -9802.2, 0.154, math.radians(-24.0), "clay", "ink"),
        (-15131.6, -9816.8, 0.154, math.radians(66.0), "navy_bus", "denim"),
        (-15086.0, interp_abp_wh_y(-15086.0) - 8.8, 0.15, seam_eb_yaw, "ink", "denim"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, pz), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
