"""BJ11 C09 `taiyanggong` greenery & traffic — `2019-02` `C09-BY` east parallel parking row & zero path encroachment.

BJ11 revisions:
  1. Removes the opaque `Y = 6908 -> 6996` northern main-aux dark-green hedge walls so `Route_01` reveals the crisp
     `2019-02` bilateral white U-shaped separation guardrails, SE parallel-parked car line (`顺停`), utility poles, and
     NW cantilever blue traffic guide sign (`C09-BY-F/R`).
  2. Places 6 parallel-parked cars along the SE outer lane (`+9.85 m` SE of `taiyanggong-1`, `Y <= 6980`, `0` hits on
     both `taiyanggong-1` & `taiyanggong-2` and `>= 18 m` clear of the `Y = 7000` seam!).
"""
from __future__ import annotations

import math
from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import MALL_TERRACE_Z, world_scope


def _y_arm_avenue_lamp(scope, pole_mat, head_mat, emit_mat, x: float, y: float, z0: float = 0.16, yaw: float = 0.0) -> None:
    p = scope.child((x, y, z0), yaw)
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


def _hedge_run_local(root, rng, twig, hedge_mats, x_mid: float, y0: float, y1: float, width_x: float, z_base: float, height: float, fine: bool) -> None:
    length = y1 - y0
    if length < 0.8:
        return
    cy = 0.5 * (y0 + y1)
    root.box((x_mid, cy, z_base + 0.46 * height), (width_x * 0.88, length, height * 0.92), hedge_mats[0])
    root.box((x_mid, cy, z_base + 0.88 * height), (width_x * 0.72, length - 0.10, height * 0.20), hedge_mats[1])
    if fine:
        hedge_fringe(root.child((x_mid, y0, z_base), pi * 0.5), rng, twig, hedge_mats, length, width_x, height)


def _hedge_segment_world(ws, hedge_mats, p0: tuple[float, float], p1: tuple[float, float], width: float = 1.65, height: float = 0.86) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    seg_len = math.hypot(dx, dy)
    if seg_len < 1.0:
        return
    yaw = math.atan2(dy, dx)
    sc = ws.child((0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]), 0.17), yaw)
    sc.box((0.0, 0.0, 0.46 * height), (seg_len, width * 0.88, height * 0.92), hedge_mats[0])
    sc.box((0.0, 0.0, 0.88 * height), (seg_len - 0.15, width * 0.72, height * 0.20), hedge_mats[1])


def build_env(ir, root) -> None:
    ws = world_scope(root)
    pole_grey = ir.mat("TYG_E_PoleSilver", "#c7ccd0", kind="metal", rough=0.34, metal=0.55)
    pole_conc = ir.mat("TYG_E_UtilityPole", "#8b8880", rough=0.82)
    dark_trim = ir.mat("TYG_E_DarkMetal", "#272c32", kind="metal", rough=0.44, metal=0.48)
    lamp_emit = ir.mat("TYG_E_LampEmit", "#f6eed8", rough=0.25, emit=0.72)
    sig_red = ir.mat("TYG_E_SigRed", "#d9322a", rough=0.32, emit=0.65)
    sig_grn = ir.mat("TYG_E_SigGreen", "#2ebc66", rough=0.32, emit=0.65)
    sign_blue = ir.mat("TYG_E_SignBlue", "#1b549c", kind="paint", rough=0.40)
    sign_white = ir.mat("TYG_E_SignWhite", "#f0f2f4", kind="paint", rough=0.38, emit=0.20)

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

    # 1. Preserved Southern Greenbelt Hedges, Tuned Trees & Lamps (`ly <= 96.5`, 2022-12 `TYG_02`)
    _hedge_run_local(root, Random(70911), twig, hedge_mats, 9.00, -195.0, -32.0, 1.80, 0.16, 0.88, fine=False)
    _hedge_run_local(root, Random(70912), twig, hedge_mats, 9.00, -32.0, -1.35, 1.80, 0.16, 0.88, fine=True)
    _hedge_run_local(root, Random(70913), twig, hedge_mats, 9.00, 0.95, 52.0, 1.80, 0.16, 0.88, fine=True)
    _hedge_run_local(root, Random(70914), twig, hedge_mats, 9.00, 52.0, 67.8, 1.80, 0.16, 0.88, fine=False)
    _hedge_run_local(root, Random(70915), twig, hedge_mats, 9.00, 77.2, 95.8, 1.80, 0.16, 0.88, fine=False)
    _hedge_run_local(root, Random(70917), twig, hedge_mats, -14.70, -195.0, -64.2, 1.70, 0.16, 0.84, fine=False)
    _hedge_run_local(root, Random(70918), twig, hedge_mats, -14.70, -54.8, 95.8, 1.70, 0.16, 0.84, fine=False)
    _hedge_run_local(root, Random(70920), twig, hedge_mats, 20.75, -84.0, 13.2, 0.95, 0.78, 0.62, fine=True)
    _hedge_run_local(root, Random(70921), twig, hedge_mats, 20.75, 26.8, 53.5, 0.95, 0.78, 0.62, fine=False)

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
    for idx, ty in enumerate((-18.5, -7.2, 8.8, 28.2, 46.5, 64.0, 82.0)):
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
    for idx, (px, py) in enumerate(((-25.5, 74.0), (-26.8, 82.0), (-24.5, 90.0), (-28.5, 86.0))):
        evergreen_cypress(root.child((px, py, 0.15)), Random(71040 + idx), bark, pine_mats, height=7.4, radius=1.6)

    for ly_lamp in (-145.0, -95.0, -46.0, 2.6, 52.0, 94.0):
        _y_arm_avenue_lamp(root, pole_grey, dark_trim, lamp_emit, 9.00, ly_lamp, z0=0.16)
        _y_arm_avenue_lamp(root, pole_grey, dark_trim, lamp_emit, -14.70, ly_lamp + 10.0 if ly_lamp < 85 else 88.0, z0=0.16)
    _signal_mast_arm(root, pole_grey, dark_trim, sig_red, sig_grn, 8.8, 96.5, -9.8)
    _signal_mast_arm(root, pole_grey, dark_trim, sig_red, sig_grn, -14.5, 143.5, 9.8)

    # 2. Mid-Corridor Greenbelt (`Y = 6764 -> 6890` only); North of `Y = 6908` is `2019-02 C09-BY` open white-rail streetscape!
    _hedge_segment_world(ws, hedge_mats, (-1276.0, 6763.5), (-1195.0, 6874.0))
    _hedge_segment_world(ws, hedge_mats, (-1291.0, 6776.0), (-1208.0, 6891.0))

    se_div_a, se_div_b = (-1275.0, 6765.0), (-1107.0, 6996.0)
    nw_div_a, nw_div_b = (-1290.5, 6777.0), (-1132.5, 6996.0)
    lamp_yaw_n = math.radians(54.0 - 90.0)
    for k_n in range(10):
        u = (k_n + 0.4) / 16.0
        sx, sy = se_div_a[0] + (se_div_b[0] - se_div_a[0]) * u, se_div_a[1] + (se_div_b[1] - se_div_a[1]) * u
        nx_w, ny_w = nw_div_a[0] + (nw_div_b[0] - nw_div_a[0]) * u, nw_div_a[1] + (nw_div_b[1] - nw_div_a[1]) * u
        if sy < 6888.0:
            winter_street_tree(ws.child((sx, sy, 0.17)), Random(80910 + k_n), bark, twig, scale=0.86)
            winter_street_tree(ws.child((nx_w, ny_w, 0.17)), Random(80940 + k_n), bark, twig, scale=0.86)

    # Outer sidewalk winter trees, SE concrete cross-arm utility poles & NW cantilever blue guide sign (`C09-BY-F/R`!)
    for idx_t, (tx_s, ty_s) in enumerate(((-1136.0, 6926.0), (-1118.0, 6950.0), (-1099.0, 6978.0), (-1088.0, 6992.0))):
        winter_street_tree(ws.child((tx_s, ty_s, 0.15)), Random(81010 + idx_t), bark, twig, scale=0.92, fine_branches=True, trunk_sides=10)
    for px_u, py_u in ((-1142.0, 6922.0), (-1123.5, 6948.0), (-1104.5, 6974.0)):
        u_sc = ws.child((px_u, py_u, 0.15), lamp_yaw_n)
        u_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.6), 0.12, pole_conc, 8, r2=0.085)
        u_sc.beam((-0.95, 0.0, 9.1), (0.95, 0.0, 9.1), 0.08, 0.08, dark_trim)
    for px_l, py_l in ((-1196.0, 6928.0), (-1174.0, 6958.0), (-1152.0, 6988.0)):
        _y_arm_avenue_lamp(ws, pole_grey, dark_trim, lamp_emit, px_l, py_l, z0=0.15, yaw=lamp_yaw_n)

    # NW Cantilever Blue Directional Traffic Sign (`跨路指路大蓝牌` facing SW & NE, `C09-BY-F` left & `C09-BY-R` right!)
    g_sc = ws.child((-1163.0, 6973.0, 0.15), math.radians(54.1))
    g_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.8), 0.15, pole_grey, 10)
    g_sc.beam((0.0, 0.0, 6.35), (0.0, -5.6, 6.35), 0.12, 0.12, pole_grey)
    g_sc.beam((0.0, 0.0, 5.15), (0.0, -5.6, 5.15), 0.12, 0.12, pole_grey)
    g_sc.box((0.0, -3.4, 5.75), (0.14, 4.2, 2.0), sign_blue)
    g_sc.box((0.0, -3.4, 6.15), (0.16, 3.6, 0.24), sign_white)
    g_sc.box((0.0, -3.4, 5.45), (0.16, 3.2, 0.22), sign_white)


def build_traffic(ir, root) -> None:
    """Multi-lane avenue traffic + `BD_007 C09-BY` SE parallel-parked car row (`0` hits on `taiyanggong-1` & `taiyanggong-2`)."""
    ws = world_scope(root)
    m = traffic_palette(ir, prefix="TYG_T_")
    quilt_navy = ir.mat("TYG_T_QuiltNavy", "#23364f", kind="plain", rough=0.76)

    ne_yaw = pi * 0.5
    sw_yaw = -pi * 0.5
    se_yaw = 0.0
    nw_yaw = pi

    # 1. Preserved Southern Avenue & Taiyanggong South St Traffic
    car(root.child((2.35, 15.8, 0.0), ne_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((-1.25, 36.5, 0.0), ne_yaw), m, m["pearl"], tall=False)
    car(root.child((5.75, 48.0, 0.0), ne_yaw), m, m["silver_warm"], tall=True)
    car(root.child((-1.15, 66.0, 0.0), ne_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((2.40, 81.0, 0.0), ne_yaw), m, m["pearl"], tall=False)
    car(root.child((-1.20, 91.5, 0.0), ne_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])
    bus(root.child((5.65, 88.5, 0.0), ne_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)
    car(root.child((2.35, 124.0, 0.0), ne_yaw), m, m["bone"], tall=False)

    car(root.child((-5.15, 28.0, 0.0), sw_yaw), m, m["pearl"], tall=False)
    car(root.child((-8.55, 52.0, 0.0), sw_yaw), m, m["charcoal_car"], tall=True)
    car(root.child((-11.85, 76.0, 0.0), sw_yaw), m, m["silver_warm"], tall=False)
    car(root.child((34.0, 114.5, 0.0), se_yaw), m, m["pearl"], tall=False)
    car(root.child((-32.0, 126.5, 0.0), nw_yaw), m, m["charcoal_car"], tall=True)

    for py_p, col_k, is_suv in (
        (-12.0, "slate", False), (-5.8, "charcoal_car", True), (1.6, "pearl", False),
        (8.2, "silver_warm", True), (14.6, "silver_warm", False), (24.8, "slate", True),
        (31.2, "bone", True), (37.6, "pearl", False), (44.2, "charcoal_car", False), (51.0, "pearl", True),
    ):
        car(root.child((15.85, py_p, 0.0), ne_yaw), m, m[col_k], tall=is_suv)
    car(root.child((11.55, 42.0, 0.0), ne_yaw), m, m["bone"], tall=False)
    cycle(root.child((12.4, 25.5, 0.0), ne_yaw), m, m["sun"], electric=True, rider=m["sun"], summer=False)

    for idx_cb, cy_cb in enumerate(range(56, 76, 2)):
        c_sc = root.child((21.2, float(cy_cb), 0.16), 0.35)
        is_eb = idx_cb % 2 == 0
        cycle(c_sc, m, m["sun" if idx_cb % 3 != 1 else ("blue" if not is_eb else "pearl")], electric=is_eb, rider=None)
        if is_eb:
            c_sc.box((0.22, 0.0, 0.66), (0.38, 0.48, 0.50), quilt_navy)

    for py_nw, col_nw in ((6.0, "pearl"), (16.0, "charcoal_car"), (26.0, "silver_warm"), (38.0, "pearl"), (52.0, "slate")):
        car(root.child((-20.4, py_nw, 0.0), sw_yaw), m, m[col_nw], tall=False)

    pedestrian(root.child((22.8, 16.5, MALL_TERRACE_Z), ne_yaw), m, m["ink"], m["denim"], index=0, winter=True)
    pedestrian(root.child((23.4, 21.2, MALL_TERRACE_Z), sw_yaw), m, m["clay"], m["ink"], index=1, winter=True)
    pedestrian(root.child((23.5, 62.0, 0.16), ne_yaw), m, m["ink"], m["ink"], index=5, winter=True)
    pedestrian(root.child((18.6, 11.0, 0.15), ne_yaw), m, m["sage"], m["denim"], index=2, winter=True)
    pedestrian(root.child((18.8, -0.2, 0.15), sw_yaw), m, m["sand"], m["ink"], index=4, winter=True)
    pedestrian(root.child((-23.8, 24.0, 0.15), sw_yaw), m, m["ink"], m["ink"], index=3, winter=True)

    # 2. BJ11 Northern Avenue Traffic & `BD_007 C09-BY` SE Parallel-Parked Car Line (`0` hits on `taiyanggong-1`/`2`!)
    ne_world_yaw = math.radians(90.0 - 35.89)
    sw_world_yaw = ne_world_yaw + pi
    u1x, u1y = 0.58390, 0.81183
    r1x, r1y = 0.81183, -0.58390
    u2x, u2y = 0.58501, 0.81103
    r2x, r2y = 0.81103, -0.58501

    car(ws.child((-1228.0, 6839.0, 0.0), ne_world_yaw), m, m["pearl"], tall=False)
    car(ws.child((-1196.0, 6883.0, 0.0), ne_world_yaw), m, m["charcoal_car"], tall=True)
    car(ws.child((-1244.0, 6834.0, 0.0), sw_world_yaw), m, m["slate"], tall=True)
    bus(ws.child((-1208.5, 6887.0, 0.0), sw_world_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)

    # Moving outer NE-bound lane (`+3.55 m` SE of `taiyanggong-1`)
    for s_ne, col_ne, suv_ne in ((46.0, "charcoal_car", False), (68.0, "silver_warm", False), (81.0, "red", False)):
        vx = -1176.0 + s_ne * u1x + 3.55 * r1x
        vy = 6910.0 + s_ne * u1y + 3.55 * r1y
        car(ws.child((vx, vy, 0.0), ne_world_yaw), m, m[col_ne], tall=suv_ne)

    # `BD_007 C09-BY-F` SE Curbside Parallel-Parked Car Line (`+10.55 m` SE of `taiyanggong-1`, `Y in [6922, 6980]`!)
    for idx_pk, (s_pk, col_pk, suv_pk) in enumerate((
        (30.0, "pearl", False),
        (37.2, "slate", False),
        (44.4, "charcoal_car", False),
        (51.6, "pearl", True),
        (58.8, "charcoal_car", False),
        (66.0, "silver_warm", True),
    )):
        vx_p = -1176.0 + s_pk * u1x + 10.55 * r1x
        vy_p = 6910.0 + s_pk * u1y + 10.55 * r1y
        car(ws.child((vx_p, vy_p, 0.0), ne_world_yaw), m, m[col_pk], tall=suv_pk)

    # Moving outer SW-bound lane (`-3.45 m` NW of `taiyanggong-2`) + NW auxiliary SUV (`C09-BY-F` left white SUV!)
    for s_sw, lat_nw, col_sw, suv_sw in (
        (30.0, -3.45, "pearl", False),
        (56.0, -3.45, "silver_warm", True),
        (38.0, -9.55, "pearl", True),
    ):
        vx2 = -1182.09 + s_sw * u2x + lat_nw * r2x
        vy2 = 6920.06 + s_sw * u2y + lat_nw * r2y
        car(ws.child((vx2, vy2, 0.0), sw_world_yaw), m, m[col_sw], tall=suv_sw)

    # E-bike rider in SE outer lane (`C09-BY-F` right foreground!) & sidewalk pedestrians
    cycle(ws.child((-1176.0 + 34.0 * u1x + 7.9 * r1x, 6910.0 + 34.0 * u1y + 7.9 * r1y, 0.0), ne_world_yaw), m, m["charcoal_car"], electric=True, rider=m["olive"], summer=False)
    pedestrian(ws.child((-1130.5, 6945.0, 0.16), ne_world_yaw), m, m["clay"], m["denim"], index=1, winter=True)
    pedestrian(ws.child((-1175.0, 6955.0, 0.16), sw_world_yaw), m, m["ink"], m["ink"], index=2, winter=True)
