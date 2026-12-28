"""BJ07 C12 `guangqu` environment & detailed sculpted vehicles (blue express cargo trike, commercial MPV & Baiziwan curb parking)."""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import LOFT_TERRACE_Z


def _street_lamp(root, pole_mat, emit_mat, x: float, y: float, arm_dy: float) -> None:
    p = root.child((x, y, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 8.6), 0.10, pole_mat, 10, r2=0.065)
    p.beam((0.0, 0.0, 8.35), (0.0, arm_dy, 8.65), 0.06, 0.08, pole_mat)
    p.box((0.0, arm_dy, 8.60), (0.24, 0.44, 0.06), emit_mat)


def build_env(ir, root) -> None:
    bark = ir.mat("GQ_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("GQ_E_Twig", "#706558", rough=0.84)
    pole_galv = ir.mat("GQ_E_Galv", "#a8afb6", kind="metal", rough=0.38, metal=0.62)
    dark_box = ir.mat("GQ_E_DarkBox", "#262b30", kind="metal", rough=0.48, metal=0.42)
    sign_blue = ir.mat("GQ_E_SignBlue", "#1f58a6", kind="paint", rough=0.35)
    lamp_emit = ir.mat("GQ_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    pine_mats = (
        ir.mat("GQ_E_Pine0", "#223424", kind="leaf", rough=0.82),
        ir.mat("GQ_E_Pine1", "#2e4430", kind="leaf", rough=0.79),
        ir.mat("GQ_E_Pine2", "#3a543b", kind="leaf", rough=0.76),
    )

    # 1. Sub-Site A (`E13_axis`): Left sidewalk winter trees, trash bin (`(12.2, -489.6)`), pines & Guanghua Ave signal!
    for idx, tx in enumerate((15.5, -26.0, -48.0, -72.0, -98.0, -128.0)):
        winter_street_tree(
            root.child((tx, -490.2, 0.15)),
            Random(71240 + idx),
            bark,
            twig,
            scale=0.86,
            fine_branches=(tx > -35.0),
            trunk_sides=12 if (tx > -35.0) else 9,
        )
    root.box((12.2, -489.6, 0.62), (0.86, 0.44, 0.96), dark_box)
    for idx, px in enumerate((-22.0, -30.0, -38.0)):
        evergreen_cypress(root.child((px, -495.0, 0.15)), Random(71260 + idx), bark, pine_mats, height=5.8, radius=1.35)

    root.cylinder((-18.5, -484.2, 0.15), (-18.5, -484.2, 6.2), 0.13, pole_galv, 10)
    root.beam((-18.5, -484.2, 5.85), (-18.5, -474.5, 5.85), 0.14, 0.16, pole_galv)
    for sy_sig in (-480.2, -476.5):
        root.box((-18.5, sy_sig, 5.85), (0.24, 0.36, 0.88), dark_box)
    for lx_a in (-135.0, -85.0, -38.0, 26.0, 68.0):
        _street_lamp(root, pole_galv, lamp_emit, lx_a, -484.2, 1.8)

    # 2. Sub-Site B (`E13_facade`): Baiziwan South 1st Rd Winter Street Trees, Trash Bin & Road Sign!
    for idx, tx in enumerate((98.0, 106.2, 114.8, 126.5, 140.0, 155.0, 172.0, 190.0, 210.0, 234.0)):
        near = 96.0 <= tx <= 145.0
        winter_street_tree(
            root.child((tx, 7.85, 0.15)),
            Random(71280 + idx),
            bark,
            twig,
            scale=0.92 if near else 0.88,
            fine_branches=near,
            trunk_sides=14 if near else 9,
        )
    for idx, tx in enumerate(range(98, 248, 16)):
        winter_street_tree(root.child((float(tx), 26.4, 0.15)), Random(71310 + idx), bark, twig, scale=0.88)

    root.box((108.2, 8.05, 0.68), (0.92, 0.48, 1.05), dark_box)
    for lx_b in (82.0, 124.0, 162.0, 200.0, 238.0):
        _street_lamp(root, pole_galv, lamp_emit, lx_b, 8.2, 1.6)
    root.cylinder((248.0, 8.4, 0.15), (248.0, 8.4, 5.5), 0.10, pole_galv, 8)
    root.beam((248.0, 8.4, 5.2), (248.0, 12.2, 5.2), 0.10, 0.12, pole_galv)
    root.box((247.9, 10.6, 5.2), (0.08, 2.8, 1.6), sign_blue)


def _detailed_commercial_van(scope, m) -> None:
    """Grounded detailed white commercial minivan (`+X` forward!) replacing the plain white box in `E13_axis` & `E13_facade`."""
    r_w = 0.33
    scope.box((0.0, 0.0, 0.45), (3.88, 1.44, 0.42), m["liner"])
    for ax in (-1.32, 1.30):
        for sy in (-1.0, 1.0):
            yw = sy * 0.77
            scope.cylinder((ax, yw - sy * 0.11, r_w), (ax, yw + sy * 0.11, r_w), r_w, m["rubber"], 18)
            scope.cylinder((ax, yw + sy * 0.112, r_w), (ax, yw + sy * 0.122, r_w), r_w * 0.58, m["alloy"], 12)
    scope.box((0.0, 0.0, 0.68), (4.30, 1.68, 0.84), m["pearl"])
    scope.box((-0.12, 0.0, 1.24), (3.10, 1.42, 0.70), m["cabin"])
    win_v = [
        (-2.06, -0.81, 1.10), (1.42, -0.80, 1.10), (1.02, -0.74, 1.74), (-1.94, -0.75, 1.74),
        (-2.06, 0.81, 1.10), (1.42, 0.80, 1.10), (1.02, 0.74, 1.74), (-1.94, 0.75, 1.74),
    ]
    scope.mesh(win_v, ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (0, 3, 7, 4)), m["windshield"])
    scope.box((-0.44, 0.0, 1.80), (2.98, 1.48, 0.12), m["pearl"])
    for sy in (-1.0, 1.0):
        scope.beam((1.40, sy * 0.79, 1.10), (1.01, sy * 0.73, 1.75), 0.09, 0.08, m["pearl"])
        for xp in (0.28, -0.86, -1.96):
            scope.beam((xp, sy * 0.80, 1.10), (xp - 0.04, sy * 0.74, 1.75), 0.09, 0.07, m["liner"] if xp > -1.8 else m["pearl"])
        scope.box((1.14, sy * 0.91, 1.22), (0.13, 0.15, 0.19), m["liner"])
        # Front headlamps & Rear vertical tail-lamp clusters
        scope.box((2.14, sy * 0.62, 0.80), (0.06, 0.26, 0.17), m["lamp"])
        scope.box((-2.10, sy * 0.74, 1.16), (0.06, 0.14, 0.60), m["tail_led"])
        scope.box((-2.12, sy * 0.74, 1.22), (0.03, 0.11, 0.12), m["amber"])
    scope.box((2.16, 0.0, 0.76), (0.04, 0.92, 0.22), m["liner"])
    scope.box((2.18, 0.0, 0.45), (0.03, 0.42, 0.14), m["plate"])
    scope.box((-2.15, 0.0, 0.76), (0.03, 0.42, 0.14), m["plate"])
    scope.box((-2.15, 0.0, 0.35), (0.10, 1.68, 0.20), m["ash"])


def _detailed_blue_cargo_tricycle(scope, m, trike_blue) -> None:
    """Grounded sculpted blue electric express cargo tricycle (`蓝色电动三轮快递车`, `E13_axis` left bike lane!)."""
    # Front steered wheel & fender + rear axle wheels (`Z = 0.000 m` contact)
    r_f, r_r = 0.25, 0.27
    scope.cylinder((1.12, -0.05, r_f), (1.12, 0.05, r_f), r_f, m["rubber"], 14)
    scope.box((1.08, 0.0, 0.46), (0.34, 0.18, 0.12), trike_blue)
    for sy in (-0.52, 0.52):
        scope.cylinder((-0.78, sy - 0.06, r_r), (-0.78, sy + 0.06, r_r), r_r, m["rubber"], 14)
    # Cab cowling, rider seat, windshield & round headlamp (`+X` forward!)
    scope.box((0.58, 0.0, 0.62), (0.76, 0.94, 0.52), trike_blue)
    scope.box((0.35, 0.0, 1.05), (0.62, 0.88, 0.88), m["cabin"])
    scope.box((0.76, 0.0, 1.22), (0.08, 0.86, 0.64), m["windshield"])
    scope.cylinder((0.96, 0.0, 0.78), (1.02, 0.0, 0.78), 0.10, m["lamp"], 10)
    # White/silver insulated express cargo box (`-X` rear) with blue frame & rear reflectors
    scope.box((-0.62, 0.0, 0.96), (1.48, 1.10, 1.18), m["bone"])
    scope.box((-0.62, 0.0, 0.40), (1.52, 1.14, 0.12), trike_blue)
    for sy in (-0.42, 0.42):
        scope.box((-1.37, sy, 0.62), (0.03, 0.16, 0.08), m["tail_led"])


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="GQ_T_")
    trike_blue = ir.mat("GQ_T_TrikeBlue", "#2a7cc4", kind="paint", rough=0.32)
    quilt_navy = ir.mat("GQ_T_QuiltNavy", "#253852", kind="plain", rough=0.76)

    # 1. Sub-Site A (`E13_axis`): Detailed oncoming white minivan, sculpted blue cargo trike, shared bikes & under-bridge traffic!
    _detailed_commercial_van(root.child((-2.5, -477.8, 0.0), 0.0), m)
    _detailed_blue_cargo_tricycle(root.child((6.8, -486.2, 0.0), 0.10), m, trike_blue)
    # Parked yellow/blue shared bicycles along the left sidewalk (`E13_axis` far-left!)
    for bx_s, col_b in ((16.8, "sun"), (18.4, "blue"), (-23.5, "sun"), (-25.2, "sun")):
        cycle(root.child((bx_s, -489.8, 0.15), 0.35), m, m[col_b], electric=False, rider=None)
    car(root.child((-38.0, -479.8, 0.0), pi), m, m["charcoal_car"], tall=False)
    car(root.child((-64.0, -476.8, 0.0), 0.0), m, m["silver_warm"], tall=False)
    car(root.child((-44.0, -463.2, 0.0), pi), m, m["pearl"], tall=False)
    car(root.child((-16.0, -460.8, 0.0), pi), m, m["charcoal_car"], tall=True)

    # 2. Sub-Site B (`E13_facade`): Detailed curbside white minivan (`(110.4, 11.2)`), richer bilateral curb parking & e-bikes!
    _detailed_commercial_van(root.child((110.4, 11.2, 0.0), 0.0), m)
    car(root.child((102.6, 10.1, 0.0), 0.02), m, m["maroon"], tall=False)
    e_sc = root.child((106.8, 11.8, 0.0), 0.08)
    cycle(e_sc, m, m["pearl"], electric=True, rider=None)
    e_sc.box((0.22, 0.0, 0.65), (0.38, 0.48, 0.50), quilt_navy)

    for px_eb, col_k, suv in (
        (118.8, "pearl", False),
        (125.2, "silver_warm", True),
        (131.6, "pearl", False),
        (138.0, "charcoal_car", False),
        (144.4, "bone", True),
        (150.8, "slate", False),
        (157.2, "pearl", True),
        (164.0, "silver_warm", False),
    ):
        car(root.child((px_eb, 10.9, 0.0), 0.0), m, m[col_k], tall=suv)

    # Active eastbound car ahead in driving lane + rich westbound curb-parked fleet (`ly = 23.1`)
    car(root.child((172.0, 14.3, 0.0), 0.0), m, m["charcoal_car"], tall=False)
    for px_wb, col_w, suv_w in (
        (106.2, "charcoal_car", False),
        (114.6, "charcoal_car", True),
        (124.5, "silver_warm", False),
        (132.8, "charcoal_car", False),
        (141.2, "pearl", True),
        (149.8, "slate", False),
        (158.5, "charcoal_car", False),
    ):
        car(root.child((px_wb, 23.1, 0.0), pi), m, m[col_w], tall=suv_w)

    # Parked delivery e-bikes & pedestrians on Yanhai Silo City lower sidewalk & raised retail terrace (`Z = 0.75 m`)
    for ex_t, col_e in ((115.2, "sun"), (128.5, "pearl"), (149.0, "blue")):
        cycle(root.child((ex_t, 6.8, 0.15), 1.2), m, m[col_e], electric=True, rider=None)
    pedestrian(root.child((113.5, 4.2, LOFT_TERRACE_Z), 0.0), m, m["blue"], m["denim"], index=0, winter=True)
    pedestrian(root.child((121.0, -2.8, LOFT_TERRACE_Z), 0.0), m, m["ink"], m["ink"], index=1, winter=True)
    pedestrian(root.child((132.5, -3.4, LOFT_TERRACE_Z), pi), m, m["clay"], m["denim"], index=2, winter=True)
    pedestrian(root.child((104.0, 27.2, 0.15), 0.0), m, m["ink"], m["denim"], index=3, winter=True)
