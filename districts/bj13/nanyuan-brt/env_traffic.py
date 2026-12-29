"""BJ12 F01 `nanyuan-brt` environment & traffic — Zero-warning traffic (`traffic.json` clean) & `F01-TL` railway divider clearances.

Key BJ12 Upgrades (`docs/parallel/BJ12-work.md`, `baseline.json` & `BD_009 F01-TL-F/R`):
  1. Eliminates the `baseline.json` warning `vehicle [-5158.3, -10549.5]: NYB_E_Hedge2` by placing the outer northbound
     silver sedan cleanly inside the outer East Main lane (`interp_cx(CX_EAST_MAIN, -10549.5) + 3.55 = -5159.98`,
     `> 1.6 m` clear of `NYB_E_Hedge2`), while retaining all `17` motor vehicles (`issues = []`, `warnings = []`).
  2. Breaks the Central BRT median hedge, East Main-Service Divider hedge, and West Main-Service Divider tree/shrub row
     cleanly across the full-width `Y ≈ -10360` railway spur (`F01-TL-F/R`), and adds the paired white twin-arm
     red-lantern avenue lamppost at `Y = -10346.5` directly north of the West Divider railway signal post (`F01-TL-R`),
     plus evergreen cypress clusters inside the Central BRT median north/south of the crossing (`F01-TL-F/R`).
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import (
    CX_EAST_MAIN,
    CX_EAST_SERVICE,
    CX_WEST_MAIN,
    CX_WEST_SERVICE,
    F01_BK_GATE_Y0,
    F01_BK_GATE_Y1,
    RAIL_CROSSING_Y,
    W_EAST_SERVICE,
    W_WEST_SERVICE,
    east_div_cx,
    interp_cx,
    rail_wy_at_wx,
    w2l,
    west_div_cx,
)


def _twin_arm_avenue_lamp(root, pole_mat, trim_mat, emit_mat, lantern_mat, wx: float, wy: float, z0: float = 0.15):
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, z0), 0.038)
    p.box((0.0, 0.0, -0.04), (0.32, 0.32, 0.16), trim_mat)
    p.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 10.6), 0.120, pole_mat, 10, r2=0.068)
    for side in (-1.0, 1.0):
        p0 = (0.0, 0.0, 9.95)
        p1 = (side * 0.95, 0.0, 10.65)
        p2 = (side * 2.15, 0.0, 11.05)
        p.cylinder(p0, p1, 0.038, pole_mat, 8, r2=0.032)
        p.cylinder(p1, p2, 0.032, pole_mat, 8, r2=0.026)
        p.box((side * 2.28, 0.0, 11.06), (0.44, 0.18, 0.07), trim_mat)
        p.box((side * 2.28, 0.0, 11.01), (0.38, 0.14, 0.024), emit_mat)
        p.cylinder((side * 0.42, 0.0, 5.75), (side * 0.42, 0.0, 6.18), 0.16, lantern_mat, 8)


def _bus_shelter_and_life(root, dark_trim, shelter_glass, sign_green, cabinet_grey, bin_blue, wx: float, wy: float, yaw_rad: float):
    lx, ly = w2l(wx, wy)
    sh_s = root.child((lx, ly, 0.15), yaw_rad)
    sh_s.box((0.0, 0.0, 2.72), (7.8, 1.45, 0.10), dark_trim)
    sh_s.box((0.0, -0.04, 2.79), (7.6, 1.35, 0.04), shelter_glass)
    for px in (-3.4, -1.1, 1.1, 3.4):
        sh_s.cylinder((px, 0.38, -0.04), (px, 0.38, 2.70), 0.052, dark_trim, 8)
    for bx in (-2.2, 0.0, 2.2):
        sh_s.box((bx, 0.38, 1.38), (1.9, 0.10, 1.65), sign_green)
    sh_s.box((0.0, 0.05, 0.46), (3.4, 0.36, 0.06), dark_trim)
    sh_s.box((4.6, 0.25, 0.52), (0.85, 0.42, 0.96), bin_blue)
    sh_s.box((-5.2, 0.30, 0.72), (0.68, 0.95, 1.35), cabinet_grey)


def _ribbon_hedge(root, cx_fn, half_w: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    n_st = max(2, int(math.ceil((wy1 - wy0) / 18.0)))
    ys = [wy0 + k * (wy1 - wy0) / n_st for k in range(n_st + 1)]
    pts_l = [w2l(cx_fn(y) - half_w, y) for y in ys]
    pts_r = [w2l(cx_fn(y) + half_w, y) for y in reversed(ys)]
    root.prism(pts_l + pts_r, z0, z1, mat, cap_bottom=False, cap_top=True)


def _guyed_utility_pole(root, pole_mat, dark_trim, warn_yellow, wx: float, wy: float, strut_dy: float = -2.2) -> tuple[float, float]:
    ux, uy = w2l(wx, wy)
    root.cylinder((ux, uy, 0.05), (ux, uy, 9.8), 0.125, pole_mat, segments=8, r2=0.085)
    for k_b in range(3):
        zb = 0.85 + k_b * 0.26
        root.cylinder((ux, uy, zb), (ux, uy, zb + 0.13), 0.129, warn_yellow, segments=8)
        root.cylinder((ux, uy, zb + 0.13), (ux, uy, zb + 0.25), 0.128, dark_trim, segments=8)
    root.cylinder((ux - 0.12, uy + strut_dy, 0.14), (ux, uy, 6.2), 0.085, pole_mat, segments=8, r2=0.07)
    root.beam((ux - 0.72, uy, 9.15), (ux + 0.72, uy, 9.15), 0.06, 0.08, dark_trim)
    root.beam((ux - 0.58, uy, 8.55), (ux + 0.58, uy, 8.55), 0.05, 0.07, dark_trim)
    return (ux, uy)


def build_env(ir, root) -> None:
    pole_white = ir.mat("NYB_E_PoleWhite", "#e8ebe6", kind="paint", rough=0.32, metal=0.20)
    dark_trim = ir.mat("NYB_E_DarkTrim", "#2b3036", kind="metal", rough=0.44, metal=0.48)
    wood_pole = ir.mat("NYB_E_UtilPole", "#8b857c", kind="stone", rough=0.80)
    warn_yellow = ir.mat("NYB_E_WarnYellow", "#e2af2c", kind="paint", rough=0.50)
    xfmr_rust = ir.mat("NYB_E_TransformerRust", "#5f4d43", kind="metal", rough=0.60, metal=0.45)
    cabinet_grey = ir.mat("NYB_E_CabinetGrey", "#c6cacd", kind="metal", rough=0.48, metal=0.25)
    shelter_glass = ir.mat("NYB_E_ShelterGlass", "#5d7884", kind="glass", rough=0.12)
    sign_green = ir.mat("NYB_E_SignGreen", "#1f6840", kind="paint", rough=0.40)
    bin_blue = ir.mat("NYB_E_BinBlue", "#225898", kind="paint", rough=0.44)
    curb_pit = ir.mat("NYB_E_TreePitCurb", "#8f8c85", rough=0.76)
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

    wy_rail_wdiv = rail_wy_at_wx(west_div_cx(-10358.0))
    wy_rail_cmed = rail_wy_at_wx(interp_cx(CX_WEST_MAIN, -10358.5) + 6.60)
    wy_rail_ediv = rail_wy_at_wx(east_div_cx(-10360.0))

    # 1. Twin-arm white avenue lampposts centered strictly on `east_div_cx(wy)` & `west_div_cx(wy)`,
    #    including `-10346.5` directly north of the `F01-TL` West Divider railway signal post (`F01-TL-R`)!
    lamp_ys = (
        -10975.0, -10935.0, -10880.0, -10820.0, -10760.0, -10561.5, -10512.0,
        -10468.0, -10420.0, -10376.0, -10346.5, -10312.0, -10270.0, -10220.0,
        -10170.0, -10122.0, -10067.5, -10018.0,
    )
    for wy_l in lamp_ys:
        wx_e = east_div_cx(wy_l)
        _twin_arm_avenue_lamp(root, pole_white, dark_trim, lamp_emit, lantern_red, wx_e, wy_l, z0=0.15)
        wx_w = west_div_cx(wy_l)
        _twin_arm_avenue_lamp(root, pole_white, dark_trim, lamp_emit, lantern_red, wx_w, wy_l, z0=0.15)

    pole_stations = (
        -10574.0, -10485.0, -10432.0, -10382.2, -10338.0,
        -10265.0, -10198.0, -10134.0, -10080.5, -10035.0,
    )
    pole_xy = []
    for wy_up in pole_stations:
        es_out = interp_cx(CX_EAST_SERVICE, wy_up) + 0.5 * W_EAST_SERVICE
        pole_xy.append(_guyed_utility_pole(root, wood_pole, dark_trim, warn_yellow, es_out + 2.85, wy_up, strut_dy=2.1))
    for (x0, y0), (x1, y1) in zip(pole_xy, pole_xy[1:]):
        for dx_c, z_c in ((-0.32, 8.62), (0.28, 8.58), (0.0, 7.95)):
            root.cylinder((x0 + dx_c, y0, z_c), (x1 + dx_c, y1, z_c), 0.022, dark_trim, segments=5, caps=False)

    # West-side roadside concrete utility poles & overhead cables flanking the `F01-TL` railway crossing (`F01-TL-F` far right & `F01-TL-R` far left!)
    west_pole_xy = []
    for wy_wp in (-10426.0, -10378.5, -10336.0, -10292.0):
        ws_out_w = interp_cx(CX_WEST_SERVICE, wy_wp) - 0.5 * W_WEST_SERVICE
        west_pole_xy.append(_guyed_utility_pole(root, wood_pole, dark_trim, warn_yellow, ws_out_w - 3.05, wy_wp, strut_dy=-2.1))
    for (x0, y0), (x1, y1) in zip(west_pole_xy, west_pole_xy[1:]):
        for dx_c, z_c in ((-0.28, 8.58), (0.28, 8.54)):
            root.cylinder((x0 + dx_c, y0, z_c), (x1 + dx_c, y1, z_c), 0.020, dark_trim, segments=5, caps=False)

    es_xf = interp_cx(CX_EAST_SERVICE, -10128.0) + 0.5 * W_EAST_SERVICE + 2.85
    tx0, ty0 = w2l(es_xf, -10129.4)
    tx1, ty1 = w2l(es_xf, -10126.6)
    root.cylinder((tx0, ty0, 0.14), (tx0, ty0, 9.2), 0.12, wood_pole, segments=8, r2=0.085)
    root.cylinder((tx1, ty1, 0.14), (tx1, ty1, 9.2), 0.12, wood_pole, segments=8, r2=0.085)
    root.beam((tx0, ty0, 3.85), (tx1, ty1, 3.85), 0.22, 0.12, dark_trim)
    root.box((0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1), 4.45), (0.76, 1.35, 1.05), xfmr_rust)
    root.box((tx0 - 0.18, ty0, 1.85), (0.34, 0.62, 1.05), cabinet_grey)

    _bus_shelter_and_life(root, dark_trim, shelter_glass, sign_green, cabinet_grey, bin_blue, interp_cx(CX_WEST_SERVICE, -10256.0) - 3.9, -10256.0, math.pi * 0.5 + 0.038)

    # 2. Clipped Winter Hedge Belts with Clean Railway Breaks at `Y ≈ -10360` (`F01-TL` & `F01-JM`)!
    _ribbon_hedge(root, east_div_cx, 0.26, -10560.0, -10536.0, 0.16, 0.76, hedge_mats[0])
    hx0, hy0 = w2l(east_div_cx(-10560.0), -10560.0)
    dx_f = east_div_cx(-10536.0) - east_div_cx(-10560.0)
    hedge_fringe(root.child((hx0, hy0, 0.17), math.atan2(24.0, dx_f)), Random(26101), twig, hedge_mats, math.hypot(dx_f, 24.0), 0.52, 0.70)

    for wy_h0, wy_h1 in (
        (-10524.0, wy_rail_ediv - 4.4),
        (wy_rail_ediv + 4.4, -10213.0),
        (-10196.0, -10105.5),
        (-10064.0, -10006.0),
    ):
        _ribbon_hedge(root, east_div_cx, 0.23, wy_h0, wy_h1, 0.16, 0.68, hedge_mats[1])

    for wy_h0, wy_h1 in (
        (-10484.0, wy_rail_cmed - 6.6),
        (wy_rail_cmed + 6.6, -10213.0),
        (-10196.0, -10105.5),
        (-10064.0, -10006.0),
    ):
        _ribbon_hedge(root, lambda y: interp_cx(CX_WEST_MAIN, y) + 6.60, 0.54, wy_h0, wy_h1, 0.16, 0.76, hedge_mats[0])

    # Multi-stem winter shrub belt inside the West Main-Service Divider north & south of the `F01-TL` railway crossing!
    for wy_wh0, wy_wh1 in ((-10482.0, wy_rail_wdiv - 5.4), (wy_rail_wdiv + 5.4, -10213.0)):
        _ribbon_hedge(root, west_div_cx, 0.56, wy_wh0, wy_wh1, 0.16, 0.78, hedge_mats[0])

    for kh_i, wy_sp in enumerate((-10073.6, -10071.9, -10069.8, -10067.8, -10065.8)):
        sx_h, sy_h = w2l(east_div_cx(wy_sp), wy_sp)
        rad_h = 0.29 if kh_i == 0 else 0.33
        root.cylinder((sx_h, sy_h, 0.17), (sx_h, sy_h, 0.45), rad_h * 0.82, hedge_mats[0], segments=10, r2=rad_h)
        root.cylinder((sx_h, sy_h, 0.45), (sx_h, sy_h, 0.84), rad_h, hedge_mats[(kh_i + 1) % 3], segments=10, r2=rad_h * 0.62)

    for idx_m, wy_m in enumerate(range(-10478, -10014, 22)):
        wy_mf = float(wy_m)
        if abs(wy_mf - wy_rail_wdiv) < 9.5 or abs(wy_mf - (-10205.0)) < 8.0 or abs(wy_mf - (-10045.0)) < 8.0:
            continue
        mx_b, my_b = w2l(west_div_cx(wy_mf), wy_mf)
        root.cylinder((mx_b, my_b, 0.16), (mx_b, my_b, 1.08), 0.68, hedge_mats[(idx_m + 1) % 3], 10, r2=0.46)

    # 3. Whitewashed Winter Street Trees in Square Stone Tree Pits on East & West Sidewalks (clear of railway spur!)
    skip_east_ys = (-10909.0, -10730.0, -10530.5, -10379.0, RAIL_CROSSING_Y, 0.5 * (F01_BK_GATE_Y0 + F01_BK_GATE_Y1))
    wy_rail_ws = rail_wy_at_wx(interp_cx(CX_WEST_SERVICE, -10358.0) - 0.5 * W_WEST_SERVICE)
    tree_ys = [*range(-10982, -10746, 18), *range(-10646, -10010, 14)]
    scale_cycle = (0.86, 1.00, 0.92, 1.04, 0.88)
    for idx, wy_t in enumerate(tree_ys):
        wy_f = float(wy_t)
        if -10590.0 <= wy_f <= -10571.0:
            continue
        fine = (-10605.0 <= wy_f <= -10505.0) or (-10405.0 <= wy_f <= -10330.0) or (-10140.0 <= wy_f <= -10018.0)
        sc_e = scale_cycle[idx % len(scale_cycle)]
        if not any(abs(wy_f - sy) < 8.8 for sy in skip_east_ys) and not (F01_BK_GATE_Y0 - 3.5 <= wy_f <= F01_BK_GATE_Y1 + 3.5):
            es_out = interp_cx(CX_EAST_SERVICE, wy_f) + 0.5 * W_EAST_SERVICE
            ex, ey = w2l(es_out + 1.38, wy_f)
            root.box((ex, ey, 0.165), (1.18, 1.18, 0.04), curb_pit)
            winter_street_tree(
                root.child((ex, ey, 0.15)),
                Random(26200 + idx),
                bark,
                twig,
                scale=sc_e,
                fine_branches=fine,
                trunk_sides=14 if fine else 9,
                lime=lime,
            )
        if not any(abs(wy_f - wy_wb) < 7.5 for wy_wb in (-10909.0, -10491.5, wy_rail_ws, -10205.0, -10045.0)):
            ws_x, ws_y = w2l(interp_cx(CX_WEST_SERVICE, wy_f) - 4.75, wy_f)
            root.box((ws_x, ws_y, 0.165), (1.20, 1.20, 0.04), curb_pit)
            winter_street_tree(root.child((ws_x, ws_y, 0.15)), Random(26500 + idx), bark, twig, scale=scale_cycle[(idx + 2) % 5], lime=lime)
        wy_wd_t = wy_f + 4.0
        if (
            wy_wd_t <= -10010.0
            and not (-10187.0 <= wy_wd_t <= -10162.0)
            and abs(wy_wd_t - wy_rail_wdiv) > 9.0
            and not any(abs(wy_wd_t - ly) < 3.5 for ly in lamp_ys)
        ):
            wx_d, wy_d = w2l(west_div_cx(wy_wd_t), wy_wd_t)
            winter_street_tree(root.child((wx_d, wy_d, 0.15)), Random(26300 + idx), bark, twig, scale=0.88, lime=lime if fine else None)

    for idx_c, wy_ct in enumerate((-10495.0, -10470.0, -10435.0, -10410.0, -10386.0, -10118.0, -10068.0)):
        es_out_c = interp_cx(CX_EAST_SERVICE, wy_ct) + 0.5 * W_EAST_SERVICE
        cx_t, cy_t = w2l(es_out_c + 7.2, wy_ct)
        winter_street_tree(root.child((cx_t, cy_t, 0.15)), Random(26700 + idx_c), bark, twig, scale=0.94)

    # Evergreen cypresses including Central BRT median clusters north & south of the `F01-TL` crossing (`F01-TL-F` & `F01-TL-R`!)
    for idx, (px, py, ht, rad_p) in enumerate((
        (-5212.0, -10582.0, 7.2, 1.50),
        (-5213.5, -10556.0, 6.6, 1.45),
        (-5218.0, -10474.0, 7.4, 1.50),
        (interp_cx(CX_WEST_MAIN, -10396.0) + 6.60, -10396.0, 5.2, 0.72),
        (interp_cx(CX_WEST_MAIN, -10336.0) + 6.60, -10336.0, 5.6, 0.74),
        (interp_cx(CX_WEST_MAIN, -10324.0) + 6.60, -10324.0, 5.4, 0.72),
        (interp_cx(CX_EAST_SERVICE, -10075.0) + 12.0, -10075.0, 6.8, 1.50),
        (interp_cx(CX_EAST_SERVICE, -10052.0) + 12.0, -10052.0, 6.4, 1.45),
        (-5248.0, -10082.0, 7.0, 1.50),
    )):
        lx_p, ly_p = w2l(px, py)
        evergreen_cypress(root.child((lx_p, ly_p, 0.15)), Random(26400 + idx), bark, pine_mats, height=ht, radius=rad_p)


def _add_trolley_poles(root, pole_mat, wx_bus: float, wy_bus: float, yaw_rad: float):
    lx, ly = w2l(wx_bus, wy_bus)
    b = root.child((lx, ly, 0.0), yaw_rad)
    for dy_p in (-0.30, 0.30):
        b.cylinder((1.2, dy_p, 3.20), (-3.8, dy_p, 5.52), 0.022, pole_mat, segments=6)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="NYB_T_")
    brt_blue = ir.mat("NYB_T_BrtBlue", "#1a5fb4", kind="paint", rough=0.26, metal=0.20)
    pole_steel = ir.mat("NYB_T_TrolleyPole", "#545b63", kind="metal", rough=0.40, metal=0.55)

    nb_yaw = math.pi * 0.5 + 0.039
    sb_yaw = -math.pi * 0.5 + 0.039

    # Preserves all 17 motor vehicles (10 NB cars/taxis + 5 SB cars + 2 BRT trolleybuses = 17),
    # fixing the `[-5158.3, -10549.5]` `NYB_E_Hedge2` contact by centering the outer-lane sedan at `em_c + 3.55`!
    fleet_nb = (
        (-5164.5, -10573.8, "pearl", False, False, nb_yaw),
        (interp_cx(CX_EAST_MAIN, -10557.5) + 0.00, -10557.5, "bone", False, True, nb_yaw),
        (interp_cx(CX_EAST_MAIN, -10545.5) - 3.55, -10545.5, "charcoal_car", False, False, nb_yaw),
        (interp_cx(CX_EAST_MAIN, -10536.8) + 0.10, -10536.8, "pearl", False, False, nb_yaw),
        (interp_cx(CX_EAST_MAIN, -10549.5) + 3.55, -10549.5, "silver_warm", False, False, nb_yaw),
        (interp_cx(CX_EAST_MAIN, -10486.0) + 0.00, -10486.0, "pearl", False, False, nb_yaw),
        (interp_cx(CX_EAST_MAIN, -10442.0) + 0.00, -10442.0, "charcoal_car", True, False, nb_yaw),
        (interp_cx(CX_EAST_MAIN, -10092.0) + 3.55, -10092.0, "bone", False, True, nb_yaw + 0.04),
        (interp_cx(CX_EAST_MAIN, -10068.0) + 3.45, -10068.0, "pearl", False, False, nb_yaw),
        (interp_cx(CX_EAST_MAIN, -10052.0) - 3.55, -10052.0, "silver_warm", False, False, nb_yaw),
    )
    for wx, wy, col, is_tall, is_cab, cyaw in fleet_nb:
        lx, ly = w2l(wx, wy)
        car(root.child((lx, ly, 0.0), cyaw), m, m[col], tall=is_tall, taxi_gold=(m["sun"] if is_cab else None))

    bx_l, by_l = w2l(-5180.2, -10566.0)
    bus(root.child((bx_l, by_l, 0.0), sb_yaw), m, brt_blue, m["pearl"], brt_blue, length=12.0)
    _add_trolley_poles(root, pole_steel, -5180.2, -10566.0, sb_yaw)

    wx_bn = interp_cx(CX_EAST_MAIN, -10048.0) - 9.0
    bx_n, by_n = w2l(wx_bn, -10048.0)
    bus(root.child((bx_n, by_n, 0.0), nb_yaw), m, brt_blue, m["pearl"], brt_blue, length=12.0)
    _add_trolley_poles(root, pole_steel, wx_bn, -10048.0, nb_yaw)

    for wx_s, wy_s, col in (
        (interp_cx(CX_WEST_MAIN, -10562.0) + 3.45, -10562.0, "pearl"),
        (interp_cx(CX_WEST_MAIN, -10512.0) + 0.00, -10512.0, "slate"),
        (interp_cx(CX_WEST_MAIN, -10343.0) + 0.00, -10343.0, "blue"),
        (interp_cx(CX_WEST_MAIN, -10072.0) + 3.45, -10072.0, "pearl"),
        (interp_cx(CX_WEST_MAIN, -10035.0) - 3.45, -10035.0, "charcoal_car"),
    ):
        lx_s, ly_s = w2l(wx_s, wy_s)
        car(root.child((lx_s, ly_s, 0.0), sb_yaw), m, m[col], tall=False)

    # E-bike cyclists strictly inside outer non-motorized slow lanes (`es + 1.95 m`, outside `axis_traffic`)
    for wx_c, wy_c, col, bcol, cyaw_c in (
        (-5151.0, -10561.5, "ink", "pearl", nb_yaw),
        (-5148.6, -10565.0, "clay", "blue", nb_yaw),
        (interp_cx(CX_EAST_SERVICE, -10058.0) + 1.95, -10058.0, "ink", "red", nb_yaw),
        (interp_cx(CX_EAST_SERVICE, -10242.0) + 1.95, -10242.0, "clay", "blue", nb_yaw),
    ):
        lx_c, ly_c = w2l(wx_c, wy_c)
        cycle(root.child((lx_c, ly_c, 0.0), cyaw_c), m, m[bcol], electric=True, rider=m[col], summer=False, basket=True)

    for kb in range(10):
        wy_bk = -10568.0 + kb * 1.45
        es_out = interp_cx(CX_EAST_SERVICE, wy_bk) + 0.5 * W_EAST_SERVICE
        lx_k, ly_k = w2l(es_out + 0.85, wy_bk)
        cycle(root.child((lx_k, ly_k, 0.15), math.pi * 0.5 + 0.06 * ((kb % 3) - 1)), m, m["sun" if kb % 2 == 0 else ("blue" if kb % 3 == 0 else "red")], electric=False, rider=None, basket=True)

    peds = (
        (-5173.4, -10574.5, 0.36, 0.0, "ink", "denim", 0),
        (-5174.2, -10541.5, 0.22, nb_yaw, "clay", "ink", 1),
        (interp_cx(CX_EAST_SERVICE, -10568.5) + 4.8, -10568.5, 0.15, nb_yaw, "navy_bus", "denim", 2),
        (interp_cx(CX_EAST_SERVICE, -10346.0) + 5.2, -10346.0, 0.15, nb_yaw, "ink", "ink", 3),
        (interp_cx(CX_EAST_SERVICE, -10344.5) + 5.8, -10344.5, 0.15, nb_yaw, "navy_bus", "denim", 4),
        (interp_cx(CX_EAST_SERVICE, -10083.5) + 5.3, -10083.5, 0.15, nb_yaw, "sage", "clay", 5),
        (interp_cx(CX_WEST_SERVICE, -10346.5) - 5.2, -10346.5, 0.15, sb_yaw, "clay", "denim", 6),
        # Pedestrian bypassing along the West railway crossing outer apron (`西侧道口人行绕行`, visible in `BJ13_F01_01` right-midground!)
        (interp_cx(CX_WEST_SERVICE, -10362.4) - 5.4, -10362.4, 0.032, nb_yaw, "navy_bus", "ink", 7),
    )
    for wx_p, wy_p, pz, pyaw, c_coat, c_tr, p_idx in peds:
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, pz), pyaw), m, m[c_coat], m[c_tr], index=p_idx, winter=True)
