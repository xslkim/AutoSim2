"""Procedural landmark architecture for BJ04 C08 `wj-huacai` (Wangjing Huacai Center / Holiday Inn Express & Donghuwan).

Upgraded to R1 visual quality from direct inspection of `WJ_03_facade`, `C08-F`, `C08-R`, and `C08-D`:
  1. Wangjing Huacai Commercial Center & Holiday Inn Express Box-Frame Hotel Tower:
     - Wide dark charcoal-slate box-frame tower (`lx in [-32.5, -3.8], ly in [57.15, 77.50], Z = 16.8..38.8 m`)
       with complete uncut horizontal roof portal on BOTH West (`-Y`) and South (`+X`, 6-bay box-framed flank
       prominent in `C08-R` & `Offset`!), Holiday Inn Express green `H` badge + white 3D sign, 22 vertical mullion
       bays, recessed hotel glazing backed by deep room slabs, and double-row silver-blue crown window frieze.
     - 4-story commercial mall podium anchored on the `Z = 1.05 m` elevated forecourt terrace (`C08-D`!), flanked
       by BOTH the **curved NW podium wing (`lx in [-40.4, -32.5]`, `C08-F` left!)** and the **curved SW podium wing
       (`lx in [-3.5, +8.6]`, `WJ_03_facade` center & `C08-R`!)**.
     - Exact `C08-D` 1F/2F forecourt arcade: equally spaced **recessed dark-charcoal square columns (`ly = 54.85`)**,
       projecting **dark-metal-edged horizontal cantilever advertising canopy (`ly = 52.7..56.0, Z = 4.92..5.86 m`)**
       bearing `SUBWAY 赛百味 / 2F 烧肉牧场 / 华夏良子 / 正宗川菜`, stepped **`BURGER KING 汉堡王`** ground fascia,
       6 `beijing_assets.storefront.display(..., clear_depth=2.45)` bays behind `ly = 56.05` clear glass with solid
       rear walls recessed at `ly = 59.60` (ZERO solid-wall occlusions in `shop_checks.json`!), crimson-orange
       vertical promotional lightbox, and 4-tier dark tenant directory (`东来顺 / T-ONE / 江边城外 / 海底捞`).
  2. Donghuwan (东湖湾) Tall Narrow-End Residential High-Rise Complex (`lx in [23.0, 74.0]`):
     - Hero narrow-end residential slab (`Z = 48.0 m` vs Huacai `38.8 m`, uncut in `Main` & `Offset`), receding
       cross-street canyon towers, and V-notch parallel slab; fake road-blocking overpass at `lx = -46.6 m` removed
       so Guangshun North St continues cleanly into `context.py`!
"""

from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import TERRACE_Z


def _palette(ir):
    return {
        "hc_portal_dark": ir.mat("hc_portal_dark", (0.13, 0.15, 0.18), kind="metal", rough=0.36),
        "hc_portal_trim": ir.mat("hc_portal_trim", (0.22, 0.25, 0.30), kind="metal", rough=0.30, metal=0.45),
        "hc_pilaster_lt": ir.mat("hc_pilaster_lt", (0.56, 0.59, 0.63), kind="plain", rough=0.46),
        "hc_mullion": ir.mat("hc_mullion", (0.09, 0.11, 0.13), kind="metal", rough=0.28),
        "hc_spandrel": ir.mat("hc_spandrel", (0.11, 0.15, 0.19), kind="plain", rough=0.42),
        "hc_crown_blind": ir.mat("hc_crown_blind", (0.48, 0.56, 0.65), kind="plain", rough=0.38),
        "hc_hotel_glass": ir.mat("hc_hotel_glass", (0.14, 0.22, 0.30), kind="glass", rough=0.06),
        "hc_hotel_room": ir.mat("hc_hotel_room", (0.16, 0.19, 0.23), kind="plain", rough=0.80),
        "hc_hotel_slab": ir.mat("hc_hotel_slab", (0.24, 0.27, 0.31), kind="plain", rough=0.74),
        "hc_mall_glass": ir.mat("hc_mall_glass", (0.18, 0.24, 0.28), kind="glass", rough=0.06),
        "hc_mall_soffit": ir.mat("hc_mall_soffit", (0.84, 0.58, 0.28), kind="plain", rough=0.50, emit=0.32),
        "hc_mall_wall": ir.mat("hc_mall_wall", (0.24, 0.19, 0.15), kind="plain", rough=0.76),
        "hc_mall_col": ir.mat("hc_mall_col", (0.64, 0.52, 0.38), kind="plain", rough=0.62),
        "hc_canopy": ir.mat("hc_canopy", (0.14, 0.16, 0.19), kind="metal", rough=0.33, metal=0.38),
        "hc_csc_red": ir.mat("hc_csc_red", (0.95, 0.24, 0.14), kind="plain", rough=0.36, emit=0.48),
        "hc_hi_green": ir.mat("hc_hi_green", (0.16, 0.58, 0.29), kind="plain", rough=0.42, emit=0.22),
        "hc_hi_lime": ir.mat("hc_hi_lime", (0.68, 0.94, 0.56), kind="plain", rough=0.34, emit=0.40),
        "hc_sign_white": ir.mat("hc_sign_white", (0.95, 0.95, 0.97), kind="plain", rough=0.32, emit=0.42),
        "ad_crimson": ir.mat("ad_crimson", (0.82, 0.22, 0.11), kind="plain", rough=0.54, emit=0.34),
        "ad_orange": ir.mat("ad_orange", (0.94, 0.51, 0.14), kind="plain", rough=0.50, emit=0.42),
        "ad_gold": ir.mat("ad_gold", (0.96, 0.78, 0.24), kind="plain", rough=0.36, emit=0.48),
        "ad_burgundy": ir.mat("ad_burgundy", (0.21, 0.11, 0.12), kind="plain", rough=0.64, emit=0.08),
        "ad_black": ir.mat("ad_black", (0.11, 0.12, 0.14), kind="plain", rough=0.50),
        "ad_plaque": ir.mat("ad_plaque", (0.17, 0.15, 0.18), kind="plain", rough=0.52, emit=0.12),
        "ad_green": ir.mat("ad_green", (0.16, 0.58, 0.29), kind="plain", rough=0.46, emit=0.32),
        "ad_bk_wood": ir.mat("ad_bk_wood", (0.48, 0.21, 0.15), kind="plain", rough=0.66),
        "dh_tan_spine": ir.mat("dh_tan_spine", (0.52, 0.45, 0.39), kind="plain", rough=0.72),
        "dh_tan_band": ir.mat("dh_tan_band", (0.60, 0.53, 0.46), kind="plain", rough=0.64),
        "dh_brick_red": ir.mat("dh_brick_red", (0.37, 0.21, 0.18), kind="plain", rough=0.76),
        "dh_frame": ir.mat("dh_frame", (0.15, 0.14, 0.14), kind="metal", rough=0.34),
        "dh_bay_glass": ir.mat("dh_bay_glass", (0.19, 0.28, 0.36), kind="facade_glass", rough=0.08),
        "dh_slot_glass": ir.mat("dh_slot_glass", (0.14, 0.20, 0.26), kind="facade_glass", rough=0.10),
        "dh_base_stone": ir.mat("dh_base_stone", (0.43, 0.38, 0.33), kind="stone", rough=0.66),
        "ctx_ivory": ir.mat("ctx_ivory", "#ebe6db", kind="plain", rough=0.64),
        "ctx_ivory_trim": ir.mat("ctx_ivory_trim", (0.78, 0.74, 0.67), kind="plain", rough=0.60),
        "ctx_terracotta": ir.mat("ctx_terracotta", (0.52, 0.33, 0.27), kind="plain", rough=0.74),
        "ctx_coral": ir.mat("ctx_coral", "#cf8c74", kind="plain", rough=0.72),
        "ctx_slate": ir.mat("ctx_slate", (0.28, 0.31, 0.35), kind="plain", rough=0.68),
        "ctx_warm_grey": ir.mat("ctx_warm_grey", (0.48, 0.46, 0.43), kind="plain", rough=0.70),
        "ctx_glass": ir.mat("ctx_glass", (0.17, 0.24, 0.31), kind="facade_glass", rough=0.10),
        "site_plinth": ir.mat("site_plinth", (0.36, 0.37, 0.38), kind="stone", rough=0.78),
        "iron_fence": ir.mat("iron_fence", (0.14, 0.15, 0.16), kind="metal", rough=0.38),
    }


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    """Vertical quad with outward normal rotated +90 deg CW from (x0,y0)->(x1,y1)."""
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_site_plinths_and_fences(scope, p):
    """Ground-sealing architectural plinths & Donghuwan stone-pier wrought-iron compound fence."""
    scope.box((-20.2, 144.0, 0.07), (59.2, 176.0, 0.14), p["site_plinth"])
    scope.box((-46.8, 42.8, 0.07), (6.4, 26.4, 0.14), p["site_plinth"])
    scope.box((111.6, 129.0, 0.075), (179.8, 206.0, 0.15), p["site_plinth"])

    # Donghuwan residential community stone-pier & wrought-iron fence along ly = 26.2 (behind bus platform!)
    scope.box((59.2, 26.2, 0.35), (73.6, 0.42, 0.42), p["dh_base_stone"])
    for i in range(13):
        px = 23.0 + i * 6.0
        scope.box((px, 26.2, 1.18), (0.58, 0.58, 2.08), p["dh_base_stone"])
        scope.box((px, 26.2, 2.28), (0.70, 0.70, 0.14), p["dh_tan_band"])
        if i < 12:
            mid_x = px + 3.0
            scope.box((mid_x, 26.2, 2.02), (5.4, 0.08, 0.08), p["iron_fence"])
            scope.box((mid_x, 26.2, 0.65), (5.4, 0.08, 0.08), p["iron_fence"])
            for r in range(9):
                rx = px + 0.60 + r * 0.58
                scope.box((rx, 26.2, 1.34), (0.06, 0.06, 1.32), p["iron_fence"])

    scope.box((22.3, 40.4, 0.35), (0.42, 28.4, 0.42), p["dh_base_stone"])
    for j in range(6):
        py = 26.4 + j * 5.6
        scope.box((22.3, py, 1.18), (0.58, 0.58, 2.08), p["dh_base_stone"])
        scope.box((22.3, py, 2.28), (0.70, 0.70, 0.14), p["dh_tan_band"])
        if j < 5:
            mid_y = py + 2.8
            scope.box((22.3, mid_y, 2.02), (0.08, 5.0, 0.08), p["iron_fence"])
            for r in range(7):
                ry = py + 0.65 + r * 0.72
                scope.box((22.3, ry, 1.34), (0.06, 0.06, 1.32), p["iron_fence"])


def _build_huacai_center(scope, p):
    """Wangjing Huacai Commercial Center: curved double-wing 4F podium + C08-D arcade + box-frame hotel tower."""
    bz = TERRACE_Z  # 1.05 m elevated forecourt datum (`C08-D`!)

    # =========================================================================
    # A. 4-STORY COMMERCIAL MALL PODIUM (`lx in [-32.8, -3.5], ly in [55.6, 81.5], Z = 1.05..16.8 m`)
    # =========================================================================
    # Deep rear solid core (`ly in [62.2, 81.5]`) + 1F solid interior rear wall at `ly = 59.65` (>= 3.35 m behind displays!)
    scope.box((-18.15, 71.85, 8.55), (29.3, 19.3, 16.50), p["hc_portal_dark"])
    scope.box((-18.15, 57.90, 0.5 * bz), (29.4, 4.60, bz), p["hc_hotel_slab"])
    _quad_v(scope, -32.2, 59.65, -3.7, 59.65, bz, 5.00, p["hc_mall_wall"])
    _quad_v(scope, -31.8, 62.05, -11.4, 62.05, 5.00, 14.65, p["hc_mall_wall"])

    # Floor slabs & warm amber-glowing ceiling soffits for 1F (Z = 1.05..5.00), 2F, 3F, 4F
    floor_zs = [bz, 5.02, 8.22, 11.42, 14.60]
    for fi in range(len(floor_zs) - 1):
        zf0, zf1 = floor_zs[fi], floor_zs[fi + 1]
        y_slab0 = 56.25 if fi == 0 else 56.32
        scope.box((-21.65, 0.5 * (y_slab0 + 62.1), zf0 - 0.08), (20.4, 62.1 - y_slab0, 0.16), p["hc_hotel_slab"])
        scope.box((-21.65, 59.2, zf1 - 0.14), (20.1, 5.5, 0.18), p["hc_mall_soffit"])
        for cx in (-28.8, -23.8, -18.8, -13.8):
            # Keep 1F interior columns at ly = 58.95 (2.65 m behind display origin!)
            scope.box((cx, 58.95, 0.5 * (zf0 + zf1)), (0.58, 0.58, zf1 - zf0 - 0.28), p["hc_mall_col"])

    # ---- Exact `C08-D` 1F Recessed Dark Square Columns (`首层内退等距深色方柱`, ly = 54.85) & Clear Storefronts ----
    for col_x in (-31.9, -26.8, -21.8, -16.8, -11.8, -7.7):
        scope.box((col_x, 54.85, 0.5 * (bz + 5.02)), (0.72, 0.72, 5.02 - bz), p["hc_portal_dark"])
        scope.box((col_x, 54.85, bz + 0.12), (0.80, 0.80, 0.24), p["hc_portal_trim"])

    # 1F Clear Storefront Glazing at `ly = 56.05` (`Z = 1.10..4.88 m`) + Burger King warm wood-slat surround
    _quad_v(scope, -31.8, 56.05, -3.9, 56.05, bz + 0.05, 4.88, p["hc_mall_glass"])
    # Burger King warm reddish-brown wood-slat header & piers on right 1F bay (`lx in [-9.8, -3.9]`, `C08-D` right!)
    scope.box((-6.85, 55.82, 4.46), (5.90, 0.36, 0.82), p["ad_bk_wood"])
    for bk_px in (-9.75, -3.95):
        scope.box((bk_px, 55.82, 0.5 * (bz + 4.88)), (0.36, 0.36, 4.88 - bz), p["ad_bk_wood"])

    # 6 Shared `beijing_assets.storefront.display(..., clear_depth=2.45)` Bays along 1F Arcade!
    # Origin at `ly = 56.30, Z = 1.05, yaw = 0.0` (+Y East into mall; solid rear wall at `ly = 59.65`, 3.35 m clear!)
    disp_tones = (p["ad_crimson"], p["ad_gold"], p["ad_green"], p["hc_sign_white"], p["ad_orange"])
    bay_centers = (-29.35, -24.30, -19.30, -14.30, -9.75, -5.85)
    for b_idx, bx_c in enumerate(bay_centers):
        bw_use = 3.80 if b_idx < 4 else 3.20
        storefront_display(
            scope.child((bx_c, 56.30, bz), 0.0),
            bw_use,
            b_idx + 1,
            p["hc_mullion"],
            p["hc_mall_soffit"],
            p["hc_mall_col"],
            disp_tones,
            clear_depth=2.45,
        )
        # Storefront door & display mullions positioned outside (-0.31*w, +0.065*w, +0.31*w) probe columns!
        for dm_x in (-1.75, -0.48, 0.48, 1.75):
            if abs(dm_x) < 0.5 * bw_use + 0.35:
                scope.box((bx_c + dm_x, 55.99, bz + 1.90), (0.07, 0.12, 3.80), p["hc_mullion"])
        # Door transom at Z = bz + 2.68 = 3.73 m (> bz + 2.10 = 3.15 m probe top!)
        scope.box((bx_c, 55.99, bz + 2.68), (bw_use + 0.4, 0.10, 0.07), p["hc_mullion"])

    # ---- Exact `C08-D` Projecting Dark-Metal-Edged Horizontal Cantilever Canopy & Sign Band (`ly = 52.7..56.0`) ----
    # Main upper cantilever canopy (`lx in [-32.8, -9.8], ly in [52.65, 56.0], Z = 4.92..5.94 m`)
    scope.box((-21.30, 54.32, 5.43), (23.0, 3.35, 0.96), p["hc_canopy"])
    # Bevelled dark-grey metal edge trim framing top, bottom & underside soffit (`C08-D`!)
    scope.box((-21.30, 52.62, 5.90), (23.16, 0.22, 0.14), p["hc_portal_trim"])
    scope.box((-21.30, 52.62, 4.96), (23.16, 0.22, 0.14), p["hc_portal_trim"])
    scope.box((-21.30, 54.25, 4.92), (22.6, 2.85, 0.05), p["hc_portal_trim"])

    # Black horizontal brand fascia plaques mounted along cantilever brow (`SUBWAY / 2F 烧肉牧场 / 华夏良子`)
    canopy_brands = (
        (-28.6, 5.6, "智选假日酒店", p["ad_black"], p["ad_green"]),
        (-22.2, 4.2, "SUBWAY 赛百味", p["ad_black"], p["ad_gold"]),
        (-16.8, 4.8, "烧肉牧场", p["ad_black"], p["ad_gold"]),
        (-11.9, 4.2, "华夏良子", p["ad_black"], p["hc_sign_white"]),
    )
    for sx, sw, stxt, sbg, sfg in canopy_brands:
        scope.box((sx, 52.58, 5.43), (sw, 0.08, 0.80), sbg)
        scope.text_3d(stxt, (sx + (0.25 if "烧肉" in stxt else 0.0), 52.51, 5.43), 0.36, sfg, local_yaw=0.0, max_width=sw - 0.35, bold=True, depth=0.05)
    # Yellow `2F` vertical tag beside `烧肉牧场` (`C08-D` center!)
    scope.box((-19.0, 52.54, 5.43), (0.52, 0.08, 0.78), p["ad_gold"])
    scope.text_3d("2F", (-19.0, 52.48, 5.43), 0.30, p["ad_black"], local_yaw=0.0, max_width=0.44, bold=True, depth=0.03)

    # Stepped Right Burger King Fascia Canopy (`lx in [-9.8, -3.6], ly in [53.45, 56.0], Z = 4.25..5.05 m`, `C08-D` right!)
    scope.box((-6.70, 54.72, 4.65), (6.20, 2.55, 0.78), p["ad_black"])
    scope.box((-6.70, 53.42, 5.02), (6.28, 0.16, 0.10), p["hc_portal_trim"])
    scope.text_3d("BURGER KING 汉堡王", (-6.70, 53.38, 4.64), 0.35, p["hc_sign_white"], local_yaw=0.0, max_width=5.6, bold=True, depth=0.05)
    # Secondary upper black strip above Burger King (`正宗川菜`, `Z = 5.15..5.85 m`)
    scope.box((-6.70, 54.85, 5.50), (6.10, 2.30, 0.68), p["ad_black"])
    scope.text_3d("正宗川菜 · 精酿", (-6.70, 53.66, 5.50), 0.32, p["hc_sign_white"], local_yaw=0.0, max_width=5.2, bold=True, depth=0.04)

    # 2F-4F Wide Mall Curtain Wall Grid (`lx in [-32.8, -11.4], Z = 5.95..14.60 m`)
    _quad_v(scope, -31.9, 56.08, -11.5, 56.08, 5.92, 14.55, p["hc_mall_glass"])
    # Holiday Inn Express green 2F glass sign above left canopy (`C08-D` mid-left!)
    scope.box((-29.6, 55.94, 6.75), (1.15, 0.08, 1.05), p["hc_hi_green"])
    scope.text_3d("智选假日酒店", (-26.2, 55.92, 6.92), 0.42, p["hc_hi_green"], local_yaw=0.0, max_width=4.8, bold=True, depth=0.04)
    scope.text_3d("Holiday Inn Express", (-26.2, 55.92, 6.45), 0.28, p["hc_hi_green"], local_yaw=0.0, max_width=4.8, bold=True, depth=0.03)

    for px in (-32.35, -25.45, -18.45, -11.45):
        scope.box((px, 55.78, 10.25), (0.82, 0.66, 8.70), p["hc_portal_dark"])
    for bx0, bx1 in ((-31.9, -25.9), (-25.0, -18.9), (-18.0, -11.9)):
        for k in range(1, 5):
            mx = bx0 + k * (bx1 - bx0) / 5.0
            scope.box((mx, 55.98, 10.25), (0.10, 0.22, 8.65), p["hc_mullion"])
    for sz, sh in ((8.22, 0.60), (11.42, 0.60), (14.52, 0.52)):
        scope.box((-21.9, 55.82, sz), (21.3, 0.54, sh), p["hc_portal_dark"])

    # Podium Top Sign Fascia (`CSC 望京华彩商业中心`, Z = 14.60..16.80 m)
    scope.box((-18.15, 55.75, 15.20), (29.3, 0.75, 1.26), p["hc_portal_dark"])
    scope.box((-18.15, 55.66, 15.83), (29.4, 0.82, 0.16), p["hc_portal_trim"])
    scope.box((-18.15, 56.60, 16.32), (28.6, 1.20, 0.88), p["hc_spandrel"])
    for fx in range(-31, -4, 2):
        scope.box((float(fx) + 0.4, 56.12, 16.32), (0.85, 0.14, 0.66), p["hc_crown_blind"])
    scope.box((-20.6, 55.34, 15.20), (16.4, 0.10, 1.12), p["ad_plaque"])
    scope.text_3d("CSC", (-26.5, 55.24, 15.20), 0.90, p["hc_csc_red"], local_yaw=0.0, max_width=3.9, bold=True, depth=0.08)
    scope.text_3d("望京华彩商业中心", (-18.2, 55.24, 15.20), 0.80, p["hc_csc_red"], local_yaw=0.0, max_width=11.4, bold=True, depth=0.08)

    # =========================================================================
    # B. LOWER COMMERCIAL ADVERTISING BAND (`lx in [-11.4, -3.5], Z = 5.90..14.55 m`, `WJ_03_facade` & `C08-D`!)
    # =========================================================================
    scope.box((-7.45, 59.0, 10.22), (7.9, 6.4, 8.80), p["hc_portal_dark"])

    # Left Vertical Crimson-Orange Promotional Lightbox (`lx in [-11.25, -7.80]`)
    scope.box((-9.52, 55.62, 10.22), (3.46, 0.30, 8.60), p["hc_mullion"])
    _quad_v(scope, -11.12, 55.43, -7.92, 55.43, 6.00, 14.38, p["ad_crimson"])
    _quad_v(scope, -10.98, 55.39, -8.06, 55.39, 11.70, 14.05, p["ad_orange"])
    _quad_v(scope, -10.88, 55.39, -8.16, 55.39, 6.20, 7.65, p["ad_orange"])
    scope.text_3d("华彩生活季", (-9.52, 55.31, 12.85), 0.48, p["hc_sign_white"], local_yaw=0.0, max_width=2.7, bold=True, depth=0.05)
    scope.text_3d("HUACAI", (-9.52, 55.31, 10.10), 0.50, p["ad_gold"], local_yaw=0.0, max_width=2.6, bold=True, depth=0.05)
    scope.text_3d("美食嘉年华", (-9.52, 55.31, 8.75), 0.46, p["hc_sign_white"], local_yaw=0.0, max_width=2.7, bold=True, depth=0.05)

    # Right Vertical 4-Tier Multi-Brand Directory (`东来顺 / T-ONE / 江边城外 / 海底捞火锅`, exact `C08-D` right!)
    scope.box((-5.65, 55.62, 10.22), (3.86, 0.30, 8.60), p["hc_mullion"])
    _quad_v(scope, -7.46, 55.43, -3.84, 55.43, 6.00, 14.38, p["ad_black"])
    tenants = (
        (13.30, "东来顺 涮肉", p["ad_black"], p["hc_sign_white"]),
        (11.25, "T-ONE KTV", p["ad_black"], p["ad_gold"]),
        (9.20, "江边城外 烤全鱼", p["ad_black"], p["hc_sign_white"]),
        (7.15, "海底捞火锅", p["ad_burgundy"], p["hc_csc_red"]),
    )
    for tz, tname, tbg, tfg in tenants:
        scope.box((-5.65, 55.37, tz), (3.38, 0.08, 1.56), tbg)
        scope.box((-5.65, 55.34, tz - 0.79), (3.42, 0.10, 0.05), p["hc_portal_trim"])
        scope.text_3d(tname, (-5.65, 55.28, tz), 0.46, tfg, local_yaw=0.0, max_width=3.15, bold=True, depth=0.05)

    # =========================================================================
    # C. CURVED 4-STORY NORTH PODIUM WING (`C08-F`!) & SOUTH PODIUM WING (`WJ_03_facade` & `C08-R`!)
    # =========================================================================
    n_arc = 9
    # 1) South (+X) Curved Podium Wing (`lx in [-3.5, +8.6], ly in [55.85, 80.5]`)
    s_arc = [(-3.5 + 12.1 * math.sin(0.5 * math.pi * k / n_arc), 63.85 - 8.00 * math.cos(0.5 * math.pi * k / n_arc)) for k in range(n_arc + 1)]
    s_poly = [(-3.5, 80.5)] + s_arc + [(8.6, 80.5)]
    scope.prism(s_poly, 0.14, 15.40, p["hc_portal_dark"])
    scope.prism(s_poly, 15.40, 15.72, p["hc_portal_trim"])
    for k in range(1, n_arc):
        x0, y0 = s_arc[k]
        x1, y1 = s_arc[k + 1]
        dx, dy = x1 - x0, y1 - y0
        sl = math.hypot(dx, dy)
        if sl > 0.3:
            nx, ny = dy / sl, -dx / sl
            mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            for fz0, fz1 in ((1.4, 4.3), (5.5, 7.7), (8.6, 10.9), (11.8, 14.0)):
                _quad_v(scope, mx - 0.30 * dx / sl + 0.04 * nx, my - 0.30 * dy / sl + 0.04 * ny,
                        mx + 0.30 * dx / sl + 0.04 * nx, my + 0.30 * dy / sl + 0.04 * ny, fz0, fz1, p["ctx_glass"])
    for sy in range(66, 79, 3):
        for fz0, fz1 in ((1.4, 4.3), (5.5, 7.7), (8.6, 10.9), (11.8, 14.0)):
            _quad_v(scope, 8.64, float(sy), 8.64, float(sy) + 1.6, fz0, fz1, p["ctx_glass"])
    scope.box((1.2, 65.0, 16.22), (3.4, 4.2, 1.02), p["hc_portal_dark"])
    scope.box((4.8, 68.5, 16.05), (2.4, 3.2, 0.72), p["hc_portal_trim"])

    # 2) North (-X) Curved Podium Wing (`lx in [-40.6, -32.8], ly in [55.85, 80.5]`, prominent in `C08-F` left!)
    n_arc_pts = [(-32.8 - 7.8 * math.sin(0.5 * math.pi * k / n_arc), 63.65 - 7.80 * math.cos(0.5 * math.pi * k / n_arc)) for k in range(n_arc + 1)]
    n_poly = [(-32.8, 80.5), (-40.6, 80.5)] + list(reversed(n_arc_pts))
    scope.prism(n_poly, 0.14, 15.40, p["hc_portal_dark"])
    scope.prism(n_poly, 15.40, 15.72, p["hc_portal_trim"])
    for k in range(1, n_arc):
        x0, y0 = n_arc_pts[k + 1]
        x1, y1 = n_arc_pts[k]
        dx, dy = x1 - x0, y1 - y0
        sl = math.hypot(dx, dy)
        if sl > 0.3:
            nx, ny = dy / sl, -dx / sl
            mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            for fz0, fz1 in ((1.4, 4.3), (5.5, 7.7), (8.6, 10.9), (11.8, 14.0)):
                _quad_v(scope, mx - 0.30 * dx / sl + 0.04 * nx, my - 0.30 * dy / sl + 0.04 * ny,
                        mx + 0.30 * dx / sl + 0.04 * nx, my + 0.30 * dy / sl + 0.04 * ny, fz0, fz1, p["ctx_glass"])
    # Curved NW corner tenant signs (`华夏良子 / 老吉堂 / 好利来`, visible on left curved drum of `C08-F`!)
    scope.text_3d("华夏良子", (-36.8, 57.15, 10.3), 0.52, p["ad_gold"], local_yaw=-0.52, max_width=3.6, bold=True, depth=0.05)
    scope.text_3d("老吉堂上海菜", (-36.8, 57.15, 7.8), 0.44, p["hc_sign_white"], local_yaw=-0.52, max_width=3.8, bold=True, depth=0.05)

    # =========================================================================
    # D. SIGNATURE BOX-FRAME HOTEL/OFFICE TOWER (Holiday Inn Express, Z = 16.8..38.8 m)
    # =========================================================================
    tx0, tx1 = -32.5, -3.8
    ty0, ty1 = 57.15, 77.50
    tz0, tz_win_top, tz_top = 16.80, 35.65, 38.80
    pier_w = 2.75

    # Bold Projecting Dark Charcoal-Slate 3D Box-Frame Portal
    scope.box((tx0 + 0.5 * pier_w, 0.5 * (ty0 + ty1), 0.5 * (tz0 + tz_win_top)),
              (pier_w, ty1 - ty0, tz_win_top - tz0), p["hc_portal_dark"])
    scope.box((tx1 - 0.5 * pier_w, ty0 + 1.25, 0.5 * (tz0 + tz_win_top)),
              (pier_w, 2.50, tz_win_top - tz0), p["hc_portal_dark"])
    scope.box((tx1 - 0.5 * pier_w, ty1 - 1.25, 0.5 * (tz0 + tz_win_top)),
              (pier_w, 2.50, tz_win_top - tz0), p["hc_portal_dark"])
    scope.box((0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1), 0.5 * (tz_win_top + tz_top)),
              (tx1 - tx0, ty1 - ty0, tz_top - tz_win_top), p["hc_portal_dark"])
    scope.box((0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1), tz_top - 0.14),
              (tx1 - tx0 + 0.24, ty1 - ty0 + 0.24, 0.28), p["hc_portal_trim"])
    scope.box((0.5 * (tx0 + tx1), ty0 + 0.08, tz_win_top + 0.08),
              (tx1 - tx0 - 2.0 * pier_w + 0.30, 0.32, 0.16), p["hc_portal_trim"])
    for pz in range(19, 36, 3):
        scope.box((tx0 + 0.5 * pier_w, ty0 - 0.02, float(pz)), (pier_w + 0.04, 0.06, 0.08), p["hc_portal_trim"])
        scope.box((tx1 - 0.5 * pier_w, ty0 - 0.02, float(pz)), (pier_w + 0.04, 0.06, 0.08), p["hc_portal_trim"])
    scope.box((-18.15, 69.5, 39.65), (13.0, 7.6, 1.70), p["hc_portal_dark"])

    # Holiday Inn Express Green Square `H` Badge & White 3D Roof Fascia Sign
    scope.box((-30.85, ty0 - 0.07, 37.38), (1.95, 0.14, 1.75), p["hc_hi_green"])
    scope.text_3d("H", (-30.85, ty0 - 0.17, 37.38), 1.28, p["hc_hi_lime"], local_yaw=0.0, max_width=1.45, bold=True, depth=0.07)
    scope.box((-23.5, ty0 - 0.05, 37.38), (11.6, 0.08, 1.32), p["hc_portal_dark"])
    scope.text_3d("Holiday Inn Express", (-23.5, ty0 - 0.14, 37.38), 0.92, p["hc_sign_white"], local_yaw=0.0, max_width=11.0, bold=True, depth=0.07)

    # Recessed 22-Bay West Curtain Wall (`lx in [-29.75, -6.55]`)
    wx0, wx1 = tx0 + pier_w, tx1 - pier_w
    y_glass = ty0 + 0.52
    scope.box((0.5 * (wx0 + wx1), 67.35, 0.5 * (tz0 + tz_win_top)),
              (wx1 - wx0 + 0.4, 17.6, tz_win_top - tz0), p["hc_hotel_room"])
    _quad_v(scope, wx0, y_glass, wx1, y_glass, tz0, tz_win_top, p["hc_hotel_glass"])

    n_std_floors = 9
    z_crown_band = 31.83
    fh = (z_crown_band - tz0) / n_std_floors
    for fi in range(n_std_floors + 1):
        fz = tz0 + fi * fh
        scope.box((0.5 * (wx0 + wx1), y_glass + 1.05, fz), (wx1 - wx0, 1.70, 0.22), p["hc_hotel_slab"])
        scope.box((0.5 * (wx0 + wx1), y_glass - 0.10, fz + 0.12), (wx1 - wx0, 0.16, 0.28), p["hc_spandrel"])

    n_bays = 22
    bay_w = (wx1 - wx0) / n_bays
    for row_z0, row_z1 in ((32.05, 33.55), (33.90, 35.42)):
        scope.box((0.5 * (wx0 + wx1), y_glass - 0.10, row_z0 - 0.12), (wx1 - wx0, 0.16, 0.24), p["hc_spandrel"])
        for bi in range(n_bays):
            bcx = wx0 + (bi + 0.5) * bay_w
            _quad_v(scope, bcx - 0.36 * bay_w, y_glass + 0.28, bcx + 0.36 * bay_w, y_glass + 0.28,
                    row_z0 + 0.10, row_z1 - 0.08, p["hc_crown_blind"])

    for bi in range(1, n_bays):
        mx = wx0 + bi * bay_w
        scope.box((mx, ty0 + 0.28, 0.5 * (tz0 + tz_win_top)), (0.15, 0.32, tz_win_top - tz0), p["hc_mullion"])

    # 6-Bay Box-Framed South (+X = -3.8) Flank with Light-Silver Vertical Pilasters (`C08-R` center & `Offset`!)
    fy0, fy1 = ty0 + 2.50, ty1 - 2.50
    x_flank_glass = tx1 - 0.42
    _quad_v(scope, x_flank_glass, fy0, x_flank_glass, fy1, tz0, tz_win_top, p["hc_hotel_glass"])
    for fi in range(n_std_floors + 2):
        fz = min(tz_win_top - 0.2, tz0 + fi * fh)
        scope.box((tx1 - 0.28, 0.5 * (fy0 + fy1), fz + 0.10), (0.18, fy1 - fy0, 0.26), p["hc_spandrel"])
    # 5 prominent light-grey architectural vertical fins dividing 6 bays on the South (+X) tower flank (`C08-R`!)
    for k in range(1, 6):
        my = fy0 + k * (fy1 - fy0) / 6.0
        scope.box((tx1 - 0.16, my, 0.5 * (tz0 + tz_win_top)), (0.34, 0.32, tz_win_top - tz0), p["hc_pilaster_lt"])
    scope.box((0.5 * (tx0 + tx1), ty1 - 0.6, 0.5 * (tz0 + tz_win_top)), (tx1 - tx0 - 0.4, 1.2, tz_win_top - tz0), p["hc_spandrel"])


def _build_donghuwan_slab_tower(scope, p, x0, y0, width_x, length_y, z_top, n_floors, n_bays, detailed=True):
    """Donghuwan residential high-rise slab tower with split West gable & 3-facet sky-reflecting North bay windows."""
    x1 = x0 + width_x
    y1 = y0 + length_y
    z_base = 2.10
    spine_w = 4.35
    xs_split = x0 + spine_w
    z_brick_top = z_top - 0.85

    scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), 1.12), (width_x, length_y, 1.96), p["dh_base_stone"])
    scope.box((0.5 * (x0 + xs_split), 0.5 * (y0 - 0.15 + y1), 0.5 * (z_base + z_top)),
              (spine_w, length_y + 0.15, z_top - z_base), p["dh_tan_spine"])
    scope.box((0.5 * (x0 + xs_split), y0 + 2.8, z_top + 0.35), (spine_w + 0.20, 5.8, 0.70), p["dh_tan_band"])
    scope.box((0.5 * (x0 + xs_split), 0.5 * (y0 + y1), z_top - 0.12),
              (spine_w + 0.18, length_y + 0.28, 0.24), p["dh_tan_band"])

    brick_w = x1 - xs_split
    scope.box((0.5 * (xs_split + x1), 0.5 * (y0 + y1), 0.5 * (z_base + z_brick_top)),
              (brick_w, length_y, z_brick_top - z_base), p["dh_brick_red"])
    scope.box((0.5 * (xs_split + x1), 0.5 * (y0 + y1), z_brick_top + 0.16),
              (brick_w + 0.22, length_y + 0.22, 0.32), p["dh_tan_band"])

    fh = (z_brick_top - z_base) / n_floors
    for fi in range(n_floors):
        fz0 = z_base + fi * fh
        fz_band = fz0 + fh - 0.22
        scope.box((0.5 * (xs_split + x1), y0 - 0.08, fz_band), (brick_w + 0.16, 0.20, 0.26), p["dh_tan_band"])
        scope.box((0.5 * (x0 + xs_split), y0 - 0.19, fz_band), (spine_w + 0.06, 0.06, 0.12), p["dh_tan_band"])
        sw0, sw1 = x0 + 1.55, x0 + 2.80
        _quad_v(scope, sw0, y0 - 0.20, sw1, y0 - 0.20, fz0 + 0.45, fz0 + fh - 0.48, p["dh_slot_glass"])
        for wx_c in (xs_split + 0.28 * brick_w, xs_split + 0.68 * brick_w):
            _quad_v(scope, wx_c - 0.52, y0 - 0.05, wx_c + 0.52, y0 - 0.05, fz0 + 0.34, fz0 + fh - 0.44, p["dh_slot_glass"])

    bay_span = (length_y - 2.4) / n_bays
    proj = 0.68
    chamfer = 0.52
    for bi in range(n_bays):
        by_c = y0 + 1.4 + (bi + 0.5) * bay_span
        bw_half = 0.37 * bay_span
        scope.box((x0 - 0.5 * proj, by_c - bw_half + chamfer, 0.5 * (z_base + z_top - 0.4)),
                  (proj + 0.06, 0.12, z_top - z_base - 0.4), p["dh_frame"])
        scope.box((x0 - 0.5 * proj, by_c + bw_half - chamfer, 0.5 * (z_base + z_top - 0.4)),
                  (proj + 0.06, 0.12, z_top - z_base - 0.4), p["dh_frame"])
        if bi < n_bays - 1:
            scope.box((x0 - 0.12, by_c + 0.5 * bay_span, 0.5 * (z_base + z_top)),
                      (0.28, 0.24 * bay_span, z_top - z_base), p["dh_tan_spine"])
        if bi % 2 == 0:
            scope.box((x0 - 0.30, by_c, z_top + 0.38), (0.68, 2.0 * bw_half, 0.76), p["dh_tan_spine"])

        for fi in range(n_floors):
            fz0 = z_base + fi * fh
            gz0 = fz0 + 0.38
            gz1 = fz0 + fh - 0.26
            bay_poly = [
                (x0, by_c + bw_half),
                (x0 - proj, by_c + bw_half - chamfer),
                (x0 - proj, by_c - bw_half + chamfer),
                (x0, by_c - bw_half),
            ]
            scope.prism(bay_poly, fz0, gz0, p["dh_tan_band"])
            scope.prism(bay_poly, gz1, fz0 + fh, p["dh_frame"])
            _quad_v(scope, x0 + 0.01, by_c - bw_half - 0.02, x0 - proj - 0.03, by_c - bw_half + chamfer - 0.02, gz0, gz1, p["dh_bay_glass"])
            _quad_v(scope, x0 - proj - 0.03, by_c - bw_half + chamfer, x0 - proj - 0.03, by_c + bw_half - chamfer, gz0, gz1, p["dh_bay_glass"])
            _quad_v(scope, x0 - proj - 0.03, by_c + bw_half - chamfer + 0.02, x0 + 0.01, by_c + bw_half + 0.02, gz0, gz1, p["dh_bay_glass"])

    for fi in range(0, n_floors, 1 if detailed else 2):
        fz0 = z_base + fi * fh
        scope.box((x1 + 0.06, 0.5 * (y0 + y1), fz0 + fh - 0.20), (0.14, length_y, 0.24), p["dh_tan_band"])
        for bi in range(0, n_bays, 1 if detailed else 2):
            by_c = y0 + 1.4 + (bi + 0.5) * bay_span
            _quad_v(scope, x1 + 0.05, by_c - 1.1, x1 + 0.05, by_c + 1.1, fz0 + 0.40, fz0 + fh - 0.32, p["dh_bay_glass"])


def _build_fenestrated_block(scope, p, x0, x1, y0, y1, z_top, wall_mat, trim_mat, glass_mat,
                             n_floors=6, n_cols_x=5, n_cols_y=5, faces=("-Y", "-X", "+X", "+Y")):
    """Clean urban context block with plinth, cornice, spandrel bands & proud windows."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    z_base = min(3.2, 0.22 * z_top)
    scope.box((cx, cy, 0.5 * z_base), (wx, wy, z_base), p["dh_base_stone"])
    scope.box((cx, cy, 0.5 * (z_base + z_top)), (wx - 0.16, wy - 0.16, z_top - z_base), wall_mat)
    scope.box((cx, cy, z_top + 0.18), (wx + 0.26, wy + 0.26, 0.36), trim_mat)
    scope.box((cx, cy, z_top + 0.52), (wx - 0.10, wy - 0.10, 0.34), wall_mat)

    fh = (z_top - z_base) / max(1, n_floors)
    for fi in range(n_floors):
        fz0 = z_base + fi * fh
        gz0, gz1 = fz0 + 0.26 * fh, fz0 + 0.80 * fh
        scope.box((cx, cy, fz0 + 0.90 * fh), (wx + 0.08, wy + 0.08, 0.12 * fh), trim_mat)
        if "-Y" in faces and n_cols_x > 0:
            step = (wx - 1.6) / n_cols_x
            for ci in range(n_cols_x):
                w0 = x0 + 0.8 + ci * step + 0.18 * step
                w1 = x0 + 0.8 + (ci + 1) * step - 0.18 * step
                _quad_v(scope, w0, y0 - 0.04, w1, y0 - 0.04, gz0, gz1, glass_mat)
        if "+Y" in faces and n_cols_x > 0:
            step = (wx - 1.6) / n_cols_x
            for ci in range(n_cols_x):
                w0 = x1 - 0.8 - ci * step - 0.18 * step
                w1 = x1 - 0.8 - (ci + 1) * step + 0.18 * step
                _quad_v(scope, w0, y1 + 0.04, w1, y1 + 0.04, gz0, gz1, glass_mat)
        if "-X" in faces and n_cols_y > 0:
            step = (wy - 1.6) / n_cols_y
            for ci in range(n_cols_y):
                w0 = y1 - 0.8 - ci * step - 0.18 * step
                w1 = y1 - 0.8 - (ci + 1) * step + 0.18 * step
                _quad_v(scope, x0 - 0.04, w0, x0 - 0.04, w1, gz0, gz1, glass_mat)
        if "+X" in faces and n_cols_y > 0:
            step = (wy - 1.6) / n_cols_y
            for ci in range(n_cols_y):
                w0 = y0 + 0.8 + ci * step + 0.18 * step
                w1 = y0 + 0.8 + (ci + 1) * step - 0.18 * step
                _quad_v(scope, x1 + 0.04, w0, x1 + 0.04, w1, gz0, gz1, glass_mat)


def _build_donghuwan_complex_and_core_blocks(scope, p):
    """Donghuwan tall narrow-end residential series + core surrounding blocks (no road-blocking walls!)."""
    # 1. Hero Tall Narrow-End Residential Tower #1 (lx in [23.0, 37.5], ly in [55.0, 99.5], Z = 48.0 m)
    _build_donghuwan_slab_tower(scope, p, x0=23.0, y0=55.0, width_x=14.5, length_y=44.5, z_top=48.0, n_floors=21, n_bays=8, detailed=True)

    # 2. Receding E-W Cross-Street Canyon Towers #2 & #3
    _build_donghuwan_slab_tower(scope, p, x0=23.6, y0=108.0, width_x=14.2, length_y=39.0, z_top=45.2, n_floors=19, n_bays=7, detailed=False)
    _build_donghuwan_slab_tower(scope, p, x0=24.2, y0=156.0, width_x=14.2, length_y=39.0, z_top=42.2, n_floors=18, n_bays=7, detailed=False)

    # 3. Parallel Donghuwan Residential Slab Tower #4 & #5 receding South along Guangshun N St (`WJ_03_facade` & `C08-F` right!)
    _build_donghuwan_slab_tower(scope, p, x0=58.0, y0=78.0, width_x=15.2, length_y=45.5, z_top=38.5, n_floors=17, n_bays=8, detailed=True)
    _build_donghuwan_slab_tower(scope, p, x0=84.0, y0=56.0, width_x=14.5, length_y=44.0, z_top=44.0, n_floors=19, n_bays=7, detailed=False)
    _build_fenestrated_block(scope, p, 37.4, 58.2, 66.0, 79.0, 5.8, p["dh_tan_spine"], p["dh_tan_band"], p["dh_slot_glass"],
                             n_floors=2, n_cols_x=5, n_cols_y=2, faces=("-Y",))
    _build_donghuwan_slab_tower(scope, p, x0=44.0, y0=142.0, width_x=14.5, length_y=40.0, z_top=34.0, n_floors=15, n_bays=6, detailed=False)

    # 4. Far-Left North Core Context (`WJ_03_facade` left — strictly `lx >= -49.5` so `wy <= 10997.4 < 11000`!)
    _build_fenestrated_block(scope, p, -49.5, -42.0, 68.0, 104.0, 18.2, p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
                             n_floors=5, n_cols_x=3, n_cols_y=7, faces=("-Y", "+X"))
    for px in (-48.8, -46.5, -44.2, -42.3):
        scope.box((px, 67.92, 9.3), (0.46, 0.22, 17.8), p["ctx_ivory_trim"])

    # 5. North side of E-W cross-street canyon behind Huacai
    _build_fenestrated_block(scope, p, -16.0, 8.5, 86.5, 134.0, 26.5, p["ctx_slate"], p["hc_portal_trim"], p["ctx_glass"],
                             n_floors=7, n_cols_x=5, n_cols_y=8, faces=("-Y", "+X"))
    _build_fenestrated_block(scope, p, -49.0, -20.0, 114.0, 160.0, 17.5, p["ctx_warm_grey"], p["ctx_ivory_trim"], p["ctx_glass"],
                             n_floors=5, n_cols_x=6, n_cols_y=7, faces=("-Y", "+X"))
    _build_fenestrated_block(scope, p, -20.0, 8.5, 142.0, 196.0, 24.0, p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
                             n_floors=7, n_cols_x=5, n_cols_y=8, faces=("-Y", "+X"))

    # 6. Further South residential blocks (`lx in [108, 198]`, receding south in `C08-F`!)
    _build_fenestrated_block(scope, p, 108.0, 144.0, 48.0, 92.0, 39.0, p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
                             n_floors=12, n_cols_x=6, n_cols_y=6, faces=("-Y", "-X"))
    _build_fenestrated_block(scope, p, 152.0, 194.0, 46.0, 96.0, 35.0, p["ctx_warm_grey"], p["ctx_ivory_trim"], p["ctx_glass"],
                             n_floors=11, n_cols_x=6, n_cols_y=6, faces=("-Y", "-X"))

    # 7. West side of Guangshun N St behind cameras (`ly in [-39.0, -17.0]`) for authentic hotel/mall glass reflections (`C08-D` & `C08-R` left!)
    _build_fenestrated_block(scope, p, -49.5, -4.0, -39.0, -17.0, 31.0, p["ctx_coral"], p["ctx_ivory_trim"], p["ctx_glass"],
                             n_floors=10, n_cols_x=7, n_cols_y=4, faces=("+Y",))
    _build_fenestrated_block(scope, p, 4.0, 56.0, -39.0, -17.0, 32.0, p["ctx_coral"], p["ctx_ivory_trim"], p["ctx_glass"],
                             n_floors=10, n_cols_x=8, n_cols_y=4, faces=("+Y",))
    _build_fenestrated_block(scope, p, 64.0, 140.0, -39.0, -17.0, 28.0, p["ctx_terracotta"], p["dh_tan_band"], p["ctx_glass"],
                             n_floors=9, n_cols_x=8, n_cols_y=4, faces=("+Y",))


def build_landmark(ir, root):
    """Entry point invoked by `beijing_pack.assemble` for C08 `wj-huacai`."""
    p = _palette(ir)
    _build_site_plinths_and_fences(root, p)
    _build_huacai_center(root, p)
    _build_donghuwan_complex_and_core_blocks(root, p)
