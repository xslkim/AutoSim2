"""Winter/late-autumn Olympic Park greenery, plaza cyclists, pedestrians & vehicles for BJ03 B05 oly-axis.

Unified local frame: `origin = (-5950.0, 9560.0, 0.0)`, `rotation_deg = 0.0`.
HARD TILE [-6, 9] BOUNDS: `x in [-48.5, +490.0]`, `y in [-557.5, +130.0]`.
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


def _winter_tree(scope, rng, bark, twig, soil, kerb, scale=1.0, pollarded=False, foliage_mat=None):
    """Winter bare tree, pruned pollarded plaza tree, or late-autumn foliaged broadleaf tree."""
    scope.box((0.0, 0.0, 0.01), (1.22, 1.22, 0.02), soil)
    for s in (-1, 1):
        scope.box((s * 0.65, 0.0, 0.03), (0.08, 1.36, 0.05), kerb)
        scope.box((0.0, s * 0.65, 0.03), (1.22, 0.08, 0.05), kerb)

    h_trunk = rng.uniform(2.55, 3.35) * scale
    r0 = rng.uniform(0.15, 0.21) * scale
    lx, ly = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
    scope.cylinder((0.0, 0.0, 0.02), (lx, ly, h_trunk), r0, bark, 8, r2=r0 * 0.68)

    crotch = (lx, ly, h_trunk)
    az0 = rng.random() * tau
    n_main = 5 if pollarded else 6
    for i in range(n_main):
        az = az0 + i * (tau / n_main) + rng.uniform(-0.20, 0.20)
        sp1 = rng.uniform(0.95, 1.55 if not pollarded else 1.25) * scale
        rs1 = rng.uniform(1.45 if pollarded else 2.25, 2.05 if pollarded else 3.25) * scale
        p1 = (crotch[0] + sp1 * cos(az), crotch[1] + sp1 * sin(az), crotch[2] + rs1)
        scope.cylinder(crotch, p1, r0 * 0.52, bark, 6, r2=r0 * (0.34 if pollarded else 0.25))
        if pollarded:
            for sub in (-1, 1):
                az2 = az + sub * 0.35
                p2 = (p1[0] + 0.38 * scale * cos(az2), p1[1] + 0.38 * scale * sin(az2), p1[2] + 0.55 * scale)
                scope.cylinder(p1, p2, r0 * 0.24, twig, 5, r2=r0 * 0.14)
            continue

        for sub in (-1, 1):
            az2 = az + sub * rng.uniform(0.28, 0.58)
            sp2 = rng.uniform(0.88, 1.48) * scale
            rs2 = rng.uniform(1.55, 2.45) * scale
            p2 = (p1[0] + sp2 * cos(az2), p1[1] + sp2 * sin(az2), p1[2] + rs2)
            scope.cylinder(p1, p2, r0 * 0.24, twig, 5, r2=r0 * 0.09)
            if foliage_mat is not None:
                # Late-autumn dense olive-green leaf clusters (seen on the 3 trees in front of Bird's Nest in OLY_01_facade!)
                for k in range(3):
                    ca = az2 + (k - 1) * 0.65
                    cx = p2[0] + 0.55 * scale * cos(ca)
                    cy = p2[1] + 0.55 * scale * sin(ca)
                    cz = p2[2] + (0.25 + 0.35 * k) * scale
                    w_cl = rng.uniform(1.55, 2.25) * scale
                    h_cl = rng.uniform(1.25, 1.75) * scale
                    _shell_y(
                        scope.child((cx, cy, cz - 0.5 * h_cl), ca),
                        foliage_mat,
                        (
                            (0.0, 0.32 * w_cl, -0.32 * w_cl, 0.32 * w_cl, 0.14 * w_cl),
                            (0.48 * h_cl, 0.52 * w_cl, -0.50 * w_cl, 0.50 * w_cl, 0.22 * w_cl),
                            (h_cl, 0.26 * w_cl, -0.26 * w_cl, 0.26 * w_cl, 0.11 * w_cl),
                        ),
                        corners=3,
                    )
            else:
                for k in range(4):
                    az3 = az2 + (k - 1.5) * 0.38
                    p3 = (
                        p2[0] + 0.74 * scale * cos(az3),
                        p2[1] + 0.74 * scale * sin(az3),
                        p2[2] + rng.uniform(0.70, 1.28) * scale,
                    )
                    scope.beam(p2, p3, 0.022, 0.020, twig)


def build_greenery(ir, root):
    """Trimmed winter hedges on National Stadium North Rd + bare & semi-evergreen plaza trees."""
    bark = ir.mat("OA_G_Bark", "#4b433a", rough=0.90)
    twig = ir.mat("OA_G_Twig", "#5d5348", rough=0.87)
    soil = ir.mat("OA_G_Soil", "#453c31", rough=0.95)
    kerb = ir.mat("OA_G_Kerb", "#8b8b85", rough=0.76)
    hedge = ir.mat("OA_G_Hedge", "#4d5936", kind="leaf", rough=0.84)
    hedge_top = ir.mat("OA_G_HedgeTop", "#59663e", kind="leaf", rough=0.82)
    foliage = ir.mat("OA_G_AutumnLeaf", "#495437", kind="leaf", rough=0.80)

    # 1. Foreground trimmed evergreen boxwood hedges on National Stadium North Rd (OLY_01_axis left & right!)
    # Left median hedge (x in [-46.5, -7.2], y = +12.8) — keep strictly x >= -48.0!
    root.box((-26.85, 12.8, 0.62), (39.3, 2.4, 0.96), hedge)
    root.box((-26.85, 12.8, 1.11), (38.8, 2.2, 0.08), hedge_top)
    # Right foreground corner hedge (x in [+19.5, +36.0], y = -11.5)
    root.box((27.75, -11.5, 0.58), (16.5, 2.2, 0.88), hedge)
    # East avenue median hedges (x in [+46.0, +240.0], y = +18.2 & y = -10.5)
    root.box((143.0, 18.2, 0.56), (194.0, 2.3, 0.84), hedge)
    root.box((125.0, -10.5, 0.54), (156.0, 2.1, 0.80), hedge)

    # 2. Winter bare street trees along National Stadium North Rd (OLY_01_axis left-center!)
    for idx, x in enumerate((-38.0, -27.0, -16.0, -8.5, 50.0, 62.0, 74.0, 88.0, 104.0, 122.0, 142.0)):
        _winter_tree(root.child((x, 21.8, 0.15)), Random(8100 + idx), bark, twig, soil, kerb, scale=1.18 if x < 0 else 1.02)

    # 3. Bird's Nest SW Forecourt trees (OLY_01_facade left & center-left!)
    # Far-left pruned pollarded winter trees
    _winter_tree(root.child((-35.5, -456.0, 0.15)), Random(8201), bark, twig, soil, kerb, scale=0.92, pollarded=True)
    _winter_tree(root.child((-22.5, -438.0, 0.15)), Random(8202), bark, twig, soil, kerb, scale=0.96, pollarded=False)
    # Trio of tall semi-evergreen foliaged trees standing in front of Bird's Nest left bowl in OLY_01_facade!
    for idx, (tx, ty, sc) in enumerate((
        (12.5, -418.0, 1.28),
        (36.0, -404.0, 1.20),
        (51.0, -396.0, 1.24),
    )):
        _winter_tree(root.child((tx, ty, 0.15)), Random(8300 + idx), bark, twig, soil, kerb, scale=sc, foliage_mat=foliage)


def _car_x(scope, mats, body_mat):
    """East-west vehicle along National Stadium North Rd."""
    _car_s = scope.child((0.0, 0.0, 0.0), -0.5 * pi)
    half, hw, r, hb, ht = 2.28, 0.90, 0.32, 0.85, 1.45
    for ay in (-1.38, 1.38):
        for s in (-1, 1):
            _car_s.cylinder((s * (hw - 0.21), ay, r - 0.004), (s * (hw - 0.01), ay, r - 0.004), r, mats["tire"], 18)
            _car_s.cylinder((s * (hw - 0.215), ay, r - 0.004), (s * (hw - 0.005), ay, r - 0.004), r * 0.56, mats["rim"], 12)
    _shell_y(_car_s, body_mat, (
        (0.19, hw - 0.04, -half + 0.08, half - 0.10, 0.18),
        (0.46, hw, -half, half, 0.21),
        (hb, hw - 0.03, -half + 0.08, half - 0.12, 0.20),
    ))
    _shell_y(_car_s, mats["glass"], (
        (hb - 0.01, hw - 0.08, -1.65, 1.05, 0.17),
        (ht - 0.05, hw - 0.19, -0.95, 0.26, 0.15),
    ))
    _shell_y(_car_s, body_mat, (
        (ht - 0.06, hw - 0.18, -0.96, 0.28, 0.15),
        (ht, hw - 0.24, -0.88, 0.18, 0.14),
    ))


def _pedestrian(scope, coat_mat, trouser_mat, skin_mat, scale=1.0):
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


def _cyclist(scope, coat_mat, trouser_mat, skin_mat, bike_mat, tire_mat):
    """Grounded plaza cyclist (matching cyclist crossing before Linglong Tower in OLY_01_axis!)."""
    for ay in (-0.54, 0.54):
        scope.cylinder((-0.03, ay, 0.34), (0.03, ay, 0.34), 0.34, tire_mat, 18)
    scope.beam((0.0, -0.54, 0.34), (0.0, 0.04, 0.78), 0.04, 0.04, bike_mat)
    scope.beam((0.0, 0.04, 0.78), (0.0, 0.48, 0.88), 0.04, 0.04, bike_mat)
    scope.beam((0.0, 0.54, 0.34), (0.0, 0.44, 1.04), 0.04, 0.04, bike_mat)
    scope.beam((-0.26, 0.44, 1.04), (0.26, 0.44, 1.04), 0.035, 0.035, bike_mat)
    _pedestrian(scope.child((0.0, -0.02, 0.14)), coat_mat, trouser_mat, skin_mat, scale=0.96)


def build_traffic(ir, root):
    """East-west cars on National Stadium North Rd, Linglong promenade cyclist & visitors."""
    mats = {
        "tire": ir.mat("OA_V_Tire", "#1f2124", rough=0.78),
        "rim": ir.mat("OA_V_Rim", "#a6aeb5", kind="metal", rough=0.30, metal=0.72),
        "dark": ir.mat("OA_V_Dark", "#23272f", rough=0.62),
        "white": ir.mat("OA_V_White", "#efeee9", kind="paint", rough=0.24, metal=0.14),
        "black": ir.mat("OA_V_Black", "#1e2229", kind="paint", rough=0.20, metal=0.38),
        "gold_bike": ir.mat("OA_V_Bike", "#b98d3b", kind="metal", rough=0.34, metal=0.55),
        "olive_coat": ir.mat("OA_V_Olive", "#495142", rough=0.74),
        "skin": ir.mat("OA_V_Skin", "#c59474", rough=0.65),
        "glass": ir.mat("OA_V_Glass", "#22343f", kind="glass", rough=0.085, metal=0.12),
    }

    # 1. Distant vehicles on National Stadium North Rd East (OLY_01_axis left!)
    _car_x(root.child((86.0, -1.8, 0.0)), mats, mats["white"])
    _car_x(root.child((118.0, 9.2, 0.0), pi), mats, mats["black"])

    # 2. OLY_01_axis promenade cyclist, security guard & visitor cluster before Linglong Tower / Bird's Nest
    _cyclist(root.child((46.0, -24.0, 0.15), -0.35 * pi), mats["dark"], mats["dark"], mats["skin"], mats["gold_bike"], mats["tire"])
    _pedestrian(root.child((36.0, -16.5, 0.15), -0.2 * pi), mats["dark"], mats["dark"], mats["skin"], scale=1.0)
    for idx, (px, py) in enumerate((
        (78.0, -48.0), (80.5, -50.2), (83.0, -49.0), (85.2, -51.5), (88.0, -50.0), (62.0, -34.0),
    )):
        coat = mats["olive_coat"] if idx % 2 else mats["dark"]
        _pedestrian(root.child((px, py, 0.15), 0.5 * idx), coat, mats["dark"], mats["skin"], scale=0.98)

    # 3. OLY_01_facade Bird's Nest plaza visitors along diagonal ice-crack granite path
    _pedestrian(root.child((58.0, -352.0, 0.15), 0.35), mats["dark"], mats["dark"], mats["skin"], scale=1.0)
    _pedestrian(root.child((14.0, -388.0, 0.15), 0.55), mats["olive_coat"], mats["dark"], mats["skin"], scale=0.98)
    _pedestrian(root.child((-24.0, -424.0, 0.15), 0.25), mats["dark"], mats["dark"], mats["skin"], scale=0.96)
