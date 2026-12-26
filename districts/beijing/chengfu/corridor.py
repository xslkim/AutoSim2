"""Chengfu Road (A04) foreground boxwood hedge, April tender-green street trees, bikes & walkers.

Strictly obeys near-boundary north clip y_local <= +34.55m (< +34.90m tile boundary Y=9000.0)
and reproduces the 3-tier occlusion hierarchy of WDK_01_facade:
  - Tier 1 (Z = 0..1.1m): detailed foreground boxwood hedge & white round-arched median guardrail
  - Tier 2 (Z = 1.1..3.4m): open multi-forked tree trunks revealing TusPark entrance steps & bikes
  - Tier 3 (Z = 3.3..8.7m): airy April yellow-green spring leaf-spray crowns below 74-78m towers
"""
from math import cos, pi, sin, tau
from random import Random


def _leaf_spray(scope, centre, radius, az, rng, twig_mat, leaf_mats, count=13):
    """Organic open fan of shoots & folded pentagonal leaf blades (zero boxy leaf cubes!)."""
    cx, cy, cz = centre
    verts, faces, tones = [], [], []
    phase = rng.random() * tau
    for i in range(count):
        a = phase + i * 2.399 + rng.uniform(-0.32, 0.32)
        u, v = cos(a), sin(a)
        reach = radius * rng.uniform(0.48, 1.05)
        dx = reach * u + 0.12 * radius * cos(az)
        dy = reach * v + 0.12 * radius * sin(az)
        dz = radius * ((i % 4) * 0.26 + rng.uniform(-0.42, -0.10))
        k = len(verts)
        verts.extend(((cx - 0.009 * v, cy + 0.009 * u, cz),
                      (cx + 0.009 * v, cy - 0.009 * u, cz),
                      (cx, cy, cz - 0.009),
                      (cx, cy, cz + 0.009),
                      (cx + dx, cy + dy, cz + dz)))
        faces.extend(((k, k + 1, k + 4), (k + 2, k + 3, k + 4)))
        tones.extend((twig_mat, twig_mat))
        for j in range(6):
            t = (j + rng.uniform(0.18, 0.96)) / 6
            px, py, pz = cx + dx * t, cy + dy * t, cz + dz * t
            b = a + (-1 if j % 2 else 1) * rng.uniform(0.38, 1.44)
            span = radius * rng.uniform(0.26, 0.46)
            slope = rng.uniform(-0.68, 0.72)
            tilt = rng.uniform(-0.68, 0.68)
            ex, ey = span * cos(b), span * sin(b)
            wx, wy = -0.31 * span * sin(b), 0.31 * span * cos(b)
            kb = len(verts)
            for f, w, sag in ((0.0, 0.0, 0.0), (0.36, -0.89, 0.07), (0.53, 0.91, 0.09),
                              (0.76, -0.55, 0.10), (1.0, 0.06, -0.14)):
                verts.append((px + ex * f + wx * w, py + ey * f + wy * w,
                              pz + span * (slope * f + tilt * w * 0.31 + sag)))
            faces.extend(((kb, kb + 1, kb + 2), (kb + 1, kb + 3, kb + 2), (kb + 2, kb + 3, kb + 4)))
            lm = leaf_mats[(i + j) % len(leaf_mats)]
            lm2 = leaf_mats[(i + j + 1) % len(leaf_mats)]
            tones.extend((lm, lm, lm2))
    scope.mesh(verts, faces, tones, smooth=False)


def _april_ash_tree(scope, rng, bark, twig, leaf_mats, scale=1.0):
    """Multi-forked April tender-green street tree (Z=0.15..8.7m) matching WDK_01_facade!"""
    az = rng.random() * tau
    lean_x = rng.uniform(-0.14, 0.14)
    lean_y = rng.uniform(-0.12, 0.12)
    crotch = (lean_x, lean_y, rng.uniform(2.75, 3.20) * scale)
    scope.cylinder((0.0, 0.0, 0.0), (lean_x * 0.45, lean_y * 0.45, 1.30 * scale),
                   0.160 * scale, bark, 9, r2=0.132 * scale)
    scope.cylinder((lean_x * 0.45, lean_y * 0.45, 1.30 * scale), crotch,
                   0.132 * scale, bark, 8, r2=0.108 * scale)
    n_limbs = 6
    for i in range(n_limbs):
        a = az + i * tau / n_limbs + rng.uniform(-0.22, 0.22)
        joint = (crotch[0] + 0.08 * cos(a), crotch[1] + 0.08 * sin(a),
                 crotch[2] + (i % 3) * 0.34 * scale)
        if i % 3 > 0:
            scope.cylinder(crotch, joint, 0.105 * scale, bark, 7, r2=0.088 * scale)
        r1 = rng.uniform(1.15, 1.75) * scale
        z1 = joint[2] + rng.uniform(1.55, 2.35) * scale
        p1 = (joint[0] + r1 * cos(a), joint[1] + r1 * sin(a), z1)
        scope.cylinder(joint, p1, 0.076 * scale, bark, 6, r2=0.040 * scale)
        _leaf_spray(scope, p1, rng.uniform(0.68, 0.94) * scale, a, rng, twig, leaf_mats, count=10)
        for s in (-1, 1):
            b = a + s * rng.uniform(0.32, 0.72)
            r2 = rng.uniform(0.85, 1.38) * scale
            p2 = (p1[0] + r2 * cos(b), p1[1] + r2 * sin(b), z1 + rng.uniform(1.15, 1.90) * scale)
            scope.cylinder(p1, p2, 0.036 * scale, twig, 5, r2=0.014 * scale)
            _leaf_spray(scope, p2, rng.uniform(0.72, 0.98) * scale, b, rng, twig, leaf_mats, count=12)


def _detailed_foreground_hedge(root, x0, x1, yc, w, z_base, h, core_mat, twig_mat, leaf_mats, rng):
    """Clipped bright-green boxwood hedge with organic multi-toned leaf sprigs in foreground."""
    cx = 0.5 * (x0 + x1)
    span = x1 - x0
    root.box((cx, yc, z_base + 0.45 * h), (span, w * 0.86, h * 0.90), core_mat)
    # High-detail botanical leaf-sprig crown across camera foreground x in [-22, +38]
    verts, faces, tones = [], [], []
    ux = max(x0, -22.0)
    ux_end = min(x1, 38.0)
    while ux < ux_end:
        for row_v in (-0.36, -0.12, 0.12, 0.36):
            px = ux + rng.uniform(-0.12, 0.12)
            py = yc + row_v * w + rng.uniform(-0.08, 0.08)
            pz = z_base + h * rng.uniform(0.76, 0.98)
            for _ in range(3):
                ang = rng.random() * tau
                sp = rng.uniform(0.16, 0.28)
                sl = rng.uniform(-0.15, 0.48)
                ex, ey = sp * cos(ang), sp * sin(ang)
                wx, wy = -0.36 * sp * sin(ang), 0.36 * sp * cos(ang)
                kb = len(verts)
                for f, wid, sag in ((0.0, 0.0, 0.0), (0.38, -0.9, 0.06), (0.55, 0.9, 0.07),
                                    (0.78, -0.55, 0.08), (1.0, 0.05, -0.10)):
                    verts.append((px + ex * f + wx * wid, py + ey * f + wy * wid,
                                  pz + sp * (sl * f + sag)))
                faces.extend(((kb, kb + 1, kb + 2), (kb + 1, kb + 3, kb + 2), (kb + 2, kb + 3, kb + 4)))
                lm = rng.choice(leaf_mats)
                lm2 = rng.choice(leaf_mats)
                tones.extend((lm, lm, lm2))
        ux += 0.34
    if faces:
        root.mesh(verts, faces, tones, smooth=False)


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


def _ebike(scope, body_mat, mats):
    for ux in (-0.52, 0.52):
        scope.cylinder((ux, -0.05, 0.22), (ux, 0.05, 0.22), 0.22, mats["tire"], 12)
    scope.box((-0.04, 0.0, 0.43), (1.02, 0.36, 0.26), body_mat)
    scope.beam((0.35, 0.0, 0.28), (0.27, 0.0, 0.90), 0.13, 0.16, body_mat)
    scope.box((0.25, 0.0, 0.92), (0.09, 0.54, 0.05), mats["dark_metal"])
    scope.box((-0.20, 0.0, 0.62), (0.48, 0.26, 0.09), mats["cabin_dark"])


def _car(scope, body_mat, mats, suv=False):
    L = 4.56 if suv else 4.46
    W = 1.82 if suv else 1.78
    bh = 0.54 if suv else 0.46
    z0, z1 = (0.82, 1.54) if suv else (0.73, 1.38)
    scope.box((0.0, 0.0, 0.22), (L - 0.2, W - 0.14, 0.12), mats["dark_metal"])
    scope.box((0.0, 0.0, 0.28 + 0.5 * bh), (L, W, bh), body_mat)
    hb, ht = (1.36, 0.96) if suv else (1.20, 0.76)
    wb, wt = 0.5 * W - 0.10, 0.5 * W - 0.19
    iv = ((-hb + 0.14, -wb + 0.12, z0), (hb - 0.14, -wb + 0.12, z0),
          (hb - 0.14, wb - 0.12, z0), (-hb + 0.14, wb - 0.12, z0),
          (-ht + 0.12, -wt + 0.12, z1 - 0.05), (ht - 0.12, -wt + 0.12, z1 - 0.05),
          (ht - 0.12, wt - 0.12, z1 - 0.05), (-ht + 0.12, wt - 0.12, z1 - 0.05))
    scope.mesh(iv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)), mats["cabin_dark"])
    gv = ((-hb, -wb, z0), (hb, -wb, z0), (hb, wb, z0), (-hb, wb, z0),
          (-ht, -wt, z1), (ht, -wt, z1), (ht, wt, z1), (-ht, wt, z1))
    scope.mesh(gv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), mats["car_glass"])
    scope.box((-0.03, 0.0, z1 + 0.025), (2.0 * ht + 0.04, 2.0 * wt + 0.04, 0.05), body_mat)
    for sv in (-0.62, 0.62):
        scope.box((0.5 * L - 0.02, sv, 0.56), (0.07, 0.34, 0.14), mats["headlight"])
        scope.box((-0.5 * L + 0.02, sv, 0.62), (0.07, 0.36, 0.15), mats["taillight"])
    rw = 0.33 if suv else 0.32
    for ux in (-1.35, 1.35):
        for sv in (-0.5 * W + 0.06, 0.5 * W - 0.06):
            scope.cylinder((ux, sv - 0.10, rw), (ux, sv + 0.10, rw), rw, mats["tire"], 16)
            scope.cylinder((ux, sv - 0.11, rw), (ux, sv + 0.11, rw), rw * 0.58, mats["alloy"], 12)


def _pedestrian(scope, top_mat, bottom_mat, mats):
    for sv in (-0.09, 0.09):
        scope.box((0.02, sv, 0.035), (0.24, 0.10, 0.07), mats["tire"])
        scope.cylinder((0.0, sv, 0.07), (0.0, sv, 0.80), 0.065, bottom_mat, 8)
    scope.box((0.0, 0.0, 1.12), (0.25, 0.40, 0.64), top_mat)
    for sv in (-0.23, 0.23):
        scope.cylinder((0.0, sv, 1.35), (0.03, sv * 1.04, 0.86), 0.048, top_mat, 7)
    scope.cylinder((0.0, 0.0, 1.46), (0.0, 0.0, 1.64), 0.092, mats["skin"], 10)
    scope.cylinder((-0.01, 0.0, 1.55), (-0.01, 0.0, 1.68), 0.10, mats["cabin_dark"], 10)


def build_corridor(ir, root):
    rng = Random(40409)

    def mat(name, color, kind="plain", rough=.68, metal=0., emit=0.):
        return ir.mat("CF_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#554d42", "plain", .90),
        "twig": mat("Twig", "#685e50", "plain", .86),
        # Tender April yellow-green Beijing spring leaf tones matching WDK_01_facade!
        "apr_a": mat("AprLeafA", "#688836", "leaf", .70),
        "apr_b": mat("AprLeafB", "#7fa044", "leaf", .69),
        "apr_c": mat("AprLeafC", "#93b052", "leaf", .71),
        "apr_d": mat("AprLeafD", "#52702a", "leaf", .73),
        "hedge_core": mat("HedgeCore", "#355a22", "leaf", .76),
        "hedge_mid": mat("HedgeMid", "#4a762c", "leaf", .73),
        "hedge_bright": mat("HedgeBright", "#669238", "leaf", .71),
        "bike_yellow": mat("BikeYellow", "#dca424", "paint", .35, .15),
        "bike_blue": mat("BikeBlue", "#2466ab", "paint", .35, .15),
        "bike_cyan": mat("BikeCyan", "#289294", "paint", .35, .15),
        "car_white": mat("CarWhite", "#e3e1da", "paint", .30, .14),
        "car_silver": mat("CarSilver", "#aeb3b9", "paint", .29, .38),
        "car_black": mat("CarBlack", "#272b31", "paint", .28, .28),
        "car_blue": mat("CarBlue", "#2e547e", "paint", .31, .24),
        "car_red": mat("CarRed", "#9e382e", "paint", .30, .20),
        "car_glass": mat("CarGlass", "#263842", "glass", .09, .08),
        "cabin_dark": mat("CabinDark", "#21252a", "plain", .78),
        "dark_metal": mat("DarkMetal", "#30353b", "metal", .44, .48),
        "alloy": mat("Alloy", "#a4a9ae", "metal", .33, .64),
        "tire": mat("Tire", "#222427", "plain", .82),
        "headlight": mat("Headlight", "#ece8dc", "plain", .28, emit=.32),
        "taillight": mat("Taillight", "#be2420", "paint", .25, .10, emit=.32),
        "coat_cream": mat("CoatCream", "#dad4c6", "plain", .72),
        "coat_slate": mat("CoatSlate", "#425364", "plain", .74),
        "coat_coral": mat("CoatCoral", "#c8665a", "plain", .72),
        "skin": mat("Skin", "#c9a387", "plain", .68),
    }
    april_leaves = (mats["apr_a"], mats["apr_b"], mats["apr_c"], mats["apr_d"])
    hedge_leaves = (mats["hedge_core"], mats["hedge_mid"], mats["hedge_bright"], mats["apr_b"])

    # 1. Foreground Clipped Bright-Green Boxwood Hedge (y in [-1.20, +0.30], Z = 0.15..0.90m)
    _detailed_foreground_hedge(root, -96.0, 136.0, -0.45, 1.44, 0.15, 0.74,
                               mats["hedge_core"], mats["twig"], hedge_leaves, rng)

    # 2. Clipped North Curb Hedge (y = +14.55, Z = 0.15..0.72m), open in front of TusPark steps [5.5, 20.5]
    root.box((-29.5, 14.55, 0.43), (69.0, 0.72, 0.56), mats["hedge_mid"])
    root.box((78.5, 14.55, 0.43), (115.0, 0.72, 0.56), mats["hedge_mid"])

    # 3. Signature North Curb Row of 16 April Tender-Green Street Trees (y = +14.85, max y <= +19.5m!)
    north_tree_xs = (-62.0, -48.0, -34.0, -21.0, -14.5, -6.8,
                     5.4, 11.6, 17.8, 25.0, 32.8, 43.5, 56.0, 72.0, 90.0, 110.0)
    for tx in north_tree_xs:
        sc = rng.uniform(0.92, 1.08) if -18.0 <= tx <= 36.0 else rng.uniform(0.88, 1.12)
        _april_ash_tree(root.child((tx, 14.85, 0.15)), rng, mats["bark"], mats["twig"],
                        april_leaves, scale=sc)

    # South curb street trees framing the Corridor view (leaving [-18, +26] clear behind Main & Offset)
    for tx in (-66.0, -48.0, -30.0, 30.0, 48.0, 68.0, 88.0, 108.0):
        _april_ash_tree(root.child((tx, -6.35, 0.15)), rng, mats["bark"], mats["twig"],
                        april_leaves, scale=rng.uniform(0.90, 1.08))

    # 4. Parked E-Bikes & Shared Bicycles along North Bike/Sidewalk Zone (x in [+1.5, +17.5], WDK_01_facade!)
    bike_cols = (mats["bike_blue"], mats["bike_yellow"], mats["bike_cyan"], mats["cabin_dark"])
    for k in range(14):
        bx = 1.6 + k * 1.18
        by = 13.55 if k % 2 == 0 else 15.05
        bz = 0.0 if by < 14.0 else 0.15
        byaw = pi * 0.5 + rng.uniform(-0.25, 0.25)
        if k % 3 == 0:
            _ebike(root.child((bx, by, bz), byaw), mats["cabin_dark"], mats)
        else:
            _bicycle(root.child((bx, by, bz), byaw), bike_cols[k % 4], mats)

    # 5. Grounded Pedestrians along North Sidewalk / TusPark Entrance Foot & South Sidewalk (Z = +0.15m)
    peds = (
        (-8.5, 16.4, 0.05, mats["coat_cream"], mats["cabin_dark"]),
        (6.8, 15.7, 1.45, mats["coat_slate"], mats["cabin_dark"]),
        (12.4, 15.6, 1.62, mats["coat_coral"], mats["cabin_dark"]),
        (13.3, 15.8, 1.50, mats["car_white"], mats["coat_slate"]),
        (22.5, 16.5, 3.05, mats["cabin_dark"], mats["cabin_dark"]),
        (35.0, 16.3, -0.05, mats["coat_cream"], mats["coat_slate"]),
        (-24.0, -8.2, 0.0, mats["coat_slate"], mats["cabin_dark"]),
        (18.0, -8.5, pi, mats["coat_coral"], mats["cabin_dark"]),
    )
    for px, py, pyaw, tmat, bmat in peds:
        _pedestrian(root.child((px, py, 0.15), pyaw), tmat, bmat, mats)

    # 6. East & West Background Vehicles (leaving foreground asphalt x in [-18, +38] open as in WDK_01_facade!)
    _car(root.child((-28.5, 1.90, 0.0), 0.0), mats["car_white"], mats)
    _car(root.child((-44.0, 4.80, 0.0), 0.0), mats["car_silver"], mats, suv=True)
    _car(root.child((-34.0, 7.90, 0.0), pi), mats["car_black"], mats)
    _car(root.child((46.5, 1.90, 0.0), 0.0), mats["car_silver"], mats)
    _car(root.child((58.0, 7.90, 0.0), pi), mats["car_white"], mats)
    _car(root.child((74.0, 10.75, 0.0), pi), mats["car_blue"], mats, suv=True)
    _car(root.child((92.0, 4.80, 0.0), 0.0), mats["car_red"], mats)
