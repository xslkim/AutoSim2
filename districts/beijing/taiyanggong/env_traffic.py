"""Winter hedges, street trees (`beijing_assets.foliage`), Y-arm lamps & grounded traffic (`beijing_assets.traffic`) for `taiyanggong`."""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import MALL_TERRACE_Z


def _y_arm_avenue_lamp(root, pole_mat, head_mat, emit_mat, x: float, y: float, z0: float = 0.16) -> None:
    """Tall twin-arm Y-shaped Beijing avenue streetlight visible down Taiyanggong Middle Rd (`TYG_02_axis`)."""
    p = root.child((x, y, z0))
    p.box((0.0, 0.0, 0.04), (0.34, 0.34, 0.08), head_mat)
    p.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 10.2), 0.13, pole_mat, 10, r2=0.075)
    for side in (-1.0, 1.0):
        p.cylinder((0.0, 0.0, 9.6), (side * 2.15, 0.0, 11.15), 0.045, pole_mat, 8, r2=0.030)
        p.box((side * 2.28, 0.0, 11.18), (0.48, 0.20, 0.08), head_mat)
        p.box((side * 2.28, 0.0, 11.13), (0.40, 0.15, 0.025), emit_mat)


def _signal_mast_arm(root, galv_mat, dark_mat, red_mat, grn_mat, x: float, y: float, span_x: float) -> None:
    """Cantilevered traffic signal mast arm at the Taiyanggong South St intersection (`ly ≈ 97` & `143`)."""
    s = root.child((x, y, 0.16))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.6), 0.13, galv_mat, 10, r2=0.10)
    s.beam((0.0, 0.0, 6.15), (span_x, 0.0, 6.15), 0.14, 0.18, galv_mat)
    for frac in (0.45, 0.82):
        hx = span_x * frac
        s.box((hx, 0.0, 6.15), (0.95, 0.22, 0.36), dark_mat)
        s.box((hx - 0.26, -0.12, 6.15), (0.16, 0.04, 0.16), red_mat)
        s.box((hx + 0.26, -0.12, 6.15), (0.16, 0.04, 0.16), grn_mat)


def _hedge_run(root, rng, twig, hedge_mats, x_mid: float, y0: float, y1: float, width_x: float, z_base: float, height: float, fine: bool) -> None:
    length = y1 - y0
    if length < 0.8:
        return
    cy = 0.5 * (y0 + y1)
    root.box((x_mid, cy, z_base + 0.46 * height), (width_x * 0.88, length, height * 0.92), hedge_mats[0])
    root.box((x_mid, cy, z_base + 0.88 * height), (width_x * 0.72, length - 0.10, height * 0.20), hedge_mats[1])
    if fine:
        # `hedge_fringe` runs along local +X from 0..length; yaw = +pi/2 aligns local +X with +Y (NE along street)!
        hedge_fringe(root.child((x_mid, y0, z_base), pi * 0.5), rng, twig, hedge_mats, length, width_x, height)


def build_env(ir, root) -> None:
    pole_grey = ir.mat("TYG_E_PoleSilver", "#c7ccd0", kind="metal", rough=0.34, metal=0.55)
    dark_trim = ir.mat("TYG_E_DarkMetal", "#272c32", kind="metal", rough=0.44, metal=0.48)
    lamp_emit = ir.mat("TYG_E_LampEmit", "#f6eed8", rough=0.25, emit=0.72)
    sig_red = ir.mat("TYG_E_SigRed", "#d9322a", rough=0.32, emit=0.65)
    sig_grn = ir.mat("TYG_E_SigGreen", "#2ebc66", rough=0.32, emit=0.65)

    hedge_mats = (
        ir.mat("TYG_E_Hedge0", "#27331f", kind="leaf", rough=0.84),
        ir.mat("TYG_E_Hedge1", "#344329", kind="leaf", rough=0.80),
        ir.mat("TYG_E_Hedge2", "#415233", kind="leaf", rough=0.78),
    )
    pine_mats = (
        ir.mat("TYG_E_Pine0", "#1f3023", kind="leaf", rough=0.82),
        ir.mat("TYG_E_Pine1", "#2b402f", kind="leaf", rough=0.79),
        ir.mat("TYG_E_Pine2", "#364f38", kind="leaf", rough=0.76),
    )
    bark = ir.mat("TYG_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("TYG_E_Twig", "#706558", rough=0.84)

    # 1. Right (SE) divider greenbelt hedge (`lx = 9.00`, interrupted at `[-1.1, +0.7]` pedestrian gap!)
    _hedge_run(root, Random(60911), twig, hedge_mats, 9.00, -195.0, -32.0, 1.80, 0.16, 0.88, fine=False)
    _hedge_run(root, Random(60912), twig, hedge_mats, 9.00, -32.0, -1.25, 1.80, 0.16, 0.88, fine=True)
    _hedge_run(root, Random(60913), twig, hedge_mats, 9.00, 0.85, 52.0, 1.80, 0.16, 0.88, fine=True)
    _hedge_run(root, Random(60914), twig, hedge_mats, 9.00, 52.0, 95.8, 1.80, 0.16, 0.88, fine=False)
    _hedge_run(root, Random(60915), twig, hedge_mats, 9.00, 144.2, 295.0, 1.80, 0.16, 0.88, fine=False)

    # 2. Left (NW) divider greenbelt hedge (`lx = -14.70`) & CapitaMall upper retaining planter hedge (`lx = 20.75`)
    _hedge_run(root, Random(60916), twig, hedge_mats, -14.70, -195.0, 95.8, 1.70, 0.16, 0.84, fine=False)
    _hedge_run(root, Random(60917), twig, hedge_mats, -14.70, 144.2, 295.0, 1.70, 0.16, 0.84, fine=False)
    _hedge_run(root, Random(60918), twig, hedge_mats, 20.75, -84.0, 13.8, 0.95, 0.78, 0.62, fine=True)
    _hedge_run(root, Random(60919), twig, hedge_mats, 20.75, 27.2, 51.5, 0.95, 0.78, 0.62, fine=False)

    # 3. Winter street trees along SE divider, CapitaMall sidewalk/terrace & NW avenue (`TYG_02_axis` & `TYG_02_facade`!)
    for idx, ty in enumerate((-22.0, -9.5, 5.5, 16.5, 28.5, 41.0, 56.0, 72.0, 88.0)):
        near = -14.0 <= ty <= 35.0
        winter_street_tree(
            root.child((9.00, float(ty), 0.16)),
            Random(60930 + idx),
            bark,
            twig,
            scale=0.82 if near else 0.88,
            fine_branches=near,
            trunk_sides=14 if near else 9,
        )
    # Taller winter broadleaf trees along CapitaMall outer sidewalk (`lx = 19.1`, `TYG_02_facade` foreground trees!)
    for idx, ty in enumerate((-16.0, -4.5, 7.2, 18.8, 30.5, 43.0)):
        winter_street_tree(
            root.child((19.10, float(ty), 0.15)),
            Random(60950 + idx),
            bark,
            twig,
            scale=1.05,
            fine_branches=(-10.0 <= ty <= 26.0),
            trunk_sides=14 if (-10.0 <= ty <= 26.0) else 9,
        )
    # NW trees & evergreen grove near left intersection corner (`TYG_02_axis` left-midground!)
    for idx, ty in enumerate(range(-120, 92, 16)):
        winter_street_tree(root.child((-14.70, float(ty), 0.16)), Random(60970 + idx), bark, twig, scale=0.86)
    for idx, ty in enumerate(range(152, 290, 18)):
        winter_street_tree(root.child((9.00, float(ty), 0.16)), Random(60990 + idx), bark, twig, scale=0.90)
        winter_street_tree(root.child((-14.70, float(ty), 0.16)), Random(61010 + idx), bark, twig, scale=0.90)
    for idx, (px, py) in enumerate(((-25.5, 74.0), (-26.8, 82.0), (-24.5, 90.0), (-28.5, 86.0))):
        evergreen_cypress(root.child((px, py, 0.15)), Random(61040 + idx), bark, pine_mats, height=7.4, radius=1.6)

    # 4. Twin-arm Y-shaped streetlights (`TYG_02_axis` & white utility pole at `ly = 3.2` in `TYG_02_facade`!)
    for ly_lamp in (-145.0, -95.0, -46.0, 3.2, 52.0, 94.0, 152.0, 204.0, 256.0):
        _y_arm_avenue_lamp(root, pole_grey, dark_trim, lamp_emit, 9.00, ly_lamp, z0=0.16)
        _y_arm_avenue_lamp(root, pole_grey, dark_trim, lamp_emit, -14.70, ly_lamp + 12.0, z0=0.16)

    # 5. Intersection traffic signal mast arms (`ly = 96.5` & `143.5`)
    _signal_mast_arm(root, pole_grey, dark_trim, sig_red, sig_grn, 8.8, 96.5, -9.8)
    _signal_mast_arm(root, pole_grey, dark_trim, sig_red, sig_grn, -14.5, 143.5, 9.8)


def build_traffic(ir, root) -> None:
    """Grounded avenue traffic, SE service-lane parked cars & winter pedestrians (`beijing_assets.traffic`)."""
    m = traffic_palette(ir, prefix="TYG_T_")
    bus_white = ir.mat("TYG_T_BusWhite", "#ecebe5", kind="paint", rough=0.25, metal=0.12)
    bus_blue = ir.mat("TYG_T_BusBlue", "#255799", kind="paint", rough=0.27, metal=0.20)

    # `traffic.car`, `cycle`, `pedestrian` face local `+X`:
    #   +Y (NE along Taiyanggong Middle Rd) => yaw = +pi / 2
    #   -Y (SW oncoming)                    => yaw = -pi / 2
    ne_yaw = pi * 0.5
    sw_yaw = -pi * 0.5

    # 1. Signature black sedan driving NE ahead in middle lane (`(2.35, 15.8)` — seen in BOTH `TYG_02_axis` & `TYG_02_facade`!)
    car(root.child((2.35, 15.8, 0.0), ne_yaw), m, m["charcoal_car"], tall=False)
    # Distant vehicles & transit bus approaching Taiyanggong South St intersection (`TYG_02_axis` center!)
    car(root.child((-1.15, 68.0, 0.0), ne_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((2.40, 82.0, 0.0), ne_yaw), m, m["pearl"], tall=False)
    # Transit bus ahead at `ly = 92.0`
    b_sc = root.child((5.65, 90.0, 0.0))
    b_sc.box((0.0, 0.0, 1.65), (2.46, 11.2, 2.55), bus_white)
    b_sc.box((0.0, 0.0, 0.68), (2.48, 11.24, 0.62), bus_blue)

    # 2. SE Service-Lane (`辅路`, `lx = 15.85`) Unbroken Parked Fleet + Yellow Delivery E-Bike (`TYG_02_facade` foreground!)
    parked_se = (
        (-5.8, "charcoal_car", True),
        (1.6, "pearl", False),
        (8.4, "silver_warm", True),
        (15.2, "silver_warm", False),
        (22.0, "slate", True),
        (29.0, "bone", True),
        (36.2, "pearl", False),
        (43.5, "charcoal_car", False),
    )
    for py_p, col_k, is_suv in parked_se:
        car(root.child((15.85, py_p, 0.0), ne_yaw), m, m[col_k], tall=is_suv)
    # Yellow delivery rider on SE service lane (`ly = 25.5`, visible in `TYG_02_axis` & `TYG_02_facade`!)
    cycle(root.child((12.8, 25.5, 0.0), ne_yaw), m, m["sun"], electric=True, rider=m["sun"], summer=False)

    # 3. SW-bound oncoming cars & NW service-lane parked cars (`TYG_02_axis` left!)
    car(root.child((-8.4, 54.0, 0.0), sw_yaw), m, m["pearl"], tall=False)
    car(root.child((-5.2, 112.0, 0.0), sw_yaw), m, m["slate"], tall=True)
    for py_nw, col_nw in ((12.0, "charcoal_car"), (22.0, "silver_warm"), (32.0, "pearl"), (44.0, "slate")):
        car(root.child((-20.4, py_nw, 0.0), sw_yaw), m, m[col_nw], tall=False)

    # 4. Grounded winter pedestrians on CapitaMall raised promenade (`Z = 0.65 m`) & outer sidewalks (`Z = 0.15 m`)
    pedestrian(root.child((22.8, 16.5, MALL_TERRACE_Z), ne_yaw), m, m["ink"], m["denim"], index=0, winter=True)
    pedestrian(root.child((23.4, 21.2, MALL_TERRACE_Z), sw_yaw), m, m["clay"], m["ink"], index=1, winter=True)
    pedestrian(root.child((18.6, 11.0, 0.15), ne_yaw), m, m["sage"], m["denim"], index=2, winter=True)
    pedestrian(root.child((-23.8, 24.0, 0.15), sw_yaw), m, m["ink"], m["ink"], index=3, winter=True)
