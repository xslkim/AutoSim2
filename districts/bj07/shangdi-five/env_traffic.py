"""Winter campus street trees, round boxwood shrubs, CCTV lamps, signs & traffic (`shangdi-five`)."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import INFO_EAST_PTS, INFO_WEST_PTS, ORIGIN, P5_0, YAW5


def _campus_cctv_lamp(scope, pole_mat: int, white_mat: int, emit_mat: int, s_pos: float, v_pos: float, has_cam: bool = False) -> None:
    """Silver campus streetlamp with curved luminaire arm & optional CCTV crossbar (`SD_03_axis` right foreground!)."""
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
    """Cantilevered blue directional road guide sign ahead of `SD_03_axis` near Chuangye Rd (`上地五街 / 创业路`)."""
    sc = scope.child((s_pos, v_pos, 0.15), math.pi * 0.5)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.8), 0.12, galv, 10)
    sc.beam((0.0, 0.0, 5.4), (3.6, 0.0, 5.4), 0.12, 0.12, galv)
    sc.beam((0.0, 0.0, 4.2), (3.6, 0.0, 4.2), 0.10, 0.10, galv)
    sc.box((2.2, -0.05, 4.8), (2.8, 0.06, 1.55), blue_mat)
    sc.text_3d("上地五街 ↑", (2.2, -0.10, 5.15), 0.24, white_mat, local_yaw=0.0, max_width=2.4, bold=True, depth=0.02)
    sc.text_3d("← 创业路 →", (2.2, -0.10, 4.50), 0.22, white_mat, local_yaw=0.0, max_width=2.4, bold=True, depth=0.02)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    s5 = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)

    bark = ir.mat("SD5_E_Bark", "#584f45", rough=0.88)
    twig = ir.mat("SD5_E_Twig", "#6d6254", rough=0.84)
    yellow_band = ir.mat("SD5_E_TreeBandYel", "#d5a326", kind="paint", rough=0.58)
    soil = ir.mat("SD5_E_Soil", "#433a30", rough=0.93)
    shrub_mats = (
        ir.mat("SD5_E_Shrub0", "#2d3b23", kind="leaf", rough=0.84),
        ir.mat("SD5_E_Shrub1", "#3a4b2c", kind="leaf", rough=0.80),
        ir.mat("SD5_E_Shrub2", "#485c37", kind="leaf", rough=0.77),
    )
    galv = ir.mat("SD5_E_Galv", "#b2b8bf", kind="metal", rough=0.34, metal=0.68)
    sign_back = ir.mat("SD5_E_SignBack", "#8a9096", kind="metal", rough=0.45, metal=0.48)
    sign_blue = ir.mat("SD5_E_SignBlue", "#1c5ba8", kind="paint", rough=0.34)
    sign_red = ir.mat("SD5_E_SignRed", "#c63028", kind="paint", rough=0.36)
    sign_white = ir.mat("SD5_E_SignWhite", "#f1f1ec", kind="paint", rough=0.34)
    lamp_emit = ir.mat("SD5_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. Shangdi 5th St Lacy Winter Street Trees (`SD_03_axis` left & right!) & Spherical Winter Boxwood Shrubs
    # North sidewalk trees (`v = +6.6`, pausing across `[43.0, 64.5]` for Gaoli 2000 campus gate apron!)
    for idx, s_t in enumerate((26.0, 38.0, 67.5, 78.5, 90.0, 102.0, 114.5, 127.0, 162.0, 178.0)):
        near = 35.0 <= s_t <= 95.0
        tsc = s5.child((s_t, 6.6, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.10, 1.10, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 0.95), (0.0, 0.0, 1.08), 0.18, yellow_band, 12)
        winter_street_tree(tsc, Random(62100 + idx), bark, twig, scale=1.06 if near else 0.96, fine_branches=near, trunk_sides=14 if near else 9)

    # South sidewalk trees (`v = -6.5`, prominent arching winter branches on right of `SD_03_axis`!)
    for idx, s_t in enumerate((35.0, 47.0, 58.5, 70.5, 82.5, 94.5, 107.0, 120.0, 133.0, 162.0, 178.0)):
        near = 44.0 <= s_t <= 96.0
        tsc = s5.child((s_t, -6.5, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.10, 1.10, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 0.95), (0.0, 0.0, 1.08), 0.18, yellow_band, 12)
        winter_street_tree(tsc, Random(62200 + idx), bark, twig, scale=1.10 if near else 0.98, fine_branches=near, trunk_sides=14 if near else 9)

    # Clipped round winter boxwood shrubs along the south red-brick sidewalk (`SD_03_axis` right foreground!)
    for ks_b in range(16):
        sb_pos = 48.0 + ks_b * 4.2
        if sb_pos <= 132.0:
            s5.cylinder((sb_pos, -8.35, 0.15), (sb_pos, -8.35, 0.78), 0.58, shrub_mats[ks_b % 3], 10, r2=0.46)

    # 2. Campus Lamps, Foreground Signpost (`SD_03_facade` left!), Gate Speed-Limit Sign (`SD_detail_02` left!) & Blue Sign
    _campus_cctv_lamp(s5, galv, sign_white, lamp_emit, 57.4, -6.1, has_cam=True)   # Exact pole beside white Peugeot!
    for sl_p in (28.0, 86.0, 115.0, 166.0):
        _campus_cctv_lamp(s5, galv, sign_white, lamp_emit, sl_p, -6.1, has_cam=(sl_p == 86.0))
        _campus_cctv_lamp(s5, galv, sign_white, lamp_emit, sl_p + 10.0, 6.1, has_cam=False)

    # Cantilevered silver campus sign & roadside guide post just west of gate ramp (`s = 43.8, v = 5.65`, `SD_03_facade` left & `N02-GL-F`!)
    fg_sign = s5.child((43.8, 5.65, 0.15), -0.18)
    fg_sign.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.45), 0.055, galv, 10)
    fg_sign.beam((0.0, 0.0, 3.22), (0.95, 0.0, 3.22), 0.05, 0.05, galv)
    fg_sign.box((0.46, 0.0, 2.76), (0.88, 0.05, 0.78), sign_back)
    fg_sign.box((0.46, -0.03, 2.76), (0.82, 0.02, 0.72), sign_blue)
    fg_sign.box((0.0, 0.0, 1.92), (0.74, 0.05, 0.54), sign_back)

    # Tall silver telecom monopole mast near 5th St East Mouth (`N02-WJ-F` skyline landmark!)
    mast = root.child((-13176.0 - ox, 14382.0 - oy, 0.14))
    mast.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 29.5), 0.34, galv, 12, r2=0.18)
    for zm_a in (25.8, 28.2):
        for ang_m in (0.0, 2.094, 4.189):
            mast.box((0.52 * math.cos(ang_m), 0.52 * math.sin(ang_m), zm_a), (0.18, 0.24, 1.65), sign_white)

    # Campus internal `↑` blue circle & `5` red speed-limit round signs behind scissor gate (`SD_detail_02` far-left!)
    sp_post = s5.child((45.8, 12.2, 0.14), 0.0)
    sp_post.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.35), 0.038, galv, 8)
    sp_post.cylinder((0.0, -0.04, 2.18), (0.0, 0.04, 2.18), 0.22, sign_blue, 14)
    sp_post.cylinder((0.0, -0.04, 1.72), (0.0, 0.04, 1.72), 0.22, sign_red, 14)
    sp_post.cylinder((0.0, -0.05, 1.72), (0.0, 0.05, 1.72), 0.16, sign_white, 14)

    # Cantilevered blue directional road sign ahead near Chuangye Rd (`SD_03_axis` center horizon!)
    _blue_street_sign_5th(s5, galv, sign_blue, sign_white, 108.0, -5.9)

    # 3. Information Rd Corridor Winter Trees & Median Evergreen Cedars (`Y = 14006 .. 14450`, seamlessly matching H01!)
    for idx, (wx0, wy0) in enumerate((
        (-13048.5, 14014.0),
        (-13054.5, 14027.0),
        (-13075.0, 14074.0),
        (-13108.0, 14150.0),
        (-13144.0, 14230.0),
        (-13174.0, 14295.0),
    )):
        evergreen_cypress(root.child((wx0 - ox, wy0 - oy, 0.18)), Random(62400 + idx), bark, shrub_mats, height=8.0, radius=1.7)

    for idx, k_info in enumerate(range(14010, 14310, 26)):
        t_f = (k_info - 14000.0) / 314.82
        wx_iw = -13055.055 + t_f * (-13196.17 - (-13055.055)) - 10.4
        winter_street_tree(root.child((wx_iw - ox, float(k_info) - oy, 0.15)), Random(62500 + idx), bark, twig, scale=0.92)


def build_traffic(ir, root) -> None:
    """Grounded vehicles, parked bicycles & winter pedestrians matching `SD_03_axis`, `SD_03_facade`, `SD_detail_02`."""
    ox, oy, _ = ORIGIN
    s5 = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    tm = traffic_palette(ir, prefix="SD5_T_")

    # In `s5` scope, `+X` is eastbound (`65.56 deg` along Shangdi 5th St):
    # 1. Parked white Peugeot sedan in right foreground stall (`s = 53.6, v = -4.05`, `SD_03_axis` right!)
    car(s5.child((53.6, -4.05, 0.0), 0.0), tm, tm["pearl"], tall=False)

    # 1b. Parked dark charcoal SUV in left white stall west of Gaoli 2000 gate (`s = 33.8, v = +3.82`, `N02-GL-F` foreground!)
    car(s5.child((33.8, 3.82, 0.0), 0.0), tm, tm["charcoal_car"], tall=True)

    # 2. Parked dark-slate SUV on left curb ahead of campus gate (`s = 72.8, v = +3.82`, `SD_03_axis` & `SD_03_facade` right!)
    car(s5.child((72.8, 3.82, 0.0), 0.0), tm, tm["slate"], tall=True)

    # 3. Distant eastbound sedans along Shangdi 5th St (`SD_03_axis` center horizon!)
    car(s5.child((96.0, 3.82, 0.0), 0.0), tm, tm["pearl"], tall=False)
    car(s5.child((114.0, -0.35, 0.0), 0.0), tm, tm["charcoal_car"], tall=False)

    # 4. Parked blue sedan & silver hatchback inside Gaoli 2000 courtyard (`修复门口穿车`: moved >8 m clear of SW glass corner s=68.56 & >1.6 m clear of boom gate v=14.5!)
    car(s5.child((56.2, 18.5, 0.14), -math.pi * 0.50), tm, tm["blue"], tall=False)
    car(s5.child((59.6, 18.6, 0.14), -math.pi * 0.50), tm, tm["silver_warm"], tall=True)

    # 5. Parked shared bicycles on north sidewalk edge (`s = 65.2, v = 5.4`, `SD_03_axis` mid-left!) & winter pedestrians
    cycle(s5.child((64.8, 5.45, 0.15), 0.35), tm, tm["blue"], electric=False, rider=None)
    cycle(s5.child((65.9, 5.55, 0.15), -0.25), tm, tm["sun"], electric=False, rider=None)

    pedestrian(s5.child((58.5, -6.9, 0.15), 0.0), tm, tm["ink"], tm["ink"], index=0, winter=True)
    pedestrian(s5.child((79.0, 6.8, 0.15), math.pi), tm, tm["clay"], tm["denim"], index=2, winter=True)

    # 6. Vehicles turning right from northbound Information Rd (`w40367328`) into 5th St East Mouth!
    nb_yaw = math.radians(113.44)
    car(root.child((-13168.0 - ox, 14298.0 - oy, 0.0), nb_yaw), tm, tm["pearl"], tall=True)
    car(root.child((-13062.0 - ox, 14018.0 - oy, 0.0), math.radians(-65.75)), tm, tm["silver_warm"], tall=False)
