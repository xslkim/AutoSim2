"""Zhichun Road (A02) street trees, scooter riders, municipal pickup, express tricycle & traffic.

Reuses shared `beijing_assets.traffic` and `beijing_assets.foliage` assets while keeping
bespoke hero utility vehicles (municipal engineering pickup, white box mini-truck, and
blue-cab white-box express delivery tricycle) upgraded to match shared asset craft.
"""
from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import summer_sophora, winter_street_tree
from beijing_assets.traffic import car as shared_car
from beijing_assets.traffic import cycle as shared_cycle
from beijing_assets.traffic import palette as traffic_palette
from beijing_assets.traffic import pedestrian as shared_pedestrian


def _smoothstep(t):
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    return t * t * (3.0 - 2.0 * t)


def _service_road_z(x):
    if x <= 8.0:
        return 0.0
    if x < 24.0:
        return -0.25 * _smoothstep((x - 8.0) / 16.0)
    if x <= 56.0:
        return -0.25
    if x < 92.0:
        return -0.25 + 0.80 * _smoothstep((x - 56.0) / 36.0)
    return 0.55 + 0.14 * _smoothstep((x - 92.0) / 70.0)


def _main_road_z(x):
    if x <= 48.0:
        return -0.55
    if x < 78.0:
        return -0.55 + 1.08 * _smoothstep((x - 48.0) / 30.0)
    return 0.53 + 0.14 * _smoothstep((x - 78.0) / 64.0)


def _wheel_pair(scope, ux, half_w, r_w, tire_mat, rim_mat, hub_mat, dual=False):
    for sv in (-half_w, half_w):
        w_thick = 0.18 if dual else 0.105
        scope.cylinder((ux, sv - w_thick, r_w), (ux, sv + w_thick, r_w), r_w, tire_mat, 20)
        scope.cylinder((ux, sv - w_thick - 0.008, r_w), (ux, sv + w_thick + 0.008, r_w), r_w * 0.58, rim_mat, 14)
        scope.cylinder((ux, sv - w_thick - 0.015, r_w), (ux, sv + w_thick + 0.015, r_w), r_w * 0.24, hub_mat, 10)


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
    scope.box((-0.02, 0.0, z1 + 0.024), (len_t + 0.04, wid_t + 0.04, 0.052), body_mat)
    for sv in (-1, 1):
        scope.beam((hb, sv * wb, z0), (ht, sv * wt, z1), 0.068, 0.068, body_mat)
        scope.beam((0.04, sv * wb, z0), (0.02, sv * wt, z1), 0.075, 0.045, inner_mat)
        scope.beam((-hb, sv * wb, z0), (-ht, sv * wt, z1), 0.085, 0.075, body_mat)


def _municipal_yellow_pickup(scope, mats):
    """Yellow municipal engineering pickup truck with amber roof lightbar, rack & striped tailgate."""
    scope.box((0.0, 0.0, 0.25), (4.78, 1.66, 0.14), mats["dark_metal"])
    # Double-cab body & front tapered hood
    scope.box((0.68, 0.0, 0.58), (3.24, 1.82, 0.54), mats["eng_yellow"])
    scope.box((2.32, 0.0, 0.52), (0.28, 1.72, 0.42), mats["eng_yellow"])
    # Open rear cargo bed walls & dark bed liner
    scope.box((-1.62, 0.0, 0.44), (1.76, 1.76, 0.12), mats["dark_metal"])
    for sv in (-0.85, 0.85):
        scope.box((-1.62, sv, 0.68), (1.78, 0.12, 0.42), mats["eng_yellow"])
    scope.box((-2.46, 0.0, 0.66), (0.10, 1.80, 0.42), mats["eng_yellow"])
    # Orange safety cones & toolbox inside pickup bed
    scope.box((-1.05, 0.0, 0.64), (0.48, 1.42, 0.32), mats["dark_metal"])
    for cy_cone in (-0.42, 0.36):
        scope.cylinder((-1.85, cy_cone, 0.50), (-1.85, cy_cone, 0.98), 0.13, mats["red_stripe"], 10, r2=0.035)
        scope.cylinder((-1.85, cy_cone, 0.68), (-1.85, cy_cone, 0.79), 0.088, mats["white_box"], 10, r2=0.065)

    # Double-cab greenhouse & side mirrors
    _sedan_greenhouse(scope.child((0.36, 0.0, 0.0)), 1.98, 1.54, 1.70, 1.52, 0.85, 1.56,
                      mats["eng_yellow"], mats["car_glass"], mats["cabin_dark"])
    for sv in (-1, 1):
        scope.box((1.05, sv * 0.97, 1.02), (0.12, 0.18, 0.13), mats["dark_metal"])

    # Steel roll-bar gantry & amber roof warning lightbar
    for sv in (-0.75, 0.75):
        scope.cylinder((-0.80, sv, 0.86), (-0.80, sv, 1.66), 0.032, mats["alloy"], 8)
        scope.box((-1.62, sv, 0.93), (1.68, 0.055, 0.10), mats["alloy"])
    scope.beam((-0.80, -0.75, 1.64), (-0.80, 0.75, 1.64), 0.055, 0.055, mats["alloy"])
    scope.box((0.28, 0.0, 1.65), (0.30, 1.18, 0.10), mats["amber_bar"])
    scope.box((0.28, 0.0, 1.65), (0.32, 0.24, 0.11), mats["white_box"])

    # Striped hazard tailgate, commercial registration plate & lamps (matching ZGC_detail_02!)
    for k in range(9):
        yk = -0.72 + k * 0.18
        m_stripe = mats["red_stripe"] if k % 2 == 0 else mats["eng_yellow"]
        scope.box((-2.515, yk, 0.73), (0.022, 0.17, 0.22), m_stripe)
    scope.box((-2.518, 0.0, 0.52), (0.024, 0.46, 0.14), mats["eng_yellow"])
    scope.box((-2.52, 0.0, 0.35), (0.05, 1.78, 0.11), mats["dark_metal"])
    for sv in (-0.78, 0.78):
        scope.box((-2.50, sv, 0.65), (0.06, 0.16, 0.34), mats["taillight"])
        scope.box((2.44, sv, 0.60), (0.06, 0.34, 0.18), mats["headlight"])
    _wheel_pair(scope, -1.48, 0.83, 0.36, mats["tire"], mats["alloy"], mats["dark_metal"])
    _wheel_pair(scope, 1.48, 0.83, 0.36, mats["tire"], mats["alloy"], mats["dark_metal"])


def _white_box_minitruck(scope, mats):
    """White box delivery mini-truck entering the underpass portal ahead (ZGC_04_axis center!)."""
    scope.box((0.0, 0.0, 0.26), (4.42, 1.58, 0.14), mats["dark_metal"])
    scope.box((1.50, 0.0, 0.66), (1.34, 1.66, 0.64), mats["white_box"])
    _sedan_greenhouse(scope.child((1.44, 0.0, 0.0)), 1.22, 0.94, 1.56, 1.44, 0.98, 1.74,
                      mats["white_box"], mats["car_glass"], mats["cabin_dark"])
    # White insulated cargo box with aluminum corner extrusions & rear door hardware
    scope.box((-0.74, 0.0, 1.34), (3.06, 1.74, 1.84), mats["white_box"])
    for sx in (-2.27, 0.79):
        for sy in (-0.87, 0.87):
            scope.box((sx, sy, 1.34), (0.05, 0.05, 1.85), mats["alloy"])
    scope.box((-2.285, 0.0, 1.34), (0.02, 0.035, 1.78), mats["alloy"])
    for sy_bar in (-0.34, 0.34):
        scope.cylinder((-2.29, sy_bar, 0.52), (-2.29, sy_bar, 2.18), 0.014, mats["alloy"], 8)
    # Yellow lower reflective band + blue oval courier badge on rear door (ZGC_detail_02!)
    scope.box((-2.288, 0.0, 0.58), (0.018, 1.66, 0.22), mats["eng_yellow"])
    scope.cylinder((-2.28, 0.0, 1.50), (-2.30, 0.0, 1.50), 0.23, mats["express_blue"], 18)
    scope.text_3d("货运", (-2.302, 0.0, 1.50), 0.14, mats["white_box"],
                  local_yaw=-pi * 0.5, max_width=0.32, depth=0.012)
    scope.box((-2.295, 0.0, 0.36), (0.04, 0.44, 0.13), mats["blue_plate"])
    for sv in (-0.70, 0.70):
        scope.box((-2.28, sv, 0.41), (0.05, 0.26, 0.11), mats["taillight"])
    _wheel_pair(scope, -1.36, 0.72, 0.33, mats["tire"], mats["alloy"], mats["dark_metal"], dual=True)
    _wheel_pair(scope, 1.42, 0.74, 0.33, mats["tire"], mats["alloy"], mats["dark_metal"])


def _express_tricycle(scope, mats):
    """Blue-cab white-box 3-wheel express delivery tricycle (`快递三轮车`) in ZGC_04_facade & detail_03."""
    scope.cylinder((1.34, -0.055, 0.26), (1.34, 0.055, 0.26), 0.26, mats["tire"], 18)
    scope.cylinder((1.34, -0.064, 0.26), (1.34, 0.064, 0.26), 0.15, mats["alloy"], 12)
    for sv in (-0.56, 0.56):
        scope.cylinder((-0.78, sv - 0.06, 0.27), (-0.78, sv + 0.06, 0.27), 0.27, mats["tire"], 18)
        scope.cylinder((-0.78, sv - 0.07, 0.27), (-0.78, sv + 0.07, 0.27), 0.16, mats["alloy"], 12)
        scope.box((-1.42, sv * 0.85, 0.28), (0.03, 0.24, 0.22), mats["cabin_dark"])

    # Royal-blue front cowl, curved mudguard, windshield & roof canopy
    scope.box((0.0, 0.0, 0.34), (2.72, 1.12, 0.10), mats["dark_metal"])
    scope.box((1.32, 0.0, 0.54), (0.34, 0.22, 0.10), mats["express_blue"])
    scope.box((0.96, 0.0, 0.62), (0.70, 1.04, 0.52), mats["express_blue"])
    scope.cylinder((1.30, 0.0, 0.72), (1.34, 0.0, 0.72), 0.075, mats["headlight"], 12)
    for sv in (-1, 1):
        scope.beam((1.16, sv * 0.48, 0.88), (0.86, sv * 0.46, 1.56), 0.055, 0.055, mats["express_blue"])
        scope.beam((0.46, sv * 0.48, 0.62), (0.46, sv * 0.46, 1.56), 0.045, 0.045, mats["express_blue"])
    scope.quad((1.15, -0.45, 0.88), (1.15, 0.45, 0.88),
               (0.87, 0.43, 1.54), (0.87, -0.43, 1.54), mats["car_glass"])
    scope.box((0.72, 0.0, 1.58), (0.62, 1.02, 0.06), mats["express_blue"])
    scope.box((0.62, 0.0, 0.68), (0.38, 0.78, 0.14), mats["cabin_dark"])

    # Crisp white cargo box (x in [-1.44, +0.36], y in [-0.62, +0.62], Z = 0.42..1.72m)
    scope.box((-0.54, 0.0, 1.07), (1.80, 1.24, 1.30), mats["white_box"])
    for sx in (-1.44, 0.36):
        for sy in (-0.62, 0.62):
            scope.box((sx, sy, 1.07), (0.045, 0.045, 1.31), mats["alloy"])
    scope.box((-1.445, 0.0, 1.07), (0.02, 0.035, 1.26), mats["alloy"])
    for dz in (-0.42, 0.42):
        scope.box((-1.45, -0.58, 1.07 + dz), (0.025, 0.08, 0.04), mats["dark_metal"])
        scope.box((-1.45, 0.58, 1.07 + dz), (0.025, 0.08, 0.04), mats["dark_metal"])

    # Red reflective waist stripe + lower blue courier stripe around cargo box (ZGC_detail_03!)
    scope.box((-0.54, 0.626, 1.02), (1.76, 0.015, 0.052), mats["red_stripe"])
    scope.box((-0.54, -0.626, 1.02), (1.76, 0.015, 0.052), mats["red_stripe"])
    scope.box((-1.448, 0.0, 1.02), (0.015, 1.20, 0.052), mats["red_stripe"])

    for sy in (-0.31, 0.31):
        scope.cylinder((-1.442, sy, 1.36), (-1.456, sy, 1.36), 0.16, mats["express_blue"], 16)
        scope.text_3d("快递", (-1.457, sy, 1.36), 0.11, mats["white_box"],
                      local_yaw=-pi * 0.5, max_width=0.23, depth=0.012)
        scope.box((-1.448, sy, 0.78), (0.015, 0.42, 0.085), mats["express_blue"])
    scope.cylinder((-0.54, 0.622, 1.36), (-0.54, 0.636, 1.36), 0.18, mats["express_blue"], 16)
    scope.text_3d("快递", (-0.54, 0.637, 1.36), 0.12, mats["white_box"],
                  local_yaw=pi, max_width=0.26, depth=0.012)
    scope.box((-0.54, 0.626, 0.78), (0.96, 0.015, 0.095), mats["express_blue"])


def _leaf_spray(scope, centre, radius, az, rng, twig_mat, leaf_mats, count=10):
    """Open folded pentagonal leaf-blade spray for early-spring budding crowns."""
    cx, cy, cz = centre
    verts, faces, tones = [], [], []
    phase = rng.random() * tau
    for i in range(count):
        a = phase + i * 2.399 + rng.uniform(-0.30, 0.30)
        u, v = cos(a), sin(a)
        reach = radius * rng.uniform(0.48, 1.04)
        dx = reach * u + 0.12 * radius * cos(az)
        dy = reach * v + 0.12 * radius * sin(az)
        dz = radius * ((i % 3) * 0.26 + rng.uniform(-0.38, -0.06))
        k = len(verts)
        verts.extend(((cx - 0.007 * v, cy + 0.007 * u, cz),
                      (cx + 0.007 * v, cy - 0.007 * u, cz),
                      (cx, cy, cz - 0.007),
                      (cx, cy, cz + 0.007),
                      (cx + dx, cy + dy, cz + dz)))
        faces.extend(((k, k + 1, k + 4), (k + 2, k + 3, k + 4)))
        tones.extend((twig_mat, twig_mat))
        n_blades = 5
        for j in range(n_blades):
            t = (j + rng.uniform(0.20, 0.95)) / n_blades
            px, py, pz = cx + dx * t, cy + dy * t, cz + dz * t
            b = a + (-1 if j % 2 else 1) * rng.uniform(0.40, 1.42)
            span = radius * rng.uniform(0.22, 0.38)
            slope = rng.uniform(-0.55, 0.65)
            tilt = rng.uniform(-0.68, 0.68)
            ex, ey = span * cos(b), span * sin(b)
            wx, wy = -0.30 * span * sin(b), 0.30 * span * cos(b)
            kb = len(verts)
            for f, w, sag in ((0.0, 0.0, 0.0), (0.36, -0.88, 0.07), (0.54, 0.90, 0.09),
                              (0.76, -0.54, 0.10), (1.0, 0.05, -0.14)):
                verts.append((px + ex * f + wx * w, py + ey * f + wy * w,
                              pz + span * (slope * f + tilt * w * 0.30 + sag)))
            faces.extend(((kb, kb + 1, kb + 2), (kb + 1, kb + 3, kb + 2), (kb + 2, kb + 3, kb + 4)))
            lm = leaf_mats[(i + j) % len(leaf_mats)]
            lm2 = leaf_mats[(i + j + 1) % len(leaf_mats)]
            tones.extend((lm, lm, lm2))
    scope.mesh(verts, faces, tones, smooth=False)


def _spring_sapling_tree(scope, rng, bark, twig, leaf_mats, slender=False, lush=False, leaning=False):
    """Slender early-spring budding ash/sophora tree (ZGC_04_facade & ZGC_detail_03)."""
    r_base = 0.076 if slender else rng.uniform(0.115, 0.148)
    lean_x = 1.18 if leaning else (-0.34 if slender else rng.uniform(-0.18, 0.18))
    lean_y = 0.16 if slender else rng.uniform(-0.16, 0.16)
    h_fork = 4.25 if slender else rng.uniform(3.25, 3.85)
    mid = (lean_x * 0.48, lean_y * 0.48, h_fork * 0.52)
    top = (lean_x, lean_y, h_fork)
    scope.cylinder((0.0, 0.0, 0.0), mid, r_base, bark, 8, r2=r_base * 0.82)
    scope.cylinder(mid, top, r_base * 0.82, bark, 8, r2=r_base * 0.64)
    n_limbs = 4 if slender else (8 if lush else 6)
    base_a = rng.random() * tau
    for i in range(n_limbs):
        a = base_a + i * tau / n_limbs + rng.uniform(-0.22, 0.22)
        joint = top
        if i % 3 > 0:
            joint = (top[0] + 0.16 * cos(a), top[1] + 0.16 * sin(a), h_fork + (i % 3) * 0.38)
            scope.cylinder(top, joint, r_base * 0.62, bark, 7, r2=r_base * 0.48)
        r1 = rng.uniform(0.95, 1.45) if slender else rng.uniform(1.45, 2.65)
        z1 = joint[2] + rng.uniform(1.65, 2.50)
        p1 = (joint[0] + r1 * cos(a), joint[1] + r1 * sin(a), z1)
        scope.cylinder(joint, p1, r_base * 0.48, bark, 6, r2=0.030)
        if not slender:
            _leaf_spray(scope, p1, rng.uniform(0.58, 0.82) * (1.30 if lush else 1.0),
                        a, rng, twig, leaf_mats, count=12 if lush else 8)
        for s in (-1, 1):
            b = a + s * rng.uniform(0.30, 0.72)
            r2 = rng.uniform(0.85, 1.45)
            p2 = (p1[0] + r2 * cos(b), p1[1] + r2 * sin(b), z1 + rng.uniform(1.30, 2.15))
            scope.cylinder(p1, p2, 0.028, twig, 5, r2=0.010)
            for s2 in (-1, 0, 1):
                c_ang = b + s2 * rng.uniform(0.28, 0.58)
                length = rng.uniform(.38, .96)
                p3 = (p2[0] + length * cos(c_ang), p2[1] + length * sin(c_ang), p2[2] + rng.uniform(.38, 1.13))
                scope.cylinder(p2, p3, 0.010, twig, 4, r2=0.004)
                # April shoots fork around the leader. Keep bare gaps over
                # the tea shop, with more buds on the older trees to the east.
                for side in (-1, 1):
                    d = c_ang + side * rng.uniform(.42, 1.27)
                    tip = (p3[0] + .32 * cos(d), p3[1] + .32 * sin(d), p3[2] + rng.uniform(.19, .60))
                    scope.cylinder(p3, tip, .004, twig, 3, r2=.0016)
                    if rng.random() < (.65 if lush else .20):
                        _leaf_spray(scope, tip, rng.uniform(.28, .54), d, rng, twig, leaf_mats, count=4)
            spray_r = rng.uniform(0.34, 0.48) if slender else rng.uniform(0.60, 0.90) * (1.35 if lush else 1.0)
            spray_n = 4 if slender else (14 if lush else 10)
            _leaf_spray(scope, p2, spray_r, b, rng, twig, leaf_mats, count=spray_n)


def _park_scooter(slot, tp, paint, style):
    """Accessories are mounted in the shared bike's forward +X frame."""
    shared_cycle(slot, tp, paint, electric=True)
    for sign in ((1,) if style == 1 else (-1, 1)):
        anchor = (.321, sign * .17, .998)
        end = (.405, sign * .295, 1.185 + .024 * (style % 3))
        slot.cylinder(anchor, end, .011, tp["alloy"], 6)
        slot.cylinder(end, (end[0], end[1], end[2] + .044), .012, tp["ink"], 6)
        c = slot.child((end[0], end[1], end[2] + .049), -.29 * sign)
        c.box((0., 0., 0.), (.041, .112, .077), tp["ink"])
        c.box((-.022, 0., 0.), (.007, .098, .059), tp["silver_warm"])
    if style in (1, 3):
        # Open wire basket below the headlamp.
        slot.box((.601, 0., .54), (.289, .357, .016), tp["ink"])
        for z in (.605, .683, .776):
            slot.box((.748, 0., z), (.011, .365, .011), tp["ash"])
            for side in (-.178, .178):
                slot.box((.601, side, z), (.297, .011, .011), tp["ash"])
        for k in range(-3, 4):
            slot.box((.748, k * .059, .658), (.008, .008, .236), tp["ink"])
        for side in (-.178, .178):
            for x in (.46, .56, .66):
                slot.box((x, side, .658), (.009, .009, .239), tp["ink"])
    if style in (0, 3):
        for y in (-.124, .124):
            slot.beam((-.39, y, .595), (-.68, y, .79), .022, .023, tp["alloy"])
        slot.box((-.586, 0, .90), (.372, .394, .243), paint)
        slot.box((-.586, 0, 1.024), (.389, .402, .039), tp["ink"])
        slot.box((-.775, 0, .955), (.011, .298, .046), tp["maroon"])


def build_corridor(ir, root):
    rng = Random(20413)
    tp = traffic_palette(ir, "ZC_T_")

    def mat(name, color, kind="plain", rough=.65, metal=0., emit=0.):
        return ir.mat("ZC_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#4d443a", "plain", .90),
        "twig": mat("Twig", "#5f5549", "plain", .86),
        "bud_a": mat("BudA", "#759044", "leaf", .72),
        "bud_b": mat("BudB", "#8ca652", "leaf", .70),
        "bud_c": mat("BudC", "#597336", "leaf", .74),
        "eng_yellow": mat("EngYellow", "#d89c22", "paint", .30, .16),
        "amber_bar": mat("AmberBar", "#e8941e", "plain", .28, emit=.55),
        "white_box": mat("WhiteBox", "#e3e1da", "paint", .32, .12),
        "express_blue": mat("ExpressBlue", "#1b4a86", "paint", .32, .18),
        "blue_plate": mat("BluePlate", "#1e5194", "paint", .40, .10),
        "red_stripe": mat("RedStripe", "#b82825", "paint", .34, .10),
        "car_glass": mat("CarGlass", "#263842", "glass", .08, .08),
        "cabin_dark": mat("CabinDark", "#21252a", "plain", .78),
        "dark_metal": mat("DarkMetal", "#2f343a", "metal", .44, .48),
        "alloy": mat("Alloy", "#a3a8ad", "metal", .31, .64),
        "tire": mat("Tire", "#222427", "plain", .82),
        "headlight": mat("Headlight", "#ece8dc", "plain", .28, emit=.35),
        "taillight": mat("Taillight", "#be2420", "paint", .25, .10, emit=.35),
        "food_pink": mat("FoodPink", "#c43b5a", "paint", .38, .08),
        "bike_cyan": mat("BikeCyan", "#289496", "paint", .34, .16),
    }
    leaf_mats = (mats["bud_a"], mats["bud_b"], mats["bud_c"])

    # =========================================================================
    # 1. EAST VIADUCT SECTOR (ZGC_04_axis & ZGC_detail_02 — 2023-01 Winter)
    # =========================================================================
    # Fine-branched winter trees atop the south retaining wall terrace (Z = 4.10m, top-right!)
    winter_street_tree(root.child((17.8, -8.85, 4.10), 0.35), rng,
                       mats["bark"], mats["twig"], scale=1.22, fine_branches=True)
    winter_street_tree(root.child((9.2, -9.85, 4.10), 1.15), rng,
                       mats["bark"], mats["twig"], scale=1.08, fine_branches=True)
    winter_street_tree(root.child((22.4, -12.8, 4.95), 2.10), rng,
                       mats["bark"], mats["twig"], scale=1.16, fine_branches=True)

    # Two eastbound seated winter e-bike riders (center foreground of ZGC_04_axis!)
    r1 = root.child((10.9, 0.52, _service_road_z(10.9)), 0.02)
    shared_cycle(r1, tp, tp["charcoal_car"], electric=True, rider=tp["ink"], summer=False)
    r1.box((-0.62, 0.0, 0.88), (0.34, 0.38, 0.28), tp["ink"])
    for sv in (-0.25, 0.25):
        r1.box((-0.34, sv, 0.50), (0.36, 0.13, 0.26), tp["ink"])

    r2 = root.child((12.7, -1.12, _service_road_z(12.7)), -0.02)
    shared_cycle(r2, tp, tp["slate"], electric=True, rider=tp["denim"], summer=False)
    r2.box((-0.60, 0.0, 0.86), (0.32, 0.34, 0.24), tp["liner"])

    # Yellow municipal engineering pickup truck parked at right curb (18.6, -2.55)
    _municipal_yellow_pickup(root.child((18.6, -2.55, _service_road_z(18.6)), 0.01), mats)

    # White box delivery mini-truck entering the underpass portal ahead (24.6, 0.35)
    _white_box_minitruck(root.child((24.6, 0.35, _service_road_z(24.6)), 0.0), mats)

    # Distant cars & winter pedestrians on the sunlit rising eastern service-road exit ramp
    shared_car(root.child((62.0, -0.4, _service_road_z(62.0)), 0.0), tp, tp["charcoal_car"])
    shared_car(root.child((86.0, 0.6, _service_road_z(86.0)), 0.02), tp, tp["silver_warm"], tall=True)
    shared_car(root.child((112.0, -0.9, _service_road_z(112.0)), 0.0), tp, tp["pearl"])
    shared_pedestrian(root.child((58.5, -5.1, 0.22), 0.05), tp, tp["ink"], tp["denim"], index=1, winter=True)
    shared_pedestrian(root.child((68.5, -5.3, _service_road_z(68.5) + 0.18), 0.0),
                      tp, tp["slate"], tp["ink"], index=3, winter=True)
    shared_pedestrian(root.child((73.0, -4.9, _service_road_z(73.0) + 0.18), 3.1),
                      tp, tp["clay"], tp["ink"], index=5, winter=True)

    # Clustered shared bicycles & winter pedestrians on right sidewalk (Z = +0.15m)
    for bx, by, byaw, bmat, is_eb in (
        (15.7, -4.68, -0.78, tp["sun"], False),
        (16.5, -4.88, -0.48, mats["bike_cyan"], False),
        (17.3, -5.18, -0.95, tp["pearl"], True),
        (18.3, -5.42, -1.15, tp["sun"], False),
        (19.5, -5.32, -0.62, mats["bike_cyan"], False),
        (21.1, -5.42, -1.05, tp["pearl"], False),
        (22.5, -5.22, -0.82, tp["sun"], False),
    ):
        shared_cycle(root.child((bx, by, 0.15), byaw), tp, bmat, electric=is_eb)
    shared_pedestrian(root.child((17.5, -5.58, 0.15), -1.35),
                      tp, tp["sand"], tp["ink"], index=2, stride=0.04, winter=True)
    shared_pedestrian(root.child((23.2, -5.38, 0.15), 0.12),
                      tp, tp["ink"], tp["denim"], index=4, stride=0.08, winter=True)

    # Sunken North Main Road traffic (maroon/red sedan, silver sedan, white SUV, sunlit ramp cars!)
    shared_car(root.child((9.2, 9.55, _main_road_z(9.2)), 0.0), tp, tp["silver_warm"])
    shared_car(root.child((12.8, 6.65, _main_road_z(12.8)), 0.0), tp, tp["red"])
    shared_car(root.child((26.8, 7.15, _main_road_z(26.8)), 0.0), tp, tp["pearl"], tall=True)
    shared_car(root.child((67.0, 6.95, _main_road_z(67.0)), 0.03), tp, tp["pearl"])
    shared_car(root.child((77.5, 9.85, _main_road_z(77.5)), 0.03), tp, tp["silver_warm"], tall=True)
    shared_car(root.child((90.5, 7.10, _main_road_z(90.5)), 0.02), tp, tp["charcoal_car"])

    # =========================================================================
    # 2. WEST OLD-BUILDING SECTOR (ZGC_04_facade & ZGC_detail_03 — 2021-04 Spring)
    # =========================================================================
    # The oblique trunk in the western reverse view is a separate tree.
    for idx, px in enumerate((-275.0, -264.8, -253.5, -241.5, -229.0, -216.0, -286.8)):
        _spring_sapling_tree(root.child((px, -2.75, 0.145)), rng,
                             mats["bark"], mats["twig"], leaf_mats,
                             slender=(idx == 0), lush=(2 <= idx <= 5), leaning=(idx == 6))

    # Black commuter bicycle leaning beside foreground right tree pit (-274.8, -2.62)
    shared_cycle(root.child((-274.8, -2.62, 0.15), 2.42), tp, tp["ink"], electric=False, basket=False)

    # Signature blue-cab white-box 3-wheel express delivery tricycle (`快递三轮车`) in front of gap!
    _express_tricycle(root.child((-269.85, -5.89, 0.154), 0.09), mats)

    # Delivery rider on service road on far left of ZGC_04_facade & curb-parked e-bikes
    d_rider = root.child((-268.2, 1.15, 0.0), 0.10)
    shared_cycle(d_rider, tp, tp["charcoal_car"], electric=True, rider=tp["ink"], summer=False)
    d_rider.box((-0.62, 0.0, 0.92), (0.44, 0.46, 0.36), mats["food_pink"])

    for ex, ey, eyaw, emat, style in (
        (-273.41, -2.86, 1.34, tp["charcoal_car"], 3),
        (-272.27, -2.78, -1.96, tp["slate"], 1),
        (-267.92, -2.79, -.72, tp["ink"], 0),
        (-266.04, -2.90, 1.88, tp["silver_warm"], 2),
    ):
        _park_scooter(root.child((ex, ey, .154), eyaw), tp, emat, style)

    # Row of parked commuter e-bikes & bicycles along y = -5.85 in front of courtyard boxwood hedge
    eb_paints = (tp["charcoal_car"], tp["slate"], tp["maroon"], tp["blue"], tp["pearl"])
    park = Random(41028)
    for start, count in ((-295.0, 5), (-288.4, 7), (-279.1, 5),
                         (-273.4, 2), (-266.32, 4), (-260.9, 3)):
        for k in range(count):
            ux = start + k * 1.00 + park.uniform(-.04, .04)
            yaw = park.uniform(-1.74, -1.28) + (pi if park.random() < .38 else 0.)
            slot = root.child((ux, park.uniform(-6.23, -5.85), .154), yaw)
            paint, electric = park.choice(eb_paints), park.random() < .81
            if electric and k % 3 != 2:
                _park_scooter(slot, tp, paint, k % 4)
            else:
                shared_cycle(slot, tp, paint, electric=electric)

    # Parked SUVs & sedans behind the courtyard boxwood hedge (y = -11.2, Z = +0.15m)
    shared_car(root.child((-281.5, -11.15, 0.15), -1.52), tp, tp["pearl"], tall=True)
    shared_car(root.child((-274.2, -11.25, 0.15), -1.55), tp, tp["charcoal_car"], tall=True)
    shared_car(root.child((-267.0, -11.10, 0.15), 0.08), tp, tp["slate"], tall=True)
    shared_car(root.child((-260.4, -11.35, 0.15), 0.14), tp, tp["pearl"], tall=False)
    shared_car(root.child((-252.8, -10.85, 0.22), 0.18), tp, tp["champagne"], tall=True)
    shared_car(root.child((-239.0, -11.20, 0.15), 1.48), tp, tp["pearl"], tall=False)

    # Sidewalk pedestrians (woman in black coat with brown tote bag walking right of tricycle!)
    shared_pedestrian(root.child((-272.4, -4.25, 0.15), 2.96),
                      tp, tp["ink"], tp["cotton"], index=5, stride=0.09, winter=False)
    shared_pedestrian(root.child((-258.5, -4.33, 0.154), 0.28),
                      tp, tp["sage"], tp["denim"], index=1, stride=0.10, winter=False)
    shared_pedestrian(root.child((-245.2, -7.20, 0.15), 1.45),
                      tp, tp["sand"], tp["ink"], index=3, stride=0.08, winter=False)

    # Tall sunlit spring courtyard trees filling the gap between the 12F & 9F buildings (Z=3.5..12.5m!)
    grove = Random(71904)
    canopy = (mats["bud_c"], mats["bud_a"], mats["bud_c"], mats["bud_b"])
    for x, y, size in ((-255.2, -21.2, .88), (-250.8, -23.7, 1.53),
                       (-254.2, -29.6, 1.73), (-250.2, -35.5, 1.22)):
        summer_sophora(root.child((x, y, .15), grove.random() * tau), grove,
                       mats["bark"], mats["twig"], canopy, scale=size)

    # QZ-R: tree strip along the main-road side of the service road.
    # Only the arrangement is observed; lengths and tree pitch are inferred.
    soil = mat("SpringSoil", "#554939", rough=.92)
    curb = mat("WestKerb", "#9b978b", rough=.85)
    for xa, xb in ((-309., -246.), (-237., -182.), (-174., -108.)):
        length, mid = xb - xa, (xa + xb) * .5
        root.box((mid, 6.85, .062), (length, 1.40, .124), soil)
        for edge in (6.12, 7.58):
            root.box((mid, edge, .082), (length + .16, .16, .164), curb)
        for x in (xa, xb):
            root.box((x, 6.85, .082), (.16, 1.30, .164), curb)
        for k in range(int(length / 2.5)):
            x = xa + 1.25 + 2.5 * k
            root.box((x, 6.21, .475), (.049, .049, .72), tp["ash"])
            for h in (.255, .802):
                root.box((x, 6.21, h), (2.50, .036, .036), tp["ash"])
            for n in range(12):
                root.box((x - 1.15 + .21 * n, 6.21, .53), (.016, .016, .55), tp["ash"])
        for k in range(int(length / 11.)):
            x = xa + 5. + 11.3 * k + grove.uniform(-1.15, 1.15)
            summer_sophora(root.child((x, 6.92, .124), grove.random() * tau), grove,
                           mats["bark"], mats["twig"], canopy, grove.uniform(1.1, 1.58), distant=True)

    # Second row on the building side, leaving the courtyard mouth unobstructed.
    for x, y in ((-235., -8.9), (-226., -10.1), (-214., -9.8), (-203., -7.4),
                 (-192., -9.4), (-184., -6.8), (-173., -9.1), (-164., -5.9),
                 (-154., -7.0), (-143., -7.0), (-123., -6.4), (-108., -7.9)):
        summer_sophora(root.child((x, y, .15), grove.random() * tau), grove,
                       mats["bark"], mats["twig"], canopy, grove.uniform(1.03, 1.54), distant=True)
    for x, y, jacket in ((-249., -.05, "ink"), (-245., 1.72, "sage"), (-216., .46, "slate")):
        shared_cycle(root.child((x, y, 0.), .045), tp, tp["slate"], electric=True,
                     rider=tp[jacket], summer=True)
    _white_box_minitruck(root.child((-223., 3.95, 0.), .012), mats)
    for x, y, finish in ((-250., 9.25, "pearl"), (-232., 12.4, "maroon"),
                         (-191., 1.49, "slate"), (-177., 4.24, "pearl"), (-144., 1.8, "ink")):
        shared_car(root.child((x, y, 0.)), tp, tp[finish])
