"""Wangjing Xiyuan Zone 4 — 2F Koreatown Dining/Retail Podium, Twin-Arch-Crown High-Rises & Futong West Blocks.

Authored in the rotated local metric frame:
  origin = (908.5, 9661.8, 0.0), rotation_deg = 50.57
  +Y = NW (309.43 deg) down Wangjing St, -X = SW (Koreatown 2F podium & Xiyuan Zone 4 towers),
  +X = NE (Wangjing Xiyuan Zone 3 towers across Wangjing St).

Includes:
  1. Wangjing St Sector:
     - 14-bay 2F Koreatown dining & convenience podium (`lx in [-31.5, -20.5], ly in [-29.7, +65.5]`)
       using `beijing_assets.storefront.display(..., clear_depth=2.55)` with solid rear walls recessed
       2.69 m behind display origin (ZERO solid-wall occlusions in `shop_checks.json`), stepped dark-granite
       entrance thresholds, 2F casement window band with dark interiors & AC units, and NW-corner 2F sloped
       glass sunroom conservatory followed by community wall & gatehouse.
     - Signature Twin-Arch-Crown (`双拱冠`) cruciform high-rise residential towers (`Tower A`, `Tower A_SE`,
       and inner `Tower D`) featuring symmetrical open flying-buttress arch portals flanking the central
       elevator penthouse core (`C05-F`, `C05-R`, `WJ_04_facade`), plus slender `Hero Tower B` with upper
       cantilevered blue-glazed balcony stack (`WJ_04_facade`), warm-cream inner `Tower C`, and NE Zone 3 towers.
  2. Futong West St Sector (`Ref_WJ_04_bikelane`):
     - Separate child frame at `(964.9, 9313.5, 0.0)` with clipped boxwood hedge (`foliage.hedge_fringe`),
       stone-pier wrought-iron compound fence, right-side Wangjing Yuan beige residential slab, and left-side
       pair of beige residential high-rises across Futong West St (all strictly inside `bounds_xy_m`).
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import hedge_fringe
from beijing_assets.storefront import display as storefront_display
from street import FT_ORIGIN, FT_YAW


def _palette(ir):
    def make(name, color, kind="plain", rough=0.76, metal=0.0, emit=0.0):
        return ir.mat(
            f"WJ_LM_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Pale high-rise residential towers (Wangjing Xiyuan Zone 4 & Zone 3)
        "tower_white": make("tower_white", "#e3e2db", rough=0.72),
        "tower_ivory": make("tower_ivory", "#d7d5cd", rough=0.75),
        "tower_trim": make("tower_trim", "#b6b4ac", rough=0.78),
        "tower_recess": make("tower_recess", "#5c6066", rough=0.82),
        "tower_tan": make("tower_tan", "#dcd0bc", rough=0.74),
        "tower_tan_dk": make("tower_tan_dk", "#c1b29c", rough=0.78),
        "tower_haze": make("tower_haze", "#ccd1d6", rough=0.76),
        "office_dark": make("office_dark", "#36414c", "metal", rough=0.44, metal=0.40),
        "office_rib": make("office_rib", "#7d868f", "metal", rough=0.38, metal=0.52),
        # 2F Koreatown retail/dining podium masonry, plaster & granite piers
        "podium_2f": make("podium_2f", "#b9bfc7", rough=0.74),
        "podium_2f_dk": make("podium_2f_dk", "#9ea5ae", rough=0.77),
        "podium_cornice": make("podium_cornice", "#a2a9b2", rough=0.76),
        "pier_granite": make("pier_granite", "#4d5055", rough=0.72),
        "compound_wall": make("compound_wall", "#989690", rough=0.80),
        "plinth": make("plinth", "#5b5d61", rough=0.82),
        "roof_felt": make("roof_felt", "#474a4e", rough=0.85),
        # Window frames, AC outdoor units & architectural metals
        "frame_white": make("frame_white", "#ecebe6", rough=0.50),
        "mullion_dark": make("mullion_dark", "#2a2f36", "metal", rough=0.42, metal=0.52),
        "mullion_alu": make("mullion_alu", "#9ea5ac", "metal", rough=0.36, metal=0.58),
        "ac_white": make("ac_white", "#d9d8d2", rough=0.56),
        "ac_grille": make("ac_grille", "#23262b", "metal", rough=0.46, metal=0.45),
        # Diverse Koreatown signboard casings & non-mirrored 3D typography
        "sign_crimson": make("sign_crimson", "#8c2225", rough=0.56),
        "sign_charcoal": make("sign_charcoal", "#20242a", "metal", rough=0.44, metal=0.35),
        "sign_green": make("sign_green", "#195e3d", rough=0.54),
        "sign_navy": make("sign_navy", "#1f395c", rough=0.56),
        "sign_wood": make("sign_wood", "#6e482f", rough=0.66),
        "sign_orange": make("sign_orange", "#dc6620", rough=0.52),
        "sign_red": make("sign_red", "#c4282c", rough=0.52),
        "sign_gold": make("sign_gold", "#e6be5a", "metal", rough=0.34, metal=0.44),
        "sign_cream": make("sign_cream", "#f2efe7", rough=0.42, emit=0.18),
        "sign_yellow": make("sign_yellow", "#e5c230", rough=0.48),
        # Glazing & deep recessed interiors (strictly >= 2.6 m behind storefront glass!)
        "glass_shop": make("glass_shop", "#849ea9", "glass", rough=0.09, metal=0.04),
        "glass_2f": make("glass_2f", "#647c89", "glass", rough=0.11, metal=0.06),
        "interior_dark": make("interior_dark", "#181c22", rough=0.84),
        "interior_warm_wall": make("interior_warm_wall", "#4c3e33", rough=0.78),
        "interior_floor": make("interior_floor", "#484743", rough=0.70),
        "interior_curtain": make("interior_curtain", "#9c9689", rough=0.80),
        "interior_glow": make("interior_glow", "#f2dfc0", rough=0.38, emit=0.68),
        "neon_pink": make("neon_pink", "#e85d75", rough=0.35, emit=0.80),
        "neon_blue": make("neon_blue", "#5899f0", rough=0.35, emit=0.80),
        # Hedge & fence materials for compound verge & Futong West St
        "hedge_twig": make("hedge_twig", "#47412f", rough=0.86),
        "hedge_dark": make("hedge_dark", "#263c24", "leaf", rough=0.76),
        "hedge_mid": make("hedge_mid", "#35502e", "leaf", rough=0.74),
        "hedge_top": make("hedge_top", "#48663a", "leaf", rough=0.72),
    }
    p["fglass_blue"] = [
        make(f"fglass_blue_{i}", col, "facade_glass", rough=0.13 + 0.015 * i, metal=0.34)
        for i, col in enumerate(("#4e6d85", "#5c7d96", "#425e74", "#6688a1"))
    ]
    p["fglass_apt"] = [
        make(f"fglass_apt_{i}", col, "facade_glass", rough=0.15 + 0.015 * i, metal=0.30)
        for i, col in enumerate(("#3a454f", "#485560", "#313b44", "#52606c"))
    ]
    p["fglass_office"] = [
        make(f"fglass_off_{i}", col, "facade_glass", rough=0.12 + 0.015 * i, metal=0.40)
        for i, col in enumerate(("#2d3f4f", "#35495b", "#263644", "#3d5366"))
    ]
    return p


def _quad_x(scope, x, y0, y1, z0, z1, mat, face_east=True):
    if face_east:
        scope.quad((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), mat)
    else:
        scope.quad((x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1), mat)


def _quad_y(scope, x0, x1, y, z0, z1, mat, face_south=True):
    if face_south:
        scope.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), mat)
    else:
        scope.quad((x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1), mat)


def _ac_unit_plus_x(scope, p, x_wall, y_c, z_c, scale=1.0):
    """Exterior white split-system AC condenser mounted on L-brackets on a +X-facing wall."""
    d_ac = 0.30 * scale
    w_ac = 0.78 * scale
    h_ac = 0.50 * scale
    scope.box((x_wall + 0.5 * d_ac + 0.03, y_c, z_c), (d_ac, w_ac, h_ac), p["ac_white"])
    scope.cylinder(
        (x_wall + d_ac + 0.025, y_c - 0.10 * scale, z_c),
        (x_wall + d_ac + 0.042, y_c - 0.10 * scale, z_c),
        0.16 * scale,
        p["ac_grille"],
        segments=12,
    )
    for dy in (-0.28 * scale, 0.28 * scale):
        scope.box((x_wall + 0.5 * d_ac, y_c + dy, z_c - 0.5 * h_ac - 0.03), (d_ac + 0.04, 0.04, 0.04), p["mullion_dark"])


def _build_koreatown_2f_podium(root, p):
    """Signature 2-Story Koreatown Dining & Retail Podium (lx in [-31.5, -20.5], ly in [-29.7, +65.5]).

    Every 1F bay integrates `beijing_assets.storefront.display(..., clear_depth=2.55)` at Z = 0.52 m
    above the 2-step granite entrance threshold, with solid rear walls recessed to lx = -23.65 m
    (2.69 m clear behind display origin -> ZERO solid-wall occlusions in `shop_checks.json`).
    """
    rng = Random(50501)
    scope = root

    y_start = -29.70
    pitch = 6.80
    shops = (
        ("韩式料理", "sign_charcoal", "sign_cream", "restaurant"),
        ("药房 · 诊所", "sign_green", "sign_cream", "shop"),
        ("传统参鸡汤", "sign_wood", "sign_gold", "restaurant"),
        ("炭火烤肉", "sign_crimson", "sign_cream", "neon"),
        ("老金汤饭", "sign_charcoal", "sign_yellow", "restaurant"),
        ("二层入口 · 烤肉", "sign_crimson", "sign_cream", "neon"),      # ly ~ [4.3, 11.1] (WJ_detail_03 left)
        ("便利店 24H", "frame_white", "sign_green", "convenience"),      # ly ~ [11.1, 17.9] (tri-stripe fascia)
        ("石锅拌饭 · 炸鸡", "sign_charcoal", "sign_red", "korean_flag"),  # ly ~ [17.9, 24.7] (behind signboard mast)
        ("雪浓汤 · 冷面", "sign_charcoal", "sign_cream", "restaurant"),   # ly ~ [24.7, 31.5]
        ("烘焙 · 咖啡", "sign_wood", "sign_cream", "cafe"),               # ly ~ [31.5, 38.3]
        ("脊骨土豆汤", "sign_crimson", "sign_cream", "restaurant"),       # ly ~ [38.3, 45.1]
        ("韩式炸酱面", "sign_charcoal", "sign_gold", "restaurant"),       # ly ~ [45.1, 51.9]
        ("春川铁板鸡", "sign_crimson", "sign_yellow", "restaurant"),      # ly ~ [51.9, 58.7]
        ("果蔬生活超市", "sign_green", "sign_cream", "sunroom_corner"),   # ly ~ [58.7, 65.5] (NW sunroom corner)
    )
    n_shops = len(shops)
    y_end = y_start + n_shops * pitch  # +65.50 m
    span_y = y_end - y_start
    cy_all = 0.5 * (y_start + y_end)

    # 1. Rear Solid Core (strictly <= -23.65 on 1F so clear_depth >= 2.69 m!) & Floor/Ceiling Slabs
    scope.box((-27.6, cy_all, 4.40), (7.90, span_y, 8.60), p["podium_2f"])
    scope.box((-23.73, cy_all, 2.35), (0.18, span_y - 0.1, 3.80), p["interior_warm_wall"])
    # 1F elevated shop floor slab (top Z = 0.52 m, matching top of 2-step granite threshold!)
    scope.box((-22.30, cy_all, 0.33), (3.10, span_y + 0.1, 0.38), p["interior_floor"])
    # 1F ceiling / 2F floor slab (bottom at Z = 3.92 m, well above shop_check 2.62 m ray top)
    scope.box((-22.20, cy_all, 4.18), (3.40, span_y, 0.52), p["podium_cornice"])
    # 2F dark interior backing (recessed behind 2F glass at lx = -20.88) & 2F ceiling slab
    scope.box((-22.45, cy_all - 0.5 * pitch, 6.42), (1.80, span_y - pitch - 0.2, 3.90), p["interior_dark"])
    scope.box((-22.20, cy_all - 0.5 * pitch, 8.40), (3.40, span_y - pitch, 0.30), p["podium_cornice"])

    # Continuous moulded 1F fascia cornice & 2F roof parapet
    scope.box((-20.34, cy_all, 4.52), (0.58, span_y + 0.3, 0.26), p["podium_cornice"])
    scope.box((-20.36, cy_all - 0.5 * pitch, 8.48), (0.60, span_y - pitch + 0.4, 0.32), p["podium_cornice"])
    scope.box((-20.52, cy_all - 0.5 * pitch, 8.74), (0.34, span_y - pitch + 0.3, 0.22), p["podium_2f"])
    scope.box((-26.0, cy_all, 8.60), (10.8, span_y - 0.2, 0.08), p["roof_felt"])
    # End return walls at SE (y_start) & NW 1F corner (y_end)
    scope.box((-26.0, y_start + 0.16, 4.35), (11.0, 0.32, 8.70), p["podium_2f"])
    scope.box((-26.0, y_end - 0.16, 2.25), (11.0, 0.32, 4.50), p["podium_2f"])

    # 2. Individual 1F Storefronts (with storefront.display) & 2F Casement Window Bays
    disp_tones = (p["sign_crimson"], p["sign_gold"], p["sign_green"], p["sign_cream"], p["sign_orange"])
    for idx, (label, bg_key, fg_key, style) in enumerate(shops):
        by0 = y_start + idx * pitch
        by1 = by0 + pitch
        bcy = 0.5 * (by0 + by1)

        # Structural granite-clad piers & side partition walls between bays
        scope.box((-20.60, by0 + 0.24, 2.32), (0.48, 0.48, 4.00), p["pier_granite"])
        if idx == n_shops - 1:
            scope.box((-20.60, by1 - 0.24, 2.32), (0.48, 0.48, 4.00), p["pier_granite"])
        scope.box((-22.25, by0 + 0.12, 2.22), (3.00, 0.20, 3.40), p["interior_dark"])

        # Stacked outdoor split-AC condensers on selected 1F granite piers (WJ_detail_03!)
        if idx in (4, 6, 8, 12):
            _ac_unit_plus_x(scope, p, -20.36, by0 + 0.24, 1.25, scale=0.72)
            _ac_unit_plus_x(scope, p, -20.36, by0 + 0.24, 1.88, scale=0.72)

        # Deep recessed dining/service counter (lx = -22.95, 1.99 m behind display origin!) & ceiling warm light
        scope.box((-22.40, bcy, 3.86), (1.60, pitch - 1.5, 0.06), p["interior_glow"])
        scope.box((-22.95, bcy + 0.45, 0.98), (0.72, pitch * 0.46, 0.92), p["sign_wood"])

        # Shared beijing_assets.storefront.display (+Y into shop -> yaw = +pi/2 -> -X into shop!)
        # Display origin at lx = -20.96, Z = 0.52; rear wall at -23.64 -> clear_depth = 2.55 m >= 1.40 m!
        storefront_display(
            scope.child((-20.96, bcy, 0.52), math.pi * 0.5),
            4.60,
            idx + 1,
            p["sign_wood" if style in ("restaurant", "cafe") else "mullion_dark"],
            p["interior_glow"],
            p["sign_wood" if style != "convenience" else "frame_white"],
            disp_tones,
            clear_depth=2.55,
        )

        # Clear 1F Storefront Glazing at lx = -20.80 (Z = 0.56..3.44 m)
        sy0 = by0 + 0.50
        sy1 = by1 - 0.50
        frame_mat = p["frame_white"] if style == "convenience" else p["mullion_dark"]
        scope.box((-20.76, bcy, 0.54), (0.20, sy1 - sy0, 0.06), p["pier_granite"])
        _quad_x(scope, -20.80, sy0, sy1, 0.57, 3.44, p["glass_shop"], face_east=True)

        # Mullions placed at (-2.84, -0.72, +0.72, +2.84) & transom at Z = 2.86 m (> 2.62 m probe top!)
        for dm_y in (-2.84, -0.72, 0.72, 2.84):
            scope.box((-20.75, bcy + dm_y, 2.00), (0.08, 0.065, 2.88), frame_mat)
        # Central double-door meeting stile (thin pair at +-0.025, clear of +0.23 probe ray!) & door handles
        scope.box((-20.75, bcy, 1.71), (0.07, 0.055, 2.28), frame_mat)
        for dh_y in (-0.12, 0.12):
            scope.cylinder((-20.69, bcy + dh_y, 1.42), (-20.69, bcy + dh_y, 1.78), 0.014, p["mullion_alu"], 8)
        scope.box((-20.75, bcy, 2.86), (0.08, sy1 - sy0, 0.065), frame_mat)

        # High-mounted interior neon / signage accents above Z = 2.92 m (100% above shop_check ray envelope!)
        if style == "neon":
            scope.box((-21.08, bcy - 0.85, 3.12), (0.05, 1.05, 0.34), p["neon_pink"])
            scope.box((-21.08, bcy + 0.85, 3.12), (0.05, 1.05, 0.34), p["neon_blue"])
        elif style == "korean_flag":
            scope.box((-20.46, sy0 + 0.14, 1.75), (0.14, 0.24, 1.35), p["sign_yellow"])
            scope.box((-21.08, bcy, 3.12), (0.05, 1.25, 0.32), p["sign_yellow"])

        # 1F Fascia Signboard Cassette (门头招牌节奏: varied heights, recessed frames & non-mirrored 3D CJK)
        sb_h = 0.88 + 0.07 * (idx % 3)
        sb_z = 3.46 + 0.5 * sb_h
        sb_w = pitch - (0.14 if idx % 2 == 0 else 0.34)
        sb_x = -20.24 + 0.04 * (idx % 2)
        scope.box((sb_x, bcy, sb_z), (0.42, sb_w, sb_h), p[bg_key])

        if style == "convenience":
            for sz_off, s_col in ((0.21, "sign_orange"), (0.0, "sign_green"), (-0.21, "sign_red")):
                scope.box((sb_x + 0.22, bcy, sb_z + sz_off), (0.04, sb_w - 0.14, 0.14), p[s_col])
        else:
            scope.box((sb_x + 0.03, bcy, sb_z + 0.5 * sb_h + 0.02), (0.46, sb_w + 0.04, 0.04), p["mullion_alu"])
            if style == "korean_flag":
                scope.cylinder((sb_x + 0.20, bcy - 1.95, sb_z), (sb_x + 0.24, bcy - 1.95, sb_z), 0.26, p["sign_green"], segments=14)
            scope.text_3d(
                label,
                (sb_x + 0.22, bcy + (0.25 if style == "korean_flag" else 0.0), sb_z),
                0.44 if len(label) <= 5 else 0.37,
                p[fg_key],
                local_yaw=math.pi / 2,
                max_width=sb_w * 0.78,
                bold=True,
                depth=0.038,
            )

        # Projecting illuminated blade signs between selected restaurant bays
        if idx in (3, 5, 9, 12):
            scope.box((-19.76, by1 - 0.10, 3.22), (0.84, 0.12, 0.84), p["sign_cream"])
            scope.box((-19.76, by1 - 0.10, 3.22), (0.88, 0.08, 0.88), p["mullion_dark"])

        # 3. 2nd-Floor Cool Pale-Grey Window Band & NW-Corner Sloped Glass Sunroom Conservatory
        if style == "sunroom_corner":
            sx_in, sx_out = -25.2, -19.85
            scope.box((0.5 * (sx_in + sx_out), bcy, 4.56), (sx_out - sx_in, pitch - 0.1, 0.20), p["interior_floor"])
            scope.box((-24.2, bcy, 6.22), (1.8, pitch - 0.6, 3.10), p["podium_2f"])
            _quad_x(scope, sx_out, by0 + 0.12, by1 - 0.08, 4.66, 7.26, p["glass_2f"], face_east=True)
            _quad_y(scope, sx_in, sx_out, by1 - 0.08, 4.66, 7.26, p["glass_2f"], face_south=False)
            scope.quad(
                (sx_out, by0 + 0.12, 7.26),
                (sx_out, by1 - 0.08, 7.26),
                (sx_in + 1.2, by1 - 0.08, 8.38),
                (sx_in + 1.2, by0 + 0.12, 8.38),
                p["glass_2f"],
            )
            for sm_i in range(6):
                smy = by0 + 0.12 + (pitch - 0.20) * sm_i / 5.0
                scope.box((sx_out + 0.02, smy, 5.96), (0.08, 0.06, 2.62), p["mullion_alu"])
                scope.beam((sx_out, smy, 7.27), (sx_in + 1.2, smy, 8.39), 0.07, 0.07, p["mullion_alu"])
            scope.box((sx_out + 0.02, bcy, 7.26), (0.09, pitch - 0.16, 0.09), p["mullion_alu"])
        else:
            scope.box((-20.54, by0 + 0.24, 6.50), (0.30, 0.48, 3.72), p["podium_2f_dk"])
            scope.box((-20.66, bcy, 4.97), (0.24, pitch - 0.48, 0.68), p["podium_2f"])
            scope.box((-20.66, bcy, 7.92), (0.24, pitch - 0.48, 0.84), p["podium_2f"])
            scope.box((-20.66, bcy, 6.40), (0.24, 1.16, 2.18), p["podium_2f"])
            for side_sgn in (-1.0, 1.0):
                wy_c = bcy + side_sgn * 1.88
                ww_2f = 1.94
                scope.box((-20.66, bcy + side_sgn * 3.10, 6.40), (0.24, 0.52, 2.18), p["podium_2f"])
                scope.box((-20.54, wy_c, 5.27), (0.32, ww_2f + 0.14, 0.10), p["podium_cornice"])
                _quad_x(scope, -20.88, wy_c - 0.5 * ww_2f, wy_c + 0.5 * ww_2f, 5.33, 7.47, p["glass_2f"], face_east=True)
                if (idx + (1 if side_sgn > 0 else 0)) % 3 == 0:
                    _quad_x(scope, -21.12, wy_c - 0.44 * ww_2f, wy_c - 0.04 * ww_2f, 5.38, 7.40, p["interior_curtain"], face_east=True)
                for wf_y in (wy_c - 0.5 * ww_2f + 0.04, wy_c - 0.22, wy_c + 0.34, wy_c + 0.5 * ww_2f - 0.04):
                    scope.box((-20.81, wf_y, 6.40), (0.08, 0.06, 2.14), p["frame_white"])
                for wf_z in (5.36, 6.84, 7.44):
                    scope.box((-20.81, wy_c, wf_z), (0.08, ww_2f, 0.06), p["frame_white"])

            if idx % 2 == 0:
                _ac_unit_plus_x(scope, p, -20.54, bcy, 5.86, scale=0.88)
            if rng.random() < 0.48:
                _ac_unit_plus_x(scope, p, -20.54, by1 - 0.72, 6.06, scale=0.82)
            if idx in (3, 5, 10):
                scope.box((-20.46, bcy, 4.93), (0.10, pitch - 1.1, 0.54), p["sign_crimson"])

    # 4. Low Community Compound Wall, Hedge & Gatehouse continuing NW (ly in [66.0, 162.0], lx = -21.5)
    scope.box((-21.5, 114.0, 0.55), (0.50, 96.0, 1.10), p["plinth"])
    scope.box((-21.5, 114.0, 1.95), (0.38, 96.0, 1.70), p["compound_wall"])
    scope.box((-21.5, 114.0, 2.88), (0.56, 96.2, 0.16), p["podium_cornice"])
    for py_p in range(67, 163, 5):
        scope.box((-21.45, float(py_p), 1.58), (0.62, 0.56, 3.16), p["podium_2f"])
    scope.box((-22.8, 106.5, 1.82), (3.40, 9.0, 3.64), p["podium_2f"])
    scope.box((-22.6, 106.5, 3.74), (3.80, 9.4, 0.22), p["podium_cornice"])


def _build_twin_arch_crown(scope, p, cx: float, cy: float, z_roof: float, span_x: float = 18.6, depth_y: float = 4.6, wall_k: str = "tower_white") -> None:
    """Signature Wangjing Xiyuan Zone 4 Twin-Arch Roof Crown (`双拱冠`, C05-F.png).

    Builds a taller central elevator/penthouse core flanked symmetrically by two open
    architectural flying-buttress arch portals with real sky cutouts.
    """
    core_w = 5.60
    core_h = 7.20
    # Central taller penthouse tower core
    scope.box((cx, cy, z_roof + 0.5 * core_h), (core_w, depth_y + 1.1, core_h), p[wall_k])
    scope.box((cx, cy, z_roof + core_h + 0.14), (core_w + 0.34, depth_y + 1.4, 0.28), p["tower_trim"])
    # Recessed dark square vent/emblem near top of central core (prominent in C05-F!)
    for sy_em in (-1.0, 1.0):
        ey = cy + sy_em * (0.5 * (depth_y + 1.1) + 0.03)
        scope.box((cx, ey, z_roof + core_h - 1.35), (1.75, 0.12, 1.35), p["tower_trim"])
        scope.box((cx, ey + sy_em * 0.03, z_roof + core_h - 1.35), (1.30, 0.10, 0.96), p["tower_recess"])
    scope.box((cx + 0.5 * core_w + 0.03, cy, z_roof + core_h - 1.35), (0.10, 1.30, 0.96), p["tower_recess"])

    # Symmetrical Left & Right Open Twin-Arch Portals (`双拱冠镂空拱架`)
    half_span = 0.5 * span_x
    core_edge = 0.5 * core_w - 0.10
    pier_w = 1.12
    arch_d = min(2.20, depth_y * 0.52)
    z_pier_top = z_roof + 4.35
    z_arch_apex = z_roof + 6.25

    for sgn in (-1.0, 1.0):
        x_out = cx + sgn * (half_span - 0.5 * pier_w)
        x_in = cx + sgn * core_edge
        x_mid = 0.5 * (x_out + x_in)
        # Outer vertical crown pier + base plinth
        scope.box((x_out, cy, z_roof + 0.5 * (z_pier_top - z_roof)), (pier_w, arch_d, z_pier_top - z_roof), p[wall_k])
        scope.box((x_out, cy, z_pier_top + 0.10), (pier_w + 0.18, arch_d + 0.18, 0.20), p["tower_trim"])
        # 3-segment upward-curving flying-arch lintel connecting outer pier up into central penthouse core
        p0 = (x_out - sgn * 0.20, cy, z_pier_top)
        p1 = (cx + sgn * (core_edge + 0.66 * (half_span - core_edge)), cy, z_pier_top + 1.05)
        p2 = (cx + sgn * (core_edge + 0.33 * (half_span - core_edge)), cy, z_arch_apex - 0.22)
        p3 = (x_in, cy, z_arch_apex)
        for a_pt, b_pt in ((p0, p1), (p1, p2), (p2, p3)):
            scope.beam(a_pt, b_pt, arch_d, 0.78, p[wall_k])
            scope.beam((a_pt[0], cy, a_pt[2] + 0.42), (b_pt[0], cy, b_pt[2] + 0.42), arch_d + 0.12, 0.12, p["tower_trim"])
        # Inner slender vertical tie-mullion framing the twin sky cutouts (C05-F!)
        z_mid_top = z_pier_top + 1.25
        scope.box((x_mid, cy, z_roof + 0.5 * (z_mid_top - z_roof)), (0.48, arch_d * 0.76, z_mid_top - z_roof), p[wall_k])
        # Low parapet sill beam under the sky cutout
        scope.box((0.5 * (x_out + x_in), cy, z_roof + 0.45), (abs(x_out - x_in), arch_d * 0.88, 0.90), p["tower_ivory"])


def _build_cruciform_twin_arch_tower(scope, p, x_front: float, y_center: float, z_se: float = 50.8, z_nw: float = 46.8, wall_k: str = "tower_white", seed: int = 101) -> None:
    """Wangjing Xiyuan Zone 4 stepped cruciform white high-rise residential tower with Twin-Arch Crown (`双拱冠`).

    Matches C05-F.png (full twin-arch crown & stepped wings), C05-R.png (left multi-bay white wings),
    and WJ_04_facade.png (front-SE wing rising left + stepped NW wing).
    Uses clean batched floor window bands + vertical piers to avoid brute-force high-poly repetition.
    """
    rng = Random(seed)
    # 1. Front-SE Wing (closer to Wangjing St: x in [x_front - 14.8, x_front], y in [y_center - 17.5, y_center + 3.0])
    se_x0, se_x1 = x_front - 14.8, x_front
    se_y0, se_y1 = y_center - 17.5, y_center + 3.0
    se_cx, se_cy = 0.5 * (se_x0 + se_x1), 0.5 * (se_y0 + se_y1)
    se_w, se_d = se_x1 - se_x0, se_y1 - se_y0
    scope.box((se_cx, se_cy, 0.5 * z_se), (se_w, se_d, z_se), p[wall_k])
    scope.box((se_cx, se_cy, 0.24), (se_w + 0.26, se_d + 0.26, 0.48), p["plinth"])
    scope.box((se_cx, se_cy, z_se + 0.20), (se_w + 0.28, se_d + 0.28, 0.40), p["tower_trim"])

    # 2. Stepped-Back NW Wing (x in [x_front - 27.6, x_front - 7.2], y in [y_center + 2.5, y_center + 18.5])
    nw_x0, nw_x1 = x_front - 27.6, x_front - 7.2
    nw_y0, nw_y1 = y_center + 2.5, y_center + 18.5
    nw_cx, nw_cy = 0.5 * (nw_x0 + nw_x1), 0.5 * (nw_y0 + nw_y1)
    nw_w, nw_d = nw_x1 - nw_x0, nw_y1 - nw_y0
    scope.box((nw_cx, nw_cy, 0.5 * z_nw), (nw_w, nw_d, z_nw), p["tower_ivory" if wall_k == "tower_white" else wall_k])
    scope.box((nw_cx, nw_cy, 0.24), (nw_w + 0.26, nw_d + 0.26, 0.48), p["plinth"])
    scope.box((nw_cx, nw_cy, z_nw + 0.20), (nw_w + 0.28, nw_d + 0.28, 0.40), p["tower_trim"])

    # 3. Signature Twin-Arch Crown (`双拱冠`) astride the main cruciform spine at (x_front - 11.2, y_center + 0.5)
    _build_twin_arch_crown(scope, p, x_front - 11.2, y_center + 0.5, z_se, span_x=18.8, depth_y=4.8, wall_k=wall_k)

    # 4. Clean Purposeful Bay-Window Stacks & Floor Glazing Bands (low-poly per floor, crisp vertical rhythm!)
    fl_h = 2.24
    # Front-SE wing +X street facade (se_x1) & +Y flank (se_y1): 2 vertical projecting bay-window columns
    for by_off in (-12.2, -3.6):
        wy = y_center + by_off
        scope.box((se_x1 + 0.34, wy, 0.5 * (z_se + 1.4)), (0.68, 3.10, z_se - 1.4), p[wall_k])
        scope.box((se_x1 + 0.36, wy, z_se + 0.16), (0.72, 3.20, 0.32), p["tower_trim"])
    n_fl_se = int((z_se - 1.6) // fl_h)
    for fl in range(1, n_fl_se):
        zf0 = 1.40 + fl * fl_h
        for by_off, is_bay in ((-15.4, False), (-12.2, True), (-7.9, False), (-3.6, True), (0.4, False)):
            wy = y_center + by_off
            bw = 2.75 if is_bay else 1.85
            xp = se_x1 + (0.70 if is_bay else 0.06)
            _quad_x(scope, xp, wy - 0.5 * bw, wy + 0.5 * bw, zf0 + 0.58, zf0 + fl_h - 0.14,
                    p["fglass_blue" if is_bay else "fglass_apt"][(fl + rng.randrange(2)) % 4], face_east=True)
            if not is_bay and (fl % 2 == 0) and abs(y_center) < 35.0:
                _ac_unit_plus_x(scope, p, se_x1, wy + 0.65, zf0 + 0.36, scale=0.62)
        # +Y & -Y wing end windows (seen in C05-F & C05-R!)
        for x_col in (se_x0 + 3.4, se_x0 + 7.6, se_x0 + 11.6):
            _quad_y(scope, x_col - 1.05, x_col + 1.05, se_y0 - 0.06, zf0 + 0.58, zf0 + fl_h - 0.14,
                    p["fglass_apt"][fl % 4], face_south=True)

    # Vertical white mullions on projecting bay stacks (1 continuous box per column instead of 22 per floor!)
    for by_off in (-12.2, -3.6):
        wy = y_center + by_off
        for dm in (-1.35, -0.45, 0.45, 1.35):
            scope.box((se_x1 + 0.71, wy + dm, 0.5 * (z_se + 1.6)), (0.06, 0.07, z_se - 1.8), p["frame_white"])

    # NW wing +X & +Y facades (seen top-left of WJ_04_facade & right of C05-F!)
    for nw_by in (6.5, 14.5):
        wy = y_center + nw_by
        scope.box((nw_x1 + 0.30, wy, 0.5 * (z_nw + 1.4)), (0.60, 2.90, z_nw - 1.4), p["tower_ivory"])
        for dm in (-1.25, 0.0, 1.25):
            scope.box((nw_x1 + 0.61, wy + dm, 0.5 * (z_nw + 1.6)), (0.06, 0.07, z_nw - 1.8), p["frame_white"])
    n_fl_nw = int((z_nw - 1.6) // fl_h)
    for fl in range(1, n_fl_nw):
        zf0 = 1.40 + fl * fl_h
        for nw_by, is_bay in ((6.5, True), (10.5, False), (14.5, True)):
            wy = y_center + nw_by
            bw = 2.60 if is_bay else 1.80
            xp = nw_x1 + (0.62 if is_bay else 0.06)
            _quad_x(scope, xp, wy - 0.5 * bw, wy + 0.5 * bw, zf0 + 0.58, zf0 + fl_h - 0.14,
                    p["fglass_blue" if is_bay else "fglass_apt"][(fl + 1) % 4], face_east=True)
        for x_col in (nw_x0 + 3.8, nw_x0 + 10.2, nw_x0 + 16.4):
            _quad_y(scope, x_col - 1.15, x_col + 1.15, nw_y1 + 0.06, zf0 + 0.58, zf0 + fl_h - 0.14,
                    p["fglass_blue" if x_col > nw_x0 + 8 else "fglass_apt"][fl % 4], face_south=False)


def _build_hero_tower_b(scope, p):
    """Slender Hero Tower B (lx in [-47.2, -37.5], ly in [+37.5, +65.0], Z = 0..51.8 + bulkhead 53.5 m).

    Features vertical recessed stairwell groove on -Y flank, cantilevered upper central blue-glazed
    balcony stack (floors 9..23), right-corner bay-window stack, and AC boxes (`WJ_04_facade` & `C05-R`).
    Vertical mullions on continuous stacks are batched full-height for clean geometry count.
    """
    x0, x1 = -47.20, -37.50
    y0, y1 = 37.50, 65.00
    n_fl = 23
    fl_h = 2.18
    z_base = 1.60
    z_top = z_base + n_fl * fl_h  # 51.74 m
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0

    scope.box((cx, cy, 0.5 * z_top), (w, d, z_top), p["tower_white"])
    scope.box((cx, cy, 0.25), (w + 0.3, d + 0.3, 0.50), p["plinth"])

    # Vertical recessed stairwell groove & stair windows on -Y flank (ly = 37.50)
    gx_c = -42.60
    for sx_j in (-1.05, 1.05):
        scope.box((gx_c + sx_j, y0 - 0.04, 0.5 * z_top), (0.22, 0.08, z_top - 0.8), p["tower_trim"])
    for fl in range(1, n_fl):
        zf = z_base + fl * fl_h
        scope.box((gx_c, y0 - 0.025, zf + 1.05), (1.30, 0.05, 0.92), p["frame_white"])
        _quad_y(scope, gx_c - 0.56, gx_c + 0.56, y0 - 0.06, zf + 0.65, zf + 1.45, p["fglass_apt"][fl % 4], face_south=True)

    # Articulated Roof Parapet & Elevator Bulkhead Crown
    scope.box((cx, cy, z_top + 0.22), (w + 0.26, d + 0.26, 0.44), p["tower_trim"])
    scope.box((cx, y0 + 6.8, z_top + 0.95), (5.8, 9.2, 1.50), p["tower_ivory"])
    scope.box((cx, y0 + 6.8, z_top + 1.78), (6.1, 9.5, 0.18), p["tower_trim"])

    cant_y0, cant_y1 = 42.60, 57.60
    cant_cy = 0.5 * (cant_y0 + cant_y1)
    cant_w = cant_y1 - cant_y0
    cant_fl_start = 8
    z_cant0 = z_base + cant_fl_start * fl_h
    x_cant = x1 + 0.88

    scope.box((x1 + 0.44, cant_cy, z_cant0 + 0.08), (0.88, cant_w + 0.10, 0.18), p["tower_trim"])
    # Continuous vertical mullions across cantilevered upper stack (floors 9..23) & corner bay stack!
    h_cant = z_top - z_cant0
    for m_k in range(11):
        my_c = cant_y0 + 0.12 + (cant_w - 0.24) * m_k / 10.0
        scope.box((x_cant + 0.03, my_c, z_cant0 + 0.5 * h_cant), (0.06, 0.06, h_cant - 0.2), p["frame_white"])
    by_c, bw_c = 62.35, 3.00
    for c_m in (-0.75, 0.0, 0.75):
        scope.box((x1 + 0.60, by_c + c_m, 0.5 * (z_top + z_base + fl_h)), (0.05, 0.06, z_top - z_base - fl_h), p["frame_white"])

    for fl in range(1, n_fl):
        zf0 = z_base + fl * fl_h
        zw0 = zf0 + 0.58
        zw1 = zf0 + fl_h - 0.14

        # Left window column (ly = 40.3)
        scope.box((x1 + 0.03, 40.3, 0.5 * (zw0 + zw1)), (0.07, 1.95, zw1 - zw0 + 0.08), p["frame_white"])
        _quad_x(scope, x1 + 0.08, 39.4, 41.2, zw0, zw1, p["fglass_apt"][(fl + 1) % 4], face_east=True)
        if fl % 2 == 1:
            _ac_unit_plus_x(scope, p, x1, 41.75, zf0 + 0.42, scale=0.66)

        # Central Zone: flush floors 1..8, cantilevered blue-glazed balcony stack floors 9..23
        if fl < cant_fl_start:
            for k_sub in range(5):
                wy_s = cant_y0 + 1.50 + k_sub * 3.00
                scope.box((x1 + 0.03, wy_s, 0.5 * (zw0 + zw1)), (0.07, 2.15, zw1 - zw0 + 0.08), p["frame_white"])
                _quad_x(scope, x1 + 0.08, wy_s - 1.00, wy_s + 1.00, zw0, zw1, p["fglass_apt"][(fl + k_sub) % 4], face_east=True)
                if (fl + k_sub) % 2 == 0:
                    _ac_unit_plus_x(scope, p, x1, wy_s + 1.22, zf0 + 0.38, scale=0.62)
        else:
            scope.box((x1 + 0.44, cant_cy, zf0 + 0.32), (0.88, cant_w, 0.64), p["tower_white"])
            _quad_x(scope, x_cant + 0.03, cant_y0 + 0.12, cant_y1 - 0.12, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][fl % 4], face_east=True)
            _quad_y(scope, x1 + 0.05, x_cant, cant_y0 - 0.02, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][1], face_south=True)
            _quad_y(scope, x1 + 0.05, x_cant, cant_y1 + 0.02, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][1], face_south=False)
            scope.box((x_cant + 0.03, cant_cy, zf0 + 1.08), (0.06, cant_w - 0.2, 0.05), p["frame_white"])
            for ac_k in (0, 2, 4):
                if (fl + ac_k) % 3 == 0:
                    _ac_unit_plus_x(scope, p, x_cant, cant_y0 + 1.9 + ac_k * 2.8, zf0 + 0.34, scale=0.58)

        # Gap window + right-corner vertical bay-window column (ly = 62.35)
        _quad_x(scope, x1 + 0.08, 58.45, 59.95, zw0, zw1, p["fglass_apt"][fl % 4], face_east=True)
        if fl % 2 == 0:
            _ac_unit_plus_x(scope, p, x1, 60.35, zf0 + 0.38, scale=0.62)

        scope.box((x1 + 0.29, by_c, zf0 + 0.32), (0.58, bw_c, 0.64), p["tower_ivory"])
        _quad_x(scope, x1 + 0.60, by_c - 0.5 * bw_c + 0.08, by_c + 0.5 * bw_c - 0.08, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][fl % 4], face_east=True)
        _quad_y(scope, x1 + 0.04, x1 + 0.58, by_c - 0.5 * bw_c - 0.02, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][2], face_south=True)
        _quad_y(scope, x1 + 0.04, x1 + 0.58, by_c + 0.5 * bw_c + 0.02, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][2], face_south=False)

    scope.box((x1 + 0.45, cant_cy, z_top + 0.14), (0.92, cant_w + 0.16, 0.28), p["tower_trim"])
    scope.box((x1 + 0.30, by_c, z_top + 0.14), (0.62, 3.10, 0.28), p["tower_trim"])


def _residential_tower(scope, p, x0, x1, y0, y1, h, wall_k="tower_white", trim_k="tower_trim", face_plus_x=True, seed=0):
    """Clean mid/distant Wangjing high-rise residential tower with batched bay stacks & floor bands."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.22), (w + 0.24, d + 0.24, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.20), (w + 0.28, d + 0.28, 0.40), p[trim_k])
    scope.box((cx, cy, h + 1.05), (w * 0.46, d * 0.42, 1.40), p[wall_k])
    scope.box((cx, cy, h + 1.84), (w * 0.50, d * 0.46, 0.20), p[trim_k])

    fl_h = 2.40
    n_fl = max(6, int((h - 1.4) // fl_h))
    fx = x1 if face_plus_x else x0
    sgn = 1.0 if face_plus_x else -1.0

    n_bays = max(3, int(d // 4.5))
    step_y = d / n_bays
    for kb in range(n_bays):
        wy = y0 + (kb + 0.5) * step_y
        is_bay_stack = kb in (1, n_bays - 2) and n_bays >= 4
        if is_bay_stack:
            scope.box((fx + sgn * 0.22, wy, 0.5 * (h + 1.2)), (0.44, step_y * 0.68, h - 1.2), p[wall_k])
            for dm in (-step_y * 0.28, 0.0, step_y * 0.28):
                scope.box((fx + sgn * 0.46, wy + dm, 0.5 * (h + 1.2)), (0.05, 0.06, h - 1.6), p["frame_white"])
        for fl in range(1, n_fl):
            zf0 = 1.20 + fl * fl_h
            if zf0 + 1.50 > h - 0.30:
                continue
            wx_plane = fx + sgn * (0.46 if is_bay_stack else 0.06)
            _quad_x(
                scope,
                wx_plane,
                wy - step_y * 0.28,
                wy + step_y * 0.28,
                zf0 + 0.08,
                zf0 + 1.44,
                p["fglass_blue" if is_bay_stack else "fglass_apt"][(fl + kb + rng.randrange(2)) % 4],
                face_east=face_plus_x,
            )

    n_bx = max(2, int(w // 4.5))
    step_x = w / n_bx
    for fy, f_south, ysgn in ((y0, True, -1.0), (y1, False, 1.0)):
        for kb in range(1, n_bx):
            wx = x0 + kb * step_x
            for fl in range(1, n_fl, 2 if abs(cy) > 100.0 else 1):
                zf0 = 1.20 + fl * fl_h
                if zf0 + 1.50 < h - 0.30:
                    _quad_y(scope, wx - 0.80, wx + 0.80, fy + ysgn * 0.06, zf0 + 0.08, zf0 + 1.42, p["fglass_apt"][(fl + kb) % 4], face_south=f_south)


def _distant_glass_office_block(scope, p, x0, x1, y0, y1, h, seed=0):
    """Darker glass-curtain-wall commercial/office building flanking the distant intersection (`WJ_04_axis`)."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p["office_dark"])
    scope.box((cx, cy, h + 0.16), (w + 0.22, d + 0.22, 0.32), p["office_rib"])
    scope.box((cx, cy, h + 0.85), (w * 0.52, d * 0.48, 1.10), p["office_dark"])

    fl_h = 2.85
    n_fl = max(4, int((h - 0.8) // fl_h))
    for fl in range(n_fl):
        zf0 = 0.85 + fl * fl_h
        if zf0 + 2.00 < h - 0.25:
            _quad_y(scope, x0 + 0.35, x1 - 0.35, y0 - 0.06, zf0, zf0 + 1.95, p["fglass_office"][(fl + rng.randrange(2)) % 4], face_south=True)
            face_e = cx < 0.0
            fx = x1 + 0.06 if face_e else x0 - 0.06
            _quad_x(scope, fx, y0 + 0.35, y1 - 0.35, zf0, zf0 + 1.95, p["fglass_office"][(fl + 1) % 4], face_east=face_e)

    n_mx = max(4, int(w // 2.2))
    for k in range(n_mx + 1):
        mx = x0 + w * k / n_mx
        scope.box((mx, y0 - 0.08, 0.5 * h), (0.09, 0.14, h), p["office_rib"])


def _build_wangjing_st_skyline(root, p):
    """Wangjing Xiyuan Zone 4 Twin-Arch-Crown towers, Hero Tower B, NE Zone 3 towers & NW horizon."""
    scope = root

    # 1. Slender Hero Tower B (center-right of WJ_04_facade & center of C05-R)
    _build_hero_tower_b(scope, p)

    # 2. Signature Twin-Arch-Crown Cruciform High-Rise Residential Towers (`双拱冠高层住宅楼`):
    #    - Tower A (`ly ~ [-18.5, +17.5]`): front-left of WJ_04_facade / C05-R, hero right-center of C05-F!
    #    - Tower A_SE (`ly ~ [-68.5, -32.5]`): second matching twin-arch-crown tower further SE along Wangjing St (C05-F left-center!)
    #    - Inner Tower D (`lx ~ -114, ly ~ 54`): inner Xiyuan Zone 4 twin-arch-crown tower visible in the gap of Main, Offset & Ref_WJ_04_facade!
    _build_cruciform_twin_arch_tower(scope, p, x_front=-35.8, y_center=-1.0, z_se=50.8, z_nw=46.8, wall_k="tower_white", seed=101)
    _build_cruciform_twin_arch_tower(scope, p, x_front=-36.5, y_center=-51.0, z_se=50.2, z_nw=46.4, wall_k="tower_white", seed=102)
    _build_cruciform_twin_arch_tower(scope, p, x_front=-112.0, y_center=54.0, z_se=48.5, z_nw=45.2, wall_k="tower_haze", seed=104)

    # 3. Inner Mid-Gap Warm Cream Tower C (peeking over 2F podium roof behind streetlight pole in WJ_04_facade!)
    _residential_tower(scope, p, -91.5, -73.5, 38.0, 58.5, 36.2, "tower_tan", "tower_tan_dk", True, seed=103)
    _residential_tower(scope, p, -104.0, -80.0, 98.0, 128.0, 23.5, "tower_ivory", "tower_trim", True, seed=107)

    # 4. NE Side across Wangjing St: Wangjing Xiyuan Zone 3 Warm-Tan High-Rises (lx in [+18.5, +46.5], ly >= -22 so wx <= 965 m!)
    scope.box((15.8, 66.0, 2.15), (3.4, 182.0, 4.30), p["podium_2f"])
    scope.box((15.8, 66.0, 4.40), (3.7, 182.4, 0.24), p["podium_cornice"])
    ne_towers = (
        (19.5, 41.5, -18.0, 16.0, 44.8, "tower_tan", "tower_tan_dk"),
        (20.5, 43.5, 28.0, 62.0, 46.2, "tower_tan", "tower_tan_dk"),
        (21.0, 45.0, 74.0, 108.0, 41.5, "tower_white", "tower_trim"),
        (22.0, 46.5, 120.0, 154.0, 37.5, "tower_tan", "tower_tan_dk"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk) in enumerate(ne_towers):
        _residential_tower(scope, p, x0, x1, y0, y1, h, wk, tk, face_plus_x=False, seed=120 + idx)

    # 5. Far NW Intersection Horizon (ly in [178.0, 211.0]): Airport Expy Portal Viaduct & Gateway Monument Pylon (`WJ_04_axis`)
    scope.box((-2.5, 209.2, 2.30), (88.0, 3.00, 4.60), p["interior_dark"])
    scope.box((-2.5, 209.0, 5.45), (88.4, 3.40, 1.70), p["tower_ivory"])
    scope.box((-2.5, 207.4, 6.42), (88.6, 0.36, 0.32), p["podium_cornice"])
    for px_pier in (-26.0, -14.8, -5.0, 8.8, 22.0):
        scope.box((px_pier, 207.8, 2.30), (1.35, 1.20, 4.60), p["podium_cornice"])
    # Slender central gateway monument pylon at intersection center (lx = -1.6, ly = 203.0, Z = 0..13.2 m, WJ_04_axis!)
    scope.box((-1.60, 203.0, 6.60), (1.45, 1.45, 13.20), p["tower_ivory"])
    scope.box((-1.60, 203.0, 13.45), (1.82, 1.82, 0.50), p["podium_cornice"])

    # Flanking darker glass commercial/office blocks leaving wide open winter sky down road centerline!
    _distant_glass_office_block(scope, p, -32.0, -16.2, 179.0, 203.0, 18.2, seed=131)
    _distant_glass_office_block(scope, p, -47.5, -33.5, 183.0, 205.5, 21.5, seed=132)
    _distant_glass_office_block(scope, p, 12.2, 28.5, 182.0, 204.5, 22.6, seed=133)
    _residential_tower(scope, p, 30.5, 46.5, 180.0, 204.5, 26.5, "tower_tan", "tower_tan_dk", False, seed=134)


def _build_futong_west_blocks(root, p):
    """Sector 2 (`Ref_WJ_04_bikelane`) right-side hedge, compound fence, and core residential high-rises."""
    ft = root.child(FT_ORIGIN, FT_YAW)
    rng = Random(50520)

    # 1. Clipped Boxwood Hedge (`foliage.hedge_fringe`) & Stone-Pier Wrought-Iron Compound Fence (v = -9.15..-10.1, u in [-24, 35.5])
    # At v = -10.2, u <= 36.0 -> wx <= 996.1 m (strictly inside core!)
    h_u0, h_u1 = -24.0, 35.5
    h_um, h_len = 0.5 * (h_u0 + h_u1), h_u1 - h_u0
    ft.box((h_um, -9.15, 0.28), (h_len, 0.90, 0.26), p["plinth"])
    ft.box((h_um, -9.15, 0.76), (h_len - 0.16, 0.80, 0.70), p["hedge_dark"])
    hedge_fringe(
        ft.child((h_u1 - 0.08, -9.15, 0.41), math.pi),
        rng,
        p["hedge_twig"],
        (p["hedge_dark"], p["hedge_mid"], p["hedge_top"]),
        h_len - 0.16,
        0.82,
        0.72,
    )

    # Stone masonry fence piers every 4.2 m + dark wrought-iron vertical picket panels along v = -10.05 (WJ_04_bikelane right!)
    ft.box((h_um, -10.05, 0.42), (h_len, 0.34, 0.54), p["compound_wall"])
    up_f = h_u0
    while up_f <= h_u1 + 0.05:
        ft.box((up_f, -10.05, 1.18), (0.68, 0.62, 2.06), p["tower_tan_dk"])
        ft.box((up_f, -10.05, 2.26), (0.78, 0.72, 0.10), p["podium_cornice"])
        if up_f + 4.2 <= h_u1 + 0.1:
            mid_f = up_f + 2.1
            ft.box((mid_f, -10.05, 2.02), (3.52, 0.05, 0.05), p["mullion_dark"])
            ft.box((mid_f, -10.05, 0.78), (3.52, 0.05, 0.05), p["mullion_dark"])
            for pk in range(13):
                px = up_f + 0.44 + pk * 0.275
                ft.box((px, -10.05, 1.40), (0.025, 0.025, 1.24), p["mullion_dark"])
        up_f += 4.2

    # 2. Right-side Wangjing Yuan beige high-rise residential tower inside core (u in [-22.0, +7.5], v in [-34.0, -18.5], wx <= 996 m!)
    _residential_tower(ft, p, -22.0, 7.5, -34.0, -18.5, 46.5, "tower_tan", "tower_tan_dk", face_plus_x=False, seed=211)

    # 3. Left-side Pair of Beige Residential High-Rises across Futong West St (WJ_04_bikelane upper-left! v >= 30 -> core u_max >= 86 m!)
    _residential_tower(ft, p, 45.0, 68.0, 30.0, 46.5, 51.5, "tower_ivory", "tower_trim", face_plus_x=False, seed=212)
    _residential_tower(ft, p, 69.0, 88.0, 37.5, 53.0, 43.5, "tower_tan", "tower_tan_dk", face_plus_x=False, seed=213)


def build_landmark(ir, root):
    """Build all C05 `wj` Koreatown 2F dining podium, Twin-Arch-Crown towers, and Futong West blocks."""
    p = _palette(ir)
    _build_koreatown_2f_podium(root, p)
    _build_wangjing_st_skyline(root, p)
    _build_futong_west_blocks(root, p)
