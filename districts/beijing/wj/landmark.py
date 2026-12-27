"""Wangjing Xiyuan Zone 4 — 2F Koreatown Dining/Retail Podium & Set-Back High-Rise Residential Towers.

Authored in the rotated local metric frame:
  origin = (908.5, 9661.8, 0.0), rotation_deg = 50.57
  +Y = NW (309.43 deg) down Wangjing St, -X = SW (Koreatown podium & Xiyuan Zone 4 towers),
  +X = NE (Wangjing Xiyuan Zone 3 towers across street).

Strictly stays within safe local bounds lx in [-140.0, +65.0], ly in [-45.0, +210.0]
so all world coordinates remain >= 15 m inside [0, 9000, 1000, 10000].
"""

from __future__ import annotations

import math
from random import Random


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
        "tower_white": make("tower_white", "#e2e1da", rough=0.73),
        "tower_ivory": make("tower_ivory", "#d6d4cc", rough=0.75),
        "tower_trim": make("tower_trim", "#b8b6ae", rough=0.78),
        "tower_tan": make("tower_tan", "#ddd0bc", rough=0.74),
        "tower_tan_dk": make("tower_tan_dk", "#c3b49e", rough=0.78),
        "tower_haze": make("tower_haze", "#c8cdd2", rough=0.76),
        "office_dark": make("office_dark", "#36414c", "metal", rough=0.44, metal=0.40),
        "office_rib": make("office_rib", "#7d868f", "metal", rough=0.38, metal=0.52),
        # 2F Koreatown retail/dining podium masonry, plaster & granite piers
        "podium_2f": make("podium_2f", "#b7bdc5", rough=0.75),
        "podium_cornice": make("podium_cornice", "#9fa6af", rough=0.78),
        "pier_granite": make("pier_granite", "#4f5257", rough=0.74),
        "compound_wall": make("compound_wall", "#989690", rough=0.80),
        "plinth": make("plinth", "#5b5d61", rough=0.82),
        "roof_felt": make("roof_felt", "#474a4e", rough=0.85),
        # Window frames, AC outdoor units & architectural metals
        "frame_white": make("frame_white", "#ecebe6", rough=0.52),
        "mullion_dark": make("mullion_dark", "#2a2f36", "metal", rough=0.42, metal=0.52),
        "mullion_alu": make("mullion_alu", "#9ea5ac", "metal", rough=0.36, metal=0.58),
        "ac_white": make("ac_white", "#d9d8d2", rough=0.58),
        "ac_grille": make("ac_grille", "#23262b", "metal", rough=0.46, metal=0.45),
        # Diverse Koreatown signboard casings & non-mirrored 3D typography
        "sign_crimson": make("sign_crimson", "#8c2225", rough=0.58),
        "sign_charcoal": make("sign_charcoal", "#20242a", "metal", rough=0.44, metal=0.35),
        "sign_green": make("sign_green", "#195e3d", rough=0.56),
        "sign_navy": make("sign_navy", "#1f395c", rough=0.56),
        "sign_wood": make("sign_wood", "#6e482f", rough=0.68),
        "sign_orange": make("sign_orange", "#dc6620", rough=0.54),
        "sign_red": make("sign_red", "#c4282c", rough=0.54),
        "sign_gold": make("sign_gold", "#e6be5a", "metal", rough=0.35, metal=0.42),
        "sign_cream": make("sign_cream", "#f3f0e8", rough=0.42, emit=0.18),
        "sign_yellow": make("sign_yellow", "#e5c230", rough=0.48),
        # Glazing & deep recessed interiors (strictly zero coplanar opaque walls!)
        "glass_shop": make("glass_shop", "#869fab", "glass", rough=0.09, metal=0.04),
        "glass_2f": make("glass_2f", "#6c8491", "glass", rough=0.10, metal=0.06),
        "interior_dark": make("interior_dark", "#171a20", rough=0.84),
        "interior_warm_wall": make("interior_warm_wall", "#463a31", rough=0.78),
        "interior_floor": make("interior_floor", "#4c4b47", rough=0.70),
        "interior_glow": make("interior_glow", "#f0dec0", rough=0.40, emit=0.65),
        "neon_pink": make("neon_pink", "#e85d75", rough=0.35, emit=0.85),
        "neon_blue": make("neon_blue", "#5899f0", rough=0.35, emit=0.85),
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
    """Exterior white split-system AC condenser mounted on brackets on a +X-facing wall."""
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

    Terminates cleanly at ly = 65.50 with its 2F sloped glass sunroom conservatory at the NW corner
    (ly in [58.7, 65.5]), continuing NW along ly in [66.0, 162.0] with a low Z=3.1m community wall &
    gatehouse so the right third of Main.png opens to winter sky & courtyard trees like WJ_04_facade!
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
        ("韩式汤饭", "sign_charcoal", "sign_yellow", "restaurant"),
        ("二层入口 · 烤肉", "sign_crimson", "sign_cream", "neon"),      # ly ~ [4.3, 11.1] (left of WJ_detail_03!)
        ("便利店 24H", "frame_white", "sign_green", "convenience"),      # ly ~ [11.1, 17.9] (tri-stripe fascia!)
        ("石锅拌饭 · 炸鸡", "sign_charcoal", "sign_red", "korean_flag"),  # ly ~ [17.9, 24.7] (behind gantry post!)
        ("雪浓汤 · 冷面", "sign_charcoal", "sign_cream", "restaurant"),   # ly ~ [24.7, 31.5]
        ("烘焙 · 咖啡", "sign_wood", "sign_cream", "cafe"),               # ly ~ [31.5, 38.3]
        ("脊骨土豆汤", "sign_crimson", "sign_cream", "restaurant"),       # ly ~ [38.3, 45.1]
        ("韩式炸酱面", "sign_charcoal", "sign_gold", "restaurant"),       # ly ~ [45.1, 51.9]
        ("春川铁板鸡", "sign_crimson", "sign_yellow", "restaurant"),      # ly ~ [51.9, 58.7]
        ("果蔬生活超市", "sign_green", "sign_cream", "sunroom_corner"),   # ly ~ [58.7, 65.5] (NW corner sunroom!)
    )
    n_shops = len(shops)
    y_end = y_start + n_shops * pitch  # +65.50 m!
    span_y = y_end - y_start
    cy_all = 0.5 * (y_start + y_end)

    # 1. Rear Solid Core & 1F / 2F Floor & Ceiling Slabs
    scope.box((-28.5, cy_all, 4.35), (6.00, span_y, 8.70), p["podium_2f"])
    scope.box((-26.0, cy_all, 0.12), (11.00, span_y + 0.2, 0.24), p["interior_floor"])
    scope.box((-23.1, cy_all, 4.25), (5.20, span_y, 0.34), p["podium_cornice"])
    scope.box((-23.1, cy_all - 0.5 * pitch, 8.38), (5.20, span_y - pitch, 0.30), p["podium_cornice"])
    scope.box((-25.4, cy_all, 4.30), (0.24, span_y - 0.2, 8.30), p["interior_warm_wall"])

    # Continuous moulded 1F fascia ledge & 2F roof cornice/parapet (stopping at sunroom bay n_shops-1)
    scope.box((-20.34, cy_all, 4.50), (0.56, span_y + 0.3, 0.26), p["podium_cornice"])
    scope.box((-20.36, cy_all - 0.5 * pitch, 8.46), (0.58, span_y - pitch + 0.4, 0.32), p["podium_cornice"])
    scope.box((-20.52, cy_all - 0.5 * pitch, 8.72), (0.32, span_y - pitch + 0.3, 0.22), p["podium_2f"])
    scope.box((-26.0, cy_all, 8.58), (10.8, span_y - 0.2, 0.08), p["roof_felt"])
    # End return walls at y_start and y_end (1F + rear core at NW corner)
    scope.box((-26.0, y_start + 0.15, 4.35), (11.0, 0.30, 8.70), p["podium_2f"])
    scope.box((-26.0, y_end - 0.15, 2.25), (11.0, 0.30, 4.50), p["podium_2f"])

    # 2. Individual 1F Storefronts & 2F Window/AC Bays
    for idx, (label, bg_key, fg_key, style) in enumerate(shops):
        by0 = y_start + idx * pitch
        by1 = by0 + pitch
        bcy = 0.5 * (by0 + by1)

        scope.box((-20.64, by0 + 0.24, 2.25), (0.46, 0.48, 4.22), p["pier_granite"])
        if idx == n_shops - 1:
            scope.box((-20.64, by1 - 0.24, 2.25), (0.46, 0.48, 4.22), p["pier_granite"])
        scope.box((-23.1, by0 + 0.12, 4.25), (4.50, 0.20, 8.20), p["interior_dark"])

        if idx in (4, 8, 12):
            _ac_unit_plus_x(scope, p, -20.41, by0 + 0.24, 1.05, scale=0.72)
            _ac_unit_plus_x(scope, p, -20.41, by0 + 0.24, 1.66, scale=0.72)

        scope.box((-22.6, bcy, 3.88), (1.80, pitch - 1.6, 0.06), p["interior_glow"])
        scope.box((-23.4, bcy + 0.6, 0.72), (0.85, pitch * 0.48, 1.10), p["sign_wood"])

        sy0 = by0 + 0.48
        sy1 = by1 - 0.48
        frame_mat = p["frame_white"] if style == "convenience" else p["mullion_dark"]
        scope.box((-20.76, bcy, 0.20), (0.22, sy1 - sy0, 0.12), p["pier_granite"])
        _quad_x(scope, -20.82, sy0, sy1, 0.26, 3.42, p["glass_shop"], face_east=True)

        for sub_m in range(5):
            my = sy0 + (sy1 - sy0) * sub_m / 4.0
            scope.box((-20.77, my, 1.84), (0.09, 0.065, 3.16), frame_mat)
        scope.box((-20.77, bcy, 2.58), (0.09, sy1 - sy0, 0.065), frame_mat)

        if style == "neon":
            scope.box((-21.14, bcy - 0.65, 1.95), (0.06, 0.95, 0.48), p["neon_pink"])
            scope.box((-21.14, bcy + 0.55, 1.95), (0.06, 0.95, 0.48), p["neon_blue"])
        elif style == "korean_flag":
            scope.box((-20.52, sy0 + 0.16, 1.55), (0.14, 0.26, 1.35), p["sign_yellow"])
            scope.box((-21.25, bcy, 2.68), (0.06, 1.15, 0.38), p["sign_yellow"])

        sb_h = 0.88 + 0.08 * (idx % 3)
        sb_z = 3.44 + 0.5 * sb_h
        sb_w = pitch - (0.14 if idx % 2 == 0 else 0.36)
        sb_x = -20.24 + 0.04 * (idx % 2)
        scope.box((sb_x, bcy, sb_z), (0.42, sb_w, sb_h), p[bg_key])

        if style == "convenience":
            for sz_off, s_col in ((0.20, "sign_orange"), (0.0, "sign_red"), (-0.20, "sign_green")):
                scope.box((sb_x + 0.22, bcy, sb_z + sz_off), (0.04, sb_w - 0.16, 0.13), p[s_col])
        else:
            scope.box((sb_x + 0.03, bcy, sb_z + 0.5 * sb_h + 0.02), (0.46, sb_w + 0.04, 0.04), p["mullion_alu"])
            if style == "korean_flag":
                scope.cylinder((sb_x + 0.20, bcy - 1.95, sb_z), (sb_x + 0.24, bcy - 1.95, sb_z), 0.26, p["sign_green"], segments=14)
            scope.text_3d(
                label,
                (sb_x + 0.22, bcy + (0.25 if style == "korean_flag" else 0.0), sb_z),
                0.44 if len(label) <= 5 else 0.38,
                p[fg_key],
                local_yaw=math.pi / 2,
                max_width=sb_w * 0.78,
                bold=True,
                depth=0.038,
            )

        if idx in (5, 9, 12):
            scope.box((-19.78, by1 - 0.12, 3.15), (0.86, 0.12, 0.86), p["sign_cream"])
            scope.box((-19.78, by1 - 0.12, 3.15), (0.90, 0.08, 0.90), p["mullion_dark"])

        # 3. 2nd-Floor Cool Pale-Grey Facade & NW-Corner Sloped Glass Sunroom Conservatory!
        if style == "sunroom_corner":
            # 2F sloped glass sunroom conservatory right at the NW corner (ly in [58.7, 65.5], WJ_04_facade!)
            sx_in, sx_out = -25.2, -19.85
            # Interior floor & dark stair landing inside sunroom
            scope.box((0.5 * (sx_in + sx_out), bcy, 4.55), (sx_out - sx_in, pitch - 0.1, 0.20), p["interior_floor"])
            scope.box((-24.2, bcy, 6.20), (1.8, pitch - 0.6, 3.10), p["podium_2f"])
            # Vertical front (+X) & NW end (+Y) glass walls (Z = 4.65..7.25) + sloped glass roof (Z = 7.25 -> 8.35)
            _quad_x(scope, sx_out, by0 + 0.12, by1 - 0.08, 4.65, 7.25, p["glass_2f"], face_east=True)
            _quad_y(scope, sx_in, sx_out, by1 - 0.08, 4.65, 7.25, p["glass_2f"], face_south=False)
            scope.quad(
                (sx_out, by0 + 0.12, 7.25),
                (sx_out, by1 - 0.08, 7.25),
                (sx_in + 1.2, by1 - 0.08, 8.38),
                (sx_in + 1.2, by0 + 0.12, 8.38),
                p["glass_2f"],
            )
            for sm_i in range(6):
                smy = by0 + 0.12 + (pitch - 0.20) * sm_i / 5.0
                scope.box((sx_out + 0.02, smy, 5.95), (0.08, 0.06, 2.62), p["mullion_alu"])
                scope.beam((sx_out, smy, 7.26), (sx_in + 1.2, smy, 8.39), 0.07, 0.07, p["mullion_alu"])
            scope.box((sx_out + 0.02, bcy, 7.25), (0.09, pitch - 0.16, 0.09), p["mullion_alu"])
        else:
            scope.box((-20.56, by0 + 0.24, 6.48), (0.28, 0.48, 3.72), p["podium_2f"])
            scope.box((-20.66, bcy, 4.96), (0.24, pitch - 0.48, 0.68), p["podium_2f"])
            scope.box((-20.66, bcy, 7.90), (0.24, pitch - 0.48, 0.84), p["podium_2f"])
            scope.box((-20.66, bcy, 6.39), (0.24, 1.16, 2.18), p["podium_2f"])
            for side_sgn in (-1.0, 1.0):
                wy_c = bcy + side_sgn * 1.88
                ww_2f = 1.92
                scope.box((-20.66, bcy + side_sgn * 3.10, 6.39), (0.24, 0.52, 2.18), p["podium_2f"])
                scope.box((-20.55, wy_c, 5.26), (0.30, ww_2f + 0.14, 0.10), p["podium_cornice"])
                _quad_x(scope, -20.86, wy_c - 0.5 * ww_2f, wy_c + 0.5 * ww_2f, 5.32, 7.46, p["glass_2f"], face_east=True)
                for wf_y in (wy_c - 0.5 * ww_2f + 0.04, wy_c, wy_c + 0.5 * ww_2f - 0.04):
                    scope.box((-20.80, wf_y, 6.39), (0.08, 0.065, 2.14), p["frame_white"])
                for wf_z in (5.35, 6.82, 7.43):
                    scope.box((-20.80, wy_c, wf_z), (0.08, ww_2f, 0.065), p["frame_white"])

            if idx % 2 == 0:
                _ac_unit_plus_x(scope, p, -20.54, bcy, 5.85, scale=0.88)
            if rng.random() < 0.45:
                _ac_unit_plus_x(scope, p, -20.54, by1 - 0.72, 6.05, scale=0.82)
            if idx in (3, 5, 10):
                scope.box((-20.46, bcy, 4.92), (0.10, pitch - 1.1, 0.56), p["sign_crimson"])

    # 4. Low Community Compound Wall & Gatehouse continuing NW past ly = 66.0 (ly in [66.0, 162.0], lx = -21.5)
    # Opens the right sky behind Hero Tower B & @lead's winter courtyard tree grove!
    scope.box((-21.5, 114.0, 0.55), (0.50, 96.0, 1.10), p["plinth"])
    scope.box((-21.5, 114.0, 1.95), (0.38, 96.0, 1.70), p["compound_wall"])
    scope.box((-21.5, 114.0, 2.88), (0.56, 96.2, 0.16), p["podium_cornice"])
    for py_p in range(67, 163, 5):
        scope.box((-21.45, float(py_p), 1.58), (0.62, 0.56, 3.16), p["podium_2f"])
    # Small 1F community gatehouse pavilion at ly in [102.0, 111.0], Z = 0..3.65 m
    scope.box((-22.8, 106.5, 1.82), (3.40, 9.0, 3.64), p["podium_2f"])
    scope.box((-22.6, 106.5, 3.74), (3.80, 9.4, 0.22), p["podium_cornice"])


def _build_hero_tower_b(scope, p):
    """Slimmed Hero Tower B (lx in [-47.2, -37.5], ly in [+37.5, +65.0], Z = 0..51.8 + bulkhead 53.3 m).

    Slender 9.7 m X-depth slab with vertical recessed stairwell groove & stair windows on -Y flank,
    cantilevered upper central blue-glazed balcony stack (floors 9..23), right-corner bay-window stack,
    and exterior AC condenser boxes matching WJ_04_facade!
    """
    rng = Random(50502)
    x0, x1 = -47.20, -37.50  # Slender 9.7 m slab depth!
    y0, y1 = 37.50, 65.00
    n_fl = 23
    fl_h = 2.18
    z_base = 1.60
    z_top = z_base + n_fl * fl_h  # 51.74 m
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0

    # Main slender off-white tower slab
    scope.box((cx, cy, 0.5 * z_top), (w, d, z_top), p["tower_white"])
    scope.box((cx, cy, 0.25), (w + 0.3, d + 0.3, 0.50), p["plinth"])

    # Vertical recessed stairwell groove & small stair windows on -Y flank (ly = 37.50)
    gx_c = -42.60
    for sx_j in (-1.05, 1.05):
        scope.box((gx_c + sx_j, y0 - 0.04, 0.5 * z_top), (0.22, 0.08, z_top - 0.8), p["tower_trim"])
    for fl in range(1, n_fl):
        zf = z_base + fl * fl_h
        if fl % 2 == 0:
            scope.box((cx, y0 - 0.015, zf), (w - 0.2, 0.03, 0.035), p["tower_ivory"])
        scope.box((gx_c, y0 - 0.025, zf + 1.05), (1.30, 0.05, 0.92), p["frame_white"])
        _quad_y(scope, gx_c - 0.56, gx_c + 0.56, y0 - 0.06, zf + 0.65, zf + 1.45, p["fglass_apt"][fl % 4], face_south=True)

    # Complete Articulated Roof Parapet & Elevator Bulkhead Crown (Z = 51.74..53.45 m)
    scope.box((cx, cy, z_top + 0.22), (w + 0.26, d + 0.26, 0.44), p["tower_trim"])
    scope.box((cx, y0 + 6.8, z_top + 0.95), (5.8, 9.2, 1.50), p["tower_ivory"])
    scope.box((cx, y0 + 6.8, z_top + 1.78), (6.1, 9.5, 0.18), p["tower_trim"])

    # Street-Facing (+X, lx = -37.50) Apartment Windows, Cantilevered Upper Stack & Corner Bay Stack!
    cant_y0, cant_y1 = 42.60, 57.60
    cant_cy = 0.5 * (cant_y0 + cant_y1)
    cant_w = cant_y1 - cant_y0
    cant_fl_start = 8  # Floors 9..23 cantilever +0.88 m outward!
    z_cant0 = z_base + cant_fl_start * fl_h

    scope.box((x1 + 0.44, cant_cy, z_cant0 + 0.08), (0.88, cant_w + 0.10, 0.18), p["tower_trim"])

    for fl in range(1, n_fl):
        zf0 = z_base + fl * fl_h
        zw0 = zf0 + 0.58
        zw1 = zf0 + fl_h - 0.14

        # 1) Left strip on +X facade (ly in [38.9, 41.9])
        scope.box((x1 + 0.03, 40.3, 0.5 * (zw0 + zw1)), (0.08, 1.95, zw1 - zw0 + 0.10), p["frame_white"])
        _quad_x(scope, x1 + 0.08, 39.4, 41.2, zw0, zw1, p["fglass_apt"][(fl + 1) % 4], face_east=True)
        if fl % 2 == 1:
            _ac_unit_plus_x(scope, p, x1, 41.75, zf0 + 0.42, scale=0.66)

        # 2) Central Zone (ly in [42.6, 57.6]): flush floors 1..8, CANTILEVERED BLUE-GLAZED STACK floors 9..23!
        if fl < cant_fl_start:
            for k_sub in range(5):
                wy_s = cant_y0 + 1.50 + k_sub * 3.00
                scope.box((x1 + 0.03, wy_s, 0.5 * (zw0 + zw1)), (0.08, 2.15, zw1 - zw0 + 0.08), p["frame_white"])
                _quad_x(
                    scope,
                    x1 + 0.08,
                    wy_s - 1.00,
                    wy_s + 1.00,
                    zw0,
                    zw1,
                    p["fglass_apt"][(fl + k_sub) % 4],
                    face_east=True,
                )
                if (fl + k_sub) % 2 == 0:
                    _ac_unit_plus_x(scope, p, x1, wy_s + 1.22, zf0 + 0.38, scale=0.62)
        else:
            x_cant = x1 + 0.88
            scope.box((x1 + 0.44, cant_cy, zf0 + 0.32), (0.88, cant_w, 0.64), p["tower_white"])
            _quad_x(
                scope,
                x_cant + 0.03,
                cant_y0 + 0.12,
                cant_y1 - 0.12,
                zf0 + 0.64,
                zf0 + fl_h,
                p["fglass_blue"][(fl + rng.randrange(2)) % 4],
                face_east=True,
            )
            _quad_y(scope, x1 + 0.05, x_cant, cant_y0 - 0.02, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][1], face_south=True)
            _quad_y(scope, x1 + 0.05, x_cant, cant_y1 + 0.02, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][1], face_south=False)
            for m_k in range(11):
                my_c = cant_y0 + 0.12 + (cant_w - 0.24) * m_k / 10.0
                scope.box((x_cant + 0.02, my_c, zf0 + 1.40), (0.06, 0.06, fl_h - 0.64), p["frame_white"])
            scope.box((x_cant + 0.02, cant_cy, zf0 + 1.05), (0.06, cant_w - 0.2, 0.055), p["frame_white"])
            for ac_k in (0, 2, 4):
                if (fl + ac_k) % 3 == 0:
                    _ac_unit_plus_x(scope, p, x_cant, cant_y0 + 1.9 + ac_k * 2.8, zf0 + 0.34, scale=0.58)

        # 3) Gap Window + Right-Corner Vertical Projecting Bay-Window Stack (ly in [60.8, 63.9])
        scope.box((x1 + 0.03, 59.2, 0.5 * (zw0 + zw1)), (0.08, 1.65, zw1 - zw0 + 0.08), p["frame_white"])
        _quad_x(scope, x1 + 0.08, 58.45, 59.95, zw0, zw1, p["fglass_apt"][fl % 4], face_east=True)
        if fl % 2 == 0:
            _ac_unit_plus_x(scope, p, x1, 60.35, zf0 + 0.38, scale=0.62)

        by_c = 62.35
        bw_c = 3.00
        scope.box((x1 + 0.29, by_c, zf0 + 0.32), (0.58, bw_c, 0.64), p["tower_ivory"])
        _quad_x(scope, x1 + 0.60, by_c - 0.5 * bw_c + 0.08, by_c + 0.5 * bw_c - 0.08, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][fl % 4], face_east=True)
        _quad_y(scope, x1 + 0.04, x1 + 0.58, by_c - 0.5 * bw_c - 0.02, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][2], face_south=True)
        _quad_y(scope, x1 + 0.04, x1 + 0.58, by_c + 0.5 * bw_c + 0.02, zf0 + 0.64, zf0 + fl_h, p["fglass_blue"][2], face_south=False)
        for c_m in (-0.70, 0.0, 0.70):
            scope.box((x1 + 0.59, by_c + c_m, zf0 + 1.40), (0.05, 0.055, fl_h - 0.64), p["frame_white"])

    scope.box((x1 + 0.45, cant_cy, z_top + 0.14), (0.92, cant_w + 0.16, 0.28), p["tower_trim"])
    scope.box((x1 + 0.30, 62.35, z_top + 0.14), (0.62, 3.10, 0.28), p["tower_trim"])


def _residential_tower(scope, p, x0, x1, y0, y1, h, wall_k="tower_white", trim_k="tower_trim", face_plus_x=True, seed=0):
    """Articulated Wangjing high-rise residential tower with recessed window grids, bay stacks & AC boxes."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_k])
    scope.box((cx, cy, 0.22), (w + 0.24, d + 0.24, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.20), (w + 0.28, d + 0.28, 0.40), p[trim_k])
    scope.box((cx, cy, h + 1.05), (w * 0.46, d * 0.42, 1.40), p[wall_k])
    scope.box((cx, cy, h + 1.84), (w * 0.50, d * 0.46, 0.20), p[trim_k])

    fl_h = 2.25
    n_fl = max(6, int((h - 1.4) // fl_h))
    fx = x1 if face_plus_x else x0
    sgn = 1.0 if face_plus_x else -1.0

    n_bays = max(3, int(d // 4.2))
    step_y = d / n_bays
    for kb in range(n_bays):
        wy = y0 + (kb + 0.5) * step_y
        is_bay_stack = kb in (1, n_bays - 2) and n_bays >= 4
        if is_bay_stack:
            scope.box((fx + sgn * 0.22, wy, 0.5 * (h + 1.2)), (0.44, step_y * 0.68, h - 1.2), p[wall_k])
        for fl in range(1, n_fl):
            zf0 = 1.20 + fl * fl_h
            if zf0 + 1.45 > h - 0.30:
                continue
            wx_plane = fx + sgn * (0.46 if is_bay_stack else 0.07)
            scope.box((wx_plane - sgn * 0.03, wy, zf0 + 0.72), (0.06, step_y * 0.62, 1.40), p["frame_white"])
            _quad_x(
                scope,
                wx_plane + sgn * 0.02,
                wy - step_y * 0.28,
                wy + step_y * 0.28,
                zf0 + 0.06,
                zf0 + 1.36,
                p["fglass_blue" if is_bay_stack else "fglass_apt"][(fl + kb + rng.randrange(2)) % 4],
                face_east=face_plus_x,
            )
            if face_plus_x and not is_bay_stack and (fl + kb) % 3 == 0 and abs(cy) < 95.0:
                _ac_unit_plus_x(scope, p, fx, wy + step_y * 0.34, zf0 + 0.35, scale=0.60)

    n_bx = max(2, int(w // 4.0))
    step_x = w / n_bx
    for fy, f_south, ysgn in ((y0, True, -1.0), (y1, False, 1.0)):
        for kb in range(1, n_bx):
            wx = x0 + kb * step_x
            for fl in range(1, n_fl, 2 if abs(cy) > 100.0 else 1):
                zf0 = 1.20 + fl * fl_h
                if zf0 + 1.45 < h - 0.30:
                    _quad_y(
                        scope,
                        wx - 0.75,
                        wx + 0.75,
                        fy + ysgn * 0.06,
                        zf0 + 0.08,
                        zf0 + 1.34,
                        p["fglass_apt"][(fl + kb) % 4],
                        face_south=f_south,
                    )


def _distant_glass_office_block(scope, p, x0, x1, y0, y1, h, seed=0):
    """Darker glass-curtain-wall commercial/office building flanking the distant intersection (WJ_04_axis!)."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p["office_dark"])
    scope.box((cx, cy, h + 0.16), (w + 0.22, d + 0.22, 0.32), p["office_rib"])
    scope.box((cx, cy, h + 0.85), (w * 0.52, d * 0.48, 1.10), p["office_dark"])

    fl_h = 2.65
    n_fl = max(4, int((h - 0.8) // fl_h))
    for fl in range(n_fl):
        zf0 = 0.85 + fl * fl_h
        if zf0 + 1.95 < h - 0.25:
            _quad_y(scope, x0 + 0.35, x1 - 0.35, y0 - 0.06, zf0, zf0 + 1.90, p["fglass_office"][(fl + rng.randrange(2)) % 4], face_south=True)
            face_e = cx < 0.0
            fx = x1 + 0.06 if face_e else x0 - 0.06
            _quad_x(scope, fx, y0 + 0.35, y1 - 0.35, zf0, zf0 + 1.90, p["fglass_office"][(fl + 1) % 4], face_east=face_e)

    n_mx = max(4, int(w // 1.9))
    for k in range(n_mx + 1):
        mx = x0 + w * k / n_mx
        scope.box((mx, y0 - 0.08, 0.5 * h), (0.09, 0.14, h), p["office_rib"])
    n_my = max(4, int(d // 2.1))
    fx_rib = x1 + 0.08 if cx < 0.0 else x0 - 0.08
    for k in range(n_my + 1):
        my = y0 + d * k / n_my
        scope.box((fx_rib, my, 0.5 * h), (0.14, 0.09, h), p["office_rib"])


def _build_residential_skyline_and_context(root, p):
    """Set-back Wangjing Xiyuan Zone 4 high-rise towers, NE Zone 3 towers & open-sky NW intersection horizon."""
    scope = root

    # 1. Slimmed Hero Tower B (center-right of WJ_04_facade, with wide open sky on its right!)
    _build_hero_tower_b(scope, p)

    # 2. Left Stepped Residential Tower Pair A1 & A2 (left quarter of WJ_04_facade!)
    _residential_tower(scope, p, -51.0, -36.0, -18.0, 2.5, 51.5, "tower_white", "tower_trim", True, seed=101)
    _residential_tower(scope, p, -63.5, -43.0, 2.8, 17.8, 46.8, "tower_ivory", "tower_trim", True, seed=102)

    # 3. Inner Mid-Gap Warm Cream Tower C & Distant Hazy Tower D (peeking over 2F podium roof in gap!)
    _residential_tower(scope, p, -91.5, -73.5, 38.0, 58.5, 35.8, "tower_tan", "tower_tan_dk", True, seed=103)
    _residential_tower(scope, p, -118.0, -98.0, 31.0, 52.5, 37.0, "tower_haze", "tower_trim", True, seed=104)

    # Deep set-back inner community block far SW (lx in [-104.0, -80.0], Z = 23.5 m — zero clutter on street edge!)
    _residential_tower(scope, p, -104.0, -80.0, 96.0, 126.0, 23.5, "tower_ivory", "tower_trim", True, seed=107)

    # 4. NE Side across Wangjing St: Wangjing Xiyuan Zone 3 Warm-Tan High-Rises (lx in [+22.5, +50.0] <= +65.0!)
    scope.box((18.8, 68.5, 2.15), (4.0, 187.0, 4.30), p["podium_2f"])
    scope.box((18.8, 68.5, 4.40), (4.3, 187.4, 0.24), p["podium_cornice"])
    ne_towers = (
        (22.5, 44.5, -14.0, 18.0, 44.8, "tower_tan", "tower_tan_dk"),
        (23.5, 46.5, 28.0, 62.0, 46.2, "tower_tan", "tower_tan_dk"),
        (24.0, 48.0, 74.0, 108.0, 41.5, "tower_white", "tower_trim"),
        (25.0, 50.0, 120.0, 154.0, 37.5, "tower_tan", "tower_tan_dk"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk) in enumerate(ne_towers):
        _residential_tower(scope, p, x0, x1, y0, y1, h, wk, tk, face_plus_x=False, seed=120 + idx)

    # 5. Far NW Intersection Horizon (ly in [175.0, 209.1]): Low Cross-Avenue Overpass/Portal + Open Sky Centerline!
    # Low continuous cross-avenue overpass/portal podium at ly in [205.7, 208.9], Z = 0..6.3 m sealing 100% of ground!
    scope.box((-1.0, 207.4, 2.30), (92.0, 3.20, 4.60), p["interior_dark"])
    scope.box((-1.0, 207.2, 5.45), (92.4, 3.50, 1.70), p["tower_ivory"])
    scope.box((-1.0, 205.6, 6.42), (92.6, 0.36, 0.32), p["podium_cornice"])
    for px_pier in (-26.0, -14.8, -1.8, 12.2, 24.5):
        scope.box((px_pier, 206.0, 2.30), (1.35, 1.20, 4.60), p["podium_cornice"])
    # Slender central gateway pylon/monument obelisk at intersection center (lx=+1.2, ly=201.5, Z=0..12.8 m, WJ_04_axis!)
    scope.box((1.20, 201.5, 6.40), (1.45, 1.45, 12.80), p["tower_ivory"])
    scope.box((1.20, 201.5, 13.05), (1.80, 1.80, 0.50), p["podium_cornice"])

    # Darker glassy commercial/office buildings flanking ONLY the left (lx in [-46, -15.6]) & right (lx in [15.2, 46]),
    # leaving wide open winter sky down the road centerline lx in [-15.2, +14.8] above Z = 6.5 m!
    _distant_glass_office_block(scope, p, -30.5, -15.6, 178.0, 202.0, 17.8, seed=131)
    _distant_glass_office_block(scope, p, -46.5, -32.2, 182.0, 205.0, 21.2, seed=132)
    _distant_glass_office_block(scope, p, 15.2, 31.5, 182.0, 204.5, 22.4, seed=133)
    _residential_tower(scope, p, 33.5, 50.0, 180.0, 204.5, 26.5, "tower_tan", "tower_tan_dk", False, seed=134)

    # 6. SE Rear Closure behind Cameras (ly in [-43.8, -32.5], clear of Offset at ly=-6.5)
    scope.box((-8.0, -38.5, 9.50), (92.0, 9.50, 19.0), p["tower_ivory"])
    scope.box((-8.0, -38.5, 19.20), (92.4, 9.80, 0.40), p["tower_trim"])


def build_landmark(ir, root):
    """Build all C05 wj Koreatown 2F dining podium and Wangjing Xiyuan high-rise residential towers."""
    p = _palette(ir)
    _build_koreatown_2f_podium(root, p)
    _build_residential_skyline_and_context(root, p)
