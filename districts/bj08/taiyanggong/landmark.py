"""BJ08 C09 `taiyanggong` landmarks — CapitaMall north corner (`C09-KD-R`), northern street-walls & rear office skyline.

Direct BJ08 improvements from `BD_004 C09-KD-F / C09-KD-R`, `TYG_02` & `source.sqlite`:
  1. CapitaMall North Corner (`凯德转角`, `ly in [48.35, 86.0]`, per `C09-KD-R.png`):
     - Adds the 45-degree chamfered blue-glass north corner (`(22.8, 48.35) -> (36.5, 68.5)`) & north Taiyanggong South St
       curtain-wall return (`(36.5, 68.5) -> (88.0, 72.0)`), double-height recessed white-stone corner portal (`凯德MALL`),
       festive upper corner billboard, grey Metro Line 10 `太阳宫站` entrance pavilion (`w331378721`) on the corner plaza,
       and the twin rear office high-rises (vertical-finned grey tower + faceted blue-glass tower) seen in `C09-KD-R.png`!
  2. Northern Avenue Street-Walls up to `Y = 7000` (`补对街街墙`, flanking `Route_01` `[-1162, 6930]`):
     - SE (right) street-wall: Taiyanggong Plaza dark vertical-finned podium (`w669450402`), 2F streetfront retail
       podiums parallel to `w237584841`, and real OSM `太阳公元` residential high-rises (`w297128597`, `w297128596`,
       `w297128592`, `w297128594`, `w297128593`) in exact World ENU coordinates inside `[-2000, 6000, -1000, 7000]`!
     - NW (left) opposite street-wall (`对街街墙`): continuous 2-to-3F stone-and-glass community retail podiums,
       garden walls & 20-to-26F varied residential towers parallel to `w1424051981` all the way to `Y = 6988`!
  3. Preserves all 6 `storefront.display` bays (`0 / 6` blocked).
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
        "res_taupe": ir.mat("TYG_L_ResTaupe", "#b7a08e", kind="plain", rough=0.68),
        "res_pearl": ir.mat("TYG_L_ResPearlGrey", "#cfd4d8", kind="plain", rough=0.64),
        "res_slate": ir.mat("TYG_L_ResBlueGrey", "#5f6e7c", kind="plain", rough=0.64),
        "res_trim": ir.mat("TYG_L_ResTrim", "#efece4", kind="plain", rough=0.56),
        "res_glass": ir.mat("TYG_L_ResWindow", "#273e52", kind="facade_glass", rough=0.09, metal=0.20),
        "hotel_stone": ir.mat("TYG_L_LeftStone", "#dcd8cf", kind="plain", rough=0.62),
        "hotel_grid": ir.mat("TYG_L_LeftPilaster", "#b8b3a9", kind="plain", rough=0.58),
        "hotel_glass": ir.mat("TYG_L_LeftBronzeGlass", "#2d3a42", kind="facade_glass", rough=0.09, metal=0.22),
        "hoard_green": ir.mat("TYG_L_HoardGreen", "#1d4d3e", kind="paint", rough=0.62),
    }


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_capitamall_and_north_corner(scope, p):
    """CapitaMall Taiyanggong (`w669450403`) + BJ08 North-Corner Chamfered Portal, Metro Entrance & Rear Office Towers (`C09-KD-R`)."""
    bz = MALL_TERRACE_Z  # 0.65 m

    scope.box((99.0, -8.0, 13.8), (138.0, 152.0, 26.3), p["cm_spandrel"])
    _quad_v(scope, 29.40, 48.0, 29.40, -82.0, bz, 5.45, p["cm_room_dk"])

    # 1. Projecting West-North Cantilevered Blue-Glass & Vertical-Louver Volume (`ly in [25.5, 48.4]`)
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

    # 2. BJ08 NEW: Chamfered North-Corner Curtain Wall, White-Stone `凯德MALL` Corner Portal, Metro Pavilion & Rear Office High-Rises (`C09-KD-R`!)
    #    - Chamfered upper blue-glass corner `(22.80, 48.35) -> (38.5, 68.0)` (`Z = 7.40..25.65 m`) + North elevation `(38.5, 68.0) -> (94.0, 70.0)`!
    ch_x0, ch_y0 = 22.80, 48.35
    ch_x1, ch_y1 = 38.50, 68.00
    _quad_v(scope, ch_x0, ch_y0, ch_x1, ch_y1, 7.40, 25.65, p["cm_blue_glass"])
    _quad_v(scope, ch_x1, ch_y1, 94.0, 70.0, 6.20, 25.65, p["cm_blue_deep"])
    # Backing mass behind chamfer & north return
    chamfer_prism = [(23.2, 48.2), (38.6, 67.8), (94.0, 69.8), (94.0, 44.0), (28.0, 44.0)]
    scope.prism(chamfer_prism, 7.35, 25.55, p["cm_spandrel"])
    # Gridded dark mullions across the chamfered corner glass (`C09-KD-R` left-center!)
    for ku in range(9):
        u_c = ku / 8.0
        mx_c = ch_x0 + (ch_x1 - ch_x0) * u_c
        my_c = ch_y0 + (ch_y1 - ch_y0) * u_c
        scope.beam((mx_c, my_c, 7.40), (mx_c, my_c, 25.65), 0.16, 0.16, p["cm_mullion_dk"])
    for fz_c in (7.45, 11.2, 15.0, 18.8, 22.6, 25.6):
        scope.beam((ch_x0, ch_y0, fz_c), (ch_x1, ch_y1, fz_c), 0.22, 0.22, p["cm_mullion_dk"])

    # Recessed 2-story white-stone & glass North-Corner Main Entrance (`凯德MALL`, under the `Z = 7.40 m` chamfered overhang!)
    ch_yaw = math.atan2(ch_y1 - ch_y0, ch_x1 - ch_x0) - 0.5 * math.pi  # Outward normal NW (~ +141 deg)
    c_ent = scope.child((0.5 * (ch_x0 + ch_x1) + 1.4, 0.5 * (ch_y0 + ch_y1) - 1.1, 0.16), ch_yaw)
    c_ent.box((0.0, -1.6, 3.6), (18.4, 3.6, 7.2), p["cm_col_stone"])
    c_ent.box((0.0, -0.8, 2.5), (10.6, 2.4, 5.0), p["cm_room_dk"])
    _quad_v(c_ent, -5.2, 0.35, 5.2, 0.35, 0.05, 4.85, p["cm_clear_glass"])
    for px_e in (-6.8, -5.3, 5.3, 6.8):
        c_ent.box((px_e, 0.25, 3.6), (1.15, 0.85, 7.2), p["cm_col_stone"])
    c_ent.text_3d("凯德MALL", (0.0, 0.48, 5.65), 0.92, p["cm_logo_navy"], local_yaw=0.0, max_width=8.6, bold=True, depth=0.08)
    # Festive colorful upper corner billboard mounted on the chamfered curtain wall (`C09-KD-R`!)
    c_ent.box((0.0, 1.55, 13.2), (12.8, 0.22, 6.2), p["cm_fin_silver"])
    c_ent.box((0.0, 1.68, 13.2), (12.2, 0.12, 5.7), p["cm_ad_red"])
    c_ent.text_3d("欢乐迎新季 · 凯德MALL", (0.0, 1.78, 13.4), 0.85, p["cm_ad_gold"], local_yaw=0.0, max_width=11.0, bold=True, depth=0.06)

    # Metro Line 10 `太阳宫站` Silver-Grey Box Entrance Pavilion (`w331378721`, `C09-KD-R` far-left of corner plaza!)
    scope.box((28.5, 80.0, 2.4), (7.6, 13.5, 4.5), p["metro_grey"])
    scope.box((28.5, 80.0, 4.75), (8.2, 14.1, 0.32), p["cm_mullion_dk"])
    _quad_v(scope, 24.65, 84.5, 24.65, 75.5, 0.20, 3.60, p["cm_clear_glass"])
    scope.box((24.55, 80.0, 4.05), (0.20, 9.2, 0.72), p["cm_logo_navy"])
    scope.text_3d("地铁太阳宫站 C口", (24.40, 80.0, 4.05), 0.42, p["cm_sign_white"], local_yaw=-1.5707963, max_width=8.2, bold=True, depth=0.04)

    # Twin Background Office High-Rise Towers behind CapitaMall (`C09-KD-R` upper-center & upper-right skyline!):
    #   a) Grey vertical-finned office high-rise (`lx = 68.0, ly = 24.0, Z = 0..56.0 m`)
    scope.box((68.0, 24.0, 28.0), (34.0, 38.0, 56.0), p["podium_charcoal"])
    scope.box((68.0, 24.0, 56.4), (34.8, 38.8, 0.8), p["cm_fin_silver"])
    _quad_v(scope, 50.9, 42.0, 50.9, 6.0, 28.5, 55.2, p["podium_glass"])
    _quad_v(scope, 51.0, 43.1, 85.0, 43.1, 28.5, 55.2, p["podium_glass"])
    for ky_of in range(6, 43, 2):
        scope.box((50.75, float(ky_of), 42.0), (0.32, 0.14, 27.0), p["cm_fin_silver"])
    #   b) Faceted crystal-blue glass office tower further SW (`lx = 66.0, ly = -46.0, Z = 0..50.0 m`)
    scope.box((66.0, -46.0, 25.0), (32.0, 34.0, 50.0), p["cm_FacetBlue"])
    _quad_v(scope, 49.9, -29.5, 49.9, -62.5, 29.0, 49.5, p["cm_FacetBlue"])
    _quad_v(scope, 50.0, -28.9, 82.0, -28.9, 29.0, 49.5, p["cm_FacetBlue"])

    # 3. Main Stepped West Blue-Glass Curtain Wall (`ly in [-84.0, +25.55]`), Louvers, Chevron Canopy & 6 Storefronts (`preserved`)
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
    """Articulated Beijing high-rise residential tower (works in either local `scope` or `world_scope`!)."""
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


def _avenue_streetwall_podium(ws, p, wx_c: float, wy_c: float, length: float, depth: float, z_top: float, yaw_along: float, wall_m: int, sign_t: str) -> None:
    """2F/3F streetfront commercial/community podium rotated parallel to Taiyanggong Middle Rd (`36 deg`)."""
    sc = ws.child((wx_c, wy_c, 0.15), yaw_along)
    sc.box((0.0, 0.0, 0.5 * z_top), (length, depth, z_top), wall_m)
    sc.box((0.0, 0.0, z_top + 0.24), (length + 0.5, depth + 0.5, 0.48), p["res_trim"])
    for side_y in (-1.0, 1.0):
        yf = side_y * (0.5 * depth + 0.05)
        if side_y > 0:
            _quad_v(sc, 0.45 * length, yf, -0.45 * length, yf, 0.15, 3.85, p["cm_clear_glass"])
            _quad_v(sc, 0.44 * length, yf, -0.44 * length, yf, 5.10, z_top - 0.9, p["hotel_glass"])
        else:
            _quad_v(sc, -0.45 * length, yf, 0.45 * length, yf, 0.15, 3.85, p["cm_clear_glass"])
            _quad_v(sc, -0.44 * length, yf, 0.44 * length, yf, 5.10, z_top - 0.9, p["hotel_glass"])
    sc.box((0.0, 0.5 * depth + 0.22, 4.30), (min(13.0, 0.65 * length), 0.28, 0.82), p["cm_logo_navy"])
    sc.text_3d(sign_t, (0.0, 0.5 * depth + 0.40, 4.30), 0.40, p["cm_sign_white"], local_yaw=3.14159265, max_width=11.5, bold=True, depth=0.04)


def _build_surrounding_and_northern_streetwalls(scope, p):
    """Southern blocks (`preserved`) + Exact World-ENU Northern Street-Walls (`Y = 6760 -> 6996`, flanking `Route_01`!)."""
    ws = world_scope(scope)

    # 1. Preserved Left-Foreground (`-X`, `w297128516`) Stone & Bronze-Glass Podium + Tower + Southern Residential Towers
    scope.box((-58.8, 28.0, 9.8), (54.5, 80.0, 19.6), p["hotel_stone"])
    scope.box((-58.8, 28.0, 19.95), (55.4, 80.9, 0.70), p["hotel_grid"])
    scope.box((-58.8, 28.0, 6.20), (55.0, 80.4, 0.42), p["hotel_grid"])
    for gy in range(-10, 68, 5):
        scope.box((-31.42, float(gy), 9.8), (0.32, 0.55, 19.6), p["hotel_grid"])
        if gy < 63 and not (34 <= gy <= 49):
            for fz_l in ((1.6, 5.2), (7.2, 10.2), (11.4, 14.4), (15.6, 18.6)):
                _quad_v(scope, -31.50, float(gy) + 0.7, -31.50, float(gy) + 4.3, fz_l[0], fz_l[1], p["hotel_glass"])
                scope.box((-31.46, float(gy) + 2.5, fz_l[0] - 0.14), (0.24, 3.7, 0.22), p["hotel_grid"])
    for gx_n in range(-78, -34, 6):
        for fz_l in ((7.2, 10.2), (11.4, 14.4), (15.6, 18.6)):
            _quad_v(scope, float(gx_n) + 4.2, 68.05, float(gx_n) + 0.8, 68.05, fz_l[0], fz_l[1], p["hotel_glass"])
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
    scope.box((115.0, -125.0, 9.5), (56.0, 38.0, 19.0), p["res_warm"])
    _build_residential_slab(scope, p, -88.0, -38.0, -86.0, -42.0, 62.0, 20, p["res_cream"], p["res_trim"], variant=2)
    _build_residential_slab(scope, p, -92.0, -42.0, -152.0, -106.0, 58.0, 19, p["res_warm"], p["res_trim"], variant=1)

    # 2. SE (Right) Northern Corridor (`Y = 6735 -> 6994`):
    #    - Taiyanggong Plaza (`太阳宫广场 w669450402`) 4F Dark Vertical-Finned Podium (`ly in [150, 214]`)
    scope.box((62.0, 182.0, 8.2), (66.0, 64.0, 16.4), p["podium_charcoal"])
    _quad_v(scope, 28.9, 213.5, 28.9, 150.5, 1.2, 15.6, p["podium_glass"])
    _quad_v(scope, 29.0, 149.9, 94.5, 149.9, 1.2, 15.6, p["podium_glass"])
    for kf in range(26):
        fy = 151.5 + kf * 2.4
        scope.box((28.75, fy, 8.4), (0.35, 0.16, 15.8), p["cm_fin_silver"])
    for kf_s in range(24):
        fx = 31.0 + kf_s * 2.6
        scope.box((fx, 149.75, 8.4), (0.16, 0.35, 15.8), p["cm_fin_silver"])

    #    - Continuous SE 2F/3F Streetfront Commercial Podiums parallel to `w237584841` (`36 deg`, yaw `0.942 rad`)
    av_yaw_se = math.radians(54.0)      # Local `+X` along NE avenue (`36 deg` from north = `54 deg` CCW from east), `+Y` faces NW road!
    av_yaw_nw = math.radians(54.0 + 180.0)  # `+Y` faces SE road!
    _avenue_streetwall_podium(ws, p, -1186.0, 6852.0, 52.0, 14.0, 9.6, av_yaw_se, p["hotel_stone"], "太阳公元商业街")
    _avenue_streetwall_podium(ws, p, -1138.0, 6918.0, 56.0, 14.0, 10.2, av_yaw_se, p["res_cream"], "社区银行 · 精品超市")
    _avenue_streetwall_podium(ws, p, -1094.0, 6978.0, 34.0, 13.0, 9.8, av_yaw_se, p["hotel_stone"], "太阳宫北街生活汇")

    #    - Real OSM `太阳公元` High-Rise Residential Towers in exact World ENU coordinates (`all strictly inside [-1998, 6002, -1002, 6998]`!):
    _build_residential_slab(ws, p, -1183.5, -1151.8, 6821.0, 6853.0, 74.0, 23, p["res_cream"], p["res_slate"], variant=0)   # w297128597
    _build_residential_slab(ws, p, -1150.4, -1118.2, 6871.0, 6902.5, 79.0, 25, p["res_warm"], p["res_slate"], variant=1)    # w297128596
    _build_residential_slab(ws, p, -1111.9, -1080.4, 6919.1, 6950.1, 76.0, 24, p["res_pearl"], p["podium_charcoal"], variant=2)  # w297128592 (right of Route_01!)
    _build_residential_slab(ws, p, -1093.0, -1044.0, 6953.8, 6974.0, 81.0, 26, p["res_taupe"], p["res_trim"], variant=1)    # w297128594 (ahead-right of Route_01!)
    _build_residential_slab(ws, p, -1059.0, -1027.2, 6916.5, 6948.0, 72.0, 23, p["res_cream"], p["res_warm"], variant=0)    # w297128593
    _build_residential_slab(ws, p, -1114.5, -1025.0, 6802.5, 6828.5, 68.0, 21, p["res_warm"], p["res_slate"], variant=2)    # w297128599

    # 3. NW (Left) Opposite Street-Wall (`补对街街墙`, `Y = 6780 -> 6992`, directly flanking `w1424051981` & `Route_01` left!):
    _avenue_streetwall_podium(ws, p, -1288.0, 6814.0, 58.0, 14.0, 10.4, av_yaw_nw, p["hotel_stone"], "丰和园沿街商业")
    _avenue_streetwall_podium(ws, p, -1240.0, 6880.0, 56.0, 14.0, 9.8, av_yaw_nw, p["res_cream"], "太阳宫中路便民街")
    _avenue_streetwall_podium(ws, p, -1192.0, 6946.0, 54.0, 14.0, 10.6, av_yaw_nw, p["hotel_stone"], "新纪家园社区商业")
    _avenue_streetwall_podium(ws, p, -1162.0, 6981.0, 20.0, 12.0, 9.6, av_yaw_nw, p["res_cream"], "北口药房")

    # NW High-Rise Residential Skyline flanking the avenue all the way to `Y = 6994` (`strictly <= 6998`!)
    _build_residential_slab(ws, p, -1352.0, -1312.0, 6805.0, 6835.0, 71.0, 22, p["res_cream"], p["res_warm"], variant=1)
    _build_residential_slab(ws, p, -1305.0, -1265.0, 6862.0, 6894.0, 66.0, 21, p["res_taupe"], p["res_trim"], variant=2)
    _build_residential_slab(ws, p, -1262.0, -1222.0, 6918.0, 6950.0, 76.0, 24, p["res_pearl"], p["res_slate"], variant=0)
    _build_residential_slab(ws, p, -1218.0, -1178.0, 6964.0, 6994.0, 73.0, 23, p["res_warm"], p["res_trim"], variant=1)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_capitamall_and_north_corner(root, p)
    _build_surrounding_and_northern_streetwalls(root, p)
