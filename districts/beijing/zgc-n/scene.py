"""Winter greenery, street furniture, and grounded vehicles for BJ03 B01 zgc-n.

Authored in the unified local metric frame `origin = (-12900.0, 8140.0, 0.0)`,
`rotation_deg = 0.0` (+X East, +Y North, +Z Up). Both ZGC_01_axis and
ZGC_01_facade were captured in January 2023, so deciduous street trees use
multi-order bare winter branching with fine terminal twig fans, paired with
pruned winter evergreen hedges and smooth lofted vehicles grounded at Z=0.
"""

from math import cos, pi, sin, tau
from random import Random


def _shell(scope, mat, rows, corners=4):
    """Lofted rounded-rectangle cross-sections along local X (front=+X, rear=-X)."""
    points, faces, smooth = [], [], []
    n = (corners + 1) * 4
    for i, (z, hw, rear, front, r) in enumerate(rows):
        # 4 quadrants in (x, y) around rectangle [rear..front] x [-hw..+hw]
        centers = (
            (front - r, hw - r, 0.0),
            (rear + r, hw - r, 0.5 * pi),
            (rear + r, -hw + r, pi),
            (front - r, -hw + r, 1.5 * pi),
        )
        for cx, cy, a0 in centers:
            for k in range(corners + 1):
                phi = a0 + (k / corners) * 0.5 * pi
                points.append((cx + r * cos(phi), cy + r * sin(phi), z))
        if i:
            for j in range(n):
                a = (i - 1) * n + j
                c = (i - 1) * n + (j + 1) % n
                faces.append((a, c, c + n, a + n))
                smooth.append(True)
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(points) - n, len(points))))
    scope.mesh(points, faces, mat, smooth=smooth + [False, False])


def _winter_tree(scope, rng, bark, twig, soil, kerb, height_scale=1.0, whitewash=True):
    """Multi-order winter deciduous street tree (Sophora/Fraxinus) with lacy terminal twigs."""
    scope.box((0.0, 0.0, 0.156), (1.28, 1.28, 0.014), soil)
    for s in (-1, 1):
        scope.box((s * 0.68, 0.0, 0.175), (0.09, 1.44, 0.05), kerb)
        scope.box((0.0, s * 0.68, 0.175), (1.28, 0.09, 0.05), kerb)

    h_trunk = rng.uniform(2.45, 3.15) * height_scale
    r_base = rng.uniform(0.145, 0.19) * height_scale
    lean_x = rng.uniform(-0.15, 0.15)
    lean_y = rng.uniform(-0.15, 0.15)
    if whitewash:
        white = twig[1]
        scope.cylinder((0.0, 0.0, 0.16), (lean_x * 0.42, lean_y * 0.42, 1.28), r_base, white, 8, r2=r_base * 0.85)
        scope.cylinder(
            (lean_x * 0.42, lean_y * 0.42, 1.26),
            (lean_x, lean_y, h_trunk),
            r_base * 0.85,
            bark,
            8,
            r2=r_base * 0.66,
        )
    else:
        scope.cylinder((0.0, 0.0, 0.16), (lean_x, lean_y, h_trunk), r_base, bark, 8, r2=r_base * 0.66)

    crotch = (lean_x, lean_y, h_trunk)
    n_primary = 6
    az0 = rng.random() * tau
    for i in range(n_primary):
        az = az0 + i * (tau / n_primary) + rng.uniform(-0.24, 0.24)
        spread1 = rng.uniform(1.10, 1.80) * height_scale
        rise1 = rng.uniform(1.85, 2.65) * height_scale
        p1 = (crotch[0] + spread1 * cos(az), crotch[1] + spread1 * sin(az), crotch[2] + rise1)
        scope.cylinder(crotch, p1, r_base * 0.50, bark, 6, r2=r_base * 0.26)
        for sub in (-1, 1):
            az2 = az + sub * rng.uniform(0.30, 0.66)
            spread2 = rng.uniform(0.90, 1.50) * height_scale
            rise2 = rng.uniform(1.20, 1.95) * height_scale
            p2 = (p1[0] + spread2 * cos(az2), p1[1] + spread2 * sin(az2), p1[2] + rise2)
            scope.cylinder(p1, p2, r_base * 0.25, twig[0], 5, r2=r_base * 0.10)
            for k in range(4):
                az3 = az2 + (k - 1.5) * 0.42 + rng.uniform(-0.16, 0.16)
                s3 = rng.uniform(0.55, 1.02) * height_scale
                r3 = rng.uniform(0.55, 1.12) * height_scale
                p3 = (p2[0] + s3 * cos(az3), p2[1] + s3 * sin(az3), p2[2] + r3)
                scope.beam(p2, p3, 0.024, 0.022, twig[0])
                for tip in (-1, 1):
                    az4 = az3 + tip * 0.45
                    p4 = (p3[0] + 0.42 * height_scale * cos(az4), p3[1] + 0.42 * height_scale * sin(az4), p3[2] + 0.46 * height_scale)
                    scope.beam(p3, p4, 0.013, 0.012, twig[0])


def build_greenery(ir, root):
    """Winter bare street-tree colonnades and pruned evergreen hedges."""
    bark = ir.mat("ZGCN_G_Bark", "#4d443b", rough=0.90)
    twig = ir.mat("ZGCN_G_Twig", "#5c5247", rough=0.87)
    lime = ir.mat("ZGCN_G_Whitewash", "#dcdad2", rough=0.84)
    soil = ir.mat("ZGCN_G_Soil", "#453d32", rough=0.95)
    kerb = ir.mat("ZGCN_G_PitKerb", "#8e8e88", rough=0.76)
    hedge_dk = ir.mat("ZGCN_G_HedgeDark", "#2c3d2b", kind="leaf", rough=0.80)
    hedge_md = ir.mat("ZGCN_G_HedgeMid", "#384b34", kind="leaf", rough=0.78)
    pine = ir.mat("ZGCN_G_Pine", "#253829", kind="leaf", rough=0.76)

    rng = Random(202601)

    # 1. South sidewalk winter street-tree row (avoiding T-junction x in [-49, -21])
    south_xs = [-91.0, -79.5, -68.0, -56.5, -15.0, -3.5, 8.0, 19.5, 31.0, 42.5, 54.0,
                66.0, 78.0, 91.5, 104.0, 117.0, 130.0, 144.0, 158.0, 172.0, 186.0]
    for idx, x in enumerate(south_xs):
        _winter_tree(
            root.child((x, -16.4, 0.0)),
            Random(3100 + idx),
            bark,
            (twig, lime),
            soil,
            kerb,
            height_scale=rng.uniform(0.92, 1.15),
            whitewash=True,
        )

    # Side-street T-junction winter trees framing Ideal Plaza & Drum Tower flanks
    for idx, (tx, ty) in enumerate((
        (-47.4, -36.0), (-47.4, -52.0), (-47.4, -68.0), (-47.4, -84.0), (-47.4, -102.0),
        (-22.6, -38.0), (-22.6, -56.0), (-22.6, -74.0), (-22.6, -94.0), (-22.6, -112.0),
    )):
        _winter_tree(root.child((tx, ty, 0.0)), Random(3500 + idx), bark, (twig, lime), soil, kerb, 0.96, True)

    # 2. Forecourt winter trees & pruned dark hedges in front of Ideal Plaza & SPIC
    for idx, (tx, ty, sc) in enumerate((
        (-61.0, -28.0, 1.04),
        (-74.0, -28.5, 0.95),
        (-88.0, -28.0, 1.02),
        (-8.0, -29.0, 0.94),
        (26.0, -26.8, 1.04),
        (44.0, -26.8, 1.00),
    )):
        _winter_tree(root.child((tx, ty, 0.0)), Random(3300 + idx), bark, (twig, lime), soil, kerb, sc, False)

    for hx, hy, hw, hd in (
        (-72.0, -31.2, 34.0, 1.45),
        (38.0, -28.4, 34.0, 1.35),
        (98.0, -28.4, 42.0, 1.35),
    ):
        root.box((hx, hy, 0.30), (hw + 0.3, hd + 0.3, 0.30), kerb)
        root.box((hx, hy, 0.72), (hw, hd, 0.56), hedge_dk if hx < 0 else hedge_md)

    for px, py, ph in ((-63.5, -24.5, 4.8), (-78.5, -24.8, 5.2)):
        root.cylinder((px, py, 0.15), (px, py, ph * 0.45), 0.13, bark, 7, r2=0.08)
        for layer in range(4):
            z0 = 1.45 + layer * 0.78
            rad = (1.45 - layer * 0.26)
            root.cylinder((px, py, z0), (px, py, z0 + 0.86), rad, pine, 10, r2=rad * 0.30)

    # 3. North-side golden-brown winter poplar/willow row in front of red-roofed 6F blocks
    tan_twig = ir.mat("ZGCN_G_NorthTwig", "#8a7558", rough=0.86)
    for idx, x in enumerate(range(-82, 195, 13)):
        _winter_tree(
            root.child((float(x), 46.8, 0.0)),
            Random(4100 + idx),
            bark,
            (tan_twig, lime),
            soil,
            kerb,
            height_scale=rng.uniform(0.95, 1.18),
            whitewash=True,
        )
    root.box((65.0, 44.6, 0.58), (295.0, 1.15, 0.86), hedge_md)
    root.box((85.0, 26.8, 0.66), (310.0, 0.62, 0.52), hedge_dk)


def _city_bus(scope, mats):
    """Smooth lofted 11.6 m green-and-lime Beijing electric city bus (+X forward)."""
    L, hw = 11.6, 1.25
    h = L * 0.5
    for ax in (-3.35, 3.25):
        for s in (-1, 1):
            y0, y1 = s * (hw - 0.24), s * hw
            scope.cylinder((ax, y0, 0.48), (ax, y1, 0.48), 0.485, mats["tire"], 22)
            scope.cylinder((ax, y0 - s * 0.006, 0.48), (ax, y1 + s * 0.006, 0.48), 0.29, mats["rim"], 14)
    _shell(scope, mats["bus_green"], (
        (0.26, hw - 0.03, -h + 0.05, h - 0.05, 0.18),
        (0.55, hw, -h, h, 0.20),
        (1.22, hw, -h, h, 0.20),
    ))
    _shell(scope, mats["bus_lime"], (
        (1.22, hw + 0.006, -h - 0.01, h + 0.01, 0.20),
        (1.56, hw + 0.006, -h - 0.01, h + 0.01, 0.20),
    ))
    _shell(scope, mats["bus_glass"], (
        (1.56, hw - 0.01, -h + 0.02, h - 0.02, 0.20),
        (2.74, hw - 0.035, -h + 0.08, h - 0.10, 0.22),
    ))
    _shell(scope, mats["bus_green"], (
        (2.74, hw - 0.03, -h + 0.07, h - 0.09, 0.22),
        (3.04, hw - 0.08, -h + 0.16, h - 0.18, 0.24),
        (3.11, hw - 0.20, -h + 0.30, h - 0.32, 0.25),
    ))
    _shell(scope, mats["white"], (
        (3.11, 0.84, -3.1, 2.5, 0.16),
        (3.27, 0.76, -2.9, 2.3, 0.16),
    ))
    for px in (-5.58, -3.75, -1.88, 0.0, 1.88, 3.75, 5.52):
        scope.box((px, 0.0, 2.15), (0.12, hw * 1.97, 1.18), mats["dark"])
    scope.box((-h - 0.01, 0.0, 2.66), (0.06, 1.48, 0.26), mats["dark"])
    scope.box((-h - 0.045, 0.0, 2.66), (0.02, 1.12, 0.14), mats["led"])
    for s in (-1, 1):
        scope.box((-h - 0.01, s * 1.02, 0.92), (0.05, 0.18, 0.44), mats["tail"])
        scope.box((-h - 0.01, s * 1.02, 0.58), (0.05, 0.18, 0.15), mats["amber"])
        scope.box((h + 0.01, s * 0.96, 0.76), (0.05, 0.26, 0.20), mats["head"])
    scope.box((-h - 0.02, 0.0, 0.56), (0.03, 0.44, 0.13), mats["plate"])


def _car(scope, mats, body_mat, suv=False):
    """Smooth lofted multi-section sedan / SUV grounded at Z=0 (+X forward)."""
    half = 2.34 if suv else 2.27
    hw = 0.93 if suv else 0.90
    r = 0.348 if suv else 0.322
    h_belt = 0.94 if suv else 0.85
    h_top = 1.66 if suv else 1.45
    rear_cab = -1.72 if suv else -1.02
    for ax in (-1.38, 1.38):
        for s in (-1, 1):
            y0, y1 = s * (hw - 0.21), s * (hw - 0.01)
            scope.cylinder((ax, y0, r - 0.004), (ax, y1, r - 0.004), r, mats["tire"], 22)
            scope.cylinder((ax, y0 - s * 0.005, r - 0.004), (ax, y1 + s * 0.005, r - 0.004), r * 0.58, mats["rim"], 14)
    # Lower body shell with rounded plan corners & hood/trunk taper
    _shell(scope, body_mat, (
        (0.19, hw - 0.04, -half + 0.08, half - 0.10, 0.18),
        (0.46, hw, -half, half, 0.22),
        (h_belt - 0.04, hw - 0.01, -half + 0.04, half - 0.06, 0.22),
        (h_belt + 0.04, hw - 0.06, -half + 0.20, half - 0.28, 0.20),
    ))
    # Glazed greenhouse cabin with slanted windshield & rear glass
    _shell(scope, mats["car_glass"], (
        (h_belt + 0.03, hw - 0.075, -1.82, 1.18, 0.17),
        (h_top - 0.16, hw - 0.135, rear_cab - 0.14, 0.58, 0.18),
        (h_top - 0.04, hw - 0.19, rear_cab, 0.34, 0.17),
    ))
    # Roof cap
    _shell(scope, body_mat, (
        (h_top - 0.05, hw - 0.185, rear_cab - 0.02, 0.36, 0.17),
        (h_top, hw - 0.25, rear_cab + 0.08, 0.24, 0.14),
    ))
    # A/B/C pillars, side mirrors, grille & wraparound lamps
    for s in (-1, 1):
        yw = s * (hw - 0.075)
        yr = s * (hw - 0.185)
        scope.beam((1.14, yw, h_belt + 0.03), (0.34, yr, h_top - 0.04), 0.075, 0.07, body_mat)
        scope.beam((-0.22, yw, h_belt + 0.03), (-0.25, yr, h_top - 0.04), 0.095, 0.06, mats["dark"])
        scope.beam((-1.72, yw, h_belt + 0.03), (rear_cab, yr, h_top - 0.04), 0.115, 0.09, body_mat)
        scope.box((0.76, s * (hw + 0.07), h_belt + 0.11), (0.16, 0.14, 0.10), body_mat)
        scope.box((-half + 0.02, s * (hw - 0.25), h_belt - 0.12), (0.08, 0.34, 0.13), mats["tail"])
        scope.box((half - 0.03, s * (hw - 0.25), h_belt - 0.16), (0.09, 0.32, 0.12), mats["head"])
    scope.box((half - 0.01, 0.0, 0.48), (0.05, 0.84, 0.22), mats["dark"])
    scope.box((-half - 0.01, 0.0, 0.48), (0.04, 0.44, 0.13), mats["plate"])
    scope.box((half + 0.015, 0.0, 0.42), (0.03, 0.44, 0.13), mats["plate"])


def _cyclist(scope, mats, coat_mat):
    """Grounded e-bike / commuter cyclist oriented along +X."""
    for ax in (-0.56, 0.56):
        scope.cylinder((ax, -0.04, 0.27), (ax, 0.04, 0.27), 0.275, mats["tire"], 16)
        scope.cylinder((ax, -0.045, 0.27), (ax, 0.045, 0.27), 0.16, mats["rim"], 12)
    scope.beam((-0.56, 0.0, 0.28), (0.05, 0.0, 0.56), 0.08, 0.10, mats["dark"])
    scope.beam((0.05, 0.0, 0.48), (0.44, 0.0, 0.96), 0.07, 0.08, mats["dark"])
    scope.box((-0.14, 0.0, 0.68), (0.36, 0.24, 0.12), mats["dark"])
    scope.beam((0.42, -0.28, 0.98), (0.42, 0.28, 0.98), 0.04, 0.04, mats["rim"])
    scope.box((-0.10, 0.0, 1.12), (0.30, 0.38, 0.56), coat_mat)
    scope.cylinder((-0.06, 0.0, 1.44), (-0.02, 0.0, 1.66), 0.115, mats["dark"], 10)
    for s in (-1, 1):
        scope.beam((-0.12, s * 0.12, 0.84), (0.06, s * 0.13, 0.38), 0.11, 0.11, mats["dark"])
        scope.beam((-0.04, s * 0.18, 1.28), (0.38, s * 0.22, 0.98), 0.08, 0.08, coat_mat)


def build_traffic(ir, root):
    """Grounded vehicles and non-motorized riders matching ZGC_01_axis & ZGC_01_facade."""
    mats = {
        "tire": ir.mat("ZGCN_V_Tire", "#1f2124", rough=0.78),
        "rim": ir.mat("ZGCN_V_Rim", "#a5adb3", kind="metal", rough=0.30, metal=0.72),
        "dark": ir.mat("ZGCN_V_Dark", "#252930", rough=0.52, metal=0.18),
        "white": ir.mat("ZGCN_V_White", "#ecebe6", kind="paint", rough=0.26, metal=0.14),
        "silver": ir.mat("ZGCN_V_Silver", "#9ea4aa", kind="paint", rough=0.28, metal=0.48),
        "black_car": ir.mat("ZGCN_V_Black", "#23272e", kind="paint", rough=0.22, metal=0.35),
        "navy_car": ir.mat("ZGCN_V_Navy", "#2c3d52", kind="paint", rough=0.25, metal=0.36),
        "bus_green": ir.mat("ZGCN_V_BusGreen", "#4d8a3c", kind="paint", rough=0.30, metal=0.15),
        "bus_lime": ir.mat("ZGCN_V_BusLime", "#8ab846", kind="paint", rough=0.30, metal=0.12),
        "bus_glass": ir.mat("ZGCN_V_BusGlass", "#22343d", kind="glass", rough=0.09, metal=0.10),
        "car_glass": ir.mat("ZGCN_V_CarGlass", "#233542", kind="glass", rough=0.08, metal=0.12),
        "tail": ir.mat("ZGCN_V_Tail", "#ba2620", rough=0.20, emit=0.25),
        "head": ir.mat("ZGCN_V_Head", "#e8eef2", rough=0.15, emit=0.35),
        "amber": ir.mat("ZGCN_V_Amber", "#df8d22", rough=0.26, emit=0.18),
        "led": ir.mat("ZGCN_V_LED", "#ff9b2e", rough=0.32, emit=1.10),
        "plate": ir.mat("ZGCN_V_Plate", "#244c8a", rough=0.36),
        "jacket_blue": ir.mat("ZGCN_V_JacketBlue", "#2b4d7e", rough=0.72),
    }

    # 1. Signature green Beijing city bus ahead in EB service road middle lane (ZGC_01_axis)
    _city_bus(root.child((56.0, -0.4, 0.0), 0.0), mats)

    # 2. White sedan turning across the south T-junction zebra crosswalk (ZGC_01_facade right!)
    _car(root.child((-43.2, -16.5, 0.0), 0.22), mats, mats["white"], suv=False)

    # 3. Main expressway vehicles visible to the left of the gore chevron (ZGC_01_axis left!)
    _car(root.child((16.5, 12.4, 0.0), 0.0), mats, mats["black_car"], suv=False)
    _car(root.child((1.5, 19.6, 0.0), 0.0), mats, mats["white"], suv=True)
    _car(root.child((48.0, 16.0, 0.0), 0.0), mats, mats["silver"], suv=False)
    _car(root.child((92.0, 12.4, 0.0), 0.0), mats, mats["white"], suv=False)
    _car(root.child((118.0, 3.5, 0.0), 0.0), mats, mats["navy_car"], suv=True)
    _car(root.child((38.0, 34.1, 0.0), pi), mats, mats["white"], suv=False)
    _car(root.child((84.0, 37.7, 0.0), pi), mats, mats["black_car"], suv=True)

    # 4. E-bike & bicycle commuters in the service-road bike lane
    _cyclist(root.child((8.5, -9.6, 0.0), 0.0), mats, mats["dark"])
    _cyclist(root.child((14.2, -11.4, 0.0), 0.0), mats, mats["jacket_blue"])
    _cyclist(root.child((-49.0, -8.8, 0.0), 0.0), mats, mats["dark"])
