"""BJ10 C13 `jinchan` greenery, signals & traffic — Tapered green-hedge median, island streetlamp/bin & structured parking fleet.

BJ10 revisions against `BD_005 C13-JN-R`:
  1. Follows the 3-stage tapered central median (`6.04 m` upstream -> `4.34 m` along the inner Left+U-turn pocket bay)
     with clipped dark-green boxwood hedges & bullnose signal post (`(-296.75, 204.8)`), never encroaching on the
     `X = 3205.50` (`lx = -294.50`) inner Left+U-turn lane!
  2. Places the SE twin-arm streetlamp (`(-278.85, 198.8)`) and curbside trash bin (`(-278.85, 201.2)`) right onto
     the rounded East Main-to-Aux Divider Island nose (`ediv`) separating Lane 4 (`直行3`) from the red-paved bike lane,
     matching `BD_005 C13-JN-R` right foreground!
  3. Positions the bronze/gold `VIP` tour coach cleanly behind the `-324.4` west parking exit stop line (`lx = -331.0, ly = 211.8`,
     zero intrusion into `jc-w-aux`!), adds parked tour coaches & 6 visitor cars inside the structured parking stalls,
     and keeps `jinchan-1`, `jinchan-2`, `Audit_C13_JN` foreground, and `Y in [-5015, -5000]` 100% clear!
"""
from __future__ import annotations

from math import pi
from random import Random

from beijing_assets.foliage import evergreen_cypress, hedge_fringe, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import PLAZA_Z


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


def build_env(ir, root) -> None:
    bark = ir.mat("JC_E_Bark", "#5c5348", rough=0.88)
    twig = ir.mat("JC_E_Twig", "#706558", rough=0.84)
    pole_silver = ir.mat("JC_E_PoleSilver", "#b8bec4", kind="metal", rough=0.34, metal=0.62)
    panel_grey = ir.mat("JC_E_SignBack", "#8d949b", kind="metal", rough=0.45, metal=0.48)
    dark_sig = ir.mat("JC_E_DarkSig", "#25292e", kind="metal", rough=0.45, metal=0.45)
    sig_red = ir.mat("JC_E_SigRed", "#d9322a", rough=0.32, emit=0.65)
    sig_grn = ir.mat("JC_E_SigGrn", "#2ebc66", rough=0.32, emit=0.65)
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

    # 1. Tapered Green-Hedge Central Median (`matching the 3-stage South Approach pocket bay!`)
    root.box((-291.8, 410.5, 0.54), (5.2, 111.0, 0.78), shrub_mats[0])
    hedge_fringe(root.child((-291.8, 420.0, 0.16), pi * 0.5), Random(81311), twig, shrub_mats, 46.0, 5.2, 0.86)
    root.box((-295.02, 491.4, 0.52), (3.4, 3.6, 0.72), shrub_mats[0])

    # North of Jinchan South Rd (`ly = 226.4 -> 355.0`)
    for ky_m in range(9):
        ym0 = 226.4 + ky_m * 14.3
        u_m = max(0.0, min(1.0, (ym0 + 7.1 - 226.4) / 128.6))
        xm_c = -296.0 + u_m * 4.2
        root.box((xm_c, ym0 + 7.1, 0.52), (4.1, 14.0, 0.74), shrub_mats[0 if ky_m % 2 == 0 else 1])
    hedge_fringe(root.child((-296.0, 226.2, 0.15), pi * 0.5), Random(81312), twig, shrub_mats, 42.0, 4.2, 0.78)

    # South of Jinchan South Rd — 3-stage tapered green hedge:
    #  - Upstream (`ly = 33.0..135.0`, center `lx = -295.40`, width `5.30 m`)
    root.box((-295.40, 84.0, 0.52), (5.30, 102.0, 0.74), shrub_mats[0])
    #  - Taper (`ly = 135.0..175.0`, `8` stepped segments tapering smoothly from `(-295.40, w=5.30)` to `(-296.75, w=3.65)`)
    for kt in range(8):
        ut = (kt + 0.5) / 8.0
        yt_c = 135.0 + ut * 40.0
        xt_c = -295.40 + (-296.75 - (-295.40)) * ut
        wt_c = 5.30 + (3.65 - 5.30) * ut
        root.box((xt_c, yt_c, 0.52), (wt_c, 5.2, 0.74), shrub_mats[kt % 2])
    #  - Stop-Line Pocket Island (`ly = 175.0..204.2`, center `lx = -296.75`, width `3.65 m`, strictly inside `[-298.92, -294.58]`!)
    root.box((-296.75, 189.6, 0.52), (3.65, 29.2, 0.74), shrub_mats[0])
    hedge_fringe(root.child((-296.75, 175.0, 0.15), pi * 0.5), Random(81313), twig, shrub_mats, 29.0, 3.70, 0.78)

    # Slender silver traffic signal posts on the rounded south (`-296.75, 204.8`) & north (`-296.0, 225.8`) median noses!
    for mx_sig, my_sig in ((-296.75, 204.8), (-296.00, 225.8)):
        root.cylinder((mx_sig, my_sig, 0.15), (mx_sig, my_sig, 3.85), 0.08, pole_silver, 10)
        root.box((mx_sig, my_sig, 3.35), (0.30, 0.24, 0.86), dark_sig)
        root.box((mx_sig, my_sig - 0.14, 3.56), (0.15, 0.05, 0.15), sig_red)
        root.box((mx_sig, my_sig - 0.14, 3.14), (0.15, 0.05, 0.15), sig_grn)

    # 2. Multi-Layer Happy Valley Main Plaza Planter Shrubs (`preserved`)
    for idx_h, (hx, hy0, hy1, hw, hz0, hh, hm) in enumerate((
        (-328.5, 398.5, 416.5, 2.6, 0.42, 0.62, hedge_green),
        (-328.5, 437.0, 451.5, 2.6, 0.42, 0.62, hedge_green),
        (-362.8, 401.5, 418.0, 4.6, 0.50, 0.72, hedge_green),
        (-362.8, 444.5, 460.0, 4.6, 0.50, 0.72, hedge_green),
    )):
        hlen = hy1 - hy0
        root.box((hx, 0.5 * (hy0 + hy1), hz0 + 0.45 * hh), (hw * 0.88, hlen, hh * 0.90), hm[0])
        hedge_fringe(root.child((hx, hy0, hz0), pi * 0.5), Random(81315 + idx_h), twig, hm, hlen, hw, hh)

    # 3. NW Surface Parking Lot Evergreen Conifer Cluster & SW Park Evergreen Woodland (`preserved`)
    nw_pines = (
        (-327.5, 240.0, 8.2), (-333.5, 244.0, 8.6), (-326.8, 250.5, 8.8), (-335.0, 256.0, 7.8),
        (-327.2, 263.0, 9.0), (-338.0, 268.0, 8.4), (-327.0, 276.0, 8.2), (-346.0, 236.0, 7.6),
        (-352.0, 239.0, 7.8), (-358.0, 248.0, 8.0),
    )
    for idx_nw, (px_nw, py_nw, ht_nw) in enumerate(nw_pines):
        evergreen_cypress(root.child((px_nw, py_nw, PLAZA_Z)), Random(81700 + idx_nw), bark, pine_mats, height=ht_nw, radius=1.85)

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
    root.box((-263.6, 160.0, 0.48), (2.2, 78.0, 0.66), shrub_mats[1])

    # 4. West Verge & Bilateral Street-Tree Colonnades (`east sidewalk trees shifted to -266.8 south of junction`)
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
        if 200 <= ty_s <= 232 or 102 <= ty_s <= 116:
            continue
        near_r = 178 <= ty_s <= 268
        wx_tr = -312.8 if ty_s < 270 else (-312.8 + (ty_s - 270.0) / 85.0 * 3.4)
        ex_tr = -266.8 if ty_s < 205 else -267.8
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
    for idx, tx_js in enumerate(range(-252, -120, 18)):
        winter_street_tree(root.child((float(tx_js), 225.8, 0.16)), Random(81480 + idx), bark, twig, scale=0.86)
        winter_street_tree(root.child((float(tx_js), 204.6, 0.16)), Random(81500 + idx), bark, twig, scale=0.86)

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

    # 5. Streetlamps, East Island Nose Lamp + Trash Bin (`C13-JN-R` right foreground!), Signal Arms & Guide Sign
    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 463.2)
    _cantilever_sign_back(root, pole_silver, panel_grey, -307.6, 421.4)
    root.cylinder((-307.5, 408.6, 0.16), (-307.5, 408.6, 8.8), 0.11, pole_silver, 10)
    for ly_l in (368.0, 408.0, 448.0):
        _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, -291.8, ly_l)
    for ly_ls in (56.0, 98.0, 142.0, 184.0, 246.0, 288.0, 330.0):
        xm_l = -295.4 if ly_ls < 140.0 else (-296.75 if ly_ls < 210.0 else -295.6)
        _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, xm_l, ly_ls)

    # Twin-arm streetlamp + cylindrical curbside trash bin right on the rounded East Main-to-Aux Island nose (`(-278.85, 198.6 / 201.2)` per `C13-JN-R`!)
    _twin_arm_avenue_lamp(root, pole_silver, lamp_emit, -278.85, 198.6)
    root.cylinder((-278.85, 201.2, 0.16), (-278.85, 201.2, 0.98), 0.24, panel_grey, 12)
    root.cylinder((-278.85, 201.2, 0.98), (-278.85, 201.2, 1.05), 0.26, dark_sig, 12)

    _signal_mast_arm(root, pole_silver, dark_sig, sig_red, sig_grn, -312.4, 203.2, 9.5, 0.0)
    _signal_mast_arm(root, pole_silver, dark_sig, sig_red, sig_grn, -278.8, 227.5, -10.8, 0.0)
    _signal_mast_arm(root, pole_silver, dark_sig, sig_red, sig_grn, -269.0, 224.8, 0.0, -7.8)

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

    # 1. `E14_axis` Traffic — strictly `>= 18 m` south of `Y = -5000` (`ly <= 481.5`, ZERO in `[485, 500]`)
    _detailed_commercial_mpv(root.child((-298.8, 465.2, 0.0), south_yaw), m, mint_skirt)
    _detailed_commercial_mpv(root.child((-284.2, 461.5, 0.0), north_yaw), m, m["silver_warm"])
    cycle(root.child((-296.8, 469.5, 0.0), south_yaw), m, m["charcoal_car"], electric=True, rider=m["ink"], summer=False)
    car(root.child((-302.6, 477.5, 0.0), south_yaw), m, m["charcoal_car"], tall=False)
    car(root.child((-298.9, 481.2, 0.0), south_yaw), m, m["pearl"], tall=True)
    car(root.child((-315.4, 478.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    car(root.child((-272.2, 471.0, 0.0), north_yaw), m, m["bone"], tall=False)
    car(root.child((-261.5, 481.2, 0.0), west_yaw + 0.15), m, m["slate"], tall=True)
    car(root.child((-281.2, 479.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)

    # 2. West Happy Valley Parking Lot Fleet:
    #    - Bronze/gold `VIP` coach waiting cleanly BEHIND the `-324.4` west stop line (`lx = -331.2, ly = 211.6`, front bumper at `-325.4`, ZERO intrusion into `jc-w-aux`!)
    #    - White/blue tour coach parked in the tour-coach bay (`lx = -378.7, ly = 214.8`) + coach queuing inside (`-346.5, 212.2`, visible behind VIP coach in `C13-JN-R` left!)
    #    - 6 visitor cars parked neatly inside the white-striped stalls (`ly = 239.6 / 245.0 / 265.6`)!
    bus(root.child((-331.2, 211.6, 0.0), east_yaw), m, vip_bronze, vip_gold, vip_bronze, length=11.6)
    bus(root.child((-346.5, 212.4, 0.0), east_yaw), m, m["bone"], m["blue"], m["bone"], length=11.4)
    bus(root.child((-382.5, 214.8, 0.0), north_yaw), m, vip_bronze, m["bone"], vip_bronze, length=11.4)
    for px_st, py_st, pyaw_st, pcol_st, psuv_st in (
        (-367.6, 239.5, north_yaw, "pearl", False),
        (-373.0, 239.5, north_yaw, "charcoal_car", True),
        (-381.1, 239.5, north_yaw, "silver_warm", False),
        (-370.3, 245.1, south_yaw, "slate", True),
        (-378.4, 245.1, south_yaw, "bone", False),
        (-373.0, 265.5, north_yaw, "pearl", True),
    ):
        car(root.child((px_st, py_st, 0.0), pyaw_st), m, m[pcol_st], tall=psuv_st)

    # 3. Southern Corridor & Jinchan South Rd 4-Way Junction Traffic (`0` hits on `jinchan-1` & `jinchan-2`, clear `Audit_C13_JN` 4-lane foreground!)
    car(root.child((-301.0, 241.0, 0.0), south_yaw), m, m["pearl"], tall=False)
    car(root.child((-308.4, 232.0, 0.0), south_yaw - 0.18), m, m["charcoal_car"], tall=True)
    car(root.child((-301.0, 184.0, 0.0), south_yaw), m, m["silver_warm"], tall=False)
    car(root.child((-308.3, 146.0, 0.0), south_yaw), m, m["slate"], tall=True)
    car(root.child((-301.0, 94.0, 0.0), south_yaw), m, m["pearl"], tall=False)

    # Northbound traffic (`>= 3.3 m` away from `jinchan-2`, keeping `ly in [168, 245]` open so all 4 widened lanes & arrows are crystal clear!)
    car(root.child((-284.4, 254.0, 0.0), north_yaw), m, m["charcoal_car"], tall=False)
    bus(root.child((-274.5, 152.0, 0.0), north_yaw), m, m["navy_bus"], m["bone"], m["navy_bus"], length=11.6)
    car(root.child((-283.1, 118.0, 0.0), north_yaw), m, m["sun"], tall=False, taxi_gold=m["blue"])
    car(root.child((-290.6, 75.0, 0.0), north_yaw), m, m["pearl"], tall=True)

    # Jinchan South Rd east arm cars (`C13-JN-R` right!)
    car(root.child((-259.5, 220.2, 0.0), west_yaw), m, m["pearl"], tall=False)
    car(root.child((-251.0, 219.8, 0.0), west_yaw), m, m["bone"], tall=True)
    car(root.child((-242.0, 211.8, 0.0), east_yaw), m, m["charcoal_car"], tall=False)

    cycle(root.child((-318.4, 240.0, 0.0), south_yaw), m, m["sun"], electric=True, rider=m["ink"], summer=False)
    cycle(root.child((-263.5, 210.5, 0.0), east_yaw), m, m["clay"], electric=True, rider=m["ink"], summer=False)
    pedestrian(root.child((-321.5, 232.0, PLAZA_Z), north_yaw), m, m["sage"], m["ink"], index=1, winter=True)
    pedestrian(root.child((-266.8, 228.5, 0.16), north_yaw), m, m["clay"], m["ink"], index=2, winter=True)

    # 4. Dense Under-Tree Non-Motorized Parking Clusters (`preserved`)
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
