"""Cantilevered signal gantries, conical courtyard topiary tree, winter tree avenues & traffic for F04 `fengtai-abp`."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import w2l


def _signal_gantry(root, steel_mat, red_emit, green_emit, wx: float, wy: float, yaw_rad: float, arm_len: float = 8.4):
    """Dark-grey cantilevered octagonal traffic signal pole & 3-aspect signal heads (`S18_facade` left foreground!)."""
    lx, ly = w2l(wx, wy)
    g = root.child((lx, ly, 0.15), yaw_rad)
    g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.45), 0.16, steel_mat, 8, r2=0.125)
    # Horizontal cantilever arm extending +Y across oncoming approach lanes
    g.beam((0.0, 0.0, 6.18), (0.0, arm_len, 6.32), 0.16, 0.18, steel_mat)
    # Vertical 3-aspect signal box at tip of cantilever + pedestrian/secondary box on mast
    g.box((-0.14, arm_len - 0.35, 6.18), (0.28, 0.44, 1.26), steel_mat)
    g.cylinder((-0.29, arm_len - 0.35, 6.52), (-0.32, arm_len - 0.35, 6.52), 0.11, red_emit, 10)
    g.cylinder((-0.29, arm_len - 0.35, 5.84), (-0.32, arm_len - 0.35, 5.84), 0.11, green_emit, 10)
    g.box((-0.16, 0.15, 3.65), (0.26, 0.34, 1.15), steel_mat)


def _white_street_lamp(root, white_pole, lamp_emit, wx: float, wy: float, yaw_rad: float):
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.15), yaw_rad)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.4), 0.11, white_pole, 10, r2=0.065)
    p.beam((0.0, 0.0, 9.1), (0.0, 1.75, 9.65), 0.05, 0.05, white_pole)
    p.box((0.0, 1.85, 9.62), (0.24, 0.46, 0.06), lamp_emit)


def build_env(ir, root) -> None:
    dark_steel = ir.mat("ABP_E_SignalSteel", "#33383e", kind="metal", rough=0.44, metal=0.52)
    white_pole = ir.mat("ABP_E_WhiteLamp", "#e8eae6", kind="paint", rough=0.32, metal=0.18)
    red_emit = ir.mat("ABP_E_SignalRed", "#d93228", rough=0.30, emit=0.65)
    green_emit = ir.mat("ABP_E_SignalGreen", "#2ca65a", rough=0.30, emit=0.55)
    lamp_emit = ir.mat("ABP_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    bark = ir.mat("ABP_E_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("ABP_E_Twig", "#706557", rough=0.84)
    lime = ir.mat("ABP_E_Lime", "#e4e2da", rough=0.82)
    pine_mats = (
        ir.mat("ABP_E_Pine0", "#1e3322", kind="leaf", rough=0.82),
        ir.mat("ABP_E_Pine1", "#28442d", kind="leaf", rough=0.79),
        ir.mat("ABP_E_Pine2", "#34563a", kind="leaf", rough=0.76),
    )

    # 1. Foreground Left Cantilevered Signal Gantry (`(-15147.8, -9838.8)`) + Companion Signal Posts (`S18_facade` key anchor!)
    # `yaw = +0.20 rad` makes local +Y point NNE across the westbound stop line (`-X` faces East toward camera!)
    _signal_gantry(root, dark_steel, red_emit, green_emit, -15147.8, -9838.8, yaw_rad=0.20, arm_len=7.8)
    # Secondary dark signal pole right beside it (`(-15150.2, -9840.2)`) & far intersection signal poles!
    _signal_gantry(root, dark_steel, red_emit, green_emit, -15151.6, -9840.8, yaw_rad=0.20, arm_len=5.6)
    _signal_gantry(root, dark_steel, red_emit, green_emit, -15198.5, -9824.2, yaw_rad=math.pi + 0.35, arm_len=6.2)
    _signal_gantry(root, dark_steel, red_emit, green_emit, -15172.0, -9805.5, yaw_rad=-1.25, arm_len=6.0)

    # White single-arm streetlamps along Waihuan West Rd & Guangchang S 2nd Rd (`S18_facade` right & center!)
    for wx_l, wy_l, lyaw in (
        (-15155.2, -9819.5, -math.pi + 0.22),
        (-15112.0, -9831.5, -math.pi + 0.20),
        (-15068.0, -9840.5, -math.pi + 0.20),
        (-15210.0, -9806.0, -math.pi + 0.45),
        (-15248.0, -9784.0, -math.pi + 0.48),
    ):
        _white_street_lamp(root, white_pole, lamp_emit, wx_l, wy_l, lyaw)

    # 2. Conical Evergreen Courtyard Landmark Tree atop the Green Gift-Box Pedestal (`(-15182.5, -9805.2, Z = 0.95 m)`, `S18_facade`!)
    tx_c, ty_c = w2l(-15182.5, -9805.2)
    evergreen_cypress(root.child((tx_c, ty_c, 0.95)), Random(26801), bark, pine_mats, height=7.6, radius=2.05)

    # 3. Winter Deciduous Street-Tree Rows framing the ABP Campus Intersection & Boulevards (`S18_facade` bare winter crowns!)
    close_trees = (
        (-15141.5, -9841.5, 1.15, True),   # Left-foreground canopy overhanging top-left of `S18_facade`!
        (-15160.5, -9846.0, 1.08, True),
        (-15144.0, -9819.2, 1.05, True),   # Right-foreground winter trees in front of white/wood hoarding!
        (-15152.5, -9817.0, 1.08, True),
        (-15162.5, -9813.5, 1.18, True),   # Tall multi-branch winter tree framing the 7-story twin villa!
        (-15176.0, -9800.5, 1.22, True),
        (-15195.5, -9834.0, 1.06, False),
        (-15208.0, -9812.0, 1.12, True),   # Center-left winter tree grove in front of 9-story tower!
        (-15218.0, -9806.5, 1.10, False),
        (-15230.0, -9799.5, 1.05, False),
    )
    for idx, (wx_t, wy_t, sc, fine) in enumerate(close_trees):
        lx_t, ly_t = w2l(wx_t, wy_t)
        winter_street_tree(
            root.child((lx_t, ly_t, 0.15)),
            Random(26810 + idx),
            bark,
            twig,
            scale=sc,
            fine_branches=fine,
            trunk_sides=14 if fine else 9,
            lime=lime if idx in (2, 3, 4) else None,
        )

    # Receding winter tree rows east to X=-15005 & west along Waihuan West Rd
    for idx, k_e in enumerate(range(5)):
        wx_e = -15115.0 + k_e * 24.0
        wy_s = -9848.0 - k_e * 4.7
        wy_n = -9831.0 - k_e * 4.7
        for side_i, wy_u in enumerate((wy_s, wy_n)):
            lx_u, ly_u = w2l(wx_e, wy_u)
            winter_street_tree(root.child((lx_u, ly_u, 0.15)), Random(26850 + idx * 2 + side_i), bark, twig, scale=0.95)
    for idx, k_w in enumerate(range(5)):
        wx_w = -15246.0 - k_w * 24.0
        wy_w = -9786.0 + k_w * 13.5
        lx_w, ly_w = w2l(wx_w, wy_w)
        winter_street_tree(root.child((lx_w, ly_w, 0.15)), Random(26880 + idx), bark, twig, scale=0.98)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="ABP_T_")

    # Yaw directions (`traffic.car / cycle / pedestrian` face local +X):
    wb_ave_yaw = math.radians(180.0 - 29.0)   # Heading ~299 deg WNW beyond intersection (`+151 deg` CCW from +X East)
    eb_ave_yaw = math.radians(-29.0)          # Heading ~119 deg ESE oncoming down Waihuan West Rd
    gc_nb_yaw = math.radians(62.0)            # Heading ~28 deg NNE along Guangchang S 2nd Rd
    gc_sb_yaw = math.radians(-118.0)          # Heading ~208 deg SSW along Guangchang S 2nd Rd

    # 1. Foreground Blue-Jacketed E-Bike Rider entering intersection on left (`(-15149.2, -9836.2)`, exact `S18_facade`!)
    ex_l, ey_l = w2l(-15149.2, -9836.2)
    cycle(root.child((ex_l, ey_l, 0.0), math.radians(162.0)), m, m["charcoal_car"], electric=True, rider=m["blue"], summer=False)

    # 2. Campus Cars, Two-Tone Beijing Taxi on Waihuan West Rd & Parked Roadside Sedans (`S18_facade`!)
    # Oncoming dark sedan & gold-band Beijing taxi down center WNW avenue (`S18_facade` center vista!)
    tx_a, ty_a = w2l(-15206.0, -9808.5)
    car(root.child((tx_a, ty_a, 0.0), eb_ave_yaw), m, m["charcoal_car"], tall=False)
    tx_b, ty_b = w2l(-15236.0, -9793.5)
    car(root.child((tx_b, ty_b, 0.0), wb_ave_yaw), m, m["navy_bus"], taxi_gold=m["sun"])

    # Left-side parked/turning sedans along Guangchang S 2nd Rd SW approach (`S18_facade` left!)
    for wx_c, wy_c, cyaw, col, tall in (
        (-15182.5, -9843.5, gc_nb_yaw, "charcoal_car", False),
        (-15195.0, -9854.0, gc_nb_yaw, "charcoal_car", True),
        (-15210.0, -9862.0, gc_nb_yaw, "pearl", True),
        (-15242.0, -9786.0, eb_ave_yaw, "slate", False),
        (-15085.0, -9843.0, math.radians(-11.0), "pearl", False),
    ):
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=tall)

    # 3. Winter Pedestrians crossing on the far crosswalk & walking along courtyard plazas (`S18_facade`!)
    for pidx, (wx_p, wy_p, pyaw, coat, tr) in enumerate((
        (-15196.2, -9821.0, gc_nb_yaw, "ink", "ink"),
        (-15175.0, -9808.5, eb_ave_yaw, "charcoal_car", "denim"),
        (-15152.0, -9818.2, math.radians(168.0), "clay", "ink"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, 0.0 if pidx == 0 else 0.15), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
