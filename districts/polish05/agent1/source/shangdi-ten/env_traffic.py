"""Polish 01 · shangdi-ten · env_traffic. Derived from frozen BJ13, unchanged ENU frame."""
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
            scale=1.42 if near else 1.29, fine_branches=near, trunk_sides=14 if near else 9, lime=lime,
        )

    # The gate gap and the access to the east building are left clear.
    for idx,st in enumerate((45.6,82.6,94.4,106.6,119.8,130.9,144.5,158.1,171.7,190.2)):
        position=s10.child((st,12.38,.15))
        position.box((0.,0.,.021),(1.,1.09,.044),soil)
        winter_street_tree(position,Random(51110+idx),bark,twig,scale=1.38+.085*(idx%4),fine_branches=True,trunk_sides=11,lime=lime)
    south_s = [-72.0, -48.0, -24.0, 14.0, 27.0, 40.0, 51.5, 65.5, 76.0, 86.5, 97.5, 108.5, 133.5, 146.5, 160.0, 175.0, 194.0, 218.0]
    for idx, st in enumerate(south_s):
        near = 38.0 <= st <= 125.0
        tsc = s10.child((st, -12.1, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.15, 1.15, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 1.00), (0.0, 0.0, 1.12), 0.19, yellow_band, 12)
        winter_street_tree(
            tsc, Random(63200 + idx), bark, twig,
            scale=1.36 if near else 1.22, fine_branches=near, trunk_sides=14 if near else 9, lime=lime,
        )

    for i,st in enumerate((61.,70.,79.,88.,97.,106.,115.,125.,135.,145.,154.,163.)):
        grove=s10.child((st,-22.0,.15))
        winter_street_tree(grove,Random(64400+i),bark,twig,scale=1.35+.09*(i%3),
                           fine_branches=i<7,trunk_sides=10,lime=lime)
    for idx, st_in in enumerate((22.0, 38.0, 54.0, 70.0, 102.0, 138.0, 158.0, 180.0, 204.0)):
        winter_street_tree(
            s10.child((st_in, -18.4, 0.15)), Random(63400 + idx), bark, twig,
            scale=1.05, fine_branches=(50.0 <= st_in <= 110.0), trunk_sides=10,
        )
    for idx, sp_c in enumerate((62.0, 86.0, 112.0, 148.0, 170.0)):
        evergreen_cypress(s10.child((sp_c, -18.0, 0.15)), Random(63500 + idx), bark, pine_mats, height=7.8, radius=1.7)

    for sl in (-56.0, -10.0, 32.0, 74.5, 116.0, 158.0, 204.0):
        _avenue_lamp_10th(s10, galv, lamp_emit, 3.0 if sl == -10.0 else sl, -11.6)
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

    # 4. Chuangye North Rd × Shangdi 9th St T-Junction Foliage, `融科融智` Pine Belt & Attested Poles (`BD_010 H03-JJ-F/R`!)
    # (a) Dense evergreen conifer + winter deciduous tree screen behind the unbroken south `融科融智` fence (`BJ13_H03_01` center!)
    for idx_rk, (rx, ry, r_ht) in enumerate((
        (-13556.0, 15313.5, 7.6), (-13542.0, 15318.0, 8.2), (-13530.0, 15321.8, 7.8),
        (-13518.0, 15325.6, 8.4), (-13507.5, 15329.0, 8.0), (-13497.0, 15332.2, 8.6),
        (-13487.0, 15335.4, 8.2), (-13477.0, 15338.5, 7.9), (-13466.5, 15341.8, 8.3),
        (-13455.0, 15345.4, 7.7), (-13442.0, 15349.5, 8.1), (-13428.0, 15353.8, 7.5),
    )):
        if not road_clear.contains(Point(rx, ry)):
            evergreen_cypress(root.child((rx - ox, ry - oy, 0.16)), Random(63810 + idx_rk), bark, pine_mats, height=r_ht*1.30, radius=2.30)

    # Second row sits behind the fence, on the campus side of the nine-street frontage.
    for i in range(19):
        x = -13541.0 + i * 5.1
        y = 15338.5 + (x + 13490.) * .312 - (7.6 + (i % 3) * .78)
        tree = root.child((x-ox,y-oy,.15))
        if i % 3 == 0:
            winter_street_tree(tree,Random(65012+i),bark,twig,scale=1.55,fine_branches=True,trunk_sides=12)
        else:
            evergreen_cypress(tree,Random(65160+i),bark,pine_mats,height=10.6+(i%4)*.95,radius=2.65)
    jj_poplars = (
        # South `融科融智` sidewalk/fence winter trees (`H03-JJ-F` center)
        (-13548.0, 15319.8, True), (-13533.0, 15324.5, True), (-13518.5, 15329.0, True),
        (-13503.5, 15333.7, True), (-13488.5, 15338.4, True), (-13473.5, 15343.1, True),
        (-13458.5, 15347.8, True), (-13443.0, 15352.6, False),
        # NW `数码科技广场` & NE `京蒙高科` sidewalk winter poplars (`H03-JJ-R` left & right!)
        (-13556.0, 15343.2, False), (-13541.0, 15347.9, True), (-13527.5, 15352.1, True),
        (-13462.0, 15371.6, True), (-13447.0, 15376.3, True), (-13432.0, 15381.0, False),
        # Chuangye North Rd (`创业北路`) east & west sidewalk winter poplars (`BJ13_H03_01` flanking tree rows!)
        (-13510.2, 15378.5, True), (-13516.8, 15395.5, True), (-13523.4, 15412.5, True), (-13530.0, 15429.5, False),
        (-13490.2, 15381.5, True), (-13496.8, 15398.5, True), (-13503.4, 15415.5, True), (-13510.0, 15432.5, False),
    )
    for idx_jp, (jx, jy, jfine) in enumerate(jj_poplars):
        if road_clear.contains(Point(jx, jy)):
            continue
        jt = root.child((jx - ox, jy - oy, 0.15))
        jt.box((0.0, 0.0, 0.015), (1.05, 1.05, 0.03), soil)
        jt.cylinder((0.0, 0.0, 0.96), (0.0, 0.0, 1.08), 0.17, yellow_band, 10)
        winter_street_tree(jt, Random(63860 + idx_jp), bark, twig, scale=1.34 if jfine else 1.14, fine_branches=jfine, trunk_sides=12 if jfine else 8, lime=lime)

    # (b) Attested T-junction poles (`BD_010 H03-JJ-F` & `H03-JJ-R` anchor `路口杆`!):
    # NE corner: silver lamp pole with mid-pole electrical cabinet (`-13483.8, 15366.8`) + black pedestrian signal post (`-13481.4, 15363.8`)
    ne_pole = root.child((-13483.8 - ox, 15366.8 - oy, 0.15), math.radians(-110.0))
    ne_pole.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.6), 0.125, galv, 10, r2=0.075)
    ne_pole.cylinder((0.0, 0.0, 9.1), (0.0, 2.0, 9.8), 0.045, galv, 8)
    ne_pole.box((0.0, -0.18, 2.85), (0.46, 0.30, 0.62), galv)
    ne_ped = root.child((-13481.4 - ox, 15363.8 - oy, 0.15), math.radians(160.0))
    ne_ped.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 3.15), 0.065, sig_dark, 8)
    ne_ped.box((0.0, -0.10, 2.65), (0.28, 0.22, 0.68), sig_dark)
    ne_ped.cylinder((0.0, -0.22, 2.80), (0.0, -0.24, 2.80), 0.08, sig_red, 8)
    ne_ped.cylinder((0.0, -0.22, 2.50), (0.0, -0.24, 2.50), 0.08, sig_grn, 8)

    # NW corner: vertical 3-lamp traffic signal post (`-13509.2, 15359.0`) + red/blue no-stopping circular sign (`-13517.5, 15354.5`)
    nw_sig = root.child((-13509.2 - ox, 15359.0 - oy, 0.15), math.radians(-20.0))
    nw_sig.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 4.35), 0.085, galv, 10)
    nw_sig.box((0.0, -0.12, 3.55), (0.30, 0.22, 0.92), sig_dark)
    nw_sig.cylinder((0.0, -0.24, 3.82), (0.0, -0.26, 3.82), 0.085, sig_red, 8)
    nw_sig.cylinder((0.0, -0.24, 3.28), (0.0, -0.26, 3.28), 0.085, sig_grn, 8)

    nw_np = root.child((-13517.5 - ox, 15354.5 - oy, 0.15), math.radians(-18.0))
    nw_np.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.45), 0.045, galv, 8)
    nw_np.cylinder((0.0, -0.04, 2.25), (0.0, 0.04, 2.25), 0.24, sig_red, 12)

    # South sidewalk streetlamps along Shangdi 9th St (`H03-JJ-F` background!)
    for lx9, ly9 in ((-13512.0, 15331.2), (-13468.0, 15345.0)):
        if not road_clear.contains(Point(lx9, ly9)):
            _median_dual_lamp_world(root, galv, lamp_emit, lx9, ly9, 72.6)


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

    # HE-F/R: compact groups, deliberately broken opposite the pedestrian entries.
    for i,x in enumerate((154.8,155.75,156.7,159.55,160.49,161.43,162.37,166.72,167.67,168.62,174.15,175.12,176.09,187.1,188.11)):
        cycle(s10.child((x,13.87+(i%3)*.13,.15),1.22+.092*(i%4)),tm,tm[('ink','charcoal_car','pearl','blue')[i%4]],electric=(i%4!=0),rider=None)
    # Parked e-bikes seen beyond the frost wrap, leaving the through walk and gate free.
    for j,x in enumerate((79.86,80.84,84.32,85.34,87.16,90.89,91.98)):
        cycle(s10.child((x,14.92+.077*(j%3),.15),1.16+.123*(j%5)),tm,tm[('ink','pearl','blue','charcoal_car')[j%4]],electric=(j not in (1,5)),rider=None)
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
        (80.9, 22.4, math.pi * 0.5, "pearl", False),
        (86.1, 22.4, -math.pi * 0.5, "slate", False),
        (96.5, 22.4, math.pi * 0.5, "slate", False),
        (101.7, 22.4, -math.pi * 0.5, "charcoal_car", True),
        (109.5, 22.4, math.pi * 0.5, "bone", False),
        (117.3, 22.4, -math.pi * 0.5, "charcoal_car", False),
        (127.7, 22.4, -math.pi * 0.5, "pearl", True),
        (130.3, 22.4, math.pi * 0.5, "slate", True),
        (140.7, 22.4, math.pi * 0.5, "silver_warm", False),
        (114.7, 22.4, -math.pi * 0.5, "charcoal_car", True),
    ):
        car(s10.child((ps, pv, 0.135), pyaw), tm, tm[pcol], tall=ptall)

    # 6. Distant Shangdi 10th St Eastbound & Westbound Commuter Cars
    car(s10.child((124.0, -1.8, 0.0), 0.0), tm, tm["pearl"], tall=False)
    car(s10.child((156.0, -5.2, 0.0), 0.0), tm, tm["charcoal_car"], tall=True)
    car(s10.child((138.0, 1.8, 0.0), math.pi), tm, tm["silver_warm"], tall=False)
    car(s10.child((172.0, 5.2, 0.0), math.pi), tm, tm["bone"], tall=True)

    # 7. Grounded Vehicles & Pedestrians at Information Rd × 8th St (white car set back from the stop bar),
    #    One-Way Information North Rd, and Chuangye North Rd × Shangdi 9th St T-Junction (`BD_010 H03-JJ-F/R`!)
    _car_world(root, tm, -13496.446, 15029.636, 0.0, 337.445, "pearl", tall=False)
    _car_world(root, tm, -13479.0, 15058.4, 0.0, 66.0, "charcoal_car", tall=True)
    _car_world(root, tm, -13548.5, 15028.8, 0.0, 66.2, "silver_warm", tall=False)
    _car_world(root, tm, -13866.0, 15557.5, 0.0, 163.0, "slate", tall=False)

    # 9th St × Chuangye North Rd T-junction vehicles (`H03-JJ-F`: turning gold/champagne taxi + westbound dark SUV!)
    _car_world(root, tm, -13490.2, 15349.4, 0.0, 72.6, "champagne", tall=False)
    _car_world(root, tm, -13499.2, 15356.8, 0.0, 252.6, "charcoal_car", tall=True)

    # Curved row of parked blue shared bicycles around NW rounded corner curb (`H03-JJ-F` right & `H03-JJ-R` left!)
    for idx_sb, (bx_9, by_9, byaw_9) in enumerate((
        (-13524.0, 15354.45, 1.3), (-13522.2, 15355.05, 1.3), (-13520.4, 15353.8, 1.3),
        (-13518.6, 15354.5, 1.2), (-13516.8, 15355.4, 1.1), (-13515.0, 15356.5, 0.9),
        (-13513.4, 15357.9, 0.7), (-13511.9, 15359.5, 0.5), (-13510.6, 15361.3, 0.3),
        (-13509.6, 15363.2, 0.2), (-13508.9, 15365.2, 0.1), (-13508.5, 15367.2, 0.1),
    )):
        cycle(root.child((bx_9 - ox, by_9 - oy, 0.15), byaw_9), tm, tm["blue"], electric=False, rider=None)

    # Moving e-bike riders at 9th St T-junction (`H03-JJ-F` foreground right & `H03-JJ-R` foreground!)
    cycle(root.child((-13495.2 - ox, 15371.5 - oy, 0.0), 0.5 * math.pi - math.radians(159.3)), tm, tm["charcoal_car"], electric=True, rider=tm["silver_warm"], summer=False)
    cycle(root.child((-13506.0 - ox, 15341.8 - oy, 0.0), 0.5 * math.pi - math.radians(72.6)), tm, tm["silver_warm"], electric=True, rider=tm["ink"], summer=False)

    pedestrian(root.child((-13479.8 - ox, 15012.5 - oy, 0.15), 2.0), tm, tm["ink"], tm["denim"], index=3, winter=True)
    pedestrian(root.child((-13462.5 - ox, 15056.2 - oy, 0.15), -0.4), tm, tm["clay"], tm["ink"], index=1, winter=True)
    pedestrian(root.child((-13483.0 - ox, 15369.5 - oy, 0.15), -1.2), tm, tm["ink"], tm["ink"], index=0, winter=True)
