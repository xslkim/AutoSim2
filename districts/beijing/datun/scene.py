"""Spring (2021-04) Datun Rd greenery, under-viaduct bus/trucks, sedans & e-bikes for BJ03 B07 datun.

Unified local frame: `origin = (-3920.0, 10102.0, 0.0)`, `rotation_deg = 0.0`.
HARD TILE [-4, 10] BOUNDS: `x in [-78.5, +270.0]`, `y in [-100.5, +215.0]`.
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


def _leaf_spray(scope, rng, pos, az, scale, mat):
    """Dense fine micro-leaflet tuft (avoids large square cards on close foreground trees)."""
    px, py, pz = pos
    for n in range(4):
        ox = px + rng.uniform(-0.26, 0.26) * scale
        oy = py + rng.uniform(-0.26, 0.26) * scale
        oz = pz + rng.uniform(-0.22, 0.24) * scale
        for j in range(2):
            a = az + n * 0.78 + j * (0.5 * pi) + rng.uniform(-0.30, 0.30)
            ca, sa = cos(a), sin(a)
            hw = rng.uniform(0.11, 0.19) * scale
            hh = rng.uniform(0.10, 0.17) * scale
            tilt = rng.uniform(-0.11, 0.11) * scale
            p0 = (ox - hw * ca, oy - hw * sa, oz)
            p1 = (ox, oy, oz - hh)
            p2 = (ox + hw * ca, oy + hw * sa, oz)
            p3 = (ox - tilt * sa, oy + tilt * ca, oz + hh)
            scope.quad(p0, p1, p2, p3, mat)
            scope.quad(p3, p2, p1, p0, mat)


def _spring_tree(scope, rng, bark, twig, soil, kerb, leaf_mats, scale=1.0, leaf_density=0.92):
    """Lush mid-April broadleaf tree or budding bare-twig tree with full interior & outer micro-foliage."""
    scope.box((0.0, 0.0, 0.01), (1.24, 1.24, 0.02), soil)
    for s in (-1, 1):
        scope.box((s * 0.66, 0.0, 0.03), (0.08, 1.38, 0.05), kerb)
        scope.box((0.0, s * 0.66, 0.03), (1.24, 0.08, 0.05), kerb)

    h_trunk = rng.uniform(2.55, 3.15) * scale
    r0 = rng.uniform(0.16, 0.22) * scale
    lx, ly = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
    scope.cylinder((0.0, 0.0, 0.02), (lx, ly, h_trunk), r0, bark, 8, r2=r0 * 0.68)

    crotch = (lx, ly, h_trunk)
    az0 = rng.random() * tau
    # Central leader branch so crown interior is lush and never hollow
    top_c = (lx * 1.3, ly * 1.3, h_trunk + 2.65 * scale)
    scope.cylinder(crotch, top_c, r0 * 0.44, bark, 6, r2=r0 * 0.16)
    if leaf_density > 0.5:
        for uz in (0.35, 0.65, 0.95, 1.15):
            ip = (lx + rng.uniform(-0.4, 0.4) * scale, ly + rng.uniform(-0.4, 0.4) * scale, h_trunk + uz * 3.1 * scale)
            _leaf_spray(scope, rng, ip, uz * 3.1, scale * 1.35, leaf_mats[int(uz * 10) % len(leaf_mats)])

    for i in range(7):
        az = az0 + i * (tau / 7.0) + rng.uniform(-0.20, 0.20)
        sp1 = rng.uniform(1.10, 1.85) * scale
        rs1 = rng.uniform(1.85, 2.85) * scale
        p1 = (crotch[0] + sp1 * cos(az), crotch[1] + sp1 * sin(az), crotch[2] + rs1)
        scope.cylinder(crotch, p1, r0 * 0.48, bark, 6, r2=r0 * 0.24)
        if leaf_density > 0.6 and rng.random() < leaf_density:
            _leaf_spray(scope, rng, p1, az, scale * 1.25, leaf_mats[i % len(leaf_mats)])
        for sub in (-1, 1):
            az2 = az + sub * rng.uniform(0.28, 0.58)
            sp2 = rng.uniform(0.85, 1.45) * scale
            rs2 = rng.uniform(1.15, 2.05) * scale
            p2 = (p1[0] + sp2 * cos(az2), p1[1] + sp2 * sin(az2), p1[2] + rs2)
            scope.cylinder(p1, p2, r0 * 0.23, twig, 5, r2=r0 * 0.10)
            if leaf_density > 0.5 and rng.random() < leaf_density:
                _leaf_spray(scope, rng, p2, az2, scale * 1.22, leaf_mats[(i + 1) % len(leaf_mats)])
            for k in range(4):
                az3 = az2 + (k - 1.5) * 0.44
                p3 = (
                    p2[0] + 0.72 * scale * cos(az3),
                    p2[1] + 0.72 * scale * sin(az3),
                    p2[2] + rng.uniform(0.42, 1.05) * scale,
                )
                scope.beam(p2, p3, 0.020, 0.018, twig)
                if rng.random() < leaf_density:
                    _leaf_spray(scope, rng, p3, az3, scale * 1.18, leaf_mats[(i + k) % len(leaf_mats)])
                for tip in (-1, 1):
                    az4 = az3 + tip * 0.48
                    p4 = (
                        p3[0] + 0.45 * scale * cos(az4),
                        p3[1] + 0.45 * scale * sin(az4),
                        p3[2] + rng.uniform(0.24, 0.58) * scale,
                    )
                    scope.beam(p3, p4, 0.012, 0.011, twig)
                    if rng.random() < leaf_density:
                        lm = leaf_mats[(i + k + (1 if tip > 0 else 2)) % len(leaf_mats)]
                        _leaf_spray(scope, rng, p4, az4, scale * 1.15, lm)


def build_greenery(ir, root):
    """Hero SE spring broadleaf tree, corner park pines/hedges & NW station trees."""
    bark = ir.mat("DT_G_Bark", "#4c443b", rough=0.90)
    twig = ir.mat("DT_G_Twig", "#5d5348", rough=0.87)
    soil = ir.mat("DT_G_Soil", "#443b30", rough=0.95)
    kerb = ir.mat("DT_G_Kerb", "#8c8c86", rough=0.76)
    leaf_mats = (
        ir.mat("DT_G_Spring0", "#5d8634", kind="leaf", rough=0.77),
        ir.mat("DT_G_Spring1", "#6f983f", kind="leaf", rough=0.75),
        ir.mat("DT_G_Spring2", "#4c732a", kind="leaf", rough=0.79),
    )
    pine = ir.mat("DT_G_Pine", "#364c2d", kind="leaf", rough=0.82)

    # 1. Hero lush bright spring-green poplar/ash tree on foreground-right sidewalk (YYC_02_axis right!)
    _spring_tree(
        root.child((27.5, -16.8, 0.15)),
        Random(5101),
        bark,
        twig,
        soil,
        kerb,
        leaf_mats,
        scale=1.36,
        leaf_density=0.98,
    )
    # Additional south-side & SE park trees
    for idx, (tx, ty, sc, dens) in enumerate((
        (4.0, -17.2, 1.12, 0.90),
        (-18.0, -17.2, 1.08, 0.88),
        (42.0, -24.5, 1.05, 0.85),
        (56.0, -28.0, 0.98, 0.82),
        (124.0, -18.0, 1.06, 0.85),
        (142.0, -18.0, 1.04, 0.85),
    )):
        _spring_tree(root.child((tx, ty, 0.15)), Random(5110 + idx), bark, twig, soil, kerb, leaf_mats, scale=sc, leaf_density=dens)

    # Low trimmed park hedge bushes in SE park plaza behind sidewalk (replaces pointy cones)
    for px, py in ((35.5, -22.5), (42.5, -21.5), (53.5, -22.0)):
        root.box((px, py, 0.65), (3.8, 2.2, 0.95), pine)

    # 2. Budding/bare trees in front of sloped station gallery behind Police Booth (YYC_02_facade center!)
    for idx, (tx, ty) in enumerate(((24.5, 29.5), (32.0, 29.2), (38.5, 28.8), (126.0, 22.2), (144.0, 22.2))):
        _spring_tree(
            root.child((tx, ty, 0.15)),
            Random(5200 + idx),
            bark,
            twig,
            soil,
            kerb,
            leaf_mats,
            scale=0.96,
            leaf_density=0.14 if tx < 50.0 else 0.72,
        )


def _car_y(scope, mats, body_mat, suv=False):
    half = 2.34 if suv else 2.27
    hw = 0.94 if suv else 0.90
    r = 0.345 if suv else 0.32
    hb = 0.95 if suv else 0.85
    ht = 1.66 if suv else 1.45
    rcab = -1.74 if suv else -1.02
    for ay in (-1.38, 1.38):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.21), ay, r - 0.004), (s * (hw - 0.01), ay, r - 0.004), r, mats["tire"], 18)
            scope.cylinder((s * (hw - 0.215), ay, r - 0.004), (s * (hw - 0.005), ay, r - 0.004), r * 0.58, mats["rim"], 12)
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
        scope.box((s * (hw - 0.26), half - 0.02, hb - 0.18), (0.34, 0.09, 0.13), mats["head"])
        scope.box((s * (hw - 0.26), -half + 0.02, hb - 0.12), (0.34, 0.08, 0.13), mats["tail"])
    scope.box((0.0, -half - 0.02, 0.48), (0.44, 0.03, 0.13), mats["plate"])


def _box_truck_y(scope, mats):
    """White light cargo box truck approaching viaduct (center of YYC_02_axis!)."""
    for ay in (-1.9, 1.75):
        for s in (-1, 1):
            scope.cylinder((s * 0.85, ay, 0.38), (s * 1.05, ay, 0.38), 0.38, mats["tire"], 16)
    scope.box((0.0, 1.65, 1.15), (2.02, 1.55, 1.55), mats["white"])
    scope.box((0.0, 2.38, 1.42), (1.84, 0.12, 0.68), mats["glass"])
    scope.box((0.0, -0.78, 1.82), (2.16, 3.45, 2.45), mats["cargo_white"])
    for s in (-1, 1):
        scope.box((s * 0.78, -2.52, 0.72), (0.32, 0.06, 0.14), mats["tail"])


def _city_bus_y(scope, mats):
    """White & sky-blue Beijing public transit bus approaching viaduct (YYC_02_axis center-right!)."""
    h, hw = 5.6, 1.24
    for ay in (-3.2, 3.1):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.24), ay, 0.47), (s * hw, ay, 0.47), 0.47, mats["tire"], 18)
    _shell_y(scope, mats["bus_blue"], (
        (0.26, hw - 0.02, -h + 0.06, h - 0.06, 0.16),
        (1.05, hw, -h, h, 0.17),
    ))
    _shell_y(scope, mats["white"], (
        (1.05, hw + 0.004, -h, h, 0.17),
        (1.68, hw + 0.004, -h, h, 0.17),
    ))
    _shell_y(scope, mats["glass"], (
        (1.68, hw - 0.01, -h + 0.05, h - 0.06, 0.18),
        (2.78, hw - 0.04, -h + 0.10, h - 0.14, 0.19),
    ))
    _shell_y(scope, mats["white"], (
        (2.78, hw - 0.035, -h + 0.08, h - 0.12, 0.19),
        (3.15, hw - 0.14, -h + 0.20, h - 0.24, 0.20),
    ))


def _scooter_rider(scope, mats, coat_mat):
    """Grounded e-bike/scooter rider."""
    for ay in (-0.48, 0.48):
        scope.cylinder((-0.05, ay, 0.26), (0.05, ay, 0.26), 0.26, mats["tire"], 14)
    scope.box((0.0, 0.0, 0.48), (0.42, 1.18, 0.36), mats["white"])
    scope.cylinder((0.0, 0.38, 0.55), (0.0, 0.32, 0.98), 0.04, mats["dark"], 8)
    _shell_y(scope, coat_mat, (
        (0.68, 0.18, -0.16, 0.12, 0.06),
        (1.24, 0.20, -0.18, 0.12, 0.07),
    ), corners=3)
    scope.cylinder((0.0, -0.02, 1.26), (0.0, -0.02, 1.48), 0.10, mats["dark"], 10)


def build_traffic(ir, root):
    """Datun Rd eastbound sedan, truck, van, bus, NW black SUV & scooter riders."""
    mats = {
        "tire": ir.mat("DT_V_Tire", "#1f2124", rough=0.78),
        "rim": ir.mat("DT_V_Rim", "#a6aeb5", kind="metal", rough=0.30, metal=0.72),
        "dark": ir.mat("DT_V_Dark", "#21252c", rough=0.50, metal=0.20),
        "white": ir.mat("DT_V_White", "#efeee9", kind="paint", rough=0.24, metal=0.14),
        "cargo_white": ir.mat("DT_V_Cargo", "#e3e1da", kind="paint", rough=0.36, metal=0.08),
        "black": ir.mat("DT_V_Black", "#1e2229", kind="paint", rough=0.20, metal=0.38),
        "silver": ir.mat("DT_V_Silver", "#aea9a0", kind="paint", rough=0.28, metal=0.42),
        "bus_blue": ir.mat("DT_V_BusBlue", "#2c82c4", kind="paint", rough=0.26, metal=0.18),
        "red_coat": ir.mat("DT_V_RedCoat", "#b82a28", rough=0.72),
        "glass": ir.mat("DT_V_Glass", "#22343f", kind="glass", rough=0.085, metal=0.12),
        "head": ir.mat("DT_V_Head", "#edf2f6", rough=0.15, emit=0.35),
        "tail": ir.mat("DT_V_Tail", "#be2620", rough=0.20, emit=0.25),
        "plate": ir.mat("DT_V_Plate", "#234b88", rough=0.36),
    }

    # 1. Eastbound Datun Rd traffic heading +X (`yaw = -0.5 * pi` aligns +Y_local with +X_world!)
    _car_y(root.child((26.2, -0.35, 0.0), -0.5 * pi), mats, mats["white"], suv=False)
    _box_truck_y(root.child((49.5, -0.30, 0.0), -0.5 * pi), mats)
    _car_y(root.child((58.5, -3.75, 0.0), -0.5 * pi), mats, mats["white"], suv=True)
    _city_bus_y(root.child((63.5, -7.40, 0.0), -0.5 * pi), mats)
    _car_y(root.child((61.0, -11.2, 0.0), -0.5 * pi), mats, mats["black"], suv=True)

    # 2. Westbound & NW station forecourt traffic (`yaw = +0.5 * pi` aligns +Y_local with -X_world!)
    # Black SUV in NW auxiliary lane + scooter rider in front of green hoarding (YYC_02_facade left!)
    _car_y(root.child((-7.2, 17.6, 0.0), 0.5 * pi), mats, mats["black"], suv=True)
    _scooter_rider(root.child((0.4, 16.5, 0.0), 0.5 * pi), mats, mats["dark"])
    # Champagne minivan below X-braced transfer gallery + parked white cars by police booth
    _car_y(root.child((44.5, 14.2, 0.0), 0.52 * pi), mats, mats["silver"], suv=True)
    _car_y(root.child((8.5, 19.2, 0.0), 0.45 * pi), mats, mats["white"], suv=False)
    _car_y(root.child((32.5, 19.5, 0.0), 0.48 * pi), mats, mats["white"], suv=False)

    # 3. Intersection scooter cluster & SE sidewalk riders
    _scooter_rider(root.child((41.0, 9.8, 0.0), -0.35 * pi), mats, mats["dark"])
    _scooter_rider(root.child((42.5, 11.2, 0.0), -0.45 * pi), mats, mats["red_coat"])
    _scooter_rider(root.child((54.0, -13.6, 0.0), -0.5 * pi), mats, mats["dark"])
