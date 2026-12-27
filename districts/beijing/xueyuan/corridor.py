"""Xueyuan Rd (Sector 1) & Qinghua East Rd (Sector 2) winter tree rows, shrubs, cars & cyclists.

Implements both avenue botanical signatures from Jan 2023 streetview evidence:
  1. Xueyuan Rd (WDK_02_axis & WDK_02_facade): mature multi-order bare winter sophoras (10.6m pitch)
     alternating with rounded olive-green winter boxwood shrub mounds, metallic-silver foreground VW
     sedan visible across Main & Gate, olive-coat cyclist on blue folding bicycle, and southbound SUVs.
  2. Qinghua East Rd (WDK_02_bonus): calibrated 10.0m winter sophora spacing on both divider verges
     with dark winter seed-pod clusters & south lime-washed trunks, continuous low juniper hedge beds,
     6.0m pale-barked south poplar greenway row, and center eastbound black VW sedan.
"""
from math import cos, pi, radians, sin, tau
from random import Random


def _leaf_spray(scope, centre, radius, az, rng, twig_mat, leaf_mats, count=10):
    """Organic folded pentagonal leaf-sprig cluster for winter boxwood/juniper evergreen shrubs."""
    cx, cy, cz = centre
    verts, faces, tones = [], [], []
    phase = rng.random() * tau
    for i in range(count):
        a = phase + i * 2.399 + rng.uniform(-0.30, 0.30)
        u, v = cos(a), sin(a)
        reach = radius * rng.uniform(0.45, 0.98)
        dx = reach * u + 0.10 * radius * cos(az)
        dy = reach * v + 0.10 * radius * sin(az)
        dz = radius * rng.uniform(-0.22, 0.36)
        k = len(verts)
        verts.extend(((cx - 0.008 * v, cy + 0.008 * u, cz),
                      (cx + 0.008 * v, cy - 0.008 * u, cz),
                      (cx, cy, cz - 0.008),
                      (cx, cy, cz + 0.008),
                      (cx + dx, cy + dy, cz + dz)))
        faces.extend(((k, k + 1, k + 4), (k + 2, k + 3, k + 4)))
        tones.extend((twig_mat, twig_mat))
        for j in range(4):
            t = (j + rng.uniform(0.20, 0.95)) / 4
            px, py, pz = cx + dx * t, cy + dy * t, cz + dz * t
            b = a + (-1 if j % 2 else 1) * rng.uniform(0.42, 1.40)
            span = radius * rng.uniform(0.26, 0.44)
            slope = rng.uniform(-0.35, 0.55)
            tilt = rng.uniform(-0.62, 0.62)
            ex, ey = span * cos(b), span * sin(b)
            wx, wy = -0.32 * span * sin(b), 0.32 * span * cos(b)
            kb = len(verts)
            for f, w, sag in ((0.0, 0.0, 0.0), (0.36, -0.88, 0.06), (0.54, 0.90, 0.08),
                              (0.76, -0.54, 0.09), (1.0, 0.05, -0.12)):
                verts.append((px + ex * f + wx * w, py + ey * f + wy * w,
                              pz + span * (slope * f + tilt * w * 0.30 + sag)))
            faces.extend(((kb, kb + 1, kb + 2), (kb + 1, kb + 3, kb + 2), (kb + 2, kb + 3, kb + 4)))
            lm = leaf_mats[(i + j) % len(leaf_mats)]
            lm2 = leaf_mats[(i + j + 1) % len(leaf_mats)]
            tones.extend((lm, lm, lm2))
    scope.mesh(verts, faces, tones, smooth=False)


def _rounded_boxwood_mound(scope, rng, core_mat, twig_mat, shrub_mats, radius=0.72, height=0.96):
    """Rounded winter olive-green boxwood shrub mound (WDK_02_axis right foreground & divider!)."""
    # Multi-tier octagonal/cylindrical core dome + organic leafy surface sprigs
    scope.cylinder((0.0, 0.0, 0.04), (0.0, 0.0, height * 0.45), radius * 0.86, core_mat, 10,
                   r2=radius * 0.94)
    scope.cylinder((0.0, 0.0, height * 0.45), (0.0, 0.0, height * 0.82), radius * 0.94, core_mat, 10,
                   r2=radius * 0.56)
    _leaf_spray(scope, (0.0, 0.0, height * 0.72), radius * 0.85, rng.random() * tau,
                rng, twig_mat, shrub_mats, count=11)
    for k in range(5):
        ak = k * tau / 5 + rng.uniform(-0.2, 0.2)
        _leaf_spray(scope, (0.48 * radius * cos(ak), 0.48 * radius * sin(ak), height * 0.46),
                    radius * 0.62, ak, rng, twig_mat, shrub_mats, count=7)


def _mature_winter_sophora(scope, rng, bark, twig, scale=1.0, lime_mat=None, pod_mat=None, lean_bias=(0.0, 0.0)):
    """Tall mature bare winter Beijing sophora (国槐) with furrowed trunk & 4th-order crooked twigs."""
    lx = lean_bias[0] + rng.uniform(-0.18, 0.18)
    ly = lean_bias[1] + rng.uniform(-0.18, 0.18)
    h_fork = rng.uniform(2.85, 3.45) * scale
    mid = (lx * 0.46, ly * 0.46, 1.35 * scale)
    crotch = (lx, ly, h_fork)
    if lime_mat is not None:
        scope.cylinder((0.0, 0.0, 0.0), (lx * 0.36, ly * 0.36, 1.12),
                       0.22 * scale, lime_mat, 9, r2=0.195 * scale)
        scope.cylinder((lx * 0.36, ly * 0.36, 1.12), crotch,
                       0.195 * scale, bark, 9, r2=0.16 * scale)
    else:
        scope.cylinder((0.0, 0.0, 0.0), mid, 0.23 * scale, bark, 10, r2=0.195 * scale)
        scope.cylinder(mid, crotch, 0.195 * scale, bark, 9, r2=0.16 * scale)

    n_leaders = 6
    base_a = rng.random() * tau
    for i in range(n_leaders):
        a = base_a + i * tau / n_leaders + rng.uniform(-0.22, 0.22)
        joint = (crotch[0] + 0.08 * cos(a), crotch[1] + 0.08 * sin(a),
                 h_fork + (i % 3) * 0.38 * scale)
        if i % 3 > 0:
            scope.cylinder(crotch, joint, 0.145 * scale, bark, 8, r2=0.12 * scale)
        r1 = rng.uniform(1.45, 2.25) * scale
        z1 = joint[2] + rng.uniform(2.10, 3.10) * scale
        p1 = (joint[0] + r1 * cos(a) + lean_bias[0] * 0.35,
              joint[1] + r1 * sin(a) + lean_bias[1] * 0.35, z1)
        scope.cylinder(joint, p1, 0.105 * scale, bark, 7, r2=0.064 * scale)
        for s1 in (-1, 1):
            b = a + s1 * rng.uniform(0.28, 0.66)
            r2 = rng.uniform(1.15, 1.85) * scale
            p2 = (p1[0] + r2 * cos(b), p1[1] + r2 * sin(b),
                  z1 + rng.uniform(1.65, 2.45) * scale)
            scope.cylinder(p1, p2, 0.060 * scale, twig, 6, r2=0.030 * scale)
            for s2 in (-1, 0, 1):
                c = b + s2 * rng.uniform(0.25, 0.56) + rng.uniform(-0.10, 0.10)
                r3 = rng.uniform(0.85, 1.45) * scale
                p3 = (p2[0] + r3 * cos(c), p2[1] + r3 * sin(c),
                      p2[2] + rng.uniform(1.05, 1.75) * scale)
                scope.cylinder(p2, p3, 0.028 * scale, twig, 5, r2=0.012 * scale)
                for s3 in (-1, 1):
                    d_ang = c + s3 * rng.uniform(0.24, 0.50)
                    p4 = (p3[0] + 0.62 * scale * cos(d_ang),
                          p3[1] + 0.62 * scale * sin(d_ang),
                          p3[2] + 0.76 * scale)
                    scope.cylinder(p3, p4, 0.011 * scale, twig, 4, r2=0.005 * scale)
                    if pod_mat is not None and (i + s2) % 2 == 0:
                        scope.cylinder(p4, (p4[0], p4[1], p4[2] - 0.16), 0.022, pod_mat, 5, r2=0.008)


def _winter_poplar(scope, rng, pale_bark, twig, height=15.2):
    """Tall straight pale-silver-barked winter poplar (毛白杨) along Qinghua East Rd south greenway."""
    lean_x = rng.uniform(-0.12, 0.12)
    lean_y = rng.uniform(-0.12, 0.12)
    scope.cylinder((0.0, 0.0, 0.0), (lean_x * 0.4, lean_y * 0.4, height * 0.45),
                   0.19, pale_bark, 8, r2=0.14)
    scope.cylinder((lean_x * 0.4, lean_y * 0.4, height * 0.45), (lean_x, lean_y, height * 0.92),
                   0.14, pale_bark, 7, r2=0.045)
    for k in range(11):
        zk = height * (0.26 + 0.062 * k)
        a = k * 2.35 + rng.uniform(-0.2, 0.2)
        span = (1.65 - 0.08 * k) * rng.uniform(0.85, 1.15)
        bx = lean_x * (zk / height)
        by = lean_y * (zk / height)
        tip = (bx + span * cos(a), by + span * sin(a), zk + rng.uniform(1.8, 2.7))
        scope.cylinder((bx, by, zk), tip, 0.042, twig, 5, r2=0.010)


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


def _car(scope, body_mat, mats, suv=False):
    """Grounded passenger sedan or crossover SUV (+X_local = front hood/headlights, -X_local = rear)."""
    L = 4.64 if suv else 4.58
    W = 1.84 if suv else 1.79
    bh = 0.56 if suv else 0.48
    z0, z1 = (0.84, 1.58) if suv else (0.75, 1.40)
    scope.box((0.0, 0.0, 0.22), (L - 0.20, W - 0.14, 0.12), mats["dark_metal"])
    scope.box((0.0, 0.0, 0.28 + 0.5 * bh), (L, W, bh), body_mat)
    if not suv:
        scope.box((1.50, 0.0, 0.77), (1.36, W - 0.20, 0.06), body_mat)
        scope.box((-1.70, 0.0, 0.78), (0.96, W - 0.22, 0.07), body_mat)
    _sedan_greenhouse(scope, 2.86 if suv else 2.50, 2.05 if suv else 1.56,
                      W - 0.20, W - 0.38, z0, z1,
                      body_mat, mats["car_glass"], mats["cabin_dark"])
    for sv in (-0.5 * W + 0.02, 0.5 * W - 0.02):
        scope.box((-0.05, sv, z0 + 0.015), (2.44 if not suv else 2.78, 0.02, 0.024), mats["alloy"])
    for sv in (-0.5 * W - 0.05, 0.5 * W + 0.05):
        scope.box((0.76, sv, z0 + 0.10), (0.16, 0.14, 0.10), body_mat)
    # Chrome grille, headlights, red tail lamps & blue license plates
    scope.box((0.5 * L - 0.01, 0.0, 0.52), (0.04, 0.86, 0.20), mats["dark_metal"])
    scope.box((0.5 * L + 0.005, 0.0, 0.55), (0.02, 0.82, 0.03), mats["alloy"])
    scope.box((0.5 * L + 0.005, 0.0, 0.36), (0.02, 0.42, 0.12), mats["blue_plate"])
    scope.box((-0.5 * L - 0.005, 0.0, 0.54), (0.02, 0.42, 0.12), mats["blue_plate"])
    for sv in (-0.64, 0.64):
        scope.box((0.5 * L - 0.02, sv, 0.58), (0.08, 0.36, 0.14), mats["headlight"])
        scope.box((-0.5 * L + 0.02, sv, 0.65), (0.08, 0.40, 0.15), mats["taillight"])
    rw = 0.35 if suv else 0.33
    for ux in (-1.38, 1.38):
        for sv in (-0.5 * W + 0.05, 0.5 * W - 0.05):
            scope.cylinder((ux, sv - 0.105, rw), (ux, sv + 0.105, rw), rw, mats["tire"], 18)
            scope.cylinder((ux, sv - 0.112, rw), (ux, sv + 0.112, rw), rw * 0.62, mats["alloy"], 14)


def _city_bus_green(scope, mats):
    """Distant green-and-white Beijing electric city bus ahead on Xueyuan Rd (WDK_02_axis!)."""
    scope.box((0.0, 0.0, 1.56), (11.6, 2.52, 2.52), mats["car_white"])
    scope.box((0.0, 0.0, 0.72), (11.64, 2.54, 0.82), mats["bus_green"])
    scope.box((0.0, 0.0, 2.66), (11.56, 2.48, 0.28), mats["bus_green"])
    scope.box((0.2, 0.0, 1.88), (10.6, 2.55, 1.05), mats["car_glass"])
    for ux in (-3.4, 3.4):
        for sv in (-1.16, 1.16):
            scope.cylinder((ux, sv - 0.12, 0.48), (ux, sv + 0.12, 0.48), 0.48, mats["tire"], 16)


def _folding_bike_cyclist(scope, coat_mat, bike_mat, mats):
    """Cyclist in long olive-green winter coat on compact 20-inch blue folding bike (WDK_02_facade!)."""
    r_w = 0.22
    for ux in (-0.42, 0.42):
        for i in range(12):
            a0 = i * tau / 12
            a1 = (i + 1) * tau / 12
            scope.beam((ux + (r_w - 0.015) * cos(a0), 0.0, r_w + (r_w - 0.015) * sin(a0)),
                       (ux + (r_w - 0.015) * cos(a1), 0.0, r_w + (r_w - 0.015) * sin(a1)),
                       0.034, 0.032, mats["tire"])
        scope.cylinder((ux, -0.03, r_w), (ux, 0.03, r_w), 0.03, mats["alloy"], 8)
    scope.beam((-0.42, 0.0, r_w), (0.38, 0.0, 0.42), 0.032, 0.036, bike_mat)
    scope.beam((-0.08, 0.0, 0.32), (-0.12, 0.0, 0.74), 0.028, 0.028, mats["alloy"])
    scope.beam((0.42, 0.0, r_w), (0.34, 0.0, 0.96), 0.026, 0.026, mats["alloy"])
    scope.box((0.34, 0.0, 0.97), (0.05, 0.46, 0.026), mats["dark_metal"])
    scope.box((-0.42, 0.0, 0.48), (0.28, 0.16, 0.03), mats["dark_metal"])
    # Rider in long olive-green winter coat & knit cap
    for sv in (-0.12, 0.12):
        scope.cylinder((0.02, sv, 0.24), (-0.04, sv, 0.68), 0.064, mats["cabin_dark"], 7)
        scope.box((0.04, sv, 0.20), (0.20, 0.09, 0.08), mats["tire"])
    scope.box((-0.08, 0.0, 0.88), (0.34, 0.44, 0.82), coat_mat)
    for sv in (-0.22, 0.22):
        scope.beam((-0.02, sv, 1.18), (0.32, sv * 1.02, 0.96), 0.095, 0.095, coat_mat)
    scope.cylinder((-0.02, 0.0, 1.32), (0.0, 0.0, 1.50), 0.092, mats["skin"], 10)
    scope.cylinder((-0.02, 0.0, 1.43), (0.0, 0.0, 1.54), 0.102, mats["bark"], 10)


def _scooter_rider(scope, coat_mat, mats, box_mat=None):
    for ux in (-0.54, 0.54):
        scope.cylinder((ux, -0.05, 0.23), (ux, 0.05, 0.23), 0.23, mats["tire"], 12)
    scope.box((-0.05, 0.0, 0.44), (1.06, 0.36, 0.26), mats["cabin_dark"])
    scope.beam((0.36, 0.0, 0.30), (0.27, 0.0, 0.92), 0.13, 0.16, mats["cabin_dark"])
    scope.box((-0.06, 0.0, 0.98), (0.30, 0.42, 0.54), coat_mat)
    scope.cylinder((-0.04, 0.0, 1.30), (-0.04, 0.0, 1.48), 0.11, mats["cabin_dark"], 10)
    if box_mat is not None:
        scope.box((-0.56, 0.0, 0.84), (0.40, 0.42, 0.34), box_mat)


def _pedestrian(scope, coat_mat, trouser_mat, mats):
    for sv in (-0.09, 0.09):
        scope.box((0.02, sv, 0.035), (0.24, 0.10, 0.07), mats["tire"])
        scope.cylinder((0.0, sv, 0.07), (0.0, sv, 0.80), 0.065, trouser_mat, 8)
    scope.box((0.0, 0.0, 1.12), (0.26, 0.42, 0.65), coat_mat)
    for sv in (-0.23, 0.23):
        scope.cylinder((0.0, sv, 1.36), (0.03, sv * 1.04, 0.86), 0.050, coat_mat, 7)
    scope.cylinder((0.0, 0.0, 1.46), (0.0, 0.0, 1.64), 0.092, mats["skin"], 10)
    scope.cylinder((-0.01, 0.0, 1.55), (-0.01, 0.0, 1.68), 0.102, mats["cabin_dark"], 10)


def build_corridor(ir, root):
    rng = Random(60106)

    def mat(name, color, kind="plain", rough=.68, metal=0., emit=0.):
        return ir.mat("XY_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#4d4439", "plain", .91),
        "twig": mat("Twig", "#63594c", "plain", .87),
        "poplar_bark": mat("PoplarBark", "#9b9991", "plain", .84),
        "lime_wash": mat("LimeWash", "#d2d0c8", "plain", .82),
        "seed_pod": mat("SeedPod", "#3b352c", "plain", .88),
        "shrub_a": mat("ShrubA", "#394d29", "leaf", .75),
        "shrub_b": mat("ShrubB", "#4c6234", "leaf", .74),
        "shrub_c": mat("ShrubC", "#5d713f", "leaf", .75),
        "vw_silver": mat("VwSilver", "#a9aeb4", "paint", .24, .46),
        "car_white": mat("CarWhite", "#e4e2dc", "paint", .29, .14),
        "car_black": mat("CarBlack", "#1d2025", "paint", .22, .32),
        "car_grey": mat("CarGrey", "#525860", "paint", .28, .34),
        "bus_green": mat("BusGreen", "#266a47", "paint", .34, .18),
        "car_glass": mat("CarGlass", "#243640", "glass", .09, .08),
        "cabin_dark": mat("CabinDark", "#21252a", "plain", .78),
        "dark_metal": mat("DarkMetal", "#2f343a", "metal", .44, .48),
        "alloy": mat("Alloy", "#adb2b8", "metal", .30, .68),
        "tire": mat("Tire", "#222427", "plain", .82),
        "headlight": mat("Headlight", "#ece8dc", "plain", .28, emit=.34),
        "taillight": mat("Taillight", "#c42420", "paint", .24, .10, emit=.36),
        "blue_plate": mat("BluePlate", "#1e5194", "paint", .38, .10),
        "olive_coat": mat("OliveCoat", "#2e3924", "plain", .78),
        "fold_blue": mat("FoldBlue", "#4a84a8", "paint", .34, .22),
        "box_yellow": mat("BoxYellow", "#daa224", "paint", .36, .12),
        "skin": mat("Skin", "#c9a387", "plain", .68),
    }
    shrub_leaves = (mats["shrub_a"], mats["shrub_b"], mats["shrub_c"])

    # =========================================================================
    # 1. SECTOR 1 — XUEYUAN ROAD (WDK_02_axis & WDK_02_facade)
    # =========================================================================
    xy = root.child((0.0, 0.0, 0.0), radians(11.98))

    # Signature Xueyuan Rd Main-Auxiliary Divider Tree Row (10.6m pitch, x_xy = +4.65)
    # & Alternating Rounded Winter Boxwood Shrub Mounds!
    for k in range(16):
        ty = -25.0 + k * 10.6
        is_hero = abs(ty - 6.8) < 1.0
        _mature_winter_sophora(
            xy.child((4.65, ty, 0.15)), rng, mats["bark"], mats["twig"],
            scale=1.18 if is_hero else rng.uniform(0.96, 1.14),
            lean_bias=(-0.22, 0.0) if is_hero else (0.0, 0.0),
        )
        sy = ty - 5.1
        if not (34.0 < sy < 44.0):
            _rounded_boxwood_mound(
                xy.child((4.42, sy, 0.15)), rng, mats["shrub_a"], mats["twig"], shrub_leaves,
                radius=0.82 if abs(sy - 1.7) < 2.0 else 0.72,
                height=1.08 if abs(sy - 1.7) < 2.0 else 0.96,
            )
    # Prominent bottom-right foreground boxwood shrub mound in front of hero tree (WDK_02_axis!)
    _rounded_boxwood_mound(xy.child((4.28, 4.15, 0.15)), rng, mats["shrub_a"], mats["twig"],
                           shrub_leaves, radius=0.88, height=1.16)

    # West campus sidewalk bare winter trees (in front of 8F CUMT research building!) & east trees
    for wy in (-25.0, 14.8, 25.4, 36.0, 46.6, 58.0, 70.0):
        _mature_winter_sophora(xy.child((-5.85, wy, 0.15)), rng, mats["bark"], mats["twig"],
                               scale=rng.uniform(0.84, 1.02))
    for ey in (-12.0, 4.0, 20.0, 36.0, 52.0, 68.0, 84.0, 100.0):
        _mature_winter_sophora(xy.child((29.6, ey, 0.15)), rng, mats["bark"], mats["twig"],
                               scale=rng.uniform(0.85, 1.0))

    # Inner campus trees behind CUMT arch (pine + bare deciduous tree seen under the arch!)
    _mature_winter_sophora(xy.child((-34.5, -2.5, 0.16)), rng, mats["bark"], mats["twig"], scale=0.95)

    # Hero metallic-silver VW sedan at (-2.45, +3.15) facing SSW (-pi/2 - 0.22) so BOTH Main
    # (rear door, rear-right alloy wheel & red tail lamp) AND Gate (front headlight & hood) match 1:1!
    _car(xy.child((-2.45, 3.15, 0.0), -pi * 0.5 - 0.22), mats["vw_silver"], mats)

    # Cyclist in long olive-green winter coat riding blue 20-inch folding bike (WDK_02_facade bottom-left!)
    _folding_bike_cyclist(xy.child((-3.25, -3.55, 0.0), pi * 0.5 + 0.55),
                          mats["olive_coat"], mats["fold_blue"], mats)

    # Auxiliary-lane northbound traffic (+Y_xy => yaw = +pi * 0.5!): scooter rider, white sedan & green bus!
    _scooter_rider(xy.child((0.45, 19.5, 0.0), pi * 0.5), mats["cabin_dark"], mats)
    _car(xy.child((-0.55, 42.5, 0.0), pi * 0.5), mats["car_white"], mats)
    _city_bus_green(xy.child((0.25, 72.0, 0.0), pi * 0.5), mats)

    # Pedestrian in black winter coat & white mask walking by CUMT bike shed (WDK_02_axis left!)
    _pedestrian(xy.child((-5.65, 12.2, 0.15), -pi * 0.5 + 0.2),
                mats["cabin_dark"], mats["cabin_dark"], mats)

    # Main-road southbound (-Y_xy => yaw = -pi * 0.5!) white Nissan SUV & white sedans (WDK_02_axis right!)
    _car(xy.child((9.2, 12.4, 0.0), -pi * 0.5 + 0.07), mats["car_white"], mats, suv=True)
    _car(xy.child((12.8, 26.5, 0.0), -pi * 0.5), mats["car_white"], mats)
    _car(xy.child((9.6, 62.0, 0.0), -pi * 0.5), mats["car_white"], mats)
    _car(xy.child((21.2, 54.0, 0.0), pi * 0.5), mats["vw_silver"], mats)

    # =========================================================================
    # 2. SECTOR 2 — QINGHUA EAST ROAD (WDK_02_bonus, calibrated 10.0m tree pitch!)
    # =========================================================================
    qh = root.child((-440.3, 461.5, 0.0), radians(1.51))

    # Continuous low winter olive-green juniper/boxwood shrub beds along both divider verges (v_qh = +-8.0)
    for sv in (-1.0, 1.0):
        qh.box((40.0, sv * 8.00, 0.48), (210.0, 1.95, 0.66), mats["shrub_a"])
        for k in range(38):
            su = -36.0 + k * 3.6
            _leaf_spray(qh, (su, sv * 7.85 + rng.uniform(-0.25, 0.25), 0.78),
                        0.68, k * 1.3, rng, mats["twig"], shrub_leaves, count=6)

    # Calibrated 10.0m Winter Sophora Street-Tree Row along BOTH North (+7.95) & South (-7.95) Verges!
    for k in range(16):
        tu = -35.0 + k * 10.0
        # North verge sophoras: lean slightly over carriageway (-V_qh) with winter seed-pod clusters!
        _mature_winter_sophora(
            qh.child((tu, 7.95, 0.15)), rng, mats["bark"], mats["twig"],
            scale=1.08 if abs(tu - 15.0) < 6.0 else rng.uniform(0.94, 1.08),
            pod_mat=mats["seed_pod"],
            lean_bias=(0.08, -0.34),
        )
        # South verge sophoras: subtle white lime-washed lower trunks (Z=0.15..1.25m) & winter crowns!
        _mature_winter_sophora(
            qh.child((tu + 0.5, -7.95, 0.15)), rng, mats["bark"], mats["twig"],
            scale=rng.uniform(0.96, 1.12),
            lime_mat=mats["lime_wash"],
            lean_bias=(0.06, 0.28),
        )

    # Second dense row of straight pale-barked winter poplars along South Park Greenway (6.0m pitch!)
    qh.box((40.0, -19.8, 0.58), (206.0, 1.10, 0.86), mats["shrub_b"])
    for k in range(26):
        pu = -32.0 + k * 6.0
        _winter_poplar(qh.child((pu, -15.6 + rng.uniform(-0.3, 0.3), 0.15)),
                       rng, mats["poplar_bark"], mats["twig"], height=rng.uniform(14.0, 17.2))

    # Clipped green campus hedge along North BJFU Xueyan Center sidewalk (v_qh = +17.8)
    qh.box((36.0, 17.8, 0.62), (196.0, 0.95, 0.94), mats["shrub_b"])

    # Center eastbound (+U_qh => yaw = 0.0!) glossy black VW sedan & distant traffic (WDK_02_bonus!)
    _car(qh.child((21.5, 0.25, 0.0), 0.0), mats["car_black"], mats)
    _car(qh.child((47.5, 1.65, 0.0), 0.0), mats["car_grey"], mats)
    _car(qh.child((62.0, -1.65, 0.0), 0.0), mats["car_black"], mats)
    _car(qh.child((82.0, 1.65, 0.0), 0.0), mats["car_white"], mats)
    _city_bus_green(qh.child((118.0, -1.65, 0.0), 0.0), mats)
    for du_far, dv_far in ((132.0, 7.6), (134.0, -7.6), (144.0, 5.2), (144.0, -5.2)):
        _mature_winter_sophora(qh.child((du_far, dv_far, 0.15)), rng, mats["bark"], mats["twig"], scale=1.12)

    # Sidewalk pedestrians & south bike-lane yellow-box delivery rider (WDK_02_bonus!)
    _pedestrian(qh.child((14.5, 15.6, 0.15), 0.05), mats["cabin_dark"], mats["cabin_dark"], mats)
    _pedestrian(qh.child((22.0, 16.0, 0.15), pi), mats["cabin_dark"], mats["cabin_dark"], mats)
    _scooter_rider(qh.child((32.5, -11.2, 0.0), 0.0), mats["cabin_dark"], mats, box_mat=mats["box_yellow"])
