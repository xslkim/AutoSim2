"""BJ10 F04 `fengtai-abp` landmarks — Five distinct tectonic facade families, deep recessed ground-floor lobbies & upgraded guardhouses.

Key BJ10 Revisions (`docs/parallel/BJ10.md` & `outputs/beijing_local/BJ09/acceptance.md`, checked against `BD_004 F04-AB-F/R` `2019-02` & `S18_facade` `2016-01`):
  1. Breaks BJ09's `80.2%` single-material facade dominance by modeling **5 distinct architectural & curtain-wall families**
     across the ABP headquarters villas — differentiated simultaneously by **ground-floor entrance recess depth (`1.6 .. 3.3 m`)**,
     **curtain-wall mullion bay rhythm (`1.85 m` vertical fins / `2.75 m` punched granite / `3.35 m` travertine grid / `3.95 m` bronze transoms)**,
     **cladding & glazing roughness/metallicity**, **upper terrace/penthouse geometry**, and **ground-floor uses**
     (corporate colonnade lobby, tech finance center, campus cafe/bakery, showroom hall, and retail displays):
       - `travertine`: Warm travertine stone piers (`rough=0.68`) + blue-slate low-E glass (`#3c5058`, `rough=0.09`), `3.35 m` grid, `2.6 m` recessed stone portal lobby.
       - `terracotta`: Matte terracotta-red ceramic fins (`#7d4638`, `rough=0.58`) + narrow `1.85 m` vertical louvers + deep charcoal glass (`#28353f`, `rough=0.06`), `1.9 m` recessed cafe/retail arcade.
       - `bronze`: Anodized dark-bronze aluminum (`#4b3d35`, `rough=0.34, metal=0.38`) + `3.95 m` wide structural bays + silver-teal curtain glass (`#53666d`, `rough=0.05, metal=0.34`), `3.2 m` deep double-column corner lobby.
       - `granite`: Bush-hammered warm-grey granite (`#8b867e`, `rough=0.74`) + recessed Juliet balcony spandrels + neutral grey vision glass (`#34434d`, `rough=0.12`), `2.75 m` punched rhythm, `2.2 m` recessed service hall.
       - `charcoal_tower`: Dark-charcoal metallic frame (`#2f343b`, `rough=0.38, metal=0.46`) + smoky curtain glass (`#384852`, `rough=0.07`) with stepped upper corner terraces (`ISEP 三融` 9F landmark).
  2. Avoids equidistant row cloning along `Route_01` and WNW Waihuan West Rd by staggering villa forecourt setbacks (`±2.4 m`),
     varying footprints, floor heights (`3.52 .. 3.78 m`), and building-number plaques (`7区1号楼` .. `8区16号楼`).
  3. Upgrades campus guardhouses (`门岗`) with stone-and-glass security booths, dual entry/exit barrier arms, LPR camera
     pillars, pedestrian access turnstile gates, illuminated campus totems, and the `F04-AB-F` freestanding red `永和大王`
     menu lightbox in front of the NE corner white-stone pavilion (preserving `0 / 3` storefront display blockage).
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, interp_abp_wh_y, w2l


def _palette(ir):
    return {
        # Five distinct facade cladding & glazing families (varied hue, roughness & metallicity so no material > ~25%!)
        "stone_trav": ir.mat("ABP_L_TravertineStone", "#cbbda8", kind="stone", rough=0.68),
        "glass_trav": ir.mat("ABP_L_LowESlateGlass", "#3c5058", kind="facade_glass", rough=0.09, metal=0.22),
        "terra_clad": ir.mat("ABP_L_TerracottaCeramic", "#7d4638", kind="stone", rough=0.58),
        "terra_fin": ir.mat("ABP_L_TerracottaFin", "#945746", kind="plain", rough=0.54),
        "glass_terra": ir.mat("ABP_L_DeepCharcoalGlass", "#28353f", kind="facade_glass", rough=0.06, metal=0.28),
        "bronze_alu": ir.mat("ABP_L_AnodizedBronze", "#4b3d35", kind="metal", rough=0.34, metal=0.38),
        "glass_bronze": ir.mat("ABP_L_SilverTealGlass", "#53666d", kind="facade_glass", rough=0.05, metal=0.34),
        "granite_grey": ir.mat("ABP_L_WarmGreyGranite", "#8b867e", kind="stone", rough=0.74),
        "glass_granite": ir.mat("ABP_L_NeutralGreyGlass", "#34434d", kind="facade_glass", rough=0.12, metal=0.18),
        "charcoal_metal": ir.mat("ABP_L_CharcoalFrame", "#2f343b", kind="metal", rough=0.38, metal=0.46),
        "glass_tower": ir.mat("ABP_L_SmokyTowerGlass", "#384852", kind="facade_glass", rough=0.07, metal=0.30),
        # Shared trim, ground-floor lobby & street-furniture materials
        "abp_brown_lt": ir.mat("ABP_L_WarmTaupe", "#78665b", kind="plain", rough=0.62),
        "pav_white": ir.mat("ABP_L_PavilionWhite", "#e4e5e7", kind="stone", rough=0.55),
        "abp_mullion": ir.mat("ABP_L_DarkMullion", "#26292e", kind="metal", rough=0.40, metal=0.48),
        "abp_silver": ir.mat("ABP_L_SilverTrim", "#b8bdc2", kind="metal", rough=0.32, metal=0.60),
        "plinth_stone": ir.mat("ABP_L_PlinthStone", "#54524e", kind="stone", rough=0.78),
        "totem_red": ir.mat("ABP_L_TotemRed", "#bc2622", kind="paint", rough=0.36),
        "sign_amber": ir.mat("ABP_L_SignAmber", "#d89422", kind="paint", rough=0.40),
        "canopy_white": ir.mat("ABP_L_CanopyWhite", "#eaebe6", kind="paint", rough=0.38),
        "cafe_timber": ir.mat("ABP_L_CafeWarmTimber", "#8a5a3c", kind="plain", rough=0.64),
        "bank_navy": ir.mat("ABP_L_FinanceNavy", "#1f3f68", kind="paint", rough=0.38),
        "badge_green": ir.mat("ABP_L_BadgeGreen", "#266e4e", kind="paint", rough=0.42),
        "sign_blue": ir.mat("ABP_L_RoofSignBlue", "#22589c", kind="paint", rough=0.40),
        "wood_slat": ir.mat("ABP_L_WoodScreen", "#7a5038", kind="plain", rough=0.68),
        "hoard_white": ir.mat("ABP_L_HoardWhite", "#dfe3e8", kind="plain", rough=0.58),
        "hoard_blue": ir.mat("ABP_L_HoardGraphicBlue", "#4a6c96", kind="paint", rough=0.52),
        "gift_green": ir.mat("ABP_L_GiftBoxGreen", "#378f3d", kind="paint", rough=0.42),
        "gift_gold": ir.mat("ABP_L_GiftRibbonGold", "#dfb234", kind="paint", rough=0.38),
        "boom_yellow": ir.mat("ABP_L_BoomYellow", "#dfb028", kind="paint", rough=0.44),
        "lobby_glass": ir.mat("ABP_L_LobbyClearGlass", "#465d6a", kind="glass", rough=0.06),
        "lobby_wall": ir.mat("ABP_L_LobbyWall", "#383430", kind="plain", rough=0.76),
        "lobby_light": ir.mat("ABP_L_LobbyLight", "#f3e2c3", kind="plain", rough=0.36, emit=0.50),
        "lobby_shelf": ir.mat("ABP_L_LobbyDesk", "#c8c0b2", kind="plain", rough=0.60),
    }


ARCHETYPES = ("travertine", "terracotta", "bronze", "granite", "charcoal_tower")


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
    style: str = "bronze",
    yaw_deg: float = -26.0,
    crown_h: float = 2.6,
    fh: float = 3.65,
    ground_use: str = "lobby",
    bldg_no: str = "",
    roof_sign: str = "",
    sign_mat: int | None = None,
    white_header_band: bool = False,
    with_badge: bool = False,
    with_ext_stair: bool = False,
    shop_base: int = 0,
) -> None:
    """Tectonically differentiated ABP headquarters villa with varied recess depth, mullion grid & ground-floor program."""
    b = root.child((*w2l(wx_c, wy_c), 0.0), math.radians(yaw_deg))
    if style == "travertine":
        clad_m, glass_m, trim_m = p["stone_trav"], p["glass_trav"], p["abp_mullion"]
        bay_w, recess_d, canopy_proj, mullion_w = 3.35, 2.55, 2.05, 0.34
    elif style == "terracotta":
        clad_m, glass_m, trim_m = p["terra_clad"], p["glass_terra"], p["terra_fin"]
        bay_w, recess_d, canopy_proj, mullion_w = 1.88, 1.85, 1.65, 0.20
    elif style == "granite":
        clad_m, glass_m, trim_m = p["granite_grey"], p["glass_granite"], p["abp_silver"]
        bay_w, recess_d, canopy_proj, mullion_w = 2.75, 2.20, 1.80, 0.42
    elif style == "charcoal_tower":
        clad_m, glass_m, trim_m = p["charcoal_metal"], p["glass_tower"], p["abp_silver"]
        bay_w, recess_d, canopy_proj, mullion_w = 3.10, 2.80, 2.30, 0.22
    else:  # "bronze"
        clad_m, glass_m, trim_m = p["bronze_alu"], p["glass_bronze"], p["abp_silver"]
        bay_w, recess_d, canopy_proj, mullion_w = 3.95, 3.15, 2.35, 0.16

    z_1f = 4.35 if ground_use in ("lobby", "finance") else 4.10
    z_top = z_1f + (n_floors - 1) * fh
    hx, hy = 0.5 * w_x, 0.5 * d_y

    # Stepped granite podium plinth + front entrance steps
    b.box((0.0, 0.0, 0.24), (w_x + 0.44, d_y + 0.44, 0.48), p["plinth_stone"])
    b.box((0.0, -hy - 0.38, 0.15), (0.44 * w_x, 0.85, 0.28), p["stone_trav"])

    if shop_base > 0:
        # Preserve exact clear `storefront_display` sightlines (`0 / 3` blocked!)
        b.box((0.0, 1.60, 0.5 * (0.48 + z_1f)), (w_x - 0.6, d_y - 3.4, z_1f - 0.48), p["lobby_wall"])
        b.box((0.0, 0.0, z_1f - 0.18), (w_x, d_y, 0.36), clad_m)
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
        # Deep sculpted 1F recessed entrance arcade (`recess_d = 1.85 .. 3.15 m`) + warm illuminated lobby interior + varied use fascia!
        b.box((0.0, 0.5 * recess_d, 0.5 * (0.48 + z_1f)), (w_x - 1.30, d_y - recess_d - 0.60, z_1f - 0.48), p["lobby_wall"])
        # Glazed ground-floor lobby curtain wall recessed `recess_d` behind front facade plane (`-hy + recess_d`)
        y_gl = -hy + recess_d - 0.25
        b.box((0.0, y_gl, 0.5 * (0.48 + z_1f - 0.25)), (0.72 * w_x, 0.12, z_1f - 0.82), p["lobby_glass"])
        # Warm glowing lobby ceiling soffit & reception backdrop + protruding vestibule airlock
        b.box((0.0, -hy + 0.5 * recess_d, z_1f - 0.30), (0.52 * w_x, recess_d - 0.20, 0.08), p["lobby_light"])
        b.box((0.0, y_gl - 0.45, 1.55), (3.20, 0.90, 2.25), p["lobby_glass"])
        b.box((0.0, y_gl - 0.91, 1.55), (0.14, 0.08, 2.25), p["abp_silver"])
        # Cantilevered entrance canopy (`canopy_proj = 1.65 .. 2.35 m`) + program-specific fascia
        if ground_use == "cafe":
            b.box((0.0, -hy - 0.5 * canopy_proj + 0.2, z_1f - 0.48), (0.52 * w_x, canopy_proj, 0.34), p["cafe_timber"])
            b.box((-0.24 * w_x, -hy - 0.35, 0.72), (1.45, 0.55, 0.52), p["terra_clad"])
            b.box((0.24 * w_x, -hy - 0.35, 0.72), (1.45, 0.55, 0.52), p["terra_clad"])
        elif ground_use == "finance":
            b.box((0.0, -hy - 0.5 * canopy_proj + 0.2, z_1f - 0.44), (0.56 * w_x, canopy_proj, 0.42), p["bank_navy"])
            b.box((0.0, -hy - canopy_proj + 0.22, z_1f - 0.44), (0.56 * w_x, 0.06, 0.14), p["abp_silver"])
        elif ground_use == "showroom":
            b.box((0.0, -hy - 0.5 * canopy_proj + 0.2, z_1f - 0.42), (0.62 * w_x, canopy_proj, 0.26), p["canopy_white"])
            b.box((0.18 * w_x, y_gl + 0.35, 1.40), (3.6, 0.35, 1.50), p["lobby_light"])
        else:  # Corporate flagship lobby
            b.box((0.0, -hy - 0.5 * canopy_proj + 0.2, z_1f - 0.40), (0.48 * w_x, canopy_proj, 0.28), p["abp_mullion"])
            b.box((0.0, -hy - canopy_proj + 0.24, z_1f - 0.40), (0.48 * w_x, 0.08, 0.10), p["abp_silver"])
            for cx_rod in (-0.18 * w_x, 0.18 * w_x):
                b.beam((cx_rod, -hy + 0.05, z_1f + 0.65), (cx_rod, -hy - canopy_proj + 0.45, z_1f - 0.28), 0.04, 0.04, p["abp_silver"])

    # Freestanding ground-to-roof structural perimeter piers
    pier_xs = (-1.0, -0.46, 0.46, 1.0) if style in ("bronze", "travertine") else (-1.0, -0.34, 0.34, 1.0)
    pier_sz = 1.08 if style in ("travertine", "granite") else 0.84
    for sx in pier_xs:
        for sy in (-1.0, 1.0):
            b.box((sx * (hx - 0.48), sy * (hy - 0.48), 0.5 * z_top), (pier_sz, pier_sz, z_top), clad_m)

    # Freestanding corporate building-number plaque (`楼栋号牌`, e.g., `7区 1号楼`) beside front steps
    if bldg_no:
        b.box((-hx + 1.65, -hy - 0.65, 1.15), (0.72, 0.22, 1.85), p["abp_mullion"])
        b.box((-hx + 1.65, -hy - 0.77, 1.68), (0.68, 0.04, 0.52), p["totem_red"])
        b.text_3d(bldg_no, (-hx + 1.65, -hy - 0.80, 1.68), 0.20, p["canopy_white"], local_yaw=0.0, max_width=0.60, bold=True, depth=0.02)

    # Upper curtain-wall body & tectonic articulation
    if style == "charcoal_tower" and n_floors >= 8:
        z_mid = z_1f + (n_floors - 3) * fh
        b.box((0.0, 0.0, 0.5 * (z_1f + z_mid)), (w_x - 0.28, d_y - 0.28, z_mid - z_1f), glass_m)
        b.box((0.08 * w_x, 0.06 * d_y, 0.5 * (z_mid + z_top)), (0.84 * w_x, 0.88 * d_y, z_top - z_mid), glass_m)
        b.box((-0.42 * w_x, -0.42 * d_y, z_mid + 0.55), (0.16 * w_x, 0.16 * d_y, 1.10), clad_m)
    else:
        b.box((0.0, 0.0, 0.5 * (z_1f + z_top)), (w_x - 0.30, d_y - 0.30, z_top - z_1f), glass_m)

    for fi in range(n_floors):
        fz = z_1f + fi * fh
        sp_h = (1.12 if style in ("travertine", "granite") else 0.72) if fi < n_floors - 1 else 1.05
        b.box((0.0, 0.0, min(z_top - 0.30, fz)), (w_x + 0.18, d_y + 0.18, sp_h), clad_m)
        b.box((0.0, 0.0, min(z_top - 0.08, fz + 0.5 * sp_h + 0.05)), (w_x + 0.24, d_y + 0.24, 0.09), trim_m)
        if style == "granite" and 0 < fi < n_floors - 1 and fi % 2 == 1:
            # Recessed dark-railed Juliet balcony band on granite villas
            b.box((0.0, -hy - 0.22, fz + 0.52), (0.46 * w_x, 0.36, 0.96), p["abp_mullion"])

    n_mx = max(3, int(w_x / bay_w))
    fin_d = 0.34 if style == "terracotta" else 0.10
    for km in range(1, n_mx):
        mx = -hx + km * (w_x / n_mx)
        b.box((mx, 0.0, 0.5 * (z_1f + z_top)), (mullion_w, d_y + fin_d, z_top - z_1f), clad_m if style in ("travertine", "granite") else trim_m)
    n_my = max(3, int(d_y / bay_w))
    for km in range(1, n_my):
        my = -hy + km * (d_y / n_my)
        b.box((0.0, my, 0.5 * (z_1f + z_top)), (w_x + fin_d, mullion_w, z_top - z_1f), clad_m if style in ("travertine", "granite") else trim_m)

    if with_ext_stair:
        b.box((hx + 1.05, -0.15 * d_y, 0.5 * (z_top + 1.4)), (2.10, 4.20, z_top + 1.4), p["terra_clad"])
        for fi in range(1, n_floors):
            b.box((hx + 2.12, -0.15 * d_y, z_1f + fi * fh - 1.2), (0.08, 3.20, 1.10), p["glass_terra"])

    # Varied rooftop penthouse & crown massing
    b.box((-0.14 * w_x, 0.05 * d_y, z_top + 0.5 * crown_h), (0.48 * w_x, 0.46 * d_y, crown_h), clad_m)
    b.box((0.20 * w_x, 0.12 * d_y, z_top + 0.35 * crown_h), (0.26 * w_x, 0.32 * d_y, 0.7 * crown_h), trim_m)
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
    """1-story white-stone & dark-glass corner commercial pavilion (`永和大王` / `十秒到`) + freestanding red menu lightbox (`F04-AB-F & F04-AB-R`!)."""
    pv = root.child((*w2l(-15172.5, -9793.5), 0.15), math.radians(-26.0))
    pv.box((0.0, 0.0, 2.25), (15.6, 8.8, 4.50), p["pav_white"])
    pv.box((0.0, 0.0, 4.56), (16.1, 9.3, 0.24), p["abp_mullion"])
    pv.box((2.5, 1.2, 4.95), (4.8, 2.6, 0.58), p["abp_silver"])
    # Recessed south entrance vestibule + dark-mullion dining windows
    for kx in (-5.4, -2.4, 0.8, 4.4):
        pv.box((kx, -4.36, 1.72), (2.35, 0.14, 2.72), p["lobby_glass"])
        pv.box((kx - 1.20, -4.42, 1.75), (0.14, 0.20, 2.80), p["abp_mullion"])
    pv.box((-3.8, -4.52, 3.55), (6.4, 0.26, 0.90), p["totem_red"])
    pv.text_3d("永和大王", (-3.8, -4.68, 3.56), 0.48, p["canopy_white"], local_yaw=0.0, max_width=5.4, bold=True, depth=0.04)
    pv.box((3.8, -4.52, 3.52), (4.3, 0.26, 0.84), p["abp_mullion"])
    pv.text_3d("十秒到米线", (3.8, -4.68, 3.54), 0.40, p["sign_amber"], local_yaw=0.0, max_width=3.8, bold=True, depth=0.04)
    # Freestanding red & gold `永和大王` pedestal sign box right in front of the hedge (`F04-AB-F` center-right!)
    pv.box((-3.6, -5.85, 0.68), (1.15, 0.32, 1.18), p["totem_red"])
    pv.cylinder((-3.6, -6.02, 0.72), (-3.6, -6.06, 0.72), 0.34, p["sign_amber"], 12)


def _build_east_corridor_gate_and_fence(root, p, wx_gate: float, is_north: bool, x0: float, x1: float, title: str):
    """Upgraded ABP campus gatehouse (`门岗`): stone & glass guard booth, dual entry/exit barrier booms, LPR camera post, pedestrian gate & directory totem."""
    sgn = 1.0 if is_north else -1.0
    yc_g = interp_abp_wh_y(wx_gate) + sgn * 11.8
    # Timber-slat & travertine-capped campus name wall + pedestrian wicket gate
    _box_w(root, wx_gate - 7.8, wx_gate - 3.6, yc_g - 0.45, yc_g + 0.45, 0.14, 2.78, p["wood_slat"])
    _box_w(root, wx_gate - 8.0, wx_gate - 3.4, yc_g - 0.56, yc_g + 0.56, 2.78, 3.10, p["stone_trav"])
    tx_l, ty_l = w2l(wx_gate - 5.7, yc_g - sgn * 0.52)
    root.text_3d(title, (tx_l, ty_l, 1.78), 0.32, p["canopy_white"], local_yaw=(0.0 if is_north else math.pi), max_width=3.6, bold=True, depth=0.03)

    # Illuminated ABP corporate directory totem beside gate
    _box_w(root, wx_gate - 9.4, wx_gate - 8.4, yc_g - 0.28, yc_g + 0.28, 0.14, 3.45, p["abp_mullion"])
    _box_w(root, wx_gate - 9.42, wx_gate - 8.38, yc_g - 0.30, yc_g + 0.30, 2.82, 3.42, p["totem_red"])
    _box_w(root, wx_gate - 9.36, wx_gate - 8.44, yc_g - sgn * 0.31, yc_g - sgn * 0.27, 1.25, 2.55, p["lobby_light"])

    # Architectural stone & wrap-around glass guardhouse (`门岗保安亭`) + overhanging dark metal canopy
    _box_w(root, wx_gate + 3.7, wx_gate + 7.2, yc_g - 1.6, yc_g + 1.6, 0.14, 0.65, p["plinth_stone"])
    _box_w(root, wx_gate + 3.8, wx_gate + 7.1, yc_g - 1.5, yc_g + 1.5, 0.65, 3.18, p["stone_trav"])
    _box_w(root, wx_gate + 3.3, wx_gate + 7.6, yc_g - 1.9, yc_g + 1.9, 3.18, 3.50, p["abp_mullion"])
    _box_w(root, wx_gate + 3.72, wx_gate + 6.8, yc_g - sgn * 1.55, yc_g - sgn * 1.43, 0.92, 2.58, p["lobby_glass"])
    _box_w(root, wx_gate + 3.72, wx_gate + 3.84, yc_g - 1.35, yc_g + 1.35, 0.92, 2.58, p["lobby_glass"])
    _box_w(root, wx_gate + 4.4, wx_gate + 6.4, yc_g - 0.8, yc_g + 0.8, 2.85, 3.05, p["lobby_light"])

    # Center divider island with LPR license-plate camera post + dual entry/exit yellow barrier pedestals & red-white boom arms
    _box_w(root, wx_gate - 0.32, wx_gate + 0.32, yc_g - 1.4, yc_g + 1.4, 0.02, 0.20, p["plinth_stone"])
    _box_w(root, wx_gate - 0.12, wx_gate + 0.12, yc_g - sgn * 1.05, yc_g - sgn * 0.85, 0.20, 1.62, p["abp_mullion"])
    _box_w(root, wx_gate - 0.22, wx_gate + 0.22, yc_g - sgn * 1.15, yc_g - sgn * 0.80, 1.52, 1.72, p["abp_silver"])
    for bx_p, arm_x0, arm_x1 in ((wx_gate + 3.15, wx_gate + 0.35, wx_gate + 3.15), (wx_gate - 3.15, wx_gate - 3.15, wx_gate - 0.35)):
        _box_w(root, bx_p - 0.20, bx_p + 0.20, yc_g - 0.24, yc_g + 0.24, 0.02, 1.12, p["boom_yellow"])
        _box_w(root, arm_x0, arm_x1, yc_g - 0.05, yc_g + 0.05, 0.90, 0.99, p["totem_red"])

    x_cur = x0
    while x_cur + 5.5 <= x1:
        xm = x_cur + 2.75
        if abs(xm - wx_gate) < 8.6:
            x_cur += 5.5
            continue
        yf0 = interp_abp_wh_y(x_cur) + sgn * 11.6
        yf1 = interp_abp_wh_y(x_cur + 5.5) + sgn * 11.6
        ym_f = 0.5 * (yf0 + yf1)
        _box_w(root, x_cur - 0.24, x_cur + 0.24, yf0 - 0.24, yf0 + 0.24, 0.14, 2.05, p["stone_trav"])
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
    st.box((0.0, 3.2, 2.00), (14.5, 4.2, 3.90), p["glass_terra"])

    tx_l, ty_l = w2l(-15203.5, -9825.8)
    root.box((tx_l, ty_l, 4.15), (1.95, 0.65, 8.00), p["totem_red"], local_yaw=0.25)
    root.box((tx_l, ty_l, 6.25), (1.55, 0.72, 1.35), p["canopy_white"], local_yaw=0.25)

    # 9F stepped `ISEP 三融` dark-charcoal metallic tower + 7F `华夏幸福` travertine villa (`F04-AB-R` left-center!)
    _build_abp_hq_villa(root, p, -15232.0, -9795.0, 24.5, 23.0, n_floors=9, style="charcoal_tower", yaw_deg=-62.0, crown_h=3.4, fh=3.72, ground_use="lobby", bldg_no="6区1号", with_badge=True)
    _build_abp_hq_villa(root, p, -15246.0, -9843.0, 26.2, 22.4, n_floors=7, style="travertine", yaw_deg=-62.0, crown_h=2.4, fh=3.62, ground_use="finance", bldg_no="7区2号", roof_sign="华夏幸福", sign_mat=p["totem_red"])

    # West & SW Guangchang S 2nd Rd Street Wall (varied styles, footprints & ground-floor uses!)
    _build_abp_hq_villa(root, p, -15193.0, -9884.0, 25.0, 22.0, n_floors=7, style="granite", yaw_deg=-25.0, crown_h=2.2, fh=3.58, ground_use="cafe", bldg_no="8区1号")
    _build_abp_hq_villa(root, p, -15250.5, -9890.5, 24.8, 21.5, n_floors=7, style="terracotta", yaw_deg=-62.0, crown_h=2.5, fh=3.68, ground_use="lobby", bldg_no="7区5号")
    _build_abp_hq_villa(root, p, -15256.0, -9936.5, 26.4, 23.0, n_floors=8, style="bronze", yaw_deg=-62.0, crown_h=2.6, fh=3.64, ground_use="showroom")
    _build_abp_hq_villa(root, p, -15195.5, -9930.5, 24.2, 21.8, n_floors=7, style="travertine", yaw_deg=-25.0, crown_h=2.3, fh=3.55, ground_use="lobby")
    _build_abp_hq_villa(root, p, -15294.5, -9870.0, 25.4, 22.2, n_floors=7, style="granite", yaw_deg=-60.0, crown_h=2.3, fh=3.60, ground_use="finance")
    _build_abp_hq_villa(root, p, -15298.0, -9920.5, 24.8, 21.8, n_floors=8, style="terracotta", yaw_deg=-60.0, crown_h=2.5, fh=3.66, ground_use="lobby")

    # 2. Deep Waihuan West Rd WNW Corridor Street Wall (`S18_facade` & `F04-AB-R` center vista — staggered & varied!)
    wnw_specs = (
        (-15258.0, -9755.5, 24.2, 21.2, 7, "terracotta", 3.60, "cafe"),
        (-15299.0, -9730.5, 25.6, 22.4, 8, "travertine", 3.68, "lobby"),
        (-15341.0, -9707.2, 24.8, 21.6, 7, "granite", 3.55, "finance"),
        (-15403.5, -9669.0, 26.4, 23.0, 8, "bronze", 3.70, "showroom"),
        (-15455.0, -9641.2, 25.5, 22.5, 8, "terracotta", 3.62, "lobby"),
        (-15282.5, -9797.0, 24.0, 21.4, 7, "bronze", 3.58, "showroom"),
        (-15327.0, -9769.0, 25.4, 22.2, 7, "travertine", 3.65, "lobby"),
        (-15393.5, -9739.2, 26.0, 22.5, 8, "charcoal_tower", 3.72, "finance"),
        (-15447.5, -9705.2, 25.2, 22.0, 7, "granite", 3.56, "cafe"),
        (-15515.0, -9636.0, 33.5, 24.0, 8, "travertine", 3.68, "lobby"),
    )
    for vx, vy, vw, vd, vfl, vstyle, vfh, vuse in wnw_specs:
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, style=vstyle, yaw_deg=-59.0, crown_h=2.4, fh=vfh, ground_use=vuse)

    # 3. NE Corner Pavilion (`永和大王`, `F04-AB`), Courtyard Sculpture, Wood Screen & Upgraded Foreground Gate (`S18_facade`!)
    _build_ne_corner_retail_pavilion(root, p)

    gx_l, gy_l = w2l(-15183.0, -9804.8)
    root.box((gx_l, gy_l, 0.55), (4.20, 4.20, 0.76), p["gift_green"], local_yaw=0.28)
    for dx_g, dy_g in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)):
        root.box((gx_l + dx_g, gy_l + dy_g, 1.15), (1.25, 1.25, 0.68), p["gift_green"], local_yaw=0.15)
        root.box((gx_l + dx_g, gy_l + dy_g, 1.17), (1.29, 0.20, 0.71), p["gift_gold"], local_yaw=0.15)

    ws = root.child((*w2l(-15160.2, -9817.2), 0.15), math.radians(-18.0))
    ws.box((0.0, 0.0, 1.70), (13.2, 0.45, 3.40), p["wood_slat"])
    ws.box((0.0, 0.0, 3.45), (13.5, 0.58, 0.16), p["bronze_alu"])
    for ks in range(21):
        sx = -6.2 + ks * 0.62
        ws.box((sx, -0.24, 1.70), (0.14, 0.10, 3.32), p["bronze_alu"])
    ws.text_3d("总部基地 · 企业花园", (0.2, -0.32, 1.82), 0.46, p["canopy_white"], local_yaw=0.0, max_width=8.6, bold=True, depth=0.04)

    # Foreground right campus gatehouse (`S18_facade` right): upgraded wrap-around glass booth, LPR post & overhang roof
    for gx_p, gy_p in ((-15153.5, -9819.5), (-15145.2, -9821.2)):
        px_g, py_g = w2l(gx_p, gy_p)
        root.box((px_g, py_g, 1.88), (0.98, 0.98, 3.52), p["bronze_alu"], local_yaw=-0.20)
        root.box((px_g, py_g, 3.68), (1.14, 1.14, 0.18), p["abp_silver"], local_yaw=-0.20)
    kx_g, ky_g = w2l(-15151.8, -9816.2)
    root.box((kx_g, ky_g, 0.36), (2.25, 2.75, 0.44), p["plinth_stone"], local_yaw=-0.20)
    root.box((kx_g, ky_g, 1.56), (2.12, 2.62, 2.38), p["stone_trav"], local_yaw=-0.20)
    root.box((kx_g, ky_g, 2.86), (2.52, 3.05, 0.24), p["abp_mullion"], local_yaw=-0.20)
    root.box((kx_g + 0.10, ky_g - 0.12, 1.62), (2.18, 1.85, 1.38), p["lobby_glass"], local_yaw=-0.20)
    root.box((kx_g, ky_g, 2.62), (1.50, 1.80, 0.10), p["lobby_light"], local_yaw=-0.20)
    bx_g, by_g = w2l(-15150.4, -9818.2)
    root.box((bx_g, by_g, 0.58), (0.36, 0.36, 1.15), p["boom_yellow"], local_yaw=-0.20)
    root.beam((bx_g + 0.15, by_g - 0.03, 0.98), (bx_g + 4.10, by_g - 0.84, 1.02), 0.07, 0.09, p["totem_red"])
    lx_cam, ly_cam = w2l(-15150.9, -9819.1)
    root.box((lx_cam, ly_cam, 0.82), (0.18, 0.18, 1.48), p["abp_mullion"], local_yaw=-0.20)
    root.box((lx_cam, ly_cam, 1.58), (0.30, 0.26, 0.16), p["abp_silver"], local_yaw=-0.20)

    wh = root.child((*w2l(-15135.8, -9823.6), 0.15), math.radians(-11.2))
    wh.box((0.0, 0.0, 1.66), (18.8, 0.32, 3.32), p["hoard_white"])
    wh.box((0.0, -0.17, 2.52), (18.0, 0.04, 0.62), p["hoard_blue"])
    wh.text_3d("创新驱动 · 绿色科技园区", (0.0, -0.20, 1.52), 0.54, p["hoard_blue"], local_yaw=0.0, max_width=14.2, bold=True, depth=0.03)

    _build_abp_hq_villa(root, p, -15192.0, -9763.0, 22.2, 20.4, n_floors=7, style="terracotta", yaw_deg=-26.0, crown_h=2.5, fh=3.62, ground_use="cafe", bldg_no="5区3号")
    # Iconic NE corner 7F ABP villa with white corporate header band (`凤凰医疗集团` + blue emblem, `shop_base=1` preserved!)
    _build_abp_hq_villa(
        root, p, -15167.0, -9779.0, 21.0, 20.5, n_floors=7, style="bronze", yaw_deg=-26.0, crown_h=2.8, fh=3.65,
        with_ext_stair=True, white_header_band=True, roof_sign="凤凰医疗集团", sign_mat=p["totem_red"], shop_base=1,
    )
    _build_abp_hq_villa(root, p, -15139.0, -9797.0, 27.2, 22.8, n_floors=7, style="travertine", yaw_deg=-24.0, crown_h=2.4, fh=3.68, ground_use="finance", bldg_no="5区1号", roof_sign="ABP 总部大厦", sign_mat=p["sign_blue"])

    # North Guangchang S 2nd Rd street wall (`F04-AB-F` left & right perspectives up Guangchang S 2nd Rd!)
    for vx, vy, vw, vd, vfl, vst, vfh, vuse in (
        (-15148.5, -9726.0, 23.8, 20.6, 7, "granite", 3.58, "lobby"),
        (-15117.5, -9674.5, 24.4, 21.0, 8, "terracotta", 3.68, "showroom"),
        (-15192.5, -9711.5, 23.2, 20.2, 8, "travertine", 3.64, "finance"),
        (-15163.5, -9661.5, 24.0, 20.8, 7, "bronze", 3.56, "cafe"),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, style=vst, yaw_deg=-28.0, crown_h=2.4, fh=vfh, ground_use=vuse)

    # 4. Eastward Approach to X = -15000 Seam (`Route_01` — staggered setbacks, non-cloned footprints & 4 tectonic styles!)
    _build_east_corridor_gate_and_fence(root, p, -15096.0, True, -15124.0, -15006.0, "总部基地七区")
    _build_east_corridor_gate_and_fence(root, p, -15075.0, False, -15144.0, -15006.0, "总部基地八区")

    # North-east ABP matrix villas (staggered `Y` setbacks `9..11.5 m` behind North fence, distinct facade families & entrance depths!)
    for vx, vy, vw, vd, vfl, vst, vfh, vuse, bno, whdr, rsign in (
        (-15075.5, -9810.8, 20.6, 18.2, 7, "travertine", 3.66, "lobby", "7区8号", True, "中科软科技"),
        (-15074.5, -9769.5, 20.0, 18.0, 7, "granite", 3.58, "finance", "", False, ""),
        (-15047.0, -9817.2, 19.2, 17.4, 6, "terracotta", 3.72, "cafe", "7区9号", False, ""),
        (-15041.5, -9783.5, 22.4, 18.6, 8, "bronze", 3.62, "showroom", "", False, ""),
        (-15020.5, -9824.2, 19.8, 17.8, 7, "granite", 3.56, "finance", "7区10号", False, ""),
        (-15019.5, -9765.5, 19.5, 18.0, 6, "travertine", 3.60, "lobby", "", False, ""),
    ):
        _build_abp_hq_villa(
            root, p, vx, vy, vw, vd, n_floors=vfl, style=vst, yaw_deg=-11.0, crown_h=2.3, fh=vfh,
            ground_use=vuse, bldg_no=bno, white_header_band=whdr, roof_sign=rsign, sign_mat=p["totem_red"] if rsign else None,
        )

    # South-east ABP matrix villas (staggered setbacks & distinct facade families!)
    for vx, vy, vw, vd, vfl, vst, vfh, vuse, bno in (
        (-15134.5, -9883.5, 22.4, 19.2, 7, "terracotta", 3.65, "cafe", "8区3号"),
        (-15099.5, -9891.6, 21.2, 18.4, 7, "bronze", 3.58, "lobby", "8区5号"),
        (-15053.5, -9897.8, 22.6, 19.4, 8, "travertine", 3.70, "finance", "8区6号"),
        (-15021.5, -9905.4, 20.8, 18.2, 7, "granite", 3.55, "showroom", "8区8号"),
        (-15122.0, -9928.5, 23.2, 20.0, 8, "charcoal_tower", 3.68, "lobby", ""),
        (-15071.5, -9936.5, 22.8, 19.8, 7, "travertine", 3.60, "finance", ""),
        (-15025.5, -9944.5, 21.8, 19.2, 8, "terracotta", 3.64, "lobby", ""),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, style=vst, yaw_deg=-11.0, crown_h=2.3, fh=vfh, ground_use=vuse, bldg_no=bno)
