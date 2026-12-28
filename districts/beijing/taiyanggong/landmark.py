"""CapitaMall Taiyanggong (`凯德MALL`, `w669450403`), Taiyanggong Plaza (`w669450402`) & surrounding residential high-rises (`taiyanggong`).

Key two-angle verified architectural relationships (`TYG_02_axis` & `TYG_02_facade`):
  1. CapitaMall Taiyanggong (`lx in [23.8, 171.0], ly in [-88.0, +62.0]`):
     - Stepped sky-blue reflective mirror curtain wall (`facade_glass`, `Z = 0.65..28.6 m`) backed by real
       interior slabs & dark spandrels so opposite-side white residential towers reflect naturally in the glass.
     - Projecting northern vertical-finned corner volume (`ly in [25.5, 48.4], lx = 23.8, Z = 5.5..25.4 m`)
       bearing the dark-blue 3D `CapitaMall 凯德MALL` sign over a clear 1F/2F corner glass vitrine.
     - Main NW commercial facade (`ly in [-84.0, +25.5], lx = 25.6, Z = 0.65..28.6 m`) with silver vertical
       aluminum louvers (`Z = 5.5..14.8 m`), red/burgundy/black framed wall billboards (`海底捞火锅`, `苏式汤面 4F`,
       `4F 烤肉`, `BHG`), green-chevron `SEPHORA` entrance canopy, standalone mall directory totem (`lx = 21.6`),
       and 6 `beijing_assets.storefront.display(..., clear_depth=2.55)` bays with zero solid-wall occlusions.
  2. Taiyanggong Plaza (`太阳宫广场`, `w669450402`, `ly in [149, 216]`) 4F dark vertical-finned podium + 5
     staggered 24-27F cream & blue-grey modern residential towers (`太阳公元`, `Z = 68..80 m`) across the
     intersection (`TYG_02_axis` right-center & `TYG_02_facade` left skyline).
  3. Left (`-X`) stone hotel/commercial podium (`w297128516`) with 17F cream tower & receding NW apartments.
     Underground subway box `w331378730` (`layer = -1`) is excluded from above-ground extrusion.
"""
from __future__ import annotations

from beijing_assets.storefront import display as storefront_display
from street import MALL_TERRACE_Z


def _palette(ir):
    return {
        "cm_blue_glass": ir.mat("TYG_L_BlueMirrorGlass", "#2d6399", kind="facade_glass", rough=0.065, metal=0.28),
        "cm_blue_deep": ir.mat("TYG_L_BlueDeepGlass", "#1f4b78", kind="facade_glass", rough=0.075, metal=0.32),
        "cm_clear_glass": ir.mat("TYG_L_ClearShopGlass", "#243442", kind="glass", rough=0.06),
        "cm_mullion_dk": ir.mat("TYG_L_DarkMullion", "#19212b", kind="metal", rough=0.30, metal=0.52),
        "cm_fin_silver": ir.mat("TYG_L_SilverFin", "#9ba4ae", kind="metal", rough=0.32, metal=0.62),
        "cm_spandrel": ir.mat("TYG_L_SpandrelNavy", "#172638", kind="plain", rough=0.48),
        "cm_room_dk": ir.mat("TYG_L_InteriorDark", "#1d242e", kind="plain", rough=0.80),
        "cm_slab": ir.mat("TYG_L_InteriorSlab", "#39424d", kind="plain", rough=0.74),
        "cm_soffit_warm": ir.mat("TYG_L_WarmSoffit", "#d9a962", kind="plain", rough=0.48, emit=0.30),
        "cm_col_stone": ir.mat("TYG_L_ArcadeStone", "#c9c4b8", kind="plain", rough=0.62),
        "cm_base_dark": ir.mat("TYG_L_BaseGranite", "#23272d", kind="plain", rough=0.56),
        "cm_logo_navy": ir.mat("TYG_L_LogoNavy", "#102a56", kind="paint", rough=0.30, emit=0.14),
        "cm_sign_white": ir.mat("TYG_L_SignWhite", "#f4f5f7", kind="plain", rough=0.32, emit=0.40),
        "cm_ad_red": ir.mat("TYG_L_AdCrimson", "#b82927", kind="plain", rough=0.46, emit=0.28),
        "cm_ad_rose": ir.mat("TYG_L_AdBurgundy", "#8e2d3a", kind="plain", rough=0.50, emit=0.20),
        "cm_ad_black": ir.mat("TYG_L_AdBlack", "#17191d", kind="plain", rough=0.44),
        "cm_ad_gold": ir.mat("TYG_L_AdGold", "#e4b949", kind="plain", rough=0.36, emit=0.36),
        "cm_canopy_grn": ir.mat("TYG_L_CanopyGreen", "#265c3b", kind="paint", rough=0.38),
        "podium_charcoal": ir.mat("TYG_L_PlazaCharcoal", "#242930", kind="metal", rough=0.42, metal=0.35),
        "podium_glass": ir.mat("TYG_L_PlazaGlass", "#25384a", kind="facade_glass", rough=0.09, metal=0.22),
        "res_cream": ir.mat("TYG_L_ResCream", "#dfd9cc", kind="plain", rough=0.66),
        "res_warm": ir.mat("TYG_L_ResWarmIvory", "#cfc6b6", kind="plain", rough=0.68),
        "res_slate": ir.mat("TYG_L_ResBlueGrey", "#677582", kind="plain", rough=0.64),
        "res_trim": ir.mat("TYG_L_ResTrim", "#eeebe3", kind="plain", rough=0.58),
        "res_glass": ir.mat("TYG_L_ResWindow", "#2a4154", kind="facade_glass", rough=0.10, metal=0.18),
        "hotel_stone": ir.mat("TYG_L_LeftStone", "#d4d2cd", kind="plain", rough=0.64),
        "hotel_grid": ir.mat("TYG_L_LeftGrid", "#aba8a2", kind="plain", rough=0.60),
        "hoard_green": ir.mat("TYG_L_HoardGreen", "#1d4d3e", kind="paint", rough=0.62),
        "site_plinth": ir.mat("TYG_L_SitePlinth", "#5f6163", kind="plain", rough=0.80),
    }


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_capitamall(scope, p):
    """CapitaMall Taiyanggong (`w669450403`) blue mirror-glass commercial complex."""
    bz = MALL_TERRACE_Z  # 0.65 m

    # 1. Rear solid building mass (`lx in [30.0, 168.0], ly in [-84.0, +58.0]`, clipped inside core `lx <= 172`)
    scope.box((99.0, -13.0, 13.8), (138.0, 140.0, 26.3), p["cm_spandrel"])
    # Stepped rooftop mechanical penthouses
    scope.box((62.0, -18.0, 29.5), (36.0, 52.0, 2.2), p["cm_mullion_dk"])

    # 1F interior rear solid wall at `lx = 29.40` (3.55 m behind `lx = 25.85` display origins!)
    _quad_v(scope, 29.40, 48.0, 29.40, -82.0, bz, 5.45, p["cm_room_dk"])

    # 2. Projecting Northern Vertical-Finned Blue-Glass Corner Volume (`ly in [25.5, 48.4], lx in [23.85, 31.0]`)
    # 1F/2F Clear Mirror-Glass Corner Vitrine (`Z = 0.65..5.55 m`, visible in `TYG_02_axis` right & `TYG_02_facade` center-left!)
    scope.box((27.4, 36.9, bz + 0.08), (7.0, 22.8, 0.16), p["cm_slab"])
    scope.box((27.4, 36.9, 5.46), (7.0, 22.8, 0.18), p["cm_soffit_warm"])
    for cy_col in (27.2, 33.6, 40.0, 46.6):
        scope.box((24.6, cy_col, 0.5 * (bz + 5.50)), (0.62, 0.62, 5.50 - bz), p["cm_base_dark"])
    _quad_v(scope, 23.95, 48.2, 23.95, 25.6, bz + 0.06, 5.50, p["cm_clear_glass"])
    _quad_v(scope, 23.95, 48.2, 42.0, 62.0, bz + 0.06, 5.50, p["cm_blue_deep"])

    # Upper Corner Curtain-Wall Box (`Z = 5.55..25.40 m`) with crisp vertical silver fins & `CapitaMall` sign
    scope.box((27.5, 36.95, 15.48), (6.4, 22.4, 19.6), p["cm_room_dk"])
    for fz in (9.2, 13.0, 16.8, 20.6, 24.4):
        scope.box((25.8, 36.95, fz), (3.4, 22.6, 0.22), p["cm_slab"])
    _quad_v(scope, 23.85, 48.35, 23.85, 25.55, 5.55, 25.40, p["cm_blue_glass"])
    # Return north-east chamfered wall (`(23.85, 48.35) -> (42.2, 62.0)`)
    _quad_v(scope, 23.85, 48.35, 42.2, 62.0, 5.55, 25.40, p["cm_blue_deep"])
    # Vertical silver aluminum fins every 1.15 m across the projecting corner box
    for k_f in range(20):
        fy = 26.1 + k_f * 1.14
        scope.box((23.70, fy, 15.48), (0.32, 0.11, 19.75), p["cm_fin_silver"])
    scope.box((23.74, 36.95, 25.38), (0.42, 22.9, 0.28), p["cm_mullion_dk"])
    scope.box((23.74, 36.95, 5.58), (0.42, 22.9, 0.26), p["cm_mullion_dk"])

    # High-mounted `CapitaMall 凯德MALL` 3D Navy/White Sign on Corner Box (`facing -X` toward avenue, `local_yaw = -pi/2`!)
    # Note: TransformScope.text_3d has front normal `-Y`; rotating `local_yaw = -1.5708` points front normal along `-X`!
    scope.text_3d("CapitaMall", (23.48, 36.8, 21.35), 1.35, p["cm_logo_navy"], local_yaw=-1.5707963, max_width=13.5, bold=True, depth=0.10)
    scope.text_3d("凯德MALL", (23.48, 36.8, 19.35), 1.25, p["cm_sign_white"], local_yaw=-1.5707963, max_width=10.5, bold=True, depth=0.09)

    # 3. Main Stepped Blue-Glass Facade (`ly in [-84.0, +25.5], lx = 25.60, Z = 0.65..28.60 m`)
    # Interior backing & floor slabs so `facade_glass` shows realistic floor rhythm + sky/building reflections
    scope.box((28.6, -29.2, 17.0), (5.2, 109.0, 23.0), p["cm_room_dk"])
    for fz in (5.50, 9.35, 13.20, 17.05, 20.90, 24.75):
        scope.box((27.2, -29.2, fz), (2.9, 109.0, 0.24), p["cm_slab"])
        scope.box((25.56, -29.2, fz + 0.14), (0.16, 109.2, 0.32), p["cm_spandrel"])

    # Stepped top height matching `TYG_02_facade`: `Z = 27.1 m` across `ly in [8.0, 25.5]`, rising to `Z = 28.8 m` across `ly in [-84.0, 8.0]`!
    _quad_v(scope, 25.60, 25.55, 25.60, 8.00, 5.45, 27.10, p["cm_blue_glass"])
    _quad_v(scope, 25.60, 8.00, 25.60, -84.0, 5.45, 28.80, p["cm_blue_glass"])
    scope.box((25.54, 16.75, 27.08), (0.34, 17.6, 0.28), p["cm_mullion_dk"])
    scope.box((25.54, -38.0, 28.78), (0.34, 92.0, 0.30), p["cm_mullion_dk"])

    # Crisp dark curtain-wall mullion grid across the blue mirror glass (`every 2.5 m`)
    for km in range(44):
        my = -82.5 + km * 2.50
        z_m_top = 27.10 if my > 8.0 else 28.80
        scope.box((25.52, my, 0.5 * (5.45 + z_m_top)), (0.16, 0.10, z_m_top - 5.45), p["cm_mullion_dk"])
    for hz in (9.35, 13.20, 17.05, 20.90, 24.75):
        scope.box((25.52, -29.2, hz), (0.14, 109.2, 0.09), p["cm_mullion_dk"])

    # Lower-mid vertical silver aluminum louver zone (`ly in [-18.0, +25.2], Z = 5.60..14.60 m`, prominent in `TYG_02_facade`!)
    for kf in range(38):
        fy = -17.5 + kf * 1.12
        scope.box((25.38, fy, 10.10), (0.28, 0.09, 8.95), p["cm_fin_silver"])

    # Framed Tenant Wall Billboards mounted on the blue glass curtain wall (`TYG_02_facade` center-to-right!)
    billboards = (
        (19.6, 13.2, 4.8, 3.8, p["cm_ad_rose"], p["cm_sign_white"], "4F 品质烤肉"),
        (13.0, 14.3, 5.2, 3.9, p["cm_ad_rose"], p["cm_sign_white"], "苏式汤面 4F"),
        (4.6, 16.2, 5.4, 4.2, p["cm_ad_black"], p["cm_ad_gold"], "BHG 生活超市"),
        (-6.2, 18.2, 9.6, 4.8, p["cm_ad_red"], p["cm_sign_white"], "海底捞火锅"),
        (-21.5, 19.6, 11.2, 5.2, p["cm_col_stone"], p["cm_ad_red"], "凯德美食季"),
    )
    for by_c, bz_c, bw, bh, bg_m, fg_m, btxt in billboards:
        scope.box((25.22, by_c, bz_c), (0.18, bw + 0.28, bh + 0.28), p["cm_fin_silver"])
        scope.box((25.10, by_c, bz_c), (0.10, bw, bh), bg_m)
        scope.text_3d(btxt, (24.99, by_c, bz_c), 0.72, fg_m, local_yaw=-1.5707963, max_width=bw - 0.6, bold=True, depth=0.06)

    # 4. 1F Colonnade, Green-Chevron `SEPHORA` Canopy, Storefront Displays & Mall Pylon Totem
    # Warm light-stone square 1F arcade columns along `lx = 24.55` & dark upper fascia beam (`Z = 4.95..5.55 m`)
    scope.box((25.0, -18.0, 5.22), (1.60, 132.0, 0.56), p["cm_base_dark"])
    for col_y in range(-78, 26, 8):
        scope.box((24.55, float(col_y), 0.5 * (bz + 5.00)), (0.76, 0.76, 5.00 - bz), p["cm_col_stone"])

    # Green-and-white chevron entrance canopy at `ly in [13.5, 25.2], lx in [21.8, 25.6], Z = 4.65..5.15 m` (`TYG_02_facade`!)
    scope.box((23.70, 19.35, 4.88), (3.80, 11.7, 0.44), p["cm_canopy_grn"])
    scope.box((21.78, 19.35, 4.88), (0.12, 11.8, 0.48), p["cm_fin_silver"])
    scope.text_3d("SEPHORA", (24.85, 19.35, 4.15), 0.48, p["cm_sign_white"], local_yaw=-1.5707963, max_width=5.4, bold=True, depth=0.05)

    # Clear 1F Storefront Glazing at `lx = 25.55` (`Z = 0.70..4.92 m`) + 6 `storefront.display` bays!
    _quad_v(scope, 25.55, 25.0, 25.55, -78.0, bz + 0.05, 4.92, p["cm_clear_glass"])
    # `storefront.display` probes along local `+Y` into the shop!
    # With `local_yaw = -1.5707963` (`-pi/2`), local `+Y` points along `+X` (East/SE into CapitaMall!),
    # where the solid rear wall is at `lx = 29.40` -> `29.40 - 25.85 = 3.55 m` clear (> 1.40 m)!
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

    # Standalone Vertical Dark-Stone Mall Directory Totem Pylon (`lx = 21.8, ly = 1.5, Z = 0.65..6.85 m`, `TYG_02_facade` right!)
    scope.box((21.85, 1.50, 3.75), (0.85, 1.55, 6.20), p["cm_base_dark"])
    scope.box((21.38, 1.50, 3.85), (0.08, 1.25, 4.20), p["cm_ad_red"])
    scope.box((21.85, 1.50, 6.95), (0.95, 1.65, 0.24), p["cm_fin_silver"])


def _build_residential_slab(scope, p, x0, x1, y0, y1, z_top, n_floors, wall_mat, accent_mat):
    """Modern Beijing gridded high-rise residential slab (`太阳公元` style in `TYG_02_axis` & `TYG_02_facade`)."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    scope.box((cx, cy, 1.8), (wx, wy, 3.6), p["cm_base_dark"])
    scope.box((cx, cy, 0.5 * (3.6 + z_top)), (wx - 0.2, wy - 0.2, z_top - 3.6), wall_mat)
    # Recessed blue-grey central window bays & crisp white structural grid frames
    scope.box((cx, cy, z_top + 0.45), (wx + 0.35, wy + 0.35, 0.90), p["res_trim"])
    fh = (z_top - 3.6) / max(1, n_floors)
    n_bx = max(2, int(wx // 4.8))
    n_by = max(2, int(wy // 4.8))
    for fi in range(n_floors):
        fz0 = 3.6 + fi * fh
        scope.box((cx, cy, fz0 + fh - 0.16), (wx + 0.14, wy + 0.14, 0.22), p["res_trim"])
        if fi % 2 == 0 or z_top < 55.0:
            for bi in range(n_by):
                by0 = y0 + 0.9 + bi * ((wy - 1.8) / n_by) + 0.35
                by1 = by0 + ((wy - 1.8) / n_by) - 0.70
                _quad_v(scope, x0 - 0.05, by1, x0 - 0.05, by0, fz0 + 0.35, fz0 + fh - 0.32, p["res_glass"])
            for bi in range(n_bx):
                bx0 = x0 + 0.9 + bi * ((wx - 1.8) / n_bx) + 0.35
                bx1 = bx0 + ((wx - 1.8) / n_bx) - 0.70
                _quad_v(scope, bx0, y0 - 0.05, bx1, y0 - 0.05, fz0 + 0.35, fz0 + fh - 0.32, p["res_glass"])
    # Vertical grid pilasters & contrasting blue-grey center spine matching `TYG_02_axis`
    scope.box((x0 - 0.08, cy, 0.5 * (3.6 + z_top)), (0.24, 0.34 * wy, z_top - 3.6), accent_mat)
    scope.box((cx, y0 - 0.08, 0.5 * (3.6 + z_top)), (0.34 * wx, 0.24, z_top - 3.6), accent_mat)


def _build_surrounding_blocks(scope, p):
    """Taiyanggong Plaza dark podium, Taiyanggong Park high-rises, and NW hotel/residential blocks."""
    # 1. Right-Ahead (`+X, ly > 142`): Taiyanggong Plaza (`太阳宫广场`, `w669450402`) 4F Dark Vertical-Finned Podium
    # Clearly visible right at the intersection corner below the residential towers in BOTH `TYG_02_axis` & `TYG_02_facade`!
    scope.box((62.0, 182.0, 8.2), (66.0, 64.0, 16.4), p["podium_charcoal"])
    _quad_v(scope, 28.9, 213.5, 28.9, 150.5, 1.2, 15.6, p["podium_glass"])
    _quad_v(scope, 29.0, 149.9, 94.5, 149.9, 1.2, 15.6, p["podium_glass"])
    for kf in range(26):
        fy = 151.5 + kf * 2.4
        scope.box((28.75, fy, 8.4), (0.35, 0.16, 15.8), p["cm_fin_silver"])
    for kf_s in range(24):
        fx = 31.0 + kf_s * 2.6
        scope.box((fx, 149.75, 8.4), (0.16, 0.35, 15.8), p["cm_fin_silver"])

    # Staggered 24-27F Residential High-Rise Cluster (`太阳公元`, rising behind Taiyanggong Plaza!)
    _build_residential_slab(scope, p, 38.0, 74.0, 222.0, 246.0, 74.0, 24, p["res_cream"], p["res_slate"])
    _build_residential_slab(scope, p, 82.0, 128.0, 198.0, 224.0, 76.0, 25, p["res_cream"], p["res_slate"])
    _build_residential_slab(scope, p, 114.0, 162.0, 154.0, 184.0, 72.0, 23, p["res_warm"], p["res_slate"])
    _build_residential_slab(scope, p, 32.0, 68.0, 262.0, 292.0, 78.0, 25, p["res_warm"], p["res_slate"])
    _build_residential_slab(scope, p, 86.0, 136.0, 256.0, 286.0, 75.0, 24, p["res_cream"], p["res_slate"])

    # South of CapitaMall (`ly < -104`): Guanjie Plaza (`冠捷大厦`, `w816857627`) & retail annexes
    _build_residential_slab(scope, p, 34.0, 72.0, -206.0, -138.0, 48.0, 14, p["res_slate"], p["res_trim"])
    scope.box((115.0, -125.0, 9.5), (56.0, 38.0, 19.0), p["res_warm"])

    # 2. Left-Foreground (`-X`, `w297128516`): Light-Grey Gridded Stone Podium + 17F Punched-Window Tower (`TYG_02_axis` left!)
    # Gridded light-stone commercial/hotel podium (`lx in [-86.0, -31.5], ly in [-12.0, +68.0], Z = 0..19.4 m`)
    scope.box((-58.8, 28.0, 9.7), (54.5, 80.0, 19.4), p["hotel_stone"])
    for gz in range(3, 19, 3):
        scope.box((-31.45, 28.0, float(gz)), (0.18, 79.6, 0.14), p["hotel_grid"])
    for gy in range(-10, 68, 4):
        scope.box((-31.45, float(gy), 9.7), (0.18, 0.14, 19.2), p["hotel_grid"])
    # Recessed dark entrance portal & red festive awning at `ly = 42.0` (`TYG_02_axis` mid-left!)
    scope.box((-32.4, 42.0, 4.2), (2.2, 11.0, 8.2), p["cm_room_dk"])
    scope.box((-29.8, 42.0, 5.6), (3.4, 6.2, 0.45), p["cm_ad_red"])
    # Upper 17-story cream punched-window tower at SW corner (`lx in [-66.0, -34.0], ly in [-18.0, +14.0], Z = 19.4..56.0 m`)
    _build_residential_slab(scope, p, -66.0, -34.0, -18.0, 14.0, 56.0, 17, p["hotel_stone"], p["hotel_grid"])

    # Dark-green construction hoarding fence along NW sidewalk (`lx = -22.8, ly in [18.0, 94.0]`, `TYG_02_axis` mid-left!)
    scope.box((-22.85, 56.0, 1.35), (0.22, 76.0, 2.40), p["hoard_green"])

    # Left-Midground (`-X, ly > 144`): 3 Cream-White High-Rise Residential Towers (`TYG_02_axis` left skyline!)
    _build_residential_slab(scope, p, -82.0, -38.0, 148.0, 176.0, 68.0, 22, p["res_cream"], p["res_warm"])
    _build_residential_slab(scope, p, -94.0, -44.0, 196.0, 224.0, 66.0, 21, p["res_warm"], p["res_cream"])
    _build_residential_slab(scope, p, -88.0, -40.0, 246.0, 276.0, 64.0, 20, p["res_cream"], p["res_warm"])

    # Opposite NW residential slabs behind/left of camera (`ly in [-140, -32]`) for authentic reflection in CapitaMall blue glass!
    _build_residential_slab(scope, p, -88.0, -38.0, -86.0, -42.0, 62.0, 20, p["res_cream"], p["res_trim"])
    _build_residential_slab(scope, p, -92.0, -42.0, -152.0, -106.0, 58.0, 19, p["res_warm"], p["res_trim"])


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_capitamall(root, p)
    _build_surrounding_blocks(root, p)
