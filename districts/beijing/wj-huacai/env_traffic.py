"""Layered hedges, winter trees, double-decker & electric buses, and parking lot vehicles for BJ03 C08 wj-huacai.

Local frame:
  origin = (399.2, 10947.9, 0.0), rotation_deg = -90.0
  wx = 399.2 + ly, wy = 10947.9 - lx
  +X = South (180 deg, right in WJ_03_facade), -X = North (0 deg, left, near Y=11000 border!)
  +Y = East (90 deg, forward toward Wangjing Huacai Center & right-side narrow tall residential slab)
  CRITICAL SAFE BOUNDS: lx in [-49.0, +210.0], ly in [-45.0, +240.0] (wy <= 10996.9 < 11000).
"""

from math import cos, pi, sin, tau
from random import Random


def _curved_avenue_lamp(root, white_pole, dark_trim, lamp_emit, x, y, z0=0.15, yaw=0.0):
    """Curved twin-arm white avenue lamppost along Guangshun North Street (WJ_03_facade)."""
    p = root.child((x, y, z0), yaw)
    p.box((0.0, 0.0, 0.03), (0.34, 0.34, 0.06), dark_trim)
    p.cylinder((0.0, 0.0, 0.06), (0.0, 0.0, 10.4), 0.13, white_pole, 12, r2=0.070)
    for side, reach, dz in ((-1.0, 2.25, 1.12), (1.0, 1.75, 0.88)):
        p0 = (0.0, 0.0, 9.75)
        p1 = (0.0, side * reach * 0.36, 9.75 + dz * 0.48)
        p2 = (0.0, side * reach * 0.72, 9.75 + dz * 0.84)
        p3 = (0.0, side * reach, 9.75 + dz)
        p.cylinder(p0, p1, 0.042, white_pole, 8, r2=0.036)
        p.cylinder(p1, p2, 0.036, white_pole, 8, r2=0.031)
        p.cylinder(p2, p3, 0.031, white_pole, 8, r2=0.026)
        p.cylinder((0.0, side * (reach - 0.02), 9.75 + dz), (0.0, side * (reach + 0.46), 9.85 + dz), 0.09, dark_trim, 10, r2=0.052)
        p.box((0.0, side * (reach + 0.22), 9.76 + dz), (0.16, 0.40, 0.024), lamp_emit)


def _road_guide_sign_back(root, galv, sign_back, sign_blue, x, y):
    """Twin-post directional traffic signboard seen from rear-oblique on right side of WJ_03_facade."""
    s = root.child((x, y, 0.15))
    for dx in (-1.35, 1.35):
        s.cylinder((dx, 0.0, 0.0), (dx, 0.0, 5.65), 0.085, galv, 10)
    # Board faces South (+X) for northbound traffic (-X), so front normal is +X and rear grey bracing faces -X/-Y
    s.box((0.0, 0.10, 4.55), (3.45, 0.06, 2.05), sign_back, local_yaw=pi * 0.5)
    s.box((0.06, 0.10, 4.55), (3.38, 0.03, 1.98), sign_blue, local_yaw=pi * 0.5)
    for z_rail in (3.95, 4.55, 5.15):
        s.box((-0.05, 0.10, z_rail), (0.08, 3.30, 0.07), galv)


def _trimmed_hedge_run(root, hedge_dark, hedge_mid, hedge_top, x0, x1, y_mid, width, z_base=0.15, height=0.88, fine=False):
    """Organic multi-tuft trimmed winter boxwood hedge belt (临街绿篱 in WJ_03_facade, zero blocky slabs)."""
    rng = Random(int((x0 + 120) * 37 + y_mid * 19))
    step = 0.46 if fine else 1.25
    x = x0
    while x < x1 - 0.12:
        seg = min(step, x1 - x)
        cx = x + 0.5 * seg
        h = height * rng.uniform(0.90, 1.06)
        w = width * rng.uniform(0.92, 1.04)
        # Tapered base + chamfered mid body + irregular small top leaf tufts
        root.box((cx, y_mid, z_base + 0.36 * h), (seg + 0.08, w * 0.96, 0.72 * h), hedge_dark, local_yaw=rng.uniform(-0.10, 0.10))
        if fine:
            for s in (-1.0, 1.0):
                ty = y_mid + s * 0.24 * w + rng.uniform(-0.06, 0.06)
                th = h * rng.uniform(0.84, 0.98)
                mat = hedge_mid if rng.random() < 0.55 else hedge_dark
                root.box((cx + rng.uniform(-0.05, 0.05), ty, z_base + 0.48 * th), (seg * 0.92, w * 0.52, 0.86 * th), mat, local_yaw=rng.uniform(-0.28, 0.28))
            root.box((cx + rng.uniform(-0.04, 0.04), y_mid + rng.uniform(-0.10, 0.10), z_base + 0.88 * h), (seg * 0.82, w * 0.58, 0.22 * h), hedge_top, local_yaw=rng.uniform(-0.35, 0.35))
        else:
            root.box((cx, y_mid, z_base + 0.82 * h), (seg * 0.92, w * 0.80, 0.28 * h), hedge_mid, local_yaw=rng.uniform(-0.12, 0.12))
        x += seg


def _evergreen_pine_cluster(scope, rng, trunk_mat, pine_dark, pine_mid, scale=1.0):
    """Organic multi-whorl dark-green winter pine/cypress crown screening left end of Huacai podium (WJ_03_facade left)."""
    sc = scale
    scope.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 4.1 * sc), 0.15 * sc, trunk_mat, 8, r2=0.06 * sc)
    tiers = (
        (1.25, 1.45, 0.62, 7),
        (1.90, 1.32, 0.58, 7),
        (2.55, 1.16, 0.54, 6),
        (3.15, 0.96, 0.50, 6),
        (3.72, 0.74, 0.46, 5),
        (4.22, 0.50, 0.42, 4),
    )
    for idx, (zc, rad, hh, n_tufts) in enumerate(tiers):
        for k in range(n_tufts):
            ang = k * tau / float(n_tufts) + idx * 0.47 + rng.uniform(-0.16, 0.16)
            dist = rad * rng.uniform(0.36, 0.62) * sc
            ox = dist * cos(ang)
            oy = dist * sin(ang)
            tw = rad * rng.uniform(0.54, 0.72) * sc
            td = rad * rng.uniform(0.48, 0.66) * sc
            th = hh * rng.uniform(0.86, 1.14) * sc
            mat = pine_dark if (idx + k) % 2 == 0 else pine_mid
            scope.box((ox, oy, (zc + rng.uniform(-0.10, 0.10)) * sc), (tw, td, th), mat, local_yaw=ang + 0.35)
    scope.box((0.0, 0.0, 4.55 * sc), (0.48 * sc, 0.46 * sc, 0.52 * sc), pine_mid, local_yaw=0.4)


def _winter_tree(scope, rng, bark, twig, twig_fine, soil, kerb, *, scale=1.0, with_pit=True, tall_lacy=False):
    """Multi-order leafless Beijing winter deciduous tree (saplings in foreground hedge & tall lacy ash behind bus)."""
    if with_pit:
        scope.box((0.0, 0.0, 0.012), (1.14, 1.14, 0.024), soil)
        for s in (-1.0, 1.0):
            scope.box((s * 0.58, 0.0, 0.03), (0.08, 1.22, 0.06), kerb)
            scope.box((0.0, s * 0.58, 0.03), (1.08, 0.08, 0.06), kerb)

    sc = scale * rng.uniform(0.94, 1.08)
    az = rng.random() * tau
    z1 = (1.85 if tall_lacy else 1.25) * sc
    z2 = (3.45 if tall_lacy else 2.35) * sc
    p1 = (0.05 * cos(az), 0.05 * sin(az), z1)
    p2 = (0.11 * cos(az), 0.11 * sin(az), z2)
    scope.cylinder((0.0, 0.0, 0.02), p1, 0.16 * sc, bark, 9, r2=0.125 * sc)
    scope.cylinder(p1, p2, 0.125 * sc, bark, 8, r2=0.095 * sc)
    n_b = 12 if tall_lacy else 8
    for i in range(n_b):
        a = az + i * tau / float(n_b) + rng.uniform(-0.20, 0.20)
        el = rng.uniform(0.68, 1.12) if tall_lacy else rng.uniform(0.55, 0.96)
        l1 = rng.uniform(2.10, 3.15) * sc if tall_lacy else rng.uniform(1.55, 2.35) * sc
        j1 = (p2[0] + l1 * cos(a) * cos(el), p2[1] + l1 * sin(a) * cos(el), p2[2] + l1 * sin(el))
        scope.cylinder(p2, j1, 0.062 * sc, bark, 7, r2=0.032 * sc)
        for s in (-1, 1):
            a2 = a + s * rng.uniform(0.25, 0.56)
            e2 = rng.uniform(0.50, 1.02) if tall_lacy else rng.uniform(0.38, 0.86)
            l2 = rng.uniform(1.55, 2.45) * sc if tall_lacy else rng.uniform(1.15, 1.75) * sc
            j2 = (j1[0] + l2 * cos(a2) * cos(e2), j1[1] + l2 * sin(a2) * cos(e2), j1[2] + l2 * sin(e2))
            scope.cylinder(j1, j2, 0.031 * sc, twig, 5, r2=0.013 * sc)
            for f in (-1, 0, 1):
                a3 = a2 + f * 0.34 + rng.uniform(-0.10, 0.10)
                l3 = rng.uniform(1.05, 1.80) * sc if tall_lacy else rng.uniform(0.75, 1.30) * sc
                j3 = (j2[0] + l3 * cos(a3) * 0.64, j2[1] + l3 * sin(a3) * 0.64, j2[2] + l3 * rng.uniform(0.55, 0.92))
                scope.cylinder(j2, j3, 0.012 * sc, twig_fine, 4, r2=0.005 * sc)


def build_env(ir, root):
    """Build foreground median hedge, outer roadside hedge, left evergreens, winter trees, lamps & sign."""
    white_pole = ir.mat("WH_E_WhitePole", "#eaede8", kind="paint", rough=0.30, metal=0.20)
    galv = ir.mat("WH_E_Galv", "#adb4bc", kind="metal", rough=0.36, metal=0.68)
    sign_back = ir.mat("WH_E_SignBack", "#8d959e", kind="metal", rough=0.44, metal=0.52)
    sign_blue = ir.mat("WH_E_SignBlue", "#1b56a4", kind="paint", rough=0.32)
    dark_trim = ir.mat("WH_E_DarkTrim", "#292e34", kind="metal", rough=0.44, metal=0.48)
    lamp_emit = ir.mat("WH_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)

    hedge_dark = ir.mat("WH_E_HedgeDark", "#25331f", kind="leaf", rough=0.86)
    hedge_mid = ir.mat("WH_E_HedgeMid", "#304126", kind="leaf", rough=0.83)
    hedge_top = ir.mat("WH_E_HedgeTop", "#3a4d2e", kind="leaf", rough=0.80)
    pine_dark = ir.mat("WH_E_PineDark", "#1f2e22", kind="leaf", rough=0.84)
    pine_mid = ir.mat("WH_E_PineMid", "#2b3e2c", kind="leaf", rough=0.80)
    bark = ir.mat("WH_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("WH_E_Twig", "#7b7060", rough=0.84)
    twig_fine = ir.mat("WH_E_TwigFine", "#968874", rough=0.82)
    soil = ir.mat("WH_E_Soil", "#433b31", rough=0.94)
    kerb = ir.mat("WH_E_Kerb", "#8e8c85", rough=0.78)

    # 1. Layer 1 — Immediate Foreground Median Trimmed Hedge Belt (临街绿篱, ly in [5.1, 7.2], height=0.86 m)
    # Fine multi-tuft organic subdivision across near-camera [-28, +38] so zero blocky tabletop boxes appear!
    _trimmed_hedge_run(root, hedge_dark, hedge_mid, hedge_top, -47.0, -28.0, 6.18, 2.05, z_base=0.19, height=0.86, fine=False)
    _trimmed_hedge_run(root, hedge_dark, hedge_mid, hedge_top, -28.0, 38.0, 6.18, 2.05, z_base=0.19, height=0.86, fine=True)
    _trimmed_hedge_run(root, hedge_dark, hedge_mid, hedge_top, 38.0, 175.0, 6.18, 2.05, z_base=0.19, height=0.86, fine=False)
    # Keep near-lens zone lx in [-15, +19] free of close ly=6.2 trunks so Main & Offset have unobstructed tower sightlines
    for idx, tx in enumerate((-41.0, -31.0, -20.5, 22.5, 34.0, 46.0, 60.0, 76.0, 94.0, 114.0, 136.0, 158.0)):
        _winter_tree(root.child((tx, 6.2, 0.19)), Random(93010 + idx), bark, twig, twig_fine, soil, kerb, scale=0.68, with_pit=False)

    # 2. Layer 2 — Outer Roadside Trimmed Hedge Belt (ly = 22.6) split by E-W cross-street lx in [9.5, 21.5]
    _trimmed_hedge_run(root, hedge_dark, hedge_mid, hedge_top, -29.5, 9.2, 22.6, 1.85, z_base=0.15, height=0.98, fine=True)
    _trimmed_hedge_run(root, hedge_dark, hedge_mid, hedge_top, 21.8, 175.0, 22.6, 1.85, z_base=0.15, height=0.98, fine=False)
    # Young winter saplings along the outer ly=22.5 greenbelt (natural middle-ground scale matching WJ_03_facade!)
    for idx, tx in enumerate((-15.5, -6.2, 1.8)):
        _winter_tree(root.child((tx, 22.5, 0.15)), Random(93060 + idx), bark, twig, twig_fine, soil, kerb, scale=0.88, with_pit=False)

    # Dense organic dark-green evergreen pine/cypress grove on left side of Huacai forecourt (WJ_03_facade left!)
    for idx, (px, py, sc) in enumerate((
        (-28.8, 25.2, 1.16),
        (-24.6, 24.5, 1.26),
        (-20.5, 25.0, 1.12),
        (-33.2, 26.8, 1.10),
        (-38.2, 28.4, 1.04),
        (-26.5, 31.0, 1.18),
    )):
        _evergreen_pine_cluster(root.child((px, py, 0.15)), Random(93100 + idx), bark, pine_dark, pine_mid, scale=sc)

    # Tall lacy winter deciduous trees behind the double-decker bus & along the E-W side street mouth (WJ_03_facade center!)
    for idx, (tx, ty, sc) in enumerate((
        (1.5, 23.2, 1.20),
        (7.8, 23.8, 1.28),
        (6.5, 34.5, 1.24),
        (8.2, 46.0, 1.18),
        (23.2, 24.5, 1.14),
        (22.6, 38.0, 1.12),
        (22.6, 54.0, 1.10),
        (22.6, 72.0, 1.06),
    )):
        _winter_tree(root.child((tx, ty, 0.15)), Random(93200 + idx), bark, twig, twig_fine, soil, kerb, scale=sc, tall_lacy=True)

    # Corridor roadside winter trees south along Guangshun North St (lx = 32..172)
    for idx, tx in enumerate(range(32, 172, 11)):
        _winter_tree(root.child((float(tx), 22.8, 0.15)), Random(93300 + idx), bark, twig, twig_fine, soil, kerb, scale=1.02)
        _winter_tree(root.child((float(tx) - 18.0, -13.5, 0.15)), Random(93400 + idx), bark, twig, twig_fine, soil, kerb, scale=0.98)

    # 3. Curved White Twin-Arm Avenue Lampposts & Right-Side Directional Signboard (WJ_03_facade!)
    for lx_l in (-36.0, -13.5, 17.2, 46.0, 78.0, 112.0, 148.0):
        _curved_avenue_lamp(root, white_pole, dark_trim, lamp_emit, lx_l, 21.8, z0=0.15)
    for lx_w in (-28.0, 10.0, 48.0, 88.0, 128.0):
        _curved_avenue_lamp(root, white_pole, dark_trim, lamp_emit, lx_w, -12.8, z0=0.15)
    _road_guide_sign_back(root, galv, sign_back, sign_blue, 26.8, 22.4)


# ---------------------------------------------------------------------------
# Vehicles: Beijing Double-Decker Bus, White-Green Electric Bus & Parking Fleet
# ---------------------------------------------------------------------------

def _veh_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("white", "#efeee8", 0.22, 0.12, "paint"),
        ("silver", "#c0c5ca", 0.25, 0.48, "paint"),
        ("black", "#1a1e24", 0.20, 0.36, "paint"),
        ("blue", "#1a57a8", 0.22, 0.38, "paint"),
        ("bus_blue", "#174b8e", 0.26, 0.20, "paint"),
        ("bus_green", "#5cb338", 0.26, 0.16, "paint"),
        ("red_dark", "#7d2329", 0.24, 0.30, "paint"),
        ("rubber", "#1e2022", 0.78, 0.02, "plain"),
        ("liner", "#15181c", 0.46, 0.08, "plain"),
        ("alloy", "#9fa5ab", 0.28, 0.72, "metal"),
        ("chrome", "#d8dee2", 0.16, 0.82, "metal"),
        ("headlamp", "#eef4f8", 0.09, 0.35, "plain"),
        ("taillamp", "#c4221e", 0.16, 0.12, "paint"),
        ("plate", "#214b8a", 0.34, 0.12, "paint"),
        ("seat", "#282e35", 0.68, 0.03, "plain"),
    ):
        p[name] = ir.mat("WH_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("WH_T_glass", "#182832", kind="glass", rough=0.08, metal=0.08)
    return p


def _wheel(scope, m, x_out, y_axle, radius, width=0.22, side=1):
    n = 22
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
    scope.cylinder(pt(0.0, 0.0, width * 0.85), pt(0.0, 0.0, 0.018), radius * 0.58, m["alloy"], 14)
    scope.cylinder(pt(0.0, 0.0, 0.02), pt(0.0, 0.0, 0.004), radius * 0.22, m["chrome"], 10)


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


def _car_or_suv(scope, m, paint, *, suv=False):
    w = 0.93 if suv else 0.90
    half = 2.32 if suv else 2.28
    r_w = 0.35 if suv else 0.32
    z_sill = 0.20 if suv else 0.16
    z_belt = 0.96 if suv else 0.87
    z_top = 1.66 if suv else 1.44
    axles = (-1.36, 1.34)
    cut = r_w + 0.06
    hood_y, rear_c, roof_r = (-1.20, 1.96, 1.72) if suv else (-1.18, 1.56, 1.02)

    scope.box((0.0, 0.0, 0.5 * (z_sill + z_belt - 0.26)), (2.0 * (w - 0.23), 2.0 * half - 0.34, max(0.18, z_belt - 0.26 - z_sill)), m["liner"])
    scope.box((0.0, 0.5 * (hood_y + 0.18 + rear_c - 0.12), 0.5 * (z_sill + z_belt - 0.04)), (2.0 * (w - 0.23), max(0.6, (rear_c - 0.12) - (hood_y + 0.18)), z_belt - 0.04 - z_sill), m["liner"])
    for side in (-1, 1):
        for ya in axles:
            _wheel(scope, m, w - 0.026, ya, r_w, side=side)
        knots = sorted(
            [-half + 0.14, axles[0] - cut - 0.03, axles[0] + cut + 0.03, axles[1] - cut - 0.03, axles[1] + cut + 0.03, half - 0.12]
            + [ya + cut * cos(pi * j / 12.0) for ya in axles for j in range(13)]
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
            (z_belt - 0.05, w - 0.03, -half + 0.20, half - 0.05, 0.28),
            (z_belt + 0.05, w - 0.06, hood_y, half - 0.08, 0.22),
        ),
    )
    scope.box((0.0, 0.22, z_belt + 0.16), (2.0 * (w - 0.22), 1.55, 0.34), m["seat"])
    _shell(scope, m["glass"], ((z_belt + 0.04, w - 0.08, hood_y, rear_c, 0.17), (z_top - 0.055, w - 0.18, -0.40, roof_r, 0.16)))
    _shell(scope, paint, ((z_top - 0.065, w - 0.17, -0.43, roof_r + 0.03, 0.16), (z_top, w - 0.26, -0.30, roof_r - 0.10, 0.12)))
    for side in (-1, 1):
        scope.beam((side * (w - 0.08), hood_y + 0.04, z_belt + 0.05), (side * (w - 0.175), -0.40, z_top - 0.05), 0.08, 0.08, paint)
        scope.beam((side * (w - 0.08), 0.30, z_belt + 0.05), (side * (w - 0.175), 0.28, z_top - 0.05), 0.09, 0.07, m["liner"])
        scope.beam((side * (w - 0.08), rear_c - 0.06, z_belt + 0.05), (side * (w - 0.175), roof_r - 0.04, z_top - 0.05), 0.11, 0.10, paint)
        scope.beam((side * 0.42, -half + 0.06, z_belt - 0.20), (side * (w - 0.08), -half + 0.24, z_belt - 0.12), 0.09, 0.11, m["headlamp"])
        scope.box((side * (w - 0.24), half - 0.04, z_belt - 0.08), (0.34, 0.08, 0.15 if not suv else 0.24), m["taillamp"])
    for yo in (-half + 0.012, half + 0.005):
        scope.box((0.0, yo, z_sill + 0.19), (0.42, 0.03, 0.13), m["plate"])


def _double_decker_bus(scope, m):
    """Iconic Beijing blue-and-white double-decker city bus (nose at -Y, 12.2 m long x 4.14 m tall, WJ_03_facade center-right!)."""
    w = 1.26
    half = 6.10
    r_w = 0.51
    for side in (-1, 1):
        for ya in (-3.65, 2.55, 3.85):
            _wheel(scope, m, w - 0.03, ya, r_w, width=0.28, side=side)
            # Dark upper wheel-arch housing above Z=0.22 around each tyre
            scope.box((side * (w - 0.12), ya, 0.68), (0.24, 1.16, 0.64), m["liner"])
    # Recessed dark interior core & inter-deck slab (separate body & glass!)
    scope.box((0.0, 0.0, 2.10), (2.22, 11.50, 3.55), m["seat"])
    scope.box((0.0, 0.0, 2.32), (2.34, 11.75, 0.18), m["liner"])
    # Lower blue skirt band (Z=0.30..1.08)
    _shell(scope, m["bus_blue"], ((0.30, w, -half, half, 0.22), (1.08, w, -half, half, 0.22)), corners=4)
    # Lower-deck panoramic dark glass band (Z=1.08..2.18, recessed slightly inside mullions)
    _shell(scope, m["glass"], ((1.08, w - 0.025, -half + 0.04, half - 0.04, 0.18), (2.18, w - 0.025, -half + 0.04, half - 0.04, 0.18)), corners=4)
    # White mid-deck spandrel & livery band (Z=2.18..2.84)
    _shell(scope, m["white"], ((2.18, w, -half, half, 0.20), (2.84, w, -half, half, 0.20)), corners=4)
    # Upper-deck continuous dark glass ribbon (Z=2.84..3.82)
    _shell(scope, m["glass"], ((2.84, w - 0.025, -half + 0.06, half - 0.06, 0.18), (3.82, w - 0.025, -half + 0.06, half - 0.06, 0.18)), corners=4)
    # Blue upper roof crown & white roof AC pods (Z=3.82..4.12)
    _shell(scope, m["bus_blue"], ((3.82, w, -half + 0.04, half - 0.04, 0.20), (4.06, w - 0.08, -half + 0.18, half - 0.18, 0.18)), corners=4)
    scope.box((0.0, 0.4, 4.12), (1.72, 6.4, 0.12), m["white"])
    # Crisp window mullions, doors & lamps
    for y_p in (-5.85, -4.3, -2.7, -1.1, 0.5, 2.1, 3.7, 5.3, 5.88):
        for s in (-1, 1):
            scope.box((s * (w - 0.012), y_p, 1.63), (0.03, 0.11, 1.10), m["liner"])
            scope.box((s * (w - 0.012), y_p, 3.33), (0.03, 0.10, 0.98), m["liner"])
    for s in (-1, 1):
        scope.box((s * 0.88, -half - 0.01, 0.72), (0.34, 0.05, 0.18), m["headlamp"])
        scope.box((s * 0.92, half + 0.01, 0.92), (0.28, 0.05, 0.36), m["taillamp"])


def _electric_city_bus(scope, m):
    """Beijing white-and-lime-green single-deck electric city bus (11.4 m long x 3.22 m tall, WJ_03_facade right-center!)."""
    w = 1.24
    half = 5.70
    r_w = 0.49
    for side in (-1, 1):
        for ya in (-3.35, 3.15):
            _wheel(scope, m, w - 0.03, ya, r_w, width=0.27, side=side)
            scope.box((side * (w - 0.12), ya, 0.66), (0.24, 1.12, 0.62), m["liner"])
    scope.box((0.0, 0.0, 1.65), (2.18, 10.70, 2.40), m["seat"])
    _shell(scope, m["bus_green"], ((0.28, w, -half, half, 0.22), (0.78, w, -half, half, 0.22)), corners=4)
    _shell(scope, m["white"], ((0.78, w, -half, half, 0.22), (1.16, w, -half, half, 0.22)), corners=4)
    _shell(scope, m["glass"], ((1.16, w - 0.025, -half + 0.04, half - 0.04, 0.18), (2.54, w - 0.025, -half + 0.04, half - 0.04, 0.18)), corners=4)
    _shell(scope, m["white"], ((2.54, w, -half, half, 0.20), (2.94, w - 0.05, -half + 0.10, half - 0.10, 0.18)), corners=4)
    # Characteristic lime-green front/rear roof accent pillar & battery roof pod
    for y_end in (-half + 0.75, half - 0.75):
        scope.box((0.0, y_end, 2.75), (2.49, 1.45, 0.36), m["bus_green"])
    scope.box((0.0, -0.3, 3.08), (1.76, 6.8, 0.28), m["white"])
    for y_p in (-5.4, -3.8, -2.2, -0.6, 1.0, 2.6, 4.2, 5.42):
        for s in (-1, 1):
            scope.box((s * (w - 0.012), y_p, 1.85), (0.03, 0.11, 1.38), m["liner"])


def build_traffic(ir, root):
    """Place double-decker & white-green buses in outer bus lane + avenue cars + forecourt parking lot fleet (停车区)."""
    m = _veh_palette(ir)

    # 1. Guangshun North St Outer Dedicated Bus Lane (ly=19.4..19.6, driving North -X -> yaw=-pi/2):
    # Positioned at lx=10.2 (spanning +4.1..+16.3 solely in front of curved right podium wing!), keeping the
    # 2023 white rabbit plaza statue (-6.8, 48.0), 停车区, and 下层商业广告带 100% unobstructed in Main & Offset!
    _double_decker_bus(root.child((10.2, 19.6, 0.0), -pi * 0.5), m)
    _electric_city_bus(root.child((25.2, 19.4, 0.0), -pi * 0.5), m)
    _electric_city_bus(root.child((41.0, 19.6, 0.0), -pi * 0.5), m)

    # Cars in the northbound middle lanes (ly=14.4..16.2, natural mid-ground scale behind foreground hedge!)
    _car_or_suv(root.child((-16.5, 15.2, 0.0), -pi * 0.5), m, m["white"], suv=True)
    _car_or_suv(root.child((-8.2, 14.6, 0.0), -pi * 0.5), m, m["white"], suv=False)
    _car_or_suv(root.child((-1.4, 15.8, 0.0), -pi * 0.5), m, m["blue"], suv=False)
    _car_or_suv(root.child((7.2, 14.8, 0.0), -pi * 0.5), m, m["white"], suv=False)
    _car_or_suv(root.child((23.6, 14.8, 0.0), -pi * 0.5), m, m["white"], suv=False)
    _car_or_suv(root.child((44.0, 14.4, 0.0), -pi * 0.5), m, m["black"], suv=True)

    # 2. Signature #2 Middle Layer: Forecourt Surface Parking Zone (停车区, ly in [25.5, 42.5], Z = 0.04)
    parking_fleet = (
        (-28.5, 28.5, 0.0, "white", True),
        (-24.8, 28.5, 0.0, "silver", False),
        (-21.2, 28.5, 0.0, "black", True),
        (-17.4, 28.5, pi, "white", True),
        (-13.8, 28.5, 0.0, "blue", False),
        (-10.2, 28.5, pi, "white", False),
        (-6.5, 28.5, 0.0, "silver", True),
        (-2.8, 28.5, 0.0, "black", False),
        (-23.5, 39.2, -pi * 0.5, "white", True),
        (-16.2, 39.2, -pi * 0.5, "black", False),
        (-9.4, 39.2, -pi * 0.5, "white", False),
        (3.2, 33.5, pi * 0.5, "red_dark", True),
    )
    for px, py, pyaw, col_key, is_suv in parking_fleet:
        _car_or_suv(root.child((px, py, 0.04), pyaw), m, m[col_key], suv=is_suv)

    # 3. E-W Cross-Street & Southbound Carriageway background traffic
    _car_or_suv(root.child((14.2, 38.0, 0.0), pi), m, m["white"], suv=True)
    _car_or_suv(root.child((17.8, 56.0, 0.0), 0.0), m, m["silver"], suv=False)
    _car_or_suv(root.child((42.0, -4.5, 0.0), pi * 0.5), m, m["black"], suv=False)
