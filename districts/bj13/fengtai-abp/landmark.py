"""BJ12 F04 `fengtai-abp` landmarks — `BD_008 F04-QT` 2-storey recessed colonnades, stone lions, black-white booths & directory signs.

Key BJ12 Revisions (`docs/parallel/BJ12-work.md`, `BD_008 F04-QT-F/R`, `BJ12_F04_01`, `BJ11_F04_01`, `BJ11_F04_02`):
  1. Upgrades `_build_abp_hq_villa` ground-and-second-floor (`1F–2F`) entrance architecture per `BD_008 F04-QT-F/R`:
     - Prominent two-storey square structural corner & portal columns (`两层通高门厅方柱`), deep recessed double-height
       lobby colonnade (`内凹门厅`) with festive red soffit lanterns, 3-step granite entrance stairway (`三级门前台阶`),
       and a pair of sculpted white marble/stone guardian lions on carved pedestals (`成对白石狮`) flanking the lobby!
     - Preserves all 5 distinct architectural & curtain-wall material families and all `3` clear `storefront_display` bays
       on `凤凰医疗集团` (`shop_base = 1`, `blocked = 0`).
  2. Sets `5区1号` (`ABP 总部大厦`) at `(-15136.2, -9790.5)`, `7区8号` at `(-15075.5, -9806.5)`, and Zone 8 first-row
     villas (`8区3号` `-9895.0`, `8区6号` `(-15055.0, -9906.5)`) with authentic `~18–20 m` forecourt depth so the complete
     `5.4–6.0 m` internal vehicular circulation loop (`前场环道`) cleanly separates the outer perpendicular visitor stalls
     from every lobby stairway, white stone lion, and square column (`BJ12_F04_01`, `BJ11_F04_01`, `BJ11_F04_02`).
  3. Models the `BD_008 F04-QT` forecourt gate fixtures at both Zone 5 entrances (Waihuan throat & `广场南二路` `GC_S2` throat):
     - Modern black-and-white geometric sentry pavilion (`黑白现代岗亭`) with crisp overhanging white flat roof slab,
       dark-grey barrier gate housing & boom (`深灰道闸`), wide blue-and-white campus visitor directory signboard
       (`蓝白导视横牌`), and low dark-granite corporate nameplate landscape wall (`黑石企业景墙` in `F04-QT-R`).
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import OX, OY, interp_abp_wh_y, w2l


def _palette(ir):
    return {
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
        "abp_brown_lt": ir.mat("ABP_L_WarmTaupe", "#78665b", kind="plain", rough=0.62),
        "pav_white": ir.mat("ABP_L_PavilionWhite", "#e6e8ea", kind="stone", rough=0.52),
        "booth_black": ir.mat("ABP_L_BoothMatteBlack", "#1f2226", kind="metal", rough=0.44, metal=0.36),
        "gate_dark_grey": ir.mat("ABP_L_BarrierDarkGrey", "#3b3f46", kind="metal", rough=0.42, metal=0.45),
        "lion_marble": ir.mat("ABP_L_WhiteMarbleLion", "#eceae2", kind="stone", rough=0.58),
        "namewall_blk": ir.mat("ABP_L_BlackGraniteWall", "#242629", kind="stone", rough=0.48),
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


def _box_w(scope, wx0: float, wx1: float, wy0: float, wy1: float, z0: float, z1: float, mat: int) -> None:
    xa = max(-15998.0, min(wx0, wx1)) - OX
    xb = min(-15000.5, max(wx0, wx1)) - OX
    ya = max(-9998.5, min(wy0, wy1)) - OY
    yb = min(-9001.5, max(wy0, wy1)) - OY
    if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
        return
    scope.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), mat)


def _build_white_stone_lion(scope, lx: float, ly: float, z_base: float, marble_mat: int, plinth_mat: int) -> None:
    """Sculpted white marble guardian lion on a stepped stone pedestal (`门厅白石狮` in `BD_008 F04-QT-R`!)."""
    s = scope.child((lx, ly, z_base), 0.0)
    s.box((0.0, 0.0, 0.14), (0.64, 0.78, 0.28), plinth_mat)
    s.box((0.0, 0.0, 0.42), (0.52, 0.66, 0.30), marble_mat)
    s.box((0.0, 0.0, 0.59), (0.58, 0.72, 0.06), marble_mat)
    # Seated lion torso, chest, mane & head facing outward (`-Y`)
    s.box((0.0, 0.04, 0.84), (0.38, 0.46, 0.44), marble_mat)
    s.box((0.0, -0.08, 1.08), (0.42, 0.38, 0.34), marble_mat)
    s.cylinder((0.0, -0.10, 1.18), (0.0, -0.10, 1.38), 0.19, marble_mat, segments=10)
    for px_f in (-0.12, 0.12):
        s.box((px_f, -0.18, 0.70), (0.10, 0.18, 0.22), marble_mat)


def _build_qt_sentry_and_gate(
    root,
    p,
    wx: float,
    wy: float,
    yaw_deg: float,
    *,
    dir_dx: float = -3.4,
    dir_dy: float = 1.4,
    gate_dx: float = -2.2,
    boom_len: float = 3.2,
) -> None:
    """`BD_008 F04-QT-F` modern black-and-white geometric sentry booth (`黑白岗亭`), dark-grey barrier gate (`深灰道闸`)
    & wide low blue-and-white campus visitor directory board (`蓝白导视横牌`)."""
    g = root.child((*w2l(wx, wy), 0.15), math.radians(yaw_deg))
    # Black-and-white modern sentry pavilion (`F04-QT-F` right!)
    g.box((0.0, 0.0, 0.10), (2.50, 2.20, 0.20), p["plinth_stone"])
    g.box((0.0, 0.0, 1.42), (2.28, 1.96, 2.44), p["booth_black"])
    g.box((0.0, -0.04, 1.48), (2.34, 1.44, 1.42), p["lobby_glass"])
    g.box((0.0, -0.99, 0.36), (1.50, 0.04, 0.36), p["totem_red"])
    # Crisp white overhanging flat roof slab + black parapet crown (`F04-QT-F` right!)
    g.box((-0.15, -0.15, 2.52), (3.15, 2.55, 0.20), p["pav_white"])
    g.box((0.0, 0.0, 2.82), (2.24, 1.88, 0.42), p["booth_black"])

    # Grounded Chamfered Stone-and-Concrete Barrier-Gate Island Pedestal (`道闸基座`, `Z = 0.0 .. 0.18 m`)
    sgn_b = -1.0 if gate_dx < 0 else 1.0
    g.box((gate_dx, -0.56, 0.08), (0.76, 1.38, 0.18), p["plinth_stone"])
    g.box((gate_dx, -0.56, 0.18), (0.68, 1.30, 0.04), p["granite_grey"])
    for ky_p in (-0.52, 0.0, 0.52):
        g.box((gate_dx + sgn_b * 0.36, -0.56 + ky_p, 0.09), (0.06, 0.34, 0.16), p["boom_yellow"] if ky_p != 0.0 else p["booth_black"])
    # Dark-grey barrier gate housing (`深灰色道闸`) + raised/angled red-white boom arm + boom rest fork pedestal
    g.box((gate_dx, -0.25, 0.72), (0.36, 0.34, 1.06), p["gate_dark_grey"])
    g.box((gate_dx, -0.25, 1.14), (0.38, 0.36, 0.16), p["abp_silver"])
    g.beam((gate_dx + sgn_b * 0.15, -0.25, 1.08), (gate_dx + sgn_b * boom_len, -0.25, 1.46), 0.06, 0.08, p["pav_white"])
    g.beam((gate_dx + sgn_b * 0.85, -0.25, 1.18), (gate_dx + sgn_b * (0.55 * boom_len), -0.25, 1.30), 0.065, 0.085, p["totem_red"])
    # LPR camera post & digital fee display mounted on the barrier-gate pedestal
    g.box((gate_dx + sgn_b * 0.04, -0.92, 0.84), (0.18, 0.18, 1.34), p["gate_dark_grey"])
    g.box((gate_dx + sgn_b * 0.04, -0.96, 1.54), (0.32, 0.24, 0.18), p["pav_white"])

    # Wide low blue-and-white campus visitor directory / parking signboard (`蓝白导视横牌` in `F04-QT-F` center!)
    for px_d in (-1.22, 1.22):
        g.cylinder((dir_dx + px_d, dir_dy, 0.0), (dir_dx + px_d, dir_dy, 1.42), 0.045, p["gate_dark_grey"], 8)
    g.box((dir_dx, dir_dy, 0.96), (2.56, 0.08, 0.92), p["pav_white"])
    g.box((dir_dx - 0.62, dir_dy - 0.045, 0.96), (1.18, 0.02, 0.82), p["sign_blue"])
    g.box((dir_dx + 0.62, dir_dy - 0.045, 1.22), (1.14, 0.02, 0.26), p["sign_amber"])
    g.text_3d("总部基地 · 访客导视", (dir_dx, dir_dy - 0.065, 0.96), 0.18, p["pav_white"], local_yaw=0.0, max_width=2.3, bold=True, depth=0.015)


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
    with_stone_lions: bool = False,
    shop_base: int = 0,
) -> None:
    b = root.child((*w2l(wx_c, wy_c), 0.0), math.radians(yaw_deg))
    if style == "travertine":
        clad_m, glass_m, trim_m = p["stone_trav"], p["glass_trav"], p["abp_mullion"]
        bay_w, recess_d, canopy_proj, mullion_w = 3.35, 2.75, 2.05, 0.34
    elif style == "terracotta":
        clad_m, glass_m, trim_m = p["terra_clad"], p["glass_terra"], p["terra_fin"]
        bay_w, recess_d, canopy_proj, mullion_w = 1.88, 2.05, 1.65, 0.20
    elif style == "granite":
        clad_m, glass_m, trim_m = p["granite_grey"], p["glass_granite"], p["abp_silver"]
        bay_w, recess_d, canopy_proj, mullion_w = 2.75, 2.35, 1.80, 0.42
    elif style == "charcoal_tower":
        clad_m, glass_m, trim_m = p["charcoal_metal"], p["glass_tower"], p["abp_silver"]
        bay_w, recess_d, canopy_proj, mullion_w = 3.10, 2.80, 2.30, 0.22
    else:
        clad_m, glass_m, trim_m = p["bronze_alu"], p["glass_bronze"], p["abp_silver"]
        bay_w, recess_d, canopy_proj, mullion_w = 3.95, 3.15, 2.35, 0.16

    z_1f = 4.35 if ground_use in ("lobby", "finance") else 4.10
    z_2f = z_1f + fh
    z_top = z_1f + (n_floors - 1) * fh
    hx, hy = 0.5 * w_x, 0.5 * d_y

    # Stepped granite podium plinth + 3-step centered entrance stairway (`三级门前台阶`, `Z = 0.15 .. 0.48 m`)
    b.box((0.0, 0.0, 0.24), (w_x + 0.44, d_y + 0.44, 0.48), p["plinth_stone"])
    stair_w = 0.34 * w_x
    if shop_base == 0:
        b.box((0.0, -hy - 0.54, 0.18), (stair_w + 0.36, 1.08, 0.12), p["granite_grey"])
        b.box((0.0, -hy - 0.38, 0.29), (stair_w + 0.18, 0.76, 0.12), p["stone_trav"])
        b.box((0.0, -hy - 0.22, 0.40), (stair_w, 0.44, 0.14), p["stone_trav"])
    else:
        b.box((0.0, -hy - 0.34, 0.18), (stair_w, 0.72, 0.22), p["stone_trav"])

    if with_stone_lions and shop_base == 0:
        for sgn_l in (-1.0, 1.0):
            _build_white_stone_lion(b, sgn_l * (0.5 * stair_w + 0.78), -hy - 0.58, 0.14, p["lion_marble"], p["plinth_stone"])

    if shop_base > 0:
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
        # Two-storey (`1F–2F`, `Z = 0.48 .. z_2f`) recessed entrance colonnade portal (`两层通高内凹门厅` per `F04-QT-F/R`!)
        portal_h = z_2f if with_stone_lions else z_1f
        b.box((0.0, 0.5 * recess_d, 0.5 * (0.48 + portal_h)), (w_x - 1.30, d_y - recess_d - 0.60, portal_h - 0.48), p["lobby_wall"])
        y_gl = -hy + recess_d - 0.25
        b.box((0.0, y_gl, 0.5 * (0.48 + portal_h - 0.25)), (0.74 * w_x, 0.12, portal_h - 0.82), p["lobby_glass"])
        b.box((0.0, -hy + 0.5 * recess_d, portal_h - 0.30), (0.56 * w_x, recess_d - 0.20, 0.08), p["lobby_light"])
        b.box((0.0, y_gl - 0.45, 1.62), (3.40, 0.90, 2.38), p["lobby_glass"])
        b.box((0.0, y_gl - 0.91, 1.62), (0.14, 0.08, 2.38), p["abp_silver"])
        if with_stone_lions:
            # Red festive lanterns hanging under the 2-storey colonnade soffit (`F04-QT-R` left!)
            for lx_lan in (-0.16 * w_x, 0.16 * w_x):
                b.cylinder((lx_lan, -hy + 0.85, portal_h - 1.45), (lx_lan, -hy + 0.85, portal_h - 0.95), 0.26, p["totem_red"], segments=10)
        if ground_use == "cafe":
            b.box((0.0, -hy - 0.5 * canopy_proj + 0.2, z_1f - 0.48), (0.52 * w_x, canopy_proj, 0.34), p["cafe_timber"])
            b.box((-0.24 * w_x, -hy - 0.35, 0.72), (1.45, 0.55, 0.52), p["terra_clad"])
            b.box((0.24 * w_x, -hy - 0.35, 0.72), (1.45, 0.55, 0.52), p["terra_clad"])
        elif ground_use == "finance":
            z_can = (z_2f - 0.38) if with_stone_lions else (z_1f - 0.44)
            b.box((0.0, -hy - 0.45 * canopy_proj + 0.2, z_can), (0.54 * w_x, 0.9 * canopy_proj, 0.42), p["bank_navy"])
            b.box((0.0, -hy - 0.9 * canopy_proj + 0.22, z_can), (0.54 * w_x, 0.06, 0.14), p["abp_silver"])
        elif ground_use == "showroom":
            b.box((0.0, -hy - 0.5 * canopy_proj + 0.2, z_1f - 0.42), (0.62 * w_x, canopy_proj, 0.26), p["canopy_white"])
            b.box((0.18 * w_x, y_gl + 0.35, 1.40), (3.6, 0.35, 1.50), p["lobby_light"])
        else:
            z_can = (z_2f - 0.36) if with_stone_lions else (z_1f - 0.40)
            b.box((0.0, -hy - 0.45 * canopy_proj + 0.2, z_can), (0.48 * w_x, 0.9 * canopy_proj, 0.28), p["abp_mullion"])
            b.box((0.0, -hy - 0.9 * canopy_proj + 0.24, z_can), (0.48 * w_x, 0.08, 0.10), p["abp_silver"])
            for cx_rod in (-0.18 * w_x, 0.18 * w_x):
                b.beam((cx_rod, -hy + 0.05, z_can + 0.95), (cx_rod, -hy - 0.9 * canopy_proj + 0.45, z_can + 0.10), 0.04, 0.04, p["abp_silver"])

    # Square structural corner & portal columns (`门厅方柱`, thickened on 1F–2F podium per `F04-QT-F/R`!)
    pier_xs = (-1.0, -0.44, 0.44, 1.0) if style in ("bronze", "travertine") else (-1.0, -0.34, 0.34, 1.0)
    pier_sz = 1.14 if style in ("travertine", "granite") else 0.90
    for sx in pier_xs:
        for sy in (-1.0, 1.0):
            px_c, py_c = sx * (hx - 0.50), sy * (hy - 0.50)
            b.box((px_c, py_c, 0.5 * z_top), (pier_sz, pier_sz, z_top), clad_m)
            if sy < 0 and shop_base == 0:
                b.box((px_c, py_c, 0.5 * z_2f), (pier_sz + 0.18, pier_sz + 0.18, z_2f), clad_m)
                b.box((px_c, py_c, 0.42), (pier_sz + 0.28, pier_sz + 0.28, 0.84), p["plinth_stone"])

    if bldg_no:
        b.box((-hx + 0.52, -hy - 0.16, 2.35), (0.88, 0.08, 0.48), p["abp_mullion"])
        b.box((-hx + 0.80, -hy - 0.19, 2.35), (0.30, 0.04, 0.42), p["totem_red"])
        b.text_3d(bldg_no, (-hx + 0.50, -hy - 0.22, 2.35), 0.18, p["canopy_white"], local_yaw=0.0, max_width=0.80, bold=True, depth=0.02)

    z_glass_bot = z_2f if (with_stone_lions and shop_base == 0) else z_1f
    if style == "charcoal_tower" and n_floors >= 8:
        z_mid = z_1f + (n_floors - 3) * fh
        b.box((0.0, 0.0, 0.5 * (z_glass_bot + z_mid)), (w_x - 0.28, d_y - 0.28, z_mid - z_glass_bot), glass_m)
        b.box((0.08 * w_x, 0.06 * d_y, 0.5 * (z_mid + z_top)), (0.84 * w_x, 0.88 * d_y, z_top - z_mid), glass_m)
        b.box((-0.42 * w_x, -0.42 * d_y, z_mid + 0.55), (0.16 * w_x, 0.16 * d_y, 1.10), clad_m)
    else:
        b.box((0.0, 0.0, 0.5 * (z_glass_bot + z_top)), (w_x - 0.30, d_y - 0.30, z_top - z_glass_bot), glass_m)

    for fi in range(n_floors):
        fz = z_1f + fi * fh
        if fi == 0 and with_stone_lions and shop_base == 0:
            # Leave the 2-storey front recessed portal open between the portal columns while wrapping side/rear spandrels!
            b.box((0.0, 0.22 * d_y, fz), (w_x + 0.18, 0.56 * d_y, 0.96), clad_m)
            continue
        sp_h = (1.12 if style in ("travertine", "granite") else 0.72) if fi < n_floors - 1 else 1.05
        b.box((0.0, 0.0, min(z_top - 0.30, fz)), (w_x + 0.18, d_y + 0.18, sp_h), clad_m)
        b.box((0.0, 0.0, min(z_top - 0.08, fz + 0.5 * sp_h + 0.05)), (w_x + 0.24, d_y + 0.24, 0.09), trim_m)
        if style == "granite" and 0 < fi < n_floors - 1 and fi % 2 == 1:
            b.box((0.0, -hy - 0.22, fz + 0.52), (0.46 * w_x, 0.36, 0.96), p["abp_mullion"])

    n_mx = max(3, int(w_x / bay_w))
    fin_d = 0.34 if style == "terracotta" else 0.10
    for km in range(1, n_mx):
        mx = -hx + km * (w_x / n_mx)
        b.box((mx, 0.0, 0.5 * (z_glass_bot + z_top)), (mullion_w, d_y + fin_d, z_top - z_glass_bot), clad_m if style in ("travertine", "granite") else trim_m)
    n_my = max(3, int(d_y / bay_w))
    for km in range(1, n_my):
        my = -hy + km * (d_y / n_my)
        b.box((0.0, my, 0.5 * (z_glass_bot + z_top)), (w_x + fin_d, mullion_w, z_top - z_glass_bot), clad_m if style in ("travertine", "granite") else trim_m)

    if with_ext_stair:
        b.box((hx + 1.05, -0.15 * d_y, 0.5 * (z_top + 1.4)), (2.10, 4.20, z_top + 1.4), p["terra_clad"])
        for fi in range(1, n_floors):
            b.box((hx + 2.12, -0.15 * d_y, z_1f + fi * fh - 1.2), (0.08, 3.20, 1.10), p["glass_terra"])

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
    pv = root.child((*w2l(-15172.5, -9793.5), 0.15), math.radians(-26.0))
    pv.box((0.0, 0.0, 2.25), (15.6, 8.8, 4.50), p["pav_white"])
    pv.box((0.0, 0.0, 4.56), (16.1, 9.3, 0.24), p["abp_mullion"])
    pv.box((2.5, 1.2, 4.95), (4.8, 2.6, 0.58), p["abp_silver"])
    for kx in (-5.4, -2.4, 0.8, 4.4):
        pv.box((kx, -4.36, 1.72), (2.35, 0.14, 2.72), p["lobby_glass"])
        pv.box((kx - 1.20, -4.42, 1.75), (0.14, 0.20, 2.80), p["abp_mullion"])
    pv.box((-3.8, -4.52, 3.55), (6.4, 0.26, 0.90), p["totem_red"])
    pv.text_3d("永和大王", (-3.8, -4.68, 3.56), 0.48, p["canopy_white"], local_yaw=0.0, max_width=5.4, bold=True, depth=0.04)
    pv.box((3.8, -4.52, 3.52), (4.3, 0.26, 0.84), p["abp_mullion"])
    pv.text_3d("十秒到米线", (3.8, -4.68, 3.54), 0.40, p["sign_amber"], local_yaw=0.0, max_width=3.8, bold=True, depth=0.04)
    pv.box((-3.6, -5.85, 0.68), (1.15, 0.32, 1.18), p["totem_red"])
    pv.cylinder((-3.6, -6.02, 0.72), (-3.6, -6.06, 0.72), 0.34, p["sign_amber"], 12)


def _build_east_corridor_gate_and_fence(root, p, wx_gate: float, is_north: bool, x0: float, x1: float, title: str):
    """`BD_007 F04-MG-F & F04-MG-R` verified ABP campus gate with recessed queuing throat, security booth & slow-traffic rail."""
    sgn = 1.0 if is_north else -1.0
    yc_f = interp_abp_wh_y(wx_gate) + sgn * 11.6
    yc_g = interp_abp_wh_y(wx_gate) + sgn * 14.5

    _box_w(root, wx_gate - 9.6, wx_gate - 5.8, yc_f - 0.38, yc_f + 0.38, 0.14, 2.55, p["wood_slat"])
    _box_w(root, wx_gate - 9.8, wx_gate - 5.6, yc_f - 0.48, yc_f + 0.48, 2.55, 2.82, p["stone_trav"])
    tx_l, ty_l = w2l(wx_gate - 7.7, yc_f - sgn * 0.45)
    root.text_3d(title, (tx_l, ty_l, 1.65), 0.30, p["canopy_white"], local_yaw=(0.0 if is_north else math.pi), max_width=3.5, bold=True, depth=0.03)

    bx_inf, by_inf = w2l(wx_gate - 5.3, yc_f - sgn * 0.6)
    root.cylinder((bx_inf, by_inf, 0.14), (bx_inf, by_inf, 2.65), 0.038, p["abp_mullion"], 8)
    root.box((bx_inf, by_inf, 2.25), (0.52, 0.05, 0.88), p["sign_blue"])

    _box_w(root, wx_gate - 1.15, wx_gate + 1.15, yc_g - 2.4, yc_g + 2.4, 0.01, 0.20, p["plinth_stone"])
    _box_w(root, wx_gate - 0.92, wx_gate + 0.92, yc_g - 1.25, yc_g + 1.25, 0.20, 0.82, p["abp_mullion"])
    _box_w(root, wx_gate - 0.88, wx_gate + 0.88, yc_g - 1.20, yc_g + 1.20, 0.82, 2.62, p["lobby_glass"])
    for cx_p in (-0.88, 0.88):
        for cy_p in (-1.20, 1.20):
            _box_w(root, wx_gate + cx_p - 0.07, wx_gate + cx_p + 0.07, yc_g + cy_p - 0.07, yc_g + cy_p + 0.07, 0.20, 2.68, p["abp_mullion"])
    _box_w(root, wx_gate - 1.04, wx_gate + 1.04, yc_g - 1.36, yc_g + 1.36, 2.62, 2.98, p["totem_red"])
    _box_w(root, wx_gate - 1.08, wx_gate + 1.08, yc_g - 1.40, yc_g + 1.40, 2.98, 3.06, p["abp_mullion"])

    for sx_r in (-1.02, 1.02):
        _box_w(root, wx_gate + sx_r - 0.28, wx_gate + sx_r + 0.28, yc_g - sgn * 1.95, yc_g - sgn * 1.87, 0.95, 1.82, p["totem_red"])
        _box_w(root, wx_gate + sx_r - 0.04, wx_gate + sx_r + 0.04, yc_g - sgn * 1.93, yc_g - sgn * 1.89, 0.20, 0.96, p["abp_silver"])
        _box_w(root, wx_gate + sx_r * 0.85 - 0.11, wx_gate + sx_r * 0.85 + 0.11, yc_g - sgn * 2.25, yc_g - sgn * 2.05, 0.20, 1.45, p["abp_mullion"])
        _box_w(root, wx_gate + sx_r * 0.85 - 0.14, wx_gate + sx_r * 0.85 + 0.14, yc_g - sgn * 2.28, yc_g - sgn * 2.02, 1.35, 1.54, p["boom_yellow"])

    for s_side in (-1.0, 1.0):
        px_b = wx_gate + s_side * 1.25
        # Raised chamfered stone barrier-gate pedestal (`F04-MG` 道闸基座)
        _box_w(root, px_b - 0.32, px_b + 0.32, yc_g - sgn * 0.65 - 0.42, yc_g - sgn * 0.65 + 0.42, 0.01, 0.19, p["plinth_stone"])
        _box_w(root, px_b - 0.34, px_b + 0.34, yc_g - sgn * 1.08, yc_g - sgn * 1.00, 0.02, 0.18, p["boom_yellow"])
        _box_w(root, px_b - 0.18, px_b + 0.18, yc_g - sgn * 0.65 - 0.18, yc_g - sgn * 0.65 + 0.18, 0.19, 1.18, p["gate_dark_grey"])
        ax0, ax1 = sorted((wx_gate + s_side * 1.30, wx_gate + s_side * 4.35))
        _box_w(root, ax0, ax1, yc_g - sgn * 0.65 - 0.05, yc_g - sgn * 0.65 + 0.05, 0.94, 1.03, p["totem_red"])

    rx_w = wx_gate + 4.75
    ry0 = interp_abp_wh_y(rx_w) + sgn * 10.6
    ry1 = interp_abp_wh_y(rx_w) + sgn * 15.4
    p0x, p0y = w2l(rx_w, ry0)
    p1x, p1y = w2l(rx_w, ry1)
    root.beam((p0x, p0y, 0.88), (p1x, p1y, 0.88), 0.04, 0.04, p["canopy_white"])
    root.beam((p0x, p0y, 0.22), (p1x, p1y, 0.22), 0.035, 0.035, p["canopy_white"])
    for kr in range(11):
        u = kr / 10.0
        gx, gy = p0x + u * (p1x - p0x), p0y + u * (p1y - p0y)
        root.box((gx, gy, 0.52), (0.03, 0.03, 0.84), p["canopy_white"])

    x_cur = x0
    while x_cur + 5.5 <= x1:
        xm = x_cur + 2.75
        if abs(xm - wx_gate) < 9.8:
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

    _build_abp_hq_villa(root, p, -15232.0, -9795.0, 24.5, 23.0, n_floors=9, style="charcoal_tower", yaw_deg=-62.0, crown_h=3.4, fh=3.72, ground_use="lobby", bldg_no="6区1号", with_badge=True)
    _build_abp_hq_villa(root, p, -15246.0, -9843.0, 26.2, 22.4, n_floors=7, style="travertine", yaw_deg=-62.0, crown_h=2.4, fh=3.62, ground_use="finance", bldg_no="7区2号", roof_sign="华夏幸福", sign_mat=p["totem_red"])

    _build_abp_hq_villa(root, p, -15193.0, -9884.0, 25.0, 22.0, n_floors=7, style="granite", yaw_deg=-25.0, crown_h=2.2, fh=3.58, ground_use="cafe", bldg_no="8区1号")
    _build_abp_hq_villa(root, p, -15250.5, -9890.5, 24.8, 21.5, n_floors=7, style="terracotta", yaw_deg=-62.0, crown_h=2.5, fh=3.68, ground_use="lobby", bldg_no="7区5号")
    _build_abp_hq_villa(root, p, -15256.0, -9936.5, 26.4, 23.0, n_floors=8, style="bronze", yaw_deg=-62.0, crown_h=2.6, fh=3.64, ground_use="showroom")
    _build_abp_hq_villa(root, p, -15195.5, -9930.5, 24.2, 21.8, n_floors=7, style="travertine", yaw_deg=-25.0, crown_h=2.3, fh=3.55, ground_use="lobby")
    _build_abp_hq_villa(root, p, -15294.5, -9870.0, 25.4, 22.2, n_floors=7, style="granite", yaw_deg=-60.0, crown_h=2.3, fh=3.60, ground_use="finance")
    _build_abp_hq_villa(root, p, -15298.0, -9920.5, 24.8, 21.8, n_floors=8, style="terracotta", yaw_deg=-60.0, crown_h=2.5, fh=3.66, ground_use="lobby")

    # 2. Deep Waihuan West Rd WNW Corridor Street Wall (`S18_facade` & `F04-AB-R` center vista)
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

    # 3. NE Corner Pavilion (`永和大王`), Wood Screen (clear of `BJ12_F04_01`!), & `BD_008 F04-QT` Zone 5 Forecourt Gatehouses!
    _build_ne_corner_retail_pavilion(root, p)

    gx_l, gy_l = w2l(-15183.0, -9804.8)
    root.box((gx_l, gy_l, 0.55), (4.20, 4.20, 0.76), p["gift_green"], local_yaw=0.28)
    for dx_g, dy_g in ((-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)):
        root.box((gx_l + dx_g, gy_l + dy_g, 1.15), (1.25, 1.25, 0.68), p["gift_green"], local_yaw=0.15)
        root.box((gx_l + dx_g, gy_l + dy_g, 1.17), (1.29, 0.20, 0.71), p["gift_gold"], local_yaw=0.15)

    # Shifted cleanly west (`-15164.0, -9815.6`, width `10.0 m`) so `BJ12_F04_01 (-15156, -9817, 20°)` has an open foreground while `S18_facade` retains it!
    ws = root.child((*w2l(-15164.0, -9815.6), 0.15), math.radians(-18.0))
    ws.box((0.0, 0.0, 1.70), (10.0, 0.45, 3.40), p["wood_slat"])
    ws.box((0.0, 0.0, 3.45), (10.3, 0.58, 0.16), p["bronze_alu"])
    for ks in range(16):
        sx = -4.65 + ks * 0.62
        ws.box((sx, -0.24, 1.70), (0.14, 0.10, 3.32), p["bronze_alu"])
    ws.text_3d("总部基地 · 企业花园", (0.0, -0.32, 1.82), 0.42, p["canopy_white"], local_yaw=0.0, max_width=8.2, bold=True, depth=0.04)

    # Zone 5 Waihuan Forecourt Gate positioned on the west curb of `p_gate_w` (`(-15156.8, -9825.8)`) with opposite
    # east-curb barrier-gate pedestal (`(-15144.7, -9826.4)`): 100% outside `road_union`, visible in `Main`/`Offset`,
    # and completely clear of `BJ13_F04_01 (-15145.3, -9822.3)` so all 4 visitor bays are unobstructed!
    _build_qt_sentry_and_gate(root, p, -15156.8, -9825.8, yaw_deg=-11.5, dir_dx=-1.4, dir_dy=2.6, gate_dx=1.55, boom_len=3.4)
    eg_p = root.child((*w2l(-15144.7, -9826.4), 0.15), math.radians(-11.5))
    eg_p.box((0.0, 0.0, 0.09), (0.84, 1.56, 0.18), p["plinth_stone"])
    eg_p.box((0.0, 0.0, 0.19), (0.76, 1.46, 0.04), p["granite_grey"])
    for ky_e in (-0.52, 0.0, 0.52):
        eg_p.box((-0.40, ky_e, 0.09), (0.06, 0.36, 0.16), p["boom_yellow"] if ky_e != 0.0 else p["booth_black"])
    eg_p.box((0.0, 0.28, 0.72), (0.36, 0.34, 1.06), p["gate_dark_grey"])
    eg_p.box((0.0, 0.28, 1.14), (0.38, 0.36, 0.16), p["abp_silver"])
    eg_p.beam((-0.16, 0.28, 1.08), (-3.15, 0.28, 1.44), 0.06, 0.08, p["pav_white"])
    eg_p.beam((-0.85, 0.28, 1.18), (-1.85, 0.28, 1.30), 0.065, 0.085, p["totem_red"])
    eg_p.box((0.0, -0.46, 0.84), (0.18, 0.18, 1.32), p["gate_dark_grey"])
    eg_p.box((0.0, -0.50, 1.52), (0.32, 0.24, 0.18), p["pav_white"])

    # Standalone Visitor Parking Directory Sign & Bollard Lamp at the NW corner of the 4-bay visitor pocket (`BJ13_F04_01` & `BJ12_F04_01`!)
    vp_s = root.child((*w2l(-15144.3, -9812.4), 0.15), math.radians(-24.0))
    vp_s.box((0.0, 0.0, 0.08), (0.62, 0.42, 0.16), p["plinth_stone"])
    vp_s.cylinder((-0.18, 0.0, 0.16), (-0.18, 0.0, 1.38), 0.032, p["gate_dark_grey"], 8)
    vp_s.cylinder((0.18, 0.0, 0.16), (0.18, 0.0, 1.38), 0.032, p["gate_dark_grey"], 8)
    vp_s.box((0.0, 0.0, 1.06), (0.98, 0.08, 0.62), p["pav_white"])
    vp_s.box((0.0, -0.045, 1.16), (0.90, 0.02, 0.34), p["sign_blue"])
    vp_s.text_3d("P 访客车位 → 5区1号门厅", (0.0, -0.065, 1.16), 0.11, p["pav_white"], local_yaw=0.0, max_width=0.84, bold=True, depth=0.012)

    # Zone 5 `广场南二路` (`GC_S2`) Curb-Cut Gate (`BD_008 F04-QT-F` right & center!): grounded booth + barrier pedestal outside `p_gate_gcs2`!
    _build_qt_sentry_and_gate(root, p, -15144.8, -9783.8, yaw_deg=151.8, dir_dx=3.2, dir_dy=2.2, gate_dx=1.55, boom_len=3.0)
    gc_p = root.child((*w2l(-15153.2, -9796.2), 0.15), math.radians(151.8))
    gc_p.box((0.0, 0.0, 0.09), (0.78, 1.36, 0.18), p["plinth_stone"])
    gc_p.box((0.0, 0.18, 0.72), (0.34, 0.34, 1.04), p["gate_dark_grey"])
    gc_p.box((0.0, -0.42, 0.82), (0.18, 0.18, 1.28), p["gate_dark_grey"])

    # Low black-granite corporate nameplate landscape wall (`黑石企业景墙` in `BD_008 F04-QT-R` left!) along the outer turf berm edge
    nw = root.child((*w2l(-15163.6, -9805.6), 0.20), math.radians(61.8))
    nw.box((0.0, 0.0, 0.56), (6.6, 0.36, 1.12), p["namewall_blk"])
    nw.box((0.0, 0.0, 1.15), (6.8, 0.42, 0.06), p["abp_silver"])
    nw.text_3d("北京丰台科技园总部基地", (0.0, -0.21, 0.62), 0.30, p["abp_silver"], local_yaw=0.0, max_width=6.0, bold=True, depth=0.02)

    # Low wrought-iron campus fence (`X = -15143.6..-15137.8`, `Z <= 1.55 m` below `BJ13_F04_01 Z=3.5 m`!) transitioning into white hoarding east of `-15137.6`
    lf = root.child((*w2l(-15140.7, -9825.2), 0.15), math.radians(-11.2))
    lf.box((0.0, 0.0, 0.18), (5.8, 0.26, 0.36), p["plinth_stone"])
    lf.beam((-2.8, 0.0, 1.32), (2.8, 0.0, 1.32), 0.04, 0.04, p["abp_mullion"])
    lf.beam((-2.8, 0.0, 0.48), (2.8, 0.0, 0.48), 0.035, 0.035, p["abp_mullion"])
    for kf_p in range(11):
        xf_p = -2.6 + kf_p * 0.52
        lf.box((xf_p, 0.0, 0.90), (0.025, 0.025, 0.88), p["abp_mullion"])

    wh = root.child((*w2l(-15130.8, -9824.8), 0.15), math.radians(-11.2))
    wh.box((0.0, 0.0, 1.66), (13.6, 0.32, 3.32), p["hoard_white"])
    wh.box((0.0, -0.17, 2.52), (12.8, 0.04, 0.62), p["hoard_blue"])
    wh.text_3d("创新驱动 · 绿色科技园区", (0.0, -0.20, 1.52), 0.50, p["hoard_blue"], local_yaw=0.0, max_width=11.8, bold=True, depth=0.03)

    _build_abp_hq_villa(root, p, -15192.0, -9763.0, 22.2, 20.4, n_floors=7, style="terracotta", yaw_deg=-26.0, crown_h=2.5, fh=3.62, ground_use="cafe", bldg_no="5区3号")
    _build_abp_hq_villa(
        root, p, -15167.0, -9779.0, 21.0, 20.5, n_floors=7, style="bronze", yaw_deg=-26.0, crown_h=2.8, fh=3.65,
        with_ext_stair=True, white_header_band=True, roof_sign="凤凰医疗集团", sign_mat=p["totem_red"], shop_base=1,
    )
    # Hero Zone 5 HQ Villa (`5区1号 ABP 总部大厦`) set back behind its complete 5.6 m circulation loop with 2-storey recessed colonnade & white stone lions!
    _build_abp_hq_villa(
        root, p, -15136.2, -9790.5, 26.8, 21.6, n_floors=7, style="travertine", yaw_deg=-24.0, crown_h=2.4, fh=3.68,
        ground_use="finance", bldg_no="5区1号", roof_sign="ABP 总部大厦", sign_mat=p["sign_blue"], with_stone_lions=True,
    )

    for vx, vy, vw, vd, vfl, vst, vfh, vuse in (
        (-15148.5, -9726.0, 23.8, 20.6, 7, "granite", 3.58, "lobby"),
        (-15117.5, -9674.5, 24.4, 21.0, 8, "terracotta", 3.68, "showroom"),
        (-15192.5, -9711.5, 23.2, 20.2, 8, "travertine", 3.64, "finance"),
        (-15163.5, -9661.5, 24.0, 20.8, 7, "bronze", 3.56, "cafe"),
    ):
        _build_abp_hq_villa(root, p, vx, vy, vw, vd, n_floors=vfl, style=vst, yaw_deg=-28.0, crown_h=2.4, fh=vfh, ground_use=vuse)

    # 4. Eastward Approach to X = -15000 Seam (`Route_01` + `F04-MG` recessed queuing gatehouses!)
    _build_east_corridor_gate_and_fence(root, p, -15096.0, True, -15124.0, -15006.0, "总部基地七区")
    _build_east_corridor_gate_and_fence(root, p, -15075.0, False, -15144.0, -15006.0, "总部基地八区")

    for vx, vy, vw, vd, vfl, vst, vfh, vuse, bno, whdr, rsign, lions in (
        (-15075.5, -9806.5, 20.6, 18.2, 7, "travertine", 3.66, "lobby", "7区8号", True, "中科软科技", True),
        (-15074.5, -9766.5, 20.0, 18.0, 7, "granite", 3.58, "finance", "", False, "", False),
        (-15047.0, -9814.5, 19.2, 17.4, 6, "terracotta", 3.72, "cafe", "7区9号", False, "", False),
        (-15041.5, -9781.5, 22.4, 18.6, 8, "bronze", 3.62, "showroom", "", False, "", False),
        (-15020.5, -9822.2, 19.8, 17.8, 7, "granite", 3.56, "finance", "7区10号", False, "", False),
        (-15019.5, -9763.5, 19.5, 18.0, 6, "travertine", 3.60, "lobby", "", False, "", False),
    ):
        _build_abp_hq_villa(
            root, p, vx, vy, vw, vd, n_floors=vfl, style=vst, yaw_deg=-11.0, crown_h=2.3, fh=vfh,
            ground_use=vuse, bldg_no=bno, white_header_band=whdr, roof_sign=rsign,
            sign_mat=p["totem_red"] if rsign else None, with_stone_lions=lions,
        )

    # South-east Zone 8 villas set back behind Zone 8's 5.4 m internal loop with 2-storey recessed colonnades & white stone lions (`BJ11_F04_02`!)
    for vx, vy, vw, vd, vfl, vst, vfh, vuse, bno, f_yaw, lions in (
        (-15134.5, -9895.0, 22.4, 19.2, 7, "terracotta", 3.65, "cafe", "8区3号", 169.0, True),
        (-15099.5, -9900.6, 21.2, 18.4, 7, "bronze", 3.58, "lobby", "8区5号", 169.0, False),
        (-15055.0, -9906.5, 22.6, 19.4, 8, "travertine", 3.70, "finance", "8区6号", 169.0, True),
        (-15021.5, -9913.4, 20.8, 18.2, 7, "granite", 3.55, "showroom", "8区8号", 169.0, False),
        (-15122.0, -9938.5, 23.2, 20.0, 8, "charcoal_tower", 3.68, "lobby", "", -11.0, False),
        (-15071.5, -9946.5, 22.8, 19.8, 7, "travertine", 3.60, "finance", "", -11.0, False),
        (-15025.5, -9954.5, 21.8, 19.2, 8, "terracotta", 3.64, "lobby", "", -11.0, False),
    ):
        _build_abp_hq_villa(
            root, p, vx, vy, vw, vd, n_floors=vfl, style=vst, yaw_deg=f_yaw, crown_h=2.3, fh=vfh,
            ground_use=vuse, bldg_no=bno, with_stone_lions=lions,
        )
