"""Highway gantry sign, winter poplar groves, median lamps, and G101 traffic for BJ03 C03 jingmi.

Local frame:
  origin = (859.2, 7035.6, 0.0), rotation_deg = -40.23 (+Y = 40.23 deg NE along Jingmi Rd G101)
  Two-zone strict safe bounds:
    ly in [-2.5, +154.0] -> lx in [-115.0, +40.5]
    ly in [154.0, +182.0] -> lx in [-85.0, +18.0]
"""

from math import cos, pi, sin, tau
from random import Random


def _highway_cantilever_sign(root, steel_galv, sign_blue, sign_white, dark_back):
    """Galvanized cantilever gantry sign: Shunyi 24km / Miyun 64.5km / Chengde 231km (SYQ_01_axis)."""
    g = root.child((8.95, 23.5, 0.15))
    # Heavy octagonal/cylindrical mast & base flange
    g.box((0.0, 0.0, 0.04), (0.62, 0.62, 0.08), steel_galv)
    g.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 7.55), 0.19, steel_galv, 14, r2=0.155)
    # Twin horizontal cantilever arms reaching left (-X) over the right lane
    for z_arm in (5.65, 6.95):
        g.cylinder((0.0, 0.0, z_arm), (-5.85, 0.0, z_arm), 0.095, steel_galv, 12)
        g.box((-0.18, 0.0, z_arm), (0.28, 0.34, 0.28), steel_galv)
    for k in range(4):
        xa = -0.65 - k * 1.35
        xb = xa - 1.35
        g.beam((xa, 0.0, 5.65), (xb, 0.0, 6.95), 0.048, 0.048, steel_galv)
        g.beam((xa, 0.0, 6.95), (xa, 0.0, 5.65), 0.052, 0.052, steel_galv)

    # Signboard centered at x = -3.75, facing oncoming drivers (-Y, local_yaw=0!)
    board_w, board_h = 4.15, 2.35
    zc = 6.32
    g.box((-3.75, -0.11, zc), (board_w + 0.08, 0.06, board_h + 0.08), dark_back)
    g.box((-3.75, -0.15, zc), (board_w, 0.035, board_h), sign_white)
    g.box((-3.75, -0.172, zc), (board_w - 0.10, 0.02, board_h - 0.10), sign_blue)
    # Horizontal white divider rules separating the 3 destination rows
    for zd in (zc + 0.38, zc - 0.38):
        g.box((-3.75, -0.186, zd), (board_w - 0.14, 0.014, 0.032), sign_white)

    rows = (
        (zc + 0.80, "顺 义", "SHUNYI", "24 km"),
        (zc + 0.04, "密 云", "MIYUN", "64.5 km"),
        (zc - 0.72, "承 德", "CHENGDE", "231 km"),
    )
    for zr, zh, en, km in rows:
        g.text_3d(zh, (-4.92, -0.19, zr + 0.08), 0.34, sign_white, local_yaw=0.0, max_width=1.35, depth=0.025)
        g.text_3d(en, (-4.92, -0.19, zr - 0.19), 0.15, sign_white, local_yaw=0.0, max_width=1.25, depth=0.020)
        g.text_3d(km, (-2.68, -0.19, zr - 0.03), 0.32, sign_white, local_yaw=0.0, max_width=1.65, depth=0.025)


def _median_lamp(root, pole_mat, lamp_mat, y):
    """Tall twin-arm arterial highway streetlamp along the central median (lx = -6.5)."""
    p = root.child((-6.50, y, 0.38))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 11.4), 0.135, pole_mat, 10, r2=0.068)
    for side in (-1.0, 1.0):
        p.beam((0.0, 0.0, 11.0), (side * 2.45, 0.0, 12.05), 0.068, 0.075, pole_mat)
        p.box((side * 2.62, 0.0, 12.06), (0.58, 0.24, 0.10), pole_mat)
        p.box((side * 2.62, 0.0, 12.00), (0.48, 0.18, 0.025), lamp_mat)


def _utility_pole_left(root, pole_mat, wire_mat, y):
    """Left-side concrete utility/power pole seen behind the left green hoarding in SYQ_01_axis."""
    p = root.child((-22.4, y, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.6), 0.15, pole_mat, 10, r2=0.095)
    p.beam((-0.95, 0.0, 9.85), (0.95, 0.0, 9.85), 0.08, 0.09, pole_mat)
    p.beam((-0.75, 0.0, 9.05), (0.75, 0.0, 9.05), 0.07, 0.08, pole_mat)


def _winter_poplar(scope, rng, bark_pale, bark_dark, twig, scale=1.0):
    """Tall upright Beijing winter poplar with dense feathery twigs visible above hoarding & below viaduct."""
    h = rng.uniform(10.2, 13.4) * scale
    lean_x = rng.uniform(-0.18, 0.18)
    lean_y = rng.uniform(-0.18, 0.18)
    scope.cylinder((0.0, 0.0, 0.0), (0.15 * lean_x, 0.15 * lean_y, 2.2 * scale), 0.20 * scale, bark_dark, 9, r2=0.16 * scale)
    scope.cylinder((0.15 * lean_x, 0.15 * lean_y, 2.2 * scale), (lean_x, lean_y, h * 0.76), 0.16 * scale, bark_pale, 8, r2=0.065 * scale)
    scope.cylinder((lean_x, lean_y, h * 0.76), (1.2 * lean_x, 1.2 * lean_y, h), 0.065 * scale, twig, 6, r2=0.015 * scale)
    n_branches = 16
    for i in range(n_branches):
        t = (i + 0.4) / n_branches
        zb = h * (0.20 + 0.68 * t)
        bx = lean_x * (0.2 + 0.8 * t)
        by = lean_y * (0.2 + 0.8 * t)
        az = i * 2.39 + rng.uniform(-0.24, 0.24)
        reach = (2.35 - 1.20 * t) * scale * rng.uniform(0.85, 1.16)
        dz = rng.uniform(1.45, 2.35) * scale * (1.05 - 0.35 * t)
        j1 = (bx + reach * cos(az), by + reach * sin(az), zb + dz)
        scope.cylinder((bx, by, zb), j1, 0.048 * (1.1 - 0.55 * t) * scale, bark_pale if t < 0.45 else twig, 6, r2=0.016 * scale)
        for s in (-1, 0, 1):
            a2 = az + s * rng.uniform(0.32, 0.64) + rng.uniform(-0.12, 0.12)
            r2 = reach * rng.uniform(0.42, 0.74)
            tip = (j1[0] + r2 * cos(a2), j1[1] + r2 * sin(a2), j1[2] + rng.uniform(0.65, 1.40) * scale)
            scope.cylinder(j1, tip, 0.015 * scale, twig, 4, r2=0.005 * scale)


def _parked_bike(scope, frame_mat, rubber, metal):
    """Shared yellow/blue bicycle parked by the right green hoarding near the gantry mast."""
    for yw in (-0.48, 0.48):
        for i in range(12):
            a0 = i * tau / 12.0
            a1 = (i + 1) * tau / 12.0
            r = 0.28
            scope.cylinder((0.0, yw + r * cos(a0), r + r * sin(a0)), (0.0, yw + r * cos(a1), r + r * sin(a1)), 0.022, rubber, 5)
    scope.beam((0.0, -0.48, 0.28), (0.0, -0.32, 0.86), 0.028, 0.028, frame_mat)
    scope.beam((-0.20, -0.32, 0.88), (0.20, -0.32, 0.88), 0.024, 0.024, metal)
    scope.beam((0.0, -0.34, 0.74), (0.0, 0.08, 0.36), 0.032, 0.032, frame_mat)
    scope.beam((0.0, 0.08, 0.36), (0.0, 0.48, 0.28), 0.028, 0.028, frame_mat)
    scope.beam((0.0, 0.08, 0.36), (0.0, 0.16, 0.76), 0.028, 0.028, metal)
    scope.box((0.0, 0.18, 0.78), (0.14, 0.22, 0.05), rubber)


def build_env(ir, root):
    """Build cantilever highway sign, median winter shrubs/lamps, poplar rows, and shared bikes."""
    rng = Random(70103)
    steel_galv = ir.mat("JM_E_Galv", "#b6bcc0", kind="metal", rough=0.34, metal=0.68)
    pole_conc = ir.mat("JM_E_ConcPole", "#8b8d8a", rough=0.78)
    sign_blue = ir.mat("JM_E_SignBlue", "#1c58a6", kind="paint", rough=0.32)
    sign_white = ir.mat("JM_E_SignWhite", "#f2f3ef", kind="paint", rough=0.34)
    dark_back = ir.mat("JM_E_SignBack", "#2c3136", kind="metal", rough=0.45, metal=0.42)
    lamp_emit = ir.mat("JM_E_Lamp", "#f7efd8", rough=0.26, emit=0.72)
    bark_pale = ir.mat("JM_E_PoplarPale", "#8b887e", rough=0.84)
    bark_dark = ir.mat("JM_E_PoplarBase", "#4f4a42", rough=0.90)
    twig = ir.mat("JM_E_Twig", "#5e574d", rough=0.86)
    dry_grass1 = ir.mat("JM_E_DryShrub1", "#9b8764", kind="leaf", rough=0.84)
    dry_grass2 = ir.mat("JM_E_DryShrub2", "#827053", kind="leaf", rough=0.86)
    soil = ir.mat("JM_E_Soil", "#4b4338", rough=0.94)
    bike_yellow = ir.mat("JM_E_BikeY", "#e2a81c", kind="paint", rough=0.30)
    bike_blue = ir.mat("JM_E_BikeB", "#1e6ec8", kind="paint", rough=0.30)
    rubber = ir.mat("JM_E_Rubber", "#202224", rough=0.78)

    # 1. Prominent blue cantilever highway sign at ly = 23.5
    _highway_cantilever_sign(root, steel_galv, sign_blue, sign_white, dark_back)

    # 2. Central median multi-stem golden-tan dormant winter shrub stalks/twigs (exposing teal anti-dust mesh!)
    for k in range(72):
        yk = 2.0 + k * 2.4 + rng.uniform(-0.45, 0.45)
        xk = -6.50 + rng.uniform(-0.42, 0.42)
        n_stalks = 7 if yk < 75.0 else 4
        for st in range(n_stalks):
            sa = rng.random() * tau
            sr = rng.uniform(0.10, 0.36)
            sh = rng.uniform(0.28, 0.54)
            mat = dry_grass1 if (k + st) % 2 == 0 else dry_grass2
            root.cylinder(
                (xk + 0.05 * cos(sa), yk + 0.05 * sin(sa), 0.37),
                (xk + sr * cos(sa), yk + sr * sin(sa), 0.37 + sh),
                0.016,
                mat,
                4,
                r2=0.006,
            )

    # 3. Median twin-arm highway streetlamps & left-side utility poles
    for yl in (38.0, 82.0, 126.0, 168.0):
        _median_lamp(root, steel_galv, lamp_emit, yl)
    for yu in (18.0, 56.0, 96.0, 136.0):
        _utility_pole_left(root, pole_conc, dark_back, yu)

    # 4. Dense winter poplar groves behind the right viaduct hoarding & left hoarding
    # Keep lx <= 24.5 and ly <= 148 on right so strictly inside safe bounds!
    for idx, y_p in enumerate(range(6, 148, 6)):
        xv = 12.0 + 0.00016 * max(0.0, y_p - 15.0) ** 2
        px = xv + 4.4 + (idx % 3) * 1.45
        _winter_poplar(root.child((px, float(y_p), 0.15)), Random(70120 + idx), bark_pale, bark_dark, twig, scale=rng.uniform(0.86, 1.08))
    for idx, y_l in enumerate((12.0, 28.0, 46.0, 62.0, 108.0, 128.0, 148.0)):
        _winter_poplar(root.child((-23.2 - (idx % 2) * 2.2, y_l, 0.15)), Random(70160 + idx), bark_pale, bark_dark, twig, scale=rng.uniform(0.88, 1.08))

    # 5. Shared yellow & blue bicycles parked by the right hoarding near the gantry mast (SYQ_01_axis)
    for idx, (bx, by, byaw, bmat) in enumerate(
        (
            (9.10, 21.4, 0.25, bike_yellow),
            (9.18, 22.4, -0.18, bike_yellow),
            (9.22, 24.6, 0.12, bike_blue),
            (9.28, 25.5, 0.30, bike_blue),
        )
    ):
        _parked_bike(root.child((bx, by, 0.15), byaw), bmat, rubber, steel_galv)


# ---------------------------------------------------------------------------
# Jingmi Rd Arterial Traffic (local vehicle nose faces -Y at yaw=0.0, +Y at yaw=pi)
# ---------------------------------------------------------------------------

def _car_mats(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("white", "#efeee9", 0.22, 0.14, "paint"),
        ("black", "#1d2126", 0.20, 0.36, "paint"),
        ("silver", "#c2c6ca", 0.25, 0.48, "paint"),
        ("slate", "#3d4752", 0.25, 0.38, "paint"),
        ("rubber", "#1e2022", 0.78, 0.02, "plain"),
        ("liner", "#15181c", 0.48, 0.08, "plain"),
        ("alloy", "#9aa0a6", 0.30, 0.68, "metal"),
        ("chrome", "#d5dbdf", 0.18, 0.80, "metal"),
        ("headlamp", "#ebf2f6", 0.10, 0.35, "plain"),
        ("taillamp", "#c6221e", 0.16, 0.12, "paint"),
        ("plate", "#214b8a", 0.34, 0.12, "paint"),
        ("seat", "#282e35", 0.68, 0.03, "plain"),
        ("rider_hi", "#cfd86a", 0.58, 0.05, "plain"),
        ("helmet", "#e8e8e4", 0.24, 0.10, "paint"),
    ):
        p[name] = ir.mat("JM_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("JM_T_glass", "#20323c", kind="glass", rough=0.08, metal=0.08)
    return p


def _shell(scope, mat, rows, corners=5):
    points, faces, smooth = [], [], []
    n = (corners + 1) * 4
    for i, (z, w, front, rear, r) in enumerate(rows):
        for j, (x, y) in enumerate(((w - r, rear - r), (r - w, rear - r), (r - w, front + r), (w - r, front + r))):
            for k in range(corners + 1):
                phi = (j + k / corners) * pi / 2.0
                points.append((x + r * cos(phi), y + r * sin(phi), z))
        if i:
            for j in range(n):
                a = (i - 1) * n + j
                c = (i - 1) * n + (j + 1) % n
                faces.append((a, c, c + n, a + n))
                smooth.append(True)
    faces += [tuple(reversed(range(n))), tuple(range(len(points) - n, len(points)))]
    scope.mesh(points, faces, mat, smooth=smooth + [False, False])


def _wheel(scope, m, x_out, y_axle, radius, width=0.21, side=1):
    n = 24
    angles = sorted([tau * i / n for i in range(n)] + [1.5 * pi - 0.13, 1.5 * pi + 0.13])
    n = len(angles)

    def pt(a, rho, recess):
        return side * (x_out - recess), y_axle + rho * cos(a), max(0.0, radius - 0.004 + rho * sin(a))

    profile = ((0.60, 1.0), (0.90, 1.02), (1.0, 0.80), (1.0, 0.18), (0.90, 0.02), (0.60, 0.03))
    pts = [pt(a, radius * rr, gap * width) for rr, gap in profile for a in angles]
    faces = []
    for j in range(len(profile) - 1):
        for k in range(n):
            a = j * n + k
            c = j * n + (k + 1) % n
            f = (a, c, c + n, a + n)
            faces.append(f if side > 0 else f[::-1])
    scope.mesh(pts, faces, m["rubber"], smooth=True)
    scope.cylinder(pt(0.0, 0.0, width * 0.85), pt(0.0, 0.0, 0.018), radius * 0.58, m["alloy"], 16)
    scope.cylinder(pt(0.0, 0.0, 0.02), pt(0.0, 0.0, 0.004), radius * 0.22, m["chrome"], 12)


def _car(scope, m, paint, *, suv=False):
    """Grounded sedan or boxy luxury SUV with open wheel wells and separate glass cabin."""
    w = 0.94 if suv else 0.90
    half = 2.38 if suv else 2.30
    r_w = 0.365 if suv else 0.325
    z_sill = 0.21 if suv else 0.16
    z_belt = 0.99 if suv else 0.88
    z_top = 1.74 if suv else 1.46
    axles = (-1.40, 1.36) if suv else (-1.36, 1.33)
    cut = r_w + 0.06
    hood_y = -1.24 if suv else -1.18
    rear_c = 2.02 if suv else 1.56
    roof_r = 1.82 if suv else 1.02

    scope.box((0.0, 0.0, 0.5 * (z_sill + z_belt)), (2.0 * (w - 0.22), 2.0 * half - 0.24, z_belt - z_sill), m["liner"])
    for side in (-1, 1):
        for ya in axles:
            _wheel(scope, m, w - 0.026, ya, r_w, side=side)
        knots = sorted(
            [-half + 0.14, axles[0] - cut - 0.03, axles[0] + cut + 0.03, axles[1] - cut - 0.03, axles[1] + cut + 0.03, half - 0.12]
            + [ya + cut * cos(pi * j / 14.0) for ya in axles for j in range(15)]
        )
        verts, faces = [], []
        for idx, yy in enumerate(knots):
            d_ax = min(abs(yy - ya) for ya in axles)
            z_arch = (r_w + 0.005 + (max(0.0, cut * cut - d_ax * d_ax) ** 0.5)) if d_ax <= cut + 1e-4 else z_sill
            verts.extend(((side * (w - 0.21), yy, z_arch), (side * (w - 0.015), yy, z_arch + 0.01), (side * w, yy, z_belt - 0.04)))
            if idx:
                k = (idx - 1) * 3
                f1, f2 = (k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)
                faces.extend((f1, f2) if side > 0 else (f1[::-1], f2[::-1]))
        scope.mesh(verts, faces, paint, smooth=True)

    _shell(
        scope,
        paint,
        (
            (z_sill + 0.04, w - 0.05, -half + 0.12, half - 0.10, 0.26),
            (z_belt - 0.14, w - 0.01, -half + 0.02, half - 0.02, 0.26),
            (z_belt + 0.05, w - 0.06, hood_y, half - 0.10, 0.22),
        ),
    )
    scope.box((0.0, 0.25, z_belt + 0.16), (2.0 * (w - 0.22), 1.55, 0.34), m["seat"])
    _shell(
        scope,
        m["glass"],
        (
            (z_belt + 0.04, w - 0.08, hood_y, rear_c, 0.17),
            (z_top - 0.055, w - 0.18, -0.36, roof_r, 0.16),
        ),
    )
    _shell(
        scope,
        paint,
        (
            (z_top - 0.065, w - 0.17, -0.39, roof_r + 0.03, 0.16),
            (z_top, w - 0.26, -0.26, roof_r - 0.10, 0.12),
        ),
    )
    for side in (-1, 1):
        scope.beam((side * (w - 0.08), hood_y + 0.02, z_belt + 0.05), (side * (w - 0.175), -0.35, z_top - 0.05), 0.075, 0.075, paint)
        scope.beam((side * (w - 0.08), 0.32, z_belt + 0.05), (side * (w - 0.175), 0.30, z_top - 0.05), 0.09, 0.065, m["liner"])
        scope.beam((side * (w - 0.08), rear_c - 0.06, z_belt + 0.05), (side * (w - 0.175), roof_r - 0.04, z_top - 0.05), 0.11, 0.10, paint)
        scope.beam((side * (w - 0.06), hood_y + 0.20, z_belt + 0.06), (side * (w + 0.12), hood_y + 0.24, z_belt + 0.14), 0.045, 0.045, m["liner"])
        scope.box((side * (w + 0.13), hood_y + 0.26, z_belt + 0.15), (0.12, 0.09, 0.10), paint)
        # Wraparound headlamps & wide Audi-style red LED tail-lamps
        scope.box((side * (w - 0.24), -half + 0.06, z_belt - 0.16), (0.32, 0.12, 0.13), m["headlamp"])
        scope.box((side * (w - 0.26), half - 0.04, z_belt - 0.09), (0.38, 0.08, 0.12 if not suv else 0.24), m["taillamp"])
    scope.box((0.0, -half + 0.02, z_belt - 0.22), (0.86, 0.06, 0.22), m["liner"])
    for bar in (-0.05, 0.02):
        scope.box((0.0, -half + 0.005, z_belt - 0.20 + bar), (0.80, 0.03, 0.022), m["chrome"])
    for end_s, yo in ((-1, -half + 0.015), (1, half + 0.005)):
        scope.box((0.0, yo, z_sill + 0.22 if not suv else z_belt - 0.18), (0.42, 0.03, 0.13), m["plate"])


def _motorcyclist(scope, m):
    """Dark 2-wheel touring motorcycle & rider approaching inbound on left carriageway (SYQ_01_axis)."""
    for yw in (-0.70, 0.70):
        for i in range(16):
            a0 = i * tau / 16.0
            a1 = (i + 1) * tau / 16.0
            r = 0.31
            scope.cylinder(
                (0.0, yw + r * cos(a0), r + 0.058 + r * sin(a0)),
                (0.0, yw + r * cos(a1), r + 0.058 + r * sin(a1)),
                0.058,
                m["rubber"],
                6,
            )
        scope.cylinder((-0.05, yw, 0.368), (0.05, yw, 0.368), 0.17, m["alloy"], 12)
    # Sleek dark motorcycle fairing, forks, engine block & slim side panniers (no white cargo box!)
    scope.beam((0.0, -0.70, 0.33), (0.0, -0.38, 0.94), 0.12, 0.12, m["alloy"])
    _shell(
        scope,
        m["black"],
        (
            (0.38, 0.19, -0.44, 0.62, 0.08),
            (0.74, 0.24, -0.66, 0.76, 0.10),
            (0.96, 0.22, -0.62, 0.38, 0.09),
        ),
        4,
    )
    scope.box((0.0, -0.62, 1.12), (0.36, 0.04, 0.28), m["glass"])
    scope.cylinder((0.0, -0.68, 0.84), (0.0, -0.74, 0.84), 0.085, m["headlamp"], 12)
    for side in (-1, 1):
        scope.box((side * 0.26, 0.56, 0.68), (0.14, 0.42, 0.24), m["black"])
        scope.beam((0.0, -0.42, 0.96), (side * 0.34, -0.34, 1.01), 0.032, 0.032, m["chrome"])
        scope.cylinder((side * 0.14, 0.10, 0.84), (side * 0.15, -0.08, 0.44), 0.068, m["black"], 7)
        scope.cylinder((side * 0.18, 0.02, 1.26), (side * 0.31, -0.32, 1.00), 0.056, m["slate"], 7)
    _shell(scope, m["rider_hi"], ((0.84, 0.18, -0.08, 0.22, 0.07), (1.28, 0.20, -0.10, 0.18, 0.08)), 3)
    _shell(scope, m["helmet"], ((1.34, 0.105, -0.11, 0.09, 0.075), (1.53, 0.105, -0.11, 0.09, 0.075)), 4)


def build_traffic(ir, root):
    """Place outbound & inbound Jingmi Rd vehicles matching SYQ_01_axis without blocking the viaduct."""
    m = _car_mats(ir)
    # Outbound (+Y, yaw=pi so rear red taillights face Main camera!)
    _car(root.child((-2.95, 25.5, 0.0), pi), m, m["white"], suv=False)
    _car(root.child((-0.25, 66.0, 0.0), pi), m, m["white"], suv=False)
    _car(root.child((-3.40, 108.0, 0.0), pi), m, m["silver"], suv=True)
    _car(root.child((2.85, 138.0, 0.0), pi), m, m["white"], suv=False)

    # Inbound (-Y, yaw=0.0 on left carriageway lx in [-19.8, -7.6], facing Main camera!)
    _motorcyclist(root.child((-12.4, 26.5, 0.0), 0.0), m)
    _car(root.child((-10.8, 39.5, 0.0), 0.0), m, m["black"], suv=True)
    _car(root.child((-14.6, 84.0, 0.0), 0.0), m, m["slate"], suv=False)
    _car(root.child((-10.6, 128.0, 0.0), 0.0), m, m["white"], suv=False)
