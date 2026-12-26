"""Flagpoles, industrial valve hydrants, trees, and park vehicles for BJ03 C02 art751.

Local frame:
  origin = (3145.0, 8278.0, 0.0), rotation_deg = 0.0 (+X East, +Y North, +Z Up)
  Safe local bounds: lx in [-132.0, +235.0], ly in [-115.0, +115.0].
"""

from math import cos, pi, sin, tau
from random import Random


def _flagpoles(root, steel_bright, steel_dark, rope_mat):
    """Three tall brushed stainless-steel flagpoles along the south curb in ART_01_facade."""
    for idx, lx in enumerate((4.28, 5.77, 7.34)):
        p = root.child((lx, -3.95, 0.16))
        p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.045), 0.145, steel_dark, 16)
        p.cylinder((0.0, 0.0, 0.045), (0.0, 0.0, 0.16), 0.105, steel_bright, 16, r2=0.082)
        p.cylinder((0.0, 0.0, 0.16), (0.0, 0.0, 5.20), 0.078, steel_bright, 16, r2=0.060)
        p.cylinder((0.0, 0.0, 5.20), (0.0, 0.0, 11.85), 0.060, steel_bright, 14, r2=0.038)
        # Joint collar ring, tie-off cleat & external halyard cable
        p.cylinder((0.0, 0.0, 2.18), (0.0, 0.0, 2.26), 0.074, steel_dark, 14)
        p.box((0.0, 0.078, 1.38), (0.028, 0.045, 0.18), steel_dark)
        p.cylinder((0.018, 0.078, 1.38), (0.012, 0.048, 11.60), 0.0045, rope_mat, 5)


def _valve_hydrant(root, cast_iron, rust_iron, x, y, z0=0.16):
    """Dark cast-iron industrial steam/water gate-valve hydrant with horizontal handwheel."""
    v = root.child((x, y, z0))
    v.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.06), 0.23, cast_iron, 16)
    v.cylinder((0.0, 0.0, 0.06), (0.0, 0.0, 0.38), 0.135, cast_iron, 14, r2=0.115)
    # Flanged horizontal side outlets
    v.cylinder((-0.21, 0.0, 0.24), (0.21, 0.0, 0.24), 0.085, cast_iron, 12)
    for sx in (-0.21, 0.21):
        v.cylinder((sx, 0.0, 0.24), (sx + (0.03 if sx > 0 else -0.03), 0.0, 0.24), 0.125, rust_iron, 12)
    # Bonnet & top spoked handwheel
    v.cylinder((0.0, 0.0, 0.38), (0.0, 0.0, 0.44), 0.16, rust_iron, 14)
    v.cylinder((0.0, 0.0, 0.44), (0.0, 0.0, 0.64), 0.032, cast_iron, 10)
    n_seg = 16
    r_wheel = 0.19
    for i in range(n_seg):
        a0 = i * tau / n_seg
        a1 = (i + 1) * tau / n_seg
        v.cylinder(
            (r_wheel * cos(a0), r_wheel * sin(a0), 0.63),
            (r_wheel * cos(a1), r_wheel * sin(a1), 0.63),
            0.018,
            cast_iron,
            6,
        )
    for sp in range(4):
        sa = sp * pi * 0.5
        v.cylinder((-r_wheel * cos(sa), -r_wheel * sin(sa), 0.63), (r_wheel * cos(sa), r_wheel * sin(sa), 0.63), 0.014, cast_iron, 6)


def _floodlight_mast(root, dark_steel, lamp_mat, x, y, z0=0.16):
    """Tall twin-head industrial yard floodlight pole seen above the 2F glass atrium."""
    m = root.child((x, y, z0))
    m.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.8), 0.13, dark_steel, 12, r2=0.105)
    m.cylinder((0.0, 0.0, 0.8), (0.0, 0.0, 14.6), 0.102, dark_steel, 10, r2=0.058)
    m.beam((0.0, -0.58, 14.55), (0.0, 0.58, 14.55), 0.08, 0.08, dark_steel)
    for sy in (-0.42, 0.42):
        m.box((-0.08, sy, 14.74), (0.24, 0.36, 0.28), dark_steel, local_yaw=0.18)
        m.box((-0.20, sy, 14.72), (0.03, 0.30, 0.22), lamp_mat, local_yaw=0.18)


def _park_lamp(root, dark_steel, lamp_mat, x, y, side=1.0, z0=0.15):
    p = root.child((x, y, z0))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.8), 0.075, dark_steel, 10, r2=0.048)
    p.beam((0.0, 0.0, 5.65), (0.0, side * 0.95, 5.95), 0.05, 0.05, dark_steel)
    p.box((0.0, side * 1.05, 5.94), (0.24, 0.42, 0.08), dark_steel)
    p.box((0.0, side * 1.05, 5.89), (0.18, 0.34, 0.02), lamp_mat)


def _propped_sapling(scope, rng, bark, twig, stake_wood, leaf_mats, *, winter=True):
    """Young street tree with 3 diagonal wooden support stakes (referencing ART_02_closeup)."""
    sc = rng.uniform(0.92, 1.12)
    scope.cylinder((0.0, 0.0, 0.0), (0.02, -0.02, 2.35 * sc), 0.078 * sc, bark, 9, r2=0.055 * sc)
    # Collar tie band + 3 diagonal wooden stakes planted into verge
    scope.cylinder((0.01, -0.01, 1.38 * sc), (0.01, -0.01, 1.48 * sc), 0.074 * sc, stake_wood, 9)
    for k in range(3):
        ang = k * tau / 3.0 + 0.35
        foot = (0.72 * sc * cos(ang), 0.72 * sc * sin(ang), 0.0)
        tie = (0.06 * cos(ang), 0.06 * sin(ang), 1.44 * sc)
        scope.cylinder(foot, tie, 0.028 * sc, stake_wood, 6, r2=0.024 * sc)

    top = (0.02, -0.02, 2.35 * sc)
    for i in range(5):
        ang = i * tau / 5.0 + rng.uniform(-0.25, 0.25)
        elev = rng.uniform(0.55, 0.92)
        ln = rng.uniform(1.25, 1.95) * sc
        j1 = (top[0] + ln * cos(ang) * cos(elev), top[1] + ln * sin(ang) * cos(elev), top[2] + ln * sin(elev))
        scope.cylinder(top, j1, 0.045 * sc, bark, 7, r2=0.024 * sc)
        for s in (-1, 1):
            a2 = ang + s * rng.uniform(0.36, 0.72)
            e2 = rng.uniform(0.22, 0.74)
            l2 = rng.uniform(0.85, 1.45) * sc
            j2 = (j1[0] + l2 * cos(a2) * cos(e2), j1[1] + l2 * sin(a2) * cos(e2), j1[2] + l2 * sin(e2))
            scope.cylinder(j1, j2, 0.022 * sc, twig, 5, r2=0.008 * sc)
            if not winter and leaf_mats:
                for lf in range(3):
                    t = 0.45 + 0.25 * lf
                    px = j1[0] + (j2[0] - j1[0]) * t + rng.uniform(-0.14, 0.14)
                    py = j1[1] + (j2[1] - j1[1]) * t + rng.uniform(-0.14, 0.14)
                    pz = j1[2] + (j2[2] - j1[2]) * t + rng.uniform(-0.10, 0.12)
                    scope.box((px, py, pz), (0.34, 0.28, 0.20), leaf_mats[(i + lf) % len(leaf_mats)], local_yaw=a2)


def _conifer(scope, rng, bark, pine_mats):
    """Organic multi-branch dark winter cypress/juniper rising behind industrial brick walls."""
    h = rng.uniform(6.4, 8.5)
    scope.cylinder((0.0, 0.0, 0.0), (0.04, -0.03, h * 0.62), 0.16, bark, 8, r2=0.075)
    scope.cylinder((0.04, -0.03, h * 0.62), (0.02, 0.02, h * 0.92), 0.075, bark, 6, r2=0.025)
    verts, faces, mats = [], [], []
    n_whorls = 18
    for k in range(n_whorls):
        t = k / n_whorls
        zc = h * (0.22 + 0.75 * t)
        rad = (1.36 - 0.96 * t) * rng.uniform(0.84, 1.15)
        n_sprays = 6 if t < 0.65 else 4
        base_az = rng.random() * tau
        for j in range(n_sprays):
            az = base_az + j * tau / n_sprays + rng.uniform(-0.28, 0.28)
            r_mid = rad * rng.uniform(0.55, 0.95)
            cx = r_mid * cos(az)
            cy = r_mid * sin(az)
            cz = zc + rng.uniform(-0.18, 0.22)
            scope.cylinder((0.0, 0.0, zc - 0.12), (cx * 0.82, cy * 0.82, cz), 0.035 * (1.1 - 0.5 * t), bark, 5, r2=0.012)
            # Irregular folded 3D foliage tuft cluster (no smooth cones!)
            span = rng.uniform(0.42, 0.72) * (1.12 - 0.48 * t)
            ux, uy = cos(az), sin(az)
            wx, wy = -uy, ux
            v0 = len(verts)
            verts.extend(
                (
                    (cx - 0.35 * span * ux, cy - 0.35 * span * uy, cz - 0.18 * span),
                    (cx + 0.30 * span * ux + 0.55 * span * wx, cy + 0.30 * span * uy + 0.55 * span * wy, cz + 0.06 * span),
                    (cx + 0.85 * span * ux, cy + 0.85 * span * uy, cz + rng.uniform(-0.10, 0.24) * span),
                    (cx + 0.28 * span * ux - 0.55 * span * wx, cy + 0.28 * span * uy - 0.55 * span * wy, cz + 0.05 * span),
                    (cx + 0.15 * span * ux, cy + 0.15 * span * uy, cz + 0.42 * span),
                )
            )
            faces.extend(((v0, v0 + 1, v0 + 2), (v0, v0 + 2, v0 + 3), (v0 + 1, v0 + 4, v0 + 2), (v0 + 2, v0 + 4, v0 + 3)))
            m_pick = pine_mats[(k + j) % len(pine_mats)]
            mats.extend((m_pick, m_pick, pine_mats[(k + j + 1) % len(pine_mats)], m_pick))
    scope.mesh(verts, faces, mats, smooth=False)


def _winter_deciduous(scope, rng, bark, twig, scale=1.0):
    """Tall bare winter deciduous tree framing the distant 751 street vista."""
    p0 = (0.0, 0.0, 0.0)
    p1 = (rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), 3.1 * scale)
    scope.cylinder(p0, p1, 0.22 * scale, bark, 9, r2=0.14 * scale)
    for i in range(6):
        a = i * tau / 6.0 + rng.uniform(-0.26, 0.26)
        el = rng.uniform(0.55, 0.95)
        l1 = rng.uniform(2.1, 3.2) * scale
        j1 = (p1[0] + l1 * cos(a) * cos(el), p1[1] + l1 * sin(a) * cos(el), p1[2] + l1 * sin(el))
        scope.cylinder(p1, j1, 0.10 * scale, bark, 7, r2=0.052 * scale)
        for s in (-1, 1):
            a2 = a + s * rng.uniform(0.35, 0.75)
            e2 = rng.uniform(0.25, 0.78)
            l2 = rng.uniform(1.4, 2.3) * scale
            j2 = (j1[0] + l2 * cos(a2) * cos(e2), j1[1] + l2 * sin(a2) * cos(e2), j1[2] + l2 * sin(e2))
            scope.cylinder(j1, j2, 0.048 * scale, twig, 5, r2=0.014 * scale)


def build_env(ir, root):
    """Build 751 D·Park stainless flagpoles, cast-iron valve hydrant, lighting, and trees."""
    steel_bright = ir.mat("A751_E_Stainless", "#d2d7db", kind="metal", rough=0.19, metal=0.88)
    steel_dark = ir.mat("A751_E_DarkIron", "#2b3035", kind="metal", rough=0.46, metal=0.62)
    cast_iron = ir.mat("A751_E_CastValve", "#26282a", kind="metal", rough=0.54, metal=0.52)
    rust_iron = ir.mat("A751_E_RustIron", "#6d422d", kind="metal", rough=0.66, metal=0.36)
    rope_mat = ir.mat("A751_E_Halyard", "#c8c5bc", rough=0.72)
    lamp_emit = ir.mat("A751_E_Lamp", "#f7eed6", rough=0.25, emit=0.72)
    bark = ir.mat("A751_E_Bark", "#564c41", rough=0.90)
    twig = ir.mat("A751_E_Twig", "#473f36", rough=0.86)
    stake_wood = ir.mat("A751_E_Stake", "#7f6344", rough=0.80)
    verge_grass = ir.mat("A751_E_Verge", "#465634", kind="leaf", rough=0.85)
    soil = ir.mat("A751_E_Soil", "#443b30", rough=0.94)
    kerb = ir.mat("A751_E_Kerb", "#898780", rough=0.78)
    pines = [
        ir.mat("A751_E_Pine0", "#283c28", kind="leaf", rough=0.76),
        ir.mat("A751_E_Pine1", "#334b30", kind="leaf", rough=0.74),
    ]
    hedge_leaves = [
        ir.mat("A751_E_Leaf0", "#3a532c", kind="leaf", rough=0.74),
        ir.mat("A751_E_Leaf1", "#4b6636", kind="leaf", rough=0.72),
    ]

    # 1. Three tall stainless-steel flagpoles & corner cast-iron valve wheel hydrant on south plaza curb
    _flagpoles(root, steel_bright, steel_dark, rope_mat)
    _valve_hydrant(root, cast_iron, rust_iron, 9.30, -3.88, z0=0.16)
    _valve_hydrant(root, cast_iron, rust_iron, 63.5, 4.55, z0=0.15)

    # 2. Tall yard floodlight mast above 2F glass atrium & park streetlamps
    _floodlight_mast(root, steel_dark, lamp_emit, 36.8, -11.4, z0=0.16)
    for lx_l in (52.0, 82.0, 112.0):
        _park_lamp(root, steel_dark, lamp_emit, lx_l, -4.15, side=1.0, z0=0.16)

    # 3. East pipe-rack planted verge + 3-stake wooden-propped saplings (referencing ART_02_closeup)
    root.box((62.0, 5.05, 0.16), (48.0, 2.15, 0.04), kerb)
    root.box((62.0, 5.05, 0.185), (47.6, 1.85, 0.03), verge_grass)
    for idx, lx_t in enumerate((41.5, 55.2, 68.8, 81.5)):
        root.box((lx_t, 4.82, 0.205), (0.95, 0.95, 0.02), soil)
        _propped_sapling(
            root.child((lx_t, 4.82, 0.20)),
            Random(75110 + idx),
            bark,
            twig,
            stake_wood,
            hedge_leaves,
            winter=(idx % 2 == 0),
        )

    # 4. Dark conifers rising above north gatehouse/pipe corridor & bare winter trees at east end
    for idx, (cx, cy) in enumerate(((33.2, 7.6), (36.4, 8.1), (61.5, 8.0), (96.0, 7.8))):
        _conifer(root.child((cx, cy, 0.15)), Random(75130 + idx), bark, pines)
    for idx, (wx, wy, sc) in enumerate(((98.0, -5.8, 1.16), (116.0, 5.2, 1.25), (119.5, -6.5, 1.18), (-18.0, -6.0, 1.10))):
        _winter_deciduous(root.child((wx, wy, 0.15)), Random(75150 + idx), bark, twig, scale=sc)


# ---------------------------------------------------------------------------
# Vehicles & Pedestrians (local vehicle frame: nose faces -Y at yaw=0.0)
# ---------------------------------------------------------------------------

def _traffic_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("silver", "#c9ccd0", 0.25, 0.48, "paint"),
        ("yellow", "#e2b024", 0.30, 0.14, "paint"),
        ("yellow_dark", "#b88918", 0.38, 0.16, "paint"),
        ("navy", "#213654", 0.24, 0.36, "paint"),
        ("white", "#eae9e3", 0.27, 0.14, "paint"),
        ("rubber", "#1e2022", 0.78, 0.02, "plain"),
        ("liner", "#16191d", 0.48, 0.08, "plain"),
        ("alloy", "#9aa0a6", 0.30, 0.68, "metal"),
        ("chrome", "#d4dade", 0.18, 0.80, "metal"),
        ("headlamp", "#e8eff3", 0.12, 0.35, "plain"),
        ("taillamp", "#bf2420", 0.18, 0.12, "paint"),
        ("plate", "#234c8a", 0.34, 0.12, "paint"),
        ("seat", "#2d333a", 0.68, 0.03, "plain"),
        ("skin", "#c28c6c", 0.64, 0.0, "plain"),
        ("coat_dark", "#262c35", 0.78, 0.0, "plain"),
        ("coat_grey", "#656a70", 0.76, 0.0, "plain"),
        ("denim", "#354355", 0.80, 0.0, "plain"),
        ("hair", "#221d1b", 0.60, 0.0, "plain"),
    ):
        p[name] = ir.mat("A751_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("A751_T_glass", "#22343e", kind="glass", rough=0.08, metal=0.08)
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


def _wheel(scope, m, x_out, y_axle, radius, width=0.195, side=1):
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
    scope.cylinder(pt(0.0, 0.0, width * 0.85), pt(0.0, 0.0, 0.018), radius * 0.56, m["alloy"], 16)
    scope.cylinder(pt(0.0, 0.0, 0.02), pt(0.0, 0.0, 0.004), radius * 0.20, m["chrome"], 12)


def _microvan(scope, m, paint):
    """Grounded silver Wuling-style microvan with open wheel arches, sloped short hood & 3-window side bays."""
    w, half, r_w, z_sill, z_belt, z_top = 0.82, 2.04, 0.305, 0.21, 1.02, 1.88
    axles = (-1.24, 1.20)
    cut = r_w + 0.065
    # Deep recessed dark underbody & wheel-well backing box
    scope.box((0.0, 0.05, 0.5 * (z_sill + z_belt)), (2.0 * (w - 0.22), 2.0 * half - 0.28, z_belt - z_sill), m["liner"])
    for side in (-1, 1):
        for ya in axles:
            _wheel(scope, m, w - 0.024, ya, r_w, width=0.185, side=side)
        # Continuous sculpted lower side skin curving cleanly OVER open wheel wells
        knots = sorted(
            [-half + 0.16, axles[0] - cut - 0.03, axles[0] + cut + 0.03, axles[1] - cut - 0.03, axles[1] + cut + 0.03, half - 0.08]
            + [ya + cut * cos(pi * j / 14.0) for ya in axles for j in range(15)]
        )
        verts, faces = [], []
        for idx, yy in enumerate(knots):
            d_ax = min(abs(yy - ya) for ya in axles)
            z_arch = (r_w + 0.005 + (max(0.0, cut * cut - d_ax * d_ax) ** 0.5)) if d_ax <= cut + 1e-4 else z_sill
            verts.extend(
                (
                    (side * (w - 0.21), yy, z_arch),
                    (side * (w - 0.015), yy, z_arch + 0.01),
                    (side * w, yy, z_belt),
                )
            )
            if idx:
                k = (idx - 1) * 3
                f1 = (k, k + 3, k + 4, k + 1)
                f2 = (k + 1, k + 4, k + 5, k + 2)
                faces.extend((f1, f2) if side > 0 else (f1[::-1], f2[::-1]))
        scope.mesh(verts, faces, paint, smooth=True)
        # Sliding door track & recessed black door handles
        scope.box((side * (w + 0.005), 0.58, 0.94), (0.012, 1.12, 0.020), m["liner"])
        for yh in (-0.62, 0.06):
            scope.box((side * (w + 0.008), yh, 0.95), (0.016, 0.13, 0.028), m["liner"])

    # Short sloped front hood nose (-half .. -1.48) + rear bumper
    _shell(
        scope,
        paint,
        (
            (z_sill + 0.02, w - 0.06, -half + 0.08, half - 0.04, 0.22),
            (0.66, w - 0.02, -half + 0.02, half - 0.02, 0.22),
            (z_belt + 0.02, w - 0.03, -1.52, half - 0.03, 0.20),
        ),
    )
    scope.box((0.0, -half + 0.05, 0.44), (1.06, 0.08, 0.18), m["liner"])
    # Interior dark seats behind separate clear/tinted van windows
    for sy in (-0.72, 0.12, 0.96):
        scope.box((0.0, sy, z_belt + 0.18), (2.0 * (w - 0.22), 0.22, 0.42), m["seat"])
    _shell(
        scope,
        m["glass"],
        (
            (z_belt + 0.02, w - 0.05, -1.50, half - 0.06, 0.17),
            (z_top - 0.14, w - 0.10, -1.16, half - 0.11, 0.17),
            (z_top - 0.05, w - 0.135, -1.04, half - 0.16, 0.15),
        ),
    )
    _shell(
        scope,
        paint,
        (
            (z_top - 0.06, w - 0.125, -1.07, half - 0.14, 0.15),
            (z_top, w - 0.21, -0.94, half - 0.24, 0.12),
        ),
    )
    # Crisp wide body-colored A, B, C, D pillars dividing side greenhouse into 3 distinct windows!
    for side in (-1, 1):
        for yp, yt, pw, pmat in (
            (-1.47, -1.04, 0.11, paint),
            (-0.46, -0.44, 0.13, paint),
            (0.46, 0.46, 0.12, paint),
            (1.26, 1.24, 0.08, m["liner"]),
            (half - 0.08, half - 0.16, 0.16, paint),
        ):
            scope.beam((side * (w - 0.035), yp, z_belt + 0.02), (side * (w - 0.125), yt, z_top - 0.05), 0.065, pw, pmat)
        # Upper & lower window frame rails along body
        scope.beam((side * (w - 0.125), -1.02, z_top - 0.06), (side * (w - 0.125), half - 0.16, z_top - 0.06), 0.055, 0.065, paint)
        scope.box((side * (w - 0.10), half - 0.025, z_belt + 0.20), (0.13, 0.07, 0.50), m["taillamp"])
        scope.box((side * (w - 0.20), -half + 0.10, 0.62), (0.26, 0.12, 0.15), m["headlamp"])
    for end_s in (-1, 1):
        scope.box((0.0, end_s * (half + 0.008), z_sill + 0.20), (0.40, 0.028, 0.13), m["plate"])


def _cargo_tricycle(scope, m):
    """Grounded yellow 3-wheel electric delivery tricycle matching ART_01_facade center-left."""
    # Front single wheel + rear axle wheels
    _wheel(scope, m, 0.08, -1.15, 0.24, width=0.12, side=1)
    for side in (-1, 1):
        _wheel(scope, m, 0.56, 0.72, 0.25, width=0.13, side=side)
    # Front fork, handlebar, headlamp & cab shield
    scope.beam((0.0, -1.15, 0.24), (0.0, -0.86, 0.96), 0.06, 0.06, m["yellow_dark"])
    scope.beam((-0.34, -0.84, 0.98), (0.34, -0.84, 0.98), 0.035, 0.035, m["liner"])
    scope.cylinder((0.0, -1.02, 0.72), (0.0, -1.08, 0.72), 0.075, m["headlamp"], 12)
    scope.box((0.0, -0.78, 0.62), (0.76, 0.14, 0.62), m["yellow"])
    scope.box((0.0, -0.76, 1.24), (0.74, 0.04, 0.62), m["glass"])
    scope.box((0.0, -0.76, 1.58), (0.80, 0.56, 0.05), m["yellow"])
    scope.box((0.0, -0.38, 0.54), (0.68, 0.42, 0.18), m["seat"])
    # Rear yellow corrugated cargo box
    scope.box((0.0, 0.58, 0.34), (1.12, 1.65, 0.14), m["liner"])
    scope.box((0.0, 0.60, 1.08), (1.16, 1.68, 1.34), m["yellow"])
    for rib in range(5):
        ry = -0.05 + rib * 0.33
        scope.box((0.0, ry, 1.08), (1.18, 0.04, 1.28), m["yellow_dark"])
    for side in (-1, 1):
        scope.box((side * 0.44, 1.44, 0.48), (0.14, 0.04, 0.08), m["taillamp"])


def _sedan(scope, m, paint):
    w, half, r_w, z_sill, z_belt, z_top = 0.88, 2.22, 0.32, 0.16, 0.86, 1.45
    axles = (-1.33, 1.30)
    scope.box((0.0, 0.0, 0.5 * (z_sill + z_belt)), (2.0 * (w - 0.20), 2.0 * half - 0.18, z_belt - z_sill), m["liner"])
    for side in (-1, 1):
        for ya in axles:
            _wheel(scope, m, w - 0.025, ya, r_w, side=side)
        for ya, yb in ((-half + 0.10, axles[0] - r_w - 0.05), (axles[0] + r_w + 0.05, axles[1] - r_w - 0.05), (axles[1] + r_w + 0.05, half - 0.10)):
            scope.box((side * (w - 0.06), 0.5 * (ya + yb), 0.5 * (z_sill + z_belt)), (0.12, yb - ya, z_belt - z_sill), paint)
    _shell(
        scope,
        paint,
        (
            (z_sill + 0.04, w - 0.05, -half + 0.12, half - 0.10, 0.24),
            (z_belt - 0.15, w - 0.01, -half + 0.02, half - 0.02, 0.24),
            (z_belt + 0.05, w - 0.06, -1.16, half - 0.14, 0.20),
        ),
    )
    scope.box((0.0, 0.20, z_belt + 0.15), (2.0 * (w - 0.22), 1.45, 0.32), m["seat"])
    _shell(
        scope,
        m["glass"],
        (
            (z_belt + 0.04, w - 0.08, -1.16, 1.56, 0.16),
            (z_top - 0.05, w - 0.19, -0.32, 0.96, 0.16),
        ),
    )
    _shell(
        scope,
        paint,
        (
            (z_top - 0.06, w - 0.18, -0.35, 0.99, 0.16),
            (z_top, w - 0.28, -0.22, 0.86, 0.12),
        ),
    )
    for side in (-1, 1):
        scope.beam((side * (w - 0.08), -1.14, z_belt + 0.05), (side * (w - 0.18), -0.32, z_top - 0.05), 0.07, 0.07, paint)
        scope.beam((side * (w - 0.08), 1.52, z_belt + 0.05), (side * (w - 0.18), 0.94, z_top - 0.05), 0.10, 0.09, paint)
        scope.box((side * (w - 0.22), -half + 0.06, z_belt - 0.15), (0.28, 0.10, 0.12), m["headlamp"])
        scope.box((side * (w - 0.20), half - 0.04, z_belt - 0.08), (0.28, 0.08, 0.13), m["taillamp"])


def _walker(scope, m, idx, coat_key):
    coat = m[coat_key]
    for side in (-1, 1):
        sy = side * 0.06
        scope.box((side * 0.10, sy - 0.04, 0.042), (0.10, 0.24, 0.084), m["rubber"])
        scope.cylinder((side * 0.10, sy, 0.084), (side * 0.09, 0.0, 0.86), 0.062, m["denim"], 8, r2=0.085)
        scope.cylinder((side * 0.18, 0.0, 1.34), (side * 0.21, -0.05 * side, 0.86), 0.062, coat, 7, r2=0.038)
    _shell(scope, coat, ((0.78, 0.19, -0.12, 0.12, 0.08), (1.34, 0.21, -0.14, 0.11, 0.08), (1.43, 0.09, -0.09, 0.06, 0.05)), 3)
    _shell(scope, m["skin"], ((1.46, 0.065, -0.10, 0.04, 0.045), (1.62, 0.075, -0.11, 0.04, 0.055)), 3)
    _shell(scope, m["hair"], ((1.57, 0.082, -0.05, 0.06, 0.045), (1.66, 0.072, -0.10, 0.04, 0.05)), 3)


def build_traffic(ir, root):
    """Place grounded silver microvan, yellow cargo tricycle, navy sedan, and park visitors."""
    m = _traffic_palette(ir)
    # 1. Silver microvan parked angled WNW in the north platform gap (red rear tail-lights facing ESE toward street, matching ART_01_facade!)
    _microvan(root.child((19.35, 5.45, 0.0), -pi * 0.5 - 0.28), m, m["silver"])
    # 2. Yellow 3-wheel cargo tricycle along north road edge near Trestle #2 (driving East +X so yellow rear cargo box faces camera)
    _cargo_tricycle(root.child((30.2, 2.35, 0.0), pi * 0.5), m)
    # 3. Dark navy sedan approaching westward (headlights facing camera, yaw = -pi/2) & white van further east
    _sedan(root.child((46.5, 1.72, 0.0), -pi * 0.5), m, m["navy"])
    _microvan(root.child((92.0, -1.68, 0.0), pi * 0.5), m, m["white"])
    # 4. Grounded visitors on sidewalks clear of primary pipe supports
    _walker(root.child((22.5, -5.85, 0.16), 1.52), m, 0, "coat_dark")
    _walker(root.child((54.0, -5.25, 0.16), -1.55), m, 1, "coat_grey")
