"""BJ13 C09 `taiyanggong` landmarks — Preserves CapitaMall (`6/0 blocked` storefronts), adds recessed street-level
forecourt entrances (`补前场沿街入口`: granite steps, recessed vestibules, glass double-doors, canopy soffits & NW
courtyard portal), and removes unverified commercial fascia text.
"""
from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import MALL_TERRACE_Z, world_scope


def _palette(ir):
    return {
        "cm_blue_glass": ir.mat("TYG_L_BlueMirrorGlass", "#2c649c", kind="facade_glass", rough=0.062, metal=0.28),
        "cm_blue_deep": ir.mat("TYG_L_BlueDeepGlass", "#1d4976", kind="facade_glass", rough=0.072, metal=0.32),
        "cm_FacetBlue": ir.mat("TYG_L_OfficeCrystalBlue", "#4a82b5", kind="facade_glass", rough=0.065, metal=0.30),
        "cm_clear_glass": ir.mat("TYG_L_ClearShopGlass", "#243442", kind="glass", rough=0.06),
        "cm_mullion_dk": ir.mat("TYG_L_DarkMullion", "#18202a", kind="metal", rough=0.28, metal=0.54),
        "cm_fin_silver": ir.mat("TYG_L_SilverFin", "#aeb6bf", kind="metal", rough=0.30, metal=0.66),
        "cm_soffit_metal": ir.mat("TYG_L_CantileverSoffit", "#8d959e", kind="metal", rough=0.34, metal=0.55),
        "cm_spandrel": ir.mat("TYG_L_SpandrelNavy", "#162536", kind="plain", rough=0.48),
        "cm_room_dk": ir.mat("TYG_L_InteriorDark", "#1c232d", kind="plain", rough=0.80),
        "cm_slab": ir.mat("TYG_L_InteriorSlab", "#38414c", kind="plain", rough=0.74),
        "cm_soffit_warm": ir.mat("TYG_L_WarmSoffit", "#dca962", kind="plain", rough=0.48, emit=0.32),
        "cm_col_stone": ir.mat("TYG_L_ArcadeStone", "#dcd7cc", kind="plain", rough=0.60),
        "cm_base_dark": ir.mat("TYG_L_BaseGranite", "#22262c", kind="plain", rough=0.56),
        "cm_logo_navy": ir.mat("TYG_L_LogoNavy", "#0f2954", kind="paint", rough=0.28, emit=0.16),
        "cm_sign_white": ir.mat("TYG_L_SignWhite", "#f5f6f8", kind="plain", rough=0.30, emit=0.42),
        "cm_ad_red": ir.mat("TYG_L_AdCrimson", "#bc2927", kind="plain", rough=0.45, emit=0.28),
        "cm_ad_rose": ir.mat("TYG_L_AdBurgundy", "#8e2d3a", kind="plain", rough=0.50, emit=0.20),
        "cm_ad_black": ir.mat("TYG_L_AdBlack", "#16181c", kind="plain", rough=0.42),
        "cm_ad_gold": ir.mat("TYG_L_AdGold", "#e5ba49", kind="plain", rough=0.35, emit=0.36),
        "cm_canopy_grn": ir.mat("TYG_L_CanopyGreen", "#1f613b", kind="paint", rough=0.36),
        "cm_canopy_lt": ir.mat("TYG_L_CanopyCream", "#e9ece6", kind="paint", rough=0.36, emit=0.15),
        "metro_grey": ir.mat("TYG_L_MetroSilverGrey", "#9aa1a8", kind="metal", rough=0.38, metal=0.42),
        "podium_charcoal": ir.mat("TYG_L_PlazaCharcoal", "#23282f", kind="metal", rough=0.40, metal=0.38),
        "podium_glass": ir.mat("TYG_L_PlazaGlass", "#25384a", kind="facade_glass", rough=0.085, metal=0.24),
        "res_cream": ir.mat("TYG_L_ResCream", "#e1dbce", kind="plain", rough=0.65),
        "res_warm": ir.mat("TYG_L_ResSandstone", "#cbbba4", kind="plain", rough=0.68),
        "res_orange": ir.mat("TYG_L_XinjiOrange", "#b96a4a", kind="plain", rough=0.68),
        "res_taupe": ir.mat("TYG_L_ResTaupe", "#b7a08e", kind="plain", rough=0.68),
        "res_pearl": ir.mat("TYG_L_ResPearlGrey", "#cfd4d8", kind="plain", rough=0.64),
        "res_slate": ir.mat("TYG_L_ResBlueGrey", "#5f6e7c", kind="plain", rough=0.64),
        "res_trim": ir.mat("TYG_L_ResTrim", "#efece4", kind="plain", rough=0.56),
        "res_glass": ir.mat("TYG_L_ResWindow", "#273e52", kind="facade_glass", rough=0.09, metal=0.20),
        "hotel_stone": ir.mat("TYG_L_LeftStone", "#dcd8cf", kind="plain", rough=0.62),
        "hotel_grid": ir.mat("TYG_L_LeftPilaster", "#b8b3a9", kind="plain", rough=0.58),
        "hotel_glass": ir.mat("TYG_L_LeftBronzeGlass", "#2d3a42", kind="facade_glass", rough=0.09, metal=0.22),
        "hoard_green": ir.mat("TYG_L_HoardGreen", "#1d4d3e", kind="paint", rough=0.62),
        "turf_hoard": ir.mat("TYG_L_TurfHoard", "#35532a", kind="leaf", rough=0.85),
        "unicom_stone": ir.mat("TYG_L_UnicomGreyStone", "#767b82", kind="plain", rough=0.70),
        "unicom_cornice": ir.mat("TYG_L_UnicomCornice", "#5d6268", kind="plain", rough=0.74),
        "unicom_blue": ir.mat("TYG_L_UnicomAwningBlue", "#174b8a", kind="paint", rough=0.45),
        "mod_white": ir.mat("TYG_L_ModularWhite", "#e8eaed", kind="plain", rough=0.54),
        "step_granite": ir.mat("TYG_L_StepGranite", "#96928a", kind="plain", rough=0.72),
    }


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _add_forecourt_portal(sc, p, x_ctr: float, y_face: float, width: float, height: float = 3.55) -> None:
    """Recessed street-level entrance portal (`前场沿街入口`: granite steps, vestibule reveal, double glass doors & canopy)."""
    # Paved forecourt apron & 2-step granite threshold projecting toward sidewalk (`+Y` local streetward side)
    sc.box((x_ctr, y_face + 1.35, 0.04), (width + 2.4, 2.50, 0.08), p["step_granite"])
    sc.box((x_ctr, y_face + 0.55, 0.11), (width + 1.2, 1.10, 0.14), p["cm_col_stone"])
    # Framing stone piers & deep dark vestibule recess
    for sgn in (-1.0, 1.0):
        sc.box((x_ctr + sgn * (0.5 * width + 0.36), y_face + 0.22, 0.5 * height), (0.68, 0.56, height), p["cm_col_stone"])
    sc.box((x_ctr, y_face - 0.42, 0.5 * (height - 0.15)), (width, 1.10, height - 0.15), p["cm_room_dk"])
    # Warm lit vestibule ceiling + double glass doors with central mullions & silver pull handles
    sc.box((x_ctr, y_face - 0.20, height - 0.22), (width - 0.16, 0.90, 0.12), p["cm_soffit_warm"])
    _quad_v(sc, x_ctr + 0.5 * width - 0.08, y_face - 0.12, x_ctr - 0.5 * width + 0.08, y_face - 0.12, 0.18, height - 0.28, p["cm_clear_glass"])
    for mx_d in (-0.5 * width + 0.10, 0.0, 0.5 * width - 0.10):
        sc.box((x_ctr + mx_d, y_face - 0.10, 0.5 * (height - 0.10)), (0.09, 0.10, height - 0.30), p["cm_mullion_dk"])
    for hx_d in (-0.18, 0.18):
        sc.cylinder((x_ctr + hx_d, y_face - 0.02, 0.95), (x_ctr + hx_d, y_face - 0.02, 1.55), 0.022, p["cm_fin_silver"], 6)
    # Projecting metal & warm-lit entrance canopy
    sc.box((x_ctr, y_face + 0.82, height + 0.12), (width + 1.8, 1.75, 0.22), p["cm_mullion_dk"])
    sc.box((x_ctr, y_face + 0.80, height - 0.01), (width + 1.5, 1.55, 0.06), p["cm_soffit_warm"])


def _build_capitamall_and_north_corner(scope, p):
    """CapitaMall Taiyanggong (`w669450403`) + North-Corner Chamfered Portal, Metro Pavilion & 4-Sided Rear Office Towers."""
    bz = MALL_TERRACE_Z

    scope.box((99.0, -8.0, 13.8), (138.0, 152.0, 26.3), p["cm_spandrel"])
    _quad_v(scope, 29.40, 48.0, 29.40, -82.0, bz, 5.45, p["cm_room_dk"])

    scope.box((27.6, 36.9, bz + 0.08), (6.8, 22.8, 0.16), p["cm_slab"])
    scope.box((27.6, 36.9, 5.76), (6.8, 22.8, 0.18), p["cm_soffit_warm"])
    for cy_col in (27.2, 33.6, 40.0, 46.6):
        scope.box((24.85, cy_col, 0.5 * (bz + 5.80)), (0.64, 0.64, 5.80 - bz), p["cm_base_dark"])
    _quad_v(scope, 24.25, 48.2, 24.25, 25.6, bz + 0.06, 5.80, p["cm_clear_glass"])

    scope.box((26.9, 36.95, 5.92), (8.2, 23.0, 0.24), p["cm_soffit_metal"])
    scope.box((26.9, 36.95, 15.80), (7.6, 22.4, 19.6), p["cm_room_dk"])
    for fz in (9.6, 13.4, 17.2, 21.0, 24.8):
        scope.box((25.2, 36.95, fz), (4.4, 22.6, 0.22), p["cm_slab"])
    _quad_v(scope, 22.80, 48.35, 22.80, 25.55, 6.00, 25.65, p["cm_blue_glass"])
    _quad_v(scope, 22.80, 25.55, 25.60, 25.55, 6.00, 25.65, p["cm_blue_deep"])

    scope.box((22.72, 36.95, 25.55), (0.48, 23.0, 0.36), p["cm_mullion_dk"])
    scope.box((22.72, 36.95, 6.05), (0.48, 23.0, 0.32), p["cm_mullion_dk"])
    for y_edge in (25.65, 48.25):
        scope.box((22.72, y_edge, 15.80), (0.48, 0.42, 19.7), p["cm_mullion_dk"])
    for k_f in range(25):
        fy = 26.15 + k_f * 0.90
        scope.box((22.62, fy, 15.80), (0.36, 0.10, 19.35), p["cm_fin_silver"])

    scope.text_3d("CapitaMall", (22.38, 36.8, 21.55), 1.38, p["cm_logo_navy"], local_yaw=-1.5707963, max_width=13.6, bold=True, depth=0.11)
    scope.text_3d("凯德MALL", (22.38, 36.8, 19.50), 1.26, p["cm_sign_white"], local_yaw=-1.5707963, max_width=10.6, bold=True, depth=0.10)

    ch_x0, ch_y0 = 22.80, 48.35
    ch_x1, ch_y1 = 38.50, 68.00
    _quad_v(scope, ch_x0, ch_y0, ch_x1, ch_y1, 7.40, 25.65, p["cm_blue_glass"])
    _quad_v(scope, ch_x1, ch_y1, 94.0, 70.0, 6.20, 25.65, p["cm_blue_deep"])
    chamfer_prism = [(23.2, 48.2), (38.6, 67.8), (94.0, 69.8), (94.0, 44.0), (28.0, 44.0)]
    scope.prism(chamfer_prism, 7.35, 25.55, p["cm_spandrel"])
    for ku in range(9):
        u_c = ku / 8.0
        mx_c = ch_x0 + (ch_x1 - ch_x0) * u_c
        my_c = ch_y0 + (ch_y1 - ch_y0) * u_c
        scope.beam((mx_c, my_c, 7.40), (mx_c, my_c, 25.65), 0.16, 0.16, p["cm_mullion_dk"])
    for fz_c in (7.45, 11.2, 15.0, 18.8, 22.6, 25.6):
        scope.beam((ch_x0, ch_y0, fz_c), (ch_x1, ch_y1, fz_c), 0.22, 0.22, p["cm_mullion_dk"])
    for km_n in range(42, 92, 3):
        scope.box((float(km_n), 69.1 + 0.036 * (km_n - 38.5), 16.0), (0.18, 0.32, 19.4), p["cm_fin_silver"])

    ch_yaw = math.atan2(ch_y1 - ch_y0, ch_x1 - ch_x0) - 0.5 * math.pi
    c_ent = scope.child((0.5 * (ch_x0 + ch_x1) + 1.4, 0.5 * (ch_y0 + ch_y1) - 1.1, 0.16), ch_yaw)
    c_ent.box((0.0, -1.6, 3.6), (18.4, 3.6, 7.2), p["cm_col_stone"])
    c_ent.box((0.0, -0.8, 2.5), (10.6, 2.4, 5.0), p["cm_room_dk"])
    _quad_v(c_ent, -5.2, 0.35, 5.2, 0.35, 0.05, 4.85, p["cm_clear_glass"])
    for px_e in (-6.8, -5.3, 5.3, 6.8):
        c_ent.box((px_e, 0.25, 3.6), (1.15, 0.85, 7.2), p["cm_col_stone"])
    c_ent.text_3d("凯德MALL", (0.0, 0.48, 5.65), 0.92, p["cm_logo_navy"], local_yaw=0.0, max_width=8.6, bold=True, depth=0.08)
    c_ent.box((0.0, 1.55, 13.2), (12.8, 0.22, 6.2), p["cm_fin_silver"])
    c_ent.box((0.0, 1.68, 13.2), (12.2, 0.12, 5.7), p["cm_ad_red"])
    c_ent.text_3d("欢乐迎新季 · 凯德MALL", (0.0, 1.78, 13.4), 0.85, p["cm_ad_gold"], local_yaw=0.0, max_width=11.0, bold=True, depth=0.06)

    scope.box((28.5, 80.0, 2.4), (7.6, 13.5, 4.5), p["metro_grey"])
    scope.box((28.5, 80.0, 4.75), (8.2, 14.1, 0.32), p["cm_mullion_dk"])
    _quad_v(scope, 24.65, 84.5, 24.65, 75.5, 0.20, 3.60, p["cm_clear_glass"])
    _quad_v(scope, 25.4, 73.20, 31.6, 73.20, 1.10, 3.60, p["cm_clear_glass"])
    _quad_v(scope, 31.6, 86.80, 25.4, 86.80, 1.10, 3.60, p["cm_clear_glass"])
    scope.box((24.55, 80.0, 4.05), (0.20, 9.2, 0.72), p["cm_logo_navy"])
    scope.text_3d("地铁太阳宫站 C口", (24.40, 80.0, 4.05), 0.42, p["cm_sign_white"], local_yaw=-1.5707963, max_width=8.2, bold=True, depth=0.04)

    scope.box((68.0, 24.0, 28.0), (34.0, 38.0, 56.0), p["podium_charcoal"])
    scope.box((68.0, 24.0, 56.4), (34.8, 38.8, 0.8), p["cm_fin_silver"])
    scope.box((68.0, 24.0, 57.6), (18.0, 20.0, 1.8), p["podium_charcoal"])
    _quad_v(scope, 50.94, 42.0, 50.94, 6.0, 26.5, 55.2, p["podium_glass"])
    _quad_v(scope, 85.06, 6.0, 85.06, 42.0, 26.5, 55.2, p["podium_glass"])
    _quad_v(scope, 52.0, 43.06, 84.0, 43.06, 26.5, 55.2, p["podium_glass"])
    _quad_v(scope, 84.0, 4.94, 52.0, 4.94, 26.5, 55.2, p["podium_glass"])
    for ky_of in range(6, 43, 3):
        scope.box((50.80, float(ky_of), 41.0), (0.30, 0.14, 29.0), p["cm_fin_silver"])
        scope.box((85.20, float(ky_of), 41.0), (0.30, 0.14, 29.0), p["cm_fin_silver"])
    for kx_of in range(53, 84, 3):
        scope.box((float(kx_of), 43.20, 41.0), (0.14, 0.30, 29.0), p["cm_fin_silver"])
        scope.box((float(kx_of), 4.80, 41.0), (0.14, 0.30, 29.0), p["cm_fin_silver"])
    for hz_of in range(29, 55, 4):
        scope.box((68.0, 24.0, float(hz_of)), (34.3, 38.3, 0.22), p["cm_mullion_dk"])

    scope.box((66.0, -46.0, 25.0), (32.0, 34.0, 50.0), p["cm_spandrel"])
    scope.box((66.0, -46.0, 50.35), (32.8, 34.8, 0.7), p["cm_fin_silver"])
    _quad_v(scope, 49.94, -29.8, 49.94, -62.2, 26.5, 49.5, p["cm_FacetBlue"])
    _quad_v(scope, 82.06, -62.2, 82.06, -29.8, 26.5, 49.5, p["cm_FacetBlue"])
    _quad_v(scope, 50.8, -28.94, 81.2, -28.94, 26.5, 49.5, p["cm_FacetBlue"])
    _quad_v(scope, 81.2, -63.06, 50.8, -63.06, 26.5, 49.5, p["cm_FacetBlue"])
    for hz_b in range(28, 50, 4):
        scope.box((66.0, -46.0, float(hz_b)), (32.3, 34.3, 0.22), p["cm_fin_silver"])

    scope.box((28.6, -29.2, 17.0), (5.2, 109.0, 23.0), p["cm_room_dk"])
    for fz in (5.50, 9.35, 13.20, 17.05, 20.90, 24.75):
        scope.box((27.2, -29.2, fz), (2.9, 109.0, 0.24), p["cm_slab"])
        scope.box((25.56, -29.2, fz + 0.14), (0.16, 109.2, 0.32), p["cm_spandrel"])

    _quad_v(scope, 25.60, 25.55, 25.60, 8.00, 5.45, 27.10, p["cm_blue_glass"])
    _quad_v(scope, 25.60, 8.00, 25.60, -84.0, 5.45, 28.80, p["cm_blue_glass"])
    scope.box((25.54, 16.75, 27.08), (0.34, 17.6, 0.28), p["cm_mullion_dk"])
    scope.box((25.54, -38.0, 28.78), (0.34, 92.0, 0.30), p["cm_mullion_dk"])

    for km in range(44):
        my = -82.5 + km * 2.50
        z_m_top = 27.10 if my > 8.0 else 28.80
        scope.box((25.52, my, 0.5 * (5.45 + z_m_top)), (0.16, 0.10, z_m_top - 5.45), p["cm_mullion_dk"])
    for hz in (9.35, 13.20, 17.05, 20.90, 24.75):
        scope.box((25.52, -29.2, hz), (0.14, 109.2, 0.09), p["cm_mullion_dk"])
    for kf in range(55):
        fy = -21.5 + kf * 0.85
        scope.box((25.36, fy, 10.15), (0.32, 0.085, 9.10), p["cm_fin_silver"])

    for by_c, bz_c, bw, bh, bg_m, fg_m, btxt in (
        (19.6, 13.2, 4.8, 3.8, p["cm_ad_rose"], p["cm_sign_white"], "4F 品质烤肉"),
        (13.0, 14.3, 5.2, 3.9, p["cm_ad_rose"], p["cm_sign_white"], "苏式汤面 4F"),
        (4.6, 16.2, 5.4, 4.2, p["cm_ad_black"], p["cm_ad_gold"], "BHG 生活超市"),
        (-6.2, 18.2, 9.6, 4.8, p["cm_ad_red"], p["cm_sign_white"], "海底捞火锅"),
        (-21.5, 19.6, 11.2, 5.2, p["cm_col_stone"], p["cm_ad_red"], "凯德美食季"),
    ):
        scope.box((25.16, by_c, bz_c), (0.20, bw + 0.30, bh + 0.30), p["cm_fin_silver"])
        scope.box((25.04, by_c, bz_c), (0.10, bw, bh), bg_m)
        scope.text_3d(btxt, (24.92, by_c, bz_c), 0.72, fg_m, local_yaw=-1.5707963, max_width=bw - 0.6, bold=True, depth=0.06)

    scope.box((25.0, -18.0, 5.22), (1.60, 132.0, 0.56), p["cm_base_dark"])
    for col_y in range(-78, 26, 8):
        scope.box((24.55, float(col_y), 0.5 * (bz + 5.00)), (0.76, 0.76, 5.00 - bz), p["cm_col_stone"])

    n_pleats = 10
    dy_pl = 12.0 / n_pleats
    scope.box((23.50, 19.40, 4.66), (3.90, 11.8, 0.08), p["cm_soffit_warm"])
    for kp in range(n_pleats):
        py0 = 13.4 + kp * dy_pl
        py_mid = py0 + 0.5 * dy_pl
        py1 = py0 + dy_pl
        pleat_v = [
            (21.70, py0, 4.74), (25.55, py0, 4.86),
            (25.55, py_mid, 5.24), (21.32, py_mid, 5.20),
            (21.70, py1, 4.74), (25.55, py1, 4.86),
        ]
        scope.mesh(pleat_v, ((0, 1, 2, 3), (3, 2, 5, 4)), p["cm_canopy_grn"])
        scope.poly3d([(21.70, py0, 4.70), (21.30, py_mid, 5.18), (21.70, py_mid, 4.70)], p["cm_canopy_lt"])
        scope.poly3d([(21.30, py_mid, 5.18), (21.70, py1, 4.70), (21.70, py_mid, 4.70)], p["cm_canopy_grn"])
    scope.box((24.15, 19.40, 4.22), (2.4, 7.6, 0.72), p["cm_ad_black"])
    scope.text_3d("SEPHORA", (22.90, 19.40, 4.22), 0.52, p["cm_sign_white"], local_yaw=-1.5707963, max_width=5.6, bold=True, depth=0.05)

    _quad_v(scope, 25.55, 25.0, 25.55, -78.0, bz + 0.05, 4.92, p["cm_clear_glass"])
    disp_tones = (p["cm_ad_red"], p["cm_ad_gold"], p["cm_sign_white"], p["cm_canopy_grn"])
    for s_idx, sy_c in enumerate((-26.0, -18.0, -10.0, -2.0, 6.0, 18.0)):
        storefront_display(
            scope.child((25.85, float(sy_c), bz), -1.5707963),
            3.60,
            s_idx + 1,
            p["cm_mullion_dk"],
            p["cm_soffit_warm"],
            p["cm_col_stone"],
            disp_tones,
            clear_depth=2.55,
        )

    scope.box((21.85, 1.50, 3.75), (0.85, 1.55, 6.20), p["cm_base_dark"])
    scope.box((21.38, 1.50, 3.85), (0.08, 1.25, 4.20), p["cm_ad_red"])
    scope.box((21.85, 1.50, 6.95), (0.95, 1.65, 0.24), p["cm_fin_silver"])


def _build_residential_slab(scope, p, x0, x1, y0, y1, z_top, n_floors, wall_mat, accent_mat, *, variant: int = 0):
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    scope.box((cx, cy, 1.9), (wx, wy, 3.8), p["cm_base_dark"])

    if variant % 3 == 1:
        scope.box((cx - 0.16 * wx, cy, 0.5 * (3.8 + z_top - 4.5)), (0.66 * wx, wy - 0.2, z_top - 8.3), wall_mat)
        scope.box((cx + 0.14 * wx, cy, 0.5 * (3.8 + z_top)), (0.70 * wx, wy - 1.8, z_top - 3.8), wall_mat)
    else:
        scope.box((cx, cy, 0.5 * (3.8 + z_top)), (wx - 0.2, wy - 0.2, z_top - 3.8), wall_mat)

    scope.box((cx, cy, z_top + 0.35), (wx + 0.40, wy + 0.40, 0.70), p["res_trim"])
    if variant % 3 == 0:
        scope.box((cx, cy, z_top + 1.65), (0.48 * wx, 0.52 * wy, 1.90), accent_mat)
        scope.box((cx, cy, z_top + 2.75), (0.56 * wx, 0.60 * wy, 0.28), p["res_trim"])
    elif variant % 3 == 1:
        for px_r in (cx - 0.28 * wx, cx + 0.28 * wx):
            scope.box((px_r, cy, z_top + 1.35), (0.18 * wx, 0.62 * wy, 1.40), p["res_trim"])
    else:
        scope.box((cx, cy, z_top + 1.15), (0.72 * wx, 0.68 * wy, 1.10), wall_mat)

    fh = (z_top - 3.8) / max(1, n_floors)
    n_bx = max(2, int(wx // 4.5))
    n_by = max(2, int(wy // 4.5))
    for fi in range(n_floors):
        fz0 = 3.8 + fi * fh
        scope.box((cx, cy, fz0 + fh - 0.15), (wx + 0.16, wy + 0.16, 0.22), p["res_trim"])
        if fi % 2 == 0:
            scope.box((x0 - 0.24, cy, fz0 + 0.45), (0.44, 0.55 * wy, 0.85), p["res_trim"] if variant % 2 == 0 else accent_mat)
        for bi in range(n_by):
            by0 = y0 + 0.9 + bi * ((wy - 1.8) / n_by) + 0.32
            by1 = by0 + ((wy - 1.8) / n_by) - 0.64
            _quad_v(scope, x0 - 0.06, by1, x0 - 0.06, by0, fz0 + 0.32, fz0 + fh - 0.30, p["res_glass"])
            _quad_v(scope, x1 + 0.06, by0, x1 + 0.06, by1, fz0 + 0.32, fz0 + fh - 0.30, p["res_glass"])
        for bi in range(n_bx):
            bx0 = x0 + 0.9 + bi * ((wx - 1.8) / n_bx) + 0.32
            bx1 = bx0 + ((wx - 1.8) / n_bx) - 0.64
            _quad_v(scope, bx0, y0 - 0.06, bx1, y0 - 0.06, fz0 + 0.32, fz0 + fh - 0.30, p["res_glass"])
            _quad_v(scope, bx1, y1 + 0.06, bx0, y1 + 0.06, fz0 + 0.32, fz0 + fh - 0.30, p["res_glass"])

    if variant % 2 == 0:
        scope.box((x0 - 0.10, cy, 0.5 * (3.8 + z_top)), (0.26, 0.28 * wy, z_top - 3.8), accent_mat)
    else:
        for dy_sp in (-0.22 * wy, 0.22 * wy):
            scope.box((x0 - 0.10, cy + dy_sp, 0.5 * (3.8 + z_top)), (0.26, 0.14 * wy, z_top - 3.8), accent_mat)


def _avenue_streetwall_podium(
    ws,
    p,
    wx_c: float,
    wy_c: float,
    length: float,
    depth: float,
    z_top: float,
    yaw_along: float,
    wall_m: int,
    sign_t: str = "",
    with_portal: bool = True,
) -> None:
    sc = ws.child((wx_c, wy_c, 0.15), yaw_along)
    sc.box((0.0, 0.0, 2.05), (length, depth, 4.10), p["cm_base_dark"])
    sc.box((0.0, 0.0, 0.5 * (4.10 + z_top)), (length - 0.12, depth - 0.12, z_top - 4.10), wall_m)
    sc.box((0.0, 0.0, 4.22), (length + 0.36, depth + 0.36, 0.30), p["res_trim"])
    sc.box((0.0, 0.0, z_top + 0.25), (length + 0.56, depth + 0.56, 0.50), p["res_trim"])
    sc.box((0.0, 0.0, 1.95), (length - 1.2, depth - 1.2, 3.10), p["cm_soffit_warm"])

    n_bl = max(2, int((length - 1.6) // 4.6))
    step_l = (length - 1.6) / n_bl
    mid_ib = n_bl // 2
    for ib in range(n_bl):
        bx0 = -0.5 * (length - 1.6) + ib * step_l + 0.35
        bx1 = bx0 + step_l - 0.70
        yf_pos = 0.5 * depth + 0.05
        yf_neg = -0.5 * depth - 0.05
        if not (with_portal and ib == mid_ib):
            _quad_v(sc, bx1, yf_pos, bx0, yf_pos, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, bx0, yf_neg, bx1, yf_neg, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, bx1, yf_pos, bx0, yf_pos, 4.95, z_top - 0.75, p["hotel_glass"])
        _quad_v(sc, bx0, yf_neg, bx1, yf_neg, 4.95, z_top - 0.75, p["hotel_glass"])
        px_pil = bx0 - 0.35
        sc.box((px_pil, 0.0, 0.5 * z_top), (0.34, depth + 0.24, z_top), p["hotel_grid"])

    if with_portal:
        p_xc = -0.5 * (length - 1.6) + (mid_ib + 0.5) * step_l
        _add_forecourt_portal(sc, p, p_xc, 0.5 * depth, min(4.2, step_l + 0.6), height=3.65)

    n_bd = max(2, int((depth - 1.6) // 4.2))
    step_d = (depth - 1.6) / n_bd
    for jd in range(n_bd):
        dy0 = -0.5 * (depth - 1.6) + jd * step_d + 0.35
        dy1 = dy0 + step_d - 0.70
        xf_neg = -0.5 * length - 0.05
        xf_pos = 0.5 * length + 0.05
        _quad_v(sc, xf_neg, dy1, xf_neg, dy0, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, xf_pos, dy0, xf_pos, dy1, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, xf_neg, dy1, xf_neg, dy0, 4.95, z_top - 0.75, p["hotel_glass"])
        _quad_v(sc, xf_pos, dy0, xf_pos, dy1, 4.95, z_top - 0.75, p["hotel_glass"])

    # Structured 3D architectural fascia frame & trim bar (no unverified invented store names!)
    f_len = min(13.0, 0.65 * length)
    sc.box((0.0, 0.5 * depth + 0.24, 4.30), (f_len + 0.36, 0.24, 0.88), p["cm_fin_silver"])
    sc.box((0.0, 0.5 * depth + 0.32, 4.30), (f_len, 0.18, 0.70), p["cm_logo_navy"])
    sc.box((0.0, 0.5 * depth + 0.42, 4.30), (f_len * 0.72, 0.08, 0.16), p["cm_sign_white"])
    if sign_t:
        sc.text_3d(sign_t, (0.0, 0.5 * depth + 0.44, 4.30), 0.40, p["cm_sign_white"], local_yaw=3.14159265, max_width=11.5, bold=True, depth=0.04)


def _build_unicom_grey_corner_building(ws, p, wx_c: float, wy_c: float, yaw_along: float) -> None:
    """3-story classical grey-stone corner commercial building (`中国联通 3层灰石材街角楼`, `BD_007 C09-BY-F/R`) with recessed forecourt entrance!"""
    L, D, H = 26.0, 14.5, 12.6
    sc = ws.child((wx_c, wy_c, 0.15), yaw_along)
    sc.box((0.0, 0.0, 0.5 * H), (L, D, H), p["unicom_stone"])
    for z_c, h_c, out_c in ((4.05, 0.36, 0.42), (8.10, 0.26, 0.30), (11.65, 0.48, 0.65), (12.55, 0.28, 0.40)):
        sc.box((0.0, 0.0, z_c), (L + out_c, D + out_c, h_c), p["unicom_cornice"])
    # Deep blue 1F awning canopy along street & north corner faces (`C09-BY-F` right!)
    sc.box((0.0, 0.5 * D + 0.75, 3.45), (L + 0.4, 1.5, 0.34), p["unicom_blue"])
    sc.box((0.5 * L + 0.65, 0.0, 3.45), (1.3, D + 0.4, 0.34), p["unicom_blue"])
    # Recessed street-level forecourt entrance portal (`补前场沿街入口`) on streetward `+Y` face (`ib = 2`, centered!)
    _add_forecourt_portal(sc, p, -0.3, 0.5 * D, 4.4, height=3.35)
    for ib in range(5):
        bx0 = -10.5 + ib * 4.4
        bx1 = bx0 + 2.8
        sc.box((bx0 - 0.55, 0.0, 0.5 * H), (0.48, D + 0.30, H), p["unicom_cornice"])
        for fz0, fz1 in ((0.25, 3.10), (4.65, 7.55), (8.55, 11.15)):
            if not (ib == 2 and fz0 < 1.0):
                _quad_v(sc, bx1, 0.5 * D + 0.06, bx0, 0.5 * D + 0.06, fz0, fz1, p["hotel_glass"])
            _quad_v(sc, bx0, -0.5 * D - 0.06, bx1, -0.5 * D - 0.06, fz0, fz1, p["hotel_glass"])
    for jd in range(3):
        dy0 = -5.0 + jd * 3.8
        dy1 = dy0 + 2.3
        for fz0, fz1 in ((0.25, 3.10), (4.65, 7.55), (8.55, 11.15)):
            _quad_v(sc, -0.5 * L - 0.06, dy1, -0.5 * L - 0.06, dy0, fz0, fz1, p["hotel_glass"])
            _quad_v(sc, 0.5 * L + 0.06, dy0, 0.5 * L + 0.06, dy1, fz0, fz1, p["hotel_glass"])


def _build_surrounding_and_northern_streetwalls(scope, p):
    ws = world_scope(scope)

    # 1. Preserved Southern West Hotel Podium & Towers (`TYG_02`)
    scope.box((-58.8, 28.0, 9.8), (54.5, 80.0, 19.6), p["hotel_stone"])
    scope.box((-58.8, 28.0, 19.95), (55.4, 80.9, 0.70), p["hotel_grid"])
    scope.box((-58.8, 28.0, 6.20), (55.0, 80.4, 0.42), p["hotel_grid"])
    for gy in range(-10, 68, 5):
        scope.box((-31.42, float(gy), 9.8), (0.32, 0.55, 19.6), p["hotel_grid"])
        if gy < 63 and not (34 <= gy <= 49):
            for fz_l in ((1.6, 5.2), (7.2, 10.2), (11.4, 14.4), (15.6, 18.6)):
                _quad_v(scope, -31.50, float(gy) + 0.7, -31.50, float(gy) + 4.3, fz_l[0], fz_l[1], p["hotel_glass"])
                _quad_v(scope, -86.10, float(gy) + 4.3, -86.10, float(gy) + 0.7, fz_l[0], fz_l[1], p["hotel_glass"])
                scope.box((-31.46, float(gy) + 2.5, fz_l[0] - 0.14), (0.24, 3.7, 0.22), p["hotel_grid"])
    for gx_n in range(-82, -34, 6):
        for fz_l in ((1.8, 5.2), (7.2, 10.2), (11.4, 14.4), (15.6, 18.6)):
            _quad_v(scope, float(gx_n) + 4.2, 68.06, float(gx_n) + 0.8, 68.06, fz_l[0], fz_l[1], p["hotel_glass"])
            _quad_v(scope, float(gx_n) + 0.8, -12.06, float(gx_n) + 4.2, -12.06, fz_l[0], fz_l[1], p["hotel_glass"])
    scope.box((-33.0, 42.0, 4.5), (3.2, 14.6, 9.0), p["cm_room_dk"])
    _quad_v(scope, -32.2, 35.2, -32.2, 48.8, 0.2, 8.4, p["hotel_glass"])
    for py_col in (35.2, 39.7, 44.3, 48.8):
        scope.box((-31.55, py_col, 4.5), (0.75, 0.75, 9.0), p["hotel_stone"])
    scope.box((-29.6, 42.0, 5.75), (3.8, 8.4, 0.42), p["cm_ad_red"])
    scope.box((-27.68, 42.0, 5.95), (0.14, 8.6, 0.48), p["cm_fin_silver"])
    _build_residential_slab(scope, p, -66.0, -34.0, -18.0, 14.0, 57.0, 18, p["hotel_stone"], p["hotel_grid"], variant=0)

    scope.box((-22.85, 56.0, 1.35), (0.18, 76.0, 2.40), p["hoard_green"])
    for hy_p in range(18, 96, 4):
        scope.box((-22.80, float(hy_p), 1.40), (0.26, 0.16, 2.52), p["cm_fin_silver"])

    _build_residential_slab(scope, p, 34.0, 72.0, -206.0, -138.0, 48.0, 14, p["res_slate"], p["res_trim"], variant=0)
    _build_residential_slab(scope, p, 87.0, 143.0, -144.0, -106.0, 26.0, 7, p["res_warm"], p["res_trim"], variant=1)
    _build_residential_slab(scope, p, -88.0, -38.0, -86.0, -42.0, 62.0, 20, p["res_cream"], p["res_trim"], variant=2)
    _build_residential_slab(scope, p, -92.0, -42.0, -152.0, -106.0, 58.0, 19, p["res_warm"], p["res_trim"], variant=1)

    # 2. SE (Right) Northern Corridor (`Y = 6735 -> 6994`) with recessed forecourt entrances (`前场沿街入口`):
    scope.box((62.0, 182.0, 8.2), (66.0, 64.0, 16.4), p["podium_charcoal"])
    scope.box((62.0, 182.0, 16.6), (66.8, 64.8, 0.45), p["cm_fin_silver"])
    _quad_v(scope, 28.9, 213.5, 28.9, 150.5, 1.2, 15.6, p["podium_glass"])
    _quad_v(scope, 95.1, 150.5, 95.1, 213.5, 1.2, 15.6, p["podium_glass"])
    _quad_v(scope, 29.5, 149.9, 94.5, 149.9, 1.2, 15.6, p["podium_glass"])
    _quad_v(scope, 94.5, 214.1, 29.5, 214.1, 1.2, 15.6, p["podium_glass"])
    for kf in range(26):
        fy = 151.5 + kf * 2.4
        scope.box((28.75, fy, 8.4), (0.35, 0.16, 15.8), p["cm_fin_silver"])
        scope.box((95.25, fy, 8.4), (0.35, 0.16, 15.8), p["cm_fin_silver"])
    for kf_s in range(24):
        fx = 31.0 + kf_s * 2.6
        scope.box((fx, 149.75, 8.4), (0.16, 0.35, 15.8), p["cm_fin_silver"])
        scope.box((fx, 214.25, 8.4), (0.16, 0.35, 15.8), p["cm_fin_silver"])

    av_yaw_se = math.radians(54.0)
    av_yaw_nw = math.radians(54.0 + 180.0)
    _avenue_streetwall_podium(ws, p, -1186.0, 6852.0, 52.0, 14.0, 9.6, av_yaw_se, p["hotel_stone"], "", with_portal=True)
    _avenue_streetwall_podium(ws, p, -1140.0, 6915.0, 48.0, 14.0, 10.2, av_yaw_se, p["res_cream"], "", with_portal=True)
    _build_unicom_grey_corner_building(ws, p, -1101.5, 6969.0, av_yaw_se)

    _build_residential_slab(ws, p, -1183.5, -1151.8, 6821.0, 6853.0, 74.0, 23, p["res_cream"], p["res_slate"], variant=0)
    _build_residential_slab(ws, p, -1150.4, -1118.2, 6871.0, 6902.5, 79.0, 25, p["res_orange"], p["res_trim"], variant=1)
    _build_residential_slab(ws, p, -1111.9, -1080.4, 6919.1, 6950.1, 76.0, 24, p["res_orange"], p["res_trim"], variant=2)
    _build_residential_slab(ws, p, -1093.0, -1044.0, 6953.8, 6974.0, 81.0, 26, p["res_orange"], p["res_trim"], variant=1)
    _build_residential_slab(ws, p, -1059.0, -1027.2, 6916.5, 6948.0, 72.0, 23, p["res_cream"], p["res_orange"], variant=0)
    _build_residential_slab(ws, p, -1114.5, -1025.0, 6802.5, 6828.5, 68.0, 21, p["res_warm"], p["res_slate"], variant=2)

    # 3. NW (Left) Opposite Street-Wall — `BD_007 C09-BY-F/R` green hoarding + recessed courtyard portal & 2F white pavilion!
    _avenue_streetwall_podium(ws, p, -1288.0, 6814.0, 58.0, 14.0, 10.4, av_yaw_nw, p["hotel_stone"], "", with_portal=True)
    _avenue_streetwall_podium(ws, p, -1240.0, 6880.0, 56.0, 14.0, 9.8, av_yaw_nw, p["res_cream"], "", with_portal=True)

    hoard_sc = ws.child((-1175.0, 6961.0, 0.15), av_yaw_nw)
    # Split hoarding into two wings flanking a recessed street-level courtyard entrance gate (`前场沿街入口`, `x = 18..25 m`!)
    hoard_sc.box((-11.0, 4.6, 1.45), (54.0, 0.36, 2.90), p["turf_hoard"])
    hoard_sc.box((-11.0, 4.6, 2.98), (54.4, 0.52, 0.18), p["unicom_cornice"])
    hoard_sc.box((31.5, 4.6, 1.45), (13.0, 0.36, 2.90), p["turf_hoard"])
    hoard_sc.box((31.5, 4.6, 2.98), (13.4, 0.52, 0.18), p["unicom_cornice"])
    for hp in (-36, -30, -24, -18, -12, -6, 0, 6, 12, 16, 25, 31, 37):
        hoard_sc.box((float(hp), 4.6, 1.50), (0.32, 0.48, 3.00), p["cm_fin_silver"])
    # Recessed courtyard gate piers, canopy lintel, setback security booth & double iron gates (`x = 20.5`, facing SE onto NW sidewalk!)
    for gx_p in (16.4, 24.6):
        hoard_sc.box((gx_p, 4.4, 1.75), (0.85, 0.85, 3.50), p["cm_col_stone"])
    hoard_sc.box((20.5, 4.4, 3.65), (9.4, 1.25, 0.36), p["cm_mullion_dk"])
    hoard_sc.box((20.5, 3.2, 0.03), (8.2, 3.2, 0.06), p["step_granite"])
    hoard_sc.box((20.5, 2.5, 1.15), (7.2, 0.12, 2.20), p["podium_charcoal"])
    hoard_sc.box((24.0, 2.4, 1.35), (2.2, 2.2, 2.70), p["mod_white"])
    _quad_v(hoard_sc, 24.9, 3.55, 23.1, 3.55, 0.85, 2.25, p["cm_clear_glass"])

    # 2F crisp white modular pavilion (`中建玖合府白二层裙房`)
    hoard_sc.box((4.0, -3.5, 3.85), (26.0, 12.6, 7.70), p["mod_white"])
    hoard_sc.box((4.0, -3.5, 7.82), (26.6, 13.2, 0.24), p["cm_fin_silver"])
    for wx_m in (-7, -2, 3, 8, 13):
        _quad_v(hoard_sc, float(wx_m) + 3.0, 2.86, float(wx_m), 2.86, 0.6, 3.2, p["hotel_glass"])
        _quad_v(hoard_sc, float(wx_m) + 3.0, 2.86, float(wx_m), 2.86, 4.5, 6.9, p["hotel_glass"])
        _quad_v(hoard_sc, float(wx_m), -9.86, float(wx_m) + 3.0, -9.86, 4.5, 6.9, p["hotel_glass"])
    hoard_sc.beam((-7.5, 3.55, 0.2), (-2.2, 3.55, 4.1), 0.22, 0.90, p["mod_white"])
    hoard_sc.beam((-7.5, 3.98, 1.1), (-2.2, 3.98, 5.0), 0.06, 0.06, p["cm_fin_silver"])

    _build_residential_slab(ws, p, -1352.0, -1312.0, 6805.0, 6835.0, 71.0, 22, p["res_cream"], p["res_warm"], variant=1)
    _build_residential_slab(ws, p, -1305.0, -1265.0, 6862.0, 6894.0, 66.0, 21, p["res_taupe"], p["res_trim"], variant=2)
    _build_residential_slab(ws, p, -1262.0, -1222.0, 6918.0, 6950.0, 76.0, 24, p["res_pearl"], p["res_slate"], variant=0)
    _build_residential_slab(ws, p, -1228.0, -1192.0, 6964.0, 6994.0, 73.0, 23, p["res_warm"], p["res_trim"], variant=1)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_capitamall_and_north_corner(root, p)
    _build_surrounding_and_northern_streetwalls(root, p)
