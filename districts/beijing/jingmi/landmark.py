"""Siyuanqiao North — Jingmi Rd G101 & Airport Express Viaduct (C03 jingmi) Wave-2 GTA Landmarks.

Authored in the rotated local metric frame:
  origin = (859.2, 7035.6, 0.0), rotation_deg = -40.23
  +Y = NE outbound Jingmi Rd G101 (40.23 deg bearing), +X = SE (viaduct side), -X = NW (hotel side).

Strictly obeys the Near-Border Two-Zone Safe Local Bounds so rotated world ENU coordinates stay
>= 8–11 m inside [0, 7000, 1000, 8000]:
  - Zone 1 (ly in [-2.5, +154.0]): lx in [-114.0, +39.8]  (kept inside [-110.0, +39.5])
  - Zone 2 (ly in [154.0, +181.0]): lx in [-84.0, +17.5]  (kept inside [-80.0, +16.8])

Implements:
1. Right (SE) Behind-Viaduct Lido Skyline (SYQ_01_axis + SYQ_01_closeup + step_18_f1):
   - Pushed as far SE (lx in [28.0, 39.5]) as Zone-1 permits, leaving lx in [11.5, 27.5] open for
     dense white-bark winter poplar groves and preserving crisp blue winter sky beneath the
     viaduct box-girder soffit and around Pier #2's hammerhead tips.
   - Two 3-lobed curved & stepped 15F / 13F Lido apartment wings (丽都苑弧形白棕条带塔楼群) with
     36-seg overhanging white precast/aluminum spandrel ribbons, 10 mm dark vertical cassette
     seams, drip ledges, dense 0.85 m dark-bronze mullions, balcony rails, 6-tone IGU shimmer,
     interior slabs & partial blinds, flanking a 36-segment cylindrical glass/terracotta core drum.
   - Dark navy-blue silver-mullion curtain-wall office tower (ly in [12.5, 35.8], lx in [29.6, 39.4])
     with extruded T-profile silver mullions, 6-tone deep sapphire/navy IGU shimmer, occupied
     office slabs, columns, linear ceiling troffers, and vertical blinds.
2. Left (NW) Open Foreground Winter Sky + Low Weathered Auto-Service Workshop + Hero 13F Stepped
   Pale-Ivory Hotel (维景/京密路西侧阶梯白楼, step_16/18/20 & SYQ_01_axis):
   - Eliminates Wave-1's non-existent 11.6 m far-left grey block; models only the authentic low
     4.6 m weathered 3D grey-brick/plaster auto-service workshop compound (lx in [-45.5, -23.2])
     with 3D wave-corrugated galvanized roof, vent cowls & barred high windows.
   - Hero 13F stepped pale-ivory hotel/office slab (lx in [-50.0, -28.0], ly in [71.5, 108.5])
     with 3D rusticated granite podium ashlar blocks, traditional pitched-eave entrance gatehouse
     pavilion (step_18_f1), taller SE vertical prow core, 4-sided 0.34 m deep carved stone window
     reveals, drip sills, 3-lite hollow sashes, 6-tone transmissive IGU glass, recessed hotel room
     curtains/warm lamps, and rooftop chiller plant.
3. Full 4-sided zgc-grade mid/far urban context blocks & distant G101 highway crest + galvanized
   overhead sign gantry sealing 100% of ground breaks while keeping open sky over the highway axis.
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.76, metal=0.0, emit=0.0):
        return ir.mat(
            f"JINGMI_GTA_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Hero Left 13F Stepped Sunlit Warm-Ivory Hotel & Rusticated Granite Podium
        "hotel_ivory": make("hotel_ivory", "#f4f0e7", rough=0.66),
        "hotel_ivory_alt": make("hotel_ivory_alt", "#ebe5d9", rough=0.69),
        "hotel_cream": make("hotel_cream", "#cfc8b9", rough=0.75),
        "hotel_trim": make("hotel_trim", "#c2bba9", rough=0.76),
        "hotel_shadow": make("hotel_shadow", "#8a8377", rough=0.82),
        "podium_granite": make("podium_granite", "#75564b", "stone", rough=0.72),
        "podium_granite_dk": make("podium_granite_dk", "#5c4239", "stone", rough=0.76),
        "podium_granite_lt": make("podium_granite_lt", "#88675b", "stone", rough=0.70),
        "pavilion_tile": make("pavilion_tile", "#4e3934", rough=0.76),
        "pavilion_red": make("pavilion_red", "#7a332c", rough=0.72),
        # Urban context stone & stucco tones
        "sand_stone": make("sand_stone", "#d5ccb9", rough=0.75),
        "cool_stucco": make("cool_stucco", "#dcded9", rough=0.74),
        "warm_grey": make("warm_grey", "#9e9a93", rough=0.79),
        "terracotta_muted": make("terracotta_muted", "#9c6f5e", rough=0.80),
        # Low NW Weathered Grey-Brick & Cement Auto-Service Workshop Compound
        "wk_plaster": make("wk_plaster", "#86898d", rough=0.82),
        "wk_plaster_dk": make("wk_plaster_dk", "#6e7277", rough=0.85),
        "wk_patch": make("wk_patch", "#939597", rough=0.84),
        "wk_brick_grey": make("wk_brick_grey", "#77797c", rough=0.84),
        "wk_brick_soot": make("wk_brick_soot", "#5b5d61", rough=0.87),
        "wk_mortar": make("wk_mortar", "#aba9a2", rough=0.83),
        "wk_roof_galv": make("wk_roof_galv", "#7a8086", "metal", rough=0.46, metal=0.52),
        "wk_roof_rust": make("wk_roof_rust", "#6b5549", "metal", rough=0.58, metal=0.38),
        "drip_stain": make("drip_stain", "#55524e", rough=0.88),
        "horizon_road": make("horizon_road", "#4b4f55", rough=0.86),
        "plinth": make("plinth", "#565759", "stone", rough=0.82),
        "roof_felt": make("roof_felt", "#45474a", rough=0.85),
        # Right (SE) Lido Curved White-Ribbon Towers, Core Drum & Navy Curtain-Wall Office
        "ribbon_white": make("ribbon_white", "#f4f1e9", rough=0.60),
        "ribbon_alt": make("ribbon_alt", "#eae6dc", rough=0.64),
        "ribbon_soffit": make("ribbon_soffit", "#9c968b", rough=0.76),
        "ribbon_joint": make("ribbon_joint", "#524e48", rough=0.84),
        "apt_bronze": make("apt_bronze", "#3d2f28", "metal", rough=0.42, metal=0.32),
        "drum_crown": make("drum_crown", "#7c473a", rough=0.72),
        "mullion_silver": make("mullion_silver", "#bcc2c7", "metal", rough=0.31, metal=0.72),
        "mullion_dark": make("mullion_dark", "#282e35", "metal", rough=0.40, metal=0.54),
        "spandrel_navy": make("spandrel_navy", "#1c2b3a", "metal", rough=0.36, metal=0.48),
        "gantry_galv": make("gantry_galv", "#9ea5ab", "metal", rough=0.36, metal=0.68),
        "sign_blue": make("sign_blue", "#1e4f8a", "plain", rough=0.48),
        "sign_white": make("sign_white", "#f2f3f5", "plain", rough=0.38),
        # Interior rooms, slabs, curtains & subtle warm office/hotel illumination
        "interior_dark": make("interior_dark", "#161a20", rough=0.84),
        "interior_wall": make("interior_wall", "#383b40", rough=0.76, emit=0.04),
        "hotel_room_wall": make("hotel_room_wall", "#c7c0b2", rough=0.74, emit=0.08),
        "interior_slab": make("interior_slab", "#54575c", rough=0.70),
        "linen_blind": make("linen_blind", "#d8d1c2", rough=0.76, emit=0.07),
        "office_blind": make("office_blind", "#8b959e", rough=0.72, emit=0.05),
        "office_troffer": make("office_troffer", "#f5ebd4", rough=0.32, emit=1.15),
        "hotel_warm": make("hotel_warm", "#f7e3ba", rough=0.36, emit=0.95),
    }

    # 6-tone deep sapphire/navy transmissive IGU glass (for SE dark navy curtain-wall office)
    p["igu_navy"] = [
        make(f"igu_navy_{i}", col, "glass", rough=rgh, metal=0.14)
        for i, (col, rgh) in enumerate((
            ("#2b465c", 0.068),
            ("#243d51", 0.082),
            ("#335067", 0.075),
            ("#1f3648", 0.096),
            ("#294358", 0.088),
            ("#38566e", 0.105),
        ))
    ]
    # 6-tone neutral-slate hotel transmissive IGU glass (crisp contrast against bright #f4f0e7 ivory)
    p["igu_hotel"] = [
        make(f"igu_hotel_{i}", col, "glass", rough=rgh, metal=0.09)
        for i, (col, rgh) in enumerate((
            ("#526872", 0.074),
            ("#475c66", 0.090),
            ("#5c727c", 0.082),
            ("#41555e", 0.104),
            ("#4e636d", 0.096),
            ("#3c4f58", 0.115),
        ))
    ]
    # 6-tone continuous dark warm-bronze ribbon glazing for Lido curved white-ribbon towers
    p["lido_bronze_glass"] = [
        make(f"lido_bronze_glass_{i}", col, "facade_glass", rough=0.20 + 0.018 * i, metal=0.22)
        for i, col in enumerate((
            "#2d231d", "#362a23", "#271e19", "#3c2f27", "#312620", "#382c25"
        ))
    ]
    # 6-tone reflective sapphire-navy & warm bronze-slate facade_glass palettes
    p["fglass_navy"] = [
        make(f"fglass_navy_{i}", col, "facade_glass", rough=0.09 + 0.016 * i, metal=0.42)
        for i, col in enumerate((
            "#2a3d4f", "#33495d", "#243646", "#3b5368", "#2e4356", "#374e63"
        ))
    ]
    p["fglass_warm"] = [
        make(f"fglass_warm_{i}", col, "facade_glass", rough=0.11 + 0.016 * i, metal=0.34)
        for i, col in enumerate((
            "#3c3a37", "#494540", "#333537", "#534e47", "#413e3b", "#4d4943"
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


def _workshop_brick_relief_x(scope, p, x_face, y0, y1, z0, z1, rng, face_east=True, density=0.32):
    """True 0.235 x 0.054 m 3D weathered grey-brick & plaster masonry on YZ wall."""
    sgn = 1.0 if face_east else -1.0
    tones = (p["wk_brick_grey"], p["wk_brick_soot"], p["wk_plaster"], p["wk_plaster_dk"])
    course_h = 0.068
    n_rows = max(1, int((z1 - z0) / course_h))
    cy = 0.5 * (y0 + y1)
    w = y1 - y0
    for r in range(n_rows):
        zc = z0 + (r + 0.5) * course_h
        if zc + 0.03 > z1:
            break
        if r % 2 == 1:
            scope.box((x_face + sgn * 0.003, cy, zc - 0.5 * course_h),
                      (0.006, w - 0.03, 0.011), p["wk_mortar"])
        stagger = 0.126 if (r % 2 == 1) else 0.0
        by = y0 + 0.14 + stagger
        col_i = 0
        while by < y1 - 0.06:
            if rng.random() < density:
                bw = 0.114 if ((r + col_i) % 5 == 0) else 0.234
                lo = max(y0 + 0.01, by - 0.5 * bw)
                hi = min(y1 - 0.01, by + 0.5 * bw)
                if hi - lo >= 0.065:
                    rel = rng.uniform(0.004, 0.0085)
                    scope.box((x_face + sgn * 0.5 * rel, 0.5 * (lo + hi), zc),
                              (rel, hi - lo, 0.054), tones[rng.randrange(4)])
            by += 0.252
            col_i += 1


def _workshop_brick_relief_y(scope, p, x0, x1, y_face, z0, z1, rng, face_south=True, density=0.32):
    """True 0.235 x 0.054 m 3D weathered grey-brick & plaster masonry on XZ wall."""
    sgn = -1.0 if face_south else 1.0
    tones = (p["wk_brick_grey"], p["wk_brick_soot"], p["wk_plaster"], p["wk_plaster_dk"])
    course_h = 0.068
    n_rows = max(1, int((z1 - z0) / course_h))
    cx = 0.5 * (x0 + x1)
    w = x1 - x0
    for r in range(n_rows):
        zc = z0 + (r + 0.5) * course_h
        if zc + 0.03 > z1:
            break
        if r % 2 == 1:
            scope.box((cx, y_face + sgn * 0.003, zc - 0.5 * course_h),
                      (w - 0.03, 0.006, 0.011), p["wk_mortar"])
        stagger = 0.126 if (r % 2 == 1) else 0.0
        bx = x0 + 0.14 + stagger
        col_i = 0
        while bx < x1 - 0.06:
            if rng.random() < density:
                bw = 0.114 if ((r + col_i) % 5 == 0) else 0.234
                lo = max(x0 + 0.01, bx - 0.5 * bw)
                hi = min(x1 - 0.01, bx + 0.5 * bw)
                if hi - lo >= 0.065:
                    rel = rng.uniform(0.004, 0.0085)
                    scope.box((0.5 * (lo + hi), y_face + sgn * 0.5 * rel, zc),
                              (hi - lo, rel, 0.054), tones[rng.randrange(4)])
            bx += 0.252
            col_i += 1


def _build_nw_workshop_and_stepped_hotel(root, p):
    """Left (NW) open winter sky + low weathered auto-service workshop + hero 13F stepped ivory hotel."""
    rng = Random(70101)
    scope = root

    # =========================================================================
    # 1. LOW WEATHERED GREY-BRICK / CEMENT AUTO-SERVICE WORKSHOP COMPOUND (金港汽修低矮灰厂房)
    #    STRICTLY Z <= 4.75 m across lx in [-45.5, -23.2], ly in [5.5, 56.5] — NO 11.6 m grey block!
    #    Peeks 1.9–2.1 m above the Z=2.65 left green hoarding while keeping WIDE OPEN WINTER SKY above!
    # =========================================================================
    wx0, wx1 = -44.8, -23.4
    wy0, wy1 = 6.5, 55.5
    wcx, wcy = 0.5 * (wx0 + wx1), 0.5 * (wy0 + wy1)
    z_wk_top = 4.62

    scope.box((wcx, wcy, 0.18), (wx1 - wx0 + 0.24, wy1 - wy0 + 0.24, 0.36), p["plinth"])
    scope.box((wcx, wcy, 0.5 * (0.36 + z_wk_top)), (wx1 - wx0, wy1 - wy0, z_wk_top - 0.36), p["wk_plaster"])
    # 3D weathered grey-brick & patched cement masonry along street-facing SE (+X) & SW (-Y) walls
    _workshop_brick_relief_x(scope, p, wx1, wy0, wy1, 0.36, z_wk_top - 0.16, rng, face_east=True, density=0.56)
    _workshop_brick_relief_y(scope, p, wx0, wx1, wy0, 0.36, z_wk_top - 0.16, rng, face_south=True, density=0.56)
    _workshop_brick_relief_y(scope, p, wx0, wx1, wy1, 0.36, z_wk_top - 0.16, rng, face_south=False, density=0.40)

    # Weathered dark precast parapet coping, vertical pilaster piers & muted cement/brick blind recesses
    # (SYQ_01_axis & step_20_r1: NO stark black window rectangles on the low grey workshop wall!)
    scope.box((wcx, wcy, z_wk_top + 0.08), (wx1 - wx0 + 0.26, wy1 - wy0 + 0.26, 0.16), p["wk_brick_soot"])
    for k_p in range(10):
        py_wk = wy0 + 0.5 + k_p * ((wy1 - wy0 - 1.0) / 9.0)
        scope.box((wx1 + 0.06, py_wk, 0.5 * z_wk_top), (0.14, 0.34, z_wk_top), p["wk_plaster_dk"])
        scope.box((wx1 + 0.018, py_wk + 0.85, z_wk_top - 0.32), (0.016, 0.22, 0.56), p["drip_stain"])
        if k_p < 9:
            w_yc = py_wk + 0.5 * ((wy1 - wy0 - 1.0) / 9.0)
            # Weathered patched grey cement/brick blind-shuttered industrial recess (zero black rectangles!)
            patch_mat = p["wk_patch"] if (k_p % 2 == 0) else p["wk_mortar"]
            scope.box((wx1 + 0.022, w_yc, 3.64), (0.044, 1.88, 0.58), p["wk_plaster_dk"])
            scope.box((wx1 + 0.048, w_yc, 3.31), (0.11, 2.04, 0.07), p["wk_mortar"])
            scope.box((wx1 + 0.036, w_yc, 3.64), (0.026, 1.72, 0.46), patch_mat)
            for lv_i in range(3):
                scope.box((wx1 + 0.052, w_yc, 3.48 + lv_i * 0.15), (0.018, 1.66, 0.035), p["wk_brick_grey"])

    # True 3D Wave-Corrugated Galvanized Steel Workshop Roof behind parapet + Vent Flues
    n_corr = 22
    corr_span = (wx1 - wx0 - 0.8) / n_corr
    for ci in range(n_corr):
        xa_c = wx0 + 0.4 + ci * corr_span
        xb_c = xa_c + corr_span
        xm_c = 0.5 * (xa_c + xb_c)
        z_lo_c = z_wk_top - 0.12 + 0.35 * (1.0 - abs((xm_c - wcx) / (0.5 * (wx1 - wx0))))
        z_hi_c = z_lo_c + 0.09
        rmat = p["wk_roof_galv"] if (ci % 4 != 2) else p["wk_roof_rust"]
        scope.quad((xa_c, wy0 + 0.4, z_lo_c), (xm_c, wy0 + 0.4, z_hi_c),
                   (xm_c, wy1 - 0.4, z_hi_c), (xa_c, wy1 - 0.4, z_lo_c), rmat)
        scope.quad((xm_c, wy0 + 0.4, z_hi_c), (xb_c, wy0 + 0.4, z_lo_c),
                   (xb_c, wy1 - 0.4, z_lo_c), (xm_c, wy1 - 0.4, z_hi_c), rmat)
    for vy_fl in (16.0, 31.5, 46.0):
        scope.cylinder((wcx + 3.5, vy_fl, z_wk_top + 0.15), (wcx + 3.5, vy_fl, z_wk_top + 0.95),
                       0.22, p["gantry_galv"], segments=12)
        scope.cylinder((wcx + 3.5, vy_fl, z_wk_top + 0.92), (wcx + 3.5, vy_fl, z_wk_top + 1.08),
                       0.34, p["wk_roof_galv"], segments=12, r2=0.08)

    # Secondary low rear courtyard workshop shed (lx in [-72.0, -47.0], ly in [10.0, 42.0], Z=0..4.25 m — strictly below 4.62 m!)
    scope.box((-59.5, 26.0, 2.125), (25.0, 32.0, 4.25), p["wk_plaster_dk"])
    scope.box((-59.5, 26.0, 4.31), (25.4, 32.4, 0.12), p["wk_brick_soot"])

    # =========================================================================
    # 2. WIDE OPEN WINTER SKY OVER WORKSHOP + DISTANT SETBACK 7F PALE BLOCKS (SYQ_01_axis & step_18_f1!)
    #    Pushed far back to ly in [106.0, 138.0] so 100% open blue winter sky remains above the
    #    low grey workshop on the left of Main.png, while preserving the two distant pale setback
    #    blocks between the workshop's far NE end and the Hero 13F white hotel!
    # =========================================================================
    _articulated_urban_block_4sided(
        scope, p, -106.0, -90.0, 102.0, 122.0, 16.0, "warm_grey", "hotel_trim", "fglass_navy", seed=10
    )
    _articulated_urban_block_4sided(
        scope, p, -76.5, -64.5, 116.0, 138.0, 15.6, "cool_stucco", "hotel_trim", "fglass_navy", seed=11
    )
    _articulated_urban_block_4sided(
        scope, p, -63.0, -50.0, 105.0, 126.0, 14.8, "sand_stone", "hotel_trim", "fglass_warm", seed=12
    )

    # =========================================================================
    # 3. HERO LEFT LANDMARK: 13-STORY STEPPED SUNLIT WARM-IVORY HOTEL (维景/京密路西侧阶梯白楼)
    #    Shifted NE (ly in [82.0, 114.8]) & slimmed to crisp 6-column vertical proportion
    #    (lx in [-44.8, -31.2]), sunlit #f4f0e7 ivory vs shaded NW wing, and accented taller
    #    narrow stepped SE corner crown (Z = 39.85 m, SYQ_01_axis & step_18_f1)!
    # =========================================================================
    hx0, hx1 = -44.8, -31.2
    hy0, hy1 = 82.0, 114.8
    podium_h = 5.20
    n_upper = 11
    fl_step = 2.68
    tower_top = podium_h + n_upper * fl_step  # 34.68 m

    # 3A. 2-Story 3D Rusticated Warm Brown-Red Granite Podium + Traditional Chinese Pitched-Eave Gatehouse!
    px0_pod, px1_pod = -48.0, -29.8
    py0_pod, py1_pod = 79.6, 115.6
    pcx_pod, pcy_pod = 0.5 * (px0_pod + px1_pod), 0.5 * (py0_pod + py1_pod)
    scope.box((pcx_pod, pcy_pod, 0.5 * podium_h), (px1_pod - px0_pod, py1_pod - py0_pod, podium_h), p["podium_granite"])
    scope.box((pcx_pod, pcy_pod, 0.20), (px1_pod - px0_pod + 0.3, py1_pod - py0_pod + 0.3, 0.40), p["plinth"])
    scope.box((pcx_pod, pcy_pod, podium_h + 0.16), (px1_pod - px0_pod + 0.44, py1_pod - py0_pod + 0.44, 0.32), p["hotel_trim"])

    # 3D beveled granite ashlar stone blocks along visible SW (-Y) & SE (+X) podium walls
    g_tones = (p["podium_granite"], p["podium_granite_dk"], p["podium_granite_lt"])
    for r_g in range(8):
        zg_c = 0.62 + r_g * 0.56
        stag_g = 0.45 if (r_g % 2) else 0.0
        gx_cur = px0_pod + 0.55 + stag_g
        while gx_cur < px1_pod - 0.45:
            scope.box((gx_cur, py0_pod - 0.02, zg_c), (0.84, 0.04, 0.49), g_tones[(r_g + int(gx_cur)) % 3])
            gx_cur += 0.90
        gy_cur = py0_pod + 0.55 + stag_g
        while gy_cur < py1_pod - 0.45:
            scope.box((px1_pod + 0.02, gy_cur, zg_c), (0.04, 0.84, 0.49), g_tones[(r_g + int(gy_cur)) % 3])
            gy_cur += 0.90

    # Traditional Chinese Double-Eave Pitched Entrance Pavilion Canopy in front of podium (step_18_f1!)
    gv_x, gv_y = -34.2, 74.8
    for dx_col in (-2.4, 2.4):
        for dy_col in (-1.4, 1.4):
            scope.cylinder((gv_x + dx_col, gv_y + dy_col, 0.20), (gv_x + dx_col, gv_y + dy_col, 3.65),
                           0.18, p["pavilion_red"], segments=12)
    scope.box((gv_x, gv_y, 3.75), (5.6, 3.4, 0.26), p["pavilion_red"])
    scope.prism(((gv_x - 3.4, gv_y - 2.2), (gv_x + 3.4, gv_y - 2.2),
                 (gv_x + 3.4, gv_y + 2.2), (gv_x - 3.4, gv_y + 2.2)), 3.88, 4.04, p["hotel_trim"])
    scope.quad((gv_x - 3.6, gv_y - 2.4, 4.04), (gv_x + 3.6, gv_y - 2.4, 4.04),
               (gv_x + 1.9, gv_y, 5.28), (gv_x - 1.9, gv_y, 5.28), p["pavilion_tile"])
    scope.quad((gv_x + 3.6, gv_y + 2.4, 4.04), (gv_x - 3.6, gv_y + 2.4, 4.04),
               (gv_x - 1.9, gv_y, 5.28), (gv_x + 1.9, gv_y, 5.28), p["pavilion_tile"])
    scope.quad((gv_x + 3.6, gv_y - 2.4, 4.04), (gv_x + 3.6, gv_y + 2.4, 4.04),
               (gv_x + 1.9, gv_y, 5.28), (gv_x + 1.9, gv_y, 5.28), p["pavilion_tile"])
    scope.quad((gv_x - 3.6, gv_y + 2.4, 4.04), (gv_x - 3.6, gv_y - 2.4, 4.04),
               (gv_x - 1.9, gv_y, 5.28), (gv_x - 1.9, gv_y, 5.28), p["pavilion_tile"])
    scope.beam((gv_x - 2.0, gv_y, 5.30), (gv_x + 2.0, gv_y, 5.30), 0.26, 0.22, p["pavilion_tile"])

    # Podium lobby storefronts along SE (+X = -29.8) frontage
    scope.box((-29.1, 97.5, 3.72), (1.50, 12.0, 0.26), p["hotel_ivory"])
    for py_lob in (84.5, 91.0, 97.5, 104.0, 110.5):
        scope.box((-29.74, py_lob, 2.05), (0.14, 3.80, 3.20), p["mullion_dark"])
        _quad_x(scope, -29.68, py_lob - 1.78, py_lob + 1.78, 0.48, 3.55,
                p["igu_hotel"][int(py_lob) % 6], face_east=True)
    scope.box((-31.2, 97.5, 2.10), (2.4, 30.0, 3.6), p["hotel_room_wall"])

    # 3B. Shaded Stepped NW Narrow Side Wing (lx in [-47.8, -44.8], ly in [84.2, 112.4], Z = 5.20..31.8 m)
    nw_top = 31.80
    scope.box((-46.3, 98.3, 0.5 * (podium_h + nw_top)), (3.0, 28.2, nw_top - podium_h), p["hotel_cream"])
    scope.box((-46.3, 98.3, nw_top + 0.16), (3.3, 28.5, 0.32), p["hotel_trim"])
    for fl in range(n_upper - 1):
        zf = podium_h + 0.72 + fl * fl_step
        scope.box((-46.3, 84.14, zf + 0.76), (1.56, 0.16, 1.54), p["hotel_trim"])
        scope.box((-46.3, 84.08, zf - 0.04), (1.72, 0.24, 0.10), p["hotel_shadow"])
        _quad_y(scope, -47.00, -45.60, 84.08, zf + 0.05, zf + 1.46, p["fglass_warm"][fl % 6], face_south=True)
        scope.box((-46.3, 84.05, zf + 0.76), (0.055, 0.06, 1.42), p["mullion_dark"])

    # 3C. Main 13F Sunlit Warm-Ivory Slab Body with 6-Column SW Gable & Deep 0.34m Carved Reveals!
    tcx, tcy = 0.5 * (hx0 + hx1), 0.5 * (hy0 + hy1)
    tw, td = hx1 - hx0, hy1 - hy0
    scope.box((tcx, tcy, 0.5 * (podium_h + tower_top)), (tw - 1.50, td - 1.50, tower_top - podium_h), p["hotel_room_wall"])
    for fl in range(n_upper + 1):
        zf_sl = podium_h + fl * fl_step
        scope.box((tcx, tcy, zf_sl + 0.12), (tw - 0.72, td - 0.72, 0.24), p["interior_slab"])
        if fl < n_upper and fl % 3 == 1:
            scope.box((tcx, hy0 + 1.25, zf_sl + fl_step - 0.26), (tw - 2.2, 0.30, 0.05), p["hotel_warm"])
            scope.box((hx1 - 1.25, tcy, zf_sl + fl_step - 0.26), (0.30, td - 2.2, 0.05), p["hotel_warm"])

    # Corner solid vertical stone piers
    for px_c in (hx0 + 0.38, hx1 - 0.38):
        for py_c in (hy0 + 0.38, hy1 - 0.38):
            scope.box((px_c, py_c, 0.5 * (podium_h + tower_top)), (0.76, 0.76, tower_top - podium_h), p["hotel_ivory"])

    # SW Gable Facade (ly = 82.0, facing Main camera: crisp 6 vertical window columns x 11 floors!)
    n_sw_cols = 6
    sw_span = tw - 1.16
    sw_pitch = sw_span / n_sw_cols
    for c_i in range(n_sw_cols + 1):
        px = (hx0 + 0.58) + c_i * sw_pitch
        scope.box((px, hy0 + 0.20, 0.5 * (podium_h + tower_top)), (0.56, 0.40, tower_top - podium_h),
                  p["hotel_ivory"] if (c_i % 2 == 0) else p["hotel_ivory_alt"])
    for fl in range(n_upper):
        zf0 = podium_h + fl * fl_step
        scope.box((tcx, hy0 + 0.20, zf0 + 0.43), (tw, 0.40, 0.86), p["hotel_ivory"])
        scope.box((tcx, hy0 - 0.03, zf0 + 0.84), (tw - 0.16, 0.14, 0.09), p["hotel_trim"])
        scope.box((tcx, hy0 - 0.012, zf0 + 0.04), (tw - 0.1, 0.02, 0.025), p["hotel_shadow"])
        for c_i in range(n_sw_cols):
            wx = (hx0 + 0.58) + (c_i + 0.5) * sw_pitch
            ww = sw_pitch - 0.56
            scope.box((wx - 0.5 * ww, hy0 + 0.17, zf0 + 0.5 * (0.86 + fl_step)),
                      (0.055, 0.34, fl_step - 0.86), p["hotel_cream"])
            scope.box((wx + 0.5 * ww, hy0 + 0.17, zf0 + 0.5 * (0.86 + fl_step)),
                      (0.055, 0.34, fl_step - 0.86), p["hotel_cream"])
            _quad_y(scope, wx - 0.5 * ww, wx - 0.022, hy0 + 0.34, zf0 + 0.88, zf0 + fl_step - 0.04,
                    p["igu_hotel"][(fl + c_i) % 6], face_south=True)
            _quad_y(scope, wx + 0.022, wx + 0.5 * ww, hy0 + 0.34, zf0 + 0.88, zf0 + fl_step - 0.04,
                    p["igu_hotel"][(fl + c_i + 3) % 6], face_south=True)
            scope.box((wx, hy0 + 0.31, zf0 + 0.5 * (0.86 + fl_step)), (0.048, 0.06, fl_step - 0.86), p["mullion_dark"])
            scope.box((wx, hy0 + 0.31, zf0 + fl_step - 0.48), (ww, 0.06, 0.046), p["mullion_dark"])
            if rng.random() < 0.36:
                drop = rng.uniform(0.50, 1.25)
                _quad_y(scope, wx - 0.46 * ww, wx + 0.46 * ww, hy0 + 0.52,
                        zf0 + fl_step - 0.06 - drop, zf0 + fl_step - 0.06, p["linen_blind"], face_south=True)

    # SE Street-Facing Facade (lx = -31.2, facing +X toward Jingmi Rd: 10 deeply carved columns x 11 floors!)
    n_se_cols = 10
    se_span = td - 1.50
    se_pitch = se_span / n_se_cols
    for c_i in range(n_se_cols + 1):
        py = (hy0 + 0.75) + c_i * se_pitch
        scope.box((hx1 - 0.20, py, 0.5 * (podium_h + tower_top)), (0.40, 0.66, tower_top - podium_h),
                  p["hotel_ivory"] if (c_i % 2 == 0) else p["hotel_ivory_alt"])
    for fl in range(n_upper):
        zf0 = podium_h + fl * fl_step
        scope.box((hx1 - 0.20, tcy, zf0 + 0.43), (0.40, td, 0.86), p["hotel_ivory"])
        scope.box((hx1 + 0.03, tcy, zf0 + 0.84), (0.14, td - 0.2, 0.09), p["hotel_trim"])
        scope.box((hx1 + 0.012, tcy, zf0 + 0.04), (0.02, td - 0.1, 0.025), p["hotel_shadow"])
        for c_i in range(n_se_cols):
            wy = (hy0 + 0.75) + (c_i + 0.5) * se_pitch
            ww = se_pitch - 0.66
            scope.box((hx1 - 0.17, wy - 0.5 * ww, zf0 + 0.5 * (0.86 + fl_step)),
                      (0.34, 0.06, fl_step - 0.86), p["hotel_ivory_alt"])
            scope.box((hx1 - 0.17, wy + 0.5 * ww, zf0 + 0.5 * (0.86 + fl_step)),
                      (0.34, 0.06, fl_step - 0.86), p["hotel_ivory_alt"])
            _quad_x(scope, hx1 - 0.34, wy - 0.5 * ww, wy - 0.025, zf0 + 0.88, zf0 + fl_step - 0.04,
                    p["igu_hotel"][(fl * 2 + c_i) % 6], face_east=True)
            _quad_x(scope, hx1 - 0.34, wy + 0.025, wy + 0.5 * ww, zf0 + 0.88, zf0 + fl_step - 0.04,
                    p["igu_hotel"][(fl * 2 + c_i + 2) % 6], face_east=True)
            scope.box((hx1 - 0.31, wy, zf0 + 0.5 * (0.86 + fl_step)), (0.06, 0.052, fl_step - 0.86), p["mullion_dark"])
            scope.box((hx1 - 0.31, wy, zf0 + fl_step - 0.48), (0.06, ww, 0.046), p["mullion_dark"])
            if rng.random() < 0.34:
                drop = rng.uniform(0.50, 1.25)
                _quad_x(scope, hx1 - 0.52, wy - 0.46 * ww, wy + 0.46 * ww,
                        zf0 + fl_step - 0.06 - drop, zf0 + fl_step - 0.06, p["linen_blind"], face_east=True)

    # Rear NW (-X) & NE (+Y) fenestrated hotel walls + complete roof parapet crown & cooling towers
    scope.box((tcx, hy1 - 0.20, 0.5 * (podium_h + tower_top)), (tw, 0.40, tower_top - podium_h), p["hotel_cream"])
    scope.box((hx0 + 0.20, tcy, 0.5 * (podium_h + tower_top)), (0.40, td, tower_top - podium_h), p["hotel_cream"])
    for fl in range(n_upper):
        zf0 = podium_h + fl * fl_step
        for c_i in range(n_sw_cols):
            wx = (hx0 + 0.58) + (c_i + 0.5) * sw_pitch
            scope.box((wx, hy1 + 0.03, zf0 + 1.72), (1.28, 0.08, 1.56), p["mullion_dark"])
            _quad_y(scope, wx - 0.58, wx + 0.58, hy1 + 0.08, zf0 + 0.98, zf0 + 2.46,
                    p["fglass_warm"][(fl + c_i) % 6], face_south=False)
        for c_i in range(n_se_cols):
            wy = (hy0 + 0.75) + (c_i + 0.5) * se_pitch
            if wy > 112.5 or wy < 84.0:
                scope.box((hx0 - 0.03, wy, zf0 + 1.72), (0.08, 1.38, 1.56), p["mullion_dark"])
                _quad_x(scope, hx0 - 0.08, wy - 0.62, wy + 0.62, zf0 + 0.98, zf0 + 2.46,
                        p["fglass_warm"][(fl + c_i + 2) % 6], face_east=False)
    for ct_y in (99.0, 102.6, 106.2):
        scope.cylinder((-40.5, ct_y, tower_top + 0.24), (-40.5, ct_y, tower_top + 1.85),
                       1.05, p["gantry_galv"], segments=16)
        scope.cylinder((-40.5, ct_y, tower_top + 1.85), (-40.5, ct_y, tower_top + 2.12),
                       0.75, p["mullion_dark"], segments=16)
    scope.box((tcx, tcy, tower_top + 0.24), (tw + 0.34, td + 0.34, 0.48), p["hotel_ivory"])
    scope.box((tcx, tcy, tower_top + 0.56), (tw + 0.46, td + 0.46, 0.18), p["hotel_trim"])
    scope.box((tcx, tcy, tower_top + 0.12), (tw - 0.2, td - 0.2, 0.24), p["roof_felt"])

    # Signature Taller Narrow Stepped SE Corner Crown Tower (flush SE corner, Z = 34.7..40.0 m, SYQ_01_axis & step_18_f1!)
    cr_x0, cr_x1 = -35.8, hx1
    cr_y0, cr_y1 = hy0, 91.6
    cr_cx, cr_cy = 0.5 * (cr_x0 + cr_x1), 0.5 * (cr_y0 + cr_y1)
    cr_top = 39.85
    scope.box((cr_cx, cr_cy, 0.5 * (tower_top + cr_top)),
              (cr_x1 - cr_x0, cr_y1 - cr_y0, cr_top - tower_top), p["hotel_ivory"])
    scope.box((cr_cx, cr_cy, cr_top + 0.15), (cr_x1 - cr_x0 + 0.32, cr_y1 - cr_y0 + 0.32, 0.30), p["hotel_trim"])
    # Vertical recessed crown windows on both SW (-Y = 82.0) & SE (+X = -31.2) faces of the tall corner crown
    for wx_cr in (-34.6, -32.5):
        scope.box((wx_cr, cr_y0 - 0.02, 37.35), (1.08, 0.10, 3.20), p["hotel_trim"])
        _quad_y(scope, wx_cr - 0.44, wx_cr + 0.44, cr_y0 - 0.08, 35.85, 38.85, p["fglass_warm"][1], face_south=True)
    for py_pr in (84.2, 86.8, 89.4):
        scope.box((cr_x1 + 0.02, py_pr, 37.35), (0.10, 1.32, 3.20), p["hotel_trim"])
        _quad_x(scope, cr_x1 + 0.08, py_pr - 0.56, py_pr + 0.56, 35.85, 38.85, p["fglass_warm"][2], face_east=True)
    # Intermediate stepped mechanical penthouse behind the SE corner crown (Z = 34.7..37.35 m)
    scope.box((-35.2, 97.6, 36.02), (6.4, 12.0, 2.66), p["hotel_ivory_alt"])
    scope.box((-35.2, 97.6, 37.44), (6.7, 12.3, 0.18), p["hotel_trim"])
    for lv_c in range(4):
        scope.box((-31.95, 97.6, 35.4 + lv_c * 0.42), (0.10, 8.2, 0.12), p["mullion_dark"])

    # 4. Receding NW Avenue Urban Slabs along Left Side of Jingmi Rd (ly in [118.5, 167.5], strictly Zone 1/2!)
    nw_avenue_blocks = (
        (-47.2, -30.5, 118.5, 133.5, 23.8, "sand_stone", "hotel_trim", "fglass_warm"),
        (-52.0, -29.5, 136.0, 150.5, 16.5, "cool_stucco", "hotel_trim", "fglass_navy"),
        (-56.0, -29.5, 153.5, 167.5, 14.0, "terracotta_muted", "hotel_trim", "fglass_warm"),
        (-80.0, -56.0, 122.0, 147.0, 19.2, "warm_grey", "hotel_trim", "fglass_navy"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk, gk) in enumerate(nw_avenue_blocks):
        _articulated_urban_block_4sided(scope, p, x0, x1, y0, y1, h, wk, tk, gk, seed=20 + idx)


def _build_lido_3lobed_ribbon_tower(scope, p, x_front, x_back, y0, y1, floors=15, fl_h=1.07, seed=31):
    """3-lobed curved & stepped Lido white-ribbon apartment tower (丽都苑, SYQ_01_closeup & SYQ_01_axis!).

    Features 40-segment curved overhanging bright-white (#f4f1e9) precast/aluminum spandrel ribbons
    (rib_h = 0.52 * fl_h) with subtle vertical cassette seams & shadow drip soffits over continuous
    recessed dark warm-bronze ribbon glazing — bold horizontal white/dark bands with zero checkerboard!
    Strictly stays inside [x_front, x_back] <= 39.5!
    """
    rng = Random(seed)
    n_arc = 40
    ymid = 0.5 * (y0 + y1)
    yhalf = 0.5 * (y1 - y0)
    bulge_d = min(3.1, max(1.8, (x_back - x_front) * 0.46))

    arc_pts = []
    for i in range(n_arc + 1):
        u = i / n_arc
        ang = -0.5 * math.pi + math.pi * u
        py = ymid + yhalf * math.sin(ang)
        envelope = max(0.0, math.cos(ang)) ** 0.70
        lobe = 0.16 * math.cos(3.0 * math.pi * (u - 0.5)) ** 2
        px = (x_front + bulge_d) - bulge_d * min(1.0, envelope * (0.86 + lobe))
        arc_pts.append((px, py))

    total_h = 0.65 + floors * fl_h
    rib_h = fl_h * 0.52
    for i in range(n_arc):
        ax, ay = arc_pts[i]
        bx, by = arc_pts[i + 1]
        dx, dy = bx - ax, by - ay
        seg_len = max(1e-4, math.hypot(dx, dy))
        nx, ny = -dy / seg_len, dx / seg_len  # outward (-X / NW) unit normal

        # Recessed dark interior backing plane (0.36 m behind outer white ribbon nose!)
        c_ax, c_ay = ax - 0.36 * nx, ay - 0.36 * ny
        c_bx, c_by = bx - 0.36 * nx, by - 0.36 * ny
        scope.quad((c_bx, c_by, 0.0), (c_ax, c_ay, 0.0), (c_ax, c_ay, total_h), (c_bx, c_by, total_h), p["interior_dark"])

        # Subtle 8 mm vertical panel seam every 4 segments so ribbons read as continuous bright white bands!
        j_pad = 0.008 if (i % 4 == 0) else 0.0
        tx, ty = dx / seg_len, dy / seg_len
        rax, ray = ax + j_pad * tx, ay + j_pad * ty
        rbx, rby = bx - j_pad * tx, by - j_pad * ty
        rmat = p["ribbon_white"] if ((i // 4) % 4 != 2) else p["ribbon_alt"]

        for fl in range(floors):
            z_rib0 = 0.55 + fl * fl_h
            z_rib1 = z_rib0 + rib_h
            z_win0 = z_rib1
            z_win1 = z_rib0 + fl_h

            if i % 4 == 0:
                scope.quad((bx, by, z_rib0 + 0.01), (ax, ay, z_rib0 + 0.01),
                           (ax, ay, z_rib1 - 0.01), (bx, by, z_rib1 - 0.01), p["ribbon_joint"])
            # Bold overhanging curved bright-white ribbon face + deep shadow soffit + top sill deck
            scope.quad((rbx, rby, z_rib0), (rax, ray, z_rib0), (rax, ray, z_rib1), (rbx, rby, z_rib1), rmat)
            scope.quad((ax, ay, z_rib0), (bx, by, z_rib0), (c_bx, c_by, z_rib0), (c_ax, c_ay, z_rib0), p["ribbon_soffit"])
            scope.quad((c_ax, c_ay, z_rib1), (c_bx, c_by, z_rib1), (bx, by, z_rib1), (ax, ay, z_rib1), rmat)

            # Continuous recessed 6-tone dark warm-bronze ribbon glazing (0.26 m behind ribbon nose — NO pale checkerboard!)
            g_ax, g_ay = ax - 0.26 * nx, ay - 0.26 * ny
            g_bx, g_by = bx - 0.26 * nx, by - 0.26 * ny
            gmat = p["lido_bronze_glass"][(fl + i + rng.randrange(2)) % 6]
            scope.quad((g_bx, g_by, z_win0 + 0.012), (g_ax, g_ay, z_win0 + 0.012),
                       (g_ax, g_ay, z_win1 - 0.012), (g_bx, g_by, z_win1 - 0.012), gmat)

            # Slender recessed dark-bronze vertical mullion (~1.1 m real spacing) + subtle bronze transom
            if i % 2 == 0:
                scope.box((g_ax + 0.02 * nx, g_ay + 0.02 * ny, 0.5 * (z_win0 + z_win1)),
                          (0.038, 0.038, z_win1 - z_win0), p["apt_bronze"])
            scope.beam((ax - 0.14 * nx, ay - 0.14 * ny, z_win0 + 0.22 * (z_win1 - z_win0)),
                       (bx - 0.14 * nx, by - 0.14 * ny, z_win0 + 0.22 * (z_win1 - z_win0)),
                       0.022, 0.022, p["apt_bronze"])

        # Top roof crown parapet ribbon
        scope.quad((rbx, rby, total_h - 0.05), (rax, ray, total_h - 0.05),
                   (rax, ray, total_h + 0.58), (rbx, rby, total_h + 0.58), rmat)

    rear_x0 = x_front + bulge_d - 0.12
    if x_back > rear_x0 + 0.25:
        scope.box((0.5 * (rear_x0 + x_back), ymid, 0.5 * (total_h + 0.5)),
                  (x_back - rear_x0, y1 - y0 - 0.3, total_h + 0.5), p["ribbon_soffit"])
    poly_top = [(px, py, total_h + 0.52) for px, py in reversed(arc_pts)] + [
        (x_back, y0 + 0.15, total_h + 0.52),
        (x_back, y1 - 0.15, total_h + 0.52),
    ]
    scope.poly3d(poly_top, p["roof_felt"])
    scope.box((min(x_back - 1.6, rear_x0 + 1.4), ymid, total_h + 1.15), (2.4, 5.2, 1.30), p["ribbon_alt"])


def _build_navy_curtain_wall_office(scope, p, ox0, ox1, oy0, oy1, oh=17.4):
    """Dark navy-blue silver-mullion glass office tower (SYQ_01_closeup right quarter!).

    Per-pane 6-tone deep sapphire/navy IGU glass, extruded T-profile silver mullions,
    occupied office floor slabs, columns, linear ceiling troffers & partial vertical blinds.
    """
    ocx, ocy = 0.5 * (ox0 + ox1), 0.5 * (oy0 + oy1)
    ofl_h = 2.08
    n_ofl = max(5, int((oh - 0.5) // ofl_h))
    depth_room = min(3.8, (ox1 - ox0) * 0.48)

    # Solid navy rear core & occupied 3.8 m office rooms behind transmissive sapphire IGU glass
    scope.box((0.5 * (ox0 + depth_room + ox1), ocy, 0.5 * oh),
              (ox1 - (ox0 + depth_room), oy1 - oy0, oh), p["spandrel_navy"])
    scope.box((ox0 + depth_room - 0.12, ocy, 0.5 * oh), (0.22, oy1 - oy0 - 0.24, oh - 0.2), p["interior_wall"])
    for fl in range(n_ofl + 1):
        zf = min(oh - 0.12, 0.18 + fl * ofl_h)
        scope.box((ox0 + 0.5 * depth_room, ocy, zf), (depth_room - 0.16, oy1 - oy0 - 0.20, 0.16), p["interior_slab"])
        if fl < n_ofl:
            if fl % 2 == 1:
                scope.box((ox0 + 0.46 * depth_room, ocy, zf + ofl_h - 0.22),
                          (0.32, oy1 - oy0 - 2.2, 0.04), p["office_troffer"])
            for col_y in range(int(oy0) + 3, int(oy1) - 2, 5):
                scope.cylinder((ox0 + 1.15, float(col_y), zf + 0.08),
                               (ox0 + 1.15, float(col_y), zf + ofl_h - 0.08),
                               0.16, p["hotel_trim"], segments=10)

    n_ym = max(10, int(round((oy1 - oy0) / 1.12)))
    dy_m = (oy1 - oy0) / n_ym
    n_xm = max(3, int(round(depth_room / 1.12)))
    dx_m = depth_room / n_xm

    rng = Random(70109)
    for fl in range(n_ofl):
        z0 = 0.26 + fl * ofl_h
        z_gl1 = min(oh - 0.36, z0 + ofl_h - 0.36)
        # Navy spandrel bands proud of glass
        scope.box((ox0 + 0.06, ocy, z_gl1 + 0.18), (0.12, oy1 - oy0, 0.36), p["spandrel_navy"])
        scope.box((ox0 + 0.5 * depth_room, oy0 + 0.06, z_gl1 + 0.18), (depth_room, 0.12, 0.36), p["spandrel_navy"])

        # Individual per-bay 6-tone sapphire/navy IGU panes on NW (-X) & SW (-Y) faces!
        for m_i in range(n_ym):
            ya = oy0 + m_i * dy_m + 0.035
            yb = oy0 + (m_i + 1) * dy_m - 0.035
            t_idx = (fl * 3 + m_i + rng.randrange(2)) % 6
            _quad_x(scope, ox0 + 0.08, ya, yb, z0, z_gl1, p["igu_navy"][t_idx], face_east=False)
            if rng.random() < 0.22:
                drop = (z_gl1 - z0) * rng.uniform(0.35, 0.75)
                _quad_x(scope, ox0 + 0.26, ya + 0.02, yb - 0.02, z_gl1 - drop, z_gl1, p["office_blind"], face_east=False)
        for m_j in range(n_xm):
            xa = ox0 + m_j * dx_m + 0.035
            xb = ox0 + (m_j + 1) * dx_m - 0.035
            _quad_y(scope, xa, xb, oy0 + 0.08, z0, z_gl1, p["igu_navy"][(fl + m_j * 2) % 6], face_south=True)

    # Extruded T-profile anodized silver vertical mullions + fine horizontal transoms
    for m_i in range(n_ym + 1):
        my = oy0 + m_i * dy_m
        scope.box((ox0 + 0.02, my, 0.5 * oh), (0.11, 0.052, oh), p["mullion_silver"])
        scope.box((ox0 - 0.035, my, 0.5 * oh), (0.022, 0.082, oh), p["mullion_silver"])
    for m_j in range(n_xm + 1):
        mx = ox0 + m_j * dx_m
        scope.box((mx, oy0 + 0.02, 0.5 * oh), (0.052, 0.11, oh), p["mullion_silver"])
    scope.box((ocx, ocy, oh + 0.18), (ox1 - ox0 + 0.16, oy1 - oy0 + 0.16, 0.36), p["spandrel_navy"])
    scope.box((ocx, ocy, oh + 0.40), (ox1 - ox0 + 0.24, oy1 - oy0 + 0.24, 0.09), p["mullion_silver"])


def _build_se_viaduct_backdrop_skyline(root, p):
    """Right (SE) Lido skyline behind viaduct — STRICTLY lx in [29.3, 39.5], ly in [14.0, 146.0]!

    Reordered along ly to match SYQ_01_closeup left-to-right AND SYQ_01_axis simultaneously:
      - Lido Curved White-Ribbon Wing #2 (ly in [70.2, 95.5]) on left of Pier #2 in Offset
      - Recessed Cylindrical Dark-Glass & Terracotta-Crown Core Drum at (36.2, 66.2), r=3.1 m
      - Hero Curved White-Ribbon Lido Wing #1 (ly in [42.8, 62.2], lx in [29.3, 38.8], 15F)
        filling Main's right vista & Offset's center-right with crisp white/dark-bronze bands
      - Dark Sapphire-Navy Silver-Mullion Curtain-Wall Office Tower (ly in [14.0, 41.6], lx in [30.4, 39.4])
        entering the far-right of Offset.png behind the winter white poplars!
    """
    scope = root

    # 1. Dark Sapphire-Navy Silver-Mullioned Curtain-Wall Office Tower (entering far-right of Offset.png!)
    _build_navy_curtain_wall_office(scope, p, 30.4, 39.4, 14.0, 41.6, oh=18.0)

    # 2. Hero Curved 15F White-Ribbon Lido Wing #1 (ly in [42.8, 62.2], Z ~ 17.1 m)
    _build_lido_3lobed_ribbon_tower(scope, p, 29.3, 38.8, 42.8, 62.2, floors=15, fl_h=1.06, seed=31)

    # 3. Recessed 36-Segment Cylindrical Dark-Glass & Terracotta-Crown Core Drum at (36.2, 66.2), r=3.10 m!
    dx_c, dy_c = 36.2, 66.2
    r_drum = 3.10
    drum_h = 15.2
    n_seg = 36
    scope.cylinder((dx_c, dy_c, 0.0), (dx_c, dy_c, drum_h), r_drum - 0.24, p["interior_dark"], segments=n_seg)
    ring_xy = [
        (dx_c + r_drum * math.cos(2.0 * math.pi * i / n_seg), dy_c + r_drum * math.sin(2.0 * math.pi * i / n_seg))
        for i in range(n_seg)
    ]
    for fl in range(13):
        zf0 = 0.30 + fl * 1.13
        zf1 = zf0 + 0.80
        scope.cylinder((dx_c, dy_c, zf1), (dx_c, dy_c, zf0 + 1.13), r_drum + 0.04, p["apt_bronze"], segments=n_seg)
        for i in range(n_seg):
            ax, ay = ring_xy[i]
            bx, by = ring_xy[(i + 1) % n_seg]
            scope.quad((bx, by, zf0), (ax, ay, zf0), (ax, ay, zf1), (bx, by, zf1),
                       p["lido_bronze_glass"][(fl + i) % 6])
    for i in range(0, n_seg, 2):
        ax, ay = ring_xy[i]
        scope.box((ax, ay, 0.5 * drum_h), (0.048, 0.048, drum_h), p["mullion_silver"])
    scope.cylinder((dx_c, dy_c, drum_h), (dx_c, dy_c, drum_h + 0.90), r_drum + 0.10, p["drum_crown"], segments=n_seg)
    scope.cylinder((dx_c, dy_c, drum_h + 0.90), (dx_c, dy_c, drum_h + 1.10), r_drum + 0.18, p["hotel_trim"], segments=n_seg)

    # 4. Staggered Lido Curved 13F White-Ribbon Apartment Wing #2 (ly in [70.2, 95.5], Z ~ 14.8 m)
    _build_lido_3lobed_ribbon_tower(scope, p, 32.2, 39.5, 70.2, 95.5, floors=13, fl_h=1.03, seed=32)

    # 5. Further NE Stepped 4-Sided Skyline behind Viaduct (ly in [102.0, 144.0], STRICTLY lx in [31.8, 39.4]!)
    _articulated_urban_block_4sided(
        scope, p, 31.8, 39.4, 102.0, 144.0, 14.8, "cool_stucco", "hotel_trim", "fglass_navy", seed=41
    )


def _articulated_urban_block_4sided(scope, p, x0, x1, y0, y1, h, wall_k, trim_k, glass_k, seed=0):
    """Full 4-sided zgc-grade Beijing urban commercial/residential block with muntins, 6-tone glass & blinds."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.18), (w + 0.18, d + 0.18, 0.36), p["plinth"])
    scope.box((cx, cy, h + 0.15), (w + 0.28, d + 0.28, 0.30), p[trim_k])
    scope.box((cx, cy, h + 0.42), (w - 0.12, d - 0.12, 0.24), p[wall_k])
    # Rooftop louvered elevator/HVAC penthouse
    pw, pd = min(7.5, w * 0.40), min(7.5, d * 0.38)
    scope.box((cx + 0.08 * w, cy + 0.06 * d, h + 1.15), (pw, pd, 1.40), p[wall_k])
    scope.box((cx + 0.08 * w, cy + 0.06 * d, h + 1.92), (pw + 0.20, pd + 0.20, 0.14), p[trim_k])
    for lv in range(3):
        scope.box((cx + 0.08 * w, cy + 0.06 * d - 0.5 * pd - 0.04, h + 0.78 + lv * 0.32),
                  (pw * 0.62, 0.07, 0.08), p["mullion_dark"])

    fl_pitch = 2.75
    n_fl = max(3, int((h - 0.9) // fl_pitch))

    # East (+X) & West (-X) faces
    n_by = max(2, int(d // 3.6))
    step_y = d / n_by
    for face_e, fx, sgn_x in ((False, x0, -1.0), (True, x1, 1.0)):
        for kb in range(n_by):
            wy = y0 + (kb + 0.5) * step_y
            scope.box((fx + sgn_x * 0.06, wy - 0.5 * step_y, 0.5 * h), (0.12, 0.26, h), p[trim_k])
            for fl in range(n_fl):
                wz0 = 0.92 + fl * fl_pitch
                if wz0 + 1.65 < h - 0.30:
                    ww = step_y * 0.62
                    scope.box((fx + sgn_x * 0.04, wy, wz0 + 0.82), (0.08, ww + 0.10, 1.66), p["mullion_dark"])
                    scope.box((fx + sgn_x * 0.08, wy, wz0 - 0.04), (0.16, ww + 0.22, 0.09), p[trim_k])
                    tint = p[glass_k][(kb + fl + rng.randrange(3)) % 6]
                    if rng.random() < 0.22:
                        drop = rng.uniform(0.38, 0.82)
                        _quad_x(scope, fx + sgn_x * 0.09, wy - 0.5 * ww, wy + 0.5 * ww,
                                wz0 + 0.04, wz0 + 1.58 - drop, tint, face_east=face_e)
                        _quad_x(scope, fx + sgn_x * 0.095, wy - 0.5 * ww, wy + 0.5 * ww,
                                wz0 + 1.58 - drop, wz0 + 1.58, p["linen_blind"], face_east=face_e)
                    else:
                        _quad_x(scope, fx + sgn_x * 0.09, wy - 0.5 * ww, wy + 0.5 * ww,
                                wz0 + 0.04, wz0 + 1.58, tint, face_east=face_e)
                    scope.box((fx + sgn_x * 0.10, wy, wz0 + 0.81), (0.04, 0.045, 1.54), p["mullion_dark"])
                    scope.box((fx + sgn_x * 0.10, wy, wz0 + 1.12), (0.04, ww, 0.042), p["mullion_dark"])

    # South (-Y) & North (+Y) faces
    n_bx = max(2, int(w // 3.6))
    step_x = w / n_bx
    for face_s, fy, sgn_y in ((True, y0, -1.0), (False, y1, 1.0)):
        for kb in range(n_bx):
            wx = x0 + (kb + 0.5) * step_x
            scope.box((wx - 0.5 * step_x, fy + sgn_y * 0.06, 0.5 * h), (0.26, 0.12, h), p[trim_k])
            for fl in range(n_fl):
                wz0 = 0.92 + fl * fl_pitch
                if wz0 + 1.65 < h - 0.30:
                    ww = step_x * 0.62
                    scope.box((wx, fy + sgn_y * 0.04, wz0 + 0.82), (ww + 0.10, 0.08, 1.66), p["mullion_dark"])
                    scope.box((wx, fy + sgn_y * 0.08, wz0 - 0.04), (ww + 0.22, 0.16, 0.09), p[trim_k])
                    tint = p[glass_k][(kb + fl + 2 + rng.randrange(3)) % 6]
                    if rng.random() < 0.22:
                        drop = rng.uniform(0.38, 0.82)
                        _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn_y * 0.09,
                                wz0 + 0.04, wz0 + 1.58 - drop, tint, face_south=face_s)
                        _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn_y * 0.095,
                                wz0 + 1.58 - drop, wz0 + 1.58, p["linen_blind"], face_south=face_s)
                    else:
                        _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn_y * 0.09,
                                wz0 + 0.04, wz0 + 1.58, tint, face_south=face_s)
                    scope.box((wx, fy + sgn_y * 0.10, wz0 + 0.81), (0.045, 0.04, 1.54), p["mullion_dark"])
                    scope.box((wx, fy + sgn_y * 0.10, wz0 + 1.12), (ww, 0.04, 0.042), p["mullion_dark"])


def _build_far_ne_horizon_closure(root, p):
    """Far NE road-end vista — STRICTLY inside Zone 2: ly in [168.0, 180.3], lx in [-62.0, +16.5]!

    Seals 100% of ground breaks across the G101 highway vanishing point with a low distant road-crest
    & barrier embankment (Z=0..2.25 m) + realistic galvanized highway overhead sign gantry (ly=168.5),
    keeping wide open winter sky above the highway centerline and placing 4-sided buildings ONLY on
    the NW flank (no boxy block intruding into the right viaduct vanishing point!).
    """
    scope = root

    # 1. Low distant highway crest & median/jersey-barrier horizon seal (lx in [-22.0, +16.2], ly in [178.4, 180.2])
    scope.box((-2.90, 179.3, 1.05), (38.2, 1.80, 2.10), p["horizon_road"])
    scope.box((-2.90, 178.45, 2.22), (38.2, 0.24, 0.36), p["cool_stucco"])

    # 2. Distant G101 Galvanized Steel Overhead Truss Sign Gantry at ly = 168.5 (lx in [-20.2, +9.4], Z=0..6.8 m)
    for gx_post in (-20.0, 9.2):
        scope.cylinder((gx_post, 168.5, 0.0), (gx_post, 168.5, 6.45), 0.22, p["gantry_galv"], segments=10)
    scope.beam((-20.0, 168.5, 5.85), (9.2, 168.5, 5.85), 0.16, 0.16, p["gantry_galv"])
    scope.beam((-20.0, 168.5, 6.40), (9.2, 168.5, 6.40), 0.16, 0.16, p["gantry_galv"])
    for tx_g in range(-19, 9, 2):
        scope.beam((float(tx_g), 168.5, 5.85), (float(tx_g + 2), 168.5, 6.40), 0.08, 0.08, p["gantry_galv"])
    # Twin distant highway-blue directional signboards on gantry
    for sx_b, sw_b in ((-13.0, 5.8), (-1.2, 6.4)):
        scope.box((sx_b, 168.32, 6.15), (sw_b, 0.10, 1.85), p["sign_blue"])
        scope.box((sx_b, 168.25, 6.45), (sw_b * 0.72, 0.04, 0.22), p["sign_white"])
        scope.box((sx_b, 168.25, 5.85), (sw_b * 0.58, 0.04, 0.18), p["sign_white"])

    # 3. 4-Sided Articulated Urban Flank Blocks ONLY on NW Left Roadside (lx in [-60.0, -21.8], ly in [169.5, 180.1])
    _articulated_urban_block_4sided(
        scope, p, -60.0, -40.5, 169.5, 180.1, 16.5, "cool_stucco", "hotel_trim", "fglass_navy", seed=51
    )
    _articulated_urban_block_4sided(
        scope, p, -38.5, -21.8, 170.5, 180.1, 12.8, "sand_stone", "hotel_trim", "fglass_warm", seed=52
    )


def build_landmark(ir, root):
    """Build all Wave-2 GTA-grade C03 jingmi roadside architecture and Beijing urban skyline."""
    p = _palette(ir)
    _build_nw_workshop_and_stepped_hotel(root, p)
    _build_se_viaduct_backdrop_skyline(root, p)
    _build_far_ne_horizon_closure(root, p)
