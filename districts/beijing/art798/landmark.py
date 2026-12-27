"""798 Art Zone (C01 art798) — Multi-Sector Landmarks, Folded-Arch Gable & Pipe Gantries.

Implements:
1. Sector A (`706北一街 / 797路` & Enjoy Art Museum `悦·美术馆`):
   - Authentic 5-chord polygonal folded-arch red-brick gable (`折拱红砖山墙`, non-parabolic crisp
     knuckles) with double-stepped precast concrete coping & corner corbel ears (`檐角挑耳`),
     two segmented pale-concrete horizontal tie-bands (`Z = 6.12 m, 8.48 m`), forged iron wall
     anchors, and three 3D Flemish-honeycomb perforated red-brick screens (`镂空砖墙`) over deep
     shadow cavities.
   - Recessed brushed-aluminum double glass entrance + outward-swung black iron security grille +
     lit gallery vestibule, west monolith (`智象`) & 2F red-brick annex, east alley `storefront.display`
     gallery portals, 16 upper steel-sash long windows revealing folded Bauhaus roof trusses, and
     2-story dark-mullioned glass creative studio (`storefront.display`, `clear_depth >= 1.85 m`).
   - East-side overhead industrial bent-pipe portal gantry (`东侧工业弯管门架`, rusted H-beam frames +
     cantilevered 180-deg U-bend steam expansion elbow loop at `lx in [+5.95, +37.0], ly = +2.55`)
     and south-side overhead pipe colonnade (`ly = -12.45`), realizing the exact `C01-F` vs `C01-R`
     and `Main` vs `Offset` foreground/background occlusion reversal.
2. Sector B (`798路` UCCA front gallery pedestrian street, `Ref_ART_04_798GallerySt`, target `C01-UC`):
   - UCCA (`尤伦斯当代艺术中心`) 4-story red-brick industrial main building with white casement windows,
     projecting white-framed clear-glass ground-floor store box (`storefront.display`), and 4 m tall
     bright-red 3D architectural `U C C A` wall reliefs.
   - Opposite 1-story pitched-roof red-brick gallery studios (`storefront.display`) and permanent
     stainless sculpture on the stacked-stone planter plinth (zero umbrellas or movable boards).
3. Sector C (`酒仙桥北路` 798 north outer street section, `Ref_ART_01_axis`, target `C01-JX`):
   - 798 North perimeter sculptural dark rock-relief building crown, vehicular gate (`车行口`) with
     guard booth & boom barrier, brick-pier iron perimeter wall (`围墙`), north-side iron fence wall,
     and setback residential high-rises framing the western avenue vista.
"""

from __future__ import annotations

import math
from math import cos, pi, sin
from random import Random

from beijing_assets.storefront import display as storefront_display
from street import PLAZA_Z, SECTOR_B_ORIGIN, SECTOR_B_YAW, SECTOR_C_ORIGIN, SECTOR_C_YAW


def _palette(ir):
    def make(name, color, kind="plain", rough=0.78, metal=0.0, emit=0.0):
        return ir.mat(
            f"ART798_L_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        "brick_main": make("brick_main", "#9e503d", rough=0.83),
        "brick_salmon": make("brick_salmon", "#b7664e", rough=0.80),
        "brick_terracotta": make("brick_terracotta", "#aa5842", rough=0.82),
        "brick_ochre": make("brick_ochre", "#b37054", rough=0.81),
        "brick_dark": make("brick_dark", "#75392b", rough=0.86),
        "brick_kiln": make("brick_kiln", "#582b20", rough=0.88),
        "brick_grey": make("brick_grey", "#7c7872", rough=0.84),
        "brick_grey_dk": make("brick_grey_dk", "#63605b", rough=0.87),
        "brick_grey_lt": make("brick_grey_lt", "#959189", rough=0.81),
        "mortar": make("mortar", "#b8b0a2", rough=0.84),
        "mortar_shadow": make("mortar_shadow", "#63382c", rough=0.89),
        "drip_stain": make("drip_stain", "#4c2f27", rough=0.88),
        "conc_band": make("conc_band", "#d2ccc0", rough=0.74),
        "conc_band_alt": make("conc_band_alt", "#c6bfb2", rough=0.76),
        "conc_weathered": make("conc_weathered", "#a69f93", rough=0.80),
        "conc_joint": make("conc_joint", "#57534d", rough=0.86),
        "conc_cream": make("conc_cream", "#cbc3b4", rough=0.77),
        "res_beige": make("res_beige", "#cfc5b3", rough=0.73),
        "res_pale": make("res_pale", "#c9cdd2", rough=0.71),
        "plinth": make("plinth", "#5c5a56", "stone", rough=0.82),
        "rock_dark": make("rock_dark", "#2f2c30", rough=0.86),
        "rock_mid": make("rock_mid", "#433e42", rough=0.83),
        "roof_felt": make("roof_felt", "#434240", rough=0.86),
        "roof_tile": make("roof_tile", "#6b3e33", rough=0.76),
        "roof_rib": make("roof_rib", "#5f5d5a", "metal", rough=0.48, metal=0.42),
        "steel_dark": make("steel_dark", "#292d32", "metal", rough=0.42, metal=0.58),
        "steel_black": make("steel_black", "#1c1f23", "metal", rough=0.38, metal=0.54),
        "steel_rust": make("steel_rust", "#5c4033", "metal", rough=0.58, metal=0.44),
        "pipe_clad": make("pipe_clad", "#9aa0a4", "metal", rough=0.38, metal=0.62),
        "pipe_collar": make("pipe_collar", "#d27d2d", "paint", rough=0.36, metal=0.14),
        "iron_forged": make("iron_forged", "#242221", "metal", rough=0.50, metal=0.62),
        "alu_brushed": make("alu_brushed", "#969da3", "metal", rough=0.30, metal=0.72),
        "galv": make("galv_pipe", "#a0a6aa", "metal", rough=0.35, metal=0.70),
        "frame_white": make("frame_white", "#eeede8", "paint", rough=0.27, metal=0.05),
        "ac_body": make("ac_body", "#e2e0d8", "paint", rough=0.34, metal=0.08),
        "sign_white": make("sign_white", "#f2f0ea", "paint", rough=0.28, metal=0.05),
        "sign_charcoal": make("sign_charcoal", "#202328", "metal", rough=0.32, metal=0.48),
        "sign_rim": make("sign_rim", "#eae4d7", rough=0.54),
        "sign_blue": make("sign_blue", "#225da8", "paint", rough=0.32, metal=0.08),
        "ucca_red": make("ucca_red", "#c62b23", "paint", rough=0.32, metal=0.10),
        "board_white": make("board_white", "#eeeae2", rough=0.68),
        "board_red": make("board_red", "#a31d21", rough=0.70),
        "board_ochre": make("board_ochre", "#cf751e", rough=0.70),
        "text_crimson": make("text_crimson", "#591114", rough=0.64),
        "banner_magenta": make("banner_magenta", "#8f2664", rough=0.56),
        "banner_pink": make("banner_pink", "#dc6c9c", rough=0.52),
        "banner_coral": make("banner_coral", "#f1a5c2", rough=0.48),
        "banner_violet": make("banner_violet", "#5e1c4d", rough=0.58),
        "gal_white": make("gal_white", "#efede7", rough=0.64, emit=0.22),
        "gal_warm_wall": make("gal_warm_wall", "#e6dfd2", rough=0.66, emit=0.20),
        "gal_concrete": make("gal_concrete", "#74716b", rough=0.52, emit=0.05),
        "interior_dark": make("interior_dark", "#181b20", rough=0.84),
        "interior_wall": make("interior_wall", "#3c3a36", rough=0.78),
        "oak_wood": make("oak_wood", "#ab7d50", rough=0.52, emit=0.06),
        "walnut_wood": make("walnut_wood", "#63442d", rough=0.56),
        "linen_blind": make("linen_blind", "#d6cfc0", rough=0.74, emit=0.08),
        "canvas_blue": make("canvas_blue", "#2d5885", rough=0.58, emit=0.20),
        "canvas_gold": make("canvas_gold", "#e0a63a", rough=0.54, emit=0.24),
        "canvas_red": make("canvas_red", "#c4382f", rough=0.56, emit=0.22),
        "canvas_teal": make("canvas_teal", "#327d74", rough=0.56, emit=0.20),
        "spot_lens": make("spot_lens", "#fff2d4", rough=0.22, emit=1.95),
        "pendant_glow": make("pendant_glow", "#fdebc6", rough=0.28, emit=1.75),
        "gallery_wash": make("gallery_wash", "#faecd0", rough=0.36, emit=1.45),
    }
    p["igu_glass"] = [
        make(f"igu_glass_{i}", col, "glass", rough=rgh, metal=0.06)
        for i, (col, rgh) in enumerate((
            ("#8ea8b2", 0.075),
            ("#7e98a4", 0.090),
            ("#96aeb4", 0.080),
            ("#758f9b", 0.105),
            ("#86a2a8", 0.095),
            ("#6d8692", 0.115),
        ))
    ]
    p["facade_glass"] = [
        make(f"fglass_{i}", col, "facade_glass", rough=0.12 + 0.018 * i, metal=0.34)
        for i, col in enumerate((
            "#3e4e59", "#4a5c68", "#384751", "#526571", "#43565e", "#4d6069"
        ))
    ]
    p["brick_tones"] = (
        p["brick_salmon"],
        p["brick_terracotta"],
        p["brick_ochre"],
        p["brick_dark"],
        p["brick_kiln"],
        p["brick_main"],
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


def _brick_wall_y(scope, p, x0, x1, y0, y1, z0, z1, rng, *, face_south=True, density=0.16, grey=False):
    """Purposeful, clean 1950s brick wall with mortar bands and selective 3D header/stretcher accents."""
    w, d, h = x1 - x0, y1 - y0, z1 - z0
    if w <= 0.02 or d <= 0.02 or h <= 0.02:
        return
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    scope.box((cx, cy, 0.5 * (z0 + z1)), (w, d, h), p["brick_grey"] if grey else p["brick_main"])
    y_face = y0 if face_south else y1
    sgn = -1.0 if face_south else 1.0
    tones = (p["brick_grey_dk"], p["brick_grey_lt"]) if grey else p["brick_tones"]
    course_h = 0.13
    n_rows = max(1, int(h / course_h))
    for r in range(n_rows):
        zc = z0 + (r + 0.5) * course_h
        if zc + 0.04 > z1:
            break
        if r % 2 == 1:
            scope.box((cx, y_face + sgn * 0.003, zc - 0.5 * course_h),
                      (w - 0.02, 0.006, 0.012), p["mortar"] if r % 6 == 1 else p["mortar_shadow"])
        bx = x0 + 0.18 + (0.13 if r % 2 else 0.0)
        while bx < x1 - 0.12:
            if rng.random() < density:
                bw = 0.115 if rng.random() < 0.25 else 0.235
                rel = rng.uniform(0.005, 0.009)
                scope.box((bx, y_face + sgn * 0.5 * rel, zc), (bw, rel, 0.056), tones[rng.randrange(len(tones))])
            bx += 0.26


def _brick_wall_x(scope, p, x0, x1, y0, y1, z0, z1, rng, *, face_east=True, density=0.14):
    d, w, h = x1 - x0, y1 - y0, z1 - z0
    if w <= 0.02 or d <= 0.02 or h <= 0.02:
        return
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    scope.box((cx, cy, 0.5 * (z0 + z1)), (d, w, h), p["brick_main"])
    x_face = x1 if face_east else x0
    sgn = 1.0 if face_east else -1.0
    course_h = 0.13
    n_rows = max(1, int(h / course_h))
    for r in range(n_rows):
        zc = z0 + (r + 0.5) * course_h
        if zc + 0.04 > z1:
            break
        if r % 2 == 1:
            scope.box((x_face + sgn * 0.003, cy, zc - 0.5 * course_h),
                      (0.006, w - 0.02, 0.012), p["mortar_shadow"])
        by = y0 + 0.18 + (0.13 if r % 2 else 0.0)
        while by < y1 - 0.12:
            if rng.random() < density:
                bw = 0.235
                rel = rng.uniform(0.005, 0.009)
                scope.box((x_face + sgn * 0.5 * rel, by, zc),
                          (rel, bw, 0.056), p["brick_tones"][rng.randrange(len(p["brick_tones"]))])
            by += 0.28


def _segmented_precast_band_y(scope, p, x0, x1, y_c, z_c, depth_y, height_z, seg_len=1.85):
    total_w = x1 - x0
    n_seg = max(2, int(round(total_w / seg_len)))
    step = total_w / n_seg
    scope.box((0.5 * (x0 + x1), y_c, z_c), (total_w - 0.02, depth_y - 0.025, height_z - 0.02), p["conc_joint"])
    for i in range(n_seg):
        sa = x0 + i * step + 0.006
        sb = x0 + (i + 1) * step - 0.006
        mat = p["conc_band"] if (i % 3 != 1) else p["conc_band_alt"]
        scope.box((0.5 * (sa + sb), y_c, z_c), (sb - sa, depth_y, height_z), mat)
        if i > 0 and i % 2 == 0:
            jx = x0 + i * step
            scope.box((jx, y_c - 0.5 * depth_y + 0.022, z_c - 0.5 * height_z - 0.13),
                      (0.08, 0.010, 0.24), p["drip_stain"])


def _perforated_brick_screen_south(scope, p, x0, x1, y_front, z0, z1, seed=10):
    """3D Flemish-honeycomb perforated red-brick screen (镂空砖墙) over a 1.2 m recessed dark cavity."""
    rng = Random(seed)
    w, h = x1 - x0, z1 - z0
    cx, cz = 0.5 * (x0 + x1), 0.5 * (z0 + z1)
    cav_y0, cav_y1 = y_front + 0.36, y_front + 1.55
    scope.box((cx, cav_y1, cz), (w + 0.18, 0.12, h + 0.12), p["interior_dark"])
    scope.box((x0 - 0.06, 0.5 * (cav_y0 + cav_y1), cz), (0.12, cav_y1 - cav_y0, h + 0.12), p["interior_dark"])
    scope.box((x1 + 0.06, 0.5 * (cav_y0 + cav_y1), cz), (0.12, cav_y1 - cav_y0, h + 0.12), p["interior_dark"])
    scope.box((cx, 0.5 * (cav_y0 + cav_y1), z0 - 0.05), (w + 0.18, cav_y1 - cav_y0, 0.10), p["interior_dark"])
    scope.box((cx, 0.5 * (cav_y0 + cav_y1), z1 + 0.05), (w + 0.18, cav_y1 - cav_y0, 0.10), p["interior_dark"])
    n_inner = max(2, int(round(w / 1.15)))
    for k in range(1, n_inner):
        scope.box((x0 + w * k / n_inner, y_front + 0.44, cz), (0.055, 0.08, h), p["steel_black"])

    course_h = 0.095
    brick_w, brick_d = 0.214, 0.210
    pitch_x = 0.296
    n_courses = max(3, int(math.floor(h / course_h)))
    actual_step = h / n_courses
    for row in range(n_courses):
        zc = z0 + (row + 0.5) * actual_step
        if row > 0 and row % 2 == 0:
            scope.box((cx, y_front + 0.11, z0 + row * actual_step), (w - 0.02, 0.12, 0.013), p["mortar"])
        bx = x0 + 0.12 + (0.5 * pitch_x if row % 2 == 1 else 0.0)
        while bx - 0.5 * brick_w < x1 - 0.02:
            left = max(x0 + 0.008, bx - 0.5 * brick_w)
            right = min(x1 - 0.008, bx + 0.5 * brick_w)
            if right - left >= 0.065:
                mat = p["brick_tones"][rng.randrange(len(p["brick_tones"]))]
                scope.box((0.5 * (left + right), y_front + 0.5 * brick_d, zc),
                          (right - left, brick_d, min(0.066, actual_step * 0.78)), mat)
            bx += pitch_x


def _ac_unit_east(scope, p, x_wall, y_c, z_c):
    """Clean wall-mounted split AC condenser unit."""
    for dy in (-0.32, 0.32):
        scope.box((x_wall + 0.20, y_c + dy, z_c - 0.30), (0.38, 0.045, 0.036), p["steel_rust"])
        scope.beam((x_wall + 0.03, y_c + dy, z_c - 0.28), (x_wall + 0.32, y_c + dy, z_c - 0.08),
                   0.026, 0.026, p["steel_rust"])
    scope.box((x_wall + 0.21, y_c, z_c), (0.34, 0.84, 0.56), p["ac_body"])
    scope.cylinder((x_wall + 0.35, y_c - 0.12, z_c), (x_wall + 0.39, y_c - 0.12, z_c),
                   0.20, p["interior_dark"], 14)
    scope.cylinder((x_wall + 0.36, y_c - 0.12, z_c), (x_wall + 0.395, y_c - 0.12, z_c),
                   0.055, p["alu_brushed"], 10)


def _industrial_block(scope, p, x0, x1, y0, y1, h, wall_key, trim_key, seed=0, sawtooth=False):
    """Clean 4-sided 798 industrial hall or urban background slab with optional sawtooth skylights."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_key])
    scope.box((cx, cy, 0.18), (w + 0.20, d + 0.20, 0.36), p["plinth"])
    scope.box((cx, cy, h + 0.15), (w + 0.34, d + 0.34, 0.30), p[trim_key])

    if sawtooth and d >= 24.0:
        n_teeth = min(5, max(3, int(d // 10.5)))
        t_span = (d - 4.0) / n_teeth
        sw = w * 0.72
        for ti in range(n_teeth):
            ty0 = y0 + 2.0 + ti * t_span
            ty1 = ty0 + 0.86 * t_span
            tz_pk = h + 1.95
            scope.quad((cx - 0.5 * sw, ty0, h + 0.30), (cx + 0.5 * sw, ty0, h + 0.30),
                       (cx + 0.5 * sw, ty1, tz_pk), (cx - 0.5 * sw, ty1, tz_pk), p["roof_felt"])
            _quad_y(scope, cx - 0.5 * sw, cx + 0.5 * sw, ty1, h + 0.30, tz_pk,
                    p["facade_glass"][ti % 6], face_south=False)
            for sx_g in (-1.0, 1.0):
                gx_t = cx + sx_g * 0.5 * sw
                pts_tri = ((gx_t, ty0, h + 0.30), (gx_t, ty1, h + 0.30), (gx_t, ty1, tz_pk))
                scope.poly3d(pts_tri if sx_g > 0 else tuple(reversed(pts_tri)), p[wall_key])

    n_fl = max(2, int(h // 3.55))
    n_bx = max(3, int(w // 5.2))
    step_x = w / n_bx
    for face_south, fy, sgn in ((True, y0, -1.0), (False, y1, 1.0)):
        for k in range(n_bx):
            wx = x0 + (k + 0.5) * step_x
            ww = step_x * 0.60
            for fl in range(n_fl):
                wz0 = 0.95 + fl * 3.50
                if wz0 + 1.95 < h - 0.35:
                    tint = p["facade_glass"][(k + fl + rng.randrange(3)) % 6]
                    _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn * 0.06,
                            wz0, wz0 + 1.85, tint, face_south=face_south)
                    scope.box((wx, fy + sgn * 0.07, wz0 - 0.05), (ww + 0.18, 0.14, 0.10), p["conc_weathered"])

    n_by = max(3, int(d // 5.5))
    step_y = d / n_by
    for face_east, fx, sgn in ((False, x0, -1.0), (True, x1, 1.0)):
        for k in range(n_by):
            wy = y0 + (k + 0.5) * step_y
            ww = step_y * 0.60
            for fl in range(n_fl):
                wz0 = 0.95 + fl * 3.50
                if wz0 + 1.95 < h - 0.35:
                    tint = p["facade_glass"][(k + fl + 2) % 6]
                    _quad_x(scope, fx + sgn * 0.06, wy - 0.5 * ww, wy + 0.5 * ww,
                            wz0, wz0 + 1.85, tint, face_east=face_east)


def _build_enjoy_art_museum(root, p):
    """Enjoy Art Museum (`悦·美术馆`): 5-chord folded-arch red-brick gable, tie-bands & perforated screens."""
    rng = Random(79801)
    x_w, x_e = -22.5, -4.0
    x_mid = 0.5 * (x_w + x_e)
    y_s, y_n = 20.0, 96.0
    wall_t = 0.38

    # Cement plinth sitting cleanly above PLAZA_Z = 0.34 m
    for px_c, pw_c in ((-19.65, 5.72), (-12.30, 0.42), (-4.35, 0.72)):
        root.box((px_c, y_s + 0.20, 0.30), (pw_c, 0.44, 0.60), p["plinth"])
    root.box((-8.40, y_s + 0.20, 0.22), (7.42, 0.44, 0.44), p["conc_weathered"])

    # Ground tier (Z = 0.60..3.56) + wide right perforated brick screen (lx in [-12.1, -4.7])
    _brick_wall_y(root, p, -22.5, -16.8, y_s, y_s + wall_t, 0.60, 3.56, rng, density=0.22)
    _brick_wall_y(root, p, -12.5, -12.1, y_s, y_s + wall_t, 0.60, 3.56, rng, density=0.22)
    _brick_wall_y(root, p, -4.7, -4.0, y_s, y_s + wall_t, 0.60, 3.56, rng, density=0.22)
    _perforated_brick_screen_south(root, p, -12.1, -4.7, y_s + 0.03, PLAZA_Z + 0.10, 3.56, seed=101)
    root.box((-7.65, y_s - 0.005, 1.56), (0.44, 0.02, 0.58), p["sign_white"])

    # Deep bright museum-white gallery vestibule behind aluminum double glass doors (lx in [-16.8, -12.5])
    root.box((-14.65, 24.30, 0.18), (5.60, 7.90, 0.34), p["gal_concrete"])
    root.box((-14.65, 24.30, 3.74), (5.60, 7.90, 0.20), p["gal_white"])
    root.box((-17.38, 24.30, 1.98), (0.18, 7.90, 3.48), p["gal_white"])
    root.box((-11.92, 24.30, 1.98), (0.18, 7.90, 3.48), p["gal_warm_wall"])
    root.box((-14.65, 28.18, 1.98), (5.60, 0.20, 3.48), p["gal_white"])
    for cx_art, c_mat in ((-15.85, "canvas_blue"), (-14.55, "canvas_red"), (-13.25, "canvas_gold")):
        root.box((cx_art, 28.00, 2.02), (1.02, 0.05, 1.38), p[c_mat])
    root.box((-12.06, 23.60, 1.98), (0.05, 2.10, 1.44), p["board_ochre"])
    root.box((-16.15, 24.80, 0.80), (1.15, 2.10, 0.92), p["gal_white"])
    root.box((-14.65, 23.60, 3.61), (3.10, 0.34, 0.04), p["gallery_wash"])

    # Brushed aluminum entrance frame, closed right glass leaf, inward-opened left leaf & swung black iron gate
    root.box((-16.75, y_s + 0.20, 1.95), (0.11, 0.40, 3.22), p["alu_brushed"])
    root.box((-12.55, y_s + 0.20, 1.95), (0.11, 0.40, 3.22), p["alu_brushed"])
    root.box((-14.65, y_s + 0.20, 3.51), (4.30, 0.42, 0.10), p["alu_brushed"])
    root.box((-14.61, 20.26, 1.93), (0.08, 0.07, 3.16), p["alu_brushed"])
    root.box((-12.63, 20.26, 1.93), (0.08, 0.07, 3.16), p["alu_brushed"])
    root.box((-13.62, 20.26, 1.24), (1.96, 0.07, 0.08), p["alu_brushed"])
    _quad_y(root, -14.56, -12.68, 20.25, 0.38, 1.20, p["igu_glass"][0], face_south=True)
    _quad_y(root, -14.56, -12.68, 20.25, 1.28, 3.45, p["igu_glass"][2], face_south=True)

    left_door = root.child((-16.69, 20.28, 0.0), delta_yaw=0.68)
    left_door.box((0.04, 0.0, 1.93), (0.08, 0.07, 3.16), p["alu_brushed"])
    left_door.box((1.98, 0.0, 1.93), (0.08, 0.07, 3.16), p["alu_brushed"])
    _quad_y(left_door, 0.08, 1.94, -0.01, 0.38, 3.45, p["igu_glass"][1], face_south=True)

    gate_l = root.child((-16.82, y_s - 0.06, 0.0), delta_yaw=pi + 0.15)
    gate_w = 2.12
    for gz in (0.40, 1.24, 3.48):
        gate_l.box((0.5 * gate_w, 0.0, gz), (gate_w, 0.05, 0.065), p["steel_black"])
    for b_idx in range(15):
        gate_l.box((gate_w * (b_idx + 0.5) / 15.0, 0.0, 1.94), (0.024, 0.032, 3.04), p["steel_black"])

    _segmented_precast_band_y(root, p, -16.95, -12.35, y_s + 0.18, 3.63, wall_t + 0.04, 0.14, seg_len=1.55)

    # Mid-lower tier (Z = 3.70..6.00) + central perforated screen + 3D museum signage
    _brick_wall_y(root, p, -22.5, -16.8, y_s, y_s + wall_t, 3.70, 6.00, rng, density=0.20)
    _perforated_brick_screen_south(root, p, -16.8, -12.5, y_s + 0.03, 3.70, 6.00, seed=202)
    _brick_wall_y(root, p, -12.5, -4.0, y_s, y_s + wall_t, 3.70, 6.00, rng, density=0.20)

    for tx_anc in (-21.3, -17.6, -11.4, -5.1):
        for tz_anc in (5.80, 8.20):
            root.box((tx_anc, y_s - 0.012, tz_anc), (0.24, 0.018, 0.075), p["iron_forged"])
            root.box((tx_anc, y_s - 0.012, tz_anc), (0.075, 0.018, 0.24), p["iron_forged"])

    for gx_i in range(2):
        for gz_i in range(3):
            lx_dot, lz_dot = -10.62 + gx_i * 0.20, 4.98 + gz_i * 0.18
            root.box((lx_dot + 0.01, y_s - 0.014, lz_dot - 0.01), (0.12, 0.024, 0.12), p["sign_rim"])
            root.box((lx_dot, y_s - 0.042, lz_dot), (0.105, 0.030, 0.105), p["sign_charcoal"])
    root.text_3d("悦·美术馆", (-8.18, y_s - 0.012, 5.18), 0.50, p["sign_rim"],
                 local_yaw=0.0, max_width=3.65, bold=True, depth=0.028)
    root.text_3d("悦·美术馆", (-8.20, y_s - 0.044, 5.20), 0.50, p["sign_charcoal"],
                 local_yaw=0.0, max_width=3.65, bold=True, depth=0.036)
    root.text_3d("ENJOY ART MUSEUM", (-8.45, y_s - 0.040, 4.71), 0.21, p["sign_charcoal"],
                 local_yaw=0.0, max_width=4.15, bold=True, depth=0.030)

    # First & Second signature horizontal precast concrete tie-bands (山墙双横带, Z = 6.12 m & 8.48 m)
    _segmented_precast_band_y(root, p, x_w - 0.02, x_e + 0.02, y_s + 0.18, 6.12, wall_t + 0.06, 0.24)
    _brick_wall_y(root, p, -22.5, -16.8, y_s, y_s + wall_t, 6.24, 8.36, rng, density=0.18)
    _perforated_brick_screen_south(root, p, -16.8, -12.5, y_s + 0.03, 6.24, 8.36, seed=303)
    _brick_wall_y(root, p, -12.5, -4.0, y_s, y_s + wall_t, 6.24, 8.36, rng, density=0.18)
    _segmented_precast_band_y(root, p, x_w - 0.02, x_e + 0.02, y_s + 0.18, 8.48, wall_t + 0.06, 0.24)

    # =========================================================================
    # AUTHENTIC 5-CHORD POLYGONAL FOLDED-ARCH RED-BRICK GABLE (折拱红砖山墙)
    # 5 crisp straight chords matching ART_03_798Bauhaus & C01-F precast truss profile!
    # =========================================================================
    folded_knots = (
        (-22.50, 9.64),
        (-19.00, 10.48),
        (-15.35, 11.06),
        (-11.15, 11.06),
        (-7.50, 10.48),
        (-4.00, 9.64),
    )
    for (xa, za), (xb, zb) in zip(folded_knots, folded_knots[1:]):
        root.quad((xa, y_s, 8.60), (xb, y_s, 8.60), (xb, y_s, zb), (xa, y_s, za), p["brick_main"])
        root.quad((xb, y_s + wall_t, 8.60), (xa, y_s + wall_t, 8.60),
                  (xa, y_s + wall_t, za), (xb, y_s + wall_t, zb), p["brick_dark"])
        # Double-stepped precast concrete folded-arch coping slabs
        n_sub = 4
        for s_i in range(n_sub):
            t0, t1 = s_i / n_sub, (s_i + 1) / n_sub
            sa, sb = xa + (xb - xa) * t0 + 0.008, xa + (xb - xa) * t1 - 0.008
            sza, szb = za + (zb - za) * t0, za + (zb - za) * t1
            c_mat = p["conc_band"] if s_i % 2 == 0 else p["conc_band_alt"]
            root.beam((sa, y_s + 0.18, sza + 0.08), (sb, y_s + 0.18, szb + 0.08), 0.48, 0.17, c_mat)
            root.beam((sa, y_s + 0.17, sza + 0.22), (sb, y_s + 0.17, szb + 0.22), 0.60, 0.13, p["conc_weathered"])
        # Folded-vault roof facet running north to ly = 96.0 m
        root.quad((xa, 20.40, za - 0.08), (xb, 20.40, zb - 0.08),
                  (xb, y_n + 0.15, zb - 0.08), (xa, y_n + 0.15, za - 0.08), p["roof_felt"])
        for rib_y in range(25, 95, 7):
            root.beam((xa, rib_y, za - 0.04), (xb, rib_y, zb - 0.04), 0.12, 0.055, p["roof_rib"])

    # Horizontal mortar lines & brick accents across the 5-chord folded gable tympanum
    for zc in (8.86, 9.14, 9.42, 9.70, 9.98, 10.26, 10.54, 10.82):
        # Compute chord half-width at height zc by piecewise interpolation on left half
        if zc <= 9.64:
            half_span = 9.25
        elif zc <= 10.48:
            half_span = 9.25 - 3.50 * ((zc - 9.64) / (10.48 - 9.64))
        else:
            half_span = 5.75 - 3.65 * ((zc - 10.48) / (11.06 - 10.48))
        if half_span > 0.4:
            root.box((x_mid, y_s - 0.003, zc), (2.0 * half_span - 0.24, 0.006, 0.012), p["mortar_shadow"])

    _quad_x(root, x_w, y_s, y_s + wall_t, 8.60, 9.64, p["brick_dark"], face_east=False)
    _quad_x(root, x_e, y_s, y_s + wall_t, 8.60, 9.64, p["brick_dark"], face_east=True)
    for sx, cx_corbel in ((-1, x_w + 0.08), (1, x_e - 0.08)):
        root.box((cx_corbel + sx * 0.14, y_s + 0.20, 9.62), (0.54, 0.58, 0.46), p["conc_band"])
        root.box((cx_corbel + sx * 0.10, y_s + 0.20, 9.26), (0.42, 0.52, 0.30), p["conc_weathered"])

    # Main hall west & north closing walls
    root.box((x_w + 0.22, 0.5 * (20.38 + y_n), 4.82), (0.44, y_n - 20.38, 9.64), p["brick_main"])
    root.box((x_mid, y_n - 0.24, 4.82), (x_e - x_w, 0.48, 9.64), p["brick_dark"])

    # East Alley Side Wall (lx = -4.0, ly in [20.0, 96.0]): downspout, banner, Portal 1/2 & 16 long windows
    root.box((-3.95, 0.5 * (y_s + y_n), 9.56), (0.54, y_n - y_s, 0.30), p["conc_weathered"])
    _brick_wall_x(root, p, -4.44, -4.00, 20.0, 25.0, 0.45, 9.42, rng, face_east=True, density=0.18)
    root.box((-4.18, 22.50, 0.225), (0.48, 5.00, 0.45), p["plinth"])

    # SE corner galvanized downspout + upper magenta banner + plaza pink poster totem (on PLAZA_Z!)
    root.box((-3.89, 20.24, 9.24), (0.24, 0.26, 0.28), p["galv"])
    root.cylinder((-3.90, 20.24, 0.25), (-3.90, 20.24, 9.12), 0.052, p["galv"], 12)
    root.box((-3.94, 23.30, 6.66), (0.08, 4.20, 4.20), p["frame_white"])
    root.box((-3.89, 23.30, 6.66), (0.05, 4.04, 4.04), p["banner_magenta"])
    root.cylinder((-3.86, 22.90, 5.80), (-3.84, 22.90, 5.80), 0.86, p["banner_coral"], 18)

    root.box((-4.46, 19.36, PLAZA_Z + 0.055), (0.86, 0.34, 0.11), p["frame_white"])
    root.box((-4.46, 19.36, PLAZA_Z + 1.12), (0.74, 0.14, 2.02), p["banner_pink"])

    # Projecting white box-frame Portal 2 vitrine (ly in [25.0, 28.7]) wired with `storefront.display`!
    # Facade glass at lx = -3.41 facing +X East -> interior is -X (`yaw = +pi * 0.5`), back wall at lx = -5.88!
    root.box((-4.75, 26.85, 0.14), (2.40, 3.80, 0.08), p["gal_concrete"])
    root.box((-4.75, 26.85, 3.72), (2.40, 3.80, 0.14), p["gal_white"])
    root.box((-5.88, 26.85, 1.96), (0.18, 3.80, 3.60), p["gal_white"])
    root.box((-4.75, 24.98, 1.96), (2.30, 0.16, 3.60), p["frame_white"])
    root.box((-4.75, 28.72, 1.96), (2.30, 0.16, 3.60), p["frame_white"])
    root.box((-3.72, 24.98, 1.96), (0.68, 0.18, 3.62), p["frame_white"])
    root.box((-3.72, 28.72, 1.96), (0.68, 0.18, 3.62), p["frame_white"])
    root.box((-3.72, 26.85, 3.72), (0.70, 3.92, 0.18), p["frame_white"])
    root.box((-3.72, 26.85, 0.18), (0.68, 3.92, 0.08), p["frame_white"])
    _quad_x(root, -3.41, 25.08, 28.62, 0.22, 3.62, p["igu_glass"][0], face_east=True)
    storefront_display(
        root.child((-3.58, 26.85, 0.20), pi * 0.5),
        2.80,
        1,
        p["steel_dark"],
        p["gallery_wash"],
        p["oak_wood"],
        (p["banner_pink"], p["canvas_gold"], p["canvas_blue"], p["board_white"]),
        clear_depth=2.05,
    )

    # 16 Upper Steel-Sash Long Windows (侧墙长窗, ly in [25.8, 95.4], Z = 4.56..6.96) + folded interior trusses
    root.box((-6.45, 60.5, 4.22), (4.10, 70.0, 0.18), p["gal_concrete"])
    root.box((-8.45, 60.5, 6.80), (0.20, 70.0, 5.10), p["gal_warm_wall"])
    root.box((-4.22, 60.6, 8.22), (0.44, 69.8, 2.52), p["brick_main"])
    root.box((-4.11, 60.6, 4.50), (0.56, 69.8, 0.12), p["conc_weathered"])

    bay_pitch = 4.35
    for b in range(16):
        by0 = 25.80 + b * bay_pitch
        by1 = by0 + bay_pitch
        w_y0, w_y1 = by0 + 0.24, by1 - 0.24
        w_cy, w_len = 0.5 * (w_y0 + w_y1), w_y1 - w_y0
        root.beam((-8.35, by0 + 0.12, 7.65), (-4.48, by0 + 0.12, 6.82), 0.20, 0.24, p["conc_band"])
        root.box((-4.20, by0 + 0.12, 5.76), (0.44, 0.24, 2.40), p["brick_dark"])
        root.box((-4.20, by1 - 0.12, 5.76), (0.44, 0.24, 2.40), p["brick_dark"])
        _quad_x(root, -4.22, w_y0, w_y1, 4.58, 6.94, p["igu_glass"][b % 6], face_east=True)
        for sub_k in range(1, 4):
            root.box((-4.15, w_y0 + w_len * sub_k / 4.0, 5.76), (0.08, 0.048, 2.36), p["steel_dark"])
        for tz in (5.36, 6.16):
            root.box((-4.15, w_cy, tz), (0.08, w_len, 0.048), p["steel_dark"])
        if b >= 1:
            root.box((-4.22, w_cy, 2.22), (0.44, bay_pitch, 4.44), p["brick_main"])
            root.box((-4.18, w_cy, 0.225), (0.46, bay_pitch, 0.45), p["plinth"])

    for ac_y in (26.1, 27.5, 36.0, 48.5, 62.0):
        _ac_unit_east(root, p, -4.00, ac_y, 4.18)


def _build_west_monolith_and_annex(root, p):
    """West plaza exhibition monolith (`智象`), chiller stand & 2F red-brick industrial annex."""
    rng = Random(79802)
    z0, z1 = PLAZA_Z, 9.48
    x0, x1 = -27.80, -22.60
    y0, y1 = 18.45, 19.88
    cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
    root.box((cx, cy, cz), (x1 - x0, y1 - y0, z1 - z0), p["board_white"])
    root.box((x0 - 0.02, cy, cz), (0.04, y1 - y0 + 0.02, z1 - z0), p["board_red"])
    yf1, yf2 = y0 - 0.024, y0 - 0.032
    root.poly3d(((x0 - 0.03, yf2, z1), (x0 - 0.03, yf2, 6.32), (-23.35, yf2, z1)), p["board_red"])
    root.poly3d(((x0 - 0.03, yf1, 6.32), (x0 - 0.03, yf1, z0), (-24.15, yf1, 2.38), (-25.55, yf1, 5.10)), p["board_ochre"])
    root.poly3d(((x0 + 0.05, yf2, z0), (x1, yf2, z0), (-23.45, yf2, 2.80)), p["board_red"])
    root.text_3d("智 象", (-25.18, yf2 - 0.012, 6.42), 1.06, p["text_crimson"],
                 local_yaw=0.0, max_width=3.65, bold=True, depth=0.042)
    root.text_3d("当代艺术展", (-25.18, yf2 - 0.012, 5.30), 0.42, p["text_crimson"],
                 local_yaw=0.0, max_width=3.50, bold=True, depth=0.032)

    # Elevated AC chiller stand (-28.58, 17.3) grounded on PLAZA_Z
    root.box((-28.58, 17.35, PLAZA_Z + 1.15), (0.90, 0.66, 2.30), p["frame_white"])
    root.box((-28.58, 17.28, PLAZA_Z + 3.25), (1.14, 0.76, 1.42), p["ac_body"])
    for post_x in (-29.10, -28.06):
        for post_y in (16.95, 17.63):
            root.box((post_x, post_y, PLAZA_Z + 1.92), (0.08, 0.08, 3.84), p["steel_rust"])

    # 2F Red-Brick Industrial Annex (lx in [-48.0, -28.2], ly in [17.5, 48.0]) & Far-Left Grey-Brick Hall
    root.box((-38.1, 32.85, 4.18), (19.8, 30.5, 8.08), p["brick_main"])
    _brick_wall_y(root, p, -48.0, -28.2, 17.5, 17.92, 0.45, 8.08, rng, density=0.16)
    root.box((-38.1, 32.75, 0.225), (19.9, 30.6, 0.45), p["plinth"])
    root.box((-38.1, 32.66, 8.32), (20.3, 30.9, 0.22), p["conc_weathered"])
    for idx, wx in enumerate((-30.4, -33.6, -36.8, -40.0, -43.2, -46.2)):
        root.box((wx, 17.42, 5.75), (1.92, 0.14, 2.26), p["steel_dark"])
        _quad_y(root, wx - 0.88, wx + 0.88, 17.39, 4.66, 6.84, p["igu_glass"][idx % 6], face_south=True)
        root.box((wx, 17.36, 5.75), (0.055, 0.06, 2.18), p["steel_black"])

    _industrial_block(root, p, -65.2, -48.6, 15.8, 56.0, 9.20, "brick_grey", "conc_weathered", seed=79819)


def _curved_pipe_elbow(scope, cx, cy, z_c, radius_bend, pipe_r, a0, a1, n_seg, mat):
    """Multi-chord horizontal 3D steam pipe elbow in XY at elevation z_c."""
    for i in range(n_seg):
        t0 = a0 + (a1 - a0) * (i / n_seg)
        t1 = a0 + (a1 - a0) * ((i + 1) / n_seg)
        p0 = (cx + radius_bend * cos(t0), cy + radius_bend * sin(t0), z_c)
        p1 = (cx + radius_bend * cos(t1), cy + radius_bend * sin(t1), z_c)
        scope.cylinder(p0, p1, pipe_r, mat, 12)


def _build_east_pipe_gantries_and_alley(root, p):
    """East-side industrial bent-pipe portal gantry (`C01-F` vs `C01-R` / `Offset`) & East alley buildings."""
    rng = Random(79803)

    # =========================================================================
    # 1. SIGNATURE EAST-SIDE INDUSTRIAL BENT-PIPE PORTAL GANTRY (东侧工业弯管门架)
    #    Runs along North walk of 797 Rd EAST of narrow alley (lx in [+6.3, +37.5], ly in [+2.4, +4.1]).
    #    - Completely outside `Main` & `Ref_ART_03_798Bauhaus` (+69 deg right of eye)
    #    - Sweeps into RIGHT FOREGROUND of `Offset` (+4..+15 deg) and `C01-R` while receding behind
    #      the platform tree in `C01-F`!
    # =========================================================================
    portal_xs = (6.55, 13.4, 21.0, 28.8, 36.6)
    for idx, px in enumerate(portal_xs):
        for py in (2.52, 4.02):
            root.box((px, py, 2.38), (0.20, 0.20, 4.50), p["steel_rust"])
            root.box((px, py, 0.24), (0.34, 0.34, 0.16), p["plinth"])
        root.box((px, 3.27, 4.54), (0.22, 1.82, 0.22), p["steel_rust"])
        root.box((px, 3.27, 3.38), (0.18, 1.72, 0.18), p["steel_rust"])
        root.beam((px, 2.62, 3.92), (px, 3.12, 4.50), 0.12, 0.12, p["steel_rust"])
        if idx == 0:
            # Vertical blue-and-white 798 gallery tab sign (`感叹号`) on west portal post (C01-R right!)
            root.box((px - 0.14, 2.42, 4.18), (0.08, 0.34, 0.96), p["sign_white"])
            root.box((px - 0.19, 2.42, 4.24), (0.02, 0.26, 0.72), p["sign_blue"])

    # Main E-W overhead insulated steam pipes (`Z = 4.18 m` & `Z = 3.60 m`) + cantilevered U-bend expansion loop!
    root.cylinder((10.6, 2.62, 4.18), (37.8, 2.62, 4.18), 0.21, p["pipe_clad"], 14)
    root.cylinder((6.40, 3.55, 3.60), (37.8, 3.55, 3.60), 0.155, p["pipe_clad"], 12)
    for fx in (11.2, 17.2, 24.8, 32.5):
        root.cylinder((fx - 0.05, 2.62, 4.18), (fx + 0.05, 2.62, 4.18), 0.245, p["steel_rust"], 14)
        root.cylinder((fx - 0.22, 3.55, 3.60), (fx + 0.22, 3.55, 3.60), 0.165, p["pipe_collar"], 12)

    # Prominent horizontal/cantilevered 180-deg U-bend steam expansion elbow loop at lx in [5.95, 10.6] (C01-R!)
    _curved_pipe_elbow(root, 10.60, 2.12, 4.10, 0.50, 0.20, 0.0, 0.5 * pi, 6, p["pipe_clad"])
    root.cylinder((6.72, 1.88, 3.96), (10.35, 1.88, 4.08), 0.20, p["pipe_clad"], 14)
    _curved_pipe_elbow(root, 6.72, 2.38, 3.92, 0.50, 0.20, 0.5 * pi, 1.5 * pi, 10, p["pipe_clad"])
    root.cylinder((6.72, 2.88, 3.92), (10.60, 2.88, 4.16), 0.19, p["pipe_clad"], 14)
    for ex_fl in (6.80, 9.85):
        root.cylinder((ex_fl - 0.04, 1.88, 4.02), (ex_fl + 0.04, 1.88, 4.02), 0.24, p["steel_rust"], 14)

    # Ground-level dark exhibition poster frame & red vintage booth under East bent-pipe gantry (C01-F / C01-R!)
    root.box((8.45, 2.95, 1.75), (1.45, 0.14, 2.55), p["steel_dark"])
    root.box((8.45, 2.86, 1.75), (1.28, 0.04, 2.32), p["brick_dark"])
    root.box((7.15, 3.35, 1.22), (0.78, 0.78, 2.14), p["ucca_red"])
    root.box((7.15, 3.35, 2.34), (0.86, 0.86, 0.12), p["ucca_red"])

    # South-side 797 Rd overhead industrial pipe colonnade (ly = -12.45, C01-R left side!)
    for px_s in range(-44, 42, 7):
        root.box((px_s, -12.45, 1.92), (0.18, 0.18, 3.55), p["steel_rust"])
        root.box((px_s, -12.20, 3.62), (0.20, 0.96, 0.16), p["steel_rust"])
    root.cylinder((-46.0, -11.95, 3.82), (43.0, -11.95, 3.82), 0.16, p["pipe_clad"], 12)
    root.cylinder((-46.0, -12.55, 3.82), (43.0, -12.55, 3.82), 0.14, p["pipe_clad"], 12)
    for ox_s in range(-38, 38, 11):
        root.cylinder((ox_s - 0.35, -11.95, 3.82), (ox_s + 0.35, -11.95, 3.82), 0.17, p["pipe_collar"], 12)

    # =========================================================================
    # 2. FOREGROUND SE 3F BRICK CORNER (ly in [4.6, 9.6]) & 2F GLASS CREATIVE STUDIO (ly in [9.6, 21.4])
    # =========================================================================
    root.box((17.9, 7.1, 5.75), (16.2, 5.0, 11.10), p["brick_main"])
    _brick_wall_y(root, p, 7.50, 26.0, 4.6, 5.0, 0.45, 11.30, rng, face_south=True, density=0.16)
    _brick_wall_x(root, p, 7.48, 7.90, 4.6, 5.3, 0.45, 11.30, rng, face_east=False)
    _brick_wall_x(root, p, 7.48, 7.90, 8.7, 9.6, 0.45, 11.30, rng, face_east=False)
    _brick_wall_x(root, p, 7.48, 7.90, 5.3, 8.7, 3.55, 4.55, rng, face_east=False)
    _brick_wall_x(root, p, 7.48, 7.90, 5.3, 8.7, 7.25, 11.30, rng, face_east=False)
    root.box((16.75, 7.1, 0.225), (18.54, 5.1, 0.45), p["plinth"])
    root.box((8.80, 7.0, 4.00), (2.10, 3.4, 7.00), p["gal_warm_wall"])
    _quad_x(root, 7.56, 5.35, 8.65, 0.65, 3.52, p["igu_glass"][1], face_east=False)
    _quad_x(root, 7.56, 5.35, 8.65, 4.58, 7.22, p["igu_glass"][3], face_east=False)

    # 2-Story Dark-Steel Glass Creative Studio (lx in [6.46, 24.5], ly in [9.6, 21.4])
    # Wired with 2 clean `storefront.display` bays on 1F (`clear_depth = 2.15 m`, zero mullion/furniture occlusion!)
    root.box((19.2, 15.5, 4.15), (10.6, 11.8, 8.30), p["brick_main"])
    root.box((10.10, 15.5, 0.10), (7.20, 11.7, 0.20), p["gal_concrete"])
    root.box((10.10, 13.5, 3.94), (7.20, 7.6, 0.24), p["gal_concrete"])
    root.box((10.10, 15.5, 7.96), (7.20, 11.7, 0.26), p["interior_wall"])
    root.box((13.68, 15.5, 4.08), (0.24, 11.6, 7.84), p["gal_white"])
    root.box((10.10, 21.30, 4.08), (7.20, 0.22, 7.84), p["brick_dark"])
    root.box((10.62, 9.68, 4.08), (6.16, 0.22, 7.84), p["gal_warm_wall"])

    # Studio interior oak design table & paintings kept at lx >= 9.65 (behind `clear_depth = 2.15 m`!)
    root.box((10.15, 13.80, 0.92), (1.35, 3.40, 0.07), p["oak_wood"])
    for ay_art, amat in ((11.8, "canvas_red"), (15.2, "canvas_blue"), (18.6, "canvas_gold")):
        root.box((13.50, ay_art, 2.05), (0.06, 2.10, 1.50), p[amat])
        root.box((13.50, ay_art, 5.85), (0.06, 2.20, 1.55), p["canvas_teal"])
    for iz_c in (3.55, 7.52):
        root.box((9.60, 14.5, iz_c), (0.22, 6.20, 0.05), p["pendant_glow"])

    # Open-riser internal staircase at north bay (ly in [17.6, 20.8], outside 1F display bays!)
    for st in range(11):
        frac = (st + 0.5) / 11.0
        root.box((8.65, 17.65 + frac * 3.05, 0.24 + frac * 3.68), (1.20, 0.28, 0.055), p["oak_wood"])
    root.beam((8.02, 17.55, 0.20), (8.02, 20.75, 3.94), 0.07, 0.15, p["steel_black"])

    # 6-Bay Studio Curtain Wall at lx = 6.46 (mullions at 9.72, 11.64, 13.56, 15.48, 17.40, 19.32, 21.24)
    y_cw0, cw_span = 9.72, 1.92
    for m_i in range(6):
        ya = y_cw0 + m_i * cw_span + 0.045
        yb = y_cw0 + (m_i + 1) * cw_span - 0.045
        # Single clean 1F glass pane Z = 0.20..3.76 (no opaque horizontal bar in Z = 0.75..2.35!)
        _quad_x(root, 6.46, ya, yb, 0.20, 3.76, p["igu_glass"][m_i % 6], face_east=False)
        _quad_x(root, 6.46, ya, yb, 4.06, 5.85, p["igu_glass"][(m_i + 2) % 6], face_east=False)
        _quad_x(root, 6.46, ya, yb, 5.91, 7.72, p["igu_glass"][(m_i + 4) % 6], face_east=False)
        if m_i in (0, 2, 4):
            _quad_x(root, 6.66, ya + 0.04, yb - 0.04, 6.75, 7.70, p["linen_blind"], face_east=False)

    root.box((6.38, 15.48, 3.92), (0.26, 11.76, 0.30), p["steel_black"])
    root.box((6.22, 15.48, 8.02), (0.60, 11.98, 0.36), p["steel_black"])
    root.box((6.40, 15.48, 0.14), (0.22, 11.76, 0.16), p["plinth"])
    for m_i in range(7):
        root.box((6.37, y_cw0 + cw_span * m_i, 4.05), (0.22, 0.085, 7.76), p["steel_black"])
    root.box((6.41, 15.48, 5.88), (0.13, 11.50, 0.055), p["steel_dark"])
    # Glazed South Return Cheek (lx in [6.49, 7.42], ly = 9.68)
    _quad_y(root, 6.49, 7.42, 9.68, 0.20, 3.76, p["igu_glass"][1], face_south=True)
    _quad_y(root, 6.49, 7.42, 9.68, 4.06, 7.72, p["igu_glass"][4], face_south=True)

    # 2 `storefront.display` bays inside 1F Creative Studio (facing -X West -> interior +X => yaw = -pi/2!)
    for d_i, bay_y in enumerate((12.60, 16.44), start=2):
        storefront_display(
            root.child((6.66, bay_y, 0.20), -pi * 0.5),
            1.85,
            d_i,
            p["steel_black"],
            p["pendant_glow"],
            p["oak_wood"],
            (p["canvas_gold"], p["canvas_red"], p["canvas_teal"], p["board_white"]),
            clear_depth=2.15,
        )

    # 3. Mid-Alley 2F Brick Gallery-Cafe Wing (ly in [22.2, 68.5]) & Upper-Alley Sawtooth Industrial Halls
    root.box((16.6, 45.35, 3.98), (19.8, 46.3, 7.96), p["brick_main"])
    root.box((16.6, 45.35, 0.15), (19.9, 46.4, 0.30), p["plinth"])
    root.box((16.5, 45.35, 7.88), (20.1, 46.5, 0.24), p["conc_weathered"])
    root.box((6.28, 30.35, 3.48), (0.84, 14.3, 0.24), p["conc_weathered"])
    for py_col in (23.6, 28.1, 32.6, 37.1):
        root.box((6.10, py_col, 1.76), (0.36, 0.36, 3.20), p["brick_dark"])
    for b in range(10):
        by = 24.4 + b * 4.45
        _quad_x(root, 6.56, by - 1.05, by + 1.05, 4.58, 6.50, p["igu_glass"][b % 6], face_east=False)
        _quad_x(root, 6.56, by - 0.98, by + 0.98, 0.38, 3.14, p["igu_glass"][(b + 3) % 6], face_east=False)
        root.box((6.54, by, 6.62), (0.22, 2.40, 0.12), p["conc_band"])
        root.box((6.52, by, 5.54), (0.08, 2.10, 0.05), p["steel_black"])

    for y0, y1, x0, x1, h, wk, tk, sd in (
        (70.5, 116.0, 6.55, 29.0, 9.30, "brick_grey", "conc_band", 501),
        (118.5, 168.0, 6.50, 30.5, 10.75, "brick_main", "conc_weathered", 502),
        (170.5, 213.2, 6.60, 32.0, 12.10, "conc_cream", "brick_dark", 503),
        (98.5, 149.0, -25.5, -4.25, 10.45, "brick_main", "conc_band", 511),
        (151.5, 213.2, -26.5, -4.35, 13.80, "brick_grey", "conc_weathered", 512),
    ):
        _industrial_block(root, p, x0, x1, y0, y1, h, wk, tk, seed=sd, sawtooth=True)

    # 4. Sector A Surrounding 798 Industrial Blocks & 1950s Banded Brick Smokestack
    _industrial_block(root, p, -34.0, 38.0, 215.2, 224.8, 17.8, "conc_cream", "conc_weathered", seed=401)
    for idx, (x0, x1, y0, y1, h, wk, tk, st) in enumerate((
        (-102.0, -68.0, 16.5, 62.0, 11.8, "brick_main", "conc_band", True),
        (-140.0, -106.0, 15.0, 68.0, 13.4, "brick_grey", "conc_weathered", True),
        (-98.0, -54.0, 72.0, 128.0, 10.6, "brick_salmon", "conc_band", True),
        (-92.0, -34.0, 138.0, 198.0, 12.6, "brick_grey", "conc_weathered", True),
        (32.0, 62.0, 4.6, 46.0, 11.2, "brick_main", "conc_weathered", True),
        (65.0, 89.8, 4.6, 56.0, 14.2, "brick_grey", "conc_band", False),
        (33.0, 66.0, 52.0, 106.0, 10.4, "brick_terracotta", "conc_band", True),
        (-73.0, -26.0, -56.0, -16.5, 9.6, "brick_main", "conc_band", True),
        (-21.0, 26.0, -60.0, -16.5, 11.2, "brick_terracotta", "conc_weathered", True),
        (31.0, 86.0, -62.0, -16.8, 12.4, "brick_grey", "conc_band", False),
    )):
        _industrial_block(root, p, x0, x1, y0, y1, h, wk, tk, seed=410 + idx, sawtooth=st)

    cx_s, cy_s = -78.0, 104.0
    root.cylinder((cx_s, cy_s, 0.0), (cx_s, cy_s, 4.6), 2.35, p["brick_dark"], 24, r2=2.14)
    root.cylinder((cx_s, cy_s, 4.6), (cx_s, cy_s, 26.4), 2.12, p["brick_main"], 24, r2=1.18)
    for ring_z in (9.0, 14.0, 19.0, 24.0):
        rr = 2.12 - (2.12 - 1.18) * ((ring_z - 4.6) / 21.8) + 0.05
        root.cylinder((cx_s, cy_s, ring_z - 0.08), (cx_s, cy_s, ring_z + 0.08), rr, p["steel_rust"], 24)


def _ucca_letter_reliefs(uc, p, v_face: float) -> None:
    """Monumental 3.6 m tall bright-red 3D architectural `U C C A` wall reliefs (ART_04 left!)."""
    mat = p["ucca_red"]
    # Letter 'U' at u = 18.8
    uc.box((17.95, v_face, 2.35), (0.52, 0.34, 3.10), mat)
    uc.box((19.65, v_face, 2.35), (0.52, 0.34, 3.10), mat)
    uc.box((18.80, v_face, 0.72), (2.22, 0.34, 0.56), mat)
    # Two 'C' reliefs at u = 22.4 and u = 25.8
    for cu in (22.4, 25.8):
        uc.box((cu - 0.82, v_face, 2.12), (0.54, 0.34, 3.36), mat)
        uc.box((cu, v_face, 3.54), (2.18, 0.34, 0.52), mat)
        uc.box((cu, v_face, 0.70), (2.18, 0.34, 0.52), mat)
    # Letter 'A' at u = 29.4
    uc.beam((28.35, v_face, 0.46), (29.40, v_face, 3.78), 0.50, 0.34, mat)
    uc.beam((30.45, v_face, 0.46), (29.40, v_face, 3.78), 0.50, 0.34, mat)
    uc.box((29.40, v_face, 1.72), (1.35, 0.34, 0.46), mat)


def _build_sector_b_ucca_landmarks(root, p):
    """Sector B (`uc`): UCCA 4F red-brick building, 1F pitched-roof gallery row & permanent sculpture."""
    uc = root.child(SECTOR_B_ORIGIN, SECTOR_B_YAW)
    rng = Random(79841)

    # 1. Left (+V, South): UCCA 4-Story Red-Brick Factory Building (u in [-14, +62], v in [+9.4, +29.0])
    #    Note: v <= +29.0 stays at local ly >= -229.5 (> -257.0 South tile bound with 27 m margin!)
    uc.box((24.0, 20.6, 7.90), (76.0, 16.8, 15.50), p["brick_main"])
    _brick_wall_y(uc, p, -14.0, 62.0, 9.40, 12.20, 4.35, 15.65, rng, face_south=True, density=0.14)
    uc.box((24.0, 19.2, 15.80), (76.6, 19.9, 0.32), p["conc_weathered"])

    # Upper 3 floors (2F-4F) white-framed multi-pane industrial windows (ART_04 upper-left!)
    for b_i in range(13):
        bu = -10.5 + b_i * 5.6
        for fl_z in (5.05, 8.65, 12.25):
            uc.box((bu, 9.36, fl_z + 1.05), (3.85, 0.14, 2.15), p["frame_white"])
            _quad_y(uc, bu - 1.80, bu + 1.80, 9.32, fl_z + 0.08, fl_z + 2.02,
                    p["facade_glass"][(b_i + int(fl_z)) % 6], face_south=True)
            for vm_u in (-0.60, 0.60):
                uc.box((bu + vm_u, 9.29, fl_z + 1.05), (0.07, 0.08, 1.98), p["frame_white"])
            uc.box((bu, 9.29, fl_z + 1.05), (3.62, 0.08, 0.07), p["frame_white"])
        if b_i in (4, 6, 9):
            uc.box((bu + 1.2, 9.12, 4.65), (0.82, 0.36, 0.56), p["ac_body"])

    # Ground-floor projecting white-framed clear-glass UCCA Store Box (u in [1.6, 16.0], v = 8.62..12.10)
    # Two `storefront.display` bays (`yaw = 0.0` inside `uc` -> +Y_bay points into +V interior!)
    uc.box((8.80, 10.40, 0.14), (14.6, 3.60, 0.10), p["gal_concrete"])
    uc.box((8.80, 10.40, 4.18), (14.8, 3.70, 0.24), p["frame_white"])
    uc.box((8.80, 12.05, 2.16), (14.6, 0.22, 3.96), p["interior_dark"])
    for mu_p in (1.60, 8.80, 16.00):
        uc.box((mu_p, 8.74, 2.16), (0.34, 0.42, 4.02), p["frame_white"])
    _quad_y(uc, 1.80, 8.60, 8.62, 0.20, 4.02, p["igu_glass"][0], face_south=True)
    _quad_y(uc, 9.00, 15.80, 8.62, 0.20, 4.02, p["igu_glass"][2], face_south=True)
    for d_k, du_bay in enumerate((5.20, 12.40), start=4):
        storefront_display(
            uc.child((du_bay, 8.84, 0.20), 0.0),
            4.20,
            d_k,
            p["steel_dark"],
            p["gallery_wash"],
            p["board_white"],
            (p["ucca_red"], p["canvas_gold"], p["canvas_blue"], p["board_white"]),
            clear_depth=2.10,
        )

    # Dark recessed UCCA lobby wall + monumental bright-red `U C C A` 3D wall reliefs (u in [16.5, 32.0])
    uc.box((24.2, 10.80, 2.20), (15.6, 2.40, 4.15), p["interior_dark"])
    _ucca_letter_reliefs(uc, p, 9.25)
    # Remaining 1F brick bays west of UCCA main portal (u in [32.0, 62.0]) + rooftop telecom lattice mast
    _brick_wall_y(uc, p, 32.0, 62.0, 9.40, 12.20, 0.15, 4.35, rng, face_south=True, density=0.14)
    uc.cylinder((34.0, 16.0, 15.9), (34.0, 16.0, 22.8), 0.12, p["galv"], 8, r2=0.05)

    # Continuing red-brick gallery buildings further west on South side (u in [66.0, 158.0])
    _industrial_block(uc, p, 66.0, 112.0, 9.6, 26.0, 10.4, "brick_main", "conc_band", seed=601)
    _industrial_block(uc, p, 116.0, 160.0, 9.8, 26.0, 9.2, "brick_grey", "conc_weathered", seed=602)

    # 2. Right (-V, North): Permanent Brushed-Stainless Sculpture on Stone Planter Plinth + 1F Pitched-Roof Studios
    # Permanent stainless sculpture on corner of raised stone planter (u = 11.1, v = -4.2, Z = 0.72..2.28, ART_04!)
    uc.box((11.1, -4.20, 0.86), (0.68, 0.68, 0.28), p["steel_black"])
    uc.cylinder((11.1, -4.20, 1.00), (11.1, -4.20, 1.62), 0.22, p["alu_brushed"], 14, r2=0.15)
    uc.cylinder((11.1, -4.20, 1.60), (11.1, -4.20, 2.22), 0.15, p["alu_brushed"], 14, r2=0.21)

    # 1-Story Pitched-Tile-Roof Red-Brick Gallery/Cafe Row (u in [-6.0, +138.0], v in [-22.4, -11.8])
    # Split cleanly around the open u in [22.4, 27.6] storefront room so >= 2.8 m clear depth is hollow!
    uc.box((8.2, -17.1, 2.30), (28.4, 10.6, 4.30), p["brick_terracotta"])
    uc.box((82.8, -17.1, 2.30), (110.4, 10.6, 4.30), p["brick_terracotta"])
    uc.box((25.0, -18.7, 2.30), (5.2, 7.4, 4.30), p["brick_terracotta"])
    uc.box((25.0, -12.1, 4.06), (5.2, 0.6, 0.58), p["brick_terracotta"])
    uc.quad((-6.5, -11.5, 4.35), (138.5, -11.5, 4.35), (138.5, -17.2, 5.85), (-6.5, -17.2, 5.85), p["roof_tile"])
    uc.quad((138.5, -22.8, 4.35), (-6.5, -22.8, 4.35), (-6.5, -17.2, 5.85), (138.5, -17.2, 5.85), p["roof_tile"])
    # Clean `storefront.display` gallery window bay at u = 25.0, v = -11.80 (`yaw = pi` -> +Y_bay into -V interior!)
    uc.box((25.0, -13.4, 0.14), (5.0, 3.2, 0.08), p["gal_concrete"])
    uc.box((25.0, -13.4, 3.82), (5.0, 3.2, 0.10), p["gal_white"])
    uc.box((25.0, -14.9, 2.10), (5.0, 0.20, 3.80), p["interior_dark"])
    _quad_y(uc, 22.6, 27.4, -11.80, 0.20, 3.75, p["igu_glass"][1], face_south=False)
    storefront_display(
        uc.child((25.0, -12.02, 0.20), pi),
        3.60,
        6,
        p["steel_black"],
        p["pendant_glow"],
        p["oak_wood"],
        (p["canvas_red"], p["canvas_gold"], p["board_white"]),
        clear_depth=1.95,
    )
    for g_k in range(14):
        gu = -1.0 + g_k * 9.6
        if abs(gu - 25.0) > 4.5:
            _quad_y(uc, gu - 1.8, gu + 1.8, -11.76, 0.35, 3.45, p["facade_glass"][g_k % 6], face_south=False)
            uc.box((gu, -11.72, 3.55), (3.85, 0.20, 0.16), p["steel_dark"])

    # 3. Far Western Horizon Residential Tower down 798 Rd axis (u = +184.0, v = -4.8, ART_04 center horizon!)
    _industrial_block(uc, p, 174.0, 194.0, -15.0, 5.0, 48.0, "res_beige", "conc_band", seed=609)


def _build_sector_c_jiuxianqiao_landmarks(root, p):
    """Sector C (`jx`): Jiuxianqiao North Rd 798 North Gate rockery crown, 车行口, 围墙 & horizon blocks."""
    jx = root.child(SECTOR_C_ORIGIN, SECTOR_C_YAW)

    # 1. Left (+V, South = 798 Art Zone North Edge): Grey Industrial Building + Sculptural Dark Rockery Crown!
    # East wing (u in [-6.0, +14.6], v in [+19.2, +32.0]) — ART_01_axis prominent upper-left dark rock crown!
    jx.box((4.3, 25.6, 3.45), (20.6, 12.8, 6.60), p["conc_weathered"])
    for ku in (-2.5, 1.5, 5.5, 9.5, 12.8):
        for kz in (1.35, 4.35):
            _quad_y(jx, ku - 0.85, ku + 0.85, 19.14, kz, kz + 1.55, p["facade_glass"][int(abs(ku)) % 6], face_south=True)
            jx.box((ku, 19.10, kz - 0.06), (1.82, 0.16, 0.10), p["conc_band"])
    # Multi-lobed sculptural dark charcoal-brown rockery relief crowning Z = 6.4..12.6 m (ART_01_axis left!)
    rock_lobes = (
        (-3.2, 21.0, 9.4, 5.8, 4.4, 6.2),
        (1.8, 20.6, 9.8, 6.4, 4.6, 7.0),
        (6.8, 20.8, 9.1, 5.8, 4.4, 5.6),
        (11.4, 21.0, 8.2, 4.8, 4.0, 4.2),
    )
    for idx, (ru, rv, rz, rw, rd, rh) in enumerate(rock_lobes):
        rm = p["rock_dark"] if idx % 2 == 0 else p["rock_mid"]
        jx.box((ru, rv, rz), (rw, rd, rh), rm, local_yaw=0.14 * (idx - 1.5))
        jx.cylinder((ru - 0.4, rv - 1.6, rz - 0.35 * rh), (ru + 0.3, rv - 1.2, rz + 0.48 * rh),
                    0.42 * rw, rm, 9, r2=0.24 * rw)

    # 798 North Vehicular Entrance (`车行口`, u in [+14.8, +27.6], v = +19.2): piers, guard booth & boom barrier
    for gu_p in (15.0, 27.4):
        jx.box((gu_p, 19.2, 1.85), (1.10, 1.10, 3.40), p["brick_grey_dk"])
        jx.box((gu_p, 19.2, 3.62), (1.26, 1.26, 0.16), p["conc_band"])
    # Glazed security booth & red-white barrier arm at vehicular gate
    jx.box((17.0, 20.6, 1.48), (2.20, 2.40, 2.66), p["steel_dark"])
    _quad_y(jx, 16.0, 18.0, 19.38, 0.95, 2.45, p["igu_glass"][1], face_south=True)
    jx.box((18.4, 19.4, 0.62), (0.32, 0.32, 0.96), p["ucca_red"])
    jx.beam((18.5, 19.4, 1.02), (25.6, 19.4, 1.08), 0.08, 0.09, p["sign_white"])

    # West wing building (u in [+28.0, +48.5], v in [+19.4, +32.0]) + 798 North Brick-Pier Iron Perimeter Wall!
    _industrial_block(jx, p, 28.0, 48.5, 19.4, 32.0, 8.6, "brick_grey", "conc_band", seed=701)

    # 798 North Outer Brick-and-Iron Perimeter Wall (`围墙`, u in [49.0, 245.0], v = +19.0) + factories behind
    jx.box((147.0, 19.0, 0.48), (196.0, 0.36, 0.66), p["brick_grey"])
    for p_idx in range(45):
        pu = 49.0 + p_idx * 4.4
        jx.box((pu, 19.0, 1.38), (0.56, 0.56, 2.46), p["brick_main" if p_idx % 2 == 0 else "brick_grey_dk"])
        jx.box((pu, 19.0, 2.66), (0.66, 0.66, 0.10), p["conc_band"])
        if p_idx < 44:
            jx.box((pu + 2.2, 19.0, 2.32), (3.84, 0.05, 0.06), p["steel_black"])
            for fk in range(1, 10):
                jx.box((pu + 0.44 * fk, 19.0, 1.58), (0.03, 0.03, 1.52), p["steel_black"])

    for idx, (u0, u1, h, wk) in enumerate((
        (54.0, 106.0, 10.2, "brick_main"),
        (112.0, 168.0, 11.4, "brick_grey"),
        (174.0, 232.0, 10.8, "brick_terracotta"),
    )):
        _industrial_block(jx, p, u0, u1, 24.5, 42.0, h, wk, "conc_band", seed=710 + idx, sawtooth=True)

    # 2. Right (-V, North): North Perimeter Fence Wall (`北侧围墙`, v = -14.0), utility cabinets & apartment towers
    jx.box((112.0, -14.0, 0.48), (264.0, 0.34, 0.66), p["conc_band_alt"])
    for n_idx in range(58):
        nu = -18.0 + n_idx * 4.55
        jx.box((nu, -14.0, 1.35), (0.52, 0.52, 2.40), p["conc_band"])
        jx.box((nu, -14.0, 2.60), (0.62, 0.62, 0.10), p["conc_weathered"])
        if n_idx < 57:
            jx.box((nu + 2.27, -14.0, 2.28), (4.02, 0.05, 0.06), p["steel_dark"])
            for fk in range(1, 9):
                jx.box((nu + 0.50 * fk, -14.0, 1.55), (0.03, 0.03, 1.48), p["steel_dark"])
    # Red-and-white municipal street banner on north fence wall + white utility switch box (ART_01_axis right!)
    jx.box((52.0, -13.78, 1.68), (5.60, 0.06, 0.86), p["ucca_red"])
    jx.box((52.0, -13.74, 1.68), (4.80, 0.03, 0.32), p["sign_white"])
    jx.box((31.5, -7.25, 0.82), (1.15, 0.58, 1.34), p["frame_white"])

    # North-side setback high-rise residential blocks & far western horizon apartment slabs (ART_01_axis center!)
    for idx, (u0, u1, v0, v1, h, wk) in enumerate((
        (68.0, 112.0, -44.0, -24.0, 42.0, "res_beige"),
        (124.0, 172.0, -46.0, -25.0, 46.0, "res_pale"),
        (186.0, 236.0, -44.0, -24.0, 38.0, "res_beige"),
        (266.0, 298.0, -34.0, -12.0, 36.0, "res_pale"),
        (272.0, 302.0, 16.0, 38.0, 34.0, "res_beige"),
    )):
        _industrial_block(jx, p, u0, u1, v0, v1, h, wk, "conc_band", seed=730 + idx)


def build_landmark(ir, root):
    p = _palette(ir)
    _build_enjoy_art_museum(root, p)
    _build_west_monolith_and_annex(root, p)
    _build_east_pipe_gantries_and_alley(root, p)
    _build_sector_b_ucca_landmarks(root, p)
    _build_sector_c_jiuxianqiao_landmarks(root, p)
