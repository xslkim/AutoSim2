"""751 D·Park (北京时尚设计广场) — 1950s Red-Brick Factory Halls & Industrial Design District Landmarks.

Implements:
- North 1950s red-brick factory hall (ly in [8.8, 30.0], lx in [-22.0, +112.0]) with pale cream
  concrete pilasters (6.5 m rhythm) & cornice, dense pale lime-mortar bed joints (砖墙灰缝) and
  multi-tone weathered brick reliefs, tall narrow multi-pane black steel-frame industrial windows
  (ART_02_closeup) + upper clerestory ribbon windows backed by a dark workshop interior & yellow
  overhead crane beam, pale-concrete portal door (lx=19.6) + staggered workshop doors (lx=23.8, 43.8)
  100% clear of @street's pipe trestle supports, plus split 1F brick gatehouse (lx=29.3..33.6) and
  vertical exhibition poster board clear of the ly=5.85 pipe rack.
- South 751 D·Park warm-buff brick exhibition hall (A3 asymmetric gable, Z=0..13.45, blue A3 plaque),
  fronted by the 1F dark-charcoal steel I-beam & glass gallery arcade (ly=-10.6..-6.6) with giant
  non-mirrored 3D steel "751" structural struts and the 2F reflective glass cube entrance atrium
  (lx=35.0..44.2, ly=-10.6..-5.8, Z=0..7.65) with real interior floor slab & lobby rooms.
- East T-junction compound wall & 3F pitched-roof red-brick building (lx=124.5..148.5) closing the
  street axis vista, iconic 751 steel-frame cylindrical gasometer (lx=158, ly=+56, Z=0..28.5),
  industrial smokestack, and surrounding factory halls strictly within safe local bounds
  lx in [-132.0, +235.0], ly in [-115.0, +115.0].
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.80, metal=0.0, emit=0.0):
        return ir.mat(
            f"ART751_LM_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Weathered 1950s red/salmon brickwork & prominent pale lime-mortar courses (砖墙灰缝)
        "brick_main": make("brick_main", "#a3533f", rough=0.83),
        "brick_warm": make("brick_warm", "#b8644d", rough=0.81),
        "brick_salmon": make("brick_salmon", "#c17159", rough=0.80),
        "brick_dark": make("brick_dark", "#7a3b2c", rough=0.86),
        "brick_soot": make("brick_soot", "#5c2e23", rough=0.88),
        "mortar_pale": make("mortar_pale", "#cbc3b4", rough=0.82),
        # South A3 hall warm buff-terracotta brick & grey industrial brick
        "brick_buff": make("brick_buff", "#a97862", rough=0.83),
        "brick_buff_lt": make("brick_buff_lt", "#bc8b73", rough=0.81),
        "brick_buff_dk": make("brick_buff_dk", "#895e4b", rough=0.85),
        "brick_grey": make("brick_grey", "#797670", rough=0.84),
        "brick_grey_dk": make("brick_grey_dk", "#5d5b57", rough=0.86),
        # Pale cream rendered concrete pilasters, cornices & portals
        "conc_cream": make("conc_cream", "#d8d0c0", rough=0.75),
        "conc_portal": make("conc_portal", "#e2dacb", rough=0.72),
        "conc_weathered": make("conc_weathered", "#aba498", rough=0.81),
        "wall_plaster": make("wall_plaster", "#cfcBC2", rough=0.79),
        "plinth": make("plinth", "#5a5854", rough=0.83),
        "roof_dark": make("roof_dark", "#464543", rough=0.84),
        "roof_terracotta": make("roof_terracotta", "#7d3d33", rough=0.78),
        # Industrial steel frames, dark I-beams, gasometer iron & crane girder
        "steel_black": make("steel_black", "#1f2226", "metal", rough=0.41, metal=0.54),
        "steel_charcoal": make("steel_charcoal", "#2b2f35", "metal", rough=0.44, metal=0.56),
        "steel_rust": make("steel_rust", "#594136", "metal", rough=0.58, metal=0.44),
        "gasometer_iron": make("gasometer_iron", "#3d4247", "metal", rough=0.50, metal=0.52),
        "crane_yellow": make("crane_yellow", "#b88428", "metal", rough=0.48, metal=0.35),
        "frame_white": make("frame_white", "#e8e6df", "plain", rough=0.55),
        # Signage & posters
        "plaque_blue": make("plaque_blue", "#23548c", "plain", rough=0.52),
        "poster_red": make("poster_red", "#a82428", "plain", rough=0.64),
        "poster_blue": make("poster_blue", "#2c4c78", "plain", rough=0.64),
        "poster_ochre": make("poster_ochre", "#cc7a29", "plain", rough=0.64),
        "sign_white": make("sign_white", "#f2f0ea", "plain", rough=0.42),
        # Glazing & deep recessed interiors (strictly zero coplanar opaque walls!)
        "glass_clear": make("glass_clear", "#879fa8", "glass", rough=0.09, metal=0.04),
        "glass_cube": make("glass_cube", "#6a8490", "glass", rough=0.08, metal=0.08),
        "interior_dark": make("interior_dark", "#16191e", rough=0.85),
        "interior_wall": make("interior_wall", "#353330", rough=0.80),
        "interior_floor": make("interior_floor", "#484744", rough=0.70),
        "interior_glow": make("interior_glow", "#e8dbc2", rough=0.44, emit=0.52),
    }
    p["facade_glass"] = [
        make(f"fglass_{i}", col, "facade_glass", rough=0.14 + 0.016 * i, metal=0.35)
        for i, col in enumerate(("#3c4b55", "#465863", "#36444d", "#4f616c"))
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


def _weathered_brick_panel_south(scope, p, x0, x1, y_wall, wall_t, z0, z1, rng, fine_mortar=False):
    """Weathered 1950s red-brick masonry segment facing South (-Y) with pale mortar courses (砖墙灰缝)."""
    w = x1 - x0
    h = z1 - z0
    if w <= 0.03 or h <= 0.03:
        return
    cx = 0.5 * (x0 + x1)
    cz = 0.5 * (z0 + z1)
    scope.box((cx, y_wall + 0.5 * wall_t, cz), (w, wall_t, h), p["brick_main"])

    # Horizontal pale lime-mortar bed joints & multi-tone brick stretcher reliefs
    step_z = 0.155 if fine_mortar else 0.28
    tones = (p["brick_warm"], p["brick_salmon"], p["brick_dark"], p["brick_soot"], p["brick_main"])
    z = z0 + 0.12
    row = 0
    while z < z1 - 0.06:
        if fine_mortar or (row % 2 == 0):
            scope.box(
                (cx, y_wall - 0.006, z),
                (w - 0.02, 0.012, 0.021),
                p["mortar_pale"],
            )
        if rng.random() < (0.76 if fine_mortar else 0.62):
            n_seg = max(1, int(w / 0.95))
            for _ in range(n_seg):
                pw = min(w - 0.04, rng.uniform(0.24, 0.78))
                if pw > 0.10:
                    px = rng.uniform(x0 + 0.5 * pw + 0.01, x1 - 0.5 * pw - 0.01)
                    ph = min(step_z * 0.78, 0.115)
                    scope.box(
                        (px, y_wall - 0.011, z + 0.5 * step_z),
                        (pw, 0.020, ph),
                        tones[rng.randrange(len(tones))],
                    )
        # Occasional vertical mortar head-joint ticks in fine_mortar closeup zones
        if fine_mortar and row % 2 == 1 and w > 0.45:
            n_v = max(1, int(w / 0.52))
            for vk in range(n_v):
                vx = x0 + (vk + 0.35 + 0.3 * ((row + vk) % 2)) * (w / n_v)
                if x0 + 0.04 < vx < x1 - 0.04:
                    scope.box((vx, y_wall - 0.007, z + 0.075), (0.018, 0.013, 0.11), p["mortar_pale"])
        z += step_z
        row += 1


def _industrial_steel_window_south(scope, p, x0, x1, y_wall, z0, z1, cols=3, rows=4, top_bars=False):
    """Recessed multi-pane black steel-frame factory window facing South (-Y) into dark workshop."""
    w = x1 - x0
    h = z1 - z0
    cx = 0.5 * (x0 + x1)
    cz = 0.5 * (z0 + z1)
    y_glass = y_wall + 0.18

    # Brick/concrete window reveal jambs, lintel & projecting concrete sill
    scope.box((x0 + 0.03, y_wall + 0.11, cz), (0.06, 0.22, h), p["brick_dark"])
    scope.box((x1 - 0.03, y_wall + 0.11, cz), (0.06, 0.22, h), p["brick_dark"])
    scope.box((cx, y_wall + 0.11, z1 - 0.03), (w, 0.22, 0.06), p["conc_weathered"])
    scope.box((cx, y_wall + 0.05, z0 - 0.045), (w + 0.10, 0.30, 0.09), p["conc_weathered"])

    # Transparent industrial glazing (backed by open workshop hall at y > y_wall + 0.38!)
    _quad_y(scope, x0 + 0.04, x1 - 0.04, y_glass, z0 + 0.02, z1 - 0.04, p["glass_clear"], face_south=True)

    # Black steel outer sash frame + multi-pane grid
    y_mull = y_glass - 0.035
    for c_i in range(cols + 1):
        mx = (x0 + 0.05) + (w - 0.10) * c_i / cols
        thick = 0.065 if c_i in (0, cols) else 0.042
        scope.box((mx, y_mull, cz), (thick, 0.07, h - 0.04), p["steel_black"])
    for r_i in range(rows + 1):
        mz = (z0 + 0.03) + (h - 0.07) * r_i / rows
        thick = 0.065 if r_i in (0, rows) else 0.042
        scope.box((cx, y_mull, mz), (w - 0.08, 0.07, thick), p["steel_black"])

    # Fine vertical security/ventilation bars in top sash row (signature ART_02_closeup detail!)
    if top_bars and rows >= 2:
        zt0 = (z0 + 0.03) + (h - 0.07) * (rows - 1) / rows
        zt1 = z1 - 0.04
        n_bars = max(5, int(w / 0.11))
        for b_i in range(1, n_bars):
            bx = x0 + 0.05 + (w - 0.10) * b_i / n_bars
            scope.box((bx, y_mull - 0.015, 0.5 * (zt0 + zt1)), (0.018, 0.025, zt1 - zt0), p["steel_black"])


def _build_north_brick_factory(root, p):
    """North 1950s red-brick factory hall (ly in [8.8, 30.0], lx in [-22.0, +112.0]) + split 1F gatehouse."""
    rng = Random(75101)
    scope = root
    y_s = 8.80
    y_n = 30.00
    wall_t = 0.40

    # 1. Deep Dark Factory Workshop Interior Hall behind ALL north windows & doors (ly in [9.25, 29.8])
    scope.box((45.0, 19.5, 0.10), (133.6, 20.6, 0.20), p["interior_floor"])
    scope.box((45.0, y_n - 0.22, 4.70), (134.0, 0.44, 9.40), p["brick_dark"])
    scope.box((-21.78, 19.4, 4.50), (0.44, 21.2, 9.00), p["brick_main"])
    scope.box((111.78, 19.4, 4.70), (0.44, 21.2, 9.40), p["brick_main"])
    # Interior dark rear partition wall & yellow overhead industrial bridge-crane girder visible through windows!
    scope.box((45.0, 16.8, 4.65), (132.0, 0.25, 9.10), p["interior_dark"])
    scope.box((45.0, 13.0, 8.85), (132.0, 7.60, 0.22), p["interior_wall"])
    scope.box((32.0, 11.45, 6.55), (104.0, 0.36, 0.58), p["crane_yellow"])
    for cx_col in range(-15, 108, 13):
        scope.box((float(cx_col), 11.65, 4.40), (0.38, 0.42, 8.60), p["steel_charcoal"])
        if cx_col % 26 == 11:
            scope.box((float(cx_col) + 3.2, 14.2, 7.80), (2.40, 0.22, 0.08), p["interior_glow"])

    # 2A. Western Pilaster & Clerestory Wing (lx in [-22.0, +27.65], eaves Z = 8.42, sloped ridge Z = 10.32)
    west_pilasters = (-21.75, -15.25, -8.75, -2.25, 3.35, 9.35, 15.35, 21.85, 27.65)
    # Base plinth, slim mid tie-beam, upper pale cream frieze (Z=7.54..8.18) & slim overhanging cornice (Z=8.18..8.42)
    scope.box((2.82, y_s + 0.20, 0.14), (49.65, 0.46, 0.28), p["plinth"])
    scope.box((2.82, y_s + 0.18, 5.60), (49.65, 0.46, 0.24), p["conc_cream"])
    scope.box((2.82, y_s + 0.17, 7.86), (49.65, 0.48, 0.64), p["conc_cream"])
    scope.box((2.82, y_s + 0.02, 8.30), (49.85, 0.78, 0.24), p["conc_weathered"])
    # True sloped gable roof quads rising back from y_s (Z=8.42) to ridge y=19.4 (Z=10.32) — zero vertical grey band!
    scope.quad((-22.05, y_s - 0.16, 8.42), (27.65, y_s - 0.16, 8.42), (27.65, 19.40, 10.32), (-22.05, 19.40, 10.32), p["roof_dark"])
    scope.quad((27.65, y_n + 0.16, 8.42), (-22.05, y_n + 0.16, 8.42), (-22.05, 19.40, 10.32), (27.65, 19.40, 10.32), p["roof_dark"])
    scope.poly3d(((-22.0, y_s, 8.42), (-22.0, 19.40, 10.32), (-22.0, y_n, 8.42)), p["brick_dark"])

    for idx in range(len(west_pilasters) - 1):
        px0 = west_pilasters[idx]
        px1 = west_pilasters[idx + 1]
        b0 = px0 + 0.27
        b1 = px1 - 0.27
        bcx = 0.5 * (b0 + b1)
        bw = b1 - b0
        fine = px1 > -3.0

        # Projecting pale cream concrete pilaster at px0 (Z = 0.28..8.22)
        scope.box((px0, y_s + 0.13, 4.25), (0.54, 0.54, 7.94), p["conc_cream"])
        scope.box((px0, y_s + 0.10, 0.20), (0.60, 0.60, 0.40), p["plinth"])

        # Upper clerestory horizontal strip window (Z = 5.90..7.36) framed by weathered red brick jambs & spandrel!
        _weathered_brick_panel_south(scope, p, b0, b1, y_s, wall_t, 5.72, 5.92, rng, fine_mortar=fine)
        _weathered_brick_panel_south(scope, p, b0, b0 + 0.42, y_s, wall_t, 5.92, 7.54, rng, fine_mortar=fine)
        _weathered_brick_panel_south(scope, p, b1 - 0.42, b1, y_s, wall_t, 5.92, 7.54, rng, fine_mortar=fine)
        _weathered_brick_panel_south(scope, p, b0 + 0.42, b1 - 0.42, y_s, wall_t, 7.36, 7.54, rng, fine_mortar=fine)
        _industrial_steel_window_south(scope, p, b0 + 0.42, b1 - 0.42, y_s, 5.92, 7.36, cols=4, rows=2)

        # Lower bay content (Z = 0.28..5.48)
        if idx == 6:
            # BAY [15.35..21.85] -> Unobstructed doorway zone! Left window + Pale-Concrete Portal Door at lx=19.6!
            # Left window at lx in [16.00, 17.90], Z in [1.35, 4.68]
            _weathered_brick_panel_south(scope, p, b0, 18.28, y_s, wall_t, 0.28, 1.35, rng, fine_mortar=True)
            _weathered_brick_panel_south(scope, p, b0, 16.00, y_s, wall_t, 1.35, 4.68, rng, fine_mortar=True)
            _weathered_brick_panel_south(scope, p, 17.90, 18.42, y_s, wall_t, 1.35, 4.68, rng, fine_mortar=True)
            _industrial_steel_window_south(scope, p, 16.00, 17.90, y_s, 1.35, 4.68, cols=2, rows=4, top_bars=True)
            _weathered_brick_panel_south(scope, p, b0, b1, y_s, wall_t, 4.68, 5.48, rng, fine_mortar=True)
            _weathered_brick_panel_south(scope, p, 20.78, b1, y_s, wall_t, 0.28, 4.68, rng, fine_mortar=True)

            # Signature Projecting Pale-Concrete Framed Portal Door centered at lx = 19.60 (lx in [18.42, 20.78])
            scope.box((18.60, y_s - 0.02, 1.94), (0.36, 0.68, 3.60), p["conc_portal"])
            scope.box((20.60, y_s - 0.02, 1.94), (0.36, 0.68, 3.60), p["conc_portal"])
            scope.box((19.60, y_s - 0.03, 3.58), (2.44, 0.72, 0.34), p["conc_portal"])
            # Recessed dark-steel & glass double door at ly = y_s + 0.22
            _quad_y(scope, 18.80, 20.40, y_s + 0.22, 0.16, 3.40, p["glass_clear"], face_south=True)
            scope.box((19.60, y_s + 0.19, 1.78), (0.08, 0.08, 3.24), p["steel_black"])
            scope.box((19.60, y_s + 0.19, 1.15), (1.62, 0.08, 0.10), p["steel_black"])
            scope.box((19.60, y_s + 0.19, 0.55), (1.62, 0.06, 0.85), p["steel_charcoal"])
            # Transom window above concrete portal (Z = 3.76..4.68)
            _industrial_steel_window_south(scope, p, 18.48, 20.72, y_s, 3.76, 4.68, cols=3, rows=1)
            # Small blue workshop number plate beside portal
            scope.box((18.16, y_s - 0.015, 2.35), (0.28, 0.03, 0.38), p["plaque_blue"])

        elif idx == 7:
            # BAY [21.85..27.65] -> Unobstructed workshop double door centered at lx = 23.85 (lx in [22.35, 25.35])!
            _weathered_brick_panel_south(scope, p, b0, 22.35, y_s, wall_t, 0.28, 4.72, rng, fine_mortar=True)
            _weathered_brick_panel_south(scope, p, 25.35, b1, y_s, wall_t, 0.28, 1.35, rng, fine_mortar=True)
            _weathered_brick_panel_south(scope, p, 25.35, 25.65, y_s, wall_t, 1.35, 4.72, rng, fine_mortar=True)
            _weathered_brick_panel_south(scope, p, 26.95, b1, y_s, wall_t, 1.35, 4.72, rng, fine_mortar=True)
            _industrial_steel_window_south(scope, p, 25.65, 26.95, y_s, 1.35, 4.68, cols=2, rows=4, top_bars=True)
            _weathered_brick_panel_south(scope, p, b0, b1, y_s, wall_t, 4.72, 5.48, rng, fine_mortar=True)

            # Wide industrial steel workshop doorway (lx in [22.35, 25.35], Z in [0.15, 3.86])
            scope.box((23.85, y_s + 0.14, 3.93), (3.16, 0.48, 0.16), p["conc_weathered"])
            scope.box((22.41, y_s + 0.16, 2.00), (0.12, 0.44, 3.72), p["steel_black"])
            scope.box((25.29, y_s + 0.16, 2.00), (0.12, 0.44, 3.72), p["steel_black"])
            # Lower dark steel door panels + upper glazed lights + transom window
            scope.box((23.85, y_s + 0.22, 0.95), (2.78, 0.08, 1.60), p["steel_charcoal"])
            _quad_y(scope, 22.48, 25.22, y_s + 0.22, 1.76, 3.84, p["glass_clear"], face_south=True)
            for dm_x in (23.16, 23.85, 24.54):
                scope.box((dm_x, y_s + 0.19, 2.00), (0.065, 0.08, 3.70), p["steel_black"])
            scope.box((23.85, y_s + 0.19, 2.80), (2.78, 0.08, 0.06), p["steel_black"])
            _industrial_steel_window_south(scope, p, 22.40, 25.30, y_s, 4.02, 4.72, cols=4, rows=1)

        else:
            # Standard industrial window bay: wide tall black steel-frame window (Z = 1.35..4.68)
            win_x0 = b0 + 0.62
            win_x1 = b1 - 0.62
            _weathered_brick_panel_south(scope, p, b0, b1, y_s, wall_t, 0.28, 1.35, rng, fine_mortar=fine)
            _weathered_brick_panel_south(scope, p, b0, win_x0, y_s, wall_t, 1.35, 4.68, rng, fine_mortar=fine)
            _weathered_brick_panel_south(scope, p, win_x1, b1, y_s, wall_t, 1.35, 4.68, rng, fine_mortar=fine)
            _weathered_brick_panel_south(scope, p, b0, b1, y_s, wall_t, 4.68, 5.48, rng, fine_mortar=fine)
            _industrial_steel_window_south(
                scope, p, win_x0, win_x1, y_s, 1.35, 4.68, cols=4 if bw > 4.8 else 3, rows=4, top_bars=True
            )

    # Closing pale pilaster at lx = 27.65
    scope.box((27.65, y_s + 0.13, 4.65), (0.54, 0.54, 8.74), p["conc_cream"])

    # 2B. Central & Eastern Full-Height Weathered Red-Brick Wing (lx in [27.65, 112.0], eaves Z = 9.40)
    # Matches ART_02_closeup: full-height red brick with crisp pale mortar joints & tall narrow steel windows!
    east_span = 112.0 - 27.65
    east_cx = 0.5 * (27.65 + 112.0)
    scope.box((east_cx, y_s + 0.20, 0.14), (east_span, 0.46, 0.28), p["plinth"])
    scope.box((east_cx, y_s + 0.12, 9.20), (east_span + 0.15, 0.56, 0.22), p["brick_dark"])
    scope.box((east_cx, y_s + 0.03, 9.39), (east_span + 0.30, 0.76, 0.18), p["conc_weathered"])
    # True sloped gable roof quads rising from y_s (Z=9.48) to ridge y=19.4 (Z=11.02)
    scope.quad((27.65, y_s - 0.16, 9.48), (112.05, y_s - 0.16, 9.48), (112.05, 19.40, 11.02), (27.65, 19.40, 11.02), p["roof_dark"])
    scope.quad((112.05, y_n + 0.16, 9.48), (27.65, y_n + 0.16, 9.48), (27.65, 19.40, 11.02), (112.05, 19.40, 11.02), p["roof_dark"])
    scope.poly3d(((27.65, y_s, 9.48), (27.65, 19.40, 11.02), (27.65, y_n, 9.48)), p["brick_main"])
    scope.poly3d(((112.0, y_n, 9.48), (112.0, 19.40, 11.02), (112.0, y_s, 9.48)), p["brick_dark"])

    east_pilasters = [27.65 + 6.48 * k for k in range(14)]  # 27.65 .. 111.89
    for idx in range(len(east_pilasters) - 1):
        px0 = east_pilasters[idx]
        px1 = east_pilasters[idx + 1]
        b0 = px0 + 0.24
        b1 = px1 - 0.24
        bcx = 0.5 * (b0 + b1)
        fine = px0 < 68.0  # high-detail pale mortar joints across Offset camera closeup zone!

        # Brick pilaster with cream concrete capital corbel at eaves (matching ART_02_closeup!)
        scope.box((px1, y_s + 0.14, 4.70), (0.48, 0.50, 8.84), p["brick_dark"])
        scope.box((px1, y_s + 0.08, 8.95), (0.56, 0.62, 0.38), p["conc_cream"])

        if idx == 2:
            # BAY [40.61..47.09] -> Second Staggered Workshop Doorway centered at lx = 43.85 (clear of 40.5 & 47.0!)
            _weathered_brick_panel_south(scope, p, b0, 42.35, y_s, wall_t, 0.28, 9.10, rng, fine_mortar=True)
            _weathered_brick_panel_south(scope, p, 45.35, b1, y_s, wall_t, 0.28, 9.10, rng, fine_mortar=True)
            _weathered_brick_panel_south(scope, p, 42.35, 45.35, y_s, wall_t, 3.96, 4.45, rng, fine_mortar=True)
            _weathered_brick_panel_south(scope, p, 42.35, 45.35, y_s, wall_t, 7.55, 9.10, rng, fine_mortar=True)
            # Workshop double door (Z = 0.15..3.86)
            scope.box((43.85, y_s + 0.14, 3.92), (3.12, 0.48, 0.16), p["conc_weathered"])
            scope.box((43.85, y_s + 0.22, 0.95), (2.82, 0.08, 1.60), p["steel_charcoal"])
            _quad_y(scope, 42.45, 45.25, y_s + 0.22, 1.76, 3.84, p["glass_clear"], face_south=True)
            for dm_x in (42.42, 43.14, 43.85, 44.56, 45.28):
                scope.box((dm_x, y_s + 0.19, 2.00), (0.07, 0.08, 3.70), p["steel_black"])
            # Pair of tall narrow upper industrial steel windows above doorway (Z = 4.45..7.55)
            for wx_c in (42.98, 44.72):
                _weathered_brick_panel_south(
                    scope, p, wx_c - 0.85, wx_c - 0.52, y_s, wall_t, 4.45, 7.55, rng, fine_mortar=True
                )
                _industrial_steel_window_south(
                    scope, p, wx_c - 0.52, wx_c + 0.52, y_s, 4.45, 7.55, cols=2, rows=4, top_bars=True
                )
            _weathered_brick_panel_south(scope, p, 43.50, 44.20, y_s, wall_t, 4.45, 7.55, rng, fine_mortar=True)

        else:
            # ART_02_closeup signature bay: pair of tall narrow multi-pane black steel-frame windows!
            w1_a, w1_b = bcx - 1.88, bcx - 0.80
            w2_a, w2_b = bcx + 0.80, bcx + 1.88
            # Solid weathered red-brick piers & spandrels around the 4 window openings
            _weathered_brick_panel_south(scope, p, b0, b1, y_s, wall_t, 0.28, 1.32, rng, fine_mortar=fine)
            _weathered_brick_panel_south(scope, p, b0, b1, y_s, wall_t, 3.82, 4.42, rng, fine_mortar=fine)
            _weathered_brick_panel_south(scope, p, b0, b1, y_s, wall_t, 7.52, 9.10, rng, fine_mortar=fine)
            for z_lo, z_hi in ((1.32, 3.82), (4.42, 7.52)):
                _weathered_brick_panel_south(scope, p, b0, w1_a, y_s, wall_t, z_lo, z_hi, rng, fine_mortar=fine)
                _weathered_brick_panel_south(scope, p, w1_b, w2_a, y_s, wall_t, z_lo, z_hi, rng, fine_mortar=fine)
                _weathered_brick_panel_south(scope, p, w2_b, b1, y_s, wall_t, z_lo, z_hi, rng, fine_mortar=fine)
            # Lower & upper tall narrow black steel-frame windows
            _industrial_steel_window_south(scope, p, w1_a, w1_b, y_s, 1.32, 3.82, cols=2, rows=3, top_bars=False)
            _industrial_steel_window_south(scope, p, w2_a, w2_b, y_s, 1.32, 3.82, cols=2, rows=3, top_bars=False)
            _industrial_steel_window_south(scope, p, w1_a, w1_b, y_s, 4.42, 7.52, cols=2, rows=4, top_bars=True)
            _industrial_steel_window_south(scope, p, w2_a, w2_b, y_s, 4.42, 7.52, cols=2, rows=4, top_bars=True)

    # 3. Small 1F Brick Gatehouse / Substation Hut (lx in [29.35, 33.55]), split cleanly around ly=5.85 pipe rack!
    # Front guardhouse pavilion: ly in [3.74, 5.36], Z in [0.0, 3.16] (100% clear of lx=28.5 trestle, lx=34.2 post & ly=5.85 pipes!)
    scope.box((31.45, 4.55, 0.14), (4.20, 1.62, 0.28), p["plinth"])
    _weathered_brick_panel_south(scope, p, 29.35, 33.55, 3.74, 1.62, 0.28, 2.94, rng, fine_mortar=True)
    scope.box((31.45, 4.53, 3.06), (4.42, 1.80, 0.24), p["conc_cream"])
    # Guardhouse south & west recessed dark windows
    scope.box((31.45, 3.70, 1.72), (1.76, 0.12, 1.34), p["steel_black"])
    _quad_y(scope, 30.64, 32.26, 3.63, 1.12, 2.32, p["facade_glass"][1], face_south=True)
    scope.box((29.31, 4.55, 1.72), (0.12, 0.92, 1.34), p["steel_black"])
    _quad_x(scope, 29.24, 4.14, 4.96, 1.12, 2.32, p["facade_glass"][0], face_east=False)

    # Rear brick substation bay north of pipe rack: lx in [29.35, 33.55], ly in [6.42, 8.80], Z in [0.0, 3.92]
    scope.box((31.45, 7.61, 1.96), (4.20, 2.38, 3.92), p["brick_dark"])
    scope.box((31.45, 7.58, 4.02), (4.36, 2.46, 0.20), p["conc_weathered"])

    # Vertical Exhibition Poster Board at lx = 28.98, ly = 4.55, Z = 0.45..2.62 (facing West -X & South -Y!)
    scope.box((28.98, 4.55, 1.54), (0.14, 1.06, 2.18), p["frame_white"])
    scope.box((28.90, 4.55, 1.92), (0.03, 0.94, 1.24), p["poster_blue"])
    scope.box((28.89, 4.35, 1.12), (0.03, 0.54, 0.82), p["poster_red"])
    scope.box((28.89, 4.78, 1.12), (0.03, 0.34, 0.82), p["poster_ochre"])
    scope.text_3d(
        "751",
        (28.865, 4.55, 2.15),
        0.34,
        p["sign_white"],
        local_yaw=-math.pi / 2,
        max_width=0.80,
        bold=True,
        depth=0.024,
    )


def _build_south_751_exhibition_complex(root, p):
    """South 751 D·Park warm-brick A3 hall, 1F dark steel '751' arcade & 2F glass cube entrance atrium."""
    rng = Random(75102)
    scope = root

    # 1. Rear Warm-Buff/Salmon Brick Exhibition Hall (A3): lx in [20.5, 62.0], ly in [-33.0, -10.8]
    # Set back east of lx=20.5 so open blue sky appears behind the 3 stainless flagpoles above the 1F arcade,
    # revealing the broad WEST-FACING (-X) asymmetric warm-brick gable in YZ matching ART_01_facade!
    x_w, x_e = 20.50, 62.00
    y_n_a3, y_ridge, y_s_a3 = -10.80, -21.50, -33.00
    z_n_a3, z_ridge, z_s_a3 = 9.80, 12.92, 12.28

    # Base plinth
    scope.box(
        (0.5 * (x_w + x_e), 0.5 * (y_n_a3 + y_s_a3), 0.15),
        (x_e - x_w + 0.2, y_n_a3 - y_s_a3 + 0.2, 0.30),
        p["plinth"],
    )

    # Broad West-Facing (-X) Asymmetric Brick Gable Wall at lx = 20.50
    scope.quad(
        (x_w, y_n_a3, 0.28),
        (x_w, y_ridge, 0.28),
        (x_w, y_ridge, z_ridge),
        (x_w, y_n_a3, z_n_a3),
        p["brick_buff"],
    )
    scope.quad(
        (x_w, y_ridge, 0.28),
        (x_w, y_s_a3, 0.28),
        (x_w, y_s_a3, z_s_a3),
        (x_w, y_ridge, z_ridge),
        p["brick_buff"],
    )
    # Matching East end wall (+X) at lx = 62.00
    scope.quad(
        (x_e, y_ridge, 0.28),
        (x_e, y_n_a3, 0.28),
        (x_e, y_n_a3, z_n_a3),
        (x_e, y_ridge, z_ridge),
        p["brick_buff_dk"],
    )
    scope.quad(
        (x_e, y_s_a3, 0.28),
        (x_e, y_ridge, 0.28),
        (x_e, y_ridge, z_ridge),
        (x_e, y_s_a3, z_s_a3),
        p["brick_buff_dk"],
    )
    # North eave wall (+Y) at ly = -10.80 & South wall (-Y) at ly = -33.00
    _quad_y(scope, x_w, x_e, y_n_a3, 0.28, z_n_a3, p["brick_buff"], face_south=False)
    _quad_y(scope, x_w, x_e, y_s_a3, 0.28, z_s_a3, p["brick_buff_dk"], face_south=True)
    # True 2-slope pitched roof over A3 Hall
    scope.quad(
        (x_w, y_n_a3, z_n_a3),
        (x_w, y_ridge, z_ridge),
        (x_e, y_ridge, z_ridge),
        (x_e, y_n_a3, z_n_a3),
        p["roof_dark"],
    )
    scope.quad(
        (x_w, y_ridge, z_ridge),
        (x_w, y_s_a3, z_s_a3),
        (x_e, y_s_a3, z_s_a3),
        (x_e, y_ridge, z_ridge),
        p["roof_dark"],
    )
    # Concrete parapet coping along West asymmetric gable & North eave
    scope.beam((x_w + 0.10, y_n_a3 - 0.05, z_n_a3 + 0.09), (x_w + 0.10, y_ridge, z_ridge + 0.09), 0.52, 0.20, p["conc_weathered"])
    scope.beam((x_w + 0.10, y_ridge, z_ridge + 0.09), (x_w + 0.10, y_s_a3 + 0.05, z_s_a3 + 0.09), 0.52, 0.20, p["conc_weathered"])
    scope.box((0.5 * (x_w + x_e), y_n_a3 + 0.05, z_n_a3 + 0.08), (x_e - x_w + 0.2, 0.42, 0.18), p["conc_weathered"])

    # Vertical recessed brick pilaster bays & subtle flush multi-tone warm brick texture on West gable (lx = 20.5)
    tones_buff = (p["brick_buff_lt"], p["brick_buff_dk"], p["mortar_pale"])
    for py_pil in (-10.98, -14.6, -18.2, -21.5, -25.4, -29.2, -32.82):
        if py_pil >= y_ridge:
            u_g = (y_n_a3 - py_pil) / (y_n_a3 - y_ridge)
            zp_top = z_n_a3 + (z_ridge - z_n_a3) * u_g - 0.15
        else:
            u_g = (y_ridge - py_pil) / (y_ridge - y_s_a3)
            zp_top = z_ridge + (z_s_a3 - z_ridge) * u_g - 0.15
        scope.box((x_w - 0.035, py_pil, 0.5 * (0.30 + zp_top)), (0.07, 0.36, zp_top - 0.30), p["brick_buff_dk"])

    for by_b in (-12.8, -16.4, -19.85, -23.45, -27.3, -31.0):
        if by_b >= y_ridge:
            u_g = (y_n_a3 - by_b) / (y_n_a3 - y_ridge)
            zb_top = z_n_a3 + (z_ridge - z_n_a3) * u_g - 0.45
        else:
            u_g = (y_ridge - by_b) / (y_ridge - y_s_a3)
            zb_top = z_ridge + (z_s_a3 - z_ridge) * u_g - 0.45
        # Subtle recessed brick panel border + fine 6mm flush brick weathering patches (no harsh protruding bars)
        scope.box((x_w - 0.014, by_b, zb_top - 0.12), (0.028, 2.75, 0.18), p["brick_buff_dk"])
        for bz in [4.6 + 0.42 * k for k in range(20)]:
            if bz < zb_top - 0.35 and rng.random() < 0.68:
                scope.box(
                    (x_w - 0.006, by_b + rng.uniform(-1.1, 1.1), bz),
                    (0.012, rng.uniform(0.45, 1.35), 0.10),
                    tones_buff[rng.randrange(3)],
                )

    # Non-mirrored Blue "A3" Building Plaque on West gable wall (lx=20.44, ly=-13.2, Z=9.6, facing -X local_yaw=-pi/2!)
    scope.box((20.45, -13.20, 9.60), (0.05, 0.84, 0.78), p["plaque_blue"])
    scope.text_3d(
        "A3",
        (20.415, -13.20, 9.60),
        0.41,
        p["sign_white"],
        local_yaw=-math.pi / 2,
        max_width=0.68,
        bold=True,
        depth=0.026,
    )

    # Lowered & set-back foreground-right 1.5F grey wing (lx in [-6.0, +12.5], ly in [-25.0, -14.2], Z=0..6.1)
    # Leaves wide open blue sky above the 1F dark steel arcade behind the 3 stainless flagpoles!
    scope.box((3.25, -19.6, 3.00), (18.5, 10.8, 6.00), p["brick_grey"])
    scope.box((3.25, -19.5, 6.08), (18.9, 11.1, 0.22), p["conc_weathered"])

    # 2. 1F Dark-Charcoal Steel I-Beam & Glass Gallery Arcade (lx in [-6.0, +35.0], ly in [-10.6, -6.6], Z=0.15..4.36)
    y_arc_n = -6.60
    y_arc_s = -10.60
    # Continuous dark gallery interior backing room (lx in [-5.9, +27.2], ly in [-10.55, -6.88])
    scope.box((10.65, -8.70, 0.12), (33.1, 3.70, 0.24), p["interior_floor"])
    scope.box((10.65, -8.55, 4.18), (33.3, 4.10, 0.24), p["interior_wall"])
    scope.box((10.65, -10.45, 2.20), (33.1, 0.24, 4.00), p["interior_dark"])
    scope.box((-5.85, -8.60, 2.20), (0.24, 3.95, 4.00), p["steel_charcoal"])
    # Subtle warm gallery exhibits & light strips inside 1F arcade (2+ m behind glass!)
    for ex_x in (-1.5, 5.5, 12.5, 19.5, 24.5):
        scope.box((ex_x, -9.55, 1.35), (1.35, 0.65, 2.10), p["interior_wall"])
        scope.box((ex_x, -8.40, 3.98), (1.80, 0.20, 0.06), p["interior_glow"])

    # Heavy dark-charcoal steel roof fascia I-beam & colonnade H-columns along ly = -6.60
    scope.box((14.50, y_arc_n + 0.04, 4.20), (41.2, 0.44, 0.34), p["steel_black"])
    scope.box((14.50, -8.60, 4.34), (41.0, 4.05, 0.08), p["roof_dark"])
    scope.box((10.60, y_arc_n + 0.02, 0.21), (33.2, 0.32, 0.14), p["plinth"])

    # Glazed arcade bays from lx = -6.0 to lx = +27.2 (10 bays of ~3.32 m)
    n_arc_bays = 10
    arc_step = 33.2 / n_arc_bays
    for b in range(n_arc_bays + 1):
        col_x = -6.0 + b * arc_step
        # Flanged steel I-column
        scope.box((col_x, y_arc_n + 0.06, 2.10), (0.24, 0.28, 3.92), p["steel_black"])
        scope.box((col_x, y_arc_n + 0.21, 2.10), (0.30, 0.05, 3.92), p["steel_charcoal"])
        if b < n_arc_bays:
            gx0 = col_x + 0.14
            gx1 = col_x + arc_step - 0.14
            _quad_y(scope, gx0, gx1, y_arc_n - 0.22, 0.28, 4.02, p["glass_clear"], face_south=False)
            # Slim mid transom & sub-mullion
            scope.box((0.5 * (gx0 + gx1), y_arc_n - 0.18, 2.10), (0.06, 0.08, 3.74), p["steel_charcoal"])
            scope.box((0.5 * (gx0 + gx1), y_arc_n - 0.18, 3.18), (gx1 - gx0, 0.08, 0.06), p["steel_charcoal"])

    # Signature Solid Warm-Brick Bay (lx in [27.2, 35.0]) with Giant 3.6m Dark-Steel "7 5 1" Structural Struts!
    # Reading left-to-right when facing the South wall (+Y normal): +X (left, lx~33.6) -> -X (right, lx~28.8)!
    scope.box((31.10, -8.62, 2.16), (7.80, 3.96, 4.02), p["brick_buff"])
    yn_strut = y_arc_n + 0.10
    # Digit "7" at lx in [32.7, 34.3] (closest to glass cube on viewer's left!)
    scope.beam((34.35, yn_strut, 3.92), (32.75, yn_strut, 3.92), 0.24, 0.24, p["steel_black"])
    scope.beam((32.85, yn_strut, 3.92), (33.75, yn_strut, 0.26), 0.24, 0.24, p["steel_black"])
    # Digit "5" at lx in [30.3, 32.0] (center!)
    scope.beam((32.00, yn_strut, 3.92), (30.45, yn_strut, 3.92), 0.22, 0.22, p["steel_black"])
    scope.beam((32.00, yn_strut, 3.92), (31.90, yn_strut, 2.22), 0.22, 0.22, p["steel_black"])
    scope.beam((31.95, yn_strut, 2.22), (30.45, yn_strut, 2.22), 0.22, 0.22, p["steel_black"])
    scope.beam((30.45, yn_strut, 2.22), (30.35, yn_strut, 0.36), 0.22, 0.22, p["steel_black"])
    scope.beam((30.35, yn_strut, 0.36), (31.95, yn_strut, 0.36), 0.22, 0.22, p["steel_black"])
    # Digit "1" at lx in [28.7, 29.3] (viewer's right!)
    scope.beam((29.05, yn_strut, 3.98), (28.75, yn_strut, 0.26), 0.24, 0.24, p["steel_black"])

    # 3. 2F Reflective Glass Cube Entrance Atrium (lx in [35.0, 44.2], ly in [-10.6, -5.8], Z in [0.15, 7.68])
    cx0, cx1 = 35.0, 44.2
    cy0, cy1 = -10.55, -5.80
    ccx, ccy = 0.5 * (cx0 + cx1), 0.5 * (cy0 + cy1)

    # Interior 1F & 2F floor slabs, ceiling, structural columns & dark back wall (zero coplanar glass!)
    scope.box((ccx, ccy, 0.14), (cx1 - cx0 - 0.16, cy1 - cy0 - 0.16, 0.20), p["interior_floor"])
    scope.box((ccx, ccy, 4.02), (cx1 - cx0 - 0.24, cy1 - cy0 - 0.24, 0.26), p["interior_floor"])
    scope.box((ccx, ccy, 7.30), (cx1 - cx0 - 0.16, cy1 - cy0 - 0.16, 0.22), p["interior_wall"])
    scope.box((ccx, cy0 + 0.15, 3.80), (cx1 - cx0 - 0.20, 0.24, 7.20), p["interior_dark"])
    for iz_glow in (3.72, 7.12):
        scope.box((ccx, ccy - 0.4, iz_glow), (5.6, 1.4, 0.06), p["interior_glow"])
    for col_kx in (cx0 + 0.35, ccx, cx1 - 0.35):
        for col_ky in (cy0 + 0.5, cy1 - 0.35):
            scope.box((col_kx, col_ky, 3.75), (0.22, 0.22, 7.10), p["steel_charcoal"])

    # Top dark charcoal steel fascia cap & base sill
    scope.box((ccx, ccy, 7.52), (cx1 - cx0 + 0.16, cy1 - cy0 + 0.16, 0.34), p["steel_black"])
    scope.box((ccx, ccy, 0.19), (cx1 - cx0 + 0.04, cy1 - cy0 + 0.04, 0.10), p["plinth"])

    # Transparent/reflective curtain-wall glass on West (-X), North (+Y), and East (+X) faces
    for z_tier0, z_tier1 in ((0.25, 3.88), (4.16, 7.34)):
        _quad_x(scope, cx0 + 0.04, cy0 + 0.10, cy1 - 0.04, z_tier0, z_tier1, p["glass_cube"], face_east=False)
        _quad_x(scope, cx1 - 0.04, cy0 + 0.10, cy1 - 0.04, z_tier0, z_tier1, p["glass_cube"], face_east=True)
        _quad_y(scope, cx0 + 0.04, cx1 - 0.04, cy1 - 0.04, z_tier0, z_tier1, p["glass_cube"], face_south=False)
    # Slim dark steel curtain-wall mullions & 2F spandrel band
    scope.box((ccx, cy1 - 0.02, 4.02), (cx1 - cx0 + 0.06, 0.10, 0.28), p["steel_black"])
    scope.box((cx0 + 0.02, ccy, 4.02), (0.10, cy1 - cy0 + 0.06, 0.28), p["steel_black"])
    for m_i in range(6):
        mx = cx0 + (cx1 - cx0) * m_i / 5.0
        scope.box((mx, cy1 - 0.02, 3.82), (0.07, 0.10, 7.16), p["steel_black"])
    for m_j in range(4):
        my = cy0 + (cy1 - cy0) * m_j / 3.0
        scope.box((cx0 + 0.02, my, 3.82), (0.10, 0.07, 7.16), p["steel_black"])


def _build_vista_gasometer_and_context(root, p):
    """East T-junction compound wall & 3F pitched-roof building, 751 gasometer, smokestack & horizons."""
    scope = root

    # 1. East T-Junction Perimeter Compound Wall (lx = 124.5, ly in [-22.0, +24.0], Z = 0.03..3.15)
    # Closes the street vista cleanly just beyond the pipe rack end (lx=118) without road z-fighting
    scope.box((124.60, 1.0, 0.36), (0.52, 46.0, 0.66), p["brick_grey_dk"])
    scope.box((124.60, 1.0, 1.86), (0.42, 46.0, 2.34), p["wall_plaster"])
    scope.box((124.60, 1.0, 3.12), (0.62, 46.2, 0.18), p["brick_grey_dk"])
    for py_p in range(-20, 25, 4):
        scope.box((124.52, float(py_p), 1.60), (0.64, 0.48, 3.10), p["brick_grey"])

    # 2. 3-Story Terracotta-Red Pitched-Roof Building behind Compound Wall (lx in [128.0, 148.5], ly in [-11.5, +21.5])
    bx0, bx1 = 128.0, 148.5
    by0, by1 = -11.5, 21.5
    bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
    scope.box((bcx, bcy, 5.35), (bx1 - bx0, by1 - by0, 10.70), p["brick_main"])
    scope.box((bcx, bcy, 10.78), (bx1 - bx0 + 0.6, by1 - by0 + 0.6, 0.28), p["frame_white"])
    # True sloped pitched red-terracotta roof + 3 west-facing dormer gables (matching center vista of ART_01_facade!)
    scope.quad(
        (bx0 - 0.3, by1 + 0.3, 10.90),
        (bx0 - 0.3, by0 - 0.3, 10.90),
        (bcx, by0 - 0.3, 13.35),
        (bcx, by1 + 0.3, 13.35),
        p["roof_terracotta"],
    )
    scope.quad(
        (bx1 + 0.3, by0 - 0.3, 10.90),
        (bx1 + 0.3, by1 + 0.3, 10.90),
        (bcx, by1 + 0.3, 13.35),
        (bcx, by0 - 0.3, 13.35),
        p["roof_terracotta"],
    )
    scope.poly3d(((bx0, by0, 10.90), (bx1, by0, 10.90), (bcx, by0, 13.35)), p["brick_main"])
    scope.poly3d(((bx1, by1, 10.90), (bx0, by1, 10.90), (bcx, by1, 13.35)), p["brick_main"])
    for dy_dorm in (-4.5, 4.5, 13.5):
        scope.box((bx0 + 1.4, dy_dorm, 11.65), (2.6, 2.9, 1.50), p["brick_warm"])
        scope.poly3d(
            ((bx0 + 0.08, dy_dorm + 1.55, 12.40), (bx0 + 0.08, dy_dorm - 1.55, 12.40), (bx0 + 0.08, dy_dorm, 13.10)),
            p["frame_white"],
        )
        _quad_x(scope, bx0 + 0.04, dy_dorm - 0.80, dy_dorm + 0.80, 11.15, 12.28, p["facade_glass"][1], face_east=False)

    # White-trimmed window grid on west facade (lx = 128.0)
    for wy in (-8.2, -3.6, 1.0, 5.6, 10.2, 14.8, 18.6):
        for fl_z in (1.45, 4.75, 8.05):
            scope.box((bx0 - 0.05, wy, fl_z + 0.82), (0.14, 1.86, 1.74), p["frame_white"])
            _quad_x(scope, bx0 - 0.13, wy - 0.78, wy + 0.78, fl_z + 0.06, fl_z + 1.58, p["facade_glass"][0], face_east=False)

    # 3. Iconic 751 Cylindrical Steel-Frame Gasometer (79罐, center lx=158.0, ly=+56.0, Z=0..28.5)
    gx, gy = 158.0, 56.0
    r_tank = 16.0
    r_frame = 17.3
    scope.cylinder((gx, gy, 0.0), (gx, gy, 23.2), r_tank, p["gasometer_iron"], segments=28)
    scope.cylinder((gx, gy, 23.2), (gx, gy, 25.4), r_tank * 0.96, p["steel_rust"], segments=28, r2=4.2)
    n_cols = 16
    ring_pts = [
        (gx + r_frame * math.cos(2.0 * math.pi * i / n_cols), gy + r_frame * math.sin(2.0 * math.pi * i / n_cols))
        for i in range(n_cols)
    ]
    for i in range(n_cols):
        cx_a, cy_a = ring_pts[i]
        cx_b, cy_b = ring_pts[(i + 1) % n_cols]
        # Vertical external steel guide column
        scope.beam((cx_a, cy_a, 0.0), (cx_a, cy_a, 28.5), 0.44, 0.44, p["steel_charcoal"])
        # 4 horizontal circumferential ring girders & X-braces
        for rz_lo, rz_hi in ((0.0, 7.2), (7.2, 14.4), (14.4, 21.6), (21.6, 28.3)):
            scope.beam((cx_a, cy_a, rz_hi), (cx_b, cy_b, rz_hi), 0.34, 0.38, p["steel_charcoal"])
            scope.beam((cx_a, cy_a, rz_lo + 0.3), (cx_b, cy_b, rz_hi - 0.2), 0.14, 0.14, p["steel_rust"])
            scope.beam((cx_b, cy_b, rz_lo + 0.3), (cx_a, cy_a, rz_hi - 0.2), 0.14, 0.14, p["steel_rust"])

    # 4. Industrial Thermal Power Smokestack in NE Plant Skyline (lx=136.0, ly=+70.0, Z=0..37.5)
    sx, sy = 136.0, 70.0
    scope.cylinder((sx, sy, 0.0), (sx, sy, 6.0), 2.85, p["brick_dark"], segments=20, r2=2.55)
    scope.cylinder((sx, sy, 6.0), (sx, sy, 31.0), 2.52, p["conc_weathered"], segments=20, r2=1.62)
    scope.cylinder((sx, sy, 31.0), (sx, sy, 34.2), 1.62, p["poster_red"], segments=20, r2=1.50)
    scope.cylinder((sx, sy, 34.2), (sx, sy, 37.5), 1.50, p["conc_cream"], segments=20, r2=1.38)

    # 5. Surrounding 751 Industrial Context Massing (strictly inside lx in [-128.0, +210.0], ly in [-96.0, +96.0])
    context_halls = (
        # South-East street frontage beyond cross-alley (set back south of ly=-12.0 sidewalk & east of A3 lx=62!)
        (65.0, 118.0, -34.0, -12.6, 10.4, "brick_buff", "conc_weathered"),
        (128.0, 168.0, -48.0, -14.0, 11.8, "brick_grey", "conc_cream"),
        # Far East skyline closure behind T-junction building
        (156.0, 204.0, -28.0, 32.0, 15.6, "brick_dark", "conc_weathered"),
        # North industrial plant background halls
        (-65.0, -8.0, 36.0, 78.0, 12.2, "brick_grey", "conc_weathered"),
        (2.0, 68.0, 36.0, 82.0, 13.8, "brick_main", "conc_cream"),
        (74.0, 126.0, 36.0, 84.0, 11.6, "brick_buff_dk", "conc_weathered"),
        # South industrial/creative blocks
        (-68.0, 4.0, -68.0, -26.0, 11.4, "brick_main", "conc_weathered"),
        (12.0, 78.0, -76.0, -36.0, 14.2, "brick_grey", "conc_cream"),
        (86.0, 152.0, -78.0, -38.0, 12.8, "brick_buff", "conc_weathered"),
        # West rear street & vista closure behind Main camera (lx >= -128.5, clear of [-120..160] road!)
        (-86.0, -24.0, 9.0, 34.0, 9.6, "brick_main", "conc_cream"),
        (-86.0, -12.0, -34.0, -12.5, 10.2, "brick_buff", "conc_weathered"),
        (-128.5, -120.6, -32.0, 32.0, 13.5, "brick_grey", "conc_cream"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk) in enumerate(context_halls):
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        w, d = x1 - x0, y1 - y0
        scope.box((cx, cy, 0.5 * h), (w, d, h), p[wk])
        scope.box((cx, cy, 0.16), (w + 0.2, d + 0.2, 0.32), p["plinth"])
        scope.box((cx, cy, h + 0.15), (w + 0.36, d + 0.36, 0.30), p[tk])
        # Simple rhythmic recessed steel window bands on primary street-facing side
        face_s = cy > 0.0
        fy = y0 if face_s else y1
        sgn = -1.0 if face_s else 1.0
        n_b = max(3, int(w // 5.5))
        step_x = w / n_b
        n_fl = max(2, int(h // 3.8))
        for kb in range(n_b):
            wx = x0 + (kb + 0.5) * step_x
            scope.box((wx - 0.5 * step_x, fy + sgn * 0.07, 0.5 * h), (0.28, 0.14, h), p[tk])
            for fl in range(n_fl):
                wz0 = 1.0 + fl * 3.65
                if wz0 + 2.0 < h - 0.4:
                    scope.box((wx, fy + sgn * 0.05, wz0 + 0.96), (step_x * 0.62, 0.10, 1.92), p["steel_charcoal"])
                    _quad_y(
                        scope,
                        wx - step_x * 0.28,
                        wx + step_x * 0.28,
                        fy + sgn * 0.11,
                        wz0 + 0.08,
                        wz0 + 1.84,
                        p["facade_glass"][(idx + kb + fl) % 4],
                        face_south=face_s,
                    )


def build_landmark(ir, root):
    """Build all C02 art751 751 D·Park landmark and industrial plant architecture."""
    p = _palette(ir)
    _build_north_brick_factory(root, p)
    _build_south_751_exhibition_complex(root, p)
    _build_vista_gasometer_and_context(root, p)
