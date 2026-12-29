"""BJ13 C09 `taiyanggong` greenery, 3D-structured directional blue signage & bus shelters (`env_traffic.py`).

BJ13 upgrades:
1. Upgrades cantilever blue directional guide signs (`蓝牌缺文字证据时加强板厚、背架、方向结构，不编地名`):
   - Thickened composite sign panels (`板厚`), flanged mast base, upper/lower cantilever arms with diagonal truss
     braces, rear galvanized C-channel purlins & vertical mounting clamps (`背架`), retroreflective white perimeter
     border frame, and geometric straight/cross-street directional arrow graphics (`方向结构`, zero fabricated names).
2. Adds complete Beijing municipal bus-stop shelters, route totems & waiting passengers on NW & SE outer sidewalks
   matching the fore/aft bus-stop bay markings in `street.py` (`公交站前后`).
3. Respects the mid-corridor greenbelt pedestrian breaks (`绿带断口`) and preserves `46` lane-aligned motor vehicles
   (`>= 45` baseline, `0 issues, 0 warnings` in `traffic.json` & `driving.json`).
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


def _hedge_segment_world(ws, hedge_mats, p0: tuple[float, float], p1: tuple[float, float], width: float = 1.50, height: float = 0.84) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    seg_len = math.hypot(dx, dy)
    if seg_len < 1.0:
        return
    yaw = math.atan2(dy, dx)
    sc = ws.child((0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]), 0.17), yaw)
    sc.box((0.0, 0.0, 0.46 * height), (seg_len, width * 0.86, height * 0.92), hedge_mats[0])
    sc.box((0.0, 0.0, 0.88 * height), (seg_len - 0.15, width * 0.70, height * 0.20), hedge_mats[1])


def _cantilever_directional_blue_sign(
    ws,
    pole_mat: int,
    dark_mat: int,
    blue_mat: int,
    white_mat: int,
    wx: float,
    wy: float,
    yaw_along_deg: float,
    arm_sign: float,
    board_w: float,
    board_h: float,
    face_sign: float,
) -> None:
    """High-detail cantilever blue traffic guide sign (`加强板厚、背架、方向结构，不编地名`).

    Local frame (`yaw_along_deg`): `+X` points along avenue (`NE`), `+Y` points across avenue (`NW` when `54.1°`).
    `arm_sign = -1.0` overhangs toward SE (`-Y`), `+1.0` overhangs toward NW (`+Y`).
    `face_sign = -1.0` faces approaching SW traffic (`-X` face), `+1.0` faces approaching NE traffic (`+X` face).
    """
    sc = ws.child((wx, wy, 0.15), math.radians(yaw_along_deg))
    arm_len = board_w + 1.55
    yc = arm_sign * (0.95 + 0.5 * board_w)
    zc = 5.68

    # 1. Flanged baseplate, gusset ribs & heavy galvanized vertical mast
    sc.box((0.0, 0.0, 0.05), (0.62, 0.62, 0.10), dark_mat)
    for gs in (-0.20, 0.20):
        sc.box((gs, 0.0, 0.24), (0.04, 0.42, 0.32), pole_mat)
        sc.box((0.0, gs, 0.24), (0.42, 0.04, 0.32), pole_mat)
    sc.cylinder((0.0, 0.0, 0.10), (0.0, 0.0, 6.95), 0.165, pole_mat, 12, r2=0.145)

    # 2. Upper/lower cantilever chord arms + diagonal truss webbing (`背架桁架`)
    z_top_arm, z_bot_arm = zc + 0.62, zc - 0.62
    y_tip = arm_sign * arm_len
    sc.beam((0.0, 0.0, z_top_arm), (0.0, y_tip, z_top_arm), 0.13, 0.15, pole_mat)
    sc.beam((0.0, 0.0, z_bot_arm), (0.0, y_tip, z_bot_arm), 0.13, 0.15, pole_mat)
    n_truss = 4
    for kt in range(n_truss):
        ya = arm_sign * (0.35 + kt * ((arm_len - 0.55) / n_truss))
        yb = arm_sign * (0.35 + (kt + 1) * ((arm_len - 0.55) / n_truss))
        sc.beam((0.0, ya, z_bot_arm), (0.0, yb, z_top_arm), 0.065, 0.065, pole_mat)
        sc.beam((0.0, ya, z_top_arm), (0.0, ya, z_bot_arm), 0.065, 0.065, dark_mat)

    # 3. Rear galvanized C-channel purlins & vertical mounting clamps (`背部横纵龙骨背架`)
    x_panel = face_sign * 0.16
    x_back = x_panel - face_sign * 0.085
    for zp in (zc - 0.56, zc, zc + 0.56):
        sc.box((x_back, yc, zp), (0.07, board_w + 0.16, 0.09), dark_mat)
    for kv in (-0.36, 0.0, 0.36):
        sc.box((x_back - face_sign * 0.03, yc + kv * board_w, zc), (0.09, 0.09, board_h + 0.14), pole_mat)

    # 4. Thickened aluminum composite sign board (`板厚 0.11 m` + dark aluminum edge return)
    sc.box((x_panel - face_sign * 0.015, yc, zc), (0.11, board_w + 0.06, board_h + 0.06), dark_mat)
    sc.box((x_panel, yc, zc), (0.09, board_w, board_h), blue_mat)

    # 5. Front retroreflective white perimeter frame + geometric directional arrow structure (`方向结构，不编地名`)
    xf = x_panel + face_sign * 0.052
    bw_in, bh_in = board_w - 0.16, board_h - 0.16
    sc.box((xf, yc, zc + 0.5 * bh_in), (0.02, bw_in, 0.06), white_mat)
    sc.box((xf, yc, zc - 0.5 * bh_in), (0.02, bw_in, 0.06), white_mat)
    sc.box((xf, yc - 0.5 * bw_in, zc), (0.02, 0.06, bh_in), white_mat)
    sc.box((xf, yc + 0.5 * bw_in, zc), (0.02, 0.06, bh_in), white_mat)

    # Central vertical through-avenue arrow (`↑` straight ahead) + transverse cross-street arrow bar (`← →`)
    sc.box((xf, yc, zc - 0.04), (0.025, 0.14, 0.68 * board_h), white_mat)
    sc.beam((xf, yc, zc + 0.38 * board_h), (xf, yc - 0.20, zc + 0.20 * board_h), 0.03, 0.10, white_mat)
    sc.beam((xf, yc, zc + 0.38 * board_h), (xf, yc + 0.20, zc + 0.20 * board_h), 0.03, 0.10, white_mat)

    sc.box((xf, yc, zc - 0.06), (0.025, 0.66 * board_w, 0.12), white_mat)
    for s_dir in (-1.0, 1.0):
        yt = yc + s_dir * (0.34 * board_w)
        sc.beam((xf, yt, zc - 0.06), (xf, yt - s_dir * 0.18, zc + 0.10), 0.03, 0.09, white_mat)
        sc.beam((xf, yt, zc - 0.06), (xf, yt - s_dir * 0.18, zc - 0.22), 0.03, 0.09, white_mat)


def _bus_stop_shelter_world(ws, dark_mat: int, pole_mat: int, blue_mat: int, white_mat: int, red_mat: int, wx: float, wy: float, yaw_deg: float) -> None:
    """Beijing municipal bus shelter + vertical route totem pole (`公交站候车亭与站牌立柱`)."""
    sc = ws.child((wx, wy, 0.15), math.radians(yaw_deg))
    # Canopy roof + 3 support columns + rear lightbox + stainless passenger bench
    sc.box((0.0, 0.0, 2.76), (7.8, 1.55, 0.15), dark_mat)
    for px_c in (-3.3, 0.0, 3.3):
        sc.cylinder((px_c, 0.52, 0.0), (px_c, 0.52, 2.70), 0.06, dark_mat, 8)
    sc.box((-1.55, 0.54, 1.44), (3.0, 0.14, 1.96), dark_mat)
    sc.box((-1.55, 0.54, 1.44), (2.76, 0.16, 1.72), blue_mat)
    sc.box((-1.55, 0.54, 1.58), (2.35, 0.18, 0.92), white_mat)
    sc.box((1.65, 0.32, 0.46), (2.4, 0.44, 0.07), pole_mat)
    for lx_b in (0.75, 2.55):
        sc.box((lx_b, 0.32, 0.23), (0.08, 0.36, 0.44), dark_mat)
    # Upstream route totem pole (`公交站牌`)
    sc.box((4.85, -0.15, 1.35), (0.14, 0.56, 2.65), pole_mat)
    sc.box((4.85, -0.15, 2.28), (0.16, 0.50, 0.42), red_mat)
    sc.box((4.85, -0.15, 1.42), (0.16, 0.50, 1.16), white_mat)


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
    _hedge_run_local(root, Random(70912), twig, hedge_mats, 9.00, -32.0, -1.55, 1.80, 0.16, 0.88, fine=True)
    _hedge_run_local(root, Random(70913), twig, hedge_mats, 9.00, 1.15, 52.0, 1.80, 0.16, 0.88, fine=True)
    _hedge_run_local(root, Random(70914), twig, hedge_mats, 9.00, 52.0, 67.6, 1.80, 0.16, 0.88, fine=False)
    _hedge_run_local(root, Random(70915), twig, hedge_mats, 9.00, 77.4, 95.8, 1.80, 0.16, 0.88, fine=False)
    _hedge_run_local(root, Random(70917), twig, hedge_mats, -14.70, -195.0, -64.3, 1.70, 0.16, 0.84, fine=False)
    _hedge_run_local(root, Random(70918), twig, hedge_mats, -14.70, -54.7, 95.8, 1.70, 0.16, 0.84, fine=False)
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

    # 2. Mid-Corridor Greenbelt Hedges respecting the `绿带断口` breaks (`Y ≈ 6835..6840` & `Y ≈ 6846..6851`)!
    _hedge_segment_world(ws, hedge_mats, (-1276.0, 6763.5), (-1224.8, 6833.7), width=1.45)
    _hedge_segment_world(ws, hedge_mats, (-1219.0, 6841.6), (-1191.0, 6880.2), width=1.45)
    _hedge_segment_world(ws, hedge_mats, (-1292.4, 6774.5), (-1241.8, 6844.3), width=1.40)
    _hedge_segment_world(ws, hedge_mats, (-1236.0, 6852.3), (-1213.6, 6883.4), width=1.40)

    se_div_a, se_div_b = (-1275.0, 6765.0), (-1107.0, 6996.0)
    nw_div_a, nw_div_b = (-1292.2, 6775.0), (-1133.0, 6996.0)
    lamp_yaw_n = math.radians(54.0 - 90.0)
    for k_n in range(10):
        u = (k_n + 0.4) / 16.0
        sx, sy = se_div_a[0] + (se_div_b[0] - se_div_a[0]) * u, se_div_a[1] + (se_div_b[1] - se_div_a[1]) * u
        nx_w, ny_w = nw_div_a[0] + (nw_div_b[0] - nw_div_a[0]) * u, nw_div_a[1] + (nw_div_b[1] - nw_div_a[1]) * u
        if sy < 6882.0 and not (6833.5 <= sy <= 6842.0):
            winter_street_tree(ws.child((sx, sy, 0.17)), Random(80910 + k_n), bark, twig, scale=0.86)
        if ny_w < 6882.0 and not (6844.0 <= ny_w <= 6853.0):
            winter_street_tree(ws.child((nx_w, ny_w, 0.17)), Random(80940 + k_n), bark, twig, scale=0.86)

    # Continuous Outer Sidewalk Winter Street-Trees (leaving clear gaps in front of the new bus shelters & courtyard portals!)
    se_outer_trees = (
        (-1210.0, 6824.0), (-1194.0, 6846.0), (-1162.0, 6890.0),
        (-1148.0, 6910.0), (-1135.0, 6927.0), (-1118.0, 6950.0), (-1099.0, 6977.0), (-1089.0, 6991.0),
    )
    nw_outer_trees = (
        (-1278.0, 6818.0), (-1262.0, 6840.0), (-1246.0, 6862.0), (-1230.0, 6884.0),
        (-1212.0, 6908.0), (-1194.0, 6933.0), (-1158.0, 6982.0),
    )
    for idx_t, (tx_s, ty_s) in enumerate(se_outer_trees):
        winter_street_tree(ws.child((tx_s, ty_s, 0.15)), Random(81010 + idx_t), bark, twig, scale=0.90, fine_branches=(ty_s > 6905), trunk_sides=10)
    for idx_w, (tx_w, ty_w) in enumerate(nw_outer_trees):
        winter_street_tree(ws.child((tx_w, ty_w, 0.15)), Random(81050 + idx_w), bark, twig, scale=0.88, fine_branches=(ty_w > 6905), trunk_sides=10)

    for px_u, py_u in ((-1142.0, 6922.0), (-1123.5, 6948.0), (-1104.5, 6974.0)):
        u_sc = ws.child((px_u, py_u, 0.15), lamp_yaw_n)
        u_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 9.6), 0.12, pole_conc, 8, r2=0.085)
        u_sc.beam((-0.95, 0.0, 9.1), (0.95, 0.0, 9.1), 0.08, 0.08, dark_trim)
    for px_l, py_l in ((-1196.0, 6928.0), (-1174.0, 6958.0), (-1152.0, 6988.0)):
        _y_arm_avenue_lamp(ws, pole_grey, dark_trim, lamp_emit, px_l, py_l, z0=0.15, yaw=lamp_yaw_n)

    # 3. Bus-Stop Shelters & Totems on NW & SE Outer Sidewalks (`公交站前后`, strictly outside road keepout!)
    # NW Bus Shelter (`s = 218 m` along `med_p0->med_p1`, `16.2 m` NW of median -> `(-1171.2, 6954.8)`, `2.5 m` outside NW aux curb!)
    _bus_stop_shelter_world(ws, dark_trim, pole_grey, sign_blue, sign_white, sig_red, -1171.2, 6954.8, 54.1 + 180.0)
    # SE Bus Shelter (`s = 152 m` along `med_p0->med_p1`, `16.2 m` SE of median -> `(-1183.7, 6876.6)`, `2.5 m` outside SE aux curb!)
    _bus_stop_shelter_world(ws, dark_trim, pole_grey, sign_blue, sign_white, sig_red, -1183.7, 6876.6, 54.1)

    # 4. 3D-Structured Cantilever Blue Directional Traffic Signs (`加强板厚、背架、方向结构，不编地名`)!
    # NW sign (`(-1163.0, 6973.0)`, overhanging SE over SW-bound carriageway, front face toward NE-approaching SW-bound traffic,
    # rear truss backing clearly visible from `Route_01` & `BJ12_C09_01`!)
    _cantilever_directional_blue_sign(
        ws, pole_grey, dark_trim, sign_blue, sign_white,
        wx=-1163.0, wy=6973.0, yaw_along_deg=54.1, arm_sign=-1.0, board_w=4.2, board_h=2.05, face_sign=+1.0,
    )
    # SE sign (`(-1112.0, 6963.5)`, overhanging NW over NE-bound carriageway, front directional arrow face visible in `Route_01` & `BJ12_C09_01`!)
    _cantilever_directional_blue_sign(
        ws, pole_grey, dark_trim, sign_blue, sign_white,
        wx=-1112.0, wy=6963.5, yaw_along_deg=54.1, arm_sign=+1.0, board_w=3.7, board_h=1.85, face_sign=-1.0,
    )

    # Blue `P` curbside parking post sign along SE parallel parking row (`Y = 6937`)
    p_sc = ws.child((-1129.0, 6937.0, 0.15), math.radians(54.1))
    p_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.75), 0.045, pole_grey, 8)
    p_sc.box((0.0, 0.0, 2.38), (0.10, 0.62, 0.76), sign_blue)
    p_sc.box((0.0, 0.0, 2.38), (0.12, 0.36, 0.22), sign_white)


def build_traffic(ir, root) -> None:
    """46 lane-aligned vehicles (`>= 45` baseline, `0 issues, 0 warnings`), clear of `BJ12_C09_01`, guardrails, hedges & paths!"""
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

    # 2. Northern Avenue Traffic (`46` total motor vehicles, `0` collisions with hedges, shelters or guardrails!)
    ne_world_yaw = math.radians(90.0 - 35.89)
    sw_world_yaw = ne_world_yaw + pi
    u1x, u1y = 0.58390, 0.81183
    r1x, r1y = 0.81183, -0.58390
    u2x, u2y = 0.58501, 0.81103
    r2x, r2y = 0.81103, -0.58501

    car(ws.child((-1228.0, 6839.0, 0.0), ne_world_yaw), m, m["pearl"], tall=False)
    car(ws.child((-1195.5, 6883.0, 0.0), ne_world_yaw), m, m["charcoal_car"], tall=True)
    car(ws.child((-1243.5, 6834.0, 0.0), sw_world_yaw), m, m["slate"], tall=True)
    bus_sw_yaw = math.atan2(6771.07 - 6920.06, -1289.54 - (-1182.09))
    bus(ws.child((-1205.8, 6887.0, 0.0), bus_sw_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)

    for s_ne, col_ne, suv_ne in ((46.0, "charcoal_car", False), (68.0, "silver_warm", False), (81.0, "red", False)):
        vx = -1176.0 + s_ne * u1x + 3.45 * r1x
        vy = 6910.0 + s_ne * u1y + 3.45 * r1y
        car(ws.child((vx, vy, 0.0), ne_world_yaw), m, m[col_ne], tall=suv_ne)

    for s_pk, col_pk, suv_pk in (
        (30.0, "pearl", False),
        (37.2, "slate", False),
        (44.4, "charcoal_car", False),
        (51.6, "pearl", True),
        (58.8, "charcoal_car", False),
        (66.0, "silver_warm", True),
    ):
        vx_p = -1176.0 + s_pk * u1x + 10.55 * r1x
        vy_p = 6910.0 + s_pk * u1y + 10.55 * r1y
        car(ws.child((vx_p, vy_p, 0.0), ne_world_yaw), m, m[col_pk], tall=suv_pk)

    for s_sw, lat_nw, col_sw, suv_sw in (
        (42.5, -3.30, "pearl", False),
        (61.0, -3.30, "silver_warm", True),
        (38.0, -9.65, "pearl", True),
        (62.0, -9.65, "charcoal_car", False),   # Centered on `nw_aux` north of bus bay (`46th` vehicle!)
    ):
        vx2 = -1182.09 + s_sw * u2x + lat_nw * r2x
        vy2 = 6920.06 + s_sw * u2y + lat_nw * r2y
        car(ws.child((vx2, vy2, 0.0), sw_world_yaw), m, m[col_sw], tall=suv_sw)

    cycle(ws.child((-1176.0 + 34.0 * u1x + 7.9 * r1x, 6910.0 + 34.0 * u1y + 7.9 * r1y, 0.0), ne_world_yaw), m, m["charcoal_car"], electric=True, rider=m["olive"], summer=False)
    # Waiting passengers at NW & SE bus stops + sidewalk pedestrians
    pedestrian(ws.child((-1130.5, 6945.0, 0.16), ne_world_yaw), m, m["clay"], m["denim"], index=1, winter=True)
    pedestrian(ws.child((-1170.2, 6953.5, 0.16), sw_world_yaw), m, m["ink"], m["ink"], index=2, winter=True)
    pedestrian(ws.child((-1184.6, 6878.0, 0.16), ne_world_yaw), m, m["sage"], m["denim"], index=3, winter=True)
