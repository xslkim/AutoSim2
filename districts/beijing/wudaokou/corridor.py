"""Wudaokou (A05) 5 signature foreground vehicles, crosswalk crowd, e-bikes & winter street trees.

EXTREME NEAR-BOUNDARY NORTH CLIP COMPLIANCE (origin = (-10769.6, 8993.2, 0.0)):
  - North tile edge Y_enu = 9000.0 is at y_local = +6.80m!
  - Every vertex in corridor.py stays strictly at y_local <= +6.30m (< +6.60m!).
"""
from math import cos, pi, sin, tau
from random import Random


def _sedan_greenhouse(scope, len_b, len_t, wid_b, wid_t, z0, z1, body_mat, glass_mat, inner_mat):
    hb, ht = len_b * 0.5, len_t * 0.5
    wb, wt = wid_b * 0.5, wid_t * 0.5
    ib, it, iwb, iwt = hb - 0.14, ht - 0.12, wb - 0.12, wt - 0.12
    iv = ((-ib, -iwb, z0), (ib, -iwb, z0), (ib, iwb, z0), (-ib, iwb, z0),
          (-it, -iwt, z1 - 0.05), (it, -iwt, z1 - 0.05), (it, iwt, z1 - 0.05), (-it, iwt, z1 - 0.05))
    scope.mesh(iv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)), inner_mat)
    gv = ((-hb, -wb, z0), (hb, -wb, z0), (hb, wb, z0), (-hb, wb, z0),
          (-ht, -wt, z1), (ht, -wt, z1), (ht, wt, z1), (-ht, wt, z1))
    scope.mesh(gv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), glass_mat)
    scope.box((-0.03, 0.0, z1 + 0.025), (len_t + 0.04, wid_t + 0.04, 0.052), body_mat)
    for sv in (-1, 1):
        scope.beam((hb, sv * wb, z0), (ht, sv * wt, z1), 0.072, 0.070, body_mat)
        scope.beam((-hb, sv * wb, z0), (-ht, sv * wt, z1), 0.082, 0.070, body_mat)
        scope.beam((-0.05, sv * (wb - 0.02), z0), (-0.05, sv * (wt - 0.01), z1), 0.075, 0.045, body_mat)


def _wheels_4(scope, x_f, x_r, half_w, r_w, mats):
    for ux in (x_r, x_f):
        for sv in (-half_w, half_w):
            scope.cylinder((ux, sv - 0.105, r_w), (ux, sv + 0.105, r_w), r_w, mats["tire"], 18)
            scope.cylinder((ux, sv - 0.112, r_w), (ux, sv + 0.112, r_w), r_w * 0.62, mats["alloy"], 14)
            scope.cylinder((ux, sv - 0.116, r_w), (ux, sv + 0.116, r_w), r_w * 0.22, mats["dark_metal"], 10)


def _beijing_taxi(scope, mats, upper_mat):
    """Beijing dual-tone (navy/green top + golden-yellow lower belt) sedan taxi grounded at Z=0.0."""
    scope.box((0.0, 0.0, 0.22), (4.36, 1.66, 0.12), mats["dark_metal"])
    scope.box((0.0, 0.0, 0.45), (4.54, 1.78, 0.44), mats["taxi_gold"])
    scope.box((0.0, 0.0, 0.73), (4.46, 1.74, 0.15), upper_mat)
    scope.box((1.48, 0.0, 0.81), (1.36, 1.56, 0.06), upper_mat)
    scope.box((-1.68, 0.0, 0.82), (0.96, 1.54, 0.07), upper_mat)
    _sedan_greenhouse(scope, 2.48, 1.56, 1.58, 1.36, 0.80, 1.41,
                      upper_mat, mats["car_glass"], mats["cabin_dark"])
    for sv in (-0.94, 0.94):
        scope.box((0.76, sv, 0.88), (0.16, 0.14, 0.10), upper_mat)
    # Taxi roof dome sign
    scope.box((-0.02, 0.0, 1.51), (0.28, 0.76, 0.12), mats["headlight"])
    scope.box((-0.02, 0.0, 1.515), (0.30, 0.24, 0.13), mats["blue_plate"])
    # Bumpers, license plate & lights
    scope.box((-2.28, 0.0, 0.40), (0.08, 1.68, 0.28), mats["taxi_gold"])
    scope.box((-2.285, 0.0, 0.56), (0.03, 0.44, 0.13), mats["blue_plate"])
    for sv in (-0.64, 0.64):
        scope.box((2.26, sv, 0.58), (0.08, 0.36, 0.14), mats["headlight"])
        scope.box((-2.27, sv, 0.64), (0.08, 0.38, 0.16), mats["taillight"])
    _wheels_4(scope, 1.36, -1.34, 0.85, 0.33, mats)


def _saloon_car(scope, body_mat, mats, mpv=False):
    """Sculpted passenger sedan or slate-blue MPV/SUV with full-width tail bar when mpv=True."""
    L = 4.66 if mpv else 4.62
    W = 1.86 if mpv else 1.80
    bh = 0.58 if mpv else 0.48
    z0, z1 = (0.86, 1.62) if mpv else (0.76, 1.41)
    scope.box((0.0, 0.0, 0.23), (L - 0.20, W - 0.14, 0.12), mats["dark_metal"])
    scope.box((0.0, 0.0, 0.29 + 0.5 * bh), (L, W, bh), body_mat)
    if not mpv:
        scope.box((1.52, 0.0, 0.78), (1.38, W - 0.20, 0.06), body_mat)
        scope.box((-1.72, 0.0, 0.79), (0.98, W - 0.22, 0.07), body_mat)
    _sedan_greenhouse(scope, 2.95 if mpv else 2.52, 2.18 if mpv else 1.58,
                      W - 0.20, W - 0.38, z0, z1,
                      body_mat, mats["car_glass"], mats["cabin_dark"])
    # Chrome window sill trim & front radiator grille
    for sv in (-0.5 * W + 0.02, 0.5 * W - 0.02):
        scope.box((-0.05, sv, z0 + 0.015), (2.46 if not mpv else 2.86, 0.02, 0.025), mats["alloy"])
    scope.box((0.5 * L - 0.01, 0.0, 0.52), (0.04, 0.86, 0.20), mats["dark_metal"])
    for sv in (-0.5 * W - 0.05, 0.5 * W + 0.05):
        scope.box((0.78, sv, z0 + 0.10), (0.16, 0.14, 0.10), body_mat)
    # Rear lights & blue license plate
    if mpv:
        # Full-width red LED tail-light bar matching the center slate-blue MPV in WDK_01_axis!
        scope.box((-0.5 * L + 0.02, 0.0, 0.92), (0.06, W - 0.18, 0.11), mats["taillight"])
        scope.box((-0.5 * L + 0.015, 0.0, 0.62), (0.03, 0.44, 0.13), mats["blue_plate"])
    else:
        for sv in (-0.64, 0.64):
            scope.box((-0.5 * L + 0.02, sv, 0.66), (0.08, 0.42, 0.15), mats["taillight"])
        scope.box((-0.5 * L + 0.015, 0.0, 0.54), (0.03, 0.44, 0.13), mats["blue_plate"])
    for sv in (-0.64, 0.64):
        scope.box((0.5 * L - 0.02, sv, 0.58), (0.08, 0.36, 0.14), mats["headlight"])
    _wheels_4(scope, 1.40, -1.38, 0.5 * W - 0.05, 0.35 if mpv else 0.33, mats)


def _spoked_wheel(scope, cx, r_outer, tire_mat, rim_mat, segs=14):
    r_mid = r_outer - 0.018
    r_rim = r_outer - 0.048
    for i in range(segs):
        a0 = i * tau / segs
        a1 = (i + 1) * tau / segs
        scope.beam((cx + r_mid * cos(a0), 0.0, r_outer + r_mid * sin(a0)),
                   (cx + r_mid * cos(a1), 0.0, r_outer + r_mid * sin(a1)),
                   0.036, 0.034, tire_mat)
        scope.beam((cx + r_rim * cos(a0), 0.0, r_outer + r_rim * sin(a0)),
                   (cx + r_rim * cos(a1), 0.0, r_outer + r_rim * sin(a1)),
                   0.022, 0.016, rim_mat)
    scope.cylinder((cx, -0.034, r_outer), (cx, 0.034, r_outer), 0.028, rim_mat, 8)
    for k in range(6):
        ak = k * tau / 6
        scope.beam((cx, 0.0, r_outer),
                   (cx + r_rim * cos(ak), 0.0, r_outer + r_rim * sin(ak)),
                   0.007, 0.007, rim_mat)


def _bicycle(scope, frame_mat, mats):
    for ux in (-0.49, 0.49):
        _spoked_wheel(scope, ux, 0.30, mats["tire"], mats["alloy"], segs=14)
    scope.beam((-0.49, 0.0, 0.30), (-0.06, 0.0, 0.67), 0.028, 0.032, frame_mat)
    scope.beam((-0.06, 0.0, 0.67), (0.41, 0.0, 0.37), 0.028, 0.032, frame_mat)
    scope.beam((0.49, 0.0, 0.30), (0.44, 0.0, 0.92), 0.024, 0.024, mats["alloy"])
    scope.box((0.43, 0.0, 0.93), (0.05, 0.46, 0.026), mats["dark_metal"])
    scope.box((-0.08, 0.0, 0.75), (0.20, 0.12, 0.045), mats["cabin_dark"])


def _ebike(scope, body_mat, mats, rider_coat=None):
    for ux in (-0.54, 0.54):
        scope.cylinder((ux, -0.05, 0.23), (ux, 0.05, 0.23), 0.23, mats["tire"], 14)
    scope.box((-0.04, 0.0, 0.44), (1.06, 0.36, 0.26), body_mat)
    scope.beam((0.36, 0.0, 0.30), (0.27, 0.0, 0.92), 0.13, 0.16, body_mat)
    scope.box((0.25, 0.0, 0.94), (0.09, 0.56, 0.05), mats["dark_metal"])
    scope.box((-0.20, 0.0, 0.64), (0.50, 0.26, 0.09), mats["cabin_dark"])
    if rider_coat is not None:
        scope.box((-0.08, 0.0, 1.02), (0.30, 0.42, 0.54), rider_coat)
        for sv in (-0.14, 0.14):
            scope.cylinder((0.04, sv, 0.32), (0.0, sv, 0.72), 0.064, mats["cabin_dark"], 7)
        scope.cylinder((-0.05, 0.0, 1.32), (-0.05, 0.0, 1.50), 0.11, mats["cabin_dark"], 10)


def _pedestrian(scope, coat_mat, trouser_mat, mats, stride=0.0):
    for idx_s, sv in enumerate((-0.09, 0.09)):
        dx_f = stride if idx_s == 0 else -stride
        scope.box((dx_f + 0.02, sv, 0.035), (0.24, 0.10, 0.07), mats["tire"])
        scope.cylinder((dx_f, sv, 0.07), (0.0, sv, 0.80), 0.066, trouser_mat, 8)
    scope.box((0.0, 0.0, 1.12), (0.26, 0.42, 0.65), coat_mat)
    for sv in (-0.23, 0.23):
        scope.cylinder((0.0, sv, 1.36), (0.04, sv * 1.04, 0.86), 0.050, coat_mat, 7)
    scope.cylinder((0.0, 0.0, 1.46), (0.0, 0.0, 1.64), 0.092, mats["skin"], 10)
    scope.cylinder((-0.01, 0.0, 1.55), (-0.01, 0.0, 1.68), 0.102, mats["cabin_dark"], 10)


def _winter_street_tree(scope, rng, bark, twig, scale=1.0):
    """Organic crooked multi-order bare winter deciduous street tree (Jan 2023 WDK_01_axis!)."""
    h_fork = rng.uniform(2.65, 3.25) * scale
    lean = (rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14), h_fork)
    scope.cylinder((0.0, 0.0, 0.0), (lean[0] * 0.45, lean[1] * 0.45, h_fork * 0.50),
                   0.165 * scale, bark, 8, r2=0.135 * scale)
    scope.cylinder((lean[0] * 0.45, lean[1] * 0.45, h_fork * 0.50), lean,
                   0.135 * scale, bark, 8, r2=0.108 * scale)
    base_a = rng.random() * tau
    for i in range(7):
        a = base_a + i * tau / 7 + rng.uniform(-0.22, 0.22)
        joint = (lean[0] + 0.06 * cos(a), lean[1] + 0.06 * sin(a), h_fork + (i % 3) * 0.32 * scale)
        if i % 3 > 0:
            scope.cylinder(lean, joint, 0.10 * scale, bark, 7, r2=0.084 * scale)
        p1 = (joint[0] + rng.uniform(1.25, 1.90) * scale * cos(a),
              joint[1] + rng.uniform(1.25, 1.90) * scale * sin(a),
              joint[2] + rng.uniform(1.75, 2.55) * scale)
        scope.cylinder(joint, p1, 0.075 * scale, bark, 6, r2=0.044 * scale)
        for s in (-1, 1):
            b = a + s * rng.uniform(0.28, 0.68)
            p2 = (p1[0] + rng.uniform(0.95, 1.55) * scale * cos(b),
                  p1[1] + rng.uniform(0.95, 1.55) * scale * sin(b),
                  p1[2] + rng.uniform(1.35, 2.15) * scale)
            scope.cylinder(p1, p2, 0.040 * scale, twig, 5, r2=0.018 * scale)
            for s2 in (-1, 0, 1):
                c = b + s2 * rng.uniform(0.26, 0.54)
                p3 = (p2[0] + 0.72 * scale * cos(c), p2[1] + 0.72 * scale * sin(c),
                      p2[2] + 0.92 * scale)
                scope.cylinder(p2, p3, 0.016 * scale, twig, 4, r2=0.006 * scale)


def build_corridor(ir, root):
    rng = Random(50103)

    def mat(name, color, kind="plain", rough=.66, metal=0., emit=0.):
        return ir.mat("WDK_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#554c41", "plain", .90),
        "twig": mat("Twig", "#675d50", "plain", .86),
        "champagne": mat("Champagne", "#c4beb0", "paint", .27, .38),
        "pearl_silver": mat("PearlSilver", "#d6d9dd", "paint", .26, .32),
        "jet_black": mat("JetBlack", "#1e2126", "paint", .22, .32),
        "mpv_slate": mat("MpvSlate", "#3b5066", "paint", .28, .28),
        "car_red": mat("CarRed", "#9e2d28", "paint", .28, .22),
        "car_white": mat("CarWhite", "#e4e2dc", "paint", .29, .14),
        "taxi_gold": mat("TaxiGold", "#d6941c", "paint", .30, .20),
        "taxi_navy": mat("TaxiNavy", "#263650", "paint", .30, .24),
        "taxi_green": mat("TaxiGreen", "#1f4d3b", "paint", .30, .22),
        "car_glass": mat("CarGlass", "#253742", "glass", .09, .08),
        "cabin_dark": mat("CabinDark", "#21252a", "plain", .78),
        "dark_metal": mat("DarkMetal", "#2f343a", "metal", .44, .48),
        "alloy": mat("Alloy", "#a8adb2", "metal", .31, .66),
        "tire": mat("Tire", "#222427", "plain", .82),
        "headlight": mat("Headlight", "#ece8dc", "plain", .28, emit=.34),
        "taillight": mat("Taillight", "#c42420", "paint", .24, .10, emit=.36),
        "blue_plate": mat("BluePlate", "#1e5194", "paint", .38, .10),
        "bike_yellow": mat("BikeYellow", "#dca422", "paint", .34, .15),
        "bike_green": mat("BikeGreen", "#288a68", "paint", .35, .15),
        "bike_blue": mat("BikeBlue", "#2468ad", "paint", .35, .15),
        "coat_cream": mat("CoatCream", "#ded9cd", "plain", .72),
        "coat_yellow": mat("CoatYellow", "#cfa028", "plain", .72),
        "coat_slate": mat("CoatSlate", "#425263", "plain", .74),
        "skin": mat("Skin", "#c9a387", "plain", .68),
    }

    # =========================================================================
    # 1. FIVE SIGNATURE FOREGROUND VEHICLES MATCHING WDK_01_axis COMPOSITION!
    # =========================================================================
    # (1) Left foreground westbound champagne-silver sedan across white median fence
    #     x = +5.3 exposes its side doors, rear wheel & C-pillar just like WDK_01_axis far-left!
    _saloon_car(root.child((5.3, 4.88, 0.0), pi), mats["champagne"], mats)
    # (2) Center-left Beijing dual-tone navy-top / golden-yellow taxi
    _beijing_taxi(root.child((21.2, 1.50, 0.0), 0.0), mats, mats["taxi_navy"])
    # (3) Dead-center slate-blue MPV / crossover SUV with full-width red LED tail bar
    _saloon_car(root.child((25.6, -1.58, 0.0), 0.0), mats["mpv_slate"], mats, mpv=True)
    # (4) Center-right pearl silver-white sedan
    _saloon_car(root.child((19.8, -4.72, 0.0), 0.0), mats["pearl_silver"], mats)
    # (5) Right-foreground glossy jet-black executive sedan turning SE (-0.82 rad) toward Heqing Rd,
    #     revealing its sleek left profile, chrome window trim, 2 alloy wheels & 3/4 rear tail lights!
    _saloon_car(root.child((15.0, -6.75, 0.0), -0.82), mats["jet_black"], mats)

    # =========================================================================
    # 2. MIDGROUND INTERSECTION & UNDERPASS TRAFFIC
    # =========================================================================
    _beijing_taxi(root.child((39.5, -1.52, 0.0), 0.0), mats, mats["taxi_green"])
    _beijing_taxi(root.child((46.8, 1.45, 0.0), 0.0), mats, mats["taxi_navy"])
    # Crimson-red sedan turning SE across east side of intersection (WDK_01_axis right-center!)
    _saloon_car(root.child((52.5, -5.60, 0.0), -0.44), mats["car_red"], mats)
    # Queued traffic approaching & passing under Wudaokou Metro Bridge (strictly y <= +5.8m)
    _saloon_car(root.child((57.5, 1.48, 0.0), 0.0), mats["car_white"], mats)
    _saloon_car(root.child((67.0, -1.58, 0.0), 0.0), mats["jet_black"], mats, mpv=True)
    _saloon_car(root.child((78.5, 1.45, 0.0), 0.0), mats["pearl_silver"], mats)
    _saloon_car(root.child((92.0, -1.55, 0.0), 0.0), mats["car_white"], mats)
    _saloon_car(root.child((64.0, 4.85, 0.0), pi), mats["car_white"], mats)
    _saloon_car(root.child((118.0, -1.55, 0.0), 0.0), mats["champagne"], mats)

    # =========================================================================
    # 3. CROSSWALK PEDESTRIANS, CYCLISTS & SIDEWALK E-BIKES (STRICTLY y <= +6.15m!)
    # =========================================================================
    # Busy north-half zebra crosswalk walkers & yellow-bike cyclist (WDK_01_axis left midground!)
    crosswalk_crowd = (
        (19.0, 3.85, -1.55, mats["coat_cream"], mats["cabin_dark"], 0.12),
        (20.1, 4.45, -1.50, mats["cabin_dark"], mats["cabin_dark"], 0.10),
        (20.9, 5.15, 1.55, mats["coat_cream"], mats["coat_slate"], 0.11),
        (21.8, 4.20, -1.60, mats["cabin_dark"], mats["cabin_dark"], 0.12),
        (22.6, 5.55, -1.52, mats["coat_slate"], mats["cabin_dark"], 0.10),
        (23.5, 4.85, 1.58, mats["coat_cream"], mats["cabin_dark"], 0.12),
        (24.3, 5.85, -1.48, mats["cabin_dark"], mats["coat_slate"], 0.09),
    )
    for px, py, pyaw, cmat, tmat, st in crosswalk_crowd:
        _pedestrian(root.child((px, py, 0.0), pyaw), cmat, tmat, mats, stride=st)

    # Cyclist on yellow shared bike at front of north crosswalk crowd (18.4, 3.65)
    cyc = root.child((18.4, 3.65, 0.0), -1.35)
    _bicycle(cyc, mats["bike_yellow"], mats)
    cyc.box((-0.06, 0.0, 1.06), (0.28, 0.40, 0.56), mats["coat_yellow"])
    cyc.cylinder((-0.04, 0.0, 1.38), (-0.04, 0.0, 1.54), 0.095, mats["cabin_dark"], 9)

    # Midground dark scooter rider crossing toward Heqing Rd (37.5, -5.8) & right-corner green e-bike rider!
    _ebike(root.child((37.5, -5.80, 0.0), -0.95), mats["cabin_dark"], mats, rider_coat=mats["cabin_dark"])
    _ebike(root.child((18.2, -10.35, 0.0), 0.12), mats["bike_green"], mats, rider_coat=mats["coat_yellow"])

    # Sidewalk pedestrians on SW & SE corners (Z = +0.15m)
    for px, py, pyaw, cmat in ((15.8, -12.1, 0.15, mats["cabin_dark"]),
                               (44.5, -14.8, 1.55, mats["cabin_dark"]),
                               (54.0, -13.8, 0.05, mats["coat_slate"]),
                               (66.5, -13.6, pi, mats["coat_cream"])):
        _pedestrian(root.child((px, py, 0.15), pyaw), cmat, mats["cabin_dark"], mats, stride=0.08)

    # Parked scooters & shared bikes on SW & SE sidewalks (Z = +0.15m)
    for k in range(7):
        _ebike(root.child((3.5 + k * 1.35, -12.6, 0.15), 1.45),
               mats["cabin_dark"] if k % 2 == 0 else mats["bike_blue"], mats)
    for k in range(10):
        bx = 50.5 + k * 1.45
        if k % 3 == 0:
            _bicycle(root.child((bx, -12.7, 0.15), 1.50), mats["bike_yellow"], mats)
        else:
            _ebike(root.child((bx, -12.7, 0.15), 1.48), mats["cabin_dark"], mats)

    # =========================================================================
    # 4. BARE WINTER STREET TREES (JAN 2023) ALONG U-CENTER, HEQING RD & SW CURBS
    # =========================================================================
    for tx in (51.5, 58.0, 64.5, 71.5, 78.5, 85.0):
        _winter_street_tree(root.child((tx, -13.6, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(1.18, 1.38))
    for hy in (-21.0, -30.5, -41.0):
        _winter_street_tree(root.child((50.2, hy, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(1.15, 1.32))
    for tx in (-42.0, -26.0, -12.0, 125.0, 142.0, 160.0):
        _winter_street_tree(root.child((tx, -12.2, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(0.95, 1.12))
