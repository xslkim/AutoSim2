"""Tree belt in front of IKEA, ring-road lighting/signage, and multi-lane traffic for BJ03 C04 syq-ikea.

Local frame:
  origin = (-135.0, 7191.0, 0.0), rotation_deg = -42.0
  +X = 132 deg SE along North 4th Ring Rd toward Siyuanqiao overpass
  +Y = 42 deg NE across North 4th Ring Rd toward IKEA megastore
  Safe local bounds: lx in [-150.0, +94.0], ly in [-30.0, +82.0] (all 4 corners >= 10.2 m inside [-1000, 7000, 0, 8000]).
"""

from math import cos, pi, sin, tau
from random import Random


def _curved_twin_lamp(root, pole_mat, lamp_mat, x, y, z0=0.22, yaw=0.0, height=12.4):
    """Tall galvanized twin-arm curved highway lamppost (prominent foreground-right of SYQ_01_facade)."""
    p = root.child((x, y, z0), yaw)
    p.box((0.0, 0.0, 0.03), (0.42, 0.42, 0.06), pole_mat)
    p.cylinder((0.0, 0.0, 0.06), (0.0, 0.0, height - 1.6), 0.145, pole_mat, 12, r2=0.082)
    for side in (-1.0, 1.0):
        # Smooth 3-segment curved bracket arm sweeping outward along local Y
        pts = (
            (0.0, 0.0, height - 1.85),
            (0.0, side * 0.65, height - 0.85),
            (0.0, side * 1.65, height - 0.22),
            (0.0, side * 2.55, height),
        )
        for a, b in zip(pts, pts[1:]):
            p.cylinder(a, b, 0.062, pole_mat, 8, r2=0.048)
        p.box((0.0, side * 2.75, height + 0.01), (0.28, 0.64, 0.11), pole_mat)
        p.box((0.0, side * 2.75, height - 0.05), (0.22, 0.52, 0.025), lamp_mat)


def _exit_sign_gantry(root, steel_mat, blue_mat, white_mat, dark_back):
    """Right-side blue North 4th Ring / G101 exit directional signboard (SYQ_01_facade right edge)."""
    # Placed at lx = 38.5, ly = 19.3 on central median facing oncoming SE-bound traffic (-X, local_yaw = -pi/2!)
    s = root.child((38.5, 19.3, 0.20), -pi * 0.5)
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.65), 0.17, steel_mat, 12, r2=0.14)
    for za in (5.75, 7.15):
        s.cylinder((0.0, 0.0, za), (-4.8, 0.0, za), 0.085, steel_mat, 10)
    bw, bh, zc = 4.05, 2.25, 6.45
    s.box((-2.75, -0.10, zc), (bw + 0.08, 0.06, bh + 0.08), dark_back)
    s.box((-2.75, -0.14, zc), (bw, 0.032, bh), white_mat)
    s.box((-2.75, -0.165, zc), (bw - 0.10, 0.02, bh - 0.10), blue_mat)
    s.text_3d("四元桥", (-3.45, -0.185, zc + 0.62), 0.36, white_mat, local_yaw=0.0, max_width=1.6, depth=0.025)
    s.text_3d("京密路 G101", (-3.25, -0.185, zc + 0.03), 0.32, white_mat, local_yaw=0.0, max_width=2.1, depth=0.025)
    s.text_3d("前方 100m", (-3.35, -0.185, zc - 0.58), 0.28, white_mat, local_yaw=0.0, max_width=1.8, depth=0.022)
    # Schematic interchange fork arrow on right side of blue panel
    s.beam((-1.35, -0.185, zc - 0.68), (-1.35, -0.185, zc + 0.70), 0.09, 0.018, white_mat)
    s.beam((-1.35, -0.185, zc - 0.05), (-0.90, -0.185, zc + 0.44), 0.08, 0.018, white_mat)


def _winter_tree(scope, rng, bark, twig, scale=1.0):
    """Multi-order bare winter deciduous tree (poplar/ash) screening IKEA without hiding blue-yellow mass."""
    h = rng.uniform(10.2, 13.4) * scale
    lx_lean = rng.uniform(-0.24, 0.24)
    ly_lean = rng.uniform(-0.24, 0.24)
    scope.cylinder((0.0, 0.0, 0.0), (0.2 * lx_lean, 0.2 * ly_lean, 2.2 * scale), 0.20 * scale, bark, 9, r2=0.15 * scale)
    scope.cylinder((0.2 * lx_lean, 0.2 * ly_lean, 2.2 * scale), (lx_lean, ly_lean, h * 0.72), 0.15 * scale, bark, 8, r2=0.065 * scale)
    for i in range(15):
        t = (i + 0.35) / 15.0
        zb = h * (0.20 + 0.66 * t)
        az = i * 2.39 + rng.uniform(-0.26, 0.26)
        reach = (2.75 - 1.25 * t) * scale * rng.uniform(0.86, 1.16)
        dz = rng.uniform(1.35, 2.30) * scale
        bx, by = lx_lean * t, ly_lean * t
        j1 = (bx + reach * cos(az), by + reach * sin(az), zb + dz)
        scope.cylinder((bx, by, zb), j1, 0.050 * (1.1 - 0.5 * t) * scale, bark if t < 0.38 else twig, 6, r2=0.018 * scale)
        for s in (-1, 0, 1):
            a2 = az + s * rng.uniform(0.32, 0.65) + rng.uniform(-0.10, 0.10)
            r2 = reach * rng.uniform(0.42, 0.72)
            j2 = (j1[0] + r2 * cos(a2), j1[1] + r2 * sin(a2), j1[2] + rng.uniform(0.55, 1.25) * scale)
            scope.cylinder(j1, j2, 0.016 * scale, twig, 4, r2=0.006 * scale)
            if s != 0:
                a3 = a2 + s * 0.38
                r3 = r2 * 0.52
                tip = (j2[0] + r3 * cos(a3), j2[1] + r3 * sin(a3), j2[2] + rng.uniform(0.32, 0.75) * scale)
                scope.cylinder(j2, tip, 0.006 * scale, twig, 4, r2=0.003 * scale)


def _juniper_tuft_tree(scope, rng, bark, pine_mats, scale=1.0):
    """Low-to-mid winter evergreen pine/juniper interspersed along the IKEA frontage tree belt."""
    h = rng.uniform(4.2, 6.2) * scale
    scope.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, h * 0.78), 0.13 * scale, bark, 7, r2=0.035 * scale)
    verts, faces, mats = [], [], []
    for k in range(14):
        t = k / 14.0
        zc = h * (0.20 + 0.74 * t)
        rad = (1.35 - 0.88 * t) * scale * rng.uniform(0.85, 1.15)
        for j in range(5):
            az = j * tau / 5.0 + k * 0.7 + rng.uniform(-0.25, 0.25)
            cx, cy = rad * 0.7 * cos(az), rad * 0.7 * sin(az)
            sp = rng.uniform(0.45, 0.72) * scale * (1.1 - 0.4 * t)
            ux, uy = cos(az), sin(az)
            wx, wy = -uy, ux
            v0 = len(verts)
            verts.extend(
                (
                    (cx - 0.3 * sp * ux, cy - 0.3 * sp * uy, zc - 0.16 * sp),
                    (cx + 0.3 * sp * ux + 0.52 * sp * wx, cy + 0.3 * sp * uy + 0.52 * sp * wy, zc + 0.05 * sp),
                    (cx + 0.85 * sp * ux, cy + 0.85 * sp * uy, zc + 0.12 * sp),
                    (cx + 0.3 * sp * ux - 0.52 * sp * wx, cy + 0.3 * sp * uy - 0.52 * sp * wy, zc + 0.05 * sp),
                    (cx + 0.15 * sp * ux, cy + 0.15 * sp * uy, zc + 0.40 * sp),
                )
            )
            faces.extend(((v0, v0 + 1, v0 + 2), (v0, v0 + 2, v0 + 3), (v0 + 1, v0 + 4, v0 + 2), (v0 + 2, v0 + 4, v0 + 3)))
            mp = pine_mats[(k + j) % len(pine_mats)]
            mats.extend((mp, mp, pine_mats[(k + j + 1) % len(pine_mats)], mp))
    scope.mesh(verts, faces, mats, smooth=False)


def build_env(ir, root):
    """Build IKEA frontage winter tree & hedge belt, curved highway lamps, and exit signage."""
    rng = Random(71004)
    steel_galv = ir.mat("SI_E_Galv", "#bcc2c7", kind="metal", rough=0.32, metal=0.72)
    dark_back = ir.mat("SI_E_DarkSteel", "#2d3238", kind="metal", rough=0.45, metal=0.45)
    sign_blue = ir.mat("SI_E_SignBlue", "#1953a0", kind="paint", rough=0.32)
    sign_white = ir.mat("SI_E_SignWhite", "#f1f2ee", kind="paint", rough=0.34)
    lamp_emit = ir.mat("SI_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    bark = ir.mat("SI_E_Bark", "#5f584e", rough=0.88)
    twig = ir.mat("SI_E_Twig", "#514a41", rough=0.85)
    soil = ir.mat("SI_E_Soil", "#484035", rough=0.94)
    kerb = ir.mat("SI_E_Kerb", "#8e8c86", rough=0.78)
    hedge_winter = [
        ir.mat("SI_E_Hedge0", "#55593f", kind="leaf", rough=0.80),
        ir.mat("SI_E_Hedge1", "#686246", kind="leaf", rough=0.82),
    ]
    pines = [
        ir.mat("SI_E_Pine0", "#2f442c", kind="leaf", rough=0.76),
        ir.mat("SI_E_Pine1", "#3d5435", kind="leaf", rough=0.74),
    ]

    # 1. Foreground-right prominent curved twin-arm ring-road lamppost + additional corridor lamps
    _curved_twin_lamp(root, steel_galv, lamp_emit, 21.8, 5.4, z0=0.22, yaw=0.0, height=11.6)
    for lx_l in (-36.0, -78.0, 56.0):
        _curved_twin_lamp(root, steel_galv, lamp_emit, lx_l, 5.4, z0=0.22, yaw=0.0, height=11.6)
    for lx_r in (-28.0, 4.5, 34.0):
        _curved_twin_lamp(root, steel_galv, lamp_emit, lx_r, 32.7, z0=0.18, yaw=0.0, height=11.4)
    # Overpass deck light poles along lx = 57.2
    for ly_b in (-8.0, 24.0, 56.0):
        _curved_twin_lamp(root, steel_galv, lamp_emit, 57.2, ly_b, z0=9.55, yaw=pi * 0.5, height=8.8)

    # 2. Right-side blue highway exit directional sign gantry
    _exit_sign_gantry(root, steel_galv, sign_blue, sign_white, dark_back)

    # 3. Continuous overlapping irregular winter shrub hedge along NE separator (-68..+2.5, ly=32.7)
    for k in range(88):
        xk = -68.0 + k * 0.80 + rng.uniform(-0.12, 0.12)
        h = rng.uniform(0.58, 0.82)
        w = rng.uniform(0.76, 1.05)
        l_seg = rng.uniform(0.88, 1.22)
        mat = hedge_winter[(k + rng.randrange(2)) % 2]
        root.box((xk, 32.7 + rng.uniform(-0.08, 0.08), 0.18 + 0.46 * h), (l_seg, w, h * 0.92), mat, local_yaw=rng.uniform(-0.28, 0.28))
        for tf in range(2):
            root.box(
                (xk + rng.uniform(-0.28, 0.28), 32.7 + rng.uniform(-0.20, 0.20), 0.18 + 0.86 * h),
                (rng.uniform(0.36, 0.56), rng.uniform(0.34, 0.52), rng.uniform(0.14, 0.24)),
                hedge_winter[(k + tf + 1) % 2],
                local_yaw=rng.uniform(-0.5, 0.5),
            )

    # 4. Dense double-row winter deciduous tree line + low conifers between road and IKEA blue-yellow facade
    tree_x = (
        -58.0, -48.0, -38.0, -29.0, -22.5, -18.0, -13.8, -9.8, -5.8,
        -1.8, 2.2, 6.2, 10.4, 14.8, 19.2, 23.6, 28.0, 32.5,
    )
    for idx, tx in enumerate(tree_x):
        ty = 44.2 + (idx % 3) * 1.65
        root.box((tx, ty, 0.16), (1.18, 1.18, 0.04), kerb)
        root.box((tx, ty, 0.185), (1.02, 1.02, 0.02), soil)
        # Keep trees directly below "IKEA / 宜家家居" (-14..-3) slightly lower so letters read crisply above/through upper winter twigs
        sc = rng.uniform(0.76, 0.88) if -15.5 <= tx <= -2.5 else rng.uniform(0.92, 1.12)
        _winter_tree(root.child((tx, ty, 0.18)), Random(71020 + idx), bark, twig, scale=sc)
        if idx % 2 == 0 and -22.0 <= tx <= 26.0:
            _juniper_tuft_tree(root.child((tx + 1.9, 47.6 + (idx % 2) * 1.1, 0.16)), Random(71060 + idx), bark, pines, scale=rng.uniform(0.78, 0.96))


# ---------------------------------------------------------------------------
# Multi-Lane North 4th Ring Rd Traffic (local vehicle nose faces -Y at yaw=0.0)
#   yaw = +pi/2 -> driving +X (SE toward Siyuanqiao overpass)
#   yaw = -pi/2 -> driving -X (NW toward left)
# ---------------------------------------------------------------------------

def _traffic_mats(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("black", "#1c2025", 0.19, 0.38, "paint"),
        ("maroon", "#5e1c24", 0.22, 0.34, "paint"),
        ("white", "#eeede8", 0.23, 0.14, "paint"),
        ("champagne", "#b8b2a4", 0.26, 0.46, "paint"),
        ("silver", "#c3c7cb", 0.25, 0.48, "paint"),
        ("red", "#b22828", 0.24, 0.24, "paint"),
        ("rubber", "#1e2022", 0.78, 0.02, "plain"),
        ("liner", "#15181c", 0.48, 0.08, "plain"),
        ("alloy", "#9ba1a7", 0.30, 0.68, "metal"),
        ("chrome", "#d5dbdf", 0.18, 0.80, "metal"),
        ("headlamp", "#ebf2f6", 0.10, 0.35, "plain"),
        ("taillamp", "#c4221e", 0.16, 0.12, "paint"),
        ("plate", "#214b8a", 0.34, 0.12, "paint"),
        ("seat", "#282e35", 0.68, 0.03, "plain"),
    ):
        p[name] = ir.mat("SI_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("SI_T_glass", "#20323c", kind="glass", rough=0.08, metal=0.08)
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


def _auto(scope, m, paint, *, kind="sedan"):
    """Grounded sedan, SUV, or minibus with open wheel arches & separate glass greenhouse."""
    if kind == "van":
        w, half, r_w, z_sill, z_belt, z_top = 0.88, 2.38, 0.33, 0.20, 1.02, 1.98
        axles, hood_y, rear_c, roof_r = (-1.38, 1.36), -1.85, 2.25, 2.12
    elif kind == "suv":
        w, half, r_w, z_sill, z_belt, z_top = 0.93, 2.36, 0.36, 0.21, 0.98, 1.72
        axles, hood_y, rear_c, roof_r = (-1.38, 1.35), -1.22, 2.04, 1.84
    else:
        w, half, r_w, z_sill, z_belt, z_top = 0.90, 2.32, 0.325, 0.16, 0.88, 1.46
        axles, hood_y, rear_c, roof_r = (-1.36, 1.33), -1.18, 1.56, 1.02

    cut = r_w + 0.06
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
            # Taper front & rear fender top shoulder smoothly down toward bumper so no square fin protrudes!
            f_taper = max(0.0, (hood_y - yy) / max(0.25, hood_y - (-half + 0.14))) if yy < hood_y else 0.0
            r_taper = max(0.0, (yy - rear_c) / max(0.25, (half - 0.12) - rear_c)) if yy > rear_c else 0.0
            z_top_skirt = max(z_arch + 0.03, z_belt - 0.04 - 0.22 * f_taper - 0.14 * r_taper)
            w_taper = w - 0.05 * (f_taper ** 1.5 + r_taper ** 1.5)
            verts.extend(((side * (w - 0.21), yy, z_arch), (side * (w_taper - 0.015), yy, z_arch + 0.01), (side * w_taper, yy, z_top_skirt)))
            if idx:
                k = (idx - 1) * 3
                f1, f2 = (k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)
                faces.extend((f1, f2) if side > 0 else (f1[::-1], f2[::-1]))
        scope.mesh(verts, faces, paint, smooth=True)

    _shell(
        scope,
        paint,
        (
            (z_sill + 0.04, w - 0.05, -half + 0.12, half - 0.10, 0.25),
            (z_belt - 0.14, w - 0.01, -half + 0.02, half - 0.02, 0.25),
            (z_belt + 0.05, w - 0.06, hood_y, half - 0.08, 0.21),
        ),
    )
    scope.box((0.0, 0.22, z_belt + 0.16), (2.0 * (w - 0.22), 1.55, 0.34), m["seat"])
    _shell(
        scope,
        m["glass"],
        (
            (z_belt + 0.04, w - 0.08, hood_y, rear_c, 0.17),
            (z_top - 0.055, w - 0.18, -0.45 if kind != "van" else -1.45, roof_r, 0.16),
        ),
    )
    _shell(
        scope,
        paint,
        (
            (z_top - 0.065, w - 0.17, -0.48 if kind != "van" else -1.48, roof_r + 0.03, 0.16),
            (z_top, w - 0.26, -0.34 if kind != "van" else -1.32, roof_r - 0.10, 0.12),
        ),
    )
    for side in (-1, 1):
        scope.beam((side * (w - 0.08), hood_y + 0.04, z_belt + 0.05), (side * (w - 0.175), -0.44 if kind != "van" else -1.44, z_top - 0.05), 0.08, 0.08, paint)
        scope.beam((side * (w - 0.08), 0.32, z_belt + 0.05), (side * (w - 0.175), 0.30, z_top - 0.05), 0.09, 0.07, m["liner"])
        scope.beam((side * (w - 0.08), rear_c - 0.06, z_belt + 0.05), (side * (w - 0.175), roof_r - 0.04, z_top - 0.05), 0.11, 0.10, paint)
        scope.box((side * (w - 0.24), -half + 0.06, z_belt - 0.16), (0.30, 0.11, 0.13), m["headlamp"])
        scope.box((side * (w - 0.24), half - 0.04, z_belt - 0.08), (0.34, 0.08, 0.14 if kind == "sedan" else 0.28), m["taillamp"])
    for end_s, yo in ((-1, -half + 0.015), (1, half + 0.005)):
        scope.box((0.0, yo, z_sill + 0.21), (0.42, 0.03, 0.13), m["plate"])


def build_traffic(ir, root):
    """Place multi-lane ring-road & underpass vehicles matching SYQ_01_facade."""
    m = _traffic_mats(ir)
    # SE-bound main ring road (ly in [6.6, 18.2], yaw = +pi/2 driving toward overpass!)
    _auto(root.child((2.2, 14.6, 0.0), pi * 0.5), m, m["black"], kind="sedan")
    _auto(root.child((20.5, 14.2, 0.0), pi * 0.5), m, m["maroon"], kind="suv")
    _auto(root.child((33.5, 10.6, 0.0), pi * 0.5), m, m["champagne"], kind="van")
    _auto(root.child((35.0, 14.4, 0.0), pi * 0.5), m, m["white"], kind="sedan")
    # Vehicles actively passing UNDERNEATH the Siyuanqiao overpass (lx = 56..72)
    _auto(root.child((58.5, 10.6, 0.0), pi * 0.5), m, m["white"], kind="suv")
    _auto(root.child((65.0, 14.4, 0.0), pi * 0.5), m, m["silver"], kind="sedan")

    # NW-bound main ring road (ly in [20.4, 31.8], yaw = -pi/2)
    _auto(root.child((-22.0, 24.5, 0.0), -pi * 0.5), m, m["white"], kind="sedan")
    _auto(root.child((14.0, 28.0, 0.0), -pi * 0.5), m, m["black"], kind="sedan")
    _auto(root.child((44.0, 24.5, 0.0), -pi * 0.5), m, m["white"], kind="suv")
    _auto(root.child((61.5, 28.0, 0.0), -pi * 0.5), m, m["silver"], kind="sedan")

    # NE auxiliary road in front of IKEA (ly in [33.6, 41.5], yaw = -pi/2)
    _auto(root.child((3.5, 36.8, 0.0), -pi * 0.5), m, m["white"], kind="van")
    _auto(root.child((12.5, 37.2, 0.0), -pi * 0.5), m, m["red"], kind="sedan")

    # Upper overpass bridge deck vehicle (Z = 9.55, lx = 64.0, driving NE +Y -> yaw = pi)
    _auto(root.child((62.2, 22.0, 9.55), pi), m, m["white"], kind="sedan")
