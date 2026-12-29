"""BJ10 F04 `fengtai-abp` environment & traffic — Curb/forecourt temporary parking, plaza e-bikes, varied tree rows & 14 m seam.

Key BJ10 Revisions (`docs/parallel/BJ10.md` & `outputs/beijing_local/BJ09/acceptance.md`, checked against `BD_004 F04-AB-F/R` `2019-02` & `S18_facade` `2016-01`):
  1. Preserves exact `14.00 m` two-way Waihuan West Rd seam & `14 m` tree-pit / `34 m` streetlamp spacing approaching
     `X = -15000.0` (continuous with F03 `fengke`, with all easternmost tree twigs strictly `<= -15002.0 <= -15000.0`).
  2. Elevates roadside temporary parking (`临停`) and electric two-wheelers (`电动车`) per `F04-AB-F` & `F04-AB-R`:
       - Adds the curbside temporary drop-off taxi & white sedan on the SE Waihuan approach (`F04-AB-R` foreground-left),
         continuous parallel curbside parked sedans/SUVs along BOTH sides of Guangchang S 2nd Rd North (`F04-AB-F` left & right!)
         paired with a blue `P` parking sign post, and 5 visitor cars parked inside the marked campus forecourt bays (`F04-AB-R` right).
       - Adds clusters of parked electric scooters (`电动踏板车`) & shared bikes on the SE granite corner plaza behind the
         bollards (`F04-AB-R` foreground-right!), at the NE `永和大王` plaza (`F04-AB-F`), and beside the Zone 7/8 campus
         guardhouses, plus a northbound e-bike rider on Guangchang S 2nd Rd (`F04-AB-F` center-left!).
  3. Breaks mechanical tree uniformity by varying winter platanus/poplar tree scales (`0.90 .. 1.28`), yaw rotations,
     and adding second-row courtyard deciduous trees inside the landscaped `9–11 m` campus forecourts.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import interp_abp_wh_y, w2l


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
    """Blue roadside `P` temporary parking sign seen on Guangchang S 2nd Rd in `F04-AB-F` center."""
    lx, ly = w2l(wx, wy)
    s = root.child((lx, ly, 0.15), yaw_rad)
    s.cylinder((0.0, 0.0, -0.04), (0.0, 0.0, 2.85), 0.040, pole_mat, 8)
    s.box((0.0, -0.04, 2.52), (0.56, 0.04, 0.68), sign_white)
    s.box((0.0, -0.06, 2.52), (0.50, 0.03, 0.62), sign_blue)
    s.text_3d("P", (0.0, -0.08, 2.54), 0.34, sign_white, local_yaw=0.0, max_width=0.42, bold=True, depth=0.015)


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

    # 1. Grounded Signal Gantries, Pedestrian Crossing Posts, Parking Sign & Eastbound Guide Gantry (`F04-AB-F` & `F04-AB-R`!)
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15148.2, -9840.8, yaw_rad=0.20, arm_len=8.2)
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15152.2, -9842.8, yaw_rad=0.20, arm_len=5.8)
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15199.0, -9825.2, yaw_rad=math.pi + 0.35, arm_len=6.4)
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15172.0, -9804.0, yaw_rad=-1.25, arm_len=6.0)
    _signal_gantry(root, dark_steel, base_conc, visor_dark, red_emit, amber_emit, green_emit, -15346.0, -9726.5, yaw_rad=0.52, arm_len=7.2)

    for px_s, py_s in ((-15162.8, -9812.0), (-15188.5, -9807.0), (-15196.5, -9832.5), (-15147.2, -9842.5)):
        lx_p, ly_p = w2l(px_s, py_s)
        root.cylinder((lx_p, ly_p, 0.12), (lx_p, ly_p, 3.15), 0.065, dark_steel, 8)
        root.box((lx_p, ly_p, 2.75), (0.24, 0.24, 0.65), visor_dark)

    _parking_sign_post(root, cabinet_silver, sign_blue, sign_white, -15158.5, -9778.0, yaw_rad=-0.50)

    # Silver sidewalk utility cabinet (`F04-AB-R` foreground left!)
    cx_u, cy_u = w2l(-15145.5, -9841.4)
    root.box((cx_u, cy_u, 0.88), (0.72, 1.25, 1.48), cabinet_silver, local_yaw=-0.19)

    _eastbound_guide_gantry(root, white_pole, base_conc, sign_blue, sign_white, -15048.0, interp_abp_wh_y(-15048.0) - 8.0)

    # Symmetrical streetlamps along `X = -15130 .. -15014` (`34 m` spacing matching F03!) + Red-lantern lamps on Guangchang S 2nd Rd (`F04-AB-F`!)
    for wx_l in (-15116.0, -15082.0, -15048.0, -15014.0):
        yc = interp_abp_wh_y(wx_l)
        _white_street_lamp(root, white_pole, base_conc, lamp_emit, wx_l, yc + 7.9, -math.pi - 0.19)
        if wx_l != -15048.0:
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

    # 2. Clipped Courtyard Winter Hedges (`F04-AB-F` in front of `永和大王` & inside East corridor campus forecourts!)
    for hx_w, hy_w, hw, hd, hyaw in (
        (-15172.0, -9799.2, 13.5, 1.15, -0.45),
        (-15072.0, -9831.0, 28.0, 1.10, -0.19),
        (-15035.0, -9838.0, 26.0, 1.10, -0.19),
        (-15112.0, -9868.5, 32.0, 1.10, -0.19),
        (-15042.0, -9881.5, 32.0, 1.10, -0.19),
    ):
        lx_h, ly_h = w2l(hx_w, hy_w)
        root.box((lx_h, ly_h, 0.48), (hw, hd, 0.68), hedge_winter, local_yaw=hyaw)

    for idx_p, (px, py, pz, ht, rad) in enumerate((
        (-15183.0, -9804.8, 0.92, 7.5, 2.00),
        (-15088.0, -9826.0, 0.15, 5.8, 1.45),
        (-15083.0, -9870.0, 0.15, 5.8, 1.45),
        (-15028.0, -9838.5, 0.15, 5.4, 1.35),
        (-15030.0, -9884.0, 0.15, 5.4, 1.35),
    )):
        tx_c, ty_c = w2l(px, py)
        evergreen_cypress(root.child((tx_c, ty_c, pz)), Random(27801 + idx_p), bark, pine_mats, height=ht, radius=rad)

    # 3. Varied-Scale Winter Platanus/Poplar Colonnades + Second-Row Courtyard Trees (`S18_facade` & `F04-AB-F/R`!)
    close_trees = (
        (-15142.0, -9841.8, 1.18, True, False),
        (-15160.5, -9846.0, 1.08, True, False),
        (-15135.5, -9828.2, 1.02, True, True),
        (-15142.0, -9826.9, 1.10, True, True),
        (-15156.2, -9823.5, 1.16, True, True),
        (-15163.0, -9821.2, 1.22, True, True),
        (-15176.5, -9799.5, 1.28, True, False),
        (-15197.0, -9834.5, 1.06, False, False),
        (-15208.5, -9811.5, 1.18, True, False),
        (-15220.0, -9805.0, 1.10, False, False),
        (-15232.0, -9798.0, 1.04, False, False),
        # Double-side tall winter platanus colonnade along Guangchang S 2nd Rd North (`F04-AB-F`!)
        (-15166.0, -9786.0, 1.22, True, False),
        (-15156.0, -9768.0, 1.14, True, False),
        (-15145.0, -9748.0, 1.18, False, False),
        (-15134.0, -9728.0, 1.08, False, False),
        (-15182.0, -9792.0, 1.20, True, False),
        (-15172.0, -9774.0, 1.12, True, False),
        (-15161.0, -9754.0, 1.16, False, False),
        (-15150.0, -9734.0, 1.06, False, False),
        # Second-row campus forecourt trees behind perimeter fences (`Route_01` & `F04-AB` depth!)
        (-15080.0, -9821.0, 0.96, False, False),
        (-15052.0, -9826.5, 1.04, False, False),
        (-15124.0, -9875.0, 1.02, False, False),
        (-15060.0, -9888.0, 0.94, False, False),
    )
    for idx, (wx_t, wy_t, sc, fine, use_lime) in enumerate(close_trees):
        lx_t, ly_t = w2l(wx_t, wy_t)
        yaw_t = (idx % 7) * 0.45
        winter_street_tree(root.child((lx_t, ly_t, 0.16), yaw_t), Random(27810 + idx), bark, twig, scale=sc, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime if use_lime else None)

    # 4. Unified `14 m` Rhythm Double-Side Street Trees along `X = -15120 .. -15008` (varied natural scale `0.90 .. 1.08`,
    #    clamped `<= 0.90` near `X = -15008` so all twig tips stay strictly `<= -15002.2 <= -15000.0`!)
    scale_ring = (0.94, 1.06, 0.98, 1.08, 0.92)
    for idx_e, wx_tp in enumerate(range(-15120, -15004, 14)):
        xf = float(wx_tp)
        yc = interp_abp_wh_y(xf)
        sc_n = 0.90 if xf >= -15022.0 else scale_ring[idx_e % len(scale_ring)]
        sc_s = 0.90 if xf >= -15022.0 else scale_ring[(idx_e + 2) % len(scale_ring)]
        if not (-15103.0 <= xf <= -15089.0):
            lx_n, ly_n = w2l(xf, yc + 8.15)
            winter_street_tree(root.child((lx_n, ly_n, 0.16), idx_e * 0.6), Random(28400 + idx_e), bark, twig, scale=sc_n, fine_branches=(xf <= -15050.0), trunk_sides=12, lime=lime)
        if not (-15082.0 <= xf <= -15068.0):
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
    gc_nb_yaw = math.radians(62.0)
    gc_sb_yaw = math.radians(62.0 - 180.0)
    seam_eb_yaw = math.radians(-10.98)
    seam_wb_yaw = math.radians(180.0 - 10.98)

    # 1. Active E-Bike Riders (`S18_facade` foreground rider + `F04-AB-F` Guangchang S 2nd Rd rider + `Route_01` rider)
    ex_l, ey_l = w2l(-15149.2, -9836.2)
    cycle(root.child((ex_l, ey_l, 0.0), math.radians(162.0)), m, m["charcoal_car"], electric=True, rider=m["blue"], summer=False)
    gx_b, gy_b = w2l(-15165.6, -9789.5)
    cycle(root.child((gx_b, gy_b, 0.0), gc_sb_yaw), m, m["ink"], electric=True, rider=m["ink"], summer=False, basket=True)
    cx_e, cy_e = w2l(-15108.0, interp_abp_wh_y(-15108.0) - 5.5)
    cycle(root.child((cx_e, cy_e, 0.0), seam_eb_yaw), m, m["red"], electric=True, rider=m["ink"], summer=False)

    # 2. Moving Traffic, Curbside Temporary Parking (`路侧临停`, `F04-AB-F` & `F04-AB-R`!) & Campus Forecourt Parking (`>= 32 m` clear of X=-15000!)
    for wx_c, wy_c, cz, cyaw, col, tall, cab in (
        # SE Waihuan curb temporary drop-off Beijing taxi + white sedan (`F04-AB-R` foreground-left!)
        (-15144.2, -9838.6, 0.0, seam_eb_yaw + 0.08, "navy_bus", False, True),
        (-15137.8, -9839.8, 0.0, seam_eb_yaw, "pearl", False, False),
        # Moving WNW Waihuan & Guangchang S 2nd Rd traffic
        (-15206.0, -9808.5, 0.0, eb_ave_yaw, "charcoal_car", False, False),
        (-15236.0, -9793.5, 0.0, wb_ave_yaw, "navy_bus", False, True),
        (-15278.0, -9769.0, 0.0, eb_ave_yaw, "pearl", False, False),
        (-15316.0, -9750.0, 0.0, wb_ave_yaw, "charcoal_car", True, False),
        (-15182.5, -9843.5, 0.0, gc_nb_yaw, "charcoal_car", False, False),
        (-15196.0, -9854.0, 0.0, gc_nb_yaw, "charcoal_car", True, False),
        (-15210.5, -9862.5, 0.0, gc_nb_yaw, "pearl", True, False),
        # Guangchang S 2nd Rd North dual-curb parallel temporary parked cars (`F04-AB-F` left & right!)
        (-15164.8, -9772.2, 0.0, gc_nb_yaw, "red", False, False),
        (-15161.6, -9766.2, 0.0, gc_nb_yaw, "pearl", True, False),
        (-15158.2, -9759.8, 0.0, gc_nb_yaw, "silver_warm", False, False),
        (-15154.6, -9753.0, 0.0, gc_nb_yaw, "charcoal_car", False, False),
        (-15175.4, -9782.4, 0.0, gc_sb_yaw, "silver_warm", False, False),
        (-15171.8, -9775.8, 0.0, gc_sb_yaw, "charcoal_car", False, False),
        (-15168.0, -9768.8, 0.0, gc_sb_yaw, "pearl", False, False),
        # Campus forecourt visitor parked cars (`F04-AB-R` right & `Route_01` forecourts!)
        (-15152.5, -9802.2, 0.15, eb_ave_yaw + 0.4, "silver_warm", False, False),
        (-15146.5, -9805.0, 0.15, eb_ave_yaw + 0.4, "pearl", False, False),
        (-15068.0, -9823.2, 0.14, seam_eb_yaw + math.pi * 0.5, "charcoal_car", False, False),
        (-15062.0, -9824.4, 0.14, seam_eb_yaw + math.pi * 0.5, "pearl", False, False),
        (-15116.0, -9877.8, 0.14, seam_eb_yaw - math.pi * 0.5, "silver_warm", True, False),
        (-15044.0, -9890.5, 0.14, seam_eb_yaw - math.pi * 0.5, "pearl", False, False),
        # Eastbound & Westbound traffic ahead in `Route_01` (`>= 34 m` clear of X=-15000 seam!)
        (-15098.0, interp_abp_wh_y(-15098.0) - 2.3, 0.0, seam_eb_yaw, "pearl", False, False),
        (-15064.0, interp_abp_wh_y(-15064.0) + 2.3, 0.0, seam_wb_yaw, "charcoal_car", True, False),
        (-15034.0, interp_abp_wh_y(-15034.0) - 2.3, 0.0, seam_eb_yaw, "silver_warm", False, False),
    ):
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, cz), cyaw), m, m[col], tall=tall, taxi_gold=(m["sun"] if cab else None))

    # 3. Parked Electric Scooters (`电动踏板车`) & Shared Bikes on SE/NE Plazas & Campus Gates (`F04-AB-R` foreground-right & `F04-AB-F`!)
    # SE corner plaza parked white & charcoal electric scooters behind the granite bollards (`F04-AB-R` right!):
    for ks, (sx_w, sy_w, syaw, scol) in enumerate((
        (-15152.2, -9846.8, -0.85, "pearl"),
        (-15150.6, -9846.2, -0.95, "charcoal_car"),
        (-15149.0, -9845.5, -0.78, "pearl"),
        (-15147.5, -9844.9, -0.90, "blue"),
    )):
        lx_s, ly_s = w2l(sx_w, sy_w)
        cycle(root.child((lx_s, ly_s, 0.15), syaw), m, m[scol], electric=True, rider=None, basket=True)
    # NE corner plaza & campus gate parked e-bikes / shared bikes (`F04-AB-F` right!):
    for kb in range(6):
        bx_k, by_k = w2l(-15161.2 + kb * 1.12, -9805.0 - kb * 0.44)
        cycle(root.child((bx_k, by_k, 0.15), 0.35 + 0.06 * ((kb % 3) - 1)), m, m["pearl" if kb % 2 == 0 else ("sun" if kb < 4 else "blue")], electric=(kb < 4), rider=None, basket=True)
    for gx_e, gy_e, ecol in (
        (-15104.2, interp_abp_wh_y(-15104.2) + 10.6, "pearl"),
        (-15105.4, interp_abp_wh_y(-15105.4) + 10.6, "charcoal_car"),
        (-15083.5, interp_abp_wh_y(-15083.5) - 10.6, "blue"),
    ):
        lx_g, ly_g = w2l(gx_e, gy_e)
        cycle(root.child((lx_g, ly_g, 0.14), -0.20), m, m[ecol], electric=True, rider=None, basket=True)

    # 4. Pedestrians including zebra-crosswalk walkers & taxi drop-off passenger (`F04-AB-F` & `F04-AB-R`!)
    for pidx, (wx_p, wy_p, pz, pyaw, coat, tr) in enumerate((
        (-15145.6, -9837.2, 0.0, seam_wb_yaw, "clay", "ink"),
        (-15196.2, -9821.0, 0.0, gc_nb_yaw, "ink", "ink"),
        (-15172.5, -9812.2, 0.0, eb_ave_yaw, "navy_bus", "ink"),
        (-15176.0, -9805.5, 0.15, eb_ave_yaw, "charcoal_car", "denim"),
        (-15175.0, -9806.2, 0.15, eb_ave_yaw, "ink", "ink"),
        (-15155.0, -9820.2, 0.15, math.radians(168.0), "clay", "ink"),
        (-15086.0, interp_abp_wh_y(-15086.0) - 8.8, 0.15, seam_eb_yaw, "ink", "denim"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, pz), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
