"""Winter trees and multi-level G6 highway & bus-lane traffic for BJ03 B02 g6-beishatan.

Unified local frame: `origin = (-7807.8, 9755.3, 0.0)`, `rotation_deg = 35.56`
(+Y = NW along G6 heading 324.44 deg, +X = NE right, -X = SW left).
Elevated G6 main carriageway is at Z = 0.0 m; lower West & East service roads
are at Z = -2.60 m (sidewalks/verges at Z = -2.45 m).
"""

from math import cos, pi, sin, tau
from random import Random


def _shell(scope, mat, rows, corners=4):
    """Lofted rounded-rectangle cross-sections along local Y (front=+Y, rear=-Y)."""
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


def _winter_poplar(scope, rng, bark, twig, lime, soil, kerb, scale=1.0):
    """Tall northern winter poplar / scholar tree grounded at scope Z=0."""
    scope.box((0.0, 0.0, 0.01), (1.24, 1.24, 0.02), soil)
    for s in (-1, 1):
        scope.box((s * 0.66, 0.0, 0.03), (0.08, 1.38, 0.05), kerb)
        scope.box((0.0, s * 0.66, 0.03), (1.24, 0.08, 0.05), kerb)

    h_trunk = rng.uniform(3.1, 4.1) * scale
    r0 = rng.uniform(0.16, 0.21) * scale
    lx, ly = rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.18)
    scope.cylinder((0.0, 0.0, 0.02), (lx * 0.35, ly * 0.35, 1.35), r0, lime, 8, r2=r0 * 0.86)
    scope.cylinder((lx * 0.35, ly * 0.35, 1.33), (lx, ly, h_trunk), r0 * 0.86, bark, 8, r2=r0 * 0.64)

    crotch = (lx, ly, h_trunk)
    az0 = rng.random() * tau
    for i in range(6):
        az = az0 + i * (tau / 6.0) + rng.uniform(-0.22, 0.22)
        sp1 = rng.uniform(0.95, 1.65) * scale
        rs1 = rng.uniform(2.3, 3.4) * scale
        p1 = (crotch[0] + sp1 * cos(az), crotch[1] + sp1 * sin(az), crotch[2] + rs1)
        scope.cylinder(crotch, p1, r0 * 0.48, bark, 6, r2=r0 * 0.24)
        for sub in (-1, 1):
            az2 = az + sub * rng.uniform(0.28, 0.58)
            sp2 = rng.uniform(0.80, 1.35) * scale
            rs2 = rng.uniform(1.6, 2.5) * scale
            p2 = (p1[0] + sp2 * cos(az2), p1[1] + sp2 * sin(az2), p1[2] + rs2)
            scope.cylinder(p1, p2, r0 * 0.23, twig, 5, r2=r0 * 0.09)
            for k in range(4):
                az3 = az2 + (k - 1.5) * 0.38
                p3 = (
                    p2[0] + 0.72 * scale * cos(az3),
                    p2[1] + 0.72 * scale * sin(az3),
                    p2[2] + rng.uniform(0.75, 1.35) * scale,
                )
                scope.beam(p2, p3, 0.022, 0.020, twig)
                for tip in (-1, 1):
                    az4 = az3 + tip * 0.42
                    p4 = (p3[0] + 0.38 * scale * cos(az4), p3[1] + 0.38 * scale * sin(az4), p3[2] + 0.52 * scale)
                    scope.beam(p3, p4, 0.012, 0.011, twig)


def build_greenery(ir, root):
    """Dense winter poplar rows along lower West & East service roads (Z = -2.45 m)."""
    bark = ir.mat("G6B_G_Bark", "#4c433a", rough=0.90)
    twig = ir.mat("G6B_G_Twig", "#5c5246", rough=0.87)
    lime = ir.mat("G6B_G_Lime", "#dedbd2", rough=0.84)
    soil = ir.mat("G6B_G_Soil", "#453c31", rough=0.95)
    kerb = ir.mat("G6B_G_Kerb", "#8b8b85", rough=0.76)
    hedge = ir.mat("G6B_G_Hedge", "#2f402e", kind="leaf", rough=0.80)

    rng = Random(202602)
    # Prominent dense tall winter tree belt on the left (West service road sidewalk, Z = -2.45 m)
    # Taller 11-13 m winter poplars rise 8-10 m above the Z=0 highway deck, matching QH_02_axis left!
    for idx, y in enumerate(range(-60, 196, 8)):
        _winter_poplar(
            root.child((-29.6, float(y), -2.45)),
            Random(5100 + idx),
            bark, twig, lime, soil, kerb,
            scale=rng.uniform(1.28, 1.54),
        )
        _winter_poplar(
            root.child((-35.8, float(y) + 3.8, -2.45)),
            Random(5200 + idx),
            bark, twig, lime, soil, kerb,
            scale=rng.uniform(1.18, 1.44),
        )

    # East service-road winter street trees in front of 6F grey building & Ya'ao Hotel (x = +30.6, Z = -2.45 m)
    for idx, y in enumerate(range(-50, 195, 13)):
        _winter_poplar(
            root.child((30.6, float(y), -2.45)),
            Random(5300 + idx),
            bark, twig, lime, soil, kerb,
            scale=rng.uniform(0.90, 1.12),
        )

    # Low winter hedges along both service-road verges
    root.box((-31.8, 55.0, -2.10), (1.1, 245.0, 0.65), hedge)
    root.box((31.8, 60.0, -2.12), (1.0, 240.0, 0.60), hedge)


def _car_y(scope, mats, body_mat, suv=False):
    """Smooth lofted sedan / SUV / minibus facing +Y in scope."""
    half = 2.36 if suv else 2.26
    hw = 0.93 if suv else 0.89
    r = 0.35 if suv else 0.32
    hb = 0.95 if suv else 0.84
    ht = 1.68 if suv else 1.44
    rcab = -1.75 if suv else -1.02
    for ay in (-1.38, 1.38):
        for s in (-1, 1):
            x0, x1 = s * (hw - 0.21), s * (hw - 0.01)
            scope.cylinder((x0, ay, r - 0.004), (x1, ay, r - 0.004), r, mats["tire"], 20)
            scope.cylinder((x0 - s * 0.004, ay, r - 0.004), (x1 + s * 0.004, ay, r - 0.004), r * 0.58, mats["rim"], 12)
    _shell(scope, body_mat, (
        (0.19, hw - 0.04, -half + 0.08, half - 0.10, 0.18),
        (0.46, hw, -half, half, 0.21),
        (hb - 0.03, hw - 0.01, -half + 0.04, half - 0.06, 0.21),
        (hb + 0.04, hw - 0.06, -half + 0.18, half - 0.26, 0.19),
    ))
    _shell(scope, mats["glass"], (
        (hb + 0.03, hw - 0.075, -1.80, 1.18, 0.17),
        (ht - 0.15, hw - 0.135, rcab - 0.12, 0.58, 0.18),
        (ht - 0.04, hw - 0.185, rcab, 0.34, 0.16),
    ))
    _shell(scope, body_mat, (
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


def _minibus_y(scope, mats, body_mat):
    """White Jinbei/Iveco light commuter van seen in right lane of QH_02_axis (+Y forward)."""
    half, hw, r = 2.58, 0.96, 0.36
    for ay in (-1.58, 1.52):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.22), ay, r - 0.004), (s * hw, ay, r - 0.004), r, mats["tire"], 20)
            scope.cylinder((s * (hw - 0.225), ay, r - 0.004), (s * (hw + 0.005), ay, r - 0.004), r * 0.56, mats["rim"], 12)
    _shell(scope, body_mat, (
        (0.22, hw - 0.03, -half + 0.05, half - 0.06, 0.18),
        (0.55, hw, -half, half, 0.20),
        (1.12, hw - 0.01, -half + 0.02, half - 0.08, 0.20),
    ))
    _shell(scope, mats["glass"], (
        (1.12, hw - 0.02, -half + 0.08, half - 0.16, 0.19),
        (1.92, hw - 0.08, -half + 0.16, half - 0.52, 0.20),
    ))
    _shell(scope, body_mat, (
        (1.92, hw - 0.075, -half + 0.15, half - 0.50, 0.20),
        (2.12, hw - 0.18, -half + 0.26, half - 0.68, 0.20),
    ))
    scope.box((0.0, half - 0.03, 0.62), (1.08, 0.06, 0.28), mats["dark"])
    for s in (-1, 1):
        scope.box((s * 0.68, half - 0.02, 0.78), (0.30, 0.08, 0.16), mats["head"])
        scope.box((s * 0.76, -half + 0.02, 0.86), (0.20, 0.06, 0.34), mats["tail"])
    scope.box((0.0, half + 0.015, 0.44), (0.44, 0.03, 0.13), mats["plate"])


def _low_service_bus_y(scope, mats, body_mat, belt_mat, length=13.4):
    """Maroon-and-black Beijing articulated transit bus in the lower Z=-2.60m West bus lane!"""
    h, hw = length * 0.5, 1.25
    for ay in (-h + 2.5, 0.6, h - 2.6):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.24), ay, 0.48), (s * hw, ay, 0.48), 0.485, mats["tire"], 20)
    _shell(scope, body_mat, (
        (0.26, hw - 0.02, -h + 0.05, h - 0.05, 0.18),
        (1.26, hw, -h, h, 0.19),
    ))
    _shell(scope, mats["glass"], (
        (1.26, hw - 0.01, -h + 0.03, h - 0.03, 0.19),
        (2.78, hw - 0.03, -h + 0.08, h - 0.08, 0.21),
    ))
    _shell(scope, belt_mat, (
        (2.78, hw - 0.025, -h + 0.07, h - 0.07, 0.21),
        (3.12, hw - 0.12, -h + 0.18, h - 0.18, 0.22),
    ))
    scope.box((0.0, 0.3, 3.22), (1.58, 5.8, 0.18), mats["silver"])


def build_traffic(ir, root):
    """Multi-level G6 highway & lower bus-lane traffic matching QH_02_axis."""
    mats = {
        "tire": ir.mat("G6B_V_Tire", "#1e2023", rough=0.78),
        "rim": ir.mat("G6B_V_Rim", "#a6aeb5", kind="metal", rough=0.30, metal=0.72),
        "dark": ir.mat("G6B_V_Dark", "#23272e", rough=0.50, metal=0.20),
        "white": ir.mat("G6B_V_White", "#eeede8", kind="paint", rough=0.25, metal=0.14),
        "silver": ir.mat("G6B_V_Silver", "#b8bec4", kind="paint", rough=0.26, metal=0.52),
        "charcoal": ir.mat("G6B_V_Charcoal", "#353a42", kind="paint", rough=0.24, metal=0.42),
        "black": ir.mat("G6B_V_Black", "#20242b", kind="paint", rough=0.22, metal=0.36),
        "red": ir.mat("G6B_V_Red", "#9e2e2b", kind="paint", rough=0.26, metal=0.24),
        "maroon": ir.mat("G6B_V_BusMaroon", "#6e2528", kind="paint", rough=0.30, metal=0.18),
        "taxi_gold": ir.mat("G6B_V_TaxiGold", "#d49b2a", kind="paint", rough=0.28, metal=0.22),
        "glass": ir.mat("G6B_V_Glass", "#22333e", kind="glass", rough=0.085, metal=0.12),
        "head": ir.mat("G6B_V_Head", "#edf2f6", rough=0.15, emit=0.38),
        "tail": ir.mat("G6B_V_Tail", "#ba2520", rough=0.20, emit=0.25),
        "plate": ir.mat("G6B_V_Plate", "#234b88", rough=0.36),
    }

    # 1. Elevated G6 Inbound (SE-bound, yaw = pi so cars face -Y toward camera, matching QH_02_axis!)
    _car_y(root.child((-9.0, 18.5, 0.0), pi), mats, mats["silver"], suv=False)
    _car_y(root.child((-9.1, 35.0, 0.0), pi), mats, mats["charcoal"], suv=False)
    _car_y(root.child((-5.5, 27.5, 0.0), pi), mats, mats["black"], suv=False)
    _minibus_y(root.child((-1.9, 31.0, 0.0), pi), mats, mats["white"])
    _car_y(root.child((-9.0, 56.0, 0.0), pi), mats, mats["white"], suv=True)
    _car_y(root.child((-5.5, 68.0, 0.0), pi), mats, mats["silver"], suv=False)
    _car_y(root.child((-1.9, 60.0, 0.0), pi), mats, mats["red"], suv=False)
    _car_y(root.child((-5.5, 108.0, 0.0), pi), mats, mats["white"], suv=True)

    # 2. Elevated G6 Outbound (NW-bound, x in [+3.9, +11.1], yaw = 0.0, behind green anti-glare paddles!)
    _car_y(root.child((3.9, 26.0, 0.0), 0.0), mats, mats["charcoal"], suv=False)
    _car_y(root.child((7.5, 44.0, 0.0), 0.0), mats, mats["taxi_gold"], suv=False)
    _car_y(root.child((11.1, 20.0, 0.0), 0.0), mats, mats["black"], suv=True)
    _car_y(root.child((3.9, 78.0, 0.0), 0.0), mats, mats["white"], suv=False)
    _car_y(root.child((7.5, 115.0, 0.0), 0.0), mats, mats["silver"], suv=True)

    # 3. Signature 2 — Lower West Service Road Bus Lane (Z = -2.60 m, taller 3.65 m transit bus peeking above left parapet!)
    _low_service_bus_y(root.child((-14.6, 26.5, -2.22), pi), mats, mats["dark"], mats["maroon"], length=14.2)
    _minibus_y(root.child((-14.8, 11.5, -2.25), pi), mats, mats["white"])
    _car_y(root.child((-20.2, 54.0, -2.60), pi), mats, mats["white"], suv=False)

    # Parked white cars in the lower West surface lot (x in [-48..-40], Z = -2.48 m)
    for idx, py in enumerate((18.0, 28.0, 38.0, 50.0, 62.0)):
        _car_y(root.child((-42.5, py, -2.48), 0.5 * pi), mats, mats["white" if idx % 2 == 0 else "silver"], suv=(idx == 2))
