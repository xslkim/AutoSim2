"""Twin-arm boulevard lampposts, median winter hedges, pine clusters, shared bikes & traffic for F03 `fengke`."""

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


def build_env(ir, root) -> None:
    pole_silver = ir.mat("FK_E_PoleSilver", "#b5bcc2", kind="metal", rough=0.35, metal=0.58)
    dark_trim = ir.mat("FK_E_DarkTrim", "#2d3238", kind="metal", rough=0.44, metal=0.48)
    lamp_emit = ir.mat("FK_E_LampEmit", "#f6eed8", rough=0.25, emit=0.72)
    bark = ir.mat("FK_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("FK_E_Twig", "#716658", rough=0.84)
    lime = ir.mat("FK_E_LimeWhite", "#e6e4dc", rough=0.82)
    hedge_mats = (
        ir.mat("FK_E_Hedge0", "#2f3c24", kind="leaf", rough=0.85),
        ir.mat("FK_E_Hedge1", "#3e4d2e", kind="leaf", rough=0.82),
        ir.mat("FK_E_Hedge2", "#4d5c38", kind="leaf", rough=0.79),
    )
    pine_mats = (
        ir.mat("FK_E_Pine0", "#203324", kind="leaf", rough=0.82),
        ir.mat("FK_E_Pine1", "#2b432f", kind="leaf", rough=0.79),
        ir.mat("FK_E_Pine2", "#37533a", kind="leaf", rough=0.76),
    )

    # 1. Twin-arm boulevard lampposts along East & West main-service dividers (`S18_axis` center-right & left!)
    for wy_l in (-9562.0, -9490.0, -9432.0, -9376.0, -9310.0, -9250.0, -9720.0, -9840.0):
        wx_e = interp_fk(FK_NB_CX, wy_l) + 0.5 * W_MAIN + 0.5 * W_DIV
        wx_w = interp_fk(FK_SB_CX, wy_l) - 0.5 * W_MAIN - 0.5 * W_DIV
        _twin_arm_boulevard_lamp(root, pole_silver, dark_trim, lamp_emit, wx_e, wy_l)
        _twin_arm_boulevard_lamp(root, pole_silver, dark_trim, lamp_emit, wx_w, wy_l)

    # 2. Central Median Winter Boxwood Hedge Belt flanking the black iron fence (`S18_axis` prominent left foreground!)
    for wy_h0, wy_h1, fine in ((-9590.0, -9465.0, True), (-9465.0, -9364.0, False)):
        ym = 0.5 * (wy_h0 + wy_h1)
        mx = 0.5 * (interp_fk(FK_SB_CX, ym) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, ym) - 0.5 * W_MAIN)
        lx_m, ly_m = w2l(mx, ym)
        span = wy_h1 - wy_h0
        root.box((lx_m, ly_m, 0.54), (2.40, span, 0.72), hedge_mats[0])
        if fine:
            hx0, hy0 = w2l(mx, wy_h0)
            hedge_fringe(root.child((hx0, hy0, 0.18), math.pi * 0.5), Random(26601), twig, hedge_mats, span, 2.40, 0.74)

    # 3. Limewashed Young Winter Trees along East & West Dividers (`S18_axis` foreground white-trunk saplings!)
    for idx, wy_t in enumerate(range(-9550, -9368, 16)):
        wy_f = float(wy_t)
        fine = -9525.0 <= wy_f <= -9450.0
        ex, ey = w2l(interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + 0.5 * W_DIV, wy_f)
        winter_street_tree(
            root.child((ex, ey, 0.18)),
            Random(26620 + idx),
            bark,
            twig,
            scale=0.82,
            fine_branches=fine,
            trunk_sides=14 if fine else 9,
            lime=lime,
        )
        wx_d, wy_d = w2l(interp_fk(FK_SB_CX, wy_f) - 0.5 * W_MAIN - 0.5 * W_DIV, wy_f + 4.0)
        winter_street_tree(root.child((wx_d, wy_d, 0.18)), Random(26650 + idx), bark, twig, scale=0.88, lime=lime)
        # Sidewalk winter trees
        sx_e, sy_e = w2l(interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.1, wy_f + 7.0)
        winter_street_tree(root.child((sx_e, sy_e, 0.15)), Random(26680 + idx), bark, twig, scale=0.95)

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

    # 1. Foreground Westbound/Southbound dark sedan behind left median hedge (`S18_axis` far-left!) & distant NB cars
    cars = (
        (-14129.0, -9501.0, sb_yaw, "charcoal_car", False),
        (-14132.5, -9458.0, sb_yaw, "silver_warm", False),
        (-14116.0, -9415.0, nb_yaw, "pearl", False),
        (-14119.6, -9388.0, nb_yaw, "charcoal_car", True),
        (-14106.0, -9452.0, nb_yaw, "pearl", False),  # White sedan on East service lane (`S18_axis` mid-right!)
    )
    for wx_c, wy_c, cyaw, col, is_tall in cars:
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=is_tall)

    # 2. Iconic Dense Row of Red / Orange / Yellow Shared Bicycles along East Sidewalk (`S18_axis` right foreground!)
    bike_colors = (m["red"], m["honey"], m["sun"], m["red"])
    for idx_b in range(22):
        wy_b = -9506.0 + idx_b * 1.45
        wx_b = interp_fk(FK_NB_CX, wy_b) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 0.65
        lx_b, ly_b = w2l(wx_b, wy_b)
        cycle(
            root.child((lx_b, ly_b, 0.15), math.pi + 0.08 * ((idx_b % 3) - 1)),
            m,
            bike_colors[idx_b % len(bike_colors)],
            electric=False,
            rider=None,
            basket=True,
        )

    # 3. Winter Pedestrians walking along East Sidewalk (`S18_axis` center-right pair!)
    for pidx, (wx_p, wy_p, coat, tr) in enumerate((
        (-14099.6, -9466.0, "ink", "ink"),
        (-14098.8, -9465.2, "charcoal_car", "denim"),
        (-14099.2, -9492.0, "clay", "ink"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, 0.15), sb_yaw if pidx < 2 else nb_yaw), m, m[coat], m[tr], index=pidx, winter=True)
