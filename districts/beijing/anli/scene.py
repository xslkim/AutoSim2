"""Early-spring (2021-04) Anli Rd street trees, BRT bus, Beijing taxi & traffic for BJ03 B06 anli.

Unified local frame: `origin = (-4691.4, 10219.2, 0.0)`, `rotation_deg = 0.0`.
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
    """Delicate crossed early-spring budding leaf spray (replaces chunky low-poly blobs)."""
    px, py, pz = pos
    for j in range(3):
        a = az + j * (pi / 3.0) + rng.uniform(-0.22, 0.22)
        ca, sa = cos(a), sin(a)
        hw = rng.uniform(0.16, 0.26) * scale
        hh = rng.uniform(0.13, 0.22) * scale
        tilt = rng.uniform(-0.10, 0.10) * scale
        p0 = (px - hw * ca, py - hw * sa, pz - hh)
        p1 = (px + hw * ca, py + hw * sa, pz - hh * 0.7)
        p2 = (px + hw * 0.85 * ca - tilt * sa, py + hw * 0.85 * sa + tilt * ca, pz + hh)
        p3 = (px - hw * 0.85 * ca - tilt * sa, py - hw * 0.85 * sa + tilt * ca, pz + hh * 0.85)
        scope.quad(p0, p1, p2, p3, mat)
        scope.quad(p3, p2, p1, p0, mat)


def _spring_street_tree(scope, rng, bark, twig, soil, kerb, leaf_mats, scale=1.0, leaf_density=0.65):
    """Early-spring (mid-April) Beijing ash/sophora tree with fine twigs & airy budding leaf sprays."""
    scope.box((0.0, 0.0, 0.01), (1.18, 1.18, 0.02), soil)
    for s in (-1, 1):
        scope.box((s * 0.63, 0.0, 0.03), (0.08, 1.30, 0.05), kerb)
        scope.box((0.0, s * 0.63, 0.03), (1.18, 0.08, 0.05), kerb)

    h_trunk = rng.uniform(2.75, 3.45) * scale
    r0 = rng.uniform(0.14, 0.19) * scale
    lx, ly = rng.uniform(-0.14, 0.14), rng.uniform(-0.14, 0.14)
    scope.cylinder((0.0, 0.0, 0.02), (lx, ly, h_trunk), r0, bark, 8, r2=r0 * 0.66)

    crotch = (lx, ly, h_trunk)
    az0 = rng.random() * tau
    for i in range(6):
        az = az0 + i * (tau / 6.0) + rng.uniform(-0.22, 0.22)
        sp1 = rng.uniform(1.15, 1.85) * scale
        rs1 = rng.uniform(2.15, 3.15) * scale
        p1 = (crotch[0] + sp1 * cos(az), crotch[1] + sp1 * sin(az), crotch[2] + rs1)
        scope.cylinder(crotch, p1, r0 * 0.50, bark, 6, r2=r0 * 0.24)
        for sub in (-1, 1):
            az2 = az + sub * rng.uniform(0.30, 0.60)
            sp2 = rng.uniform(0.90, 1.50) * scale
            rs2 = rng.uniform(1.45, 2.35) * scale
            p2 = (p1[0] + sp2 * cos(az2), p1[1] + sp2 * sin(az2), p1[2] + rs2)
            scope.cylinder(p1, p2, r0 * 0.23, twig, 5, r2=r0 * 0.09)
            for k in range(4):
                az3 = az2 + (k - 1.5) * 0.42
                p3 = (
                    p2[0] + 0.78 * scale * cos(az3),
                    p2[1] + 0.78 * scale * sin(az3),
                    p2[2] + rng.uniform(0.65, 1.25) * scale,
                )
                scope.beam(p2, p3, 0.022, 0.020, twig)
                for tip in (-1, 1):
                    az4 = az3 + tip * 0.46
                    p4 = (
                        p3[0] + 0.48 * scale * cos(az4),
                        p3[1] + 0.48 * scale * sin(az4),
                        p3[2] + rng.uniform(0.35, 0.72) * scale,
                    )
                    scope.beam(p3, p4, 0.013, 0.012, twig)
                    if rng.random() < leaf_density:
                        lm = leaf_mats[(i + k + (0 if tip < 0 else 1)) % len(leaf_mats)]
                        _leaf_spray(scope, rng, p4, az4, scale, lm)
                        if leaf_density > 0.5:
                            mid = (0.5 * (p3[0] + p4[0]), 0.5 * (p3[1] + p4[1]), 0.5 * (p3[2] + p4[2]))
                            _leaf_spray(scope, rng, mid, az3 + 0.5, scale * 0.92, leaf_mats[(i + k + 2) % len(leaf_mats)])


def build_greenery(ir, root):
    """Early-spring budding & fresh green avenue trees along Anli Rd."""
    bark = ir.mat("AN_G_Bark", "#4b433a", rough=0.90)
    twig = ir.mat("AN_G_Twig", "#5c5247", rough=0.87)
    soil = ir.mat("AN_G_Soil", "#443b30", rough=0.95)
    kerb = ir.mat("AN_G_Kerb", "#8c8c86", rough=0.76)
    leaf_mats = (
        ir.mat("AN_G_SpringBud0", "#6f8e3e", kind="leaf", rough=0.78),
        ir.mat("AN_G_SpringBud1", "#809e48", kind="leaf", rough=0.76),
        ir.mat("AN_G_SpringLeaf2", "#5d7c36", kind="leaf", rough=0.80),
    )
    hedge = ir.mat("AN_G_Hedge", "#4d6632", kind="leaf", rough=0.82)

    # 1. West sidewalk trees in front of SPD Bank / Quanjude podium (YYC_01_facade & YYC_01_axis left!)
    # Southern ash trees are just budding (lower leaf_density=0.18), while northern trees at y>=+22 have fresh spring leaves!
    west_ys = [-34.0, -21.0, -9.0, 2.5, 13.5, 24.5, 36.5, 49.0, 62.0, 76.0, 92.0, 110.0, 130.0, 152.0, 176.0, 204.0, 234.0]
    for idx, y in enumerate(west_ys):
        dens = 0.16 if y < 18.0 else (0.78 if y < 60.0 else 0.58)
        sc = 1.16 if -12.0 <= y <= 42.0 else 1.04
        _spring_street_tree(
            root.child((-21.4, y, 0.15)),
            Random(9100 + idx),
            bark,
            twig,
            soil,
            kerb,
            leaf_mats,
            scale=sc,
            leaf_density=dens,
        )

    # 2. East planted median & East sidewalk spring-green trees (YYC_01_axis right!)
    for idx, y in enumerate(range(32, 260, 13)):
        _spring_street_tree(
            root.child((16.7, float(y), 0.15)),
            Random(9200 + idx),
            bark,
            twig,
            soil,
            kerb,
            leaf_mats,
            scale=1.02,
            leaf_density=0.82,
        )
    for idx, y in enumerate((6.0, 26.5, 42.0, 58.0, 76.0, 96.0, 118.0, 142.0, 168.0, 196.0)):
        _spring_street_tree(
            root.child((23.6, y, 0.15)),
            Random(9300 + idx),
            bark,
            twig,
            soil,
            kerb,
            leaf_mats,
            scale=1.05,
            leaf_density=0.85,
        )

    # 3. Median evergreen hedge strips north/south of BRT island
    root.box((-7.9, 185.0, 0.52), (2.4, 190.0, 0.76), hedge)
    root.box((16.7, 155.0, 0.48), (1.3, 240.0, 0.68), hedge)


def _car_y(scope, mats, body_mat, suv=False, ev_plate=False, taxi_band=None):
    half = 2.34 if suv else 2.27
    hw = 0.94 if suv else 0.90
    r = 0.345 if suv else 0.32
    hb = 0.95 if suv else 0.85
    ht = 1.66 if suv else 1.45
    rcab = -1.72 if suv else -1.02
    for ay in (-1.38, 1.38):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.21), ay, r - 0.004), (s * (hw - 0.01), ay, r - 0.004), r, mats["tire"], 18)
            scope.cylinder((s * (hw - 0.215), ay, r - 0.004), (s * (hw - 0.005), ay, r - 0.004), r * 0.58, mats["rim"], 12)
    lower_mat = taxi_band if taxi_band is not None else body_mat
    _shell_y(scope, lower_mat, (
        (0.19, hw - 0.04, -half + 0.08, half - 0.10, 0.18),
        (0.50, hw, -half, half, 0.21),
    ))
    _shell_y(scope, body_mat, (
        (0.50, hw, -half, half, 0.21),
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
    if taxi_band is not None:
        scope.box((0.0, 0.05, ht + 0.08), (0.52, 0.22, 0.15), mats["white"])
    for s in (-1, 1):
        scope.box((s * (hw + 0.06), 0.68, hb + 0.08), (0.14, 0.15, 0.10), body_mat)
        scope.box((s * (hw - 0.26), half - 0.02, hb - 0.18), (0.34, 0.09, 0.13), mats["head"])
        scope.box((s * (hw - 0.26), -half + 0.02, hb - 0.12), (0.34, 0.08, 0.13), mats["tail"])
    scope.box((0.0, half + 0.005, 0.52), (0.86, 0.05, 0.30), mats["dark"])
    pmat = mats["ev_plate"] if ev_plate else mats["plate"]
    scope.box((0.0, half + 0.025, 0.44), (0.44, 0.03, 0.13), pmat)
    scope.box((0.0, -half - 0.02, 0.48), (0.44, 0.03, 0.13), pmat)


def _brt_bus_y(scope, mats):
    """Beijing BRT sky-blue & white transit bus."""
    h, hw = 6.2, 1.25
    for ay in (-3.5, 3.4):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.24), ay, 0.48), (s * hw, ay, 0.48), 0.48, mats["tire"], 18)
    _shell_y(scope, mats["brt_blue"], (
        (0.26, hw - 0.02, -h + 0.06, h - 0.06, 0.16),
        (1.25, hw, -h, h, 0.17),
    ))
    _shell_y(scope, mats["white"], (
        (1.25, hw + 0.004, -h, h, 0.17),
        (1.62, hw + 0.004, -h, h, 0.17),
    ))
    _shell_y(scope, mats["glass"], (
        (1.62, hw - 0.01, -h + 0.05, h - 0.06, 0.18),
        (2.85, hw - 0.04, -h + 0.10, h - 0.14, 0.19),
    ))
    _shell_y(scope, mats["brt_blue"], (
        (2.85, hw - 0.035, -h + 0.08, h - 0.12, 0.19),
        (3.22, hw - 0.14, -h + 0.20, h - 0.24, 0.20),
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
    scope.cylinder((0.0, 0.0, 1.46 * scale), (0.0, 0.0, 1.68 * scale), 0.095 * scale, skin_mat, 10)


def build_traffic(ir, root):
    """Oncoming southbound cars, northbound Beijing taxi, west-side minibus & BRT passengers."""
    mats = {
        "tire": ir.mat("AN_V_Tire", "#1f2124", rough=0.78),
        "rim": ir.mat("AN_V_Rim", "#a6aeb5", kind="metal", rough=0.30, metal=0.72),
        "dark": ir.mat("AN_V_Dark", "#21252c", rough=0.50, metal=0.20),
        "white": ir.mat("AN_V_White", "#efeee9", kind="paint", rough=0.24, metal=0.14),
        "black": ir.mat("AN_V_Black", "#1e2229", kind="paint", rough=0.20, metal=0.38),
        "grey": ir.mat("AN_V_Grey", "#52575e", kind="paint", rough=0.24, metal=0.44),
        "bronze": ir.mat("AN_V_Bronze", "#8e7b6b", kind="paint", rough=0.24, metal=0.38),
        "navy": ir.mat("AN_V_Navy", "#233554", kind="paint", rough=0.24, metal=0.34),
        "silver": ir.mat("AN_V_Silver", "#b5bbc0", kind="paint", rough=0.26, metal=0.48),
        "taxi_blue": ir.mat("AN_V_TaxiBlue", "#3195d1", kind="paint", rough=0.25, metal=0.18),
        "taxi_gold": ir.mat("AN_V_TaxiGold", "#dca628", kind="paint", rough=0.28, metal=0.16),
        "brt_blue": ir.mat("AN_V_BrtBlue", "#2b86c6", kind="paint", rough=0.26, metal=0.18),
        "glass": ir.mat("AN_V_Glass", "#22343f", kind="glass", rough=0.085, metal=0.12),
        "head": ir.mat("AN_V_Head", "#edf2f6", rough=0.15, emit=0.35),
        "tail": ir.mat("AN_V_Tail", "#be2620", rough=0.20, emit=0.25),
        "plate": ir.mat("AN_V_Plate", "#234b88", rough=0.36),
        "ev_plate": ir.mat("AN_V_EvPlate", "#45b96c", rough=0.34),
        "skin": ir.mat("AN_V_Skin", "#c59474", rough=0.65),
    }

    # 1. Southbound 3-lane carriageway (facing -Y toward Main camera, matching YYC_01_axis!)
    _car_y(root.child((0.35, 15.2, 0.0), pi), mats, mats["bronze"], suv=True, ev_plate=True)
    _car_y(root.child((-2.95, 25.0, 0.0), pi), mats, mats["grey"], suv=False)
    _car_y(root.child((3.35, 31.5, 0.0), pi), mats, mats["navy"], suv=False)
    _car_y(root.child((-0.35, 42.0, 0.0), pi), mats, mats["navy"], suv=False)
    _car_y(root.child((0.15, 68.0, 0.0), pi), mats, mats["white"], suv=True)
    _brt_bus_y(root.child((-3.4, 118.0, 0.0), pi), mats)

    # 2. Northbound carriageway right of white U-arch fence (facing +Y, featuring blue-gold Beijing Taxi!)
    _car_y(root.child((8.1, 19.8, 0.0), 0.0), mats, mats["taxi_blue"], suv=False, taxi_band=mats["taxi_gold"])
    _car_y(root.child((11.5, 22.4, 0.0), 0.0), mats, mats["black"], suv=False)
    _car_y(root.child((14.6, 21.6, 0.0), 0.0), mats, mats["white"], suv=False)
    _car_y(root.child((8.3, 44.0, 0.0), 0.0), mats, mats["black"], suv=True)
    _car_y(root.child((11.7, 66.0, 0.0), 0.0), mats, mats["white"], suv=False)

    # 3. West service lane & podium apron vehicles (visible through BRT platform in YYC_01_facade!)
    _car_y(root.child((-16.2, 4.5, 0.0), pi), mats, mats["silver"], suv=True)
    _car_y(root.child((-23.2, -9.5, 0.15), -0.45 * pi), mats, mats["navy"], suv=False)
    _car_y(root.child((-15.5, 28.5, 0.0), pi), mats, mats["white"], suv=True)
    _brt_bus_y(root.child((-13.4, 86.0, 0.0), pi), mats)

    # 4. BRT island waiting passengers (grounded on Z = +0.36 m platform deck)
    for idx, (px, py) in enumerate(((-7.6, 6.0), (-8.2, 11.5), (-7.2, 18.0), (-8.0, 24.5), (-7.5, 44.0))):
        coat = mats["taxi_gold"] if idx == 1 else (mats["white"] if idx == 3 else mats["dark"])
        _pedestrian(root.child((px, py, 0.36), 0.4 * idx), coat, mats["dark"], mats["skin"], scale=0.98)
