"""Winter street trees (`beijing_assets.foliage`), signals & grounded vehicles (`beijing_assets.traffic`) for C12 `guangqu`."""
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

    # 1. Sub-Site A (`E13_axis`): Left sidewalk winter saplings, evergreen pines & Guanghua Ave signal gantry!
    for idx, tx in enumerate((12.5, -26.0, -48.0, -72.0, -98.0, -128.0)):
        winter_street_tree(
            root.child((tx, -490.2, 0.15)),
            Random(61240 + idx),
            bark,
            twig,
            scale=0.85,
            fine_branches=(tx > -35.0),
            trunk_sides=12 if (tx > -35.0) else 9,
        )
    for idx, px in enumerate((-22.0, -30.0, -38.0)):
        evergreen_cypress(root.child((px, -494.5, 0.15)), Random(61260 + idx), bark, pine_mats, height=5.8, radius=1.35)

    # Traffic signal mast arm at Guanghua Ave intersection (`lx = -18.5, ly = -484.2`, visible ahead-center in `E13_axis`!)
    root.cylinder((-18.5, -484.2, 0.15), (-18.5, -484.2, 6.2), 0.13, pole_galv, 10)
    root.beam((-18.5, -484.2, 5.85), (-18.5, -474.5, 5.85), 0.14, 0.16, pole_galv)
    for sy_sig in (-480.2, -476.5):
        root.box((-18.5, sy_sig, 5.85), (0.24, 0.36, 0.88), dark_box)
    for lx_a in (-135.0, -85.0, -38.0, 22.0, 68.0):
        _street_lamp(root, pole_galv, lamp_emit, lx_a, -484.2, 1.8)

    # 2. Sub-Site B (`E13_facade`): Baiziwan South 1st Rd Winter Street Trees, Trash Bin & Road Sign!
    for idx, tx in enumerate((98.0, 106.2, 114.8, 126.5, 140.0, 155.0, 172.0, 190.0, 210.0, 234.0)):
        near = 96.0 <= tx <= 145.0
        winter_street_tree(
            root.child((tx, 7.85, 0.15)),
            Random(61280 + idx),
            bark,
            twig,
            scale=0.92 if near else 0.88,
            fine_branches=near,
            trunk_sides=14 if near else 9,
        )
    for idx, tx in enumerate(range(92, 248, 16)):
        winter_street_tree(root.child((float(tx), 26.4, 0.15)), Random(61310 + idx), bark, twig, scale=0.88)

    # Dark street trash bin & lamp poles along Baiziwan South 1st Rd (`(108.2, 8.1)` in `E13_facade` right-foreground!)
    root.box((108.2, 8.05, 0.68), (0.92, 0.48, 1.05), dark_box)
    for lx_b in (88.0, 124.0, 162.0, 200.0, 238.0):
        _street_lamp(root, pole_galv, lamp_emit, lx_b, 8.2, 1.6)
    # Distant blue directional road sign (`lx = 248.0, ly = 8.4`, visible at vanishing point of `E13_facade`!)
    root.cylinder((248.0, 8.4, 0.15), (248.0, 8.4, 5.5), 0.10, pole_galv, 8)
    root.beam((248.0, 8.4, 5.2), (248.0, 12.2, 5.2), 0.10, 0.12, pole_galv)
    root.box((247.9, 10.6, 5.2), (0.08, 2.8, 1.6), sign_blue)


def _white_minivan(scope, m) -> None:
    """Classic white commercial minivan (`面包车`, seen in BOTH `E13_axis` center & `E13_facade` curbside!)."""
    scope.box((0.0, 0.0, 0.62), (4.35, 1.68, 0.60), m["pearl"])
    scope.box((0.0, 0.0, 1.38), (4.22, 1.64, 0.98), m["pearl"])
    scope.box((0.05, 0.0, 1.44), (3.78, 1.68, 0.62), m["windshield"])
    for ax in (-1.35, 1.35):
        for sy in (-0.78, 0.78):
            scope.cylinder((ax, sy - 0.10, 0.32), (ax, sy + 0.10, 0.32), 0.32, m["rubber"], 12)


def _blue_cargo_tricycle(scope, m, trike_blue) -> None:
    """Blue enclosed electric cargo tricycle (`蓝色电动三轮货车`, `E13_axis` left bike lane!)."""
    scope.box((0.55, 0.0, 0.85), (1.05, 1.05, 1.15), trike_blue)
    scope.box((-0.65, 0.0, 0.92), (1.45, 1.12, 1.25), m["bone"])
    scope.cylinder((1.05, 0.0, 0.26), (1.05, 0.08, 0.26), 0.26, m["rubber"], 10)
    for sy in (-0.52, 0.52):
        scope.cylinder((-0.85, sy - 0.06, 0.26), (-0.85, sy + 0.06, 0.26), 0.26, m["rubber"], 10)


def build_traffic(ir, root) -> None:
    m = traffic_palette(ir, prefix="GQ_T_")
    trike_blue = ir.mat("GQ_T_TrikeBlue", "#2d7ec7", kind="paint", rough=0.34)

    # 1. Sub-Site A (`E13_axis`): Center oncoming white minivan (`(3.2, -478.0)`), left blue cargo tricycle (`(6.5, -485.8)`), & under-bridge cars!
    _white_minivan(root.child((-2.5, -477.8, 0.0), 0.0), m)
    _blue_cargo_tricycle(root.child((6.8, -485.8, 0.02), 0.12), m, trike_blue)
    car(root.child((-38.0, -479.8, 0.0), pi), m, m["charcoal_car"], tall=False)
    car(root.child((-44.0, -463.2, 0.0), pi), m, m["pearl"], tall=False)
    car(root.child((-16.0, -460.8, 0.0), pi), m, m["charcoal_car"], tall=True)

    # 2. Sub-Site B (`E13_facade`): Curb-parked white minivan (`(110.2, 11.4)`), foreground dark sedan, e-bike & opposing cars!
    _white_minivan(root.child((110.4, 11.3, 0.0), 0.0), m)
    car(root.child((102.6, 10.1, 0.0), 0.02), m, m["maroon"], tall=False)
    cycle(root.child((106.8, 11.8, 0.0), 0.08), m, m["pearl"], electric=True, rider=None)
    for px_eb, col_k, suv in (
        (119.5, "pearl", False),
        (126.5, "silver_warm", True),
        (134.0, "pearl", False),
        (142.0, "charcoal_car", False),
        (151.0, "bone", True),
    ):
        car(root.child((px_eb, 11.0, 0.0), 0.0), m, m[col_k], tall=suv)

    # Opposing westbound parked & moving black sedans on left (`ly = 23.2`, `E13_facade` left!)
    for px_wb, col_w, suv_w in (
        (106.5, "charcoal_car", False),
        (115.8, "charcoal_car", True),
        (129.0, "silver_warm", False),
        (141.0, "charcoal_car", False),
    ):
        car(root.child((px_wb, 23.1, 0.0), pi), m, m[col_w], tall=suv_w)

    # Winter pedestrians on Yanhai Silo City raised retail terrace (`Z = 0.75 m`) & steps
    pedestrian(root.child((113.5, 4.2, LOFT_TERRACE_Z), 0.0), m, m["blue"], m["denim"], index=0, winter=True)
    pedestrian(root.child((121.0, -2.8, LOFT_TERRACE_Z), 0.0), m, m["ink"], m["ink"], index=1, winter=True)
    pedestrian(root.child((132.5, -3.4, LOFT_TERRACE_Z), pi), m, m["clay"], m["denim"], index=2, winter=True)
