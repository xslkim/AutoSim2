"""BJ07 upgraded boulevard lampposts, divider winter shrubs, road signs, bike lanes & traffic for F03 `fengke`."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import FK_NB_CX, FK_SB_CX, W_DIV, W_MAIN, W_SERVICE, interp_fk, w2l


def _twin_arm_boulevard_lamp(root, pole_mat, trim_mat, emit_mat, wx: float, wy: float):
    """Tall silver-grey twin-arm curved boulevard lamppost (`S18_axis` prominent center-right & far-left!)."""
    lx, ly = w2l(wx, wy)
    p = root.child((lx, ly, 0.16))
    p.box((0.0, 0.0, 0.04), (0.34, 0.34, 0.08), trim_mat)
    p.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 11.4), 0.13, pole_mat, 12, r2=0.070)
    for side in (-1.0, 1.0):
        p0 = (0.0, 0.0, 10.65)
        p1 = (side * 1.15, 0.0, 11.35)
        p2 = (side * 2.45, 0.0, 11.62)
        p.cylinder(p0, p1, 0.040, pole_mat, 8, r2=0.034)
        p.cylinder(p1, p2, 0.034, pole_mat, 8, r2=0.028)
        p.box((side * 2.62, 0.0, 11.62), (0.48, 0.20, 0.07), trim_mat)
        p.box((side * 2.62, 0.0, 11.57), (0.40, 0.15, 0.024), emit_mat)


def _cantilever_sign_gantry(root, pole_mat, sign_blue, sign_white, wx_post: float, wy: float):
    """Municipal blue cantilever road-direction sign gantry along Fengke Rd (`五圈路 / 汽车博物馆南路 / 四环`)."""
    lx, ly = w2l(wx_post, wy)
    g = root.child((lx, ly, 0.16))
    g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.85), 0.16, pole_mat, 12, r2=0.13)
    g.beam((0.0, 0.0, 6.45), (-7.80, 0.0, 6.45), 0.14, 0.14, pole_mat)
    g.beam((0.0, 0.0, 5.55), (-7.80, 0.0, 5.55), 0.12, 0.12, pole_mat)
    g.box((-4.40, -0.06, 6.00), (5.20, 0.08, 2.35), sign_blue)
    g.box((-4.40, -0.11, 6.00), (4.96, 0.02, 2.15), sign_white)
    g.box((-4.40, -0.13, 6.00), (4.82, 0.02, 2.01), sign_blue)
    g.text_3d("↑ 北四环  汽车博物馆南路", (-4.40, -0.16, 6.45), 0.34, sign_white, local_yaw=math.pi, max_width=4.5, bold=True, depth=0.02)
    g.text_3d("← 汉威国际   总部基地 →", (-4.40, -0.16, 5.58), 0.30, sign_white, local_yaw=math.pi, max_width=4.5, bold=True, depth=0.02)


def _bike_lane_sign_and_street_plate(root, pole_mat, sign_blue, sign_green, sign_white, wx: float, wy: float, rd_name: str):
    """Non-motorized cycle-lane post sign & Beijing green/blue bilingual street nameplate on divider."""
    lx, ly = w2l(wx, wy)
    s = root.child((lx, ly, 0.18))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.95), 0.042, pole_mat, 8)
    # Round/square blue non-motorized lane regulatory plate
    s.box((0.0, -0.04, 2.62), (0.58, 0.04, 0.58), sign_white)
    s.box((0.0, -0.06, 2.62), (0.52, 0.03, 0.52), sign_blue)
    # Street-name plate below
    s.box((0.36, 0.0, 2.05), (0.92, 0.05, 0.30), sign_blue)
    s.box((0.36, 0.0, 1.84), (0.92, 0.05, 0.14), sign_green)
    s.text_3d(rd_name, (0.36, -0.04, 2.05), 0.16, sign_white, local_yaw=math.pi, max_width=0.82, bold=True, depth=0.015)


def build_env(ir, root) -> None:
    pole_silver = ir.mat("FK_E_PoleSilver", "#b5bcc2", kind="metal", rough=0.35, metal=0.58)
    dark_trim = ir.mat("FK_E_DarkTrim", "#2d3238", kind="metal", rough=0.44, metal=0.48)
    lamp_emit = ir.mat("FK_E_LampEmit", "#f6eed8", rough=0.25, emit=0.72)
    sign_blue = ir.mat("FK_E_SignBlue", "#1f4e8c", kind="paint", rough=0.42)
    sign_green = ir.mat("FK_E_SignGreen", "#266847", kind="paint", rough=0.45)
    sign_white = ir.mat("FK_E_SignWhite", "#f0f2f5", kind="paint", rough=0.38)
    util_green = ir.mat("FK_E_UtilCabinet", "#364b3d", kind="metal", rough=0.52, metal=0.30)
    bark = ir.mat("FK_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("FK_E_Twig", "#716658", rough=0.84)
    lime = ir.mat("FK_E_LimeWhite", "#e6e4dc", rough=0.82)
    hedge_mats = (
        ir.mat("FK_E_Hedge0", "#2f3c24", kind="leaf", rough=0.85),
        ir.mat("FK_E_Hedge1", "#3e4d2e", kind="leaf", rough=0.82),
        ir.mat("FK_E_Hedge2", "#4d5c38", kind="leaf", rough=0.79),
    )
    shrub_winter = (
        ir.mat("FK_E_WinterShrub0", "#61513d", kind="leaf", rough=0.88),
        ir.mat("FK_E_WinterShrub1", "#75634a", kind="leaf", rough=0.86),
        ir.mat("FK_E_WinterShrub2", "#4a5335", kind="leaf", rough=0.84),
    )
    pine_mats = (
        ir.mat("FK_E_Pine0", "#203324", kind="leaf", rough=0.82),
        ir.mat("FK_E_Pine1", "#2b432f", kind="leaf", rough=0.79),
        ir.mat("FK_E_Pine2", "#37533a", kind="leaf", rough=0.76),
    )

    # 1. Twin-arm boulevard lampposts along East & West main-service dividers (`S18_axis` center-right & left!)
    for wy_l in (-9562.0, -9490.0, -9432.0, -9376.0, -9310.0, -9250.0, -9180.0, -9110.0, -9720.0, -9840.0):
        wx_e = interp_fk(FK_NB_CX, wy_l) + 0.5 * W_MAIN + 0.5 * W_DIV
        wx_w = interp_fk(FK_SB_CX, wy_l) - 0.5 * W_MAIN - 0.5 * W_DIV
        _twin_arm_boulevard_lamp(root, pole_silver, dark_trim, lamp_emit, wx_e, wy_l)
        _twin_arm_boulevard_lamp(root, pole_silver, dark_trim, lamp_emit, wx_w, wy_l)

    # Distant blue cantilever guide sign gantry (`wy = -9372`) & divider non-motorized lane / street-name signs
    _cantilever_sign_gantry(root, pole_silver, sign_blue, sign_white, interp_fk(FK_NB_CX, -9372.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9372.0)
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, interp_fk(FK_NB_CX, -9499.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9499.0, "丰科路")
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, -14135.5, -9876.8, "外环西路")

    # Divider municipal electrical/signal cabinets (`分隔带箱体细节`)
    for wx_u, wy_u in (
        (interp_fk(FK_NB_CX, -9479.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9479.0),
        (interp_fk(FK_SB_CX, -9482.0) - 0.5 * W_MAIN - 0.5 * W_DIV, -9482.0),
    ):
        ux, uy = w2l(wx_u, wy_u)
        root.box((ux, uy, 0.72), (0.62, 0.95, 1.08), util_green)
        root.box((ux, uy, 0.21), (0.72, 1.05, 0.08), dark_trim)

    # 2. Central Median Winter Boxwood Hedge Belt flanking the black iron fence (`S18_axis` prominent left foreground!)
    for wy_h0, wy_h1, fine in ((-9990.0, -9624.0, False), (-9590.0, -9465.0, True), (-9465.0, -9364.0, False), (-9332.0, -9015.0, False)):
        ym = 0.5 * (wy_h0 + wy_h1)
        mx = 0.5 * (interp_fk(FK_SB_CX, ym) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, ym) - 0.5 * W_MAIN)
        lx_m, ly_m = w2l(mx, ym)
        span = wy_h1 - wy_h0
        root.box((lx_m, ly_m, 0.54), (2.35, span, 0.72), hedge_mats[0])
        if fine:
            hx0, hy0 = w2l(mx, wy_h0)
            hedge_fringe(root.child((hx0, hy0, 0.18), math.pi * 0.5), Random(26601), twig, hedge_mats, span, 2.35, 0.74)

    # 3. Low Clipped Winter Shrub Strips + Limewashed Young Winter Trees along East & West Main-Service Dividers (`分隔带层次`!)
    for idx, wy_t in enumerate(range(-9550, -9220, 16)):
        wy_f = float(wy_t)
        if abs(wy_f - (-9348.0)) < 15.0:
            continue
        fine = -9525.0 <= wy_f <= -9445.0
        ex_w = interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + 0.5 * W_DIV
        ex, ey = w2l(ex_w, wy_f)
        winter_street_tree(
            root.child((ex, ey, 0.18)),
            Random(26620 + idx),
            bark,
            twig,
            scale=0.84,
            fine_branches=fine,
            trunk_sides=14 if fine else 9,
            lime=lime,
        )
        # Low winter shrub strip between tree pits on East & West dividers (leaving tan dry-grass margins visible!)
        if wy_f + 12.0 < -9220.0 and abs((wy_f + 8.0) - (-9348.0)) > 16.0:
            sx_m, sy_m = w2l(ex_w, wy_f + 8.0)
            root.box((sx_m, sy_m, 0.37), (1.05, 8.6, 0.36), shrub_winter[idx % 3])
            if fine:
                fx0, fy0 = w2l(ex_w, wy_f + 3.7)
                hedge_fringe(root.child((fx0, fy0, 0.18), math.pi * 0.5), Random(26800 + idx), twig, shrub_winter, 8.6, 1.05, 0.38)

        wx_d, wy_d = w2l(interp_fk(FK_SB_CX, wy_f) - 0.5 * W_MAIN - 0.5 * W_DIV, wy_f + 4.0)
        winter_street_tree(root.child((wx_d, wy_d, 0.18)), Random(26650 + idx), bark, twig, scale=0.88, lime=lime)
        sx_e, sy_e = w2l(interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.1, wy_f + 7.0)
        winter_street_tree(root.child((sx_e, sy_e, 0.15)), Random(26680 + idx), bark, twig, scale=0.95)

    # Waihuan West Rd winter street trees near the real T-junction & West seam
    for idx_w, (wx_wt, wy_wt) in enumerate((
        (-14165.0, -9877.8), (-14198.0, -9878.0), (-14245.0, -9878.4), (-14310.0, -9878.8),
        (-14460.0, -9880.5), (-14650.0, -9879.5), (-14840.0, -9875.5), (-14965.0, -9860.0),
    )):
        tx, ty = w2l(wx_wt, wy_wt)
        winter_street_tree(root.child((tx, ty, 0.15)), Random(26910 + idx_w), bark, twig, scale=0.92, lime=lime)

    # 4. Dark Evergreen Pine/Cypress Clusters on East Office Forecourt Lawn (`S18_axis` right midground!)
    for idx, (px, py, ht, rad) in enumerate((
        (-14092.5, -9484.0, 5.8, 1.55),
        (-14090.0, -9476.0, 6.4, 1.65),
        (-14091.5, -9462.0, 6.0, 1.55),
        (-14089.5, -9448.0, 5.6, 1.45),
    )):
        lx_p, ly_p = w2l(px, py)
        evergreen_cypress(root.child((lx_p, ly_p, 0.20)), Random(26710 + idx), bark, pine_mats, height=ht, radius=rad)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="FK_T_")

    nb_yaw = math.pi * 0.5
    sb_yaw = -math.pi * 0.5

    # 1. Grounded two-way boulevard cars + Waihuan West Rd right-turn vehicle at T-junction (`Z = 0.00 m`)
    cars = (
        (-14129.0, -9501.0, sb_yaw, "charcoal_car", False),
        (-14132.5, -9458.0, sb_yaw, "silver_warm", False),
        (-14116.0, -9415.0, nb_yaw, "pearl", False),
        (-14119.6, -9388.0, nb_yaw, "charcoal_car", True),
        (-14112.5, -9318.0, nb_yaw, "silver_warm", False),
        (-14106.2, -9452.0, nb_yaw, "pearl", False),  # White sedan on East auxiliary lane (`S18_axis` mid-right!)
        (-14139.0, -9889.5, -0.10, "pearl", False),   # Eastbound car approaching Waihuan West Rd T-junction stop line
    )
    for wx_c, wy_c, cyaw, col, is_tall in cars:
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=is_tall)

    # 2. Active E-bike riders in the dedicated East Non-Motorized Bike Lane (`Z = 0.00 m` grounded!)
    for ridx, (wx_r, wy_r, bike_col, coat_col) in enumerate((
        (interp_fk(FK_NB_CX, -9474.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 1.25, -9474.0, "blue", "ink"),
        (interp_fk(FK_NB_CX, -9422.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 1.15, -9422.0, "charcoal_car", "clay"),
    )):
        rx, ry = w2l(wx_r, wy_r)
        cycle(root.child((rx, ry, 0.0), nb_yaw), m, m[bike_col], electric=True, rider=m[coat_col], basket=True)

    # 3. Iconic Dense Row of Red / Orange / Yellow Shared Bicycles along East Sidewalk (`S18_axis` right foreground!)
    bike_colors = (m["red"], m["honey"], m["sun"], m["red"])
    for idx_b in range(24):
        wy_b = -9508.5 + idx_b * 1.42
        if -9505.5 <= wy_b <= -9499.0:
            continue  # Keep office driveway ramp throat completely clear!
        wx_b = interp_fk(FK_NB_CX, wy_b) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 0.68
        lx_b, ly_b = w2l(wx_b, wy_b)
        cycle(
            root.child((lx_b, ly_b, 0.15), math.pi + 0.08 * ((idx_b % 3) - 1)),
            m,
            bike_colors[idx_b % len(bike_colors)],
            electric=False,
            rider=None,
            basket=True,
        )

    # 4. Winter Pedestrians walking along East Sidewalk (`S18_axis` center-right pair!)
    for pidx, (wx_p, wy_p, coat, tr) in enumerate((
        (-14099.6, -9466.0, "ink", "ink"),
        (-14098.8, -9465.2, "charcoal_car", "denim"),
        (-14099.2, -9492.0, "clay", "ink"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, 0.15), sb_yaw if pidx < 2 else nb_yaw), m, m[coat], m[tr], index=pidx, winter=True)
