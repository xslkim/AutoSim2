"""Winter trees, tour coach, Beichen West Rd cars & Water Cube plaza visitors for BJ03 B04 oly.

Unified local frame: `origin = (-6450.0, 8880.0, 0.0)`, `rotation_deg = 0.0`.
HARD NORTH TILE LIMIT: `y <= +118.5 m` (since Y = 9000.0 is y = +120.0).
"""

from math import cos, pi, sin, tau
from random import Random


def _shell_y(scope, mat, rows, corners=4):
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


def _winter_ash_tree(scope, rng, bark, twig, soil, kerb, scale=1.0, whitewash=None):
    """Tall winter Fraxinus/Sophora ceremonial street tree with fine bare twig crown."""
    scope.box((0.0, 0.0, 0.01), (1.28, 1.28, 0.02), soil)
    for s in (-1, 1):
        scope.box((s * 0.68, 0.0, 0.03), (0.09, 1.42, 0.05), kerb)
        scope.box((0.0, s * 0.68, 0.03), (1.28, 0.09, 0.05), kerb)

    h_trunk = rng.uniform(2.85, 3.55) * scale
    r0 = rng.uniform(0.15, 0.20) * scale
    lx, ly = rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14)
    if whitewash is not None:
        scope.cylinder((0.0, 0.0, 0.02), (lx * 0.38, ly * 0.38, 1.22), r0, whitewash, 8, r2=r0 * 0.85)
        scope.cylinder((lx * 0.38, ly * 0.38, 1.20), (lx, ly, h_trunk), r0 * 0.85, bark, 8, r2=r0 * 0.66)
    else:
        scope.cylinder((0.0, 0.0, 0.02), (lx, ly, h_trunk), r0, bark, 8, r2=r0 * 0.66)

    crotch = (lx, ly, h_trunk)
    az0 = rng.random() * tau
    for i in range(6):
        az = az0 + i * (tau / 6.0) + rng.uniform(-0.22, 0.22)
        sp1 = rng.uniform(1.20, 1.95) * scale
        rs1 = rng.uniform(2.35, 3.35) * scale
        p1 = (crotch[0] + sp1 * cos(az), crotch[1] + sp1 * sin(az), crotch[2] + rs1)
        scope.cylinder(crotch, p1, r0 * 0.50, bark, 6, r2=r0 * 0.25)
        for sub in (-1, 1):
            az2 = az + sub * rng.uniform(0.28, 0.60)
            sp2 = rng.uniform(0.95, 1.55) * scale
            rs2 = rng.uniform(1.65, 2.55) * scale
            p2 = (p1[0] + sp2 * cos(az2), p1[1] + sp2 * sin(az2), p1[2] + rs2)
            scope.cylinder(p1, p2, r0 * 0.24, twig, 5, r2=r0 * 0.09)
            for k in range(4):
                az3 = az2 + (k - 1.5) * 0.38
                p3 = (
                    p2[0] + 0.78 * scale * cos(az3),
                    p2[1] + 0.78 * scale * sin(az3),
                    p2[2] + rng.uniform(0.75, 1.35) * scale,
                )
                scope.beam(p2, p3, 0.022, 0.020, twig)
                for tip in (-1, 1):
                    az4 = az3 + tip * 0.42
                    p4 = (p3[0] + 0.42 * scale * cos(az4), p3[1] + 0.42 * scale * sin(az4), p3[2] + 0.52 * scale)
                    scope.beam(p3, p4, 0.012, 0.011, twig)


def build_greenery(ir, root):
    """Ceremonial winter street-tree colonnades on Beichen West Rd & Water Cube grove."""
    bark = ir.mat("OLY_G_Bark", "#4a4239", rough=0.90)
    twig = ir.mat("OLY_G_Twig", "#5c5247", rough=0.87)
    soil = ir.mat("OLY_G_Soil", "#433b30", rough=0.95)
    kerb = ir.mat("OLY_G_Kerb", "#8d8d87", rough=0.76)
    evergreen = ir.mat("OLY_G_Evergreen", "#334634", kind="leaf", rough=0.78)

    rng = Random(202604)
    # 1. West sidewalk winter trees directly in front of Pangu Plaza colonnade (OLY_02_facade foreground!)
    # Keep y strictly <= +109.0 so outer twigs stay <= +114.5 < +118.5!
    west_ys = [-128.0, -115.0, -102.0, -89.0, -76.0, -63.0, -50.0, -37.0,
               -12.5, -4.5, 3.5, 11.5, 19.5, 42.0, 53.0, 64.0, 75.0, 86.0, 97.0, 107.0]
    for idx, y in enumerate(west_ys):
        sc = 1.22 if -16.0 <= y <= 22.0 else rng.uniform(0.96, 1.15)
        _winter_ash_tree(root.child((-18.4, y, 0.15)), Random(7100 + idx), bark, twig, soil, kerb, scale=sc)

    # 2. East sidewalk & Olympic park edge winter trees (OLY_02_axis right!)
    for idx, y in enumerate(range(-124, 108, 11)):
        _winter_ash_tree(root.child((26.2, float(y), 0.15)), Random(7200 + idx), bark, twig, soil, kerb, scale=1.05)
        if idx % 2 == 0:
            _winter_ash_tree(root.child((33.5, float(y) + 4.0, 0.15)), Random(7300 + idx), bark, twig, soil, kerb, scale=1.12)

    # 3. Water Cube north-east park grove (visible right of Water Cube NE corner in OLY_03_WaterCube!)
    for idx, (gx, gy) in enumerate((
        (220.0, 27.0), (225.0, 38.0), (232.0, 44.0), (218.0, 49.0), (235.0, 56.0), (212.0, 62.0),
    )):
        _winter_ash_tree(root.child((gx, gy, 0.15)), Random(7400 + idx), bark, twig, soil, kerb, scale=1.08)
        root.box((gx, gy - 2.0, 0.65), (5.2, 2.2, 1.05), evergreen)


def _tour_coach_y(scope, mats):
    """12 m champagne-gold & maroon luxury tour coach parked by Pangu Plaza (OLY_02_facade!)."""
    h, hw = 5.95, 1.26
    for ay in (-3.45, 3.35):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.24), ay, 0.50), (s * hw, ay, 0.50), 0.50, mats["tire"], 20)
            scope.cylinder((s * (hw - 0.245), ay, 0.50), (s * (hw + 0.005), ay, 0.50), 0.30, mats["rim"], 14)
    _shell_y(scope, mats["coach_maroon"], (
        (0.28, hw - 0.02, -h + 0.06, h - 0.06, 0.18),
        (1.18, hw, -h, h, 0.19),
    ))
    _shell_y(scope, mats["coach_gold"], (
        (1.18, hw + 0.005, -h - 0.01, h + 0.01, 0.19),
        (1.92, hw + 0.005, -h - 0.01, h + 0.01, 0.19),
    ))
    _shell_y(scope, mats["glass"], (
        (1.92, hw - 0.01, -h + 0.04, h - 0.08, 0.20),
        (3.18, hw - 0.05, -h + 0.12, h - 0.24, 0.22),
    ))
    _shell_y(scope, mats["coach_gold"], (
        (3.18, hw - 0.045, -h + 0.10, h - 0.22, 0.22),
        (3.52, hw - 0.16, -h + 0.24, h - 0.38, 0.24),
    ))
    for py in (-5.6, -3.5, -1.4, 0.7, 2.8, 4.9):
        scope.box((0.0, py, 2.55), (hw * 1.98, 0.13, 1.24), mats["dark"])


def _car_y(scope, mats, body_mat, suv=False):
    half = 2.35 if suv else 2.27
    hw = 0.94 if suv else 0.90
    r = 0.35 if suv else 0.322
    hb = 0.96 if suv else 0.85
    ht = 1.68 if suv else 1.45
    rcab = -1.76 if suv else -1.02
    for ay in (-1.38, 1.38):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.21), ay, r - 0.004), (s * (hw - 0.01), ay, r - 0.004), r, mats["tire"], 20)
            scope.cylinder((s * (hw - 0.215), ay, r - 0.004), (s * (hw - 0.005), ay, r - 0.004), r * 0.58, mats["rim"], 12)
    _shell_y(scope, body_mat, (
        (0.19, hw - 0.04, -half + 0.08, half - 0.10, 0.18),
        (0.46, hw, -half, half, 0.21),
        (hb - 0.03, hw - 0.01, -half + 0.04, half - 0.06, 0.21),
        (hb + 0.04, hw - 0.06, -half + 0.18, half - 0.26, 0.19),
    ))
    _shell_y(scope, mats["glass"], (
        (hb + 0.01, hw - 0.075, -1.75, 1.08, 0.17),
        (ht - 0.14, hw - 0.145, rcab - 0.08, 0.42, 0.17),
        (ht - 0.04, hw - 0.195, rcab, 0.24, 0.15),
    ))
    _shell_y(scope, body_mat, (
        (ht - 0.05, hw - 0.19, rcab - 0.02, 0.26, 0.15),
        (ht, hw - 0.25, rcab + 0.08, 0.16, 0.14),
    ))
    for s in (-1, 1):
        scope.box((s * (hw + 0.06), 0.68, hb + 0.08), (0.14, 0.15, 0.10), body_mat)
        scope.box((s * (hw - 0.26), half - 0.02, hb - 0.18), (0.34, 0.09, 0.13), mats["head"])
        scope.box((s * (hw - 0.26), -half + 0.02, hb - 0.12), (0.34, 0.08, 0.13), mats["tail"])
    scope.box((0.0, half + 0.005, 0.52), (0.86, 0.05, 0.32), mats["dark"])
    scope.box((0.0, half + 0.025, 0.44), (0.44, 0.03, 0.13), mats["plate"])


def _pedestrian(scope, coat_mat, trouser_mat, skin_mat, scale=1.0):
    """Grounded winter pedestrian on Water Cube plaza (Z=0 in scope)."""
    for s in (-1, 1):
        scope.box((s * 0.10 * scale, 0.02 * s, 0.045 * scale), (0.11 * scale, 0.23 * scale, 0.09 * scale), trouser_mat)
        scope.cylinder((s * 0.10 * scale, 0.02 * s, 0.09 * scale), (s * 0.09 * scale, 0.0, 0.86 * scale), 0.075 * scale, trouser_mat, 8)
    _shell_y(scope, coat_mat, (
        (0.82 * scale, 0.19 * scale, -0.12 * scale, 0.12 * scale, 0.07 * scale),
        (1.38 * scale, 0.21 * scale, -0.14 * scale, 0.13 * scale, 0.08 * scale),
        (1.46 * scale, 0.10 * scale, -0.09 * scale, 0.08 * scale, 0.05 * scale),
    ), corners=3)
    for s in (-1, 1):
        scope.cylinder((s * 0.21 * scale, 0.0, 1.34 * scale), (s * 0.24 * scale, 0.04 * scale, 0.86 * scale), 0.06 * scale, coat_mat, 7)
    scope.cylinder((0.0, 0.0, 1.46 * scale), (0.0, 0.0, 1.68 * scale), 0.095 * scale, skin_mat, 10)


def build_traffic(ir, root):
    """Tour coach, Beichen West Rd vehicles, e-bike courier, and Water Cube plaza visitors."""
    mats = {
        "tire": ir.mat("OLY_V_Tire", "#1f2124", rough=0.78),
        "rim": ir.mat("OLY_V_Rim", "#a6aeb5", kind="metal", rough=0.30, metal=0.72),
        "dark": ir.mat("OLY_V_Dark", "#21252c", rough=0.48, metal=0.20),
        "white": ir.mat("OLY_V_White", "#efeee9", kind="paint", rough=0.24, metal=0.14),
        "black": ir.mat("OLY_V_Black", "#1e2229", kind="paint", rough=0.20, metal=0.38),
        "silver": ir.mat("OLY_V_Silver", "#a8aeb4", kind="paint", rough=0.26, metal=0.50),
        "coach_gold": ir.mat("OLY_V_CoachGold", "#c8b282", kind="paint", rough=0.28, metal=0.26),
        "coach_maroon": ir.mat("OLY_V_CoachMaroon", "#5e2225", kind="paint", rough=0.30, metal=0.18),
        "red_coat": ir.mat("OLY_V_RedCoat", "#b82928", rough=0.72),
        "blue_coat": ir.mat("OLY_V_BlueCoat", "#2764ab", rough=0.70),
        "skin": ir.mat("OLY_V_Skin", "#c59474", rough=0.65),
        "glass": ir.mat("OLY_V_Glass", "#22343f", kind="glass", rough=0.085, metal=0.12),
        "head": ir.mat("OLY_V_Head", "#edf2f6", rough=0.15, emit=0.35),
        "tail": ir.mat("OLY_V_Tail", "#be2620", rough=0.20, emit=0.25),
        "plate": ir.mat("OLY_V_Plate", "#234b88", rough=0.36),
    }

    # 1. OLY_02_facade vehicles: Champagne-gold & maroon tour coach + black luxury sedan + blue courier rider
    _tour_coach_y(root.child((-14.2, -1.5, 0.0), pi), mats)
    _car_y(root.child((-19.5, 23.0, 0.06), -0.32 * pi), mats, mats["black"], suv=False)
    # Delivery scooter rider in front of tour coach
    root.box((-11.8, -1.8, 0.48), (0.55, 1.35, 0.46), mats["dark"])
    _pedestrian(root.child((-11.8, -1.8, 0.22), pi), mats["blue_coat"], mats["dark"], mats["skin"], scale=0.88)

    # 2. OLY_02_axis vehicles: White Audi SUV in left southbound lane + dark sedans along Beichen West Rd
    _car_y(root.child((-6.5, -36.0, 0.0), pi), mats, mats["white"], suv=True)
    _car_y(root.child((-1.8, 12.0, 0.0), pi), mats, mats["black"], suv=False)
    _car_y(root.child((1.6, 48.0, 0.0), pi), mats, mats["silver"], suv=False)
    _car_y(root.child((13.5, -18.0, 0.0), 0.0), mats, mats["black"], suv=False)
    _car_y(root.child((17.2, 32.0, 0.0), 0.0), mats, mats["white"], suv=True)

    # 3. OLY_03_WaterCube East Plaza visitors (red-jacket foreground visitor, pairs near gate, tour group on right)
    _pedestrian(root.child((268.0, -24.5, 0.15), 0.4), mats["red_coat"], mats["dark"], mats["skin"], scale=1.02)
    _pedestrian(root.child((252.0, 3.5, 0.15), 1.4), mats["dark"], mats["dark"], mats["skin"], scale=0.98)
    _pedestrian(root.child((253.2, 1.8, 0.15), 1.6), mats["red_coat"], mats["dark"], mats["skin"], scale=0.95)
    for idx in range(9):
        gx = 254.0 + (idx % 3) * 2.2
        gy = 21.0 + (idx // 3) * 2.4
        _pedestrian(root.child((gx, gy, 0.15), 1.2 + 0.2 * idx), mats["dark"], mats["dark"], mats["skin"], scale=0.97)
