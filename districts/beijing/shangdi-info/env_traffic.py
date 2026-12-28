"""Lime-washed winter trees, cedar median island, blue guide sign, signals & traffic (`shangdi-info`)."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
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
    """Beijing municipal silver traffic-signal post with triple-column red signal cluster (`SD_01_axis` left & right!)."""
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
    """Beijing blue directional road guide signboard (`信息路 / 上地四街 / 上地东路`, `SD_01_axis` right & `SD_01_facade`!)."""
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), face_yaw)
    for sx in (-1.45, 1.45):
        sc.cylinder((sx, 0.0, 0.0), (sx, 0.0, 5.40), 0.095, galv, 10)
    sc.box((0.0, 0.0, 4.25), (3.85, 0.10, 2.35), galv)
    sc.box((0.0, -0.06, 4.25), (3.76, 0.03, 2.26), blue_mat)
    sc.box((0.0, -0.07, 4.92), (3.50, 0.02, 0.05), white_mat)
    sc.text_3d("信息路 ↑  上地五街", (0.0, -0.09, 5.14), 0.28, white_mat, local_yaw=0.0, max_width=3.3, bold=True, depth=0.02)
    sc.text_3d("← 上地四街    上地东路 →", (0.0, -0.09, 4.35), 0.26, white_mat, local_yaw=0.0, max_width=3.4, bold=True, depth=0.02)
    sc.text_3d("开拓路          创业路", (0.0, -0.09, 3.62), 0.22, white_mat, local_yaw=0.0, max_width=3.1, bold=True, depth=0.02)


def _gantry_sign_back(root, galv: int, back_mat: int, wx: float, wy: float, road_yaw: float) -> None:
    """Cantilevered grey aluminum road sign seen from the back on the west curb (`SD_01_axis` mid-left!)."""
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), road_yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.25), 0.14, galv, 12)
    sc.beam((0.0, 0.0, 5.85), (4.6, 0.0, 5.85), 0.16, 0.16, galv)
    sc.beam((0.0, 0.0, 4.95), (4.6, 0.0, 4.95), 0.14, 0.14, galv)
    sc.box((2.85, 0.0, 5.40), (3.50, 0.08, 1.95), back_mat)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    bark = ir.mat("SDI_E_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SDI_E_Twig", "#6e6355", rough=0.84)
    lime = ir.mat("SDI_E_LimeWhite", "#e4e3dc", rough=0.82)
    yellow_band = ir.mat("SDI_E_TreeBandYel", "#d8a828", kind="paint", rough=0.58)
    soil = ir.mat("SDI_E_Soil", "#42392f", rough=0.93)
    kerb = ir.mat("SDI_E_Kerb", "#8d8a83", rough=0.77)

    hedge_mats = (
        ir.mat("SDI_E_Hedge0", "#2f3d24", kind="leaf", rough=0.84),
        ir.mat("SDI_E_Hedge1", "#3d4e2e", kind="leaf", rough=0.80),
        ir.mat("SDI_E_Hedge2", "#4a5e38", kind="leaf", rough=0.77),
    )
    pine_mats = (
        ir.mat("SDI_E_Pine0", "#1f3023", kind="leaf", rough=0.82),
        ir.mat("SDI_E_Pine1", "#2b402e", kind="leaf", rough=0.79),
        ir.mat("SDI_E_Pine2", "#385139", kind="leaf", rough=0.76),
    )

    pole_dark = ir.mat("SDI_E_PoleDark", "#3a4046", kind="metal", rough=0.42, metal=0.52)
    galv = ir.mat("SDI_E_Galv", "#a8afb7", kind="metal", rough=0.36, metal=0.66)
    sign_blue = ir.mat("SDI_E_SignBlue", "#1b59a8", kind="paint", rough=0.34)
    sign_white = ir.mat("SDI_E_SignWhite", "#f1f1ec", kind="paint", rough=0.34)
    red_sig = ir.mat("SDI_E_RedSignal", "#e82c24", rough=0.25, emit=1.15)
    lamp_emit = ir.mat("SDI_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. West Sidewalk Row of Lime-Washed (`涂白` + yellow collar) Winter Broadleaf Street Trees (`SD_01_axis` left!)
    # Kept <= Y = 13993.5 so upper twigs never cross Y = 14000!
    for idx, wy_t in enumerate(range(13862, 13994, 11)):
        wx_t = x_west_center(float(wy_t)) + (-9.55 / W_COS)
        t_sc = root.child((wx_t - ox, float(wy_t) - oy, 0.15))
        t_sc.box((0.0, 0.0, 0.015), (1.15, 1.15, 0.03), soil)
        t_sc.cylinder((0.0, 0.0, 1.02), (0.0, 0.0, 1.14), 0.185, yellow_band, 12)
        near = 13925 <= wy_t <= 13985
        winter_street_tree(
            t_sc,
            Random(61100 + idx),
            bark,
            twig,
            scale=0.96 if near else 0.90,
            fine_branches=near,
            trunk_sides=14 if near else 9,
            lime=lime,
        )

    # 2. Central Planted Median Green Island (`绿岛`, Y = 13960 .. 13998.5): Clipped Winter Hedge & Deodar Cedars!
    # Look at SD_01_axis center: prominent dark conical Deodar cedar right near the south tip of the median island!
    med_yaw = math.atan2(14000.0 - 13960.0, x_west_center(14000.0) - x_west_center(13960.0))
    mx0 = 0.5 * (x_west_center(13960.0) + 5.0 / W_COS + x_east_center(13960.0) - 5.0 / E_COS)
    med_sc = root.child((mx0 - ox, 13960.0 - oy, 0.19), med_yaw)
    med_sc.box((19.5, 0.0, 0.36), (38.5, 5.6, 0.72), hedge_mats[0])
    med_sc.box((19.5, 0.0, 0.68), (38.2, 4.8, 0.16), hedge_mats[1])
    hedge_fringe(med_sc.child((0.5, -2.5, 0.0), 0.0), Random(61201), twig, hedge_mats, 37.5, 1.2, 0.74)

    for idx, (s_along, lat_off, ht, rad) in enumerate((
        (4.5, -0.4, 9.2, 2.15),   # Hero conical cedar right at median island nose (`SD_01_axis` center!)
        (14.5, 0.5, 7.6, 1.65),
        (25.0, -0.3, 8.4, 1.80),
        (33.5, 0.4, 7.8, 1.65),
    )):
        evergreen_cypress(med_sc.child((s_along, lat_off, 0.0)), Random(61220 + idx), bark, pine_mats, height=ht, radius=rad)

    # 3. East Sidewalk & Corner Park Planting inside [-14, 13] (`SD_01_facade` right foreground, strictly X <= -13004.5!)
    # Clipped winter boxwood hedge strip & pine/cypress windbreak framing the east corner plaza
    e_hedge = root.child((-13018.5 - ox, 13978.0 - oy, 0.15), med_yaw)
    e_hedge.box((0.0, 0.0, 0.38), (28.0, 1.6, 0.76), hedge_mats[0])
    for idx, (wx_p, wy_p, ht, rad) in enumerate((
        (-13009.5, 13971.0, 8.2, 1.75),
        (-13006.5, 13965.5, 9.0, 1.85),
        (-13012.8, 13984.0, 7.6, 1.60),
    )):
        evergreen_cypress(root.child((wx_p - ox, wy_p - oy, 0.15)), Random(61300 + idx), bark, pine_mats, height=ht, radius=rad)

    for idx, wy_e in enumerate((13972.0, 13988.0)):
        wx_e = x_east_center(wy_e) + (9.65 / E_COS)
        if wx_e <= -13005.0:
            winter_street_tree(
                root.child((wx_e - ox, wy_e - oy, 0.15)),
                Random(61350 + idx),
                bark,
                twig,
                scale=1.02,
                fine_branches=True,
                trunk_sides=12,
                lime=lime,
            )

    # 4. Streetlights, Red Traffic Signals, Cantilever Gantry & Blue Directional Guide Sign (`SD_01_axis` & `SD_01_facade`!)
    # Facing SSE (-114 deg -> TransformScope -Y points toward camera at 347 deg / 17 deg when yaw = +24 deg = 0.42 rad!)
    face_sse_yaw = math.radians(24.0)
    for wy_l in (13882.0, 13916.0, 13950.0, 13984.0):
        _street_lamp(root, pole_dark, pole_dark, lamp_emit, x_west_center(wy_l) + (-8.95 / W_COS), wy_l, math.radians(24.0))
    for wy_le in (13956.0, 13990.0):
        wx_le = x_east_center(wy_le) + (8.95 / E_COS)
        if wx_le <= -13003.0:
            _street_lamp(root, pole_dark, pole_dark, lamp_emit, wx_le, wy_le, math.radians(204.0))

    # Triple-column red signal posts on BOTH west curb (`SD_01_axis` mid-left) and east curb (`SD_01_axis` right / `SD_01_facade` center!)
    _triple_red_signal_pole(root, galv, pole_dark, red_sig, x_west_center(13966.0) + (-8.85 / W_COS), 13966.0, face_sse_yaw)
    _triple_red_signal_pole(root, galv, pole_dark, red_sig, x_east_center(13956.0) + (8.85 / E_COS), 13956.0, face_sse_yaw)

    # Overhead grey gantry signboard back on west curb (`SD_01_axis` mid-left)
    _gantry_sign_back(root, galv, galv, x_west_center(13978.0) + (-9.10 / W_COS), 13978.0, face_sse_yaw)

    # Signature Beijing Blue Directional Signboard (`信息路 / 上地四街 / 上地东路`, `SD_01_axis` right & `SD_01_facade`!)
    _blue_directional_sign(root, galv, sign_blue, sign_white, -13019.2, 13974.5, face_sse_yaw)


def build_traffic(ir, root) -> None:
    """Grounded vehicles, parked east-side service vans & winter pedestrians (`beijing_assets.traffic`)."""
    ox, oy, _ = ORIGIN
    tm = traffic_palette(ir, prefix="SDI_T_")

    # `car`, `cycle`, `pedestrian` face local +X!
    # Southbound 155.75 deg CW from North -> math angle = 90 - 155.75 = -65.75 deg
    # Northbound 336.56 deg CW from North -> math angle = 90 - 336.56 = -246.56 deg = +113.44 deg
    sb_yaw = math.radians(-65.75)
    nb_yaw = math.radians(113.44)

    # Keep foreground directly ahead of `Ref_SD_01_axis` (-13029.9, 13934.4) unobstructed so turn arrows & guardrail read clearly!
    for wy_c, u_c, yaw_c, col_k, is_tall in (
        (13984.0, -0.4, sb_yaw, "pearl", False),
        (13991.0, 3.1, sb_yaw, "charcoal_car", True),
        (13896.0, -4.0, sb_yaw, "silver_warm", False),
        (13962.0, -1.4, nb_yaw, "pearl", True),
        (13978.0, 2.2, nb_yaw, "slate", False),
        (13988.0, -1.4, nb_yaw, "bone", False),
    ):
        cx = (x_west_center(wy_c) + u_c / W_COS) if yaw_c == sb_yaw else (x_east_center(wy_c) + u_c / E_COS)
        if cx <= -13004.0 and wy_c <= 13994.5:
            car(root.child((cx - ox, wy_c - oy, 0.0), yaw_c), tm, tm[col_k], tall=is_tall)

    # Silver minivan/SUV parked at east corner pocket (`SD_01_axis` right / `SD_01_facade` center!)
    car(root.child((-13019.8 - ox, 13982.5 - oy, 0.15), math.radians(24.0)), tm, tm["silver_warm"], tall=True)

    # Cyclist on east bike lane & winter pedestrians on west/east sidewalks (`SD_01_facade` cyclist!)
    cycle(root.child((x_east_center(13954.0) + 7.1 / E_COS - ox, 13954.0 - oy, 0.0), nb_yaw), tm, tm["pearl"], electric=True, rider=tm["cotton"], summer=False)
    pedestrian(root.child((x_west_center(13955.0) - 10.6 / W_COS - ox, 13955.0 - oy, 0.15), nb_yaw), tm, tm["ink"], tm["denim"], index=1, winter=True)
    pedestrian(root.child((x_west_center(13970.0) - 10.9 / W_COS - ox, 13970.0 - oy, 0.15), sb_yaw), tm, tm["clay"], tm["ink"], index=3, winter=True)
