"""BJ07 extended winter street trees, twin-arm avenue lampposts, trolleybuses & grounded traffic (`nanyuan-brt`)."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import CX_EAST_MAIN, CX_EAST_SERVICE, CX_WEST_MAIN, CX_WEST_SERVICE, interp_cx, w2l


def _twin_arm_avenue_lamp(root, pole_mat, trim_mat, emit_mat, wx: float, wy: float, z0: float = 0.15):
    """Tall slender white twin-arm avenue lamppost (`S16_axis` prominent right divider lamp!)."""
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


def build_env(ir, root) -> None:
    pole_white = ir.mat("NYB_E_PoleWhite", "#e8ebe6", kind="paint", rough=0.32, metal=0.20)
    dark_trim = ir.mat("NYB_E_DarkTrim", "#2b3036", kind="metal", rough=0.44, metal=0.48)
    lamp_emit = ir.mat("NYB_E_LampEmit", "#f7efd8", rough=0.25, emit=0.72)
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

    # 1. Twin-arm white avenue lampposts extending continuously north into the far street-wall corridor (`Y = -10220`)
    for wy_l in (-10975.0, -10935.0, -10880.0, -10820.0, -10760.0, -10561.5, -10512.0, -10468.0, -10422.0, -10376.0, -10324.0, -10270.0):
        wx_e = interp_cx(CX_EAST_MAIN, wy_l) + 5.95
        _twin_arm_avenue_lamp(root, pole_white, dark_trim, lamp_emit, wx_e, wy_l, z0=0.15)
        wx_w = interp_cx(CX_WEST_MAIN, wy_l) - 6.35
        _twin_arm_avenue_lamp(root, pole_white, dark_trim, lamp_emit, wx_w, wy_l, z0=0.15)

    # 2. Clipped winter hedge belt on east divider north of Y=-10561 (pausing cleanly across Y=-10530.5 crosswalk!)
    hx0, hy0 = w2l(interp_cx(CX_EAST_MAIN, -10560.0) + 5.95, -10560.0)
    root.box((hx0 - 0.35, hy0 + 12.2, 0.52), (0.85, 24.4, 0.72), hedge_mats[0], local_yaw=0.038)
    hedge_fringe(root.child((hx0, hy0, 0.17), math.pi * 0.5 + 0.038), Random(26101), twig, hedge_mats, 24.0, 0.85, 0.72)

    hx1, hy1 = w2l(interp_cx(CX_EAST_MAIN, -10524.0) + 5.95, -10524.0)
    root.box((hx1 - 0.45, hy1 + 12.0, 0.52), (0.85, 24.0, 0.72), hedge_mats[1], local_yaw=0.038)

    # 3. Winter deciduous street trees along East & West sidewalks and West divider extending north to Y=-10230
    for idx, wy_t in enumerate(range(-10644, -10230, 18)):
        wy_f = float(wy_t)
        if abs(wy_f - (-10530.5)) < 5.0 or abs(wy_f - (-10494.0)) < 6.0 or abs(wy_f - (-10360.0)) < 6.0:
            continue
        fine = -10605.0 <= wy_f <= -10505.0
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
        wx_d, wy_d = w2l(interp_cx(CX_WEST_MAIN, wy_f) - 6.4, wy_f + 5.0)
        winter_street_tree(root.child((wx_d, wy_d, 0.15)), Random(26300 + idx), bark, twig, scale=1.02, lime=lime if fine else None)

    for idx, (px, py) in enumerate(((-5212.0, -10582.0), (-5213.5, -10556.0), (-5218.0, -10474.0))):
        lx_p, ly_p = w2l(px, py)
        evergreen_cypress(root.child((lx_p, ly_p, 0.15)), Random(26400 + idx), bark, pine_mats, height=7.4, radius=1.5)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="NYB_T_")
    brt_blue = ir.mat("NYB_T_BrtBlue", "#1a5fb4", kind="paint", rough=0.26, metal=0.20)

    nb_yaw = math.pi * 0.5 + 0.039
    sb_yaw = -math.pi * 0.5 + 0.039

    # 1. Foreground white MPV ~11.8 m ahead in camera lane (`S16_axis` center!) + cars pausing before Y=-10530.5 crosswalk & beyond bridge!
    fleet_nb = (
        (-5164.6, -10575.6, "pearl", True),
        (-5161.5, -10556.5, "bone", False),
        (-5164.9, -10545.5, "charcoal_car", False),
        (-5161.7, -10536.8, "pearl", True),          # Stopped cleanly before Y=-10530.5 crosswalk stop line!
        (-5158.3, -10549.5, "silver_warm", False),
        (-5165.4, -10486.0, "pearl", False),         # Distant northbound traffic under/past the overpass!
        (-5168.0, -10442.0, "charcoal_car", True),
    )
    for wx, wy, col, is_tall in fleet_nb:
        lx, ly = w2l(wx, wy)
        car(root.child((lx, ly, 0.0), nb_yaw), m, m[col], tall=is_tall)

    # 2. Blue-and-white Beijing BRT1 trolleybus berthed at the BRT island + distant NB BRT trolleybus & SB traffic
    bx_l, by_l = w2l(-5180.2, -10566.0)
    bus(root.child((bx_l, by_l, 0.0), sb_yaw), m, brt_blue, m["pearl"], brt_blue, length=11.8)
    for wx_s, wy_s, col in ((-5190.2, -10562.0, "pearl"), (-5194.2, -10522.0, "slate"), (-5198.5, -10455.0, "pearl")):
        lx_s, ly_s = w2l(wx_s, wy_s)
        car(root.child((lx_s, ly_s, 0.0), sb_yaw), m, m[col], tall=False)

    # 3. Cyclists / e-bikes on the east service road & parked shared bikes near overpass ramp
    for wx_c, wy_c, col in ((-5152.2, -10561.5, "ink"), (-5148.6, -10565.0, "clay")):
        lx_c, ly_c = w2l(wx_c, wy_c)
        cycle(root.child((lx_c, ly_c, 0.0), nb_yaw), m, m["pearl"], electric=True, rider=m[col], summer=False)
    for kb in range(6):
        lx_k, ly_k = w2l(-5146.2, -10574.0 - kb * 1.4)
        cycle(root.child((lx_k, ly_k, 0.15), math.pi * 0.5), m, m["sun" if kb % 2 == 0 else "red"], electric=False, rider=None, basket=True)

    # 4. Winter pedestrians on BRT island, north transfer landing & east sidewalk
    peds = (
        (-5173.4, -10574.5, 0.36, 0.0, "ink", "denim", 0),
        (-5174.2, -10541.5, 0.22, nb_yaw, "clay", "ink", 1),
        (-5144.8, -10568.5, 0.15, nb_yaw, "navy_bus", "denim", 2),
        (-5145.6, -10556.0, 0.15, sb_yaw, "sage", "ink", 3),
    )
    for wx_p, wy_p, pz, pyaw, c_coat, c_tr, p_idx in peds:
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, pz), pyaw), m, m[c_coat], m[c_tr], index=p_idx, winter=True)
