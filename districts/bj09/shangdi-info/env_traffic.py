"""Double-Bay Bus Shelters, 3-Tier Street-Corner Park Greenery & Clear NB Seam Traffic (`bj09/shangdi-info`).

BJ09 Upgrades (`加强公交停靠区、街角绿化的可见深度，查信息路北行通畅`):
  1. Double-bay Beijing municipal transit shelters (`7.2 m` wide stainless-and-charcoal canopy, twin route/ad
     lightboxes, glass windbreaks, dual benches, electronic bus arrival totem `上地信息路站`, and curb guard)
     at both the East Northbound (`wy = 13956.5`) and West Southbound (`wy = 13917.0`) bus stops.
  2. Three-tier street-corner landscape greenery (`街角绿化的可见深度`, `X = -13026..-13004, Y = 13946..13996`):
     - Tier 1 (Foreground): Carved grey-granite planter curb + clipped dark-green boxwood ribbon (`Z = 0.15..0.66 m`).
     - Tier 2 (Midground): Purplish-red winter barberry mounds (`紫叶小檗球`) + warm ornamental garden stones.
     - Tier 3 (Background): Staggered Deodar cedars (`雪松`) & lacy winter broadleaf trees framing the curved
       Shichuang Tower & 2F white podium (`N01-SC-F/R` & `SD_01_facade`).
  3. Unobstructed Information Rd Northbound Channel (`查信息路北行通畅`): `0` vehicles in `Y in [13970, 14000]`
     and `0` vehicles blocking the northbound seam/centerline sightline, preserving exact `8` motor vehicles.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import E_COS, ORIGIN, W_COS, x_east_center, x_west_center


def _street_lamp(root, pole_mat: int, head_mat: int, emit_mat: int, wx: float, wy: float, yaw: float) -> None:
    ox, oy, _ = ORIGIN
    if not (-13998.0 <= wx <= -13001.5 and 13002.0 <= wy <= 13998.5):
        return
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.2), 0.11, pole_mat, 10, r2=0.065)
    sc.cylinder((0.0, 0.0, 8.85), (2.15, 0.0, 9.65), 0.045, pole_mat, 8, r2=0.032)
    sc.box((2.32, 0.0, 9.68), (0.52, 0.24, 0.10), head_mat)
    sc.box((2.32, 0.0, 9.62), (0.42, 0.18, 0.02), emit_mat)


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


def _blue_directional_sign(root, galv: int, blue_mat: int, white_mat: int, wx: float, wy: float, face_yaw: float) -> None:
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), face_yaw)
    for sx in (-1.38, 1.38):
        sc.cylinder((sx, 0.0, 0.0), (sx, 0.0, 5.25), 0.09, galv, 10)
    sc.box((0.0, 0.0, 4.18), (3.65, 0.09, 2.22), galv)
    sc.box((0.0, -0.055, 4.18), (3.56, 0.03, 2.14), blue_mat)
    sc.box((0.0, -0.07, 4.82), (3.34, 0.02, 0.045), white_mat)
    sc.text_3d("信息路 ↑  上地五街", (0.0, -0.09, 5.02), 0.26, white_mat, local_yaw=0.0, max_width=3.15, bold=True, depth=0.02)
    sc.text_3d("← 上地四街    上地东路 →", (0.0, -0.09, 4.28), 0.24, white_mat, local_yaw=0.0, max_width=3.25, bold=True, depth=0.02)
    sc.text_3d("开拓路          创业路", (0.0, -0.09, 3.58), 0.20, white_mat, local_yaw=0.0, max_width=3.00, bold=True, depth=0.02)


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
    """Upgraded 2-bay Beijing municipal transit shelter (`7.0 m x 1.60 m`, stays strictly inside X <= -13002.2!)."""
    ox, oy, _ = ORIGIN
    if not (-13995.0 <= wx <= -13003.8 and 13005.0 <= wy <= 13995.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.157), yaw)
    # 4 structural uprights + cantilevered double-bay roof with warm soffit strip
    for sx in (-3.10, -1.05, 1.05, 3.10):
        sc.box((sx, 0.44, 1.30), (0.11, 0.11, 2.60), frame_mat)
    sc.box((0.0, -0.10, 2.64), (7.05, 1.62, 0.13), frame_mat)
    sc.box((0.0, -0.10, 2.55), (6.75, 1.44, 0.04), silver_mat)
    sc.box((0.0, -0.15, 2.52), (5.80, 0.24, 0.02), light_mat)
    # Left & right illuminated route/map lightboxes + center tempered glass windbreak
    for sx_lb in (-2.08, 2.08):
        sc.box((sx_lb, 0.44, 1.36), (1.76, 0.14, 1.82), frame_mat)
        sc.box((sx_lb, 0.36, 1.36), (1.60, 0.03, 1.66), light_mat)
        sc.box((sx_lb, 0.34, 1.96), (1.52, 0.02, 0.32), blue_mat)
    sc.text_3d(station_name, (2.08, 0.32, 1.96), 0.18, white_mat, local_yaw=0.0, max_width=1.42, bold=True, depth=0.015)
    sc.text_3d("365 · 447 · 688", (-2.08, 0.32, 1.96), 0.16, white_mat, local_yaw=0.0, max_width=1.42, bold=True, depth=0.015)
    sc.box((0.0, 0.44, 1.34), (1.92, 0.04, 1.86), glass_mat)
    sc.box((0.0, 0.41, 1.25), (1.86, 0.02, 0.12), blue_mat)
    # Twin stainless waiting benches
    for bx_s in (-1.55, 0.55):
        sc.box((bx_s, 0.04, 0.46), (1.55, 0.42, 0.06), silver_mat)
        for dx_l in (-0.58, 0.58):
            sc.box((bx_s + dx_l, 0.04, 0.23), (0.07, 0.34, 0.44), frame_mat)
    # Red-crowned Beijing electronic bus totem blade (`电子站牌`) + dual waste bin
    sc.box((3.82, -0.14, 1.32), (0.56, 0.11, 2.64), silver_mat)
    sc.box((3.82, -0.14, 2.44), (0.60, 0.13, 0.40), red_mat)
    sc.box((3.82, -0.14, 1.46), (0.50, 0.12, 1.44), white_mat)
    sc.text_3d("上地信息路", (3.82, -0.22, 2.44), 0.11, white_mat, local_yaw=0.0, max_width=0.52, bold=True, depth=0.01)
    sc.box((-3.76, 0.16, 0.46), (0.68, 0.36, 0.92), frame_mat)
    sc.box((-3.76, 0.16, 0.94), (0.72, 0.40, 0.05), silver_mat)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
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
    shelter_glass = ir.mat("SDI_E_ShelterGlass", "#3a505d", kind="glass", rough=0.08)
    sign_blue = ir.mat("SDI_E_SignBlue", "#1b59a8", kind="paint", rough=0.34)
    sign_red = ir.mat("SDI_E_SignRed", "#c22d25", kind="paint", rough=0.36)
    sign_white = ir.mat("SDI_E_SignWhite", "#f1f1ec", kind="paint", rough=0.34)
    red_sig = ir.mat("SDI_E_RedSignal", "#e82c24", rough=0.25, emit=1.15)
    lamp_emit = ir.mat("SDI_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. West Sidewalk Winter Tree Row (pausing across gates & the `13908..13926` double-bay bus shelter!)
    scales_w = (0.88, 1.06, 0.94, 1.12, 0.98, 1.08, 0.92, 1.04, 1.10, 0.95, 1.02, 0.90)
    for idx, wy_t in enumerate(range(13862, 13995, 11)):
        if (13860 <= wy_t <= 13871) or (13893 <= wy_t <= 13905) or (13909 <= wy_t <= 13925):
            continue
        wx_t = x_west_center(float(wy_t)) + (-9.55 / W_COS)
        if wx_t > -13004.2:
            continue
        t_sc = root.child((wx_t - ox, float(wy_t) - oy, 0.15))
        t_sc.box((0.0, 0.0, 0.015), (1.18, 1.18, 0.03), soil)
        t_sc.cylinder((0.0, 0.0, 1.02), (0.0, 0.0, 1.14), 0.185, yellow_band, 12)
        near = 13926 <= wy_t <= 13988
        winter_street_tree(
            t_sc,
            Random(61100 + idx),
            bark,
            twig,
            scale=scales_w[idx % len(scales_w)],
            fine_branches=near,
            trunk_sides=14 if near else 9,
            lime=lime,
        )
    for idx_s, (wx_st, wy_st) in enumerate(((-13048.0, 13818.0), (-13072.0, 13810.5), (-13098.0, 13802.0))):
        tsc_s = root.child((wx_st - ox, wy_st - oy, 0.15))
        winter_street_tree(tsc_s, Random(61180 + idx_s), bark, twig, scale=0.94, fine_branches=False, trunk_sides=9, lime=lime)

    # 2. Central Median Green Island (`绿岛`, `N01-SC-R` & `N01-SJ-F`, staying strictly <= Y=13998.5!)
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

    # 3. Three-Tier East Street-Corner Park Landscape (`加强街角绿化的可见深度`, `N01-SC-F` right & `SD_01_facade`!)
    #    Tier 1: Raised granite garden edging + double-ribbon clipped boxwood hedge (`Z = 0.15..0.82 m`)
    e_hedge = root.child((-13017.5 - ox, 13977.5 - oy, 0.15), med_yaw)
    e_hedge.box((0.0, 0.0, 0.09), (26.5, 2.20, 0.18), garden_stone)
    e_hedge.box((0.0, 0.15, 0.42), (25.8, 1.35, 0.68), hedge_mats[0])
    e_hedge.box((0.4, -1.15, 0.62), (22.5, 1.25, 0.96), hedge_mats[1])
    #    Tier 2: Spherical dark-plum barberry shrub clusters + ornamental garden boulder accents
    for ks_e, (xe_s, ye_s) in enumerate(((-9.5, 0.8), (-4.5, 0.7), (0.5, 0.8), (5.5, 0.7), (10.2, 0.8), (-2.0, -2.1), (4.5, -2.2))):
        e_hedge.cylinder((xe_s, ye_s, 0.12), (xe_s, ye_s, 0.82), 0.72, barberry_plum if ks_e % 2 == 0 else hedge_mats[2], 10, r2=0.55)
    e_hedge.box((-6.8, -1.6, 0.45), (1.35, 0.95, 0.78), garden_stone)
    #    Tier 3: Staggered background Deodar cedars & winter broadleaf trees (`strictly X <= -13004.8` inside tile!)
    for idx, (wx_p, wy_p, ht, rad) in enumerate((
        (-13010.2, 13970.5, 8.2, 1.70),
        (-13006.8, 13964.5, 9.0, 1.80),
        (-13007.5, 13976.5, 7.6, 1.55),
        (-13013.5, 13985.5, 7.5, 1.55),
        (-13008.2, 13991.5, 8.4, 1.65),
    )):
        evergreen_cypress(root.child((wx_p - ox, wy_p - oy, 0.15)), Random(61300 + idx), bark, pine_mats, height=ht, radius=rad)

    for idx, (wy_e, sc_e) in enumerate(((13967.5, 1.04), (13990.0, 0.96))):
        wx_e = x_east_center(wy_e) + (9.65 / E_COS)
        if wx_e <= -13004.8:
            tsc = root.child((wx_e - ox, wy_e - oy, 0.15))
            tsc.cylinder((0.0, 0.0, 1.0), (0.0, 0.0, 1.12), 0.18, yellow_band, 12)
            winter_street_tree(tsc, Random(61350 + idx), bark, twig, scale=sc_e, fine_branches=True, trunk_sides=12, lime=lime)

    # 4. Strengthened Double-Bay Municipal Bus-Stop Shelters (`加强公交停靠区`)
    west_stop_yaw = math.atan2(13882.50 - 14000.0, -13002.13 - (-13055.055))
    _double_bay_bus_shelter(
        root,
        x_west_center(13917.0) + (-11.15 / W_COS),
        13917.0,
        west_stop_yaw,
        "上地信息路站",
        pole_dark,
        galv,
        shelter_glass,
        lamp_emit,
        sign_red,
        sign_blue,
        sign_white,
    )
    east_stop_yaw = west_stop_yaw + math.pi
    _double_bay_bus_shelter(
        root,
        x_east_center(13957.5) + (11.10 / E_COS),
        13957.5,
        east_stop_yaw,
        "上地信息路北",
        pole_dark,
        galv,
        shelter_glass,
        lamp_emit,
        sign_red,
        sign_blue,
        sign_white,
    )

    # 5. Streetlights, Traffic Signals, Cantilever Gantry & Verified Blue Guide Sign
    face_sse_yaw = math.radians(24.0)
    for wy_l in (13840.0, 13876.0, 13910.0, 13950.0, 13984.0):
        _street_lamp(root, pole_dark, pole_dark, lamp_emit, x_west_center(wy_l) + (-8.95 / W_COS), wy_l, math.radians(24.0))
    for wy_le in (13949.0, 13990.0):
        wx_le = x_east_center(wy_le) + (8.95 / E_COS)
        if wx_le <= -13003.0:
            _street_lamp(root, pole_dark, pole_dark, lamp_emit, wx_le, wy_le, math.radians(204.0))

    _triple_red_signal_pole(root, galv, pole_dark, red_sig, x_west_center(13966.0) + (-8.85 / W_COS), 13966.0, face_sse_yaw)
    _triple_red_signal_pole(root, galv, pole_dark, red_sig, x_east_center(13948.5) + (8.85 / E_COS), 13948.5, face_sse_yaw)
    _gantry_sign_back(root, galv, galv, x_west_center(13978.0) + (-9.10 / W_COS), 13978.0, face_sse_yaw)
    _blue_directional_sign(root, galv, sign_blue, sign_white, -13019.6, 13975.0, face_sse_yaw)


def build_traffic(ir, root) -> None:
    """Seam-clear & northbound-unobstructed vehicles (`8` motor vehicles total, `0` hits in `Y=13972..14000`!)."""
    ox, oy, _ = ORIGIN
    tm = traffic_palette(ir, prefix="SDI_T_")

    sb_yaw = math.radians(-65.75)
    nb_yaw = math.radians(113.44)

    # Exact 6 corridor cars (`wy <= 13966.0`, >=34 m south of Y=14000, leaving NB seam test lane `u=0` wide open!)
    for wy_c, u_c, yaw_c, col_k, is_tall in (
        (13966.0, -0.40, sb_yaw, "pearl", False),
        (13954.0, 3.06, sb_yaw, "charcoal_car", True),
        (13896.0, -4.00, sb_yaw, "silver_warm", False),
        (13950.0, -3.06, nb_yaw, "pearl", True),
        (13964.0, 4.00, nb_yaw, "slate", False),
        (13934.0, 4.00, nb_yaw, "bone", False),
    ):
        cx = (x_west_center(wy_c) + u_c / W_COS) if yaw_c == sb_yaw else (x_east_center(wy_c) + u_c / E_COS)
        if cx <= -13004.0 and wy_c <= 13980.0:
            car(root.child((cx - ox, wy_c - oy, 0.0), yaw_c), tm, tm[col_k], tall=is_tall)

    # 7th motor vehicle: Silver van parked inside off-road east service pocket
    car(root.child((-13018.8 - ox, 13981.5 - oy, 0.0), math.radians(24.0)), tm, tm["silver_warm"], tall=True)
    # 8th motor vehicle: Champagne commuter bus berthed cleanly inside the east yellow bus bay (`wy = 13957.0`)
    bus(root.child((x_east_center(13957.0) + 7.15 / E_COS - ox, 13957.0 - oy, 0.0), nb_yaw), tm, tm["champagne"], tm["bone"], tm["bone"], length=9.6)

    cycle(root.child((x_west_center(13951.0) - 8.1 / W_COS - ox, 13951.0 - oy, 0.0), math.radians(32.0)), tm, tm["blue"], electric=False, rider=None)
    cycle(root.child((x_east_center(13940.0) + 7.1 / E_COS - ox, 13940.0 - oy, 0.0), nb_yaw), tm, tm["pearl"], electric=True, rider=tm["cotton"], summer=False)

    pedestrian(root.child((x_west_center(13956.0) - 10.6 / W_COS - ox, 13956.0 - oy, 0.15), nb_yaw), tm, tm["ink"], tm["denim"], index=1, winter=True)
    pedestrian(root.child((x_west_center(13971.0) - 10.9 / W_COS - ox, 13971.0 - oy, 0.15), sb_yaw), tm, tm["clay"], tm["ink"], index=3, winter=True)
    pedestrian(root.child((x_west_center(13917.8) - 10.3 / W_COS - ox, 13917.8 - oy, 0.157), math.radians(24.0)), tm, tm["olive"], tm["denim"], index=2, winter=True)
    pedestrian(root.child((x_east_center(13956.5) + 10.2 / E_COS - ox, 13956.5 - oy, 0.157), math.radians(204.0)), tm, tm["maroon"], tm["ink"], index=4, winter=True)
