"""751 D-Park (C02 art751) — 1950s Red-Brick Factory, Perforated Brick Annex, A3 Hall & Middle St.

Implements:
1. 751 North Road (`751北路`, `Main` / `Offset` / `Ref_ART_01_facade`, cross-checked with `C02-F`, `C02-R`, `C02-D`):
   - North 1950s red-brick factory (`ly in [8.8, 30.0]`) with rhythmic pilasters, pale lime-mortar courses,
     upper clerestory windows, modern glazed showroom bay (`storefront.display`, `clear_depth = 2.20 m`),
     projecting crisp white portal doorway frame (`lx = 19.5`, `C02-D`), plum-curtained right workshop window,
     and rooftop white domed ventilator cupola (`lx = 12.2, ly = 13.6`, `C02-D` & `C02-F`).
   - North 1-story red-brick annex (`lx in [29.6, 40.8], ly in [4.25, 8.80]`, `C02-F` right foreground) with
     grey-brick east corner quoining, pale concrete cornice, and vertical honeycomb perforated brick vent
     opening (`镂空砖洞`, `lx in [34.6, 36.2]`) beneath the cantilevered `Z = 7.55 m` overhead steam main.
   - South 1F dark-charcoal steel `"751"` gallery arcade (`3 x storefront.display`, `clear_depth = 2.10 m`),
     2F reflective glass cube atrium, warm-buff brick A3 exhibition hall asymmetric west gable (`lx = 20.5`),
     east T-junction wall & 3F terracotta-roofed building, 751 gasometer (`79罐`), and **twin western thermal
     power smokestacks + steel headframe** (`C02-F` west horizon) without blocking the western street corridor.
2. Isolated 751 Middle Street (`751中街`, `Ref_ART_02_closeup` at `(-25.6, -61.5)` behind A3 Hall):
   - Dedicated `36 deg` closeup red-brick factory wall with dense pale lime-mortar joints, cream corbels, and
     tall narrow multi-pane black steel-sash windows with top security bars behind `street.py`'s 3-tier pipes
     and pale-grey X-lattice truss post.
"""

from __future__ import annotations

import math
from math import pi, radians
from random import Random

from beijing_assets.storefront import display as storefront_display
from street import MIDDLE_ST_ORIGIN, MIDDLE_ST_YAW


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
        "brick_main": make("brick_main", "#a3533f", rough=0.83),
        "brick_warm": make("brick_warm", "#b8644d", rough=0.81),
        "brick_salmon": make("brick_salmon", "#c17159", rough=0.80),
        "brick_dark": make("brick_dark", "#7a3b2c", rough=0.86),
        "brick_soot": make("brick_soot", "#5c2e23", rough=0.88),
        "mortar_pale": make("mortar_pale", "#cbc3b4", rough=0.82),
        "brick_buff": make("brick_buff", "#a97862", rough=0.83),
        "brick_buff_lt": make("brick_buff_lt", "#bc8b73", rough=0.81),
        "brick_buff_dk": make("brick_buff_dk", "#895e4b", rough=0.85),
        "brick_grey": make("brick_grey", "#797670", rough=0.84),
        "brick_grey_dk": make("brick_grey_dk", "#5d5b57", rough=0.86),
        "conc_cream": make("conc_cream", "#d8d0c0", rough=0.75),
        "conc_portal": make("conc_portal", "#ebe5d8", rough=0.70),
        "conc_weathered": make("conc_weathered", "#aba498", rough=0.81),
        "wall_plaster": make("wall_plaster", "#cfcbc2", rough=0.79),
        "plinth": make("plinth", "#5a5854", rough=0.83),
        "roof_dark": make("roof_dark", "#464543", rough=0.84),
        "roof_terracotta": make("roof_terracotta", "#7d3d33", rough=0.78),
        "steel_black": make("steel_black", "#1f2226", "metal", rough=0.41, metal=0.54),
        "steel_charcoal": make("steel_charcoal", "#2b2f35", "metal", rough=0.44, metal=0.56),
        "steel_rust": make("steel_rust", "#594136", "metal", rough=0.58, metal=0.44),
        "gasometer_iron": make("gasometer_iron", "#3d4247", "metal", rough=0.50, metal=0.52),
        "crane_yellow": make("crane_yellow", "#b88428", "metal", rough=0.48, metal=0.35),
        "frame_white": make("frame_white", "#e8e6df", rough=0.55),
        "curtain_plum": make("curtain_plum", "#5d4958", rough=0.78),
        "plaque_blue": make("plaque_blue", "#23548c", rough=0.52),
        "poster_red": make("poster_red", "#a82428", rough=0.64),
        "poster_blue": make("poster_blue", "#2c4c78", rough=0.64),
        "poster_ochre": make("poster_ochre", "#cc7a29", rough=0.64),
        "sign_white": make("sign_white", "#f2f0ea", rough=0.42),
        "glass_clear": make("glass_clear", "#879fa8", "glass", rough=0.09, metal=0.04),
        "glass_cube": make("glass_cube", "#6a8490", "glass", rough=0.08, metal=0.08),
        "interior_dark": make("interior_dark", "#16191e", rough=0.85),
        "interior_wall": make("interior_wall", "#353330", rough=0.80),
        "interior_floor": make("interior_floor", "#484744", rough=0.70),
        "interior_glow": make("interior_glow", "#f0e2c8", rough=0.40, emit=0.75),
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
    """Weathered 1950s red-brick masonry segment facing South (-Y) with pale lime-mortar joints."""
    w, h = x1 - x0, z1 - z0
    if w <= 0.03 or h <= 0.03:
        return
    cx, cz = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
    scope.box((cx, y_wall + 0.5 * wall_t, cz), (w, wall_t, h), p["brick_main"])
    step_z = 0.16 if fine_mortar else 0.28
    tones = (p["brick_warm"], p["brick_salmon"], p["brick_dark"], p["brick_soot"], p["brick_main"])
    z = z0 + 0.12
    row = 0
    while z < z1 - 0.06:
        if fine_mortar or (row % 2 == 0):
            scope.box((cx, y_wall - 0.006, z), (w - 0.02, 0.012, 0.020), p["mortar_pale"])
        if rng.random() < (0.72 if fine_mortar else 0.55):
            pw = min(w - 0.04, rng.uniform(0.24, 0.78))
            if pw > 0.10:
                px = rng.uniform(x0 + 0.5 * pw + 0.01, x1 - 0.5 * pw - 0.01)
                scope.box((px, y_wall - 0.010, z + 0.5 * step_z),
                          (pw, 0.018, min(step_z * 0.75, 0.11)), tones[rng.randrange(len(tones))])
        if fine_mortar and row % 2 == 1 and w > 0.45:
            n_v = max(1, int(w / 0.56))
            for vk in range(n_v):
                vx = x0 + (vk + 0.35 + 0.3 * ((row + vk) % 2)) * (w / n_v)
                if x0 + 0.04 < vx < x1 - 0.04:
                    scope.box((vx, y_wall - 0.007, z + 0.075), (0.018, 0.012, 0.11), p["mortar_pale"])
        z += step_z
        row += 1


def _industrial_steel_window_south(scope, p, x0, x1, y_wall, z0, z1, cols=3, rows=4, top_bars=False):
    w, h = x1 - x0, z1 - z0
    cx, cz = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
    y_glass = y_wall + 0.18
    scope.box((x0 + 0.03, y_wall + 0.11, cz), (0.06, 0.22, h), p["brick_dark"])
    scope.box((x1 - 0.03, y_wall + 0.11, cz), (0.06, 0.22, h), p["brick_dark"])
    scope.box((cx, y_wall + 0.11, z1 - 0.03), (w, 0.22, 0.06), p["conc_weathered"])
    scope.box((cx, y_wall + 0.05, z0 - 0.045), (w + 0.10, 0.30, 0.09), p["conc_weathered"])
    _quad_y(scope, x0 + 0.04, x1 - 0.04, y_glass, z0 + 0.02, z1 - 0.04, p["glass_clear"], face_south=True)
    y_mull = y_glass - 0.035
    for c_i in range(cols + 1):
        mx = (x0 + 0.05) + (w - 0.10) * c_i / cols
        scope.box((mx, y_mull, cz), (0.062 if c_i in (0, cols) else 0.040, 0.07, h - 0.04), p["steel_black"])
    for r_i in range(rows + 1):
        mz = (z0 + 0.03) + (h - 0.07) * r_i / rows
        scope.box((cx, y_mull, mz), (w - 0.08, 0.07, 0.062 if r_i in (0, rows) else 0.040), p["steel_black"])
    if top_bars and rows >= 2:
        zt0 = (z0 + 0.03) + (h - 0.07) * (rows - 1) / rows
        zt1 = z1 - 0.04
        n_bars = max(5, int(w / 0.11))
        for b_i in range(1, n_bars):
            bx = x0 + 0.05 + (w - 0.10) * b_i / n_bars
            scope.box((bx, y_mull - 0.015, 0.5 * (zt0 + zt1)), (0.018, 0.025, zt1 - zt0), p["steel_black"])


def _perforated_brick_vent_south(scope, p, x0, x1, y_front, z0, z1, seed=751):
    """3D honeycomb perforated grey/red-brick vent wall (`镂空砖洞`, `C02-F` right foreground!)."""
    rng = Random(seed)
    w, h = x1 - x0, z1 - z0
    cx, cz = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
    scope.box((cx, y_front + 0.55, cz), (w + 0.24, 0.90, h + 0.16), p["interior_dark"])
    scope.box((cx, y_front + 0.08, z1 + 0.04), (w + 0.12, 0.22, 0.08), p["conc_weathered"])
    course_h = 0.092
    pitch_x = 0.27
    n_rows = max(4, int(h / course_h))
    step = h / n_rows
    tones = (p["brick_grey"], p["brick_grey_dk"], p["brick_dark"], p["mortar_pale"])
    for r in range(n_rows):
        zc = z0 + (r + 0.5) * step
        bx = x0 + 0.10 + (0.5 * pitch_x if r % 2 else 0.0)
        while bx < x1 - 0.05:
            left = max(x0 + 0.01, bx - 0.095)
            right = min(x1 - 0.01, bx + 0.095)
            if right - left >= 0.06:
                scope.box((0.5 * (left + right), y_front + 0.10, zc),
                          (right - left, 0.19, step * 0.74), tones[rng.randrange(len(tones))])
            bx += pitch_x


def _build_north_brick_factory_and_annex(root, p):
    """North 1950s red-brick factory (`ly in [8.8, 30.0]`), rooftop cupola & 1F perforated-vent annex."""
    rng = Random(75101)
    y_s, y_n = 8.80, 30.00
    wall_t = 0.40

    # Deep dark workshop interior hall behind all north windows & white portal (`ly in [9.25, 29.8]`)
    root.box((45.0, 19.5, 0.10), (133.6, 20.6, 0.20), p["interior_floor"])
    root.box((45.0, y_n - 0.22, 4.70), (134.0, 0.44, 9.40), p["brick_dark"])
    root.box((-21.78, 19.4, 4.50), (0.44, 21.2, 9.00), p["brick_main"])
    root.box((111.78, 19.4, 4.70), (0.44, 21.2, 9.40), p["brick_main"])
    root.box((45.0, 16.8, 4.65), (132.0, 0.25, 9.10), p["interior_dark"])
    root.box((45.0, 13.0, 8.85), (132.0, 7.60, 0.22), p["interior_wall"])
    root.box((32.0, 12.15, 6.55), (104.0, 0.36, 0.58), p["crane_yellow"])
    for cx_col in range(-15, 108, 13):
        root.box((float(cx_col), 12.35, 4.40), (0.38, 0.42, 8.60), p["steel_charcoal"])

    # Western Clerestory & Pilaster Factory Wing (`lx in [-22.0, +27.65]`, eaves Z = 8.42, ridge Z = 10.32)
    west_pilasters = (-21.75, -15.25, -8.75, -2.25, 3.35, 9.35, 17.35, 21.85, 27.65)
    root.box((2.82, y_s + 0.20, 0.14), (49.65, 0.46, 0.28), p["plinth"])
    root.box((2.82, y_s + 0.18, 5.60), (49.65, 0.46, 0.22), p["conc_cream"])
    root.box((2.82, y_s + 0.17, 7.86), (49.65, 0.48, 0.64), p["conc_cream"])
    root.box((2.82, y_s + 0.02, 8.30), (49.85, 0.78, 0.24), p["conc_weathered"])
    root.quad((-22.05, y_s - 0.16, 8.42), (27.65, y_s - 0.16, 8.42),
              (27.65, 19.40, 10.32), (-22.05, 19.40, 10.32), p["roof_dark"])
    root.quad((27.65, y_n + 0.16, 8.42), (-22.05, y_n + 0.16, 8.42),
              (-22.05, 19.40, 10.32), (27.65, 19.40, 10.32), p["roof_dark"])

    # Signature cylindrical white domed rooftop ventilator cupola (`C02-D` & `C02-F` skyline anchor!)
    cup_x, cup_y = 12.2, 13.6
    root.cylinder((cup_x, cup_y, 8.90), (cup_x, cup_y, 11.45), 1.48, p["frame_white"], 18)
    root.cylinder((cup_x, cup_y, 11.45), (cup_x, cup_y, 12.25), 1.45, p["conc_cream"], 18, r2=0.45)
    root.cylinder((cup_x, cup_y, 12.25), (cup_x, cup_y, 13.60), 0.05, p["steel_charcoal"], 8)

    for idx in range(len(west_pilasters) - 1):
        px0, px1 = west_pilasters[idx], west_pilasters[idx + 1]
        b0, b1 = px0 + 0.26, px1 - 0.26
        fine = px1 > -3.0
        root.box((px0, y_s + 0.12, 4.25), (0.50, 0.52, 7.94), p["brick_warm" if idx >= 4 else "conc_cream"])
        root.box((px0, y_s + 0.10, 0.20), (0.56, 0.58, 0.40), p["plinth"])

        # Upper clerestory horizontal ribbon window (Z = 5.90..7.36)
        _weathered_brick_panel_south(root, p, b0, b1, y_s, wall_t, 5.72, 5.92, rng, fine_mortar=fine)
        _weathered_brick_panel_south(root, p, b0, b0 + 0.38, y_s, wall_t, 5.92, 7.54, rng, fine_mortar=fine)
        _weathered_brick_panel_south(root, p, b1 - 0.38, b1, y_s, wall_t, 5.92, 7.54, rng, fine_mortar=fine)
        _industrial_steel_window_south(root, p, b0 + 0.38, b1 - 0.38, y_s, 5.92, 7.36, cols=3, rows=1)

        if idx == 5:
            # BAY [9.35..17.35]: Large dark-framed industrial glass showroom bay (`C02-D` center-left!)
            # Wired with `storefront.display(..., clear_depth = 2.20)` at lx = 13.35!
            _weathered_brick_panel_south(root, p, b0, 10.05, y_s, wall_t, 0.28, 5.48, rng, fine_mortar=True)
            _weathered_brick_panel_south(root, p, 16.65, b1, y_s, wall_t, 0.28, 5.48, rng, fine_mortar=True)
            _weathered_brick_panel_south(root, p, 10.05, 16.65, y_s, wall_t, 4.66, 5.48, rng, fine_mortar=True)
            _quad_y(root, 10.08, 16.62, y_s + 0.08, 0.20, 4.64, p["glass_clear"], face_south=True)
            # Mullions placed at 10.08, 11.75, 14.95, 16.62 (completely outside display bay [12.6, 14.1]!)
            for mx_s in (10.08, 11.75, 14.95, 16.62):
                root.box((mx_s, y_s + 0.05, 2.42), (0.08, 0.10, 4.44), p["steel_black"])
            root.box((13.35, y_s + 0.05, 3.30), (6.54, 0.10, 0.07), p["steel_black"])
            storefront_display(
                root.child((13.35, y_s + 0.22, 0.20), 0.0),
                2.80,
                1,
                p["steel_black"],
                p["interior_glow"],
                p["conc_cream"],
                (p["poster_ochre"], p["poster_blue"], p["sign_white"]),
                clear_depth=2.20,
            )

        elif idx == 6:
            # BAY [17.35..21.85]: Signature Crisp White Projecting Portal Frame (`白色门套`, `C02-D` center-right!)
            _weathered_brick_panel_south(root, p, b0, 18.05, y_s, wall_t, 0.28, 5.48, rng, fine_mortar=True)
            _weathered_brick_panel_south(root, p, 21.15, b1, y_s, wall_t, 0.28, 5.48, rng, fine_mortar=True)
            _weathered_brick_panel_south(root, p, 18.05, 21.15, y_s, wall_t, 4.68, 5.48, rng, fine_mortar=True)
            # Dark glazed surround + bold white architectural portal jambs & lintel (`lx = 19.60`)
            _quad_y(root, 18.10, 21.10, y_s + 0.16, 0.20, 4.64, p["glass_clear"], face_south=True)
            root.box((18.52, y_s - 0.04, 1.92), (0.34, 0.56, 3.56), p["conc_portal"])
            root.box((20.68, y_s - 0.04, 1.92), (0.34, 0.56, 3.56), p["conc_portal"])
            root.box((19.60, y_s - 0.05, 3.54), (2.52, 0.60, 0.34), p["conc_portal"])
            root.box((17.80, y_s - 0.015, 2.25), (0.28, 0.03, 0.24), p["plaque_blue"])

        elif idx == 7:
            # BAY [21.85..27.65]: Large dark-framed steel window with plum-purple curtain drapes (`C02-D` right!)
            _weathered_brick_panel_south(root, p, b0, 22.40, y_s, wall_t, 0.28, 5.48, rng, fine_mortar=True)
            _weathered_brick_panel_south(root, p, 27.10, b1, y_s, wall_t, 0.28, 5.48, rng, fine_mortar=True)
            _weathered_brick_panel_south(root, p, 22.40, 27.10, y_s, wall_t, 4.68, 5.48, rng, fine_mortar=True)
            _quad_y(root, 22.45, 27.05, y_s + 0.12, 0.45, 4.64, p["glass_clear"], face_south=True)
            # Plum interior curtain panels recessed behind glass at `y_s + 0.26`
            _quad_y(root, 22.52, 24.45, y_s + 0.26, 0.50, 4.56, p["curtain_plum"], face_south=True)
            _quad_y(root, 25.15, 26.98, y_s + 0.26, 0.50, 4.56, p["curtain_plum"], face_south=True)
            for mx_r in (22.45, 24.75, 27.05):
                root.box((mx_r, y_s + 0.08, 2.54), (0.08, 0.09, 4.20), p["steel_black"])
            root.box((24.75, y_s + 0.08, 2.65), (4.60, 0.09, 0.07), p["steel_black"])

        else:
            win_x0, win_x1 = b0 + 0.58, b1 - 0.58
            _weathered_brick_panel_south(root, p, b0, b1, y_s, wall_t, 0.28, 1.35, rng, fine_mortar=fine)
            _weathered_brick_panel_south(root, p, b0, win_x0, y_s, wall_t, 1.35, 4.68, rng, fine_mortar=fine)
            _weathered_brick_panel_south(root, p, win_x1, b1, y_s, wall_t, 1.35, 4.68, rng, fine_mortar=fine)
            _weathered_brick_panel_south(root, p, b0, b1, y_s, wall_t, 4.68, 5.48, rng, fine_mortar=fine)
            _industrial_steel_window_south(root, p, win_x0, win_x1, y_s, 1.35, 4.68, cols=3, rows=4, top_bars=True)

    root.box((27.65, y_s + 0.13, 4.65), (0.52, 0.52, 8.74), p["conc_cream"])

    # Central & Eastern Full-Height Red-Brick Factory Wing (`lx in [27.65, 112.0]`, eaves Z = 9.40)
    east_span = 112.0 - 27.65
    east_cx = 0.5 * (27.65 + 112.0)
    root.box((east_cx, y_s + 0.20, 0.14), (east_span, 0.46, 0.28), p["plinth"])
    root.box((east_cx, y_s + 0.12, 9.20), (east_span + 0.15, 0.56, 0.22), p["brick_dark"])
    root.box((east_cx, y_s + 0.03, 9.39), (east_span + 0.30, 0.76, 0.18), p["conc_weathered"])
    root.quad((27.65, y_s - 0.16, 9.48), (112.05, y_s - 0.16, 9.48),
              (112.05, 19.40, 11.02), (27.65, 19.40, 11.02), p["roof_dark"])
    root.quad((112.05, y_n + 0.16, 9.48), (27.65, y_n + 0.16, 9.48),
              (27.65, 19.40, 11.02), (112.05, 19.40, 11.02), p["roof_dark"])

    east_pilasters = [27.65 + 6.48 * k for k in range(14)]
    for idx in range(len(east_pilasters) - 1):
        px0, px1 = east_pilasters[idx], east_pilasters[idx + 1]
        b0, b1 = px0 + 0.24, px1 - 0.24
        bcx = 0.5 * (b0 + b1)
        fine = px0 < 62.0
        root.box((px1, y_s + 0.14, 4.70), (0.48, 0.50, 8.84), p["brick_dark"])
        root.box((px1, y_s + 0.08, 8.95), (0.56, 0.62, 0.38), p["conc_cream"])
        w1_a, w1_b = bcx - 1.86, bcx - 0.80
        w2_a, w2_b = bcx + 0.80, bcx + 1.86
        _weathered_brick_panel_south(root, p, b0, b1, y_s, wall_t, 0.28, 1.32, rng, fine_mortar=fine)
        _weathered_brick_panel_south(root, p, b0, b1, y_s, wall_t, 3.82, 4.42, rng, fine_mortar=fine)
        _weathered_brick_panel_south(root, p, b0, b1, y_s, wall_t, 7.52, 9.10, rng, fine_mortar=fine)
        for z_lo, z_hi in ((1.32, 3.82), (4.42, 7.52)):
            _weathered_brick_panel_south(root, p, b0, w1_a, y_s, wall_t, z_lo, z_hi, rng, fine_mortar=fine)
            _weathered_brick_panel_south(root, p, w1_b, w2_a, y_s, wall_t, z_lo, z_hi, rng, fine_mortar=fine)
            _weathered_brick_panel_south(root, p, w2_b, b1, y_s, wall_t, z_lo, z_hi, rng, fine_mortar=fine)
        _industrial_steel_window_south(root, p, w1_a, w1_b, y_s, 1.32, 3.82, cols=2, rows=3)
        _industrial_steel_window_south(root, p, w2_a, w2_b, y_s, 1.32, 3.82, cols=2, rows=3)
        _industrial_steel_window_south(root, p, w1_a, w1_b, y_s, 4.42, 7.52, cols=2, rows=4, top_bars=True)
        _industrial_steel_window_south(root, p, w2_a, w2_b, y_s, 4.42, 7.52, cols=2, rows=4, top_bars=True)

    # =========================================================================
    # SIGNATURE 1F RED-BRICK ANNEX WITH PERFORATED BRICK VENT (`C02-F` RIGHT FOREGROUND!)
    # `lx in [29.6, 40.8], ly in [4.25, 8.80], Z in [0.0, 3.66]` — directly behind the
    # `ly = 4.05, Z = 7.55` giant cantilevered steam pipe & east of Lattice Pylon #2 (`lx = 28.5`)!
    # =========================================================================
    ax0, ax1 = 29.65, 40.80
    ay0, ay1 = 4.25, 8.80
    acx, acy = 0.5 * (ax0 + ax1), 0.5 * (ay0 + ay1)
    root.box((acx, acy, 0.16), (ax1 - ax0 + 0.08, ay1 - ay0 + 0.06, 0.32), p["plinth"])
    # Solid annex mass split around the central perforated brick vent `lx in [34.55, 36.15]`
    _weathered_brick_panel_south(root, p, ax0, 34.55, ay0, 0.42, 0.32, 3.24, rng, fine_mortar=True)
    _weathered_brick_panel_south(root, p, 36.15, ax1 - 0.55, ay0, 0.42, 0.32, 3.24, rng, fine_mortar=True)
    _perforated_brick_vent_south(root, p, 34.55, 36.15, ay0 + 0.02, 0.32, 2.94, seed=7512)
    _weathered_brick_panel_south(root, p, 34.55, 36.15, ay0, 0.42, 2.98, 3.24, rng, fine_mortar=True)
    # East grey-brick corner return wall (`C02-F` right edge!) & west glazed shop/guard window (`C02-R`!)
    root.box((ax1 - 0.28, acy, 1.78), (0.56, ay1 - ay0, 2.92), p["brick_grey_dk"])
    root.box((acx, ay0 + 2.35, 1.78), (ax1 - ax0 - 0.4, 3.90, 2.92), p["brick_main"])
    root.box((ax0 + 0.05, 5.65, 1.72), (0.14, 1.80, 1.95), p["steel_black"])
    _quad_x(root, ax0 - 0.03, 4.82, 6.48, 0.80, 2.62, p["facade_glass"][1], face_east=False)
    # Continuous pale concrete frieze & roof cap (`Z = 3.24..3.66 m`, `C02-F` right!)
    root.box((acx, acy - 0.04, 3.44), (ax1 - ax0 + 0.16, ay1 - ay0 + 0.16, 0.40), p["conc_cream"])
    root.box((acx, acy - 0.06, 3.66), (ax1 - ax0 + 0.28, ay1 - ay0 + 0.24, 0.08), p["steel_black"])

    # Vertical exhibition poster board at `lx = 29.05, ly = 4.55` (between Lattice #2 and annex!)
    root.box((29.05, 4.55, 1.54), (0.14, 1.04, 2.16), p["frame_white"])
    root.box((28.97, 4.55, 1.92), (0.03, 0.92, 1.22), p["poster_blue"])
    root.box((28.96, 4.35, 1.12), (0.03, 0.52, 0.80), p["poster_red"])
    root.text_3d("751", (28.94, 4.55, 2.15), 0.34, p["sign_white"],
                 local_yaw=-pi * 0.5, max_width=0.78, bold=True, depth=0.024)


def _build_south_751_exhibition_complex(root, p):
    """South A3 warm-brick asymmetric gable, 1F dark-steel '751' arcade (`storefront.display`) & 2F glass cube."""
    rng = Random(75102)

    # 1. Warm-Buff Brick Exhibition Hall (A3): `lx in [20.5, 62.0], ly in [-33.0, -10.8]`
    x_w, x_e = 20.50, 62.00
    y_n_a3, y_ridge, y_s_a3 = -10.80, -21.50, -33.00
    z_n_a3, z_ridge, z_s_a3 = 9.80, 12.92, 12.28

    root.box((0.5 * (x_w + x_e), 0.5 * (y_n_a3 + y_s_a3), 0.15),
             (x_e - x_w + 0.2, y_n_a3 - y_s_a3 + 0.2, 0.30), p["plinth"])
    root.quad((x_w, y_n_a3, 0.28), (x_w, y_ridge, 0.28), (x_w, y_ridge, z_ridge), (x_w, y_n_a3, z_n_a3), p["brick_buff"])
    root.quad((x_w, y_ridge, 0.28), (x_w, y_s_a3, 0.28), (x_w, y_s_a3, z_s_a3), (x_w, y_ridge, z_ridge), p["brick_buff"])
    root.quad((x_e, y_ridge, 0.28), (x_e, y_n_a3, 0.28), (x_e, y_n_a3, z_n_a3), (x_e, y_ridge, z_ridge), p["brick_buff_dk"])
    root.quad((x_e, y_s_a3, 0.28), (x_e, y_ridge, 0.28), (x_e, y_ridge, z_ridge), (x_e, y_s_a3, z_s_a3), p["brick_buff_dk"])
    _quad_y(root, x_w, x_e, y_n_a3, 0.28, z_n_a3, p["brick_buff"], face_south=False)
    _quad_y(root, x_w, x_e, y_s_a3, 0.28, z_s_a3, p["brick_buff_dk"], face_south=True)
    root.quad((x_w, y_n_a3, z_n_a3), (x_w, y_ridge, z_ridge), (x_e, y_ridge, z_ridge), (x_e, y_n_a3, z_n_a3), p["roof_dark"])
    root.quad((x_w, y_ridge, z_ridge), (x_w, y_s_a3, z_s_a3), (x_e, y_s_a3, z_s_a3), (x_e, y_ridge, z_ridge), p["roof_dark"])
    root.beam((x_w + 0.10, y_n_a3 - 0.05, z_n_a3 + 0.09), (x_w + 0.10, y_ridge, z_ridge + 0.09), 0.52, 0.20, p["conc_weathered"])
    root.beam((x_w + 0.10, y_ridge, z_ridge + 0.09), (x_w + 0.10, y_s_a3 + 0.05, z_s_a3 + 0.09), 0.52, 0.20, p["conc_weathered"])

    for py_pil in (-10.98, -14.6, -18.2, -21.5, -25.4, -29.2, -32.82):
        zp_top = z_n_a3 + (z_ridge - z_n_a3) * ((y_n_a3 - py_pil) / (y_n_a3 - y_ridge)) - 0.15 if py_pil >= y_ridge else (
            z_ridge + (z_s_a3 - z_ridge) * ((y_ridge - py_pil) / (y_ridge - y_s_a3)) - 0.15
        )
        root.box((x_w - 0.035, py_pil, 0.5 * (0.30 + zp_top)), (0.07, 0.36, zp_top - 0.30), p["brick_buff_dk"])

    # Blue "A3" Building Plaque on West gable (`lx = 20.45, ly = -13.20, Z = 9.60`, visible in BOTH `ART_01_facade` & `C02-F`!)
    root.box((20.45, -13.20, 9.60), (0.05, 0.84, 0.78), p["plaque_blue"])
    root.text_3d("A3", (20.415, -13.20, 9.60), 0.41, p["sign_white"],
                 local_yaw=-pi * 0.5, max_width=0.68, bold=True, depth=0.026)
    root.box((36.5, -10.74, 8.85), (0.84, 0.05, 0.78), p["plaque_blue"])

    # Set-back low grey wing (`lx in [-14.0, +12.5], ly in [-25.0, -14.2], Z = 0..6.1`) leaving open sky behind 4 flagpoles!
    root.box((-0.75, -19.6, 3.00), (26.5, 10.8, 6.00), p["brick_grey"])
    root.box((-0.75, -19.5, 6.08), (26.9, 11.1, 0.22), p["conc_weathered"])

    # 2. 1F Dark-Charcoal Steel I-Beam & Glass Gallery Arcade (`lx in [-6.0, +35.0], ly in [-10.6, -6.6]`)
    #    Wired with 3 `storefront.display` bays (`b in (3, 5, 7)` -> `clear_depth = 2.10 m`, back wall at `ly = -10.45`!)
    y_arc_n = -6.60
    root.box((10.65, -8.70, 0.12), (33.1, 3.70, 0.20), p["interior_floor"])
    root.box((10.65, -8.55, 4.18), (33.3, 4.10, 0.24), p["interior_wall"])
    root.box((10.65, -10.45, 2.20), (33.1, 0.24, 4.00), p["interior_dark"])
    root.box((-5.85, -8.60, 2.20), (0.24, 3.95, 4.00), p["steel_charcoal"])
    root.box((14.50, y_arc_n + 0.04, 4.20), (41.2, 0.44, 0.34), p["steel_black"])
    root.box((14.50, -8.60, 4.34), (41.0, 4.05, 0.08), p["roof_dark"])
    root.box((10.60, y_arc_n + 0.02, 0.18), (33.2, 0.32, 0.12), p["plinth"])

    n_arc_bays = 10
    arc_step = 33.2 / n_arc_bays
    display_idx = 2
    for b in range(n_arc_bays + 1):
        col_x = -6.0 + b * arc_step
        root.box((col_x, y_arc_n + 0.06, 2.10), (0.24, 0.28, 3.92), p["steel_black"])
        if b < n_arc_bays:
            gx0, gx1 = col_x + 0.14, col_x + arc_step - 0.14
            mid_x = 0.5 * (gx0 + gx1)
            _quad_y(root, gx0, gx1, y_arc_n - 0.22, 0.24, 4.02, p["glass_clear"], face_south=False)
            root.box((mid_x, y_arc_n - 0.18, 3.18), (gx1 - gx0, 0.08, 0.06), p["steel_charcoal"])
            if b in (3, 5, 7):
                # Open full-width display bay (`yaw = pi` -> `+Y_bay` points South `-Y` into `ly = -7.0..-10.4`!)
                storefront_display(
                    root.child((mid_x, -7.00, 0.20), pi),
                    2.40,
                    display_idx,
                    p["steel_charcoal"],
                    p["interior_glow"],
                    p["conc_cream"],
                    (p["poster_red"], p["poster_ochre"], p["poster_blue"], p["sign_white"]),
                    clear_depth=2.10,
                )
                display_idx += 1
            else:
                root.box((mid_x, y_arc_n - 0.18, 2.10), (0.06, 0.08, 3.74), p["steel_charcoal"])

    # Solid warm-brick bay (`lx in [27.2, 35.0]`) with giant 3.6 m dark-steel `"7 5 1"` structural facade struts!
    root.box((31.10, -8.62, 2.16), (7.80, 3.96, 4.02), p["brick_buff"])
    yn_strut = y_arc_n + 0.10
    root.beam((34.35, yn_strut, 3.92), (32.75, yn_strut, 3.92), 0.24, 0.24, p["steel_black"])
    root.beam((32.85, yn_strut, 3.92), (33.75, yn_strut, 0.26), 0.24, 0.24, p["steel_black"])
    root.beam((32.00, yn_strut, 3.92), (30.45, yn_strut, 3.92), 0.22, 0.22, p["steel_black"])
    root.beam((32.00, yn_strut, 3.92), (31.90, yn_strut, 2.22), 0.22, 0.22, p["steel_black"])
    root.beam((31.95, yn_strut, 2.22), (30.45, yn_strut, 2.22), 0.22, 0.22, p["steel_black"])
    root.beam((30.45, yn_strut, 2.22), (30.35, yn_strut, 0.36), 0.22, 0.22, p["steel_black"])
    root.beam((30.35, yn_strut, 0.36), (31.95, yn_strut, 0.36), 0.22, 0.22, p["steel_black"])
    root.beam((29.05, yn_strut, 3.98), (28.75, yn_strut, 0.26), 0.24, 0.24, p["steel_black"])

    # 3. 2F Reflective Glass Cube Entrance Atrium (`lx in [35.0, 44.2], ly in [-10.55, -5.80], Z = 0.15..7.68`)
    cx0, cx1, cy0, cy1 = 35.0, 44.2, -10.55, -5.80
    ccx, ccy = 0.5 * (cx0 + cx1), 0.5 * (cy0 + cy1)
    root.box((ccx, ccy, 0.14), (cx1 - cx0 - 0.16, cy1 - cy0 - 0.16, 0.20), p["interior_floor"])
    root.box((ccx, ccy, 4.02), (cx1 - cx0 - 0.24, cy1 - cy0 - 0.24, 0.26), p["interior_floor"])
    root.box((ccx, ccy, 7.30), (cx1 - cx0 - 0.16, cy1 - cy0 - 0.16, 0.22), p["interior_wall"])
    root.box((ccx, cy0 + 0.15, 3.80), (cx1 - cx0 - 0.20, 0.24, 7.20), p["interior_dark"])
    root.box((ccx, ccy, 7.52), (cx1 - cx0 + 0.16, cy1 - cy0 + 0.16, 0.34), p["steel_black"])
    for z_tier0, z_tier1 in ((0.25, 3.88), (4.16, 7.34)):
        _quad_x(root, cx0 + 0.04, cy0 + 0.10, cy1 - 0.04, z_tier0, z_tier1, p["glass_cube"], face_east=False)
        _quad_x(root, cx1 - 0.04, cy0 + 0.10, cy1 - 0.04, z_tier0, z_tier1, p["glass_cube"], face_east=True)
        _quad_y(root, cx0 + 0.04, cx1 - 0.04, cy1 - 0.04, z_tier0, z_tier1, p["glass_cube"], face_south=False)
    for m_i in range(6):
        mx = cx0 + (cx1 - cx0) * m_i / 5.0
        root.box((mx, cy1 - 0.02, 3.82), (0.07, 0.10, 7.16), p["steel_black"])


def _build_vista_smokestacks_and_surroundings(root, p):
    """East T-junction 3F red-brick building, 751 gasometer, twin western smokestacks (`C02-F`) & halls."""
    # 1. East T-Junction Compound Wall (`lx = 124.5`) & 3F Terracotta-Roofed Red-Brick Building (`lx = 128..148.5`)
    root.box((124.60, 1.0, 0.36), (0.52, 46.0, 0.66), p["brick_grey_dk"])
    root.box((124.60, 1.0, 1.86), (0.42, 46.0, 2.34), p["wall_plaster"])
    root.box((124.60, 1.0, 3.12), (0.62, 46.2, 0.18), p["brick_grey_dk"])

    bx0, bx1, by0, by1 = 128.0, 148.5, -11.5, 21.5
    bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
    root.box((bcx, bcy, 5.35), (bx1 - bx0, by1 - by0, 10.70), p["brick_main"])
    root.box((bcx, bcy, 10.78), (bx1 - bx0 + 0.6, by1 - by0 + 0.6, 0.28), p["frame_white"])
    root.quad((bx0 - 0.3, by1 + 0.3, 10.90), (bx0 - 0.3, by0 - 0.3, 10.90),
              (bcx, by0 - 0.3, 13.35), (bcx, by1 + 0.3, 13.35), p["roof_terracotta"])
    root.quad((bx1 + 0.3, by0 - 0.3, 10.90), (bx1 + 0.3, by1 + 0.3, 10.90),
              (bcx, by1 + 0.3, 13.35), (bcx, by0 - 0.3, 13.35), p["roof_terracotta"])
    for wy in (-8.2, -3.6, 1.0, 5.6, 10.2, 14.8, 18.6):
        for fl_z in (1.45, 4.75, 8.05):
            root.box((bx0 - 0.05, wy, fl_z + 0.82), (0.14, 1.86, 1.74), p["frame_white"])
            _quad_x(root, bx0 - 0.13, wy - 0.78, wy + 0.78, fl_z + 0.06, fl_z + 1.58,
                    p["facade_glass"][0], face_east=False)

    # 2. Iconic 751 Cylindrical Steel-Frame Gasometer (`79罐`, `lx = 158.0, ly = +56.0`) & NE Smokestack
    gx, gy, r_tank, r_frame = 158.0, 56.0, 16.0, 17.3
    root.cylinder((gx, gy, 0.0), (gx, gy, 23.2), r_tank, p["gasometer_iron"], 24)
    root.cylinder((gx, gy, 23.2), (gx, gy, 25.4), r_tank * 0.96, p["steel_rust"], 24, r2=4.2)
    n_cols = 14
    ring_pts = [(gx + r_frame * math.cos(2.0 * pi * i / n_cols), gy + r_frame * math.sin(2.0 * pi * i / n_cols))
                for i in range(n_cols)]
    for i in range(n_cols):
        cx_a, cy_a = ring_pts[i]
        cx_b, cy_b = ring_pts[(i + 1) % n_cols]
        root.beam((cx_a, cy_a, 0.0), (cx_a, cy_a, 28.5), 0.42, 0.42, p["steel_charcoal"])
        for rz_hi in (7.2, 14.4, 21.6, 28.3):
            root.beam((cx_a, cy_a, rz_hi), (cx_b, cy_b, rz_hi), 0.32, 0.36, p["steel_charcoal"])

    sx, sy = 136.0, 70.0
    root.cylinder((sx, sy, 0.0), (sx, sy, 34.0), 2.55, p["conc_weathered"], 18, r2=1.45)

    # =========================================================================
    # 3. TWIN WESTERN THERMAL POWER SMOKESTACKS & HEADFRAME (`C02-F` WEST SKYLINE!)
    #    Positioned west of the transverse pipe bridge (`lx = -92` & `-96`, clear of `ly in [-3.4, +3.4]` road!)
    # =========================================================================
    for wx_s, wy_s, wh_s in ((-92.0, -21.5, 39.5), (-96.0, -5.8, 37.8)):
        root.cylinder((wx_s, wy_s, 0.0), (wx_s, wy_s, 5.5), 2.40, p["brick_dark"], 18, r2=2.15)
        root.cylinder((wx_s, wy_s, 5.5), (wx_s, wy_s, wh_s), 2.12, p["conc_weathered"], 18, r2=1.18)
        for ring_z in (16.0, 26.5, wh_s - 2.0):
            rr = 2.12 - (2.12 - 1.18) * ((ring_z - 5.5) / (wh_s - 5.5)) + 0.08
            root.cylinder((wx_s, wy_s, ring_z - 0.12), (wx_s, wy_s, ring_z + 0.12), rr, p["steel_rust"], 18)

    # Western industrial boiler house & A-frame steel headframe truss (`C02-F` center-west above pipe bridge!)
    root.box((-78.0, 7.8, 5.8), (24.0, 8.2, 11.6), p["conc_weathered"])
    for legs_y in (5.6, 9.8):
        root.beam((-76.0, legs_y, 11.6), (-73.5, 7.7, 17.8), 0.22, 0.22, p["steel_rust"])
        root.beam((-71.0, legs_y, 11.6), (-73.5, 7.7, 17.8), 0.22, 0.22, p["steel_rust"])

    # 4. Surrounding 751 Industrial Context Massing (strictly clear of `Ref_ART_02_closeup` `[-42..+14, -76..-34]`
    #    and leaving the western 751 North Rd `ly in [-3.4, +3.4]` open to `context.py`!)
    context_halls = (
        (65.0, 118.0, -34.0, -12.6, 10.4, "brick_buff", "conc_weathered"),
        (128.0, 168.0, -48.0, -14.0, 11.8, "brick_grey", "conc_cream"),
        (156.0, 204.0, -28.0, 32.0, 15.6, "brick_dark", "conc_weathered"),
        (-65.0, -8.0, 36.0, 78.0, 12.2, "brick_grey", "conc_weathered"),
        (2.0, 68.0, 36.0, 82.0, 13.8, "brick_main", "conc_cream"),
        (74.0, 126.0, 36.0, 84.0, 11.6, "brick_buff_dk", "conc_weathered"),
        (18.0, 78.0, -82.0, -42.0, 13.6, "brick_grey", "conc_cream"),
        (86.0, 152.0, -82.0, -40.0, 12.8, "brick_buff", "conc_weathered"),
        (-96.0, -24.0, 9.0, 32.0, 9.6, "brick_main", "conc_cream"),
        (-96.0, -16.0, -32.0, -12.5, 10.2, "brick_buff", "conc_weathered"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk) in enumerate(context_halls):
        cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        w, d = x1 - x0, y1 - y0
        root.box((cx, cy, 0.5 * h), (w, d, h), p[wk])
        root.box((cx, cy, 0.16), (w + 0.2, d + 0.2, 0.32), p["plinth"])
        root.box((cx, cy, h + 0.15), (w + 0.36, d + 0.36, 0.30), p[tk])
        face_s = cy > 0.0
        fy = y0 if face_s else y1
        sgn = -1.0 if face_s else 1.0
        n_b = max(3, int(w // 5.8))
        step_x = w / n_b
        n_fl = max(2, int(h // 3.8))
        for kb in range(n_b):
            wx = x0 + (kb + 0.5) * step_x
            for fl in range(n_fl):
                wz0 = 1.0 + fl * 3.65
                if wz0 + 2.0 < h - 0.4:
                    _quad_y(root, wx - step_x * 0.28, wx + step_x * 0.28, fy + sgn * 0.08,
                            wz0 + 0.08, wz0 + 1.84, p["facade_glass"][(idx + kb + fl) % 4], face_south=face_s)


def _build_middle_street_closeup_wall(root, p):
    """Isolated 751 Middle Street (`751中街`) red-brick wall & steel-sash windows for `Ref_ART_02_closeup`."""
    rng = Random(75177)
    zj = root.child(MIDDLE_ST_ORIGIN, MIDDLE_ST_YAW)
    # Rotate local wall frame so -Y_wall faces back toward the closeup camera along -U (with -4 deg obliquity!)
    wall = zj.child((17.4, 0.0, 0.0), radians(-94.0))

    # Dark workshop interior hall behind the closeup brick wall (`y_wall > +0.42`)
    wall.box((0.0, 3.20, 3.60), (20.0, 5.60, 7.20), p["interior_dark"])
    wall.box((0.0, 0.20, 0.14), (20.2, 0.46, 0.28), p["plinth"])
    wall.box((0.0, 0.10, 6.96), (20.4, 0.68, 0.22), p["conc_weathered"])
    wall.box((0.0, 0.16, 6.76), (20.2, 0.52, 0.22), p["brick_dark"])

    # Brick pilasters & cream concrete eave corbels (`ART_02_closeup` top-right!)
    for px_p in (-7.2, 0.65, 6.8):
        wall.box((px_p, 0.14, 3.55), (0.48, 0.50, 6.50), p["brick_dark"])
        wall.box((px_p, 0.06, 6.58), (0.58, 0.64, 0.34), p["conc_cream"])

    # Dense pale lime-mortar red-brick facade split around tall narrow black steel-sash industrial windows!
    # In `wall` frame (`yaw = -94 deg`), `-X_wall` is LEFT (`+V` of camera) and `+X_wall` is RIGHT (`-V` of camera)!
    _weathered_brick_panel_south(wall, p, -9.5, 9.5, 0.0, 0.40, 0.28, 3.25, rng, fine_mortar=True)
    _weathered_brick_panel_south(wall, p, -9.5, 9.5, 0.0, 0.40, 5.88, 6.66, rng, fine_mortar=True)

    win_spans = ((-5.40, -3.50), (-1.45, -0.35), (1.40, 2.55), (4.35, 5.50))
    cur_x = -9.5
    for wx0, wx1 in win_spans:
        _weathered_brick_panel_south(wall, p, cur_x, wx0, 0.0, 0.40, 3.25, 5.88, rng, fine_mortar=True)
        _industrial_steel_window_south(wall, p, wx0, wx1, 0.0, 3.25, 5.88, cols=2, rows=4, top_bars=True)
        cur_x = wx1
    _weathered_brick_panel_south(wall, p, cur_x, 9.5, 0.0, 0.40, 3.25, 5.88, rng, fine_mortar=True)


def build_landmark(ir, root):
    p = _palette(ir)
    _build_north_brick_factory_and_annex(root, p)
    _build_south_751_exhibition_complex(root, p)
    _build_vista_smokestacks_and_surroundings(root, p)
    _build_middle_street_closeup_wall(root, p)
