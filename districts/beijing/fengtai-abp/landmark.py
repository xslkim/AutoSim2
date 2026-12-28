"""ABP (丰台总部基地) Detached 6-9 Story Corporate Headquarters Matrix & Entry Courtyards for F04 `fengtai-abp`.

Directly calibrated from `S18_facade` (`2016-01-10`, eye `(-15130.5, -9834.6)`, heading `285.96 deg`) & `source.sqlite`:
  1. Left-Center Intersection Corner (`X in [-15262, -15198], Y in [-9865, -9780]`):
     - Single-story glazed service/gas station canopy (`单层白色红边雨篷`) + tall bright-red vertical monolith totem (`红色高立牌`, `Z = 7.8 m`).
     - Twin 7-story & 9-story ABP detached brown-aluminum & reflective-glass corporate headquarters cubes (`左一 7 层顶牌独栋` &
       `中左 9 层高耸独栋总部楼` with penthouse crown badge & ground-floor recessed colonnade).
  2. Right-Center & Far-Right Campus Frontage (`X in [-15228, -15132], Y in [-9821, -9738]`):
     - Landscaped North Entry Courtyard with conical evergreen landmark tree on stacked green gift-box plinths (`锥形常绿树与绿盒基座`),
       warm vertical wood-slat compound screen wall (`木格栅入户景墙`), and white graphic boundary hoarding (`白色文化围挡`).
     - Twin 7-story ABP brown-terracotta & glass detached headquarters buildings (`右中双拼退台 7 层独栋` with external stair core &
       `右前切角 7 层总部楼` with rooftop red/blue sign frames and 3 `storefront.display(..., clear_depth=2.20)` enterprise lobby bays).
  3. Eastern & Western ABP Matrix Campus Villas (`w365300137`, `w365300139`, `w365300135`, `w365300130`, `w365300131`, etc.)
     continuing cleanly to the `X = -15000.0` East seam without encroaching on Waihuan West Rd.
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, w2l


def _palette(ir):
    return {
        "abp_brown": ir.mat("ABP_L_BrownAlu", "#584840", kind="metal", rough=0.46, metal=0.22),
        "abp_brown_lt": ir.mat("ABP_L_WarmTaupe", "#78665b", kind="plain", rough=0.62),
        "abp_mullion": ir.mat("ABP_L_DarkMullion", "#2e3034", kind="metal", rough=0.38, metal=0.48),
        "abp_silver": ir.mat("ABP_L_SilverTrim", "#b8BDC2", kind="metal", rough=0.35, metal=0.58),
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
        "lobby_glass": ir.mat("ABP_L_LobbyClearGlass", "#415662", kind="glass", rough=0.07),
        "lobby_wall": ir.mat("ABP_L_LobbyWall", "#363330", kind="plain", rough=0.78),
        "lobby_light": ir.mat("ABP_L_LobbyLight", "#f2e1c2", kind="plain", rough=0.38, emit=0.52),
        "lobby_shelf": ir.mat("ABP_L_LobbyDesk", "#c6beb0", kind="plain", rough=0.62),
    }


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
    roof_sign: str = "",
    sign_mat: int | None = None,
    with_badge: bool = False,
    shop_base: int = 0,
) -> None:
    """Build one rotated 6-9 story ABP detached brown-aluminum & gridded-glass corporate headquarters villa."""
    b = root.child((*w2l(wx_c, wy_c), 0.0), math.radians(yaw_deg))
    fh = 3.65
    z_1f = 4.20
    z_top = z_1f + (n_floors - 1) * fh
    hx, hy = 0.5 * w_x, 0.5 * d_y

    # Plinth & Ground-floor recessed colonnade
    b.box((0.0, 0.0, 0.25), (w_x + 0.4, d_y + 0.4, 0.50), p["plinth_stone"])
    if shop_base > 0:
        # 3 Enterprise ground-floor lobby/showroom bays facing South (-Y in villa frame) with >= 2.6 m clear interior depth!
        b.box((0.0, 1.60, 0.5 * (0.50 + z_1f)), (w_x - 0.6, d_y - 3.4, z_1f - 0.50), p["lobby_wall"])
        b.box((0.0, 0.0, z_1f - 0.18), (w_x, d_y, 0.36), p["abp_brown"])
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

    # Corner & colonnade brown-aluminum piers (`首层退进柱廊与转角棕褐方柱`)
    for sx in (-1.0, -0.33, 0.33, 1.0):
        for sy in (-1.0, 1.0):
            b.box((sx * (hx - 0.45), sy * (hy - 0.45), 0.5 * z_top), (0.90, 0.90, z_top), p["abp_brown"])

    # Main gridded reflective glass body (`Z = z_1f .. z_top`) + warm brown horizontal spandrel bands & vertical mullions
    b.box((0.0, 0.0, 0.5 * (z_1f + z_top)), (w_x - 0.30, d_y - 0.30, z_top - z_1f), p["abp_glass"])
    for fi in range(n_floors):
        fz = z_1f + fi * fh
        bh_sp = 0.95 if fi == n_floors - 1 else 0.62
        b.box((0.0, 0.0, min(z_top - 0.3, fz)), (w_x + 0.12, d_y + 0.12, bh_sp), p["abp_brown"])
        b.box((0.0, 0.0, min(z_top - 0.1, fz + 0.32)), (w_x + 0.18, d_y + 0.18, 0.10), p["abp_silver"])

    n_mx = max(4, int(w_x / 2.6))
    for km in range(1, n_mx):
        mx = -hx + km * (w_x / n_mx)
        b.box((mx, 0.0, 0.5 * (z_1f + z_top)), (0.14, d_y + 0.06, z_top - z_1f), p["abp_mullion"])
    n_my = max(4, int(d_y / 2.6))
    for km in range(1, n_my):
        my = -hy + km * (d_y / n_my)
        b.box((0.0, my, 0.5 * (z_1f + z_top)), (w_x + 0.06, 0.14, z_top - z_1f), p["abp_mullion"])

    # Stepped Rooftop Mechanical Penthouse / Corporate Badge Crown (`S18_facade` distinctive stepped brown crowns!)
    b.box((-0.14 * w_x, 0.05 * d_y, z_top + 0.5 * crown_h), (0.48 * w_x, 0.46 * d_y, crown_h), p["abp_brown_lt"])
    b.box((0.20 * w_x, 0.12 * d_y, z_top + 0.35 * crown_h), (0.28 * w_x, 0.34 * d_y, 0.7 * crown_h), p["abp_brown"])
    if with_badge:
        b.box((-0.26 * w_x, -0.18 * d_y - 0.08, z_top + 0.52 * crown_h), (3.2, 0.18, 0.85 * crown_h), p["canopy_white"])
        b.cylinder((-0.26 * w_x, -0.18 * d_y - 0.20, z_top + 0.65 * crown_h), (-0.26 * w_x, -0.18 * d_y - 0.26, z_top + 0.65 * crown_h), 0.65, p["badge_green"], 12)

    if roof_sign and sign_mat is not None:
        # Rooftop open steel lattice frame & corporate channel-letter sign (`S18_facade` left & far-right rooftops!)
        b.box((0.0, -hy + 0.25, z_top + 1.05), (0.72 * w_x, 0.14, 1.65), p["abp_mullion"])
        b.text_3d(roof_sign, (0.0, -hy + 0.12, z_top + 1.08), 1.05, sign_mat, local_yaw=0.0, max_width=0.68 * w_x, bold=True, depth=0.07)


def build_landmark(ir, root) -> None:
    p = _palette(ir)

    # =========================================================================
    # 1. WEST / LEFT-CENTER INTERSECTION CLUSTER (`S18_facade` left & center-left!)
    # =========================================================================
    # A. Single-story Petrol / Service Station Canopy + Bright-Red Vertical Monolith Totem (`(-15206, -9828)`, `S18_facade` center-left!)
    st = root.child((*w2l(-15216.0, -9834.0), 0.0), math.radians(-22.0))
    st.box((0.0, 0.0, 4.45), (18.5, 10.5, 0.68), p["canopy_white"])
    st.box((0.0, 0.0, 4.66), (18.7, 10.7, 0.22), p["totem_red"])
    for cx_p in (-7.2, -2.4, 2.4, 7.2):
        st.cylinder((cx_p, -3.8, 0.0), (cx_p, -3.8, 4.15), 0.22, p["canopy_white"], 10)
    st.box((0.0, 3.2, 2.05), (14.5, 4.2, 3.90), p["abp_glass_dk"])
    # Tall Bright-Red Vertical Monolith Sign Totem at street corner (`(-15203.5, -9825.8)`, `Z = 0.15..8.15 m`)!
    tx_l, ty_l = w2l(-15203.5, -9825.8)
    root.box((tx_l, ty_l, 4.15), (1.95, 0.65, 8.00), p["totem_red"], local_yaw=0.25)
    root.box((tx_l, ty_l, 6.25), (1.55, 0.72, 1.35), p["canopy_white"], local_yaw=0.25)

    # B. Center-Left 9-Story Tall ABP Detached Headquarters Tower (`(-15226, -9794)`, `S18_facade` tallest left-center tower!)
    _build_abp_hq_villa(root, p, -15230.0, -9796.0, 24.5, 23.0, n_floors=9, yaw_deg=-62.0, crown_h=3.4, with_badge=True)

    # C. Left 7-Story Detached ABP Headquarters Villa (`(-15242, -9838)`, `S18_facade` left tower behind canopy with red rooftop letters!)
    _build_abp_hq_villa(root, p, -15244.0, -9842.0, 26.0, 22.5, n_floors=7, yaw_deg=-62.0, crown_h=2.4, roof_sign="总部科创中心", sign_mat=p["totem_red"])

    # D. Far-Left South-West ABP Villa (`(-15192, -9876)`, glimpsed through foreground winter branches on far-left of `S18_facade`!)
    _build_abp_hq_villa(root, p, -15190.0, -9880.0, 25.0, 22.0, n_floors=7, yaw_deg=-25.0, crown_h=2.2)

    # E. Distant WNW Receding ABP Avenue Villas along Waihuan West Rd (`(-15295, -9752)` & `(-15345, -9718)`, closing `S18_facade` center vista!)
    _build_abp_hq_villa(root, p, -15292.0, -9752.0, 25.0, 22.0, n_floors=7, yaw_deg=-58.0, crown_h=2.4)
    _build_abp_hq_villa(root, p, -15348.0, -9714.0, 26.0, 24.0, n_floors=8, yaw_deg=-58.0, crown_h=2.6)
    _build_abp_hq_villa(root, p, -15315.0, -9786.0, 24.0, 22.0, n_floors=7, yaw_deg=-58.0, crown_h=2.2)

    # =========================================================================
    # 2. RIGHT-CENTER & FAR-RIGHT ABP HEADQUARTERS & ENTRY COURTYARD (`S18_facade` right half!)
    # =========================================================================
    # A. North Entry Courtyard Stacked Green Gift-Box Pedestal (`(-15182.5, -9805.2)`, `S18_facade` right-center green plaza landmark!)
    gx_l, gy_l = w2l(-15182.5, -9805.2)
    root.box((gx_l, gy_l, 0.55), (4.60, 4.60, 0.80), p["gift_green"], local_yaw=0.28)
    for dx_g, dy_g in ((-1.4, -1.4), (1.4, -1.4), (-1.4, 1.4), (1.4, 1.4)):
        root.box((gx_l + dx_g, gy_l + dy_g, 1.18), (1.35, 1.35, 0.72), p["gift_green"], local_yaw=0.15)
        root.box((gx_l + dx_g, gy_l + dy_g, 1.20), (1.39, 0.22, 0.75), p["gift_gold"], local_yaw=0.15)
    # White vertical plaza lightbox column directly behind conical topiary tree
    root.box((gx_l + 0.8, gy_l + 2.4, 2.65), (1.45, 0.85, 4.80), p["canopy_white"], local_yaw=0.28)
    root.box((gx_l + 0.8, gy_l + 2.4, 3.85), (1.49, 0.89, 1.10), p["totem_red"], local_yaw=0.28)

    # B. Warm Vertical Wood-Slat Compound Screen Wall + White Cultural Hoarding (`(-15165..-15126, -9821)`, `S18_facade` right foreground!)
    ws = root.child((*w2l(-15158.0, -9816.8), 0.15), math.radians(-20.0))
    ws.box((0.0, 0.0, 1.72), (13.6, 0.45, 3.44), p["wood_slat"])
    ws.box((0.0, 0.0, 3.48), (13.9, 0.58, 0.16), p["abp_brown"])
    for ks in range(22):
        sx = -6.5 + ks * 0.62
        ws.box((sx, -0.24, 1.72), (0.14, 0.10, 3.36), p["abp_brown"])
    ws.text_3d("总部基地 · 企业花园", (0.2, -0.32, 1.85), 0.48, p["canopy_white"], local_yaw=0.0, max_width=8.6, bold=True, depth=0.04)

    wh = root.child((*w2l(-15140.5, -9822.2), 0.15), math.radians(-12.0))
    wh.box((0.0, 0.0, 1.68), (18.5, 0.32, 3.36), p["hoard_white"])
    wh.box((0.0, -0.17, 2.55), (17.6, 0.04, 0.65), p["hoard_blue"])
    wh.text_3d("创新驱动 · 绿色科技园区", (0.0, -0.20, 1.55), 0.58, p["hoard_blue"], local_yaw=0.0, max_width=14.0, bold=True, depth=0.03)

    # C. Right-Center Twin-Wing 7-Story ABP Brown Detached Headquarters Building (`(-15182, -9772)`, behind conical tree in `S18_facade`!)
    _build_abp_hq_villa(root, p, -15188.0, -9768.0, 22.0, 20.5, n_floors=7, yaw_deg=-26.0, crown_h=2.5)
    _build_abp_hq_villa(root, p, -15167.0, -9779.0, 21.0, 20.5, n_floors=7, yaw_deg=-26.0, crown_h=2.5, shop_base=1)

    # D. Far-Right Prominent 7-Story Corner ABP Headquarters Building (`(-15140, -9796)`, matching OSM `w365300137` zone with rooftop red/blue signs!)
    _build_abp_hq_villa(root, p, -15139.0, -9799.0, 27.5, 23.5, n_floors=7, yaw_deg=-24.0, crown_h=2.4, roof_sign="ABP 总部大厦", sign_mat=p["sign_blue"])

    # =========================================================================
    # 3. EASTERN ABP MATRIX VILLAS (`X in [-15095, -15018]`, OSM `w365300139/135/130/131/133/132`)
    # =========================================================================
    for vx, vy, vw, vd, vfl in (
        (-15075.0, -9820.0, 20.0, 18.0, 7),
        (-15075.0, -9774.0, 20.0, 18.0, 7),
        (-15052.0, -9830.0, 18.5, 17.0, 6),
        (-15041.0, -9791.0, 22.0, 18.5, 7),
        (-15034.0, -9759.0, 20.0, 18.0, 7),
        (-15017.0, -9769.0, 19.5, 18.0, 6),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, yaw_deg=-28.0, crown_h=2.0)
