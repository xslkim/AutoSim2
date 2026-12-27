"""Wangjing St — Wangjing Xiyuan Zone 4 2F Koreatown Dining/Retail Podium & 24F Residential Towers (C05 wj) Wave-2 GTA Landmarks.

Authored in the rotated local metric frame:
  origin = (908.5, 9661.8, 0.0), rotation_deg = 50.57
  +Y = 309.43 deg NW down Wangjing St toward Hongchang Rd intersection
  -X = SW left side (2F Koreatown commercial podium & Wangjing Xiyuan Zone 4 high-rise towers)
  +X = NE right side (Wangjing Xiyuan Zone 3 high-rise towers across the bus/bike lanes).

SAFE LOCAL & WORLD BOUNDS (bounds_xy_m = [0, 9000, 1000, 10000]):
  Every vertex is kept strictly inside lx in [-134.0, +60.0], ly in [-41.0, +204.5]
  (inside @lead's declared [-136.0, +62.0] x [-42.0, +206.0] safe box).

Wave-2 GTA / zgc / R72 1080p64 Architectural Upgrades:
1. 2F Koreatown Commercial Podium (lx in [-33.5, -20.5], ly in [-28.5, +65.5], Z = 0..8.85 m):
   - 2F exterior clad in true 3D pale cool-grey ceramic tile bands & scored ashlar panels, moulded
     drip cornices, deeply recessed hollow white-framed casement/transom windows (6-tone IGU glass +
     lit 2F dining interiors & blinds), bracketed 3D louvered split-AC condensers with copper refrigerant
     conduits, terminating at ly in [58.5, 65.5] in the signature 2F sloped-roof dark-steel & glass
     conservatory/sunroom corner (二层斜顶玻璃阳光房收头, WJ_04_facade & WJ_detail_03).
   - 1F brightly lit multi-brand Koreatown storefronts (ZERO dark dead glass!):
     * Burgundy-red bilingual restaurant fascia ('二层入口 · 炭火烤肉 4F.内') + glowing pink/blue neon signs;
     * Crisp 7-ELEVEn style white fascia with glowing orange-green-red horizontal stripes over clear
       white-framed glass revealing a 4.8 m deep brightly lit (emit=2.45) convenience store with stocked
       gondola shelves, illuminated drink coolers & checkout counter (WJ_detail_03);
     * Dark charcoal/black aluminum Korean BBQ & restaurant signboards with glowing red/green/white/gold
       extruded 3D channel letters (local_yaw=+pi/2, strictly non-mirrored!), pier yellow menu lightboxes,
       and 4.8 m deep warm-lit (emit=2.15) Korean BBQ dining rooms with hanging copper exhaust hoods
       over wooden grill tables, upholstered booths & backlit menu walls!
2. True 4-Sided 3D Fenestration on ALL High-Rise Residential Towers + Open NW Boulevard Horizon:
   - Eliminates Wave-1's flat window stickers on foreground-left Zone 4 towers & NE Zone 3 towers:
     every visible residential tower features 4-sided 3D hollow white PVC sash frames, cross muntins,
     3-faceted projecting bay-window stacks, 6-tone glass/curtains, and hundreds of 3D louvered AC units.
   - Sharpens Hero Center 24F Tower B's exact WJ_04_facade asymmetry: left smooth off-white shear-wall
     wing + -Y stairwell groove; center wide bay split at 13F/14F (flush 3F–13F recessed windows + AC
     cages vs +0.70 m cantilevered 14F–24F 6-tone sky-blue enclosed glass sun-balconies); and right
     corner full-height 3-faceted trapezoidal bay-window spine!
   - Replaces Wave-1's flat dark end-of-road block at ly=207 with the open Hongchang Rd architectural
     overpass/gateway arcade, central Wangjing monument obelisk & flanking 4-sided distant towers (WJ_04_axis).
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.75, metal=0.0, emit=0.0):
        return ir.mat(
            f"WJ_GTA_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # High-Rise Residential Towers (Wangjing Xiyuan Zone 4 & Zone 3)
        "tower_white": make("tower_white", "#e7e5dd", rough=0.71),
        "tower_ivory": make("tower_ivory", "#dbd8ce", rough=0.74),
        "tower_trim": make("tower_trim", "#bcb9af", rough=0.77),
        "tower_tan": make("tower_tan", "#e0d2bc", rough=0.73),
        "tower_tan_dk": make("tower_tan_dk", "#c4b49c", rough=0.77),
        "tower_ochre": make("tower_ochre", "#b8957a", rough=0.76),
        "tower_haze": make("tower_haze", "#ccd2d8", rough=0.75),
        "office_dark": make("office_dark", "#323d48", "metal", rough=0.40, metal=0.44),
        "office_rib": make("office_rib", "#aeb6be", "metal", rough=0.33, metal=0.66),
        # 2F Koreatown Podium 3D Weathered Cool-Grey Ceramic Tiles, Drip Stains & Dark Granite Piers
        "tile_2f_0": make("tile_2f_0", "#a6adb6", rough=0.68),
        "tile_2f_1": make("tile_2f_1", "#989fa8", rough=0.71),
        "tile_2f_2": make("tile_2f_2", "#b0b7bf", rough=0.66),
        "tile_seam": make("tile_seam", "#636970", rough=0.82),
        "podium_cornice": make("podium_cornice", "#8c939c", rough=0.75),
        "soffit_shadow": make("soffit_shadow", "#84827a", rough=0.82),
        "open_casement": make("open_casement", "#1f262d", rough=0.55),
        "pier_granite": make("pier_granite", "#484c52", "stone", rough=0.68),
        "pier_granite_dk": make("pier_granite_dk", "#35383d", "stone", rough=0.72),
        "compound_wall": make("compound_wall", "#9c9a93", rough=0.80),
        "plinth": make("plinth", "#585a5e", "stone", rough=0.82),
        "roof_felt": make("roof_felt", "#45484c", rough=0.85),
        # Window Frames, Sunroom Steel & 3D Louvered AC Condensers
        "frame_white": make("frame_white", "#f2f1eb", rough=0.44),
        "mullion_dark": make("mullion_dark", "#252a30", "metal", rough=0.38, metal=0.56),
        "mullion_alu": make("mullion_alu", "#a4abb2", "metal", rough=0.34, metal=0.64),
        "ac_white": make("ac_white", "#cecdc6", "metal", rough=0.54, metal=0.18),
        "ac_cage": make("ac_cage", "#4c5055", "metal", rough=0.54, metal=0.44),
        "ac_grille": make("ac_grille", "#1b1f24", "metal", rough=0.48, metal=0.46),
        # Multi-Brand Koreatown Signboards & Glowing 3D Channel Letters
        "sign_crimson": make("sign_crimson", "#881f23", rough=0.52),
        "sign_charcoal": make("sign_charcoal", "#1c2026", "metal", rough=0.40, metal=0.38),
        "sign_green": make("sign_green", "#145c3a", rough=0.52),
        "sign_wood": make("sign_wood", "#69432b", rough=0.64),
        "cvs_orange": make("cvs_orange", "#eb6a1a", rough=0.36, emit=0.78),
        "cvs_green": make("cvs_green", "#0e8245", rough=0.36, emit=0.72),
        "cvs_red": make("cvs_red", "#d92528", rough=0.36, emit=0.78),
        "glow_red": make("glow_red", "#f23b3f", rough=0.32, emit=1.22),
        "glow_green": make("glow_green", "#26be6c", rough=0.32, emit=1.15),
        "glow_gold": make("glow_gold", "#fad064", rough=0.32, emit=1.12),
        "glow_white": make("glow_white", "#fff7e8", rough=0.30, emit=1.32),
        "glow_yellow": make("glow_yellow", "#f5cd38", rough=0.34, emit=1.05),
        "neon_pink": make("neon_pink", "#ff587a", rough=0.24, emit=1.68),
        "neon_blue": make("neon_blue", "#52a2ff", rough=0.24, emit=1.68),
        "dim_2f_warm": make("dim_2f_warm", "#e8d2ad", rough=0.52, emit=0.52),
        "room_2f_day": make("room_2f_day", "#353b42", rough=0.78),
        # Brightly Lit 1F Convenience Store & Warm Korean BBQ Dining Interiors
        "cvs_floor": make("cvs_floor", "#d6d4ce", rough=0.44, emit=0.14),
        "cvs_wall": make("cvs_wall", "#eceae4", rough=0.64, emit=0.48),
        "cvs_led": make("cvs_led", "#f2f7ff", rough=0.20, emit=2.50),
        "cvs_cooler": make("cvs_cooler", "#cfe8ff", rough=0.28, emit=1.65),
        "bbq_floor": make("bbq_floor", "#6e5540", rough=0.54, emit=0.08),
        "bbq_wall": make("bbq_wall", "#c79e76", rough=0.70, emit=0.38),
        "bbq_booth": make("bbq_booth", "#5c2b24", rough=0.76),
        "bbq_copper": make("bbq_copper", "#c87d4b", "metal", rough=0.32, metal=0.74),
        "bbq_spot": make("bbq_spot", "#ffe4b2", rough=0.22, emit=2.25),
        "bbq_menu": make("bbq_menu", "#ffe9c4", rough=0.34, emit=1.35),
        "interior_dark": make("interior_dark", "#181c22", rough=0.84),
        "linen_blind": make("linen_blind", "#dcd5c6", rough=0.76, emit=0.07),
    }

    # 6-tone high-clarity transmissive 1F shopfront glass
    p["igu_shop"] = [
        make(f"igu_shop_{i}", col, "glass", rough=rgh, metal=0.04)
        for i, (col, rgh) in enumerate((
            ("#8ea8b2", 0.055),
            ("#849ea9", 0.066),
            ("#97b0ba", 0.060),
            ("#7c96a1", 0.074),
            ("#8aa4ae", 0.068),
            ("#92acb6", 0.078),
        ))
    ]
    # 6-tone 15:37 daytime sky-reflecting cool blue-slate 2F glass (WJ_04_facade & WJ_detail_03!)
    p["fglass_2f_day"] = [
        make(f"fglass_2f_day_{i}", col, "facade_glass", rough=0.09 + 0.015 * i, metal=0.35)
        for i, col in enumerate((
            "#455866", "#516675", "#3e505d", "#5c7180", "#495d6b", "#556a79"
        ))
    ]
    # 6-tone 2F & sunroom transmissive IGU glass
    p["igu_2f"] = [
        make(f"igu_2f_{i}", col, "glass", rough=rgh, metal=0.09)
        for i, (col, rgh) in enumerate((
            ("#5c7482", 0.068),
            ("#516876", 0.080),
            ("#667e8c", 0.074),
            ("#4a606d", 0.090),
            ("#576f7d", 0.084),
            ("#617987", 0.095),
        ))
    ]
    # 6-tone sky-blue enclosed sun-balcony & bay-window facade_glass (WJ_04_facade upper 14F-24F!)
    p["fglass_blue"] = [
        make(f"fglass_blue_{i}", col, "facade_glass", rough=0.10 + 0.015 * i, metal=0.36)
        for i, col in enumerate((
            "#4f7089", "#5c7f99", "#44637a", "#6689a3", "#547690", "#60839d"
        ))
    ]
    # 6-tone residential apartment window facade_glass
    p["fglass_apt"] = [
        make(f"fglass_apt_{i}", col, "facade_glass", rough=0.12 + 0.016 * i, metal=0.32)
        for i, col in enumerate((
            "#3b4752", "#485662", "#323d46", "#51606d", "#404d58", "#4c5b67"
        ))
    ]
    # 6-tone commercial curtain-wall office facade_glass
    p["fglass_office"] = [
        make(f"fglass_off_{i}", col, "facade_glass", rough=0.09 + 0.015 * i, metal=0.42)
        for i, col in enumerate((
            "#2d4052", "#364b5f", "#253646", "#3f566b", "#314558", "#3a5064"
        ))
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


def _ac_unit_3d_x(scope, p, x_wall, y_c, z_c, face_east=True, scale=1.0, with_pipe=False):
    """Detailed 3D louvered split-system AC condenser on L-brackets along an X-normal wall."""
    sgn = 1.0 if face_east else -1.0
    d_ac = 0.30 * scale
    w_ac = 0.78 * scale
    h_ac = 0.52 * scale
    xc = x_wall + sgn * (0.5 * d_ac + 0.03)
    scope.box((xc, y_c, z_c), (d_ac, w_ac, h_ac), p["ac_white"])
    # Circular fan shroud + 3 louver slats (leaner & crisper than 12-seg cylinder spam on high floors)
    xf = x_wall + sgn * (d_ac + 0.036)
    scope.box((xf, y_c - 0.12 * scale, z_c), (0.014, 0.34 * scale, 0.34 * scale), p["ac_grille"])
    scope.box((xf, y_c + 0.22 * scale, z_c), (0.012, 0.16 * scale, 0.36 * scale), p["ac_cage"])
    for dy_b in (-0.28 * scale, 0.28 * scale):
        scope.box((x_wall + sgn * (0.5 * d_ac + 0.015), y_c + dy_b, z_c - 0.5 * h_ac - 0.025),
                  (d_ac + 0.03, 0.032, 0.032), p["mullion_dark"])
    if with_pipe:
        # Insulated refrigerant conduit pipe & drain hose curving into wall
        scope.beam((xc, y_c + 0.40 * scale, z_c + 0.08 * scale),
                   (x_wall + sgn * 0.02, y_c + 0.54 * scale, z_c + 0.38 * scale),
                   0.035, 0.035, p["frame_white"])


def _ac_unit_3d_y(scope, p, x_c, y_wall, z_c, face_south=True, scale=1.0):
    """Detailed 3D louvered split-system AC condenser on L-brackets along a Y-normal wall."""
    sgn = -1.0 if face_south else 1.0
    d_ac = 0.30 * scale
    w_ac = 0.76 * scale
    h_ac = 0.50 * scale
    yc = y_wall + sgn * (0.5 * d_ac + 0.03)
    scope.box((x_c, yc, z_c), (w_ac, d_ac, h_ac), p["ac_white"])
    yf = y_wall + sgn * (d_ac + 0.036)
    scope.box((x_c - 0.12 * scale, yf, z_c), (0.34 * scale, 0.014, 0.34 * scale), p["ac_grille"])
    for dx_b in (-0.27 * scale, 0.27 * scale):
        scope.box((x_c + dx_b, y_wall + sgn * (0.5 * d_ac + 0.015), z_c - 0.5 * h_ac - 0.025),
                  (0.032, d_ac + 0.03, 0.032), p["mullion_dark"])


def _3facet_bay_window_x(scope, p, x_wall, y_c, bw, z0, z_sp1, z1, sp_mat, gl_mat, face_east=True):
    """Authentic Wangjing 3-faceted trapezoidal projecting bay window (45-deg angled cheeks + flat front!)."""
    sgn = 1.0 if face_east else -1.0
    proj = 0.48
    ya, yb = y_c - 0.5 * bw, y_c + 0.5 * bw
    y_in_a, y_in_b = ya + 0.36, yb - 0.36
    xf = x_wall + sgn * proj

    # Trapezoidal lower solid spandrel prism + top roof/sill cap
    poly_bay = [(x_wall, ya), (xf, y_in_a), (xf, y_in_b), (x_wall, yb)] if face_east else [
        (x_wall, yb), (xf, y_in_b), (xf, y_in_a), (x_wall, ya)
    ]
    scope.prism(poly_bay, z0, z_sp1, sp_mat)
    scope.prism(poly_bay, z1 - 0.05, z1 + 0.03, p["tower_trim"])

    # 3-faceted glass panes (left 45-deg cheek, flat front, right 45-deg cheek) + white PVC corner mullions
    z_g0, z_g1 = z_sp1 + 0.02, z1 - 0.05
    if face_east:
        scope.quad((x_wall, ya, z_g0), (xf, y_in_a, z_g0), (xf, y_in_a, z_g1), (x_wall, ya, z_g1), gl_mat)
        scope.quad((xf, y_in_a, z_g0), (xf, y_in_b, z_g0), (xf, y_in_b, z_g1), (xf, y_in_a, z_g1), gl_mat)
        scope.quad((xf, y_in_b, z_g0), (x_wall, yb, z_g0), (x_wall, yb, z_g1), (xf, y_in_b, z_g1), gl_mat)
    else:
        scope.quad((xf, y_in_a, z_g0), (x_wall, ya, z_g0), (x_wall, ya, z_g1), (xf, y_in_a, z_g1), gl_mat)
        scope.quad((xf, y_in_b, z_g0), (xf, y_in_a, z_g0), (xf, y_in_a, z_g1), (xf, y_in_b, z_g1), gl_mat)
        scope.quad((x_wall, yb, z_g0), (xf, y_in_b, z_g0), (xf, y_in_b, z_g1), (x_wall, yb, z_g1), gl_mat)

    for my_p in (y_in_a, 0.5 * (y_in_a + y_in_b), y_in_b):
        scope.box((xf + sgn * 0.015, my_p, 0.5 * (z_g0 + z_g1)), (0.045, 0.045, z_g1 - z_g0), p["frame_white"])
    scope.box((xf + sgn * 0.015, y_c, z_g0 + 0.68 * (z_g1 - z_g0)),
              (0.04, y_in_b - y_in_a, 0.036), p["frame_white"])


def _3facet_bay_window_y(scope, p, x_c, bw, y_wall, z0, z_sp1, z1, sp_mat, gl_mat, face_south=True):
    """Authentic Wangjing 3-faceted trapezoidal projecting bay window on a Y-normal flank!"""
    sgn = -1.0 if face_south else 1.0
    proj = 0.46
    xa, xb = x_c - 0.5 * bw, x_c + 0.5 * bw
    x_in_a, x_in_b = xa + 0.34, xb - 0.34
    yf = y_wall + sgn * proj

    poly_bay = [(xa, y_wall), (x_in_a, yf), (x_in_b, yf), (xb, y_wall)] if not face_south else [
        (xb, y_wall), (x_in_b, yf), (x_in_a, yf), (xa, y_wall)
    ]
    scope.prism(poly_bay, z0, z_sp1, sp_mat)
    scope.prism(poly_bay, z1 - 0.05, z1 + 0.03, p["tower_trim"])

    z_g0, z_g1 = z_sp1 + 0.02, z1 - 0.05
    if face_south:
        scope.quad((xa, y_wall, z_g0), (x_in_a, yf, z_g0), (x_in_a, yf, z_g1), (xa, y_wall, z_g1), gl_mat)
        scope.quad((x_in_a, yf, z_g0), (x_in_b, yf, z_g0), (x_in_b, yf, z_g1), (x_in_a, yf, z_g1), gl_mat)
        scope.quad((x_in_b, yf, z_g0), (xb, y_wall, z_g0), (xb, y_wall, z_g1), (x_in_b, yf, z_g1), gl_mat)
    else:
        scope.quad((x_in_a, yf, z_g0), (xa, y_wall, z_g0), (xa, y_wall, z_g1), (x_in_a, yf, z_g1), gl_mat)
        scope.quad((x_in_b, yf, z_g0), (x_in_a, yf, z_g0), (x_in_a, yf, z_g1), (x_in_b, yf, z_g1), gl_mat)
        scope.quad((xb, y_wall, z_g0), (x_in_b, yf, z_g0), (x_in_b, yf, z_g1), (xb, y_wall, z_g1), gl_mat)

    for mx_p in (x_in_a, 0.5 * (x_in_a + x_in_b), x_in_b):
        scope.box((mx_p, yf + sgn * 0.015, 0.5 * (z_g0 + z_g1)), (0.045, 0.045, z_g1 - z_g0), p["frame_white"])
    scope.box((x_c, yf + sgn * 0.015, z_g0 + 0.68 * (z_g1 - z_g0)),
              (x_in_b - x_in_a, 0.04, 0.036), p["frame_white"])


def _build_1f_shop_interior(scope, p, by0, by1, style, idx):
    """4.8 m deep brightly lit 3D Koreatown convenience-store or Korean BBQ dining room (ZERO dark shops!)."""
    bcy = 0.5 * (by0 + by1)
    bw_in = (by1 - by0) - 0.36
    # Interior depth: lx from -25.55 (back wall) to -20.85 (glass plane) -> 4.70 m deep!
    if style == "convenience":
        # Brightly lit 7-ELEVEn style 24H convenience store (emit=2.50 cool-white LED ceiling tubes & stocked shelves!)
        scope.box((-23.20, bcy, 0.16), (4.75, bw_in, 0.08), p["cvs_floor"])
        scope.box((-25.52, bcy, 2.15), (0.16, bw_in, 3.90), p["cvs_wall"])
        scope.box((-23.20, bcy, 4.02), (4.75, bw_in, 0.12), p["cvs_wall"])
        # 4 rows of bright cool-white linear LED ceiling light bars
        for lx_led in (-21.5, -22.6, -23.7, -24.8):
            scope.box((lx_led, bcy, 3.92), (0.24, bw_in - 0.5, 0.06), p["cvs_led"])
        # Rear illuminated glass beverage cooler wall
        scope.box((-25.25, bcy, 1.55), (0.38, bw_in - 0.8, 2.35), p["cvs_cooler"])
        # 2 stocked colorful convenience-store gondola shelf aisles + window counter
        prod_mats = (p["cvs_orange"], p["cvs_green"], p["cvs_red"], p["glow_yellow"])
        for gy_off in (-1.25, 0.65):
            scope.box((-23.15, bcy + gy_off, 1.05), (2.75, 0.52, 1.62), p["frame_white"])
            for sh_z in (0.55, 0.98, 1.42):
                scope.box((-23.15, bcy + gy_off, sh_z), (2.65, 0.58, 0.18),
                          prod_mats[(idx + int(sh_z * 10)) % 4])
        # Checkout counter near door
        scope.box((-21.75, by1 - 1.35, 0.68), (0.75, 1.45, 0.92), p["frame_white"])
        scope.box((-21.75, by1 - 1.35, 1.18), (0.78, 1.48, 0.06), p["cvs_green"])
    else:
        # Warm-lit Korean BBQ / ginseng soup / bakery dining room (emit=2.25 warm spots + copper BBQ exhaust hoods!)
        scope.box((-23.20, bcy, 0.16), (4.75, bw_in, 0.08), p["bbq_floor"])
        scope.box((-25.52, bcy, 2.15), (0.16, bw_in, 3.90), p["bbq_wall"])
        scope.box((-23.20, bcy, 4.02), (4.75, bw_in, 0.12), p["sign_wood"])
        # Backlit Korean food menu lightbox along rear wall
        scope.box((-25.38, bcy, 2.55), (0.08, bw_in * 0.68, 0.92), p["bbq_menu"])
        # Warm ceiling track spotlights right behind glass & over tables
        for lx_sp in (-21.45, -22.85, -24.25):
            for dy_sp in (-1.75, 0.0, 1.75):
                scope.box((lx_sp, bcy + dy_sp, 3.90), (0.42, 0.42, 0.06), p["bbq_spot"])
        # Two Korean BBQ wooden tables + upholstered booths + hanging copper telescophic exhaust hood pipes!
        for ty_off in (-1.45, 1.45):
            ty_t = bcy + ty_off
            scope.box((-22.45, ty_t, 0.76), (1.35, 1.05, 0.06), p["sign_wood"])
            scope.box((-22.45, ty_t, 0.44), (0.24, 0.24, 0.58), p["mullion_dark"])
            scope.box((-22.45, ty_t - 0.78, 0.56), (1.35, 0.44, 0.72), p["bbq_booth"])
            scope.box((-22.45, ty_t + 0.78, 0.56), (1.35, 0.44, 0.72), p["bbq_booth"])
            # Signature Korean BBQ cylindrical copper exhaust hood & warm table lamp cone!
            scope.cylinder((-22.45, ty_t, 1.68), (-22.45, ty_t, 3.92), 0.085, p["bbq_copper"], segments=10)
            scope.cylinder((-22.45, ty_t, 1.52), (-22.45, ty_t, 1.70), 0.24, p["bbq_copper"], segments=10, r2=0.09)
            scope.cylinder((-22.45, ty_t, 1.48), (-22.45, ty_t, 1.53), 0.20, p["bbq_spot"], segments=10)


def _build_koreatown_2f_podium(root, p):
    """Signature 2-Story Koreatown Dining & Retail Podium (lx in [-33.0, -20.5], ly in [-28.5, +65.5])."""
    rng = Random(50501)
    scope = root

    y_start = -29.70
    pitch = 6.80
    shops = (
        ("韩式料理", "sign_charcoal", "glow_white", "restaurant"),
        ("药房 · 诊所", "sign_green", "glow_white", "restaurant"),
        ("传统参鸡汤", "sign_wood", "glow_gold", "restaurant"),
        ("炭火烤肉", "sign_crimson", "glow_white", "neon"),
        ("韩式老釜汤饭", "sign_charcoal", "glow_yellow", "restaurant"),
        ("二层入口 · 烤肉 4F.内", "sign_crimson", "glow_white", "neon"),  # ly in [4.3, 11.1] (left of WJ_04_facade!)
        ("7-ELEVEn", "frame_white", "cvs_green", "convenience"),           # ly in [11.1, 17.9] (tri-stripe 7-ELEVEn!)
        ("本家炭火烤肉", "sign_charcoal", "glow_red", "korean_flag"),      # ly in [17.9, 24.7] (WJ_detail_03 center!)
        ("雪浓汤 · 冷面", "sign_charcoal", "glow_green", "restaurant"),    # ly in [24.7, 31.5]
        ("巴黎贝甜 · 咖啡", "sign_wood", "glow_white", "restaurant"),      # ly in [31.5, 38.3]
        ("脊骨土豆汤", "sign_crimson", "glow_gold", "restaurant"),         # ly in [38.3, 45.1]
        ("韩式炸酱面", "sign_charcoal", "glow_white", "restaurant"),       # ly in [45.1, 51.9]
        ("春川铁板鸡", "sign_charcoal", "glow_yellow", "restaurant"),      # ly in [51.9, 58.7]
        ("果蔬生活市集", "sign_green", "glow_white", "sunroom_corner"),    # ly in [58.7, 65.5] (NW sunroom corner!)
    )
    n_shops = len(shops)
    y_end = y_start + n_shops * pitch  # +65.50 m
    span_y = y_end - y_start
    cy_all = 0.5 * (y_start + y_end)
    tile_tones = (p["tile_2f_0"], p["tile_2f_1"], p["tile_2f_2"])

    # 1. Rear Backing Volume ONLY Behind 5.0 m Deep Lit Storefront Rooms (ZERO coplanar wall behind glass!)
    scope.box((-29.2, cy_all, 4.38), (7.30, span_y, 8.76), p["tile_2f_1"])
    scope.box((-26.0, cy_all, 0.08), (11.20, span_y + 0.24, 0.16), p["plinth"])
    scope.box((-23.2, cy_all, 4.24), (5.30, span_y, 0.34), p["podium_cornice"])
    scope.box((-23.2, cy_all - 0.5 * pitch, 8.42), (5.30, span_y - pitch, 0.32), p["podium_cornice"])
    # 2F daytime neutral dark room backing recessed 1.45 m behind 2F windows (NO orange glow through joints!)
    scope.box((-22.35, cy_all - 0.5 * pitch, 6.45), (0.20, span_y - pitch - 0.4, 3.85), p["room_2f_day"])

    # Continuous moulded 1F/2F cornice ledges & 2F parapet coping (stopping cleanly at sunroom bay n_shops-1)
    scope.box((-20.30, cy_all, 4.50), (0.62, span_y + 0.32, 0.26), p["podium_cornice"])
    scope.box((-20.32, cy_all - 0.5 * pitch, 8.50), (0.64, span_y - pitch + 0.40, 0.30), p["podium_cornice"])
    scope.box((-20.48, cy_all - 0.5 * pitch, 8.76), (0.36, span_y - pitch + 0.32, 0.22), p["tile_2f_0"])
    scope.box((-26.2, cy_all - 0.5 * pitch, 8.62), (10.8, span_y - pitch - 0.1, 0.08), p["roof_felt"])
    scope.box((-26.2, y_start + 0.16, 4.38), (11.2, 0.32, 8.76), p["tile_2f_1"])
    scope.box((-26.2, y_end - 0.16, 2.24), (11.2, 0.32, 4.48), p["tile_2f_1"])

    # 2. Individual 1F Glowing Storefronts & 2F 3D Ceramic-Tiled Window/AC Bays
    for idx, (label, bg_key, fg_key, style) in enumerate(shops):
        by0 = y_start + idx * pitch
        by1 = by0 + pitch
        bcy = 0.5 * (by0 + by1)

        # Rusticated dark granite structural piers between storefronts + party wall dividers
        for pz_g in range(8):
            scope.box((-20.60, by0 + 0.25, 0.42 + pz_g * 0.51),
                      (0.48, 0.50, 0.46), p["pier_granite"] if (pz_g % 2 == 0) else p["pier_granite_dk"])
        if idx == n_shops - 1:
            scope.box((-20.60, by1 - 0.25, 2.22), (0.48, 0.50, 4.20), p["pier_granite"])
        scope.box((-23.20, by0 + 0.10, 2.15), (4.75, 0.18, 4.00), p["interior_dark"])

        # Deep brightly lit 1F shop/restaurant interior!
        _build_1f_shop_interior(scope, p, by0, by1, style, idx)

        # 1F Multi-Bay Hollow Storefront Mullions + 6-Tone High-Clarity Transmissive IGU Glass
        sy0, sy1 = by0 + 0.52, by1 - 0.52
        frame_mat = p["frame_white"] if style == "convenience" else p["mullion_dark"]
        scope.box((-20.74, bcy, 0.19), (0.24, sy1 - sy0, 0.10), p["pier_granite"])
        n_panes_1f = 4
        pw_1f = (sy1 - sy0) / n_panes_1f
        for gp_i in range(n_panes_1f):
            pya = sy0 + gp_i * pw_1f + 0.032
            pyb = sy0 + (gp_i + 1) * pw_1f - 0.032
            _quad_x(scope, -20.84, pya, pyb, 0.25, 2.54, p["igu_shop"][(idx + gp_i) % 6], face_east=True)
            _quad_x(scope, -20.84, pya, pyb, 2.61, 3.44, p["igu_shop"][(idx + gp_i + 3) % 6], face_east=True)
        for sub_m in range(n_panes_1f + 1):
            my = sy0 + pw_1f * sub_m
            scope.box((-20.78, my, 1.85), (0.10, 0.064, 3.22), frame_mat)
        scope.box((-20.78, bcy, 2.575), (0.10, sy1 - sy0, 0.068), frame_mat)
        if style == "convenience":
            # Crisp white automatic double-sliding door stiles, header operator box & stainless pull handles!
            for d_off in (-0.52, 0.0, 0.52):
                scope.box((-20.79, bcy + d_off, 1.38), (0.08, 0.072, 2.28), p["frame_white"])
            scope.box((-20.76, bcy, 2.56), (0.14, 2.25, 0.16), p["frame_white"])
            for h_off in (-0.14, 0.14):
                scope.box((-20.72, bcy + h_off, 1.28), (0.04, 0.03, 0.46), p["mullion_alu"])

        # Glowing window neon signs & pier yellow menu lightboxes (WJ_04_facade & WJ_detail_03!)
        if style == "neon":
            scope.box((-20.96, bcy - 0.80, 1.96), (0.05, 1.16, 0.62), p["neon_pink"])
            scope.box((-20.93, bcy - 0.80, 1.96), (0.03, 0.88, 0.20), p["glow_white"])
            scope.box((-20.96, bcy + 0.68, 1.96), (0.05, 1.16, 0.62), p["neon_blue"])
            scope.box((-20.93, bcy + 0.68, 1.96), (0.03, 0.88, 0.20), p["glow_white"])
        elif style == "korean_flag":
            # Vertical glowing yellow menu lightbox mounted on granite pier (WJ_detail_03 center!)
            scope.box((-20.32, by0 + 0.25, 1.62), (0.12, 0.34, 1.42), p["glow_yellow"])
            scope.box((-21.05, bcy + 1.10, 2.15), (0.05, 0.85, 0.44), p["glow_yellow"])

        if idx in (4, 8, 12):
            _ac_unit_3d_x(scope, p, -20.36, by0 + 0.25, 1.05, face_east=True, scale=0.72)

        # 1F->2F Multi-Brand Signboard Ribbon with Extruded Non-Mirrored 3D Channel Letters!
        sb_h = 0.92 + 0.06 * (idx % 3)
        sb_z = 3.46 + 0.5 * sb_h
        sb_w = pitch - (0.10 if idx % 2 == 0 else 0.30)
        sb_x = -20.22 + 0.03 * (idx % 2)
        scope.box((sb_x, bcy, sb_z), (0.42, sb_w, sb_h), p[bg_key])

        if style == "convenience":
            # Iconic 7-ELEVEn style white fascia with glowing orange-green-red horizontal ribbon stripes!
            for sz_off, s_col in ((0.22, "cvs_orange"), (0.0, "cvs_green"), (-0.22, "cvs_red")):
                scope.box((sb_x + 0.225, bcy, sb_z + sz_off), (0.036, sb_w - 0.12, 0.145), p[s_col])
            scope.box((sb_x + 0.24, bcy - 1.55, sb_z), (0.05, 0.72, 0.68), p["frame_white"])
            scope.text_3d("7", (sb_x + 0.27, bcy - 1.55, sb_z), 0.48, p["cvs_red"],
                          local_yaw=0.5 * math.pi, max_width=0.52, bold=True, depth=0.03)
        else:
            scope.box((sb_x + 0.03, bcy, sb_z + 0.5 * sb_h + 0.025), (0.46, sb_w + 0.04, 0.045), p["mullion_alu"])
            if style == "korean_flag":
                # Glowing emerald-green & red circular Korean BBQ logo medallions (WJ_detail_03!)
                scope.cylinder((sb_x + 0.20, bcy - 1.85, sb_z), (sb_x + 0.25, bcy - 1.85, sb_z),
                               0.28, p["glow_green"], segments=14)
            scope.text_3d(
                label,
                (sb_x + 0.22, bcy + (0.28 if style == "korean_flag" else 0.0), sb_z),
                0.45 if len(label) <= 5 else 0.36,
                p[fg_key],
                local_yaw=0.5 * math.pi,
                max_width=sb_w * 0.80,
                bold=True,
                depth=0.045,
            )

        if idx in (5, 9, 12):
            # Double-sided illuminated projecting blade sign box
            scope.box((-19.72, by1 - 0.12, 3.12), (0.88, 0.11, 0.88), p["glow_white"])
            scope.box((-19.72, by1 - 0.12, 3.12), (0.92, 0.07, 0.92), p["mullion_dark"])

        # 3. 2nd-Floor True 3D Pale Cool-Grey Ceramic Tile Cladding, Deep Hollow Casement Windows & NW Sunroom!
        if style == "sunroom_corner":
            # Signature 2F Sloped-Roof Dark-Steel & Transmissive-Glass Sunroom Conservatory (ly in [58.7, 65.5]!)
            sx_in, sx_out = -25.4, -19.88
            scope.box((0.5 * (sx_in + sx_out), bcy, 4.54), (sx_out - sx_in, pitch - 0.08, 0.20), p["bbq_floor"])
            scope.box((-24.4, bcy, 6.25), (1.75, pitch - 0.6, 3.20), p["tile_2f_0"])
            scope.box((-21.4, bcy, 7.05), (0.36, pitch - 1.4, 0.06), p["bbq_spot"])
            # Low tiled knee wall (Z = 4.64..5.22) + hollow dark-steel sunroom frames + 6-tone IGU glass
            scope.box((sx_out - 0.10, bcy, 4.93), (0.20, pitch - 0.16, 0.58), p["tile_2f_0"])
            scope.box((0.5 * (sx_in + sx_out), by1 - 0.16, 4.93), (sx_out - sx_in, 0.20, 0.58), p["tile_2f_0"])
            n_sr = 5
            sr_w = (pitch - 0.24) / n_sr
            for sm_i in range(n_sr):
                sya = by0 + 0.12 + sm_i * sr_w + 0.03
                syb = by0 + 0.12 + (sm_i + 1) * sr_w - 0.03
                _quad_x(scope, sx_out - 0.04, sya, syb, 5.24, 7.26, p["igu_2f"][sm_i % 6], face_east=True)
                scope.quad((sx_out - 0.02, sya, 7.28), (sx_out - 0.02, syb, 7.28),
                           (sx_in + 1.15, syb, 8.42), (sx_in + 1.15, sya, 8.42), p["igu_2f"][(sm_i + 2) % 6])
            _quad_y(scope, sx_in + 0.8, sx_out - 0.06, by1 - 0.10, 5.24, 7.26, p["igu_2f"][3], face_south=False)
            # Sloped gable cheek triangle on +Y NW end
            scope.poly3d([
                (sx_out - 0.04, by1 - 0.10, 7.26),
                (sx_in + 1.15, by1 - 0.10, 8.42),
                (sx_in + 1.15, by1 - 0.10, 7.26),
            ], p["igu_2f"][1])
            for sm_i in range(n_sr + 1):
                smy = by0 + 0.12 + sr_w * sm_i
                scope.box((sx_out, smy, 6.25), (0.09, 0.065, 2.06), p["mullion_dark"])
                scope.beam((sx_out, smy, 7.28), (sx_in + 1.15, smy, 8.42), 0.075, 0.075, p["mullion_dark"])
            scope.box((sx_out, bcy, 7.27), (0.10, pitch - 0.16, 0.09), p["mullion_dark"])
            scope.box((sx_out, bcy, 6.62), (0.07, pitch - 0.20, 0.055), p["mullion_dark"])
        else:
            # Watertight Carved 2F Cool-Grey Ceramic-Tile Wall (full-pitch spandrel & lintel -> ZERO pilaster holes!)
            scope.box((-20.62, by0 + 0.25, 6.50), (0.28, 0.52, 3.76), p["tile_2f_1"])
            scope.box((-20.68, bcy, 4.98), (0.24, pitch + 0.02, 0.72), p["tile_2f_0"])
            scope.box((-20.68, bcy, 7.92), (0.24, pitch + 0.02, 0.90), p["tile_2f_0"])
            scope.box((-20.68, bcy, 6.40), (0.24, 1.26, 2.16), p["tile_2f_0"])
            scope.box((-20.68, by0 + 0.48, 6.40), (0.24, 0.96, 2.16), p["tile_2f_0"])
            scope.box((-20.68, by1 - 0.48, 6.40), (0.24, 0.96, 2.16), p["tile_2f_0"])

            # True 3D weathered cool-grey ceramic tile courses + subtle mortar shadow seams & AC drip stains
            for tz_i in range(6):
                zc_t = 4.82 + tz_i * 0.60
                tmat = tile_tones[(idx + tz_i) % 3]
                if zc_t < 5.26 or zc_t > 7.56:
                    scope.box((-20.545, bcy, zc_t), (0.03, pitch - 0.52, 0.50), tmat)
                    scope.box((-20.552, bcy, zc_t - 0.27), (0.02, pitch - 0.52, 0.028), p["tile_seam"])
                else:
                    scope.box((-20.545, bcy, zc_t), (0.03, 1.16, 0.50), tmat)
            scope.box((-20.535, bcy + 0.12, 5.10), (0.016, 0.14, 0.48), p["tile_seam"])

            # 15:37 Daytime 2F Windows: sky-reflecting 6-tone cool blue-slate glass on most bays,
            # with only 2 subtle warm-lit (emit=0.52) dining bays (idx in (5, 8))!
            is_subtle_warm_2f = idx in (5, 8)
            if is_subtle_warm_2f:
                scope.box((-21.75, bcy, 6.40), (0.14, pitch - 1.0, 2.20), p["dim_2f_warm"])

            for w_idx, side_sgn in enumerate((-1.0, 1.0)):
                wy_c = bcy + side_sgn * 1.92
                ww_2f = 1.96
                # Projecting drip sill + reveal jamb liners
                scope.box((-20.54, wy_c, 5.27), (0.34, ww_2f + 0.16, 0.09), p["podium_cornice"])
                scope.box((-20.76, wy_c - 0.5 * ww_2f, 6.40), (0.28, 0.055, 2.16), p["tile_2f_1"])
                scope.box((-20.76, wy_c + 0.5 * ww_2f, 6.40), (0.28, 0.055, 2.16), p["tile_2f_1"])
                g_pal = p["igu_2f"] if is_subtle_warm_2f else p["fglass_2f_day"]
                _quad_x(scope, -20.90, wy_c - 0.5 * ww_2f + 0.04, wy_c - 0.03, 5.34, 6.82,
                        g_pal[(idx * 2 + w_idx) % 6], face_east=True)
                _quad_x(scope, -20.90, wy_c + 0.03, wy_c + 0.5 * ww_2f - 0.04, 5.34, 6.82,
                        g_pal[(idx * 2 + w_idx + 2) % 6], face_east=True)
                _quad_x(scope, -20.90, wy_c - 0.5 * ww_2f + 0.04, wy_c + 0.5 * ww_2f - 0.04, 6.88, 7.44,
                        g_pal[(idx * 2 + w_idx + 4) % 6], face_east=True)
                # Bolder white PVC outer frame + central casement stiles + upper transom (WJ_detail_03!)
                for wf_y in (wy_c - 0.5 * ww_2f + 0.045, wy_c, wy_c + 0.5 * ww_2f - 0.045):
                    scope.box((-20.83, wf_y, 6.40), (0.09, 0.088, 2.14), p["frame_white"])
                for wf_sub in (wy_c - 0.25 * ww_2f, wy_c + 0.25 * ww_2f):
                    scope.box((-20.84, wf_sub, 6.08), (0.07, 0.048, 1.48), p["frame_white"])
                for wf_z in (5.36, 6.85, 7.43):
                    scope.box((-20.83, wy_c, wf_z), (0.09, ww_2f, 0.086), p["frame_white"])
                # Varied daytime pale curtains / Venetian blinds behind or flush-split inside 2F windows
                if (idx + w_idx) % 3 != 1:
                    b_drop = 0.55 + 0.35 * ((idx + w_idx) % 3)
                    _quad_x(scope, -20.892, wy_c - 0.45 * ww_2f, wy_c - 0.05,
                            6.80 - b_drop, 6.80, p["linen_blind"], face_east=True)
                    if (idx + w_idx) % 2 == 0:
                        _quad_x(scope, -20.892, wy_c + 0.05, wy_c + 0.45 * ww_2f,
                                6.80 - 0.72 * b_drop, 6.80, p["linen_blind"], face_east=True)

            # Bracketed 3D louvered split-AC condensers + copper refrigerant conduits (WJ_detail_03!)
            if idx % 2 == 0 or idx in (5, 6, 7):
                _ac_unit_3d_x(scope, p, -20.53, bcy, 5.82, face_east=True, scale=0.88, with_pipe=True)
            if rng.random() < 0.50:
                _ac_unit_3d_x(scope, p, -20.53, by1 - 0.68, 6.08, face_east=True, scale=0.82, with_pipe=True)

    # 4. Low Community Compound Wall & Gatehouse continuing NW past ly = 65.8 (ly in [65.8, 162.0], lx = -21.5)
    scope.box((-21.5, 113.9, 0.55), (0.50, 96.2, 1.10), p["plinth"])
    scope.box((-21.5, 113.9, 1.95), (0.38, 96.2, 1.70), p["compound_wall"])
    scope.box((-21.5, 113.9, 2.88), (0.56, 96.4, 0.16), p["podium_cornice"])
    for py_p in range(67, 163, 5):
        scope.box((-21.45, float(py_p), 1.58), (0.62, 0.56, 3.16), p["tile_2f_0"])
    scope.box((-22.8, 106.5, 1.82), (3.40, 9.0, 3.64), p["tile_2f_0"])
    scope.box((-22.6, 106.5, 3.74), (3.80, 9.4, 0.22), p["podium_cornice"])


def _build_hero_tower_b(scope, p):
    """Hero Center 24F Asymmetric Off-White Residential Tower (WJ_04_facade & WJ_04_axis!).

    Exact multi-angle features:
      - Smooth off-white left shear-wall wing (ly in [37.8, 43.2]) + vertical stairwell window groove on -Y
      - Center wide bay (ly in [43.4, 58.4]) split at 13F/14F:
          * Lower 3F–13F: flush wall with 5 columns of 3D hollow white-sashed apartment windows + AC cages
          * Upper 14F–24F: +0.72 m cantilevered stack of 6-tone sky-blue enclosed glass sun-balconies!
      - Right corner full-height stack of true 3-faceted trapezoidal projecting bay windows (ly in [60.8, 64.2])!
      - Full 4-sided 3D hollow white-sashed windows & AC condensers on -X and +Y faces!
    """
    rng = Random(50502)
    x0, x1 = -47.20, -37.30
    y0, y1 = 37.80, 65.00
    n_fl = 23
    fl_h = 2.18
    z_base = 1.65
    z_top = z_base + n_fl * fl_h  # 51.79 m
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0

    scope.box((cx, cy, 0.5 * z_top), (w, d, z_top), p["tower_white"])
    scope.box((cx, cy, 0.25), (w + 0.30, d + 0.30, 0.50), p["plinth"])

    # 1. Left (-Y = 37.80) Flank: Vertical Recessed Stairwell Groove + 3D Hollow White-Sashed Stair Windows!
    gx_c = -42.50
    for sx_j in (-1.05, 1.05):
        scope.box((gx_c + sx_j, y0 - 0.05, 0.5 * z_top), (0.24, 0.10, z_top - 0.8), p["tower_trim"])
    for fl in range(1, n_fl):
        zf = z_base + fl * fl_h
        if fl % 2 == 0:
            scope.box((cx, y0 - 0.015, zf), (w - 0.2, 0.03, 0.03), p["tower_ivory"])
        # 4-bar hollow white sash frame + sill + muntin (NO flat sticker!)
        scope.box((gx_c, y0 - 0.06, zf + 0.60), (1.36, 0.12, 0.06), p["tower_trim"])
        for dx_s in (-0.58, 0.0, 0.58):
            scope.box((gx_c + dx_s, y0 - 0.04, zf + 1.06), (0.045, 0.08, 0.88), p["frame_white"])
        for dz_s in (0.64, 1.48):
            scope.box((gx_c, y0 - 0.04, zf + dz_s), (1.20, 0.08, 0.045), p["frame_white"])
        _quad_y(scope, gx_c - 0.56, gx_c + 0.56, y0 - 0.055, zf + 0.64, zf + 1.48,
                p["fglass_apt"][fl % 6], face_south=True)

    # Articulated Roof Parapet & Elevator Penthouse Bulkhead (Z = 51.79..53.65 m, uncut in 16:9!)
    scope.box((cx, cy, z_top + 0.22), (w + 0.28, d + 0.28, 0.44), p["tower_trim"])
    scope.box((cx, y0 + 7.2, z_top + 0.98), (5.8, 9.6, 1.54), p["tower_ivory"])
    scope.box((cx, y0 + 7.2, z_top + 1.84), (6.1, 9.9, 0.18), p["tower_trim"])

    # 2. Street-Facing (+X = -37.30) Asymmetric Hero Facade!
    cant_y0, cant_y1 = 43.40, 58.20
    cant_cy = 0.5 * (cant_y0 + cant_y1)
    cant_w = cant_y1 - cant_y0
    cant_fl_start = 11  # Floors 1..10 flush (3F-12F), Floors 11..22 (13F-24F) cantilever +0.76 m outward!
    z_cant0 = z_base + cant_fl_start * fl_h
    # Crisp darker underside shadow soffit ledge under the 14F cantilevered balcony overhang (WJ_04_facade!)
    scope.box((x1 + 0.38, cant_cy, z_cant0 - 0.05), (0.76, cant_w + 0.14, 0.12), p["soffit_shadow"])
    scope.box((x1 + 0.40, cant_cy, z_cant0 + 0.08), (0.80, cant_w + 0.18, 0.16), p["tower_trim"])

    for fl in range(1, n_fl):
        zf0 = z_base + fl * fl_h
        zw0 = zf0 + 0.54
        zw1 = zf0 + fl_h - 0.14
        wh = zw1 - zw0

        # A) Left Smooth Off-White Shear-Wall Wing (ly in [37.8, 43.2]): small recessed vent window near inner seam
        scope.box((x1 + 0.04, 42.15, 0.5 * (zw0 + zw1)), (0.08, 0.04, wh), p["frame_white"])
        scope.box((x1 + 0.04, 42.85, 0.5 * (zw0 + zw1)), (0.08, 0.04, wh), p["frame_white"])
        scope.box((x1 + 0.06, 42.50, zw0 - 0.03), (0.12, 0.82, 0.055), p["tower_trim"])
        _quad_x(scope, x1 + 0.055, 42.17, 42.83, zw0, zw1 - 0.02, p["fglass_apt"][(fl + 1) % 6], face_east=True)

        # B) Center Wide Bay (ly in [43.4, 58.2]): Lower Flush Windows + Prominent AC Cages vs Upper Cantilevered Blue Sun-Balconies!
        if fl < cant_fl_start:
            for k_sub in range(5):
                wy_s = cant_y0 + 1.48 + k_sub * 2.96
                ww_s = 2.04
                scope.box((x1 + 0.06, wy_s, zw0 - 0.03), (0.12, ww_s + 0.14, 0.055), p["tower_trim"])
                for my_f in (wy_s - 0.5 * ww_s, wy_s - 0.16 * ww_s, wy_s + 0.18 * ww_s, wy_s + 0.5 * ww_s):
                    scope.box((x1 + 0.04, my_f, 0.5 * (zw0 + zw1)), (0.08, 0.044, wh), p["frame_white"])
                for mz_f in (zw0 + 0.02, zw0 + 0.70 * wh, zw1 - 0.02):
                    scope.box((x1 + 0.04, wy_s, mz_f), (0.08, ww_s, 0.044), p["frame_white"])
                r_pane = rng.random()
                tint = p["open_casement"] if r_pane < 0.16 else p["fglass_apt"][(fl + k_sub) % 6]
                if 0.16 <= r_pane < 0.42:
                    z_sp = zw0 + 0.48 * wh
                    _quad_x(scope, x1 + 0.055, wy_s - 0.48 * ww_s, wy_s + 0.48 * ww_s, zw0 + 0.03, z_sp, tint, face_east=True)
                    _quad_x(scope, x1 + 0.058, wy_s - 0.48 * ww_s, wy_s + 0.48 * ww_s, z_sp, zw1 - 0.03, p["linen_blind"], face_east=True)
                else:
                    _quad_x(scope, x1 + 0.055, wy_s - 0.48 * ww_s, wy_s + 0.48 * ww_s, zw0 + 0.03, zw1 - 0.03, tint, face_east=True)
                if (fl + k_sub) % 2 == 0 or rng.random() < 0.45:
                    _ac_unit_3d_x(scope, p, x1, wy_s + 1.18, zf0 + 0.36, face_east=True, scale=0.82)
        else:
            x_cant = x1 + 0.76
            scope.box((x1 + 0.38, cant_cy, zf0 + 0.31), (0.76, cant_w, 0.62), p["tower_white"])
            scope.box((x_cant + 0.02, cant_cy, zf0 + 0.63), (0.06, cant_w + 0.06, 0.045), p["tower_trim"])
            n_bp = 10
            bp_w = (cant_w - 0.20) / n_bp
            for bp_i in range(n_bp):
                bya = cant_y0 + 0.10 + bp_i * bp_w + 0.02
                byb = cant_y0 + 0.10 + (bp_i + 1) * bp_w - 0.02
                r_bp = rng.random()
                bp_mat = (
                    p["open_casement"] if r_bp < 0.13
                    else (p["linen_blind"] if r_bp < 0.25 else p["fglass_blue"][(fl + bp_i) % 6])
                )
                _quad_x(scope, x_cant + 0.025, bya, byb, zf0 + 0.65, zf0 + fl_h - 0.02, bp_mat, face_east=True)
            _quad_y(scope, x1 + 0.04, x_cant, cant_y0 + 0.02, zf0 + 0.65, zf0 + fl_h - 0.02, p["fglass_blue"][1], face_south=True)
            _quad_y(scope, x1 + 0.04, x_cant, cant_y1 - 0.02, zf0 + 0.65, zf0 + fl_h - 0.02, p["fglass_blue"][3], face_south=False)
            for m_k in range(n_bp + 1):
                my_c = cant_y0 + 0.10 + bp_w * m_k
                scope.box((x_cant + 0.03, my_c, zf0 + 1.40), (0.055, 0.048, fl_h - 0.65), p["frame_white"])
            scope.box((x_cant + 0.03, cant_cy, zf0 + 1.10), (0.055, cant_w - 0.16, 0.045), p["frame_white"])
            for ac_k in (0, 2, 4):
                if (fl + ac_k) % 2 == 0:
                    _ac_unit_3d_x(scope, p, x_cant, cant_y0 + 1.8 + ac_k * 2.8, zf0 + 0.32, face_east=True, scale=0.72)

        # C) Recessed AC Column (ly = 59.5) + Full-Height 3-Faceted Trapezoidal Corner Bay-Window Spine (ly in [60.8, 64.2])!
        scope.box((x1 + 0.06, 59.45, zw0 - 0.03), (0.12, 1.45, 0.055), p["tower_trim"])
        _quad_x(scope, x1 + 0.055, 58.80, 60.10, zw0, zw1 - 0.02, p["fglass_apt"][fl % 6], face_east=True)
        for my_g in (58.80, 59.45, 60.10):
            scope.box((x1 + 0.04, my_g, 0.5 * (zw0 + zw1)), (0.08, 0.042, wh), p["frame_white"])
        _ac_unit_3d_x(scope, p, x1, 59.45, zf0 + 0.32, face_east=True, scale=0.76)

        _3facet_bay_window_x(scope, p, x1, 62.55, 3.30, zf0, zf0 + 0.62, zf0 + fl_h,
                             p["tower_ivory"], p["fglass_blue"][(fl + 2) % 6], face_east=True)

    scope.box((x1 + 0.40, cant_cy, z_top + 0.14), (0.80, cant_w + 0.16, 0.28), p["tower_trim"])

    # 3. 4-Sided Rear (-X) & NW (+Y = 65.0) Fenestration so Zero Bare Back/Flank Exists!
    for fl in range(1, n_fl):
        zf0 = z_base + fl * fl_h
        zw0, zw1 = zf0 + 0.56, zf0 + fl_h - 0.16
        for wx_nw in (-44.8, -40.2):
            scope.box((wx_nw, y1 + 0.06, zw0 - 0.03), (1.76, 0.12, 0.055), p["tower_trim"])
            for dx_f in (-0.82, 0.0, 0.82):
                scope.box((wx_nw + dx_f, y1 + 0.04, 0.5 * (zw0 + zw1)), (0.042, 0.08, zw1 - zw0), p["frame_white"])
            _quad_y(scope, wx_nw - 0.80, wx_nw + 0.80, y1 + 0.055, zw0, zw1, p["fglass_apt"][(fl + 2) % 6], face_south=False)
            if fl % 3 == 0:
                _ac_unit_3d_y(scope, p, wx_nw + 1.12, y1, zf0 + 0.34, face_south=False, scale=0.60)
        for wy_bk in (41.5, 46.8, 52.2, 57.5, 62.4):
            scope.box((x0 - 0.06, wy_bk, zw0 - 0.03), (0.12, 1.90, 0.055), p["tower_trim"])
            scope.box((x0 - 0.04, wy_bk, 0.5 * (zw0 + zw1)), (0.08, 0.042, zw1 - zw0), p["frame_white"])
            _quad_x(scope, x0 - 0.055, wy_bk - 0.88, wy_bk + 0.88, zw0, zw1, p["fglass_apt"][fl % 6], face_east=False)


def _residential_tower_4sided(scope, p, x0, x1, y0, y1, h, wall_k="tower_white", trim_k="tower_trim",
                              hero_detail=True, seed=0):
    """Full 4-sided 3D Wangjing residential tower with 3-facet bay stacks, hollow white sashes & AC boxes!

    Eliminates Wave-1's flat grey window stickers on ALL four faces (+X, -X, +Y, -Y).
    """
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.22), (w + 0.24, d + 0.24, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.20), (w + 0.30, d + 0.30, 0.40), p[trim_k])
    scope.box((cx, cy, h + 1.05), (w * 0.46, d * 0.42, 1.45), p[wall_k])
    scope.box((cx, cy, h + 1.88), (w * 0.50, d * 0.46, 0.20), p[trim_k])

    fl_h = 2.26
    n_fl = max(6, int((h - 1.4) // fl_h))
    # Subtle horizontal belt mouldings every 6 floors
    for fl_b in range(6, n_fl, 6):
        scope.box((cx, cy, 1.20 + fl_b * fl_h), (w + 0.14, d + 0.14, 0.12), p[trim_k])

    # 1. East (+X) & West (-X) Faces
    n_by = max(3, int(round(d / 3.8)))
    step_y = d / n_by
    for face_e, fx, sgn_x in ((True, x1, 1.0), (False, x0, -1.0)):
        is_street_side = (face_e and cx < 0.0) or ((not face_e) and cx > 0.0)
        for kb in range(n_by):
            wy = y0 + (kb + 0.5) * step_y
            is_bay = is_street_side and (kb in (1, n_by - 2) and n_by >= 4)
            ww = step_y * 0.58
            for fl in range(1, n_fl):
                zf0 = 1.20 + fl * fl_h
                if zf0 + 1.55 > h - 0.28:
                    continue
                if is_bay:
                    _3facet_bay_window_x(scope, p, fx, wy, step_y * 0.76, zf0, zf0 + 0.58, zf0 + fl_h - 0.06,
                                         p[wall_k], p["fglass_blue"][(fl + kb) % 6], face_east=face_e)
                else:
                    zw0, zw1 = zf0 + 0.42, zf0 + 1.78
                    scope.box((fx + sgn_x * 0.06, wy, zw0 - 0.03), (0.12, ww + 0.12, 0.055), p[trim_k])
                    if is_street_side and hero_detail:
                        for my_f in (wy - 0.5 * ww, wy, wy + 0.5 * ww):
                            scope.box((fx + sgn_x * 0.04, my_f, 0.5 * (zw0 + zw1)),
                                      (0.08, 0.042, zw1 - zw0), p["frame_white"])
                        for mz_f in (zw0 + 0.02, zw0 + 0.68 * (zw1 - zw0), zw1 - 0.02):
                            scope.box((fx + sgn_x * 0.04, wy, mz_f), (0.08, ww, 0.040), p["frame_white"])
                    else:
                        scope.box((fx + sgn_x * 0.04, wy, 0.5 * (zw0 + zw1)),
                                  (0.07, 0.042, zw1 - zw0), p["frame_white"])
                    tint = p["fglass_apt"][(fl + kb + rng.randrange(2)) % 6]
                    if is_street_side and rng.random() < 0.24:
                        z_sp = zw0 + 0.52 * (zw1 - zw0)
                        _quad_x(scope, fx + sgn_x * 0.055, wy - 0.48 * ww, wy + 0.48 * ww, zw0, z_sp, tint, face_east=face_e)
                        _quad_x(scope, fx + sgn_x * 0.058, wy - 0.48 * ww, wy + 0.48 * ww, z_sp, zw1, p["linen_blind"], face_east=face_e)
                    else:
                        _quad_x(scope, fx + sgn_x * 0.055, wy - 0.48 * ww, wy + 0.48 * ww, zw0, zw1, tint, face_east=face_e)
                    if is_street_side and hero_detail and (fl + kb) % 2 == 0:
                        ac_y = wy + 0.5 * ww + 0.26
                        if ac_y < y1 - 0.35:
                            _ac_unit_3d_x(scope, p, fx, ac_y, zf0 + 0.34, face_east=face_e, scale=0.62)

    # 2. South (-Y) & North (+Y) Gable Flanks (CRITICAL for Tower A1/A2 top-left of Main & Zone 3 top-right of Offset!)
    n_bx = max(3, int(round(w / 3.8)))
    step_x = w / n_bx
    for face_s, fy, sgn_y in ((True, y0, -1.0), (False, y1, 1.0)):
        for kb in range(n_bx):
            wx = x0 + (kb + 0.5) * step_x
            is_bay_y = hero_detail and (kb == n_bx // 2 and n_bx >= 3)
            ww = step_x * 0.58
            for fl in range(1, n_fl):
                zf0 = 1.20 + fl * fl_h
                if zf0 + 1.55 > h - 0.28:
                    continue
                if is_bay_y:
                    _3facet_bay_window_y(scope, p, wx, step_x * 0.74, fy, zf0, zf0 + 0.58, zf0 + fl_h - 0.06,
                                         p[wall_k], p["fglass_blue"][(fl + kb) % 6], face_south=face_s)
                else:
                    zw0, zw1 = zf0 + 0.42, zf0 + 1.78
                    scope.box((wx, fy + sgn_y * 0.06, zw0 - 0.03), (ww + 0.12, 0.12, 0.055), p[trim_k])
                    if hero_detail:
                        for mx_f in (wx - 0.5 * ww, wx, wx + 0.5 * ww):
                            scope.box((mx_f, fy + sgn_y * 0.04, 0.5 * (zw0 + zw1)),
                                      (0.042, 0.08, zw1 - zw0), p["frame_white"])
                        for mz_f in (zw0 + 0.02, zw0 + 0.68 * (zw1 - zw0), zw1 - 0.02):
                            scope.box((wx, fy + sgn_y * 0.04, mz_f), (ww, 0.08, 0.040), p["frame_white"])
                    else:
                        scope.box((wx, fy + sgn_y * 0.04, 0.5 * (zw0 + zw1)),
                                  (0.042, 0.07, zw1 - zw0), p["frame_white"])
                    _quad_y(scope, wx - 0.48 * ww, wx + 0.48 * ww, fy + sgn_y * 0.055,
                            zw0, zw1, p["fglass_apt"][(fl + kb * 2) % 6], face_south=face_s)
                    if hero_detail and (fl + kb) % 3 == 0:
                        ac_x = wx + 0.5 * ww + 0.25
                        if ac_x < x1 - 0.35:
                            _ac_unit_3d_y(scope, p, ac_x, fy, zf0 + 0.34, face_south=face_s, scale=0.60)


def _distant_glass_office_block_4sided(scope, p, x0, x1, y0, y1, h, seed=0):
    """4-sided modern curtain-wall commercial/office cube flanking Hongchang Rd intersection (WJ_04_axis!)."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p["office_dark"])
    scope.box((cx, cy, h + 0.16), (w + 0.24, d + 0.24, 0.32), p["office_rib"])
    scope.box((cx, cy, h + 0.85), (w * 0.50, d * 0.48, 1.10), p["office_dark"])

    fl_h = 2.55
    n_fl = max(4, int((h - 0.8) // fl_h))
    n_mx = max(5, int(round(w / 1.85)))
    n_my = max(5, int(round(d / 1.95)))
    dx_m, dy_m = w / n_mx, d / n_my

    for fl in range(n_fl):
        zf0 = 0.78 + fl * fl_h
        if zf0 + 1.88 < h - 0.22:
            for i in range(n_mx):
                xa, xb = x0 + i * dx_m + 0.04, x0 + (i + 1) * dx_m - 0.04
                _quad_y(scope, xa, xb, y0 - 0.05, zf0, zf0 + 1.85, p["fglass_office"][(fl + i + rng.randrange(2)) % 6], face_south=True)
                _quad_y(scope, xa, xb, y1 + 0.05, zf0, zf0 + 1.85, p["fglass_office"][(fl + i) % 6], face_south=False)
            for j in range(n_my):
                ya, yb = y0 + j * dy_m + 0.04, y0 + (j + 1) * dy_m - 0.04
                _quad_x(scope, x0 - 0.05, ya, yb, zf0, zf0 + 1.85, p["fglass_office"][(fl + j) % 6], face_east=False)
                _quad_x(scope, x1 + 0.05, ya, yb, zf0, zf0 + 1.85, p["fglass_office"][(fl + j + 2) % 6], face_east=True)

    for k in range(n_mx + 1):
        mx = x0 + dx_m * k
        scope.box((mx, y0 - 0.07, 0.5 * h), (0.075, 0.14, h), p["office_rib"])
        scope.box((mx, y1 + 0.07, 0.5 * h), (0.075, 0.14, h), p["office_rib"])
    for k in range(n_my + 1):
        my = y0 + dy_m * k
        scope.box((x0 - 0.07, my, 0.5 * h), (0.14, 0.075, h), p["office_rib"])
        scope.box((x1 + 0.07, my, 0.5 * h), (0.14, 0.075, h), p["office_rib"])


def _build_residential_skyline_and_context(root, p):
    """All 4-sided 3D Wangjing Xiyuan Zone 4 & Zone 3 high-rise towers + open Hongchang Rd gateway horizon."""
    scope = root

    # 1. Hero Center-Right 24F Asymmetric Tower B (WJ_04_facade & WJ_04_axis!)
    _build_hero_tower_b(scope, p)

    # 2. Foreground-Left Zone 4 High-Rise Tower Pair A1 & A2 (full 4-sided 3D sashes, 3-facet bays & AC boxes!)
    _residential_tower_4sided(scope, p, -50.5, -35.5, -17.5, 3.2, 52.0, "tower_white", "tower_trim",
                              hero_detail=True, seed=101)
    _residential_tower_4sided(scope, p, -63.0, -42.5, 4.5, 19.8, 47.2, "tower_ivory", "tower_trim",
                              hero_detail=True, seed=102)

    # 3. Mid-Gap Stepped Warm-Cream Tower C (WJ_detail_03 top-center!) & Distant Hazy Tower D
    _residential_tower_4sided(scope, p, -91.0, -73.0, 38.0, 58.5, 36.4, "tower_tan", "tower_tan_dk",
                              hero_detail=True, seed=103)
    _residential_tower_4sided(scope, p, -117.5, -98.0, 30.5, 52.0, 37.2, "tower_haze", "tower_trim",
                              hero_detail=False, seed=104)
    _residential_tower_4sided(scope, p, -103.5, -80.0, 96.0, 125.0, 24.0, "tower_ivory", "tower_trim",
                              hero_detail=False, seed=107)

    # 4. NE Side across Wangjing St: Wangjing Xiyuan Zone 3 Warm-Tan High-Rises (Offset.png top-right!)
    scope.box((18.8, 68.0, 2.15), (4.0, 182.0, 4.30), p["tile_2f_1"])
    scope.box((18.8, 68.0, 4.40), (4.3, 182.4, 0.24), p["podium_cornice"])
    ne_towers = (
        (22.5, 44.5, -14.0, 18.0, 45.2, "tower_tan", "tower_tan_dk", True),
        (23.5, 46.5, 28.0, 62.0, 46.6, "tower_tan", "tower_tan_dk", True),
        (24.0, 48.0, 74.0, 108.0, 41.8, "tower_white", "tower_trim", False),
        (25.0, 50.0, 120.0, 154.0, 37.8, "tower_tan", "tower_tan_dk", False),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk, hd) in enumerate(ne_towers):
        _residential_tower_4sided(scope, p, x0, x1, y0, y1, h, wk, tk, hero_detail=hd, seed=120 + idx)

    # 5. CRITICAL FIX — Open Hongchang Rd Intersection Boulevard Gateway, Monument Obelisk & 4-Sided Towers!
    #    Replaces Wave-1's flat dark interior_dark slab at ly=207 with an open multi-span stone/concrete
    #    overpass portal arcade (Z_clear = 4.8 m, Z_top = 7.1 m) over a low Z=0.95 m cross-road curb seal,
    #    plus the slender central Wangjing Gateway Monument Obelisk (lx=+1.2, ly=197.5, Z=0..15.6 m) seen in WJ_04_axis!
    scope.box((-0.5, 203.2, 0.48), (90.0, 1.80, 0.96), p["compound_wall"])
    scope.box((-0.5, 202.2, 1.04), (90.2, 0.32, 0.24), p["tower_ivory"])
    # Open architectural bridge/gateway beam spanning Hongchang Rd (open bays underneath — NO solid black block!)
    scope.box((-0.5, 199.8, 5.95), (68.0, 2.60, 1.90), p["tower_ivory"])
    scope.box((-0.5, 198.4, 7.02), (68.4, 0.42, 0.28), p["podium_cornice"])
    scope.box((-0.5, 198.4, 4.92), (68.2, 0.34, 0.20), p["podium_cornice"])
    for px_pier in (-30.0, -19.5, -9.2, 9.8, 20.2, 30.5):
        scope.box((px_pier, 199.8, 2.48), (1.35, 1.85, 4.96), p["tower_trim"])
    # Glazed cross-street commercial lobby behind the outer bridge piers (outside center roadway!)
    for gx_side in (-24.5, 25.0):
        _quad_y(scope, gx_side - 4.2, gx_side + 4.2, 201.2, 0.96, 4.85, p["fglass_office"][2], face_south=True)

    # Signature Slender Wangjing Gateway Monument Obelisk / Pylon on Center Axis (WJ_04_axis dead center!)
    scope.box((1.25, 194.5, 0.55), (2.50, 2.50, 1.10), p["tower_trim"])
    scope.box((1.25, 194.5, 8.15), (1.52, 1.52, 14.20), p["tower_white"])
    for fl_o in (-0.38, 0.0, 0.38):
        scope.box((1.25 + fl_o, 193.70, 8.15), (0.12, 0.08, 13.40), p["podium_cornice"])
    scope.box((1.25, 194.5, 15.42), (2.05, 2.05, 0.38), p["podium_cornice"])
    scope.box((1.25, 194.5, 15.82), (1.35, 1.35, 0.42), p["tower_ivory"])

    # 4-Sided Distant Curtain-Wall Office Cubes & Sunlit Residential Towers Flanking Vanishing Axis (WJ_04_axis!)
    _distant_glass_office_block_4sided(scope, p, -29.8, -15.4, 175.5, 196.5, 17.6, seed=131)
    _distant_glass_office_block_4sided(scope, p, -45.8, -31.5, 179.0, 198.0, 21.4, seed=132)
    _distant_glass_office_block_4sided(scope, p, 14.8, 29.5, 178.0, 197.5, 22.8, seed=133)
    _residential_tower_4sided(scope, p, 31.8, 49.5, 175.0, 198.5, 29.5, "tower_tan", "tower_tan_dk",
                              hero_detail=False, seed=134)

    # 6. 4-Sided SE Rear Context behind Cameras (strictly ly in [-40.6, -29.8], well inside ly >= -42.0!)
    _residential_tower_4sided(scope, p, -48.0, -18.0, -40.5, -30.2, 22.5, "tower_ivory", "tower_trim",
                              hero_detail=False, seed=141)
    _residential_tower_4sided(scope, p, 16.5, 46.5, -40.5, -30.2, 24.5, "tower_tan", "tower_tan_dk",
                              hero_detail=False, seed=142)


def build_landmark(ir, root):
    """Build all Wave-2 GTA-grade C05 wj Koreatown 2F dining podium and Wangjing Xiyuan high-rise towers."""
    p = _palette(ir)
    _build_koreatown_2f_podium(root, p)
    _build_residential_skyline_and_context(root, p)
