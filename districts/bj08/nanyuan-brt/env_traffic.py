"""BJ08 F01 `nanyuan-brt` trees, avenue lampposts with BD_004 red lanterns & seam-safe traffic to Y=-10000."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import CX_EAST_MAIN, CX_EAST_SERVICE, CX_WEST_MAIN, CX_WEST_SERVICE, interp_cx, w2l


def _twin_arm_avenue_lamp(root, pole_mat, trim_mat, emit_mat, lantern_mat, wx: float, wy: float, z0: float = 0.15):
    """Tall slender white twin-arm avenue lamppost with festive paired red lanterns (`BD_004 F01-BR-R`!)."""
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, z0), 0.038)
    p.box((0.0, 0.0, 0.04), (0.34, 0.34, 0.08), trim_mat)
    p.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 10.6), 0.125, pole_mat, 10, r2=0.068)
    for side in (-1.0, 1.0):
        p0 = (0.0, 0.0, 9.95)
        p1 = (side * 0.95, 0.0, 10.65)
        p2 = (side * 2.15, 0.0, 11.05)
        p.cylinder(p0, p1, 0.038, pole_mat, 8, r2=0.032)
        p.cylinder(p1, p2, 0.032, pole_mat, 8, r2=0.026)
        p.box((side * 2.28, 0.0, 11.06), (0.44, 0.18, 0.07), trim_mat)
        p.box((side * 2.28, 0.0, 11.01), (0.38, 0.14, 0.024), emit_mat)
        p.cylinder((side * 0.42, 0.0, 5.75), (side * 0.42, 0.0, 6.18), 0.16, lantern_mat, 8)


def build_env(ir, root) -> None:
    pole_white = ir.mat("NYB_E_PoleWhite", "#e8ebe6", kind="paint", rough=0.32, metal=0.20)
    dark_trim = ir.mat("NYB_E_DarkTrim", "#2b3036", kind="metal", rough=0.44, metal=0.48)
    lamp_emit = ir.mat("NYB_E_LampEmit", "#f7efd8", rough=0.25, emit=0.72)
    lantern_red = ir.mat("NYB_E_LanternRed", "#c92a22", kind="paint", rough=0.38, emit=0.20)
    bark = ir.mat("NYB_E_Bark", "#5b5247", rough=0.88)
    twig = ir.mat("NYB_E_Twig", "#6f6456", rough=0.84)
    lime = ir.mat("NYB_E_Lime", "#e4e2da", rough=0.82)
    hedge_mats = (
        ir.mat("NYB_E_Hedge0", "#3a422b", kind="leaf", rough=0.85),
        ir.mat("NYB_E_Hedge1", "#485034", kind="leaf", rough=0.82),
        ir.mat("NYB_E_Hedge2", "#585e3e", kind="leaf", rough=0.79),
    )
    pine_mats = (
        ir.mat("NYB_E_Pine0", "#223426", kind="leaf", rough=0.82),
        ir.mat("NYB_E_Pine1", "#2e4431", kind="leaf", rough=0.79),
        ir.mat("NYB_E_Pine2", "#3a543b", kind="leaf", rough=0.76),
    )

    # 1. Twin-arm white avenue lampposts extending continuously from Y=-10975 all the way to Y=-10016!
    lamp_ys = (
        -10975.0, -10935.0, -10880.0, -10820.0, -10760.0, -10561.5, -10512.0,
        -10468.0, -10422.0, -10376.0, -10324.0, -10270.0, -10220.0, -10170.0,
        -10122.0, -10068.0, -10018.0,
    )
    for wy_l in lamp_ys:
        wx_e = interp_cx(CX_EAST_MAIN, wy_l) + 5.95
        _twin_arm_avenue_lamp(root, pole_white, dark_trim, lamp_emit, lantern_red, wx_e, wy_l, z0=0.15)
        wx_w = interp_cx(CX_WEST_MAIN, wy_l) - 6.35
        _twin_arm_avenue_lamp(root, pole_white, dark_trim, lamp_emit, lantern_red, wx_w, wy_l, z0=0.15)

    # 2. Clipped winter hedge belts along east divider & northern extension dividers
    hx0, hy0 = w2l(interp_cx(CX_EAST_MAIN, -10560.0) + 5.95, -10560.0)
    root.box((hx0 - 0.35, hy0 + 12.2, 0.52), (0.85, 24.4, 0.72), hedge_mats[0], local_yaw=0.038)
    hedge_fringe(root.child((hx0, hy0, 0.17), math.pi * 0.5 + 0.038), Random(26101), twig, hedge_mats, 24.0, 0.85, 0.72)

    for wy_h0, wy_h1 in ((-10524.0, -10500.0), (-10196.0, -10104.0), (-10072.0, -10052.0), (-10037.0, -10006.0)):
        ym = 0.5 * (wy_h0 + wy_h1)
        span = wy_h1 - wy_h0
        ex_h, ey_h = w2l(interp_cx(CX_EAST_MAIN, ym) + 5.92, ym)
        root.box((ex_h, ey_h, 0.46), (0.68, span, 0.62), hedge_mats[1], local_yaw=0.038)
        wx_h, wy_h = w2l(interp_cx(CX_WEST_MAIN, ym) + 6.55, ym)
        root.box((wx_h, wy_h, 0.46), (1.35, span, 0.62), hedge_mats[0], local_yaw=0.038)

    # 3. Continuous winter street trees along BOTH South (`-10980..-10750`) and North (`-10644..-10012`) sidewalks & dividers!
    #    Strictly outside carriageways & >= 6 m from Y=-10000 / Y=-11000 so canopies stay inside tile bounds!
    branch_ys = (-10909.0, -10730.0, -10530.5, -10494.0, -10360.0, -10205.0, -10045.0)
    tree_ys = [*range(-10982, -10746, 20), *range(-10644, -10010, 16)]
    for idx, wy_t in enumerate(tree_ys):
        wy_f = float(wy_t)
        if any(abs(wy_f - by) < 6.5 for by in branch_ys):
            continue
        fine = (-10605.0 <= wy_f <= -10505.0) or (-10135.0 <= wy_f <= -10025.0)
        ex, ey = w2l(interp_cx(CX_EAST_SERVICE, wy_f) + 4.1, wy_f)
        winter_street_tree(
            root.child((ex, ey, 0.15)),
            Random(26200 + idx),
            bark,
            twig,
            scale=0.92,
            fine_branches=fine,
            trunk_sides=14 if fine else 9,
            lime=lime if fine else None,
        )
        if wy_f + 4.0 <= -10010.0 and not (-10187.0 <= wy_f + 4.0 <= -10162.0):
            wx_d, wy_d = w2l(interp_cx(CX_WEST_MAIN, wy_f + 4.0) - 6.65, wy_f + 4.0)
            winter_street_tree(root.child((wx_d, wy_d, 0.15)), Random(26300 + idx), bark, twig, scale=0.98, lime=lime if fine else None)

    for idx, (px, py) in enumerate(((-5212.0, -10582.0), (-5213.5, -10556.0), (-5218.0, -10474.0), (-5235.0, -10085.0))):
        lx_p, ly_p = w2l(px, py)
        evergreen_cypress(root.child((lx_p, ly_p, 0.15)), Random(26400 + idx), bark, pine_mats, height=7.2, radius=1.5)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="NYB_T_")
    brt_blue = ir.mat("NYB_T_BrtBlue", "#1a5fb4", kind="paint", rough=0.26, metal=0.20)

    nb_yaw = math.pi * 0.5 + 0.039
    sb_yaw = -math.pi * 0.5 + 0.039

    # Keep >= 18 m clear of Y=-11000 & Y=-10000 seam diagnostic zones, and keep `Route_01` eye (-5179.7, -10120) clear!
    fleet_nb = (
        (-5164.6, -10575.6, "pearl", True),
        (-5161.5, -10556.5, "bone", False),
        (-5164.9, -10545.5, "charcoal_car", False),
        (-5161.7, -10536.8, "pearl", True),
        (-5158.3, -10549.5, "silver_warm", False),
        (-5165.4, -10486.0, "pearl", False),
        (-5168.0, -10442.0, "charcoal_car", True),
        (interp_cx(CX_EAST_MAIN, -10088.0) + 3.65, -10088.0, "pearl", False),     # Right lane ahead in `Route_01`
        (interp_cx(CX_EAST_MAIN, -10056.0) - 3.65, -10056.0, "silver_warm", True), # Left lane ahead in `Route_01`
        (interp_cx(CX_EAST_SERVICE, -10068.0) - 1.2, -10068.0, "bone", False),    # East aux lane in `Route_01`
    )
    for wx, wy, col, is_tall in fleet_nb:
        lx, ly = w2l(wx, wy)
        car(root.child((lx, ly, 0.0), nb_yaw), m, m[col], tall=is_tall)

    bx_l, by_l = w2l(-5180.2, -10566.0)
    bus(root.child((bx_l, by_l, 0.0), sb_yaw), m, brt_blue, m["pearl"], brt_blue, length=11.8)
    # Distant northbound BRT trolleybus visible in `Route_01` inside central BRT busway!
    bx_n, by_n = w2l(interp_cx(CX_EAST_MAIN, -10048.0) - 9.2, -10048.0)
    bus(root.child((bx_n, by_n, 0.0), nb_yaw), m, brt_blue, m["pearl"], brt_blue, length=11.8)

    for wx_s, wy_s, col in (
        (-5190.2, -10562.0, "pearl"),
        (-5194.2, -10522.0, "slate"),
        (-5198.5, -10455.0, "pearl"),
        (interp_cx(CX_WEST_MAIN, -10072.0) + 3.6, -10072.0, "pearl"),
        (interp_cx(CX_WEST_MAIN, -10035.0) - 3.6, -10035.0, "charcoal_car"),
    ):
        lx_s, ly_s = w2l(wx_s, wy_s)
        car(root.child((lx_s, ly_s, 0.0), sb_yaw), m, m[col], tall=False)

    for wx_c, wy_c, col in (
        (-5152.2, -10561.5, "ink"),
        (-5148.6, -10565.0, "clay"),
        (interp_cx(CX_EAST_SERVICE, -10086.0) + 1.4, -10086.0, "ink"),
    ):
        lx_c, ly_c = w2l(wx_c, wy_c)
        cycle(root.child((lx_c, ly_c, 0.0), nb_yaw), m, m["pearl"], electric=True, rider=m[col], summer=False)

    for kb in range(6):
        lx_k, ly_k = w2l(-5146.2, -10574.0 - kb * 1.4)
        cycle(root.child((lx_k, ly_k, 0.15), math.pi * 0.5), m, m["sun" if kb % 2 == 0 else "red"], electric=False, rider=None, basket=True)

    peds = (
        (-5173.4, -10574.5, 0.36, 0.0, "ink", "denim", 0),
        (-5174.2, -10541.5, 0.22, nb_yaw, "clay", "ink", 1),
        (-5144.8, -10568.5, 0.15, nb_yaw, "navy_bus", "denim", 2),
        (-5145.6, -10556.0, 0.15, sb_yaw, "sage", "ink", 3),
        (interp_cx(CX_EAST_SERVICE, -10082.0) + 5.2, -10082.0, 0.15, nb_yaw, "ink", "denim", 4),
    )
    for wx_p, wy_p, pz, pyaw, c_coat, c_tr, p_idx in peds:
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, pz), pyaw), m, m[c_coat], m[c_tr], index=p_idx, winter=True)
