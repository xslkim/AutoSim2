"""BJ12 H03 `shangdi-ten`: Double Winter Tree Rows, Enhanced 8th St T-Junction Tree Rows & Plinth-Cleared Forecourt Traffic.

BJ12 Upgrades:
  1. Shifts the 6 Huihuang International Plaza forecourt perpendicular parked sedans along their synchronized `2.6 m`
     stalls to `(ps, v = 22.4)` (`ps in (78.3, 83.5, 88.7, 93.9, 104.3, 114.7)`), eliminating the `(-13786.48, 15642.52)`
     front-hood contact with the `89.5` flagpole / granite plinth (`>= 1.40 m` clear across plinth, tire & door heights)
     while keeping all `16` vehicles!
  2. Densifies double-sided lime-washed winter poplar rows & campus courtyard evergreens along Shangdi 8th St
     (`BJ11_H03_01` left, center & right) strictly outside `road_union` and clear of all parked/moving vehicles.
"""

from __future__ import annotations

import math
from random import Random
from shapely.geometry import Point

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import ORIGIN, P10_0, YAW10, build_road_corridors


def _avenue_lamp_10th(scope, pole_mat: int, emit_mat: int, s_pos: float, v_pos: float) -> None:
    p = scope.child((s_pos, v_pos, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.115, pole_mat, 10, r2=0.068)
    reach = 2.10 if v_pos < 0 else -2.10
    p.cylinder((0.0, 0.0, 9.65), (0.0, reach, 10.45), 0.045, pole_mat, 8, r2=0.032)
    p.box((0.0, reach, 10.48), (0.24, 0.52, 0.09), pole_mat)
    p.box((0.0, reach, 10.42), (0.18, 0.42, 0.02), emit_mat)
    p.cylinder((0.0, 0.0, 6.45), (0.0, -0.55 * reach, 6.95), 0.035, pole_mat, 8, r2=0.026)
    p.box((0.0, -0.58 * reach, 6.96), (0.18, 0.36, 0.07), pole_mat)


def _median_dual_lamp_world(root, pole_mat: int, emit_mat: int, wx: float, wy: float, bearing_deg: float) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    p = root.child((wx - ox, wy - oy, 0.20), yaw)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.8), 0.11, pole_mat, 10, r2=0.068)
    for reach in (-2.05, 2.05):
        p.cylinder((0.0, 0.0, 9.2), (0.0, reach, 10.0), 0.042, pole_mat, 8, r2=0.030)
        p.box((0.0, reach, 10.03), (0.24, 0.50, 0.08), pole_mat)
        p.box((0.0, reach, 9.98), (0.18, 0.40, 0.02), emit_mat)


def _signal_cantilever_world(root, pole_mat: int, dark_mat: int, red_m: int, grn_m: int, wx: float, wy: float, arm_bearing_deg: float) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(arm_bearing_deg)
    s = root.child((wx - ox, wy - oy, 0.15), yaw)
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.45), 0.135, pole_mat, 10, r2=0.105)
    s.cylinder((0.0, 0.0, 6.10), (5.8, 0.0, 6.15), 0.085, pole_mat, 8, r2=0.068)
    for xa in (2.8, 4.9):
        s.box((xa, -0.10, 5.82), (0.28, 0.22, 0.72), dark_mat)
        s.box((xa, -0.22, 6.02), (0.16, 0.04, 0.16), red_m)
        s.box((xa, -0.22, 5.62), (0.16, 0.04, 0.16), grn_m)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    _, _, road_union, med_info_poly = build_road_corridors()
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    bark = ir.mat("SD10_E_Bark", "#5e564c", rough=0.88)
    twig = ir.mat("SD10_E_Twig", "#706659", rough=0.84)
    lime = ir.mat("SD10_E_LimeWhite", "#e3e2da", rough=0.82)
    yellow_band = ir.mat("SD10_E_BandYellow", "#d6a428", kind="paint", rough=0.58)
    soil = ir.mat("SD10_E_Soil", "#423a30", rough=0.93)
    pine_mats = (
        ir.mat("SD10_E_Pine0", "#223425", kind="leaf", rough=0.82),
        ir.mat("SD10_E_Pine1", "#2e4431", kind="leaf", rough=0.79),
        ir.mat("SD10_E_Pine2", "#3a543d", kind="leaf", rough=0.76),
    )
    galv = ir.mat("SD10_E_Galv", "#aeb4bc", kind="metal", rough=0.35, metal=0.68)
    sig_dark = ir.mat("SD10_E_SigDark", "#202328", rough=0.52)
    sig_red = ir.mat("SD10_E_SigRed", "#d9322a", rough=0.30, emit=0.80)
    sig_grn = ir.mat("SD10_E_SigGrn", "#28b862", rough=0.30, emit=0.80)
    lamp_emit = ir.mat("SD10_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    north_s = [-72.0, -48.0, -24.0, 12.0, 26.0, 40.0, 51.8, 62.2, 78.5, 89.5, 101.0, 113.0, 125.0, 138.0, 152.0, 166.0, 198.0, 224.0]
    for idx, st in enumerate(north_s):
        near = 38.0 <= st <= 115.0
        tsc = s10.child((st, 12.1, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.15, 1.15, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 1.00), (0.0, 0.0, 1.12), 0.19, yellow_band, 12)
        winter_street_tree(
            tsc, Random(63100 + idx), bark, twig,
            scale=1.14 if near else 1.02, fine_branches=near, trunk_sides=14 if near else 9, lime=lime,
        )

    south_s = [-72.0, -48.0, -24.0, 14.0, 27.0, 40.0, 51.5, 65.5, 76.0, 86.5, 97.5, 108.5, 133.5, 146.5, 160.0, 175.0, 194.0, 218.0]
    for idx, st in enumerate(south_s):
        near = 38.0 <= st <= 125.0
        tsc = s10.child((st, -12.1, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.15, 1.15, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 1.00), (0.0, 0.0, 1.12), 0.19, yellow_band, 12)
        winter_street_tree(
            tsc, Random(63200 + idx), bark, twig,
            scale=1.18 if near else 1.04, fine_branches=near, trunk_sides=14 if near else 9, lime=lime,
        )

    for idx, st_in in enumerate((22.0, 38.0, 54.0, 70.0, 102.0, 138.0, 158.0, 180.0, 204.0)):
        winter_street_tree(
            s10.child((st_in, -18.4, 0.15)), Random(63400 + idx), bark, twig,
            scale=1.05, fine_branches=(50.0 <= st_in <= 110.0), trunk_sides=10,
        )
    for idx, sp_c in enumerate((62.0, 86.0, 112.0, 148.0, 170.0)):
        evergreen_cypress(s10.child((sp_c, -18.0, 0.15)), Random(63500 + idx), bark, pine_mats, height=7.8, radius=1.7)

    for sl in (-56.0, -10.0, 32.0, 74.5, 116.0, 158.0, 204.0):
        _avenue_lamp_10th(s10, galv, lamp_emit, sl, -11.6)
        _avenue_lamp_10th(s10, galv, lamp_emit, sl + 11.0, 11.6)

    cctv = s10.child((62.8, 12.5, 0.15))
    cctv.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.4), 0.085, galv, 10)
    cctv.box((0.0, -0.10, 3.2), (0.42, 0.12, 0.58), lime)

    # 3. Information Rd North Terminal & Shangdi 8th St Double-Sided Tree Rows & Courtyard Evergreens (`BJ11_H03_01/02`)
    south_trees_world = (
        (-13476.6, 15005.5, True),
        (-13481.5, 15016.8, True),
        (-13486.4, 15028.0, True),
        (-13515.4, 15005.2, True),
        (-13520.3, 15016.4, True),
        (-13525.1, 15027.2, True),
        # Shangdi 8th St north & south sidewalks (`w26328072`)
        (-13590.0, 15016.8, False),
        (-13572.0, 15024.8, True),
        (-13554.0, 15032.8, True),
        (-13536.0, 15041.8, True),
        (-13520.5, 15048.8, True),
        (-13504.5, 15055.9, True),
        (-13488.5, 15063.0, True),
        (-13470.5, 15071.0, True),
        (-13457.5, 15076.8, True),
        (-13433.0, 15087.6, False),
        (-13415.0, 15095.6, False),
        (-13564.0, 15014.0, True),
        (-13545.0, 15022.4, True),
        (-13476.0, 15053.2, True),
        (-13458.0, 15061.2, True),
        (-13438.0, 15070.1, True),
        (-13418.0, 15079.0, False),
    )
    road_clear = road_union.buffer(1.25)
    for idx_t, (tx, ty, fine) in enumerate(south_trees_world):
        if road_clear.contains(Point(tx, ty)):
            continue
        tsc = root.child((tx - ox, ty - oy, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.05, 1.05, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 0.95), (0.0, 0.0, 1.07), 0.17, yellow_band, 10)
        winter_street_tree(
            tsc, Random(63600 + idx_t), bark, twig,
            scale=1.08 if fine else 0.98, fine_branches=fine, trunk_sides=12 if fine else 8, lime=lime,
        )

    # Campus courtyard evergreen conifers behind north-of-8th-St iron fence (`BJ11_H03_01` background depth!)
    for idx_cp, (cx_p, cy_p) in enumerate((
        (-13548.0, 15044.5), (-13524.0, 15055.2), (-13498.0, 15066.8), (-13474.0, 15077.5), (-13426.0, 15099.0),
    )):
        if not road_clear.contains(Point(cx_p, cy_p)):
            evergreen_cypress(root.child((cx_p - ox, cy_p - oy, 0.16)), Random(63750 + idx_cp), bark, pine_mats, height=6.6, radius=1.40)

    for idx_m, (mx, my) in enumerate(((-13497.9, 15007.2), (-13503.0, 15019.0), (-13508.2, 15030.8))):
        if med_info_poly.buffer(-0.75).contains(Point(mx, my)):
            evergreen_cypress(root.child((mx - ox, my - oy, 0.20)), Random(63700 + idx_m), bark, pine_mats, height=5.8, radius=1.15)
    if med_info_poly.buffer(-0.55).contains(Point(-13500.4, 15013.2)):
        _median_dual_lamp_world(root, galv, lamp_emit, -13500.4, 15013.2, 336.5)
    if med_info_poly.buffer(-0.55).contains(Point(-13505.8, 15025.4)):
        _median_dual_lamp_world(root, galv, lamp_emit, -13505.8, 15025.4, 336.8)

    _signal_cantilever_world(root, galv, sig_dark, sig_red, sig_grn, -13495.5, 15044.8, 246.5)
    for lx8, ly8, lbrg in ((-13530.0, 15044.5, 156.2), (-13464.0, 15073.8, 156.2), (-13426.0, 15075.5, 336.2)):
        if not road_clear.contains(Point(lx8, ly8)):
            _median_dual_lamp_world(root, galv, lamp_emit, lx8, ly8, lbrg)


def _car_world(root, tm: dict, wx: float, wy: float, wz: float, bearing_deg: float, color_key: str, tall: bool = False) -> None:
    ox, oy, _ = ORIGIN
    yaw = 0.5 * math.pi - math.radians(bearing_deg)
    car(root.child((wx - ox, wy - oy, wz), yaw), tm, tm[color_key], tall=tall)


def build_traffic(ir, root) -> None:
    """Grounded SUVs/sedans (`16` vehicles preserved!), cyclists & commuters on 10th St and Information Rd × 8th St."""
    ox, oy, _ = ORIGIN
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)
    tm = traffic_palette(ir, prefix="SD10_T_")

    # 1. Foreground SUVs at Huihuang Plaza Parking Exit (`SD_02_facade` & `SD_detail_03`)
    car(s10.child((66.8, 12.4, 0.07), -math.pi * 0.42), tm, tm["charcoal_car"], tall=True)
    car(s10.child((69.8, 7.4, 0.0), -math.pi * 0.86), tm, tm["slate"], tall=True)

    # 2. North Crosswalk Parked E-Bikes & Winter IT Commuters
    for es, ev, eyaw, ecol in (
        (56.2, 10.9, 0.25, "charcoal_car"),
        (57.8, 10.8, 0.15, "ink"),
        (59.5, 11.1, -0.35, "blue"),
        (61.4, 10.9, -0.85, "charcoal_car"),
        (76.2, 9.6, 0.10, "charcoal_car"),
    ):
        cycle(s10.child((es, ev, 0.15 if ev > 10.4 else 0.0), eyaw), tm, tm[ecol], electric=True, rider=None)

    # 3. Opposite-Side (South) Commuter Bicycle Row under Blue Bike Shelter
    south_bike_colors = ("sun", "blue", "silver_warm", "red", "sun", "blue", "ink", "sun", "blue", "silver_warm", "sun", "blue")
    for idx_b, bs_pos in enumerate((46.5, 48.0, 49.5, 51.0, 75.5, 77.4, 79.3, 81.2, 83.4, 85.8, 88.4, 91.2)):
        bv = -14.55 if bs_pos < 60.0 else -14.85
        byaw = math.pi * 0.48 + (idx_b % 3 - 1) * 0.09
        is_elec = (idx_b % 4 == 3)
        cycle(s10.child((bs_pos, bv, 0.15), byaw), tm, tm[south_bike_colors[idx_b]], electric=is_elec, rider=None)

    pedestrian(s10.child((58.4, 12.8, 0.15), -0.4), tm, tm["ink"], tm["ink"], index=0, winter=True)
    pedestrian(s10.child((59.6, 12.6, 0.15), 2.4), tm, tm["ink"], tm["denim"], index=2, winter=True)
    pedestrian(s10.child((57.1, 13.1, 0.15), -1.1), tm, tm["clay"], tm["ink"], index=4, winter=True)
    pedestrian(s10.child((69.0, -13.2, 0.15), 0.0), tm, tm["olive"], tm["denim"], index=1, winter=True)

    # 4. Commuter Cyclists & Delivery Riders in Opposite-Side (South) Eastbound Bike Lane (`v = -8.4`)
    cycle(s10.child((71.5, -8.55, 0.0), 0.0), tm, tm["blue"], electric=False, rider=tm["ink"], summer=False)
    cycle(s10.child((84.5, -8.25, 0.0), 0.0), tm, tm["charcoal_car"], electric=True, rider=tm["sun"], summer=False)
    cycle(s10.child((104.0, -8.65, 0.0), 0.0), tm, tm["sun"], electric=False, rider=tm["clay"], summer=False)

    # 5. Forecourt Surface Parking Lot Sedans (`v = 22.4` centered inside synchronized `2.6 m` bays `77.0 + k * 2.6`,
    #    keeping >= 1.40 m clear behind the `v <= 18.65` monument plinth & 3 flagpoles!)
    for ps, pv, pyaw, pcol, ptall in (
        (78.3, 22.4, -math.pi * 0.5, "charcoal_car", True),
        (83.5, 22.4, -math.pi * 0.5, "red", False),
        (88.7, 22.4, -math.pi * 0.5, "charcoal_car", False),
        (93.9, 22.4, -math.pi * 0.5, "pearl", True),
        (104.3, 22.4, -math.pi * 0.5, "silver_warm", False),
        (114.7, 22.4, -math.pi * 0.5, "charcoal_car", True),
    ):
        car(s10.child((ps, pv, 0.135), pyaw), tm, tm[pcol], tall=ptall)

    # 6. Distant Shangdi 10th St Eastbound & Westbound Commuter Cars
    car(s10.child((124.0, -1.8, 0.0), 0.0), tm, tm["pearl"], tall=False)
    car(s10.child((156.0, -5.2, 0.0), 0.0), tm, tm["charcoal_car"], tall=True)
    car(s10.child((138.0, 1.8, 0.0), math.pi), tm, tm["silver_warm"], tall=False)
    car(s10.child((172.0, 5.2, 0.0), math.pi), tm, tm["bone"], tall=True)

    # 7. Grounded Vehicles & Pedestrians at Information Rd × Shangdi 8th St T-junction & One-Way Information North Rd
    _car_world(root, tm, -13494.4, 15031.2, 0.0, 337.2, "pearl", tall=False)
    _car_world(root, tm, -13479.0, 15058.4, 0.0, 66.0, "charcoal_car", tall=True)
    _car_world(root, tm, -13548.5, 15028.8, 0.0, 66.2, "silver_warm", tall=False)
    _car_world(root, tm, -13866.0, 15557.5, 0.0, 163.0, "slate", tall=False)

    pedestrian(root.child((-13479.8 - ox, 15012.5 - oy, 0.15), 2.0), tm, tm["ink"], tm["denim"], index=3, winter=True)
    pedestrian(root.child((-13462.5 - ox, 15056.2 - oy, 0.15), -0.4), tm, tm["clay"], tm["ink"], index=1, winter=True)
