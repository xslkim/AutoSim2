"""Spring (2021-04) Beiyuan Rd & Line 5 viaduct alternating trees, boxy G-Wagon & oncoming cars for BJ03 B08 beiyuan.

Unified local frame: `origin = (-3875.3, 9715.3, 0.0)`, `rotation_deg = 0.0`.
HARD TILE [-4, 9] BOUNDS: `x in [-122.0, +160.0]`, `y in [-145.0, +282.0]` (Y = 10000.0 is y = +284.7!).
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


def _leaf_tuft(scope, rng, pos, az, scale, mat):
    """Dense fine micro-leaflet tuft for natural spring street trees."""
    px, py, pz = pos
    for n in range(4):
        ox = px + rng.uniform(-0.24, 0.24) * scale
        oy = py + rng.uniform(-0.24, 0.24) * scale
        oz = pz + rng.uniform(-0.20, 0.22) * scale
        for j in range(2):
            a = az + n * 0.78 + j * (0.5 * pi) + rng.uniform(-0.28, 0.28)
            ca, sa = cos(a), sin(a)
            hw = rng.uniform(0.11, 0.18) * scale
            hh = rng.uniform(0.10, 0.16) * scale
            tilt = rng.uniform(-0.10, 0.10) * scale
            p0 = (ox - hw * ca, oy - hw * sa, oz)
            p1 = (ox, oy, oz - hh)
            p2 = (ox + hw * ca, oy + hw * sa, oz)
            p3 = (ox - tilt * sa, oy + tilt * ca, oz + hh)
            scope.quad(p0, p1, p2, p3, mat)
            scope.quad(p3, p2, p1, p0, mat)


def _spring_tree(scope, rng, bark, twig, soil, kerb, leaf_mats, scale=1.0, leaf_density=0.88):
    """Mid-April Beijing street/viaduct tree with multi-order branches & airy micro-leaflet crown."""
    scope.box((0.0, 0.0, 0.01), (1.18, 1.18, 0.02), soil)
    for s in (-1, 1):
        scope.box((s * 0.63, 0.0, 0.03), (0.08, 1.30, 0.05), kerb)
        scope.box((0.0, s * 0.63, 0.03), (1.18, 0.08, 0.05), kerb)

    h_trunk = rng.uniform(2.55, 3.20) * scale
    r0 = rng.uniform(0.14, 0.19) * scale
    lx, ly = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
    scope.cylinder((0.0, 0.0, 0.02), (lx, ly, h_trunk), r0, bark, 8, r2=r0 * 0.66)

    crotch = (lx, ly, h_trunk)
    az0 = rng.random() * tau
    top_c = (lx * 1.2, ly * 1.2, h_trunk + 2.45 * scale)
    scope.cylinder(crotch, top_c, r0 * 0.42, bark, 6, r2=r0 * 0.15)
    if leaf_density > 0.45:
        for uz in (0.35, 0.68, 1.00):
            ip = (lx + rng.uniform(-0.35, 0.35) * scale, ly + rng.uniform(-0.35, 0.35) * scale, h_trunk + uz * 2.8 * scale)
            _leaf_tuft(scope, rng, ip, uz * 3.0, scale * 1.25, leaf_mats[int(uz * 10) % len(leaf_mats)])

    for i in range(6):
        az = az0 + i * (tau / 6.0) + rng.uniform(-0.22, 0.22)
        sp1 = rng.uniform(1.05, 1.75) * scale
        rs1 = rng.uniform(1.75, 2.70) * scale
        p1 = (crotch[0] + sp1 * cos(az), crotch[1] + sp1 * sin(az), crotch[2] + rs1)
        scope.cylinder(crotch, p1, r0 * 0.48, bark, 6, r2=r0 * 0.24)
        if leaf_density > 0.55 and rng.random() < leaf_density:
            _leaf_tuft(scope, rng, p1, az, scale * 1.18, leaf_mats[i % len(leaf_mats)])
        for sub in (-1, 1):
            az2 = az + sub * rng.uniform(0.28, 0.58)
            sp2 = rng.uniform(0.82, 1.38) * scale
            rs2 = rng.uniform(1.05, 1.90) * scale
            p2 = (p1[0] + sp2 * cos(az2), p1[1] + sp2 * sin(az2), p1[2] + rs2)
            scope.cylinder(p1, p2, r0 * 0.23, twig, 5, r2=r0 * 0.09)
            for k in range(3):
                az3 = az2 + (k - 1) * 0.46
                p3 = (
                    p2[0] + 0.68 * scale * cos(az3),
                    p2[1] + 0.68 * scale * sin(az3),
                    p2[2] + rng.uniform(0.40, 0.98) * scale,
                )
                scope.beam(p2, p3, 0.020, 0.018, twig)
                if rng.random() < leaf_density:
                    _leaf_tuft(scope, rng, p3, az3, scale * 1.12, leaf_mats[(i + k) % len(leaf_mats)])
                for tip in (-1, 1):
                    az4 = az3 + tip * 0.48
                    p4 = (
                        p3[0] + 0.42 * scale * cos(az4),
                        p3[1] + 0.42 * scale * sin(az4),
                        p3[2] + rng.uniform(0.22, 0.54) * scale,
                    )
                    scope.beam(p3, p4, 0.012, 0.011, twig)
                    if rng.random() < leaf_density:
                        lm = leaf_mats[(i + k + (1 if tip > 0 else 2)) % len(leaf_mats)]
                        _leaf_tuft(scope, rng, p4, az4, scale * 1.10, lm)


def build_greenery(ir, root):
    """Signature 1 viaduct-median trees alternating with concrete piers + West sidewalk spring trees."""
    bark = ir.mat("BY_G_Bark", "#4b433a", rough=0.90)
    twig = ir.mat("BY_G_Twig", "#5c5247", rough=0.87)
    soil = ir.mat("BY_G_Soil", "#443b30", rough=0.95)
    kerb = ir.mat("BY_G_Kerb", "#8c8c86", rough=0.76)
    leaf_mats = (
        ir.mat("BY_G_Spring0", "#5b8234", kind="leaf", rough=0.77),
        ir.mat("BY_G_Spring1", "#6d953f", kind="leaf", rough=0.75),
        ir.mat("BY_G_Spring2", "#4c702b", kind="leaf", rough=0.79),
        ir.mat("BY_G_Blossom", "#9b6d7c", kind="leaf", rough=0.78),
    )
    hedge = ir.mat("BY_G_Hedge", "#455e2d", kind="leaf", rough=0.82)

    # 1. SIGNATURE 1 — Viaduct Median Trees Alternating with 28 m-Spaced Concrete Piers!
    # Piers are at y = -38, -10, +18, +46, +74, +102, +130, +158, +186, +214, +242, +270.
    # Place trees at the exact midpoints y = -24, +4, +32, +60, +88, +116, +144, +172, +200, +228, +256!
    # Keep y strictly <= +262.0 so outer twigs stay well inside y <= +282.0!
    viaduct_tree_ys = (-52.0, -24.0, 4.0, 32.0, 60.0, 88.0, 116.0, 144.0, 172.0, 200.0, 228.0, 256.0)
    for idx, y in enumerate(viaduct_tree_ys):
        # West-of-pier-line lush spring tree (x = +8.5, rising alongside concrete box-girder soffit!)
        _spring_tree(
            root.child((8.5, y, 0.15)),
            Random(6100 + idx),
            bark,
            twig,
            soil,
            kerb,
            leaf_mats[:3],
            scale=1.26 if y < 95.0 else 1.12,
            leaf_density=0.95,
        )
        # East-of-pier-line companion tree + spring pink crabapple shrub under the viaduct (TYG_01_axis right!)
        _spring_tree(
            root.child((16.2, y + 3.5, 0.15)),
            Random(6200 + idx),
            bark,
            twig,
            soil,
            kerb,
            leaf_mats if idx % 3 == 1 else leaf_mats[:3],
            scale=1.14,
            leaf_density=0.92,
        )
        root.box((8.4, y + 10.5, 0.62), (2.2, 7.5, 0.88), hedge)

    # 2. West Sidewalk Spring Street Trees in front of Sunshine Express (`阳光新干线`, x = -14.2)
    west_ys = (-36.0, -22.0, -6.5, 7.5, 19.5, 31.0, 43.0, 55.0, 67.0, 80.0, 94.0, 108.0, 124.0, 140.0, 158.0, 176.0, 196.0, 218.0, 240.0)
    for idx, y in enumerate(west_ys):
        # Southern two trees (-6.5, +7.5) are airier early-budding ash trees (TYG_01_facade center!), northern are lush!
        dens = 0.32 if -8.0 <= y <= 10.0 else 0.88
        sc = 1.15 if -8.0 <= y <= 45.0 else 1.02
        _spring_tree(
            root.child((-14.2, y, 0.15)),
            Random(6300 + idx),
            bark,
            twig,
            soil,
            kerb,
            leaf_mats[:3],
            scale=sc,
            leaf_density=dens,
        )

    # 3. East Sidewalk Park Trees (x = +33.5, glimpsed under viaduct on far right)
    for idx, y in enumerate(range(-20, 240, 18)):
        _spring_tree(root.child((33.5, float(y), 0.15)), Random(6400 + idx), bark, twig, soil, kerb, leaf_mats[:3], scale=1.02, leaf_density=0.84)


def _car_y(scope, mats, body_mat, suv=False):
    half = 2.36 if suv else 2.32
    hw = 0.95 if suv else 0.91
    r = 0.35 if suv else 0.325
    hb = 0.95 if suv else 0.85
    ht = 1.66 if suv else 1.45
    rcab = -1.72 if suv else -1.04
    for ay in (-1.40, 1.40):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.21), ay, r - 0.004), (s * (hw - 0.01), ay, r - 0.004), r, mats["tire"], 18)
            scope.cylinder((s * (hw - 0.215), ay, r - 0.004), (s * (hw - 0.005), ay, r - 0.004), r * 0.60, mats["rim"], 12)
    _shell_y(scope, body_mat, (
        (0.19, hw - 0.04, -half + 0.08, half - 0.10, 0.18),
        (0.48, hw, -half, half, 0.21),
        (hb - 0.02, hw - 0.01, -half + 0.04, half - 0.06, 0.21),
        (hb + 0.03, hw - 0.06, -half + 0.18, half - 0.24, 0.19),
    ))
    _shell_y(scope, mats["glass"], (
        (hb + 0.01, hw - 0.075, -1.74, 1.08, 0.17),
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
    # Bold front chrome/dark grille & blue Beijing license plate
    scope.box((0.0, half + 0.006, 0.52), (0.88, 0.05, 0.32), mats["dark"])
    scope.box((0.0, half + 0.026, 0.44), (0.44, 0.03, 0.13), mats["plate"])
    scope.box((0.0, -half - 0.02, 0.48), (0.44, 0.03, 0.13), mats["plate"])


def _boxy_gwagon_y(scope, mats):
    """Iconic white boxy off-road SUV (Mercedes G-Class silhouette) parked at West curb in BOTH photos!"""
    half, hw, r = 2.36, 0.96, 0.39
    for ay in (-1.42, 1.42):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.23), ay, r - 0.004), (s * (hw - 0.01), ay, r - 0.004), r, mats["tire"], 18)
            scope.cylinder((s * (hw - 0.235), ay, r - 0.004), (s * (hw - 0.005), ay, r - 0.004), r * 0.58, mats["rim"], 12)
            scope.box((s * (hw - 0.04), ay, r + 0.28), (0.14, 0.92, 0.18), mats["white"])
    # Squared lower body & flat hood (+Y front)
    scope.box((0.0, -0.02, 0.78), (1.86, 4.62, 0.74), mats["white"])
    scope.box((0.0, 0.0, 0.42), (1.94, 2.10, 0.08), mats["dark"])
    # Tall upright boxy greenhouse cabin (y in [-2.28, +0.86], Z = 1.15..1.94 m)
    scope.box((0.0, -0.71, 1.54), (1.76, 3.12, 0.78), mats["glass"])
    scope.box((0.0, -0.71, 1.94), (1.78, 3.16, 0.09), mats["white"])
    for py in (-2.24, -1.35, -0.45, 0.78):
        for s in (-1, 1):
            scope.box((s * 0.87, py, 1.54), (0.06, 0.12, 0.78), mats["white"])
    # Front dark rectangular grille, round headlights, bumper & rear spare wheel
    scope.box((0.0, half - 0.02, 0.82), (0.96, 0.08, 0.36), mats["dark"])
    scope.box((0.0, half + 0.04, 0.48), (1.88, 0.16, 0.22), mats["dark"])
    scope.box((0.0, half + 0.12, 0.48), (0.44, 0.03, 0.13), mats["plate"])
    for s in (-1, 1):
        scope.cylinder((s * 0.68, half - 0.03, 0.84), (s * 0.68, half + 0.02, 0.84), 0.12, mats["head"], 12)
    scope.cylinder((0.25, -half - 0.12, 1.08), (0.25, -half + 0.02, 1.08), 0.38, mats["white"], 16)


def _scooter(scope, mats, body_mat):
    for ay in (-0.46, 0.46):
        scope.cylinder((-0.05, ay, 0.24), (0.05, ay, 0.24), 0.24, mats["tire"], 12)
    scope.box((0.0, 0.0, 0.45), (0.38, 1.12, 0.34), body_mat)
    scope.cylinder((0.0, 0.36, 0.52), (0.0, 0.30, 0.96), 0.04, mats["dark"], 8)


def build_traffic(ir, root):
    """Oncoming southbound Audi/Cadillac/Nissan sedans, turning red sedan, parked white G-Wagon & scooters."""
    mats = {
        "tire": ir.mat("BY_V_Tire", "#1f2124", rough=0.78),
        "rim": ir.mat("BY_V_Rim", "#b2b9c0", kind="metal", rough=0.28, metal=0.74),
        "dark": ir.mat("BY_V_Dark", "#21252c", rough=0.48, metal=0.22),
        "white": ir.mat("BY_V_White", "#efeee9", kind="paint", rough=0.22, metal=0.14),
        "black": ir.mat("BY_V_Black", "#1c2026", kind="paint", rough=0.19, metal=0.40),
        "audi_brown": ir.mat("BY_V_AudiBrown", "#383430", kind="paint", rough=0.21, metal=0.42),
        "crimson": ir.mat("BY_V_Red", "#8e1e22", kind="paint", rough=0.21, metal=0.34),
        "grey": ir.mat("BY_V_Grey", "#5f656d", kind="paint", rough=0.25, metal=0.44),
        "ebike_green": ir.mat("BY_V_GreenBike", "#499c38", kind="paint", rough=0.30, metal=0.15),
        "glass": ir.mat("BY_V_Glass", "#22343f", kind="glass", rough=0.085, metal=0.12),
        "head": ir.mat("BY_V_Head", "#edf2f6", rough=0.15, emit=0.35),
        "tail": ir.mat("BY_V_Tail", "#be2620", rough=0.20, emit=0.25),
        "plate": ir.mat("BY_V_Plate", "#234b88", rough=0.36),
    }

    # 1. Foreground crimson-red sedan turning SW (visible in BOTH TYG_01_axis bottom-left & TYG_01_facade center!)
    _car_y(root.child((-6.0, 3.8, 0.0), 0.64 * pi), mats, mats["crimson"], suv=False)

    # 2. Iconic parked white boxy G-Wagon SUV at West curb (visible in BOTH TYG_01_axis left & TYG_01_facade right!)
    _boxy_gwagon_y(root.child((-10.6, 14.8, 0.0), pi), mats)

    # 3. Oncoming southbound vehicles on Beiyuan Rd (facing -Y, yaw = pi, matching TYG_01_axis 1:1!)
    _car_y(root.child((-1.55, 11.4, 0.0), pi), mats, mats["audi_brown"], suv=False)
    _car_y(root.child((1.95, 16.4, 0.0), pi), mats, mats["white"], suv=False)
    _car_y(root.child((4.75, 16.8, 0.0), pi), mats, mats["black"], suv=False)
    _car_y(root.child((4.85, 4.4, 0.0), pi), mats, mats["black"], suv=False)
    # Midground & distant southbound traffic stream
    _car_y(root.child((-4.2, 27.5, 0.0), pi), mats, mats["black"], suv=False)
    _car_y(root.child((-1.7, 36.5, 0.0), pi), mats, mats["white"], suv=True)
    _car_y(root.child((1.9, 44.0, 0.0), pi), mats, mats["grey"], suv=False)
    _car_y(root.child((-1.6, 66.0, 0.0), pi), mats, mats["white"], suv=False)
    _car_y(root.child((2.0, 88.0, 0.0), pi), mats, mats["black"], suv=True)

    # 4. West retail apron parked sedans & green e-bikes (TYG_01_facade left!)
    _car_y(root.child((-19.2, -7.2, 0.15), 0.56 * pi), mats, mats["grey"], suv=False)
    _car_y(root.child((-22.5, 1.2, 0.02), -0.45 * pi), mats, mats["white"], suv=True)
    _scooter(root.child((-13.6, -9.8, 0.0), 0.65 * pi), mats, mats["ebike_green"])
    _scooter(root.child((-14.6, -3.2, 0.15), 0.45 * pi), mats, mats["ebike_green"])
    _scooter(root.child((-14.8, -1.8, 0.15), 0.40 * pi), mats, mats["dark"])

    # 5. East carriageway northbound traffic glimpsed under viaduct spans
    _car_y(root.child((23.0, 26.0, 0.0), 0.0), mats, mats["black"], suv=True)
    _car_y(root.child((26.5, 58.0, 0.0), 0.0), mats, mats["white"], suv=False)
