"""BJ07 F04 `fengtai-abp` — Near-foreground signal gantries, curbside winter tree rows in tree pits & grounded traffic."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import w2l


def _signal_gantry(root, steel_mat, visor_mat, red_emit, amber_emit, green_emit, wx: float, wy: float, yaw_rad: float, arm_len: float = 8.4):
    """Detailed octagonal traffic signal gantry with dual 3-aspect heads, visors, CCTV dome & pedestrian signal box."""
    lx, ly = w2l(wx, wy)
    g = root.child((lx, ly, 0.15), yaw_rad)
    g.cylinder((0.0, 0.0, -0.02), (0.0, 0.0, 0.08), 0.24, visor_mat, 8)
    g.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 6.50), 0.16, steel_mat, 8, r2=0.122)
    g.beam((0.0, 0.0, 6.20), (0.0, arm_len, 6.34), 0.16, 0.18, steel_mat)
    # Primary 3-aspect signal head at cantilever tip + mid-arm lane head + lower pedestrian box
    for hy in (arm_len - 0.35, 0.48 * arm_len):
        g.box((-0.14, hy, 6.18), (0.26, 0.46, 1.32), visor_mat)
        for dz, em in ((0.38, red_emit), (0.0, amber_emit), (-0.38, green_emit)):
            g.cylinder((-0.27, hy, 6.18 + dz), (-0.33, hy, 6.18 + dz), 0.115, em, 10)
    # CCTV monitoring camera pod on arm (`近景杆件细节`)
    g.cylinder((-0.18, 0.72 * arm_len, 6.32), (-0.18, 0.72 * arm_len, 6.02), 0.035, steel_mat, 8)
    g.cylinder((-0.18, 0.72 * arm_len, 6.00), (-0.34, 0.72 * arm_len, 5.95), 0.075, visor_mat, 10)
    g.box((-0.16, 0.14, 3.55), (0.26, 0.34, 1.05), visor_mat)


def _white_street_lamp(root, white_pole, lamp_emit, wx: float, wy: float, yaw_rad: float):
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.15), yaw_rad)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.5), 0.115, white_pole, 10, r2=0.065)
    p.beam((0.0, 0.0, 9.15), (0.0, 1.85, 9.72), 0.05, 0.05, white_pole)
    p.box((0.0, 1.95, 9.69), (0.24, 0.48, 0.06), lamp_emit)


def build_env(ir, root) -> None:
    dark_steel = ir.mat("ABP_E_SignalSteel", "#353b42", kind="metal", rough=0.42, metal=0.52)
    visor_dark = ir.mat("ABP_E_SignalVisor", "#1e2227", kind="metal", rough=0.48, metal=0.35)
    white_pole = ir.mat("ABP_E_WhiteLamp", "#e8eae6", kind="paint", rough=0.32, metal=0.18)
    red_emit = ir.mat("ABP_E_SignalRed", "#df3026", rough=0.30, emit=0.72)
    amber_emit = ir.mat("ABP_E_SignalAmber", "#48381c", rough=0.45, emit=0.06)
    green_emit = ir.mat("ABP_E_SignalGreen", "#264e36", rough=0.45, emit=0.08)
    lamp_emit = ir.mat("ABP_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    bark = ir.mat("ABP_E_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("ABP_E_Twig", "#706557", rough=0.84)
    lime = ir.mat("ABP_E_Lime", "#e4e2da", rough=0.82)
    pine_mats = (
        ir.mat("ABP_E_Pine0", "#1e3322", kind="leaf", rough=0.82),
        ir.mat("ABP_E_Pine1", "#28442d", kind="leaf", rough=0.79),
        ir.mat("ABP_E_Pine2", "#34563a", kind="leaf", rough=0.76),
    )

    # 1. Foreground Left Cantilevered Signal Gantries + Midground & Deep Avenue Signal Gantries (`S18_facade`!)
    _signal_gantry(root, dark_steel, visor_dark, red_emit, amber_emit, green_emit, -15148.2, -9840.8, yaw_rad=0.20, arm_len=8.2)
    _signal_gantry(root, dark_steel, visor_dark, red_emit, amber_emit, green_emit, -15152.2, -9842.8, yaw_rad=0.20, arm_len=5.8)
    _signal_gantry(root, dark_steel, visor_dark, red_emit, amber_emit, green_emit, -15199.0, -9825.2, yaw_rad=math.pi + 0.35, arm_len=6.4)
    _signal_gantry(root, dark_steel, visor_dark, red_emit, amber_emit, green_emit, -15172.0, -9804.0, yaw_rad=-1.25, arm_len=6.0)
    # Deeper Guangchang S 3rd Rd intersection signal gantry (`(-15350, -9732)`, visible down central WNW avenue in `S18_facade`!)
    _signal_gantry(root, dark_steel, visor_dark, red_emit, amber_emit, green_emit, -15346.0, -9726.5, yaw_rad=0.52, arm_len=7.2)

    for wx_l, wy_l, lyaw in (
        (-15154.6, -9822.2, -math.pi + 0.22),
        (-15112.0, -9831.5, -math.pi + 0.20),
        (-15068.0, -9840.5, -math.pi + 0.20),
        (-15212.0, -9805.0, -math.pi + 0.45),
        (-15254.0, -9781.0, -math.pi + 0.50),
        (-15298.0, -9756.0, -math.pi + 0.50),
    ):
        _white_street_lamp(root, white_pole, lamp_emit, wx_l, wy_l, lyaw)

    # 2. Conical Evergreen Courtyard Landmark Tree atop the Green Gift-Box Pedestal (`(-15183.0, -9804.8, Z = 0.95 m)`)
    tx_c, ty_c = w2l(-15183.0, -9804.8)
    evergreen_cypress(root.child((tx_c, ty_c, 0.95)), Random(27801), bark, pine_mats, height=7.6, radius=2.05)

    # 3. Curbside Winter Street-Tree Rows standing IN FRONT of the right hoarding & framing the deep WNW boulevard (`S18_facade`!)
    close_trees = (
        (-15142.0, -9841.8, 1.16, True, False),  # Left-foreground overhanging tree
        (-15160.5, -9846.0, 1.08, True, False),
        (-15135.5, -9828.2, 1.02, True, True),   # Right-foreground curbside tree IN FRONT of white hoarding (`S18_facade` right!)
        (-15142.0, -9826.9, 1.06, True, True),   # Right-foreground curbside tree IN FRONT of white hoarding!
        (-15156.2, -9823.5, 1.12, True, True),   # Curbside tree in front of wooden screen wall!
        (-15163.0, -9821.2, 1.18, True, True),
        (-15176.5, -9799.5, 1.24, True, False),
        (-15197.0, -9834.5, 1.06, False, False),
        (-15208.5, -9811.5, 1.14, True, False),
        (-15220.0, -9805.0, 1.10, False, False),
        (-15232.0, -9798.0, 1.06, False, False),
    )
    for idx, (wx_t, wy_t, sc, fine, use_lime) in enumerate(close_trees):
        lx_t, ly_t = w2l(wx_t, wy_t)
        winter_street_tree(
            root.child((lx_t, ly_t, 0.16)),
            Random(27810 + idx),
            bark,
            twig,
            scale=sc,
            fine_branches=fine,
            trunk_sides=14 if fine else 9,
            lime=lime if use_lime else None,
        )

    # Receding winter tree rows east to X=-15005, west along Waihuan West Rd (`-15248..-15440`), & south along Guangchang S 2nd Rd!
    for idx, k_e in enumerate(range(5)):
        wx_e = -15115.0 + k_e * 24.0
        for side_i, wy_u in enumerate((-9848.5 - k_e * 4.7, -9830.5 - k_e * 4.7)):
            lx_u, ly_u = w2l(wx_e, wy_u)
            winter_street_tree(root.child((lx_u, ly_u, 0.15)), Random(27850 + idx * 2 + side_i), bark, twig, scale=0.95)
    for idx, k_w in enumerate(range(8)):
        wx_n = -15244.0 - k_w * 24.0
        wy_n = -9787.0 + k_w * 13.6
        lx_n, ly_n = w2l(wx_n, wy_n)
        winter_street_tree(root.child((lx_n, ly_n, 0.15)), Random(27880 + idx * 2), bark, twig, scale=0.98)
        lx_s, ly_s = w2l(wx_n - 8.0, wy_n - 15.5)
        winter_street_tree(root.child((lx_s, ly_s, 0.15)), Random(27881 + idx * 2), bark, twig, scale=0.96)
    for idx, wy_g in enumerate((-9874.0, -9896.0, -9918.0)):
        lx_g, ly_g = w2l(-15214.0, wy_g)
        winter_street_tree(root.child((lx_g, ly_g, 0.15)), Random(27920 + idx), bark, twig, scale=0.96)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="ABP_T_")

    wb_ave_yaw = math.radians(180.0 - 29.0)
    eb_ave_yaw = math.radians(-29.0)
    gc_nb_yaw = math.radians(62.0)

    # 1. Foreground Blue-Jacketed E-Bike Rider on clean Z=0.00 m asphalt (`(-15149.2, -9836.2)`)
    ex_l, ey_l = w2l(-15149.2, -9836.2)
    cycle(root.child((ex_l, ey_l, 0.0), math.radians(162.0)), m, m["charcoal_car"], electric=True, rider=m["blue"], summer=False)

    # 2. Grounded (`Z = 0.00 m`) Avenue Cars, Beijing Gold-Band Taxi & Left Approach Sedans (`S18_facade`!)
    for wx_c, wy_c, cyaw, col, tall, cab in (
        (-15206.0, -9808.5, eb_ave_yaw, "charcoal_car", False, False),
        (-15236.0, -9793.5, wb_ave_yaw, "navy_bus", False, True),
        (-15278.0, -9769.0, eb_ave_yaw, "pearl", False, False),
        (-15316.0, -9750.0, wb_ave_yaw, "charcoal_car", True, False),
        (-15182.5, -9843.5, gc_nb_yaw, "charcoal_car", False, False),
        (-15196.0, -9854.0, gc_nb_yaw, "charcoal_car", True, False),
        (-15210.5, -9862.5, gc_nb_yaw, "pearl", True, False),
        (-15085.0, -9843.0, math.radians(-11.0), "pearl", False, False),
    ):
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=tall, taxi_gold=(m["sun"] if cab else None))

    # 3. Grounded Winter Pedestrians (`Z = 0.0 m` on crosswalk, `Z = 0.15 m` on corner plazas)
    for pidx, (wx_p, wy_p, pz, pyaw, coat, tr) in enumerate((
        (-15196.2, -9821.0, 0.0, gc_nb_yaw, "ink", "ink"),
        (-15176.0, -9807.5, 0.15, eb_ave_yaw, "charcoal_car", "denim"),
        (-15155.0, -9820.2, 0.15, math.radians(168.0), "clay", "ink"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, pz), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
