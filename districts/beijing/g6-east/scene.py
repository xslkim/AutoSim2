"""Winter street trees, forecourt parked cars, police SUV, and bikes for BJ03 B03 g6-east.

Unified frame: `origin = (-7940.0, 10032.0, 0.0)`, `rotation_deg = 0.0`.
Diagonal G6 East Service Road sub-frame rotated +24.0 deg CCW from North (+Y_c = NNW,
+X_c = ENE into Red Star Macalline forecourt). All vertices stay strictly inside
local `x in [-58.5, +205.0], y in [-30.5, +255.0]`.
"""

from math import cos, pi, radians, sin, tau
from random import Random


def _shell_y(scope, mat, rows, corners=4):
    """Lofted rounded-rectangle cross-sections along scope +Y (front=+Y, rear=-Y)."""
    points, faces, smooth = [], [], []
    n = (corners + 1) * 4
    for i, (z, hw, rear, front, r) in enumerate(rows):
        centers = (
            (hw - r, front - r, 0.0),
            (-hw + r, front - r, 0.5 * pi),
            (-hw + r, rear + r, pi),
            (hw - r, rear + r, 1.5 * pi),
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


def _winter_scholar_tree(scope, rng, bark, twig, lime, soil, kerb, scale=1.0):
    """Spreading winter Sophora/scholar street tree with fine lacy bare branches."""
    scope.box((0.0, 0.0, 0.01), (1.26, 1.26, 0.02), soil)
    for s in (-1, 1):
        scope.box((s * 0.67, 0.0, 0.03), (0.08, 1.40, 0.05), kerb)
        scope.box((0.0, s * 0.67, 0.03), (1.26, 0.08, 0.05), kerb)

    h_trunk = rng.uniform(2.6, 3.3) * scale
    r0 = rng.uniform(0.15, 0.20) * scale
    lx, ly = rng.uniform(-0.16, 0.16), rng.uniform(-0.16, 0.16)
    scope.cylinder((0.0, 0.0, 0.02), (lx * 0.38, ly * 0.38, 1.25), r0, lime, 8, r2=r0 * 0.85)
    scope.cylinder((lx * 0.38, ly * 0.38, 1.23), (lx, ly, h_trunk), r0 * 0.85, bark, 8, r2=r0 * 0.65)

    crotch = (lx, ly, h_trunk)
    az0 = rng.random() * tau
    for i in range(6):
        az = az0 + i * (tau / 6.0) + rng.uniform(-0.24, 0.24)
        sp1 = rng.uniform(1.35, 2.25) * scale
        rs1 = rng.uniform(2.05, 2.95) * scale
        p1 = (crotch[0] + sp1 * cos(az), crotch[1] + sp1 * sin(az), crotch[2] + rs1)
        scope.cylinder(crotch, p1, r0 * 0.48, bark, 6, r2=r0 * 0.25)
        for sub in (-1, 1):
            az2 = az + sub * rng.uniform(0.32, 0.65)
            sp2 = rng.uniform(1.05, 1.75) * scale
            rs2 = rng.uniform(1.35, 2.15) * scale
            p2 = (p1[0] + sp2 * cos(az2), p1[1] + sp2 * sin(az2), p1[2] + rs2)
            scope.cylinder(p1, p2, r0 * 0.24, twig, 5, r2=r0 * 0.09)
            for k in range(4):
                az3 = az2 + (k - 1.5) * 0.40
                p3 = (
                    p2[0] + 0.82 * scale * cos(az3),
                    p2[1] + 0.82 * scale * sin(az3),
                    p2[2] + rng.uniform(0.65, 1.25) * scale,
                )
                scope.beam(p2, p3, 0.022, 0.020, twig)
                for tip in (-1, 1):
                    az4 = az3 + tip * 0.44
                    p4 = (p3[0] + 0.45 * scale * cos(az4), p3[1] + 0.45 * scale * sin(az4), p3[2] + 0.48 * scale)
                    scope.beam(p3, p4, 0.012, 0.011, twig)


def build_greenery(ir, root):
    """Roadside winter scholar-tree row & evergreens in front of Red Star Macalline."""
    cor = root.child((0.0, 0.0, 0.0), radians(24.0))
    bark = ir.mat("G6E_G_Bark", "#554a3f", rough=0.90)
    twig = ir.mat("G6E_G_Twig", "#756754", rough=0.86)
    lime = ir.mat("G6E_G_Lime", "#dfddd4", rough=0.84)
    soil = ir.mat("G6E_G_Soil", "#473e33", rough=0.95)
    kerb = ir.mat("G6E_G_Kerb", "#8e8e88", rough=0.76)
    pine = ir.mat("G6E_G_Pine", "#2d402d", kind="leaf", rough=0.78)
    hedge = ir.mat("G6E_G_Hedge", "#3a4d35", kind="leaf", rough=0.80)

    rng = Random(202603)
    # Roadside winter scholar trees along u = +7.4 (skipping driveway throat s in [9..29] and bus shelter s in [44..53])
    tree_ss = [32.0, 41.0, 56.5, 67.5, 79.0, 91.0, 103.0, 115.0, 127.0, 139.0]
    for idx, s in enumerate(tree_ss):
        sc = 1.24 if s < 50.0 else rng.uniform(0.96, 1.16)
        _winter_scholar_tree(cor.child((7.4, s, 0.14)), Random(6100 + idx), bark, twig, lime, soil, kerb, scale=sc)

    # Evergreen cypresses & low hedge islands near mall north corner (s ~ 58..84, u ~ 21.5)
    for px, ps in ((21.0, 56.0), (21.5, 68.0), (21.0, 80.0)):
        cor.cylinder((px, ps, 0.14), (px, ps, 2.2), 0.12, bark, 7, r2=0.07)
        for k in range(4):
            z0 = 1.3 + k * 0.75
            rad = 1.35 - k * 0.25
            cor.cylinder((px, ps, z0), (px, ps, z0 + 0.85), rad, pine, 9, r2=rad * 0.30)
    cor.box((22.5, 70.0, 0.44), (1.4, 24.0, 0.56), hedge)


def _car_y(scope, mats, body_mat, suv=False, police=False):
    """Smooth lofted sedan / SUV facing +Y in scope."""
    half = 2.34 if suv else 2.26
    hw = 0.93 if suv else 0.89
    r = 0.35 if suv else 0.32
    hb = 0.96 if suv else 0.84
    ht = 1.68 if suv else 1.44
    rcab = -1.78 if suv else -1.02
    for ay in (-1.38, 1.38):
        for s in (-1, 1):
            x0, x1 = s * (hw - 0.21), s * (hw - 0.01)
            scope.cylinder((x0, ay, r - 0.004), (x1, ay, r - 0.004), r, mats["tire"], 20)
            scope.cylinder((x0 - s * 0.004, ay, r - 0.004), (x1 + s * 0.004, ay, r - 0.004), r * 0.58, mats["rim"], 12)
    _shell_y(scope, body_mat, (
        (0.19, hw - 0.04, -half + 0.08, half - 0.10, 0.18),
        (0.46, hw, -half, half, 0.21),
        (hb - 0.03, hw - 0.01, -half + 0.04, half - 0.06, 0.21),
        (hb + 0.04, hw - 0.06, -half + 0.18, half - 0.26, 0.19),
    ))
    if police:
        # Blue-black police side swoosh & roof red-blue lightbar (QH_02_facade center signature!)
        for s in (-1, 1):
            scope.box((s * (hw + 0.006), -0.15, 0.62), (0.015, 2.85, 0.24), mats["police_navy"])
        scope.box((0.0, -0.25, ht + 0.06), (1.06, 0.24, 0.10), mats["rim"])
        scope.box((-0.28, -0.25, ht + 0.07), (0.44, 0.22, 0.09), mats["tail"])
        scope.box((0.28, -0.25, ht + 0.07), (0.44, 0.22, 0.09), mats["police_blue"])
    _shell_y(scope, mats["glass"], (
        (hb + 0.03, hw - 0.075, -1.80, 1.18, 0.17),
        (ht - 0.15, hw - 0.135, rcab - 0.12, 0.58, 0.18),
        (ht - 0.04, hw - 0.185, rcab, 0.34, 0.16),
    ))
    _shell_y(scope, body_mat, (
        (ht - 0.05, hw - 0.18, rcab - 0.02, 0.36, 0.16),
        (ht, hw - 0.25, rcab + 0.08, 0.24, 0.14),
    ))
    for s in (-1, 1):
        scope.box((s * (hw + 0.06), 0.74, hb + 0.10), (0.14, 0.15, 0.10), body_mat)
        scope.box((s * (hw - 0.25), half - 0.03, hb - 0.16), (0.30, 0.09, 0.12), mats["head"])
        scope.box((s * (hw - 0.25), -half + 0.02, hb - 0.12), (0.32, 0.08, 0.13), mats["tail"])
    scope.box((0.0, half - 0.01, 0.47), (0.82, 0.05, 0.22), mats["dark"])
    scope.box((0.0, half + 0.015, 0.41), (0.44, 0.03, 0.13), mats["plate"])
    scope.box((0.0, -half - 0.015, 0.48), (0.44, 0.03, 0.13), mats["plate"])


def _shared_bike(scope, mats, frame_mat):
    """Parked light-blue shared bicycle on forecourt rack (+Y forward)."""
    for ay in (-0.52, 0.52):
        scope.cylinder((-0.03, ay, 0.29), (0.03, ay, 0.29), 0.29, mats["tire"], 14)
        scope.cylinder((-0.035, ay, 0.29), (0.035, ay, 0.29), 0.21, mats["rim"], 12)
    scope.beam((0.0, -0.52, 0.29), (0.0, -0.05, 0.62), 0.04, 0.05, frame_mat)
    scope.beam((0.0, -0.05, 0.52), (0.0, 0.44, 0.88), 0.04, 0.05, frame_mat)
    scope.beam((-0.24, 0.44, 0.96), (0.24, 0.44, 0.96), 0.03, 0.03, mats["rim"])
    scope.box((0.0, 0.52, 0.82), (0.28, 0.22, 0.16), frame_mat)


def build_traffic(ir, root):
    """Police SUV, service-road traffic, forecourt parked SUVs & shared bikes."""
    cor = root.child((0.0, 0.0, 0.0), radians(24.0))
    mats = {
        "tire": ir.mat("G6E_V_Tire", "#1e2023", rough=0.78),
        "rim": ir.mat("G6E_V_Rim", "#a8b0b6", kind="metal", rough=0.30, metal=0.72),
        "dark": ir.mat("G6E_V_Dark", "#23272e", rough=0.50, metal=0.20),
        "white": ir.mat("G6E_V_White", "#efeee9", kind="paint", rough=0.24, metal=0.14),
        "silver": ir.mat("G6E_V_Silver", "#a9afb5", kind="paint", rough=0.26, metal=0.48),
        "black": ir.mat("G6E_V_Black", "#21252c", kind="paint", rough=0.22, metal=0.36),
        "red": ir.mat("G6E_V_Red", "#b83530", kind="paint", rough=0.25, metal=0.22),
        "police_navy": ir.mat("G6E_V_PoliceNavy", "#1c2d4a", kind="paint", rough=0.26, metal=0.28),
        "police_blue": ir.mat("G6E_V_PoliceBlue", "#1f6fe5", rough=0.20, emit=0.35),
        "cyan_bike": ir.mat("G6E_V_CyanBike", "#4eb3d3", kind="paint", rough=0.32, metal=0.25),
        "glass": ir.mat("G6E_V_Glass", "#22343f", kind="glass", rough=0.085, metal=0.12),
        "head": ir.mat("G6E_V_Head", "#edf2f6", rough=0.15, emit=0.35),
        "tail": ir.mat("G6E_V_Tail", "#be2620", rough=0.20, emit=0.28),
        "plate": ir.mat("G6E_V_Plate", "#234b88", rough=0.36),
    }

    # 1. White Beijing Police SUV turning into Red Star Macalline driveway apron (QH_02_facade center!)
    _car_y(cor.child((6.6, 17.5, 0.04), -0.45), mats, mats["white"], suv=True, police=True)

    # 2. Forecourt parked cars in front of Red Star Macalline (Z = +0.14 m, facing ENE +X_c = -pi/2)
    _car_y(cor.child((15.8, 16.2, 0.14), -0.5 * pi), mats, mats["white"], suv=True)
    _car_y(cor.child((15.8, 12.6, 0.14), -0.5 * pi), mats, mats["red"], suv=False)
    _car_y(cor.child((15.8, 9.0, 0.14), -0.5 * pi), mats, mats["white"], suv=True)
    _car_y(cor.child((15.8, 4.8, 0.14), -0.5 * pi), mats, mats["silver"], suv=True)
    # Second inner parking row near showroom windows (u = 22.0)
    _car_y(cor.child((21.2, 34.0, 0.14), -0.5 * pi), mats, mats["black"], suv=False)
    _car_y(cor.child((21.2, 38.5, 0.14), -0.5 * pi), mats, mats["silver"], suv=True)
    _car_y(cor.child((21.2, 43.0, 0.14), -0.5 * pi), mats, mats["white"], suv=False)

    # 3. Shared light-blue bicycles racked on the right forecourt (QH_02_facade lower-right!)
    for idx in range(6):
        _shared_bike(cor.child((10.8, 0.6 + idx * 0.95, 0.14), -0.42 * pi), mats, mats["cyan_bike"])

    # 4. Northbound traffic down G6 East Service Road (QH_02_facade mid-left!)
    _car_y(cor.child((-1.5, 42.0, 0.0), 0.0), mats, mats["black"], suv=False)
    _car_y(cor.child((-4.8, 56.0, 0.0), 0.0), mats, mats["red"], suv=False)
    _car_y(cor.child((-1.5, 78.0, 0.0), 0.0), mats, mats["white"], suv=True)
    _car_y(cor.child((-4.8, 104.0, 0.0), 0.0), mats, mats["silver"], suv=False)
