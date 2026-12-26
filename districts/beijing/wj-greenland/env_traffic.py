"""Winter trees in front of green hoarding, white lamppost, and SUVs for BJ03 C07 wj-greenland.

Local frame:
  origin = (2051.3, 9715.3, 0.0), rotation_deg = -43.09
  +X = 133.09 deg SE down Hongtai East St (WJ_02_axis)
  +Y = 43.09 deg NE toward Wangjing Greenland Center podium & diagrid skyscraper
  Safe local bounds: lx in [-38.0, +228.0], ly in [-22.0, +205.0].
"""

from math import cos, pi, sin, tau
from random import Random


def _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, x, y, z0=0.18, yaw=0.0):
    """Distinctive crisp white curved twin-arm avenue lamppost on the yellow-white island (WJ_02_facade right foreground)."""
    p = root.child((x, y, z0), yaw)
    p.box((0.0, 0.0, 0.03), (0.36, 0.36, 0.06), dark_trim)
    p.cylinder((0.0, 0.0, 0.06), (0.0, 0.0, 10.55), 0.135, white_pole, 12, r2=0.072)
    for side, reach, dz in ((-1.0, 2.35, 1.18), (1.0, 1.70, 0.86)):
        p0 = (0.0, 0.0, 9.85)
        p1 = (0.0, side * reach * 0.36, 9.85 + dz * 0.48)
        p2 = (0.0, side * reach * 0.72, 9.85 + dz * 0.84)
        p3 = (0.0, side * reach, 9.85 + dz)
        p.cylinder(p0, p1, 0.044, white_pole, 8, r2=0.038)
        p.cylinder(p1, p2, 0.038, white_pole, 8, r2=0.033)
        p.cylinder(p2, p3, 0.033, white_pole, 8, r2=0.028)
        # Sleek dark oval cobra-head luminaire angled slightly upward like WJ_02_facade
        hx, hy, hz = 0.0, side * (reach + 0.24), 9.88 + dz
        p.cylinder((0.0, side * (reach - 0.02), 9.85 + dz), (0.0, side * (reach + 0.48), 9.96 + dz), 0.095, dark_trim, 10, r2=0.055)
        p.box((hx, hy, hz - 0.03), (0.16, 0.42, 0.025), lamp_emit)


def _corner_guide_sign(root, pole_mat, sign_blue, sign_white, x, y):
    """Small blue roadside parking/traffic guide sign at the corner of the green hoarding (WJ_detail_02)."""
    s = root.child((x, y, 0.15))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.45), 0.032, pole_mat, 10)
    s.box((0.0, -0.02, 2.05), (0.58, 0.022, 0.84), sign_white, local_yaw=-0.35)
    s.box((0.0, -0.032, 2.05), (0.52, 0.015, 0.78), sign_blue, local_yaw=-0.35)


def _lacy_winter_tree(scope, rng, bark, twig, twig_warm, soil, kerb, *, scale=1.0, with_pit=True, dense_broom=False):
    """Dense multi-order winter ash/sophora tree standing in front of the green hoarding (WJ_02_facade & WJ_detail_02)."""
    if with_pit:
        scope.box((0.0, 0.0, 0.012), (1.16, 1.16, 0.024), soil)
        for s in (-1.0, 1.0):
            scope.box((s * 0.60, 0.0, 0.03), (0.08, 1.24, 0.06), kerb)
            scope.box((0.0, s * 0.60, 0.03), (1.10, 0.08, 0.06), kerb)

    sc = scale * rng.uniform(0.94, 1.10)
    az = rng.random() * tau
    p1 = (0.05 * cos(az), 0.05 * sin(az), 1.32 * sc)
    p2 = (0.10 * cos(az), 0.10 * sin(az), 2.45 * sc)
    scope.cylinder((0.0, 0.0, 0.02), p1, 0.17 * sc, bark, 9, r2=0.135 * sc)
    scope.cylinder(p1, p2, 0.135 * sc, bark, 8, r2=0.105 * sc)
    n_limbs = 13 if dense_broom else 9
    for i in range(n_limbs):
        a = az + i * tau / float(n_limbs) + rng.uniform(-0.20, 0.20)
        el = rng.uniform(0.66, 1.08) if dense_broom else rng.uniform(0.58, 0.98)
        l1 = rng.uniform(1.85, 2.75) * sc
        j1 = (p2[0] + l1 * cos(a) * cos(el), p2[1] + l1 * sin(a) * cos(el), p2[2] + l1 * sin(el))
        scope.cylinder(p2, j1, 0.066 * sc, bark, 7, r2=0.035 * sc)
        for s in (-1, 1):
            a2 = a + s * rng.uniform(0.26, 0.58)
            e2 = rng.uniform(0.46, 0.96) if dense_broom else rng.uniform(0.38, 0.88)
            l2 = rng.uniform(1.40, 2.15) * sc
            j2 = (j1[0] + l2 * cos(a2) * cos(e2), j1[1] + l2 * sin(a2) * cos(e2), j1[2] + l2 * sin(e2))
            scope.cylinder(j1, j2, 0.034 * sc, twig, 5, r2=0.014 * sc)
            for f in (-1, 0, 1):
                a3 = a2 + f * 0.34 + rng.uniform(-0.12, 0.12)
                l3 = rng.uniform(0.95, 1.62) * sc
                j3 = (j2[0] + l3 * cos(a3) * 0.66, j2[1] + l3 * sin(a3) * 0.66, j2[2] + l3 * rng.uniform(0.54, 0.90))
                scope.cylinder(j2, j3, 0.014 * sc, twig_warm, 4, r2=0.006 * sc)
                if f != 0 or dense_broom:
                    a4 = a3 + (f if f != 0 else 0.5) * 0.28
                    l4 = rng.uniform(0.55, 0.98) * sc
                    tip = (j3[0] + l4 * cos(a4) * 0.62, j3[1] + l4 * sin(a4) * 0.62, j3[2] + l4 * rng.uniform(0.50, 0.86))
                    scope.cylinder(j3, tip, 0.0055 * sc, twig_warm, 4, r2=0.0025 * sc)


def _escooter_and_bike(root, green_mat, silver_mat, rubber, x_scoot, x_bike, y):
    """Parked green electric scooter & bicycle on sidewalk in front of the green hoarding (WJ_02_facade)."""
    sc = root.child((x_scoot, y, 0.15), -pi * 0.5)
    for yw in (-0.46, 0.46):
        sc.cylinder((-0.05, yw, 0.20), (0.05, yw, 0.20), 0.20, rubber, 12)
    sc.box((0.0, 0.05, 0.36), (0.28, 0.88, 0.22), green_mat)
    sc.beam((0.0, -0.44, 0.20), (0.0, -0.28, 0.92), 0.05, 0.05, green_mat)
    sc.beam((-0.24, -0.28, 0.94), (0.24, -0.28, 0.94), 0.03, 0.03, silver_mat)
    sc.box((0.0, 0.22, 0.58), (0.26, 0.44, 0.10), rubber)

    bk = root.child((x_bike, y - 0.35, 0.15), -1.2)
    for yw in (-0.46, 0.46):
        for i in range(12):
            a0, a1 = i * tau / 12.0, (i + 1) * tau / 12.0
            r = 0.28
            bk.cylinder((0.0, yw + r * cos(a0), r + r * sin(a0)), (0.0, yw + r * cos(a1), r + r * sin(a1)), 0.022, rubber, 5)
    bk.beam((0.0, -0.46, 0.28), (0.0, -0.30, 0.86), 0.028, 0.028, silver_mat)
    bk.beam((0.0, -0.32, 0.74), (0.0, 0.08, 0.36), 0.032, 0.032, silver_mat)
    bk.beam((0.0, 0.08, 0.36), (0.0, 0.46, 0.28), 0.028, 0.028, silver_mat)


def build_env(ir, root):
    """Build layered winter street trees in front of green hoarding, white avenue lamps, and corner props."""
    rng = Random(92007)
    white_pole = ir.mat("WG_E_WhitePole", "#eceee9", kind="paint", rough=0.30, metal=0.20)
    galv = ir.mat("WG_E_Galv", "#b6bcc2", kind="metal", rough=0.34, metal=0.68)
    dark_trim = ir.mat("WG_E_DarkTrim", "#2b3036", kind="metal", rough=0.44, metal=0.50)
    lamp_emit = ir.mat("WG_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    sign_blue = ir.mat("WG_E_SignBlue", "#1c57a6", kind="paint", rough=0.32)
    bark = ir.mat("WG_E_Bark", "#6a6054", rough=0.88)
    twig = ir.mat("WG_E_Twig", "#96876f", rough=0.82)
    twig_warm = ir.mat("WG_E_TwigGold", "#bba783", rough=0.78)  # Sunlit pale-tan winter twigs in WJ_02_facade!
    twig_ochre = ir.mat("WG_E_TwigOchre", "#c49f68", rough=0.80)  # Golden-ochre corner willow twigs
    soil = ir.mat("WG_E_Soil", "#463e33", rough=0.94)
    kerb = ir.mat("WG_E_Kerb", "#929089", rough=0.78)
    hedge_mat = ir.mat("WG_E_Hedge", "#56613e", kind="leaf", rough=0.78)
    scoot_green = ir.mat("WG_E_ScootGreen", "#2e7d47", kind="paint", rough=0.32)
    rubber = ir.mat("WG_E_Rubber", "#202224", rough=0.78)

    # 1. Prominent foreground-right white avenue lamppost at (26.2, 12.4) + corridor lampposts
    _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, 26.2, 12.4, z0=0.18)
    for lx_l in (66.0, 106.0, 148.0, 188.0):
        _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, lx_l, 12.4, z0=0.18)
        _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, lx_l - 14.0, -8.8, z0=0.15)
    for ly_b in (34.0, 72.0, 112.0, 152.0):
        _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, 5.2, ly_b, z0=0.15, yaw=pi * 0.5)

    # 2. Corner traffic guide sign, parked green e-scooter & bike, and corner shrub + golden-ochre winter cluster (WJ_02_facade!)
    _corner_guide_sign(root, galv, sign_blue, white_pole, 15.8, 18.8)
    _escooter_and_bike(root, scoot_green, galv, rubber, 19.6, 15.2, 19.2)
    for k in range(5):
        root.box((16.5 + k * 0.55, 20.8, 0.42), (0.62, 0.85, 0.54), hedge_mat, local_yaw=0.1 * k)
    # Rounded evergreen shrub mound & warm golden-ochre winter willow behind the corner granite paver pallets (WJ_02_facade left-center)
    for bx, by, bw, bd, bh in ((5.8, 25.8, 2.2, 1.8, 1.15), (6.5, 26.8, 1.7, 1.5, 1.55), (7.4, 25.9, 1.5, 1.4, 0.95)):
        root.box((bx, by, 0.15 + 0.5 * bh), (bw, bd, bh), hedge_mat, local_yaw=0.28)
    _lacy_winter_tree(root.child((6.6, 29.2, 0.15)), Random(92051), bark, twig_warm, twig_ochre, soil, kerb, scale=1.08, with_pit=False, dense_broom=True)
    _lacy_winter_tree(root.child((8.4, 32.5, 0.15)), Random(92052), bark, twig_warm, twig_ochre, soil, kerb, scale=0.96, with_pit=False, dense_broom=True)

    # 3. Signature #2 Outer Layer: Dense sunlit broom-crown winter street trees layered IN FRONT OF the ly=22.2 green hoarding!
    ne_trees = (22.2, 29.8, 38.0, 46.5, 55.5, 64.5, 74.0, 84.0, 95.0, 108.0, 122.0, 138.0, 156.0)
    for idx, tx in enumerate(ne_trees):
        sc = 1.10 if idx < 4 else rng.uniform(0.94, 1.05)
        _lacy_winter_tree(root.child((tx, 19.1, 0.15)), Random(92020 + idx), bark, twig, twig_warm, soil, kerb, scale=sc, dense_broom=(idx < 5))

    # NE branch-street winter trees framing the cross-street on the left of WJ_02_facade all the way up the corridor
    for idx, ty in enumerate((28.5, 39.0, 51.0, 64.0, 78.0, 94.0, 112.0, 132.0, 152.0, 172.0)):
        _lacy_winter_tree(root.child((7.2, ty, 0.15)), Random(92060 + idx), bark, twig, twig_ochre if idx < 3 else twig_warm, soil, kerb, scale=0.94)
        _lacy_winter_tree(root.child((-19.4, ty + 4.0, 0.15)), Random(92090 + idx), bark, twig, twig_warm, soil, kerb, scale=0.96)
    # SW-side avenue trees (WJ_02_axis right side)
    for idx, tx in enumerate(range(14, 175, 11)):
        _lacy_winter_tree(root.child((float(tx), -9.2, 0.15)), Random(92130 + idx), bark, twig, twig_warm, soil, kerb, scale=0.98)


# ---------------------------------------------------------------------------
# Vehicles (Parked White Black-Roof SUV + Bright Metallic-Blue SUV + Street Fleet)
# ---------------------------------------------------------------------------

def _veh_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("white", "#f0efe9", 0.21, 0.14, "paint"),
        ("blue", "#1e62b5", 0.21, 0.44, "paint"),
        ("black", "#1a1e24", 0.19, 0.38, "paint"),
        ("silver", "#c3c7cb", 0.25, 0.48, "paint"),
        ("delivery_blue", "#2884c8", 0.32, 0.10, "paint"),
        ("rubber", "#1e2022", 0.78, 0.02, "plain"),
        ("liner", "#15181c", 0.46, 0.08, "plain"),
        ("alloy", "#a0a6ac", 0.28, 0.72, "metal"),
        ("chrome", "#d8dee2", 0.16, 0.82, "metal"),
        ("headlamp", "#eef4f8", 0.09, 0.35, "plain"),
        ("taillamp", "#c4221e", 0.16, 0.12, "paint"),
        ("plate", "#214b8a", 0.34, 0.12, "paint"),
        ("seat", "#282e35", 0.68, 0.03, "plain"),
    ):
        p[name] = ir.mat("WG_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("WG_T_glass", "#1d2f39", kind="glass", rough=0.08, metal=0.08)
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


def _suv_or_car(scope, m, paint, *, suv=True, black_roof=False):
    w = 0.93 if suv else 0.90
    half = 2.32 if suv else 2.30
    r_w = 0.355 if suv else 0.325
    z_sill = 0.20 if suv else 0.16
    z_belt = 0.97 if suv else 0.88
    z_top = 1.68 if suv else 1.45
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
            (z_belt - 0.05, w - 0.03, -half + 0.20, half - 0.05, 0.28),
            (z_belt + 0.05, w - 0.06, hood_y, half - 0.08, 0.22),
        ),
    )
    scope.box((0.0, 0.22, z_belt + 0.16), (2.0 * (w - 0.22), 1.55, 0.34), m["seat"])
    _shell(scope, m["glass"], ((z_belt + 0.04, w - 0.08, hood_y, rear_c, 0.17), (z_top - 0.055, w - 0.18, -0.40, roof_r, 0.16)))
    roof_mat = m["black"] if black_roof else paint
    _shell(scope, roof_mat, ((z_top - 0.065, w - 0.17, -0.43, roof_r + 0.03, 0.16), (z_top, w - 0.26, -0.30, roof_r - 0.10, 0.12)))
    for side in (-1, 1):
        p_mat = m["black"] if black_roof else paint
        scope.beam((side * (w - 0.08), hood_y + 0.04, z_belt + 0.05), (side * (w - 0.175), -0.40, z_top - 0.05), 0.08, 0.08, p_mat)
        scope.beam((side * (w - 0.08), 0.30, z_belt + 0.05), (side * (w - 0.175), 0.28, z_top - 0.05), 0.09, 0.07, m["liner"])
        scope.beam((side * (w - 0.08), rear_c - 0.06, z_belt + 0.05), (side * (w - 0.175), roof_r - 0.04, z_top - 0.05), 0.11, 0.10, p_mat)
        scope.beam((side * 0.42, -half + 0.06, z_belt - 0.20), (side * (w - 0.08), -half + 0.24, z_belt - 0.12), 0.09, 0.11, m["headlamp"])
        scope.box((side * (w - 0.24), half - 0.04, z_belt - 0.08), (0.34, 0.08, 0.15 if not suv else 0.24), m["taillamp"])
    scope.box((0.0, -half + 0.03, z_belt - 0.22), (0.82, 0.06, 0.18), m["liner"])
    for end_s, yo in ((-1, -half + 0.012), (1, half + 0.005)):
        scope.box((0.0, yo, z_sill + 0.19), (0.42, 0.03, 0.13), m["plate"])


def build_traffic(ir, root):
    """Place parked white & bright-blue SUVs in the NE auxiliary bay (WJ_02_facade) + street traffic."""
    m = _veh_palette(ir)
    # 1. Foreground-right NE auxiliary parking bay (facing NW -X -> yaw = -pi/2, exact match to WJ_02_facade!):
    _suv_or_car(root.child((24.6, 15.2, 0.0), -pi * 0.5), m, m["white"], suv=True, black_roof=True)
    _suv_or_car(root.child((32.8, 15.2, 0.0), -pi * 0.5), m, m["blue"], suv=True)
    _suv_or_car(root.child((41.2, 15.2, 0.0), -pi * 0.5), m, m["black"], suv=False)
    _suv_or_car(root.child((49.6, 15.2, 0.0), -pi * 0.5), m, m["black"], suv=True)

    # 2. NE cross-street branch vehicles on the left of WJ_02_facade (driving NE +Y -> yaw = pi)
    _suv_or_car(root.child((-10.5, 42.0, 0.0), pi), m, m["white"], suv=True)
    _suv_or_car(root.child((-10.8, 68.0, 0.0), pi), m, m["silver"], suv=False)

    # 3. Hongtai East St main carriageway & SW parking (WJ_02_axis)
    _suv_or_car(root.child((62.0, -3.2, 0.0), pi * 0.5), m, m["black"], suv=False)
    _suv_or_car(root.child((38.0, -11.4, 0.15), -pi * 0.5), m, m["white"], suv=True)
    _suv_or_car(root.child((48.5, -11.4, 0.15), -pi * 0.5), m, m["white"], suv=True)
