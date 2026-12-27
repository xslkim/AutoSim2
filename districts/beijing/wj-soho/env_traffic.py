"""Winter street trees, clipped hedges, traffic gantries, and grounded vehicles for C06 `wj-soho`.

Reuses `beijing_assets.foliage` (`winter_street_tree`, `evergreen_cypress`, `hedge_fringe`)
with fixed `Random` seeds for the `2023-01` winter capture season, and `beijing_assets.traffic`
(`palette`, `bus`, `car`, `pedestrian`, `cycle`) alongside the three foreground luxury cars
in `WJ_01_facade` without blocking Wangjing SOHO's tower bases or set-back commercial pavilion.
"""

from __future__ import annotations

from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import (
    bus as shared_bus,
    car as shared_car,
    cycle as shared_cycle,
    palette as traffic_palette,
    pedestrian as shared_pedestrian,
)


def _right_cantilever_sign(root, galv_mat, alum_back, dark_clamp, sign_blue, sign_white):
    """Right-foreground cantilever directional signboard seen from behind/obliquely in `WJ_01_facade` & `C06-F`."""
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


def _east_directional_sign(root, galv_mat, sign_blue, sign_white):
    """East-curb blue municipal directional road sign seen on the right edge of `C06-F.png`."""
    s = root.child((19.35, 16.5, 0.15))
    for dx in (-1.15, 1.15):
        s.cylinder((dx, 0.0, 0.0), (dx, 0.0, 5.10), 0.085, galv_mat, 10)
    s.box((0.0, 0.0, 4.10), (3.10, 0.08, 1.75), sign_blue)
    s.box((0.0, -0.045, 4.10), (2.96, 0.015, 1.62), sign_white)
    s.box((0.0, -0.055, 4.10), (2.86, 0.015, 1.52), sign_blue)
    s.text_3d("宏泰西街  望京北路", (0.0, -0.07, 4.42), 0.24, sign_white, local_yaw=0.0, max_width=2.55, depth=0.02)


def _telecom_monopole_and_gantry(root, galv_mat, dark_steel):
    """38m 3-tier cellular monopole tower & signal gantry visible against open sky on the right of `WJ_01_axis`!"""
    m = root.child((-18.5, -54.0, 0.15))
    m.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 38.5), 0.48, galv_mat, 14, r2=0.22)
    for z_ring in (24.5, 30.5, 36.2):
        m.cylinder((0.0, 0.0, z_ring - 0.10), (0.0, 0.0, z_ring + 0.10), 1.05, dark_steel, 12)
        for k in range(6):
            ang = k * tau / 6.0
            ax, ay = 1.18 * cos(ang), 1.18 * sin(ang)
            m.beam((0.28 * cos(ang), 0.28 * sin(ang), z_ring), (ax, ay, z_ring), 0.06, 0.06, dark_steel)
            m.box((ax, ay, z_ring), (0.20, 0.24, 1.85), galv_mat, local_yaw=ang)

    g = root.child((-13.4, -46.0, 0.15))
    g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.85), 0.16, galv_mat, 12, r2=0.13)
    g.cylinder((0.0, 0.0, 6.55), (16.5, 0.0, 6.55), 0.105, galv_mat, 10)
    for cx_cam in (4.5, 8.2, 11.8, 15.2):
        g.box((cx_cam, 0.16, 6.38), (0.24, 0.34, 0.22), dark_steel)


def _boulevard_lamp(root, pole_mat, lamp_mat, x, y):
    p = root.child((x, y, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 11.2), 0.135, pole_mat, 10, r2=0.072)
    for s in (-1.0, 1.0):
        p.beam((0.0, 0.0, 10.8), (s * 2.15, 0.0, 11.75), 0.065, 0.065, pole_mat)
        p.box((s * 2.32, 0.0, 11.76), (0.54, 0.24, 0.10), pole_mat)
        p.box((s * 2.32, 0.0, 11.70), (0.44, 0.18, 0.024), lamp_mat)


def build_env(ir, root):
    """Build winter street trees, clipped hedges, cypress clusters, gantries & CBD streetlamps."""
    rng = Random(91006)
    galv = ir.mat("WS_E_Galv", "#bcc2c7", kind="metal", rough=0.32, metal=0.72)
    alum_back = ir.mat("WS_E_AlumBack", "#d6dade", kind="metal", rough=0.36, metal=0.52)
    dark_clamp = ir.mat("WS_E_DarkSteel", "#2c3137", kind="metal", rough=0.45, metal=0.50)
    sign_blue = ir.mat("WS_E_SignBlue", "#1b55a4", kind="paint", rough=0.32)
    sign_white = ir.mat("WS_E_SignWhite", "#f2f3ef", kind="paint", rough=0.34)
    lamp_emit = ir.mat("WS_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    bark = ir.mat("WS_E_Bark", "#584e43", rough=0.89)
    twig = ir.mat("WS_E_Twig", "#6e6255", rough=0.85)
    kerb = ir.mat("WS_E_Kerb", "#8e8c86", rough=0.78)
    hedges = (
        ir.mat("WS_E_Hedge0", "#3a4a2c", kind="leaf", rough=0.78),
        ir.mat("WS_E_Hedge1", "#4c5b37", kind="leaf", rough=0.76),
    )
    pines = (
        ir.mat("WS_E_Pine0", "#263b24", kind="leaf", rough=0.76),
        ir.mat("WS_E_Pine1", "#334b2e", kind="leaf", rough=0.74),
        ir.mat("WS_E_Pine2", "#3f5936", kind="leaf", rough=0.73),
    )

    # 1. Right-foreground cantilever signboard, East directional sign & WJ_01_axis monopole/gantry
    _right_cantilever_sign(root, galv, alum_back, dark_clamp, sign_blue, sign_white)
    _east_directional_sign(root, galv, sign_blue, sign_white)
    _telecom_monopole_and_gantry(root, galv, dark_clamp)

    # 2. Evergreen winter cypress bushes (`beijing_assets.foliage.evergreen_cypress`)
    evergreen_cypress(root.child((-14.5, 22.8, 0.15)), Random(91015), bark, pines, height=5.4, radius=1.65)
    evergreen_cypress(root.child((-14.5, -10.2, 0.15)), Random(91016), bark, pines, height=6.4, radius=1.75)
    evergreen_cypress(root.child((-22.0, -48.0, 0.15)), Random(91017), bark, pines, height=5.6, radius=1.55)

    # 3. Clipped winter boxwood hedge beds (`hedge_fringe` + core) along West separator (lx = -13.80)
    #    Cleanly broken at plaza entrances and the set-back pavilion garage driveway [54.0, 62.4]!
    for idx_h, (hy0, hy1) in enumerate(((-36.0, -18.4), (-11.6, 20.0), (25.6, 53.5), (62.9, 70.6))):
        hlen = hy1 - hy0
        hym = 0.5 * (hy0 + hy1)
        root.box((-13.80, hym, 0.18 + 0.36), (0.96, hlen, 0.72), hedges[idx_h % 2])
        hedge_fringe(
            root.child((-13.80, hy0, 0.18 + 0.56), pi * 0.5),
            Random(91020 + idx_h),
            twig,
            hedges,
            hlen,
            0.94,
            0.30,
        )

    # 4. Winter deciduous street trees (`beijing_assets.foliage.winter_street_tree`)
    west_trees = (
        (-14.1, -15.2, 1.00, True),
        (-14.1, -4.8, 1.04, True),
        (-14.1, 2.4, 1.06, True),
        (-14.1, 7.8, 1.02, True),
        (-14.1, 13.0, 1.24, True),   # Taller central winter tree (`WJ_01_facade` & `WJ_detail_01`)
        (-14.1, 17.4, 0.98, True),
        (-14.1, 28.2, 1.02, True),
        (-14.1, 40.0, 1.04, True),
        (-14.1, 51.0, 1.00, False),
        (-14.1, 66.8, 0.98, False),
        (-14.1, -28.0, 1.02, False),
        (-14.1, -42.0, 1.00, False),
        (-14.1, -60.0, 0.98, False),
        (-14.1, -78.0, 0.96, False),
        (-14.1, -98.0, 0.95, False),
    )
    for idx, (tx, ty, sc, fine) in enumerate(west_trees):
        root.box((tx, ty, 0.16), (1.16, 1.16, 0.03), kerb)
        winter_street_tree(
            root.child((tx, ty, 0.15), rng.random() * tau),
            Random(91040 + idx),
            bark,
            twig,
            scale=sc,
            fine_branches=fine,
            trunk_sides=14 if fine else 9,
        )

    # Bare winter sapling grove on far-left plaza margin (`WJ_01_facade`), South Park (`WJ_01_axis` right!) & north grove
    plaza_grove = (
        (-18.8, -22.5, 0.94, True),
        (-23.5, -18.0, 1.02, True),
        (-19.2, -13.5, 0.96, True),
        (-26.0, -11.0, 1.08, True),
        (-21.2, -7.2, 0.92, True),
        (-31.5, -16.0, 1.12, False),
        (-36.5, -8.5, 1.14, False),
        # Wangjing SOHO South Park winter grove replacing the removed bulky glass block (`WJ_01_axis` right!)
        (-22.5, -38.0, 1.02, False),
        (-26.0, -56.0, 1.06, False),
        (-23.0, -72.0, 1.00, False),
        (-27.5, -90.0, 1.04, False),
        (-24.0, -108.0, 0.98, False),
        # North background grove
        (-19.5, 82.0, 1.00, False),
        (-25.0, 98.0, 1.06, False),
        (-22.0, 118.0, 1.00, False),
    )
    for idx, (gx, gy, gsc, fine) in enumerate(plaza_grove):
        winter_street_tree(
            root.child((gx, gy, 0.16), rng.random() * tau),
            Random(91080 + idx),
            bark,
            twig,
            scale=gsc,
            fine_branches=fine,
        )

    # East-side boulevard winter street trees (`WJ_01_axis` left & `C06-F` right)
    for idx, ty in enumerate(range(-148, 184, 15)):
        root.box((19.8, float(ty), 0.16), (1.14, 1.14, 0.03), kerb)
        winter_street_tree(
            root.child((19.8, float(ty), 0.15), rng.random() * tau),
            Random(91120 + idx),
            bark,
            twig,
            scale=rng.uniform(0.92, 1.06),
            fine_branches=(-36 <= ty <= 36),
        )

    # 5. Double-arm boulevard streetlamps along both curbs
    for yl in (-125.0, -76.0, -28.0, 26.0, 74.0, 128.0, 178.0):
        _boulevard_lamp(root, galv, lamp_emit, -13.8, yl)
        _boulevard_lamp(root, galv, lamp_emit, 19.5, yl)


# ---------------------------------------------------------------------------
# Foreground Hero Vehicles (`WJ_01_facade`) + Shared `beijing_assets.traffic` Fleet
# ---------------------------------------------------------------------------

def _hero_car_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("obsidian", "#181c22", 0.18, 0.42, "paint"),
        ("white", "#eeede7", 0.21, 0.14, "paint"),
        ("rubber", "#1f2124", 0.78, 0.02, "plain"),
        ("liner", "#15181d", 0.46, 0.08, "plain"),
        ("alloy", "#a4aab0", 0.26, 0.74, "metal"),
        ("chrome", "#dce1e5", 0.15, 0.85, "metal"),
        ("headlamp", "#eef4f8", 0.10, 0.35, "plain"),
        ("taillamp", "#c4221e", 0.17, 0.12, "paint"),
        ("plate", "#214b8a", 0.34, 0.12, "paint"),
        ("plate_ev", "#39a854", 0.32, 0.12, "paint"),
        ("seat", "#282e35", 0.68, 0.03, "plain"),
    ):
        p[name] = ir.mat("WS_T_" + name, col, kind=kind, rough=rough, metal=metal)
    p["glass"] = ir.mat("WS_T_glass", "#1e2f39", kind="glass", rough=0.07, metal=0.09)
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
    scope.cylinder(pt(0.0, 0.0, width * 0.85), pt(0.0, 0.0, 0.018), radius * 0.60, m["alloy"], 14)
    scope.cylinder(pt(0.0, 0.0, 0.022), pt(0.0, 0.0, 0.004), radius * 0.22, m["chrome"], 10)
    for sp in range(5):
        sa = sp * tau / 5.0 + 0.25 * y_axle
        scope.beam(pt(sa, radius * 0.18, 0.014), pt(sa, radius * 0.56, 0.018), 0.038, 0.020, m["alloy"])


def _hero_vehicle(scope, m, paint, *, kind="sedan", ev=False):
    """Grounded fastback EV SUV (Model Y) or chrome-shield luxury MPV (Alphard) in `WJ_01_facade`."""
    if kind == "alphard":
        w, half, r_w, z_sill, z_belt, z_top = 0.93, 2.46, 0.35, 0.18, 1.06, 1.90
        axles, hood_y, rear_c, roof_r = (-1.48, 1.46), -1.62, 2.34, 2.22
    else:
        w, half, r_w, z_sill, z_belt, z_top = 0.94, 2.36, 0.36, 0.19, 0.96, 1.62
        axles, hood_y, rear_c, roof_r = (-1.42, 1.38), -1.24, 1.98, 1.32

    cut = r_w + 0.06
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
        scope.box((side * (w - 0.24), half - 0.04, z_belt - 0.08), (0.34, 0.08, 0.24), m["taillamp"])

    if kind == "alphard":
        scope.box((0.0, -half + 0.035, 0.56), (1.02, 0.06, 0.48), m["liner"])
        for row in range(5):
            zr = 0.38 + row * 0.09
            scope.box((0.0, -half + 0.005, zr), (0.72 + row * 0.06, 0.025, 0.032), m["chrome"])

    pl = m["plate_ev" if ev else "plate"]
    for yo in (-half + 0.010, half + 0.005):
        scope.box((0.0, yo, z_sill + 0.19), (0.42, 0.03, 0.13), pl)


def build_traffic(ir, root):
    """Place grounded traffic, cycles, transit bus & winter pedestrians using `beijing_assets.traffic`."""
    tp = traffic_palette(ir, "WS_TP_")
    hm = _hero_car_palette(ir)
    cyan_bike = ir.mat("WS_TP_cyan_bike", "#2b94ba", kind="paint", rough=0.30, metal=0.12)

    # 1. Foreground trio in `WJ_01_facade` (kept Z <= 1.90 m, 100% clear of SOHO tower bases & pavilion):
    _hero_vehicle(root.child((-7.9, 2.2, 0.0), -0.38), hm, hm["obsidian"], kind="fastback", ev=True)
    _hero_vehicle(root.child((-6.3, 8.0, 0.0), 0.28), hm, hm["obsidian"], kind="alphard")
    shared_car(root.child((-10.2, 17.2, 0.0), -pi * 0.5 + 0.12), tp, tp["pearl"])
    shared_car(root.child((-10.3, 23.4, 0.0), -pi * 0.5 + 0.04), tp, tp["charcoal_car"])
    # White MPV & sedans parked/moving along West service lane (`C06-R` & `C06-D`, clear of [54.0, 62.4] driveway)
    shared_car(root.child((-10.4, 44.5, 0.0), -pi * 0.5), tp, tp["pearl"], tall=True)
    shared_car(root.child((-10.5, 51.5, 0.0), -pi * 0.5), tp, tp["slate"], tall=True)
    # Sedans parked on SOHO drop-off apron (`Z = 0.16 m`) behind the West hedge (`WJ_01_facade`)
    shared_car(root.child((-17.8, 16.5, 0.16), -pi * 0.5), tp, tp["silver_warm"])
    shared_car(root.child((-18.0, 26.5, 0.16), -pi * 0.5), tp, tp["pearl"])

    # 2. `WJ_01_axis` Southbound Maroon-Skirt / Silver-Waist Beijing Transit Bus in Lane 3
    shared_bus(
        root.child((-3.55, -25.5, 0.0), -pi * 0.5),
        tp,
        lower=tp["maroon"],
        waist=tp["silver_warm"],
        crown=tp["maroon"],
        length=11.72,
    )
    shared_car(root.child((-10.4, -22.5, 0.0), -pi * 0.5 + 0.06), tp, tp["silver_warm"])
    shared_car(root.child((-0.1, -64.0, 0.0), -pi * 0.5), tp, tp["maroon"])
    shared_car(root.child((-3.45, -92.0, 0.0), -pi * 0.5), tp, tp["pearl"])
    shared_car(root.child((6.95, -42.0, 0.0), pi * 0.5), tp, tp["charcoal_car"])
    shared_car(root.child((10.25, -78.0, 0.0), pi * 0.5), tp, tp["pearl"], tall=True)
    shared_car(root.child((6.95, 42.0, 0.0), pi * 0.5), tp, tp["bone"])
    shared_car(root.child((10.25, 58.0, 0.0), pi * 0.5), tp, tp["silver_warm"])

    # East curbside parked cars in front of 2F retail & dark-brown apartments (`WJ_01_axis` left!)
    for idx_ec, (ey, paint_k, is_tall) in enumerate((
        (-16.5, "pearl", False),
        (-24.8, "silver_warm", True),
        (-33.0, "charcoal_car", False),
        (-41.5, "slate", False),
        (-50.0, "charcoal_car", True),
    )):
        shared_car(root.child((17.1, ey, 0.0), pi * 0.5 - 0.03 * (idx_ec % 2)), tp, tp[paint_k], tall=is_tall)

    # 3. Shared bicycles & parked e-bikes (`beijing_assets.traffic.cycle`)
    for idx_b, by in enumerate((-1.2, -0.1, 1.0, 2.2)):
        shared_cycle(
            root.child((-12.95, by, 0.15), 0.15 + 0.12 * idx_b),
            tp,
            cyan_bike if idx_b % 2 == 0 else tp["sun"],
            electric=False,
        )
    eb_cols = (tp["charcoal_car"], tp["pearl"], tp["blue"], tp["slate"])
    for idx_e in range(6):
        ey_b = 46.2 + idx_e * 1.05
        shared_cycle(
            root.child((-14.8, ey_b, 0.16), 0.08 * ((idx_e % 3) - 1)),
            tp,
            eb_cols[idx_e % 4],
            electric=True,
        )
    shared_cycle(
        root.child((16.9, -8.5, 0.0), pi * 0.5),
        tp,
        tp["navy_bus"],
        electric=True,
        rider=tp["ink"],
        summer=False,
    )

    # 4. Grounded winter pedestrians (`beijing_assets.traffic.pedestrian`, `winter=True`)
    peds = (
        (-19.5, 19.2, 0.16, 2.1, "ink", "denim"),
        (-24.5, 28.5, 0.16, -0.8, "clay", "ink"),
        (-24.5, 9.5, 0.16, 1.4, "slate", "ink"),
        (-27.0, 38.5, 0.16, -1.5, "charcoal_car", "denim"),
        (-25.0, 64.5, 0.16, -1.3, "sand", "ink"),
        (21.8, -19.5, 0.15, pi * 0.5, "ink", "ink"),
        (22.2, -27.0, 0.15, -pi * 0.5, "olive", "denim"),
    )
    for idx_p, (px, py, pz, pyaw, coat_k, tr_k) in enumerate(peds):
        shared_pedestrian(
            root.child((px, py, pz), pyaw),
            tp,
            tp[coat_k],
            tp[tr_k],
            index=idx_p + 1,
            winter=True,
        )
