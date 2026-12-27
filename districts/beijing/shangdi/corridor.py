"""Shangdi Metro Exit A (A08) dense non-motorized scooter/bike hub, commuters, winter trees & traffic.

Implements the A08 corridor & sightline signature:
  - "非机动车沿站口路缘密集停放，远处斜拉桥塔高出树冠"
  - 56+ densely parked electric scooters, mopeds (with winter quilted wind-muffs `挡风被` and rear boxes),
    and wire-spoked shared/commuter bicycles aligned along the diagonal curbside stalls in front of and
    north of Shangdi Metro Station Exit A, plus the lone moped by the white CCTV pole at (+7.02, +0.28).
  - Calibrated bare winter deciduous trees: hero arching tree between Exit A and the station step-up fin
    at (+9.85, +7.35), west-curb winter trees with Beijing yellow-black trunk warning rings (`SD_04_axis`
    left!), and north-east corridor winter trees kept strictly Z <= 10.6m so the 43.5m silver telecom
    mast and 56.0m white Jingxin cable-stayed bridge pylon tower high above the winter tree crowns!
"""
from math import cos, pi, sin, tau
from random import Random


def _bare_winter_tree(scope, rng, bark, twig, scale=1.0, trunk_rings=None, lean_bias=(0.0, 0.0)):
    """Multi-order bare winter Beijing deciduous street tree (国槐/白蜡) with airy 4th-order twigs."""
    lx = lean_bias[0] + rng.uniform(-0.16, 0.16)
    ly = lean_bias[1] + rng.uniform(-0.16, 0.16)
    h_fork = rng.uniform(2.65, 3.15) * scale
    crotch = (lx, ly, h_fork)

    if trunk_rings is not None:
        yellow_mat, dark_mat = trunk_rings
        scope.cylinder((0.0, 0.0, 0.0), (lx * 0.28, ly * 0.28, 0.88),
                       0.20 * scale, bark, 9, r2=0.185 * scale)
        # Beijing municipal yellow-black-yellow reflective trunk warning bands (`SD_04_axis` left!)
        scope.cylinder((lx * 0.28, ly * 0.28, 0.88), (lx * 0.33, ly * 0.33, 1.04),
                       0.187 * scale, yellow_mat, 9, r2=0.183 * scale)
        scope.cylinder((lx * 0.33, ly * 0.33, 1.04), (lx * 0.38, ly * 0.38, 1.20),
                       0.183 * scale, dark_mat, 9, r2=0.179 * scale)
        scope.cylinder((lx * 0.38, ly * 0.38, 1.20), (lx * 0.43, ly * 0.43, 1.36),
                       0.179 * scale, yellow_mat, 9, r2=0.175 * scale)
        scope.cylinder((lx * 0.43, ly * 0.43, 1.36), crotch,
                       0.175 * scale, bark, 9, r2=0.148 * scale)
    else:
        mid = (lx * 0.45, ly * 0.45, 1.30 * scale)
        scope.cylinder((0.0, 0.0, 0.0), mid, 0.205 * scale, bark, 10, r2=0.178 * scale)
        scope.cylinder(mid, crotch, 0.178 * scale, bark, 9, r2=0.148 * scale)

    n_leaders = 7
    base_a = rng.random() * tau
    for i in range(n_leaders):
        a = base_a + i * tau / n_leaders + rng.uniform(-0.22, 0.22)
        joint = (crotch[0] + 0.07 * cos(a), crotch[1] + 0.07 * sin(a),
                 h_fork + (i % 3) * 0.34 * scale)
        if i % 3 > 0:
            scope.cylinder(crotch, joint, 0.132 * scale, bark, 8, r2=0.108 * scale)
        r1 = rng.uniform(1.40, 2.25) * scale
        z1 = joint[2] + rng.uniform(1.85, 2.70) * scale
        p1 = (joint[0] + r1 * cos(a) + lean_bias[0] * 0.55,
              joint[1] + r1 * sin(a) + lean_bias[1] * 0.55, z1)
        scope.cylinder(joint, p1, 0.095 * scale, bark, 7, r2=0.056 * scale)
        for s1 in (-1, 1):
            b = a + s1 * rng.uniform(0.28, 0.66)
            r2 = rng.uniform(1.10, 1.80) * scale
            p2 = (p1[0] + r2 * cos(b) + lean_bias[0] * 0.25,
                  p1[1] + r2 * sin(b) + lean_bias[1] * 0.25,
                  z1 + rng.uniform(1.40, 2.10) * scale)
            scope.cylinder(p1, p2, 0.052 * scale, twig, 6, r2=0.026 * scale)
            for s2 in (-1, 0, 1):
                c = b + s2 * rng.uniform(0.25, 0.56) + rng.uniform(-0.10, 0.10)
                r3 = rng.uniform(0.80, 1.38) * scale
                p3 = (p2[0] + r3 * cos(c), p2[1] + r3 * sin(c),
                      p2[2] + rng.uniform(0.90, 1.50) * scale)
                scope.cylinder(p2, p3, 0.024 * scale, twig, 5, r2=0.010 * scale)
                for s3 in (-1, 1):
                    d_ang = c + s3 * rng.uniform(0.24, 0.52)
                    p4 = (p3[0] + 0.62 * scale * cos(d_ang),
                          p3[1] + 0.62 * scale * sin(d_ang),
                          p3[2] + 0.62 * scale)
                    scope.cylinder(p3, p4, 0.010 * scale, twig, 4, r2=0.004 * scale)
                    for s4 in (-1, 1):
                        e_ang = d_ang + s4 * 0.36
                        p5 = (p4[0] + 0.38 * scale * cos(e_ang),
                              p4[1] + 0.38 * scale * sin(e_ang),
                              p4[2] + 0.34 * scale)
                        scope.cylinder(p4, p5, 0.0045 * scale, twig, 4, r2=0.002 * scale)


def _spoked_wheel(scope, cx, r_outer, tire_mat, rim_mat, segs=12):
    r_mid = r_outer - 0.016
    r_rim = r_outer - 0.042
    for i in range(segs):
        a0 = i * tau / segs
        a1 = (i + 1) * tau / segs
        scope.beam((cx + r_mid * cos(a0), 0.0, r_outer + r_mid * sin(a0)),
                   (cx + r_mid * cos(a1), 0.0, r_outer + r_mid * sin(a1)),
                   0.034, 0.032, tire_mat)
    scope.cylinder((cx, -0.032, r_outer), (cx, 0.032, r_outer), 0.026, rim_mat, 8)
    for k in range(6):
        ak = k * tau / 6
        scope.beam((cx, 0.0, r_outer),
                   (cx + r_rim * cos(ak), 0.0, r_outer + r_rim * sin(ak)),
                   0.006, 0.006, rim_mat)


def _parked_bicycle(scope, frame_mat, mats):
    """Open wire-spoked shared/commuter bicycle grounded at Z = 0.0."""
    for ux in (-0.48, 0.48):
        _spoked_wheel(scope, ux, 0.29, mats["tire"], mats["alloy"], segs=12)
    scope.beam((-0.48, 0.0, 0.29), (-0.06, 0.0, 0.65), 0.028, 0.030, frame_mat)
    scope.beam((-0.06, 0.0, 0.65), (0.39, 0.0, 0.36), 0.028, 0.030, frame_mat)
    scope.beam((0.48, 0.0, 0.29), (0.41, 0.0, 0.92), 0.024, 0.024, mats["alloy"])
    scope.box((0.40, 0.0, 0.93), (0.05, 0.46, 0.026), mats["dark_metal"])
    scope.box((0.47, 0.0, 0.72), (0.20, 0.26, 0.16), frame_mat)
    scope.box((-0.08, 0.0, 0.74), (0.20, 0.12, 0.045), mats["cabin_dark"])


def _parked_scooter(scope, body_mat, mats, muff_mat=None, box_mat=None):
    """Grounded Beijing electric moped/scooter with winter quilted wind-muff (`挡风被`) & rear top-box."""
    for ux in (-0.54, 0.54):
        scope.cylinder((ux, -0.052, 0.23), (ux, 0.052, 0.23), 0.23, mats["tire"], 14)
        scope.cylinder((ux, -0.058, 0.23), (ux, 0.058, 0.23), 0.135, mats["alloy"], 10)
    # Footboard, lower fairing & rear fender
    scope.box((-0.05, 0.0, 0.42), (1.06, 0.38, 0.24), body_mat)
    scope.beam((0.38, 0.0, 0.28), (0.27, 0.0, 0.94), 0.15, 0.18, body_mat)
    scope.box((0.26, 0.0, 0.98), (0.09, 0.56, 0.05), mats["dark_metal"])
    scope.box((0.36, 0.0, 0.74), (0.06, 0.18, 0.12), mats["headlight"])
    scope.box((-0.20, 0.0, 0.61), (0.50, 0.27, 0.10), mats["cabin_dark"])
    # Mirrors
    for sv in (-0.24, 0.24):
        scope.beam((0.26, sv * 0.85, 0.98), (0.24, sv * 1.15, 1.12), 0.016, 0.016, mats["alloy"])
        scope.box((0.24, sv * 1.18, 1.13), (0.04, 0.10, 0.07), mats["dark_metal"])
    if muff_mat is not None:
        # Signature bulky winter quilted handlebar/leg wind-apron (`挡风被`, SD_04_axis & SD_detail_01!)
        scope.beam((0.27, 0.0, 0.95), (0.02, 0.0, 0.54), 0.48, 0.34, muff_mat)
        scope.box((0.18, 0.0, 0.86), (0.28, 0.52, 0.22), muff_mat)
    if box_mat is not None:
        scope.box((-0.55, 0.0, 0.80), (0.36, 0.38, 0.30), box_mat)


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
        scope.beam((hb, sv * wb, z0), (ht, sv * wt, z1), 0.070, 0.068, body_mat)
        scope.beam((-hb, sv * wb, z0), (-ht, sv * wt, z1), 0.080, 0.068, body_mat)
        scope.beam((-0.05, sv * (wb - 0.02), z0), (-0.05, sv * (wt - 0.01), z1), 0.072, 0.044, body_mat)


def _car(scope, body_mat, mats, suv=False):
    L = 4.60 if suv else 4.56
    W = 1.83 if suv else 1.78
    bh = 0.55 if suv else 0.48
    z0, z1 = (0.83, 1.56) if suv else (0.75, 1.40)
    scope.box((0.0, 0.0, 0.22), (L - 0.20, W - 0.14, 0.12), mats["dark_metal"])
    scope.box((0.0, 0.0, 0.28 + 0.5 * bh), (L, W, bh), body_mat)
    if not suv:
        scope.box((1.48, 0.0, 0.77), (1.34, W - 0.20, 0.06), body_mat)
        scope.box((-1.68, 0.0, 0.78), (0.94, W - 0.22, 0.07), body_mat)
    _sedan_greenhouse(scope, 2.84 if suv else 2.48, 2.04 if suv else 1.56,
                      W - 0.18, W - 0.36, z0, z1, body_mat, mats["car_glass"], mats["cabin_dark"])
    for sv in (-0.62, 0.62):
        scope.box((0.5 * L - 0.02, sv, 0.58), (0.08, 0.34, 0.14), mats["headlight"])
        scope.box((-0.5 * L + 0.02, sv, 0.64), (0.08, 0.38, 0.15), mats["taillight"])
    rw = 0.34 if suv else 0.32
    for ux in (-1.36, 1.36):
        for sv in (-0.5 * W + 0.05, 0.5 * W - 0.05):
            scope.cylinder((ux, sv - 0.105, rw), (ux, sv + 0.105, rw), rw, mats["tire"], 18)
            scope.cylinder((ux, sv - 0.112, rw), (ux, sv + 0.112, rw), rw * 0.62, mats["alloy"], 14)


def _white_box_truck(scope, mats):
    """White commercial light box truck parked near rail yard north of Exit A (`SD_04_axis`!)."""
    # Rear cargo box + front cab (+X_local = front cab)
    scope.box((-0.65, 0.0, 1.62), (4.15, 2.06, 2.18), mats["car_white"])
    scope.box((2.05, 0.0, 1.18), (1.42, 1.96, 1.38), mats["car_white"])
    scope.box((2.32, 0.0, 1.44), (0.94, 1.88, 0.68), mats["car_glass"])
    scope.box((0.35, 0.0, 0.38), (5.80, 1.76, 0.22), mats["dark_metal"])
    for ux in (-1.55, 1.85):
        for sv in (-0.92, 0.92):
            scope.cylinder((ux, sv - 0.12, 0.38), (ux, sv + 0.12, 0.38), 0.38, mats["tire"], 16)
            scope.cylinder((ux, sv - 0.126, 0.38), (ux, sv + 0.126, 0.38), 0.22, mats["alloy"], 12)


def _pedestrian(scope, coat_mat, trouser_mat, mats, long_coat=False, stride=0.0, bag_mat=None, shoe_mat=None):
    """Grounded winter commuter with optional striding pose, long puffer coat & carry bag."""
    s_mat = shoe_mat if shoe_mat is not None else mats["tire"]
    for idx, sv in enumerate((-0.095, 0.095)):
        fx = (stride if idx == 0 else -stride)
        scope.box((fx + 0.03, sv, 0.036), (0.25, 0.10, 0.072), s_mat)
        scope.cylinder((fx, sv, 0.07), (0.0, sv, 0.80), 0.066, trouser_mat, 8)
    if long_coat:
        scope.box((0.0, 0.0, 0.96), (0.30, 0.44, 0.94), coat_mat)
    else:
        scope.box((0.0, 0.0, 1.11), (0.28, 0.43, 0.64), coat_mat)
    for idx, sv in enumerate((-0.23, 0.23)):
        ax = (-0.5 * stride if idx == 0 else 0.5 * stride)
        scope.cylinder((0.0, sv, 1.35), (ax + 0.04, sv * 1.04, 0.86), 0.052, coat_mat, 7)
    if bag_mat is not None:
        scope.box((0.04, 0.28, 0.68), (0.26, 0.10, 0.32), bag_mat)
    scope.cylinder((0.0, 0.0, 1.46), (0.0, 0.0, 1.64), 0.092, mats["skin"], 10)
    scope.cylinder((-0.01, 0.0, 1.55), (-0.01, 0.0, 1.68), 0.102, mats["cabin_dark"], 10)


def build_corridor(ir, root):
    rng = Random(80108)

    def mat(name, color, kind="plain", rough=.68, metal=0., emit=0.):
        return ir.mat("SD_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#50473b", "plain", .90),
        "twig": mat("Twig", "#655b4e", "plain", .86),
        "ring_yellow": mat("RingYellow", "#d9a226", "paint", .52, .04),
        "car_white": mat("CarWhite", "#e6e4de", "paint", .27, .14),
        "car_silver": mat("CarSilver", "#a8adb4", "paint", .25, .44),
        "car_black": mat("CarBlack", "#1c2026", "paint", .22, .32),
        "car_grey": mat("CarGrey", "#525861", "paint", .28, .34),
        "car_navy": mat("CarNavy", "#1f2e4a", "paint", .26, .30),
        "car_burgundy": mat("CarBurgundy", "#7d2533", "paint", .28, .24),
        "bike_yellow": mat("BikeYellow", "#dba220", "paint", .32, .16),
        "bike_cyan": mat("BikeCyan", "#269b91", "paint", .32, .16),
        "bike_blue": mat("BikeBlue", "#2564b3", "paint", .32, .16),
        "muff_white": mat("MuffWhite", "#dcdad4", "plain", .78),
        "muff_rose": mat("MuffRose", "#9e485c", "plain", .76),
        "muff_navy": mat("MuffNavy", "#293954", "plain", .78),
        "muff_grey": mat("MuffGrey", "#6c7076", "plain", .78),
        "coat_white": mat("CoatWhite", "#e5e3dd", "plain", .72),
        "coat_mustard": mat("CoatMustard", "#b88a28", "plain", .74),
        "coat_cream": mat("CoatCream", "#d8cfc0", "plain", .74),
        "bag_lilac": mat("BagLilac", "#b6a6c9", "plain", .70),
        "car_glass": mat("CarGlass", "#233540", "glass", .09, .08),
        "cabin_dark": mat("CabinDark", "#1f2328", "plain", .78),
        "dark_metal": mat("DarkMetal", "#2e3339", "metal", .44, .48),
        "alloy": mat("Alloy", "#aeb3b9", "metal", .30, .68),
        "tire": mat("Tire", "#222427", "plain", .82),
        "headlight": mat("Headlight", "#ece8dc", "plain", .28, emit=.34),
        "taillight": mat("Taillight", "#c62420", "paint", .24, .10, emit=.36),
        "skin": mat("Skin", "#c9a387", "plain", .68),
    }

    # =========================================================================
    # 1. DENSE CURBSIDE NON-MOTORIZED SCOOTER, MOPED & BIKE HUB (`x in [+4.8, +7.6]`)
    # Signature: "非机动车沿站口路缘密集停放，远处斜拉桥塔高出树冠"
    # =========================================================================
    scooter_bodies = ("car_white", "car_black", "car_navy", "car_burgundy", "car_grey", "car_silver")
    muff_keys = ("muff_white", "muff_rose", "muff_navy", "muff_grey", "muff_white", None)
    box_keys = ("car_white", "car_black", None, "bike_yellow", "car_silver", "bike_blue", None)
    bike_colors = ("bike_yellow", "bike_cyan", "bike_blue", "car_grey")

    # Primary dense diagonal stall row from y = +6.0 to +63.5 (54 units!)
    for idx in range(54):
        sy = 6.0 + idx * 1.06 + rng.uniform(-0.14, 0.14)
        sx = 6.38 + (idx % 3) * 0.28 + rng.uniform(-0.14, 0.14)
        syaw = 0.42 + rng.uniform(-0.14, 0.14) if idx % 4 != 3 else (pi + 0.42 + rng.uniform(-0.12, 0.12))
        if idx % 5 == 3:
            _parked_bicycle(root.child((sx, sy, 0.0), syaw),
                            mats[bike_colors[(idx // 5) % len(bike_colors)]], mats)
        else:
            mk = muff_keys[(idx * 3) % len(muff_keys)]
            bk = box_keys[(idx * 5) % len(box_keys)]
            _parked_scooter(
                root.child((sx, sy, 0.0), syaw),
                mats[scooter_bodies[idx % len(scooter_bodies)]],
                mats,
                muff_mat=mats[mk] if mk else None,
                box_mat=mats[bk] if bk else None,
            )

    # Secondary inner curbside tier right in front of Exit A (`y in [+7.2, +24.8]`, `SD_detail_01`!)
    for idx in range(11):
        sy = 7.4 + idx * 1.68 + rng.uniform(-0.15, 0.15)
        sx = 5.38 + rng.uniform(-0.16, 0.16)
        syaw = 0.48 + rng.uniform(-0.15, 0.15)
        if idx % 3 == 1:
            _parked_bicycle(root.child((sx, sy, 0.0), syaw),
                            mats[bike_colors[idx % len(bike_colors)]], mats)
        else:
            mk = muff_keys[(idx + 1) % len(muff_keys)]
            _parked_scooter(
                root.child((sx, sy, 0.0), syaw),
                mats[scooter_bodies[(idx + 2) % len(scooter_bodies)]],
                mats,
                muff_mat=mats[mk] if mk else None,
                box_mat=mats["car_white"] if idx % 2 == 0 else mats["car_black"],
            )

    # Lone moped with burgundy-rose winter wind-muff parked right beside the white CCTV pole (`SD_04_facade` right!)
    _parked_scooter(root.child((7.02, 0.28, 0.0), -pi * 0.36),
                    mats["car_black"], mats, muff_mat=mats["muff_rose"], box_mat=mats["car_black"])
    # Sidewalk bicycle & white-muff scooter parked behind the solar/warning poles (`SD_04_facade` center!)
    _parked_bicycle(root.child((8.15, 3.10, 0.15), -pi * 0.32), mats["car_grey"], mats)
    _parked_scooter(root.child((8.35, 2.35, 0.15), -pi * 0.42), mats["car_white"], mats,
                    muff_mat=mats["muff_white"])

    # =========================================================================
    # 2. HERO FOREGROUND & MIDGROUND WINTER COMMUTERS (`SD_04_axis` & `SD_04_facade`)
    # =========================================================================
    # Hero 1: Black-jacketed male commuter striding across white stripes (`SD_04_axis` right & `SD_detail_01`!)
    _pedestrian(root.child((5.92, 9.35, 0.0), -pi * 0.34),
                mats["cabin_dark"], mats["cabin_dark"], mats, stride=0.22, shoe_mat=mats["car_white"])

    # Hero 2: Commuter in long white winter puffer coat just off yellow curb (`SD_04_facade` exact center!)
    _pedestrian(root.child((6.72, 3.78, 0.0), -pi * 0.45),
                mats["coat_white"], mats["car_navy"], mats, long_coat=True, bag_mat=mats["bike_cyan"])

    # Hero 3: Woman in mustard-yellow winter coat & lilac bag walking north (`SD_04_facade` center-left!)
    _pedestrian(root.child((7.82, 5.65, 0.15), pi * 0.48),
                mats["coat_mustard"], mats["cabin_dark"], mats, long_coat=True,
                stride=0.18, bag_mat=mats["bag_lilac"], shoe_mat=mats["car_white"])

    # Exit A north-corner commuter cluster (`SD_04_axis` & `SD_detail_01` left!) + west sidewalk walkers
    walkers = (
        (6.72, 17.2, 0.0, "coat_cream", "cabin_dark", pi * 0.15, False),
        (7.15, 18.1, 0.0, "cabin_dark", "cabin_dark", -pi * 0.75, True),
        (7.45, 19.6, 0.0, "car_navy", "cabin_dark", pi * 0.45, False),
        (7.65, 22.4, 0.15, "coat_white", "cabin_dark", pi * 0.50, True),
        (7.60, 31.5, 0.15, "car_burgundy", "cabin_dark", -pi * 0.50, False),
        (7.35, 42.0, 0.15, "coat_cream", "cabin_dark", -pi * 0.48, True),
        (7.45, 43.2, 0.15, "cabin_dark", "cabin_dark", -pi * 0.50, False),
        (-8.15, 14.5, 0.15, "cabin_dark", "cabin_dark", -pi * 0.50, False),
        (-8.45, 22.0, 0.15, "car_navy", "cabin_dark", pi * 0.50, True),
        (-8.25, 36.0, 0.15, "coat_mustard", "cabin_dark", -pi * 0.50, False),
    )
    for wx, wy, wz, ck, tk, wyaw, lcoat in walkers:
        _pedestrian(root.child((wx, wy, wz), wyaw), mats[ck], mats[tk], mats, long_coat=lcoat)

    # =========================================================================
    # 3. CALIBRATED BARE WINTER DECIDUOUS STREET TREES (PRESERVING PYLON SIGHTLINE!)
    # =========================================================================
    # 3A. Hero large multi-branched bare winter tree arching between Exit A & station hall (`SD_04_facade`!)
    _bare_winter_tree(
        root.child((9.85, 7.35, 0.15)), rng, mats["bark"], mats["twig"],
        scale=1.18, lean_bias=(-0.38, 0.25),
    )

    # 3B. East Corridor Winter Tree Row north of Exit A (`x = +8.85`)
    # Kept strictly scale = 0.84..0.94 (Z <= 10.6m) for y >= 48m so the 43.5m telecom mast (+11.8, +134)
    # and 56.0m white Jingxin A-frame cable-stayed bridge pylon (+28.5, +218) tower high above tree crowns!
    east_tree_ys = (28.5, 39.0, 49.5, 60.5, 72.0, 84.0, 96.5, 109.5, 123.0, 138.0, 154.0)
    for idx, ty in enumerate(east_tree_ys):
        sc = 1.04 if ty < 45.0 else rng.uniform(0.84, 0.93)
        _bare_winter_tree(
            root.child((8.85, ty, 0.15)), rng, mats["bark"], mats["twig"],
            scale=sc,
            trunk_rings=(mats["ring_yellow"], mats["cabin_dark"]) if idx < 3 else None,
        )

    # 3C. West Curb Winter Tree Row (`x = -6.75`, with Beijing yellow-black painted trunk rings!)
    for k in range(18):
        ty = -24.0 + k * 10.8
        _bare_winter_tree(
            root.child((-6.75, ty, 0.15)), rng, mats["bark"], mats["twig"],
            scale=rng.uniform(0.95, 1.12),
            trunk_rings=(mats["ring_yellow"], mats["cabin_dark"]),
        )

    # =========================================================================
    # 4. PARKED WEST-CURB CARS, RAIL-YARD WHITE BOX TRUCK & DISTANT TRAFFIC
    # =========================================================================
    for cy_w, ckey in ((-3.5, "car_white"), (5.5, "car_white"), (14.5, "car_silver"), (23.8, "car_white")):
        _car(root.child((-5.85, cy_w, 0.0), pi * 0.5), mats[ckey], mats, suv=(cy_w > 20.0))

    # White commercial light box truck parked near rail yard north of Exit A (`SD_04_axis` center-right!)
    _white_box_truck(root.child((9.35, 67.5, 0.0), -pi * 0.54), mats)

    # Distant small vehicles far ahead on Shangdi East 2nd Rd (`y >= 145m`, leaving foreground open!)
    _car(root.child((-1.90, 148.0, 0.0), -pi * 0.5), mats["car_white"], mats, suv=True)
    _car(root.child((1.95, 166.0, 0.0), pi * 0.5), mats["car_silver"], mats, suv=False)
    _car(root.child((-1.85, 186.0, 0.0), -pi * 0.5), mats["car_white"], mats, suv=False)
