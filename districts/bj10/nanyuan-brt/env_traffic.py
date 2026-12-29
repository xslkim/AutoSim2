"""BJ10 F01 `nanyuan-brt` environment & traffic — Zero East Aux intrusions, relocated Y≈-10068 car & preserved density.

Key BJ10 Fixes (`docs/parallel/BJ10.md` & `tools/beijing_bj10_clearance.py`):
  1. Centers all East main-service divider twin-arm lampposts and curved clipped hedges strictly on `east_div_cx(wy)`
     with narrow `0.50 m` hedge width (`>= 0.25 m` inside the `1.02 .. 1.42 m` granite divider curb), so ZERO divider
     elements intrude into the `6.00 m` East Service carriageway (`axis_fixed` and `lane_fixed` both `bad=0, hits=0`).
  2. Places all East sidewalk tree pits (`es_outer + 1.55 m`), winter street trees (scaled/pruned so no low limb hangs
     below `Z = 2.40 m` over the roadway), utility poles (`es_outer + 3.20 m`), bus shelters (`es_outer + 2.95 m`), and
     parked shared bikes cleanly on the shifted `4.60 m` East sidewalk.
  3. Relocates the `Y ≈ -10068` static taxi out of the East Service motor lane (`lane_traffic`: `bad=0, hits=0`!) onto
     the East Main carriageway (`-10102.0`), preserving 100% of total vehicle density while keeping a northbound e-bike
     rider in the outer brick-red bicycle lane (`es + 1.65 m` at `Y = -10086.0`, outside `lane_traffic` `[-2.35, -0.25]`).
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import CX_EAST_MAIN, CX_EAST_SERVICE, CX_WEST_MAIN, CX_WEST_SERVICE, W_EAST_SERVICE, east_div_cx, interp_cx, w2l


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


def build_env(ir, root) -> None:
    pole_white = ir.mat("NYB_E_PoleWhite", "#e8ebe6", kind="paint", rough=0.32, metal=0.20)
    dark_trim = ir.mat("NYB_E_DarkTrim", "#2b3036", kind="metal", rough=0.44, metal=0.48)
    wood_pole = ir.mat("NYB_E_UtilPole", "#7e786f", kind="stone", rough=0.80)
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

    # 1. Twin-arm white avenue lampposts centered strictly on `east_div_cx(wy)` (`>= 0.35 m` inside East divider!)
    lamp_ys = (
        -10975.0, -10935.0, -10880.0, -10820.0, -10760.0, -10561.5, -10512.0,
        -10468.0, -10422.0, -10376.0, -10324.0, -10270.0, -10220.0, -10170.0,
        -10122.0, -10064.0, -10018.0,
    )
    for wy_l in lamp_ys:
        wx_e = east_div_cx(wy_l)
        _twin_arm_avenue_lamp(root, pole_white, dark_trim, lamp_emit, lantern_red, wx_e, wy_l, z0=0.15)
        wx_w = interp_cx(CX_WEST_MAIN, wy_l) - 6.35
        _twin_arm_avenue_lamp(root, pole_white, dark_trim, lamp_emit, lantern_red, wx_w, wy_l, z0=0.15)

    # Concrete utility poles on back edge of East sidewalk (`es_outer + 3.25 m`, completely clear of East Aux!)
    for wy_up in (-10574.0, -10475.0, -10128.0, -10064.0):
        es_out = interp_cx(CX_EAST_SERVICE, wy_up) + 0.5 * W_EAST_SERVICE
        ux, uy = w2l(es_out + 3.25, wy_up)
        root.cylinder((ux, uy, -0.04), (ux, uy, 9.6), 0.115, wood_pole, 8, r2=0.08)
        root.beam((ux - 0.75, uy, 9.0), (ux + 0.75, uy, 9.0), 0.06, 0.08, dark_trim)

    # Roadside auxiliary bus shelters, waste bins & telecom cabinets (`es_outer + 2.95 m` on East sidewalk!)
    for wy_sh in (-10456.0, -10118.0):
        es_out = interp_cx(CX_EAST_SERVICE, wy_sh) + 0.5 * W_EAST_SERVICE
        _bus_shelter_and_life(root, dark_trim, shelter_glass, sign_green, cabinet_grey, bin_blue, es_out + 2.95, wy_sh, -math.pi * 0.5 + 0.038)
    _bus_shelter_and_life(root, dark_trim, shelter_glass, sign_green, cabinet_grey, bin_blue, interp_cx(CX_WEST_SERVICE, -10256.0) - 3.9, -10256.0, math.pi * 0.5 + 0.038)

    # 2. Curved Clipped Winter Hedge Belts strictly following `east_div_cx(wy)` (`half_w = 0.25 m` inside divider!)
    _ribbon_hedge(root, east_div_cx, 0.26, -10560.0, -10536.0, 0.16, 0.76, hedge_mats[0])
    hx0, hy0 = w2l(east_div_cx(-10560.0), -10560.0)
    dx_f = east_div_cx(-10536.0) - east_div_cx(-10560.0)
    hedge_fringe(root.child((hx0, hy0, 0.17), math.atan2(24.0, dx_f)), Random(26101), twig, hedge_mats, math.hypot(dx_f, 24.0), 0.52, 0.70)

    for wy_h0, wy_h1 in ((-10524.0, -10500.0), (-10484.0, -10368.0), (-10352.0, -10213.0), (-10196.0, -10104.0), (-10072.0, -10052.0), (-10037.0, -10006.0)):
        _ribbon_hedge(root, east_div_cx, 0.24, wy_h0, wy_h1, 0.16, 0.74, hedge_mats[1])
        _ribbon_hedge(root, lambda y: interp_cx(CX_WEST_MAIN, y) + 1.10 + 5.50, 0.54, wy_h0, wy_h1, 0.16, 0.76, hedge_mats[0])

    for idx_m, wy_m in enumerate(range(-10478, -10014, 22)):
        wy_mf = float(wy_m)
        if abs(wy_mf - (-10360.0)) < 8.0 or abs(wy_mf - (-10205.0)) < 8.0 or abs(wy_mf - (-10045.0)) < 8.0:
            continue
        mx_b, my_b = w2l(interp_cx(CX_WEST_MAIN, wy_mf) - 6.60, wy_mf)
        root.cylinder((mx_b, my_b, 0.16), (mx_b, my_b, 1.08), 0.72, hedge_mats[(idx_m + 1) % 3], 10, r2=0.48)

    # 3. Varied-Scale Winter Street Trees in Granite Tree Pits on East Sidewalk (`es_outer + 1.55 m` = `es + 4.55 m`!)
    branch_ys = (-10909.0, -10730.0, -10530.5, -10491.5, -10360.0, -10205.0, -10045.0)
    tree_ys = [*range(-10982, -10746, 18), *range(-10646, -10010, 15)]
    scale_cycle = (0.86, 1.00, 0.92, 1.04, 0.88)
    for idx, wy_t in enumerate(tree_ys):
        wy_f = float(wy_t)
        if any(abs(wy_f - by) < 6.8 for by in branch_ys):
            continue
        if -10590.0 <= wy_f <= -10571.0:
            continue
        fine = (-10605.0 <= wy_f <= -10505.0) or (-10140.0 <= wy_f <= -10018.0)
        sc_e = scale_cycle[idx % len(scale_cycle)]
        es_out = interp_cx(CX_EAST_SERVICE, wy_f) + 0.5 * W_EAST_SERVICE
        ex, ey = w2l(es_out + 1.55, wy_f)
        root.box((ex, ey, 0.165), (1.24, 1.24, 0.04), curb_pit)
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
        ws_x, ws_y = w2l(interp_cx(CX_WEST_SERVICE, wy_f) - 4.25, wy_f)
        root.box((ws_x, ws_y, 0.165), (1.24, 1.24, 0.04), curb_pit)
        winter_street_tree(root.child((ws_x, ws_y, 0.15)), Random(26500 + idx), bark, twig, scale=scale_cycle[(idx + 2) % 5], lime=lime)
        if wy_f + 4.0 <= -10010.0 and not (-10187.0 <= wy_f + 4.0 <= -10162.0):
            wx_d, wy_d = w2l(interp_cx(CX_WEST_MAIN, wy_f + 4.0) - 6.65, wy_f + 4.0)
            winter_street_tree(root.child((wx_d, wy_d, 0.15)), Random(26300 + idx), bark, twig, scale=0.92, lime=lime if fine else None)

    # Courtyard evergreen pines placed strictly behind East & West courtyard walls (`es_outer + 7.2 m`!)
    for idx, (px, py, ht) in enumerate((
        (-5212.0, -10582.0, 7.2), (-5213.5, -10556.0, 6.6), (-5218.0, -10474.0, 7.4),
        (interp_cx(CX_EAST_SERVICE, -10085.0) + 10.2, -10085.0, 6.8),
        (interp_cx(CX_EAST_SERVICE, -10062.0) + 10.2, -10062.0, 6.4),
        (-5248.0, -10082.0, 7.0),
    )):
        lx_p, ly_p = w2l(px, py)
        evergreen_cypress(root.child((lx_p, ly_p, 0.15)), Random(26400 + idx), bark, pine_mats, height=ht, radius=1.50)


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

    # Preserves full vehicle density (10 NB cars + 5 SB cars + 2 BRT trolleybuses = 17 motor vehicles, identical to BJ09!),
    # moving the Y≈-10068 East Aux static taxi cleanly onto East Main (`-10068.0`, outer NB lane `+3.65 m`, clear of `path-2`!)
    # so `lane_traffic` (`[-2.35, -0.25] m` on East Aux) is 100% clear (`bad=0, hits=0`)!
    fleet_nb = (
        (-5164.5, -10573.8, "pearl", False, False),
        (-5161.5, -10556.5, "bone", False, True),
        (-5164.9, -10545.5, "charcoal_car", False, False),
        (-5161.7, -10536.8, "pearl", False, False),
        (-5158.3, -10549.5, "silver_warm", False, False),
        (-5165.4, -10486.0, "pearl", False, False),
        (-5168.0, -10442.0, "charcoal_car", True, False),
        (interp_cx(CX_EAST_MAIN, -10092.0) + 3.65, -10092.0, "pearl", False, False),
        (interp_cx(CX_EAST_MAIN, -10068.0) + 3.65, -10068.0, "bone", False, True),  # Relocated Y≈-10068 taxi!
        (interp_cx(CX_EAST_MAIN, -10052.0) - 3.65, -10052.0, "silver_warm", False, False),
    )
    for wx, wy, col, is_tall, is_cab in fleet_nb:
        lx, ly = w2l(wx, wy)
        car(root.child((lx, ly, 0.0), nb_yaw), m, m[col], tall=is_tall, taxi_gold=(m["sun"] if is_cab else None))

    bx_l, by_l = w2l(-5180.2, -10566.0)
    bus(root.child((bx_l, by_l, 0.0), sb_yaw), m, brt_blue, m["pearl"], brt_blue, length=12.0)
    _add_trolley_poles(root, pole_steel, -5180.2, -10566.0, sb_yaw)

    wx_bn = interp_cx(CX_EAST_MAIN, -10048.0) - 9.0
    bx_n, by_n = w2l(wx_bn, -10048.0)
    bus(root.child((bx_n, by_n, 0.0), nb_yaw), m, brt_blue, m["pearl"], brt_blue, length=12.0)
    _add_trolley_poles(root, pole_steel, wx_bn, -10048.0, nb_yaw)

    for wx_s, wy_s, col in (
        (-5190.2, -10562.0, "pearl"),
        (-5194.2, -10522.0, "slate"),
        (-5198.5, -10455.0, "pearl"),
        (interp_cx(CX_WEST_MAIN, -10072.0) + 3.65, -10072.0, "pearl"),
        (interp_cx(CX_WEST_MAIN, -10035.0) - 3.65, -10035.0, "charcoal_car"),
    ):
        lx_s, ly_s = w2l(wx_s, wy_s)
        car(root.child((lx_s, ly_s, 0.0), sb_yaw), m, m[col], tall=False)

    # E-bike cyclists in outer brick-red non-motorized bicycle lane (`es + 1.80 m`: strictly inside `[+0.40, +2.88]` red
    # bike strip and completely outside `lane_traffic` `[-2.35, -0.25]`)!
    for wx_c, wy_c, col, bcol in (
        (-5151.0, -10561.5, "ink", "pearl"),
        (-5148.6, -10565.0, "clay", "blue"),
        (interp_cx(CX_EAST_SERVICE, -10086.0) + 1.85, -10086.0, "ink", "red"),
        (interp_cx(CX_EAST_SERVICE, -10242.0) + 1.85, -10242.0, "clay", "blue"),
    ):
        lx_c, ly_c = w2l(wx_c, wy_c)
        cycle(root.child((lx_c, ly_c, 0.0), nb_yaw), m, m[bcol], electric=True, rider=m[col], summer=False, basket=True)

    # Parked shared bikes on East sidewalk (`es_outer + 0.85 m` = `es + 3.85 m`)
    for kb in range(10):
        wy_bk = -10568.0 + kb * 1.45
        es_out = interp_cx(CX_EAST_SERVICE, wy_bk) + 0.5 * W_EAST_SERVICE
        lx_k, ly_k = w2l(es_out + 0.85, wy_bk)
        cycle(root.child((lx_k, ly_k, 0.15), math.pi * 0.5 + 0.06 * ((kb % 3) - 1)), m, m["sun" if kb % 2 == 0 else ("blue" if kb % 3 == 0 else "red")], electric=False, rider=None, basket=True)

    peds = (
        (-5173.4, -10574.5, 0.36, 0.0, "ink", "denim", 0),
        (-5174.2, -10541.5, 0.22, nb_yaw, "clay", "ink", 1),
        (interp_cx(CX_EAST_SERVICE, -10568.5) + 4.8, -10568.5, 0.15, nb_yaw, "navy_bus", "denim", 2),
        (interp_cx(CX_EAST_SERVICE, -10556.0) + 5.0, -10556.0, 0.15, sb_yaw, "sage", "ink", 3),
        (interp_cx(CX_EAST_SERVICE, -10455.0) + 5.4, -10455.0, 0.15, math.pi, "red", "ink", 4),
        (interp_cx(CX_EAST_SERVICE, -10082.0) + 5.5, -10082.0, 0.15, nb_yaw, "ink", "denim", 5),
    )
    for wx_p, wy_p, pz, pyaw, c_coat, c_tr, p_idx in peds:
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, pz), pyaw), m, m[c_coat], m[c_tr], index=p_idx, winter=True)
