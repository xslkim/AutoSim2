"""BJ07 C11 `gaobeidian` environment & vehicles — Clear `Offset` tree-pit spacing & full-detail vehicles (`车辆窗灯`).

Key BJ07 upgrades:
  1. Eliminates `Offset` Right-Foreground Tree Trunk Occlusion (`Offset 右侧前景树干重遮挡，沿真实树池检查横向位置与尺度，保留侧移视角`):
     - Preserves original `Offset` camera unchanged (`eye=[130.0, 391.8, 1.95]`, local `xa = -7.12, ya = -5.36`).
     - Seats the white-limed winter broadleaf trees inside the recessed granite tree pits along `ya = -6.15` (`0.95 m`
       outside the roadway edge) at stations `SITE_A_TREE_XS` (`xa = ..., -13.8, +5.2, +13.0, +20.8, ...`) with realistic
       mature scale (`0.94` near, `0.88` far). Removes the BJ06 `xa = -6.0, ya = -5.85` trunk that stood `1.22 m` in
       front of the `Offset` lens, while keeping the double row of white-limed trunks natural in `Main`, `Ref_E12_axis` & `Offset`!
  2. Full Vehicle Windows, Cabins, Headlamps & Tail-Lamps (`车辆窗灯`) + Clean `Z = 0.00 m` Grounding:
     - Replaces the boxy expressway coach with `beijing_assets.traffic.bus(...)` in golden-champagne intercity livery
       (panoramic tinted windows, seats, mirrors, headlamps, amber turn signals, rear louvers & vertical LED tail-lamps).
     - Replaces the boxy left forecourt minivan (`E12_facade`) with a sculpted two-tone pearl-over-slate passenger MPV
       featuring sloped hood & windshield, A/B/C/D pillars, dark passenger cabin & seats, chrome grille, projector
       headlamps, amber indicators, DRLs, side mirrors, alloy rims, and vertical red/amber tail-lamps!
     - Grounds the right dark SUV cleanly at `(19.6, -13.8, Z = 0.00 m)` on the flush forecourt parking apron and adds
       parked/moving cars & winter pedestrians inside the through-arch antique street (`门楼下内街`).
"""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import bus, car, palette as traffic_palette, pedestrian
from street import SITE_A_TREE_XS, SITE_B_FORECOURT_TREES, site_a_scope, site_b_scope


def _silver_service_lamp(scope, pole_mat, emit_mat, x: float, y: float, z0: float = 0.16, arm_dy: float = 1.85) -> None:
    p = scope.child((x, y, z0))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 8.8), 0.105, pole_mat, 10, r2=0.065)
    p.beam((0.0, 0.0, 8.55), (0.0, arm_dy, 8.85), 0.07, 0.08, pole_mat)
    p.box((0.0, arm_dy + (0.10 if arm_dy > 0 else -0.10), 8.84), (0.24, 0.48, 0.08), pole_mat)
    p.box((0.0, arm_dy + (0.10 if arm_dy > 0 else -0.10), 8.79), (0.18, 0.40, 0.025), emit_mat)


def _antique_street_lamp(scope, pole_mat, lantern_mat, gold_mat, x: float, y: float) -> None:
    """Classical dark-iron street lamp post with twin palace-lantern luminaires inside `门楼下内街` (`Z = 0.15 m`)."""
    p = scope.child((x, y, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.10), 0.075, pole_mat, 8, r2=0.055)
    p.beam((0.0, -0.55, 4.85), (0.0, 0.55, 4.85), 0.05, 0.05, gold_mat)
    for dy_l in (-0.52, 0.52):
        p.cylinder((0.0, dy_l, 4.42), (0.0, dy_l, 4.78), 0.16, lantern_mat, 10)


def build_env(ir, root) -> None:
    bark = ir.mat("GBD_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("GBD_E_Twig", "#706558", rough=0.84)
    lime_white = ir.mat("GBD_E_TrunkLime", "#ecebe6", kind="paint", rough=0.76)
    pole_silver = ir.mat("GBD_E_PoleSilver", "#b8bec4", kind="metal", rough=0.36, metal=0.58)
    pole_iron = ir.mat("GBD_E_ClassicIron", "#2d3034", kind="metal", rough=0.46, metal=0.52)
    lamp_emit = ir.mat("GBD_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    lantern_emit = ir.mat("GBD_E_LanternGlow", "#d9382a", rough=0.35, emit=0.45)
    gold_trim = ir.mat("GBD_E_GoldTrim", "#d8aa3b", kind="metal", rough=0.34, metal=0.48)
    pine_mats = (
        ir.mat("GBD_E_Pine0", "#223424", kind="leaf", rough=0.82),
        ir.mat("GBD_E_Pine1", "#2e4430", kind="leaf", rough=0.79),
        ir.mat("GBD_E_Pine2", "#3a543b", kind="leaf", rough=0.76),
    )

    # -------------------------------------------------------------------------
    # Sub-Site A (`E12_axis`): Calibrated Tree-Pit White-Limed Winter Colonnade (`ya = -6.15`) & Park Berm Trees!
    # -------------------------------------------------------------------------
    sa = site_a_scope(root)
    for idx, tx in enumerate(SITE_A_TREE_XS):
        near = -16.0 <= tx <= 62.0
        winter_street_tree(
            sa.child((tx, -6.15, 0.132)),
            Random(71130 + idx),
            bark,
            twig,
            scale=0.94 if near else 0.88,
            fine_branches=near,
            trunk_sides=16 if near else 9,
            lime=lime_white,
        )
        # Second park-slope white-limed winter tree row (`ya = -11.35`, staggered safely clear of `Offset`!)
        if idx % 2 == 1 and tx >= -22.0:
            winter_street_tree(
                sa.child((tx + 3.6, -11.35, 0.28)),
                Random(71180 + idx),
                bark,
                twig,
                scale=0.90,
                trunk_sides=12 if near else 9,
                lime=lime_white,
            )

    # Dark-green evergreen pines/cypresses along the right park berm (`ya in [-22, -14.5]`, starting ahead of `Offset`!)
    for idx, px in enumerate(range(-24, 212, 13)):
        if -12 <= px <= 0:
            continue
        evergreen_cypress(
            sa.child((float(px), -15.8 - (idx % 3) * 2.3, 0.68)),
            Random(71230 + idx),
            bark,
            pine_mats,
            height=8.0,
            radius=1.68,
        )

    # Service-road street lamps centered cleanly between tree pits (`ya = -6.25`, well ahead/behind `Offset`!)
    for lx_s in (-33.2, 9.1, 48.1, 88.2, 130.8, 175.5, 211.5):
        _silver_service_lamp(sa, pole_silver, lamp_emit, lx_s, -6.25, z0=0.16, arm_dy=1.85)

    # -------------------------------------------------------------------------
    # Sub-Site B (`E12_facade`): Grounded Forecourt Saplings (`Z = 0.045 m`) & Inner Street Trees / Lamps (`Z = 0.15 m`)
    # -------------------------------------------------------------------------
    sb = site_b_scope(root)
    for idx, (tx, ty, sc) in enumerate(SITE_B_FORECOURT_TREES):
        winter_street_tree(
            sb.child((tx, ty, 0.045)),
            Random(71280 + idx),
            bark,
            twig,
            scale=sc,
            fine_branches=True,
            trunk_sides=12,
        )
    # Inner antique-street sidewalk trees & classical twin-lantern street lamps (`门楼下内街`, `yb = ±6.25, Z = 0.15 m`)
    for idx, (tx_in, ty_in) in enumerate(((46.0, 6.45), (66.0, -6.45), (88.0, 6.45), (112.0, -6.45), (136.0, 6.45))):
        winter_street_tree(
            sb.child((tx_in, ty_in, 0.15)),
            Random(71310 + idx),
            bark,
            twig,
            scale=0.72,
            fine_branches=(tx_in < 75.0),
            trunk_sides=10,
        )
    for lx_in in (41.0, 63.0, 85.0, 109.0, 133.0):
        _antique_street_lamp(sb, pole_iron, lantern_emit, gold_trim, lx_in, -6.10)
        _antique_street_lamp(sb, pole_iron, lantern_emit, gold_trim, lx_in + 11.0, 6.10)


def _detailed_two_tone_minivan(scope, m) -> None:
    """Grounded two-tone pearl-white over slate-blue passenger MPV (`+X` forward, matching `E12_facade` bottom-left!)."""
    r_w = 0.35
    # Underbody chassis & 4 grounded tires (`Z = 0.000 m`) with alloy wheel hubs
    scope.box((0.0, 0.0, 0.44), (4.42, 1.54, 0.40), m["liner"])
    for ax in (-1.48, 1.46):
        for sy in (-1.0, 1.0):
            yw = sy * 0.84
            scope.cylinder((ax, yw - sy * 0.11, r_w), (ax, yw + sy * 0.11, r_w), r_w, m["rubber"], 20)
            scope.cylinder((ax, yw + sy * 0.112, r_w), (ax, yw + sy * 0.125, r_w), r_w * 0.58, m["alloy"], 14)
            scope.cylinder((ax, yw + sy * 0.126, r_w), (ax, yw + sy * 0.134, r_w), r_w * 0.24, m["bright"], 10)

    # Lower slate-blue body skirt (`Z = 0.24..0.82 m`) + pearl-white waist & sloped nose (`Z = 0.82..1.18 m`)
    lower_v = [
        (-2.46, -0.92, 0.24), (2.28, -0.92, 0.24), (2.48, -0.84, 0.56), (2.42, -0.88, 0.84), (-2.48, -0.92, 0.84),
        (-2.46, 0.92, 0.24), (2.28, 0.92, 0.24), (2.48, 0.84, 0.56), (2.42, 0.88, 0.84), (-2.48, 0.92, 0.84),
    ]
    scope.mesh(
        lower_v,
        ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 6, 7, 2), (2, 7, 8, 3), (0, 4, 9, 5), (0, 5, 6, 1)),
        m["slate"],
    )
    waist_v = [
        (-2.48, -0.92, 0.84), (2.42, -0.88, 0.84), (2.06, -0.87, 1.18), (-2.46, -0.91, 1.18),
        (-2.48, 0.92, 0.84), (2.42, 0.88, 0.84), (2.06, 0.87, 1.18), (-2.46, 0.91, 1.18),
    ]
    scope.mesh(
        waist_v,
        ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (0, 3, 7, 4), (3, 2, 6, 7)),
        m["pearl"],
    )

    # Dark opaque interior cabin tub, dashboard & 3 rows of passenger seats behind glass
    scope.box((-0.24, 0.0, 1.32), (3.80, 1.56, 0.72), m["cabin"])
    scope.box((1.36, 0.0, 1.16), (0.58, 1.58, 0.36), m["cabin"])
    for sx_seat in (0.65, -0.35, -1.35):
        scope.box((sx_seat, 0.0, 1.24), (0.42, 1.44, 0.56), m["seat"])

    # Greenhouse glazing (`Z = 1.18..1.88 m`) + pearl-white roof crown (`Z = 1.88..1.98 m`)
    glass_v = [
        (-2.44, -0.89, 1.18), (2.02, -0.86, 1.18), (1.38, -0.80, 1.88), (-2.32, -0.82, 1.88),
        (-2.44, 0.89, 1.18), (2.02, 0.86, 1.18), (1.38, 0.80, 1.88), (-2.32, 0.82, 1.88),
    ]
    scope.mesh(glass_v, ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (0, 3, 7, 4)), m["windshield"])
    scope.box((-0.46, 0.0, 1.93), (3.76, 1.62, 0.11), m["pearl"])

    # Crisp A / B / C / D window pillars, sliding-door track, handles, mirrors, chrome grille, headlamps & tail-lamps!
    for sy in (-1.0, 1.0):
        scope.beam((2.00, sy * 0.85, 1.18), (1.38, sy * 0.79, 1.89), 0.10, 0.09, m["pearl"])
        for xp_pil, p_mat in ((0.72, m["liner"]), (-0.34, m["liner"]), (-1.38, m["liner"]), (-2.38, m["pearl"])):
            scope.beam((xp_pil, sy * 0.88, 1.18), (xp_pil - 0.05, sy * 0.81, 1.89), 0.09, 0.07, p_mat)
        # Side mirrors & chrome door handles
        scope.beam((1.58, sy * 0.86, 1.24), (1.54, sy * 1.03, 1.30), 0.05, 0.05, m["liner"])
        scope.box((1.50, sy * 1.04, 1.33), (0.14, 0.12, 0.22), m["liner"])
        for xh in (0.95, 0.15):
            scope.box((xh, sy * 0.92, 1.04), (0.18, 0.03, 0.04), m["bright"])
        scope.box((-1.15, sy * 0.915, 1.08), (1.75, 0.02, 0.025), m["liner"])
        # Front projector headlamps + amber corner turn signals + lower fog/DRL lamps (`车辆窗灯`!)
        scope.box((2.32, sy * 0.66, 0.92), (0.20, 0.34, 0.20), m["lamp"])
        scope.box((2.24, sy * 0.83, 0.93), (0.18, 0.10, 0.18), m["amber"])
        scope.box((2.44, sy * 0.66, 0.44), (0.08, 0.22, 0.09), m["drl"])
        # Rear vertical red LED tail-lamps + amber/reverse clusters
        scope.box((-2.45, sy * 0.82, 1.28), (0.08, 0.15, 0.64), m["tail_led"])
        scope.box((-2.47, sy * 0.82, 1.24), (0.04, 0.12, 0.14), m["amber"])
        scope.box((-2.47, sy * 0.82, 1.10), (0.04, 0.12, 0.10), m["lamp"])

    # Multi-bar chrome front radiator grille & front/rear blue registration plates
    scope.box((2.38, 0.0, 0.86), (0.10, 0.96, 0.24), m["liner"])
    for kz_g in range(3):
        scope.box((2.43, 0.0, 0.79 + kz_g * 0.07), (0.04, 0.90, 0.022), m["bright"])
    scope.box((2.48, 0.0, 0.48), (0.04, 0.46, 0.15), m["plate"])
    scope.box((2.50, 0.0, 0.48), (0.015, 0.36, 0.045), m["bone"])
    scope.box((-2.48, 0.0, 0.92), (0.04, 0.46, 0.15), m["plate"])


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="GBD_T_")
    coach_gold = ir.mat("GBD_T_CoachGold", "#bfa774", kind="paint", rough=0.28, metal=0.34)
    coach_lower = ir.mat("GBD_T_CoachLower", "#8e794e", kind="paint", rough=0.32, metal=0.28)

    # 1. Sub-Site A (`E12_axis`): Full-detail golden coach bus (`beijing_assets.traffic.bus`) & expressway/service fleet!
    sa = site_a_scope(root)
    bus(sa.child((42.0, 7.8, 0.08), 0.0), m, coach_lower, coach_gold, coach_gold, length=11.6, pattern=(109, 91, 63))
    car(sa.child((26.0, 11.3, 0.08), 0.0), m, m["charcoal_car"], tall=False)
    car(sa.child((64.0, 11.3, 0.08), 0.0), m, m["pearl"], tall=False)
    car(sa.child((88.0, 7.9, 0.08), 0.0), m, m["charcoal_car"], tall=True)
    car(sa.child((124.0, 11.3, 0.08), 0.0), m, m["silver_warm"], tall=False)
    car(sa.child((56.0, 18.7, 0.08), pi), m, m["silver_warm"], tall=False)
    car(sa.child((98.0, 22.1, 0.08), pi), m, m["pearl"], tall=True)
    car(sa.child((96.0, -0.2, 0.0), 0.0), m, m["pearl"], tall=False)
    car(sa.child((146.0, -0.2, 0.0), 0.0), m, m["slate"], tall=False)
    # Dark-coated winter pedestrian walking east along the outer walkway (`xa = 24.5, ya = -8.2`, `E12_axis` right!)
    pedestrian(sa.child((24.5, -8.2, 0.16), 0.0), m, m["ink"], m["ink"], index=0, winter=True)

    # 2. Sub-Site B (`E12_facade`): Detailed two-tone MPV, turning white sedan, cleanly grounded dark SUV & inner street life!
    sb = site_b_scope(root)
    car(sb.child((14.2, 0.7, 0.0), 0.28), m, m["pearl"], tall=False)
    _detailed_two_tone_minivan(sb.child((7.8, 5.9, 0.0), -2.38), m)
    # Right dark charcoal SUV parked on flush `Z = 0.00 m` forecourt (`(19.6, -13.8)` — all 4 tires 100% visible & grounded!)
    car(sb.child((19.6, -13.8, 0.0), 0.62), m, m["charcoal_car"], tall=True)

    # Through-Arch Inner Antique Street (`门楼下内街`) parked & moving cars + browsing winter pedestrians
    car(sb.child((52.0, -1.6, 0.0), 0.0), m, m["bone"], tall=False)
    car(sb.child((62.0, 3.8, 0.0), pi), m, m["charcoal_car"], tall=False)
    car(sb.child((82.0, -3.8, 0.0), 0.0), m, m["silver_warm"], tall=True)
    car(sb.child((98.0, 1.7, 0.0), pi), m, m["pearl"], tall=False)
    pedestrian(sb.child((38.0, 7.2, 0.15), 0.0), m, m["clay"], m["denim"], index=1, winter=True)
    pedestrian(sb.child((49.5, -7.4, 0.15), pi), m, m["ink"], m["denim"], index=2, winter=True)
    pedestrian(sb.child((68.0, 7.4, 0.15), 0.0), m, m["sage"], m["ink"], index=3, winter=True)
