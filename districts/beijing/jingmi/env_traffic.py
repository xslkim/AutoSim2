"""Highway gantry signs, winter street trees & poplars, median lamps, and G101 traffic for BJ04 C03 jingmi.

Reuses `tools/beijing_assets/foliage.py` (`winter_street_tree`, `evergreen_cypress`) and
`tools/beijing_assets/traffic.py` (`palette`, `car`, `cycle`, `pedestrian`) grounded on road/sidewalk surfaces.
"""

from math import cos, pi, sin, tau
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import local_to_world, x_viaduct


def _in_core(lx: float, ly: float, margin: float = 3.5) -> bool:
    wx, wy = local_to_world(lx, ly)
    return margin <= wx <= 1000.0 - margin and 7000.0 + margin <= wy <= 8000.0 - margin


def _highway_cantilever_sign(root, steel_galv, sign_blue, sign_white, dark_back):
    """Unique galvanized cantilever gantry sign: Shunyi 24km / Miyun 64.5km / Chengde 231km.

    Calibrated jointly from `SYQ_01_axis` (board right-foreground ahead of camera),
    `SYQ_01_closeup` (vertical pole + twin arm collars at far-left edge X ~ 5-7%),
    and `C03-D` (pole standing ~2.7 m NE past Pier 199.4):
      local pole anchor = (8.95, 202.10, 0.15)
      world ENU anchor  = (996.70, 7184.08, 0.15)  [strictly inside core X <= 1000 m!]
      sign face normal  = heading 220.23 deg (facing oncoming 40.23 deg outbound traffic)
    """
    g = root.child((8.95, 202.10, 0.15))
    g.box((0.0, 0.0, 0.04), (0.58, 0.58, 0.08), steel_galv)
    g.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 7.55), 0.19, steel_galv, 14, r2=0.155)
    for z_arm in (5.65, 6.95):
        # Clean twin horizontal tubular arms (matching open gap between pole and board in SYQ_01_axis & closeup)
        g.cylinder((0.0, 0.0, z_arm), (-5.85, 0.0, z_arm), 0.092, steel_galv, 12)
        g.cylinder((0.0, 0.0, z_arm - 0.16), (0.0, 0.0, z_arm + 0.16), 0.225, steel_galv, 12)
        g.box((-0.24, 0.0, z_arm), (0.26, 0.30, 0.26), steel_galv)
        g.box((-1.08, -0.08, z_arm + 0.09), (0.20, 0.14, 0.12), sign_white)
    # Rear stiffening ribs strictly behind the 4.15 m signboard (xa in [-5.65, -1.80])
    for xa in (-2.05, -3.75, -5.45):
        g.beam((xa, 0.0, 5.52), (xa, 0.0, 7.08), 0.052, 0.052, steel_galv)

    board_w, board_h = 4.15, 2.35
    zc = 6.32
    g.box((-3.75, -0.11, zc), (board_w + 0.08, 0.06, board_h + 0.08), dark_back)
    g.box((-3.75, -0.15, zc), (board_w, 0.035, board_h), sign_white)
    g.box((-3.75, -0.172, zc), (board_w - 0.10, 0.02, board_h - 0.10), sign_blue)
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


def _nw_inbound_sign_backframe(root, steel_galv, back_white, sign_blue, y_pos: float):
    """Inbound cantilever sign back-frame on SW corner of Huajiadi South St (C03-R left foreground!)."""
    g = root.child((-20.35, y_pos, 0.15))
    g.box((0.0, 0.0, 0.04), (0.54, 0.54, 0.08), steel_galv)
    g.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 6.75), 0.165, steel_galv, 12, r2=0.135)
    for za in (5.05, 6.18):
        g.cylinder((0.0, 0.0, za), (4.55, 0.0, za), 0.082, steel_galv, 10)
    # Aluminum signboard: blue front facing +Y (oncoming inbound drivers), pale-grey back & U-channels facing -Y!
    bw, bh, zc = 3.25, 1.95, 5.62
    g.box((2.75, 0.10, zc), (bw, 0.032, bh), back_white)
    g.box((2.75, 0.125, zc), (bw - 0.08, 0.018, bh - 0.08), sign_blue)
    for zr_c in (5.05, 5.62, 6.18):
        g.box((2.75, 0.055, zr_c), (bw + 0.06, 0.065, 0.075), steel_galv)


def _median_lamp(root, pole_mat, lamp_mat, y):
    """Tall twin-arm arterial highway streetlamp along the central median (lx = -6.5)."""
    p = root.child((-6.50, y, 0.38))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 11.4), 0.135, pole_mat, 10, r2=0.068)
    for side in (-1.0, 1.0):
        p.beam((0.0, 0.0, 11.0), (side * 2.45, 0.0, 12.05), 0.068, 0.075, pole_mat)
        p.box((side * 2.62, 0.0, 12.06), (0.58, 0.24, 0.10), pole_mat)
        p.box((side * 2.62, 0.0, 12.00), (0.48, 0.18, 0.025), lamp_mat)


def _utility_pole_left(root, pole_mat, y):
    """Left-side concrete utility/telecom pole behind NW hoarding (SYQ_01_axis & C03-R)."""
    p = root.child((-22.6, y, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.8), 0.15, pole_mat, 10, r2=0.095)
    p.beam((-0.92, 0.0, 9.95), (0.92, 0.0, 9.95), 0.08, 0.09, pole_mat)
    p.beam((-0.72, 0.0, 9.15), (0.72, 0.0, 9.15), 0.07, 0.08, pole_mat)


def winter_poplar(scope, rng, bark_pale, bark_dark, twig, scale=1.0):
    """Tall upright Beijing winter poplar with bare feathery branches behind viaduct hoarding."""
    h = rng.uniform(10.6, 13.6) * scale
    lean_x = rng.uniform(-0.16, 0.16)
    lean_y = rng.uniform(-0.16, 0.16)
    scope.cylinder((0.0, 0.0, 0.0), (0.15 * lean_x, 0.15 * lean_y, 2.2 * scale), 0.20 * scale, bark_dark, 9, r2=0.16 * scale)
    scope.cylinder((0.15 * lean_x, 0.15 * lean_y, 2.2 * scale), (lean_x, lean_y, h * 0.76), 0.16 * scale, bark_pale, 8, r2=0.065 * scale)
    scope.cylinder((lean_x, lean_y, h * 0.76), (1.2 * lean_x, 1.2 * lean_y, h), 0.065 * scale, twig, 6, r2=0.015 * scale)
    n_branches = 15
    for i in range(n_branches):
        t = (i + 0.4) / n_branches
        zb = h * (0.22 + 0.66 * t)
        bx = lean_x * (0.2 + 0.8 * t)
        by = lean_y * (0.2 + 0.8 * t)
        az = i * 2.39 + rng.uniform(-0.22, 0.22)
        reach = (2.25 - 1.15 * t) * scale * rng.uniform(0.86, 1.15)
        dz = rng.uniform(1.45, 2.30) * scale * (1.05 - 0.35 * t)
        j1 = (bx + reach * cos(az), by + reach * sin(az), zb + dz)
        scope.cylinder((bx, by, zb), j1, 0.046 * (1.1 - 0.55 * t) * scale, bark_pale if t < 0.45 else twig, 6, r2=0.015 * scale)
        for s in (-1, 0, 1):
            a2 = az + s * rng.uniform(0.32, 0.62) + rng.uniform(-0.10, 0.10)
            r2 = reach * rng.uniform(0.42, 0.72)
            tip = (j1[0] + r2 * cos(a2), j1[1] + r2 * sin(a2), j1[2] + rng.uniform(0.65, 1.35) * scale)
            scope.cylinder(j1, tip, 0.014 * scale, twig, 4, r2=0.005 * scale)


def build_env(ir, root):
    """Build cantilever highway signs, median winter shrubs/lamps, street trees, poplars & shared bikes."""
    rng = Random(70103)
    steel_galv = ir.mat("JM_E_Galv", "#b6bcc0", kind="metal", rough=0.34, metal=0.68)
    pole_conc = ir.mat("JM_E_ConcPole", "#8f918e", rough=0.78)
    sign_blue = ir.mat("JM_E_SignBlue", "#1c58a6", kind="paint", rough=0.32)
    sign_white = ir.mat("JM_E_SignWhite", "#f1f2ee", kind="paint", rough=0.34)
    back_panel = ir.mat("JM_E_SignBackAlu", "#d9dde0", kind="metal", rough=0.38, metal=0.45)
    dark_back = ir.mat("JM_E_SignBack", "#31363c", kind="metal", rough=0.45, metal=0.42)
    lamp_emit = ir.mat("JM_E_Lamp", "#f7efd8", rough=0.26, emit=0.72)
    bark_pale = ir.mat("JM_E_PoplarPale", "#8e8b81", rough=0.84)
    bark_dark = ir.mat("JM_E_PoplarBase", "#524d45", rough=0.89)
    lime_wash = ir.mat("JM_E_TreeLime", "#dcdad2", rough=0.82)
    twig = ir.mat("JM_E_Twig", "#60594f", rough=0.86)
    pines = [
        ir.mat("JM_E_Pine0", "#2d4431", kind="leaf", rough=0.77),
        ir.mat("JM_E_Pine1", "#3a5338", kind="leaf", rough=0.75),
        ir.mat("JM_E_Pine2", "#253929", kind="leaf", rough=0.79),
    ]
    dry_grass1 = ir.mat("JM_E_DryShrub1", "#9e8a67", kind="leaf", rough=0.84)
    dry_grass2 = ir.mat("JM_E_DryShrub2", "#857356", kind="leaf", rough=0.86)

    # 1. Single blue cantilever highway sign at its true NE coordinate ly = 202.10 + NW inbound sign back-frames
    _highway_cantilever_sign(root, steel_galv, sign_blue, sign_white, dark_back)
    _nw_inbound_sign_backframe(root, steel_galv, back_panel, sign_blue, 6.2)
    _nw_inbound_sign_backframe(root, steel_galv, back_panel, sign_blue, 171.5)

    # 2. Central median multi-stem golden-tan dormant winter shrub stalks (exposing teal anti-dust mesh!)
    for k in range(86):
        yk = 0.0 + k * 2.45 + rng.uniform(-0.4, 0.4)
        xk = -6.50 + rng.uniform(-0.42, 0.42)
        if not _in_core(xk, yk, 1.5):
            continue
        n_stalks = 6 if (yk < 70.0 or yk > 180.0) else 4
        for st in range(n_stalks):
            sa = rng.random() * tau
            sr = rng.uniform(0.10, 0.35)
            sh = rng.uniform(0.28, 0.54)
            root.cylinder(
                (xk + 0.05 * cos(sa), yk + 0.05 * sin(sa), 0.37),
                (xk + sr * cos(sa), yk + sr * sin(sa), 0.37 + sh),
                0.015,
                dry_grass1 if (k + st) % 2 == 0 else dry_grass2,
                4,
                r2=0.006,
            )

    # 3. Median twin-arm highway streetlamps & left-side utility poles
    for yl in (38.0, 82.0, 126.0, 170.0, 212.0):
        if _in_core(-6.5, yl, 4.0):
            _median_lamp(root, steel_galv, lamp_emit, yl)
    for yu in (26.0, 62.0, 102.0, 144.0, 194.0):
        if _in_core(-22.6, yu, 2.5):
            _utility_pole_left(root, pole_conc, yu)

    # 4. Shared `beijing_assets.foliage.winter_street_tree` & `evergreen_cypress` at openings + SE poplar belt
    near_trees = (
        (-24.5, 4.2, 0.14, 0.94, True),
        (-24.2, 44.5, 0.15, 0.98, True),
        (-24.6, 66.0, 0.15, 0.96, False),
        (23.8, 63.0, 0.14, 1.00, True),
        (24.0, 80.5, 0.14, 0.95, True),
        (-24.5, 190.5, 0.15, 0.96, True),
        (-24.8, 212.0, 0.15, 0.94, False),
    )
    for idx, (tx, ty, tz, sc, fine) in enumerate(near_trees):
        if _in_core(tx, ty, 5.5):
            winter_street_tree(
                root.child((tx, ty, tz)),
                Random(70200 + idx),
                bark_dark,
                twig,
                scale=sc,
                fine_branches=fine,
                trunk_sides=12 if fine else 9,
                lime=lime_wash if fine else None,
            )

    for idx, (cx, cy) in enumerate(((-33.5, 25.2), (25.2, 59.5), (25.5, 84.0))):
        if _in_core(cx, cy, 4.0):
            evergreen_cypress(
                root.child((cx, cy, 0.14)),
                Random(70240 + idx),
                bark_dark,
                pines,
                height=5.8,
                radius=1.35,
            )

    # Upright winter poplars behind the right viaduct hoarding & SE auxiliary road
    for idx, y_p in enumerate(range(6, 186, 7)):
        px = x_viaduct(float(y_p)) + 3.2 + (idx % 3) * 1.15
        if _in_core(px, float(y_p), 4.5) and not (65.0 <= y_p <= 78.5) and not (162.5 <= y_p <= 173.5):
            winter_poplar(
                root.child((px, float(y_p), 0.12)),
                Random(70120 + idx),
                bark_pale,
                bark_dark,
                twig,
                scale=rng.uniform(0.86, 1.06),
            )
    for idx, y_l in enumerate((108.0, 128.0, 148.0, 202.0, 224.0)):
        if _in_core(-23.5, y_l, 4.5):
            winter_poplar(
                root.child((-23.5 - (idx % 2) * 1.8, y_l, 0.14)),
                Random(70160 + idx),
                bark_pale,
                bark_dark,
                twig,
                scale=rng.uniform(0.88, 1.05),
            )


def build_traffic(ir, root):
    """Place grounded `beijing_assets.traffic` cars, cyclists & winter pedestrians strictly centered in lanes.

    Lane centerline calibration (zero line-straddling!):
      Outbound NE (+Y, yaw = +pi/2):
        - Lane 1 (left inner, lx in [-5.14, -1.70])  -> center lx = -3.42 m
        - Lane 2 (middle,     lx in [-1.70, +1.75])  -> center lx = +0.02 m
        - Lane 3 (right,      lx in [+1.75, +5.26])  -> center lx = +3.50 m
      Inbound SW (-Y, yaw = -pi/2):
        - Lane 1 (inner,      lx in [-10.90, -7.86]) -> center lx = -9.38 m
        - Lane 2 (middle,     lx in [-13.95, -10.90])-> center lx = -12.42 m
        - Lane 3 (outer,      lx in [-16.95, -13.95])-> center lx = -15.45 m
    """
    tm = traffic_palette(ir, prefix="JM_T_")

    # Outbound (+Y) cars visible from Main (ly = 4.0) & Offset (ly = 26.2), centered cleanly in lanes
    car(root.child((-3.42, 25.5, 0.0), pi * 0.5), tm, tm["pearl"], tall=False)
    car(root.child((0.02, 66.0, 0.0), pi * 0.5), tm, tm["bone"], tall=False)
    car(root.child((-3.42, 108.0, 0.0), pi * 0.5), tm, tm["silver_warm"], tall=True)
    car(root.child((3.50, 146.0, 0.0), pi * 0.5), tm, tm["pearl"], tall=False)
    # Outbound white sedan ahead of Ref_SYQ_01_axis (ly = 190.37) in Outbound Lane 1 (lx = -3.42, matching SYQ_01_axis!)
    car(root.child((-3.42, 206.8, 0.0), pi * 0.5), tm, tm["pearl"], tall=False)

    # Inbound (-Y) traffic on NW carriageway, centered cleanly in Inbound Lanes 1/2/3
    cycle(root.child((-15.45, 26.5, 0.0), -pi * 0.5), tm, tm["charcoal_car"], electric=True, rider=tm["olive"], summer=False)
    car(root.child((-12.42, 40.5, 0.0), -pi * 0.5), tm, tm["charcoal_car"], tall=True)
    car(root.child((-15.45, 86.0, 0.0), -pi * 0.5), tm, tm["slate"], tall=False)
    car(root.child((-9.38, 134.0, 0.0), -pi * 0.5), tm, tm["pearl"], tall=False)
    # Inbound rider & dark SUV ahead of Ref_SYQ_01_axis (matching SYQ_01_axis left carriageway, strictly inside core!)
    cycle(root.child((-15.45, 207.5, 0.0), -pi * 0.5), tm, tm["charcoal_car"], electric=True, rider=tm["sage"], summer=False)
    car(root.child((-12.42, 220.5, 0.0), -pi * 0.5), tm, tm["charcoal_car"], tall=True)

    # Parked yellow & blue shared bicycles grounded at Z = 0.15 m by the hoarding & blue sign pole (ly = 202.1)
    for bx, by, byaw, bcol in (
        (9.12, 21.8, 0.35 * pi, tm["sun"]),
        (9.20, 23.0, 0.52 * pi, tm["blue"]),
        (9.20, 201.2, 0.48 * pi, tm["blue"]),
        (9.18, 203.0, 0.38 * pi, tm["sun"]),
        (9.22, 204.0, 0.55 * pi, tm["sun"]),
    ):
        if _in_core(bx, by, 1.1):
            cycle(root.child((bx, by, 0.15), byaw), tm, bcol, electric=False, rider=None, basket=True)

    # Grounded winter pedestrians on Z = 0.15 m sidewalks at Huajiadi South St corner & SE service opening
    pedestrian(root.child((-22.4, 26.5, 0.15), -pi * 0.5), tm, tm["ink"], tm["denim"], index=1, winter=True)
    pedestrian(root.child((-23.8, 32.0, 0.15), pi * 0.5), tm, tm["clay"], tm["ink"], index=2, winter=True)
    pedestrian(root.child((9.35, 64.2, 0.15), pi * 0.5), tm, tm["sage"], tm["denim"], index=4, winter=True)
