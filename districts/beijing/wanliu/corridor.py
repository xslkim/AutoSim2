"""Bagou Rd (WL_01 summer) & Wanliu Middle Rd (WL_02 winter) trees, bikes, cars & pedestrians.

Strictly complies with tile north bound y_local <= +59.5m (< +67.1m tile edge 7000.0)
and owns ONLY corridor.py. Uses organic folded pentagonal leaf sprays (zero cube foliage)
and open wire-spoked bicycle wheels.
"""
from math import cos, pi, radians, sin, tau
from random import Random


def _leaf_spray(scope, centre, radius, az, rng, twig_mat, leaf_mats, count=14):
    """Organic open fan of shoots & folded pentagonal leaf blades (zero boxy hulls!)."""
    cx, cy, cz = centre
    verts, faces, tones = [], [], []
    phase = rng.random() * tau
    for i in range(count):
        a = phase + i * 2.399 + rng.uniform(-0.32, 0.32)
        u, v = cos(a), sin(a)
        reach = radius * rng.uniform(0.50, 1.06)
        dx = reach * u + 0.13 * radius * cos(az)
        dy = reach * v + 0.13 * radius * sin(az)
        dz = radius * ((i % 4) * 0.28 + rng.uniform(-0.46, -0.14))
        k = len(verts)
        verts.extend(((cx - 0.010 * v, cy + 0.010 * u, cz),
                      (cx + 0.010 * v, cy - 0.010 * u, cz),
                      (cx, cy, cz - 0.010),
                      (cx, cy, cz + 0.010),
                      (cx + dx, cy + dy, cz + dz)))
        faces.extend(((k, k + 1, k + 4), (k + 2, k + 3, k + 4)))
        tones.extend((twig_mat, twig_mat))
        for j in range(6):
            t = (j + rng.uniform(0.18, 0.96)) / 6
            px, py, pz = cx + dx * t, cy + dy * t, cz + dz * t
            b = a + (-1 if j % 2 else 1) * rng.uniform(0.38, 1.46)
            span = radius * rng.uniform(0.28, 0.50)
            slope = rng.uniform(-0.75, 0.78)
            tilt = rng.uniform(-0.72, 0.72)
            ex, ey = span * cos(b), span * sin(b)
            wx, wy = -0.32 * span * sin(b), 0.32 * span * cos(b)
            kb = len(verts)
            for f, w, sag in ((0.0, 0.0, 0.0), (0.36, -0.90, 0.08), (0.53, 0.92, 0.10),
                              (0.76, -0.56, 0.11), (1.0, 0.06, -0.15)):
                verts.append((px + ex * f + wx * w, py + ey * f + wy * w,
                              pz + span * (slope * f + tilt * w * 0.32 + sag)))
            faces.extend(((kb, kb + 1, kb + 2), (kb + 1, kb + 3, kb + 2), (kb + 2, kb + 3, kb + 4)))
            lm = leaf_mats[(i + j) % len(leaf_mats)]
            lm2 = leaf_mats[(i + j + 1) % len(leaf_mats)]
            tones.extend((lm, lm, lm2))
    scope.mesh(verts, faces, tones, smooth=False)


def _summer_sophora(scope, rng, bark, twig, leaf_mats, scale=1.0, overhang_se=False):
    """Lush Beijing summer Chinese scholar tree (国槐) with staggered limbs & leaf sprays."""
    az = rng.random() * tau
    crotch = (rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14), rng.uniform(2.7, 3.3) * scale)
    scope.cylinder((0.0, 0.0, 0.0), (0.04, -0.03, 1.15 * scale), 0.19 * scale, bark, 9, r2=0.155 * scale)
    scope.cylinder((0.04, -0.03, 1.15 * scale), crotch, 0.155 * scale, bark, 8, r2=0.12 * scale)
    last = crotch
    n_limbs = 7
    for i in range(n_limbs):
        a = az + 2.38 * i + rng.uniform(-0.22, 0.22)
        h = (i + 0.5) / n_limbs
        joint = (crotch[0] + 0.18 * cos(a * 0.4), crotch[1] + 0.18 * sin(a * 0.4),
                 crotch[2] + scale * (0.20 + 2.85 * h))
        scope.cylinder(last, joint, (0.115 - 0.07 * h) * scale, bark, 7, r2=(0.105 - 0.07 * h) * scale)
        last = joint
        rad = scale * (1.65 - 0.72 * h) * rng.uniform(0.88, 1.12)
        fork = (joint[0] + rad * cos(a), joint[1] + rad * sin(a),
                joint[2] + scale * rng.uniform(0.45, 1.05))
        scope.cylinder(joint, fork, (0.082 - 0.035 * h) * scale, twig, 6, r2=0.036 * scale)
        _leaf_spray(scope, fork, rng.uniform(0.78, 1.08) * scale, a, rng, twig, leaf_mats, count=12)
        for s in (-1, 1):
            b = a + s * rng.uniform(0.40, 1.12)
            reach = rng.uniform(0.75, 1.32) * scale * (1.0 - 0.32 * h)
            tip = (fork[0] + reach * cos(b), fork[1] + reach * sin(b),
                   fork[2] + rng.uniform(0.08, 0.82) * scale)
            scope.cylinder(fork, tip, 0.038 * scale, twig, 5, r2=0.014 * scale)
            _leaf_spray(scope, tip, rng.uniform(0.74, 1.06) * scale, b, rng, twig, leaf_mats, count=11)

    # Special top-left overhanging summer boughs arching over Bagou Rd sky (WL_01_axis top-left!)
    # Kept high at Z >= 4.8m so the red-fascia bus hub gatehouse below remains 100% unobstructed!
    if overhang_se:
        for b_u, b_v, b_z in ((2.4, -3.4, 5.20), (4.2, -5.1, 5.55),
                              (1.8, -5.6, 6.05), (5.2, -3.8, 5.85)):
            mid = (0.5 * b_u, 0.45 * b_v, 4.40)
            tip = (b_u, b_v, b_z)
            scope.cylinder((0.0, 0.0, 3.25), mid, 0.095, bark, 7, r2=0.062)
            scope.cylinder(mid, tip, 0.062, twig, 6, r2=0.028)
            _leaf_spray(scope, mid, 0.96, -1.1, rng, twig, leaf_mats, count=14)
            _leaf_spray(scope, tip, 1.12, -1.0, rng, twig, leaf_mats, count=16)


def _evergreen_cypress(scope, rng, bark, pine_mats, height=8.2, radius=1.55):
    """Conical layered dark-green winter cypress/juniper windbreak tree (WL_02_facade right!)."""
    scope.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, height * 0.88), 0.14, bark, 7, r2=0.035)
    tiers = 8
    for t_i in range(tiers):
        f = t_i / (tiers - 1)
        zt = 1.15 + f * (height - 1.45)
        rt = radius * (1.04 - 0.76 * f) * rng.uniform(0.90, 1.10)
        _leaf_spray(scope, (rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), zt),
                    rt, t_i * 1.7, rng, bark, pine_mats, count=11 if f < 0.7 else 7)


def _winter_street_tree(scope, rng, bark, twig, scale=1.0):
    """Bare winter deciduous ash/poplar street tree along Wanliu Middle Rd (WL_02_axis!)."""
    h_fork = rng.uniform(2.8, 3.4) * scale
    lean = (rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14), h_fork)
    scope.cylinder((0.0, 0.0, 0.0), (lean[0] * 0.45, lean[1] * 0.45, h_fork * 0.5),
                   0.15 * scale, bark, 8, r2=0.125 * scale)
    scope.cylinder((lean[0] * 0.45, lean[1] * 0.45, h_fork * 0.5), lean,
                   0.125 * scale, bark, 8, r2=0.10 * scale)
    base_a = rng.random() * tau
    for i in range(5):
        a = base_a + i * tau / 5 + rng.uniform(-0.20, 0.20)
        p1 = (lean[0] + rng.uniform(1.05, 1.65) * scale * cos(a),
              lean[1] + rng.uniform(1.05, 1.65) * scale * sin(a),
              h_fork + rng.uniform(1.75, 2.55) * scale)
        scope.cylinder(lean, p1, 0.068 * scale, bark, 6, r2=0.040 * scale)
        for s in (-1, 1):
            b = a + s * rng.uniform(0.28, 0.68)
            p2 = (p1[0] + rng.uniform(0.85, 1.38) * scale * cos(b),
                  p1[1] + rng.uniform(0.85, 1.38) * scale * sin(b),
                  p1[2] + rng.uniform(1.25, 1.95) * scale)
            scope.cylinder(p1, p2, 0.036 * scale, twig, 5, r2=0.015 * scale)
            for s2 in (-1, 1):
                c = b + s2 * rng.uniform(0.25, 0.55)
                p3 = (p2[0] + 0.58 * scale * cos(c), p2[1] + 0.58 * scale * sin(c),
                      p2[2] + 0.78 * scale)
                scope.cylinder(p2, p3, 0.014 * scale, twig, 4, r2=0.006 * scale)


def _spoked_wheel(scope, cx, r_outer, tire_mat, rim_mat, segs=14):
    """Open wire-spoked bicycle wheel contacting Z=0.0."""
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


def _bicycle(scope, frame_mat, mats, basket=True):
    for ux in (-0.49, 0.49):
        _spoked_wheel(scope, ux, 0.30, mats["tire"], mats["alloy"], segs=14)
    scope.beam((-0.49, 0.0, 0.30), (-0.06, 0.0, 0.67), 0.028, 0.032, frame_mat)
    scope.beam((-0.06, 0.0, 0.67), (0.41, 0.0, 0.37), 0.028, 0.032, frame_mat)
    scope.beam((-0.49, 0.0, 0.30), (0.02, 0.0, 0.33), 0.022, 0.024, frame_mat)
    scope.beam((-0.06, 0.0, 0.73), (0.02, 0.0, 0.33), 0.024, 0.026, frame_mat)
    scope.beam((0.49, 0.0, 0.30), (0.44, 0.0, 0.92), 0.024, 0.024, mats["alloy"])
    scope.box((0.43, 0.0, 0.93), (0.05, 0.46, 0.026), mats["dark_metal"])
    if basket:
        scope.box((0.50, 0.0, 0.74), (0.18, 0.24, 0.15), mats["dark_metal"])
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


def _pedestrian(scope, top_mat, bottom_mat, mats, hat_mat=None):
    for sv in (-0.09, 0.09):
        scope.box((0.02, sv, 0.035), (0.24, 0.10, 0.07), mats["tire"])
        scope.cylinder((0.0, sv, 0.07), (0.0, sv, 0.80), 0.065, bottom_mat, 8)
    scope.box((0.0, 0.0, 1.12), (0.25, 0.40, 0.64), top_mat)
    for sv in (-0.23, 0.23):
        scope.cylinder((0.0, sv, 1.35), (0.03, sv * 1.04, 0.86), 0.048, top_mat, 7)
    scope.cylinder((0.0, 0.0, 1.46), (0.0, 0.0, 1.64), 0.092, mats["skin"], 10)
    if hat_mat is not None:
        scope.cylinder((0.0, 0.0, 1.62), (0.0, 0.0, 1.65), 0.17, hat_mat, 12)
        scope.cylinder((0.0, 0.0, 1.64), (0.0, 0.0, 1.72), 0.10, hat_mat, 10)
    else:
        scope.cylinder((-0.01, 0.0, 1.55), (-0.01, 0.0, 1.68), 0.10, mats["cabin_dark"], 10)


def build_corridor(ir, root):
    rng = Random(30616)

    def mat(name, color, kind="plain", rough=.66, metal=0., emit=0.):
        return ir.mat("WL_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#52483d", "plain", .90),
        "twig": mat("Twig", "#645a4d", "plain", .86),
        "sum_a": mat("SumLeafA", "#2a4e26", "leaf", .70),
        "sum_b": mat("SumLeafB", "#3c6830", "leaf", .69),
        "sum_c": mat("SumLeafC", "#4e7c38", "leaf", .71),
        "sum_d": mat("SumLeafD", "#608c42", "leaf", .72),
        "pine_a": mat("PineA", "#1c3422", "leaf", .74),
        "pine_b": mat("PineB", "#26442c", "leaf", .73),
        "pine_c": mat("PineC", "#162a1b", "leaf", .76),
        "bike_yellow": mat("BikeYellow", "#dfb024", "paint", .34, .15),
        "bike_blue": mat("BikeBlue", "#2268b0", "paint", .35, .15),
        "bike_red": mat("BikeRed", "#b8322b", "paint", .35, .15),
        "car_white": mat("CarWhite", "#e3e1da", "paint", .30, .14),
        "car_silver": mat("CarSilver", "#afb4ba", "paint", .29, .38),
        "car_black": mat("CarBlack", "#262a30", "paint", .28, .28),
        "car_red": mat("CarRed", "#a4382e", "paint", .30, .20),
        "car_blue": mat("CarBlue", "#345982", "paint", .31, .24),
        "car_glass": mat("CarGlass", "#263842", "glass", .09, .08),
        "cabin_dark": mat("CabinDark", "#21252a", "plain", .78),
        "dark_metal": mat("DarkMetal", "#30353b", "metal", .44, .48),
        "alloy": mat("Alloy", "#a4a9ae", "metal", .33, .64),
        "tire": mat("Tire", "#222427", "plain", .82),
        "headlight": mat("Headlight", "#ece8dc", "plain", .28, emit=.32),
        "taillight": mat("Taillight", "#be2420", "paint", .25, .10, emit=.32),
        "shirt_coral": mat("ShirtCoral", "#cf7268", "plain", .72),
        "cream_coat": mat("CreamCoat", "#ddd8cc", "plain", .72),
        "shirt_teal": mat("ShirtTeal", "#3c7c86", "plain", .72),
        "skin": mat("Skin", "#c9a387", "plain", .68),
    }
    summer_leaves = (mats["sum_a"], mats["sum_b"], mats["sum_c"], mats["sum_d"])
    pine_leaves = (mats["pine_a"], mats["pine_b"], mats["pine_c"])

    # =========================================================================
    # 1. ZONE 1 — BAGOU ROAD & BHG MALL PLAZA (WL_01 summer)
    # =========================================================================
    wl1 = root.child((0.0, 0.0, 0.0), radians(-2.43))

    # Top-left overhanging summer sophora tree at (u=+1.8, v=+8.6) + north curb tree row!
    _summer_sophora(wl1.child((1.8, 8.6, 0.15)), rng, mats["bark"], mats["twig"],
                    summer_leaves, scale=1.18, overhang_se=True)
    for idx, tu in enumerate((21.5, 29.8, 38.5, 48.0, 59.5, 74.0, 90.0, 108.0, 126.0)):
        _summer_sophora(wl1.child((tu, 7.9, 0.15)), rng, mats["bark"], mats["twig"],
                        summer_leaves, scale=rng.uniform(0.90, 1.12))
    # Distant south-curb, east-plaza & far-east intersection trees closing Bagou Rd horizon!
    for tu, tv, tsc in ((52.5, -18.5, 1.08), (58.5, -24.5, 1.15), (64.5, -31.0, 1.05),
                        (44.5, -33.0, 1.02), (62.0, -8.5, 0.96), (78.0, -8.5, 1.04),
                        (96.0, -8.5, 1.02), (114.0, -8.4, 1.06), (132.0, -8.2, 1.10),
                        (148.0, -3.5, 1.18), (150.0, 3.8, 1.16)):
        _summer_sophora(wl1.child((tu, tv, 0.16)), rng, mats["bark"], mats["twig"],
                        summer_leaves, scale=tsc)

    # 48 parked bicycles, yellow shared bikes & e-bikes racked inside the white arched bike fence!
    bike_palette = (mats["cabin_dark"], mats["bike_yellow"], mats["bike_blue"],
                    mats["alloy"], mats["bike_red"])
    for k in range(48):
        bu = -28.0 + k * 1.18
        if abs(bu - 5.5) < 1.3 or abs(bu - 31.5) < 1.3:
            continue
        bv = -8.45 + rng.uniform(-0.32, 0.22)
        byaw = pi * 0.5 + rng.uniform(-0.28, 0.28)
        if k % 6 == 1:
            _ebike(wl1.child((bu, bv - 0.15, 0.15), byaw),
                   mats["bike_red"] if k % 2 else mats["cabin_dark"], mats)
        else:
            _bicycle(wl1.child((bu, bv, 0.15), byaw), bike_palette[k % 5], mats)

    # Yellow shared bike parked on the street side beside the blue-red banner (WL_01_axis right!)
    _bicycle(wl1.child((19.3, -6.85, 0.0), 0.12), mats["bike_yellow"], mats)
    # Shared bikes parked under north curb trees (WL_01_axis left midground)
    for k in range(6):
        _bicycle(wl1.child((22.2 + k * 1.15, 7.45, 0.15), 1.35), mats["bike_blue"], mats)

    # Cyclist in sun-hat & coral shirt riding yellow shared bike on south bike lane (WL_01_facade right!)
    cyc = wl1.child((-9.2, -5.65, 0.0), 0.08)
    _bicycle(cyc, mats["bike_yellow"], mats)
    cyc.box((-0.08, 0.0, 1.05), (0.28, 0.38, 0.54), mats["shirt_coral"])
    for sv in (-0.11, 0.11):
        cyc.cylinder((0.02, sv, 0.38), (-0.04, sv, 0.78), 0.06, mats["cabin_dark"], 7)
    cyc.cylinder((-0.05, 0.0, 1.34), (-0.05, 0.0, 1.50), 0.088, mats["skin"], 9)
    cyc.cylinder((-0.05, 0.0, 1.49), (-0.05, 0.0, 1.52), 0.18, mats["car_white"], 12)

    # Bagou Rd traffic & bus-depot foreground black sedan (WL_01_axis left!)
    _car(wl1.child((13.4, 9.8, 0.15), 0.32), mats["car_black"], mats)
    _car(wl1.child((31.5, -1.75, 0.0), 0.0), mats["car_white"], mats)
    _car(wl1.child((43.5, 1.85, 0.0), pi), mats["car_silver"], mats)
    _car(wl1.child((68.0, -1.80, 0.0), 0.0), mats["car_black"], mats)

    # Parked surface-lot cars on far east edge of BHG Mall plaza (WL_01_facade far left & WL_01_axis right!)
    for idx, (px, py) in enumerate(((35.0, -39.5), (38.2, -39.5), (41.4, -39.5),
                                    (44.6, -39.5), (47.8, -39.5), (51.0, -31.5))):
        cmat = (mats["car_white"], mats["car_red"], mats["car_silver"],
                mats["car_black"], mats["car_blue"], mats["car_white"])[idx]
        _car(root.child((px, py, 0.16), pi * 0.5), cmat, mats, suv=(idx % 2 == 1))

    # 10 summer pedestrians strolling across BHG Mall open granite plaza (Z = +0.16m)
    plaza_peds = (
        (16.5, -24.0, -0.35, mats["car_white"], mats["cabin_dark"]),
        (2.5, -36.5, 1.65, mats["cabin_dark"], mats["cabin_dark"]),
        (-11.2, -34.0, -1.45, mats["shirt_coral"], mats["cabin_dark"]),
        (-12.1, -34.4, -1.50, mats["car_white"], mats["car_blue"]),
        (-21.5, -42.0, 1.55, mats["shirt_teal"], mats["cabin_dark"]),
        (-34.0, -41.5, 0.25, mats["car_white"], mats["cabin_dark"]),
        (-36.2, -42.2, 0.10, mats["cabin_dark"], mats["cabin_dark"]),
        (-43.5, -39.8, -1.20, mats["cream_coat"], mats["cabin_dark"]),
        (14.5, -8.2, 3.05, mats["car_white"], mats["cabin_dark"]),
        (25.0, -28.0, 2.20, mats["shirt_teal"], mats["cream_coat"]),
    )
    for px, py, pyaw, tmat, bmat in plaza_peds:
        _pedestrian(root.child((px, py, 0.16), pyaw), tmat, bmat, mats)

    # =========================================================================
    # 2. ZONE 2 — WANLIU MIDDLE ROAD (WL_02 winter)
    # =========================================================================
    wl2 = root.child((111.7, -358.5, 0.0), radians(-7.43))

    # Dense dark-green evergreen pine/cypress windbreak trees along East community edge (WL_02_facade!)
    for cy_y in (-20.0, -14.5, -9.0, -3.5, 2.0, 6.8, 25.5, 31.5, 37.5, 43.5, 50.0, 57.0, 64.0):
        _evergreen_cypress(wl2.child((16.1 + rng.uniform(-0.4, 0.5), cy_y, 0.15)),
                           rng, mats["bark"], pine_leaves,
                           height=rng.uniform(7.4, 10.6), radius=rng.uniform(1.45, 1.95))

    # Bare winter deciduous street trees along West (-11.3) & East (+12.4) sidewalks (WL_02_axis!)
    for wy in (21.5, 34.0, 48.0, 63.0, 79.0, 96.0, 114.0):
        _winter_street_tree(wl2.child((-11.35, wy, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(0.92, 1.15))
    for ey in (-3.0, 23.5, 38.5, 53.5, 69.5, 86.0, 104.0, 122.0):
        _winter_street_tree(wl2.child((12.45, ey, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(0.92, 1.15))

    # Dark scooter parked near the festive red spheres (+12.0, +8.3, WL_02_facade center!)
    _ebike(wl2.child((11.95, 8.2, 0.15), -1.35), mats["cabin_dark"], mats)

    # Winter pedestrian in cream puffer jacket walking by East community gatehouse (WL_02_axis right!)
    _pedestrian(wl2.child((12.75, 15.8, 0.15), -1.55), mats["cream_coat"], mats["cream_coat"], mats)

    # Distant northbound & southbound winter traffic on Wanliu Middle Rd
    _car(wl2.child((4.6, 74.0, 0.0), pi * 0.5), mats["car_white"], mats)
    _car(wl2.child((-2.2, 98.0, 0.0), -pi * 0.5), mats["car_black"], mats)
    _car(wl2.child((4.7, 118.0, 0.0), pi * 0.5), mats["car_silver"], mats)
