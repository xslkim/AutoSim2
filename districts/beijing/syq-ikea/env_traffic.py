"""IKEA frontage winter tree & hedge belt, highway lamps/signage, and grounded multi-lane & parking traffic (C04 syq-ikea).

Reuses `tools/beijing_assets/foliage.py` (`winter_street_tree`, `evergreen_cypress`, `hedge_fringe`) and
`tools/beijing_assets/traffic.py` (`palette`, `car`, `bus`, `cycle`, `pedestrian`) grounded on road, bridge & parking surfaces.
"""

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from ikea_mall import build_ikea_parking_lot, ikea_palette
from street import IKEA_PREVIEW_ANCHOR_XY, in_core


def curved_twin_lamp(root, pole_mat, lamp_mat, x, y, z0=0.22, yaw=0.0, height=12.0):
    """Tall galvanized twin-arm curved highway lamppost (prominent foreground-right of SYQ_01_facade)."""
    p = root.child((x, y, z0), yaw)
    p.box((0.0, 0.0, 0.03), (0.42, 0.42, 0.06), pole_mat)
    p.cylinder((0.0, 0.0, 0.06), (0.0, 0.0, height - 1.6), 0.145, pole_mat, 12, r2=0.082)
    for side in (-1.0, 1.0):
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


def _exit_sign_gantry(root, steel_mat, blue_mat, white_mat, dark_back, x_pos: float = 38.5):
    """Blue North 4th Ring / Jingmi Rd G101 exit directional signboard on central median."""
    s = root.child((x_pos, 19.3, 0.20), -pi * 0.5)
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
    s.beam((-1.35, -0.185, zc - 0.68), (-1.35, -0.185, zc + 0.70), 0.09, 0.018, white_mat)
    s.beam((-1.35, -0.185, zc - 0.05), (-0.90, -0.185, zc + 0.44), 0.08, 0.018, white_mat)


def build_env(ir, root):
    """Build IKEA frontage winter tree & hedge belt, curved highway lamps, and exit signage."""
    rng = Random(71004)
    steel_galv = ir.mat("SI_E_Galv", "#bcc2c7", kind="metal", rough=0.32, metal=0.72)
    dark_back = ir.mat("SI_E_DarkSteel", "#2f343a", kind="metal", rough=0.45, metal=0.45)
    sign_blue = ir.mat("SI_E_SignBlue", "#1953a0", kind="paint", rough=0.32)
    sign_white = ir.mat("SI_E_SignWhite", "#f1f2ee", kind="paint", rough=0.34)
    lamp_emit = ir.mat("SI_E_Lamp", "#f7efd8", rough=0.25, emit=0.75)
    bark = ir.mat("SI_E_Bark", "#5f584e", rough=0.88)
    lime = ir.mat("SI_E_TreeLime", "#dcdad2", rough=0.82)
    twig = ir.mat("SI_E_Twig", "#534c43", rough=0.85)
    soil = ir.mat("SI_E_Soil", "#4a4237", rough=0.94)
    kerb = ir.mat("SI_E_Kerb", "#918f89", rough=0.78)
    hedge_core = ir.mat("SI_E_HedgeCore", "#4e523a", kind="leaf", rough=0.82)
    hedge_leaves = [
        ir.mat("SI_E_Hedge0", "#595d43", kind="leaf", rough=0.80),
        ir.mat("SI_E_Hedge1", "#6b6549", kind="leaf", rough=0.82),
    ]
    pines = [
        ir.mat("SI_E_Pine0", "#2f442c", kind="leaf", rough=0.76),
        ir.mat("SI_E_Pine1", "#3d5435", kind="leaf", rough=0.74),
        ir.mat("SI_E_Pine2", "#263924", kind="leaf", rough=0.78),
    ]

    # 1. Curved twin-arm ring-road lampposts along SW & NE separator islands (covering Main, Offset & Ref_SYQ_01_facade)
    for lx_l in (-78.0, -36.0, 21.8, 126.5):
        if in_core(lx_l, 5.4, 5.0):
            curved_twin_lamp(root, steel_galv, lamp_emit, lx_l, 5.4, z0=0.22, yaw=0.0, height=11.6)
    for lx_r in (-28.0, 4.5, 34.0, 108.0, 138.0):
        if in_core(lx_r, 32.7, 5.0):
            curved_twin_lamp(root, steel_galv, lamp_emit, lx_r, 32.7, z0=0.18, yaw=0.0, height=11.4)
    # Overpass deck light poles along lx = 57.2 (grounded on parapet Z = 9.60 m)
    for ly_b in (-8.0, 24.0, 56.0):
        curved_twin_lamp(root, steel_galv, lamp_emit, 57.2, ly_b, z0=9.60, yaw=pi * 0.5, height=8.6)

    # 2. Blue highway exit directional sign gantry on central median
    _exit_sign_gantry(root, steel_galv, sign_blue, sign_white, dark_back, x_pos=38.5)

    # 3. Clipped winter hedge with `beijing_assets.foliage.hedge_fringe` along NE separator (ly = 32.7)
    for hx0, hx1, seed_h in ((-46.0, -8.2, 71101), (92.0, 132.0, 71102)):
        hlen = hx1 - hx0
        root.box((0.5 * (hx0 + hx1), 32.70, 0.18 + 0.34), (hlen, 0.86, 0.68), hedge_core)
        hedge_fringe(root.child((hx0, 32.70, 0.18)), Random(seed_h), twig, hedge_leaves, hlen, 0.86, 0.68)

    # 4. Double-row winter deciduous tree belt (`winter_street_tree`) + `evergreen_cypress` in front of IKEA
    #    (Leaving lx in [14.0, 21.2] clear for the IKEA forecourt parking lot entrance driveway!)
    tree_x = (
        -56.0, -44.0, -33.0, -24.5, -18.5, -13.5, -8.8, -4.2,
        0.5, 5.2, 10.2, 22.8, 27.6, 32.5, 96.0, 108.0, 120.0, 132.0,
    )
    for idx, tx in enumerate(tree_x):
        ty = 44.8 + (idx % 2) * 1.85
        if not in_core(tx, ty, 5.5):
            continue
        root.box((tx, ty, 0.16), (1.18, 1.18, 0.04), kerb)
        root.box((tx, ty, 0.185), (1.02, 1.02, 0.02), soil)
        near_ikea_sign = -15.5 <= tx <= -3.0
        sc = rng.uniform(0.84, 0.94) if near_ikea_sign else rng.uniform(0.98, 1.16)
        fine = -20.0 <= tx <= 28.0 and (idx % 2 == 0)
        winter_street_tree(
            root.child((tx, ty, 0.18)),
            Random(71020 + idx),
            bark,
            twig,
            scale=sc,
            fine_branches=fine,
            trunk_sides=12 if fine else 9,
            lime=lime if fine else None,
        )
        if idx % 2 == 0 and ((-22.0 <= tx <= 11.0) or (22.5 <= tx <= 30.0) or (96.0 <= tx <= 124.0)):
            cy_p = 46.8 if tx < 40.0 else 47.4
            if not (13.0 <= tx + 2.1 <= 21.5):
                evergreen_cypress(
                    root.child((tx + 2.1, cy_p, 0.16)),
                    Random(71060 + idx),
                    bark,
                    pines,
                    height=rng.uniform(4.4, 5.6),
                    radius=1.25,
                )


def build_traffic(ir, root):
    """Place grounded `beijing_assets.traffic` cars, transit bus, cyclists & shoppers on roads, bridge & IKEA parking."""
    tm = traffic_palette(ir, prefix="SI_T_")
    # Note: `beijing_assets.traffic` public builders face local +X!
    #   delta_yaw = 0.0      -> driving +X (SE-bound along North 4th Ring Rd toward overpass)
    #   delta_yaw = pi       -> driving -X (NW-bound on opposite main road & IKEA service road)
    #   delta_yaw = +pi * 0.5 -> driving/parked +Y (across overpass deck or nose-in IKEA parking stalls)

    # 1. SE-bound main ring road (ly in [6.6, 18.2], Z = 0.00 m, yaw = 0.0)
    car(root.child((2.2, 14.6, 0.0), 0.0), tm, tm["charcoal_car"], tall=False)
    car(root.child((20.5, 14.2, 0.0), 0.0), tm, tm["maroon"], tall=True)
    car(root.child((33.5, 10.6, 0.0), 0.0), tm, tm["champagne"], tall=True)
    car(root.child((36.2, 14.4, 0.0), 0.0), tm, tm["pearl"], tall=False)
    # Vehicles passing underneath Siyuan West Bridge (lx = 56..72, Z = 0.00 m)
    car(root.child((58.5, 10.6, 0.0), 0.0), tm, tm["bone"], tall=True)
    car(root.child((65.5, 14.4, 0.0), 0.0), tm, tm["silver_warm"], tall=False)
    # Vehicles in front of Ref_SYQ_01_facade (lx = 105.5 -> 152.0, Z = 0.00 m)
    car(root.child((111.5, 14.5, 0.0), 0.0), tm, tm["charcoal_car"], tall=False)
    car(root.child((128.0, 14.2, 0.0), 0.0), tm, tm["maroon"], tall=True)
    car(root.child((142.0, 10.6, 0.0), 0.0), tm, tm["champagne"], tall=True)

    # 2. NW-bound main ring road (ly in [20.4, 31.8], Z = 0.00 m, yaw = pi)
    car(root.child((-22.0, 24.5, 0.0), pi), tm, tm["pearl"], tall=False)
    car(root.child((14.0, 28.0, 0.0), pi), tm, tm["charcoal_car"], tall=False)
    bus(root.child((46.0, 28.2, 0.0), pi), tm, tm["navy_bus"], tm["pearl"], tm["red"])
    car(root.child((62.0, 24.4, 0.0), pi), tm, tm["silver_warm"], tall=False)
    car(root.child((118.0, 27.8, 0.0), pi), tm, tm["pearl"], tall=False)
    car(root.child((136.0, 24.3, 0.0), pi), tm, tm["slate"], tall=True)

    # 3. NE IKEA-frontage auxiliary road (ly in [33.6, 41.5], Z = 0.00 m, yaw = pi) & SW auxiliary cyclist
    car(root.child((3.5, 36.8, 0.0), pi), tm, tm["bone"], tall=True)
    car(root.child((12.8, 37.2, 0.0), pi), tm, tm["red"], tall=False)
    car(root.child((116.0, 36.9, 0.0), pi), tm, tm["bone"], tall=False)
    cycle(root.child((22.5, -3.4, 0.0), 0.0), tm, tm["blue"], electric=True, rider=tm["denim"], summer=False)

    # 4. Upper Siyuan West Bridge roadway deck (Z = 8.85 m flush on bridge asphalt!)
    car(root.child((62.2, 22.0, 8.85), pi * 0.5), tm, tm["pearl"], tall=False)
    car(root.child((66.0, 46.0, 8.85), -pi * 0.5), tm, tm["slate"], tall=True)

    # 5. Organized IKEA Forecourt Surface Parking Stalls & Shoppers (delegated to standalone `ikea_mall.py`)
    build_ikea_parking_lot(
        root.child((IKEA_PREVIEW_ANCHOR_XY[0], IKEA_PREVIEW_ANCHOR_XY[1], 0.0), 0.0),
        ikea_palette(ir),
        sw_width=32.15,
        include_pavement=False,
        include_facilities=False,
        include_vehicles=True,
        tm=tm,
    )
    # Pedestrian climbing lower landing of NE folded-beam stair-ramp (Z = 3.10 m)
    pedestrian(root.child((35.0, 42.95, 3.10), 0.0), tm, tm["sand"], tm["denim"], index=3, winter=True)
