"""Winter trees and multi-level G6 highway & bus-lane traffic for BJ03 B02 g6-beishatan.

Unified local frame: `origin = (-7807.8, 9755.3, 0.0)`, `rotation_deg = 35.56`
(+Y = NW along G6 heading 324.44 deg, +X = NE right, -X = SW left).
Elevated G6 main carriageway is at Z = 0.0 m; lower West & East service roads
are at Z = -2.60 m (sidewalks/verges at Z = -2.45 m).
"""

from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import winter_street_tree, hedge_fringe
from beijing_assets.traffic import bus, car, palette, pedestrian
from road import EAST_SHIFT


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


def build_greenery(ir, root):
    """Dense winter poplar rows along lower West & East service roads (Z = -2.45 m)."""
    bark = ir.mat("G6B_G_Bark", "#4c433a", rough=0.90)
    twig = ir.mat("G6B_G_Twig", "#5c5246", rough=0.87)
    lime = ir.mat("G6B_G_Lime", "#dedbd2", rough=0.84)
    soil = ir.mat("G6B_G_Soil", "#453c31", rough=0.95)
    hedge = ir.mat("G6B_G_Hedge", "#2f402e", kind="leaf", rough=0.80)

    brown = ir.mat("G6B_G_OldLeaf", "#574638", kind="leaf", rough=.79)
    rng = Random(202602)
    for x, step, scale in ((-29.7, 8., 1.20), (-35.9, 9.5, 1.35),
                           (EAST_SHIFT+30.17, 13., .92)):
        y = -41.
        while y < 190.:
            yy = y + rng.uniform(-.58, .58)
            if not (x>0 and 105 < yy < 168) and abs(yy-198.) > 2:
                tree = root.child((x, yy, -2.45), rng.random()*tau)
                tree.box((0., 0., .006), (.65, .65, .012), soil)
                near = -8 < y < 68
                winter_street_tree(tree, rng, bark, twig, scale* rng.uniform(.84,1.15),
                                   fine_branches=near, lime=lime, trunk_sides=12 if near else 7)
            y += step
    for a,b in ((-35., 10.), (16., 47.), (55., 110.), (128., 169.)):
        root.box((-31.8, (a+b)*.5, -2.17), (.94,b-a,.56), hedge)
        hedge_fringe(root.child((-31.8,a,-2.), pi/2), rng, twig, (brown, hedge), b-a, .98, .32)


def _minibus_y(scope, mats, body_mat):
    """White Jinbei/Iveco light commuter van seen in right lane of QH_02_axis (+Y forward)."""
    half, hw, r = 2.58, 0.96, 0.36
    for ay in (-1.58, 1.52):
        for s in (-1, 1):
            scope.cylinder((s * (hw - 0.22), ay, r), (s * hw, ay, r), r, mats["tire"], 20)
            scope.cylinder((s * (hw - 0.225), ay, r), (s * (hw + 0.005), ay, r), r * 0.56, mats["rim"], 12)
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


    for side in (-1., 1.):
        # Windshield wipers and dark bonded border.
        scope.beam((side*.77,2.405,1.18),(side*.12,2.371,1.26),.027,.029,mats["dark"])
        for y in (-2.26, -1.25, -.05, 1.12):
            scope.box((side*.918, y, 1.51), (.098, .086, .87), body_mat)
        scope.beam((side*.84, 1.975, 1.96),(side*.91, 2.44, 1.10), .094, .112, body_mat)
        scope.box((side*.47, 1.06, 1.25), (.51,.18,.76), mats["dark"])
        scope.box((side*.47, 1.06, 1.67), (.32,.16,.25), mats["dark"])
        scope.box((side*1.02, 1.65, 1.19), (.23, .12, .15), mats["dark"])
    for z in (.53, .62, .71):
        scope.box((0., 2.586, z), (1.02,.025,.03), mats["rim"])
    scope.box((0., 2.33, 1.07), (1.58,.36,.06), mats["dark"])


def build_traffic(ir, root):
    """Multi-level G6 highway & lower bus-lane traffic matching QH_02_axis."""
    mats = {
        "tire": ir.mat("G6B_V_Tire", "#1e2023", rough=0.78),
        "rim": ir.mat("G6B_V_Rim", "#a6aeb5", kind="metal", rough=0.30, metal=0.72),
        "dark": ir.mat("G6B_V_Dark", "#23272e", rough=0.50, metal=0.20),
        "white": ir.mat("G6B_V_White", "#eeede8", kind="paint", rough=0.25, metal=0.14),
        "glass": ir.mat("G6B_V_Glass", "#22333e", kind="glass", rough=0.085, metal=0.12),
        "head": ir.mat("G6B_V_Head", "#edf2f6", rough=0.15, emit=0.38),
        "tail": ir.mat("G6B_V_Tail", "#ba2520", rough=0.20, emit=0.25),
        "plate": ir.mat("G6B_V_Plate", "#234b88", rough=0.36),
    }

    m = palette(ir, "G6B_Vehicle_")
    # Public assets face +X. The incoming lanes face the rear-looking
    # camera. Use one compact van, dark sedans and staggered crossovers.
    for x, y, key, tall in (
        (-4.40, 17.8, "silver_warm", False), (-4.68, 29.3, "slate", False),
        (-.49, 23.9, "charcoal_car", False), (-8.93, 43.4, "bone", True),
        (-4.87, 42.0, "pearl", False), (-.86, 57.0, "slate", True),
        (3.1, 48.1, "maroon", False), (-4.87, 66.1, "charcoal_car", True),
        (-8.94, 83.1, "champagne", False), (-.78, 88.5, "bone", True),
        (3.12, 97., "pearl", False), (-4.8, 119., "pearl", True)):
        car(root.child((x,y,0.), -pi/2), m, m[key], tall=tall)
    _minibus_y(root.child((3.16, 28.7, 0.), pi), mats, mats["white"])
    for x,y,key,tall in ((3.9, 15., "charcoal_car", True),(7.5, 32., "blue", False),
                         (11.1, 24., "slate", False), (3.9, 56., "pearl", False),
                         (7.5, 71., "silver_warm", True), (11., 91., "maroon", False)):
        car(root.child((x+EAST_SHIFT, y, 0.), pi/2), m, m[key], tall=tall,
            taxi_gold=m["sun"] if key == "blue" else None)

    # Place the bus on the outside half of the lower lane to reveal upper
    # glazing over the parapet without artificially lifting its tyres.
    bus(root.child((-15.94, 24., -2.60), -pi/2), m, m["bone"], m["maroon"], m["pearl"])
    _minibus_y(root.child((-15.6, 12., -2.60), pi), mats, mats["white"])
    car(root.child((-19.6, 43., -2.60), -pi/2), m, m["pearl"])
    for i, y in enumerate((11., 22.4, 23.5, 34., 63.)):
        pedestrian(root.child((-30.66, y,-2.45), pi/2 if i%2 else -pi/2),
                   m, m[("ink","clay","slate")[i%3]], m["denim"], index=i, winter=True)
