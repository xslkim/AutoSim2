"""BJ08 F04 `fengtai-abp` landmarks — Symmetrical E/W ABP street walls, Guangchang S 2nd Rd corners & X=-15000 gate continuity.

Enhancements over BJ07 (`BJ08.md` & `Route_01` `[-15145, -9835, 101 deg]`):
  1. Fills the missing SOUTH side (`Y < -9852`, `X in [-15140, -15010]`) along Waihuan West Rd with 6–8F ABP red-brick &
     brown-aluminum corporate headquarters villas, matching stone-pier & wrought-iron campus fence, and a gated campus
     entrance (`X = -15075`) so BOTH `Route_01` (eastbound toward F03) and `waihuan/drive-0` (westbound from F03) have
     balanced, continuous corporate campus street walls!
  2. Refines the North-East approach to `X = -15000` (`X in [-15115, -15012]`) with true OSM villas (`w365300139`,
     `w365300130`, `w365300131`, `w365300132`, plus `[-15022, -9836]` adjacent to `X = -15000` gatehouse), pier-and-grille
     fence, and gated campus entrance (`X = -15096`), matching F03's fence & gate rhythm across the seam.
  3. Preserves all `S18_facade` Guangchang S 2nd Rd corner landmarks, deep WNW/SW street-wall closure, and 3 clear
     `storefront.display` bays (`0 / 3` blocked).
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, interp_abp_wh_y, w2l


def _palette(ir):
    return {
        "abp_brown": ir.mat("ABP_L_BrownAlu", "#584840", kind="metal", rough=0.46, metal=0.22),
        "abp_brown_lt": ir.mat("ABP_L_WarmTaupe", "#78665b", kind="plain", rough=0.62),
        "abp_terra": ir.mat("ABP_L_TerracottaBrown", "#7b483b", kind="plain", rough=0.60),
        "abp_stone": ir.mat("ABP_L_WarmStone", "#cbbda9", kind="stone", rough=0.66),
        "abp_mullion": ir.mat("ABP_L_DarkMullion", "#2e3034", kind="metal", rough=0.38, metal=0.48),
        "abp_silver": ir.mat("ABP_L_SilverTrim", "#b8bdc2", kind="metal", rough=0.35, metal=0.58),
        "abp_glass": ir.mat("ABP_L_OfficeGlass", "#4c5c5e", kind="facade_glass", rough=0.08, metal=0.24),
        "abp_glass_dk": ir.mat("ABP_L_DarkGlass", "#29353a", kind="facade_glass", rough=0.07),
        "plinth_stone": ir.mat("ABP_L_PlinthStone", "#5c5a56", kind="stone", rough=0.76),
        "totem_red": ir.mat("ABP_L_TotemRed", "#b92825", kind="paint", rough=0.38),
        "canopy_white": ir.mat("ABP_L_CanopyWhite", "#e6e5e0", kind="paint", rough=0.40),
        "badge_green": ir.mat("ABP_L_BadgeGreen", "#266e4e", kind="paint", rough=0.42),
        "sign_blue": ir.mat("ABP_L_RoofSignBlue", "#22589c", kind="paint", rough=0.40),
        "wood_slat": ir.mat("ABP_L_WoodScreen", "#7a5038", kind="plain", rough=0.68),
        "hoard_white": ir.mat("ABP_L_HoardWhite", "#dfe3e8", kind="plain", rough=0.58),
        "hoard_blue": ir.mat("ABP_L_HoardGraphicBlue", "#4a6c96", kind="paint", rough=0.52),
        "gift_green": ir.mat("ABP_L_GiftBoxGreen", "#378f3d", kind="paint", rough=0.42),
        "gift_gold": ir.mat("ABP_L_GiftRibbonGold", "#dfb234", kind="paint", rough=0.38),
        "boom_yellow": ir.mat("ABP_L_BoomYellow", "#dfb028", kind="paint", rough=0.44),
        "lobby_glass": ir.mat("ABP_L_LobbyClearGlass", "#415662", kind="glass", rough=0.07),
        "lobby_wall": ir.mat("ABP_L_LobbyWall", "#363330", kind="plain", rough=0.78),
        "lobby_light": ir.mat("ABP_L_LobbyLight", "#f2e1c2", kind="plain", rough=0.38, emit=0.52),
        "lobby_shelf": ir.mat("ABP_L_LobbyDesk", "#c6beb0", kind="plain", rough=0.62),
    }


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-15998.0, min(wx0, wx1)) - OX
    xb = min(-15000.5, max(wx0, wx1)) - OX
    ya = max(-9998.5, min(wy0, wy1)) - OY
    yb = min(-9001.5, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _build_abp_hq_villa(
    root,
    p,
    wx_c: float,
    wy_c: float,
    w_x: float,
    d_y: float,
    n_floors: int,
    *,
    yaw_deg: float = -26.0,
    crown_h: float = 2.6,
    frame_mat: int | None = None,
    roof_sign: str = "",
    sign_mat: int | None = None,
    with_badge: bool = False,
    with_ext_stair: bool = False,
    shop_base: int = 0,
) -> None:
    b = root.child((*w2l(wx_c, wy_c), 0.0), math.radians(yaw_deg))
    f_mat = frame_mat if frame_mat is not None else p["abp_brown"]
    fh = 3.65
    z_1f = 4.20
    z_top = z_1f + (n_floors - 1) * fh
    hx, hy = 0.5 * w_x, 0.5 * d_y

    b.box((0.0, 0.0, 0.25), (w_x + 0.4, d_y + 0.4, 0.50), p["plinth_stone"])
    if shop_base > 0:
        b.box((0.0, 1.60, 0.5 * (0.50 + z_1f)), (w_x - 0.6, d_y - 3.4, z_1f - 0.50), p["lobby_wall"])
        b.box((0.0, 0.0, z_1f - 0.18), (w_x, d_y, 0.36), f_mat)
        b.quad((-hx + 1.0, -hy + 0.35, 0.22), (hx - 1.0, -hy + 0.35, 0.22), (hx - 1.0, -hy + 0.35, z_1f - 0.36), (-hx + 1.0, -hy + 0.35, z_1f - 0.36), p["lobby_glass"])
        tones = (p["abp_brown_lt"], p["totem_red"], p["sign_blue"], p["canopy_white"])
        for bi in range(3):
            bx = -0.30 * w_x + bi * (0.30 * w_x)
            storefront_display(
                b.child((bx, -hy + 0.62, 0.20), 0.0),
                3.00,
                shop_base + bi,
                p["abp_mullion"],
                p["lobby_light"],
                p["lobby_shelf"],
                tones,
                clear_depth=2.20,
            )
    else:
        b.box((0.0, 0.0, 0.5 * (0.50 + z_1f)), (w_x - 1.2, d_y - 1.2, z_1f - 0.50), p["abp_glass_dk"])

    for sx in (-1.0, -0.33, 0.33, 1.0):
        for sy in (-1.0, 1.0):
            b.box((sx * (hx - 0.45), sy * (hy - 0.45), 0.5 * z_top), (0.90, 0.90, z_top), f_mat)

    b.box((0.0, 0.0, 0.5 * (z_1f + z_top)), (w_x - 0.30, d_y - 0.30, z_top - z_1f), p["abp_glass"])
    for fi in range(n_floors):
        fz = z_1f + fi * fh
        bh_sp = 0.95 if fi == n_floors - 1 else 0.62
        b.box((0.0, 0.0, min(z_top - 0.3, fz)), (w_x + 0.12, d_y + 0.12, bh_sp), f_mat)
        b.box((0.0, 0.0, min(z_top - 0.1, fz + 0.32)), (w_x + 0.18, d_y + 0.18, 0.10), p["abp_silver"])

    n_mx = max(4, int(w_x / 2.6))
    for km in range(1, n_mx):
        mx = -hx + km * (w_x / n_mx)
        b.box((mx, 0.0, 0.5 * (z_1f + z_top)), (0.14, d_y + 0.06, z_top - z_1f), p["abp_mullion"])
    n_my = max(4, int(d_y / 2.6))
    for km in range(1, n_my):
        my = -hy + km * (d_y / n_my)
        b.box((0.0, my, 0.5 * (z_1f + z_top)), (w_x + 0.06, 0.14, z_top - z_1f), p["abp_mullion"])

    if with_ext_stair:
        b.box((hx + 1.05, -0.15 * d_y, 0.5 * (z_top + 1.4)), (2.10, 4.20, z_top + 1.4), p["abp_terra"])
        for fi in range(1, n_floors):
            b.box((hx + 2.12, -0.15 * d_y, z_1f + fi * fh - 1.2), (0.08, 3.20, 1.10), p["abp_glass_dk"])

    b.box((-0.14 * w_x, 0.05 * d_y, z_top + 0.5 * crown_h), (0.48 * w_x, 0.46 * d_y, crown_h), p["abp_brown_lt"])
    b.box((0.20 * w_x, 0.12 * d_y, z_top + 0.35 * crown_h), (0.28 * w_x, 0.34 * d_y, 0.7 * crown_h), f_mat)
    if with_badge:
        b.box((-0.26 * w_x, -0.18 * d_y - 0.08, z_top + 0.52 * crown_h), (3.2, 0.18, 0.85 * crown_h), p["canopy_white"])
        b.cylinder((-0.26 * w_x, -0.18 * d_y - 0.20, z_top + 0.65 * crown_h), (-0.26 * w_x, -0.18 * d_y - 0.26, z_top + 0.65 * crown_h), 0.65, p["badge_green"], 12)

    if roof_sign and sign_mat is not None:
        b.box((0.0, -hy + 0.25, z_top + 1.05), (0.72 * w_x, 0.14, 1.65), p["abp_mullion"])
        b.text_3d(roof_sign, (0.0, -hy + 0.12, z_top + 1.08), 1.05, sign_mat, local_yaw=0.0, max_width=0.68 * w_x, bold=True, depth=0.07)


def _build_east_corridor_gate_and_fence(root, p, wx_gate: float, is_north: bool, x0: float, x1: float, title: str):
    """Unified stone-pier & wrought-iron campus fence + guardhouse matching F03 `fengke` across X=-15000!"""
    sgn = 1.0 if is_north else -1.0
    yc_g = interp_abp_wh_y(wx_gate) + sgn * 11.8
    _box_w(root, wx_gate - 7.6, wx_gate - 3.6, yc_g - 0.45, yc_g + 0.45, 0.14, 2.75, p["wood_slat"])
    _box_w(root, wx_gate - 7.8, wx_gate - 3.4, yc_g - 0.55, yc_g + 0.55, 2.75, 3.05, p["abp_stone"])
    tx_l, ty_l = w2l(wx_gate - 5.6, yc_g - sgn * 0.50)
    root.text_3d(title, (tx_l, ty_l, 1.75), 0.32, p["canopy_white"], local_yaw=(0.0 if is_north else math.pi), max_width=3.6, bold=True, depth=0.03)

    _box_w(root, wx_gate + 3.8, wx_gate + 7.0, yc_g - 1.5, yc_g + 1.5, 0.14, 3.15, p["abp_stone"])
    _box_w(root, wx_gate + 3.5, wx_gate + 7.3, yc_g - 1.7, yc_g + 1.7, 3.15, 3.45, p["abp_mullion"])
    _box_w(root, wx_gate + 3.75, wx_gate + 6.7, yc_g - sgn * 1.54, yc_g - sgn * 1.44, 0.95, 2.45, p["lobby_glass"])
    _box_w(root, wx_gate + 3.1, wx_gate + 3.5, yc_g - 0.25, yc_g + 0.25, 0.02, 1.08, p["boom_yellow"])
    _box_w(root, wx_gate - 2.5, wx_gate + 3.1, yc_g - 0.05, yc_g + 0.05, 0.88, 0.98, p["totem_red"])

    x_cur = x0
    while x_cur + 5.5 <= x1:
        xm = x_cur + 2.75
        if abs(xm - wx_gate) < 8.4:
            x_cur += 5.5
            continue
        yf0 = interp_abp_wh_y(x_cur) + sgn * 11.6
        yf1 = interp_abp_wh_y(x_cur + 5.5) + sgn * 11.6
        ym_f = 0.5 * (yf0 + yf1)
        _box_w(root, x_cur - 0.24, x_cur + 0.24, yf0 - 0.24, yf0 + 0.24, 0.14, 2.05, p["abp_stone"])
        _box_w(root, x_cur + 0.24, x_cur + 5.26, ym_f - 0.14, ym_f + 0.14, 0.14, 0.58, p["plinth_stone"])
        p0x, p0y = w2l(x_cur + 0.24, yf0)
        p1x, p1y = w2l(x_cur + 5.26, yf1)
        root.beam((p0x, p0y, 1.82), (p1x, p1y, 1.82), 0.05, 0.05, p["abp_mullion"])
        root.beam((p0x, p0y, 0.72), (p1x, p1y, 0.72), 0.04, 0.04, p["abp_mullion"])
        for kp in range(1, 8):
            u = kp / 8.0
            gx, gy = p0x + u * (p1x - p0x), p0y + u * (p1y - p0y)
            root.box((gx, gy, 1.27), (0.025, 0.025, 1.12), p["abp_mullion"])
        x_cur += 5.5


def build_landmark(ir, root) -> None:
    p = _palette(ir)

    # 1. West / Left-Center Guangchang S 2nd Rd Intersection Cluster & West Street Wall (`S18_facade` left!)
    st = root.child((*w2l(-15216.0, -9834.0), 0.15), math.radians(-22.0))
    st.box((0.0, 0.0, 4.45), (18.5, 10.5, 0.68), p["canopy_white"])
    st.box((0.0, 0.0, 4.66), (18.7, 10.7, 0.22), p["totem_red"])
    for cx_p in (-7.2, -2.4, 2.4, 7.2):
        st.cylinder((cx_p, -3.8, 0.0), (cx_p, -3.8, 4.15), 0.22, p["canopy_white"], 10)
    st.box((0.0, 3.2, 2.00), (14.5, 4.2, 3.90), p["abp_glass_dk"])

    tx_l, ty_l = w2l(-15203.5, -9825.8)
    root.box((tx_l, ty_l, 4.15), (1.95, 0.65, 8.00), p["totem_red"], local_yaw=0.25)
    root.box((tx_l, ty_l, 6.25), (1.55, 0.72, 1.35), p["canopy_white"], local_yaw=0.25)

    _build_abp_hq_villa(root, p, -15230.0, -9796.0, 24.5, 23.0, n_floors=9, yaw_deg=-62.0, crown_h=3.4, with_badge=True)
    _build_abp_hq_villa(root, p, -15244.0, -9842.0, 26.0, 22.5, n_floors=7, yaw_deg=-62.0, crown_h=2.4, roof_sign="总部科创中心", sign_mat=p["totem_red"])

    # West & SW Guangchang S 2nd Rd Street Wall (`S18_facade` far-left & west matrix!)
    _build_abp_hq_villa(root, p, -15190.0, -9880.0, 25.0, 22.0, n_floors=7, yaw_deg=-25.0, crown_h=2.2)
    _build_abp_hq_villa(root, p, -15248.0, -9888.0, 25.5, 22.0, n_floors=7, yaw_deg=-62.0, crown_h=2.4, frame_mat=p["abp_terra"])
    _build_abp_hq_villa(root, p, -15254.0, -9934.0, 26.0, 23.0, n_floors=8, yaw_deg=-62.0, crown_h=2.5)
    _build_abp_hq_villa(root, p, -15194.0, -9928.0, 24.5, 22.0, n_floors=7, yaw_deg=-25.0, crown_h=2.2)
    _build_abp_hq_villa(root, p, -15292.0, -9868.0, 25.0, 22.0, n_floors=7, yaw_deg=-60.0, crown_h=2.3)
    _build_abp_hq_villa(root, p, -15296.0, -9918.0, 25.0, 22.0, n_floors=8, yaw_deg=-60.0, crown_h=2.4, frame_mat=p["abp_terra"])

    # 2. Deep Waihuan West Rd WNW Corridor Street Wall (`S18_facade` center vista!)
    for vx, vy, vw, vd, vfl, fmat in (
        (-15256.0, -9758.0, 24.5, 21.5, 7, p["abp_terra"]),
        (-15296.0, -9734.0, 25.0, 22.0, 8, p["abp_brown"]),
        (-15338.0, -9708.0, 25.5, 22.0, 7, p["abp_terra"]),
        (-15402.0, -9672.0, 26.0, 23.0, 8, p["abp_brown"]),
        (-15452.0, -9642.0, 26.0, 23.0, 8, p["abp_terra"]),
        (-15280.0, -9794.0, 24.5, 21.5, 7, p["abp_brown"]),
        (-15324.0, -9768.0, 25.0, 22.0, 7, p["abp_terra"]),
        (-15392.0, -9736.0, 26.0, 22.5, 8, p["abp_brown"]),
        (-15445.0, -9704.0, 26.0, 22.5, 7, p["abp_terra"]),
        (-15515.0, -9636.0, 34.0, 24.0, 8, p["abp_brown"]),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, yaw_deg=-59.0, crown_h=2.4, frame_mat=fmat)

    # 3. Right-Center Entry Courtyard, Wood Screen, Gate Opening & Hoarding (`S18_facade` right!)
    gx_l, gy_l = w2l(-15183.0, -9804.8)
    root.box((gx_l, gy_l, 0.55), (4.60, 4.60, 0.80), p["gift_green"], local_yaw=0.28)
    for dx_g, dy_g in ((-1.4, -1.4), (1.4, -1.4), (-1.4, 1.4), (1.4, 1.4)):
        root.box((gx_l + dx_g, gy_l + dy_g, 1.18), (1.35, 1.35, 0.72), p["gift_green"], local_yaw=0.15)
        root.box((gx_l + dx_g, gy_l + dy_g, 1.20), (1.39, 0.22, 0.75), p["gift_gold"], local_yaw=0.15)
    root.box((gx_l + 0.8, gy_l + 2.4, 2.65), (1.45, 0.85, 4.80), p["canopy_white"], local_yaw=0.28)
    root.box((gx_l + 0.8, gy_l + 2.4, 3.85), (1.49, 0.89, 1.10), p["totem_red"], local_yaw=0.28)

    ws = root.child((*w2l(-15160.2, -9817.2), 0.15), math.radians(-18.0))
    ws.box((0.0, 0.0, 1.70), (13.2, 0.45, 3.40), p["wood_slat"])
    ws.box((0.0, 0.0, 3.45), (13.5, 0.58, 0.16), p["abp_brown"])
    for ks in range(21):
        sx = -6.2 + ks * 0.62
        ws.box((sx, -0.24, 1.70), (0.14, 0.10, 3.32), p["abp_brown"])
    ws.text_3d("总部基地 · 企业花园", (0.2, -0.32, 1.82), 0.46, p["canopy_white"], local_yaw=0.0, max_width=8.6, bold=True, depth=0.04)

    for gx_p, gy_p in ((-15153.5, -9819.5), (-15145.2, -9821.2)):
        px_g, py_g = w2l(gx_p, gy_p)
        root.box((px_g, py_g, 1.88), (0.95, 0.95, 3.50), p["abp_brown"], local_yaw=-0.20)
        root.box((px_g, py_g, 3.68), (1.10, 1.10, 0.16), p["abp_silver"], local_yaw=-0.20)
    kx_g, ky_g = w2l(-15151.8, -9816.2)
    root.box((kx_g, ky_g, 1.45), (2.10, 2.60, 2.60), p["abp_brown_lt"], local_yaw=-0.20)
    root.box((kx_g + 0.1, ky_g - 0.1, 1.50), (2.16, 1.80, 1.30), p["lobby_glass"], local_yaw=-0.20)
    bx_g, by_g = w2l(-15150.4, -9818.2)
    root.box((bx_g, by_g, 0.58), (0.36, 0.36, 1.15), p["boom_yellow"], local_yaw=-0.20)
    root.beam((bx_g + 0.15, by_g - 0.03, 0.98), (bx_g + 4.10, by_g - 0.84, 1.02), 0.07, 0.09, p["totem_red"])

    wh = root.child((*w2l(-15135.8, -9823.6), 0.15), math.radians(-11.2))
    wh.box((0.0, 0.0, 1.66), (18.8, 0.32, 3.32), p["hoard_white"])
    wh.box((0.0, -0.17, 2.52), (18.0, 0.04, 0.62), p["hoard_blue"])
    wh.text_3d("创新驱动 · 绿色科技园区", (0.0, -0.20, 1.52), 0.54, p["hoard_blue"], local_yaw=0.0, max_width=14.2, bold=True, depth=0.03)

    _build_abp_hq_villa(root, p, -15188.0, -9768.0, 22.0, 20.5, n_floors=7, yaw_deg=-26.0, crown_h=2.5, frame_mat=p["abp_terra"])
    _build_abp_hq_villa(root, p, -15167.0, -9779.0, 21.0, 20.5, n_floors=7, yaw_deg=-26.0, crown_h=2.5, with_ext_stair=True, shop_base=1)
    _build_abp_hq_villa(root, p, -15139.0, -9799.0, 27.5, 23.5, n_floors=7, yaw_deg=-24.0, crown_h=2.4, roof_sign="ABP 总部大厦", sign_mat=p["sign_blue"])

    # 4. Eastward Approach to X = -15000 Seam (`Route_01` `[-15145, -9835, 101 deg]` BOTH North & South Street Walls + Gates!)
    _build_east_corridor_gate_and_fence(root, p, -15096.0, True, -15124.0, -15006.0, "总部基地七区")
    _build_east_corridor_gate_and_fence(root, p, -15075.0, False, -15144.0, -15006.0, "总部基地南区")

    # North-east ABP matrix villas (`X in [-15105, -15016]`)
    for vx, vy, vw, vd, vfl, fmat in (
        (-15075.0, -9816.0, 20.0, 18.0, 7, p["abp_brown"]),
        (-15075.0, -9774.0, 20.0, 18.0, 7, p["abp_terra"]),
        (-15050.0, -9824.0, 19.0, 17.5, 7, p["abp_terra"]),
        (-15041.0, -9790.0, 22.0, 18.5, 7, p["abp_brown"]),
        (-15021.0, -9832.0, 19.5, 17.5, 7, p["abp_brown"]),  # Right next to X=-15000 seam north side!
        (-15020.0, -9769.0, 19.5, 18.0, 6, p["abp_terra"]),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, yaw_deg=-11.0, crown_h=2.1, frame_mat=fmat)

    # South-east ABP matrix villas (`X in [-15138, -15018], Y in [-9940, -9872]`, completely filling `Route_01` right & `drive-0` left!)
    for vx, vy, vw, vd, vfl, fmat in (
        (-15134.0, -9878.0, 22.0, 19.0, 7, p["abp_terra"]),
        (-15100.0, -9885.0, 21.5, 18.5, 7, p["abp_brown"]),
        (-15054.0, -9894.0, 22.0, 19.0, 8, p["abp_terra"]),
        (-15022.0, -9900.0, 21.0, 18.5, 7, p["abp_brown"]),  # Right next to X=-15000 seam south side!
        (-15122.0, -9924.0, 23.0, 20.0, 8, p["abp_brown"]),
        (-15072.0, -9932.0, 23.0, 20.0, 7, p["abp_terra"]),
        (-15026.0, -9940.0, 22.0, 19.5, 8, p["abp_terra"]),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, yaw_deg=-11.0, crown_h=2.2, frame_mat=fmat)
