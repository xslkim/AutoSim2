"""BJ12 H02 `shangdi-five`: `BD_008 H02-TC` South 4th-St Tree Pits, Overhead Blue Street Sign, Courtyard Cars & `BD_010 H02-LJ` 6th St Poles."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import (
    E_COS,
    INFO_EAST_PTS,
    INFO_WEST_PTS,
    N5E,
    ORIGIN,
    P4_0,
    P5_0,
    P5_1,
    SD4_EAST_SEG,
    T5E,
    W_COS,
    YAW4,
    YAW5,
    YAW5E,
    x_on_polyline_at_y,
)


def _pose_on_sd4(dist_m: float, lat_left_m: float) -> tuple[float, float, float]:
    p0 = SD4_EAST_SEG.interpolate(max(0.0, dist_m - 1.5))
    p1 = SD4_EAST_SEG.interpolate(min(SD4_EAST_SEG.length, dist_m + 1.5))
    pc = SD4_EAST_SEG.interpolate(dist_m)
    dx, dy = p1.x - p0.x, p1.y - p0.y
    ln = max(1e-6, math.hypot(dx, dy))
    tx, ty = dx / ln, dy / ln
    nx_l, ny_l = -ty, tx
    return pc.x + lat_left_m * nx_l, pc.y + lat_left_m * ny_l, math.atan2(-ty, -tx)


def _campus_cctv_lamp(scope, pole_mat: int, white_mat: int, emit_mat: int, s_pos: float, v_pos: float, has_cam: bool = False) -> None:
    p = scope.child((s_pos, v_pos, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 8.6), 0.105, pole_mat, 10, r2=0.065)
    reach = 1.65 if v_pos < 0 else -1.65
    p.cylinder((0.0, 0.0, 8.2), (0.0, reach, 8.95), 0.042, pole_mat, 8, r2=0.030)
    p.box((0.0, reach, 8.96), (0.24, 0.48, 0.08), pole_mat)
    p.box((0.0, reach, 8.91), (0.18, 0.38, 0.02), emit_mat)
    if has_cam:
        p.box((0.0, 0.0, 4.15), (0.34, 0.26, 0.56), white_mat)
        p.beam((0.0, 0.0, 6.25), (0.0, 0.72 * reach, 6.25), 0.06, 0.06, pole_mat)
        p.cylinder((0.0, 0.65 * reach, 6.22), (0.0, 0.65 * reach, 6.02), 0.09, white_mat, 10)


def _blue_street_sign_5th(scope, galv: int, blue_mat: int, white_mat: int, s_pos: float, v_pos: float) -> None:
    sc = scope.child((s_pos, v_pos, 0.15), math.pi * 0.5)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.8), 0.12, galv, 10)
    sc.beam((0.0, 0.0, 5.4), (3.6, 0.0, 5.4), 0.12, 0.12, galv)
    sc.beam((0.0, 0.0, 4.2), (3.6, 0.0, 4.2), 0.10, 0.10, galv)
    sc.box((2.2, -0.05, 4.8), (2.8, 0.06, 1.55), blue_mat)
    sc.text_3d("上地五街 ↑", (2.2, -0.10, 5.15), 0.24, white_mat, local_yaw=0.0, max_width=2.4, bold=True, depth=0.02)
    sc.text_3d("创业路 →", (2.2, -0.10, 4.50), 0.22, white_mat, local_yaw=0.0, max_width=2.4, bold=True, depth=0.02)


def _blue_portal_sign_4th(s4_scope, dark_pole: int, blue_mat: int, white_mat: int, d_pos: float) -> None:
    """Overhead dark-grey cantilever/portal directional sign on Shangdi 4th St (`蓝色路牌`, `BD_008 H02-TC-F/R`!).

    Clear vertical headroom `Z = 5.45 m >> 4.2 m` (`sd4` clearance envelope), posts strictly on sidewalks (`v = ±5.95 m`).
    """
    sc = s4_scope.child((d_pos, 0.0, 0.15), 0.0)
    for v_leg in (-5.95, 5.95):
        sc.cylinder((0.0, v_leg, 0.0), (0.0, v_leg, 6.25), 0.12, dark_pole, 10)
    sc.beam((0.0, -5.95, 6.05), (0.0, 5.95, 6.05), 0.13, 0.13, dark_pole)
    sc.beam((0.0, -5.95, 5.35), (0.0, 5.95, 5.35), 0.11, 0.11, dark_pole)
    # Eastbound-facing (`BJ11_H02_01` / `H02-TC-F`) & Westbound-facing (`BJ11_H02_02` / `sd4` / `H02-TC-R`) blue boards!
    sc.box((-0.07, -2.6, 5.75), (0.05, 3.8, 1.85), blue_mat)
    sc.text_3d("东 上地四街", (-0.11, -2.6, 6.22), 0.26, white_mat, local_yaw=-0.5 * math.pi, max_width=3.4, bold=True, depth=0.02)
    sc.text_3d("← 创业路 →", (-0.11, -2.6, 5.52), 0.23, white_mat, local_yaw=-0.5 * math.pi, max_width=3.4, bold=True, depth=0.02)

    sc.box((0.07, 2.6, 5.75), (0.05, 3.8, 1.85), blue_mat)
    sc.text_3d("西 上地四街", (0.11, 2.6, 6.22), 0.26, white_mat, local_yaw=0.5 * math.pi, max_width=3.4, bold=True, depth=0.02)
    sc.text_3d("← 信息路 →", (0.11, 2.6, 5.52), 0.23, white_mat, local_yaw=0.5 * math.pi, max_width=3.4, bold=True, depth=0.02)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    s5 = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    s5e = root.child((P5_1[0] - ox, P5_1[1] - oy, 0.0), YAW5E)
    s4 = root.child((P4_0[0] - ox, P4_0[1] - oy, 0.0), YAW4)

    bark = ir.mat("SD5_E_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SD5_E_Twig", "#6d6254", rough=0.84)
    lime = ir.mat("SD5_E_Lime", "#e4e3dc", rough=0.82)
    yellow_band = ir.mat("SD5_E_TreeBandYel", "#d5a326", kind="paint", rough=0.58)
    soil = ir.mat("SD5_E_Soil", "#433a30", rough=0.93)
    shrub_mats = (
        ir.mat("SD5_E_Shrub0", "#2d3b23", kind="leaf", rough=0.84),
        ir.mat("SD5_E_Shrub1", "#3a4b2c", kind="leaf", rough=0.80),
        ir.mat("SD5_E_Shrub2", "#485c37", kind="leaf", rough=0.77),
    )
    galv = ir.mat("SD5_E_Galv", "#b2b8bf", kind="metal", rough=0.34, metal=0.68)
    dark_pole = ir.mat("SD5_E_DarkPole", "#34393f", kind="metal", rough=0.42, metal=0.52)
    sign_back = ir.mat("SD5_E_SignBack", "#8a9096", kind="metal", rough=0.45, metal=0.48)
    sign_blue = ir.mat("SD5_E_SignBlue", "#1c5ba8", kind="paint", rough=0.34)
    sign_red = ir.mat("SD5_E_SignRed", "#c63028", kind="paint", rough=0.36, emit=0.18)
    sign_orange = ir.mat("SD5_E_SignOrange", "#d95b26", kind="paint", rough=0.38)
    sign_white = ir.mat("SD5_E_SignWhite", "#f1f1ec", kind="paint", rough=0.34)
    lamp_emit = ir.mat("SD5_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. Shangdi 5th St Lacy Winter Street Trees (`100%` preserved!)
    for idx, s_t in enumerate((26.0, 38.0, 67.5, 78.5, 90.0, 102.0, 114.5, 127.0)):
        near = 35.0 <= s_t <= 95.0
        tsc = s5.child((s_t, 6.6, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.10, 1.10, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 0.95), (0.0, 0.0, 1.08), 0.18, yellow_band, 12)
        winter_street_tree(tsc, Random(62100 + idx), bark, twig, scale=1.06 if near else 0.96, fine_branches=near, trunk_sides=14 if near else 9)

    for idx, s_t in enumerate((35.0, 47.0, 58.5, 70.5, 82.5, 94.5, 107.0, 120.0, 133.0)):
        near = 44.0 <= s_t <= 96.0
        tsc = s5.child((s_t, -6.5, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.10, 1.10, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 0.95), (0.0, 0.0, 1.08), 0.18, yellow_band, 12)
        winter_street_tree(tsc, Random(62200 + idx), bark, twig, scale=1.10 if near else 0.98, fine_branches=near, trunk_sides=14 if near else 9)

    for idx, se_t in enumerate((14.0, 26.0, 37.5)):
        for v_et in (-6.6, 6.6):
            wx_et = P5_1[0] + se_t * T5E[0] + v_et * N5E[0]
            if wx_et <= -13005.0:
                tsc = s5e.child((se_t, v_et, 0.15))
                tsc.box((0.0, 0.0, 0.015), (1.10, 1.10, 0.03), soil)
                tsc.cylinder((0.0, 0.0, 0.95), (0.0, 0.0, 1.08), 0.18, yellow_band, 12)
                winter_street_tree(tsc, Random(62300 + idx * 2 + (1 if v_et > 0 else 0)), bark, twig, scale=0.96, fine_branches=True, trunk_sides=12)

    for ks_b in range(16):
        sb_pos = 48.0 + ks_b * 4.2
        if sb_pos <= 132.0 and not (81.5 <= sb_pos <= 89.5):
            s5.cylinder((sb_pos, -8.35, 0.15), (sb_pos, -8.35, 0.78), 0.58, shrub_mats[ks_b % 3], 10, r2=0.46)

    # 2. Streetlamps, Signs & Telecom Monopole
    _campus_cctv_lamp(s5, galv, sign_white, lamp_emit, 57.4, -6.1, has_cam=True)
    for sl_p in (28.0, 86.0, 115.0):
        _campus_cctv_lamp(s5, galv, sign_white, lamp_emit, sl_p, -6.1, has_cam=(sl_p == 86.0))
        _campus_cctv_lamp(s5, galv, sign_white, lamp_emit, sl_p + 10.0, 6.1, has_cam=False)
    _campus_cctv_lamp(s5e, galv, sign_white, lamp_emit, 22.0, -6.1, has_cam=False)
    _campus_cctv_lamp(s5e, galv, sign_white, lamp_emit, 30.0, 6.1, has_cam=False)

    fg_sign = s5.child((43.8, 5.65, 0.15), -0.18)
    fg_sign.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.45), 0.055, galv, 10)
    fg_sign.beam((0.0, 0.0, 3.22), (0.95, 0.0, 3.22), 0.05, 0.05, galv)
    fg_sign.box((0.46, 0.0, 2.76), (0.88, 0.05, 0.78), sign_back)
    fg_sign.box((0.46, -0.03, 2.76), (0.82, 0.02, 0.72), sign_blue)
    fg_sign.box((0.0, 0.0, 1.92), (0.74, 0.05, 0.54), sign_back)

    mast = root.child((-13176.0 - ox, 14382.0 - oy, 0.14))
    mast.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 29.5), 0.34, galv, 12, r2=0.18)
    for zm_a in (25.8, 28.2):
        for ang_m in (0.0, 2.094, 4.189):
            mast.box((0.52 * math.cos(ang_m), 0.52 * math.sin(ang_m), zm_a), (0.18, 0.24, 1.65), sign_white)

    sp_post = s5.child((45.8, 12.2, 0.14), 0.0)
    sp_post.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.35), 0.038, galv, 8)
    sp_post.cylinder((0.0, -0.04, 2.18), (0.0, 0.04, 2.18), 0.22, sign_blue, 14)
    sp_post.cylinder((0.0, -0.04, 1.72), (0.0, 0.04, 1.72), 0.22, sign_red, 14)
    sp_post.cylinder((0.0, -0.05, 1.72), (0.0, 0.05, 1.72), 0.16, sign_white, 14)

    _blue_street_sign_5th(s5, galv, sign_blue, sign_white, 108.0, -5.9)

    # 3. Median Shrubs/Cedars + `BD_010 H02-LJ` 6th St Clipped Evergreen Median Hedge, Festive-Lantern Poles & `上地六街` Sign!
    med_s_yaw = math.atan2(14034.0 - 14000.0, x_on_polyline_at_y(INFO_WEST_PTS, 14034.0) - x_on_polyline_at_y(INFO_WEST_PTS, 14000.0))
    mx_s0 = 0.5 * (x_on_polyline_at_y(INFO_WEST_PTS, 14002.5) + 5.0 / W_COS + x_on_polyline_at_y(INFO_EAST_PTS, 14002.5) - 5.0 / E_COS)
    ms_sc = root.child((mx_s0 - ox, 14002.5 - oy, 0.19), med_s_yaw)
    for vy_h in (-2.30, 2.30):
        ms_sc.box((15.5, vy_h, 0.34), (29.5, 1.02, 0.68), shrub_mats[0])

    # Clipped evergreen boxwood median shrub beds approaching & north of 6th St (`BD_010 H02-LJ-F/R` foreground left/right!)
    for y_mh in (14548.0, 14624.0):
        mx_h = 0.5 * (x_on_polyline_at_y(INFO_WEST_PTS, y_mh) + 5.0 / W_COS + x_on_polyline_at_y(INFO_EAST_PTS, y_mh) - 5.0 / E_COS)
        mh_sc = root.child((mx_h - ox, y_mh - oy, 0.19), med_s_yaw)
        mh_sc.box((0.0, 0.0, 0.38), (38.0, 5.4, 0.76), shrub_mats[1])

    # 6th St x Information Rd Corner Silver Festive-Lantern Lamps, Blue `上地六街` Road Sign & Yellow-Black Bollards (`BD_010 H02-LJ`!)
    xe_lj = x_on_polyline_at_y(INFO_EAST_PTS, 14569.0) + 9.45 / E_COS
    lj_lamp = root.child((xe_lj - ox, 14569.0 - oy, 0.15), med_s_yaw)
    lj_lamp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.8), 0.13, galv, 10, r2=0.075)
    lj_lamp.cylinder((0.0, 0.0, 9.2), (0.0, 2.1, 10.1), 0.045, galv, 8)
    for zl_6 in (5.2, 5.8, 6.4):
        lj_lamp.cylinder((0.0, 0.36, zl_6 - 0.18), (0.0, 0.36, zl_6 + 0.18), 0.22, sign_red, 10)
    lj_lamp.box((-1.8, -0.35, 2.45), (0.06, 1.35, 0.48), sign_blue)
    lj_lamp.text_3d("上地六街", (-1.85, -0.35, 2.45), 0.20, sign_white, local_yaw=-0.5 * math.pi, max_width=1.2, bold=True, depth=0.015)

    for wy_bl6 in (14566.5, 14568.5, 14570.5, 14608.0, 14610.0, 14612.0):
        bx6 = x_on_polyline_at_y(INFO_EAST_PTS, wy_bl6) + 9.25 / E_COS
        root.cylinder((bx6 - ox, wy_bl6 - oy, 0.15), (bx6 - ox, wy_bl6 - oy, 0.78), 0.075, yellow_band, 8)

    for idx, wy_m in enumerate((14011.0, 14025.0, 14074.0, 14150.0, 14230.0, 14290.0, 14388.0, 14485.0, 14658.0, 14775.0, 14925.0, 14975.0)):
        mx_c = 0.5 * (x_on_polyline_at_y(INFO_WEST_PTS, wy_m) + 5.0 / W_COS + x_on_polyline_at_y(INFO_EAST_PTS, wy_m) - 5.0 / E_COS)
        evergreen_cypress(root.child((mx_c - ox, wy_m - oy, 0.18)), Random(62400 + idx), bark, shrub_mats, height=7.8, radius=1.65)

    # 4. Polyline-Aligned Information Rd West & East Sidewalk Winter Tree Belts
    for idx, wy_i in enumerate(range(14010, 14980, 18)):
        if any(a <= wy_i <= b for a, b in ((14030, 14062), (14190, 14210), (14298, 14338), (14410, 14426), (14468, 14490), (14568, 14612), (14690, 14712), (14830, 14880))):
            continue
        wx_w = x_on_polyline_at_y(INFO_WEST_PTS, float(wy_i)) - 10.35 / W_COS
        wx_e = x_on_polyline_at_y(INFO_EAST_PTS, float(wy_i)) + 10.35 / E_COS
        near_seam = wy_i <= 14090 or wy_i >= 14920
        tw = root.child((wx_w - ox, float(wy_i) - oy, 0.15))
        tw.box((0.0, 0.0, 0.015), (1.12, 1.12, 0.03), soil)
        tw.cylinder((0.0, 0.0, 1.00), (0.0, 0.0, 1.12), 0.18, yellow_band, 12)
        winter_street_tree(tw, Random(62500 + idx), bark, twig, scale=0.96, fine_branches=near_seam, trunk_sides=12 if near_seam else 9, lime=lime)
        if wx_e <= -13005.0:
            te = root.child((wx_e - ox, float(wy_i) - oy, 0.15))
            te.box((0.0, 0.0, 0.015), (1.12, 1.12, 0.03), soil)
            te.cylinder((0.0, 0.0, 1.00), (0.0, 0.0, 1.12), 0.18, yellow_band, 12)
            winter_street_tree(te, Random(62600 + idx), bark, twig, scale=0.96, fine_branches=near_seam, trunk_sides=12 if near_seam else 9, lime=lime)

    # 5. Shangdi 4th St NORTH (`H02-CX`) & SOUTH (`BD_008 H02-TC`) Tree Pits, Bollards, Overhead Blue Street Sign & Cabinets!
    # North verge trees (`lat_left = +8.05 m`)
    for idx, d_t4 in enumerate((16.0, 26.5, 37.0, 47.5, 57.5)):
        wx_s4, wy_s4, _ = _pose_on_sd4(d_t4, lat_left_m=8.05)
        if wx_s4 <= -13003.5:
            t4 = root.child((wx_s4 - ox, wy_s4 - oy, 0.15))
            t4.box((0.0, 0.0, 0.015), (1.08, 1.08, 0.03), soil)
            t4.cylinder((0.0, 0.0, 0.98), (0.0, 0.0, 1.12), 0.18, yellow_band, 12)
            winter_street_tree(t4, Random(62800 + idx), bark, twig, scale=1.02, fine_branches=True, trunk_sides=12)

    # South sidewalk tree pits (`BD_008 H02-TC-F/R`: `红砖人行道内侧绿篱带内嵌乔木树池，树干裹黄带`, skipping driveway `29..38`!)
    for idx_st, d_st4 in enumerate((17.5, 25.5, 42.5, 51.5)):
        wx_ss4, wy_ss4, _ = _pose_on_sd4(d_st4, lat_left_m=-7.85)
        if wx_ss4 <= -13004.2:
            ts4 = root.child((wx_ss4 - ox, wy_ss4 - oy, 0.15))
            ts4.box((0.0, 0.0, 0.018), (1.15, 1.15, 0.036), soil)
            ts4.cylinder((0.0, 0.0, 0.98), (0.0, 0.0, 1.14), 0.185, yellow_band, 12)
            winter_street_tree(ts4, Random(62920 + idx_st), bark, twig, scale=1.05, fine_branches=True, trunk_sides=12, lime=lime)

    # Both-side short grey galvanized sidewalk bollards (`v = +5.65 m` north & `v = -5.65 m` south, skipping driveway!)
    for d_bp4 in range(18, 58, 5):
        bx4, by4, _ = _pose_on_sd4(float(d_bp4), lat_left_m=5.65)
        if bx4 <= -13001.5:
            root.cylinder((bx4 - ox, by4 - oy, 0.15), (bx4 - ox, by4 - oy, 0.82), 0.055, galv, 8)
        if not (28 <= d_bp4 <= 39):
            bxs, bys, _ = _pose_on_sd4(float(d_bp4), lat_left_m=-5.65)
            if bxs <= -13001.5:
                root.cylinder((bxs - ox, bys - oy, 0.15), (bxs - ox, bys - oy, 0.82), 0.055, galv, 8)

    # South curb white electrical box (`H02-TC-R` left foreground!) + Blue `P` courtyard parking sign + Overhead Blue Street Sign (`蓝色路牌`)!
    s4.box((39.5, -6.15, 0.56), (0.68, 0.52, 0.84), sign_white)
    s4.cylinder((38.8, -8.35, 0.15), (38.8, -8.35, 2.35), 0.038, galv, 8)
    s4.box((38.8, -8.35, 2.15), (0.04, 0.44, 0.58), sign_blue)
    _blue_portal_sign_4th(s4, dark_pole, sign_blue, sign_white, d_pos=24.8)

    ux4, uy4, uyaw4 = _pose_on_sd4(24.0, lat_left_m=5.85)
    ub = root.child((ux4 - ox, uy4 - oy, 0.15), uyaw4)
    ub.box((0.0, 0.0, 0.42), (0.72, 0.48, 0.84), sign_back)
    ub.box((0.0, 0.0, 0.86), (0.78, 0.54, 0.05), galv)
    px4, py4, pyaw4 = _pose_on_sd4(21.5, lat_left_m=5.75)
    ps4 = root.child((px4 - ox, py4 - oy, 0.15), pyaw4)
    ps4.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.55), 0.038, galv, 8)
    ps4.box((0.0, -0.04, 2.15), (0.52, 0.03, 0.92), sign_orange)
    ps4.text_3d("P", (0.0, -0.07, 2.40), 0.24, sign_white, local_yaw=0.0, max_width=0.4, bold=True, depth=0.015)

    for idx, (wx_c4, wy_c4) in enumerate(((-13049.5, 14072.0), (-13044.0, 14075.5))):
        evergreen_cypress(root.child((wx_c4 - ox, wy_c4 - oy, 0.14)), Random(62850 + idx), bark, shrub_mats, height=7.0, radius=1.50)

    for idx, wy_cy in enumerate(range(14310, 14885, 26)):
        if any(a <= wy_cy <= b for a, b in ((14326, 14348), (14370, 14402), (14492, 14518), (14640, 14670))):
            continue
        t_cy = (wy_cy - 14283.769) / (14908.314 - 14283.769)
        wx_cy = -13000.0 + t_cy * (-13282.574 - (-13000.0))
        for dx_s in (-7.4, 7.4):
            if wx_cy + dx_s <= -13005.5:
                winter_street_tree(root.child((wx_cy + dx_s - ox, float(wy_cy) - oy, 0.15)), Random(62700 + idx * 2 + (1 if dx_s > 0 else 0)), bark, twig, scale=0.92)


def build_traffic(ir, root) -> None:
    """Grounded 14-vehicle fleet (`sd4_fixed` & `sd4_traffic` `0` bad/hits, `traffic.json` `0` issues/warnings!)."""
    ox, oy, _ = ORIGIN
    s5 = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    s5e = root.child((P5_1[0] - ox, P5_1[1] - oy, 0.0), YAW5E)
    s4 = root.child((P4_0[0] - ox, P4_0[1] - oy, 0.0), YAW4)
    tm = traffic_palette(ir, prefix="SD5_T_")

    car(s5.child((53.6, -4.05, 0.0), 0.0), tm, tm["pearl"], tall=False)
    car(s5.child((33.8, 3.82, 0.0), 0.0), tm, tm["charcoal_car"], tall=True)
    car(s5.child((72.8, 3.82, 0.0), 0.0), tm, tm["slate"], tall=True)
    car(s5.child((96.0, 3.82, 0.0), 0.0), tm, tm["pearl"], tall=False)
    car(s5.child((114.0, -0.35, 0.0), 0.0), tm, tm["charcoal_car"], tall=False)

    car(s5e.child((24.0, -3.5, 0.0), 0.0), tm, tm["pearl"], tall=False)

    car(s5.child((56.2, 18.5, 0.14), -math.pi * 0.50), tm, tm["blue"], tall=False)
    car(s5.child((59.6, 18.6, 0.14), -math.pi * 0.50), tm, tm["silver_warm"], tall=True)

    # 4th St NORTH-curb parallel parked white sedan (`H02-CX-F/R`) + NORTH internal courtyard lane dark sedan
    p4_x, p4_y, p4_yaw = _pose_on_sd4(36.0, lat_left_m=3.98)
    car(root.child((p4_x - ox, p4_y - oy, 0.0), p4_yaw), tm, tm["pearl"], tall=False)
    cy4_x, cy4_y, cy4_yaw = _pose_on_sd4(42.0, lat_left_m=12.20)
    car(root.child((cy4_x - ox, cy4_y - oy, 0.144), cy4_yaw), tm, tm["charcoal_car"], tall=False)

    # `BD_008 H02-TC-F`: Executive black sedan parked inside the SOUTH tech complex perpendicular courtyard bay
    # (`d = 24.8, v = -12.35`, perpendicular `0.5*pi` yaw, `> 2.0 m` clear of hedge, boom gate & building!)
    car(s4.child((23.5, -12.35, 0.142), 0.5 * math.pi), tm, tm["charcoal_car"], tall=False)

    cy_sb_yaw = math.radians(90.0 - 155.53)
    car(root.child((-13032.8 - ox, 14353.0 - oy, 0.0), cy_sb_yaw), tm, tm["silver_warm"], tall=False)

    cycle(s5.child((64.8, 5.45, 0.15), 0.35), tm, tm["blue"], electric=False, rider=None)
    cycle(s5.child((65.9, 5.55, 0.15), -0.25), tm, tm["sun"], electric=False, rider=None)
    pedestrian(s5.child((61.8, -7.05, 0.15), 0.0), tm, tm["ink"], tm["ink"], index=0, winter=True)
    pedestrian(s5.child((79.0, 6.8, 0.15), math.pi), tm, tm["clay"], tm["denim"], index=2, winter=True)
    pedestrian(s4.child((46.0, -7.25, 0.15), math.pi), tm, tm["olive"], tm["ink"], index=1, winter=True)

    nb_yaw = math.radians(113.44)
    car(root.child((x_on_polyline_at_y(INFO_EAST_PTS, 14286.0) + 0.40 / E_COS - ox, 14286.0 - oy, 0.0), nb_yaw), tm, tm["pearl"], tall=True)
    car(root.child((x_on_polyline_at_y(INFO_WEST_PTS, 14068.0) - 4.00 / W_COS - ox, 14068.0 - oy, 0.0), math.radians(-65.75)), tm, tm["silver_warm"], tall=False)
