"""BJ08 C13 `jinchan` greenery, signals & traffic — Seam-clear 15 m north zone & Jinchan South Rd (`Route_01`) corridor life.

Key BJ08 upgrades:
  1. Strict 15 m seam-clearance (`避开共界前后 15 m 的诊断车道`): ZERO vehicles, cyclists or pedestrians in
     `Y in [-5015.0, -5000.0]` (`ly in [485.0, 500.0]`)!
  2. Extends central median winter shrub belt, west/east street-tree colonnades, twin-arm avenue streetlamps,
     overhead signal mast arms, and `金蝉南路` direction signboard south across `Y ≈ -5285` (`ly ≈ 215`) to `Y = -5470` (`ly = 30`).
  3. Adds grounded southbound/northbound/turning vehicles, e-bikes & crosswalk pedestrians around Jinchan South Rd
     for `Route_01` (`eye = [3196, -5235]`), keeping `Route_01` & both diagnostic `paths` unobstructed.
"""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import PLAZA_Z


def _cantilever_sign_back(root, pole_mat, panel_mat, x: float, y: float) -> None:
    s = root.child((x, y, 0.16))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.45), 0.14, pole_mat, 12)
    s.beam((0.0, 0.0, 6.15), (4.6, 0.0, 6.15), 0.12, 0.14, pole_mat)
    s.beam((0.0, 0.0, 5.15), (4.6, 0.0, 5.15), 0.12, 0.14, pole_mat)
    s.box((2.95, 0.08, 5.65), (3.15, 0.06, 1.55), panel_mat)


def _signal_mast_arm(root, pole_mat, dark_mat, red_mat, grn_mat, x: float, y: float, dx_arm: float, dy_arm: float = 0.0) -> None:
    s = root.child((x, y, 0.16))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.5), 0.13, pole_mat, 10, r2=0.095)
    s.beam((0.0, 0.0, 6.10), (dx_arm, dy_arm, 6.10), 0.14, 0.18, pole_mat)
    for frac in (0.48, 0.85):
        hx, hy = dx_arm * frac, dy_arm * frac
        s.box((hx, hy, 6.10), (0.85 if abs(dx_arm) > abs(dy_arm) else 0.24, 0.24 if abs(dx_arm) > abs(dy_arm) else 0.85, 0.36), dark_mat)
        s.box((hx - 0.18, hy, 6.10), (0.14, 0.28, 0.14), red_mat)
        s.box((hx + 0.18, hy, 6.10), (0.14, 0.28, 0.14), grn_mat)


def _twin_arm_avenue_lamp(root, pole_mat, emit_mat, x: float, y: float) -> None:
    p = root.child((x, y, 0.20))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.12, pole_mat, 10, r2=0.07)
    for sx in (-1.0, 1.0):
        p.beam((0.0, 0.0, 9.7), (sx * 2.1, 0.0, 10.8), 0.05, 0.06, pole_mat)
        p.box((sx * 2.2, 0.0, 10.78), (0.42, 0.18, 0.05), emit_mat)


def build_env(ir, root) -> None:
    bark = ir.mat("JC_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JC_E_Twig", "#706558", rough=0.84)
    pole_silver = ir.mat("JC_E_PoleSilver", "#b8bec4", kind="metal", rough=0.34, metal=0.62)
    panel_grey = ir.mat("JC_E_SignBack", "#8d949b", kind="metal", rough=0.45, metal=0.48)
    dark_sig = ir.mat("JC_E_DarkSig", "#25292e", kind="metal", rough=0.45, metal=0.45)
    sig_red = ir.mat("JC_E_SigRed", "#d9322a", rough=0.32, emit=0.65)
    sig_grn = ir.mat("JC_E_SigGrn", "#2ebc66", rough=0.32, emit=0.65)
    sign_blue = ir.mat("JC_E_DirSignBlue", "#1b56a8", kind="paint", rough=0.34)
    sign_white = ir.mat("JC_E_DirSignWhite", "#f2f2ee", kind="paint", rough=0.32, emit=0.25)
    lamp_emit = ir.mat("JC_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    shrub_mats = (
        ir.mat("JC_E_WinterShrub0", "#4d4332", kind="leaf", rough=0.86),
        ir.mat("JC_E_WinterShrub1", "#5f533e", kind="leaf", rough=0.83),
        ir.mat("JC_E_WinterShrub2", "#6e6149", kind="leaf", rough=0.80),
    )
    hedge_green = (
        ir.mat("JC_E_PlazaHedge0", "#293b25", kind="leaf", rough=0.84),
        ir.mat("JC_E_PlazaHedge1", "#364c30", kind="leaf", rough=0.80),
        ir.mat("JC_E_PlazaHedge2", "#435c3b", kind="leaf", rough=0.78),
    )
    pine_mats = (
        ir.mat("JC_E_Pine0", "#213324", kind="leaf", rough=0.82),
        ir.mat("JC_E_Pine1", "#2c432f", kind="leaf", rough=0.79),
        ir.mat("JC_E_Pine2", "#38533b", kind="leaf", rough=0.76),
    )

    # 1. Central Median Winter Shrub Belt (`split cleanly across Jinchan South Rd` & tapered at north seam!)
    #    - Mid/Plaza segment (`ly in [355, 466], lx = -291.8`)
    root.box((-291.8, 410.5, 0.62), (5.2, 111.0, 0.88), shrub_mats[0])
    hedge_fringe(root.child((-291.8, 420.0, 0.20), pi * 0.5), Random(81311), twig, shrub_mats, 46.0, 5.2, 0.96)
    #    - North seam-aligned median shrub (`ly in [489.5, 499.4], lx = -295.02`, clear of overpass pier at `495.8`!)
    root.box((-295.02, 491.4, 0.58), (3.4, 3.6, 0.78), shrub_mats[0])
    #    - Approach north of Jinchan South Rd (`ly in [231.0, 355.0]`, curving `-296.0 -> -291.8`)
    for ky_m in range(8):
        ym0 = 231.0 + ky_m * 15.5
        u_m = (ym0 + 7.75 - 231.0) / 124.0
        xm_c = -296.0 + u_m * 4.2
        root.box((xm_c, ym0 + 7.6, 0.60), (4.2, 15.0, 0.84), shrub_mats[0 if ky_m % 2 == 0 else 1])
    #    - South of Jinchan South Rd (`ly in [33.0, 199.5], lx = -296.2`)
    root.box((-296.2, 116.2, 0.60), (4.4, 166.0, 0.84), shrub_mats[0])
    root.box((-296.2, 116.2, 0.98), (3.6, 165.0, 0.22), shrub_mats[1])

    # 2. Multi-Layer Plaza Planter Shrubs (`分层绿带` in `E14_facade`)
    for idx_h, (hx, hy0, hy1, hw, hz0, hh, hm) in enumerate((
        (-328.5, 398.5, 416.5, 2.6, 0.42, 0.62, hedge_green),
        (-328.5, 437.0, 451.5, 2.6, 0.42, 0.62, hedge_green),
        (-362.8, 401.5, 418.0, 4.6, 0.50, 0.72, hedge_green),
        (-362.8, 444.5, 460.0, 4.6, 0.50, 0.72, hedge_green),
    )):
        hlen = hy1 - hy0
        root.box((hx, 0.5 * (hy0 + hy1), hz0 + 0.45 * hh), (hw * 0.88, hlen, hh * 0.90), hm[0])
        hedge_fringe(root.child((hx, hy0, hz0), pi * 0.5), Random(81315 + idx_h), twig, hm, hlen, hw, hh)

    # 3. West Grass Verge & South Corridor Winter Street Trees (strictly outside carriageways!)
    for idx, ty in enumerate((374.0, 392.0, 414.2, 434.0, 456.5, 474.0)):
        near = 405.0 <= ty <= 476.0
        winter_street_tree(
            root.child((-309.4, ty, 0.18)),
            Random(71320 + idx),
            bark,
            twig,
            scale=1.16 if abs(ty - 414.2) < 1.0 else (0.94 if near else 0.88),
            fine_branches=near,
            trunk_sides=16 if abs(ty - 414.2) < 1.0 else (12 if near else 9),
        )
    # Southern corridor west-sidewalk & east-sidewalk street-tree colonnades (`ly in [38, 350]`, flanking `Route_01`!)
    for idx, ty_s in enumerate(range(42, 354, 16)):
        if 200 <= ty_s <= 230 or 102 <= ty_s <= 116:
            continue
        near_r = 185 <= ty_s <= 268
        wx_tr = -312.5 if ty_s < 270 else (-312.5 + (ty_s - 270.0) / 85.0 * 3.1)
        winter_street_tree(
            root.child((wx_tr, float(ty_s), 0.16)),
            Random(81400 + idx),
            bark,
            twig,
            scale=0.92 if near_r else 0.86,
            fine_branches=near_r,
            trunk_sides=12 if near_r else 9,
        )
        winter_street_tree(
            root.child((-267.8, float(ty_s), 0.16)),
            Random(81440 + idx),
            bark,
            twig,
            scale=0.92 if near_r else 0.88,
            fine_branches=near_r,
            trunk_sides=12 if near_r else 9,
        )
    # Jinchan South Rd (`金蝉南路`) east arm street trees (`ly = 225.2` & `205.8`)
    for idx, tx_js in enumerate(range(-252, -130, 18)):
        winter_street_tree(root.child((float(tx_js), 225.4, 0.16)), Random(81480 + idx), bark, twig, scale=0.86)
        winter_street_tree(root.child((float(tx_js), 205.6, 0.16)), Random(81500 + idx), bark, twig, scale=0.86)

    # Mid-plaza & inner-park winter trees + evergreen conifer backdrop
    for idx, (px, py, pz, sc) in enumerate((
        (-328.5, 404.0, 0.44, 0.86),
        (-328.5, 412.5, 0.44, 0.84),
        (-328.5, 443.0, 0.44, 0.84),
        (-362.8, 408.5, 0.52, 0.92),
        (-362.8, 452.0, 0.52, 0.94),
        (-346.0, 428.0, PLAZA_Z, 0.88),
        (-336.0, 478.0, PLAZA_Z, 0.88),
        (-326.0, 485.0, PLAZA_Z, 0.86),
        (-291.8, 442.0, 0.20, 0.78),
        (-291.8, 464.0, 0.20, 0.78),
        (-266.0, 432.0, 0.16, 0.90),
        (-266.0, 462.0, 0.16, 0.90),
    )):
        winter_street_tree(root.child((px, py, pz)), Random(71350 + idx), bark, twig, scale=sc, fine_branches=True, trunk_sides=12)

    for idx, (cx_p, cy_p, ht_p) in enumerate((
        (-412.0, 438.0, 8.2),
        (-414.0, 466.0, 8.6),
        (-436.0, 396.0, 9.0),
        (-442.0, 468.0, 8.8),
        (-446.0, 482.0, 8.4),
        (-334.0, 252.0, 7.8),
        (-334.0, 182.0, 7.8),
        (-335.0, 120.0, 8.0),
    )):
        evergreen_cypress(root.child((cx_p, cy_p, PLAZA_Z)), Random(71380 + idx), bark, pine_mats, height=ht_p, radius=1.75)

    # 4. Streetlamps, Traffic Signals & Jinchan South Rd Directional Signage (`Route_01` vista!)
    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 463.2)
    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 421.4)
    root.cylinder((-307.5, 408.6, 0.16), (-307.5, 408.6, 8.8), 0.11, pole_silver, 10)
    for ly_l in (368.0, 408.0, 448.0):
        _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, -291.8, ly_l)
    for ly_ls in (56.0, 98.0, 142.0, 184.0, 246.0, 288.0, 330.0):
        xm_l = -296.2 if ly_ls < 230.0 else -295.6
        _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, xm_l, ly_ls)

    # Jinchan South Rd (`金蝉南路`) signal mast arms & overhead blue lane-direction board facing `Route_01`!
    _signal_mast_arm(root, pole_silver, dark_sig, sig_red, sig_grn, -312.2, 204.2, 9.5, 0.0)
    _signal_mast_arm(root, pole_silver, dark_sig, sig_red, sig_grn, -280.8, 226.8, -9.5, 0.0)
    _signal_mast_arm(root, pole_silver, dark_sig, sig_red, sig_grn, -269.5, 224.2, 0.0, -7.8)
    # Municipal blue guide signboard on west verge at `ly = 242.0` (`23 m` ahead of `Route_01`!)
    root.cylinder((-312.4, 242.0, 0.16), (-312.4, 242.0, 6.2), 0.13, pole_silver, 10)
    root.beam((-312.4, 242.0, 5.85), (-304.2, 242.0, 5.85), 0.12, 0.15, pole_silver)
    root.box((-307.6, 242.12, 5.85), (4.6, 0.10, 2.05), sign_white)
    root.box((-307.6, 242.18, 5.85), (4.42, 0.06, 1.88), sign_blue)
    root.text_3d("金蝉南路 ← ↑", (-307.6, 242.24, 6.18), 0.52, sign_white, local_yaw=0.0, max_width=4.0, bold=True, depth=0.03)
    root.text_3d("前方路口 40m", (-307.6, 242.24, 5.45), 0.38, sign_white, local_yaw=0.0, max_width=3.8, bold=True, depth=0.03)


def _detailed_commercial_mpv(scope, m, mint_skirt) -> None:
    """Grounded Beijing white-over-mint commercial MPV/minivan (`+X` forward) with complete front & rear lamps."""
    r_w = 0.33
    scope.box((0.0, 0.0, 0.46), (3.92, 1.46, 0.44), m["liner"])
    for ax in (-1.34, 1.32):
        for sy in (-1.0, 1.0):
            yw = sy * 0.78
            scope.cylinder((ax, yw - sy * 0.11, r_w), (ax, yw + sy * 0.11, r_w), r_w, m["rubber"], 18)
            scope.cylinder((ax, yw + sy * 0.112, r_w), (ax, yw + sy * 0.122, r_w), r_w * 0.60, m["alloy"], 14)
            scope.cylinder((ax, yw + sy * 0.123, r_w), (ax, yw + sy * 0.130, r_w), r_w * 0.22, m["bright"], 10)
    scope.box((0.02, 0.0, 0.46), (4.36, 1.72, 0.44), mint_skirt)
    scope.box((-0.04, 0.0, 0.91), (4.24, 1.70, 0.46), m["pearl"])
    hood_v = [
        (1.42, -0.84, 0.68), (2.18, -0.80, 0.68), (2.14, -0.78, 0.98), (1.42, -0.83, 1.14),
        (1.42, 0.84, 0.68), (2.18, 0.80, 0.68), (2.14, 0.78, 0.98), (1.42, 0.83, 1.14),
    ]
    scope.mesh(hood_v, ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (3, 2, 6, 7)), m["pearl"])
    scope.box((-0.15, 0.0, 1.24), (3.15, 1.44, 0.72), m["cabin"])
    win_v = [
        (-2.08, -0.83, 1.13), (1.44, -0.82, 1.13), (1.02, -0.76, 1.76), (-1.96, -0.77, 1.76),
        (-2.08, 0.83, 1.13), (1.44, 0.82, 1.13), (1.02, 0.76, 1.76), (-1.96, 0.77, 1.76),
    ]
    scope.mesh(win_v, ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (0, 3, 7, 4)), m["windshield"])
    scope.box((-0.46, 0.0, 1.82), (3.02, 1.52, 0.13), m["pearl"])
    for sy in (-1.0, 1.0):
        scope.beam((1.42, sy * 0.81, 1.13), (1.01, sy * 0.75, 1.77), 0.09, 0.08, m["pearl"])
        for xp in (0.28, -0.88, -1.98):
            scope.beam((xp, sy * 0.82, 1.13), (xp - 0.05, sy * 0.76, 1.77), 0.10, 0.07, m["liner"] if xp > -1.8 else m["pearl"])
        scope.box((-0.85, sy * 0.855, 0.96), (1.75, 0.016, 0.025), m["liner"])
        scope.box((1.16, sy * 0.93, 1.24), (0.14, 0.16, 0.20), m["liner"])
    scope.box((2.18, 0.0, 0.79), (0.04, 0.96, 0.24), m["liner"])
    for kz_g in (-0.07, 0.0, 0.07):
        scope.box((2.20, 0.0, 0.79 + kz_g), (0.02, 0.90, 0.024), m["bright"])
    for sy in (-1.0, 1.0):
        scope.box((2.16, sy * 0.64, 0.82), (0.07, 0.28, 0.18), m["lamp"])
        scope.box((2.18, sy * 0.66, 0.44), (0.04, 0.16, 0.08), m["drl"])
    scope.box((2.20, 0.0, 0.47), (0.03, 0.44, 0.14), m["plate"])
    scope.box((-2.11, 0.0, 0.88), (0.06, 1.62, 0.46), m["pearl"])
    scope.box((-2.16, 0.0, 0.36), (0.12, 1.72, 0.22), mint_skirt)
    for sy in (-1.0, 1.0):
        scope.box((-2.10, sy * 0.76, 1.18), (0.07, 0.15, 0.64), m["tail_led"])
        scope.box((-2.12, sy * 0.76, 1.24), (0.04, 0.12, 0.13), m["amber"])
        scope.box((-2.12, sy * 0.76, 1.09), (0.04, 0.12, 0.11), m["lamp"])
        scope.box((-2.17, sy * 0.64, 0.33), (0.02, 0.18, 0.04), m["tail"])
    scope.box((-2.14, 0.0, 0.78), (0.04, 0.52, 0.18), m["liner"])
    scope.box((-2.16, 0.0, 0.78), (0.02, 0.44, 0.14), m["plate"])
    scope.box((-2.13, 0.0, 0.91), (0.04, 0.58, 0.04), m["bright"])


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="JC_T_")
    mint_skirt = ir.mat("JC_T_VanMintGrey", "#9db0ab", kind="paint", rough=0.30, metal=0.18)
    quilt_burg = ir.mat("JC_T_QuiltBurgundy", "#6a2832", kind="plain", rough=0.76)
    quilt_navy = ir.mat("JC_T_QuiltNavy", "#23364f", kind="plain", rough=0.76)
    box_yellow = ir.mat("JC_T_DeliveryYellow", "#e2ad24", kind="paint", rough=0.38)

    north_yaw = pi * 0.5
    south_yaw = -pi * 0.5
    west_yaw = pi
    east_yaw = 0.0

    # 1. `E14_axis` Traffic — strictly kept >= 18 m south of `Y = -5000` (`ly <= 481.5`, zero vehicles in `[485.0, 500.0]`!)
    _detailed_commercial_mpv(root.child((-298.8, 465.2, 0.0), south_yaw), m, mint_skirt)
    _detailed_commercial_mpv(root.child((-284.2, 461.5, 0.0), north_yaw), m, m["silver_warm"])
    cycle(root.child((-296.8, 469.5, 0.0), south_yaw), m, m["charcoal_car"], electric=True, rider=m["ink"], summer=False)
    car(root.child((-302.6, 477.5, 0.0), south_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((-298.9, 481.2, 0.0), south_yaw), m, m["pearl"], tall=True)
    car(root.child((-315.4, 478.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    car(root.child((-272.2, 471.0, 0.0), north_yaw), m, m["bone"], tall=False)
    car(root.child((-261.5, 481.2, 0.0), west_yaw + 0.15), m, m["slate"], tall=True)
    car(root.child((-281.2, 479.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)

    # 2. Southern Corridor & Jinchan South Rd (`Route_01` at `[-304.0, 265.0]` looking south to `215.0`)!
    #    Keep diagnostic `path-1` (`lx = -304..-305`) & `path-2` (`lx = -287..-288`) clear or well spaced in adjacent lanes:
    car(root.child((-301.2, 241.0, 0.0), south_yaw), m, m["pearl"], tall=False)
    car(root.child((-308.2, 231.5, 0.0), south_yaw - 0.18), m, m["charcoal_car"], tall=True)  # Right-turn lane!
    car(root.child((-301.2, 184.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    car(root.child((-308.1, 146.0, 0.0), south_yaw), m, m["slate"], tall=True)
    car(root.child((-301.3, 94.0, 0.0), south_yaw), m, m["pearl"], tall=False)
    # Northbound east main & Beijing transit bus (`jc-e-main`) + Jinchan South Rd cross-traffic
    bus(root.child((-285.1, 168.0, 0.0), north_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)
    car(root.child((-291.6, 194.0, 0.0), north_yaw), m, m["pearl"], tall=False)
    car(root.child((-285.0, 244.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((-291.4, 118.0, 0.0), north_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])
    # Jinchan South Rd east-west cars (`ly = 212.2` eastbound, `218.8` westbound)
    car(root.child((-256.0, 218.8, 0.0), west_yaw), m, m["pearl"], tall=False)
    car(root.child((-242.0, 212.2, 0.0), east_yaw), m, m["charcoal_car"], tall=True)
    # Auxiliary service-lane riders & pedestrians at Jinchan South Rd crosswalks
    cycle(root.child((-318.2, 238.0, 0.0), south_yaw), m, m["sun"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((-275.2, 188.0, 0.0), north_yaw), m, m["blue"], electric=False, rider=m["clay"], summer=False)
    pedestrian(root.child((-321.5, 232.0, PLAZA_Z), south_yaw), m, m["ink"], m["denim"], index=1, winter=True)
    pedestrian(root.child((-267.5, 228.5, 0.16), north_yaw), m, m["clay"], m["ink"], index=2, winter=True)

    # 3. Dense Under-Tree Non-Motorized Parking Clusters (`树下非机动车`, `E14_facade` preserved!)
    rng = Random(71399)
    ebike_specs = [
        (-318.2, 394.6, 2.85, "pearl", True, quilt_navy, None),
        (-318.5, 395.9, 3.05, "ink", True, None, m["ink"]),
        (-318.1, 397.1, 2.92, "clay", True, quilt_burg, None),
        (-318.6, 398.3, 3.15, "pearl", True, quilt_navy, box_yellow),
        (-318.2, 399.5, 2.88, "ink", True, None, None),
        (-318.4, 400.7, 3.10, "slate", True, quilt_burg, m["ink"]),
        (-318.1, 401.9, 2.96, "pearl", True, quilt_navy, None),
        (-318.5, 403.1, 3.22, "clay", True, None, box_yellow),
        (-318.2, 404.3, 2.90, "ink", True, quilt_burg, None),
        (-318.6, 405.6, 3.08, "pearl", True, quilt_navy, m["pearl"]),
        (-318.3, 406.9, 3.00, "blue", True, None, None),
        (-318.5, 408.2, 2.82, "ink", True, quilt_navy, m["ink"]),
        (-318.1, 409.5, 3.12, "pearl", True, quilt_burg, None),
        (-318.4, 410.8, 2.95, "charcoal_car", True, None, box_yellow),
        (-318.2, 412.1, 3.05, "pearl", True, quilt_navy, None),
        (-318.5, 413.5, 2.86, "ink", True, quilt_burg, m["ink"]),
        (-318.1, 414.9, 3.18, "pearl", True, None, None),
        (-318.4, 416.2, 2.94, "slate", True, quilt_navy, m["ink"]),
        (-318.2, 417.6, 3.04, "clay", True, quilt_burg, None),
        (-318.5, 419.0, 2.75, "ink", True, None, m["ink"]),
        (-318.0, 421.8, 2.45, "charcoal_car", True, None, m["ink"]),
        (-318.3, 425.6, 2.95, "sun", False, None, None),
        (-318.3, 426.5, 3.02, "sun", False, None, None),
        (-318.4, 427.4, 2.90, "sun", False, None, None),
        (-318.2, 428.4, 3.08, "blue", False, None, None),
        (-318.3, 429.3, 2.96, "sun", False, None, None),
        (-318.5, 431.8, 3.10, "pearl", True, quilt_navy, None),
        (-318.2, 433.4, 2.88, "ink", True, None, box_yellow),
        (-323.2, 396.5, 2.70, "ink", True, quilt_burg, None),
        (-323.4, 398.4, 3.15, "pearl", True, None, box_yellow),
        (-323.1, 400.6, 2.95, "sun", False, None, None),
        (-323.3, 402.2, 3.05, "blue", False, None, None),
    ]
    for ex, ey, eyaw, col_k, is_elec, q_mat, trunk_mat in ebike_specs:
        c_sc = root.child((ex, ey, 0.0 if ex > -319.0 else PLAZA_Z), eyaw + rng.uniform(-0.06, 0.06))
        cycle(c_sc, m, m[col_k], electric=is_elec, rider=None)
        if q_mat is not None:
            c_sc.box((0.24, 0.0, 0.66), (0.42, 0.52, 0.54), q_mat)
        if trunk_mat is not None:
            c_sc.box((-0.62, 0.0, 0.88), (0.34, 0.36, 0.28), trunk_mat)

    # 4. Grounded Plaza Pedestrians (all south of `ly = 475`, well clear of the `15 m` seam band!)
    pedestrian(root.child((-314.8, 461.5, 0.0), south_yaw), m, m["ink"], m["ink"], index=0, winter=True)
    pedestrian(root.child((-336.0, 424.0, PLAZA_Z), west_yaw), m, m["ink"], m["denim"], index=1, winter=True)
    pedestrian(root.child((-338.5, 426.5, PLAZA_Z), west_yaw), m, m["clay"], m["ink"], index=2, winter=True)
    pedestrian(root.child((-352.0, 444.0, PLAZA_Z), north_yaw), m, m["sage"], m["denim"], index=3, winter=True)
    pedestrian(root.child((-369.5, 421.0, PLAZA_Z), west_yaw), m, m["ink"], m["denim"], index=4, winter=True)
    pedestrian(root.child((-377.5, 439.0, PLAZA_Z), west_yaw), m, m["sand"], m["ink"], index=5, winter=True)
    pedestrian(root.child((-379.0, 447.5, PLAZA_Z), west_yaw), m, m["clay"], m["denim"], index=0, winter=True)
