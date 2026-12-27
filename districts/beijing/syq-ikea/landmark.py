"""North 4th Ring Rd East, Siyuan West Bridge & IKEA Beijing Siyuanqiao Megastore (C04 syq-ikea) Wave-2 GTA Landmarks.

Authored in the rotated local metric frame:
  origin = (-135.0, 7191.0, 0.0), rotation_deg = -42.0
  +X = 132 deg SE along North 4th Ring Rd toward Siyuan West Bridge (四元西桥)
  +Y = 42 deg NE across the ring road toward IKEA Beijing Siyuanqiao Megastore (宜家家居).

CRITICAL NEAR-EAST-BORDER GUARDRAIL (bounds_xy_m = [-1000, 7000, 0, 8000]):
  Every vertex is kept strictly inside lx in [-145.0, +90.8], ly in [-27.0, +79.4]
  (inside @lead's safe box [-146.0, +91.2] x [-27.5, +79.8]) so max world X stays <= -14.3 m < 0.0!

Wave-2 GTA / zgc / R72 1080p64 Architectural Upgrades:
1. Hero IKEA Beijing Siyuanqiao Megastore (lx in [-26.0, +10.5], ly in [52.0, 68.5], Z = 0..13.55 m):
   - True 3D vertical trapezoidal-corrugated steel cladding (38 mm relief) in 3 realistic winter
     atmospheric satin IKEA cobalt-blue tones (#2853a6 / #234996 / #2f5cb2), subdivided by 16 mm
     recessed horizontal sub-girt shadow seams every 2.28 m and silver aluminum parapet coping.
   - Bold extruded 3D golden-yellow 'IKEA' stacked above '宜家家居' channel letters (lx = -9.60,
     local_yaw = 0.0, strictly non-mirrored!) with dark bronze-gold side returns & steel carrier rails.
   - True 3D vertical-corrugated golden-yellow right corner portal volume (lx in [+3.60, +10.50],
     ly in [51.62, 56.50], Z = 0..9.88 m) wrapping the SE return flank.
   - 1F 6-tone transmissive IGU glazed showroom bays + silver/blue marquee canopy revealing a 6.8 m
     deep warm-lit 3D IKEA showroom interior (emit=1.95..2.20 track spotlights, dome pendant lamps,
     stocked Billy birch bookshelves, L-sofa room sets, dining tables/chairs & yellow/blue banners).
2. Three Fine-Scale 23F / 20F / 17F Stepped Cream Residential Towers Behind IKEA (step_22/28/30):
   - Calibrated to uncut 16:9 perspective scale at ly in [70.2, 79.2], featuring 10–12-bay-wide
     4-sided 3D carved punched windows + projecting enclosed glass sun-balconies, ochre belt bands,
     shear-wall ribs, hundreds of 3D bracketed AC condensers, 6-tone glass/curtains & twin-pediment
     stepped rooftop elevator penthouses.
3. Open Under-Bridge Highway Corridor + Dark Charcoal Curtain-Wall Office Cube (step_22 & step_28_f2):
   - Deletes Wave-1's brown brick box under 四元西桥 so all 4 carriageways stay 100% open underneath
     the bridge deck out to sunlit distant horizon seal at lx = 89.8..90.8.
   - Models the signature dark charcoal-grey curtain-wall mid-rise office cube (lx in [65.5, 78.5],
     ly in [53.2, 65.2], Z = 0..26.6 m) with central silver vertical spine, extruded silver mullions,
     6-tone dark IGU glass & occupied office slabs, plus low park compound (Z <= 6.4 m) & 4-sided context.
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.74, metal=0.0, emit=0.0):
        return ir.mat(
            f"SYQIKEA_GTA_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Authentic winter-atmosphere weathered satin IKEA Slate-Cobalt & Golden-Yellow 3D Cladding
        "ikea_blue_0": make("ikea_blue_0", "#345899", "metal", rough=0.40, metal=0.20),
        "ikea_blue_1": make("ikea_blue_1", "#2d4e89", "metal", rough=0.43, metal=0.22),
        "ikea_blue_2": make("ikea_blue_2", "#3c60a2", "metal", rough=0.38, metal=0.18),
        "ikea_blue_seam": make("ikea_blue_seam", "#192e57", "metal", rough=0.52, metal=0.24),
        "ikea_yel_0": make("ikea_yel_0", "#e3b526", "metal", rough=0.40, metal=0.11),
        "ikea_yel_1": make("ikea_yel_1", "#d4a51b", "metal", rough=0.44, metal=0.13),
        "ikea_yel_2": make("ikea_yel_2", "#ecc036", "metal", rough=0.38, metal=0.09),
        "ikea_yel_seam": make("ikea_yel_seam", "#8f6c08", "plain", rough=0.62),
        "sign_yellow": make("sign_yellow", "#f5c828", "plain", rough=0.36),
        "sign_return": make("sign_return", "#a87e0a", "metal", rough=0.48, metal=0.25),
        "alu_coping": make("alu_coping", "#c4c9cf", "metal", rough=0.31, metal=0.68),
        "mullion_dark": make("mullion_dark", "#252a30", "metal", rough=0.38, metal=0.56),
        "mullion_silver": make("mullion_silver", "#aeb5bc", "metal", rough=0.30, metal=0.72),
        # Deep Warm-Lit 3D IKEA Showroom Interior Materials (boosted warm room-set glow!)
        "show_floor_wood": make("show_floor_wood", "#c49c6c", rough=0.46, emit=0.08),
        "show_floor_aisle": make("show_floor_aisle", "#858789", rough=0.54, emit=0.05),
        "show_wall_warm": make("show_wall_warm", "#f0e5cc", rough=0.70, emit=0.44),
        "show_wall_blue": make("show_wall_blue", "#335899", rough=0.68, emit=0.22),
        "show_ceil": make("show_ceil", "#3c4046", rough=0.78, emit=0.10),
        "birch_wood": make("birch_wood", "#dfc496", rough=0.54, emit=0.10),
        "sofa_fabric": make("sofa_fabric", "#9c5b4e", rough=0.80, emit=0.08),
        "sofa_grey": make("sofa_grey", "#767e86", rough=0.78, emit=0.06),
        "rug_cream": make("rug_cream", "#e6decb", rough=0.86, emit=0.10),
        "book_red": make("book_red", "#b54238", rough=0.68),
        "book_teal": make("book_teal", "#3b7680", rough=0.68),
        "book_gold": make("book_gold", "#d4a438", rough=0.66),
        "spot_emit": make("spot_emit", "#fce8be", rough=0.20, emit=2.65),
        "pendant_emit": make("pendant_emit", "#fde4b4", rough=0.26, emit=2.35),
        # Stepped Late-2000s Beijing High-Rise Residential Towers (step_22 / step_30_r2)
        "res_ivory": make("res_ivory", "#e5e0d4", rough=0.72),
        "res_cream": make("res_cream", "#d8d1c2", rough=0.75),
        "res_ochre": make("res_ochre", "#b88f76", rough=0.76),
        "res_trim": make("res_trim", "#bdb6a7", rough=0.78),
        "res_shadow": make("res_shadow", "#8b8478", rough=0.82),
        "ac_body": make("ac_body", "#cfd2d4", "metal", rough=0.52, metal=0.24),
        "ac_grille": make("ac_grille", "#363a3f", "metal", rough=0.58, metal=0.36),
        # Dark Charcoal Curtain-Wall Office Cube & Urban Context
        "charcoal_spandrel": make("charcoal_spandrel", "#232931", "metal", rough=0.38, metal=0.48),
        "charcoal_wall": make("charcoal_wall", "#2e353e", "metal", rough=0.44, metal=0.40),
        "charcoal_wing": make("charcoal_wing", "#484f57", rough=0.70),
        "park_wall": make("park_wall", "#8f8b83", rough=0.82),
        "sand_office": make("sand_office", "#c8beac", rough=0.76),
        "cool_office": make("cool_office", "#cfd3d7", rough=0.75),
        "warm_brick": make("warm_brick", "#9a705f", rough=0.80),
        "dist_haze": make("dist_haze", "#8d959e", rough=0.80),
        "dist_barrier": make("dist_barrier", "#9fa4a8", rough=0.78),
        "plinth": make("plinth", "#55585b", "stone", rough=0.82),
        "roof_dark": make("roof_dark", "#43464a", rough=0.85),
        # Office / Residential Interior Slabs, Curtains & Troffers
        "interior_dark": make("interior_dark", "#161a20", rough=0.84),
        "interior_wall": make("interior_wall", "#42464c", rough=0.76, emit=0.05),
        "interior_slab": make("interior_slab", "#56595e", rough=0.70),
        "linen_blind": make("linen_blind", "#dad3c4", rough=0.76, emit=0.06),
        "office_blind": make("office_blind", "#8c969f", rough=0.72, emit=0.05),
        "office_troffer": make("office_troffer", "#f5ebd3", rough=0.30, emit=1.18),
    }

    # 6-tone high-transmittance clear/warm IGU glass for IKEA 1F showroom
    p["igu_showroom"] = [
        make(f"igu_show_{i}", col, "glass", rough=rgh, metal=0.04)
        for i, (col, rgh) in enumerate((
            ("#8ca6b0", 0.056),
            ("#829ca7", 0.068),
            ("#95aeb8", 0.062),
            ("#7a949f", 0.076),
            ("#88a2ac", 0.070),
            ("#90aab4", 0.080),
        ))
    ]
    # 6-tone deep charcoal-sapphire transmissive IGU glass for center-right dark office cube
    p["igu_charcoal"] = [
        make(f"igu_char_{i}", col, "glass", rough=rgh, metal=0.14)
        for i, (col, rgh) in enumerate((
            ("#2b3946", 0.070),
            ("#24313d", 0.084),
            ("#324250", 0.076),
            ("#1f2b36", 0.096),
            ("#293744", 0.088),
            ("#364756", 0.104),
        ))
    ]
    # 6-tone residential & urban reflective facade_glass palettes
    p["fglass_res"] = [
        make(f"fglass_res_{i}", col, "facade_glass", rough=0.11 + 0.016 * i, metal=0.34)
        for i, col in enumerate((
            "#3b4852", "#475661", "#333f48", "#50606b", "#3f4d57", "#4b5a65"
        ))
    ]
    p["fglass_balcony"] = [
        make(f"fglass_bal_{i}", col, "facade_glass", rough=0.10 + 0.015 * i, metal=0.38)
        for i, col in enumerate((
            "#4c6270", "#566d7c", "#435866", "#5e7685", "#4f6674", "#597180"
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


def _corrugated_band_y(scope, x0, x1, y_base, z0, z1, tones, seam_mat, pitch=0.26, depth=0.038,
                       cassette_w=1.82, face_south=True, seed=0):
    """True 3D vertical trapezoidal-corrugated steel panel tier along an XZ facade."""
    if x1 <= x0 + 0.04 or z1 <= z0 + 0.04:
        return
    rng = Random(seed)
    sgn = -1.0 if face_south else 1.0
    y_val = y_base
    y_cr = y_base + sgn * depth
    n_waves = max(1, int(round((x1 - x0) / pitch)))
    dw = (x1 - x0) / n_waves

    for i in range(n_waves):
        xa = x0 + i * dw
        xb = xa + dw
        # 4-point trapezoidal wave: valley [xa..x1p], left slope [x1p..x2p], crest [x2p..x3p], right slope [x3p..xb]
        x1p = xa + 0.20 * dw
        x2p = xa + 0.34 * dw
        x3p = xa + 0.80 * dw
        cas_idx = int((xa - x0) / cassette_w)
        # Narrow dark vertical cassette seam between panels
        is_seam = abs(((xa - x0) % cassette_w)) < 0.035 and i > 0
        mat = seam_mat if is_seam else tones[(cas_idx + rng.randrange(2)) % len(tones)]
        if face_south:
            scope.quad((xa, y_val, z0), (x1p, y_val, z0), (x1p, y_val, z1), (xa, y_val, z1), seam_mat if is_seam else tones[1])
            scope.quad((x1p, y_val, z0), (x2p, y_cr, z0), (x2p, y_cr, z1), (x1p, y_val, z1), mat)
            scope.quad((x2p, y_cr, z0), (x3p, y_cr, z0), (x3p, y_cr, z1), (x2p, y_cr, z1), mat)
            scope.quad((x3p, y_cr, z0), (xb, y_val, z0), (xb, y_val, z1), (x3p, y_cr, z1), mat)
        else:
            scope.quad((x1p, y_val, z0), (xa, y_val, z0), (xa, y_val, z1), (x1p, y_val, z1), seam_mat if is_seam else tones[1])
            scope.quad((x2p, y_cr, z0), (x1p, y_val, z0), (x1p, y_val, z1), (x2p, y_cr, z1), mat)
            scope.quad((x3p, y_cr, z0), (x2p, y_cr, z0), (x2p, y_cr, z1), (x3p, y_cr, z1), mat)
            scope.quad((xb, y_val, z0), (x3p, y_cr, z0), (x3p, y_cr, z1), (xb, y_val, z1), mat)


def _corrugated_band_x(scope, x_base, y0, y1, z0, z1, tones, seam_mat, pitch=0.26, depth=0.038,
                       cassette_w=1.82, face_east=True, seed=0):
    """True 3D vertical trapezoidal-corrugated steel panel tier along a YZ facade."""
    if y1 <= y0 + 0.04 or z1 <= z0 + 0.04:
        return
    rng = Random(seed)
    sgn = 1.0 if face_east else -1.0
    x_val = x_base
    x_cr = x_base + sgn * depth
    n_waves = max(1, int(round((y1 - y0) / pitch)))
    dw = (y1 - y0) / n_waves

    for i in range(n_waves):
        ya = y0 + i * dw
        yb = ya + dw
        y1p = ya + 0.20 * dw
        y2p = ya + 0.34 * dw
        y3p = ya + 0.80 * dw
        cas_idx = int((ya - y0) / cassette_w)
        is_seam = abs(((ya - y0) % cassette_w)) < 0.035 and i > 0
        mat = seam_mat if is_seam else tones[(cas_idx + rng.randrange(2)) % len(tones)]
        if face_east:
            scope.quad((x_val, ya, z0), (x_val, y1p, z0), (x_val, y1p, z1), (x_val, ya, z1), seam_mat if is_seam else tones[1])
            scope.quad((x_val, y1p, z0), (x_cr, y2p, z0), (x_cr, y2p, z1), (x_val, y1p, z1), mat)
            scope.quad((x_cr, y2p, z0), (x_cr, y3p, z0), (x_cr, y3p, z1), (x_cr, y2p, z1), mat)
            scope.quad((x_cr, y3p, z0), (x_val, yb, z0), (x_val, yb, z1), (x_cr, y3p, z1), mat)
        else:
            scope.quad((x_val, y1p, z0), (x_val, ya, z0), (x_val, ya, z1), (x_val, y1p, z1), seam_mat if is_seam else tones[1])
            scope.quad((x_cr, y2p, z0), (x_val, y1p, z0), (x_val, y1p, z1), (x_cr, y2p, z1), mat)
            scope.quad((x_cr, y3p, z0), (x_cr, y2p, z0), (x_cr, y2p, z1), (x_cr, y3p, z1), mat)
            scope.quad((x_val, yb, z0), (x_cr, y3p, z0), (x_cr, y3p, z1), (x_val, yb, z1), mat)


def _build_ikea_showroom_interior(scope, p, y0, x1):
    """6.8 m deep warm-lit 3D IKEA showroom & market hall behind 1F transmissive glass (zero coplanarity!)."""
    # Interior envelope: lx in [-7.35, +10.20], ly in [52.32, 65.40], Z = 0.22..4.06 m
    scope.box((1.42, 58.9, 0.12), (17.6, 13.1, 0.24), p["show_floor_aisle"])
    scope.box((1.42, 58.9, 4.08), (17.6, 13.1, 0.20), p["show_ceil"])
    # Warm room-set hardwood platforms
    for rx_p in (-4.4, 0.6, 6.4):
        scope.box((rx_p, 55.4, 0.25), (4.2, 5.2, 0.04), p["show_floor_wood"])
    # Back & room-divider walls (set 6.8 m behind y0=52.0 glass and 4.2 m behind x1=10.5 glass!)
    scope.box((-0.8, 59.1, 2.12), (13.4, 0.24, 3.76), p["show_wall_warm"])
    scope.box((6.25, 61.0, 2.12), (0.24, 8.6, 3.76), p["show_wall_blue"])
    scope.box((-7.32, 55.8, 2.12), (0.24, 6.8, 3.76), p["show_wall_blue"])

    # Ceiling warm track-spotlight bars (emit=2.65), warm display coves & suspended IKEA dome pendants (emit=2.35)
    for ty_tr in (53.1, 54.6, 56.2, 57.8):
        scope.box((-1.6, ty_tr, 3.92), (10.8, 0.12, 0.08), p["mullion_dark"])
        for sx_sp in (-6.2, -4.4, -2.6, -0.8, 1.0, 2.8):
            scope.box((sx_sp, ty_tr, 3.83), (0.64, 0.30, 0.07), p["spot_emit"])
    # Backlit warm IKEA room-set feature panels directly visible through 1F glass bays
    for wx_lb in (-4.4, 1.2):
        scope.box((wx_lb, 58.92, 2.35), (2.30, 0.05, 1.45), p["pendant_emit"])
    for py_se in (57.8, 60.4, 63.0):
        scope.box((8.4, py_se, 3.86), (2.8, 0.26, 0.07), p["spot_emit"])

    for px_pd, py_pd in ((-4.6, 54.4), (-1.4, 54.8), (1.8, 54.3), (7.6, 54.5), (8.6, 59.2), (8.6, 62.4)):
        scope.cylinder((px_pd, py_pd, 3.22), (px_pd, py_pd, 3.98), 0.018, p["mullion_dark"], segments=6)
        scope.cylinder((px_pd, py_pd, 2.98), (px_pd, py_pd, 3.24), 0.34, p["alu_coping"], segments=14, r2=0.08)
        scope.cylinder((px_pd, py_pd, 2.93), (px_pd, py_pd, 2.99), 0.29, p["pendant_emit"], segments=14)

    # Stocked 3D Birch Billy Bookshelves along room dividers
    book_mats = (p["book_red"], p["book_teal"], p["book_gold"], p["res_ivory"])
    for bi, bx_s in enumerate((-5.6, -2.6, 0.4, 3.2)):
        scope.box((bx_s, 58.75, 1.38), (1.64, 0.38, 2.24), p["birch_wood"])
        for sh_i in range(5):
            zs = 0.42 + sh_i * 0.44
            scope.box((bx_s, 58.73, zs), (1.56, 0.36, 0.03), p["birch_wood"])
            if sh_i < 4:
                for bk_i in range(3):
                    scope.box((bx_s - 0.48 + bk_i * 0.46, 58.70, zs + 0.16),
                              (0.34, 0.26, 0.28), book_mats[(bi + sh_i + bk_i) % 4])

    # Two IKEA Living-Room Sofa Displays + Rugs + Coffee Tables (clearly visible through 1F glass!)
    for sx_rm, s_mat in ((-4.5, p["sofa_fabric"]), (1.2, p["sofa_grey"])):
        scope.box((sx_rm, 54.8, 0.28), (2.8, 2.1, 0.025), p["rug_cream"])
        scope.box((sx_rm, 55.45, 0.50), (2.25, 0.85, 0.42), s_mat)
        scope.box((sx_rm, 55.80, 0.82), (2.25, 0.22, 0.44), s_mat)
        scope.box((sx_rm - 0.82, 54.85, 0.50), (0.62, 1.35, 0.42), s_mat)
        scope.box((sx_rm + 0.25, 54.55, 0.46), (1.05, 0.58, 0.05), p["birch_wood"])
        for lx_t in (-0.44, 0.44):
            for ly_t in (-0.22, 0.22):
                scope.box((sx_rm + 0.25 + lx_t, 54.55 + ly_t, 0.34), (0.05, 0.05, 0.22), p["birch_wood"])

    # SE Flank Dining Room Set (visible in Offset!)
    scope.box((8.45, 60.6, 0.96), (1.15, 1.85, 0.06), p["birch_wood"])
    for dx_l in (-0.48, 0.48):
        for dy_l in (-0.80, 0.80):
            scope.box((8.45 + dx_l, 60.6 + dy_l, 0.60), (0.06, 0.06, 0.68), p["birch_wood"])
    for cy_ch in (59.95, 61.25):
        for cx_ch in (7.75, 9.15):
            scope.box((cx_ch, cy_ch, 0.68), (0.44, 0.44, 0.05), p["res_ivory"])
            scope.box((cx_ch, cy_ch, 0.92), (0.06, 0.42, 0.46), p["birch_wood"])

    # Hanging IKEA Yellow/Blue Promotional & Price Banners inside showroom
    for bx_bn in (-5.2, -0.4, 7.2):
        scope.box((bx_bn, 53.75, 3.32), (0.85, 0.04, 1.05), p["sign_yellow"])
        scope.box((bx_bn + 1.10, 54.15, 3.36), (0.78, 0.04, 0.95), p["ikea_blue_0"])


def _build_ikea_megabox(root, p):
    """Hero IKEA Beijing Siyuanqiao Megastore with true 3D corrugated steel cladding & 6.8m lit showroom."""
    scope = root

    x0, x1 = -26.00, 10.50
    y0, y1 = 52.00, 68.50
    z_ground = 4.20
    z_top = 13.55
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    blue_tones = (p["ikea_blue_0"], p["ikea_blue_1"], p["ikea_blue_2"])
    yel_tones = (p["ikea_yel_0"], p["ikea_yel_1"], p["ikea_yel_2"])

    # 1. Plinth & Solid Backing Core ONLY Where Non-Glazed (ZERO coplanar wall behind 1F showroom glass!)
    scope.box((cx, cy, 0.16), (w + 0.24, d + 0.24, 0.32), p["plinth"])
    # West solid 1F warehouse/back-of-house half (lx in [-26.00, -7.25])
    scope.box((0.5 * (x0 - 7.25), cy, 0.5 * (0.32 + z_ground)), (-7.25 - x0, d, z_ground - 0.32), p["ikea_blue_seam"])
    # Rear NE 1F core behind showroom (lx in [-7.25, +6.30], ly in [59.15, 68.50])
    scope.box((-0.475, 0.5 * (59.15 + y1), 0.5 * (0.32 + z_ground)), (13.55, y1 - 59.15, z_ground - 0.32), p["ikea_blue_seam"])
    # Upper 2F/3F structural backing box (Z = 4.20..13.50, recessed 8 mm inside corrugated valleys)
    scope.box((cx, cy, 0.5 * (z_ground + z_top)), (w - 0.02, d - 0.02, z_top - z_ground), p["ikea_blue_seam"])

    # 2. Deep Occupied 1F IKEA Showroom Interior + Hollow Structural Mullion Frames + 6-Tone IGU Glass
    _build_ikea_showroom_interior(scope, p, y0, x1)

    # SW 1F Glazed Showroom Frontage (lx in [-7.20, +3.56], Z = 0.32..4.12)
    n_sw_gl = 6
    sw_gw = (3.56 - (-7.20)) / n_sw_gl
    for gi in range(n_sw_gl):
        gxa = -7.20 + gi * sw_gw + 0.045
        gxb = -7.20 + (gi + 1) * sw_gw - 0.045
        _quad_y(scope, gxa, gxb, y0 + 0.24, 0.32, 2.86, p["igu_showroom"][gi % 6], face_south=True)
        _quad_y(scope, gxa, gxb, y0 + 0.24, 2.94, 4.08, p["igu_showroom"][(gi + 3) % 6], face_south=True)
    for gi in range(n_sw_gl + 1):
        mx = -7.20 + gi * sw_gw
        scope.box((mx, y0 + 0.18, 2.20), (0.085, 0.16, 3.80), p["mullion_dark"])
    scope.box((-1.82, y0 + 0.18, 2.90), (10.84, 0.14, 0.08), p["mullion_dark"])

    # Projecting Silver-Aluminum & IKEA-Blue Entrance Marquee Canopy + Revolving Vestibule & Bollards
    scope.box((-1.82, y0 - 0.78, 4.16), (11.15, 1.56, 0.20), p["alu_coping"])
    scope.box((-1.82, y0 - 1.52, 4.20), (11.22, 0.10, 0.28), p["ikea_blue_0"])
    for cx_rod in (-6.6, -3.4, -0.2, 3.0):
        scope.beam((cx_rod, y0 - 1.38, 4.26), (cx_rod, y0 - 0.04, 5.25), 0.04, 0.04, p["mullion_silver"])
        scope.box((cx_rod, y0 - 0.78, 4.04), (0.36, 0.36, 0.03), p["spot_emit"])
    # 16-segment cylindrical glass revolving door drum & stainless-steel crash bollards at IKEA entrance
    scope.cylinder((-1.82, y0 - 0.38, 2.52), (-1.82, y0 - 0.38, 2.82), 1.32, p["alu_coping"], segments=18)
    for ang_d in (0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi):
        scope.beam((-1.82, y0 - 0.38, 1.28),
                   (-1.82 + 1.22 * math.cos(ang_d), y0 - 0.38 + 1.22 * math.sin(ang_d), 1.28),
                   0.04, 2.40, p["mullion_dark"])
    for bx_bol in (-6.8, -5.4, -4.0, 0.4, 1.8, 3.2, 5.2, 6.8, 8.4):
        scope.cylinder((bx_bol, y0 - 1.35, 0.0), (bx_bol, y0 - 1.35, 0.88), 0.075, p["mullion_silver"], segments=10)
        scope.cylinder((bx_bol, y0 - 1.35, 0.72), (bx_bol, y0 - 1.35, 0.80), 0.082, p["sign_yellow"], segments=10)

    # SE Flank 1F Glazed Showroom Bays (lx = 10.50, ly in [56.60, 65.40], visible in Offset!)
    n_se_gl = 5
    se_gw = (65.40 - 56.60) / n_se_gl
    for gj in range(n_se_gl):
        gya = 56.60 + gj * se_gw + 0.045
        gyb = 56.60 + (gj + 1) * se_gw - 0.045
        _quad_x(scope, x1 - 0.24, gya, gyb, 0.32, 2.86, p["igu_showroom"][(gj + 1) % 6], face_east=True)
        _quad_x(scope, x1 - 0.24, gya, gyb, 2.94, 4.08, p["igu_showroom"][(gj + 4) % 6], face_east=True)
    for gj in range(n_se_gl + 1):
        my = 56.60 + gj * se_gw
        scope.box((x1 - 0.18, my, 2.20), (0.16, 0.085, 3.80), p["mullion_dark"])
    scope.box((x1 - 0.18, 61.00, 2.90), (0.14, 8.88, 0.08), p["mullion_dark"])
    # Solid SE rear corner bay (ly in [65.40, 68.50], Z = 0.32..4.20)
    scope.box((8.40, 66.95, 0.5 * (0.32 + z_ground)), (4.20, 3.10, z_ground - 0.32), p["ikea_blue_seam"])

    # 3. TRUE 3D VERTICAL TRAPEZOIDAL-CORRUGATED COBALT-BLUE STEEL CLADDING TIERS (authentic 165 mm rib profile!)
    # Lower 1F corrugated tiers on solid blue walls
    for z_a, z_b in ((0.32, 2.24), (2.26, 4.18)):
        _corrugated_band_y(scope, x0, -7.24, y0, z_a, z_b, blue_tones, p["ikea_blue_seam"],
                           pitch=0.165, depth=0.038, face_south=True, seed=401 + int(z_a * 10))
        _corrugated_band_x(scope, x0, y0, y1, z_a, z_b, blue_tones, p["ikea_blue_seam"],
                           pitch=0.22, depth=0.035, face_east=False, seed=411 + int(z_a * 10))
        _corrugated_band_x(scope, x1, 65.42, y1, z_a, z_b, blue_tones, p["ikea_blue_seam"],
                           pitch=0.165, depth=0.038, face_east=True, seed=421 + int(z_a * 10))

    # Upper 4 horizontal cassette tiers (Z = 4.22..13.50) separated by 18 mm dark sub-girt shadow seams + Z-flashings!
    upper_tiers = ((4.22, 6.50), (6.52, 8.80), (8.82, 11.12), (11.14, 13.50))
    for t_i, (za, zb) in enumerate(upper_tiers):
        if t_i > 0:
            sw_fl_end = 3.58 if za < 9.85 else x1
            scope.box((0.5 * (x0 + sw_fl_end), y0 - 0.022, za - 0.01),
                      (sw_fl_end - x0, 0.044, 0.022), p["ikea_blue_seam"])
            se_fl_start = 56.52 if za < 9.85 else y0
            scope.box((x1 + 0.022, 0.5 * (se_fl_start + y1), za - 0.01),
                      (0.044, y1 - se_fl_start, 0.022), p["ikea_blue_seam"])
        # SW Frontage (split around golden-yellow right corner portal below Z = 9.88!)
        sw_x_end = 3.58 if za < 9.80 else x1
        _corrugated_band_y(scope, x0, sw_x_end, y0, za, zb, blue_tones, p["ikea_blue_seam"],
                           pitch=0.165, depth=0.038, face_south=True, seed=500 + t_i)
        if za >= 8.80 and sw_x_end < x1:
            if zb > 9.90:
                _corrugated_band_y(scope, 3.58, x1, y0, max(za, 9.90), zb, blue_tones, p["ikea_blue_seam"],
                                   pitch=0.165, depth=0.038, face_south=True, seed=510 + t_i)
        # SE Flank (split around yellow corner portal ly in [52.0, 56.5] below Z = 9.88!)
        se_y_start = 56.52 if za < 9.80 else y0
        _corrugated_band_x(scope, x1, se_y_start, y1, za, zb, blue_tones, p["ikea_blue_seam"],
                           pitch=0.165, depth=0.038, face_east=True, seed=520 + t_i)
        if zb > 9.90 and se_y_start > y0:
            _corrugated_band_x(scope, x1, y0, 56.52, max(za, 9.90), zb, blue_tones, p["ikea_blue_seam"],
                               pitch=0.165, depth=0.038, face_east=True, seed=530 + t_i)
        # NW & NE Rear corrugated faces
        _corrugated_band_x(scope, x0, y0, y1, za, zb, blue_tones, p["ikea_blue_seam"],
                           pitch=0.30, depth=0.032, face_east=False, seed=540 + t_i)
        _corrugated_band_y(scope, x0, x1, y1, za, zb, blue_tones, p["ikea_blue_seam"],
                           pitch=0.30, depth=0.032, face_south=False, seed=550 + t_i)

    # Anodized Silver-Aluminum Roof Parapet Coping & Rooftop Chiller Plant with Multi-Blade Fan Cowls
    scope.box((cx, cy, z_top + 0.12), (w + 0.26, d + 0.26, 0.24), p["alu_coping"])
    scope.box((cx, cy, z_top + 0.27), (w + 0.32, d + 0.32, 0.06), p["mullion_silver"])
    scope.box((cx, cy, z_top + 0.04), (w - 0.36, d - 0.36, 0.08), p["roof_dark"])
    for hx_u in (-18.5, -10.5, -2.5, 4.8):
        scope.box((hx_u, 61.0, z_top + 0.68), (3.4, 2.8, 1.08), p["mullion_silver"])
        for f_off in (-0.85, 0.85):
            scope.cylinder((hx_u + f_off, 61.0, z_top + 1.22), (hx_u + f_off, 61.0, z_top + 1.38),
                           0.62, p["mullion_dark"], segments=14)
    scope.beam((-18.5, 62.8, z_top + 0.55), (4.8, 62.8, z_top + 0.55), 0.55, 0.45, p["alu_coping"])

    # 4. TRUE 3D VERTICAL-CORRUGATED GOLDEN-YELLOW RIGHT CORNER PORTAL (lx in [+3.60, +10.56], ly in [51.62, 56.50])
    yx0, yx1 = 3.60, 10.56
    yy0, yy1 = 51.62, 56.50
    yz_top = 9.88
    ycx, ycy = 0.5 * (yx0 + yx1), 0.5 * (yy0 + yy1)
    # Upper yellow portal core (Z = 4.02..9.88) + 1F corner piers
    scope.box((ycx, ycy, 0.5 * (4.02 + yz_top)), (yx1 - yx0 - 0.02, yy1 - yy0 - 0.02, yz_top - 4.02), p["ikea_yel_seam"])
    scope.box((yx0 + 0.58, ycy, 2.16), (1.16, yy1 - yy0 - 0.02, 3.72), p["ikea_yel_seam"])
    scope.box((yx1 - 0.58, ycy, 2.16), (1.16, yy1 - yy0 - 0.02, 3.72), p["ikea_yel_seam"])
    scope.box((ycx, ycy, yz_top + 0.09), (yx1 - yx0 + 0.18, yy1 - yy0 + 0.18, 0.18), p["alu_coping"])

    # True 3D vertical corrugated yellow steel tiers (160 mm rib profile) on SW, SE & NW cheek!
    for yt_i, (yza, yzb) in enumerate(((4.04, 5.96), (5.98, 7.90), (7.92, 9.86))):
        _corrugated_band_y(scope, yx0, yx1, yy0, yza, yzb, yel_tones, p["ikea_yel_seam"],
                           pitch=0.16, depth=0.036, face_south=True, seed=600 + yt_i)
        _corrugated_band_x(scope, yx1, yy0, yy1, yza, yzb, yel_tones, p["ikea_yel_seam"],
                           pitch=0.16, depth=0.036, face_east=True, seed=610 + yt_i)
        _corrugated_band_x(scope, yx0, yy0, y0, yza, yzb, yel_tones, p["ikea_yel_seam"],
                           pitch=0.16, depth=0.028, face_east=False, seed=620 + yt_i)
    for yza, yzb in ((0.32, 2.15), (2.17, 4.02)):
        _corrugated_band_y(scope, yx0, yx0 + 1.16, yy0, yza, yzb, yel_tones, p["ikea_yel_seam"],
                           pitch=0.16, depth=0.034, face_south=True, seed=630)
        _corrugated_band_y(scope, yx1 - 1.16, yx1, yy0, yza, yzb, yel_tones, p["ikea_yel_seam"],
                           pitch=0.16, depth=0.034, face_south=True, seed=631)
        _corrugated_band_x(scope, yx1, yy0, yy1, yza, yzb, yel_tones, p["ikea_yel_seam"],
                           pitch=0.16, depth=0.034, face_east=True, seed=632)

    # 1F Glazed Entrance Vestibule inside the Golden-Yellow Portal (lx in [4.76, 9.40], NO coplanar wall!)
    for v_i in range(3):
        vxa = 4.78 + v_i * 1.54 + 0.04
        vxb = 4.78 + (v_i + 1) * 1.54 - 0.04
        _quad_y(scope, vxa, vxb, yy0 + 0.36, 0.32, 2.65, p["igu_showroom"][(v_i + 2) % 6], face_south=True)
        _quad_y(scope, vxa, vxb, yy0 + 0.36, 2.73, 3.96, p["igu_showroom"][(v_i + 5) % 6], face_south=True)
    for v_i in range(4):
        scope.box((4.78 + v_i * 1.54, yy0 + 0.30, 2.14), (0.08, 0.14, 3.68), p["mullion_dark"])
    scope.box((ycx, yy0 + 0.30, 2.69), (4.64, 0.12, 0.075), p["mullion_dark"])

    # 5. BOLD EXTRUDED 3D GOLDEN-YELLOW 'IKEA' & '宜家家居' CHANNEL LETTERS (lx = -9.60, local_yaw = 0.0!)
    # Steel sign-mounting carrier rails proud of corrugated crests (y0 - 0.06)
    for rz_rail in (8.25, 9.25, 10.65, 11.75):
        scope.box((-9.60, y0 - 0.055, rz_rail), (8.90, 0.04, 0.055), p["ikea_blue_seam"])
    # Dark bronze-gold side-return extrusion + proud bright golden-yellow front letter faces (strictly non-mirrored!)
    scope.text_3d("IKEA", (-9.58, y0 - 0.075, 11.18), 1.90, p["sign_return"],
                  local_yaw=0.0, max_width=8.70, bold=True, depth=0.10)
    scope.text_3d("IKEA", (-9.60, y0 - 0.155, 11.20), 1.88, p["sign_yellow"],
                  local_yaw=0.0, max_width=8.65, bold=True, depth=0.10)
    scope.text_3d("宜家家居", (-9.58, y0 - 0.075, 8.76), 1.56, p["sign_return"],
                  local_yaw=0.0, max_width=8.45, bold=True, depth=0.09)
    scope.text_3d("宜家家居", (-9.60, y0 - 0.145, 8.78), 1.54, p["sign_yellow"],
                  local_yaw=0.0, max_width=8.40, bold=True, depth=0.09)

    # 6. Setback NW IKEA Warehouse Annex (lx in [-55.0, -27.2], ly in [64.5, 78.6], Z = 0..12.3 m)
    ax0, ax1, ay0, ay1, az = -55.0, -27.2, 64.5, 78.6, 12.30
    acx, acy = 0.5 * (ax0 + ax1), 0.5 * (ay0 + ay1)
    scope.box((acx, acy, 0.5 * az), (ax1 - ax0, ay1 - ay0, az), p["ikea_blue_seam"])
    for wt_i, (wza, wzb) in enumerate(((0.35, 4.30), (4.33, 8.30), (8.33, 12.25))):
        _corrugated_band_y(scope, ax0, ax1, ay0, wza, wzb, blue_tones, p["ikea_blue_seam"],
                           pitch=0.34, depth=0.035, face_south=True, seed=650 + wt_i)
    scope.box((acx, acy, az + 0.12), (ax1 - ax0 + 0.22, ay1 - ay0 + 0.22, 0.24), p["alu_coping"])


def _stepped_beijing_residential_tower_4sided(scope, p, x0, x1, y0, y1, n_floors, fl_h, n_bays_x=11, n_bays_y=5, seed=100):
    """Fine-scale 20–24F late-2000s Beijing stepped residential tower behind IKEA (step_22 / step_28 / step_30).

    Features 10–12-bay-wide 4-sided 3D carved punched windows + cantilevered enclosed glass sun-balconies,
    terracotta-ochre belt bands, vertical shear-wall ribs, hundreds of 3D bracketed AC condensers,
    6-tone shimmering glass + partial curtains, and stepped twin-pediment rooftop elevator penthouses!
    """
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    base_h = 0.85
    h = base_h + n_floors * fl_h

    # Main concrete core + dark stone plinth
    scope.box((cx, cy, 0.5 * h), (w, d, h), p["res_ivory"])
    scope.box((cx, cy, 0.20), (w + 0.18, d + 0.18, 0.40), p["plinth"])

    # Corner & central vertical shear-wall pilasters on all 4 sides
    for sx in (-1.0, 1.0):
        scope.box((cx + sx * (0.5 * w - 0.34), y0 - 0.05, 0.5 * h), (0.68, 0.12, h), p["res_ivory"])
        scope.box((cx + sx * (0.5 * w - 0.34), y1 + 0.05, 0.5 * h), (0.68, 0.12, h), p["res_ivory"])
        scope.box((x0 - 0.05, cy + sx * (0.5 * d - 0.34), 0.5 * h), (0.12, 0.68, h), p["res_cream"])
        scope.box((x1 + 0.05, cy + sx * (0.5 * d - 0.34), 0.5 * h), (0.12, 0.68, h), p["res_cream"])
    scope.box((cx, y0 - 0.06, 0.5 * h), (w * 0.15, 0.14, h), p["res_cream"])
    scope.box((cx, y1 + 0.06, 0.5 * h), (w * 0.15, 0.14, h), p["res_cream"])

    # Horizontal warm terracotta-ochre & stone belt bands every 5 floors + main cornice
    for fl in range(0, n_floors, 5):
        zb = base_h + fl * fl_h
        bmat = p["res_ochre"] if (fl % 10 == 5) else p["res_trim"]
        scope.box((cx, cy, zb + 0.07), (w + 0.16, d + 0.16, 0.14), bmat)
    scope.box((cx, cy, h + 0.14), (w + 0.30, d + 0.30, 0.28), p["res_trim"])
    scope.box((cx, cy, h + 0.38), (w + 0.08, d + 0.08, 0.20), p["res_ivory"])
    scope.box((cx, cy, h + 0.04), (w - 0.20, d - 0.20, 0.08), p["roof_dark"])

    # Signature Stepped Twin-Pediment Rooftop Elevator & Water-Tank Penthouses (step_22 & step_30_r2!)
    scope.box((cx, cy + 0.04 * d, h + 1.15), (w * 0.44, d * 0.48, 1.56), p["res_cream"])
    scope.box((cx, cy + 0.04 * d, h + 2.02), (w * 0.48, d * 0.52, 0.18), p["res_trim"])
    scope.box((cx, cy + 0.04 * d, h + 2.28), (w * 0.26, d * 0.30, 0.36), p["res_ochre"])
    for lv_p in range(3):
        scope.box((cx, cy + 0.04 * d - 0.24 * d - 0.03, h + 0.85 + lv_p * 0.28),
                  (w * 0.24, 0.05, 0.07), p["mullion_dark"])
    for sx_p in (-0.30, 0.30):
        scope.box((cx + sx_p * w, y0 + 0.24 * d, h + 0.86), (w * 0.22, d * 0.34, 0.96), p["res_ivory"])
        scope.box((cx + sx_p * w, y0 + 0.24 * d, h + 1.40), (w * 0.25, d * 0.38, 0.14), p["res_trim"])
        _quad_y(scope, cx + sx_p * w - w * 0.07, cx + sx_p * w + w * 0.07, y0 + 0.07 * d - 0.03,
                h + 0.62, h + 1.12, p["fglass_res"][2], face_south=True)

    # Full 4-Sided Window & Enclosed Sun-Balcony Grid + Bracketed Louvered 3D AC Condenser Units!
    span_x = w - 1.10
    pitch_x = span_x / n_bays_x
    for face_s, fy, sgn_y in ((True, y0, -1.0), (False, y1, 1.0)):
        is_hero_face = face_s
        for bx_i in range(n_bays_x):
            wx = (x0 + 0.55) + (bx_i + 0.5) * pitch_x
            is_balcony = (bx_i % 3 == 1)
            if is_balcony:
                bw = pitch_x * 0.78
                scope.box((wx, fy + sgn_y * 0.11, 0.5 * (base_h + h)),
                          (bw, 0.22, h - base_h), p["res_cream"])
            for fl in range(n_floors):
                zf0 = base_h + fl * fl_h
                if is_balcony:
                    bw = pitch_x * 0.78
                    z_sp1 = zf0 + 0.34 * fl_h
                    z_gl1 = zf0 + 0.92 * fl_h
                    # Lower balcony spandrel band + drip sill + 4-bar hollow sash frame + 3-pane sun-balcony glazing
                    scope.box((wx, fy + sgn_y * 0.23, 0.5 * (zf0 + z_sp1)),
                              (bw + 0.03, 0.04, z_sp1 - zf0), p["res_ochre"] if (fl % 5 == 0) else p["res_ivory"])
                    scope.box((wx, fy + sgn_y * 0.245, z_sp1 + 0.01), (bw + 0.06, 0.06, 0.03), p["res_trim"])
                    _quad_y(scope, wx - 0.47 * bw, wx + 0.47 * bw, fy + sgn_y * 0.235,
                            z_sp1 + 0.02, z_gl1, p["fglass_balcony"][(fl + bx_i) % 6], face_south=face_s)
                    scope.box((wx, fy + sgn_y * 0.245, z_sp1 + 0.68 * (z_gl1 - z_sp1)),
                              (0.94 * bw, 0.03, 0.026), p["mullion_silver"])
                    for m_off in (-0.47 * bw, -0.16 * bw, 0.16 * bw, 0.47 * bw):
                        scope.box((wx + m_off, fy + sgn_y * 0.245, 0.5 * (z_sp1 + z_gl1)),
                                  (0.026, 0.03, z_gl1 - z_sp1), p["mullion_silver"])
                else:
                    ww = pitch_x * 0.60
                    z_w0 = zf0 + 0.18 * fl_h
                    z_w1 = zf0 + 0.84 * fl_h
                    wh = z_w1 - z_w0
                    # 4-bar hollow window frame on hero SW face; sill + glass + muntin on rear NE face
                    scope.box((wx, fy + sgn_y * 0.06, z_w0 - 0.03), (ww + 0.12, 0.12, 0.055), p["res_trim"])
                    if is_hero_face:
                        scope.box((wx - 0.5 * ww, fy + sgn_y * 0.035, 0.5 * (z_w0 + z_w1)),
                                  (0.034, 0.07, wh), p["mullion_dark"])
                        scope.box((wx + 0.5 * ww, fy + sgn_y * 0.035, 0.5 * (z_w0 + z_w1)),
                                  (0.034, 0.07, wh), p["mullion_dark"])
                        scope.box((wx, fy + sgn_y * 0.035, z_w1 - 0.018),
                                  (ww + 0.036, 0.07, 0.036), p["mullion_dark"])
                    tint = p["fglass_res"][(fl * 2 + bx_i + rng.randrange(2)) % 6]
                    if is_hero_face and rng.random() < 0.24:
                        z_split = z_w0 + 0.52 * wh
                        _quad_y(scope, wx - 0.47 * ww, wx + 0.47 * ww, fy + sgn_y * 0.052,
                                z_w0, z_split, tint, face_south=face_s)
                        _quad_y(scope, wx - 0.47 * ww, wx + 0.47 * ww, fy + sgn_y * 0.055,
                                z_split, z_w1 - 0.03, p["linen_blind"], face_south=face_s)
                    else:
                        _quad_y(scope, wx - 0.47 * ww, wx + 0.47 * ww, fy + sgn_y * 0.052,
                                z_w0, z_w1 - 0.02, tint, face_south=face_s)
                    scope.box((wx, fy + sgn_y * 0.06, 0.5 * (z_w0 + z_w1)),
                              (0.028, 0.03, wh), p["mullion_dark"])
                    scope.box((wx, fy + sgn_y * 0.06, z_w0 + 0.68 * wh),
                              (0.94 * ww, 0.03, 0.024), p["mullion_dark"])
                    # Detailed 3D AC outdoor condenser unit on twin L-brackets + 3 louver ribs!
                    if is_hero_face and rng.random() < 0.52:
                        ac_x = wx + (0.5 * ww + 0.14) * (1.0 if (bx_i % 2 == 0) else -1.0)
                        if x0 + 0.30 < ac_x < x1 - 0.30:
                            scope.box((ac_x, fy + sgn_y * 0.11, z_w0 + 0.20), (0.34, 0.18, 0.24), p["ac_body"])
                            scope.box((ac_x - 0.05, fy + sgn_y * 0.205, z_w0 + 0.20), (0.16, 0.015, 0.17), p["ac_grille"])
                            for br_dx in (-0.12, 0.12):
                                scope.box((ac_x + br_dx, fy + sgn_y * 0.10, z_w0 + 0.065),
                                          (0.024, 0.20, 0.024), p["mullion_dark"])

    # East (+X) & West (-X) Gable Flanks (full 4-sided 3D hollow sash frames + AC units!)
    span_y = d - 0.90
    pitch_y = span_y / n_bays_y
    for face_e, fx, sgn_x in ((False, x0, -1.0), (True, x1, 1.0)):
        for by_i in range(n_bays_y):
            wy = (y0 + 0.45) + (by_i + 0.5) * pitch_y
            ww = pitch_y * 0.58
            for fl in range(n_floors):
                zf0 = base_h + fl * fl_h
                z_w0 = zf0 + 0.18 * fl_h
                z_w1 = zf0 + 0.84 * fl_h
                wh = z_w1 - z_w0
                scope.box((fx + sgn_x * 0.06, wy, z_w0 - 0.03), (0.12, ww + 0.12, 0.055), p["res_trim"])
                scope.box((fx + sgn_x * 0.035, wy - 0.5 * ww, 0.5 * (z_w0 + z_w1)),
                          (0.07, 0.034, wh), p["mullion_dark"])
                scope.box((fx + sgn_x * 0.035, wy + 0.5 * ww, 0.5 * (z_w0 + z_w1)),
                          (0.07, 0.034, wh), p["mullion_dark"])
                _quad_x(scope, fx + sgn_x * 0.052, wy - 0.47 * ww, wy + 0.47 * ww,
                        z_w0, z_w1 - 0.02, p["fglass_res"][(fl + by_i * 2) % 6], face_east=face_e)
                scope.box((fx + sgn_x * 0.06, wy, 0.5 * (z_w0 + z_w1)),
                          (0.03, 0.028, wh), p["mullion_dark"])
                if face_e and rng.random() < 0.42:
                    ac_y = wy + 0.5 * ww + 0.13
                    if ac_y < y1 - 0.25:
                        scope.box((fx + sgn_x * 0.11, ac_y, z_w0 + 0.20), (0.18, 0.32, 0.24), p["ac_body"])
                        scope.box((fx + sgn_x * 0.205, ac_y - 0.05, z_w0 + 0.20), (0.015, 0.15, 0.16), p["ac_grille"])


def _build_charcoal_curtain_wall_cube(scope, p, tx0, tx1, ty0, ty1, th=26.6):
    """Signature dark charcoal-grey curtain-wall mid-rise office cube above overpass (step_22 & step_28_f2!).

    Features the prominent central vertical silver spine seen in step_22 & step_28_f2, extruded
    T-profile silver mullions, 6-tone dark charcoal/sapphire IGU glass, occupied office slabs & troffers.
    """
    rng = Random(40488)
    tcx, tcy = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
    tw, td = tx1 - tx0, ty1 - ty0
    n_fl = 11
    fl_h = (th - 0.70) / n_fl
    room_d = 3.20

    # Rear solid core + 3.2 m deep occupied perimeter office rooms along NW (-X) & SW (-Y) faces
    scope.box((tx0 + room_d + 0.5 * (tw - room_d), ty0 + room_d + 0.5 * (td - room_d), 0.5 * th),
              (tw - room_d, td - room_d, th), p["charcoal_wall"])
    scope.box((tx0 + room_d, tcy, 0.5 * th), (0.22, td - 0.24, th - 0.2), p["interior_wall"])
    scope.box((tcx, ty0 + room_d, 0.5 * th), (tw - 0.24, 0.22, th - 0.2), p["interior_wall"])
    for fl in range(n_fl + 1):
        zf = min(th - 0.12, 0.20 + fl * fl_h)
        scope.box((tcx, tcy, zf), (tw - 0.22, td - 0.22, 0.16), p["interior_slab"])
        if fl < n_fl and fl % 2 == 1:
            scope.box((tx0 + 1.4, tcy, zf + fl_h - 0.20), (0.28, td - 2.4, 0.04), p["office_troffer"])
            scope.box((tcx, ty0 + 1.4, zf + fl_h - 0.20), (tw - 2.4, 0.28, 0.04), p["office_troffer"])

    n_bx = 10
    n_by = 10
    dx_m = tw / n_bx
    dy_m = td / n_by
    for fl in range(n_fl):
        z0 = 0.28 + fl * fl_h
        z_gl1 = z0 + fl_h - 0.36
        # Dark charcoal aluminum spandrels on all 4 sides
        scope.box((tcx, ty0 + 0.06, z_gl1 + 0.18), (tw, 0.12, 0.36), p["charcoal_spandrel"])
        scope.box((tx0 + 0.06, tcy, z_gl1 + 0.18), (0.12, td, 0.36), p["charcoal_spandrel"])
        scope.box((tcx, ty1 - 0.06, z_gl1 + 0.18), (tw, 0.12, 0.36), p["charcoal_spandrel"])
        scope.box((tx1 - 0.06, tcy, z_gl1 + 0.18), (0.12, td, 0.36), p["charcoal_spandrel"])

        for i in range(n_bx):
            xa = tx0 + i * dx_m + 0.035
            xb = tx0 + (i + 1) * dx_m - 0.035
            _quad_y(scope, xa, xb, ty0 + 0.08, z0, z_gl1, p["igu_charcoal"][(fl * 2 + i) % 6], face_south=True)
            _quad_y(scope, xa, xb, ty1 + 0.03, z0, z_gl1, p["fglass_res"][(fl + i) % 6], face_south=False)
            if rng.random() < 0.22:
                drop = (z_gl1 - z0) * rng.uniform(0.35, 0.72)
                _quad_y(scope, xa + 0.02, xb - 0.02, ty0 + 0.24, z_gl1 - drop, z_gl1, p["office_blind"], face_south=True)
        for j in range(n_by):
            ya = ty0 + j * dy_m + 0.035
            yb = ty0 + (j + 1) * dy_m - 0.035
            _quad_x(scope, tx0 + 0.08, ya, yb, z0, z_gl1, p["igu_charcoal"][(fl * 3 + j) % 6], face_east=False)
            _quad_x(scope, tx1 + 0.03, ya, yb, z0, z_gl1, p["fglass_res"][(fl + j) % 6], face_east=True)
            if rng.random() < 0.22:
                drop = (z_gl1 - z0) * rng.uniform(0.35, 0.72)
                _quad_x(scope, tx0 + 0.24, ya + 0.02, yb - 0.02, z_gl1 - drop, z_gl1, p["office_blind"], face_east=False)

    # Extruded T-profile silver mullions + prominent central vertical silver spine (step_22 & step_28_f2!)
    for i in range(n_bx + 1):
        mx = tx0 + i * dx_m
        is_spine = (i == n_bx // 2)
        mw = 0.22 if is_spine else 0.052
        md = 0.24 if is_spine else 0.11
        scope.box((mx, ty0 + 0.01, 0.5 * (th + (0.45 if is_spine else 0.0))),
                  (mw, md, th + (0.45 if is_spine else 0.0)), p["mullion_silver"])
    for j in range(n_by + 1):
        my = ty0 + j * dy_m
        is_spine = (j == n_by // 2)
        mw = 0.22 if is_spine else 0.052
        md = 0.24 if is_spine else 0.11
        scope.box((tx0 + 0.01, my, 0.5 * (th + (0.45 if is_spine else 0.0))),
                  (md, mw, th + (0.45 if is_spine else 0.0)), p["mullion_silver"])

    scope.box((tcx, tcy, th + 0.18), (tw + 0.18, td + 0.18, 0.36), p["charcoal_spandrel"])
    scope.box((tcx, tcy, th + 0.40), (tw + 0.26, td + 0.26, 0.09), p["mullion_silver"])
    scope.box((tcx, tcy, th + 0.85), (tw * 0.46, td * 0.44, 0.85), p["charcoal_wall"])


def _articulated_urban_block_4sided(scope, p, x0, x1, y0, y1, h, wall_k, trim_k, seed=0):
    """Full 4-sided zgc-grade urban commercial/office block with muntins, sills, 6-tone glass & penthouse."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.18), (w + 0.16, d + 0.16, 0.36), p["plinth"])
    scope.box((cx, cy, h + 0.14), (w + 0.24, d + 0.24, 0.28), p[trim_k])
    pw, pd = min(6.4, w * 0.42), min(6.0, d * 0.40)
    scope.box((cx + 0.06 * w, cy + 0.05 * d, h + 0.90), (pw, pd, 1.15), p[wall_k])
    scope.box((cx + 0.06 * w, cy + 0.05 * d, h + 1.54), (pw + 0.18, pd + 0.18, 0.12), p[trim_k])

    fl_pitch = 2.75
    n_fl = max(2, int((h - 0.85) // fl_pitch))

    n_bx = max(2, int(w // 3.4))
    step_x = w / n_bx
    for face_s, fy, sgn_y in ((True, y0, -1.0), (False, y1, 1.0)):
        for kb in range(n_bx):
            wx = x0 + (kb + 0.5) * step_x
            scope.box((wx - 0.5 * step_x, fy + sgn_y * 0.05, 0.5 * h), (0.22, 0.10, h), p[trim_k])
            for fl in range(n_fl):
                wz0 = 0.90 + fl * fl_pitch
                if wz0 + 1.60 < h - 0.26:
                    ww = step_x * 0.60
                    scope.box((wx, fy + sgn_y * 0.035, wz0 + 0.78), (ww + 0.08, 0.07, 1.58), p["mullion_dark"])
                    scope.box((wx, fy + sgn_y * 0.07, wz0 - 0.04), (ww + 0.18, 0.14, 0.08), p[trim_k])
                    _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn_y * 0.08,
                            wz0 + 0.03, wz0 + 1.52, p["fglass_res"][(kb + fl + rng.randrange(2)) % 6], face_south=face_s)
                    scope.box((wx, fy + sgn_y * 0.09, wz0 + 0.78), (0.04, 0.035, 1.50), p["mullion_dark"])

    n_by = max(2, int(d // 3.4))
    step_y = d / n_by
    for face_e, fx, sgn_x in ((False, x0, -1.0), (True, x1, 1.0)):
        for kb in range(n_by):
            wy = y0 + (kb + 0.5) * step_y
            scope.box((fx + sgn_x * 0.05, wy - 0.5 * step_y, 0.5 * h), (0.10, 0.22, h), p[trim_k])
            for fl in range(n_fl):
                wz0 = 0.90 + fl * fl_pitch
                if wz0 + 1.60 < h - 0.26:
                    ww = step_y * 0.60
                    scope.box((fx + sgn_x * 0.035, wy, wz0 + 0.78), (0.07, ww + 0.08, 1.58), p["mullion_dark"])
                    scope.box((fx + sgn_x * 0.07, wy, wz0 - 0.04), (0.14, ww + 0.18, 0.08), p[trim_k])
                    _quad_x(scope, fx + sgn_x * 0.08, wy - 0.5 * ww, wy + 0.5 * ww,
                            wz0 + 0.03, wz0 + 1.52, p["fglass_res"][(kb + fl + 2) % 6], face_east=face_e)
                    scope.box((fx + sgn_x * 0.09, wy, wz0 + 0.78), (0.035, 0.04, 1.50), p["mullion_dark"])


def _build_peripheral_skyline_and_context(root, p):
    """3 fine-scale 23F/20F/17F residential towers behind IKEA, charcoal office cube & open under-bridge vista."""
    scope = root

    # 1. HERO UPGRADE: Three Fine-Scale Stepped Cream Residential Towers Behind IKEA (step_22 / 28 / 30!)
    #    Calibrated so all 3 stepped twin-pediment crowns stay uncut inside 16:9 sky and step down L -> R!
    _stepped_beijing_residential_tower_4sided(
        scope, p, -30.5, -15.2, 70.2, 79.1, n_floors=23, fl_h=1.22, n_bays_x=12, n_bays_y=5, seed=101
    )
    _stepped_beijing_residential_tower_4sided(
        scope, p, -12.6, 1.2, 70.8, 79.1, n_floors=20, fl_h=1.20, n_bays_x=11, n_bays_y=5, seed=102
    )
    _stepped_beijing_residential_tower_4sided(
        scope, p, 3.4, 15.8, 71.4, 79.1, n_floors=17, fl_h=1.18, n_bays_x=10, n_bays_y=5, seed=103
    )

    # Additional NW residential context towers behind left trees (strictly inside [-145, -58] x [54, 78])
    _stepped_beijing_residential_tower_4sided(
        scope, p, -74.0, -58.5, 57.0, 75.5, n_floors=16, fl_h=1.55, n_bays_x=7, n_bays_y=4, seed=104
    )
    _stepped_beijing_residential_tower_4sided(
        scope, p, -106.0, -88.0, 55.0, 76.0, n_floors=16, fl_h=1.62, n_bays_x=7, n_bays_y=4, seed=105
    )

    # 2. Low Park/Compound Wall behind the White-Railed Curved Bike Ramp (lx in [11.0, 52.5], ly = 55.8, Z <= 2.95 m)
    #    ZERO cluttering mid-rise boxes behind the ramp (seeds 200..203 & 209 removed!) so wide open blue
    #    winter sky & @lead's winter pines/trees frame the white-railed curved ramp (SYQ_01_facade, step_22, step_28_f2)!
    scope.box((31.75, 55.8, 1.40), (41.5, 0.46, 2.80), p["park_wall"])
    scope.box((31.75, 55.8, 2.88), (41.7, 0.62, 0.15), p["res_trim"])
    for px_p in range(12, 53, 4):
        scope.box((float(px_p), 55.76, 1.46), (0.48, 0.62, 2.92), p["res_cream"])
        scope.box((float(px_p), 55.76, 3.00), (0.58, 0.72, 0.11), p["res_trim"])
    # Low Z=2.9 m rear retaining wall at ly=78.4 sealing ground plane below ramp deck without peeking above ramp
    scope.box((47.5, 78.4, 1.45), (61.0, 1.10, 2.90), p["park_wall"])
    scope.box((47.5, 77.82, 2.96), (61.2, 0.24, 0.14), p["res_trim"])

    # 3. Single Clean Dark Charcoal-Grey Silver-Spine Curtain-Wall Office Cube above Overpass (step_22 & step_28_f2!)
    #    Set compact & deeper (lx in [66.8, 77.8], ly in [58.8, 69.4], th = 23.4 m) with no left boxy annex!
    _build_charcoal_curtain_wall_cube(scope, p, 66.8, 77.8, 58.8, 69.4, th=23.4)

    # 4. OPEN UNDER-BRIDGE HIGHWAY DEPTH & VARIED 4-SIDED FAR HORIZON (step_22 & step_28_f2!):
    #    Keep ALL 4 carriageways ly in [-6.5, +43.5] 100% OPEN underneath 四元西桥!
    #    Replace the flat dark horizontal dist_haze bar at lx=90.35 with a low Z=0..1.18 m highway road-crest
    #    + concrete jersey parapet relief across the lanes, flanked on NE (ly >= 43.6) and SW (ly <= -7.2) by
    #    varied multi-height 4-sided articulated urban buildings so zero flat horizontal bar sits on the horizon!
    scope.box((90.25, 18.5, 0.42), (0.90, 50.8, 0.84), p["show_floor_aisle"])
    scope.box((90.02, 18.5, 1.02), (0.36, 50.8, 0.36), p["dist_barrier"])
    for py_jb in range(-6, 44, 3):
        scope.box((89.82, float(py_jb), 1.10), (0.12, 0.28, 0.52), p["res_trim"])

    # Varied multi-height 4-sided NE & SW roadside flank buildings beyond the bridge (strictly inside bounds!)
    _articulated_urban_block_4sided(scope, p, 83.2, 90.4, 43.8, 52.8, 6.6, "sand_office", "res_trim", seed=300)
    _articulated_urban_block_4sided(scope, p, 81.2, 90.4, 53.6, 63.8, 11.4, "cool_office", "res_trim", seed=301)
    _articulated_urban_block_4sided(scope, p, 80.4, 90.2, 64.6, 77.2, 14.8, "warm_brick", "res_trim", seed=302)
    _articulated_urban_block_4sided(scope, p, 82.0, 90.4, -15.8, -7.2, 7.4, "cool_office", "res_trim", seed=303)
    _articulated_urban_block_4sided(scope, p, 78.5, 90.4, -26.8, -16.4, 14.6, "sand_office", "res_trim", seed=304)

    # 6. 4-Sided SW Outer Ring-Road Context behind Cameras (ly in [-26.8, -13.2], lx in [-120.0, +50.5])
    sw_blocks = (
        (-118.0, -68.0, -26.8, -13.4, 17.2, "cool_office"),
        (-62.0, -12.0, -26.8, -13.4, 15.4, "sand_office"),
        (-5.0, 49.5, -26.8, -13.4, 18.2, "res_cream"),
    )
    for idx, (bx0, bx1, by0, by1, bh, wk) in enumerate(sw_blocks):
        _articulated_urban_block_4sided(scope, p, bx0, bx1, by0, by1, bh, wk, "res_trim", seed=350 + idx)


def build_landmark(ir, root):
    """Build all Wave-2 GTA-grade C04 syq-ikea IKEA megastore and Siyuanqiao urban skyline."""
    p = _palette(ir)
    _build_ikea_megabox(root, p)
    _build_peripheral_skyline_and_context(root, p)
