"""BJ07 C13 `jinchan` layered greenery, dense under-tree non-motorized parking & detailed grounded white MPV van.

Key BJ07 upgrades:
  1. Multi-tier greenery (`分层绿带`): clipped boxwood/winter hedges (`hedge_fringe`) inside both plaza planter
     tiers (`lx = -328.5` & `-362.8`), dense evergreen conifer windbreaks (`evergreen_cypress`) framing the inner
     park horizon behind the entrance colonnade, and winter street trees along both plaza tiers & street mouth.
  2. Dense realistic under-tree non-motorized vehicle clusters (`树下非机动车`, ~30 grounded e-bikes, winter scooters
     with quilted wind-aprons & rear delivery boxes, motorcycles & shared yellow/blue bikes) under the west trees (`E14_facade`).
  3. Detailed sculpted oncoming white-over-silver Beijing commercial minivan (`完善白车尾部及街口`) with grounded tires,
     sloped windshield/hood, opaque dark cabin, chrome grille, headlamps, blue license plate, side mirrors, and complete
     rear tailgate glass, red/amber vertical tail-lamps & rear bumper!
"""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import PLAZA_Z


def _cantilever_sign_back(root, pole_mat, panel_mat, x: float, y: float) -> None:
    s = root.child((x, y, 0.16))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.45), 0.14, pole_mat, 12)
    s.beam((0.0, 0.0, 6.15), (4.6, 0.0, 6.15), 0.12, 0.14, pole_mat)
    s.beam((0.0, 0.0, 5.15), (4.6, 0.0, 5.15), 0.12, 0.14, pole_mat)
    s.box((2.95, 0.08, 5.65), (3.15, 0.06, 1.55), panel_mat)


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

    # 1. Wide Central Median Dormant Winter Shrub Belt (`lx = -291.8`)
    root.box((-291.8, 367.5, 0.62), (5.4, 245.0, 0.88), shrub_mats[0])
    root.box((-291.8, 367.5, 1.02), (4.6, 244.0, 0.24), shrub_mats[1])
    hedge_fringe(root.child((-291.8, 420.0, 0.20), pi * 0.5), Random(71311), twig, shrub_mats, 68.0, 5.4, 0.96)

    # 2. Multi-Layer Plaza Planter Shrubs (`分层绿带` in `E14_facade`!)
    planter_hedges = (
        (-328.5, 398.5, 416.5, 2.6, 0.42, 0.62, hedge_green),
        (-328.5, 437.0, 451.5, 2.6, 0.42, 0.62, hedge_green),
        (-362.8, 401.5, 418.0, 4.6, 0.50, 0.72, hedge_green),
        (-362.8, 444.5, 460.0, 4.6, 0.50, 0.72, hedge_green),
    )
    for idx_h, (hx, hy0, hy1, hw, hz0, hh, hm) in enumerate(planter_hedges):
        hlen = hy1 - hy0
        root.box((hx, 0.5 * (hy0 + hy1), hz0 + 0.45 * hh), (hw * 0.88, hlen, hh * 0.90), hm[0])
        hedge_fringe(root.child((hx, hy0, hz0), pi * 0.5), Random(71315 + idx_h), twig, hm, hlen, hw, hh)

    # 3. West Grass Verge Winter Broadleaf Trees (`lx = -309.4`), including the `E14_facade` hero tree at `ly = 414.2`
    for idx, ty in enumerate((374.0, 392.0, 414.2, 434.0, 456.5, 474.0, 487.5)):
        near = 405.0 <= ty <= 478.0
        winter_street_tree(
            root.child((-309.4, ty, 0.18)),
            Random(71320 + idx),
            bark,
            twig,
            scale=1.16 if abs(ty - 414.2) < 1.0 else (0.94 if near else 0.88),
            fine_branches=near,
            trunk_sides=16 if abs(ty - 414.2) < 1.0 else (12 if near else 9),
        )

    # Mid-plaza & inner-park winter trees + evergreen conifer backdrop (`E14_facade` layered depth!)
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
        (-291.8, 468.0, 0.20, 0.78),
        (-266.0, 432.0, 0.16, 0.90),
        (-266.0, 462.0, 0.16, 0.90),
    )):
        winter_street_tree(root.child((px, py, pz)), Random(71350 + idx), bark, twig, scale=sc, fine_branches=True, trunk_sides=12)

    # Evergreen park conifers screening the distant horizon behind the entrance colonnade & mountain base
    for idx, (cx_p, cy_p, ht_p) in enumerate((
        (-412.0, 438.0, 8.2),
        (-414.0, 466.0, 8.6),
        (-436.0, 396.0, 9.0),
        (-442.0, 468.0, 8.8),
        (-446.0, 482.0, 8.4),
    )):
        evergreen_cypress(root.child((cx_p, cy_p, PLAZA_Z)), Random(71380 + idx), bark, pine_mats, height=ht_p, radius=1.75)

    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 463.2)
    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 421.4)
    root.cylinder((-307.5, 408.6, 0.16), (-307.5, 408.6, 8.8), 0.11, pole_silver, 10)
    for ly_l in (368.0, 408.0, 448.0, 486.0):
        _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, -291.8, ly_l)


def _detailed_commercial_mpv(scope, m, mint_skirt) -> None:
    """Grounded Beijing white-over-mint commercial MPV/minivan (`+X` forward!) with detailed front AND rear tail/lights!

    Matches the oncoming white Jinbei/Wuling van in `E14_axis` AND looks crisp from all angles (windshield,
    pillars, dark cabin seats, chrome grille, headlamps, mirrors, rear window, vertical red/amber tail-lamps & plates!).
    """
    # Grounded wheels (`Z = 0.000 m` bottom contact, `r = 0.33 m`) & dark wheelhouse chassis liner
    r_w = 0.33
    scope.box((0.0, 0.0, 0.46), (3.92, 1.46, 0.44), m["liner"])
    for ax in (-1.34, 1.32):
        for sy in (-1.0, 1.0):
            yw = sy * 0.78
            scope.cylinder((ax, yw - sy * 0.11, r_w), (ax, yw + sy * 0.11, r_w), r_w, m["rubber"], 18)
            scope.cylinder((ax, yw + sy * 0.112, r_w), (ax, yw + sy * 0.122, r_w), r_w * 0.60, m["alloy"], 14)
            scope.cylinder((ax, yw + sy * 0.123, r_w), (ax, yw + sy * 0.130, r_w), r_w * 0.22, m["bright"], 10)

    # Lower mint-silver two-tone bumper/skirt (`Z = 0.24..0.68 m`, visible on oncoming van in `E14_axis`!) + pearl body (`Z = 0.68..1.14 m`)
    scope.box((0.02, 0.0, 0.46), (4.36, 1.72, 0.44), mint_skirt)
    scope.box((-0.04, 0.0, 0.91), (4.24, 1.70, 0.46), m["pearl"])
    # Sloped front nose hood (`x in [+1.42, +2.16]`)
    hood_v = [
        (1.42, -0.84, 0.68), (2.18, -0.80, 0.68), (2.14, -0.78, 0.98), (1.42, -0.83, 1.14),
        (1.42, 0.84, 0.68), (2.18, 0.80, 0.68), (2.14, 0.78, 0.98), (1.42, 0.83, 1.14),
    ]
    scope.mesh(hood_v, ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (3, 2, 6, 7)), m["pearl"])

    # Opaque interior cabin floor, dashboard & passenger seats (`never see bare asphalt through windows!`)
    scope.box((-0.15, 0.0, 1.24), (3.15, 1.44, 0.72), m["cabin"])
    # Greenhouse glazing (`Z = 1.12..1.76 m`) + sloped windshield + pearl roof cap (`Z = 1.76..1.90 m`)
    win_v = [
        (-2.08, -0.83, 1.13), (1.44, -0.82, 1.13), (1.02, -0.76, 1.76), (-1.96, -0.77, 1.76),
        (-2.08, 0.83, 1.13), (1.44, 0.82, 1.13), (1.02, 0.76, 1.76), (-1.96, 0.77, 1.76),
    ]
    scope.mesh(win_v, ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (0, 3, 7, 4)), m["windshield"])
    scope.box((-0.46, 0.0, 1.82), (3.02, 1.52, 0.13), m["pearl"])

    # Crisp A/B/C/D roof pillars, sliding-door rail & cantilevered side mirrors
    for sy in (-1.0, 1.0):
        scope.beam((1.42, sy * 0.81, 1.13), (1.01, sy * 0.75, 1.77), 0.09, 0.08, m["pearl"])
        for xp in (0.28, -0.88, -1.98):
            scope.beam((xp, sy * 0.82, 1.13), (xp - 0.05, sy * 0.76, 1.77), 0.10, 0.07, m["liner"] if xp > -1.8 else m["pearl"])
        scope.box((-0.85, sy * 0.855, 0.96), (1.75, 0.016, 0.025), m["liner"])
        scope.box((1.16, sy * 0.93, 1.24), (0.14, 0.16, 0.20), m["liner"])

    # Front Face (`+X`): slatted chrome grille, twin headlamps, fog lights & blue registration plate
    scope.box((2.18, 0.0, 0.79), (0.04, 0.96, 0.24), m["liner"])
    for kz_g in (-0.07, 0.0, 0.07):
        scope.box((2.20, 0.0, 0.79 + kz_g), (0.02, 0.90, 0.024), m["bright"])
    for sy in (-1.0, 1.0):
        scope.box((2.16, sy * 0.64, 0.82), (0.07, 0.28, 0.18), m["lamp"])
        scope.box((2.18, sy * 0.66, 0.44), (0.04, 0.16, 0.08), m["drl"])
    scope.box((2.20, 0.0, 0.47), (0.03, 0.44, 0.14), m["plate"])

    # Complete Rear Tailgate (`-X`, `完善白车尾部`!): rear glass frame, wiper, vertical red/amber/reverse tail-lamp clusters, rear bumper & plate!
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

    # 1. `E14_axis` Oncoming Detailed White-over-Mint MPV (`(-298.8, 465.2)`), Northbound Minivan (`完善白车尾部`!) & Street-Mouth Cars!
    _detailed_commercial_mpv(root.child((-298.8, 465.2, 0.0), south_yaw), m, mint_skirt)
    # Second detailed white MPV driving North ahead on east/north mouth (`shows detailed rear tailgate & tail-lamps!`)
    _detailed_commercial_mpv(root.child((-284.2, 461.5, 0.0), north_yaw), m, m["silver_warm"])
    cycle(root.child((-296.8, 469.5, 0.0), south_yaw), m, m["charcoal_car"], electric=True, rider=m["ink"], summer=False)
    car(root.child((-302.6, 483.5, 0.0), south_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((-298.9, 491.5, 0.0), south_yaw), m, m["pearl"], tall=True)
    car(root.child((-315.2, 484.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    # East street-mouth (`街口`, `ly ≈ 481`) turning & passing vehicles
    car(root.child((-272.2, 471.0, 0.0), north_yaw), m, m["bone"], tall=False)
    car(root.child((-261.5, 481.2, 0.0), west_yaw + 0.15), m, m["slate"], tall=True)
    car(root.child((-280.8, 484.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)

    # 2. Dense Under-Tree Non-Motorized Parking Clusters (`树下非机动车`, `E14_facade` foreground & plaza kerb!)
    #    Double-tiered realistic clusters of e-bikes, scooters with winter leg-quilts & rear trunks, and yellow/blue shared bikes!
    rng = Random(71399)
    ebike_specs = [
        # Left dense cluster under & left of the hero tree (`ly in [394.0, 412.8]`)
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
        # Center-right cluster under the hero tree (`ly in [413.4, 424.5]`)
        (-318.5, 413.5, 2.86, "ink", True, quilt_burg, m["ink"]),
        (-318.1, 414.9, 3.18, "pearl", True, None, None),
        (-318.4, 416.2, 2.94, "slate", True, quilt_navy, m["ink"]),
        (-318.2, 417.6, 3.04, "clay", True, quilt_burg, None),
        (-318.5, 419.0, 2.75, "ink", True, None, m["ink"]),
        (-318.0, 421.8, 2.45, "charcoal_car", True, None, m["ink"]),
        # Shared yellow & blue bicycle ranks (`ly in [425.2, 435.0]`, exact match to `E14_facade` right-center!)
        (-318.3, 425.6, 2.95, "sun", False, None, None),
        (-318.3, 426.5, 3.02, "sun", False, None, None),
        (-318.4, 427.4, 2.90, "sun", False, None, None),
        (-318.2, 428.4, 3.08, "blue", False, None, None),
        (-318.3, 429.3, 2.96, "sun", False, None, None),
        (-318.5, 431.8, 3.10, "pearl", True, quilt_navy, None),
        (-318.2, 433.4, 2.88, "ink", True, None, box_yellow),
        # Second inner plaza-edge rank near left ticket building (`lx = -323.2, ly in [395, 408]`)
        (-323.2, 396.5, 2.70, "ink", True, quilt_burg, None),
        (-323.4, 398.4, 3.15, "pearl", True, None, box_yellow),
        (-323.1, 400.6, 2.95, "sun", False, None, None),
        (-323.3, 402.2, 3.05, "blue", False, None, None),
    ]
    for ex, ey, eyaw, col_k, is_elec, q_mat, trunk_mat in ebike_specs:
        c_sc = root.child((ex, ey, 0.0 if ex > -319.0 else PLAZA_Z), eyaw + rng.uniform(-0.06, 0.06))
        cycle(c_sc, m, m[col_k], electric=is_elec, rider=None)
        if q_mat is not None:
            # Winter windproof handlebar/leg quilt (`冬季电动车挡风被`)
            c_sc.box((0.24, 0.0, 0.66), (0.42, 0.52, 0.54), q_mat)
        if trunk_mat is not None:
            # Rear delivery / helmet storage top-box (`尾箱`)
            c_sc.box((-0.62, 0.0, 0.88), (0.34, 0.36, 0.28), trunk_mat)

    # 3. Grounded Winter Pedestrians along Bikeway, Plaza & Ticket Security Forecourt (`检票前区`)
    pedestrian(root.child((-314.8, 461.5, 0.0), south_yaw), m, m["ink"], m["ink"], index=0, winter=True)
    pedestrian(root.child((-336.0, 424.0, PLAZA_Z), west_yaw), m, m["ink"], m["denim"], index=1, winter=True)
    pedestrian(root.child((-338.5, 426.5, PLAZA_Z), west_yaw), m, m["clay"], m["ink"], index=2, winter=True)
    pedestrian(root.child((-352.0, 444.0, PLAZA_Z), north_yaw), m, m["sage"], m["denim"], index=3, winter=True)
    pedestrian(root.child((-369.5, 421.0, PLAZA_Z), west_yaw), m, m["ink"], m["denim"], index=4, winter=True)
    pedestrian(root.child((-377.5, 439.0, PLAZA_Z), west_yaw), m, m["sand"], m["ink"], index=5, winter=True)
    pedestrian(root.child((-379.0, 447.5, PLAZA_Z), west_yaw), m, m["clay"], m["denim"], index=0, winter=True)
