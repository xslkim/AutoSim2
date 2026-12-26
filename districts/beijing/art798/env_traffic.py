"""Winter trees, gallery hedges, signage, and alley traffic for BJ03 C01 art798.

All coordinates are in the art798 local metric ENU frame:
  origin = (2894.0, 8257.0, 0.0), rotation_deg = 0.0
  Safe local bounds: lx in [-175.0, +96.0], ly in [-75.0, +230.0].
"""

from math import cos, pi, sin, sqrt, tau
from random import Random


def _winter_tree(scope, rng, bark, twig, soil, kerb, *, tall=1.0, lean_x=0.0, sparse_leaf=None):
    """Multi-order winter deciduous tree (Sophora/ash) matching ART_03 January canopy."""
    scope.box((0.0, 0.0, 0.158), (1.18, 1.18, 0.018), soil)
    for side in (-1.0, 1.0):
        scope.box((side * 0.62, 0.0, 0.18), (0.09, 1.32, 0.06), kerb)
        scope.box((0.0, side * 0.62, 0.18), (1.15, 0.09, 0.06), kerb)

    sc = tall * rng.uniform(0.90, 1.14)
    az = rng.random() * tau
    p0 = (0.0, 0.0, 0.16)
    p1 = (0.06 * cos(az) + 0.18 * lean_x, 0.06 * sin(az), 1.25 * sc)
    p2 = (0.14 * cos(az) + 0.42 * lean_x, 0.14 * sin(az), rng.uniform(2.65, 3.25) * sc)
    scope.cylinder(p0, p1, 0.21 * sc, bark, 10, r2=0.165 * sc)
    scope.cylinder(p1, p2, 0.165 * sc, bark, 9, r2=0.125 * sc)
    for k in range(4):
        ra = az + k * tau / 4.0 + rng.uniform(-0.25, 0.25)
        scope.cylinder(
            (0.36 * cos(ra), 0.36 * sin(ra), 0.17),
            (0.05 * cos(ra), 0.05 * sin(ra), 0.36),
            0.035 * sc,
            bark,
            5,
            r2=0.075 * sc,
        )

    n_limbs = 6
    for i in range(n_limbs):
        ang = az + i * (tau / n_limbs) + rng.uniform(-0.28, 0.28)
        elev = rng.uniform(0.55, 0.92)
        len1 = rng.uniform(1.85, 2.85) * sc
        j1 = (
            p2[0] + len1 * cos(ang) * cos(elev) + 0.35 * lean_x,
            p2[1] + len1 * sin(ang) * cos(elev),
            p2[2] + len1 * sin(elev),
        )
        scope.cylinder(p2, j1, 0.095 * sc, bark, 7, r2=0.055 * sc)
        for s in (-1, 1):
            ang2 = ang + s * rng.uniform(0.34, 0.78)
            elev2 = rng.uniform(0.28, 0.78)
            len2 = rng.uniform(1.35, 2.25) * sc
            j2 = (
                j1[0] + len2 * cos(ang2) * cos(elev2) + 0.22 * lean_x,
                j1[1] + len2 * sin(ang2) * cos(elev2),
                j1[2] + len2 * sin(elev2),
            )
            scope.cylinder(j1, j2, 0.052 * sc, twig, 6, r2=0.024 * sc)
            for t in (-1, 0, 1):
                ang3 = ang2 + t * 0.46 + rng.uniform(-0.18, 0.18)
                elev3 = rng.uniform(-0.08, 0.58)
                len3 = rng.uniform(0.85, 1.55) * sc
                tip = (
                    j2[0] + len3 * cos(ang3) * cos(elev3),
                    j2[1] + len3 * sin(ang3) * cos(elev3),
                    j2[2] + len3 * sin(elev3),
                )
                scope.cylinder(j2, tip, 0.021 * sc, twig, 5, r2=0.007 * sc)
                if sparse_leaf is not None and rng.random() < 0.28:
                    scope.box(tip, (0.22 * sc, 0.18 * sc, 0.14 * sc), sparse_leaf, local_yaw=ang3)


def _boxwood_hedge_run(scope, rng, hedge_mats, soil, curb, y0, y1, x_center=4.92, z_base=0.15):
    """Trimmed wintergreen boxwood hedge row with woody stems and irregular top tufts."""
    length = y1 - y0
    ym = 0.5 * (y0 + y1)
    scope.box((x_center, ym, z_base + 0.03), (0.82, length + 0.12, 0.06), curb)
    scope.box((x_center, ym, z_base + 0.065), (0.68, length - 0.04, 0.02), soil)
    steps = max(2, int(round(length / 0.85)))
    seg_l = length / steps
    for k in range(steps):
        yc = y0 + (k + 0.5) * seg_l
        h = rng.uniform(0.68, 0.77)
        w = rng.uniform(0.66, 0.74)
        mat = hedge_mats[(k + rng.randrange(2)) % len(hedge_mats)]
        scope.box((x_center + rng.uniform(-0.02, 0.02), yc, z_base + 0.07 + 0.5 * h), (w, seg_l * 0.97, h), mat)
        for t in range(3):
            tx = x_center + rng.uniform(-0.22, 0.22)
            ty = yc + rng.uniform(-0.32 * seg_l, 0.32 * seg_l)
            tz = z_base + 0.07 + h + rng.uniform(-0.04, 0.05)
            scope.box(
                (tx, ty, tz),
                (rng.uniform(0.24, 0.38), rng.uniform(0.26, 0.42), rng.uniform(0.10, 0.16)),
                hedge_mats[(k + t + 1) % len(hedge_mats)],
                local_yaw=rng.uniform(-0.4, 0.4),
            )


def _no_parking_sign(root, pole_mat, blue_mat, red_mat, white_mat, x, y, z0=0.16):
    """Corner traffic regulatory sign matching the blue/red post at the plaza corner."""
    s = root.child((x, y, z0))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.28), 0.028, pole_mat, 10)
    s.box((0.0, 0.0, 0.02), (0.16, 0.16, 0.04), pole_mat)
    # Upper rectangular/square sign plate facing South-Southeast toward oncoming drivers
    plate = s.child((0.0, -0.035, 2.02), -0.22)
    plate.box((0.0, 0.015, 0.0), (0.52, 0.018, 0.62), white_mat)
    plate.box((0.0, -0.002, 0.08), (0.48, 0.014, 0.42), blue_mat)
    plate.box((0.0, -0.004, -0.19), (0.48, 0.014, 0.12), blue_mat)
    # Red no-parking ring + slash inside blue panel
    plate.cylinder((0.0, -0.006, 0.09), (0.0, -0.016, 0.09), 0.155, red_mat, 20)
    plate.cylinder((0.0, -0.017, 0.09), (0.0, -0.022, 0.09), 0.112, blue_mat, 20)
    plate.beam((-0.095, -0.024, 0.185), (0.095, -0.024, -0.005), 0.034, 0.012, red_mat)


def _aframe_chalkboard(root, wood_mat, dark_mat, chalk_mat, x, y, z0=0.15, yaw=0.0):
    """Gallery sidewalk wooden A-frame menu/exhibition board next to east hedge."""
    b = root.child((x, y, z0), yaw)
    for side, tilt in ((-1.0, 0.13), (1.0, -0.13)):
        y_top = 0.0
        y_bot = side * 0.22
        for sx in (-0.26, 0.26):
            b.beam((sx, y_bot, 0.0), (sx, y_top, 0.96), 0.036, 0.032, wood_mat)
        b.box((0.0, 0.5 * (y_bot + y_top), 0.54), (0.50, 0.024, 0.68), wood_mat)
        b.box((0.0, 0.5 * (y_bot + y_top) + side * 0.014, 0.55), (0.43, 0.012, 0.58), dark_mat)
        for row in range(3):
            b.box((0.0, 0.5 * (y_bot + y_top) + side * 0.022, 0.70 - row * 0.14), (0.31 - row * 0.04, 0.008, 0.035), chalk_mat)


def _alley_lamp(root, dark_steel, lamp_mat, x, y, side=1.0):
    """Industrial dark steel streetlamp pole along 798 alley/road."""
    p = root.child((x, y, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.85), 0.095, dark_steel, 10, r2=0.078)
    p.cylinder((0.0, 0.0, 0.85), (0.0, 0.0, 6.20), 0.068, dark_steel, 10, r2=0.048)
    p.beam((0.0, 0.0, 6.05), (side * 1.15, 0.0, 6.38), 0.055, 0.055, dark_steel)
    p.box((side * 1.24, 0.0, 6.36), (0.46, 0.24, 0.09), dark_steel)
    p.box((side * 1.24, 0.0, 6.305), (0.38, 0.18, 0.024), lamp_mat)


def _art_sculpture(root, red_steel, dark_base, x, y, z0=0.16):
    """Contemporary folded geometric steel sculpture on west forecourt edge (798 motif)."""
    s = root.child((x, y, z0), 0.35)
    s.box((0.0, 0.0, 0.14), (1.35, 1.15, 0.28), dark_base)
    s.beam((-0.32, -0.18, 0.28), (0.14, 0.12, 1.65), 0.24, 0.18, red_steel)
    s.beam((0.14, 0.12, 1.55), (-0.28, 0.26, 2.58), 0.22, 0.16, red_steel)
    s.beam((-0.24, 0.22, 2.48), (0.36, -0.16, 3.05), 0.18, 0.14, red_steel)
    s.cylinder((0.05, 0.02, 1.72), (0.05, 0.02, 1.92), 0.34, red_steel, 18)


def _overhanging_winter_canopy(root, bark, twig):
    """Tall winter Sophora south-west of Main camera extending fine bare twigs into upper-left sky."""
    rng = Random(79899)
    t = root.child((-7.2, -1.8, 0.0))
    t.cylinder((0.0, 0.0, 0.15), (0.18, 0.35, 1.85), 0.24, bark, 10, r2=0.19)
    t.cylinder((0.18, 0.35, 1.85), (0.45, 1.10, 3.85), 0.19, bark, 9, r2=0.135)
    # Three overarching limbs reaching North-Northeast into lx=[-9.0,-3.6], ly=[4.2,8.8], Z=[5.4,7.6]
    main_targets = (
        (-1.10, 5.80, 6.35),
        (1.25, 6.95, 6.05),
        (2.65, 7.60, 6.55),
        (-2.20, 4.40, 6.80),
    )
    fork_base = (0.45, 1.10, 3.85)
    for idx, (tx, ty, tz) in enumerate(main_targets):
        mid = (
            0.5 * (fork_base[0] + tx) + rng.uniform(-0.18, 0.18),
            0.5 * (fork_base[1] + ty),
            0.5 * (fork_base[2] + tz) + 0.38,
        )
        t.cylinder(fork_base, mid, 0.095, bark, 7, r2=0.058)
        t.cylinder(mid, (tx, ty, tz), 0.058, twig, 6, r2=0.028)
        for sub in range(5):
            ang = -0.55 + sub * 0.30 + rng.uniform(-0.10, 0.10)
            ln = rng.uniform(1.15, 2.05)
            dz = rng.uniform(-0.32, 0.48)
            p_sub = (tx + ln * sin(ang), ty + ln * cos(ang), tz + dz)
            t.cylinder((tx, ty, tz), p_sub, 0.024, twig, 5, r2=0.009)
            for fine in (-1, 1):
                fa = ang + fine * rng.uniform(0.28, 0.56)
                fl = rng.uniform(0.65, 1.20)
                p_tip = (p_sub[0] + fl * sin(fa), p_sub[1] + fl * cos(fa), p_sub[2] + rng.uniform(-0.28, 0.24))
                t.cylinder(p_sub, p_tip, 0.009, twig, 4, r2=0.004)


def build_env(ir, root):
    """Build fixed-seed winter trees, trimmed hedges, signage, lamps, and art props."""
    rng = Random(79801)
    bark = ir.mat("A798_E_Bark", "#584e43", rough=0.90)
    twig = ir.mat("A798_E_Twig", "#4a4239", rough=0.86)
    soil = ir.mat("A798_E_Soil", "#453c31", rough=0.95)
    kerb = ir.mat("A798_E_PitKerb", "#8e8b84", rough=0.78)
    hedges = [
        ir.mat("A798_E_Hedge0", "#2f4726", kind="leaf", rough=0.74),
        ir.mat("A798_E_Hedge1", "#3b562d", kind="leaf", rough=0.72),
        ir.mat("A798_E_Hedge2", "#486334", kind="leaf", rough=0.75),
    ]
    pine_leaf = ir.mat("A798_E_DryLeaf", "#5b5338", kind="leaf", rough=0.78)
    pole_white = ir.mat("A798_E_SignPole", "#dcdede", kind="metal", rough=0.36, metal=0.35)
    sign_blue = ir.mat("A798_E_SignBlue", "#1f56a6", kind="paint", rough=0.34)
    sign_red = ir.mat("A798_E_SignRed", "#c72c28", kind="paint", rough=0.34)
    sign_white = ir.mat("A798_E_SignWhite", "#f0efe9", kind="paint", rough=0.38)
    wood = ir.mat("A798_E_Wood", "#6f4c32", rough=0.72)
    slate = ir.mat("A798_E_ChalkBg", "#232629", rough=0.82)
    chalk = ir.mat("A798_E_Chalk", "#e3dfd4", rough=0.76)
    dark_steel = ir.mat("A798_E_DarkSteel", "#2f3438", kind="metal", rough=0.42, metal=0.58)
    lamp_emit = ir.mat("A798_E_Lamp", "#f4ebd2", rough=0.28, emit=0.65)
    sculp_orange = ir.mat("A798_E_Sculpt", "#c9482b", kind="paint", rough=0.33, metal=0.18)
    plinth_dark = ir.mat("A798_E_Plinth", "#3b3a38", rough=0.76)

    # 1. Trimmed boxwood hedges along the east sidewalk of the narrow N-S alley (broken by entry gap)
    _boxwood_hedge_run(root, rng, hedges, soil, kerb, 5.8, 14.2, x_center=4.90, z_base=0.15)
    _boxwood_hedge_run(root, rng, hedges, soil, kerb, 16.4, 29.5, x_center=4.90, z_base=0.15)
    _aframe_chalkboard(root, wood, slate, chalk, 5.05, 15.25, z_base if False else 0.15, yaw=-0.38)

    # 2. Corner No-Parking sign at the SE tip of the brick forecourt plaza
    _no_parking_sign(root, pole_white, sign_blue, sign_red, sign_white, -3.32, 18.05, z0=0.16)

    # 3. Foreground/overhead & alley winter deciduous trees (fixed seed, multi-branch bare/winter crowns)
    # Overhanging winter tree behind SW camera framing upper-left sky with delicate bare twigs
    _overhanging_winter_canopy(root, bark, twig)
    _winter_tree(root.child((-30.5, 8.5, 0.01)), Random(79812), bark, twig, soil, kerb, tall=1.15, lean_x=0.15)
    # Mid- and far-alley street trees framing the N-S narrow alley vista (matching ART_03 mid-ground canopy)
    alley_trees = (
        (4.95, 36.5, 1.16, -0.25),
        (4.95, 52.0, 1.24, -0.28),
        (-3.55, 64.0, 1.08, 0.20),
        (4.95, 74.0, 1.18, -0.22),
        (-3.55, 92.0, 1.14, 0.18),
        (4.95, 104.0, 1.20, -0.20),
        (4.95, 132.0, 1.15, -0.15),
        (-3.55, 146.0, 1.12, 0.16),
    )
    for idx, (tx, ty, sc, lx_bias) in enumerate(alley_trees):
        _winter_tree(
            root.child((tx, ty, 0.0)),
            Random(79820 + idx),
            bark,
            twig,
            soil,
            kerb,
            tall=sc,
            lean_x=lx_bias,
            sparse_leaf=pine_leaf if idx % 3 == 1 else None,
        )
    # E-W 706 North 1st St trees extending east and west
    for idx, (tx, ty) in enumerate(((-44.0, -13.2), (-24.0, -13.2), (16.5, -13.2), (38.0, -13.2), (22.0, 2.6))):
        _winter_tree(root.child((tx, ty, 0.0)), Random(79850 + idx), bark, twig, soil, kerb, tall=1.08)

    # 4. Industrial alley streetlamps & gallery art sculpture on far west forecourt
    for ly_lamp in (31.5, 61.0, 96.0, 136.0):
        _alley_lamp(root, dark_steel, lamp_emit, 4.72, ly_lamp, side=-1.0)
    for lx_lamp in (-38.0, -14.0, 24.0, 52.0):
        p = root.child((lx_lamp, -12.6, 0.0), pi * 0.5)
        _alley_lamp(p, dark_steel, lamp_emit, 0.0, 0.0, side=-1.0)
    _art_sculpture(root, sculp_orange, plinth_dark, -29.8, 12.6, z0=0.16)


# ---------------------------------------------------------------------------
# Traffic & Pedestrians (grounded at Z=0.0 roadway / Z=0.15..0.16 sidewalk/plaza)
# Local vehicle frame: nose faces -Y at yaw=0.0, +Y at yaw=pi.
# ---------------------------------------------------------------------------

def _car_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("white", "#eeede8", 0.24, 0.14, "paint"),
        ("silver", "#c5c8ca", 0.27, 0.45, "paint"),
        ("slate", "#3c4650", 0.26, 0.38, "paint"),
        ("van_white", "#e5e4de", 0.32, 0.10, "paint"),
        ("rubber", "#1f2022", 0.78, 0.02, "plain"),
        ("liner", "#16191d", 0.48, 0.08, "plain"),
        ("alloy", "#9aa0a5", 0.32, 0.68, "metal"),
        ("chrome", "#cfd5d9", 0.18, 0.78, "metal"),
        ("grille", "#23272b", 0.44, 0.25, "metal"),
        ("headlamp", "#e7eef2", 0.12, 0.35, "plain"),
        ("taillamp", "#b82420", 0.18, 0.12, "paint"),
        ("amber", "#df7a20", 0.22, 0.14, "paint"),
        ("plate", "#244c8a", 0.34, 0.12, "paint"),
        ("seat", "#2a3036", 0.68, 0.03, "plain"),
        ("skin", "#c28c6c", 0.64, 0.0, "plain"),
        ("coat_dark", "#252b34", 0.78, 0.0, "plain"),
        ("coat_olive", "#4e5948", 0.76, 0.0, "plain"),
        ("coat_camel", "#9b7b5b", 0.75, 0.0, "plain"),
        ("coat_red", "#8d342e", 0.74, 0.0, "plain"),
        ("denim", "#364354", 0.80, 0.0, "plain"),
        ("hair", "#231e1c", 0.60, 0.0, "plain"),
    ):
        p[name] = ir.mat("A798_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("A798_T_glass", "#23343d", kind="glass", rough=0.08, metal=0.08)
    return p


def _shell(scope, mat, rows, corners=4):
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


def _grounded_wheel(scope, m, x_out, y_axle, radius, width=0.215, side=1):
    """Grounded wheel whose bottom contact patch touches Z = 0.000 m cleanly."""
    n = 24
    angles = sorted([tau * i / n for i in range(n)] + [1.5 * pi - 0.13, 1.5 * pi + 0.13])
    n = len(angles)

    def pt(a, rho, recess):
        return side * (x_out - recess), y_axle + rho * cos(a), max(0.0, radius - 0.004 + rho * sin(a))

    profile = ((0.62, 1.0), (0.90, 1.02), (1.0, 0.82), (1.0, 0.18), (0.90, 0.02), (0.62, 0.03))
    pts = [pt(a, radius * rr, gap * width) for rr, gap in profile for a in angles]
    faces = []
    for j in range(len(profile) - 1):
        for k in range(n):
            a = j * n + k
            c = j * n + (k + 1) % n
            f = (a, c, c + n, a + n)
            faces.append(f if side > 0 else f[::-1])
    scope.mesh(pts, faces, m["rubber"], smooth=True)
    scope.cylinder(pt(0.0, 0.0, width * 0.88), pt(0.0, 0.0, 0.02), radius * 0.58, m["alloy"], 16)
    scope.cylinder(pt(0.0, 0.0, 0.022), pt(0.0, 0.0, 0.004), radius * 0.22, m["chrome"], 12)
    for sp in range(5):
        sa = sp * tau / 5.0 + 0.2 * y_axle
        scope.beam(pt(sa, radius * 0.18, 0.014), pt(sa, radius * 0.54, 0.018), 0.036, 0.020, m["chrome"])


def _vehicle(scope, m, body_mat, *, kind="suv"):
    """Grounded passenger SUV, sedan, or service minibus with separate glass & cabin."""
    if kind == "suv":
        w, half, r_w, z_sill, z_belt, z_top = 0.91, 2.28, 0.355, 0.21, 0.96, 1.68
        axles = (-1.36, 1.34)
        hood_y, cabin_f, cabin_r, roof_f, roof_r = -1.24, -0.52, 1.98, -0.32, 1.72
    elif kind == "van":
        w, half, r_w, z_sill, z_belt, z_top = 0.86, 2.18, 0.315, 0.19, 0.98, 1.88
        axles = (-1.28, 1.26)
        hood_y, cabin_f, cabin_r, roof_f, roof_r = -1.72, -1.35, 2.08, -1.18, 1.96
    else:
        w, half, r_w, z_sill, z_belt, z_top = 0.89, 2.24, 0.322, 0.16, 0.86, 1.46
        axles = (-1.34, 1.31)
        hood_y, cabin_f, cabin_r, roof_f, roof_r = -1.18, -0.44, 1.58, -0.28, 0.98

    # Underbody chassis & wheel wells
    scope.box((0.0, 0.0, 0.5 * (z_sill + z_belt)), (2.0 * (w - 0.22), 2.0 * half - 0.16, z_belt - z_sill), m["liner"])
    for side in (-1, 1):
        for y_ax in axles:
            _grounded_wheel(scope, m, w - 0.025, y_ax, r_w, side=side)
        # Continuous lower body cladding between and outside wheel arches
        seg_spans = [(-half + 0.08, axles[0] - r_w - 0.06), (axles[0] + r_w + 0.06, axles[1] - r_w - 0.06), (axles[1] + r_w + 0.06, half - 0.08)]
        for ya, yb in seg_spans:
            if yb > ya + 0.04:
                scope.box((side * (w - 0.07), 0.5 * (ya + yb), 0.5 * (z_sill + z_belt)), (0.14, yb - ya, z_belt - z_sill), body_mat)
                if kind == "suv":
                    scope.box((side * (w - 0.055), 0.5 * (ya + yb), z_sill + 0.045), (0.15, yb - ya, 0.09), m["liner"])
        for y_ax in axles:
            scope.box((side * (w - 0.07), y_ax, 0.5 * (r_w * 2.0 + 0.05 + z_belt)), (0.14, 2.0 * r_w + 0.14, max(0.08, z_belt - (2.0 * r_w + 0.05))), body_mat)

    # Bumpers & sculpted aerodynamic front hood/waist shell (rounded nose for SUV & sedan)
    if kind == "suv":
        _shell(
            scope,
            body_mat,
            (
                (z_sill + 0.04, w - 0.08, -half + 0.20, half - 0.12, 0.30),
                (z_sill + 0.22, w - 0.02, -half + 0.04, half - 0.04, 0.34),
                (z_belt - 0.18, w - 0.01, -half + 0.02, half - 0.02, 0.33),
                (z_belt - 0.02, w - 0.03, -half + 0.24, half - 0.06, 0.30),
                (z_belt + 0.07, w - 0.075, hood_y, half - 0.16, 0.22),
            ),
            corners=6,
        )
        # Lower dark matte bumper chin & silver skid trim recessed cleanly into rounded nose
        _shell(
            scope,
            m["liner"],
            (
                (z_sill + 0.02, w - 0.12, -half + 0.15, -half + 0.62, 0.24),
                (z_sill + 0.18, w - 0.09, -half + 0.06, -half + 0.58, 0.26),
            ),
            corners=5,
        )
        scope.box((0.0, -half + 0.07, z_sill + 0.09), (0.82, 0.08, 0.08), m["alloy"])
    else:
        _shell(
            scope,
            body_mat,
            (
                (z_sill + 0.04, w - 0.06, -half + 0.14, half - 0.10, 0.24),
                (z_belt - 0.16, w - 0.01, -half + 0.02, half - 0.02, 0.24),
                (z_belt + 0.02, w - 0.02, -half + 0.14, half - 0.06, 0.24),
                (z_belt + 0.08, w - 0.07, hood_y, half - 0.16, 0.20),
            ),
            corners=5,
        )

    # Interior dark cabin floor + seats behind separate glass greenhouse
    scope.box((0.0, 0.5 * (hood_y + cabin_r) * 0.5, z_belt + 0.18), (2.0 * (w - 0.22), (cabin_r - hood_y) * 0.72, 0.34), m["seat"])
    for sy in (-0.15, 0.78):
        for sx in (-0.38, 0.38):
            scope.box((sx, sy, z_belt + 0.24), (0.42, 0.16, 0.44), m["seat"])
    # Steering wheel & dashboard silhouette visible through SUV windshield
    scope.box((0.0, hood_y + 0.28, z_belt + 0.06), (2.0 * (w - 0.18), 0.38, 0.22), m["liner"])
    scope.cylinder((0.36, hood_y + 0.42, z_belt + 0.16), (0.36, hood_y + 0.48, z_belt + 0.20), 0.15, m["liner"], 14)

    # Separate refractive glass greenhouse (NEVER coplanar with opaque hull)
    _shell(
        scope,
        m["glass"],
        (
            (z_belt + 0.075, w - 0.085, hood_y - 0.02, cabin_r, 0.16),
            (z_top - 0.16, w - 0.14, cabin_f, 0.5 * (cabin_r + roof_r), 0.17),
            (z_top - 0.055, w - 0.19, roof_f, roof_r, 0.16),
        ),
    )
    # Roof cap
    _shell(
        scope,
        body_mat,
        (
            (z_top - 0.065, w - 0.18, roof_f - 0.03, roof_r + 0.03, 0.16),
            (z_top - 0.015, w - 0.22, roof_f + 0.05, roof_r - 0.05, 0.15),
            (z_top, w - 0.30, roof_f + 0.14, roof_r - 0.14, 0.11),
        ),
    )
    if kind == "suv":
        # Sunroof glass inset & roof rails matching the white Honda CR-V in ART_03
        scope.box((0.0, 0.12, z_top + 0.004), (0.78, 0.68, 0.012), m["liner"])
        for side in (-1, 1):
            scope.beam((side * (w - 0.23), roof_f + 0.15, z_top + 0.02), (side * (w - 0.23), roof_r - 0.12, z_top + 0.02), 0.035, 0.032, m["alloy"])

    # A/B/C pillars, mirrors, grille, headlamps, plates
    for side in (-1, 1):
        wx_b = side * (w - 0.08)
        wx_t = side * (w - 0.185)
        scope.beam((wx_b, hood_y + 0.02, z_belt + 0.08), (wx_t, roof_f + 0.02, z_top - 0.05), 0.075, 0.075, body_mat)
        scope.beam((wx_b, 0.34, z_belt + 0.08), (wx_t, 0.32, z_top - 0.05), 0.095, 0.062, m["liner"])
        scope.beam((wx_b, cabin_r - 0.08, z_belt + 0.08), (wx_t, roof_r - 0.04, z_top - 0.05), 0.115, 0.10, body_mat)
        # Wing mirrors
        scope.beam((side * (w - 0.06), hood_y + 0.20, z_belt + 0.08), (side * (w + 0.12), hood_y + 0.23, z_belt + 0.16), 0.045, 0.045, m["liner"])
        scope.box((side * (w + 0.13), hood_y + 0.25, z_belt + 0.17), (0.13, 0.09, 0.11), body_mat)
        # Swept-back wraparound headlamps following curved front fenders + vertical SUV taillamps
        scope.beam(
            (side * 0.42, -half + 0.06, z_belt - 0.17),
            (side * (w - 0.10), -half + 0.22, z_belt - 0.11),
            0.10,
            0.13,
            m["headlamp"],
        )
        scope.beam(
            (side * (w - 0.11), -half + 0.21, z_belt - 0.11),
            (side * (w - 0.03), -half + 0.44, z_belt - 0.07),
            0.07,
            0.11,
            m["headlamp"],
        )
        scope.box((side * (w - 0.26), -half + 0.11, z_sill + 0.13), (0.14, 0.06, 0.06), m["headlamp"])
        scope.box((side * (w - 0.18), half - 0.05, z_belt - 0.05), (0.26, 0.09, 0.16 if kind != "suv" else 0.34), m["taillamp"])

    # V-tapered Honda CR-V style chrome/dark grille & recessed license plates
    for side in (-1, 1):
        scope.beam(
            (0.0, -half + 0.018, z_belt - 0.21),
            (side * 0.42, -half + 0.065, z_belt - 0.15),
            0.06,
            0.16,
            m["grille"],
        )
        for bar, dz in ((0.035, 0.045), (0.0, -0.015)):
            scope.beam(
                (0.0, -half + 0.005, z_belt - 0.18 + dz),
                (side * (0.39 - bar), -half + 0.052, z_belt - 0.13 + dz),
                0.032,
                0.024,
                m["chrome"],
            )
    scope.box((0.0, -half + 0.002, z_belt - 0.17), (0.09, 0.03, 0.08), m["chrome"])
    for end_s, y_off in ((-1, -half + 0.028), (1, half + 0.008)):
        scope.box((0.0, y_off, z_sill + 0.19), (0.42, 0.03, 0.13), m["plate"])


def _cyclist(scope, m):
    """Grounded cyclist riding along the far N-S gallery alley (Z=0.0)."""
    for y_w in (-0.54, 0.54):
        for i in range(16):
            a0 = i * tau / 16.0
            a1 = (i + 1) * tau / 16.0
            r = 0.31
            p0 = (0.0, y_w + r * cos(a0), r + 0.02 + r * sin(a0))
            p1 = (0.0, y_w + r * cos(a1), r + 0.02 + r * sin(a1))
            scope.cylinder(p0, p1, 0.024, m["rubber"], 6)
        scope.cylinder((-0.02, y_w, 0.33), (0.02, y_w, 0.33), 0.04, m["alloy"], 8)
    scope.beam((0.0, -0.54, 0.33), (0.0, -0.34, 0.92), 0.032, 0.032, m["liner"])
    scope.beam((-0.24, -0.36, 0.96), (0.24, -0.36, 0.96), 0.026, 0.026, m["chrome"])
    scope.beam((0.0, -0.34, 0.84), (0.0, 0.12, 0.44), 0.035, 0.035, m["slate"])
    scope.beam((0.0, 0.12, 0.44), (0.0, 0.54, 0.33), 0.03, 0.03, m["slate"])
    scope.beam((0.0, 0.12, 0.44), (0.0, 0.22, 0.86), 0.032, 0.032, m["slate"])
    # Rider torso, legs & head
    for side in (-1, 1):
        scope.cylinder((side * 0.09, 0.16, 0.88), (side * 0.10, -0.02, 0.52), 0.068, m["denim"], 7, r2=0.055)
        scope.cylinder((side * 0.10, -0.02, 0.52), (side * 0.10, 0.06, 0.20), 0.052, m["denim"], 7, r2=0.042)
        scope.cylinder((side * 0.17, 0.04, 1.34), (side * 0.21, -0.34, 0.97), 0.055, m["coat_dark"], 7, r2=0.038)
    _shell(scope, m["coat_dark"], ((0.84, 0.17, -0.06, 0.26, 0.07), (1.16, 0.19, -0.10, 0.22, 0.08), (1.38, 0.16, -0.08, 0.16, 0.07)), 3)
    _shell(scope, m["skin"], ((1.43, 0.07, -0.08, 0.06, 0.05), (1.56, 0.08, -0.09, 0.07, 0.06)), 3)
    _shell(scope, m["hair"], ((1.52, 0.085, -0.06, 0.08, 0.05), (1.61, 0.075, -0.08, 0.06, 0.05)), 3)


def _pedestrian(scope, m, idx, scale, coat_key):
    """Grounded winter gallery visitor with planted shoes (sole bottom Z = 0.0 in scope)."""
    coat = m[coat_key]
    pants = m["denim" if idx % 2 == 0 else "coat_dark"]
    stride = 0.07 * (1 if idx % 2 else -1)
    for side in (-1, 1):
        sy = side * stride
        # Shoe sole planted flat at Z=0.00..0.085
        scope.box((scale * side * 0.105, scale * (sy - 0.04), scale * 0.042), (scale * 0.105, scale * 0.24, scale * 0.084), m["rubber"])
        scope.cylinder(
            (scale * side * 0.10, scale * sy, scale * 0.084),
            (scale * side * 0.095, scale * (0.5 * sy), scale * 0.48),
            scale * 0.055,
            pants,
            8,
            r2=scale * 0.072,
        )
        scope.cylinder(
            (scale * side * 0.095, scale * (0.5 * sy), scale * 0.48),
            (scale * side * 0.09, 0.0, scale * 0.88),
            scale * 0.074,
            pants,
            8,
            r2=scale * 0.092,
        )
        sh = (scale * side * 0.185, 0.0, scale * 1.35)
        el = (scale * side * 0.225, scale * (-0.04 * side), scale * 1.08)
        hd = (scale * side * 0.21, scale * (-0.11 if side > 0 else 0.03), scale * 0.84)
        scope.cylinder(sh, el, scale * 0.068, coat, 7, r2=scale * 0.052)
        scope.cylinder(el, hd, scale * 0.050, coat, 7, r2=scale * 0.036)
        scope.cylinder(hd, (hd[0], hd[1] - 0.02, hd[2] - 0.06 * scale), scale * 0.034, m["skin"], 6)

    _shell(
        scope,
        coat,
        [
            tuple(scale * v for v in row)
            for row in (
                (0.78, 0.195, -0.13, 0.13, 0.08),
                (1.04, 0.185, -0.14, 0.12, 0.08),
                (1.34, 0.215, -0.15, 0.11, 0.09),
                (1.43, 0.09, -0.09, 0.06, 0.05),
            )
        ],
        3,
    )
    _shell(
        scope,
        m["skin"],
        [
            tuple(scale * v for v in row)
            for row in (
                (1.46, 0.065, -0.11, 0.03, 0.045),
                (1.56, 0.082, -0.12, 0.05, 0.065),
                (1.65, 0.068, -0.10, 0.03, 0.05),
            )
        ],
        3,
    )
    _shell(
        scope,
        m["hair"],
        [
            tuple(scale * v for v in row)
            for row in (
                (1.58, 0.088, -0.05, 0.065, 0.045),
                (1.67, 0.078, -0.11, 0.045, 0.055),
            )
        ],
        3,
    )


def build_traffic(ir, root):
    """Place grounded alley vehicles, cyclist, and visitors matching ART_03 without occluding the landmark."""
    m = _car_palette(ir)
    # 1. Foreground-right white compact SUV on the narrow N-S alley behind the ly=7.15 speed bump
    _vehicle(root.child((1.58, 11.55, 0.0), -0.03), m, m["white"], kind="suv")
    # 2. Mid-alley parked white sedan on the east side behind the SUV (facing South)
    _vehicle(root.child((2.42, 25.4, 0.0), 0.0), m, m["white"], kind="sedan")
    # 3. Two far-north white service vans in the narrow N-S alley matching ART_03 vanishing vista
    _vehicle(root.child((1.85, 58.0, 0.0), 0.0), m, m["van_white"], kind="van")
    _vehicle(root.child((-1.35, 73.5, 0.0), pi), m, m["van_white"], kind="van")
    # 4. Parked vehicles along E-W 706 North 1st St outside main gable sightline
    _vehicle(root.child((-34.5, -8.8, 0.0), pi * 0.5), m, m["slate"], kind="sedan")
    _vehicle(root.child((28.0, -3.2, 0.0), -pi * 0.5), m, m["silver"], kind="sedan")

    # 5. Mid-far cyclist in the narrow N-S alley
    _cyclist(root.child((0.45, 40.5, 0.0), 0.0), m)

    # 6. Grounded gallery visitors (kept clear of the perforated brick screen wall!)
    visitors = (
        (-18.6, 16.4, 0.16, 2.55, 1.00, "coat_camel"),
        (-17.4, 15.8, 0.16, 2.85, 0.95, "coat_dark"),
        (-3.55, 25.6, 0.15, 1.55, 0.98, "coat_red"),
        (5.15, 18.8, 0.15, 0.12, 1.02, "coat_olive"),
        (-25.2, 9.2, 0.16, 0.65, 0.97, "coat_dark"),
    )
    for idx, (vx, vy, vz, vyaw, vsc, vcoat) in enumerate(visitors):
        _pedestrian(root.child((vx, vy, vz), vyaw), m, idx, vsc, vcoat)
