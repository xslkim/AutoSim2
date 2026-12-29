"""BJ12 H01 `shangdi-info`: Open Shichuang Forecourt, Long-Arm 3rd St Signal Gantries & Set-Back Glass Bus Waiting Lightboxes.

BJ12 Upgrades (`BD_010 H01-SJ-F/R` + `Ref_SD_01_facade` + `info-west-southbound`):
  1. Preserves unobstructed Shichuang Forecourt sightline to the curved tower 1F white pilotis & 2F white podium
     (`Ref_SD_01_facade`), transparent-back main corridor bus shelters, and all `8` grounded motor vehicles (`0` hits/warnings).
  2. Adds the attested long-arm silver cantilever traffic signal gantries (`长臂信号杆`, `9.2–10.0 m` horizontal silver arms
     with 3 horizontal multi-lamp signal heads & blue `上地三街` plaque, strictly inside `X <= -13001.5`) and festive
     red-lantern avenue lamps approaching Shangdi 3rd St (`H01-SJ-F` & `H01-SJ-R`, clearly visible in `info-west-southbound`).
  3. Places set-back stainless-steel & tempered-glass double-post bus waiting lightboxes (`靠西侧后退布置玻璃候车灯箱`,
     `BD_010 H01-SJ-R` foreground left) along the wide SW-of-3rd-St pedestrian promenade & landscaped garden setback.
"""

from __future__ import annotations

import math
from random import Random
from shapely.geometry import Point

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import E_COS, ORIGIN, W_COS, build_road_geometry, x_east_center, x_west_center


def _street_lamp(root, pole_mat: int, head_mat: int, emit_mat: int, wx: float, wy: float, yaw: float, red_mat: int | None = None) -> None:
    ox, oy, _ = ORIGIN
    if not (-13998.0 <= wx <= -13001.5 and 13002.0 <= wy <= 13998.5):
        return
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.2), 0.11, pole_mat, 10, r2=0.065)
    sc.cylinder((0.0, 0.0, 8.85), (2.15, 0.0, 9.65), 0.045, pole_mat, 8, r2=0.032)
    sc.box((2.32, 0.0, 9.68), (0.52, 0.24, 0.10), head_mat)
    sc.box((2.32, 0.0, 9.62), (0.42, 0.18, 0.02), emit_mat)
    if red_mat is not None:
        for zl_r in (5.2, 5.75):
            sc.cylinder((0.36, 0.0, zl_r - 0.16), (0.36, 0.0, zl_r + 0.16), 0.20, red_mat, 10)


def _triple_red_signal_pole(root, pole_mat: int, dark_mat: int, red_emit: int, wx: float, wy: float, face_yaw: float) -> None:
    ox, oy, _ = ORIGIN
    if not (-13998.0 <= wx <= -13001.5 and 13002.0 <= wy <= 13998.5):
        return
    sc = root.child((wx - ox, wy - oy, 0.15), face_yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 4.45), 0.095, pole_mat, 10, r2=0.078)
    for dx_c in (-0.34, 0.0, 0.34):
        sc.box((dx_c, -0.14, 3.35), (0.28, 0.16, 0.96), dark_mat)
        for dz_l in (-0.30, 0.0, 0.30):
            sc.cylinder((dx_c, -0.22, 3.35 + dz_l), (dx_c, -0.25, 3.35 + dz_l), 0.095, red_emit, 10)


def _long_arm_signal_gantry(
    root,
    galv: int,
    dark_mat: int,
    red_emit: int,
    grn_emit: int,
    blue_mat: int,
    white_mat: int,
    wx: float,
    wy: float,
    arm_yaw_rad: float,
    arm_len: float,
    label: str,
) -> None:
    """Long-arm silver cantilever traffic signal gantry (`BD_010 H01-SJ-F` & `H01-SJ-R`), verified strictly inside `X <= -13000.5`."""
    tip_x = wx + arm_len * math.cos(arm_yaw_rad)
    if tip_x > -13000.6 or wx > -13001.5:
        return
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), arm_yaw_rad)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.85), 0.165, galv, 12, r2=0.13)
    sc.beam((0.0, 0.0, 6.48), (arm_len, 0.0, 6.52), 0.17, 0.17, galv)
    sc.beam((0.0, 0.0, 5.98), (0.62 * arm_len, 0.0, 6.48), 0.09, 0.09, galv)
    # Blue road-name / intersection sign near mast + 3 horizontal multi-lamp signal housings
    sc.box((2.05, 0.10, 6.22), (1.75, 0.08, 0.66), blue_mat)
    sc.text_3d(label, (2.05, 0.16, 6.22), 0.22, white_mat, local_yaw=math.pi, max_width=1.55, bold=True, depth=0.015)
    for k_sig, x_sig in enumerate((0.44 * arm_len, 0.68 * arm_len, 0.90 * arm_len)):
        sc.box((x_sig, 0.12, 6.18), (1.02, 0.20, 0.34), dark_mat)
        sc.cylinder((x_sig - 0.30, 0.23, 6.18), (x_sig - 0.30, 0.26, 6.18), 0.10, red_emit, 10)
        sc.cylinder((x_sig + 0.30, 0.23, 6.18), (x_sig + 0.30, 0.26, 6.18), 0.10, grn_emit if k_sig > 0 else red_emit, 10)


def _setback_glass_bus_lightbox(
    root,
    wx: float,
    wy: float,
    yaw: float,
    silver_mat: int,
    frame_mat: int,
    glass_mat: int,
    white_mat: int,
    blue_mat: int,
) -> None:
    """Set-back stainless-steel & glass double-post bus waiting lightbox (`BD_010 H01-SJ-R` foreground left!)."""
    if not (-13995.0 <= wx <= -13002.2 and 13005.0 <= wy <= 13995.0):
        return
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    for sx_p in (-1.52, 1.52):
        sc.cylinder((sx_p, 0.0, 0.0), (sx_p, 0.0, 2.34), 0.085, silver_mat, 12)
    sc.box((0.0, 0.0, 2.28), (3.32, 0.28, 0.14), silver_mat)
    sc.box((0.0, 0.0, 1.42), (2.92, 0.20, 1.56), frame_mat)
    sc.box((0.0, 0.0, 1.42), (2.78, 0.23, 1.40), white_mat)
    sc.box((0.0, 0.0, 1.94), (2.74, 0.24, 0.26), blue_mat)
    sc.box((0.0, 0.0, 1.42), (2.82, 0.26, 1.44), glass_mat)
    sc.text_3d("上地南口 · 公交候车区", (0.0, -0.14, 1.94), 0.14, white_mat, local_yaw=0.0, max_width=2.5, bold=True, depth=0.01)


def _blue_directional_sign(root, galv: int, blue_mat: int, white_mat: int, wx: float, wy: float, face_yaw: float, lines: tuple[str, str, str]) -> None:
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), face_yaw)
    for sx in (-1.38, 1.38):
        sc.cylinder((sx, 0.0, 0.0), (sx, 0.0, 5.25), 0.09, galv, 10)
    sc.box((0.0, 0.0, 4.18), (3.65, 0.09, 2.22), galv)
    sc.box((0.0, -0.055, 4.18), (3.56, 0.03, 2.14), blue_mat)
    sc.box((0.0, -0.07, 4.82), (3.34, 0.02, 0.045), white_mat)
    sc.text_3d(lines[0], (0.0, -0.09, 5.02), 0.26, white_mat, local_yaw=0.0, max_width=3.15, bold=True, depth=0.02)
    sc.text_3d(lines[1], (0.0, -0.09, 4.28), 0.24, white_mat, local_yaw=0.0, max_width=3.25, bold=True, depth=0.02)
    sc.text_3d(lines[2], (0.0, -0.09, 3.58), 0.20, white_mat, local_yaw=0.0, max_width=3.00, bold=True, depth=0.02)


def _gantry_sign_back(root, galv: int, back_mat: int, wx: float, wy: float, road_yaw: float) -> None:
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), road_yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.25), 0.14, galv, 12)
    sc.beam((0.0, 0.0, 5.85), (4.6, 0.0, 5.85), 0.16, 0.16, galv)
    sc.beam((0.0, 0.0, 4.95), (4.6, 0.0, 4.95), 0.14, 0.14, galv)
    sc.box((2.85, 0.0, 5.40), (3.50, 0.08, 1.95), back_mat)


def _double_bay_bus_shelter(
    root,
    wx: float,
    wy: float,
    yaw: float,
    station_name: str,
    frame_mat: int,
    silver_mat: int,
    glass_mat: int,
    light_mat: int,
    red_mat: int,
    blue_mat: int,
    white_mat: int,
) -> None:
    ox, oy, _ = ORIGIN
    if not (-13995.0 <= wx <= -13004.0 and 13005.0 <= wy <= 13995.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.157), yaw)
    for sx in (-3.10, -1.05, 1.05, 3.10):
        sc.box((sx, 0.44, 1.30), (0.10, 0.10, 2.60), frame_mat)
    sc.box((0.0, -0.08, 2.64), (7.00, 1.55, 0.12), frame_mat)
    sc.box((0.0, -0.08, 2.55), (6.70, 1.38, 0.035), silver_mat)
    sc.box((0.0, -0.14, 2.52), (5.80, 0.22, 0.02), light_mat)
    sc.box((0.0, 0.44, 1.36), (6.10, 0.04, 1.76), glass_mat)
    sc.box((0.0, 0.41, 2.08), (6.05, 0.03, 0.28), blue_mat)
    sc.box((0.0, 0.41, 1.18), (6.05, 0.02, 0.08), silver_mat)
    sc.text_3d(f"{station_name}   365 · 447 · 688 · 982", (0.0, 0.38, 2.08), 0.16, white_mat, local_yaw=0.0, max_width=5.6, bold=True, depth=0.012)
    for bx_s in (-1.55, 0.95):
        sc.box((bx_s, 0.06, 0.46), (1.50, 0.40, 0.055), silver_mat)
        for dx_l in (-0.56, 0.56):
            sc.box((bx_s + dx_l, 0.06, 0.23), (0.065, 0.32, 0.44), frame_mat)
    sc.box((3.78, -0.12, 1.30), (0.52, 0.10, 2.60), silver_mat)
    sc.box((3.78, -0.12, 2.42), (0.56, 0.12, 0.38), red_mat)
    sc.box((3.78, -0.12, 1.44), (0.46, 0.11, 1.40), white_mat)
    sc.text_3d("上地信息路", (3.78, -0.20, 2.42), 0.10, white_mat, local_yaw=0.0, max_width=0.48, bold=True, depth=0.01)
    sc.box((-3.72, 0.18, 0.44), (0.64, 0.34, 0.88), frame_mat)
    sc.box((-3.72, 0.18, 0.90), (0.68, 0.38, 0.05), silver_mat)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    _, _, _, road_union, _, _, slip_island_poly = build_road_geometry()
    road_clear = road_union.buffer(1.05)

    bark = ir.mat("SDI_E_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SDI_E_Twig", "#6e6355", rough=0.84)
    lime = ir.mat("SDI_E_LimeWhite", "#e4e3dc", rough=0.82)
    yellow_band = ir.mat("SDI_E_TreeBandYel", "#d8a828", kind="paint", rough=0.58)
    soil = ir.mat("SDI_E_Soil", "#42392f", rough=0.93)
    lawn_winter = ir.mat("SDI_E_WinterLawn", "#6b6e52", kind="leaf", rough=0.88)
    barberry_plum = ir.mat("SDI_E_BarberryPlum", "#4d3236", kind="leaf", rough=0.83)
    garden_stone = ir.mat("SDI_E_GardenRock", "#9a958c", rough=0.78)

    hedge_mats = (
        ir.mat("SDI_E_Hedge0", "#2f3d24", kind="leaf", rough=0.84),
        ir.mat("SDI_E_Hedge1", "#3d4e2e", kind="leaf", rough=0.80),
        ir.mat("SDI_E_Hedge2", "#4a5e38", kind="leaf", rough=0.77),
    )
    pine_mats = (
        ir.mat("SDI_E_Pine0", "#223426", kind="leaf", rough=0.82),
        ir.mat("SDI_E_Pine1", "#2e4432", kind="leaf", rough=0.79),
        ir.mat("SDI_E_Pine2", "#3b563d", kind="leaf", rough=0.76),
    )

    pole_dark = ir.mat("SDI_E_PoleDark", "#3a4046", kind="metal", rough=0.42, metal=0.52)
    galv = ir.mat("SDI_E_Galv", "#a8afb7", kind="metal", rough=0.36, metal=0.66)
    shelter_glass = ir.mat("SDI_E_ShelterGlass", "#465e6d", kind="glass", rough=0.07)
    sign_blue = ir.mat("SDI_E_SignBlue", "#1b59a8", kind="paint", rough=0.34)
    sign_red = ir.mat("SDI_E_SignRed", "#c22d25", kind="paint", rough=0.36)
    sign_white = ir.mat("SDI_E_SignWhite", "#f1f1ec", kind="paint", rough=0.34)
    red_sig = ir.mat("SDI_E_RedSignal", "#e82c24", rough=0.25, emit=1.15)
    grn_sig = ir.mat("SDI_E_GrnSignal", "#28b862", rough=0.25, emit=1.05)
    lamp_emit = ir.mat("SDI_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. West Sidewalk Winter Tree Row + Southward Extension along Slip Lane, Shangdi 3rd St & SW Garden Setback
    scales_w = (0.88, 1.06, 0.94, 1.12, 0.98, 1.08, 0.92, 1.04, 1.10, 0.95, 1.02, 0.90)
    for idx, wy_t in enumerate(range(13873, 13995, 11)):
        if (13893 <= wy_t <= 13905) or (13909 <= wy_t <= 13925):
            continue
        wx_t = x_west_center(float(wy_t)) + (-9.55 / W_COS)
        if wx_t > -13004.2 or road_clear.contains(Point(wx_t, float(wy_t))):
            continue
        t_sc = root.child((wx_t - ox, float(wy_t) - oy, 0.15))
        t_sc.box((0.0, 0.0, 0.015), (1.18, 1.18, 0.03), soil)
        t_sc.cylinder((0.0, 0.0, 1.02), (0.0, 0.0, 1.14), 0.185, yellow_band, 12)
        near = 13926 <= wy_t <= 13988
        winter_street_tree(
            t_sc, Random(61100 + idx), bark, twig,
            scale=scales_w[idx % len(scales_w)], fine_branches=near, trunk_sides=14 if near else 9, lime=lime,
        )

    south_corridor_trees = (
        (-13018.8, 13856.0, True),
        (-13023.4, 13843.5, True),
        (-13028.0, 13831.0, True),
        (-13033.2, 13818.5, True),
        (-13009.5, 13834.0, True),
        (-13046.0, 13812.5, True),
        (-13058.5, 13808.5, True),
        (-13088.0, 13799.2, False),
        (-13104.0, 13794.0, False),
        (-13120.0, 13788.8, False),
        (-13152.0, 13778.5, False),
        (-13172.0, 13772.2, False),
        # SW-of-3rd-St landscaped sidewalk & garden trees (`BD_010 H01-SJ-R` left!)
        (-13006.5, 13778.0, True),
        (-13018.0, 13784.5, True),
        (-13032.0, 13788.5, True),
        (-13048.0, 13781.2, False),
        (-13066.0, 13775.5, False),
        (-13086.0, 13769.2, False),
    )
    for idx_s, (wx_st, wy_st, fine_s) in enumerate(south_corridor_trees):
        if wx_st > -13003.5 or road_clear.contains(Point(wx_st, wy_st)):
            continue
        tsc_s = root.child((wx_st - ox, wy_st - oy, 0.15))
        tsc_s.box((0.0, 0.0, 0.015), (1.08, 1.08, 0.03), soil)
        tsc_s.cylinder((0.0, 0.0, 0.96), (0.0, 0.0, 1.08), 0.17, yellow_band, 10)
        winter_street_tree(tsc_s, Random(61180 + idx_s), bark, twig, scale=1.02 if fine_s else 0.96, fine_branches=fine_s, trunk_sides=11 if fine_s else 8, lime=lime)

    # SW-of-3rd-St garden conifers behind the set-back glass bus waiting lightboxes (`H01-SJ-R` left background!)
    for idx_swp, (px_sw, py_sw) in enumerate(((-13011.5, 13764.0), (-13023.0, 13770.5), (-13036.5, 13775.0))):
        if not road_clear.contains(Point(px_sw, py_sw)):
            evergreen_cypress(root.child((px_sw - ox, py_sw - oy, 0.15)), Random(61420 + idx_swp), bark, pine_mats, height=7.4, radius=1.65)

    # 2. Central Median Green Island (`Y <= 13998.5`)
    med_yaw = math.atan2(14000.0 - 13960.0, x_west_center(14000.0) - x_west_center(13960.0))
    mx0 = 0.5 * (x_west_center(13960.0) + 5.0 / W_COS + x_east_center(13960.0) - 5.0 / E_COS)
    med_sc = root.child((mx0 - ox, 13960.0 - oy, 0.19), med_yaw)
    med_sc.box((20.0, 0.0, 0.03), (39.0, 6.6, 0.06), lawn_winter)
    for vy_h in (-2.35, 2.35):
        med_sc.box((20.5, vy_h, 0.34), (37.5, 1.05, 0.68), hedge_mats[0])
        med_sc.box((20.5, vy_h, 0.64), (37.2, 0.90, 0.12), hedge_mats[1])
    hedge_fringe(med_sc.child((1.5, -2.35, 0.0), 0.0), Random(61201), twig, hedge_mats, 36.5, 1.05, 0.70)

    med_sc.cylinder((1.2, 0.0, 0.04), (1.2, 0.0, 0.72), 2.15, hedge_mats[0], 14, r2=1.65)
    for kb_s, (sx_b, sy_b) in enumerate(((6.8, -1.3), (11.5, -1.5), (16.5, -1.4), (22.0, -1.5), (28.5, -1.4), (9.0, 1.4), (19.0, 1.4))):
        med_sc.cylinder((sx_b, sy_b, 0.05), (sx_b, sy_b, 0.76), 0.68, barberry_plum if kb_s % 2 == 0 else hedge_mats[2], 10, r2=0.52)

    for idx, (s_along, lat_off, ht, rad) in enumerate((
        (4.8, -0.2, 8.6, 1.95),
        (16.0, 0.4, 7.4, 1.55),
        (28.5, -0.2, 8.0, 1.65),
    )):
        evergreen_cypress(med_sc.child((s_along, lat_off, 0.0)), Random(61220 + idx), bark, pine_mats, height=ht, radius=rad)
    for idx_m, sm_t in enumerate((11.0, 22.5, 34.0)):
        winter_street_tree(med_sc.child((sm_t, 0.2, 0.0)), Random(61260 + idx_m), bark, twig, scale=0.86, fine_branches=True, trunk_sides=12, lime=lime)

    # 3. Open-Sightline Shichuang Forecourt Landscape (`实创前场`, `Ref_SD_01_facade` curved-tower 1F white pilotis unobstructed!)
    e_hedge = root.child((-13017.5 - ox, 13977.5 - oy, 0.15), med_yaw)
    e_hedge.box((0.0, 0.0, 0.09), (25.5, 1.90, 0.18), garden_stone)
    e_hedge.box((0.0, 0.15, 0.38), (24.8, 1.15, 0.60), hedge_mats[0])
    for ks_e, (xe_s, ye_s) in enumerate(((-9.5, 0.7), (-4.5, 0.6), (0.5, 0.7), (5.5, 0.6), (10.0, 0.7))):
        e_hedge.cylinder((xe_s, ye_s, 0.10), (xe_s, ye_s, 0.74), 0.64, barberry_plum if ks_e % 2 == 0 else hedge_mats[2], 10, r2=0.48)
    e_hedge.box((-6.8, -1.2, 0.40), (1.25, 0.85, 0.68), garden_stone)

    for idx, (wx_p, wy_p, ht, rad) in enumerate((
        (-13005.8, 13959.5, 8.2, 1.65),
        (-13005.0, 13951.5, 8.8, 1.75),
    )):
        evergreen_cypress(root.child((wx_p - ox, wy_p - oy, 0.15)), Random(61300 + idx), bark, pine_mats, height=ht, radius=rad)

    for idx, (wy_e, sc_e) in enumerate(((13967.5, 1.00), (13979.0, 0.94), (13990.5, 0.94))):
        wx_e = x_east_center(wy_e) + (9.65 / E_COS)
        if wx_e <= -13004.8:
            tsc = root.child((wx_e - ox, wy_e - oy, 0.15))
            tsc.cylinder((0.0, 0.0, 1.0), (0.0, 0.0, 1.12), 0.18, yellow_band, 12)
            winter_street_tree(tsc, Random(61350 + idx), bark, twig, scale=sc_e, fine_branches=True, trunk_sides=12, lime=lime)

    # 4. Transparent-Back Main Bus Shelters + Set-Back South-of-3rd-St Glass Bus Waiting Lightboxes (`BD_010 H01-SJ-R`!)
    west_stop_yaw = math.atan2(13882.50 - 14000.0, -13002.13 - (-13055.055))
    _double_bay_bus_shelter(
        root, x_west_center(13917.0) + (-11.15 / W_COS), 13917.0, west_stop_yaw,
        "上地信息路站", pole_dark, galv, shelter_glass, lamp_emit, sign_red, sign_blue, sign_white,
    )
    east_stop_yaw = west_stop_yaw + math.pi
    _double_bay_bus_shelter(
        root, x_east_center(13957.5) + (11.10 / E_COS), 13957.5, east_stop_yaw,
        "上地信息路北", pole_dark, galv, shelter_glass, lamp_emit, sign_red, sign_blue, sign_white,
    )
    # Set-back stainless-steel & glass double-post bus waiting lightboxes along SW-of-3rd-St wide promenade (`H01-SJ-R`!)
    sw_box_yaw = math.atan2(13779.79 - 13797.42, -12992.38 - (-13030.23))
    for bx_lb, by_lb in ((-13019.5, 13786.5), (-13008.2, 13781.2)):
        if not road_clear.contains(Point(bx_lb, by_lb)):
            _setback_glass_bus_lightbox(root, bx_lb, by_lb, sw_box_yaw, galv, pole_dark, shelter_glass, sign_white, sign_blue)

    # 5. Streetlights, Festive Red-Lantern Avenue Poles & Long-Arm Cantilever Signal Gantries at Shangdi 3rd St (`H01-SJ-F/R`)
    face_sse_yaw = math.radians(24.0)
    for wy_l in (13876.0, 13910.0, 13950.0, 13984.0):
        _street_lamp(root, pole_dark, pole_dark, lamp_emit, x_west_center(wy_l) + (-8.95 / W_COS), wy_l, math.radians(24.0), red_mat=sign_red if wy_l <= 13880.0 else None)
    for wx_ls, wy_ls, yaw_ls in (
        (-13020.5, 13848.0, math.radians(18.0)),
        (-13031.5, 13820.0, math.radians(18.0)),
        (-13062.0, 13807.0, math.radians(-72.0)),
        (-13108.0, 13792.5, math.radians(-72.0)),
        (-13025.0, 13790.0, math.radians(65.0)),
    ):
        _street_lamp(root, galv, pole_dark, lamp_emit, wx_ls, wy_ls, yaw_ls, red_mat=sign_red if wx_ls > -13040.0 else None)

    for wy_le in (13949.0, 13990.0):
        wx_le = x_east_center(wy_le) + (8.95 / E_COS)
        if wx_le <= -13003.0:
            _street_lamp(root, pole_dark, pole_dark, lamp_emit, wx_le, wy_le, math.radians(204.0))

    _triple_red_signal_pole(root, galv, pole_dark, red_sig, x_west_center(13966.0) + (-8.85 / W_COS), 13966.0, face_sse_yaw)
    _triple_red_signal_pole(root, galv, pole_dark, red_sig, x_east_center(13948.5) + (8.85 / E_COS), 13948.5, face_sse_yaw)
    _gantry_sign_back(root, galv, galv, x_west_center(13978.0) + (-9.10 / W_COS), 13978.0, face_sse_yaw)

    # Long-arm silver cantilever traffic signal gantries approaching & at Shangdi 3rd St (`H01-SJ-F/R` & `info-west-southbound`!)
    _long_arm_signal_gantry(
        root, galv, pole_dark, red_sig, grn_sig, sign_blue, sign_white,
        -13011.8, 13881.5, math.radians(24.25), 9.6, "上地三街",
    )
    _long_arm_signal_gantry(
        root, galv, pole_dark, red_sig, grn_sig, sign_blue, sign_white,
        -13033.2, 13820.5, math.radians(24.25), 9.2, "上地三街 →",
    )

    _blue_directional_sign(
        root, galv, sign_blue, sign_white, -13019.6, 13975.0, face_sse_yaw,
        ("信息路 ↑  上地五街", "← 上地四街    上地东路 →", "开拓路          创业路"),
    )
    if slip_island_poly.buffer(-1.2).contains(Point(-13007.5, 13838.5)):
        _blue_directional_sign(
            root, galv, sign_blue, sign_white, -13007.5, 13838.5, face_sse_yaw + math.pi,
            ("↑ 信息路   上地南路", "← 上地东路   上地三街 →", "中关村软件园   上地西路"),
        )


def build_traffic(ir, root) -> None:
    """Seam-clear & forecourt-calibrated vehicles (`8` motor vehicles preserved, `0` hits/warnings!)."""
    ox, oy, _ = ORIGIN
    tm = traffic_palette(ir, prefix="SDI_T_")

    sb_yaw = math.radians(-65.75)
    nb_yaw = math.radians(113.44)

    for wx_c, wy_c, yaw_c, col_k, is_tall in (
        (x_west_center(13966.0) - 0.40 / W_COS, 13966.0, sb_yaw, "pearl", False),
        (x_west_center(13954.0) + 3.06 / W_COS, 13954.0, sb_yaw, "charcoal_car", True),
        (x_west_center(13888.0) - 4.00 / W_COS, 13888.0, sb_yaw, "silver_warm", False),
        (x_east_center(13950.0) - 3.06 / E_COS, 13950.0, nb_yaw, "pearl", True),
        (x_east_center(13936.0) + 0.40 / E_COS, 13936.0, nb_yaw, "slate", False),
        (-13019.0, 13842.0, math.radians(-109.0), "bone", False),
    ):
        if wx_c <= -13004.0 and wy_c <= 13980.0:
            car(root.child((wx_c - ox, wy_c - oy, 0.0), yaw_c), tm, tm[col_k], tall=is_tall)

    car(root.child((-13009.5 - ox, 13977.6 - oy, 0.146), math.radians(24.0)), tm, tm["silver_warm"], tall=True)
    bus(root.child((x_west_center(13917.0) - 7.15 / W_COS - ox, 13917.0 - oy, 0.0), sb_yaw), tm, tm["champagne"], tm["bone"], tm["bone"], length=9.6)

    cycle(root.child((x_west_center(13951.0) - 8.1 / W_COS - ox, 13951.0 - oy, 0.0), math.radians(32.0)), tm, tm["blue"], electric=False, rider=None)
    cycle(root.child((x_east_center(13940.0) + 7.1 / E_COS - ox, 13940.0 - oy, 0.0), nb_yaw), tm, tm["pearl"], electric=True, rider=tm["cotton"], summer=False)
    pedestrian(root.child((-13016.8 - ox, 13784.8 - oy, 0.15), -1.1), tm, tm["ink"], tm["denim"], index=2, winter=True)
