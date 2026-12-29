"""BJ09 F04 `fengtai-abp` landmarks — F04-AB corner retail pavilion, generous ABP villa setbacks, corporate crowns & railings.

Key BJ09 Revisions (`docs/parallel/BJ09.md`, checked against `S18_facade` `2016-01` & `BD_004 F04-AB-F/R` `2019-02`):
  1. NE Corner of Guangchang S 2nd Rd × Waihuan West Rd (`BD_004 F04-AB-F` & `F04-AB-R` `2019-02`):
       - Adds the crisp 1-story white/light-grey stone & dark-glass corner commercial pavilion (`永和大王` red fascia +
         warm ochre `十秒到` corner sign) tucked behind the NE corner hedge bed & bollard arc (`(-15172.5, -9794.0)`),
         while preserving the `S18_facade` (`2016-01`) foreground-right wood-slat garden wall, gatehouse, and gift-tree
         plaza cue so BOTH 2016 and 2019 views read faithfully.
       - Upgrades the NE corner 7F brown-aluminum ABP villa (`(-15167.0, -9776.5)`) with the distinctive white rooftop
         corporate header band, round blue emblem & red corporate lettering (`凤凰医疗集团`, `F04-AB-F` & `F04-AB-R`!).
  2. SW / NW Corners (`F04-AB-R` left):
       - Articulates the 9F stepped dark-brown glass tower (`(-15232.0, -9795.0)`) with upper corner setback & `ISEP 三融`
         badge, adjacent `华夏幸福` red rooftop signage on the 7F matrix villas, and refined SW service canopy + red totem.
  3. True Campus Setback (`8–12 m` landscaped forecourt behind wrought-iron railings) along `Route_01` (`X = -15140 .. -15015`):
       - Sets the East corridor North & South first-row ABP villas back by `4.5 m` (`Y_n ≈ -9812 .. -9828`, `Y_s ≈ -9884 .. -9906`)
         behind the `5.5 m`-bay stone-pier & wrought-iron campus fences so landscaped forecourts, hedges, and campus
         directory totems breathe naturally (`Route_01` & `X = -15000` seam with F03!).
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, interp_abp_wh_y, w2l


def _palette(ir):
    return {
        "abp_brown": ir.mat("ABP_L_BrownAlu", "#54443c", kind="metal", rough=0.44, metal=0.24),
        "abp_brown_lt": ir.mat("ABP_L_WarmTaupe", "#78665b", kind="plain", rough=0.62),
        "abp_terra": ir.mat("ABP_L_TerracottaBrown", "#7a4639", kind="plain", rough=0.58),
        "abp_stone": ir.mat("ABP_L_WarmStone", "#cbbda9", kind="stone", rough=0.66),
        "pav_white": ir.mat("ABP_L_PavilionWhite", "#e4e5e7", kind="stone", rough=0.55),
        "abp_mullion": ir.mat("ABP_L_DarkMullion", "#2a2d32", kind="metal", rough=0.38, metal=0.48),
        "abp_silver": ir.mat("ABP_L_SilverTrim", "#b8bdc2", kind="metal", rough=0.35, metal=0.58),
        "abp_glass": ir.mat("ABP_L_OfficeGlass", "#46585c", kind="facade_glass", rough=0.07, metal=0.26),
        "abp_glass_dk": ir.mat("ABP_L_DarkGlass", "#263238", kind="facade_glass", rough=0.07),
        "plinth_stone": ir.mat("ABP_L_PlinthStone", "#585652", kind="stone", rough=0.76),
        "totem_red": ir.mat("ABP_L_TotemRed", "#bc2622", kind="paint", rough=0.36),
        "sign_amber": ir.mat("ABP_L_SignAmber", "#d89422", kind="paint", rough=0.40),
        "canopy_white": ir.mat("ABP_L_CanopyWhite", "#eaebe6", kind="paint", rough=0.38),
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
    white_header_band: bool = False,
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
        # Recessed colonnade piers + warm-lit glass entry canopy (`F04-AB` ABP ground floor depth!)
        b.box((0.0, 0.0, 0.5 * (0.50 + z_1f)), (w_x - 1.4, d_y - 1.4, z_1f - 0.50), p["abp_glass_dk"])
        b.box((0.0, -hy - 0.65, z_1f - 0.22), (0.38 * w_x, 1.50, 0.22), p["abp_mullion"])

    for sx in (-1.0, -0.33, 0.33, 1.0):
        for sy in (-1.0, 1.0):
            b.box((sx * (hx - 0.45), sy * (hy - 0.45), 0.5 * z_top), (0.92, 0.92, z_top), f_mat)

    b.box((0.0, 0.0, 0.5 * (z_1f + z_top)), (w_x - 0.30, d_y - 0.30, z_top - z_1f), p["abp_glass"])
    for fi in range(n_floors):
        fz = z_1f + fi * fh
        bh_sp = 0.98 if fi == n_floors - 1 else 0.62
        b.box((0.0, 0.0, min(z_top - 0.3, fz)), (w_x + 0.14, d_y + 0.14, bh_sp), f_mat)
        b.box((0.0, 0.0, min(z_top - 0.1, fz + 0.32)), (w_x + 0.20, d_y + 0.20, 0.10), p["abp_silver"])

    n_mx = max(4, int(w_x / 2.5))
    for km in range(1, n_mx):
        mx = -hx + km * (w_x / n_mx)
        b.box((mx, 0.0, 0.5 * (z_1f + z_top)), (0.14, d_y + 0.06, z_top - z_1f), p["abp_mullion"])
    n_my = max(4, int(d_y / 2.5))
    for km in range(1, n_my):
        my = -hy + km * (d_y / n_my)
        b.box((0.0, my, 0.5 * (z_1f + z_top)), (w_x + 0.06, 0.14, z_top - z_1f), p["abp_mullion"])

    if with_ext_stair:
        b.box((hx + 1.05, -0.15 * d_y, 0.5 * (z_top + 1.4)), (2.10, 4.20, z_top + 1.4), p["abp_terra"])
        for fi in range(1, n_floors):
            b.box((hx + 2.12, -0.15 * d_y, z_1f + fi * fh - 1.2), (0.08, 3.20, 1.10), p["abp_glass_dk"])

    # Recessed upper penthouse crown + optional white corporate parapet sign band (`凤凰医疗集团` in `F04-AB-F & F04-AB-R`!)
    b.box((-0.14 * w_x, 0.05 * d_y, z_top + 0.5 * crown_h), (0.50 * w_x, 0.48 * d_y, crown_h), p["abp_brown_lt"])
    b.box((0.20 * w_x, 0.12 * d_y, z_top + 0.35 * crown_h), (0.28 * w_x, 0.34 * d_y, 0.7 * crown_h), f_mat)
    if white_header_band:
        b.box((0.0, -hy + 0.35, z_top + 1.35), (w_x - 0.8, 0.85, 2.50), p["canopy_white"])
        b.box((-hx + 0.45, -0.15 * d_y, z_top + 1.35), (0.85, 0.55 * d_y, 2.50), p["canopy_white"])
        b.cylinder((hx - 2.1, -hy - 0.12, z_top + 1.38), (hx - 2.1, -hy - 0.22, z_top + 1.38), 0.92, p["sign_blue"], 14)

    if with_badge:
        b.box((-hx + 2.4, -hy - 0.08, z_top - 1.8), (3.4, 0.16, 2.2), p["abp_mullion"])
        b.text_3d("ISEP 三融", (-hx + 2.4, -hy - 0.18, z_top - 1.8), 0.62, p["canopy_white"], local_yaw=0.0, max_width=3.0, bold=True, depth=0.05)

    if roof_sign and sign_mat is not None:
        z_rs = (z_top + 1.35) if white_header_band else (z_top + 1.08)
        if not white_header_band:
            b.box((0.0, -hy + 0.25, z_top + 1.05), (0.72 * w_x, 0.14, 1.65), p["abp_mullion"])
        b.text_3d(roof_sign, (-0.8 if white_header_band else 0.0, -hy - 0.14, z_rs), 1.05, sign_mat, local_yaw=0.0, max_width=0.62 * w_x, bold=True, depth=0.07)


def _build_ne_corner_retail_pavilion(root, p):
    """1-story white-stone & dark-glass corner commercial pavilion (`永和大王` / `十秒到`) seen in `BD_004 F04-AB-F & F04-AB-R`!
    Placed at `(-15172.5, -9793.5)` behind the NE corner plaza so `S18_facade` (`2016`) foreground-right wood screen &
    `shop_base=1` sightlines remain 100% unobstructed (`0 / 3` blocked)!
    """
    pv = root.child((*w2l(-15172.5, -9793.5), 0.15), math.radians(-26.0))
    pv.box((0.0, 0.0, 2.25), (15.6, 8.8, 4.50), p["pav_white"])
    pv.box((0.0, 0.0, 4.55), (16.0, 9.2, 0.22), p["abp_mullion"])
    # Glazed dining bays along south & west faces
    for kx in (-5.2, -1.8, 1.8, 5.2):
        pv.box((kx, -4.38, 1.75), (2.5, 0.12, 2.65), p["lobby_glass"])
        pv.box((kx, -4.42, 1.75), (0.12, 0.16, 2.75), p["abp_mullion"])
    # Red `永和大王` fascia on west-southwest corner + amber `十秒到` sign on south entrance (`F04-AB-F & F04-AB-R`!)
    pv.box((-3.8, -4.50, 3.55), (6.2, 0.22, 0.88), p["totem_red"])
    pv.text_3d("永和大王", (-3.8, -4.64, 3.56), 0.48, p["canopy_white"], local_yaw=0.0, max_width=5.4, bold=True, depth=0.04)
    pv.box((3.8, -4.50, 3.52), (4.2, 0.22, 0.82), p["abp_mullion"])
    pv.text_3d("十秒到米线", (3.8, -4.64, 3.54), 0.40, p["sign_amber"], local_yaw=0.0, max_width=3.8, bold=True, depth=0.04)


def _build_east_corridor_gate_and_fence(root, p, wx_gate: float, is_north: bool, x0: float, x1: float, title: str):
    """Unified stone-pier & wrought-iron campus fence + guardhouse + ABP directory totem matching F03 across X=-15000!"""
    sgn = 1.0 if is_north else -1.0
    yc_g = interp_abp_wh_y(wx_gate) + sgn * 11.8
    _box_w(root, wx_gate - 7.6, wx_gate - 3.6, yc_g - 0.45, yc_g + 0.45, 0.14, 2.75, p["wood_slat"])
    _box_w(root, wx_gate - 7.8, wx_gate - 3.4, yc_g - 0.55, yc_g + 0.55, 2.75, 3.05, p["abp_stone"])
    tx_l, ty_l = w2l(wx_gate - 5.6, yc_g - sgn * 0.50)
    root.text_3d(title, (tx_l, ty_l, 1.75), 0.32, p["canopy_white"], local_yaw=(0.0 if is_north else math.pi), max_width=3.6, bold=True, depth=0.03)

    # ABP dark-brown & red corporate campus directory totem beside gate (`沿街园区导视牌`)
    _box_w(root, wx_gate - 9.2, wx_gate - 8.3, yc_g - 0.25, yc_g + 0.25, 0.14, 3.35, p["abp_mullion"])
    _box_w(root, wx_gate - 9.22, wx_gate - 8.28, yc_g - 0.27, yc_g + 0.27, 2.75, 3.32, p["totem_red"])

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

    # 1. West / SW Guangchang S 2nd Rd Intersection Cluster (`S18_facade` & `BD_004 F04-AB-R` left!)
    st = root.child((*w2l(-15216.0, -9834.0), 0.15), math.radians(-22.0))
    st.box((0.0, 0.0, 4.45), (18.5, 10.5, 0.68), p["canopy_white"])
    st.box((0.0, 0.0, 4.66), (18.7, 10.7, 0.22), p["totem_red"])
    for cx_p in (-7.2, -2.4, 2.4, 7.2):
        st.cylinder((cx_p, -3.8, 0.0), (cx_p, -3.8, 4.15), 0.22, p["canopy_white"], 10)
    st.box((0.0, 3.2, 2.00), (14.5, 4.2, 3.90), p["abp_glass_dk"])

    tx_l, ty_l = w2l(-15203.5, -9825.8)
    root.box((tx_l, ty_l, 4.15), (1.95, 0.65, 8.00), p["totem_red"], local_yaw=0.25)
    root.box((tx_l, ty_l, 6.25), (1.55, 0.72, 1.35), p["canopy_white"], local_yaw=0.25)

    # 9F stepped `ISEP 三融` tower + 7F `华夏幸福` matrix villas (`S18_facade` & `F04-AB-R` left-center!)
    _build_abp_hq_villa(root, p, -15232.0, -9795.0, 24.5, 23.0, n_floors=9, yaw_deg=-62.0, crown_h=3.4, with_badge=True)
    _build_abp_hq_villa(root, p, -15246.0, -9843.0, 26.0, 22.5, n_floors=7, yaw_deg=-62.0, crown_h=2.4, roof_sign="华夏幸福", sign_mat=p["totem_red"])

    # West & SW Guangchang S 2nd Rd Street Wall (with generous `10 m` landscaped campus setback!)
    _build_abp_hq_villa(root, p, -15193.0, -9884.0, 25.0, 22.0, n_floors=7, yaw_deg=-25.0, crown_h=2.2)
    _build_abp_hq_villa(root, p, -15250.0, -9890.0, 25.5, 22.0, n_floors=7, yaw_deg=-62.0, crown_h=2.4, frame_mat=p["abp_terra"])
    _build_abp_hq_villa(root, p, -15256.0, -9936.0, 26.0, 23.0, n_floors=8, yaw_deg=-62.0, crown_h=2.5)
    _build_abp_hq_villa(root, p, -15196.0, -9930.0, 24.5, 22.0, n_floors=7, yaw_deg=-25.0, crown_h=2.2)
    _build_abp_hq_villa(root, p, -15294.0, -9870.0, 25.0, 22.0, n_floors=7, yaw_deg=-60.0, crown_h=2.3)
    _build_abp_hq_villa(root, p, -15298.0, -9920.0, 25.0, 22.0, n_floors=8, yaw_deg=-60.0, crown_h=2.4, frame_mat=p["abp_terra"])

    # 2. Deep Waihuan West Rd WNW Corridor Street Wall (`S18_facade` & `F04-AB-R` center vista!)
    for vx, vy, vw, vd, vfl, fmat in (
        (-15258.0, -9756.0, 24.5, 21.5, 7, p["abp_terra"]),
        (-15298.0, -9732.0, 25.0, 22.0, 8, p["abp_brown"]),
        (-15340.0, -9706.0, 25.5, 22.0, 7, p["abp_terra"]),
        (-15404.0, -9670.0, 26.0, 23.0, 8, p["abp_brown"]),
        (-15454.0, -9640.0, 26.0, 23.0, 8, p["abp_terra"]),
        (-15282.0, -9796.0, 24.5, 21.5, 7, p["abp_brown"]),
        (-15326.0, -9770.0, 25.0, 22.0, 7, p["abp_terra"]),
        (-15394.0, -9738.0, 26.0, 22.5, 8, p["abp_brown"]),
        (-15447.0, -9706.0, 26.0, 22.5, 7, p["abp_terra"]),
        (-15515.0, -9636.0, 34.0, 24.0, 8, p["abp_brown"]),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, yaw_deg=-59.0, crown_h=2.4, frame_mat=fmat)

    # 3. NE Corner Pavilion (`永和大王`, `F04-AB`), Courtyard Sculpture, Wood Screen & Gate (`S18_facade`!)
    _build_ne_corner_retail_pavilion(root, p)

    gx_l, gy_l = w2l(-15183.0, -9804.8)
    root.box((gx_l, gy_l, 0.55), (4.20, 4.20, 0.76), p["gift_green"], local_yaw=0.28)
    for dx_g, dy_g in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)):
        root.box((gx_l + dx_g, gy_l + dy_g, 1.15), (1.25, 1.25, 0.68), p["gift_green"], local_yaw=0.15)
        root.box((gx_l + dx_g, gy_l + dy_g, 1.17), (1.29, 0.20, 0.71), p["gift_gold"], local_yaw=0.15)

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

    _build_abp_hq_villa(root, p, -15192.0, -9763.0, 22.0, 20.5, n_floors=7, yaw_deg=-26.0, crown_h=2.5, frame_mat=p["abp_terra"])
    # Iconic NE corner 7F ABP villa with white corporate header band (`凤凰医疗集团` + blue emblem, `F04-AB-F & F04-AB-R`!)
    _build_abp_hq_villa(
        root, p, -15167.0, -9779.0, 21.0, 20.5, n_floors=7, yaw_deg=-26.0, crown_h=2.8,
        with_ext_stair=True, white_header_band=True, roof_sign="凤凰医疗集团", sign_mat=p["totem_red"], shop_base=1,
    )
    _build_abp_hq_villa(root, p, -15139.0, -9797.0, 27.5, 23.0, n_floors=7, yaw_deg=-24.0, crown_h=2.4, roof_sign="ABP 总部大厦", sign_mat=p["sign_blue"])

    # North Guangchang S 2nd Rd street wall (`F04-AB-F` left & right perspectives up Guangchang S 2nd Rd!)
    for vx, vy, vfl, fm in (
        (-15148.0, -9726.0, 7, p["abp_brown"]),
        (-15118.0, -9675.0, 8, p["abp_terra"]),
        (-15192.0, -9712.0, 8, p["abp_terra"]),
        (-15164.0, -9662.0, 7, p["abp_brown"]),
    ):
        _build_abp_hq_villa(root, p, vx, vy, 23.5, 20.5, n_floors=vfl, yaw_deg=-28.0, crown_h=2.4, frame_mat=fm)

    # 4. Eastward Approach to X = -15000 Seam (`Route_01` `[-15145, -9835, 101 deg]` with true `8-10 m` landscaped campus setback!)
    _build_east_corridor_gate_and_fence(root, p, -15096.0, True, -15124.0, -15006.0, "总部基地七区")
    _build_east_corridor_gate_and_fence(root, p, -15075.0, False, -15144.0, -15006.0, "总部基地八区")

    # North-east ABP matrix villas (set cleanly `9 m` behind the North fence `Y_fence ≈ -9831..-9850`!)
    for vx, vy, vw, vd, vfl, fmat, whdr, rsign in (
        (-15075.0, -9811.5, 20.0, 18.0, 7, p["abp_brown"], True, "中科软科技"),
        (-15075.0, -9770.0, 20.0, 18.0, 7, p["abp_terra"], False, ""),
        (-15048.0, -9818.5, 19.5, 17.5, 7, p["abp_terra"], False, ""),
        (-15041.0, -9784.0, 22.0, 18.5, 7, p["abp_brown"], False, ""),
        (-15021.0, -9825.5, 19.5, 17.5, 7, p["abp_brown"], False, ""),
        (-15020.0, -9766.0, 19.5, 18.0, 6, p["abp_terra"], False, ""),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, yaw_deg=-11.0, crown_h=2.2, frame_mat=fmat, white_header_band=whdr, roof_sign=rsign, sign_mat=p["totem_red"] if rsign else None)

    # South-east ABP matrix villas (set cleanly `9 m` behind the South fence `Y_fence ≈ -9854..-9873`!)
    for vx, vy, vw, vd, vfl, fmat in (
        (-15134.0, -9883.0, 22.0, 19.0, 7, p["abp_terra"]),
        (-15100.0, -9890.0, 21.5, 18.5, 7, p["abp_brown"]),
        (-15054.0, -9898.5, 22.0, 19.0, 8, p["abp_terra"]),
        (-15022.0, -9904.5, 21.0, 18.5, 7, p["abp_brown"]),
        (-15122.0, -9928.0, 23.0, 20.0, 8, p["abp_brown"]),
        (-15072.0, -9936.0, 23.0, 20.0, 7, p["abp_terra"]),
        (-15026.0, -9944.0, 22.0, 19.5, 8, p["abp_terra"]),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, yaw_deg=-11.0, crown_h=2.2, frame_mat=fmat)
