"""Pollarded winter trees, hedges, signboard, and foreground vehicles for BJ03 C06 wj-soho.

Local frame:
  origin = (1788.0, 9372.6, 0.0), rotation_deg = 22.37
  +Y = 337.63 deg NNW along boulevard; -Y = 157.63 deg SSE (WJ_01_axis)
  -X = 247.63 deg WSW into Wangjing SOHO three pebble towers
  Safe local bounds: lx in [-220.0, +115.0], ly in [-190.0, +180.0].
"""

from math import cos, pi, sin, tau
from random import Random


def _right_cantilever_sign(root, galv_mat, alum_back, dark_clamp, sign_blue, sign_white):
    """Right-foreground cantilever directional signboard seen from behind/obliquely in WJ_01_facade."""
    g = root.child((-12.95, 18.2, 0.15))
    g.box((0.0, 0.0, 0.04), (0.54, 0.54, 0.08), galv_mat)
    g.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 7.15), 0.175, galv_mat, 14, r2=0.145)
    z_lo, z_hi = 5.25, 6.55
    for za in (z_lo, z_hi):
        g.cylinder((0.0, 0.0, za), (5.65, 0.0, za), 0.085, galv_mat, 10)
    bw, bh, zc = 3.75, 2.15, 5.90
    g.box((3.65, 0.12, zc), (bw, 0.026, bh), alum_back)
    g.box((3.65, 0.145, zc), (bw - 0.08, 0.018, bh - 0.08), sign_blue)
    for xr in (2.05, 2.85, 3.65, 4.45, 5.25):
        g.box((xr, 0.075, zc), (0.07, 0.08, bh + 0.05), galv_mat)
        for za in (z_lo, z_hi):
            g.box((xr, 0.04, za), (0.13, 0.14, 0.15), dark_clamp)
    g.text_3d("阜通东大街", (3.65, 0.165, zc + 0.48), 0.32, sign_white, local_yaw=pi, max_width=2.6, depth=0.02)


def _pollarded_winter_tree(scope, rng, bark, twig, soil, kerb, *, tall_leader=False, scale=1.0):
    """Distinctive Beijing pruned/pollarded winter ash/sophora tree seen in WJ_01_facade & WJ_detail_01."""
    scope.box((0.0, 0.0, 0.012), (1.14, 1.14, 0.024), soil)
    for s in (-1.0, 1.0):
        scope.box((s * 0.60, 0.0, 0.03), (0.08, 1.22, 0.06), kerb)
        scope.box((0.0, s * 0.60, 0.03), (1.08, 0.08, 0.06), kerb)

    sc = scale * rng.uniform(0.92, 1.08)
    az = rng.random() * tau
    p1 = (0.05 * cos(az), 0.05 * sin(az), 2.35 * sc)
    scope.cylinder((0.0, 0.0, 0.02), p1, 0.18 * sc, bark, 9, r2=0.14 * sc)
    if tall_leader:
        # Taller unpruned central leader tree (center of WJ_01_facade & WJ_detail_01!)
        h = 11.8 * sc
        scope.cylinder(p1, (0.08, -0.06, h * 0.78), 0.135 * sc, bark, 8, r2=0.058 * sc)
        scope.cylinder((0.08, -0.06, h * 0.78), (0.10, -0.08, h), 0.058 * sc, twig, 6, r2=0.014 * sc)
        for i in range(14):
            t = (i + 0.4) / 14.0
            zb = h * (0.24 + 0.66 * t)
            a = i * 2.39 + rng.uniform(-0.25, 0.25)
            reach = (2.45 - 1.15 * t) * sc * rng.uniform(0.85, 1.15)
            j1 = (reach * cos(a), reach * sin(a), zb + rng.uniform(1.1, 1.9) * sc)
            scope.cylinder((0.06 * t, -0.05 * t, zb), j1, 0.045 * (1.1 - 0.5 * t) * sc, bark if t < 0.4 else twig, 6, r2=0.015 * sc)
            for s in (-1, 1):
                a2 = a + s * 0.48
                r2 = reach * 0.55
                scope.cylinder(j1, (j1[0] + r2 * cos(a2), j1[1] + r2 * sin(a2), j1[2] + 0.85 * sc), 0.014 * sc, twig, 4, r2=0.005 * sc)
        return

    # Pollarded 3-limb crown at Z ~ 2.4..3.8 m sprouting dense upright winter whips to Z ~ 6.2 m!
    for i in range(4):
        a = az + i * tau / 4.0 + rng.uniform(-0.28, 0.28)
        stub = (0.52 * sc * cos(a), 0.52 * sc * sin(a), rng.uniform(3.25, 3.75) * sc)
        scope.cylinder(p1, stub, 0.105 * sc, bark, 7, r2=0.075 * sc)
        for w_idx in range(6):
            wa = a + rng.uniform(-0.75, 0.75)
            wr = rng.uniform(0.35, 1.05) * sc
            wh = rng.uniform(1.95, 2.95) * sc
            tip = (stub[0] + wr * cos(wa), stub[1] + wr * sin(wa), stub[2] + wh)
            scope.cylinder(stub, tip, 0.022 * sc, twig, 5, r2=0.006 * sc)


def _dense_cypress(scope, rng, bark, pine_mats, scale=1.0):
    """Soft, dense overlapping rounded winter thuja/cypress bush on far right of WJ_01_facade."""
    h = 4.95 * scale
    scope.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, h * 0.68), 0.14 * scale, bark, 7, r2=0.045 * scale)
    for k in range(44):
        t = k / 44.0
        zc = h * (0.12 + 0.82 * t) + rng.uniform(-0.08, 0.08)
        rad = (1.42 - 1.02 * (t ** 1.18)) * scale * rng.uniform(0.75, 1.06)
        az = k * 2.399 + rng.uniform(-0.22, 0.22)
        cx, cy = rad * 0.58 * cos(az), rad * 0.58 * sin(az)
        bw = rng.uniform(0.68, 1.06) * scale * (1.08 - 0.42 * t)
        bh = rng.uniform(0.52, 0.82) * scale * (1.05 - 0.30 * t)
        scope.box(
            (cx, cy, zc),
            (bw, bw * rng.uniform(0.85, 1.15), bh),
            pine_mats[k % len(pine_mats)],
            local_yaw=az + rng.uniform(-0.4, 0.4),
        )


def _boulevard_lamp(root, pole_mat, lamp_mat, x, y, yaw=0.0):
    p = root.child((x, y, 0.15), yaw)
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 11.2), 0.135, pole_mat, 10, r2=0.072)
    for s in (-1.0, 1.0):
        p.beam((0.0, 0.0, 10.8), (s * 2.15, 0.0, 11.75), 0.065, 0.065, pole_mat)
        p.box((s * 2.32, 0.0, 11.76), (0.54, 0.24, 0.10), pole_mat)
        p.box((s * 2.32, 0.0, 11.70), (0.44, 0.18, 0.024), lamp_mat)


def _shared_bike(scope, frame_mat, rubber, metal):
    for yw in (-0.46, 0.46):
        for i in range(12):
            a0, a1 = i * tau / 12.0, (i + 1) * tau / 12.0
            r = 0.27
            scope.cylinder((0.0, yw + r * cos(a0), r + r * sin(a0)), (0.0, yw + r * cos(a1), r + r * sin(a1)), 0.022, rubber, 5)
    scope.beam((0.0, -0.46, 0.27), (0.0, -0.30, 0.84), 0.028, 0.028, frame_mat)
    scope.beam((0.0, -0.32, 0.72), (0.0, 0.08, 0.35), 0.032, 0.032, frame_mat)
    scope.beam((0.0, 0.08, 0.35), (0.0, 0.46, 0.27), 0.028, 0.028, frame_mat)
    scope.box((0.0, 0.16, 0.76), (0.14, 0.22, 0.05), rubber)


def build_env(ir, root):
    """Build Wangjing SOHO frontage hedge, pollarded winter trees, cantilever sign, and CBD streetlamps."""
    rng = Random(91006)
    galv = ir.mat("WS_E_Galv", "#bcc2c7", kind="metal", rough=0.32, metal=0.72)
    alum_back = ir.mat("WS_E_AlumBack", "#d6dade", kind="metal", rough=0.36, metal=0.52)
    dark_clamp = ir.mat("WS_E_DarkSteel", "#2c3137", kind="metal", rough=0.45, metal=0.50)
    sign_blue = ir.mat("WS_E_SignBlue", "#1b55a4", kind="paint", rough=0.32)
    sign_white = ir.mat("WS_E_SignWhite", "#f2f3ef", kind="paint", rough=0.34)
    lamp_emit = ir.mat("WS_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    bark = ir.mat("WS_E_Bark", "#554c42", rough=0.89)
    twig = ir.mat("WS_E_Twig", "#494138", rough=0.85)
    soil = ir.mat("WS_E_Soil", "#433b31", rough=0.94)
    kerb = ir.mat("WS_E_Kerb", "#8e8c86", rough=0.78)
    hedges = [
        ir.mat("WS_E_Hedge0", "#3a492c", kind="leaf", rough=0.78),
        ir.mat("WS_E_Hedge1", "#4b5836", kind="leaf", rough=0.76),
    ]
    pines = [
        ir.mat("WS_E_Pine0", "#2d4229", kind="leaf", rough=0.76),
        ir.mat("WS_E_Pine1", "#3a5232", kind="leaf", rough=0.74),
    ]
    bike_cyan = ir.mat("WS_E_BikeCyan", "#2892b8", kind="paint", rough=0.30)
    rubber = ir.mat("WS_E_Rubber", "#202224", rough=0.78)

    # 1. Right-foreground cantilever signboard + dense winter cypress (WJ_01_facade right edge!)
    _right_cantilever_sign(root, galv, alum_back, dark_clamp, sign_blue, sign_white)
    _dense_cypress(root.child((-14.6, 22.8, 0.15)), Random(91015), bark, pines, scale=1.05)

    # 2. Continuous organic trimmed boxwood hedge along west separator (-13.9, ly = -24..+56)
    for k in range(96):
        yk = -24.0 + k * 0.84 + rng.uniform(-0.10, 0.10)
        h = rng.uniform(0.74, 0.92)
        w = rng.uniform(0.86, 1.08)
        root.box((-13.85 + rng.uniform(-0.06, 0.06), yk, 0.15 + 0.48 * h), (w, rng.uniform(0.88, 1.16), h), hedges[k % 2], local_yaw=rng.uniform(-0.22, 0.22))

    # 3. Pollarded winter street trees + central tall leader tree matching WJ_01_facade & WJ_detail_01!
    west_trees = (
        (-14.2, -14.0, False, 0.98),
        (-14.2, -5.5, False, 1.02),
        (-14.2, 2.2, False, 1.04),
        (-14.2, 7.6, False, 1.00),
        (-14.2, 12.6, True, 1.04),  # Tall central unpruned winter tree in front of Tower 2!
        (-14.2, 17.2, False, 0.96),
        (-14.2, 27.5, False, 1.00),
        (-14.2, 38.0, True, 0.98),
        (-14.2, 52.0, False, 1.02),
        (-14.2, 68.0, False, 1.00),
    )
    for idx, (tx, ty, is_tall, sc) in enumerate(west_trees):
        _pollarded_winter_tree(root.child((tx, ty, 0.15)), Random(91030 + idx), bark, twig, soil, kerb, tall_leader=is_tall, scale=sc)
    # Dense bare winter sapling grove on far-left plaza margin (WJ_01_facade left edge!) + far-right background grove
    for idx, (gx, gy, gsc) in enumerate(
        (
            (-18.8, -22.5, 0.86), (-23.5, -18.0, 0.94), (-19.2, -13.5, 0.88), (-26.0, -11.0, 1.02),
            (-21.0, -7.8, 0.85), (-31.5, -16.0, 1.06), (-36.0, -8.5, 1.08), (-28.0, -3.5, 0.92),
            (-42.0, -20.0, 1.10), (-18.5, 76.0, 0.96), (-24.0, 88.0, 1.04), (-20.0, 102.0, 0.98),
            (-28.0, 116.0, 1.06),
        )
    ):
        _pollarded_winter_tree(root.child((gx, gy, 0.16)), Random(91070 + idx), bark, twig, soil, kerb, tall_leader=True, scale=gsc)
    # East-side boulevard winter trees
    for idx, ty in enumerate(range(-135, 145, 16)):
        _pollarded_winter_tree(root.child((16.8, float(ty), 0.15)), Random(91100 + idx), bark, twig, soil, kerb, tall_leader=(idx % 2 == 0), scale=0.96)

    # 4. Shared cyan/white bikes behind the west hedge (visible bottom-left of WJ_01_facade!) + boulevard lamps
    for idx, by in enumerate((-0.8, 0.4, 1.6)):
        _shared_bike(root.child((-12.95, by, 0.15), 0.18 * idx), bike_cyan, rubber, galv)
    for yl in (-125.0, -75.0, -28.0, 46.0, 96.0, 142.0):
        _boulevard_lamp(root, galv, lamp_emit, -13.8, yl)
        _boulevard_lamp(root, galv, lamp_emit, 16.4, yl)


# ---------------------------------------------------------------------------
# Foreground Luxury Vehicles (Tesla Model Y, Alphard MPV, White BMW) + Boulevard Fleet
# ---------------------------------------------------------------------------

def _car_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("obsidian", "#171a1f", 0.17, 0.42, "paint"),
        ("white", "#f0efe9", 0.21, 0.14, "paint"),
        ("silver", "#c5c9cd", 0.25, 0.50, "paint"),
        ("bus_red", "#982628", 0.27, 0.20, "paint"),
        ("rubber", "#1e2022", 0.78, 0.02, "plain"),
        ("liner", "#14171b", 0.46, 0.08, "plain"),
        ("alloy", "#a4aab0", 0.26, 0.74, "metal"),
        ("chrome", "#dce1e5", 0.14, 0.86, "metal"),
        ("headlamp", "#eef4f8", 0.09, 0.35, "plain"),
        ("taillamp", "#c4221e", 0.16, 0.12, "paint"),
        ("plate", "#214b8a", 0.34, 0.12, "paint"),
        ("plate_ev", "#39a854", 0.32, 0.12, "paint"),
        ("seat", "#282e35", 0.68, 0.03, "plain"),
    ):
        p[name] = ir.mat("WS_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("WS_T_glass", "#1d2e38", kind="glass", rough=0.07, metal=0.09)
    return p


def _shell(scope, mat, rows, corners=6):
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


def _wheel(scope, m, x_out, y_axle, radius, width=0.22, side=1):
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
    scope.cylinder(pt(0.0, 0.0, width * 0.85), pt(0.0, 0.0, 0.018), radius * 0.60, m["alloy"], 16)
    scope.cylinder(pt(0.0, 0.0, 0.022), pt(0.0, 0.0, 0.004), radius * 0.22, m["chrome"], 12)
    for sp in range(5):
        sa = sp * tau / 5.0 + 0.25 * y_axle
        scope.beam(pt(sa, radius * 0.18, 0.014), pt(sa, radius * 0.56, 0.018), 0.038, 0.020, m["alloy"])


def _vehicle(scope, m, paint, *, kind="sedan", ev=False):
    """Grounded fastback crossover (Model Y), luxury chrome-grille MPV (Alphard), or executive sedan (BMW)."""
    if kind == "alphard":
        w, half, r_w, z_sill, z_belt, z_top = 0.93, 2.46, 0.35, 0.18, 1.06, 1.90
        axles, hood_y, rear_c, roof_r = (-1.48, 1.46), -1.62, 2.34, 2.22
    elif kind == "fastback":
        w, half, r_w, z_sill, z_belt, z_top = 0.94, 2.36, 0.36, 0.19, 0.96, 1.62
        axles, hood_y, rear_c, roof_r = (-1.42, 1.38), -1.24, 1.98, 1.32
    else:
        w, half, r_w, z_sill, z_belt, z_top = 0.91, 2.42, 0.335, 0.16, 0.89, 1.46
        axles, hood_y, rear_c, roof_r = (-1.44, 1.40), -1.24, 1.64, 1.06

    cut = r_w + 0.06
    # Keep internal dark chassis liner recessed below sloped hood & behind hood_y + 0.18 so zero dark rectangle pokes through white hoods!
    scope.box((0.0, 0.0, 0.5 * (z_sill + z_belt - 0.26)), (2.0 * (w - 0.23), 2.0 * half - 0.34, max(0.18, z_belt - 0.26 - z_sill)), m["liner"])
    scope.box((0.0, 0.5 * (hood_y + 0.18 + rear_c - 0.12), 0.5 * (z_sill + z_belt - 0.04)), (2.0 * (w - 0.23), max(0.6, (rear_c - 0.12) - (hood_y + 0.18)), z_belt - 0.04 - z_sill), m["liner"])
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
            f_taper = max(0.0, (hood_y - yy) / max(0.25, hood_y - (-half + 0.14))) if yy < hood_y else 0.0
            r_taper = max(0.0, (yy - rear_c) / max(0.25, (half - 0.12) - rear_c)) if yy > rear_c else 0.0
            z_sk = max(z_arch + 0.03, z_belt - 0.04 - 0.24 * f_taper - 0.14 * r_taper)
            w_tp = w - 0.05 * (f_taper ** 1.5 + r_taper ** 1.5)
            verts.extend(((side * (w - 0.21), yy, z_arch), (side * (w_tp - 0.015), yy, z_arch + 0.01), (side * w_tp, yy, z_sk)))
            if idx:
                k = (idx - 1) * 3
                f1, f2 = (k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2)
                faces.extend((f1, f2) if side > 0 else (f1[::-1], f2[::-1]))
        scope.mesh(verts, faces, paint, smooth=True)

    _shell(
        scope,
        paint,
        (
            (z_sill + 0.03, w - 0.08, -half + 0.18, half - 0.12, 0.28),
            (z_belt - 0.22, w - 0.02, -half + 0.03, half - 0.03, 0.30),
            (z_belt - 0.04, w - 0.03, -half + 0.22 if kind != "alphard" else -half + 0.08, half - 0.05, 0.28),
            (z_belt + 0.05, w - 0.06, hood_y, half - 0.06, 0.22),
        ),
    )
    scope.box((0.0, 0.22, z_belt + 0.16), (2.0 * (w - 0.22), 1.65, 0.36), m["seat"])
    _shell(
        scope,
        m["glass"],
        (
            (z_belt + 0.04, w - 0.08, hood_y, rear_c, 0.17),
            (z_top - 0.055, w - 0.17, -0.45 if kind != "alphard" else -1.10, roof_r, 0.16),
        ),
    )
    _shell(
        scope,
        paint,
        (
            (z_top - 0.065, w - 0.16, -0.48 if kind != "alphard" else -1.14, roof_r + 0.03, 0.16),
            (z_top, w - 0.25, -0.32 if kind != "alphard" else -0.98, roof_r - 0.10, 0.12),
        ),
    )
    for side in (-1, 1):
        scope.beam((side * (w - 0.08), hood_y + 0.04, z_belt + 0.05), (side * (w - 0.17), -0.44 if kind != "alphard" else -1.08, z_top - 0.05), 0.08, 0.08, paint)
        scope.beam((side * (w - 0.08), 0.32, z_belt + 0.05), (side * (w - 0.17), 0.30, z_top - 0.05), 0.09, 0.07, m["liner"])
        scope.beam((side * (w - 0.08), rear_c - 0.06, z_belt + 0.05), (side * (w - 0.17), roof_r - 0.04, z_top - 0.05), 0.11, 0.10, paint)
        scope.beam((side * 0.42, -half + 0.06, z_belt - 0.20), (side * (w - 0.08), -half + 0.24, z_belt - 0.12), 0.09, 0.12, m["headlamp"])
        scope.box((side * (w - 0.24), half - 0.04, z_belt - 0.08), (0.34, 0.08, 0.14 if kind == "sedan" else 0.26), m["taillamp"])

    if kind == "alphard":
        # Signature tall chrome diamond shield grille of the black Alphard MPV in WJ_01_facade!
        scope.box((0.0, -half + 0.035, 0.56), (1.02, 0.06, 0.48), m["liner"])
        for row in range(5):
            zr = 0.38 + row * 0.09
            bw = 0.72 + row * 0.06
            scope.box((0.0, -half + 0.005, zr), (bw, 0.025, 0.032), m["chrome"])
    elif kind == "sedan":
        # Twin kidney chrome grille for white BMW sedan
        for side in (-1, 1):
            scope.box((side * 0.22, -half + 0.02, z_belt - 0.22), (0.34, 0.05, 0.18), m["chrome"])
            scope.box((side * 0.22, -half + 0.008, z_belt - 0.22), (0.28, 0.03, 0.13), m["liner"])

    pl = m["plate_ev" if ev else "plate"]
    for end_s, yo in ((-1, -half + 0.010), (1, half + 0.005)):
        scope.box((0.0, yo, z_sill + 0.19), (0.42, 0.03, 0.13), pl)


def build_traffic(ir, root):
    """Place foreground luxury cars matching WJ_01_facade without blocking Wangjing SOHO's podium or towers."""
    m = _car_palette(ir)
    # 1. Foreground trio in WJ_01_facade (kept low Z<=1.9m so 100% below Wangjing SOHO's towers & pavilion!):
    # Left-foreground black Tesla Model Y fastback turning SSE (-Y, yaw ~ -0.35 so profile faces camera)
    _vehicle(root.child((-8.4, 2.2, 0.0), -0.38), m, m["obsidian"], kind="fastback", ev=True)
    # Center-foreground black Toyota Alphard luxury MPV with chrome shield grille facing SSE-East
    _vehicle(root.child((-6.7, 7.8, 0.0), 0.28), m, m["obsidian"], kind="alphard")
    # Right-foreground white BMW executive sedan in west service lane
    _vehicle(root.child((-10.1, 17.2, 0.0), 0.12), m, m["white"], kind="sedan")
    _vehicle(root.child((-10.2, 22.8, 0.0), 0.04), m, m["obsidian"], kind="sedan")
    # White sedans parked behind hedge in SOHO dropoff bay (peeking above hedge in WJ_01_facade!)
    _vehicle(root.child((-18.2, 16.5, 0.16), 0.0), m, m["silver"], kind="sedan")
    _vehicle(root.child((-18.5, 25.0, 0.16), 0.0), m, m["white"], kind="sedan")

    # 2. Boulevard background traffic along Y
    _vehicle(root.child((-4.8, -28.0, 0.0), 0.0), m, m["bus_red"], kind="alphard")
    _vehicle(root.child((5.4, -18.0, 0.0), pi), m, m["white"], kind="fastback", ev=True)
    _vehicle(root.child((8.8, 36.0, 0.0), pi), m, m["silver"], kind="sedan")
