"""Winter street trees, curved white lampposts, directional gantry, and traffic for C07 `wj-greenland`.

Reuses `beijing_assets.foliage` (`winter_street_tree`, `evergreen_cypress`, `hedge_fringe`)
with fixed `Random` seeds matching the `2022-12` winter capture season, and `beijing_assets.traffic`
(`palette`, `car`, `pedestrian`, `cycle`) including the `WJ_02_facade` white black-roof & blue SUVs
and the `WJ_02_axis` / `C07-R` blue-jacket delivery e-bike courier.
"""

from __future__ import annotations

from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import (
    car as shared_car,
    cycle as shared_cycle,
    palette as traffic_palette,
    pedestrian as shared_pedestrian,
)


def _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, x, y, z0=0.18, yaw=0.0):
    """Crisp white curved twin-arm avenue lamppost on the yellow-white separator island (`WJ_02_facade` & `C07-F`)."""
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
        hx, hy, hz = 0.0, side * (reach + 0.24), 9.88 + dz
        p.cylinder((0.0, side * (reach - 0.02), 9.85 + dz), (0.0, side * (reach + 0.48), 9.96 + dz), 0.095, dark_trim, 10, r2=0.055)
        p.box((hx, hy, hz - 0.03), (0.16, 0.42, 0.025), lamp_emit)


def _corner_guide_sign(root, pole_mat, sign_blue, sign_white, x, y):
    """Small blue roadside parking/traffic guide sign at the corner of the green hoarding (`WJ_detail_02` & `C07-R`)."""
    s = root.child((x, y, 0.15))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.45), 0.032, pole_mat, 10)
    s.box((0.0, -0.02, 2.05), (0.58, 0.022, 0.84), sign_white, local_yaw=-0.35)
    s.box((0.0, -0.032, 2.05), (0.52, 0.015, 0.78), sign_blue, local_yaw=-0.35)


def _sw_cantilever_road_sign(root, galv_mat, sign_blue, sign_white):
    """SW-curb cantilevered blue municipal road directional sign (`宏泰东街 / 远安路`) seen on the right of `C07-R.png`!"""
    g = root.child((42.5, -7.2, 0.15))
    g.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.45), 0.155, galv_mat, 12, r2=0.125)
    for za in (4.85, 6.05):
        g.cylinder((0.0, 0.0, za), (0.0, 4.45, za), 0.075, galv_mat, 8)
    g.box((-0.05, 2.85, 5.45), (0.05, 3.25, 1.95), sign_blue)
    g.box((-0.085, 2.85, 5.45), (0.015, 3.12, 1.82), sign_white)
    g.box((-0.095, 2.85, 5.45), (0.015, 3.02, 1.72), sign_blue)
    g.text_3d("宏泰东街", (-0.11, 2.85, 5.88), 0.30, sign_white, local_yaw=-pi * 0.5, max_width=2.5, depth=0.02)
    g.text_3d("远安路", (-0.11, 2.85, 5.15), 0.26, sign_white, local_yaw=-pi * 0.5, max_width=2.1, depth=0.02)


def build_env(ir, root):
    """Build winter street trees (`beijing_assets.foliage`), white avenue lamps & street signage."""
    rng = Random(92007)
    white_pole = ir.mat("WG_E_WhitePole", "#eceee9", kind="paint", rough=0.30, metal=0.20)
    galv = ir.mat("WG_E_Galv", "#b6bcc2", kind="metal", rough=0.34, metal=0.68)
    dark_trim = ir.mat("WG_E_DarkTrim", "#2b3036", kind="metal", rough=0.44, metal=0.50)
    lamp_emit = ir.mat("WG_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    sign_blue = ir.mat("WG_E_SignBlue", "#1c57a6", kind="paint", rough=0.32)
    bark = ir.mat("WG_E_Bark", "#6a6054", rough=0.88)
    twig = ir.mat("WG_E_Twig", "#a59378", rough=0.81)       # Sunlit pale-tan winter twigs (`WJ_02_facade`!)
    twig_ochre = ir.mat("WG_E_TwigOchre", "#c49f68", rough=0.80)  # Golden-ochre corner winter willow twigs
    kerb = ir.mat("WG_E_Kerb", "#929089", rough=0.78)
    hedges = (
        ir.mat("WG_E_Hedge0", "#55613e", kind="leaf", rough=0.78),
        ir.mat("WG_E_Hedge1", "#445130", kind="leaf", rough=0.76),
    )
    pines = (
        ir.mat("WG_E_Pine0", "#2c4228", kind="leaf", rough=0.76),
        ir.mat("WG_E_Pine1", "#3b5434", kind="leaf", rough=0.74),
    )

    # 1. Prominent foreground-right white avenue lamppost at (26.2, 12.4) + corridor lampposts
    _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, 26.2, 12.4, z0=0.18)
    for lx_l in (-12.0, 66.0, 106.0, 148.0, 188.0):
        if lx_l > 0:
            _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, lx_l, 12.4, z0=0.18)
        _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, lx_l - 8.0 if lx_l > 0 else 4.2, -6.8, z0=0.15)
    for ly_b in (34.0, 72.0, 112.0, 152.0):
        _white_avenue_lamp(root, white_pole, dark_trim, lamp_emit, 5.2, ly_b, z0=0.15, yaw=pi * 0.5)

    # 2. Corner traffic guide sign & SW cantilevered directional road sign (`C07-R.png` right!)
    _corner_guide_sign(root, galv, sign_blue, white_pole, 15.8, 18.8)
    _sw_cantilever_road_sign(root, galv, sign_blue, white_pole)

    # 3. Clipped corner shrub beds (`hedge_fringe`) & golden-ochre winter trees behind corner granite pallets (`WJ_02_facade`!)
    root.box((16.5, 20.9, 0.42), (3.0, 0.92, 0.54), hedges[0])
    hedge_fringe(root.child((15.05, 20.9, 0.52)), Random(92012), twig, hedges, 2.9, 0.90, 0.24)
    for bx, by, bw, bd, bh in ((5.8, 25.8, 2.2, 1.8, 1.10), (6.6, 26.8, 1.7, 1.5, 1.45)):
        root.box((bx, by, 0.15 + 0.5 * bh), (bw, bd, bh), hedges[1], local_yaw=0.25)
    evergreen_cypress(root.child((114.0, 22.8, 0.15)), Random(92015), bark, pines, height=5.2, radius=1.45)

    winter_street_tree(
        root.child((6.6, 29.2, 0.15), 0.6),
        Random(92051),
        bark,
        twig_ochre,
        scale=1.10,
        fine_branches=True,
        trunk_sides=14,
    )
    winter_street_tree(
        root.child((8.4, 32.8, 0.15), 2.1),
        Random(92052),
        bark,
        twig_ochre,
        scale=0.98,
        fine_branches=True,
        trunk_sides=12,
    )

    # 4. Sunlit winter street trees (`beijing_assets.foliage.winter_street_tree`) layered IN FRONT OF the ly=22.2 green hoarding!
    ne_trees = (22.2, 29.8, 38.0, 46.5, 55.5, 64.5, 74.0, 84.5, 96.0, 109.0, 124.0, 140.0, 158.0, 176.0)
    for idx, tx in enumerate(ne_trees):
        fine = idx < 6
        sc = 1.12 if idx < 4 else rng.uniform(0.95, 1.06)
        root.box((tx, 19.1, 0.16), (1.16, 1.16, 0.03), kerb)
        winter_street_tree(
            root.child((tx, 19.1, 0.15), rng.random() * tau),
            Random(92020 + idx),
            bark,
            twig,
            scale=sc,
            fine_branches=fine,
            trunk_sides=14 if fine else 9,
        )

    # NE branch-street winter trees framing both curbs (`WJ_02_facade` left & `C07-F`)
    for idx, ty in enumerate((28.5, 39.5, 51.5, 64.5, 78.5, 94.5, 112.0, 132.0, 152.0, 174.0)):
        winter_street_tree(
            root.child((7.1, ty, 0.15), rng.random() * tau),
            Random(92060 + idx),
            bark,
            twig_ochre if idx < 3 else twig,
            scale=0.94,
            fine_branches=(idx < 3),
        )
        winter_street_tree(
            root.child((-19.8, ty - 4.0, 0.15), rng.random() * tau),
            Random(92090 + idx),
            bark,
            twig,
            scale=0.96,
            fine_branches=(idx < 2),
        )

    # SW-side Hongtai East St winter street trees (`WJ_02_axis` & `C07-R` right curb at ly = -7.6)
    for idx, tx in enumerate(range(-24, 178, 11)):
        fine = 0 <= tx <= 45
        root.box((float(tx), -7.6, 0.16), (1.14, 1.14, 0.03), kerb)
        winter_street_tree(
            root.child((float(tx), -7.6, 0.15), rng.random() * tau),
            Random(92130 + idx),
            bark,
            twig,
            scale=1.02 if fine else 0.96,
            fine_branches=fine,
            trunk_sides=12 if fine else 9,
        )


# ---------------------------------------------------------------------------
# Hero Foreground SUVs (`WJ_02_facade`) + Shared `beijing_assets.traffic` Fleet
# ---------------------------------------------------------------------------

def _hero_suv_palette(ir):
    p = {}
    for name, col, rough, metal, kind in (
        ("white", "#f0efe9", 0.21, 0.14, "paint"),
        ("blue", "#1f64b8", 0.21, 0.44, "paint"),
        ("black", "#1a1e24", 0.19, 0.38, "paint"),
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


def _hero_suv(scope, m, paint, *, black_roof=False):
    """Grounded two-tone black-roof white SUV or metallic-blue SUV in `WJ_02_facade` & `C07-F`."""
    w, half, r_w, z_sill, z_belt, z_top = 0.93, 2.32, 0.355, 0.20, 0.97, 1.68
    axles = (-1.36, 1.34)
    cut = r_w + 0.06
    hood_y, rear_c, roof_r = -1.20, 1.96, 1.72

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
    roof_mat = m["black"] if black_roof else paint
    _shell(scope, roof_mat, ((z_top - 0.065, w - 0.17, -0.43, roof_r + 0.03, 0.16), (z_top, w - 0.26, -0.30, roof_r - 0.10, 0.12)))
    for side in (-1, 1):
        p_mat = m["black"] if black_roof else paint
        scope.beam((side * (w - 0.08), hood_y + 0.04, z_belt + 0.05), (side * (w - 0.175), -0.40, z_top - 0.05), 0.08, 0.08, p_mat)
        scope.beam((side * (w - 0.08), 0.30, z_belt + 0.05), (side * (w - 0.175), 0.28, z_top - 0.05), 0.09, 0.07, m["liner"])
        scope.beam((side * (w - 0.08), rear_c - 0.06, z_belt + 0.05), (side * (w - 0.175), roof_r - 0.04, z_top - 0.05), 0.11, 0.10, p_mat)
        scope.beam((side * 0.42, -half + 0.06, z_belt - 0.20), (side * (w - 0.08), -half + 0.24, z_belt - 0.12), 0.09, 0.11, m["headlamp"])
        scope.box((side * (w - 0.24), half - 0.04, z_belt - 0.08), (0.34, 0.08, 0.24), m["taillamp"])
    scope.box((0.0, -half + 0.03, z_belt - 0.22), (0.82, 0.06, 0.18), m["liner"])
    for yo in (-half + 0.012, half + 0.005):
        scope.box((0.0, yo, z_sill + 0.19), (0.42, 0.03, 0.13), m["plate"])


def build_traffic(ir, root):
    """Place grounded vehicles, courier e-bike & winter pedestrians using `beijing_assets.traffic`."""
    tp = traffic_palette(ir, "WG_TP_")
    hm = _hero_suv_palette(ir)
    scoot_green = ir.mat("WG_TP_scoot_green", "#2e7d47", kind="paint", rough=0.32)
    courier_blue = ir.mat("WG_TP_courier_blue", "#1e82d8", kind="paint", rough=0.34)

    # Note: `_hero_suv` faces local -Y; `beijing_assets.traffic` builders (`shared_*`) face local +X!
    # 1. Foreground-right NE auxiliary parking bay (`WJ_02_facade` & `C07-F`, facing NW -X -> `_hero_suv` yaw=-pi/2, `shared_car` yaw=pi):
    _hero_suv(root.child((24.6, 15.2, 0.0), -pi * 0.5), hm, hm["white"], black_roof=True)
    _hero_suv(root.child((32.8, 15.2, 0.0), -pi * 0.5), hm, hm["blue"], black_roof=False)
    shared_car(root.child((41.2, 15.2, 0.0), pi), tp, tp["charcoal_car"])
    shared_car(root.child((49.6, 15.2, 0.0), pi), tp, tp["charcoal_car"])
    shared_car(root.child((58.5, 15.2, 0.0), pi), tp, tp["slate"], tall=True)

    # 2. `WJ_02_axis` & `C07-R` Right-Foreground Blue-Jacket Delivery E-Bike Rider in SW Bike Lane!
    #    At (8.2, -5.0, 0.0) facing SE (+X -> yaw = 0.0) with blue thermal delivery box on rear rack!
    eb_rider = root.child((8.2, -5.0, 0.0), 0.0)
    shared_cycle(eb_rider, tp, tp["maroon"], electric=True, rider=courier_blue, summer=False)
    eb_rider.box((-0.56, 0.0, 0.86), (0.38, 0.40, 0.32), courier_blue)

    # 3. Parked green electric scooter & shared bicycles at hoarding corner (`WJ_02_facade` & `WJ_detail_02`!)
    shared_cycle(root.child((19.5, 19.2, 0.15), pi), tp, scoot_green, electric=True)
    shared_cycle(root.child((15.1, 18.9, 0.15), 0.35), tp, tp["silver_warm"], electric=False)
    shared_cycle(root.child((14.2, 19.3, 0.15), 0.52), tp, tp["sun"], electric=False)

    # 4. Hongtai East St main carriageway, NE branch street & SW sidewalk parking (`WJ_02_axis` & `C07-R`)
    #    - SE-bound dark sedan ahead in Lane 2 (`WJ_02_axis` center-right!)
    shared_car(root.child((46.0, -2.1, 0.0), 0.0), tp, tp["charcoal_car"])
    #    - Oncoming Beijing green/yellow dual-tone taxi in NW-bound lane (`C07-R` midground!)
    taxi_green = ir.mat("WG_TP_taxi_green", "#21523f", kind="paint", rough=0.26, metal=0.24)
    shared_car(root.child((48.0, 5.8, 0.0), pi), tp, taxi_green, taxi_gold=tp["sun"])
    shared_car(root.child((96.0, 9.6, 0.0), pi), tp, tp["pearl"])
    #    - White SUVs parked on SW sidewalk parking apron (`WJ_02_axis` & `C07-R` right!)
    shared_car(root.child((24.0, -11.2, 0.15), pi), tp, tp["pearl"], tall=True)
    shared_car(root.child((33.5, -11.2, 0.15), pi), tp, tp["bone"], tall=True)
    shared_car(root.child((45.0, -11.2, 0.15), pi), tp, tp["silver_warm"])
    #    - NE branch-street vehicles (`WJ_02_facade` bottom-left, facing +Y -> yaw = +pi/2; parked on curb facing -Y -> -pi/2)
    shared_car(root.child((2.2, 34.0, 0.0), -pi * 0.5), tp, tp["pearl"], tall=True)
    shared_car(root.child((-10.5, 48.0, 0.0), pi * 0.5), tp, tp["silver_warm"])
    shared_car(root.child((-22.5, -4.2, 0.0), 0.0), tp, tp["maroon"])

    # 5. Grounded winter pedestrians (`beijing_assets.traffic.pedestrian`, `winter=True`)
    peds = (
        (36.0, 20.1, 0.15, 0.0, "ink", "denim"),
        (52.0, 20.4, 0.15, pi, "charcoal_car", "ink"),
        (6.2, 36.5, 0.15, pi * 0.5, "clay", "ink"),
        (-20.6, 26.0, 0.15, pi * 0.5, "slate", "denim"),
        (29.0, -9.5, 0.15, 0.0, "ink", "ink"),
        (68.0, 20.2, 0.15, pi, "olive", "denim"),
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
