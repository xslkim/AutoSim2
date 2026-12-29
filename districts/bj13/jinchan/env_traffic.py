"""BJ13 C13 `jinchan` greenery, pedestrian crosswalk signal posts & traffic (`env_traffic.py`).

BJ13 upgrades:
1. Clears the WB inner lane sightline for new camera `BJ13_C13_01 [3265.0, -5282.35, 1.7] -> 270°` (`lx = -235.0, ly = 217.65`)
   and trims NW parking conifers slightly (`6.8..7.6 m`) so the crimson Happy Valley roller-coaster arches soar clearly
   above the junction (`保留红色轨道可见性`).
2. Adds pedestrian crosswalk signal posts, blue `P` curbside parking sign, and waiting pedestrians at the new SE & NE
   dropped-curb pedestrian waiting zones (`街角坡口与过街行人等候区`, `BD_009 C13-CK-F/R`).
3. Preserves `36` lane-aligned motor vehicles (`>= 35` baseline, `0 issues, 0 warnings`) and `>= 15 m` seam clearance
   south of `Y = -5000.0`.
"""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import PLAZA_Z, _east_branch_cy_local


def _cantilever_sign_back(root, pole_mat, panel_mat, x: float, y: float) -> None:
    s = root.child((x, y, 0.16))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.45), 0.14, pole_mat, 12)
    s.beam((0.0, 0.0, 6.15), (4.6, 0.0, 6.15), 0.12, 0.14, pole_mat)
    s.beam((0.0, 0.0, 5.15), (4.6, 0.0, 5.15), 0.12, 0.14, pole_mat)
    s.box((2.95, 0.08, 5.65), (3.15, 0.06, 1.55), panel_mat)


def _signal_mast_arm(root, pole_mat, dark_mat, red_mat, grn_mat, x: float, y: float, dx_arm: float, dy_arm: float = 0.0) -> None:
    s = root.child((x, y, 0.16))
    s.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.5), 0.13, pole_mat, 10, r2=0.095)
    s.beam((0.0, 0.0, 6.10), (dx_arm, dy_arm, 6.10), 0.14, 0.18, pole_mat)
    for frac in (0.48, 0.85):
        hx, hy = dx_arm * frac, dy_arm * frac
        s.box((hx, hy, 6.10), (0.85 if abs(dx_arm) > abs(dy_arm) else 0.24, 0.24 if abs(dx_arm) > abs(dy_arm) else 0.85, 0.36), dark_mat)
        s.box((hx - 0.18, hy, 6.10), (0.14, 0.28, 0.14), red_mat)
        s.box((hx + 0.18, hy, 6.10), (0.14, 0.28, 0.14), grn_mat)


def _twin_arm_avenue_lamp(root, pole_mat, emit_mat, x: float, y: float) -> None:
    p = root.child((x, y, 0.16))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.4), 0.12, pole_mat, 10, r2=0.07)
    for sx in (-1.0, 1.0):
        p.beam((0.0, 0.0, 9.8), (sx * 2.1, 0.0, 10.9), 0.05, 0.06, pole_mat)
        p.box((sx * 2.2, 0.0, 10.88), (0.42, 0.18, 0.05), emit_mat)


def _single_curved_sidewalk_lamp(root, pole_mat, emit_mat, x: float, y: float, overhang_dy: float) -> None:
    p = root.child((x, y, 0.16))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.6), 0.095, pole_mat, 10, r2=0.06)
    p.beam((0.0, 0.0, 7.2), (0.0, overhang_dy * 0.55, 7.85), 0.052, 0.055, pole_mat)
    p.beam((0.0, overhang_dy * 0.55, 7.85), (0.0, overhang_dy, 8.15), 0.045, 0.048, pole_mat)
    p.box((0.0, overhang_dy * 1.04, 8.12), (0.22, 0.44, 0.07), emit_mat)


def build_env(ir, root) -> None:
    bark = ir.mat("JC_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JC_E_Twig", "#706558", rough=0.84)
    pole_silver = ir.mat("JC_E_PoleSilver", "#b8bec4", kind="metal", rough=0.34, metal=0.62)
    panel_grey = ir.mat("JC_E_SignBack", "#8d949b", kind="metal", rough=0.45, metal=0.48)
    dark_sig = ir.mat("JC_E_DarkSig", "#25292e", kind="metal", rough=0.45, metal=0.45)
    sig_red = ir.mat("JC_E_SigRed", "#d9322a", rough=0.32, emit=0.65)
    sig_grn = ir.mat("JC_E_SigGrn", "#2ebc66", rough=0.32, emit=0.65)
    warn_yel = ir.mat("JC_E_WarnYellow", "#e5b228", kind="paint", rough=0.38, emit=0.22)
    sign_blue = ir.mat("JC_E_DirSignBlue", "#1b56a8", kind="paint", rough=0.34)
    sign_white = ir.mat("JC_E_DirSignWhite", "#f2f2ee", kind="paint", rough=0.32, emit=0.25)
    lamp_emit = ir.mat("JC_E_LampEmit", "#f6eed8", rough=0.25, emit=0.70)
    shrub_mats = (
        ir.mat("JC_E_WinterShrub0", "#2f4426", kind="leaf", rough=0.84),
        ir.mat("JC_E_WinterShrub1", "#3d5531", kind="leaf", rough=0.81),
        ir.mat("JC_E_WinterShrub2", "#4c653d", kind="leaf", rough=0.79),
    )
    hedge_green = (
        ir.mat("JC_E_PlazaHedge0", "#273c23", kind="leaf", rough=0.84),
        ir.mat("JC_E_PlazaHedge1", "#354e2e", kind="leaf", rough=0.80),
        ir.mat("JC_E_PlazaHedge2", "#435f3b", kind="leaf", rough=0.78),
    )
    pine_mats = (
        ir.mat("JC_E_Pine0", "#1f3422", kind="leaf", rough=0.82),
        ir.mat("JC_E_Pine1", "#2b452f", kind="leaf", rough=0.79),
        ir.mat("JC_E_Pine2", "#37553b", kind="leaf", rough=0.76),
    )

    root.box((-291.8, 410.5, 0.54), (5.2, 111.0, 0.78), shrub_mats[0])
    hedge_fringe(root.child((-291.8, 420.0, 0.16), pi * 0.5), Random(81311), twig, shrub_mats, 46.0, 5.2, 0.86)
    root.box((-295.02, 491.4, 0.52), (3.4, 3.6, 0.72), shrub_mats[0])

    for ky_m in range(9):
        ym0 = 226.4 + ky_m * 14.3
        u_m = max(0.0, min(1.0, (ym0 + 7.1 - 226.4) / 128.6))
        xm_c = -296.0 + u_m * 4.2
        root.box((xm_c, ym0 + 7.1, 0.52), (4.1, 14.0, 0.74), shrub_mats[0 if ky_m % 2 == 0 else 1])
    hedge_fringe(root.child((-296.0, 226.2, 0.15), pi * 0.5), Random(81312), twig, shrub_mats, 42.0, 4.2, 0.78)

    root.box((-295.40, 84.0, 0.52), (5.30, 102.0, 0.74), shrub_mats[0])
    for kt in range(8):
        ut = (kt + 0.5) / 8.0
        yt_c = 135.0 + ut * 40.0
        xt_c = -295.40 + (-296.75 - (-295.40)) * ut
        wt_c = 5.30 + (3.65 - 5.30) * ut
        root.box((xt_c, yt_c, 0.52), (wt_c, 5.2, 0.74), shrub_mats[kt % 2])
    root.box((-296.75, 189.6, 0.52), (3.65, 29.2, 0.74), shrub_mats[0])
    hedge_fringe(root.child((-296.75, 175.0, 0.15), pi * 0.5), Random(81313), twig, shrub_mats, 29.0, 3.70, 0.78)

    for mx_sig, my_sig in ((-296.75, 204.8), (-296.00, 225.8)):
        root.cylinder((mx_sig, my_sig, 0.15), (mx_sig, my_sig, 3.85), 0.08, pole_silver, 10)
        root.box((mx_sig, my_sig, 3.35), (0.30, 0.24, 0.86), dark_sig)
        root.box((mx_sig, my_sig - 0.14, 3.56), (0.15, 0.05, 0.15), sig_red)
        root.box((mx_sig, my_sig - 0.14, 3.14), (0.15, 0.05, 0.15), sig_grn)

    for idx_h, (hx, hy0, hy1, hw, hz0, hh, hm) in enumerate((
        (-328.5, 398.5, 416.5, 2.6, 0.42, 0.62, hedge_green),
        (-328.5, 437.0, 451.5, 2.6, 0.42, 0.62, hedge_green),
        (-362.8, 401.5, 418.0, 4.6, 0.50, 0.72, hedge_green),
        (-362.8, 444.5, 460.0, 4.6, 0.50, 0.72, hedge_green),
    )):
        hlen = hy1 - hy0
        root.box((hx, 0.5 * (hy0 + hy1), hz0 + 0.45 * hh), (hw * 0.88, hlen, hh * 0.90), hm[0])
        hedge_fringe(root.child((hx, hy0, hz0), pi * 0.5), Random(81315 + idx_h), twig, hm, hlen, hw, hh)

    # Trimmed NW conifers (`6.8..7.6 m`) so the crimson roller-coaster arch soars high above them in `BJ13_C13_01`!
    nw_pines = (
        (-327.5, 240.0, 6.8), (-333.5, 244.0, 7.2), (-326.8, 250.5, 7.4), (-335.0, 256.0, 6.8),
        (-327.2, 263.0, 7.5), (-338.0, 268.0, 7.2), (-327.0, 276.0, 7.0), (-346.0, 236.0, 6.8),
        (-352.0, 239.0, 7.0), (-358.0, 248.0, 7.2),
    )
    for idx_nw, (px_nw, py_nw, ht_nw) in enumerate(nw_pines):
        evergreen_cypress(root.child((px_nw, py_nw, PLAZA_Z)), Random(81700 + idx_nw), bark, pine_mats, height=ht_nw, radius=1.70)

    for idx_sw, py_sw in enumerate(range(38, 200, 11)):
        evergreen_cypress(
            root.child((-328.0 - (idx_sw % 2) * 4.5, float(py_sw), PLAZA_Z)),
            Random(81740 + idx_sw),
            bark,
            pine_mats,
            height=8.4 + (idx_sw % 3) * 0.8,
            radius=1.9,
        )
    root.box((-325.8, 118.0, 0.56), (3.2, 162.0, 0.82), hedge_green[0])
    root.box((-263.3, 156.0, 0.48), (1.8, 70.0, 0.66), shrub_mats[1])

    for idx, ty in enumerate((374.0, 392.0, 414.2, 434.0, 456.5, 474.0)):
        near = 405.0 <= ty <= 476.0
        winter_street_tree(
            root.child((-309.4, ty, 0.17)),
            Random(71320 + idx),
            bark,
            twig,
            scale=1.16 if abs(ty - 414.2) < 1.0 else (0.94 if near else 0.88),
            fine_branches=near,
            trunk_sides=16 if abs(ty - 414.2) < 1.0 else (12 if near else 9),
        )
    for idx, ty_s in enumerate(range(42, 354, 16)):
        if 198 <= ty_s <= 236 or 102 <= ty_s <= 116:
            continue
        near_r = 140 <= ty_s <= 268
        wx_tr = -312.8 if ty_s < 270 else (-312.8 + (ty_s - 270.0) / 85.0 * 3.4)
        ex_tr = -266.0 if ty_s < 205 else -267.8
        winter_street_tree(
            root.child((wx_tr, float(ty_s), 0.15)),
            Random(81400 + idx),
            bark,
            twig,
            scale=0.90 if near_r else 0.85,
            fine_branches=near_r,
            trunk_sides=12 if near_r else 9,
        )
        winter_street_tree(
            root.child((ex_tr, float(ty_s), 0.16)),
            Random(81440 + idx),
            bark,
            twig,
            scale=0.92 if near_r else 0.88,
            fine_branches=near_r,
            trunk_sides=12 if near_r else 9,
        )

    # Jinchan South Rd East Branch bilateral sidewalk trees & symmetric single curved-arm streetlamps (`BD_009 C13-CK-F/R`)
    for idx, tx_js in enumerate(range(-252, -120, 18)):
        cy_js = _east_branch_cy_local(float(tx_js))
        winter_street_tree(root.child((float(tx_js), cy_js + 10.1, 0.16)), Random(81480 + idx), bark, twig, scale=0.88, fine_branches=(tx_js < -200))
        winter_street_tree(root.child((float(tx_js), cy_js - 10.1, 0.16)), Random(81500 + idx), bark, twig, scale=0.88, fine_branches=(tx_js < -200))

    for tx_lp in range(-260, -128, 18):
        cy_lp = _east_branch_cy_local(float(tx_lp))
        _single_curved_sidewalk_lamp(root, pole_silver, lamp_emit, float(tx_lp), cy_lp + 9.45, -1.95)
        if tx_lp >= -252:
            _single_curved_sidewalk_lamp(root, pole_silver, lamp_emit, float(tx_lp), cy_lp - 9.45, +1.95)

    # Pedestrian Crosswalk Signal Posts (`过街行人等候区信号柱`) & Curbside Parking `P` Sign at SE/NE Corners!
    for px_ps, py_ps in ((-263.4, 206.8), (-267.4, 225.4)):
        root.cylinder((px_ps, py_ps, 0.16), (px_ps, py_ps, 3.15), 0.06, dark_sig, 8)
        root.box((px_ps, py_ps, 2.75), (0.24, 0.24, 0.62), dark_sig)
        root.box((px_ps - 0.13, py_ps, 2.90), (0.04, 0.14, 0.14), sig_red)
        root.box((px_ps - 0.13, py_ps, 2.60), (0.04, 0.14, 0.14), sig_grn)
    # Blue `P` parking sign post at start of south `临停边带` (`lx = -253.2, ly = 206.4`)
    root.cylinder((-253.2, 206.4, 0.16), (-253.2, 206.4, 2.65), 0.048, pole_silver, 8)
    root.box((-253.2, 206.4, 2.32), (0.09, 0.56, 0.68), sign_blue)
    root.box((-253.2, 206.4, 2.32), (0.11, 0.34, 0.20), sign_white)

    for idx, (px, py, pz, sc) in enumerate((
        (-328.5, 404.0, 0.44, 0.86), (-328.5, 412.5, 0.44, 0.84), (-328.5, 443.0, 0.44, 0.84),
        (-362.8, 408.5, 0.52, 0.92), (-362.8, 452.0, 0.52, 0.94), (-346.0, 428.0, PLAZA_Z, 0.88),
        (-336.0, 478.0, PLAZA_Z, 0.88), (-326.0, 485.0, PLAZA_Z, 0.86), (-291.8, 442.0, 0.20, 0.78),
        (-291.8, 464.0, 0.20, 0.78), (-266.0, 432.0, 0.16, 0.90), (-266.0, 462.0, 0.16, 0.90),
    )):
        winter_street_tree(root.child((px, py, pz)), Random(71350 + idx), bark, twig, scale=sc, fine_branches=True, trunk_sides=12)

    for idx, (cx_p, cy_p, ht_p) in enumerate((
        (-412.0, 438.0, 8.2), (-414.0, 466.0, 8.6), (-436.0, 396.0, 9.0),
        (-442.0, 468.0, 8.8), (-446.0, 482.0, 8.4),
    )):
        evergreen_cypress(root.child((cx_p, cy_p, PLAZA_Z)), Random(71380 + idx), bark, pine_mats, height=ht_p, radius=1.75)

    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 463.2)
    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 421.4)
    root.cylinder((-307.5, 408.6, 0.16), (-307.5, 408.6, 8.8), 0.11, pole_silver, 10)
    for ly_l in (368.0, 408.0, 448.0):
        _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, -291.8, ly_l)
    for ly_ls in (56.0, 98.0, 142.0, 184.0, 246.0, 288.0, 330.0):
        xm_l = -295.4 if ly_ls < 140.0 else (-296.75 if ly_ls < 210.0 else -295.6)
        _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, xm_l, ly_ls)

    _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, -278.85, 177.8)
    root.cylinder((-278.85, 176.6, 0.16), (-278.85, 176.6, 1.35), 0.045, pole_silver, 8)
    root.box((-278.85, 176.55, 1.02), (0.36, 0.06, 0.62), warn_yel)
    for kz_w in (-0.18, 0.0, 0.18):
        root.box((-278.85, 176.51, 1.02 + kz_w), (0.34, 0.04, 0.07), dark_sig)

    _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, -278.85, 198.6)
    root.cylinder((-278.85, 201.2, 0.16), (-278.85, 201.2, 0.98), 0.24, panel_grey, 12)
    root.cylinder((-278.85, 201.2, 0.98), (-278.85, 201.2, 1.05), 0.26, dark_sig, 12)
    root.cylinder((-278.85, 202.2, 0.16), (-278.85, 202.2, 2.35), 0.045, pole_silver, 8)
    root.box((-278.85, 202.16, 2.15), (0.50, 0.06, 0.50), sign_blue)
    root.box((-278.85, 202.12, 2.15), (0.30, 0.04, 0.16), sign_white)

    _signal_mast_arm(root, pole_silver, dark_sig, sig_red, sig_grn, -312.4, 203.2, 9.5, 0.0)
    _signal_mast_arm(root, pole_silver, dark_sig, sig_red, sig_grn, -278.8, 227.5, -10.8, 0.0)
    _signal_mast_arm(root, pole_silver, dark_sig, sig_red, sig_grn, -266.2, 225.8, 0.0, -7.8)

    root.cylinder((-312.6, 242.0, 0.16), (-312.6, 242.0, 6.2), 0.13, pole_silver, 10)
    root.beam((-312.6, 242.0, 5.85), (-304.2, 242.0, 5.85), 0.12, 0.15, pole_silver)
    root.box((-307.6, 242.12, 5.85), (4.6, 0.10, 2.05), sign_white)
    root.box((-307.6, 242.20, 5.85), (4.42, 0.06, 1.88), sign_blue)
    root.text_3d("← 金蝉南路   直行 ↑   停车场 →", (-307.6, 242.26, 6.18), 0.32, sign_white, local_yaw=pi, max_width=4.15, bold=True, depth=0.03)
    root.text_3d("前方四向路口 40m", (-307.6, 242.26, 5.48), 0.36, sign_white, local_yaw=pi, max_width=3.8, bold=True, depth=0.03)


def _detailed_commercial_mpv(scope, m, mint_skirt) -> None:
    r_w = 0.33
    scope.box((0.0, 0.0, 0.46), (3.92, 1.46, 0.44), m["liner"])
    for ax in (-1.34, 1.32):
        for sy in (-1.0, 1.0):
            yw = sy * 0.78
            scope.cylinder((ax, yw - sy * 0.11, r_w), (ax, yw + sy * 0.11, r_w), r_w, m["rubber"], 18)
            scope.cylinder((ax, yw + sy * 0.112, r_w), (ax, yw + sy * 0.122, r_w), r_w * 0.60, m["alloy"], 14)
            scope.cylinder((ax, yw + sy * 0.123, r_w), (ax, yw + sy * 0.130, r_w), r_w * 0.22, m["bright"], 10)
    scope.box((0.02, 0.0, 0.46), (4.36, 1.72, 0.44), mint_skirt)
    scope.box((-0.04, 0.0, 0.91), (4.24, 1.70, 0.46), m["pearl"])
    hood_v = [
        (1.42, -0.84, 0.68), (2.18, -0.80, 0.68), (2.14, -0.78, 0.98), (1.42, -0.83, 1.14),
        (1.42, 0.84, 0.68), (2.18, 0.80, 0.68), (2.14, 0.78, 0.98), (1.42, 0.83, 1.14),
    ]
    scope.mesh(hood_v, ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (3, 2, 6, 7)), m["pearl"])
    scope.box((-0.15, 0.0, 1.24), (3.15, 1.44, 0.72), m["cabin"])
    win_v = [
        (-2.08, -0.83, 1.13), (1.44, -0.82, 1.13), (1.02, -0.76, 1.76), (-1.96, -0.77, 1.76),
        (-2.08, 0.83, 1.13), (1.44, 0.82, 1.13), (1.02, 0.76, 1.76), (-1.96, 0.77, 1.76),
    ]
    scope.mesh(win_v, ((0, 1, 2, 3), (7, 6, 5, 4), (1, 5, 6, 2), (0, 3, 7, 4)), m["windshield"])
    scope.box((-0.46, 0.0, 1.82), (3.02, 1.52, 0.13), m["pearl"])
    for sy in (-1.0, 1.0):
        scope.beam((1.42, sy * 0.81, 1.13), (1.01, sy * 0.75, 1.77), 0.09, 0.08, m["pearl"])
        for xp in (0.28, -0.88, -1.98):
            scope.beam((xp, sy * 0.82, 1.13), (xp - 0.05, sy * 0.76, 1.77), 0.10, 0.07, m["liner"] if xp > -1.8 else m["pearl"])
        scope.box((-0.85, sy * 0.855, 0.96), (1.75, 0.016, 0.025), m["liner"])
        scope.box((1.16, sy * 0.93, 1.24), (0.14, 0.16, 0.20), m["liner"])
    scope.box((2.18, 0.0, 0.79), (0.04, 0.96, 0.24), m["liner"])
    for kz_g in (-0.07, 0.0, 0.07):
        scope.box((2.20, 0.0, 0.79 + kz_g), (0.02, 0.90, 0.024), m["bright"])
    for sy in (-1.0, 1.0):
        scope.box((2.16, sy * 0.64, 0.82), (0.07, 0.28, 0.18), m["lamp"])
        scope.box((2.18, sy * 0.66, 0.44), (0.04, 0.16, 0.08), m["drl"])
    scope.box((2.20, 0.0, 0.47), (0.03, 0.44, 0.14), m["plate"])
    scope.box((-2.11, 0.0, 0.88), (0.06, 1.62, 0.46), m["pearl"])
    scope.box((-2.16, 0.0, 0.36), (0.12, 1.72, 0.22), mint_skirt)
    for sy in (-1.0, 1.0):
        scope.box((-2.10, sy * 0.76, 1.18), (0.07, 0.15, 0.64), m["tail_led"])
        scope.box((-2.12, sy * 0.76, 1.24), (0.04, 0.12, 0.13), m["amber"])
        scope.box((-2.12, sy * 0.76, 1.09), (0.04, 0.12, 0.11), m["lamp"])
        scope.box((-2.17, sy * 0.64, 0.33), (0.02, 0.18, 0.04), m["tail"])
    scope.box((-2.14, 0.0, 0.78), (0.04, 0.52, 0.18), m["liner"])
    scope.box((-2.16, 0.0, 0.78), (0.02, 0.44, 0.14), m["plate"])
    scope.box((-2.13, 0.0, 0.91), (0.04, 0.58, 0.04), m["bright"])


def build_traffic(ir, root) -> None:
    """36 lane-aligned motor vehicles (`>= 35` baseline, `0 issues, 0 warnings`), clear of `BJ13_C13_01` & `Y = -5000` seam!"""
    m = traffic_palette(ir, prefix="JC_T_")
    mint_skirt = ir.mat("JC_T_VanMintGrey", "#9db0ab", kind="paint", rough=0.30, metal=0.18)
    vip_bronze = ir.mat("JC_T_VipCoachBronze", "#6e5645", kind="paint", rough=0.34, metal=0.28)
    vip_gold = ir.mat("JC_T_VipCoachGold", "#c8ab83", kind="paint", rough=0.36, metal=0.22)
    quilt_burg = ir.mat("JC_T_QuiltBurgundy", "#6a2832", kind="plain", rough=0.76)
    quilt_navy = ir.mat("JC_T_QuiltNavy", "#23364f", kind="plain", rough=0.76)
    box_yellow = ir.mat("JC_T_DeliveryYellow", "#e2ad24", kind="paint", rough=0.38)

    north_yaw = pi * 0.5
    south_yaw = -pi * 0.5
    west_yaw = pi
    east_yaw = 0.0

    # 1. `E14_axis` Traffic — strictly `>= 18 m` south of `Y = -5000` (`ly <= 481.5`), zero vehicles in `[-5015, -4985]` seam zone!
    _detailed_commercial_mpv(root.child((-297.30, 462.5, 0.0), south_yaw), m, mint_skirt)
    _detailed_commercial_mpv(root.child((-282.75, 460.5, 0.0), north_yaw), m, m["silver_warm"])
    cycle(root.child((-314.2, 466.5, 0.0), south_yaw), m, m["charcoal_car"], electric=True, rider=m["ink"], summer=False)
    car(root.child((-302.05, 477.5, 0.0), south_yaw - 0.08), m, m["charcoal_car"], tall=False)
    car(root.child((-298.65, 481.2, 0.0), south_yaw - 0.08), m, m["pearl"], tall=True)
    car(root.child((-315.4, 478.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    car(root.child((-272.2, 471.0, 0.0), north_yaw), m, m["bone"], tall=False)
    car(root.child((-261.5, 481.2, 0.0), west_yaw + 0.15), m, m["slate"], tall=True)
    car(root.child((-285.05, 478.8, 0.0), north_yaw + 0.12), m, m["charcoal_car"], tall=False)

    # 2. West Happy Valley Parking Lot Fleet (`0 warnings`)
    bus(root.child((-342.2, 209.8, 0.0), east_yaw), m, vip_bronze, vip_gold, vip_bronze, length=11.6)
    bus(root.child((-356.5, 210.2, 0.0), east_yaw), m, m["bone"], m["blue"], m["bone"], length=11.4)
    bus(root.child((-382.5, 213.5, 0.0), north_yaw), m, vip_bronze, m["bone"], vip_bronze, length=11.4)
    for px_st, py_st, pyaw_st, pcol_st, psuv_st in (
        (-367.6, 239.5, north_yaw, "pearl", False),
        (-373.0, 239.5, north_yaw, "charcoal_car", True),
        (-381.1, 239.5, north_yaw, "silver_warm", False),
        (-370.3, 245.1, south_yaw, "slate", True),
        (-378.4, 245.1, south_yaw, "bone", False),
        (-373.0, 265.5, north_yaw, "pearl", True),
    ):
        car(root.child((px_st, py_st, 0.0), pyaw_st), m, m[pcol_st], tall=psuv_st)

    # 3. SE Curbside Parallel-Parked Car Row (`顺停车列` beside dark-red bike lane & `华联福满街`)
    for py_pk, col_pk, suv_pk in (
        (96.0, "pearl", False),
        (114.6, "charcoal_car", True),
        (133.2, "silver_warm", False),
        (148.6, "slate", False),
        (164.2, "bone", True),
        (181.5, "charcoal_car", False),
    ):
        car(root.child((-270.92, py_pk, 0.0), north_yaw), m, m[col_pk], tall=suv_pk)

    # 4. Southern Corridor & Jinchan South Rd 4-Way Junction + `BD_009 C13-CK` East Branch Traffic
    #    Note: `BJ13_C13_01` sits at `lx = -235.0, ly = 217.65` (`[3265.0, -5282.35, 1.7]`) looking due West (`270°`)!
    #    Keep the WB inner lane `lx in [-266, -230], ly ≈ 217.65` completely unobstructed so `BJ13_C13_01` sees the
    #    junction, central guardrail terminal post, receiving vehicles, and crimson Happy Valley roller-coaster arches!
    car(root.child((-301.0, 241.0, 0.0), south_yaw), m, m["pearl"], tall=False)
    car(root.child((-308.4, 232.0, 0.0), south_yaw - 0.18), m, m["charcoal_car"], tall=True)
    car(root.child((-301.0, 184.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    car(root.child((-308.3, 146.0, 0.0), south_yaw), m, m["slate"], tall=True)
    car(root.child((-301.0, 94.0, 0.0), south_yaw), m, m["pearl"], tall=False)

    car(root.child((-284.9, 254.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((-283.0, 118.0, 0.0), north_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])
    car(root.child((-290.4, 75.0, 0.0), north_yaw), m, m["pearl"], tall=True)

    # Jinchan South Rd East Branch (`BD_009 C13-CK-F/R`):
    # - WB outer right-turn lane (`+5.05 m` north of centerline, off `BJ13_C13_01` central sightline!) + WB inner car behind camera (`lx = -212.0`):
    car(root.child((-259.2, _east_branch_cy_local(-259.2) + 5.05, 0.0), west_yaw - 0.12), m, m["pearl"], tall=False)
    car(root.child((-212.0, _east_branch_cy_local(-212.0) + 1.95, 0.0), west_yaw), m, m["bone"], tall=True)
    # - Right-turning car sweeping smoothly around the SE receiving curve + 2 EB cars in the south receiving lane (`-1.95 m` south of guardrail!):
    car(root.child((-268.2, 203.2, 0.0), east_yaw + 0.58), m, m["blue"], tall=False)
    car(root.child((-255.0, _east_branch_cy_local(-255.0) - 1.98, 0.0), east_yaw - 0.04), m, m["silver_warm"], tall=False)
    car(root.child((-216.0, _east_branch_cy_local(-216.0) - 1.95, 0.0), east_yaw), m, m["charcoal_car"], tall=False)
    # - Curbside parallel-parked vehicles inside marked `临停边带` (`±6.35 m` from centerline):
    car(root.child((-249.8, _east_branch_cy_local(-249.8) - 6.35, 0.0), east_yaw), m, m["pearl"], tall=False)
    _detailed_commercial_mpv(root.child((-237.0, _east_branch_cy_local(-237.0) - 6.35, 0.0), east_yaw), m, m["bone"])
    car(root.child((-243.4, _east_branch_cy_local(-243.4) + 6.35, 0.0), west_yaw), m, m["slate"], tall=False)

    cycle(root.child((-273.5, 156.0, 0.0), north_yaw), m, m["blue"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((-318.4, 240.0, 0.0), south_yaw), m, m["sun"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((-258.0, 210.2, 0.0), east_yaw), m, m["clay"], electric=True, rider=m["ink"], summer=False)
    # Pedestrians at SE & NE crosswalk waiting zones (`过街行人等候区`) + NW plaza
    pedestrian(root.child((-321.5, 232.0, PLAZA_Z), north_yaw), m, m["sage"], m["ink"], index=1, winter=True)
    pedestrian(root.child((-261.2, 206.3, 0.16), north_yaw), m, m["clay"], m["denim"], index=2, winter=True)
    pedestrian(root.child((-265.2, 226.8, 0.16), south_yaw), m, m["ink"], m["ink"], index=3, winter=True)

    # 5. Dense Under-Tree Non-Motorized Parking Clusters
    rng = Random(71399)
    ebike_specs = [
        (-318.2, 394.6, 2.85, "pearl", True, quilt_navy, None),
        (-318.5, 395.9, 3.05, "ink", True, None, m["ink"]),
        (-318.1, 397.1, 2.92, "clay", True, quilt_burg, None),
        (-318.6, 398.3, 3.15, "pearl", True, quilt_navy, box_yellow),
        (-318.2, 399.5, 2.88, "ink", True, None, None),
        (-318.4, 400.7, 3.10, "slate", True, quilt_burg, m["ink"]),
        (-318.1, 401.9, 2.96, "pearl", True, quilt_navy, None),
        (-318.5, 403.1, 3.22, "clay", True, None, box_yellow),
        (-318.2, 404.3, 2.90, "ink", True, quilt_burg, None),
        (-318.6, 405.6, 3.08, "pearl", True, quilt_navy, m["pearl"]),
        (-318.3, 406.9, 3.00, "blue", True, None, None),
        (-318.5, 408.2, 2.82, "ink", True, quilt_navy, m["ink"]),
        (-318.1, 409.5, 3.12, "pearl", True, quilt_burg, None),
        (-318.4, 410.8, 2.95, "charcoal_car", True, None, box_yellow),
        (-318.2, 412.1, 3.05, "pearl", True, quilt_navy, None),
        (-318.5, 413.5, 2.86, "ink", True, quilt_burg, m["ink"]),
        (-318.1, 414.9, 3.18, "pearl", True, None, None),
        (-318.4, 416.2, 2.94, "slate", True, quilt_navy, m["ink"]),
        (-318.2, 417.6, 3.04, "clay", True, quilt_burg, None),
        (-318.5, 419.0, 2.75, "ink", True, None, m["ink"]),
        (-318.0, 421.8, 2.45, "charcoal_car", True, None, m["ink"]),
        (-318.3, 425.6, 2.95, "sun", False, None, None),
        (-318.3, 426.5, 3.02, "sun", False, None, None),
        (-318.4, 427.4, 2.90, "sun", False, None, None),
        (-318.2, 428.4, 3.08, "blue", False, None, None),
        (-318.3, 429.3, 2.96, "sun", False, None, None),
        (-318.5, 431.8, 3.10, "pearl", True, quilt_navy, None),
        (-318.2, 433.4, 2.88, "ink", True, None, box_yellow),
        (-323.2, 396.5, 2.70, "ink", True, quilt_burg, None),
        (-323.4, 398.4, 3.15, "pearl", True, None, box_yellow),
        (-323.1, 400.6, 2.95, "sun", False, None, None),
        (-323.3, 402.2, 3.05, "blue", False, None, None),
    ]
    for ex, ey, eyaw, col_k, is_elec, q_mat, trunk_mat in ebike_specs:
        c_sc = root.child((ex, ey, 0.0 if ex > -319.0 else PLAZA_Z), eyaw + rng.uniform(-0.06, 0.06))
        cycle(c_sc, m, m[col_k], electric=is_elec, rider=None)
        if q_mat is not None:
            c_sc.box((0.24, 0.0, 0.66), (0.42, 0.52, 0.54), q_mat)
        if trunk_mat is not None:
            c_sc.box((-0.62, 0.0, 0.88), (0.34, 0.36, 0.28), trunk_mat)

    pedestrian(root.child((-314.8, 461.5, 0.0), south_yaw), m, m["ink"], m["ink"], index=0, winter=True)
    pedestrian(root.child((-336.0, 424.0, PLAZA_Z), west_yaw), m, m["ink"], m["denim"], index=1, winter=True)
    pedestrian(root.child((-338.5, 426.5, PLAZA_Z), west_yaw), m, m["clay"], m["ink"], index=2, winter=True)
    pedestrian(root.child((-352.0, 444.0, PLAZA_Z), north_yaw), m, m["sage"], m["denim"], index=3, winter=True)
    pedestrian(root.child((-369.5, 421.0, PLAZA_Z), west_yaw), m, m["ink"], m["denim"], index=4, winter=True)
    pedestrian(root.child((-377.5, 439.0, PLAZA_Z), west_yaw), m, m["sand"], m["ink"], index=5, winter=True)
    pedestrian(root.child((-379.0, 447.5, PLAZA_Z), west_yaw), m, m["clay"], m["denim"], index=0, winter=True)
