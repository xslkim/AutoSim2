"""BJ08 F03 `fengke` environment & traffic — Full 885 m Waihuan West Rd double tree colonnade, lamps, signals & traffic."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import FK_NB_CX, FK_SB_CX, W_DIV, W_MAIN, W_SERVICE, interp_fk, interp_wh_y, w2l


def _twin_arm_boulevard_lamp(root, pole_mat, trim_mat, emit_mat, wx: float, wy: float):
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


def _waihuan_streetlamp(root, pole_mat, emit_mat, wx: float, wy: float, face_south: bool):
    lx, ly = w2l(wx, wy)
    arm_dy = -1.85 if face_south else 1.85
    p = root.child((lx, ly, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.2), 0.11, pole_mat, 10, r2=0.065)
    p.beam((0.0, 0.0, 8.75), (0.0, arm_dy, 9.35), 0.045, 0.045, pole_mat)
    p.box((0.0, arm_dy * 1.05, 9.33), (0.40, 0.18, 0.06), emit_mat)


def _cantilever_sign_gantry(root, pole_mat, sign_blue, sign_white, wx_post: float, wy: float):
    lx, ly = w2l(wx_post, wy)
    g = root.child((lx, ly, 0.16))
    g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.85), 0.16, pole_mat, 12, r2=0.13)
    g.beam((0.0, 0.0, 6.45), (-7.80, 0.0, 6.45), 0.14, 0.14, pole_mat)
    g.beam((0.0, 0.0, 5.55), (-7.80, 0.0, 5.55), 0.12, 0.12, pole_mat)
    g.box((-4.40, -0.06, 6.00), (5.20, 0.08, 2.35), sign_blue)
    g.box((-4.40, -0.11, 6.00), (4.96, 0.02, 2.15), sign_white)
    g.box((-4.40, -0.13, 6.00), (4.82, 0.02, 2.01), sign_blue)
    g.text_3d("↑ 北四环  汽车博物馆南路", (-4.40, -0.16, 6.45), 0.34, sign_white, local_yaw=0.0, max_width=4.5, bold=True, depth=0.02)
    g.text_3d("← 汉威国际   总部基地 →", (-4.40, -0.16, 5.58), 0.30, sign_white, local_yaw=0.0, max_width=4.5, bold=True, depth=0.02)


def _waihuan_direction_gantry(root, pole_mat, sign_blue, sign_white, wx: float, wy: float, line1: str, line2: str):
    """Eastbound directional sign gantry over Waihuan West Rd (`Route_01` & `Route_02`!)."""
    lx, ly = w2l(wx, wy)
    g = root.child((lx, ly, 0.15))
    g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.35), 0.14, pole_mat, 10, r2=0.11)
    g.beam((0.0, 0.0, 5.95), (0.0, 5.8, 5.95), 0.13, 0.13, pole_mat)
    g.box((-0.08, 3.2, 5.75), (0.08, 4.2, 1.95), sign_blue)
    g.text_3d(line1, (-0.14, 3.2, 6.15), 0.32, sign_white, local_yaw=-math.pi * 0.5, max_width=3.8, bold=True, depth=0.02)
    g.text_3d(line2, (-0.14, 3.2, 5.38), 0.28, sign_white, local_yaw=-math.pi * 0.5, max_width=3.8, bold=True, depth=0.02)


def _bike_lane_sign_and_street_plate(root, pole_mat, sign_blue, sign_green, sign_white, wx: float, wy: float, rd_name: str, yaw_txt: float = 0.0):
    lx, ly = w2l(wx, wy)
    s = root.child((lx, ly, 0.18))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.95), 0.042, pole_mat, 8)
    s.box((0.0, -0.04, 2.62), (0.58, 0.04, 0.58), sign_white)
    s.box((0.0, -0.06, 2.62), (0.52, 0.03, 0.52), sign_blue)
    s.box((0.36, 0.0, 2.05), (0.92, 0.05, 0.30), sign_blue)
    s.box((0.36, 0.0, 1.84), (0.92, 0.05, 0.14), sign_green)
    s.text_3d(rd_name, (0.36, -0.05, 2.05), 0.16, sign_white, local_yaw=yaw_txt, max_width=0.82, bold=True, depth=0.015)


def build_env(ir, root) -> None:
    pole_silver = ir.mat("FK_E_PoleSilver", "#b5bcc2", kind="metal", rough=0.35, metal=0.58)
    dark_trim = ir.mat("FK_E_DarkTrim", "#2d3238", kind="metal", rough=0.44, metal=0.48)
    lamp_emit = ir.mat("FK_E_LampEmit", "#f6eed8", rough=0.25, emit=0.72)
    sign_blue = ir.mat("FK_E_SignBlue", "#1f4e8c", kind="paint", rough=0.42)
    sign_green = ir.mat("FK_E_SignGreen", "#266847", kind="paint", rough=0.45)
    sign_white = ir.mat("FK_E_SignWhite", "#f0f2f5", kind="paint", rough=0.38)
    util_green = ir.mat("FK_E_UtilCabinet", "#364b3d", kind="metal", rough=0.52, metal=0.30)
    curb_pit = ir.mat("FK_E_TreePitCurb", "#8f8c85", rough=0.76)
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

    # 1. Fengke Rd Twin-arm boulevard lampposts & non-mirrored signs (`local_yaw=0.0` faces South!)
    for wy_l in (-9960.0, -9912.0, -9840.0, -9720.0, -9562.0, -9490.0, -9432.0, -9376.0, -9310.0, -9250.0, -9180.0, -9110.0):
        wx_e = interp_fk(FK_NB_CX, wy_l) + 0.5 * W_MAIN + 0.5 * W_DIV
        wx_w = interp_fk(FK_SB_CX, wy_l) - 0.5 * W_MAIN - 0.5 * W_DIV
        _twin_arm_boulevard_lamp(root, pole_silver, dark_trim, lamp_emit, wx_e, wy_l)
        _twin_arm_boulevard_lamp(root, pole_silver, dark_trim, lamp_emit, wx_w, wy_l)

    _cantilever_sign_gantry(root, pole_silver, sign_blue, sign_white, interp_fk(FK_NB_CX, -9372.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9372.0)
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, interp_fk(FK_NB_CX, -9499.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9499.0, "丰科路", yaw_txt=0.0)
    _bike_lane_sign_and_street_plate(root, pole_silver, sign_blue, sign_green, sign_white, -14135.5, -9876.8, "外环西路", yaw_txt=0.0)

    # 2. Waihuan West Rd Full 885 m Streetlamps, Signal Masts & Overhead Guide Gantries (`Route_01` & `Route_02`!)
    wh_skip_xs = (-14897.1, -14729.0, -14573.0, -14427.7)
    for wx_l in range(-14976, -14140, 34):
        xf = float(wx_l)
        if any(abs(xf - sx) < 16.0 for sx in wh_skip_xs):
            continue
        yc = interp_wh_y(xf)
        _waihuan_streetlamp(root, pole_silver, lamp_emit, xf, yc + 7.9, face_south=True)
        _waihuan_streetlamp(root, pole_silver, lamp_emit, xf + 12.0, interp_wh_y(xf + 12.0) - 7.9, face_south=False)

    # Eastbound directional gantries visible in `Route_01` (`X = -14915`) and `Route_02` (`X = -14162` before Fengke T-junction!)
    _waihuan_direction_gantry(root, pole_silver, sign_blue, sign_white, -14915.0, interp_wh_y(-14915.0) - 8.0, "↑ 外环西路  丰科路", "← 广场南一路 →")
    _waihuan_direction_gantry(root, pole_silver, sign_blue, sign_white, -14162.0, interp_wh_y(-14162.0) - 8.0, "丰科路（南行） ↱", "禁止左转穿越中央带")

    # Signal masts at `广场南一路` (`-14909`), `科技大道` (`-14748`), `九号路` (`-14441`), & Fengke SB T-junction (`-14135`)!
    for sx_w in (-14909.5, -14748.5, -14441.0, -14135.5):
        sy_w = interp_wh_y(sx_w) - 7.8
        lx_s, ly_s = w2l(sx_w, sy_w)
        root.cylinder((lx_s, ly_s, 0.15), (lx_s, ly_s, 5.95), 0.12, dark_trim, 10)
        root.beam((lx_s, ly_s, 5.65), (lx_s, ly_s + 5.8, 5.65), 0.11, 0.11, dark_trim)
        root.box((lx_s - 0.10, ly_s + 3.6, 5.55), (0.24, 0.28, 0.84), dark_trim)

    for wx_u, wy_u in (
        (interp_fk(FK_NB_CX, -9479.0) + 0.5 * W_MAIN + 0.5 * W_DIV, -9479.0),
        (interp_fk(FK_SB_CX, -9482.0) - 0.5 * W_MAIN - 0.5 * W_DIV, -9482.0),
    ):
        ux, uy = w2l(wx_u, wy_u)
        root.box((ux, uy, 0.72), (0.62, 0.95, 1.08), util_green)
        root.box((ux, uy, 0.21), (0.72, 1.05, 0.08), dark_trim)

    # 3. Fengke Rd Central Median Winter Boxwood Hedge Belt (Unbroken across Y=-9886.31 -> prominent in `Route_02`!)
    for wy_h0, wy_h1, fine in ((-9990.0, -9624.0, False), (-9590.0, -9465.0, True), (-9465.0, -9364.0, False), (-9332.0, -9015.0, False)):
        ym = 0.5 * (wy_h0 + wy_h1)
        mx = 0.5 * (interp_fk(FK_SB_CX, ym) + 0.5 * W_MAIN + interp_fk(FK_NB_CX, ym) - 0.5 * W_MAIN)
        lx_m, ly_m = w2l(mx, ym)
        span = wy_h1 - wy_h0
        root.box((lx_m, ly_m, 0.54), (2.35, span, 0.72), hedge_mats[0])
        if fine:
            hx0, hy0 = w2l(mx, wy_h0)
            hedge_fringe(root.child((hx0, hy0, 0.18), math.pi * 0.5), Random(26601), twig, hedge_mats, span, 2.35, 0.74)

    # 4. Continuous Double-Side Roadside Winter Tree Rows & Granite Tree Pits along ENTIRE 885 m Waihuan West Rd (`X=-14992..-14142`)!
    gate_xs = (-14995.0, -14948.0, -14924.5, -14897.1, -14825.0, -14819.5, -14729.0, -14650.5, -14573.0, -14472.5, -14427.7, -14311.0, -14216.5)
    for idx_w, wx_t in enumerate(range(-14990, -14140, 14)):
        xf = float(wx_t)
        if any(abs(xf - gx) < 8.0 for gx in gate_xs):
            continue
        yc = interp_wh_y(xf)
        fine_wh = (-14992.0 <= xf <= -14860.0) or (-14315.0 <= xf <= -14150.0)
        for side_sgn, seed_off in ((1.0, 28100), (-1.0, 28300)):
            ty_w = yc + side_sgn * 8.15
            tx_l, ty_l = w2l(xf, ty_w)
            root.box((tx_l, ty_l, 0.165), (1.28, 1.28, 0.04), curb_pit)
            winter_street_tree(
                root.child((tx_l, ty_l, 0.16)),
                Random(seed_off + idx_w),
                bark,
                twig,
                scale=0.94,
                fine_branches=fine_wh,
                trunk_sides=14 if fine_wh else 9,
                lime=lime,
            )

    # 5. Fengke Rd Main-Service Divider Shrubs, Saplings & Sidewalk Trees (including T-junction framing `Y in [-9960, -9780]`!)
    for idx, wy_t in enumerate([*range(-9960, -9760, 20), *range(-9550, -9220, 16)]):
        wy_f = float(wy_t)
        if abs(wy_f - (-9348.0)) < 15.0 or (-9905.0 <= wy_f <= -9867.0):
            continue
        fine = (-9525.0 <= wy_f <= -9445.0) or (-9925.0 <= wy_f <= -9845.0)
        ex_w = interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + 0.5 * W_DIV
        ex, ey = w2l(ex_w, wy_f)
        winter_street_tree(root.child((ex, ey, 0.18)), Random(26620 + idx), bark, twig, scale=0.84, fine_branches=fine, trunk_sides=14 if fine else 9, lime=lime)
        if -9550.0 <= wy_f < -9232.0 and abs((wy_f + 8.0) - (-9348.0)) > 16.0:
            sx_m, sy_m = w2l(ex_w, wy_f + 8.0)
            root.box((sx_m, sy_m, 0.37), (1.05, 8.6, 0.36), shrub_winter[idx % 3])
            if fine:
                fx0, fy0 = w2l(ex_w, wy_f + 3.7)
                hedge_fringe(root.child((fx0, fy0, 0.18), math.pi * 0.5), Random(26800 + idx), twig, shrub_winter, 8.6, 1.05, 0.38)
        wx_d, wy_d = w2l(interp_fk(FK_SB_CX, wy_f) - 0.5 * W_MAIN - 0.5 * W_DIV, wy_f + 4.0)
        if not (-9905.0 <= wy_f + 4.0 <= -9867.0):
            winter_street_tree(root.child((wx_d, wy_d, 0.18)), Random(26650 + idx), bark, twig, scale=0.88, lime=lime)
        sx_e, sy_e = w2l(interp_fk(FK_NB_CX, wy_f) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 1.1, wy_f + 7.0)
        winter_street_tree(root.child((sx_e, sy_e, 0.15)), Random(26680 + idx), bark, twig, scale=0.95)

    for idx, (px, py, ht, rad) in enumerate((
        (-14092.5, -9484.0, 5.8, 1.55), (-14090.0, -9476.0, 6.4, 1.65),
        (-14091.5, -9462.0, 6.0, 1.55), (-14089.5, -9448.0, 5.6, 1.45),
        (-14933.0, -9856.0, 5.6, 1.45), (-14225.0, -9872.0, 5.8, 1.50),
    )):
        lx_p, ly_p = w2l(px, py)
        evergreen_cypress(root.child((lx_p, ly_p, 0.20)), Random(26710 + idx), bark, pine_mats, height=ht, radius=rad)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="FK_T_")

    nb_yaw = math.pi * 0.5
    sb_yaw = -math.pi * 0.5

    # Keep >= 22 m clear of X = -15000.0 seam, clear of `Route_01` (-14980, -9867) & `Route_02` (-14300, -9889),
    # and keep Waihuan cars off the `path-1` centerline (placed cleanly in ±2.2 m EB/WB lanes at Z = 0.00 m)!
    cars = (
        (-14129.0, -9501.0, sb_yaw, "charcoal_car", False),
        (-14132.5, -9458.0, sb_yaw, "silver_warm", False),
        (-14116.0, -9415.0, nb_yaw, "pearl", False),
        (-14119.6, -9388.0, nb_yaw, "charcoal_car", True),
        (-14112.5, -9318.0, nb_yaw, "silver_warm", False),
        (-14106.2, -9452.0, nb_yaw, "pearl", False),
        # Waihuan West Rd two-way traffic (`Route_01` & `Route_02`!)
        (-14936.0, interp_wh_y(-14936.0) - 2.3, -0.19, "pearl", False),        # EB ahead in `Route_01`
        (-14918.0, interp_wh_y(-14918.0) + 2.3, math.pi - 0.19, "charcoal_car", True),  # WB oncoming in `Route_01`
        (-14862.0, interp_wh_y(-14862.0) - 2.3, -0.04, "silver_warm", False),
        (-14252.0, interp_wh_y(-14252.0) - 2.3, 0.01, "pearl", False),         # EB ahead in `Route_02`
        (-14226.0, interp_wh_y(-14226.0) + 2.3, math.pi + 0.01, "silver_warm", True),   # WB oncoming in `Route_02`
        (-14141.0, -9890.0, 0.01, "charcoal_car", False),                      # Waiting at Fengke T-junction stop line
        (-14115.2, -9872.0, sb_yaw, "pearl", False),                           # SB car on Fengke Rd passing T-junction
        (-14099.2, -9898.0, nb_yaw, "silver_warm", True),                      # NB car behind unbroken Fengke median!
    )
    for wx_c, wy_c, cyaw, col, is_tall in cars:
        lx_c, ly_c = w2l(wx_c, wy_c)
        car(root.child((lx_c, ly_c, 0.0), cyaw), m, m[col], tall=is_tall)

    for wx_r, wy_r, ryaw, bike_col, coat_col in (
        (interp_fk(FK_NB_CX, -9474.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 1.25, -9474.0, nb_yaw, "blue", "ink"),
        (interp_fk(FK_NB_CX, -9422.0) + 0.5 * W_MAIN + W_DIV + W_SERVICE - 1.15, -9422.0, nb_yaw, "charcoal_car", "clay"),
        (-14946.0, interp_wh_y(-14946.0) - 5.5, -0.19, "blue", "ink"),
        (-14262.0, interp_wh_y(-14262.0) - 5.5, 0.01, "red", "clay"),
    ):
        rx, ry = w2l(wx_r, wy_r)
        cycle(root.child((rx, ry, 0.0), ryaw), m, m[bike_col], electric=True, rider=m[coat_col], basket=True)

    bike_colors = (m["red"], m["honey"], m["sun"], m["red"])
    for idx_b in range(24):
        wy_b = -9508.5 + idx_b * 1.42
        if -9505.5 <= wy_b <= -9499.0:
            continue
        wx_b = interp_fk(FK_NB_CX, wy_b) + 0.5 * W_MAIN + W_DIV + W_SERVICE + 0.68
        lx_b, ly_b = w2l(wx_b, wy_b)
        cycle(root.child((lx_b, ly_b, 0.15), math.pi + 0.08 * ((idx_b % 3) - 1)), m, bike_colors[idx_b % len(bike_colors)], electric=False, rider=None, basket=True)

    for pidx, (wx_p, wy_p, pyaw, coat, tr) in enumerate((
        (-14099.6, -9466.0, sb_yaw, "ink", "ink"),
        (-14098.8, -9465.2, sb_yaw, "charcoal_car", "denim"),
        (-14099.2, -9492.0, nb_yaw, "clay", "ink"),
        (-14940.0, interp_wh_y(-14940.0) - 8.8, 0.0, "ink", "denim"),
        (-14242.0, interp_wh_y(-14242.0) + 8.8, math.pi, "clay", "ink"),
    )):
        lx_p, ly_p = w2l(wx_p, wy_p)
        pedestrian(root.child((lx_p, ly_p, 0.15), pyaw), m, m[coat], m[tr], index=pidx, winter=True)
