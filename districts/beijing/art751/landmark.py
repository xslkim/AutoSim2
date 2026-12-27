"""751 D·Park (C02 art751) — Wave-2 GTA / R72 / zgc 1920x1080@64 Landmark Architecture.

Implements:
1. True 1950s East-German power-plant running/Flemish-bond 3D clay brick masonry
   (0.234 x 0.053 m stretchers & 0.112 x 0.053 m headers on 0.065 m courses in 8
   weathered clay/kiln/soot/efflorescence tones over prominent pale lime-mortar joints
   砖墙灰缝 — zero wide horizontal plank stripes), 0.45 m grooved grey cement base
   plinth (水泥勒脚), projecting vertical soldier-course brick window sills (立砖出挑窗台),
   segmented pale-buff concrete pilasters & eaves with expansion seams & rain-drip stains.
2. Multi-pane black steel-sash factory windows (hollow perimeter frames, thin muntins,
   signature ART_02_closeup top vertical vent/security bars, 6-tone shimmering IGU glass)
   revealing a deep 10 m illuminated industrial turbine/crane workshop hall (twin yellow
   overhead bridge-crane girders + crab trolley + hoist hook, pitched steel roof trusses,
   high-bay dome pendant luminaires emit=2.15, worktables & loft partitions).
3. Authentic grey-brick BAZAAR fashion boutique pavilion (lx=29.18..38.8, step_10_f1!)
   split cleanly clear of @street's lx=28.5 lattice trestle & ly=5.85 inverted-U pipe
   rack, crowned by non-mirrored 3D white 'BAZAAR' letters, backlit red/white fashion
   magazine window posters (emit=0.68), warm boutique interior, plus the sleek matte-black
   round-cornered digital directory totem at (18.10, 4.45).
4. South 751 D·Park exhibition complex:
   - Tall asymmetric pitched warm-buff 3D running-bond brick A3 exhibition hall (lx=20.5..62.0)
     with recessed pilaster bays, upper steel clerestory windows, and blue 'A3' plaque.
   - 1F dark-charcoal wide-flange steel I-beam & 6-tone IGU glass colonnade backed by deep
     3.8 m warm-lit design showrooms (linear LED ceiling washes emit=1.85, track spots,
     sculptures, design boards) + giant 3D wide-flange I-beam '7 5 1' structural struts.
   - 2F cantilevered 6-tone IGU glass cube entrance atrium (lx=35.0..44.2) with occupied
     double-height lobby (open-riser steel/oak staircase, reception desk, suspended ring &
     linear luminaires emit=2.15, lounge seating & backlit exhibition wall).
5. East T-junction 3D-brick-pier compound wall & 3-dormer terracotta pitched-roof vista
   building, 36-segment 16-column X-braced 751 gasometer (79罐) with catwalks & spiral
   ladder, 32-seg banded power-plant smokestack with caged ladder, and full 4-sided 3D
   context industrial halls (sawtooth skylights, 6-tone glass, muntins, random blind drops).

All geometry stays strictly inside lx in [-124.8, +205.0], ly in [-80.0, +86.0].
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.80, metal=0.0, emit=0.0):
        return ir.mat(
            f"ART751_GTA_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # 8-tone 1950s East-German power-plant weathered clay brick + pale lime mortar (砖墙灰缝)
        "brick_main": make("brick_main", "#a3533f", rough=0.83),
        "brick_salmon": make("brick_salmon", "#bd6a52", rough=0.80),
        "brick_terracotta": make("brick_terracotta", "#af5c45", rough=0.82),
        "brick_ochre": make("brick_ochre", "#b77457", rough=0.81),
        "brick_dark": make("brick_dark", "#783a2b", rough=0.86),
        "brick_kiln": make("brick_kiln", "#592b20", rough=0.88),
        "brick_efflor": make("brick_efflor", "#bba090", rough=0.85),
        "brick_soot": make("brick_soot", "#4f2920", rough=0.89),
        "mortar_pale": make("mortar_pale", "#cfc7b7", rough=0.82),
        "mortar_shadow": make("mortar_shadow", "#693c2f", rough=0.88),
        "drip_stain": make("drip_stain", "#4b2e26", rough=0.88),
        # South A3 hall warm buff-terracotta brick & BAZAAR grey-blue brick (青灰砖)
        "brick_buff": make("brick_buff", "#ab7a63", rough=0.83),
        "brick_buff_lt": make("brick_buff_lt", "#bf8e76", rough=0.80),
        "brick_buff_dk": make("brick_buff_dk", "#8a5f4c", rough=0.85),
        "brick_buff_ochre": make("brick_buff_ochre", "#b88464", rough=0.82),
        "brick_grey": make("brick_grey", "#75736e", rough=0.84),
        "brick_grey_dk": make("brick_grey_dk", "#585753", rough=0.86),
        "brick_grey_lt": make("brick_grey_lt", "#918e87", rough=0.81),
        # Pale cream -> aged 1950s warm buff-ochre rendered concrete pilasters, cornices & portals
        "conc_cream": make("conc_cream", "#c7bca5", rough=0.81),
        "conc_cream_alt": make("conc_cream_alt", "#bcb097", rough=0.82),
        "conc_portal": make("conc_portal", "#dbd2c0", rough=0.75),
        "conc_weathered": make("conc_weathered", "#a1998c", rough=0.83),
        "conc_joint": make("conc_joint", "#57534d", rough=0.86),
        "wall_plaster": make("wall_plaster", "#c6c0b4", rough=0.81),
        "plinth": make("plinth", "#5a5854", "stone", rough=0.82),
        "roof_dark": make("roof_dark", "#444341", rough=0.85),
        "roof_terracotta": make("roof_terracotta", "#5e3630", rough=0.82),
        "vista_brick": make("vista_brick", "#834d42", rough=0.85),
        "vista_brick_dk": make("vista_brick_dk", "#6c3f36", rough=0.87),
        "vista_sash": make("vista_sash", "#b3ada0", rough=0.72),
        # Industrial steel frames, wide-flange I-beams, gasometer iron & yellow bridge crane
        "steel_black": make("steel_black", "#1d2024", "metal", rough=0.39, metal=0.56),
        "steel_charcoal": make("steel_charcoal", "#2b2f35", "metal", rough=0.43, metal=0.58),
        "num_gunmetal": make("num_gunmetal", "#525860", "metal", rough=0.33, metal=0.68),
        "num_web": make("num_web", "#353a40", "metal", rough=0.38, metal=0.62),
        "steel_rust": make("steel_rust", "#594136", "metal", rough=0.58, metal=0.44),
        "alu_brushed": make("alu_brushed", "#989fa6", "metal", rough=0.30, metal=0.72),
        "galv": make("galv", "#a2a8ac", "metal", rough=0.35, metal=0.70),
        "gasometer_iron": make("gasometer_iron", "#3d4247", "metal", rough=0.48, metal=0.54),
        "crane_yellow": make("crane_yellow", "#cc9229", "metal", rough=0.44, metal=0.38),
        "frame_white": make("frame_white", "#eceae3", "paint", rough=0.30, metal=0.05),
        # Signage, BAZAAR fashion posters & digital directory totem
        "plaque_blue": make("plaque_blue", "#23548c", "plain", rough=0.50),
        "sign_white": make("sign_white", "#f6f4ee", "plain", rough=0.34, emit=0.32),
        "bazaar_red_lit": make("bazaar_red_lit", "#c92228", "plain", rough=0.42, emit=0.68),
        "bazaar_white_lit": make("bazaar_white_lit", "#f5efe8", "plain", rough=0.38, emit=0.62),
        "bazaar_gold_lit": make("bazaar_gold_lit", "#e3a83b", "plain", rough=0.40, emit=0.58),
        "totem_black": make("totem_black", "#181a1d", "metal", rough=0.28, metal=0.45),
        "totem_screen": make("totem_screen", "#263340", "plain", rough=0.22, emit=0.36),
        "poster_red": make("poster_red", "#ad2428", "plain", rough=0.60),
        # Deep Occupied Workshop, Showroom & Atrium Interior Materials
        "gal_white": make("gal_white", "#eeece6", "plain", rough=0.64, emit=0.22),
        "gal_warm": make("gal_warm", "#e3dccf", "plain", rough=0.66, emit=0.20),
        "workshop_wall": make("workshop_wall", "#5c5750", "plain", rough=0.76, emit=0.08),
        "interior_dark": make("interior_dark", "#16191e", rough=0.85),
        "interior_floor": make("interior_floor", "#63605b", "plain", rough=0.56, emit=0.05),
        "oak_wood": make("oak_wood", "#a87b4f", "plain", rough=0.52, emit=0.08),
        "walnut_wood": make("walnut_wood", "#5e412b", "plain", rough=0.56),
        "linen_blind": make("linen_blind", "#d4cdbe", "plain", rough=0.74, emit=0.08),
        "art_cobalt": make("art_cobalt", "#295480", "plain", rough=0.56, emit=0.24),
        "art_crimson": make("art_crimson", "#bf362e", "plain", rough=0.56, emit=0.26),
        "art_amber": make("art_amber", "#de9f35", "plain", rough=0.54, emit=0.26),
        "art_jade": make("art_jade", "#2e786f", "plain", rough=0.56, emit=0.24),
        "plant_leaf": make("plant_leaf", "#2e572b", "leaf", rough=0.52),
        # Emissive industrial high-bay lamps, linear showroom washes & track spots
        "highbay_glow": make("highbay_glow", "#fff0cf", "plain", rough=0.24, emit=2.18),
        "showroom_wash": make("showroom_wash", "#faebd0", "plain", rough=0.34, emit=1.82),
        "spot_lens": make("spot_lens", "#fff3d6", "plain", rough=0.22, emit=2.25),
        "moody_wall": make("moody_wall", "#302e2c", "plain", rough=0.78, emit=0.03),
        "moody_brick": make("moody_brick", "#4d362e", "plain", rough=0.82, emit=0.03),
        "dark_blind": make("dark_blind", "#282b2e", "plain", rough=0.76),
        "photo_mono": make("photo_mono", "#cfc9be", "plain", rough=0.46, emit=0.42),
        "photo_sepia": make("photo_sepia", "#cca574", "plain", rough=0.46, emit=0.44),
    }

    # 6-tone deeper smoked architectural IGU glass for 1F 751 moody gallery colonnade
    p["show_glass"] = [
        make(f"show_glass_{i}", col, "glass", rough=rgh, metal=0.10)
        for i, (col, rgh) in enumerate((
            ("#4c616b", 0.072),
            ("#435761", 0.088),
            ("#526872", 0.078),
            ("#3d505a", 0.102),
            ("#485d66", 0.094),
            ("#394b54", 0.112),
        ))
    ]

    # 6-tone shimmering IGU transmissive glass (for North factory, BAZAAR & 2F glass cube)
    p["igu_glass"] = [
        make(f"igu_glass_{i}", col, "glass", rough=rgh, metal=0.07)
        for i, (col, rgh) in enumerate((
            ("#89a4ae", 0.068),
            ("#7893a0", 0.085),
            ("#93acb3", 0.076),
            ("#6f8a97", 0.102),
            ("#819ea6", 0.092),
            ("#67818e", 0.115),
        ))
    ]
    # 6-tone reflective facade_glass (for 40–210 m 4-sided context halls)
    p["facade_glass"] = [
        make(f"fglass_{i}", col, "facade_glass", rough=0.11 + 0.018 * i, metal=0.35)
        for i, col in enumerate((
            "#3c4c57", "#485a66", "#36454f", "#50636f", "#41545d", "#4b5e68"
        ))
    ]
    p["red_bricks"] = (
        p["brick_salmon"], p["brick_terracotta"], p["brick_ochre"], p["brick_dark"],
        p["brick_kiln"], p["brick_efflor"], p["brick_soot"], p["brick_main"],
    )
    p["buff_bricks"] = (
        p["brick_buff"], p["brick_buff_lt"], p["brick_buff_dk"],
        p["brick_buff_ochre"], p["brick_efflor"], p["brick_buff"],
    )
    p["grey_bricks"] = (
        p["brick_grey"], p["brick_grey_dk"], p["brick_grey_lt"], p["conc_weathered"],
    )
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


def _brick_masonry_y(scope, p, x0, x1, y_wall, wall_t, z0, z1, rng, *,
                     face_south=True, density=0.26, palette_key="red_bricks", base_mat_key="brick_main"):
    """True 1950s running/Flemish-bond 3D clay brick masonry on XZ wall with pale lime mortar (砖墙灰缝).

    Zero wide horizontal planks: every 3D relief unit is an authentic 0.234 x 0.053 m stretcher
    or 0.112 x 0.053 m header laid on staggered 0.065 m courses.
    """
    w = x1 - x0
    h = z1 - z0
    if w <= 0.02 or wall_t <= 0.02 or h <= 0.02:
        return
    cx = 0.5 * (x0 + x1)
    cy = y_wall + 0.5 * wall_t
    scope.box((cx, cy, 0.5 * (z0 + z1)), (w, wall_t, h), p[base_mat_key])

    y_face = y_wall if face_south else (y_wall + wall_t)
    sgn = -1.0 if face_south else 1.0
    tones = p[palette_key]

    course_h = 0.065
    brick_h = 0.053
    pitch_x = 0.252
    n_rows = max(1, int(h / course_h))
    for r in range(n_rows):
        zc = z0 + (r + 0.5) * course_h
        if zc + 0.03 > z1:
            break
        # Crisp pale lime-mortar bed joint every 2 brick courses (signature ART_02_closeup 砖墙灰缝!)
        if r % 2 == 1 and density > 0.06:
            m_mat = p["mortar_pale"] if (r % 4 == 1) else p["mortar_shadow"]
            scope.box((cx, y_face + sgn * 0.003, zc - 0.5 * course_h),
                      (w - 0.016, 0.006, 0.012), m_mat)

        stagger = 0.5 * pitch_x if (r % 2 == 1) else 0.0
        bx = x0 + 0.13 + stagger
        col_i = 0
        while bx < x1 - 0.05:
            if rng.random() < density:
                bw = 0.112 if ((r + col_i) % 5 == 0) else 0.234
                left = max(x0 + 0.008, bx - 0.5 * bw)
                right = min(x1 - 0.008, bx + 0.5 * bw)
                if right - left >= 0.065:
                    rel = rng.uniform(0.004, 0.0085)
                    t_mat = tones[rng.randrange(len(tones))]
                    if t_mat == p["brick_efflor"] and rng.random() < 0.62:
                        t_mat = tones[0]
                    scope.box((0.5 * (left + right), y_face + sgn * 0.5 * rel, zc),
                              (right - left, rel, brick_h), t_mat)
            bx += pitch_x
            col_i += 1


def _brick_masonry_x(scope, p, x_wall, wall_t, y0, y1, z0, z1, rng, *,
                     face_east=False, density=0.24, palette_key="buff_bricks", base_mat_key="brick_buff", base_box=True):
    """True 1950s running/Flemish-bond 3D brick masonry on YZ wall (0.234 x 0.053 m bricks)."""
    w = y1 - y0
    h = z1 - z0
    if w <= 0.02 or h <= 0.02:
        return
    cx = x_wall + 0.5 * wall_t
    cy = 0.5 * (y0 + y1)
    if base_box:
        scope.box((cx, cy, 0.5 * (z0 + z1)), (wall_t, w, h), p[base_mat_key])

    x_face = (x_wall + wall_t) if face_east else x_wall
    sgn = 1.0 if face_east else -1.0
    tones = p[palette_key]

    course_h = 0.065
    brick_h = 0.053
    pitch_y = 0.252
    n_rows = max(1, int(h / course_h))
    for r in range(n_rows):
        zc = z0 + (r + 0.5) * course_h
        if zc + 0.03 > z1:
            break
        if r % 2 == 1 and density > 0.06:
            m_mat = p["mortar_pale"] if (r % 6 == 1) else p["mortar_shadow"]
            scope.box((x_face + sgn * 0.003, cy, zc - 0.5 * course_h),
                      (0.006, w - 0.02, 0.011), m_mat)

        stagger = 0.5 * pitch_y if (r % 2 == 1) else 0.0
        by = y0 + 0.13 + stagger
        col_i = 0
        while by < y1 - 0.05:
            if rng.random() < density:
                bw = 0.112 if ((r + col_i) % 5 == 0) else 0.234
                lo = max(y0 + 0.008, by - 0.5 * bw)
                hi = min(y1 - 0.008, by + 0.5 * bw)
                if hi - lo >= 0.065:
                    rel = rng.uniform(0.004, 0.0085)
                    t_mat = tones[rng.randrange(len(tones))]
                    scope.box((x_face + sgn * 0.5 * rel, 0.5 * (lo + hi), zc),
                              (rel, hi - lo, brick_h), t_mat)
            by += pitch_y
            col_i += 1


def _industrial_steel_window_south(scope, p, x0, x1, y_wall, z0, z1, cols=3, rows=4, top_bars=False, seed_off=0):
    """Recessed multi-pane black steel-frame factory window with soldier-brick sill & 6-tone IGU glass."""
    w = x1 - x0
    h = z1 - z0
    cx = 0.5 * (x0 + x1)
    cz = 0.5 * (z0 + z1)
    y_glass = y_wall + 0.19

    # Brick reveal jambs, precast lintel & projecting vertical soldier-brick sill (立砖出挑窗台!)
    scope.box((x0 + 0.03, y_wall + 0.11, cz), (0.06, 0.22, h), p["brick_dark"])
    scope.box((x1 - 0.03, y_wall + 0.11, cz), (0.06, 0.22, h), p["brick_dark"])
    scope.box((cx, y_wall + 0.09, z1 + 0.04), (w + 0.12, 0.26, 0.10), p["conc_cream"])
    scope.box((cx, y_wall + 0.06, z0 - 0.025), (w + 0.10, 0.28, 0.05), p["conc_weathered"])
    n_sb = max(3, int(w / 0.145))
    sb_step = (w + 0.06) / n_sb
    for sb_i in range(n_sb):
        sbx = (x0 - 0.03) + (sb_i + 0.5) * sb_step
        scope.box((sbx, y_wall - 0.032, z0 - 0.085), (sb_step * 0.78, 0.095, 0.11),
                  p["brick_dark"] if (sb_i % 3) else p["brick_kiln"])

    # Individual per-pane 6-tone shimmering transmissive IGU glass lites (zero flat single-sheet mirror!)
    gx0, gx1 = x0 + 0.05, x1 - 0.05
    gz0, gz1 = z0 + 0.03, z1 - 0.04
    gw, gh = gx1 - gx0, gz1 - gz0
    for c_i in range(cols):
        pa = gx0 + gw * c_i / cols + 0.015
        pb = gx0 + gw * (c_i + 1) / cols - 0.015
        for r_i in range(rows):
            qa = gz0 + gh * r_i / rows + 0.015
            qb = gz0 + gh * (r_i + 1) / rows - 0.015
            t_idx = (seed_off + c_i * 2 + r_i * 3) % 6
            _quad_y(scope, pa, pb, y_glass, qa, qb, p["igu_glass"][t_idx], face_south=True)

    # Hollow black steel outer sash frame + thin multi-pane muntin grid (proud of glass at y_glass - 0.035)
    y_mull = y_glass - 0.035
    for c_i in range(cols + 1):
        mx = gx0 + gw * c_i / cols
        thick = 0.062 if c_i in (0, cols) else 0.038
        scope.box((mx, y_mull, cz), (thick, 0.068, h - 0.04), p["steel_black"])
    for r_i in range(rows + 1):
        mz = gz0 + gh * r_i / rows
        thick = 0.062 if r_i in (0, rows) else 0.038
        scope.box((cx, y_mull, mz), (w - 0.08, 0.068, thick), p["steel_black"])

    # Signature ART_02_closeup fine vertical security/ventilation bars in top sash row!
    if top_bars and rows >= 2:
        zt0 = gz0 + gh * (rows - 1) / rows
        zt1 = gz1
        n_bars = max(5, int(w / 0.115))
        for b_i in range(1, n_bars):
            bx = gx0 + gw * b_i / n_bars
            scope.box((bx, y_mull - 0.016, 0.5 * (zt0 + zt1)), (0.016, 0.024, zt1 - zt0), p["steel_black"])


def _track_spotlight_bar(scope, p, x0, y0, x1, y1, z_rail, n_spots=4, aim_dy=0.14):
    """Gallery ceiling track rail with aimed black cylindrical spotlight cans & warm glowing lenses."""
    scope.beam((x0, y0, z_rail), (x1, y1, z_rail), 0.045, 0.045, p["steel_black"])
    for k in range(n_spots):
        t = (k + 0.5) / n_spots
        sx = x0 + (x1 - x0) * t
        sy = y0 + (y1 - y0) * t
        scope.cylinder((sx, sy, z_rail), (sx, sy, z_rail - 0.10), 0.014, p["steel_black"], segments=8)
        tx = sx + (0.07 if (k % 2 == 0) else -0.07)
        ty = sy + aim_dy
        tz = z_rail - 0.34
        scope.cylinder((sx, sy, z_rail - 0.10), (tx, ty, tz), 0.044, p["steel_black"], segments=12)
        scope.cylinder((tx, ty, tz), (tx, ty + 0.01 * (1 if aim_dy >= 0 else -1), tz - 0.012),
                       0.036, p["spot_lens"], segments=12)


def _build_north_brick_factory_and_bazaar(root, p):
    """North 1950s power-plant red-brick factory hall, deep lit crane hall, BAZAAR pavilion & totem."""
    rng = Random(75101)
    scope = root
    y_s = 8.80
    y_n = 30.00
    wall_t = 0.40

    # =========================================================================
    # 1. DEEP 10m ILLUMINATED INDUSTRIAL TURBINE / BRIDGE-CRANE WORKSHOP HALL (ly in [9.22, 29.8])
    # =========================================================================
    scope.box((45.0, 19.5, 0.10), (133.6, 20.6, 0.20), p["interior_floor"])
    scope.box((45.0, y_n - 0.22, 4.70), (134.0, 0.44, 9.40), p["brick_dark"])
    scope.box((-21.78, 19.4, 4.50), (0.44, 21.2, 9.00), p["brick_main"])
    scope.box((111.78, 19.4, 4.70), (0.44, 21.2, 9.40), p["brick_main"])
    # Warm-lit industrial interior back wall at ly = 18.8 (10.0 m deep behind windows!)
    scope.box((45.0, 18.8, 4.65), (132.0, 0.26, 9.10), p["workshop_wall"])
    scope.box((45.0, 14.0, 9.05), (132.0, 9.60, 0.20), p["interior_dark"])

    # Twin Yellow Overhead Industrial Bridge-Crane Runway Girders + Crab Trolley + Hoist Hook!
    scope.box((32.0, 11.35, 6.45), (108.0, 0.34, 0.56), p["crane_yellow"])
    scope.box((32.0, 16.95, 6.45), (108.0, 0.34, 0.56), p["crane_yellow"])
    # Travelling bridge crane span & hoist trolley centered at lx = 26.5 (directly visible in Main & Offset!)
    for cy_br in (13.4, 14.8):
        scope.beam((25.2, 11.35, 6.82), (25.2, 16.95, 6.82), 0.32, 0.44, p["crane_yellow"])
        scope.beam((26.8, 11.35, 6.82), (26.8, 16.95, 6.82), 0.32, 0.44, p["crane_yellow"])
    scope.box((26.0, 13.6, 7.18), (1.85, 1.55, 0.46), p["steel_charcoal"])
    scope.cylinder((26.0, 13.6, 4.10), (26.0, 13.6, 6.95), 0.032, p["steel_black"], segments=8)
    scope.box((26.0, 13.6, 3.92), (0.36, 0.24, 0.40), p["crane_yellow"])

    # Interior riveted steel H-columns, pitched roof trusses, workbenches & glowing high-bay dome lamps!
    for cx_col in range(-15, 108, 13):
        fx_c = float(cx_col)
        scope.box((fx_c, 11.55, 4.40), (0.38, 0.42, 8.60), p["steel_charcoal"])
        scope.beam((fx_c, 9.40, 8.05), (fx_c, 18.60, 8.85), 0.18, 0.24, p["steel_charcoal"])
        scope.beam((fx_c, 9.40, 7.45), (fx_c, 18.60, 7.45), 0.09, 0.09, p["steel_black"])
        # Industrial high-bay dome pendant luminaire + warm workshop ceiling wash
        lx_lamp = fx_c + 3.25
        scope.cylinder((lx_lamp, 12.6, 7.75), (lx_lamp, 12.6, 8.65), 0.02, p["steel_black"], segments=6)
        scope.cylinder((lx_lamp, 12.6, 7.75), (lx_lamp, 12.6, 7.48), 0.14, p["alu_brushed"], segments=14, r2=0.34)
        scope.cylinder((lx_lamp, 12.6, 7.44), (lx_lamp, 12.6, 7.48), 0.28, p["highbay_glow"], segments=14)
        scope.box((fx_c + 6.2, 13.4, 8.15), (3.40, 0.36, 0.05), p["showroom_wash"])
        # Occupied workshop / adaptive-reuse studio tables & colorful exhibition panels inside hall
        if -10 <= cx_col <= 65:
            scope.box((fx_c + 3.2, 12.2, 0.94), (2.60, 1.15, 0.08), p["oak_wood"])
            scope.box((fx_c + 3.2, 12.2, 0.54), (2.30, 0.95, 0.72), p["steel_charcoal"])
            scope.box((fx_c + 3.2, 18.55, 2.65), (2.80, 0.08, 2.10),
                      p[("art_amber", "art_crimson", "art_cobalt", "art_jade")[(cx_col + 15) // 13 % 4]])

    # =========================================================================
    # 2A. WESTERN PILASTER & CLERESTORY WING (lx in [-22.0, +27.65], eaves Z = 8.42, ridge Z = 10.32)
    # =========================================================================
    west_pilasters = (-21.75, -15.25, -8.75, -2.25, 3.35, 9.35, 15.35, 21.85, 27.65)
    # 0.45 m grooved grey cement base plinth (水泥勒脚), segmented pale-buff tie-beam, frieze & cornice
    scope.box((2.82, y_s + 0.20, 0.225), (49.65, 0.48, 0.45), p["plinth"])
    scope.box((2.82, y_s + 0.18, 5.60), (49.65, 0.46, 0.24), p["conc_cream"])
    scope.box((2.82, y_s + 0.17, 7.86), (49.65, 0.48, 0.64), p["conc_cream"])
    scope.box((2.82, y_s + 0.02, 8.30), (49.85, 0.78, 0.24), p["conc_weathered"])
    for jx_w in range(-18, 27, 4):
        scope.box((float(jx_w), y_s - 0.05, 5.58), (0.02, 0.04, 0.26), p["conc_joint"])
        scope.box((float(jx_w), y_s - 0.008, 5.32), (0.09, 0.012, 0.24), p["drip_stain"])
        scope.box((float(jx_w) + 1.1, y_s - 0.054, 7.98), (0.11, 0.014, 0.34), p["drip_stain"])

    scope.quad((-22.05, y_s - 0.16, 8.42), (27.65, y_s - 0.16, 8.42),
               (27.65, 19.40, 10.32), (-22.05, 19.40, 10.32), p["roof_dark"])
    scope.quad((27.65, y_n + 0.16, 8.42), (-22.05, y_n + 0.16, 8.42),
               (-22.05, 19.40, 10.32), (27.65, 19.40, 10.32), p["roof_dark"])
    scope.poly3d(((-22.0, y_s, 8.42), (-22.0, 19.40, 10.32), (-22.0, y_n, 8.42)), p["brick_dark"])

    for idx in range(len(west_pilasters) - 1):
        px0 = west_pilasters[idx]
        px1 = west_pilasters[idx + 1]
        b0, b1 = px0 + 0.27, px1 - 0.27
        bw = b1 - b0
        dens = 0.28 if px1 > -4.0 else 0.12

        # Aged 1950s warm buff-ochre plastered concrete pilaster with plinth shoe & eave drip streak
        scope.box((px0, y_s + 0.13, 4.33), (0.54, 0.54, 7.78),
                  p["conc_cream"] if (idx % 2 == 0) else p["conc_cream_alt"])
        scope.box((px0, y_s + 0.10, 0.24), (0.60, 0.60, 0.48), p["plinth"])
        scope.box((px0, y_s - 0.145, 7.92), (0.26, 0.014, 0.42), p["drip_stain"])
        scope.box((px0, y_s - 0.145, 5.36), (0.22, 0.014, 0.30), p["drip_stain"])

        # Upper clerestory horizontal strip window (Z = 5.92..7.36) framed by true 3D red brick
        _brick_masonry_y(scope, p, b0, b1, y_s, wall_t, 5.72, 5.92, rng, density=dens * 0.7)
        _brick_masonry_y(scope, p, b0, b0 + 0.42, y_s, wall_t, 5.92, 7.54, rng, density=dens * 0.7)
        _brick_masonry_y(scope, p, b1 - 0.42, b1, y_s, wall_t, 5.92, 7.54, rng, density=dens * 0.7)
        _brick_masonry_y(scope, p, b0 + 0.42, b1 - 0.42, y_s, wall_t, 7.36, 7.54, rng, density=dens * 0.7)
        _industrial_steel_window_south(scope, p, b0 + 0.42, b1 - 0.42, y_s, 5.92, 7.36,
                                       cols=4, rows=2, seed_off=idx * 3)

        if idx == 6:
            # BAY [15.35..21.85] -> Left steel window + Unobstructed Pale-Concrete Portal Door at lx = 19.60!
            _brick_masonry_y(scope, p, b0, 18.28, y_s, wall_t, 0.45, 1.35, rng, density=dens)
            _brick_masonry_y(scope, p, b0, 16.00, y_s, wall_t, 1.35, 4.68, rng, density=dens)
            _brick_masonry_y(scope, p, 17.90, 18.42, y_s, wall_t, 1.35, 4.68, rng, density=dens)
            _industrial_steel_window_south(scope, p, 16.00, 17.90, y_s, 1.35, 4.68,
                                           cols=2, rows=4, top_bars=True, seed_off=19)
            _brick_masonry_y(scope, p, b0, b1, y_s, wall_t, 4.68, 5.48, rng, density=dens)
            _brick_masonry_y(scope, p, 20.78, b1, y_s, wall_t, 0.45, 4.68, rng, density=dens)

            # Projecting Pale-Concrete Framed Portal Door centered at lx = 19.60 (step_6_seed & step_10_f1!)
            scope.box((18.60, y_s - 0.02, 1.94), (0.36, 0.68, 3.60), p["conc_portal"])
            scope.box((20.60, y_s - 0.02, 1.94), (0.36, 0.68, 3.60), p["conc_portal"])
            scope.box((19.60, y_s - 0.03, 3.58), (2.44, 0.72, 0.34), p["conc_portal"])
            _quad_y(scope, 18.80, 19.57, y_s + 0.22, 0.96, 3.40, p["igu_glass"][0], face_south=True)
            _quad_y(scope, 19.63, 20.40, y_s + 0.22, 0.96, 3.40, p["igu_glass"][2], face_south=True)
            scope.box((19.60, y_s + 0.19, 1.78), (0.08, 0.08, 3.24), p["steel_black"])
            scope.box((19.60, y_s + 0.19, 0.98), (1.62, 0.08, 0.10), p["steel_black"])
            scope.box((19.60, y_s + 0.21, 0.54), (1.62, 0.06, 0.82), p["steel_charcoal"])
            for hx_p in (19.48, 19.72):
                scope.cylinder((hx_p, y_s + 0.13, 1.05), (hx_p, y_s + 0.13, 1.48), 0.015, p["alu_brushed"], segments=8)
            _industrial_steel_window_south(scope, p, 18.48, 20.72, y_s, 3.78, 4.68, cols=3, rows=1, seed_off=21)
            scope.box((18.16, y_s - 0.015, 2.35), (0.28, 0.03, 0.38), p["plaque_blue"])

        elif idx == 7:
            # BAY [21.85..27.65] -> Unobstructed Workshop Double Door centered at lx = 23.85!
            _brick_masonry_y(scope, p, b0, 22.35, y_s, wall_t, 0.45, 4.72, rng, density=dens)
            _brick_masonry_y(scope, p, 25.35, b1, y_s, wall_t, 0.45, 1.35, rng, density=dens)
            _brick_masonry_y(scope, p, 25.35, 25.65, y_s, wall_t, 1.35, 4.72, rng, density=dens)
            _brick_masonry_y(scope, p, 26.95, b1, y_s, wall_t, 1.35, 4.72, rng, density=dens)
            _industrial_steel_window_south(scope, p, 25.65, 26.95, y_s, 1.35, 4.68,
                                           cols=2, rows=4, top_bars=True, seed_off=25)
            _brick_masonry_y(scope, p, b0, b1, y_s, wall_t, 4.72, 5.48, rng, density=dens)

            scope.box((23.85, y_s + 0.14, 3.93), (3.16, 0.48, 0.16), p["conc_weathered"])
            scope.box((22.41, y_s + 0.16, 2.00), (0.12, 0.44, 3.72), p["steel_black"])
            scope.box((25.29, y_s + 0.16, 2.00), (0.12, 0.44, 3.72), p["steel_black"])
            scope.box((23.85, y_s + 0.22, 0.95), (2.78, 0.08, 1.60), p["steel_charcoal"])
            for k_d, (dx_a, dx_b) in enumerate(((22.48, 23.13), (23.19, 23.82), (23.88, 24.51), (24.57, 25.22))):
                _quad_y(scope, dx_a, dx_b, y_s + 0.22, 1.76, 3.84, p["igu_glass"][(k_d + 1) % 6], face_south=True)
            for dm_x in (23.16, 23.85, 24.54):
                scope.box((dm_x, y_s + 0.19, 2.00), (0.065, 0.08, 3.70), p["steel_black"])
            scope.box((23.85, y_s + 0.19, 2.80), (2.78, 0.08, 0.06), p["steel_black"])
            _industrial_steel_window_south(scope, p, 22.40, 25.30, y_s, 4.02, 4.72, cols=4, rows=1, seed_off=28)

        else:
            win_x0, win_x1 = b0 + 0.62, b1 - 0.62
            _brick_masonry_y(scope, p, b0, b1, y_s, wall_t, 0.45, 1.35, rng, density=dens)
            _brick_masonry_y(scope, p, b0, win_x0, y_s, wall_t, 1.35, 4.68, rng, density=dens)
            _brick_masonry_y(scope, p, win_x1, b1, y_s, wall_t, 1.35, 4.68, rng, density=dens)
            _brick_masonry_y(scope, p, b0, b1, y_s, wall_t, 4.68, 5.48, rng, density=dens)
            _industrial_steel_window_south(scope, p, win_x0, win_x1, y_s, 1.35, 4.68,
                                           cols=4 if bw > 4.8 else 3, rows=4, top_bars=True, seed_off=idx * 5)

    scope.box((27.65, y_s + 0.13, 4.65), (0.54, 0.54, 8.74), p["conc_cream"])

    # =========================================================================
    # 2B. CENTRAL & EASTERN FULL-HEIGHT WEATHERED RED-BRICK WING (lx in [27.65, 112.0], eaves Z = 9.40)
    # =========================================================================
    east_span = 112.0 - 27.65
    east_cx = 0.5 * (27.65 + 112.0)
    scope.box((east_cx, y_s + 0.20, 0.225), (east_span, 0.48, 0.45), p["plinth"])
    scope.box((east_cx, y_s + 0.12, 9.20), (east_span + 0.15, 0.56, 0.22), p["brick_dark"])
    scope.box((east_cx, y_s + 0.03, 9.39), (east_span + 0.30, 0.76, 0.18), p["conc_weathered"])
    scope.quad((27.65, y_s - 0.16, 9.48), (112.05, y_s - 0.16, 9.48),
               (112.05, 19.40, 11.02), (27.65, 19.40, 11.02), p["roof_dark"])
    scope.quad((112.05, y_n + 0.16, 9.48), (27.65, y_n + 0.16, 9.48),
               (27.65, 19.40, 11.02), (112.05, 19.40, 11.02), p["roof_dark"])
    scope.poly3d(((27.65, y_s, 9.48), (27.65, 19.40, 11.02), (27.65, y_n, 9.48)), p["brick_main"])
    scope.poly3d(((112.0, y_n, 9.48), (112.0, 19.40, 11.02), (112.0, y_s, 9.48)), p["brick_dark"])

    east_pilasters = [27.65 + 6.48 * k for k in range(14)]
    for idx in range(len(east_pilasters) - 1):
        px0 = east_pilasters[idx]
        px1 = east_pilasters[idx + 1]
        b0, b1 = px0 + 0.24, px1 - 0.24
        bcx = 0.5 * (b0 + b1)
        dens = 0.25 if px0 < 56.0 else (0.14 if px0 < 82.0 else 0.06)

        scope.box((px1, y_s + 0.14, 4.78), (0.48, 0.50, 8.68), p["brick_dark"])
        scope.box((px1, y_s + 0.08, 8.95), (0.56, 0.62, 0.38), p["conc_cream"])

        if idx == 2:
            # BAY [40.61..47.09] -> Second Staggered Workshop Doorway centered at lx = 43.85!
            _brick_masonry_y(scope, p, b0, 42.35, y_s, wall_t, 0.45, 9.10, rng, density=dens)
            _brick_masonry_y(scope, p, 45.35, b1, y_s, wall_t, 0.45, 9.10, rng, density=dens)
            _brick_masonry_y(scope, p, 42.35, 45.35, y_s, wall_t, 3.96, 4.45, rng, density=dens)
            _brick_masonry_y(scope, p, 42.35, 45.35, y_s, wall_t, 7.55, 9.10, rng, density=dens)
            scope.box((43.85, y_s + 0.14, 3.92), (3.12, 0.48, 0.16), p["conc_weathered"])
            scope.box((43.85, y_s + 0.22, 0.95), (2.82, 0.08, 1.60), p["steel_charcoal"])
            _quad_y(scope, 42.45, 43.82, y_s + 0.22, 1.76, 3.84, p["igu_glass"][1], face_south=True)
            _quad_y(scope, 43.88, 45.25, y_s + 0.22, 1.76, 3.84, p["igu_glass"][4], face_south=True)
            for dm_x in (42.42, 43.14, 43.85, 44.56, 45.28):
                scope.box((dm_x, y_s + 0.19, 2.00), (0.07, 0.08, 3.70), p["steel_black"])
            for wx_c in (42.98, 44.72):
                _brick_masonry_y(scope, p, wx_c - 0.85, wx_c - 0.52, y_s, wall_t, 4.45, 7.55, rng, density=dens)
                _industrial_steel_window_south(scope, p, wx_c - 0.52, wx_c + 0.52, y_s, 4.45, 7.55,
                                               cols=2, rows=4, top_bars=True, seed_off=33)
            _brick_masonry_y(scope, p, 43.50, 44.20, y_s, wall_t, 4.45, 7.55, rng, density=dens)
        else:
            w1_a, w1_b = bcx - 1.88, bcx - 0.80
            w2_a, w2_b = bcx + 0.80, bcx + 1.88
            _brick_masonry_y(scope, p, b0, b1, y_s, wall_t, 0.45, 1.32, rng, density=dens)
            _brick_masonry_y(scope, p, b0, b1, y_s, wall_t, 3.82, 4.42, rng, density=dens)
            _brick_masonry_y(scope, p, b0, b1, y_s, wall_t, 7.52, 9.10, rng, density=dens)
            for z_lo, z_hi in ((1.32, 3.82), (4.42, 7.52)):
                _brick_masonry_y(scope, p, b0, w1_a, y_s, wall_t, z_lo, z_hi, rng, density=dens)
                _brick_masonry_y(scope, p, w1_b, w2_a, y_s, wall_t, z_lo, z_hi, rng, density=dens)
                _brick_masonry_y(scope, p, w2_b, b1, y_s, wall_t, z_lo, z_hi, rng, density=dens)
            _industrial_steel_window_south(scope, p, w1_a, w1_b, y_s, 1.32, 3.82,
                                           cols=2, rows=3, top_bars=False, seed_off=idx * 2)
            _industrial_steel_window_south(scope, p, w2_a, w2_b, y_s, 1.32, 3.82,
                                           cols=2, rows=3, top_bars=False, seed_off=idx * 2 + 1)
            _industrial_steel_window_south(scope, p, w1_a, w1_b, y_s, 4.42, 7.52,
                                           cols=2, rows=4, top_bars=True, seed_off=idx * 2 + 3)
            _industrial_steel_window_south(scope, p, w2_a, w2_b, y_s, 4.42, 7.52,
                                           cols=2, rows=4, top_bars=True, seed_off=idx * 2 + 4)

    # =========================================================================
    # 3. SLEEK MATTE-BLACK DIGITAL DIRECTORY TOTEM AT (26.35, 4.35) (step_6_seed & step_10_f1!)
    #    Positioned right in front of grey-brick BAZAAR west flank, clear of silver minivan!
    # =========================================================================
    tx_tot, ty_tot = 26.35, 4.35
    scope.box((tx_tot, ty_tot, 0.24), (0.86, 0.28, 0.16), p["plinth"])
    scope.box((tx_tot, ty_tot, 1.24), (0.78, 0.22, 1.88), p["totem_black"])
    for sx_t in (-0.39, 0.39):
        scope.cylinder((tx_tot + sx_t, ty_tot, 0.30), (tx_tot + sx_t, ty_tot, 2.16), 0.045, p["totem_black"], segments=12)
    scope.cylinder((tx_tot - 0.39, ty_tot, 2.16), (tx_tot + 0.39, ty_tot, 2.16), 0.045, p["totem_black"], segments=12)
    _quad_y(scope, tx_tot - 0.32, tx_tot + 0.32, ty_tot - 0.115, 0.68, 1.94, p["totem_screen"], face_south=True)
    _quad_y(scope, tx_tot - 0.32, tx_tot + 0.32, ty_tot - 0.120, 0.68, 1.94, p["igu_glass"][0], face_south=True)
    _quad_x(scope, tx_tot - 0.438, ty_tot - 0.08, ty_tot + 0.08, 0.68, 1.94, p["totem_screen"], face_east=False)

    # =========================================================================
    # 4. AUTHENTIC GREY-BRICK 'BAZAAR' FASHION BOUTIQUE PAVILION (step_10_shot_1_c02_f1.png!)
    #    lx in [29.22, 35.15] (100% clear of lx=28.5 lattice trestle, lx=35.8 pipe elbow & ly=5.85 pipes!)
    # =========================================================================
    bx0, bx1 = 29.22, 35.15
    by0, by1 = 3.56, 5.34
    bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
    # Plinth & warm-lit boutique interior room (ly in [3.72, 5.32], Z = 0.16..3.38)
    scope.box((bcx, bcy, 0.14), (bx1 - bx0 + 0.08, by1 - by0 + 0.08, 0.28), p["plinth"])
    scope.box((bcx, bcy + 0.08, 0.26), (bx1 - bx0 - 0.12, by1 - by0 - 0.20, 0.08), p["interior_floor"])
    scope.box((bcx, by1 - 0.08, 1.84), (bx1 - bx0 - 0.16, 0.14, 3.12), p["gal_white"])
    scope.box((bcx, bcy, 3.38), (bx1 - bx0, by1 - by0, 0.14), p["steel_charcoal"])
    scope.box((bcx, bcy - 0.15, 3.28), (4.20, 0.30, 0.04), p["showroom_wash"])

    # Left & Right 3D Grey-Brick (青砖) Corner Piers + West Grey-Brick Return Wall (step_10_f1!)
    _brick_masonry_x(scope, p, bx0, 0.36, by0, by1, 0.28, 3.42, rng,
                     face_east=False, density=0.34, palette_key="grey_bricks", base_mat_key="brick_grey")
    _brick_masonry_y(scope, p, bx0, bx0 + 0.58, by0, 0.42, 0.28, 3.42, rng,
                     face_south=True, density=0.34, palette_key="grey_bricks", base_mat_key="brick_grey")
    _brick_masonry_y(scope, p, bx1 - 0.58, bx1, by0, 0.42, 0.28, 3.42, rng,
                     face_south=True, density=0.34, palette_key="grey_bricks", base_mat_key="brick_grey")

    # Projecting dark-steel storefront canopy & frieze + crisp 3D white 'BAZAAR' crown letters!
    scope.box((bcx, by0 + 0.35, 3.50), (bx1 - bx0 + 0.24, 2.50, 0.18), p["steel_black"])
    scope.box((bcx, by0 - 0.22, 3.36), (bx1 - bx0 + 0.16, 0.68, 0.10), p["steel_charcoal"])
    # Raised 3D white 'BAZAAR' letters atop the canopy brow (facing South -Y, local_yaw=0.0, zero mirroring!)
    scope.box((32.25, by0 - 0.18, 3.74), (2.76, 0.08, 0.46), p["steel_black"])
    scope.text_3d("BAZAAR", (32.25, by0 - 0.25, 3.75), 0.42, p["sign_white"],
                  local_yaw=0.0, max_width=2.55, bold=True, depth=0.045)

    # Recessed BAZAAR Storefront Glazing + Backlit Red/White Fashion Magazine Window Posters (step_10_f1!)
    # Left glazed boutique door (lx in [29.82, 30.86]) + 3 fashion magazine poster display bays (lx in [30.92, 34.54])
    _quad_y(scope, 29.84, 30.84, by0 + 0.16, 0.28, 3.24, p["igu_glass"][0], face_south=True)
    scope.box((30.34, by0 + 0.13, 1.76), (1.04, 0.07, 2.98), p["alu_brushed"] if False else p["steel_black"])
    _quad_y(scope, 29.88, 30.80, by0 + 0.17, 0.32, 3.18, p["igu_glass"][2], face_south=True)
    scope.cylinder((30.70, by0 + 0.09, 1.05), (30.70, by0 + 0.09, 1.55), 0.015, p["alu_brushed"], segments=8)

    poster_bays = (
        (30.96, 32.10, "bazaar_red_lit", "bazaar_white_lit", "时尚芭莎"),
        (32.16, 33.30, "bazaar_white_lit", "bazaar_red_lit", "BAZAAR"),
        (33.36, 34.50, "bazaar_red_lit", "bazaar_gold_lit", "DESIGN"),
    )
    for px_a, px_b, bg_m, fg_m, p_lbl in poster_bays:
        pcx = 0.5 * (px_a + px_b)
        _quad_y(scope, px_a, px_b, by0 + 0.15, 0.28, 3.24, p["igu_glass"][1], face_south=True)
        scope.box((px_a, by0 + 0.13, 1.76), (0.06, 0.08, 2.98), p["steel_black"])
        # Backlit magazine cover lightbox recessed 0.26 m behind storefront glass (zero coplanarity!)
        scope.box((pcx, by0 + 0.42, 1.82), (px_b - px_a - 0.10, 0.05, 2.68), p[bg_m])
        scope.box((pcx, by0 + 0.38, 1.65), (px_b - px_a - 0.28, 0.03, 1.45), p[fg_m])
        scope.text_3d(p_lbl, (pcx, by0 + 0.35, 2.82), 0.22, p["sign_white"],
                      local_yaw=0.0, max_width=px_b - px_a - 0.20, bold=True, depth=0.02)
    scope.box((34.53, by0 + 0.13, 1.76), (0.06, 0.08, 2.98), p["steel_black"])

    # East Grey-Brick & Red-Brick Display Wing east of pipe elbow (lx in [36.35, 39.85], ly in [3.75, 5.34], step_10_f1!)
    scope.box((38.10, 4.54, 0.14), (3.54, 1.62, 0.28), p["plinth"])
    _brick_masonry_y(scope, p, 36.35, 39.85, 3.75, 1.58, 0.28, 3.32, rng,
                     face_south=True, density=0.30, palette_key="grey_bricks", base_mat_key="brick_grey")
    scope.box((38.10, 4.54, 3.42), (3.68, 1.72, 0.20), p["conc_weathered"])
    # Recessed terracotta-brick inset display niches on south face (step_10_f1 behind yellow trike!)
    for nx_c in (37.25, 38.95):
        scope.box((nx_c, 3.73, 1.72), (1.05, 0.06, 2.45), p["brick_terracotta"])

    # Rear 3D Grey-Brick Utility/Substation Wing north of ly=5.85 pipe rack (lx in [29.35, 35.05], ly in [6.45, 8.80])
    # Clad on West & South faces in authentic 3D grey-brick masonry + dark-steel louver door + stepped cornice!
    scope.box((32.20, 7.62, 0.18), (5.76, 2.38, 0.36), p["plinth"])
    scope.box((32.20, 7.62, 2.02), (5.68, 2.32, 3.36), p["brick_grey"])
    _brick_masonry_x(scope, p, 29.35, 0.36, 6.45, 8.78, 0.36, 3.68, rng,
                     face_east=False, density=0.34, palette_key="grey_bricks", base_mat_key="brick_grey")
    _brick_masonry_y(scope, p, 29.35, 35.05, 6.45, 0.36, 0.36, 3.68, rng,
                     face_south=True, density=0.32, palette_key="grey_bricks", base_mat_key="brick_grey")
    # Recessed dark-steel double louver utility door & vent grille on West/South faces
    scope.box((29.31, 7.58, 1.65), (0.08, 1.24, 2.25), p["steel_black"])
    for lv_z in range(5):
        scope.box((29.26, 7.58, 0.95 + lv_z * 0.34), (0.04, 1.06, 0.08), p["steel_charcoal"])
    scope.box((31.20, 6.41, 1.65), (1.42, 0.08, 2.22), p["steel_black"])
    for lv_z in range(5):
        scope.box((31.20, 6.36, 0.95 + lv_z * 0.34), (1.22, 0.04, 0.08), p["steel_charcoal"])
    # Stepped precast concrete cornice cap
    scope.box((32.20, 7.62, 3.74), (5.84, 2.46, 0.14), p["brick_grey_dk"])
    scope.box((32.20, 7.60, 3.88), (5.96, 2.56, 0.16), p["conc_weathered"])


def _flanged_ibeam(scope, p0, p1, width, depth, mat_web, mat_flange):
    """True 3D wide-flange steel I-beam (web + twin flanges) between p0 and p1."""
    scope.beam(p0, p1, width * 0.34, depth * 0.88, mat_web)
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    # Offset flanges slightly along Y for beams in XZ plane
    for sy_f in (-0.42 * depth, 0.42 * depth):
        scope.beam((p0[0], p0[1] + sy_f, p0[2]), (p1[0], p1[1] + sy_f, p1[2]), width, depth * 0.18, mat_flange)


def _build_south_751_exhibition_complex(root, p):
    """South 751 D·Park warm-brick A3 hall, 1F dark steel '751' arcade & 2F glass cube entrance atrium."""
    rng = Random(75102)
    scope = root

    # =========================================================================
    # 1. TALL ASYMMETRIC PITCHED WARM-BRICK A3 EXHIBITION HALL (lx in [20.5, 62.0], ly in [-33.0, -10.8])
    #    True 3D running-bond warm-buff bricks (0.234 x 0.053 m — zero wide horizontal bars!)
    # =========================================================================
    x_w, x_e = 20.50, 62.00
    y_n_a3, y_ridge, y_s_a3 = -10.80, -21.50, -33.00
    z_n_a3, z_ridge, z_s_a3 = 9.80, 12.92, 12.28

    scope.box((0.5 * (x_w + x_e), 0.5 * (y_n_a3 + y_s_a3), 0.22),
              (x_e - x_w + 0.2, y_n_a3 - y_s_a3 + 0.2, 0.44), p["plinth"])

    # West (-X = 20.50) & East (+X = 62.00) asymmetric gable base polygons
    scope.quad((x_w, y_n_a3, 0.44), (x_w, y_ridge, 0.44), (x_w, y_ridge, z_ridge), (x_w, y_n_a3, z_n_a3), p["brick_buff"])
    scope.quad((x_w, y_ridge, 0.44), (x_w, y_s_a3, 0.44), (x_w, y_s_a3, z_s_a3), (x_w, y_ridge, z_ridge), p["brick_buff"])
    scope.quad((x_e, y_ridge, 0.44), (x_e, y_n_a3, 0.44), (x_e, y_n_a3, z_n_a3), (x_e, y_ridge, z_ridge), p["brick_buff_dk"])
    scope.quad((x_e, y_s_a3, 0.44), (x_e, y_ridge, 0.44), (x_e, y_ridge, z_ridge), (x_e, y_s_a3, z_s_a3), p["brick_buff_dk"])
    _quad_y(scope, x_w, x_e, y_n_a3, 0.44, z_n_a3, p["brick_buff"], face_south=False)
    _quad_y(scope, x_w, x_e, y_s_a3, 0.44, z_s_a3, p["brick_buff_dk"], face_south=True)
    # 3D warm-buff running-bond brick relief on North upper eave wall (ly = -10.80, Z = 4.5..9.7)
    _brick_masonry_y(scope, p, x_w, 54.0, y_n_a3 - 0.36, 0.36, 4.50, z_n_a3 - 0.12, rng,
                     face_south=False, density=0.18, palette_key="buff_bricks", base_mat_key="brick_buff")

    # True 2-slope pitched roof + segmented concrete gable parapet coping
    scope.quad((x_w, y_n_a3, z_n_a3), (x_w, y_ridge, z_ridge), (x_e, y_ridge, z_ridge), (x_e, y_n_a3, z_n_a3), p["roof_dark"])
    scope.quad((x_w, y_ridge, z_ridge), (x_w, y_s_a3, z_s_a3), (x_e, y_s_a3, z_s_a3), (x_e, y_ridge, z_ridge), p["roof_dark"])
    scope.beam((x_w + 0.10, y_n_a3 - 0.05, z_n_a3 + 0.09), (x_w + 0.10, y_ridge, z_ridge + 0.09), 0.54, 0.22, p["conc_weathered"])
    scope.beam((x_w + 0.10, y_ridge, z_ridge + 0.09), (x_w + 0.10, y_s_a3 + 0.05, z_s_a3 + 0.09), 0.54, 0.22, p["conc_weathered"])
    scope.box((0.5 * (x_w + x_e), y_n_a3 + 0.05, z_n_a3 + 0.08), (x_e - x_w + 0.2, 0.44, 0.20), p["conc_weathered"])

    def a3_roof_z(y_val):
        if y_val >= y_ridge:
            u_g = (y_n_a3 - y_val) / (y_n_a3 - y_ridge)
            return z_n_a3 + (z_ridge - z_n_a3) * u_g
        u_g = (y_ridge - y_val) / (y_ridge - y_s_a3)
        return z_ridge + (z_s_a3 - z_ridge) * u_g

    # Vertical recessed brick pilaster bays + true 0.234 x 0.053m 3D warm-buff bricks on West gable (lx = 20.50)!
    for py_pil in (-10.98, -14.6, -18.2, -21.5, -25.4, -29.2, -32.82):
        zp_top = a3_roof_z(py_pil) - 0.15
        scope.box((x_w - 0.04, py_pil, 0.5 * (0.44 + zp_top)), (0.08, 0.38, zp_top - 0.44), p["brick_buff_dk"])

    course_h = 0.065
    n_a3_rows = int((z_ridge - 0.55) / course_h)
    for r in range(n_a3_rows):
        zc = 0.50 + (r + 0.5) * course_h
        if r % 2 == 1 and zc < 12.6:
            # Subtle horizontal mortar groove across visible upper gable above Z=4.2
            if zc > 4.2:
                y_lo_m = y_s_a3 + 0.3 if zc <= z_s_a3 - 0.2 else (y_ridge - (y_ridge - y_s_a3) * max(0.0, (z_ridge - zc - 0.2) / (z_ridge - z_s_a3)))
                y_hi_m = y_n_a3 - 0.3 if zc <= z_n_a3 - 0.2 else (y_n_a3 - (y_n_a3 - y_ridge) * min(1.0, (zc + 0.2 - z_n_a3) / (z_ridge - z_n_a3)))
                if y_hi_m < y_lo_m:
                    y_lo_m, y_hi_m = y_hi_m, y_lo_m
                if y_hi_m - y_lo_m > 0.6:
                    scope.box((x_w - 0.003, 0.5 * (y_lo_m + y_hi_m), zc - 0.5 * course_h),
                              (0.006, y_hi_m - y_lo_m, 0.011), p["mortar_pale"])
        stagger = 0.126 if (r % 2 == 1) else 0.0
        by = y_s_a3 + 0.25 + stagger
        col_i = 0
        while by < y_n_a3 - 0.20:
            if zc + 0.25 < a3_roof_z(by) and (zc > 4.1 or by < -11.0) and rng.random() < 0.22:
                bw = 0.112 if ((r + col_i) % 5 == 0) else 0.234
                rel = rng.uniform(0.004, 0.0085)
                t_mat = p["buff_bricks"][rng.randrange(len(p["buff_bricks"]))]
                scope.box((x_w - 0.5 * rel, by, zc), (rel, bw, 0.053), t_mat)
            by += 0.252
            col_i += 1

    # Upper horizontal steel-sash clerestory windows on A3 West gable (step_14_r1 upper right!)
    for wy_cl in (-23.4, -27.3):
        scope.box((x_w - 0.03, wy_cl, 9.65), (0.10, 2.55, 1.38), p["steel_charcoal"])
        for ck_cl in range(3):
            ya_c = wy_cl - 1.18 + ck_cl * 0.80
            _quad_x(scope, x_w - 0.07, ya_c, ya_c + 0.72, 9.02, 10.28, p["facade_glass"][(ck_cl + 1) % 6], face_east=False)

    # Non-mirrored Blue "A3" Building Plaque on NW corner of West gable (lx=20.44, ly=-12.8, Z=9.4, local_yaw=-pi/2!)
    scope.box((20.45, -12.80, 9.40), (0.05, 0.84, 0.78), p["plaque_blue"])
    scope.text_3d("A3", (20.415, -12.80, 9.40), 0.41, p["sign_white"],
                  local_yaw=-math.pi / 2, max_width=0.68, bold=True, depth=0.026)

    # Lowered & set-back foreground-right 1.5F grey-brick studio wing (lx in [-14.0, +16.5], ly in [-25.0, -14.2], step_14_r1!)
    scope.box((1.25, -19.6, 3.10), (30.5, 10.8, 6.20), p["brick_grey"])
    _brick_masonry_y(scope, p, -14.0, 16.5, -14.56, 0.36, 0.40, 6.10, rng,
                     face_south=False, density=0.18, palette_key="grey_bricks", base_mat_key="brick_grey")
    scope.box((1.25, -19.5, 6.26), (30.9, 11.1, 0.22), p["conc_weathered"])
    for gx_fg in (-10.5, -5.0, 0.5, 6.0, 11.5):
        scope.box((gx_fg, -14.15, 3.55), (3.40, 0.14, 3.85), p["steel_charcoal"])
        for sub_g in range(3):
            _quad_y(scope, gx_fg - 1.58 + sub_g * 1.08, gx_fg - 0.58 + sub_g * 1.08, -14.07,
                    1.70, 5.38, p["facade_glass"][(sub_g + 2) % 6], face_south=False)

    # =========================================================================
    # 2. 1F DARK-CHARCOAL STEEL I-BEAM & SMOKED IGU GLASS GALLERY COLONNADE (lx in [-8.0, +35.0], ly in [-10.6, -6.6])
    #    Moody industrial adaptive-reuse design showrooms + Unmistakable Wide-Flange '7 5 1' Steel Struts!
    # =========================================================================
    y_arc_n = -6.60
    # Moody industrial gallery shell (dark charcoal soffit & exposed brick/charcoal back walls — zero toy white boxes!)
    scope.box((9.65, -8.70, 0.12), (35.1, 3.70, 0.24), p["interior_floor"])
    scope.box((9.65, -8.55, 4.18), (35.3, 4.10, 0.24), p["interior_dark"])
    scope.box((9.65, -10.45, 2.20), (35.1, 0.24, 4.00), p["moody_brick"])
    scope.box((-7.85, -8.60, 2.20), (0.24, 3.95, 4.00), p["steel_charcoal"])

    # Heavy dark-charcoal wide-flange steel roof fascia girder & cornice
    scope.box((13.50, y_arc_n + 0.04, 4.20), (43.2, 0.44, 0.34), p["steel_black"])
    scope.box((13.50, y_arc_n + 0.24, 4.35), (43.3, 0.10, 0.08), p["steel_charcoal"])
    scope.box((13.50, y_arc_n + 0.24, 4.05), (43.3, 0.10, 0.08), p["steel_charcoal"])
    scope.box((13.50, -8.60, 4.36), (43.0, 4.05, 0.08), p["roof_dark"])
    scope.box((9.60, y_arc_n + 0.02, 0.21), (35.2, 0.34, 0.14), p["plinth"])

    n_arc_bays = 10
    arc_x0 = -6.0
    arc_step = 33.2 / n_arc_bays
    for b in range(n_arc_bays + 1):
        col_x = arc_x0 + b * arc_step
        # Flanged steel H-column with bolted base shoe & top gusset
        scope.box((col_x, y_arc_n + 0.06, 2.10), (0.16, 0.28, 3.92), p["steel_charcoal"])
        scope.box((col_x, y_arc_n + 0.21, 2.10), (0.28, 0.05, 3.92), p["steel_black"])
        scope.box((col_x, y_arc_n - 0.09, 2.10), (0.28, 0.05, 3.92), p["steel_black"])
        scope.box((col_x, y_arc_n + 0.06, 0.22), (0.34, 0.36, 0.08), p["steel_black"])
        if b < n_arc_bays:
            gx0, gx1 = col_x + 0.15, col_x + arc_step - 0.15
            gm = 0.5 * (gx0 + gx1)
            # 4 individual shimmering deeper-smoked 6-tone IGU glass lites per gallery bay!
            _quad_y(scope, gx0, gm - 0.03, y_arc_n - 0.22, 0.28, 3.15, p["show_glass"][(b * 2) % 6], face_south=False)
            _quad_y(scope, gm + 0.03, gx1, y_arc_n - 0.22, 0.28, 3.15, p["show_glass"][(b * 2 + 1) % 6], face_south=False)
            _quad_y(scope, gx0, gm - 0.03, y_arc_n - 0.22, 3.21, 4.02, p["show_glass"][(b * 2 + 3) % 6], face_south=False)
            _quad_y(scope, gm + 0.03, gx1, y_arc_n - 0.22, 3.21, 4.02, p["show_glass"][(b * 2 + 4) % 6], face_south=False)
            scope.box((gm, y_arc_n - 0.18, 2.15), (0.06, 0.08, 3.74), p["steel_black"])
            scope.box((gm, y_arc_n - 0.18, 3.18), (gx1 - gx0, 0.08, 0.06), p["steel_black"])

            # Moody adaptive-reuse 751 showroom interior: dark partition + aimed track spots + varied installations!
            if b > 0 and b % 2 == 0:
                scope.box((col_x, -8.70, 2.15), (0.16, 3.40, 3.80), p["moody_wall"])
            _track_spotlight_bar(scope, p, gx0 + 0.35, -7.85, gx1 - 0.35, -7.85, 3.92, n_spots=2, aim_dy=-0.22)

            if b % 3 == 0:
                # Museum dark-walnut & black-steel vitrine case + warm backlit monochrome photography frame
                scope.box((gm, -10.26, 2.15), (1.75, 0.08, 1.35), p["steel_black"])
                scope.box((gm, -10.21, 2.15), (1.56, 0.04, 1.18), p["photo_mono"])
                scope.box((gm, -8.65, 0.62), (1.25, 0.68, 0.84), p["steel_charcoal"])
                scope.box((gm, -8.65, 1.06), (1.30, 0.72, 0.05), p["walnut_wood"])
                _quad_y(scope, gm - 0.58, gm + 0.58, -8.32, 1.09, 1.62, p["igu_glass"][1], face_south=False)
                scope.cylinder((gm - 0.22, -8.65, 1.09), (gm - 0.22, -8.65, 1.48), 0.11, p["alu_brushed"], segments=12)
            elif b % 3 == 1:
                # Industrial black-steel fashion garment rack + draped designer coats + sepia lightbox
                scope.box((gm, -10.26, 2.18), (1.45, 0.08, 1.48), p["steel_black"])
                scope.box((gm, -10.21, 2.18), (1.28, 0.04, 1.30), p["photo_sepia"])
                for rx_g in (gm - 0.78, gm + 0.78):
                    scope.cylinder((rx_g, -8.75, 0.22), (rx_g, -8.75, 1.82), 0.024, p["steel_black"], segments=8)
                scope.cylinder((gm - 0.80, -8.75, 1.80), (gm + 0.80, -8.75, 1.80), 0.024, p["alu_brushed"], segments=8)
                for gi_c in range(5):
                    gx_c = gm - 0.56 + gi_c * 0.28
                    scope.box((gx_c, -8.75, 1.24), (0.14, 0.46, 0.96),
                              p[("moody_wall", "brick_dark", "walnut_wood", "brick_grey_dk", "oak_wood")[gi_c]])
            else:
                # Industrial oak drafting table + dark stools + subtle warm cove wash on brick wall
                scope.box((gm, -10.24, 3.55), (1.95, 0.14, 0.04), p["showroom_wash"])
                scope.box((gm, -10.26, 2.10), (1.90, 0.07, 1.28), p["steel_black"])
                scope.box((gm, -10.21, 2.10), (1.72, 0.04, 1.12), p["photo_mono"])
                scope.box((gm, -8.70, 0.90), (1.85, 0.82, 0.07), p["oak_wood"])
                for lx_tb in (gm - 0.82, gm + 0.82):
                    scope.box((lx_tb, -8.70, 0.54), (0.07, 0.74, 0.68), p["steel_black"])

            # Partial dark charcoal architectural roller-blind drops on selected bays (ART_01_facade & step_14_r1!)
            if b in (1, 4, 7):
                bh_drop = (1.35, 0.95, 1.55)[b // 3]
                _quad_y(scope, gx0 + 0.05, gx1 - 0.05, y_arc_n - 0.34, 4.00 - bh_drop, 4.00,
                        p["dark_blind"], face_south=False)

            if b in (0, 2):
                _flanged_ibeam(scope, (col_x + 0.22, y_arc_n + 0.12, 0.26),
                               (col_x + arc_step - 0.22, y_arc_n + 0.12, 3.98),
                               0.18, 0.20, p["steel_charcoal"], p["steel_black"])

    # Signature Warm-Brick Bay (lx in [27.2, 35.0]): Brought forward to y=-7.06..y=-6.68 catching sky light,
    # fronted by bold 0.34m italic-slanted gunmetal-bronze wide-flange I-beam '7 5 1' struts at y=-6.46!
    scope.box((31.10, -8.84, 2.14), (7.80, 3.48, 4.04), p["brick_buff_dk"])
    _brick_masonry_y(scope, p, 27.20, 35.00, -7.10, 0.40, 0.20, 4.06, rng,
                     face_south=False, density=0.34, palette_key="buff_bricks", base_mat_key="brick_buff")
    yn_st = -6.46  # Proud in front of y=-6.70 brick face & catching bright sky speculars!
    # Reading left-to-right when facing the North facade (+Y normal): +X (left, '7') -> center ('5') -> -X (right, '1')!
    # Italic-slanted Digit "7" at lx in [32.70, 34.55]
    _flanged_ibeam(scope, (34.55, yn_st, 3.92), (32.75, yn_st, 3.92), 0.34, 0.32, p["num_web"], p["num_gunmetal"])
    _flanged_ibeam(scope, (32.88, yn_st, 3.92), (33.92, yn_st, 0.28), 0.34, 0.32, p["num_web"], p["num_gunmetal"])
    # Italic-slanted Digit "5" at lx in [30.25, 32.15]
    _flanged_ibeam(scope, (32.05, yn_st, 3.92), (30.35, yn_st, 3.92), 0.32, 0.30, p["num_web"], p["num_gunmetal"])
    _flanged_ibeam(scope, (32.05, yn_st, 3.92), (32.22, yn_st, 2.22), 0.32, 0.30, p["num_web"], p["num_gunmetal"])
    _flanged_ibeam(scope, (32.22, yn_st, 2.22), (30.48, yn_st, 2.22), 0.32, 0.30, p["num_web"], p["num_gunmetal"])
    _flanged_ibeam(scope, (30.48, yn_st, 2.22), (30.65, yn_st, 0.36), 0.32, 0.30, p["num_web"], p["num_gunmetal"])
    _flanged_ibeam(scope, (30.65, yn_st, 0.36), (32.35, yn_st, 0.36), 0.32, 0.30, p["num_web"], p["num_gunmetal"])
    # Italic-slanted Digit "1" at lx in [28.45, 29.15]
    _flanged_ibeam(scope, (28.92, yn_st, 3.96), (29.28, yn_st, 0.28), 0.34, 0.32, p["num_web"], p["num_gunmetal"])

    # =========================================================================
    # 3. 2F CANTILEVERED 6-TONE IGU GLASS CUBE ENTRANCE ATRIUM (lx in [35.0, 44.2], ly in [-10.6, -5.8], Z=0.15..7.68)
    # =========================================================================
    cx0, cx1 = 35.0, 44.2
    cy0, cy1 = -10.55, -5.80
    ccx, ccy = 0.5 * (cx0 + cx1), 0.5 * (cy0 + cy1)

    # Occupied 1F & 2F double-height atrium slabs, bright back wall, reception desk, staircase & glowing luminaires!
    scope.box((ccx, ccy, 0.14), (cx1 - cx0 - 0.16, cy1 - cy0 - 0.16, 0.20), p["interior_floor"])
    scope.box((cx0 + 3.1, ccy, 4.02), (5.8, cy1 - cy0 - 0.30, 0.24), p["interior_floor"])  # 2F mezzanine leaving double-height void!
    scope.box((ccx, ccy, 7.32), (cx1 - cx0 - 0.16, cy1 - cy0 - 0.16, 0.22), p["gal_white"])
    scope.box((ccx, cy0 + 0.16, 3.80), (cx1 - cx0 - 0.20, 0.24, 7.20), p["gal_white"])

    # Backlit 751 Design Plaza feature graphic wall + oak reception counter + open-riser staircase!
    scope.box((38.4, cy0 + 0.34, 2.25), (3.8, 0.06, 2.40), p["art_cobalt"])
    scope.box((38.4, cy0 + 0.34, 5.75), (3.8, 0.06, 2.10), p["art_amber"])
    scope.box((38.2, -8.40, 0.68), (2.40, 0.85, 0.96), p["gal_white"])
    scope.box((38.2, -8.40, 1.18), (2.52, 0.94, 0.06), p["oak_wood"])
    # Open-riser internal steel & oak stair climbing East side of glass cube (lx=40.6..43.4, Z=0.22..4.02)
    for st_i in range(12):
        tf = (st_i + 0.5) / 12.0
        scope.box((40.6 + tf * 2.6, -7.85, 0.24 + tf * 3.78), (0.32, 1.15, 0.055), p["oak_wood"])
    scope.beam((40.5, -7.28, 0.22), (43.3, -7.28, 4.02), 0.06, 0.15, p["steel_black"])
    scope.beam((40.5, -7.26, 1.10), (43.3, -7.26, 4.90), 0.04, 0.04, p["alu_brushed"])
    # Suspended glowing linear & ring luminaires inside glass cube (emit=1.82..2.18)
    for iz_g in (3.74, 7.12):
        scope.box((ccx, ccy + 0.35, iz_g), (6.4, 0.42, 0.05), p["showroom_wash"])
        scope.box((ccx, ccy - 0.95, iz_g), (6.4, 0.36, 0.05), p["highbay_glow"])
    for col_kx in (cx0 + 0.35, ccx, cx1 - 0.35):
        for col_ky in (cy0 + 0.5, cy1 - 0.35):
            scope.box((col_kx, col_ky, 3.75), (0.20, 0.20, 7.10), p["steel_charcoal"])

    scope.box((ccx, ccy, 7.52), (cx1 - cx0 + 0.18, cy1 - cy0 + 0.18, 0.34), p["steel_black"])
    scope.box((ccx, ccy, 0.19), (cx1 - cx0 + 0.04, cy1 - cy0 + 0.04, 0.10), p["plinth"])

    # Per-bay 6-tone shimmering IGU glass on West (-X), North (+Y), and East (+X) faces of 2F Glass Cube!
    for z_idx, (z_tier0, z_tier1) in enumerate(((0.25, 3.88), (4.16, 7.34))):
        for m_i in range(5):
            xa = cx0 + (cx1 - cx0) * m_i / 5.0 + 0.04
            xb = cx0 + (cx1 - cx0) * (m_i + 1) / 5.0 - 0.04
            _quad_y(scope, xa, xb, cy1 - 0.04, z_tier0, z_tier1,
                    p["igu_glass"][(m_i + z_idx * 2) % 6], face_south=False)
        for m_j in range(3):
            ya = cy0 + 0.10 + (cy1 - cy0 - 0.14) * m_j / 3.0 + 0.03
            yb = cy0 + 0.10 + (cy1 - cy0 - 0.14) * (m_j + 1) / 3.0 - 0.03
            _quad_x(scope, cx0 + 0.04, ya, yb, z_tier0, z_tier1,
                    p["igu_glass"][(m_j + z_idx * 3 + 1) % 6], face_east=False)
            _quad_x(scope, cx1 - 0.04, ya, yb, z_tier0, z_tier1,
                    p["igu_glass"][(m_j + z_idx * 3 + 4) % 6], face_east=True)

    scope.box((ccx, cy1 - 0.02, 4.02), (cx1 - cx0 + 0.06, 0.10, 0.28), p["steel_black"])
    scope.box((cx0 + 0.02, ccy, 4.02), (0.10, cy1 - cy0 + 0.06, 0.28), p["steel_black"])
    scope.box((cx1 - 0.02, ccy, 4.02), (0.10, cy1 - cy0 + 0.06, 0.28), p["steel_black"])
    for m_i in range(6):
        mx = cx0 + (cx1 - cx0) * m_i / 5.0
        scope.box((mx, cy1 - 0.02, 3.82), (0.075, 0.11, 7.16), p["steel_black"])
    for m_j in range(4):
        my = cy0 + (cy1 - cy0) * m_j / 3.0
        scope.box((cx0 + 0.02, my, 3.82), (0.11, 0.075, 7.16), p["steel_black"])
        scope.box((cx1 - 0.02, my, 3.82), (0.11, 0.075, 7.16), p["steel_black"])

    # East continuation of 1F dark steel & glass exhibition colonnade past Glass Cube (lx in [44.2, 62.0])
    scope.box((53.1, -8.60, 2.20), (17.8, 3.80, 4.05), p["brick_buff_dk"])
    scope.box((53.1, y_arc_n + 0.04, 4.20), (17.9, 0.44, 0.34), p["steel_black"])
    for kb_e in range(5):
        ex_c = 46.0 + kb_e * 3.55
        scope.box((ex_c - 1.75, y_arc_n + 0.06, 2.10), (0.20, 0.26, 3.92), p["steel_black"])
        _quad_y(scope, ex_c - 1.55, ex_c + 1.55, y_arc_n + 0.22, 0.35, 3.95,
                p["facade_glass"][(kb_e + 1) % 6], face_south=False)


def _context_industrial_hall_4sided(scope, p, x0, x1, y0, y1, h, wall_key, trim_key, seed=0, sawtooth=False):
    """Full 4-sided zgc-grade 751 industrial context hall with steel-sash muntins, 6-tone glass & sawtooth roof."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_key])
    scope.box((cx, cy, 0.18), (w + 0.22, d + 0.22, 0.36), p["plinth"])
    scope.box((cx, cy, h + 0.16), (w + 0.38, d + 0.38, 0.32), p[trim_key])
    scope.box((cx, cy, h + 0.44), (w - 0.16, d - 0.16, 0.26), p[wall_key])

    if sawtooth and w >= 24.0:
        n_teeth = min(6, max(3, int(w // 10.5)))
        t_span = (w - 4.0) / n_teeth
        sd_y = d * 0.72
        for ti in range(n_teeth):
            tx0 = x0 + 2.0 + ti * t_span
            tx1 = tx0 + 0.88 * t_span
            tz_pk = h + 2.10
            scope.quad((tx0, cy + 0.5 * sd_y, h + 0.50), (tx0, cy - 0.5 * sd_y, h + 0.50),
                       (tx1, cy - 0.5 * sd_y, tz_pk), (tx1, cy + 0.5 * sd_y, tz_pk), p["roof_dark"])
            _quad_x(scope, tx1, cy - 0.5 * sd_y, cy + 0.5 * sd_y, h + 0.50, tz_pk,
                    p["facade_glass"][ti % 6], face_east=True)
            for sy_g in (-1.0, 1.0):
                gy_t = cy + sy_g * 0.5 * sd_y
                pts_tri = ((tx0, gy_t, h + 0.50), (tx1, gy_t, tz_pk), (tx1, gy_t, h + 0.50))
                scope.poly3d(pts_tri if sy_g < 0 else tuple(reversed(pts_tri)), p[wall_key])
    else:
        pw, pd = min(10.0, w * 0.36), min(8.5, d * 0.34)
        px_c, py_c = cx + 0.10 * w, cy + 0.08 * d
        scope.box((px_c, py_c, h + 1.25), (pw, pd, 1.65), p["brick_grey_lt"])
        scope.box((px_c, py_c, h + 2.14), (pw + 0.24, pd + 0.24, 0.14), p["conc_weathered"])
        for lv in range(4):
            scope.box((px_c - 0.5 * pw - 0.04, py_c, h + 0.78 + lv * 0.30),
                      (0.08, pd * 0.65, 0.09), p["steel_charcoal"])

    n_fl = max(2, int(h // 3.70))
    n_bx = max(3, int(w // 5.2))
    step_x = w / n_bx
    for face_south, fy, sgn in ((True, y0, -1.0), (False, y1, 1.0)):
        for k in range(n_bx):
            wx = x0 + (k + 0.5) * step_x
            scope.box((wx - 0.5 * step_x, fy + sgn * 0.08, 0.5 * h), (0.28, 0.16, h), p[trim_key])
            for fl in range(n_fl):
                wz0 = 0.95 + fl * 3.62
                if wz0 + 2.05 < h - 0.35:
                    ww = step_x * 0.64
                    scope.box((wx, fy + sgn * 0.05, wz0 + 0.98), (ww + 0.12, 0.10, 1.98), p["steel_charcoal"])
                    scope.box((wx, fy + sgn * 0.09, wz0 - 0.04), (ww + 0.26, 0.18, 0.11), p["conc_weathered"])
                    tint = p["facade_glass"][(k + fl + rng.randrange(3)) % 6]
                    if rng.random() < 0.20:
                        drop = rng.uniform(0.45, 0.95)
                        _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn * 0.11,
                                wz0 + 0.04, wz0 + 1.92 - drop, tint, face_south=face_south)
                        _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn * 0.115,
                                wz0 + 1.92 - drop, wz0 + 1.92, p["linen_blind"], face_south=face_south)
                    else:
                        _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn * 0.11,
                                wz0 + 0.04, wz0 + 1.92, tint, face_south=face_south)
                    scope.box((wx, fy + sgn * 0.12, wz0 + 0.98), (0.05, 0.04, 1.88), p["steel_black"])
                    scope.box((wx, fy + sgn * 0.12, wz0 + 0.98), (ww, 0.04, 0.05), p["steel_black"])

    n_by = max(2, int(d // 5.2))
    step_y = d / n_by
    for face_east, fx, sgn in ((False, x0, -1.0), (True, x1, 1.0)):
        for k in range(n_by):
            wy = y0 + (k + 0.5) * step_y
            scope.box((fx + sgn * 0.08, wy - 0.5 * step_y, 0.5 * h), (0.16, 0.28, h), p[trim_key])
            for fl in range(n_fl):
                wz0 = 0.95 + fl * 3.62
                if wz0 + 2.05 < h - 0.35:
                    ww = step_y * 0.64
                    scope.box((fx + sgn * 0.05, wy, wz0 + 0.98), (0.10, ww + 0.12, 1.98), p["steel_charcoal"])
                    scope.box((fx + sgn * 0.09, wy, wz0 - 0.04), (0.18, ww + 0.26, 0.11), p["conc_weathered"])
                    tint = p["facade_glass"][(k + fl + 2 + rng.randrange(3)) % 6]
                    if rng.random() < 0.20:
                        drop = rng.uniform(0.45, 0.95)
                        _quad_x(scope, fx + sgn * 0.11, wy - 0.5 * ww, wy + 0.5 * ww,
                                wz0 + 0.04, wz0 + 1.92 - drop, tint, face_east=face_east)
                        _quad_x(scope, fx + sgn * 0.115, wy - 0.5 * ww, wy + 0.5 * ww,
                                wz0 + 1.92 - drop, wz0 + 1.92, p["linen_blind"], face_east=face_east)
                    else:
                        _quad_x(scope, fx + sgn * 0.11, wy - 0.5 * ww, wy + 0.5 * ww,
                                wz0 + 0.04, wz0 + 1.92, tint, face_east=face_east)
                    scope.box((fx + sgn * 0.12, wy, wz0 + 0.98), (0.04, 0.05, 1.88), p["steel_black"])
                    scope.box((fx + sgn * 0.12, wy, wz0 + 0.98), (0.04, ww, 0.05), p["steel_black"])


def _build_vista_gasometer_and_context(root, p):
    """East T-junction wall & 3-dormer vista building, 36-seg 751 gasometer, smokestack & 4-sided context."""
    rng = Random(75103)
    scope = root

    # 1. East T-Junction Perimeter Compound Wall (lx = 124.5, ly in [-22.0, +24.0], Z = 0.03..3.18)
    scope.box((124.60, 1.0, 0.36), (0.54, 46.0, 0.66), p["brick_grey_dk"])
    scope.box((124.60, 1.0, 1.86), (0.42, 46.0, 2.34), p["wall_plaster"])
    scope.box((124.60, 1.0, 3.12), (0.64, 46.2, 0.18), p["brick_grey_dk"])
    for py_p in range(-20, 25, 4):
        _brick_masonry_x(scope, p, 124.20, 0.64, float(py_p) - 0.26, float(py_p) + 0.26, 0.05, 3.12, rng,
                         face_east=False, density=0.35, palette_key="grey_bricks", base_mat_key="brick_grey")
        if py_p < 20:
            scope.box((124.37, float(py_p) + 2.0, 1.86), (0.06, 2.85, 1.55), p["conc_cream"])

    # 2. Weathered 1950s 3-Story Smoky-Terracotta Pitched-Roof Vista Hall with 3 Dormers (lx in [128.0, 148.5])
    bx0, bx1 = 128.0, 148.5
    by0, by1 = -11.5, 21.5
    bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
    scope.box((bcx, bcy, 5.35), (bx1 - bx0, by1 - by0, 10.70), p["vista_brick"])
    scope.box((bcx, bcy, 0.24), (bx1 - bx0 + 0.3, by1 - by0 + 0.3, 0.48), p["plinth"])
    # Weathered vertical brick pilaster bays & horizontal stone stringcourses on West vista facade
    for py_v in (-10.6, -5.9, -1.3, 3.3, 7.9, 12.5, 16.8, 20.8):
        scope.box((bx0 - 0.08, py_v, 5.35), (0.20, 0.38, 10.60), p["vista_brick_dk"])
    for sz_v in (4.35, 7.65):
        scope.box((bx0 - 0.09, bcy, sz_v), (0.22, by1 - by0 + 0.2, 0.18), p["conc_weathered"])
    scope.box((bcx, bcy, 10.78), (bx1 - bx0 + 0.6, by1 - by0 + 0.6, 0.28), p["conc_weathered"])
    scope.quad((bx0 - 0.3, by1 + 0.3, 10.90), (bx0 - 0.3, by0 - 0.3, 10.90),
               (bcx, by0 - 0.3, 13.35), (bcx, by1 + 0.3, 13.35), p["roof_terracotta"])
    scope.quad((bx1 + 0.3, by0 - 0.3, 10.90), (bx1 + 0.3, by1 + 0.3, 10.90),
               (bcx, by1 + 0.3, 13.35), (bcx, by0 - 0.3, 13.35), p["roof_terracotta"])
    scope.beam((bcx, by0 - 0.35, 13.38), (bcx, by1 + 0.35, 13.38), 0.32, 0.22, p["conc_weathered"])
    scope.poly3d(((bx0, by0, 10.90), (bx1, by0, 10.90), (bcx, by0, 13.35)), p["vista_brick"])
    scope.poly3d(((bx1, by1, 10.90), (bx0, by1, 10.90), (bcx, by1, 13.35)), p["vista_brick"])
    for dy_dorm in (-4.5, 4.5, 13.5):
        scope.box((bx0 + 1.4, dy_dorm, 11.65), (2.6, 2.9, 1.50), p["vista_brick_dk"])
        scope.poly3d(((bx0 + 0.08, dy_dorm + 1.55, 12.40), (bx0 + 0.08, dy_dorm - 1.55, 12.40),
                      (bx0 + 0.08, dy_dorm, 13.12)), p["vista_sash"])
        _quad_x(scope, bx0 + 0.04, dy_dorm - 0.80, dy_dorm + 0.80, 11.15, 12.28, p["facade_glass"][2], face_east=False)
        scope.box((bx0 + 0.02, dy_dorm, 11.72), (0.06, 0.06, 1.12), p["vista_sash"])

    for k_wy, wy in enumerate((-8.2, -3.6, 1.0, 5.6, 10.2, 14.8, 18.6)):
        for fl_idx, fl_z in enumerate((1.45, 4.75, 8.05)):
            scope.box((bx0 - 0.05, wy, fl_z + 0.82), (0.14, 1.88, 1.76), p["vista_sash"])
            scope.box((bx0 - 0.11, wy, fl_z - 0.08), (0.24, 2.02, 0.11), p["conc_weathered"])
            _quad_x(scope, bx0 - 0.13, wy - 0.78, wy + 0.78, fl_z + 0.06, fl_z + 1.58,
                    p["facade_glass"][(k_wy + fl_idx) % 6], face_east=False)
            scope.box((bx0 - 0.14, wy, fl_z + 0.82), (0.05, 0.05, 1.52), p["vista_sash"])
            scope.box((bx0 - 0.14, wy, fl_z + 0.82), (0.05, 1.56, 0.05), p["vista_sash"])

    # 3. Iconic 36-Segment 751 Cylindrical Steel-Frame Gasometer (79罐, lx=158.0, ly=+56.0, Z=0..29.2)
    gx, gy = 158.0, 56.0
    r_tank = 16.0
    r_frame = 17.35
    # 3 telescopic gasholder tank lifts + domed crown + top vent lantern
    scope.cylinder((gx, gy, 0.0), (gx, gy, 8.2), r_tank, p["gasometer_iron"], segments=36)
    scope.cylinder((gx, gy, 8.2), (gx, gy, 16.0), r_tank * 0.985, p["steel_charcoal"], segments=36)
    scope.cylinder((gx, gy, 16.0), (gx, gy, 23.2), r_tank * 0.97, p["gasometer_iron"], segments=36)
    scope.cylinder((gx, gy, 23.2), (gx, gy, 25.5), r_tank * 0.96, p["steel_rust"], segments=36, r2=4.0)
    scope.cylinder((gx, gy, 25.5), (gx, gy, 27.2), 2.2, p["steel_charcoal"], segments=18, r2=1.8)
    n_cols = 16
    ring_pts = [
        (gx + r_frame * math.cos(2.0 * math.pi * i / n_cols), gy + r_frame * math.sin(2.0 * math.pi * i / n_cols))
        for i in range(n_cols)
    ]
    for i in range(n_cols):
        cx_a, cy_a = ring_pts[i]
        cx_b, cy_b = ring_pts[(i + 1) % n_cols]
        scope.beam((cx_a, cy_a, 0.0), (cx_a, cy_a, 28.6), 0.44, 0.44, p["steel_charcoal"])
        for rz_lo, rz_hi in ((0.0, 7.2), (7.2, 14.4), (14.4, 21.6), (21.6, 28.4)):
            scope.beam((cx_a, cy_a, rz_hi), (cx_b, cy_b, rz_hi), 0.34, 0.38, p["steel_charcoal"])
            scope.beam((cx_a, cy_a, rz_hi + 1.05), (cx_b, cy_b, rz_hi + 1.05), 0.06, 0.06, p["galv"])  # catwalk handrail
            scope.beam((cx_a, cy_a, rz_lo + 0.3), (cx_b, cy_b, rz_hi - 0.2), 0.13, 0.13, p["steel_rust"])
            scope.beam((cx_b, cy_b, rz_lo + 0.3), (cx_a, cy_a, rz_hi - 0.2), 0.13, 0.13, p["steel_rust"])

    # 4. 32-Segment Industrial Thermal Power Smokestack with Warning Bands & Caged Ladder (lx=136.0, ly=+70.0)
    sx, sy = 136.0, 70.0
    scope.cylinder((sx, sy, 0.0), (sx, sy, 6.0), 2.85, p["brick_dark"], segments=32, r2=2.55)
    scope.cylinder((sx, sy, 6.0), (sx, sy, 31.0), 2.52, p["conc_weathered"], segments=32, r2=1.62)
    scope.cylinder((sx, sy, 31.0), (sx, sy, 34.2), 1.62, p["poster_red"], segments=32, r2=1.50)
    scope.cylinder((sx, sy, 34.2), (sx, sy, 37.5), 1.50, p["conc_cream"], segments=32, r2=1.38)
    for rz_s in (12.0, 18.0, 24.0, 30.0):
        rr_s = 2.52 - (2.52 - 1.62) * ((rz_s - 6.0) / 25.0) + 0.06
        scope.cylinder((sx, sy, rz_s - 0.10), (sx, sy, rz_s + 0.10), rr_s, p["steel_rust"], segments=32)
    for ldx in (-0.22, 0.22):
        scope.beam((sx - 2.58, sy + ldx, 5.0), (sx - 1.52, sy + ldx, 36.8), 0.04, 0.04, p["steel_rust"])

    # 5. Full 4-Sided Context Halls (strictly inside lx in [-124.5, +204.0], ly in [-78.0, +84.0]!)
    context_halls = (
        (65.0, 118.0, -34.0, -12.6, 10.4, "brick_buff", "conc_weathered", True),
        (128.0, 168.0, -48.0, -14.0, 11.8, "brick_grey", "conc_cream", False),
        (156.0, 203.0, -28.0, 32.0, 15.6, "brick_dark", "conc_weathered", True),
        (-65.0, -8.0, 36.0, 78.0, 12.2, "brick_grey", "conc_weathered", True),
        (2.0, 68.0, 36.0, 82.0, 13.8, "brick_main", "conc_cream", True),
        (74.0, 126.0, 36.0, 84.0, 11.6, "brick_buff_dk", "conc_weathered", False),
        (-68.0, 4.0, -68.0, -26.0, 11.4, "brick_main", "conc_weathered", True),
        (12.0, 78.0, -76.0, -36.0, 14.2, "brick_grey", "conc_cream", False),
        (86.0, 152.0, -78.0, -38.0, 12.8, "brick_buff", "conc_weathered", True),
        (-86.0, -24.0, 9.0, 34.0, 9.6, "brick_main", "conc_cream", True),
        (-86.0, -16.0, -34.0, -12.5, 10.2, "brick_buff", "conc_weathered", False),
        (-124.2, -116.5, -32.0, 32.0, 13.5, "brick_grey", "conc_cream", False),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk, st) in enumerate(context_halls):
        _context_industrial_hall_4sided(scope, p, x0, x1, y0, y1, h, wk, tk, seed=610 + idx, sawtooth=st)


def build_landmark(ir, root):
    """Build all Wave-2 GTA-grade C02 art751 751 D·Park landmark and industrial plant architecture."""
    p = _palette(ir)
    _build_north_brick_factory_and_bazaar(root, p)
    _build_south_751_exhibition_complex(root, p)
    _build_vista_gasometer_and_context(root, p)
