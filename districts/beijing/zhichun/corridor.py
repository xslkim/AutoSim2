"""Zhichun Road (A02) street trees, scooter riders, municipal pickup, express tricycle & traffic.

Strictly owns corridor.py across both sectors inside x in [-355, +165], y in [-75, +68]:
  1. East Viaduct Sector (ZGC_04_axis & ZGC_detail_02): winter retaining-wall trees, 2 scooter riders,
     yellow municipal engineering pickup truck, white box delivery mini-truck, shared bikes, pedestrians,
     and sunken North Main Road cars.
  2. West Old-Building Sector (ZGC_04_facade & ZGC_detail_03): 5 slender early-spring budding street trees,
     leaning black commuter bicycle, blue-cab white-box 3-wheel express delivery tricycle (快递三轮车),
     parked e-bikes/motorbikes, courtyard-hedge parked SUVs/sedans, pedestrians & spring courtyard trees.
"""
from math import cos, pi, sin, tau
from random import Random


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
    if x <= 56.0:
        return -0.55
    if x < 104.0:
        return -0.55 + 1.05 * _smoothstep((x - 56.0) / 48.0)
    return 0.50 + 0.15 * _smoothstep((x - 104.0) / 58.0)


def _sedan_greenhouse(scope, len_b, len_t, wid_b, wid_t, z0, z1, body_mat, glass_mat, inner_mat):
    hb, ht = len_b * 0.5, len_t * 0.5
    wb, wt = wid_b * 0.5, wid_t * 0.5
    ib, it, iwb, iwt = hb - 0.15, ht - 0.13, wb - 0.13, wt - 0.13
    iv = ((-ib, -iwb, z0), (ib, -iwb, z0), (ib, iwb, z0), (-ib, iwb, z0),
          (-it, -iwt, z1 - 0.05), (it, -iwt, z1 - 0.05), (it, iwt, z1 - 0.05), (-it, iwt, z1 - 0.05))
    scope.mesh(iv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)), inner_mat)
    gv = ((-hb, -wb, z0), (hb, -wb, z0), (hb, wb, z0), (-hb, wb, z0),
          (-ht, -wt, z1), (ht, -wt, z1), (ht, wt, z1), (-ht, wt, z1))
    scope.mesh(gv, ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)), glass_mat)
    scope.box((-0.03, 0.0, z1 + 0.025), (len_t + 0.04, wid_t + 0.04, 0.055), body_mat)
    for sv in (-1, 1):
        scope.beam((hb, sv * wb, z0), (ht, sv * wt, z1), 0.07, 0.07, body_mat)
        scope.beam((-hb, sv * wb, z0), (-ht, sv * wt, z1), 0.08, 0.07, body_mat)


def _car(scope, body_mat, mats, suv=False):
    """Grounded passenger sedan or compact SUV with tires contacting local Z=0.0."""
    L = 4.58 if suv else 4.48
    W = 1.84 if suv else 1.78
    bh = 0.56 if suv else 0.48
    z_cab0 = 0.84 if suv else 0.74
    z_cab1 = 1.56 if suv else 1.40
    scope.box((0.0, 0.0, 0.23), (L - 0.2, W - 0.14, 0.12), mats["dark_metal"])
    scope.box((0.0, 0.0, 0.30 + 0.5 * bh), (L, W, bh), body_mat)
    _sedan_greenhouse(scope, 2.75 if suv else 2.42, 1.95 if suv else 1.52,
                      W - 0.20, W - 0.38, z_cab0, z_cab1,
                      body_mat, mats["car_glass"], mats["cabin_dark"])
    for sv in (-0.64, 0.64):
        scope.box((0.5 * L - 0.02, sv, 0.58), (0.07, 0.34, 0.14), mats["headlight"])
        scope.box((-0.5 * L + 0.02, sv, 0.64), (0.07, 0.36, 0.15), mats["taillight"])
    scope.box((-0.5 * L + 0.01, 0.0, 0.46), (0.04, 0.42, 0.13), mats["blue_plate"])
    r_w = 0.34 if suv else 0.32
    for ux in (-1.36, 1.36):
        for sv in (-0.5 * W + 0.06, 0.5 * W - 0.06):
            scope.cylinder((ux, sv - 0.10, r_w), (ux, sv + 0.10, r_w), r_w, mats["tire"], 16)
            scope.cylinder((ux, sv - 0.11, r_w), (ux, sv + 0.11, r_w), r_w * 0.58, mats["alloy"], 12)


def _municipal_yellow_pickup(scope, mats):
    """Yellow municipal engineering pickup truck with amber roof lightbar & striped tailgate."""
    # Chassis & double-cab yellow body + rear open cargo bed (L = 4.96m, W = 1.84m)
    scope.box((0.0, 0.0, 0.26), (4.76, 1.68, 0.14), mats["dark_metal"])
    scope.box((0.72, 0.0, 0.58), (3.32, 1.84, 0.54), mats["eng_yellow"])
    scope.box((-1.62, 0.0, 0.58), (1.76, 1.84, 0.54), mats["eng_yellow"])
    scope.box((-1.62, 0.0, 0.52), (1.58, 1.64, 0.10), mats["dark_metal"])
    # Double-cab greenhouse (x in [-0.55, +1.35])
    _sedan_greenhouse(scope, 1.98, 1.54, 1.68, 1.52, 0.85, 1.56,
                      mats["eng_yellow"], mats["car_glass"], mats["cabin_dark"])
    # Steel roll-bar gantry behind cab & amber roof warning lightbar
    for sv in (-0.74, 0.74):
        scope.cylinder((-0.82, sv, 0.85), (-0.82, sv, 1.66), 0.032, mats["alloy"], 8)
        scope.box((-1.62, sv, 0.92), (1.68, 0.06, 0.14), mats["alloy"])
    scope.beam((-0.82, -0.74, 1.64), (-0.82, 0.74, 1.64), 0.06, 0.06, mats["alloy"])
    scope.box((0.18, 0.0, 1.65), (0.32, 1.16, 0.11), mats["amber_bar"])
    scope.box((0.18, 0.0, 1.65), (0.34, 0.24, 0.12), mats["white_box"])
    # Tailgate with red-and-yellow hazard stripes, license plate & tail lamp clusters (ZGC_detail_02!)
    for k in range(8):
        yk = -0.70 + k * 0.20
        m_stripe = mats["red_stripe"] if k % 2 == 0 else mats["eng_yellow"]
        scope.box((-2.505, yk, 0.72), (0.025, 0.19, 0.22), m_stripe)
    scope.box((-2.51, 0.0, 0.50), (0.025, 0.48, 0.14), mats["eng_yellow"])
    scope.box((-2.51, 0.0, 0.34), (0.035, 1.76, 0.11), mats["dark_metal"])
    for sv in (-0.76, 0.76):
        scope.box((-2.50, sv, 0.62), (0.06, 0.18, 0.34), mats["taillight"])
        scope.box((2.46, sv, 0.62), (0.06, 0.34, 0.18), mats["headlight"])
    # 4 grounded pickup tires (radius = 0.36m)
    for ux in (-1.48, 1.50):
        for sv in (-0.85, 0.85):
            scope.cylinder((ux, sv - 0.11, 0.36), (ux, sv + 0.11, 0.36), 0.36, mats["tire"], 18)
            scope.cylinder((ux, sv - 0.12, 0.36), (ux, sv + 0.12, 0.36), 0.21, mats["alloy"], 12)


def _white_box_minitruck(scope, mats):
    """White box delivery mini-truck entering the underpass portal ahead (ZGC_04_axis center!)."""
    scope.box((0.0, 0.0, 0.26), (4.45, 1.62, 0.14), mats["dark_metal"])
    # Front cab
    scope.box((1.52, 0.0, 0.68), (1.36, 1.68, 0.68), mats["white_box"])
    _sedan_greenhouse(scope.child((1.45, 0.0, 0.0)), 1.24, 0.96, 1.58, 1.46, 1.02, 1.76,
                      mats["white_box"], mats["car_glass"], mats["cabin_dark"])
    # Rear white corrugated cargo box (x in [-2.28, +0.82], Z = 0.42..2.28m)
    scope.box((-0.73, 0.0, 1.35), (3.10, 1.78, 1.86), mats["white_box"])
    scope.box((-2.29, 0.0, 1.35), (0.03, 1.72, 1.78), mats["white_box"])
    scope.box((-2.305, 0.0, 1.35), (0.02, 0.035, 1.74), mats["alloy"])
    # Yellow lower reflective band + blue oval courier badge on rear door (ZGC_detail_02!)
    scope.box((-2.305, 0.0, 0.58), (0.02, 1.68, 0.22), mats["eng_yellow"])
    scope.cylinder((-2.30, 0.0, 1.52), (-2.32, 0.0, 1.52), 0.24, mats["express_blue"], 16)
    scope.box((-2.31, 0.0, 0.36), (0.04, 0.44, 0.13), mats["blue_plate"])
    for sv in (-0.72, 0.72):
        scope.box((-2.29, sv, 0.42), (0.05, 0.26, 0.12), mats["taillight"])
    for ux in (-1.38, 1.42):
        for sv in (-0.76, 0.76):
            scope.cylinder((ux, sv - 0.10, 0.33), (ux, sv + 0.10, 0.33), 0.33, mats["tire"], 16)
            scope.cylinder((ux, sv - 0.11, 0.33), (ux, sv + 0.11, 0.33), 0.19, mats["alloy"], 12)


def _scooter_rider(scope, coat_mat, helmet_mat, mats, saddlebags=True):
    """Eastbound scooter/e-bike rider in winter coat & helmet (ZGC_04_axis center foreground!)."""
    # Front & rear wheels grounded on Z = 0.0
    for ux, rw in ((-0.58, 0.24), (0.58, 0.24)):
        scope.cylinder((ux, -0.055, rw), (ux, 0.055, rw), rw, mats["tire"], 16)
        scope.cylinder((ux, -0.062, rw), (ux, 0.062, rw), rw * 0.56, mats["alloy"], 10)
    # Scooter chassis, floorboard, rear cowl, mudguard, license plate & glowing red tail lamp
    scope.box((0.0, 0.0, 0.32), (1.16, 0.36, 0.14), mats["dark_metal"])
    scope.box((-0.28, 0.0, 0.58), (0.68, 0.42, 0.32), mats["scooter_grey"])
    scope.beam((0.42, 0.0, 0.34), (0.30, 0.0, 0.96), 0.16, 0.22, mats["scooter_grey"])
    scope.box((0.28, 0.0, 0.98), (0.14, 0.66, 0.06), mats["dark_metal"])
    scope.box((-0.66, 0.0, 0.64), (0.06, 0.22, 0.11), mats["taillight"])
    scope.box((-0.68, 0.0, 0.44), (0.03, 0.18, 0.13), mats["white_box"])
    # Rear top box & optional side pannier bags
    scope.box((-0.62, 0.0, 0.86), (0.34, 0.38, 0.28), mats["cabin_dark"])
    if saddlebags:
        for sv in (-0.27, 0.27):
            scope.box((-0.36, sv, 0.52), (0.38, 0.14, 0.28), mats["cabin_dark"])
    # Seated rider: winter coat torso, bent knees/boots, arms reaching handlebars, helmet
    for sv in (-0.16, 0.16):
        scope.cylinder((0.06, sv, 0.30), (0.02, sv, 0.68), 0.068, mats["cabin_dark"], 8)
        scope.box((0.10, sv, 0.26), (0.22, 0.10, 0.10), mats["tire"])
    scope.box((-0.08, 0.0, 0.98), (0.34, 0.46, 0.56), coat_mat)
    for sv in (-0.22, 0.22):
        scope.beam((-0.04, sv, 1.16), (0.26, sv * 1.15, 0.98), 0.10, 0.10, coat_mat)
    # Helmeted head
    scope.cylinder((-0.06, 0.0, 1.27), (-0.05, 0.0, 1.49), 0.125, helmet_mat, 12)
    scope.cylinder((-0.05, 0.0, 1.44), (-0.05, 0.0, 1.52), 0.105, helmet_mat, 12)


def _express_tricycle(scope, mats):
    """Blue-cab white-box 3-wheel express delivery tricycle (快递三轮车) in ZGC_04_facade & detail_03!"""
    # Front wheel (x = +1.34) & rear axle dual wheels (x = -0.78) grounded on Z = 0.0
    scope.cylinder((1.34, -0.055, 0.26), (1.34, 0.055, 0.26), 0.26, mats["tire"], 16)
    scope.cylinder((1.34, -0.062, 0.26), (1.34, 0.062, 0.26), 0.15, mats["alloy"], 10)
    for sv in (-0.56, 0.56):
        scope.cylinder((-0.78, sv - 0.06, 0.27), (-0.78, sv + 0.06, 0.27), 0.27, mats["tire"], 16)
        scope.cylinder((-0.78, sv - 0.07, 0.27), (-0.78, sv + 0.07, 0.27), 0.16, mats["alloy"], 10)
        scope.box((-1.42, sv * 0.85, 0.28), (0.03, 0.24, 0.22), mats["cabin_dark"])

    # Royal-blue front cowl/cab frame, windshield & rider bench
    scope.box((0.0, 0.0, 0.34), (2.72, 1.12, 0.10), mats["dark_metal"])
    scope.box((0.96, 0.0, 0.62), (0.72, 1.06, 0.52), mats["express_blue"])
    scope.beam((1.16, -0.48, 0.88), (0.86, -0.46, 1.56), 0.06, 0.06, mats["express_blue"])
    scope.beam((1.16, 0.48, 0.88), (0.86, 0.46, 1.56), 0.06, 0.06, mats["express_blue"])
    scope.quad((1.15, -0.45, 0.88), (1.15, 0.45, 0.88),
               (0.87, 0.43, 1.54), (0.87, -0.43, 1.54), mats["car_glass"])
    scope.box((0.72, 0.0, 1.58), (0.58, 1.02, 0.06), mats["express_blue"])
    scope.box((0.62, 0.0, 0.68), (0.38, 0.78, 0.14), mats["cabin_dark"])

    # Crisp white cargo box (x in [-1.44, +0.36], y in [-0.62, +0.62], Z = 0.42..1.72m)
    scope.box((-0.54, 0.0, 1.07), (1.80, 1.24, 1.30), mats["white_box"])
    # Silver aluminum edge extrusions & rear double-door latch bar
    for sx in (-1.44, 0.36):
        for sy in (-0.62, 0.62):
            scope.box((sx, sy, 1.07), (0.045, 0.045, 1.31), mats["alloy"])
    scope.box((-1.445, 0.0, 1.07), (0.02, 0.035, 1.26), mats["alloy"])
    for dz in (-0.42, 0.42):
        scope.box((-1.45, -0.58, 1.07 + dz), (0.025, 0.08, 0.04), mats["dark_metal"])
        scope.box((-1.45, 0.58, 1.07 + dz), (0.025, 0.08, 0.04), mats["dark_metal"])

    # Red-and-white reflective waist stripe around cargo box (Z = 1.02m)
    scope.box((-0.54, 0.626, 1.02), (1.76, 0.015, 0.055), mats["red_stripe"])
    scope.box((-0.54, -0.626, 1.02), (1.76, 0.015, 0.055), mats["red_stripe"])
    scope.box((-1.448, 0.0, 1.02), (0.015, 1.20, 0.055), mats["red_stripe"])

    # Blue oval "快递" badges & courier branding on Rear Doors (-X_local) & North Side (+Y_local)
    # Rear twin doors (-X_local -> local_yaw = -pi * 0.5 faces -X cleanly without mirroring!)
    for sy in (-0.31, 0.31):
        scope.cylinder((-1.442, sy, 1.36), (-1.456, sy, 1.36), 0.16, mats["express_blue"], 14)
        scope.text_3d("快递", (-1.456, sy, 1.36), 0.11, mats["white_box"],
                      local_yaw=-pi * 0.5, max_width=0.23, depth=0.012)
        scope.box((-1.448, sy, 0.78), (0.015, 0.42, 0.09), mats["express_blue"])
    # North side panel (+Y_local -> local_yaw = pi faces +Y cleanly without mirroring!)
    scope.cylinder((-0.54, 0.622, 1.36), (-0.54, 0.636, 1.36), 0.18, mats["express_blue"], 14)
    scope.text_3d("快递", (-0.54, 0.636, 1.36), 0.12, mats["white_box"],
                  local_yaw=pi, max_width=0.26, depth=0.012)
    scope.box((-0.54, 0.626, 0.78), (0.96, 0.015, 0.10), mats["express_blue"])


def _spoked_wheel(scope, cx, r_outer, tire_mat, rim_mat, segs=16):
    """Open see-through bicycle wheel with rubber tire torus, alloy rim, hub & wire spokes."""
    r_inner = r_outer - 0.036
    r_rim = r_inner - 0.016
    hw_t = 0.020
    hw_r = 0.014
    for i in range(segs):
        a0 = i * tau / segs
        a1 = (i + 1) * tau / segs
        p0 = (cx + (r_inner + 0.018) * cos(a0), 0.0, r_outer + (r_inner + 0.018) * sin(a0))
        p1 = (cx + (r_inner + 0.018) * cos(a1), 0.0, r_outer + (r_inner + 0.018) * sin(a1))
        scope.beam(p0, p1, hw_t * 2.0, 0.036, tire_mat)
        q0 = (cx + (r_rim + 0.008) * cos(a0), 0.0, r_outer + (r_rim + 0.008) * sin(a0))
        q1 = (cx + (r_rim + 0.008) * cos(a1), 0.0, r_outer + (r_rim + 0.008) * sin(a1))
        scope.beam(q0, q1, hw_r * 2.0, 0.018, rim_mat)
    scope.cylinder((cx, -0.036, r_outer), (cx, 0.036, r_outer), 0.032, rim_mat, 8)
    for k in range(8):
        ak = k * tau / 8
        scope.beam((cx, 0.0, r_outer),
                   (cx + r_rim * cos(ak), 0.0, r_outer + r_rim * sin(ak)),
                   0.007, 0.007, rim_mat)


def _shared_bike(scope, frame_mat, mats):
    """Grounded commuter / shared bicycle with open spoked wheels contacting local Z=0.0."""
    for ux in (-0.50, 0.50):
        _spoked_wheel(scope, ux, 0.31, mats["tire"], mats["alloy"], segs=16)
    scope.beam((-0.50, 0.0, 0.31), (-0.06, 0.0, 0.69), 0.030, 0.034, frame_mat)
    scope.beam((-0.06, 0.0, 0.69), (0.42, 0.0, 0.38), 0.030, 0.034, frame_mat)
    scope.beam((-0.50, 0.0, 0.31), (0.02, 0.0, 0.34), 0.024, 0.026, frame_mat)
    scope.beam((-0.06, 0.0, 0.74), (0.02, 0.0, 0.34), 0.026, 0.028, frame_mat)
    scope.beam((0.50, 0.0, 0.31), (0.45, 0.0, 0.94), 0.026, 0.026, mats["alloy"])
    scope.box((0.44, 0.0, 0.95), (0.05, 0.48, 0.028), mats["dark_metal"])
    scope.box((0.52, 0.0, 0.76), (0.19, 0.26, 0.16), frame_mat)
    scope.box((-0.08, 0.0, 0.77), (0.21, 0.12, 0.045), mats["cabin_dark"])


def _parked_ebike(scope, body_mat, mats, food_box_mat=None):
    """Parked commuter electric scooter / motorbike along sidewalk curb."""
    for ux in (-0.54, 0.54):
        scope.cylinder((ux, -0.05, 0.22), (ux, 0.05, 0.22), 0.22, mats["tire"], 12)
    scope.box((-0.05, 0.0, 0.44), (1.06, 0.38, 0.28), body_mat)
    scope.beam((0.36, 0.0, 0.30), (0.28, 0.0, 0.92), 0.14, 0.18, body_mat)
    scope.box((0.26, 0.0, 0.94), (0.10, 0.58, 0.05), mats["dark_metal"])
    scope.box((-0.22, 0.0, 0.64), (0.52, 0.28, 0.10), mats["cabin_dark"])
    if food_box_mat is not None:
        scope.box((-0.56, 0.0, 0.84), (0.42, 0.44, 0.36), food_box_mat)


def _pedestrian(scope, coat_mat, trouser_mat, mats, bag_mat=None):
    """Grounded winter/spring pedestrian with shoes planted on local Z=0.0."""
    for sv in (-0.09, 0.09):
        scope.box((0.02, sv, 0.035), (0.24, 0.10, 0.07), mats["tire"])
        scope.cylinder((0.0, sv, 0.07), (0.0, sv, 0.80), 0.066, trouser_mat, 8)
    scope.box((0.0, 0.0, 1.12), (0.26, 0.42, 0.66), coat_mat)
    for sv in (-0.24, 0.24):
        scope.cylinder((0.0, sv, 1.36), (0.04, sv * 1.04, 0.86), 0.052, coat_mat, 7)
    if bag_mat is not None:
        scope.box((-0.02, 0.25, 0.92), (0.24, 0.10, 0.20), bag_mat)
    scope.cylinder((0.0, 0.0, 1.46), (0.0, 0.0, 1.64), 0.094, mats["skin"], 10)
    scope.cylinder((-0.01, 0.0, 1.55), (-0.01, 0.0, 1.68), 0.102, mats["cabin_dark"], 10)


def _winter_terrace_tree(scope, rng, bark, twig):
    """Organic crooked bare winter tree atop the East south retaining wall (ZGC_04_axis top-right!)."""
    p0 = (0.0, 0.0, 0.0)
    p1 = (0.08, 0.10, 1.05)
    crotch = (0.16, 0.22, 2.15)
    scope.cylinder(p0, p1, 0.21, bark, 9, r2=0.175)
    scope.cylinder(p1, crotch, 0.175, bark, 8, r2=0.145)
    # Staggered living leaders instead of a symmetric hub so Offset & Main both read naturally
    leaders = (
        (0.25, 0.55, 1.65, 2.35),
        (1.35, 0.45, 1.85, 2.65),
        (2.45, 0.60, 1.55, 2.25),
        (3.55, 0.50, 1.75, 2.55),
        (4.70, 0.55, 1.60, 2.40),
        (5.65, 0.48, 1.50, 2.15),
    )
    for idx, (az_base, z_off, r_span, dz_span) in enumerate(leaders):
        base_pt = (crotch[0] + 0.05 * cos(az_base), crotch[1] + 0.05 * sin(az_base),
                   crotch[2] + (idx % 3) * 0.28)
        if idx % 3 > 0:
            scope.cylinder(crotch, base_pt, 0.125, bark, 7, r2=0.10)
        a = az_base + rng.uniform(-0.18, 0.18)
        mid1 = (base_pt[0] + 0.52 * r_span * cos(a),
                base_pt[1] + 0.52 * r_span * sin(a),
                base_pt[2] + 0.48 * dz_span)
        q1 = (base_pt[0] + r_span * cos(a + rng.uniform(-0.15, 0.15)),
              base_pt[1] + r_span * sin(a + rng.uniform(-0.15, 0.15)),
              base_pt[2] + dz_span + z_off * 0.4)
        scope.cylinder(base_pt, mid1, 0.088, bark, 7, r2=0.068)
        scope.cylinder(mid1, q1, 0.068, bark, 6, r2=0.048)
        for s1 in (-1, 1):
            b = a + s1 * rng.uniform(0.28, 0.66)
            r2 = rng.uniform(1.15, 1.85)
            q2 = (q1[0] + r2 * cos(b), q1[1] + r2 * sin(b), q1[2] + rng.uniform(1.35, 2.15))
            scope.cylinder(q1, q2, 0.045, twig, 6, r2=0.024)
            for s2 in (-1, 0, 1):
                c = b + s2 * rng.uniform(0.26, 0.58) + rng.uniform(-0.12, 0.12)
                r3 = rng.uniform(0.85, 1.45)
                q3 = (q2[0] + r3 * cos(c), q2[1] + r3 * sin(c), q2[2] + rng.uniform(0.95, 1.65))
                scope.cylinder(q2, q3, 0.022, twig, 5, r2=0.010)
                for s3 in (-1, 1):
                    d_ang = c + s3 * rng.uniform(0.24, 0.52)
                    r4 = rng.uniform(0.45, 0.82)
                    q4 = (q3[0] + r4 * cos(d_ang), q3[1] + r4 * sin(d_ang),
                          q3[2] + rng.uniform(0.48, 0.92))
                    scope.cylinder(q3, q4, 0.009, twig, 4, r2=0.004)


def _leaf_spray(scope, centre, radius, az, rng, twig_mat, leaf_mats, count=10):
    """Open folded pentagonal leaf-blade spray (zero boxes!) for early-spring budding crowns."""
    cx, cy, cz = centre
    verts, faces, tones = [], [], []
    phase = rng.random() * tau
    for i in range(count):
        a = phase + i * 2.399 + rng.uniform(-0.30, 0.30)
        u, v = cos(a), sin(a)
        reach = radius * rng.uniform(0.48, 1.04)
        dx = reach * u + 0.12 * radius * cos(az)
        dy = reach * v + 0.12 * radius * sin(az)
        dz = radius * ((i % 3) * 0.26 + rng.uniform(-0.38, -0.08))
        k = len(verts)
        verts.extend(((cx - 0.008 * v, cy + 0.008 * u, cz),
                      (cx + 0.008 * v, cy - 0.008 * u, cz),
                      (cx, cy, cz - 0.008),
                      (cx, cy, cz + 0.008),
                      (cx + dx, cy + dy, cz + dz)))
        faces.extend(((k, k + 1, k + 4), (k + 2, k + 3, k + 4)))
        tones.extend((twig_mat, twig_mat))
        n_blades = 5
        for j in range(n_blades):
            t = (j + rng.uniform(0.20, 0.95)) / n_blades
            px, py, pz = cx + dx * t, cy + dy * t, cz + dz * t
            b = a + (-1 if j % 2 else 1) * rng.uniform(0.40, 1.42)
            span = radius * rng.uniform(0.24, 0.42)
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


def _spring_sapling_tree(scope, rng, bark, twig, leaf_mats, slender=False, lush=False):
    """Slender early-spring budding ash/sophora tree (ZGC_04_facade): organic twigs & folded leaf sprays!"""
    r_base = 0.082 if slender else rng.uniform(0.115, 0.145)
    lean_x = -0.24 if slender else rng.uniform(-0.18, 0.18)
    lean_y = 0.14 if slender else rng.uniform(-0.16, 0.16)
    h_fork = 3.90 if slender else rng.uniform(3.15, 3.70)
    mid = (lean_x * 0.46, lean_y * 0.46, h_fork * 0.52)
    top = (lean_x, lean_y, h_fork)
    scope.cylinder((0.0, 0.0, 0.0), mid, r_base, bark, 8, r2=r_base * 0.84)
    scope.cylinder(mid, top, r_base * 0.84, bark, 8, r2=r_base * 0.68)
    n_limbs = 4 if slender else (6 if lush else 5)
    base_a = rng.random() * tau
    for i in range(n_limbs):
        a = base_a + i * tau / n_limbs + rng.uniform(-0.22, 0.22)
        joint = (top[0] + 0.08 * cos(a), top[1] + 0.08 * sin(a), h_fork + (i % 3) * 0.36)
        if i % 3 > 0:
            scope.cylinder(top, joint, r_base * 0.64, bark, 7, r2=r_base * 0.52)
        r1 = rng.uniform(0.92, 1.38) if slender else rng.uniform(1.25, 1.95)
        z1 = joint[2] + rng.uniform(1.55, 2.40)
        p1 = (joint[0] + r1 * cos(a), joint[1] + r1 * sin(a), z1)
        scope.cylinder(joint, p1, r_base * 0.50, bark, 6, r2=0.032)
        if not slender:
            _leaf_spray(scope, p1, rng.uniform(0.55, 0.78) * (1.25 if lush else 1.0),
                        a, rng, twig, leaf_mats, count=11 if lush else 7)
        for s in (-1, 1):
            b = a + s * rng.uniform(0.30, 0.72)
            r2 = rng.uniform(0.82, 1.38)
            p2 = (p1[0] + r2 * cos(b), p1[1] + r2 * sin(b), z1 + rng.uniform(1.25, 2.05))
            scope.cylinder(p1, p2, 0.030, twig, 5, r2=0.011)
            for s2 in (-1, 1):
                c_ang = b + s2 * rng.uniform(0.28, 0.60)
                p3 = (p2[0] + 0.58 * cos(c_ang), p2[1] + 0.58 * sin(c_ang), p2[2] + 0.66)
                scope.cylinder(p2, p3, 0.011, twig, 4, r2=0.005)
            spray_r = rng.uniform(0.36, 0.50) if slender else rng.uniform(0.58, 0.86) * (1.3 if lush else 1.0)
            spray_n = 5 if slender else (13 if lush else 9)
            _leaf_spray(scope, p2, spray_r, b, rng, twig, leaf_mats, count=spray_n)


def build_corridor(ir, root):
    rng = Random(20413)

    def mat(name, color, kind="plain", rough=.65, metal=0., emit=0.):
        return ir.mat("ZC_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    mats = {
        "bark": mat("Bark", "#4d443a", "plain", .90),
        "twig": mat("Twig", "#5f5549", "plain", .86),
        "bud_a": mat("BudA", "#718b42", "leaf", .72),
        "bud_b": mat("BudB", "#869e50", "leaf", .70),
        "bud_c": mat("BudC", "#567034", "leaf", .74),
        "eng_yellow": mat("EngYellow", "#d89c22", "paint", .32, .16),
        "amber_bar": mat("AmberBar", "#e8941e", "plain", .28, emit=.55),
        "white_box": mat("WhiteBox", "#e3e1da", "paint", .34, .12),
        "express_blue": mat("ExpressBlue", "#1b4a86", "paint", .34, .18),
        "blue_plate": mat("BluePlate", "#1e5194", "paint", .40, .10),
        "red_stripe": mat("RedStripe", "#b82825", "paint", .36, .10),
        "car_red": mat("CarRed", "#9a3b2e", "paint", .30, .20),
        "car_silver": mat("CarSilver", "#afb4b9", "paint", .29, .38),
        "car_champagne": mat("CarChampagne", "#b8b09f", "paint", .30, .34),
        "car_charcoal": mat("CarCharcoal", "#363b42", "paint", .31, .28),
        "car_glass": mat("CarGlass", "#263842", "glass", .09, .08),
        "cabin_dark": mat("CabinDark", "#21252a", "plain", .78),
        "dark_metal": mat("DarkMetal", "#2f343a", "metal", .44, .48),
        "scooter_grey": mat("ScooterGrey", "#4a5158", "paint", .38, .22),
        "alloy": mat("Alloy", "#a3a8ad", "metal", .33, .64),
        "tire": mat("Tire", "#222427", "plain", .82),
        "headlight": mat("Headlight", "#ece8dc", "plain", .28, emit=.35),
        "taillight": mat("Taillight", "#be2420", "paint", .25, .10, emit=.35),
        "helmet_violet": mat("HelmetViolet", "#59488a", "paint", .32, .18),
        "coat_slate": mat("CoatSlate", "#435364", "plain", .74),
        "coat_beige": mat("CoatBeige", "#b7ae9b", "plain", .74),
        "bag_brown": mat("BagBrown", "#7a4a2b", "plain", .68),
        "food_pink": mat("FoodPink", "#c43b5a", "paint", .40, .08),
        "bike_yellow": mat("BikeYellow", "#daa022", "paint", .35, .15),
        "bike_cyan": mat("BikeCyan", "#289496", "paint", .35, .15),
        "skin": mat("Skin", "#c9a387", "plain", .68),
    }
    leaf_mats = (mats["bud_a"], mats["bud_b"], mats["bud_c"])

    # =========================================================================
    # 1. EAST VIADUCT SECTOR (ZGC_04_axis & ZGC_detail_02)
    # =========================================================================
    # Bare winter deciduous trees atop the south retaining wall terrace (Z = 4.10m, top-right!)
    _winter_terrace_tree(root.child((18.2, -9.0, 4.10)), rng, mats["bark"], mats["twig"])
    _winter_terrace_tree(root.child((9.8, -11.4, 4.10), 0.7), rng, mats["bark"], mats["twig"])

    # Two eastbound scooter/e-bike riders in winter coats & helmets (center foreground!)
    _scooter_rider(root.child((10.8, 0.55, _service_road_z(10.8)), 0.02),
                   mats["cabin_dark"], mats["helmet_violet"], mats, saddlebags=True)
    _scooter_rider(root.child((12.6, -1.15, _service_road_z(12.6)), -0.02),
                   mats["coat_slate"], mats["coat_slate"], mats, saddlebags=False)

    # Yellow municipal engineering pickup truck parked at right curb (18.6, -2.55)
    _municipal_yellow_pickup(root.child((18.6, -2.55, _service_road_z(18.6)), 0.01), mats)

    # White box delivery mini-truck entering the underpass portal ahead (24.5, 0.35)
    _white_box_minitruck(root.child((24.5, 0.35, _service_road_z(24.5)), 0.0), mats)

    # Distant cars & pedestrians on the sunlit rising eastern service-road exit ramp (x > 62)
    _car(root.child((62.0, -0.4, _service_road_z(62.0)), 0.0), mats["car_charcoal"], mats)
    _car(root.child((88.0, 0.6, _service_road_z(88.0)), 0.0), mats["car_silver"], mats)
    _car(root.child((114.0, -1.0, _service_road_z(114.0)), 0.0), mats["white_box"], mats)
    _pedestrian(root.child((58.5, -5.1, 0.22), 0.05), mats["cabin_dark"], mats["cabin_dark"], mats)
    _pedestrian(root.child((69.0, -5.3, _service_road_z(69.0) + 0.18), 0.0),
                mats["coat_slate"], mats["cabin_dark"], mats)

    # Clustered shared bikes & 2 winter pedestrians on right sidewalk (Z = +0.15m)
    for bx, by, byaw, bmat in (
        (15.6, -4.65, -0.75, mats["bike_yellow"]),
        (16.4, -4.85, -0.45, mats["bike_cyan"]),
        (17.1, -5.15, -0.95, mats["white_box"]),
        (18.2, -5.45, -1.15, mats["bike_yellow"]),
        (19.4, -5.35, -0.60, mats["bike_cyan"]),
        (21.2, -5.45, -1.05, mats["white_box"]),
        (22.6, -5.25, -0.80, mats["bike_yellow"]),
    ):
        _shared_bike(root.child((bx, by, 0.15), byaw), bmat, mats)
    _pedestrian(root.child((17.5, -5.55, 0.15), -1.35), mats["coat_beige"], mats["cabin_dark"], mats)
    _pedestrian(root.child((23.1, -5.40, 0.15), 0.12), mats["cabin_dark"], mats["coat_slate"], mats)

    # Red, silver & white cars in the sunken North Main Road (y in [6.5, 11.2], Z = -0.55m -> ramp!)
    _car(root.child((12.4, 6.65, _main_road_z(12.4)), 0.0), mats["car_red"], mats)
    _car(root.child((9.5, 9.55, _main_road_z(9.5)), 0.0), mats["car_silver"], mats)
    _car(root.child((26.5, 7.15, _main_road_z(26.5)), 0.0), mats["white_box"], mats)
    # Sunlit cars climbing the eastern main-road ramp seen through the left viaduct portal!
    _car(root.child((67.5, 6.95, _main_road_z(67.5)), 0.0), mats["car_silver"], mats)
    _car(root.child((78.0, 9.85, _main_road_z(78.0)), 0.0), mats["white_box"], mats)
    _car(root.child((91.0, 7.10, _main_road_z(91.0)), 0.0), mats["car_charcoal"], mats)

    # =========================================================================
    # 2. WEST OLD-BUILDING SECTOR (ZGC_04_facade & ZGC_detail_03)
    # =========================================================================
    # 5 slender early-spring budding ash/sophora street trees in curb pits (y = -2.85, Z = 0.145m)
    for idx, px in enumerate((-274.2, -264.5, -253.0, -239.5, -226.0)):
        _spring_sapling_tree(root.child((px, -2.85, 0.145)), rng,
                             mats["bark"], mats["twig"], leaf_mats, slender=(idx == 0))

    # Black commuter bicycle leaning beside foreground right tree pit (-274.0, -2.75)
    _shared_bike(root.child((-274.0, -2.75, 0.15), 2.38), mats["cabin_dark"], mats)

    # Signature blue-cab white-box 3-wheel express delivery tricycle (快递三轮车) at (-266.2, -4.9)
    _express_tricycle(root.child((-266.2, -4.90, 0.15), 0.22), mats)

    # Delivery rider on service road on far left of ZGC_04_facade & kerbside parked scooters
    _scooter_rider(root.child((-267.4, 1.45, 0.0), 0.08),
                   mats["cabin_dark"], mats["cabin_dark"], mats, saddlebags=False)
    root.box((-268.0, 1.40, 0.88), (0.44, 0.46, 0.36), mats["food_pink"], local_yaw=0.08)
    for ex, ey, eyaw, emat in (
        (-272.2, -2.45, -1.15, mats["cabin_dark"]),
        (-270.6, -2.55, -1.35, mats["scooter_grey"]),
        (-268.2, -2.40, -1.05, mats["cabin_dark"]),
    ):
        _parked_ebike(root.child((ex, ey, 0.15), eyaw), emat, mats)

    # Row of parked commuter e-bikes & bicycles along y = -5.65 in front of courtyard hedge
    ebike_mats = (mats["cabin_dark"], mats["scooter_grey"], mats["red_stripe"], mats["express_blue"])
    for k in range(13):
        ux = -275.5 + k * 2.35
        if abs(ux - (-266.2)) < 2.1:
            continue
        if k % 3 == 1:
            _shared_bike(root.child((ux, -5.65, 0.15), -1.42), mats["cabin_dark"], mats)
        else:
            _parked_ebike(root.child((ux, -5.65, 0.15), -1.48), ebike_mats[k % 4], mats)

    # Parked SUVs & sedans behind the courtyard hedge (y = -9.6, Z = +0.15m)
    _car(root.child((-268.5, -9.60, 0.15), 0.06), mats["white_box"], mats, suv=True)
    _car(root.child((-261.2, -9.60, 0.15), 0.02), mats["car_charcoal"], mats, suv=True)
    _car(root.child((-253.8, -9.55, 0.15), -0.04), mats["car_silver"], mats, suv=False)
    _car(root.child((-245.6, -9.75, 0.15), 0.14), mats["car_champagne"], mats, suv=True)
    _car(root.child((-236.8, -10.40, 0.15), 1.48), mats["white_box"], mats, suv=False)

    # 2 West-sector sidewalk pedestrians (including woman in black coat with brown shoulder bag!)
    _pedestrian(root.child((-264.6, -4.15, 0.15), 2.95),
                mats["cabin_dark"], mats["cabin_dark"], mats, bag_mat=mats["bag_brown"])
    _pedestrian(root.child((-248.5, -4.85, 0.15), 0.30),
                mats["coat_beige"], mats["coat_slate"], mats)

    # Spring courtyard trees in the sunny gap between the 12F & 9F buildings (x ~ -239, y ~ -31)
    for tx, ty in ((-239.2, -29.5), (-235.5, -35.0)):
        _spring_sapling_tree(root.child((tx, ty, 0.15)), rng,
                             mats["bark"], mats["twig"], leaf_mats, slender=False, lush=True)
