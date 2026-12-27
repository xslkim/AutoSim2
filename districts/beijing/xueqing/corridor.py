"""Xueqing Road (A07) spring willow/ash trees, traffic queues & Shengxi 8 forecourt parking.

Implements both seasonal/spatial layers from streetview evidence:
  1. Xueqing Rd (`QH_01_axis`, April spring):
     - Continuous right divider row of slender April spring ash/willow trees (`x = +8.0`, 8.6m pitch,
       including an overhanging foreground-right branch canopy at (+7.8, +2.8) framing the top-right
       of `Main`!), plus spring tree rows along the mall west setback (`x = +18.8`) and west verge (`x = -14.8`).
     - Dense southbound car queue left of the white arched median fence (`yaw = -pi/2`, facing -Y South):
       black MPV beside camera `(-5.3, +4.4)`, black sedan `(-8.6, +10.8)`, bright cobalt-blue hatchback
       `(-5.3, +14.6)`, white SUV `(-5.3, +24.8)`, dark SUV `(-8.6, +22.5)`, plus 8 queued vehicles north.
     - Northbound traffic (`yaw = +pi/2`, facing +Y North): crimson-red sedan at `(+1.48, +33.5)` and
       yellow/navy Beijing taxi at `(-1.75, +52.0)`, plus bus-stop commuters & bike-lane riders.
  2. Shibanfang South Rd & Shengxi 8 South Forecourt (`QH_01_facade`, Jan winter):
     - Westbound vehicles (`yaw = pi`, facing -X West) right behind the `y = -47.6` white arched fence:
       navy-top / golden-yellow Beijing taxi, dark navy boxy minivan, white compact car, and dark sedan edge.
     - 24 parked sedans/SUVs and 42 neatly aligned parked e-bikes/motorbikes across the Shengxi 8 south
       forecourt (`x in [+38.0, +160.0], y in [-36.2, -23.5]`), plus slender bare winter deciduous curb
       trees matching `QH_01_facade` without occluding the LED screen or rooftop `圣熙8号购物中心` letters.
"""
from math import cos, pi, sin, tau
from random import Random

FORECOURT_Z = 0.16


def _leaf_spray(scope, centre, radius, az, rng, twig_mat, leaf_mats, count=12):
    """Organic open fan of shoots & folded pentagonal April spring leaf blades (zero boxy cubes!)."""
    cx, cy, cz = centre
    verts, faces, tones = [], [], []
    phase = rng.random() * tau
    for i in range(count):
        a = phase + i * 2.399 + rng.uniform(-0.32, 0.32)
        u, v = cos(a), sin(a)
        reach = radius * rng.uniform(0.48, 1.04)
        dx = reach * u + 0.14 * radius * cos(az)
        dy = reach * v + 0.14 * radius * sin(az)
        dz = radius * ((i % 4) * 0.24 + rng.uniform(-0.44, -0.08))
        k = len(verts)
        verts.extend(((cx - 0.008 * v, cy + 0.008 * u, cz),
                      (cx + 0.008 * v, cy - 0.008 * u, cz),
                      (cx, cy, cz - 0.008),
                      (cx, cy, cz + 0.008),
                      (cx + dx, cy + dy, cz + dz)))
        faces.extend(((k, k + 1, k + 4), (k + 2, k + 3, k + 4)))
        tones.extend((twig_mat, twig_mat))
        for j in range(5):
            t = (j + rng.uniform(0.18, 0.96)) / 5
            px, py, pz = cx + dx * t, cy + dy * t, cz + dz * t
            b = a + (-1 if j % 2 else 1) * rng.uniform(0.38, 1.42)
            span = radius * rng.uniform(0.26, 0.45)
            slope = rng.uniform(-0.72, 0.68)
            tilt = rng.uniform(-0.66, 0.66)
            ex, ey = span * cos(b), span * sin(b)
            wx, wy = -0.30 * span * sin(b), 0.30 * span * cos(b)
            kb = len(verts)
            for f, w, sag in ((0.0, 0.0, 0.0), (0.36, -0.88, 0.06), (0.54, 0.90, 0.08),
                              (0.76, -0.54, 0.09), (1.0, 0.05, -0.14)):
                verts.append((px + ex * f + wx * w, py + ey * f + wy * w,
                              pz + span * (slope * f + tilt * w * 0.30 + sag)))
            faces.extend(((kb, kb + 1, kb + 2), (kb + 1, kb + 3, kb + 2), (kb + 2, kb + 3, kb + 4)))
            lm = leaf_mats[(i + j) % len(leaf_mats)]
            lm2 = leaf_mats[(i + j + 1) % len(leaf_mats)]
            tones.extend((lm, lm, lm2))
    scope.mesh(verts, faces, tones, smooth=False)


def _spring_ash_willow(scope, rng, bark, twig, leaf_mats, scale=1.0, overhang_west=False):
    """Slender April spring Beijing ash/willow street tree (`QH_01_axis` fresh yellow-green crown)."""
    az = rng.random() * tau
    lean_x = (-0.28 if overhang_west else 0.0) + rng.uniform(-0.14, 0.14)
    lean_y = rng.uniform(-0.12, 0.12)
    h_fork = rng.uniform(2.65, 3.15) * scale
    crotch = (lean_x, lean_y, h_fork)
    scope.cylinder((0.0, 0.0, 0.0), (lean_x * 0.45, lean_y * 0.45, 1.28 * scale),
                   0.155 * scale, bark, 9, r2=0.128 * scale)
    scope.cylinder((lean_x * 0.45, lean_y * 0.45, 1.28 * scale), crotch,
                   0.128 * scale, bark, 8, r2=0.104 * scale)

    n_limbs = 6
    for i in range(n_limbs):
        a = az + i * tau / n_limbs + rng.uniform(-0.22, 0.22)
        joint = (crotch[0] + 0.07 * cos(a), crotch[1] + 0.07 * sin(a),
                 h_fork + (i % 3) * 0.32 * scale)
        if i % 3 > 0:
            scope.cylinder(crotch, joint, 0.100 * scale, bark, 7, r2=0.084 * scale)
        r1 = rng.uniform(1.15, 1.80) * scale
        z1 = joint[2] + rng.uniform(1.55, 2.35) * scale
        bx_bias = -0.55 * scale if (overhang_west and cos(a) < -0.1) else 0.0
        p1 = (joint[0] + r1 * cos(a) + bx_bias, joint[1] + r1 * sin(a), z1)
        scope.cylinder(joint, p1, 0.074 * scale, bark, 6, r2=0.038 * scale)
        _leaf_spray(scope, p1, rng.uniform(0.78, 1.05) * scale, a, rng, twig, leaf_mats, count=12)
        for s in (-1, 1):
            b = a + s * rng.uniform(0.30, 0.70)
            r2 = rng.uniform(0.88, 1.42) * scale
            p2 = (p1[0] + r2 * cos(b) + 0.5 * bx_bias, p1[1] + r2 * sin(b),
                  z1 + rng.uniform(1.15, 1.88) * scale)
            scope.cylinder(p1, p2, 0.035 * scale, twig, 5, r2=0.013 * scale)
            _leaf_spray(scope, p2, rng.uniform(0.82, 1.10) * scale, b, rng, twig, leaf_mats, count=14)
    # Central upper crown fill sprays for natural April spring willow/ash volume
    for kz in (0, 1):
        _leaf_spray(scope, (lean_x, lean_y, h_fork + (2.35 + 1.15 * kz) * scale),
                    1.05 * scale, az + kz * 1.7, rng, twig, leaf_mats, count=13)

    if overhang_west:
        # Signature foreground-right overhanging April willow/ash bough framing top-right of QH_01_axis!
        for oy, oz, reach in ((-0.45, 5.15, 3.65), (0.55, 5.75, 4.10), (-1.10, 5.95, 3.30)):
            mid = (-reach * 0.52, oy * 0.6, oz)
            tip = (-reach, oy, oz - 0.32)
            scope.cylinder((crotch[0], crotch[1], h_fork + 0.45), mid, 0.062, bark, 6, r2=0.032)
            scope.cylinder(mid, tip, 0.032, twig, 5, r2=0.012)
            _leaf_spray(scope, mid, 0.96, pi, rng, twig, leaf_mats, count=12)
            _leaf_spray(scope, tip, 1.08, pi, rng, twig, leaf_mats, count=14)


def _bare_winter_tree(scope, rng, bark, twig, scale=1.0):
    """Slender multi-order bare winter deciduous street tree on Shibanfang South Rd (`QH_01_facade`!)."""
    lx = rng.uniform(-0.14, 0.14)
    ly = rng.uniform(-0.12, 0.12)
    h_fork = rng.uniform(2.55, 2.95) * scale
    crotch = (lx, ly, h_fork)
    scope.cylinder((0.0, 0.0, 0.0), (lx * 0.45, ly * 0.45, 1.25 * scale),
                   0.145 * scale, bark, 9, r2=0.120 * scale)
    scope.cylinder((lx * 0.45, ly * 0.45, 1.25 * scale), crotch,
                   0.120 * scale, bark, 8, r2=0.098 * scale)
    base_a = rng.random() * tau
    for i in range(6):
        a = base_a + i * tau / 6 + rng.uniform(-0.20, 0.20)
        r1 = rng.uniform(1.05, 1.55) * scale
        z1 = h_fork + rng.uniform(1.65, 2.35) * scale
        p1 = (crotch[0] + r1 * cos(a), crotch[1] + r1 * sin(a), z1)
        scope.cylinder(crotch, p1, 0.068 * scale, bark, 6, r2=0.036 * scale)
        for s1 in (-1, 1):
            b = a + s1 * rng.uniform(0.28, 0.62)
            r2 = rng.uniform(0.85, 1.35) * scale
            p2 = (p1[0] + r2 * cos(b), p1[1] + r2 * sin(b), z1 + rng.uniform(1.30, 1.95) * scale)
            scope.cylinder(p1, p2, 0.034 * scale, twig, 5, r2=0.015 * scale)
            for s2 in (-1, 1):
                c = b + s2 * rng.uniform(0.24, 0.54)
                r3 = rng.uniform(0.62, 0.98) * scale
                p3 = (p2[0] + r3 * cos(c), p2[1] + r3 * sin(c), p2[2] + rng.uniform(0.85, 1.35) * scale)
                scope.cylinder(p2, p3, 0.014 * scale, twig, 4, r2=0.005 * scale)


def _sedan_greenhouse(scope, len_b, len_t, wid_b, wid_t, z0, z1, roof_mat, glass_mat, inner_mat):
    hb, ht = len_b * 0.5, len_t * 0.5
    wb, wt = wid_b * 0.5, wid_t * 0.5
    ib, it, iwb, iwt = hb - 0.14, ht - 0.12, wb - 0.12, wt - 0.12
    iv = ((-ib, -iwb, z0), (ib, -iwb, z0), (ib, iwb, z0), (-ib, iwb, z0),
          (-it, -iwt, z1 - 0.05), (it, -iwt, z1 - 0.05), (it, iwt, z1 - 0.05), (-it, iwt, z1 - 0.05))
    scope.mesh(iv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)), inner_mat)
    gv = ((-hb, -wb, z0), (hb, -wb, z0), (hb, wb, z0), (-hb, wb, z0),
          (-ht, -wt, z1), (ht, -wt, z1), (ht, wt, z1), (-ht, wt, z1))
    scope.mesh(gv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), glass_mat)
    scope.box((-0.03, 0.0, z1 + 0.025), (len_t + 0.04, wid_t + 0.04, 0.052), roof_mat)
    for sv in (-1, 1):
        scope.beam((hb, sv * wb, z0), (ht, sv * wt, z1), 0.070, 0.068, roof_mat)
        scope.beam((-hb, sv * wb, z0), (-ht, sv * wt, z1), 0.080, 0.068, roof_mat)
        scope.beam((-0.05, sv * (wb - 0.02), z0), (-0.05, sv * (wt - 0.01), z1), 0.072, 0.044, roof_mat)


def _car(scope, body_mat, mats, kind="sedan", upper_mat=None):
    """Grounded passenger vehicle (+X_local = front hood/headlights, -X_local = rear trunk/taillights).

    Supports:
      kind="sedan": standard 3-box sedan (or two-tone Beijing taxi when upper_mat is set!)
      kind="hatch": compact hatchback (cobalt-blue car in QH_01_axis!)
      kind="suv":   crossover SUV
      kind="mpv":   longer MPV / boxy dark-navy microvan (`QH_01_axis` left & `QH_01_facade` right!)
    """
    top_mat = upper_mat if upper_mat is not None else body_mat
    if kind == "mpv":
        L, W, bh, z0, z1 = 4.38, 1.76, 0.62, 0.88, 1.74
        lb, lt = 3.12, 2.68
    elif kind == "suv":
        L, W, bh, z0, z1 = 4.62, 1.84, 0.56, 0.84, 1.58
        lb, lt = 2.86, 2.06
    elif kind == "hatch":
        L, W, bh, z0, z1 = 4.18, 1.76, 0.48, 0.76, 1.42
        lb, lt = 2.46, 1.76
    else:
        L, W, bh, z0, z1 = 4.58, 1.79, 0.48, 0.75, 1.40
        lb, lt = 2.50, 1.56

    scope.box((0.0, 0.0, 0.22), (L - 0.20, W - 0.14, 0.12), mats["dark_metal"])
    scope.box((0.0, 0.0, 0.28 + 0.5 * bh), (L, W, bh), body_mat)
    if upper_mat is not None:
        # Beijing two-tone taxi: dark navy-purple upper shoulder beltline & hood/trunk top!
        scope.box((0.0, 0.0, 0.28 + bh - 0.06), (L + 0.01, W + 0.01, 0.14), upper_mat)
    elif kind == "sedan":
        scope.box((1.48, 0.0, 0.77), (1.36, W - 0.20, 0.06), body_mat)
        scope.box((-1.68, 0.0, 0.78), (0.96, W - 0.22, 0.07), body_mat)

    _sedan_greenhouse(scope, lb, lt, W - 0.18, W - 0.34, z0, z1,
                      top_mat, mats["car_glass"], mats["cabin_dark"])

    if kind == "mpv":
        for sv in (-0.5 * W + 0.12, 0.5 * W - 0.12):
            scope.box((-0.15, sv, z1 + 0.065), (2.35, 0.04, 0.04), mats["alloy"])

    for sv in (-0.5 * W - 0.05, 0.5 * W + 0.05):
        scope.box((0.76, sv, z0 + 0.09), (0.15, 0.13, 0.09), top_mat)

    # Front grille, headlights, taillights & license plates
    scope.box((0.5 * L - 0.01, 0.0, 0.50), (0.04, 0.84, 0.20), mats["dark_metal"])
    scope.box((0.5 * L + 0.005, 0.0, 0.54), (0.02, 0.80, 0.03), mats["alloy"])
    plate_mat = mats["ev_plate"] if upper_mat is not None else mats["blue_plate"]
    scope.box((0.5 * L + 0.005, 0.0, 0.35), (0.02, 0.42, 0.12), plate_mat)
    scope.box((-0.5 * L - 0.005, 0.0, 0.53), (0.02, 0.42, 0.12), plate_mat)
    for sv in (-0.62, 0.62):
        scope.box((0.5 * L - 0.02, sv, 0.58), (0.08, 0.34, 0.14), mats["headlight"])
        scope.box((-0.5 * L + 0.02, sv, 0.64), (0.08, 0.38, 0.15), mats["taillight"])

    rw = 0.34 if kind in ("suv", "mpv") else 0.32
    wb_x = 1.32 if kind in ("hatch", "mpv") else 1.38
    for ux in (-wb_x, wb_x):
        for sv in (-0.5 * W + 0.05, 0.5 * W - 0.05):
            scope.cylinder((ux, sv - 0.105, rw), (ux, sv + 0.105, rw), rw, mats["tire"], 18)
            scope.cylinder((ux, sv - 0.112, rw), (ux, sv + 0.112, rw), rw * 0.62, mats["alloy"], 14)


def _parked_ebike(scope, body_mat, mats, box_mat=None, apron_mat=None):
    """Grounded Beijing commuter/delivery e-bike (`QH_01_facade` forecourt row!)."""
    for ux in (-0.52, 0.52):
        scope.cylinder((ux, -0.05, 0.22), (ux, 0.05, 0.22), 0.22, mats["tire"], 12)
        scope.cylinder((ux, -0.056, 0.22), (ux, 0.056, 0.22), 0.13, mats["alloy"], 10)
    scope.box((-0.04, 0.0, 0.42), (1.02, 0.36, 0.24), body_mat)
    scope.beam((0.35, 0.0, 0.28), (0.26, 0.0, 0.92), 0.14, 0.16, body_mat)
    scope.box((0.25, 0.0, 0.95), (0.09, 0.54, 0.05), mats["dark_metal"])
    scope.box((-0.18, 0.0, 0.60), (0.48, 0.26, 0.09), mats["cabin_dark"])
    if apron_mat is not None:
        # Winter quilted wind-apron (`挡风被`) common in Jan 2023 QH_01_facade!
        scope.box((0.12, 0.0, 0.68), (0.44, 0.44, 0.44), apron_mat)
    if box_mat is not None:
        scope.box((-0.52, 0.0, 0.78), (0.36, 0.38, 0.30), box_mat)


def _spoked_cyclist(scope, coat_mat, bike_mat, mats):
    """Open wire-spoked bicycle rider on Xueqing Rd east bike lane (`QH_01_axis`!)."""
    r_w = 0.29
    for ux in (-0.48, 0.48):
        for i in range(12):
            a0 = i * tau / 12
            a1 = (i + 1) * tau / 12
            scope.beam((ux + (r_w - 0.016) * cos(a0), 0.0, r_w + (r_w - 0.016) * sin(a0)),
                       (ux + (r_w - 0.016) * cos(a1), 0.0, r_w + (r_w - 0.016) * sin(a1)),
                       0.034, 0.032, mats["tire"])
        scope.cylinder((ux, -0.03, r_w), (ux, 0.03, r_w), 0.028, mats["alloy"], 8)
        for k in range(4):
            ak = k * tau / 4
            scope.beam((ux, 0.0, r_w),
                       (ux + (r_w - 0.03) * cos(ak), 0.0, r_w + (r_w - 0.03) * sin(ak)),
                       0.006, 0.006, mats["alloy"])
    scope.beam((-0.48, 0.0, r_w), (-0.06, 0.0, 0.66), 0.028, 0.030, bike_mat)
    scope.beam((-0.06, 0.0, 0.66), (0.40, 0.0, 0.36), 0.028, 0.030, bike_mat)
    scope.beam((0.48, 0.0, r_w), (0.42, 0.0, 0.94), 0.024, 0.024, mats["alloy"])
    scope.box((0.42, 0.0, 0.95), (0.05, 0.46, 0.026), mats["dark_metal"])
    for sv in (-0.11, 0.11):
        scope.cylinder((0.0, sv, 0.28), (-0.04, sv, 0.78), 0.062, mats["cabin_dark"], 7)
    scope.box((-0.06, 0.0, 1.04), (0.28, 0.40, 0.56), coat_mat)
    scope.cylinder((-0.02, 0.0, 1.38), (0.0, 0.0, 1.56), 0.092, mats["skin"], 10)
    scope.cylinder((-0.02, 0.0, 1.48), (0.0, 0.0, 1.60), 0.102, mats["cabin_dark"], 10)


def _pedestrian(scope, coat_mat, trouser_mat, mats):
    for sv in (-0.09, 0.09):
        scope.box((0.02, sv, 0.035), (0.24, 0.10, 0.07), mats["tire"])
        scope.cylinder((0.0, sv, 0.07), (0.0, sv, 0.80), 0.064, trouser_mat, 8)
    scope.box((0.0, 0.0, 1.11), (0.26, 0.42, 0.64), coat_mat)
    for sv in (-0.23, 0.23):
        scope.cylinder((0.0, sv, 1.35), (0.03, sv * 1.04, 0.86), 0.048, coat_mat, 7)
    scope.cylinder((0.0, 0.0, 1.45), (0.0, 0.0, 1.63), 0.090, mats["skin"], 10)
    scope.cylinder((-0.01, 0.0, 1.54), (-0.01, 0.0, 1.67), 0.100, mats["cabin_dark"], 10)


def build_corridor(ir, root):
    rng = Random(70107)

    def mat(name, color, kind="plain", rough=.68, metal=0., emit=0.):
        return ir.mat("XQ_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#52483c", "plain", .90),
        "twig": mat("Twig", "#665c4f", "plain", .86),
        "leaf_a": mat("LeafA", "#7fa33e", "leaf", .70),
        "leaf_b": mat("LeafB", "#94b54a", "leaf", .68),
        "leaf_c": mat("LeafC", "#658433", "leaf", .73),
        "car_black": mat("CarBlack", "#1c1f24", "paint", .20, .34),
        "car_white": mat("CarWhite", "#e6e4de", "paint", .28, .14),
        "car_silver": mat("CarSilver", "#a8adb4", "paint", .25, .44),
        "car_grey": mat("CarGrey", "#4e545c", "paint", .27, .36),
        "car_cobalt": mat("CarCobalt", "#284196", "paint", .22, .38),
        "car_crimson": mat("CarCrimson", "#982026", "paint", .23, .34),
        "car_navy": mat("CarNavy", "#1c263b", "paint", .24, .34),
        "taxi_gold": mat("TaxiGold", "#dca226", "paint", .26, .22),
        "taxi_top": mat("TaxiTop", "#2d2a42", "paint", .26, .28),
        "car_glass": mat("CarGlass", "#233540", "glass", .09, .08),
        "cabin_dark": mat("CabinDark", "#202429", "plain", .78),
        "dark_metal": mat("DarkMetal", "#2e3339", "metal", .44, .48),
        "alloy": mat("Alloy", "#aeb3b9", "metal", .30, .68),
        "tire": mat("Tire", "#222427", "plain", .82),
        "headlight": mat("Headlight", "#ece8dc", "plain", .28, emit=.34),
        "taillight": mat("Taillight", "#c62420", "paint", .24, .10, emit=.36),
        "blue_plate": mat("BluePlate", "#1e5194", "paint", .38, .10),
        "ev_plate": mat("EvPlate", "#4cb566", "paint", .36, .08),
        "coat_red": mat("CoatRed", "#9e3330", "plain", .74),
        "coat_blue": mat("CoatBlue", "#34547a", "plain", .74),
        "coat_beige": mat("CoatBeige", "#b5a68e", "plain", .76),
        "box_yellow": mat("BoxYellow", "#dba426", "paint", .36, .12),
        "box_blue": mat("BoxBlue", "#286eb8", "paint", .36, .12),
        "skin": mat("Skin", "#c9a387", "plain", .68),
    }
    spring_leaves = (mats["leaf_a"], mats["leaf_b"], mats["leaf_c"])

    # =========================================================================
    # 1. XUEQING ROAD APRIL SPRING TREE ROWS (`QH_01_axis`)
    # =========================================================================
    # 1A. Signature Right Green Divider Row (x = +8.00, 8.6m pitch from y = -31.6 to +235.0)
    # Index k = 4 -> y = +2.80m is the foreground-right hero tree overhanging top-right of QH_01_axis!
    for k in range(32):
        ty = -31.6 + k * 8.6
        is_overhang = (k == 4)
        tx = 7.82 if is_overhang else 8.00
        _spring_ash_willow(
            root.child((tx, ty, 0.15)), rng, mats["bark"], mats["twig"], spring_leaves,
            scale=1.10 if is_overhang else rng.uniform(0.94, 1.10),
            overhang_west=is_overhang,
        )

    # 1B. East Sidewalk / Mall Setback Spring Tree Row (x = +18.80, y = -26.0..+184.0)
    for k in range(21):
        ty = -26.0 + k * 10.5
        _spring_ash_willow(
            root.child((18.80, ty, 0.15)), rng, mats["bark"], mats["twig"], spring_leaves,
            scale=rng.uniform(1.02, 1.18),
        )

    # 1C. West Divider Verge Spring Tree Row (x = -14.75, y = -30.0..+182.0)
    for k in range(23):
        ty = -30.0 + k * 9.6
        _spring_ash_willow(
            root.child((-14.75, ty, 0.15)), rng, mats["bark"], mats["twig"], spring_leaves,
            scale=rng.uniform(0.96, 1.16),
        )

    # =========================================================================
    # 2. XUEQING ROAD TRAFFIC, BUS-STOP COMMUTERS & CYCLISTS (`QH_01_axis`)
    # Note: +X_local = front hood/headlights -> Southbound (-Y) = -pi/2, Northbound (+Y) = +pi/2!
    # =========================================================================
    southbound_queue = (
        (-5.25, 4.4, "car_black", "mpv", None),         # Black MPV right beside camera left!
        (-8.55, 10.8, "car_black", "sedan", None),      # Black sedan in middle southbound lane
        (-5.25, 14.6, "car_cobalt", "hatch", None),     # Signature bright cobalt-blue hatchback!
        (-8.55, 22.5, "car_grey", "suv", None),         # Dark crossover SUV
        (-5.25, 24.8, "car_white", "suv", None),        # White SUV queued behind blue hatchback
        (-11.85, 28.0, "car_black", "mpv", None),       # Outer lane dark van
        (-5.25, 34.6, "car_white", "sedan", None),
        (-8.55, 36.8, "car_silver", "sedan", None),
        (-5.25, 44.5, "car_grey", "suv", None),
        (-8.55, 48.2, "car_white", "sedan", None),
        (-5.25, 56.0, "car_white", "suv", None),
        (-8.55, 65.5, "car_black", "sedan", None),
        (-5.25, 76.0, "car_silver", "sedan", None),
        (-8.55, 86.0, "car_white", "sedan", None),
    )
    for cx, cy, bkey, ckind, ukey in southbound_queue:
        _car(root.child((cx, cy, 0.0), -pi * 0.5), mats[bkey], mats, kind=ckind,
             upper_mat=mats[ukey] if ukey else None)

    # Northbound traffic (`yaw = +pi * 0.5`, showing rear taillights to `Main` camera!)
    _car(root.child((1.45, 33.5, 0.0), pi * 0.5), mats["car_crimson"], mats, kind="sedan")
    _car(root.child((-1.78, 52.5, 0.0), pi * 0.5), mats["taxi_gold"], mats, kind="sedan",
         upper_mat=mats["taxi_top"])
    _car(root.child((1.42, 88.0, 0.0), pi * 0.5), mats["car_white"], mats, kind="suv")

    # Bus-stop waiting commuters & bike-lane riders (`QH_01_axis` right midground!)
    commuters = (
        (13.85, 19.6, "coat_red", "cabin_dark", pi),
        (14.05, 22.8, "coat_beige", "coat_blue", pi * 0.85),
        (13.88, 25.0, "cabin_dark", "cabin_dark", pi),
        (13.95, 33.6, "coat_blue", "cabin_dark", pi * 1.05),
        (14.80, 39.5, "coat_beige", "cabin_dark", pi * 0.5),
    )
    for px, py, ck, tk, pyaw in commuters:
        _pedestrian(root.child((px, py, 0.15), pyaw), mats[ck], mats[tk], mats)

    _spoked_cyclist(root.child((11.15, 26.5, 0.0), pi * 0.5), mats["coat_blue"], mats["car_cobalt"], mats)
    _spoked_cyclist(root.child((11.55, 44.0, 0.0), pi * 0.5), mats["coat_red"], mats["car_silver"], mats)

    # =========================================================================
    # 3. SHIBANFANG SOUTH ROAD & SHENGXI 8 FORECOURT (`QH_01_facade`)
    # =========================================================================
    # 3A. Foreground Westbound Traffic (`yaw = pi`, facing -X West) right behind `y = -47.6` fence!
    # Calibrated to wide `Facade` eye=(106.9, -50.6, 2.32), target=(104.5, -18.5, 5.2), hfov=132.0:
    _car(root.child((98.2, -43.8, 0.0), pi), mats["taxi_gold"], mats, kind="sedan",
         upper_mat=mats["taxi_top"])
    _car(root.child((112.9, -44.8, 0.0), pi), mats["car_navy"], mats, kind="mpv")
    _car(root.child((114.2, -42.1, 0.0), pi + 0.07), mats["car_white"], mats, kind="hatch")
    _car(root.child((119.6, -44.9, 0.0), pi), mats["car_grey"], mats, kind="sedan")
    # Lateral corridor traffic outside `Facade` frustum
    _car(root.child((64.0, -51.4, 0.0), 0.0), mats["car_silver"], mats, kind="sedan")
    _car(root.child((144.0, -44.6, 0.0), pi), mats["car_black"], mats, kind="sedan")

    # 3B. Slender Bare Winter Deciduous Curb Trees along North Curb (`y = -38.75`, Z_base = 0.16m)
    # Five bare winter trees (`61.5, 83.8, 95.2, 104.4, 167.5`) match wide `QH_01_facade` without hiding
    # the left LED screen (33.5..53.5) or rooftop `圣熙8号购物中心` letters!
    for tx_w, sc_w in ((61.5, 1.04), (83.8, 1.02), (95.2, 0.98), (104.4, 1.04), (167.5, 1.02)):
        _bare_winter_tree(root.child((tx_w, -38.75, 0.16)), rng, mats["bark"], mats["twig"], scale=sc_w)

    # 3C. 48+ Neatly Aligned Parked E-Bikes/Motorbikes across Shengxi 8 Forecourt (`y = -35.8`)
    ebike_bodies = ("car_black", "car_navy", "car_white", "car_crimson", "car_grey")
    apron_choices = (None, "coat_blue", "cabin_dark", "coat_red", None)
    box_choices = (None, "box_yellow", None, "box_blue", "car_black", None)
    ebike_xs = (
        [44.0 + i * 1.55 for i in range(18)]
        + [84.0 + i * 1.05 for i in range(32)]
        + [132.0 + i * 1.55 for i in range(16)]
    )
    for idx, ex in enumerate(ebike_xs):
        b_mat = mats[ebike_bodies[idx % len(ebike_bodies)]]
        ap_key = apron_choices[(idx * 3) % len(apron_choices)]
        bx_key = box_choices[(idx * 5) % len(box_choices)]
        ey = -35.8 + rng.uniform(-0.22, 0.22)
        eyaw = (pi * 0.5 if idx % 3 != 0 else -pi * 0.5) + rng.uniform(-0.10, 0.10)
        _parked_ebike(
            root.child((ex, ey, FORECOURT_Z), eyaw), b_mat, mats,
            box_mat=mats[bx_key] if bx_key else None,
            apron_mat=mats[ap_key] if ap_key else None,
        )

    # 3D. 24 Parked Sedans & SUVs across Shengxi 8 South Forecourt (`x in [38..160], y in [-31.0..-24.5]`)
    park_colors = ("car_white", "car_black", "car_silver", "car_grey", "car_white", "car_navy")
    park_kinds = ("suv", "sedan", "sedan", "suv", "hatch", "sedan")
    for idx in range(24):
        px = 39.0 + idx * 5.20 + rng.uniform(-0.25, 0.25)
        # Leave central mall ceremonial entrance walkway at x in [100.5, 114.5] open!
        if 100.5 < px < 114.5:
            continue
        py = -30.2 if idx % 2 == 0 else -25.4
        pyaw = (-pi * 0.5 if idx % 2 == 0 else pi * 0.5) + rng.uniform(-0.04, 0.04)
        _car(
            root.child((px, py, FORECOURT_Z), pyaw),
            mats[park_colors[idx % len(park_colors)]],
            mats,
            kind=park_kinds[idx % len(park_kinds)],
        )
