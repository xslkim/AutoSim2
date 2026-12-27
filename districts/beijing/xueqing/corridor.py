"""Xueqing Road (A07) spring willow/ash trees, traffic queues & Shengxi 8 forecourt parking.

Reuses shared `beijing_assets.traffic` and `beijing_assets.foliage` components:
  1. Xueqing Rd (`QH_01_axis`, April 2021 spring):
     - Feathery April spring ash/willow tree rows (`x = +8.0`, `+18.8`, `-14.75`), including
       the foreground-right overhanging willow bough framing top-right of `Main` & `QH_01_axis`
       while keeping Shengxi 8's cream stone wall & silver rooftop lattice visible behind!
     - Dense southbound traffic queue behind the white arched median fence (`shared_car`
       clearcoat sedans, SUVs, bright cobalt-blue hatchback & dark MPV), northbound crimson
       sedan & two-tone Beijing taxi, shared bicycles/riders & grounded commuters.
  2. Shibanfang South Rd & Shengxi 8 South Forecourt (`QH_01_facade`, Jan 2023 winter):
     - Foreground two-tone Beijing taxi (`shared_car(..., taxi_gold=...)`), sculpted dark-navy
       boxy microvan (`_boxy_microvan`), white compact car & dark sedan behind `y = -47.6` fence.
     - Fine-branched bare winter curb trees (`winter_street_tree(..., fine_branches=True)`)
       placed so both the left LED screen and `"圣熙8号购物中心"` rooftop letters stay clear!
     - 24 shared sedans/SUVs & 54 shared parked e-bikes across the Shengxi 8 south forecourt.
"""
from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import winter_street_tree
from beijing_assets.traffic import car as shared_car
from beijing_assets.traffic import cycle as shared_cycle
from beijing_assets.traffic import palette as traffic_palette
from beijing_assets.traffic import pedestrian as shared_pedestrian

FORECOURT_Z = 0.16


def _leaf_spray(scope, centre, radius, az, rng, twig_mat, leaf_mats, count=11):
    """Feathery open fan of fine shoots & small April spring willow/ash leaf blades."""
    cx, cy, cz = centre
    verts, faces, tones = [], [], []
    phase = rng.random() * tau
    for i in range(count):
        a = phase + i * 2.399 + rng.uniform(-0.32, 0.32)
        u, v = cos(a), sin(a)
        reach = radius * rng.uniform(0.48, 1.04)
        dx = reach * u + 0.14 * radius * cos(az)
        dy = reach * v + 0.14 * radius * sin(az)
        dz = radius * ((i % 4) * 0.22 + rng.uniform(-0.46, -0.08))
        k = len(verts)
        verts.extend(((cx - 0.006 * v, cy + 0.006 * u, cz),
                      (cx + 0.006 * v, cy - 0.006 * u, cz),
                      (cx, cy, cz - 0.006),
                      (cx, cy, cz + 0.006),
                      (cx + dx, cy + dy, cz + dz)))
        faces.extend(((k, k + 1, k + 4), (k + 2, k + 3, k + 4)))
        tones.extend((twig_mat, twig_mat))
        for j in range(5):
            t = (j + rng.uniform(0.18, 0.96)) / 5
            px, py, pz = cx + dx * t, cy + dy * t, cz + dz * t
            b = a + (-1 if j % 2 else 1) * rng.uniform(0.38, 1.42)
            span = radius * rng.uniform(0.18, 0.32)
            slope = rng.uniform(-0.75, 0.62)
            tilt = rng.uniform(-0.62, 0.62)
            ex, ey = span * cos(b), span * sin(b)
            wx, wy = -0.26 * span * sin(b), 0.26 * span * cos(b)
            kb = len(verts)
            for f, w, sag in ((0.0, 0.0, 0.0), (0.36, -0.88, 0.06), (0.54, 0.90, 0.08),
                              (0.76, -0.54, 0.09), (1.0, 0.05, -0.14)):
                verts.append((px + ex * f + wx * w, py + ey * f + wy * w,
                              pz + span * (slope * f + tilt * w * 0.28 + sag)))
            faces.extend(((kb, kb + 1, kb + 2), (kb + 1, kb + 3, kb + 2), (kb + 2, kb + 3, kb + 4)))
            lm = leaf_mats[(i + j) % len(leaf_mats)]
            lm2 = leaf_mats[(i + j + 1) % len(leaf_mats)]
            tones.extend((lm, lm, lm2))
    scope.mesh(verts, faces, tones, smooth=False)


def _spring_ash_willow(scope, rng, bark, twig, leaf_mats, scale=1.0, overhang_west=False):
    """Slender April spring Beijing ash/willow street tree (`QH_01_axis` fresh yellow-green crown)."""
    az = rng.random() * tau
    lean_x = (-0.26 if overhang_west else 0.0) + rng.uniform(-0.14, 0.14)
    lean_y = rng.uniform(-0.12, 0.12)
    h_fork = rng.uniform(2.65, 3.15) * scale
    crotch = (lean_x, lean_y, h_fork)
    scope.cylinder((0.0, 0.0, 0.0), (lean_x * 0.45, lean_y * 0.45, 1.28 * scale),
                   0.155 * scale, bark, 14, r2=0.128 * scale)
    scope.cylinder((lean_x * 0.45, lean_y * 0.45, 1.28 * scale), crotch,
                   0.128 * scale, bark, 12, r2=0.104 * scale)

    n_limbs = 7
    for i in range(n_limbs):
        a = az + i * tau / n_limbs + rng.uniform(-0.20, 0.20)
        joint = (crotch[0] + 0.08 * cos(a), crotch[1] + 0.08 * sin(a),
                 h_fork + (i % 3) * 0.34 * scale)
        if i % 3 > 0:
            scope.cylinder(crotch, joint, 0.100 * scale, bark, 7, r2=0.084 * scale)
        r1 = rng.uniform(1.35, 2.05) * scale
        z1 = joint[2] + rng.uniform(1.55, 2.40) * scale
        bx_bias = -0.65 * scale if (overhang_west and cos(a) < -0.05) else 0.0
        p1 = (joint[0] + r1 * cos(a) + bx_bias, joint[1] + r1 * sin(a), z1)
        scope.cylinder(joint, p1, 0.072 * scale, bark, 6, r2=0.036 * scale)
        _leaf_spray(scope, p1, rng.uniform(0.95, 1.26) * scale, a, rng, twig, leaf_mats, count=14)
        for s in (-1, 1):
            b = a + s * rng.uniform(0.32, 0.72)
            r2 = rng.uniform(1.00, 1.56) * scale
            p2 = (p1[0] + r2 * cos(b) + 0.5 * bx_bias, p1[1] + r2 * sin(b),
                  z1 + rng.uniform(1.15, 1.95) * scale)
            scope.cylinder(p1, p2, 0.034 * scale, twig, 5, r2=0.012 * scale)
            _leaf_spray(scope, p2, rng.uniform(1.02, 1.32) * scale, b, rng, twig, leaf_mats, count=15)
    for kz in (0, 1, 2):
        _leaf_spray(scope, (lean_x, lean_y, h_fork + (1.85 + 1.05 * kz) * scale),
                    1.18 * scale, az + kz * 1.5, rng, twig, leaf_mats, count=14)

    if overhang_west:
        for oy, oz, reach in ((-0.55, 5.25, 4.10), (0.55, 5.85, 4.45), (-1.20, 6.10, 3.70)):
            mid = (-reach * 0.52, oy * 0.6, oz)
            tip = (-reach, oy, oz - 0.28)
            scope.cylinder((crotch[0], crotch[1], h_fork + 0.45), mid, 0.058, bark, 6, r2=0.028)
            scope.cylinder(mid, tip, 0.028, twig, 5, r2=0.010)
            _leaf_spray(scope, mid, 1.08, pi, rng, twig, leaf_mats, count=14)
            _leaf_spray(scope, tip, 1.18, pi, rng, twig, leaf_mats, count=16)


def _boxy_microvan(scope, tp, paint, clear_glass):
    """Sculpted compact dark-blue boxy wagon/MPV (`北斗星`, `QH_01_facade` right foreground behind fence!)."""
    r_w = 0.29
    for ux in (-1.20, 1.20):
        for sv in (-0.74, 0.74):
            scope.cylinder((ux, sv - 0.095, r_w), (ux, sv + 0.095, r_w), r_w, tp["rubber"], 20)
            scope.cylinder((ux, sv - 0.104, r_w), (ux, sv + 0.104, r_w), r_w * 0.62, tp["alloy"], 14)
            scope.cylinder((ux, sv - 0.110, r_w), (ux, sv + 0.110, r_w), r_w * 0.26, tp["bright"], 10)
    # Chassis, distinct stepped hood (`u = 0.95..1.88`) & lower door body (`u = -1.78..1.02`)
    # Set the chassis inboard of the tyre faces and span the circular
    # cut-outs with short sections of folded steel above a dark return.
    scope.box((0., 0., .225), (3.54, 1.20, .135), tp["liner"])
    scope.box((-.38, 0., .766), (2.78, 1.62, .268), paint)
    scope.box((1.38, 0., .721), (.92, 1.58, .178), paint)
    for a, b in ((-1.77, -1.54), (-.86, .86), (1.54, 1.84)):
        scope.box(((a + b) / 2, 0., .462), (b - a, 1.606, .342), paint)
    for x in (-1.20, 1.20):
        for side in (-1, 1):
            last = None
            for j in range(15):
                angle = j * pi / 14
                xx, zz = x + .34 * cos(angle), .29 + .34 * sin(angle)
                face = (xx, side * .803, zz)
                if last:
                    scope.quad(last, face, (xx, side * .803, .634), (last[0], side * .803, .634), paint)
                    scope.beam(last, face, .027, .027, tp["liner"])
                    scope.quad(last, (last[0], side * .59, last[2]), (xx, side * .59, zz), face, tp["liner"])
                last = face
            for j in range(6):
                a = j * pi / 3
                scope.beam((x, side * .852, .29), (x + .164 * cos(a), side * .852, .29 + .164 * sin(a)),
                           .025, .014, tp["bright"])
    scope.box((1.84, 0., .40), (.20, 1.60, .24), paint)
    scope.box((-1.78, 0., .42), (.16, 1.60, .24), paint)
    for sv in (-.815, .815):
        scope.box((0., sv, .36), (1.72, .025, .08), tp["liner"])
        for x in (-.86, .045, .83):
            scope.box((x, sv, .65), (.012, .014, .48), tp["liner"])
    # Low cabin dashboard & seats (leaving upper greenhouse open so clear windows transmit!)
    scope.box((-0.26, 0.0, 0.94), (2.15, 1.34, 0.14), tp["cabin"])
    scope.box((0.68, 0.0, 1.00), (0.34, 1.30, 0.18), tp["cabin"])
    for ux_s in (0.15, -0.78):
        for sv_s in (-0.36, 0.36):
            scope.box((ux_s, sv_s, 1.12), (0.22, 0.42, 0.38), tp["cabin"])
            scope.box((ux_s - 0.04, sv_s, 1.38), (0.10, 0.20, 0.14), tp["liner"])
    # Clear transparent passenger greenhouse (`Z = 0.90..1.66m`)
    gv = (
        (-1.74, -0.78, 0.90), (0.98, -0.77, 0.88), (0.98, 0.77, 0.88), (-1.74, 0.78, 0.90),
        (-1.62, -0.70, 1.64), (0.62, -0.69, 1.64), (0.62, 0.69, 1.64), (-1.62, 0.70, 1.64),
    )
    scope.mesh(gv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), clear_glass)
    # Roof cap, roof rails, A/B/C/D pillars, door handles, mirrors, bright headlamps & grille
    scope.box((-0.50, 0.0, 1.67), (2.30, 1.42, 0.07), paint)
    for sv in (-1.0, 1.0):
        scope.box((-0.52, sv * 0.62, 1.725), (1.95, 0.04, 0.04), tp["liner"])
        scope.beam((0.98, sv * 0.77, 0.88), (0.62, sv * 0.69, 1.64), 0.075, 0.075, paint)
        scope.beam((0.02, sv * 0.78, 0.90), (0.00, sv * 0.70, 1.64), 0.075, 0.055, tp["liner"])
        scope.beam((-0.86, sv * 0.78, 0.90), (-0.84, sv * 0.70, 1.64), 0.075, 0.055, tp["liner"])
        scope.beam((-1.74, sv * 0.78, 0.90), (-1.62, sv * 0.70, 1.64), 0.11, 0.085, paint)
        scope.box((0.76, sv * 0.86, 0.98), (0.12, 0.16, 0.16), paint)
        scope.box((-0.14, sv * 0.82, 0.78), (0.18, 0.025, 0.04), tp["alloy"])
        scope.box((-0.98, sv * 0.82, 0.78), (0.18, 0.025, 0.04), tp["alloy"])
        scope.box((1.84, sv * 0.56, 0.66), (0.12, 0.30, 0.22), tp["lamp"])
        scope.box((1.90, sv * 0.58, 0.40), (0.06, 0.18, 0.10), tp["bright"])
        scope.box((-1.80, sv * 0.66, 0.78), (0.06, 0.16, 0.34), tp["tail"])
    scope.box((1.88, 0.0, 0.64), (0.04, 0.72, 0.18), tp["liner"])
    for kz in (0.59, 0.64, 0.69):
        scope.box((1.90, 0.0, kz), (0.02, 0.68, 0.022), tp["bright"])
    scope.box((1.92, 0.0, 0.40), (0.03, 0.44, 0.13), tp["plate"])


def build_corridor(ir, root):
    rng = Random(70107)
    tp = traffic_palette(ir, "XQ_T_")

    def mat(name, color, kind="plain", rough=.68, metal=0., emit=0.):
        return ir.mat("XQ_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#584f43", "plain", .90),
        "twig": mat("Twig", "#6d6355", "plain", .86),
        "wbark": mat("WinterBark", "#6d655b", "plain", .88),
        "wtig": mat("WinterTwig", "#857c71", "plain", .84),
        "leaf_a": mat("LeafA", "#81a53f", "leaf", .70),
        "leaf_b": mat("LeafB", "#98b94d", "leaf", .68),
        "leaf_c": mat("LeafC", "#688735", "leaf", .73),
        "car_cobalt": mat("CarCobalt", "#28449c", "paint", .23, .36),
        "car_navy": mat("CarNavy", "#233454", "paint", .24, .36),
        "van_glass": mat("VanGlass", "#8ba5b2", "glass", .07, .06),
        "taxi_top": mat("TaxiTop", "#262840", "paint", .26, .28),
        "taxi_dome": mat("TaxiDome", "#f2efe4", "plain", .28, emit=.26),
        "box_yellow": mat("BoxYellow", "#dba426", "paint", .36, .12),
        "box_blue": mat("BoxBlue", "#286eb8", "paint", .36, .12),
    }
    spring_leaves = (mats["leaf_a"], mats["leaf_b"], mats["leaf_c"])

    # =========================================================================
    # 1. XUEQING ROAD APRIL SPRING TREE ROWS (`QH_01_axis` — 2021-04)
    # =========================================================================
    for k in range(32):
        ty = -31.6 + k * 8.6
        is_overhang = k in (4, 5)
        tx = 7.76 if is_overhang else 8.00
        _spring_ash_willow(
            root.child((tx, ty, 0.15)), rng, mats["bark"], mats["twig"], spring_leaves,
            scale=1.10 if is_overhang else rng.uniform(0.95, 1.10),
            overhang_west=is_overhang,
        )

    for k in range(21):
        ty = -26.0 + k * 10.5
        _spring_ash_willow(
            root.child((18.80, ty, 0.15)), rng, mats["bark"], mats["twig"], spring_leaves,
            scale=rng.uniform(1.00, 1.15),
        )

    for k in range(24):
        ty = -26.0 + k * 8.4
        _spring_ash_willow(
            root.child((-14.75, ty, 0.15)), rng, mats["bark"], mats["twig"], spring_leaves,
            scale=rng.uniform(1.00, 1.16),
        )
    for k in range(14):
        ty = -16.0 + k * 11.2
        _spring_ash_willow(
            root.child((-21.05, ty, 0.15)), rng, mats["bark"], mats["twig"], spring_leaves,
            scale=rng.uniform(0.94, 1.08),
        )

    # =========================================================================
    # 2. XUEQING ROAD TRAFFIC, BUS-STOP COMMUTERS & CYCLISTS (`QH_01_axis`)
    # =========================================================================
    southbound_queue = (
        (-5.25, 4.4, tp["charcoal_car"], True),          # Black MPV/SUV right beside camera left!
        (-8.55, 10.8, tp["charcoal_car"], False),        # Dark sedan in middle southbound lane
        (-5.25, 14.8, mats["car_cobalt"], False),        # Signature bright cobalt-blue compact car!
        (-8.55, 22.5, tp["slate"], True),                # Dark crossover SUV
        (-5.25, 25.0, tp["pearl"], True),                # White SUV queued behind blue car
        (-11.85, 28.0, tp["charcoal_car"], True),        # Outer lane dark SUV
        (-5.25, 34.8, tp["pearl"], False),
        (-8.55, 37.0, tp["silver_warm"], False),
        (-5.25, 44.6, tp["slate"], True),
        (-8.55, 48.2, tp["bone"], False),
        (-5.25, 56.0, tp["pearl"], True),
        (-8.55, 65.5, tp["charcoal_car"], False),
        (-5.25, 76.0, tp["silver_warm"], False),
        (-8.55, 86.0, tp["pearl"], False),
    )
    for cx, cy, pmat, is_tall in southbound_queue:
        shared_car(root.child((cx, cy, 0.0), -pi * 0.5), tp, pmat, tall=is_tall)

    # Northbound traffic (`yaw = +pi/2`, showing rear taillights to `Main` & `QH_01_axis`!)
    shared_car(root.child((1.45, 33.5, 0.0), pi * 0.5), tp, tp["red"])
    tx_nb = root.child((-1.78, 52.5, 0.0), pi * 0.5)
    shared_car(tx_nb, tp, mats["taxi_top"], taxi_gold=tp["sun"])
    tx_nb.box((-0.18, 0.0, 1.50), (0.28, 0.62, 0.13), mats["taxi_dome"])
    shared_car(root.child((1.42, 88.0, 0.0), pi * 0.5), tp, tp["pearl"], tall=True)

    # Bus-stop waiting commuters & bike-lane riders (`QH_01_axis` right midground!)
    for idx_c, (px, py, ck, tk, pyaw) in enumerate((
        (13.85, 19.6, "clay", "ink", pi),
        (14.05, 22.8, "sand", "denim", pi * 0.85),
        (13.88, 25.0, "ink", "ink", pi),
        (13.95, 33.6, "sky_shirt", "denim", pi * 1.05),
        (14.80, 39.5, "sage", "ink", pi * 0.5),
    )):
        shared_pedestrian(root.child((px, py, 0.15), pyaw), tp, tp[ck], tp[tk], index=idx_c + 1, winter=False)

    shared_cycle(root.child((11.15, 26.5, 0.0), pi * 0.5), tp, tp["blue"], electric=False, rider=tp["denim"], summer=True)
    shared_cycle(root.child((11.55, 44.0, 0.0), pi * 0.5), tp, tp["silver_warm"], electric=True, rider=tp["clay"], summer=False)

    # =========================================================================
    # 3. SHIBANFANG SOUTH ROAD & SHENGXI 8 FORECOURT (`QH_01_facade` — 2023-01)
    # =========================================================================
    # 3A. Foreground Westbound Traffic (`yaw = pi`, facing -X West) right behind `y = -47.6` fence!
    tx_wb = root.child((98.2, -43.9, 0.0), pi)
    shared_car(tx_wb, tp, mats["taxi_top"], taxi_gold=tp["sun"])
    tx_wb.box((-0.18, 0.0, 1.50), (0.28, 0.62, 0.13), mats["taxi_dome"])
    tx_wb.box((-0.18, 0.0, 1.55), (0.30, 0.22, 0.05), mats["box_blue"])
    _boxy_microvan(root.child((113.2, -44.8, 0.0), pi), tp, mats["car_navy"], mats["van_glass"])
    shared_car(root.child((114.2, -42.1, 0.0), pi + 0.07), tp, tp["pearl"])
    shared_car(root.child((120.2, -44.9, 0.0), pi), tp, tp["slate"])
    shared_car(root.child((64.0, -51.4, 0.0), 0.0), tp, tp["silver_warm"])
    shared_car(root.child((144.0, -44.6, 0.0), pi), tp, tp["charcoal_car"])

    # 3B. Fine-Branched Bare Winter Deciduous Curb Trees along North Curb (`y = -38.75`, Z = 0.16m)
    # Scaled so twig crowns sit naturally around Z = 13.5..14.8 m below the Z = 19.25 m parapet!
    for tx_w, sc_w in ((30.5, .83), (61.5, .96), (75.5, .84), (83.2, 1.03),
                       (91.2, .97), (99.8, 1.06), (115.1, .87), (130.4, 1.02),
                       (143.6, .89), (154., 1.06), (166.5, .82)):
        tree = root.child((tx_w, -39.02, .16), rng.random() * tau)
        tree.cylinder((0., 0., -.01), (0., 0., .016), .56, mats["wbark"], 16)
        winter_street_tree(tree, rng, mats["wbark"], mats["wtig"], scale=sc_w, fine_branches=True)

    # Interrupted bicycle clusters. Keep the access carpet, flag plinth,
    # vent, booth, kiosk, sign and the frontage footpath free.
    eb_paints = (tp["charcoal_car"], mats["car_navy"], tp["pearl"], tp["maroon"], tp["slate"], tp["blue"])
    for base, n, row in ((40., 11, -36.2), (60., 8, -35.9), (80., 7, -36.2),
                         (89., 9, -35.85), (98.7, 4, -36.2), (113.5, 5, -36.15),
                         (122., 9, -35.9), (136., 6, -36.22), (148., 8, -35.85)):
        for k in range(n):
            ex = base + k * 1.03 + rng.uniform(-.045, .045)
            yaw = rng.choice((pi * .5, -pi * .5)) + rng.uniform(-.31, .31)
            bike = root.child((ex, row + rng.uniform(-.24, .21), FORECOURT_Z), yaw)
            electric = rng.random() < .76
            shared_cycle(bike, tp, rng.choice(eb_paints), electric=electric)
            if not electric:
                continue
            for side in (-1, 1):
                pole = (.39, side * .29, rng.uniform(1.18, 1.24))
                bike.cylinder((.321, side * .192, .997), pole, .011, tp["alloy"], 6)
                bike.box(pole, (.041, .128, .081), tp["ink"])
            if rng.random() < .38:
                bike.box((-.56, 0., .84), (.34, .36, .28), rng.choice((mats["box_yellow"], mats["box_blue"], tp["ink"])))
                bike.box((-.56, 0., .99), (.36, .38, .03), tp["ink"])

    park_paints = (tp["pearl"], tp["charcoal_car"], tp["silver_warm"], tp["slate"], tp["bone"], mats["car_navy"])
    for row, centers in ((-31.90, (40.5,43.5,49.5,58.5,61.5,64.5,76.5,79.5,91.5,94.5,124.5,127.5,139.5,148.5)),
                         (-25.15, (46.5,49.5,52.5,67.5,70.5,85.5,88.5,91.5,118.5,130.5,133.5,151.5,154.5))):
        for x in centers:
            yaw = rng.choice((pi/2, -pi/2)) + rng.uniform(-.073, .073)
            shared_car(root.child((x + rng.uniform(-.14,.14), row + rng.uniform(-.17,.17), FORECOURT_Z), yaw),
                       tp, rng.choice(park_paints), tall=rng.random() < .44)

    # Winter shoppers walking across Shengxi 8 South Forecourt plaza
    for idx_p, (sx_p, sy_p, py_w, ck) in enumerate((
        (96.5, -24.2, 0.2, "ink"),
        (106.2, -23.5, 1.5, "clay"),
        (109.4, -26.8, -1.4, "slate"),
        (122.5, -23.8, 3.0, "sand"),
    )):
        shared_pedestrian(root.child((sx_p, sy_p, FORECOURT_Z), py_w),
                          tp, tp[ck], tp["denim" if idx_p % 2 else "ink"], index=idx_p + 1, winter=True)
