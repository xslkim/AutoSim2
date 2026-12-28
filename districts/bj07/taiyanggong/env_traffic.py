"""BJ07 C09 `taiyanggong` tree-occlusion tuning & denser avenue/crossroad vehicle fleet (`beijing_assets.traffic`).

Key BJ07 upgrades:
  1. Repositions & scales foreground SE sidewalk/divider winter saplings (`核对...前景树遮挡`) so they frame — rather than
     slice across — the folded green-chevron `SEPHORA` canopy (`ly in [13.4, 25.4]`), `4F` wall billboards, and `CapitaMall` corner sign!
  2. Enriches avenue & intersection traffic (`改善...车流稀疏`): replaces the plain box bus at `ly = 90` with a full
     windowed/wheeled Beijing transit bus and adds grounded multi-lane NE-bound, SW-bound & cross-street traffic.
"""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import MALL_TERRACE_Z


def _y_arm_avenue_lamp(root, pole_mat, head_mat, emit_mat, x: float, y: float, z0: float = 0.16) -> None:
    p = root.child((x, y, z0))
    p.box((0.0, 0.0, 0.04), (0.34, 0.34, 0.08), head_mat)
    p.cylinder((0.0, 0.0, 0.08), (0.0, 0.0, 10.2), 0.13, pole_mat, 10, r2=0.075)
    for side in (-1.0, 1.0):
        p.cylinder((0.0, 0.0, 9.6), (side * 2.15, 0.0, 11.15), 0.045, pole_mat, 8, r2=0.030)
        p.box((side * 2.28, 0.0, 11.18), (0.48, 0.20, 0.08), head_mat)
        p.box((side * 2.28, 0.0, 11.13), (0.40, 0.15, 0.025), emit_mat)


def _signal_mast_arm(root, galv_mat, dark_mat, red_mat, grn_mat, x: float, y: float, span_x: float) -> None:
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

    # 1. Right (SE) divider greenbelt hedge (`lx = 9.00`, interrupted cleanly at `[-1.25, +0.85]` pedestrian gap & `[68.0, 77.0]` slip!)
    _hedge_run(root, Random(70911), twig, hedge_mats, 9.00, -195.0, -32.0, 1.80, 0.16, 0.88, fine=False)
    _hedge_run(root, Random(70912), twig, hedge_mats, 9.00, -32.0, -1.35, 1.80, 0.16, 0.88, fine=True)
    _hedge_run(root, Random(70913), twig, hedge_mats, 9.00, 0.95, 52.0, 1.80, 0.16, 0.88, fine=True)
    _hedge_run(root, Random(70914), twig, hedge_mats, 9.00, 52.0, 67.8, 1.80, 0.16, 0.88, fine=False)
    _hedge_run(root, Random(70915), twig, hedge_mats, 9.00, 77.2, 95.8, 1.80, 0.16, 0.88, fine=False)
    _hedge_run(root, Random(70916), twig, hedge_mats, 9.00, 144.2, 295.0, 1.80, 0.16, 0.88, fine=False)

    # 2. Left (NW) divider greenbelt hedge (`lx = -14.70`) & CapitaMall upper retaining planter hedge (`lx = 20.75`)
    _hedge_run(root, Random(70917), twig, hedge_mats, -14.70, -195.0, -64.2, 1.70, 0.16, 0.84, fine=False)
    _hedge_run(root, Random(70918), twig, hedge_mats, -14.70, -54.8, 95.8, 1.70, 0.16, 0.84, fine=False)
    _hedge_run(root, Random(70919), twig, hedge_mats, -14.70, 144.2, 295.0, 1.70, 0.16, 0.84, fine=False)
    _hedge_run(root, Random(70920), twig, hedge_mats, 20.75, -84.0, 13.2, 0.95, 0.78, 0.62, fine=True)
    _hedge_run(root, Random(70921), twig, hedge_mats, 20.75, 26.8, 53.5, 0.95, 0.78, 0.62, fine=False)

    # 3. Tuned Winter Street Trees (`核对前景树遮挡`!):
    #    Keep `ly in [13.5, 24.5]` open on the SE sidewalk (`lx = 19.1`) and scale young divider saplings to `0.76`
    #    so the `SEPHORA` folded chevron canopy, `4F` billboards, and `CapitaMall` corner logo read clearly!
    for idx, ty in enumerate((-24.0, -10.5, 6.2, 24.8, 43.0, 58.0, 84.0)):
        near = -14.0 <= ty <= 32.0
        winter_street_tree(
            root.child((9.00, float(ty), 0.16)),
            Random(70930 + idx),
            bark,
            twig,
            scale=0.75 if near else 0.86,
            fine_branches=near,
            trunk_sides=14 if near else 9,
        )
    for idx, ty in enumerate((-18.5, -7.2, 8.8, 28.2, 46.5)):
        winter_street_tree(
            root.child((19.10, float(ty), 0.15)),
            Random(70950 + idx),
            bark,
            twig,
            scale=0.92,
            fine_branches=(-10.0 <= ty <= 30.0),
            trunk_sides=14 if (-10.0 <= ty <= 30.0) else 9,
        )

    for idx, ty in enumerate(range(-120, 92, 16)):
        if -65 <= ty <= -54:
            continue
        winter_street_tree(root.child((-14.70, float(ty), 0.16)), Random(70970 + idx), bark, twig, scale=0.86)
    for idx, ty in enumerate(range(152, 290, 18)):
        winter_street_tree(root.child((9.00, float(ty), 0.16)), Random(70990 + idx), bark, twig, scale=0.90)
        winter_street_tree(root.child((-14.70, float(ty), 0.16)), Random(71010 + idx), bark, twig, scale=0.90)
    for idx, (px, py) in enumerate(((-25.5, 74.0), (-26.8, 82.0), (-24.5, 90.0), (-28.5, 86.0))):
        evergreen_cypress(root.child((px, py, 0.15)), Random(71040 + idx), bark, pine_mats, height=7.4, radius=1.6)

    for ly_lamp in (-145.0, -95.0, -46.0, 2.6, 52.0, 94.0, 152.0, 204.0, 256.0):
        _y_arm_avenue_lamp(root, pole_grey, dark_trim, lamp_emit, 9.00, ly_lamp, z0=0.16)
        _y_arm_avenue_lamp(root, pole_grey, dark_trim, lamp_emit, -14.70, ly_lamp + 12.0, z0=0.16)

    _signal_mast_arm(root, pole_grey, dark_trim, sig_red, sig_grn, 8.8, 96.5, -9.8)
    _signal_mast_arm(root, pole_grey, dark_trim, sig_red, sig_grn, -14.5, 143.5, 9.8)


def _detailed_transit_bus(scope, m, bus_white, bus_blue) -> None:
    """Grounded Beijing public transit bus (`+Y` forward!) with wheels, glazing, dark interior, pillars & tail-lamps."""
    r_w = 0.49
    scope.box((0.0, 0.0, 0.56), (2.28, 11.1, 0.50), m["liner"])
    for ay in (-3.25, 3.15):
        for sx in (-1.0, 1.0):
            xw = sx * 1.14
            scope.cylinder((xw - sx * 0.14, ay, r_w), (xw + sx * 0.14, ay, r_w), r_w, m["rubber"], 18)
            scope.cylinder((xw + sx * 0.142, ay, r_w), (xw + sx * 0.155, ay, r_w), r_w * 0.58, m["alloy"], 12)
    scope.box((0.0, 0.0, 0.72), (2.48, 11.4, 0.72), bus_blue)
    scope.box((0.0, 0.0, 1.24), (2.48, 11.4, 0.34), bus_white)
    scope.box((0.0, 0.0, 2.02), (2.28, 10.9, 1.30), m["cabin"])
    scope.box((0.0, 0.0, 2.04), (2.44, 11.3, 1.26), m["windshield"])
    scope.box((0.0, 0.0, 2.86), (2.46, 11.3, 0.38), bus_white)
    scope.box((0.0, -0.3, 3.16), (1.76, 6.4, 0.24), bus_white)
    for yp in (-5.5, -3.8, -2.1, -0.4, 1.3, 3.0, 4.7, 5.52):
        for sx in (-1.22, 1.22):
            scope.box((sx, yp, 2.04), (0.04, 0.12, 1.28), m["liner"])
    for sx in (-0.96, 0.96):
        scope.box((sx, -5.71, 1.05), (0.18, 0.05, 0.62), m["tail_led"])
        scope.box((sx, 5.71, 0.82), (0.30, 0.05, 0.18), m["lamp"])
    scope.box((0.0, -5.71, 2.78), (1.35, 0.05, 0.22), m["display"])


def build_traffic(ir, root) -> None:
    """Richer multi-lane Beijing avenue traffic, SE service-lane parked fleet & winter pedestrians (`改善车流稀疏`)."""
    m = traffic_palette(ir, prefix="TYG_T_")
    bus_white = ir.mat("TYG_T_BusWhite", "#ecebe5", kind="paint", rough=0.25, metal=0.12)
    bus_blue = ir.mat("TYG_T_BusBlue", "#255799", kind="paint", rough=0.27, metal=0.20)

    ne_yaw = pi * 0.5
    sw_yaw = -pi * 0.5
    se_yaw = 0.0
    nw_yaw = pi

    # 1. NE-Bound Main Lanes (`改善车流稀疏` — realistic multi-lane spacing down the avenue toward the intersection!)
    car(root.child((2.35, 15.8, 0.0), ne_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((-1.25, 36.5, 0.0), ne_yaw), m, m["pearl"], tall=False)
    car(root.child((5.75, 48.0, 0.0), ne_yaw), m, m["silver_warm"], tall=True)
    car(root.child((-1.15, 66.0, 0.0), ne_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((2.40, 81.0, 0.0), ne_yaw), m, m["pearl"], tall=False)
    car(root.child((-1.20, 91.5, 0.0), ne_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])
    _detailed_transit_bus(root.child((5.65, 88.5, 0.0), 0.0), m, bus_white, bus_blue)
    # Vehicles continuing across & beyond the intersection (`ly = 118..185`)
    car(root.child((2.35, 124.0, 0.0), ne_yaw), m, m["bone"], tall=False)
    car(root.child((-1.20, 156.0, 0.0), ne_yaw), m, m["slate"], tall=True)
    car(root.child((5.70, 178.0, 0.0), ne_yaw), m, m["pearl"], tall=False)

    # 2. SW-Bound Oncoming Main Lanes (`lx in [-13.0, -4.5]`) & Taiyanggong South St Crossroad Traffic!
    car(root.child((-5.15, 28.0, 0.0), sw_yaw), m, m["pearl"], tall=False)
    car(root.child((-8.55, 52.0, 0.0), sw_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((-11.85, 76.0, 0.0), sw_yaw), m, m["silver_warm"], tall=False)
    car(root.child((-5.20, 147.0, 0.0), sw_yaw), m, m["slate"], tall=True)
    car(root.child((-8.50, 162.0, 0.0), sw_yaw), m, m["bone"], tall=False)
    # Crossroad traffic on Taiyanggong South St (`ly in [112, 128]`)
    car(root.child((34.0, 114.5, 0.0), se_yaw), m, m["pearl"], tall=False)
    car(root.child((-32.0, 126.5, 0.0), nw_yaw), m, m["charcoal_car"], tall=True)

    # 3. SE Service-Lane (`辅路`) Parked Fleet (`lx = 15.85`) + Active Moving Car & Delivery Riders!
    parked_se = (
        (-12.0, "slate", False),
        (-5.8, "charcoal_car", True),
        (1.6, "pearl", False),
        (8.2, "silver_warm", True),
        (14.6, "silver_warm", False),
        (24.8, "slate", True),
        (31.2, "bone", True),
        (37.6, "pearl", False),
        (44.2, "charcoal_car", False),
        (51.0, "pearl", True),
    )
    for py_p, col_k, is_suv in parked_se:
        car(root.child((15.85, py_p, 0.0), ne_yaw), m, m[col_k], tall=is_suv)
    car(root.child((11.55, 42.0, 0.0), ne_yaw), m, m["bone"], tall=False)
    cycle(root.child((12.4, 25.5, 0.0), ne_yaw), m, m["sun"], electric=True, rider=m["sun"], summer=False)
    cycle(root.child((18.9, 34.0, 0.15), 0.25), m, m["pearl"], electric=True, rider=None)

    # NW service-lane parked & moving cars
    for py_nw, col_nw in ((6.0, "pearl"), (16.0, "charcoal_car"), (26.0, "silver_warm"), (38.0, "pearl"), (52.0, "slate")):
        car(root.child((-20.4, py_nw, 0.0), sw_yaw), m, m[col_nw], tall=False)

    # 4. Grounded Winter Pedestrians
    pedestrian(root.child((22.8, 16.5, MALL_TERRACE_Z), ne_yaw), m, m["ink"], m["denim"], index=0, winter=True)
    pedestrian(root.child((23.4, 21.2, MALL_TERRACE_Z), sw_yaw), m, m["clay"], m["ink"], index=1, winter=True)
    pedestrian(root.child((18.6, 11.0, 0.15), ne_yaw), m, m["sage"], m["denim"], index=2, winter=True)
    pedestrian(root.child((18.8, -0.2, 0.15), sw_yaw), m, m["sand"], m["ink"], index=4, winter=True)
    pedestrian(root.child((-23.8, 24.0, 0.15), sw_yaw), m, m["ink"], m["ink"], index=3, winter=True)
