"""798 Art Zone (C01 art798) — Wave-2 GTA / R72 / zgc 1920x1080@64 Landmark Architecture.

Implements:
1. True 1950s Beijing factory running/Flemish-bond 3D clay brick masonry (0.235 x 0.054 m
   stretchers & 0.112 x 0.054 m headers on 0.065 m brick courses in 8 weathered clay/kiln/
   efflorescence tones — zero wide horizontal plank artifacts), segmented precast concrete
   tie-bands with expansion joints & rain-drip soot stains, forged iron wall tie-rod plates
   (墙锚铁件), galvanized conduits, and CCTV camera hardware.
2. Tight authentic-scale 3D honeycomb perforated red-brick screens (镂空砖墙) backed by
   deep recessed shadow cavities and inner steel mullions.
3. 6-tone shimmering IGU transmissive glass & 6-tone reflective facade_glass palettes so
   every multi-pane window and studio curtain wall shimmers per-pane.
4. Deep 3.0–6.5 m occupied 3D lit interiors (emit=1.4..2.0 track spotlights & pendant rafts):
   - Enjoy Art Museum bright museum-white vestibule with brushed aluminum double glass doors,
     swung-open black iron security grille, reception desk, gallery bench, sculpture on plinth,
     framed contemporary paintings, and black ceiling track rails with aimed spotlight cans.
   - Foreground-right 2-story floor-to-ceiling black-steel glass creative studio (anchor in
     both Main & Offset) with exposed steel I-beams, open-riser steel/oak internal staircase
     & handrail, oak studio worktable + 6 chairs + dual monitors/art books, easel & large
     framed artworks, sculpture pedestals, indoor ficus planter, linear LED pendant rafts,
     and partial cream-linen roller-blind drops.
   - East alley Portal 1 & Portal 2 illuminated exhibition vitrines, 16 multi-pane steel-sash
     factory long windows (侧墙长窗) revealing 3D interior arched Bauhaus roof trusses & warm
     gallery light wash, 6 detailed AC condensers with 8-blade rotors & wire safety cages,
     gooseneck banner floodlights, and mid-alley 1F/2F occupied gallery-cafe rooms.
5. Full 4-sided 3D industrial context buildings (40–225 m) with steel-sash muntins, 6-tone
   glass, concrete lintels/sills, random blind drops, Bauhaus North-light sawtooth skylights,
   rooftop louvered HVAC units, and a 32-segment banded 1950s brick smokestack with caged ladder.

All geometry stays strictly inside lx in [-144.0, +90.5], ly in [-64.0, +225.2].
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.78, metal=0.0, emit=0.0):
        return ir.mat(
            f"ART798_GTA_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # 8-tone 1950s Beijing factory weathered clay brick palette
        "brick_main": make("brick_main", "#9e503d", rough=0.83),
        "brick_salmon": make("brick_salmon", "#b8674f", rough=0.80),
        "brick_terracotta": make("brick_terracotta", "#ab5943", rough=0.82),
        "brick_ochre": make("brick_ochre", "#b57255", rough=0.81),
        "brick_dark": make("brick_dark", "#76392b", rough=0.86),
        "brick_kiln": make("brick_kiln", "#592b20", rough=0.88),
        "brick_efflor": make("brick_efflor", "#b69a8a", rough=0.85),
        "brick_buff": make("brick_buff", "#a97b62", rough=0.83),
        "brick_grey": make("brick_grey", "#7c7872", rough=0.84),
        "brick_grey_dk": make("brick_grey_dk", "#63605b", rough=0.87),
        "brick_grey_lt": make("brick_grey_lt", "#959189", rough=0.81),
        "mortar": make("mortar", "#b9b1a3", rough=0.84),
        "mortar_shadow": make("mortar_shadow", "#63382c", rough=0.89),
        "drip_stain": make("drip_stain", "#4d2f27", rough=0.88),
        # Precast & cast-in-place concrete bands, copings, plinths
        "conc_band": make("conc_band", "#d2ccc0", rough=0.74),
        "conc_band_alt": make("conc_band_alt", "#c7c0b3", rough=0.76),
        "conc_weathered": make("conc_weathered", "#a7a094", rough=0.80),
        "conc_joint": make("conc_joint", "#57534d", rough=0.86),
        "conc_cream": make("conc_cream", "#cbc3b4", rough=0.77),
        "plinth": make("plinth", "#5c5a56", "stone", rough=0.82),
        "roof_felt": make("roof_felt", "#434240", rough=0.86),
        "roof_rib": make("roof_rib", "#5f5d5a", "metal", rough=0.48, metal=0.42),
        # Architectural steelwork, anodized aluminum doors, pipes & AC units
        "steel_dark": make("steel_dark", "#292d32", "metal", rough=0.42, metal=0.58),
        "steel_black": make("steel_black", "#1c1f23", "metal", rough=0.38, metal=0.54),
        "steel_rust": make("steel_rust", "#573f35", "metal", rough=0.58, metal=0.42),
        "iron_forged": make("iron_forged", "#242221", "metal", rough=0.50, metal=0.62),
        "alu_brushed": make("alu_brushed", "#969da3", "metal", rough=0.30, metal=0.72),
        "galv": make("galv_pipe", "#a0a6aa", "metal", rough=0.35, metal=0.70),
        "copper_wrap": make("copper_wrap", "#c9beab", rough=0.72),
        "frame_white": make("frame_white", "#eeede8", "paint", rough=0.27, metal=0.05),
        "ac_body": make("ac_body", "#e2e0d8", "paint", rough=0.34, metal=0.08),
        "ac_blade": make("ac_blade", "#35393e", "metal", rough=0.40, metal=0.35),
        # 3D Signage & Exhibition graphics (matte canvas on large outdoor posters)
        "sign_white": make("sign_white", "#f4f2ec", "paint", rough=0.28, metal=0.05),
        "sign_charcoal": make("sign_charcoal", "#202328", "metal", rough=0.32, metal=0.48),
        "sign_rim": make("sign_rim", "#eae4d7", "plain", rough=0.54),
        "sign_shadow": make("sign_shadow", "#1b1e22", "metal", rough=0.38, metal=0.36),
        "board_white": make("board_white", "#eeeae2", "plain", rough=0.68),
        "board_red": make("board_red", "#a31d21", "plain", rough=0.70),
        "board_ochre": make("board_ochre", "#cf751e", "plain", rough=0.70),
        "text_crimson": make("text_crimson", "#591114", "plain", rough=0.64),
        "banner_magenta": make("banner_magenta", "#8f2664", "plain", rough=0.56),
        "banner_pink": make("banner_pink", "#dc6c9c", "plain", rough=0.52),
        "banner_coral": make("banner_coral", "#f1a5c2", "plain", rough=0.48),
        "banner_violet": make("banner_violet", "#5e1c4d", "plain", rough=0.58),
        "banner_lime": make("banner_lime", "#b8c644", "plain", rough=0.52),
        "poster_pink_lit": make("poster_pink_lit", "#ea79a8", "plain", rough=0.42, emit=0.72),
        "poster_coral_lit": make("poster_coral_lit", "#f8b5cf", "plain", rough=0.38, emit=0.80),
        # Deep Occupied Gallery & Creative Studio Interior Materials (warm bounce-lit for IGU read-through)
        "gal_white": make("gal_white", "#efede7", "plain", rough=0.64, emit=0.24),
        "gal_warm_wall": make("gal_warm_wall", "#e6dfd2", "plain", rough=0.66, emit=0.22),
        "gal_concrete": make("gal_concrete", "#74716b", "plain", rough=0.52, emit=0.06),
        "interior_dark": make("interior_dark", "#171a1f", rough=0.84),
        "interior_wall": make("interior_wall", "#3c3a36", rough=0.78),
        "oak_wood": make("oak_wood", "#ab7d50", "plain", rough=0.52, emit=0.08),
        "walnut_wood": make("walnut_wood", "#63442d", "plain", rough=0.56, emit=0.05),
        "linen_blind": make("linen_blind", "#d6cfc0", "plain", rough=0.74, emit=0.10),
        "canvas_blue": make("canvas_blue", "#2d5885", "plain", rough=0.58, emit=0.24),
        "canvas_gold": make("canvas_gold", "#e0a63a", "plain", rough=0.54, emit=0.28),
        "canvas_red": make("canvas_red", "#c4382f", "plain", rough=0.56, emit=0.26),
        "canvas_teal": make("canvas_teal", "#327d74", "plain", rough=0.56, emit=0.24),
        "plant_pot": make("plant_pot", "#4a4642", "plain", rough=0.72),
        "plant_leaf": make("plant_leaf", "#2f572c", "leaf", rough=0.52),
        # Emissive gallery track spotlights, linear pendants & warm wall washes
        "spot_lens": make("spot_lens", "#fff2d4", "plain", rough=0.22, emit=2.25),
        "pendant_glow": make("pendant_glow", "#fdebc6", "plain", rough=0.28, emit=2.05),
        "gallery_wash": make("gallery_wash", "#faecd0", "plain", rough=0.36, emit=1.68),
        "truss_wash": make("truss_wash", "#f0dec0", "plain", rough=0.44, emit=0.78),
    }

    # 6-tone shimmering IGU transmissive glass (for foreground/midground with real 3D interiors)
    p["igu_glass"] = [
        make(f"igu_glass_{i}", col, "glass", rough=rgh, metal=0.06)
        for i, (col, rgh) in enumerate((
            ("#8ea8b2", 0.070),
            ("#7e98a4", 0.088),
            ("#96aeb4", 0.078),
            ("#758f9b", 0.105),
            ("#86a2a8", 0.095),
            ("#6d8692", 0.118),
        ))
    ]
    # 6-tone shimmering reflective facade_glass (for 40–225 m 4-sided context halls)
    p["facade_glass"] = [
        make(f"fglass_{i}", col, "facade_glass", rough=0.11 + 0.018 * i, metal=0.35)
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
        p["brick_efflor"],
        p["brick_buff"],
        p["brick_main"],
    )
    p["grey_brick_tones"] = (
        p["brick_grey"],
        p["brick_grey_dk"],
        p["brick_grey_lt"],
        p["conc_weathered"],
    )
    return p


def _quad_x(scope, x, y0, y1, z0, z1, mat, face_east=True):
    """Vertical quad in YZ plane at X=x."""
    if face_east:
        scope.quad((x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1), mat)
    else:
        scope.quad((x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1), mat)


def _quad_y(scope, x0, x1, y, z0, z1, mat, face_south=True):
    """Vertical quad in XZ plane at Y=y."""
    if face_south:
        scope.quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), mat)
    else:
        scope.quad((x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1), mat)


def _brick_masonry_y(scope, p, x0, x1, y0, y1, z0, z1, rng, *,
                     face_south=True, density=0.44, grey=False, base_box=True):
    """True 1950s Beijing factory running/Flemish-bond 3D brick masonry on XZ wall.

    Zero wide horizontal planks! Every proud relief unit is a genuine 0.235 x 0.054 m
    stretcher or 0.112 x 0.054 m header laid on staggered 0.065 m courses.
    """
    w = x1 - x0
    d = y1 - y0
    h = z1 - z0
    if w <= 0.02 or d <= 0.02 or h <= 0.02:
        return
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if base_box:
        scope.box((cx, cy, 0.5 * (z0 + z1)), (w, d, h),
                  p["brick_grey"] if grey else p["brick_main"])

    y_face = y0 if face_south else y1
    sgn = -1.0 if face_south else 1.0
    tones = p["grey_brick_tones"] if grey else p["brick_tones"]

    course_h = 0.065
    brick_h = 0.053
    pitch_x = 0.252
    n_rows = max(1, int(h / course_h))
    for r in range(n_rows):
        zc = z0 + (r + 0.5) * course_h
        if zc + 0.03 > z1:
            break
        # Fine mortar bed shadow groove every 2 brick courses (130 mm)
        if r % 2 == 1:
            m_mat = p["mortar"] if (r % 6 == 1) else p["mortar_shadow"]
            scope.box((cx, y_face + sgn * 0.003, zc - 0.5 * course_h),
                      (w - 0.02, 0.006, 0.011), m_mat)

        stagger = 0.5 * pitch_x if (r % 2 == 1) else 0.0
        bx = x0 + 0.13 + stagger
        col_i = 0
        while bx < x1 - 0.06:
            if rng.random() < density:
                is_header = ((r + col_i) % 5 == 0)
                bw = 0.112 if is_header else 0.234
                left = max(x0 + 0.01, bx - 0.5 * bw)
                right = min(x1 - 0.01, bx + 0.5 * bw)
                if right - left >= 0.065:
                    rel = rng.uniform(0.004, 0.0085)
                    t_mat = tones[rng.randrange(len(tones))]
                    if not grey and t_mat == p["brick_efflor"] and rng.random() < 0.62:
                        t_mat = p["brick_salmon"]
                    scope.box((0.5 * (left + right), y_face + sgn * 0.5 * rel, zc),
                              (right - left, rel, brick_h), t_mat)
            bx += pitch_x
            col_i += 1


def _brick_masonry_x(scope, p, x0, x1, y0, y1, z0, z1, rng, *,
                     face_east=True, density=0.40, grey=False, base_box=True):
    """True 1950s running/Flemish-bond 3D brick masonry on YZ wall (0.235 x 0.054 m bricks)."""
    d = x1 - x0
    w = y1 - y0
    h = z1 - z0
    if w <= 0.02 or d <= 0.02 or h <= 0.02:
        return
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    if base_box:
        scope.box((cx, cy, 0.5 * (z0 + z1)), (d, w, h),
                  p["brick_grey"] if grey else p["brick_main"])

    x_face = x1 if face_east else x0
    sgn = 1.0 if face_east else -1.0
    tones = p["grey_brick_tones"] if grey else p["brick_tones"]

    course_h = 0.065
    brick_h = 0.053
    pitch_y = 0.252
    n_rows = max(1, int(h / course_h))
    for r in range(n_rows):
        zc = z0 + (r + 0.5) * course_h
        if zc + 0.03 > z1:
            break
        if r % 2 == 1:
            m_mat = p["mortar"] if (r % 6 == 1) else p["mortar_shadow"]
            scope.box((x_face + sgn * 0.003, cy, zc - 0.5 * course_h),
                      (0.006, w - 0.02, 0.011), m_mat)

        stagger = 0.5 * pitch_y if (r % 2 == 1) else 0.0
        by = y0 + 0.13 + stagger
        col_i = 0
        while by < y1 - 0.06:
            if rng.random() < density:
                is_header = ((r + col_i) % 5 == 0)
                bw = 0.112 if is_header else 0.234
                lo = max(y0 + 0.01, by - 0.5 * bw)
                hi = min(y1 - 0.01, by + 0.5 * bw)
                if hi - lo >= 0.065:
                    rel = rng.uniform(0.004, 0.0085)
                    t_mat = tones[rng.randrange(len(tones))]
                    if not grey and t_mat == p["brick_efflor"] and rng.random() < 0.62:
                        t_mat = p["brick_terracotta"]
                    scope.box((x_face + sgn * 0.5 * rel, 0.5 * (lo + hi), zc),
                              (rel, hi - lo, brick_h), t_mat)
            by += pitch_y
            col_i += 1


def _segmented_precast_band_y(scope, p, x0, x1, y_c, z_c, depth_y, height_z, seg_len=1.78, drip=True):
    """Precast concrete horizontal tie-band subdivided by 12 mm dark expansion joints + rain-drip stain."""
    total_w = x1 - x0
    n_seg = max(2, int(round(total_w / seg_len)))
    step = total_w / n_seg
    # Recessed dark expansion-joint core bar
    scope.box((0.5 * (x0 + x1), y_c, z_c), (total_w - 0.02, depth_y - 0.025, height_z - 0.02), p["conc_joint"])
    for i in range(n_seg):
        sa = x0 + i * step + 0.006
        sb = x0 + (i + 1) * step - 0.006
        mat = p["conc_band"] if (i % 3 != 1) else p["conc_band_alt"]
        scope.box((0.5 * (sa + sb), y_c, z_c), (sb - sa, depth_y, height_z), mat)
        if drip and (i % 2 == 0 or i % 3 == 0):
            # Subtle weathered rain-drip soot streak on brick right beneath precast joint
            jx = x0 + i * step
            if x0 + 0.25 < jx < x1 - 0.25:
                scope.box((jx, y_c - 0.5 * depth_y + 0.022, z_c - 0.5 * height_z - 0.14),
                          (0.085, 0.010, 0.26), p["drip_stain"])


def _iron_tie_plate_y(scope, p, x_c, y_face, z_c):
    """1950s forged iron structural wall anchor plate (墙锚铁件: diamond/X washer + bolt nut)."""
    scope.box((x_c, y_face - 0.012, z_c), (0.24, 0.018, 0.075), p["iron_forged"])
    scope.box((x_c, y_face - 0.012, z_c), (0.075, 0.018, 0.24), p["iron_forged"])
    scope.box((x_c, y_face - 0.028, z_c), (0.055, 0.026, 0.055), p["steel_rust"])


def _perforated_brick_screen_south(scope, p, x0, x1, y_front, z0, z1, seed=10):
    """Authentic tight-scale 3D Flemish-honeycomb perforated red-brick screen (镂空砖墙)."""
    rng = Random(seed)
    w = x1 - x0
    h = z1 - z0
    cx = 0.5 * (x0 + x1)
    cz = 0.5 * (z0 + z1)

    # Deep recessed dark shadow cavity behind the perforated screen (zero coplanarity)
    cav_y0 = y_front + 0.36
    cav_y1 = y_front + 1.55
    scope.box((cx, cav_y1, cz), (w + 0.18, 0.12, h + 0.12), p["interior_dark"])
    scope.box((x0 - 0.06, 0.5 * (cav_y0 + cav_y1), cz), (0.12, cav_y1 - cav_y0, h + 0.12), p["interior_dark"])
    scope.box((x1 + 0.06, 0.5 * (cav_y0 + cav_y1), cz), (0.12, cav_y1 - cav_y0, h + 0.12), p["interior_dark"])
    scope.box((cx, 0.5 * (cav_y0 + cav_y1), z0 - 0.05), (w + 0.18, cav_y1 - cav_y0, 0.10), p["interior_dark"])
    scope.box((cx, 0.5 * (cav_y0 + cav_y1), z1 + 0.05), (w + 0.18, cav_y1 - cav_y0, 0.10), p["interior_dark"])

    # Inner recessed steel window mullions & subtle warm gallery glow deep inside cavity
    n_inner = max(2, int(round(w / 1.10)))
    for k in range(1, n_inner):
        mx = x0 + w * k / n_inner
        scope.box((mx, y_front + 0.44, cz), (0.055, 0.08, h), p["steel_black"])

    # Authentic tight 1950s brick courses (82 mm course pitch, 215 mm brick x 72 mm void)
    course_h = 0.084
    brick_h = 0.064
    brick_w = 0.214
    brick_d = 0.215
    pitch_x = 0.292
    tones = (
        p["brick_main"], p["brick_salmon"], p["brick_terracotta"],
        p["brick_dark"], p["brick_ochre"], p["brick_kiln"],
    )

    n_courses = max(3, int(math.floor(h / course_h)))
    actual_step = h / n_courses
    for row in range(n_courses):
        zc = z0 + (row + 0.5) * actual_step
        if row > 0 and row % 2 == 0:
            scope.box((cx, y_front + 0.12, z0 + row * actual_step),
                      (w - 0.02, 0.13, 0.014), p["mortar"])
        offset = 0.5 * pitch_x if (row % 2 == 1) else 0.0
        bx = x0 + 0.12 + offset
        while bx - 0.5 * brick_w < x1 - 0.02:
            left = max(x0 + 0.008, bx - 0.5 * brick_w)
            right = min(x1 - 0.008, bx + 0.5 * brick_w)
            bw = right - left
            if bw >= 0.065:
                mat = tones[rng.randrange(len(tones))]
                jy = rng.uniform(-0.005, 0.005)
                scope.box((0.5 * (left + right), y_front + 0.5 * brick_d + jy, zc),
                          (bw, brick_d, min(brick_h, actual_step * 0.78)), mat)
            bx += pitch_x


def _ac_unit_east(scope, p, x_wall, y_c, z_c):
    """High-craft split-system AC condenser with 8-blade 3D rotor, wire safety cage & copper piping."""
    # Bolted rusted angle-iron wall brackets
    for dy in (-0.33, 0.33):
        scope.box((x_wall + 0.02, y_c + dy, z_c - 0.12), (0.036, 0.048, 0.46), p["steel_rust"])
        scope.box((x_wall + 0.21, y_c + dy, z_c - 0.31), (0.40, 0.048, 0.038), p["steel_rust"])
        scope.beam((x_wall + 0.03, y_c + dy, z_c - 0.30),
                   (x_wall + 0.32, y_c + dy, z_c - 0.10), 0.028, 0.028, p["steel_rust"])

    # Main powder-coated condenser cabinet + top rain lid + recessed fan cavity
    scope.box((x_wall + 0.22, y_c + 0.26, z_c), (0.36, 0.32, 0.56), p["ac_body"])
    scope.box((x_wall + 0.14, y_c - 0.12, z_c), (0.20, 0.46, 0.56), p["ac_body"])
    scope.box((x_wall + 0.225, y_c, z_c + 0.29), (0.38, 0.88, 0.028), p["frame_white"])
    scope.box((x_wall + 0.22, y_c, z_c - 0.28), (0.36, 0.86, 0.024), p["steel_dark"])

    # Recessed circular dark fan shroud + center motor hub + 8 angled 3D fan blades
    fy = y_c - 0.12
    scope.cylinder((x_wall + 0.23, fy, z_c), (x_wall + 0.385, fy, z_c), 0.21, p["interior_dark"], segments=20)
    scope.cylinder((x_wall + 0.30, fy, z_c), (x_wall + 0.375, fy, z_c), 0.055, p["alu_brushed"], segments=14)
    fan_hub = scope.child((x_wall + 0.34, fy, z_c))
    for bi in range(8):
        ang = bi * (2.0 * math.pi / 8.0)
        by_b = 0.115 * math.cos(ang)
        bz_b = 0.115 * math.sin(ang)
        fan_hub.beam((0.0, 0.02 * math.cos(ang), 0.02 * math.sin(ang)),
                     (0.018, 1.55 * by_b, 1.55 * bz_b), 0.048, 0.012, p["ac_blade"])

    # Fine 3D wire-mesh safety grille across fan opening (lx = x_wall + 0.402)
    gx = x_wall + 0.402
    for ring_r in (0.07, 0.13, 0.19):
        pts = [(gx, fy + ring_r * math.cos(2 * math.pi * k / 16), z_c + ring_r * math.sin(2 * math.pi * k / 16))
               for k in range(16)]
        for k in range(16):
            scope.beam(pts[k], pts[(k + 1) % 16], 0.008, 0.008, p["steel_dark"])
    for spoke in range(6):
        sa = spoke * math.pi / 6.0
        scope.beam((gx + 0.004, fy - 0.20 * math.cos(sa), z_c - 0.20 * math.sin(sa)),
                   (gx + 0.004, fy + 0.20 * math.cos(sa), z_c + 0.20 * math.sin(sa)),
                   0.009, 0.009, p["steel_dark"])

    # Side compressor louver slats & wrapped copper refrigerant tubing + condensate drip line
    for lz in range(-4, 5):
        scope.box((x_wall + 0.404, y_c + 0.26, z_c + lz * 0.052), (0.012, 0.22, 0.022), p["steel_dark"])
    scope.cylinder((x_wall + 0.06, y_c + 0.47, z_c - 0.08),
                   (x_wall + 0.06, y_c + 0.47, z_c + 0.72), 0.026, p["copper_wrap"], segments=10)
    scope.cylinder((x_wall + 0.05, y_c + 0.50, z_c - 0.28),
                   (x_wall + 0.05, y_c + 0.50, max(0.22, z_c - 1.65)), 0.011, p["conc_weathered"], segments=8)


def _track_spotlight_bar(scope, p, x0, y0, x1, y1, z_rail, n_spots=4, aim_dz=-0.28, aim_dy=0.14):
    """Black gallery ceiling track rail with suspended cylindrical spotlight cans & glowing warm lenses."""
    scope.beam((x0, y0, z_rail), (x1, y1, z_rail), 0.045, 0.045, p["steel_black"])
    for k in range(n_spots):
        t = (k + 0.5) / n_spots
        sx = x0 + (x1 - x0) * t
        sy = y0 + (y1 - y0) * t
        # Stem
        scope.cylinder((sx, sy, z_rail), (sx, sy, z_rail - 0.11), 0.014, p["steel_black"], segments=8)
        # Aimed spotlight housing + glowing warm lens (emit=1.95)
        tip_x = sx + (0.08 if (k % 2 == 0) else -0.08)
        tip_y = sy + aim_dy
        tip_z = z_rail - 0.11 + aim_dz
        scope.cylinder((sx, sy, z_rail - 0.11), (tip_x, tip_y, tip_z), 0.044, p["steel_black"], segments=12)
        lx_l = tip_x + 0.012 * (tip_x - sx) / 0.25
        ly_l = tip_y + 0.012 * aim_dy / 0.25
        lz_l = tip_z + 0.012 * aim_dz / 0.25
        scope.cylinder((tip_x, tip_y, tip_z), (lx_l, ly_l, lz_l), 0.036, p["spot_lens"], segments=12)


def _gooseneck_floodlight(scope, p, x_base, y_base, z_base, nx, ny, arm_len=0.58):
    """Exterior curved gooseneck exhibition banner spotlight projecting along (nx, ny)."""
    scope.box((x_base, y_base, z_base), (0.09, 0.09, 0.09), p["steel_black"])
    p1 = (x_base + 0.45 * arm_len * nx, y_base + 0.45 * arm_len * ny, z_base + 0.16)
    p2 = (x_base + arm_len * nx, y_base + arm_len * ny, z_base + 0.06)
    p3 = (x_base + 0.82 * arm_len * nx, y_base + 0.82 * arm_len * ny, z_base - 0.11)
    scope.cylinder((x_base, y_base, z_base), p1, 0.015, p["steel_black"], segments=8)
    scope.cylinder(p1, p2, 0.015, p["steel_black"], segments=8)
    scope.cylinder(p2, p3, 0.052, p["steel_black"], segments=12, r2=0.072)


def _build_enjoy_art_museum(root, p):
    """Main hero landmark: Enjoy Art Museum (悦·美术馆) Bauhaus arch-gable red-brick factory."""
    rng = Random(79801)
    x_w, x_e = -22.5, -4.0
    x_mid = 0.5 * (x_w + x_e)  # -13.25
    half_w = 0.5 * (x_e - x_w)  # 9.25
    y_s, y_n = 20.0, 96.0
    wall_t = 0.38
    scope = root

    # 1. Grooved 0.45m smooth grey cement base plinth (水泥勒脚) along south gable (Z=0.0..0.45)
    for px_c, pw_c in ((-19.65, 5.72), (-12.30, 0.42), (-4.35, 0.72)):
        scope.box((px_c, y_s + 0.20, 0.225), (pw_c, 0.44, 0.45), p["plinth"])
        scope.box((px_c, y_s - 0.024, 0.44), (pw_c + 0.02, 0.016, 0.024), p["conc_weathered"])
    scope.box((-8.40, y_s + 0.20, 0.13), (7.42, 0.44, 0.26), p["conc_weathered"])

    # Cylindrical brushed-metal up/down architectural wall sconces flanking museum entrance!
    for sc_x in (-17.06, -12.28):
        scope.box((sc_x, y_s - 0.02, 2.28), (0.06, 0.05, 0.08), p["steel_dark"])
        scope.cylinder((sc_x, y_s - 0.07, 2.14), (sc_x, y_s - 0.07, 2.42), 0.042, p["alu_brushed"], segments=12)
        scope.cylinder((sc_x, y_s - 0.07, 2.42), (sc_x, y_s - 0.07, 2.435), 0.036, p["spot_lens"], segments=12)
        scope.cylinder((sc_x, y_s - 0.07, 2.125), (sc_x, y_s - 0.07, 2.14), 0.036, p["spot_lens"], segments=12)

    # 2. South Gable Ground Tier (Z = 0.45..3.56) — True 1950s running-bond 3D bricks!
    _brick_masonry_y(scope, p, -22.5, -16.8, y_s, y_s + wall_t, 0.45, 3.56, rng, density=0.28)
    _brick_masonry_y(scope, p, -12.5, -12.1, y_s, y_s + wall_t, 0.45, 3.56, rng, density=0.28)
    _brick_masonry_y(scope, p, -4.7, -4.0, y_s, y_s + wall_t, 0.45, 3.56, rng, density=0.28)

    # Wide right ground-floor 3D perforated brick screen (lx in [-12.1, -4.7], Z in [0.26, 3.56])
    _perforated_brick_screen_south(scope, p, -12.1, -4.7, y_s + 0.03, 0.26, 3.56, seed=101)
    # Framed museum hours / admission plaque mounted on right perforated brick screen
    scope.box((-7.65, y_s + 0.012, 1.48), (0.48, 0.026, 0.62), p["sign_shadow"])
    scope.box((-7.65, y_s - 0.005, 1.48), (0.44, 0.016, 0.58), p["sign_white"])
    for pz_line in (1.66, 1.54, 1.42, 1.32):
        scope.box((-7.65, y_s - 0.016, pz_line), (0.30, 0.006, 0.022), p["steel_dark"])

    # 3. Deep Occupied Bright Museum-White Gallery Vestibule & Brushed Aluminum Entrance ([-16.8, -12.5])
    # Vestibule shell (lx in [-17.4, -11.9], ly in [20.38, 28.2], Z in [0.15, 3.72])
    scope.box((-14.65, 24.30, 0.08), (5.60, 7.90, 0.16), p["gal_concrete"])
    scope.box((-14.65, 24.30, 3.74), (5.60, 7.90, 0.20), p["gal_white"])
    scope.box((-17.38, 24.30, 1.92), (0.18, 7.90, 3.56), p["gal_white"])
    scope.box((-11.92, 24.30, 1.92), (0.18, 7.90, 3.56), p["gal_warm_wall"])
    scope.box((-14.65, 28.18, 1.92), (5.60, 0.20, 3.56), p["gal_white"])

    # Gallery vestibule furniture & artworks visible through clear low-iron doorway!
    # Rear feature exhibition wall canvas triptych + warm ceiling wash strip
    for cx_art, c_mat in ((-15.85, "canvas_blue"), (-14.55, "canvas_red"), (-13.25, "canvas_gold")):
        scope.box((cx_art, 28.02, 1.96), (1.06, 0.06, 1.42), p["steel_black"])
        scope.box((cx_art, 27.97, 1.96), (0.98, 0.04, 1.34), p[c_mat])
    # Right vestibule wall large minimalist white/ochre contemporary canvas (directly visible in Main & Offset!)
    scope.box((-12.05, 23.60, 1.92), (0.06, 2.25, 1.56), p["walnut_wood"])
    scope.box((-12.09, 23.60, 1.92), (0.04, 2.12, 1.44), p["board_ochre"])
    scope.box((-12.12, 23.35, 1.88), (0.02, 0.95, 0.95), p[" canvas_red" if False else "canvas_red"])
    # White sculptural pedestal + bronze/steel contemporary biomorphic sculpture at (-13.55, 23.4)
    scope.box((-13.55, 23.45, 0.64), (0.62, 0.62, 0.96), p["gal_white"])
    scope.cylinder((-13.55, 23.45, 1.12), (-13.48, 23.45, 1.88), 0.14, p["alu_brushed"], segments=16, r2=0.06)
    scope.cylinder((-13.48, 23.45, 1.62), (-13.66, 23.38, 2.08), 0.11, p["board_red"], segments=16, r2=0.04)
    # Minimalist white & oak museum reception counter + dual LCD screen + oak gallery bench
    scope.box((-16.15, 24.80, 0.64), (1.15, 2.10, 0.96), p["gal_white"])
    scope.box((-16.15, 24.80, 1.14), (1.22, 2.18, 0.06), p["oak_wood"])
    scope.box((-16.05, 24.60, 1.34), (0.08, 0.52, 0.32), p["steel_black"])
    scope.box((-14.75, 25.60, 0.40), (1.65, 0.52, 0.07), p["oak_wood"])
    for bx_leg in (-15.40, -14.10):
        scope.box((bx_leg, 25.60, 0.24), (0.07, 0.46, 0.26), p["steel_black"])
    # Ceiling track spotlight bars + wide warm linear LED ceiling panels & wall-wash coves
    _track_spotlight_bar(scope, p, -16.8, 22.0, -12.5, 22.0, 3.58, n_spots=4, aim_dz=-0.24, aim_dy=0.16)
    _track_spotlight_bar(scope, p, -16.8, 25.8, -12.5, 25.8, 3.58, n_spots=4, aim_dz=-0.24, aim_dy=0.18)
    scope.box((-12.22, 23.80, 3.61), (0.22, 4.80, 0.05), p["gallery_wash"])
    scope.box((-14.65, 23.40, 3.62), (2.80, 0.34, 0.04), p["gallery_wash"])
    scope.box((-14.65, 27.20, 3.62), (3.60, 0.28, 0.04), p["gallery_wash"])

    # Brushed Anodized Aluminum Entrance Frame & Double Glass Doors (matching ART_03 silver-grey stiles!)
    scope.box((-16.75, y_s + 0.20, 1.86), (0.11, 0.40, 3.40), p["alu_brushed"])
    scope.box((-12.55, y_s + 0.20, 1.86), (0.11, 0.40, 3.40), p["alu_brushed"])
    scope.box((-14.65, y_s + 0.20, 3.51), (4.30, 0.42, 0.10), p["alu_brushed"])
    # Right closed glazed door leaf (lx in [-14.63, -12.60], multi-tint clear IGU lites + stainless pull bar)
    scope.box((-14.61, 20.26, 1.85), (0.085, 0.075, 3.36), p["alu_brushed"])
    scope.box((-12.63, 20.26, 1.85), (0.085, 0.075, 3.36), p["alu_brushed"])
    scope.box((-13.62, 20.26, 1.18), (1.96, 0.07, 0.085), p["alu_brushed"])
    scope.box((-13.62, 20.26, 0.22), (1.96, 0.08, 0.12), p["alu_brushed"])
    scope.box((-13.62, 20.26, 3.46), (1.96, 0.08, 0.09), p["alu_brushed"])
    _quad_y(scope, -14.56, -12.68, 20.25, 0.28, 1.13, p["igu_glass"][0], face_south=True)
    _quad_y(scope, -14.56, -12.68, 20.25, 1.23, 3.41, p["igu_glass"][2], face_south=True)
    scope.cylinder((-14.44, 20.19, 0.92), (-14.44, 20.19, 1.66), 0.016, p["alu_brushed"], segments=10)
    # Left glazed door leaf swung inward into bright white vestibule (ART_03!)
    left_door = scope.child((-16.69, 20.28, 0.0), delta_yaw=0.68)
    left_door.box((0.04, 0.0, 1.85), (0.08, 0.075, 3.36), p["alu_brushed"])
    left_door.box((1.98, 0.0, 1.85), (0.085, 0.075, 3.36), p["alu_brushed"])
    left_door.box((1.01, 0.0, 1.18), (1.94, 0.07, 0.085), p["alu_brushed"])
    left_door.box((1.01, 0.0, 0.22), (1.94, 0.08, 0.12), p["alu_brushed"])
    left_door.box((1.01, 0.0, 3.46), (1.94, 0.08, 0.09), p["alu_brushed"])
    _quad_y(left_door, 0.08, 1.94, -0.01, 0.28, 1.13, p["igu_glass"][1], face_south=True)
    _quad_y(left_door, 0.08, 1.94, -0.01, 1.23, 3.41, p["igu_glass"][0], face_south=True)
    left_door.cylinder((1.82, -0.06, 0.92), (1.82, -0.06, 1.66), 0.016, p["alu_brushed"], segments=10)

    # Outer swung-open black steel security grille gate leaf on left of doorway (ART_03!)
    for hz in (0.38, 1.85, 3.32):
        scope.box((-16.82, y_s - 0.03, hz), (0.07, 0.08, 0.11), p["steel_black"])
    gate_l = scope.child((-16.82, y_s - 0.06, 0.0), delta_yaw=math.pi + 0.15)
    gate_w = 2.12
    for gz, gh in ((0.21, 0.07), (1.18, 0.07), (3.48, 0.07), (0.70, 0.036), (1.95, 0.036), (2.72, 0.036)):
        gate_l.box((0.5 * gate_w, 0.0, gz), (gate_w, 0.055, gh), p["steel_black"])
    gate_l.box((0.035, 0.0, 1.845), (0.07, 0.06, 3.34), p["steel_black"])
    gate_l.box((gate_w - 0.035, 0.0, 1.845), (0.07, 0.06, 3.34), p["steel_black"])
    for b_idx in range(1, 18):
        bx = gate_w * b_idx / 18.0
        gate_l.box((bx, 0.0, 1.845), (0.024, 0.034, 3.24), p["steel_black"])

    # Precast lintel & soldier-brick course over ground openings (Z = 3.56..3.70)
    scope.box((x_mid, y_s + 0.19, 3.63), (x_e - x_w, wall_t, 0.14), p["brick_dark"])
    _segmented_precast_band_y(scope, p, -16.95, -12.35, y_s + 0.18, 3.63, wall_t + 0.04, 0.14, seg_len=1.55, drip=False)

    # 4. Mid-Lower Tier (Z = 3.70..6.02): True 3D running-bond brick flanks + central perforated screen
    _brick_masonry_y(scope, p, -22.5, -16.8, y_s, y_s + wall_t, 3.70, 6.02, rng, density=0.26)
    _perforated_brick_screen_south(scope, p, -16.8, -12.5, y_s + 0.03, 3.70, 6.02, seed=202)
    _brick_masonry_y(scope, p, -12.5, -4.0, y_s, y_s + wall_t, 3.70, 6.02, rng, density=0.26)

    # 1950s forged iron tie-rod anchor plates & SE corner CCTV + galvanized electrical conduit (ART_03!)
    for tx_anc in (-21.3, -17.6, -11.4, -5.1):
        _iron_tie_plate_y(scope, p, tx_anc, y_s, 5.82)
        _iron_tie_plate_y(scope, p, tx_anc, y_s, 8.22)
    # Galvanized conduit + junction box + white CCTV bullet camera near SE corner (lx=-4.62, Z=4.38)
    scope.cylinder((-4.58, y_s - 0.018, 3.55), (-4.58, y_s - 0.018, 6.00), 0.014, p["galv"], segments=8)
    scope.box((-4.58, y_s - 0.032, 4.38), (0.11, 0.05, 0.14), p["galv"])
    scope.beam((-4.58, y_s - 0.04, 4.40), (-4.46, y_s - 0.24, 4.34), 0.032, 0.032, p["frame_white"])
    scope.cylinder((-4.49, y_s - 0.19, 4.36), (-4.42, y_s - 0.34, 4.29), 0.044, p["frame_white"], segments=12)

    # 3D Sign: 6-dot logo + "悦·美术馆" + "ENJOY ART MUSEUM" (charcoal metal on light stand-off rim, local_yaw=0)
    for gx_i in range(2):
        for gz_i in range(3):
            lx_dot = -10.62 + gx_i * 0.20
            lz_dot = 4.98 + gz_i * 0.18
            scope.box((lx_dot + 0.012, y_s - 0.014, lz_dot - 0.010), (0.124, 0.026, 0.124), p["sign_rim"])
            scope.box((lx_dot, y_s - 0.044, lz_dot), (0.108, 0.032, 0.108), p["sign_charcoal"])
    scope.text_3d("悦·美术馆", (-8.17, y_s - 0.010, 5.18), 0.51, p["sign_rim"],
                  local_yaw=0.0, max_width=3.68, bold=True, depth=0.030)
    scope.text_3d("悦·美术馆", (-8.20, y_s - 0.046, 5.20), 0.50, p["sign_charcoal"],
                  local_yaw=0.0, max_width=3.65, bold=True, depth=0.038)
    scope.text_3d("ENJOY ART MUSEUM", (-8.42, y_s - 0.010, 4.69), 0.215, p["sign_rim"],
                  local_yaw=0.0, max_width=4.18, bold=True, depth=0.024)
    scope.text_3d("ENJOY ART MUSEUM", (-8.45, y_s - 0.040, 4.71), 0.21, p["sign_charcoal"],
                  local_yaw=0.0, max_width=4.15, bold=True, depth=0.032)

    # 5. FIRST SIGNATURE SEGMENTED PRECAST CONCRETE TIE-BAND (Z = 6.02..6.26)
    _segmented_precast_band_y(scope, p, x_w - 0.02, x_e + 0.02, y_s + 0.18, 6.14, wall_t + 0.06, 0.24, seg_len=1.85)

    # 6. Mid-Upper Tier (Z = 6.26..8.42): True 3D running-bond brick flanks + upper perforated screen
    _brick_masonry_y(scope, p, -22.5, -16.8, y_s, y_s + wall_t, 6.26, 8.42, rng, density=0.25)
    _perforated_brick_screen_south(scope, p, -16.8, -12.5, y_s + 0.03, 6.26, 8.42, seed=303)
    _brick_masonry_y(scope, p, -12.5, -4.0, y_s, y_s + wall_t, 6.26, 8.42, rng, density=0.25)

    # 7. SECOND SIGNATURE SEGMENTED PRECAST CONCRETE TIE-BAND (Z = 8.42..8.66)
    _segmented_precast_band_y(scope, p, x_w - 0.02, x_e + 0.02, y_s + 0.18, 8.54, wall_t + 0.06, 0.24, seg_len=1.85)

    # 8. Upper Curved Bauhaus Segmental-Arch Gable Tympanum & Segmented Concrete Coping (Z = 8.66..11.25)
    n_arch = 36

    def arch_brick_z(x_val):
        u = (x_val - x_mid) / half_w
        return 9.85 + 1.12 * max(0.0, 1.0 - u * u)

    xs = [x_w + (x_e - x_w) * i / n_arch for i in range(n_arch + 1)]
    for i in range(n_arch):
        xa, xb = xs[i], xs[i + 1]
        za, zb = arch_brick_z(xa), arch_brick_z(xb)
        scope.quad((xa, y_s, 8.66), (xb, y_s, 8.66), (xb, y_s, zb), (xa, y_s, za), p["brick_main"])
        scope.quad((xb, y_s + wall_t, 8.66), (xa, y_s + wall_t, 8.66),
                   (xa, y_s + wall_t, za), (xb, y_s + wall_t, zb), p["brick_dark"])
        # Segmented precast concrete arch fascia & overhanging coping with dark expansion joints
        c_mat = p["conc_band"] if (i % 3 != 1) else p["conc_band_alt"]
        scope.beam((xa + 0.005, y_s + 0.18, za + 0.08), (xb - 0.005, y_s + 0.18, zb + 0.08), 0.48, 0.17, c_mat)
        scope.beam((xa + 0.005, y_s + 0.17, za + 0.22), (xb - 0.005, y_s + 0.17, zb + 0.22), 0.58, 0.13, p["conc_weathered"])
        if i % 3 == 0 and 1 < i < n_arch - 1:
            scope.box((xa, y_s - 0.005, za - 0.12), (0.075, 0.010, 0.24), p["drip_stain"])

    # True 0.235 x 0.053 m running-bond 3D bricks clipped cleanly inside the curved arch tympanum!
    course_h = 0.065
    n_tym_rows = int((10.97 - 8.68) / course_h)
    for r in range(n_tym_rows):
        zc = 8.70 + (r + 0.5) * course_h
        # Horizontal mortar groove clipped to arch chord at zc
        v_arg = 1.0 - (zc + 0.04 - 9.85) / 1.12
        if v_arg <= 0.02:
            continue
        chord_half = half_w * math.sqrt(min(1.0, v_arg)) - 0.08
        if chord_half <= 0.25:
            continue
        rx0, rx1 = x_mid - chord_half, x_mid + chord_half
        if r % 2 == 1:
            scope.box((x_mid, y_s - 0.003, zc - 0.5 * course_h),
                      (2.0 * chord_half, 0.006, 0.011),
                      p["mortar"] if (r % 6 == 1) else p["mortar_shadow"])
        stagger = 0.126 if (r % 2 == 1) else 0.0
        bx = x_w + 0.13 + stagger
        col_i = 0
        while bx < x_e - 0.06:
            if bx - 0.12 >= rx0 and bx + 0.12 <= rx1 and rng.random() < 0.25:
                bw = 0.112 if ((r + col_i) % 5 == 0) else 0.234
                rel = rng.uniform(0.004, 0.0085)
                t_mat = p["brick_tones"][rng.randrange(len(p["brick_tones"]))]
                scope.box((bx, y_s - 0.5 * rel, zc), (bw, rel, 0.053), t_mat)
            bx += 0.252
            col_i += 1

    # Side walls of tympanum & stepped concrete eave corbel shoulders at SW & SE corners (ART_03!)
    _quad_x(scope, x_w, y_s, y_s + wall_t, 8.66, 9.85, p["brick_dark"], face_east=False)
    _quad_x(scope, x_e, y_s, y_s + wall_t, 8.66, 9.85, p["brick_dark"], face_east=True)
    for sx, cx_corbel in ((-1, x_w + 0.08), (1, x_e - 0.08)):
        scope.box((cx_corbel + sx * 0.14, y_s + 0.20, 9.82), (0.54, 0.58, 0.46), p["conc_band"])
        scope.box((cx_corbel + sx * 0.10, y_s + 0.20, 9.46), (0.42, 0.52, 0.30), p["conc_weathered"])
        scope.box((cx_corbel + sx * 0.06, y_s - 0.006, 9.18), (0.28, 0.012, 0.24), p["drip_stain"])

    # 9. Factory Hall Main Spine (ly in [20.38, 96.0]): West wall, North gable, and Standing-Seam Barrel Roof
    scope.box((x_w + 0.22, 0.5 * (20.38 + y_n), 4.88), (0.44, y_n - 20.38, 9.76), p["brick_main"])
    scope.box((x_mid, y_n - 0.24, 4.88), (x_e - x_w, 0.48, 9.76), p["brick_dark"])
    for wy_b in range(24, 92, 6):
        scope.box((x_w - 0.02, wy_b + 2.2, 5.70), (0.08, 3.6, 2.1), p["facade_glass"][wy_b % 6])
        scope.box((x_w - 0.05, wy_b + 2.2, 4.60), (0.14, 3.8, 0.12), p["conc_weathered"])

    n_roof = 24
    r_xs = [x_w - 0.18 + (x_e - x_w + 0.36) * i / n_roof for i in range(n_roof + 1)]
    for i in range(n_roof):
        ra, rb = r_xs[i], r_xs[i + 1]
        ua = (ra - x_mid) / (half_w + 0.18)
        ub = (rb - x_mid) / (half_w + 0.18)
        rza = 9.70 + 1.10 * max(0.0, 1.0 - ua * ua)
        rzb = 9.70 + 1.10 * max(0.0, 1.0 - ub * ub)
        scope.quad((ra, 20.42, rza), (rb, 20.42, rzb), (rb, y_n + 0.15, rzb), (ra, y_n + 0.15, rza), p["roof_felt"])
        for rib_y in range(24, 95, 5):
            scope.beam((ra, rib_y, rza + 0.03), (rb, rib_y, rzb + 0.03), 0.12, 0.055, p["roof_rib"])

    # =========================================================================
    # 10. EAST ALLEY SIDE WALL (lx = -4.0, ly in [20.0, 96.0]):
    #     True 3D Brick Masonry, Downspout, Banner + Floodlights, Occupied Vitrines,
    #     16 Multi-Pane Steel-Sash Long Windows + Visible Interior Arched Roof Trusses!
    # =========================================================================
    scope.box((-3.95, 0.5 * (y_s + y_n), 9.68), (0.54, y_n - y_s, 0.32), p["conc_weathered"])
    scope.box((-3.81, 0.5 * (y_s + y_n), 9.50), (0.28, y_n - y_s, 0.10), p["steel_dark"])

    # South-East corner solid brick bay (ly in [20.0, 25.8]) with 0.45m cement plinth & 3D bricks!
    _brick_masonry_x(scope, p, -4.44, -4.00, 20.0, 25.8, 0.45, 9.52, rng, face_east=True, density=0.24)
    scope.box((-4.18, 22.90, 0.225), (0.48, 5.80, 0.45), p["plinth"])

    # SE corner 16-segment galvanized rainwater downspout + collector hopper + flanged collars + discharge shoe
    scope.box((-3.89, 20.24, 9.36), (0.24, 0.26, 0.30), p["galv"])
    scope.cylinder((-3.90, 20.24, 0.32), (-3.90, 20.24, 9.24), 0.054, p["galv"], segments=16)
    scope.cylinder((-3.90, 20.24, 0.32), (-3.76, 20.24, 0.17), 0.056, p["galv"], segments=14)
    for clamp_z in (1.1, 2.5, 3.9, 5.3, 6.7, 8.1):
        scope.cylinder((-3.90, 20.24, clamp_z - 0.03), (-3.90, 20.24, clamp_z + 0.03), 0.068, p["galv"], segments=14)
        scope.box((-3.95, 20.24, clamp_z), (0.13, 0.17, 0.042), p["iron_forged"])

    # Upper Magenta/Purple Exhibition Banner on east wall (ly in [21.2, 25.4], Z in [4.55, 8.78]) + 3 Goosenecks
    scope.box((-3.95, 23.30, 6.66), (0.08, 4.26, 4.28), p["frame_white"])
    scope.box((-3.90, 23.30, 6.66), (0.05, 4.10, 4.12), p["banner_magenta"])
    scope.box((-3.872, 23.60, 7.15), (0.024, 2.45, 2.35), p["banner_violet"])
    scope.cylinder((-3.875, 22.80, 5.65), (-3.850, 22.80, 5.65), 0.92, p["banner_coral"], segments=22)
    scope.cylinder((-3.875, 23.75, 7.10), (-3.854, 23.75, 7.10), 0.74, p["banner_pink"], segments=22)
    for gy_light in (21.85, 23.30, 24.75):
        _gooseneck_floodlight(scope, p, -3.92, gy_light, 8.92, 1.0, 0.0, arm_len=0.56)

    # Ground-floor Pink Freestanding Exhibition Poster Totem on SE corner of brick plaza (-4.46, 19.36)
    scope.box((-4.46, 19.36, 0.21), (0.88, 0.36, 0.11), p["frame_white"])
    scope.box((-4.46, 19.36, 1.30), (0.76, 0.14, 2.06), p["banner_pink"])
    scope.box((-4.46, 19.285, 1.14), (0.58, 0.02, 1.20), p["banner_coral"])
    scope.box((-4.46, 19.280, 1.90), (0.52, 0.02, 0.22), p["board_white"])

    # Portal 1 (south dark-steel exhibition vitrine, ly in [21.35, 24.35], Z in [0.15, 3.62])
    scope.box((-4.95, 22.85, 1.90), (1.45, 2.92, 3.50), p["gal_white"])
    scope.box((-4.95, 22.85, 0.18), (1.45, 2.92, 0.08), p["gal_concrete"])
    scope.box((-5.55, 22.85, 1.88), (0.06, 2.05, 2.55), p["poster_pink_lit"])
    scope.box((-5.51, 22.85, 1.72), (0.03, 1.35, 1.45), p["poster_coral_lit"])
    scope.box((-4.50, 22.85, 3.52), (0.36, 2.20, 0.04), p["gallery_wash"])
    scope.cylinder((-4.55, 22.85, 0.22), (-4.55, 22.85, 1.02), 0.22, p["gal_white"], segments=16)
    scope.cylinder((-4.55, 22.85, 1.02), (-4.50, 22.90, 1.56), 0.09, p["alu_brushed"], segments=14, r2=0.04)
    _track_spotlight_bar(scope, p, -4.35, 21.8, -4.35, 23.9, 3.45, n_spots=2, aim_dz=-0.22, aim_dy=0.0)
    scope.box((-3.80, 21.42, 1.88), (0.44, 0.14, 3.46), p["steel_dark"])
    scope.box((-3.80, 24.28, 1.88), (0.44, 0.14, 3.46), p["steel_dark"])
    scope.box((-3.80, 22.85, 3.55), (0.46, 3.00, 0.14), p["steel_dark"])
    scope.box((-3.80, 22.85, 0.20), (0.46, 3.00, 0.10), p["plinth"])
    _quad_x(scope, -3.60, 21.49, 22.83, 0.25, 3.48, p["igu_glass"][1], face_east=True)
    _quad_x(scope, -3.60, 22.87, 24.21, 0.25, 3.48, p["igu_glass"][3], face_east=True)
    scope.box((-3.58, 22.85, 1.86), (0.06, 0.05, 3.24), p["steel_dark"])

    # Portal 2 (prominent projecting white box-frame glass vitrine portal, ly in [24.85, 28.85], Z in [0.15, 3.82])
    scope.box((-5.05, 26.85, 1.96), (1.65, 3.92, 3.65), p["gal_white"])
    scope.box((-5.05, 26.85, 0.18), (1.65, 3.92, 0.08), p["gal_concrete"])
    # Backlit pink exhibition lightbox panel & sculptural ceramic totem inside Portal 2 (ART_03 behind blue sign!)
    scope.box((-3.82, 25.55, 1.88), (0.56, 0.05, 2.78), p["poster_pink_lit"])
    scope.box((-3.82, 25.51, 1.65), (0.40, 0.02, 1.48), p["poster_coral_lit"])
    scope.box((-4.45, 26.85, 3.64), (0.44, 3.10, 0.04), p["gallery_wash"])
    scope.box((-4.45, 27.30, 0.62), (0.54, 0.54, 0.88), p["gal_white"])
    scope.cylinder((-4.45, 27.30, 1.06), (-4.45, 27.30, 1.78), 0.13, p["board_red"], segments=16, r2=0.05)
    _track_spotlight_bar(scope, p, -4.10, 25.4, -4.10, 28.3, 3.56, n_spots=3, aim_dz=-0.24, aim_dy=0.0)
    scope.box((-3.72, 24.94, 1.98), (0.68, 0.18, 3.66), p["frame_white"])
    scope.box((-3.72, 28.76, 1.98), (0.68, 0.18, 3.66), p["frame_white"])
    scope.box((-3.72, 26.85, 3.73), (0.70, 4.00, 0.18), p["frame_white"])
    scope.box((-3.44, 26.85, 3.32), (0.12, 3.64, 0.10), p["frame_white"])
    scope.box((-3.72, 26.85, 0.20), (0.68, 4.00, 0.10), p["frame_white"])
    _quad_x(scope, -3.41, 25.03, 26.83, 0.25, 3.27, p["igu_glass"][0], face_east=True)
    _quad_x(scope, -3.41, 26.87, 28.67, 0.25, 3.27, p["igu_glass"][2], face_east=True)
    _quad_x(scope, -3.41, 25.03, 28.67, 3.37, 3.64, p["igu_glass"][4], face_east=True)
    _quad_y(scope, -4.02, -3.42, 24.85, 0.25, 3.64, p["igu_glass"][1], face_south=True)
    scope.box((-3.40, 26.85, 1.76), (0.06, 0.05, 3.04), p["frame_white"])

    # Continuous East Alley Wall & 16 Upper Steel-Sash Long Windows (侧墙长窗, ly in [25.8, 95.4])
    # Visible 2F gallery hall interior behind the 16 long windows: warm lit inner wall + arched Bauhaus trusses!
    scope.box((-6.45, 60.5, 4.22), (4.10, 70.0, 0.18), p["gal_concrete"])
    scope.box((-8.45, 60.5, 6.80), (0.20, 70.0, 5.20), p["gal_warm_wall"])
    scope.box((-6.45, 60.5, 9.35), (4.10, 70.0, 0.20), p["interior_wall"])

    # Upper spandrel brick header above long windows (Z = 6.96..9.56) with 3D brick courses on near half!
    _brick_masonry_x(scope, p, -4.44, -4.00, 25.8, 65.0, 6.96, 9.52, rng, face_east=True, density=0.18)
    scope.box((-4.22, 80.5, 8.24), (0.44, 31.0, 2.56), p["brick_main"])
    # Continuous precast concrete + projecting soldier-brick sill band under upper long windows
    scope.box((-4.11, 60.60, 4.50), (0.56, 69.80, 0.12), p["conc_weathered"])
    for sb_y in range(26, 72, 1):
        scope.box((-3.97, sb_y + 0.4, 4.41), (0.09, 0.22, 0.11), p["brick_dark"])

    bay_pitch = 4.35
    n_bays = 16
    for b in range(n_bays):
        by0 = 25.80 + b * bay_pitch
        by1 = by0 + bay_pitch
        w_y0, w_y1 = by0 + 0.24, by1 - 0.24
        w_cy = 0.5 * (w_y0 + w_y1)
        w_len = w_y1 - w_y0

        # Interior arched Bauhaus factory truss & warm suspended gallery track rail visible through long window!
        scope.beam((-8.35, by0 + 0.12, 7.60), (-4.48, by0 + 0.12, 6.82), 0.22, 0.26, p["conc_band"])
        scope.beam((-8.35, by0 + 0.12, 6.45), (-4.48, by0 + 0.12, 6.45), 0.06, 0.06, p["steel_dark"])
        scope.box((-5.65, w_cy, 6.72), (0.12, w_len * 0.78, 0.06), p["truss_wash"])

        # Brick pilaster between upper long windows (Z = 4.56..6.96)
        scope.box((-4.20, by0 + 0.12, 5.76), (0.44, 0.24, 2.40), p["brick_dark"])
        if b == n_bays - 1:
            scope.box((-4.20, by1 - 0.12, 5.76), (0.44, 0.24, 2.40), p["brick_dark"])

        # 4 cols x 3 rows = 12 individual shimmering IGU panes per steel-sash long window!
        row_zs = (4.56, 5.36, 6.16, 6.96)
        for col_k in range(4):
            py_a = w_y0 + w_len * col_k / 4.0 + 0.025
            py_b = w_y0 + w_len * (col_k + 1) / 4.0 - 0.025
            for row_k in range(3):
                tint_idx = (b * 3 + col_k + row_k * 2) % 6
                _quad_x(scope, -4.22, py_a, py_b, row_zs[row_k] + 0.02, row_zs[row_k + 1] - 0.02,
                        p["igu_glass"][tint_idx], face_east=True)
            # Partial translucent studio blind on selected upper bays
            if (b + col_k) % 7 == 0:
                drop = 0.55 + 0.22 * (col_k % 3)
                _quad_x(scope, -4.38, py_a, py_b, 6.92 - drop, 6.92, p["linen_blind"], face_east=True)

        # Crisp proud dark steel sash mullions & transoms
        for sub_k in range(5):
            my = w_y0 + w_len * sub_k / 4.0
            scope.box((-4.15, my, 5.76), (0.09, 0.052, 2.40), p["steel_dark"])
        for tz in row_zs:
            scope.box((-4.15, w_cy, tz), (0.09, w_len, 0.052), p["steel_dark"])

        # Ground-floor wall below Z = 4.44 (skipping Portal 2 at b == 0)
        if b == 0:
            scope.box((-4.22, w_cy, 4.12), (0.44, bay_pitch, 0.64), p["brick_main"])
        elif b in (2, 5, 8, 11, 14):
            # Occupied secondary 1F gallery storefront with warm interior artwork & pendant glow
            scope.box((-5.45, w_cy, 1.95), (2.00, bay_pitch - 0.30, 3.60), p["gal_white"])
            scope.box((-6.35, w_cy, 1.90), (0.06, 1.85, 1.45),
                      p[("canvas_red", "canvas_blue", "canvas_gold", "canvas_teal")[b % 4]])
            scope.box((-5.10, w_cy, 3.22), (0.24, 1.90, 0.06), p["pendant_glow"])
            scope.box((-4.22, by0 + 0.38, 2.22), (0.44, 0.76, 4.44), p["brick_main"])
            scope.box((-4.22, by1 - 0.38, 2.22), (0.44, 0.76, 4.44), p["brick_main"])
            scope.box((-4.22, w_cy, 3.92), (0.44, bay_pitch - 1.52, 1.04), p["brick_dark"])
            scope.box((-4.10, w_cy, 3.38), (0.32, bay_pitch - 1.40, 0.12), p["conc_weathered"])
            _quad_x(scope, -4.18, by0 + 0.78, w_cy - 0.03, 0.16, 3.32, p["igu_glass"][b % 6], face_east=True)
            _quad_x(scope, -4.18, w_cy + 0.03, by1 - 0.78, 0.16, 3.32, p["igu_glass"][(b + 3) % 6], face_east=True)
            scope.box((-4.13, w_cy, 1.75), (0.08, 0.06, 3.20), p["steel_dark"])
            scope.box((-4.13, w_cy, 2.35), (0.08, bay_pitch - 1.52, 0.06), p["steel_dark"])
        else:
            if b <= 7:
                _brick_masonry_x(scope, p, -4.44, -4.00, by0, by1, 0.45, 4.44, rng, face_east=True, density=0.20)
            else:
                scope.box((-4.22, w_cy, 2.22), (0.44, bay_pitch, 4.44), p["brick_main"])
            scope.box((-4.18, w_cy, 0.225), (0.46, bay_pitch, 0.45), p["plinth"])

    # 6 High-Craft Split-System AC Condensers along East Alley Wall (pair above Portal 2 + down alley)
    for ac_y in (26.05, 27.35, 35.8, 45.2, 58.6, 71.4):
        _ac_unit_east(scope, p, -4.00, ac_y, 4.18)


def _build_west_monolith_and_annex(root, p):
    """West plaza tall exhibition monolith ('智象 当代艺术展'), chiller stand & 3D-brick industrial annex."""
    rng = Random(79802)
    scope = root

    # 1. Tall Exhibition Monolith: lx in [-27.8, -22.6], ly in [18.45, 19.88], Z in [0.15, 9.42]
    x0, x1 = -27.80, -22.60
    y0, y1 = 18.45, 19.88
    z0, z1 = 0.15, 9.42
    cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)

    scope.box((cx, cy, cz), (x1 - x0, y1 - y0, z1 - z0), p["board_white"])
    scope.box((x0 - 0.02, cy, cz), (0.04, y1 - y0 + 0.02, z1 - z0), p["board_red"])
    scope.box((x1 + 0.015, cy, cz), (0.03, y1 - y0 - 0.08, z1 - z0 - 0.06), p["steel_dark"])
    scope.box((cx, y0 + 0.02, 0.19), (x1 - x0 + 0.06, 0.12, 0.09), p["steel_dark"])
    # Top steel capping trim & 3 overhead gooseneck floodlights illuminating the monolith!
    scope.box((cx, cy, z1 + 0.025), (x1 - x0 + 0.06, y1 - y0 + 0.06, 0.05), p["steel_dark"])
    for gx_m in (-26.8, -25.2, -23.6):
        _gooseneck_floodlight(scope, p, gx_m, y0 + 0.05, z1 + 0.04, 0.0, -1.0, arm_len=0.55)

    yf1, yf2 = y0 - 0.024, y0 - 0.032
    scope.poly3d(((x0 - 0.03, yf2, z1), (x0 - 0.03, yf2, 6.28), (-23.35, yf2, z1)), p["board_red"])
    scope.poly3d(((x0 - 0.03, yf1, 6.28), (x0 - 0.03, yf1, z0), (-24.15, yf1, 2.28), (-25.55, yf1, 5.05)), p["board_ochre"])
    scope.poly3d(((x0 + 0.05, yf2, z0), (x1, yf2, z0), (-23.45, yf2, 2.72)), p["board_red"])
    scope.box((-25.15, yf2 - 0.008, 4.98), (3.45, 0.015, 0.028), p["text_crimson"])
    # Fine curator/organizer info lines on lower-left ochre field (matching ART_03!)
    for cz_bar, cw_bar in ((2.12, 1.45), (1.92, 1.65), (1.72, 1.35), (1.52, 1.55)):
        scope.box((-26.55, yf2 - 0.006, cz_bar), (cw_bar, 0.012, 0.035), p["text_crimson"])

    yt = yf2 - 0.012
    scope.text_3d("智 象", (-25.18, yt, 6.38), 1.08, p["text_crimson"],
                  local_yaw=0.0, max_width=3.65, bold=True, depth=0.044)
    scope.text_3d("当代艺术展", (-25.18, yt, 5.26), 0.42, p["text_crimson"],
                  local_yaw=0.0, max_width=3.50, bold=True, depth=0.034)
    scope.text_3d("Contemporary Art Exhibition", (-25.18, yt, 4.78), 0.16, p["steel_dark"],
                  local_yaw=0.0, max_width=3.50, bold=False, depth=0.024)
    scope.text_3d("12/20 - 01/20", (-23.82, yt, 3.16), 0.20, p["steel_dark"],
                  local_yaw=0.0, max_width=1.80, bold=True, depth=0.026)

    # 2. Detailed Elevated Chiller/AC Condenser on Cross-Braced Steel Truss Stand + Utility Cabinet (-28.58, 17.3)
    scope.box((-28.58, 17.35, 1.32), (0.92, 0.68, 2.32), p["frame_white"])
    scope.box((-28.58, 16.99, 1.55), (0.76, 0.04, 1.45), p["board_red"])
    scope.box((-28.58, 17.28, 3.42), (1.16, 0.78, 1.44), p["ac_body"])
    for fan_z in (3.08, 3.76):
        scope.cylinder((-28.58, 16.92, fan_z), (-28.58, 16.87, fan_z), 0.26, p["interior_dark"], segments=18)
        scope.cylinder((-28.58, 16.89, fan_z), (-28.58, 16.86, fan_z), 0.06, p["alu_brushed"], segments=12)
    for post_x in (-29.10, -28.06):
        for post_y in (16.95, 17.63):
            scope.box((post_x, post_y, 2.08), (0.08, 0.08, 3.85), p["steel_rust"])
    scope.beam((-29.10, 16.95, 2.70), (-28.06, 16.95, 1.55), 0.045, 0.045, p["steel_rust"])
    scope.beam((-29.10, 16.95, 1.55), (-28.06, 16.95, 2.70), 0.045, 0.045, p["steel_rust"])

    # 3. 2-Story Red-Brick Industrial Annex (lx in [-48.0, -28.2], ly in [17.5, 48.0], Z in [0.0, 8.45])
    # Solid inner hall + True 1950s running-bond 3D bricks on south facade + 0.45m grooved cement plinth!
    scope.box((-38.1, 32.85, 4.18), (19.8, 30.5, 8.08), p["brick_main"])
    _brick_masonry_y(scope, p, -48.0, -28.2, 17.5, 17.92, 0.45, 8.08, rng, density=0.20, base_box=True)
    scope.box((-38.1, 32.75, 0.225), (19.9, 30.6, 0.45), p["plinth"])
    # Corbelled brick dentil cornice + precast roof cap
    scope.box((-38.1, 32.70, 8.20), (20.1, 30.8, 0.22), p["brick_dark"])
    for dx_dent in range(-47, -28):
        scope.box((dx_dent + 0.3, 17.38, 8.04), (0.22, 0.14, 0.16), p["brick_kiln"])
    scope.box((-38.1, 32.66, 8.38), (20.3, 30.9, 0.16), p["conc_weathered"])
    scope.box((-38.1, 32.75, 8.50), (19.4, 30.0, 0.12), p["roof_felt"])

    # Interior warm gallery/studio backing corridor behind West Annex windows (ly in [18.0, 21.6])
    scope.box((-38.1, 19.8, 4.15), (18.6, 3.4, 0.22), p["gal_concrete"])
    scope.box((-38.1, 21.4, 4.10), (18.6, 0.20, 7.60), p["gal_warm_wall"])
    scope.box((-38.1, 19.4, 7.45), (16.8, 0.22, 0.06), p["pendant_glow"])
    scope.box((-38.1, 19.4, 3.35), (16.8, 0.22, 0.06), p["pendant_glow"])

    for idx, wx in enumerate((-30.4, -33.6, -36.8, -40.0, -43.2, -46.2)):
        scope.box((wx + 1.55, 17.42, 4.20), (0.38, 0.18, 7.90), p["brick_dark"])
        # Upper 6-lite steel-sash industrial window (transmissive IGU glass + lintel + soldier-brick drip sill!)
        scope.box((wx, 17.45, 5.75), (1.94, 0.14, 2.28), p["steel_dark"])
        scope.box((wx, 17.40, 6.95), (2.10, 0.20, 0.14), p["conc_band"])
        scope.box((wx, 17.39, 4.56), (2.08, 0.24, 0.08), p["conc_weathered"])
        for sb_i in range(8):
            scope.box((wx - 0.88 + sb_i * 0.25, 17.34, 4.46), (0.11, 0.09, 0.12), p["brick_dark"])
        for c_i in range(2):
            px_a = wx - 0.88 + c_i * 0.90
            px_b = px_a + 0.84
            for r_i in range(3):
                pz_a = 4.66 + r_i * 0.72
                _quad_y(scope, px_a, px_b, 17.42, pz_a, pz_a + 0.67,
                        p["igu_glass"][(idx + c_i + r_i) % 6], face_south=True)
        scope.box((wx, 17.37, 5.75), (0.055, 0.06, 2.16), p["steel_black"])
        for tz_a in (5.36, 6.08):
            scope.box((wx, 17.37, tz_a), (1.78, 0.06, 0.048), p["steel_black"])
        if idx % 2 == 0:
            _quad_y(scope, wx - 0.85, wx + 0.85, 17.64, 6.10, 6.82, p["linen_blind"], face_south=True)
        if idx in (1, 3, 5):
            scope.box((wx, 17.45, 1.95), (1.88, 0.14, 3.10), p["steel_dark"])
            _quad_y(scope, wx - 0.86, wx - 0.03, 17.42, 0.45, 3.45, p["igu_glass"][(idx + 1) % 6], face_south=True)
            _quad_y(scope, wx + 0.03, wx + 0.86, 17.42, 0.45, 3.45, p["igu_glass"][(idx + 4) % 6], face_south=True)
            scope.box((wx, 17.37, 1.95), (0.055, 0.06, 3.02), p["steel_black"])

    # Tall monochrome portrait exhibition banner frame on annex brick wall left of chiller stand (ART_03!)
    scope.box((-31.05, 17.24, 4.35), (1.58, 0.12, 4.88), p["steel_black"])
    scope.box((-31.05, 17.17, 4.35), (1.42, 0.04, 4.68), p["sign_charcoal"])
    scope.cylinder((-31.05, 17.15, 5.15), (-31.05, 17.13, 5.15), 0.48, p["conc_band"], segments=20)
    scope.box((-31.05, 17.14, 3.85), (0.96, 0.025, 1.65), p["brick_grey_lt"])

    # Low weathered grey-brick garden terrace wall in front of west annex (lx in [-48.0, -34.2], ly=15.25)
    _brick_masonry_y(scope, p, -48.0, -34.2, 15.02, 15.50, 0.05, 0.88, rng, grey=True, density=0.45)
    scope.box((-41.1, 15.26, 0.93), (13.95, 0.58, 0.10), p["conc_weathered"])

    # 4. Far-Left Stepped Grey-Brick Industrial Gable Hall (lx in [-65.2, -48.6], ly in [15.8, 56.0])
    scope.box((-56.9, 35.9, 4.55), (16.6, 40.2, 9.10), p["brick_grey"])
    _brick_masonry_y(scope, p, -65.2, -48.6, 15.8, 16.25, 0.45, 9.10, rng, grey=True, density=0.18)
    scope.box((-56.9, 15.95, 9.48), (10.8, 0.58, 0.82), p["brick_grey_lt"])
    scope.box((-56.9, 15.95, 9.95), (11.2, 0.68, 0.15), p["conc_weathered"])
    for k_g, gx in enumerate((-62.4, -58.7, -55.1, -51.4)):
        scope.box((gx, 15.74, 5.10), (1.88, 0.14, 5.44), p["steel_dark"])
        scope.box((gx, 15.70, 2.34), (2.02, 0.22, 0.12), p["conc_weathered"])
        for rz_g in range(3):
            _quad_y(scope, gx - 0.84, gx + 0.84, 15.66, 2.46 + rz_g * 1.76, 4.14 + rz_g * 1.76,
                    p["facade_glass"][(k_g + rz_g) % 6], face_south=True)
        scope.box((gx, 15.63, 5.10), (0.055, 0.05, 5.26), p["steel_black"])


def _build_east_alley_frontage(root, p):
    """East side of narrow gallery alley (lx in [+5.85, +29.5], ly in [3.4, 213.5]).

    Major foreground/midground focus in BOTH Main & Offset:
    1) Foreground 3-story weathered 3D-brick corner & 2-story occupied glass creative studio (ly=3.4..21.4)
    2) Mid-alley 2-story 3D-brick gallery-cafe wing with dentil cornice, porch & occupied 1F/2F bays (ly=22.2..68.5)
    3) Upper alley 4-sided industrial halls with sawtooth skylights framing the alley perspective.
    """
    rng = Random(79803)
    scope = root

    # =========================================================================
    # 1A. FOREGROUND SE 3-STORY WEATHERED RED-BRICK CORNER (lx in [7.48, 26.0], ly in [3.4, 9.6], Z=0..11.6)
    #     Carved open 1F & 2F recessed multi-pane steel-sash windows with warm-lit 3D interior alcoves!
    # =========================================================================
    # Solid eastern brick core starts at lx = 9.85 so lx in [7.56, 9.85] forms real 2.3 m deep gallery rooms!
    scope.box((17.92, 6.5, 5.75), (16.16, 6.2, 11.10), p["brick_main"])
    _brick_masonry_y(scope, p, 7.50, 26.0, 3.4, 3.85, 0.45, 11.30, rng, face_south=True, density=0.22)
    # West (-X) 3D brick wall split around true open 1F (Z=0.65..3.55) & 2F (Z=4.55..7.25) window bays (ly=4.95..8.05)
    _brick_masonry_x(scope, p, 7.48, 7.92, 3.40, 4.95, 0.45, 11.30, rng, face_east=False, density=0.28)
    _brick_masonry_x(scope, p, 7.48, 7.92, 8.05, 9.60, 0.45, 11.30, rng, face_east=False, density=0.28)
    _brick_masonry_x(scope, p, 7.48, 7.92, 4.95, 8.05, 0.45, 0.65, rng, face_east=False, density=0.26)
    _brick_masonry_x(scope, p, 7.48, 7.92, 4.95, 8.05, 3.55, 4.55, rng, face_east=False, density=0.28)
    _brick_masonry_x(scope, p, 7.48, 7.92, 4.95, 8.05, 7.25, 11.30, rng, face_east=False, density=0.26)
    scope.box((16.75, 6.5, 0.225), (18.54, 6.3, 0.45), p["plinth"])
    scope.box((16.75, 6.5, 11.42), (18.74, 6.5, 0.24), p["steel_dark"])

    # Warm-lit 1F & 2F gallery interior alcoves behind lx = 7.56 (visible on right foreground of Offset.png!)
    scope.box((8.72, 6.5, 0.50), (2.28, 3.40, 0.14), p["gal_concrete"])
    scope.box((8.72, 6.5, 4.05), (2.28, 3.40, 0.22), p["gal_concrete"])
    scope.box((8.72, 6.5, 7.42), (2.28, 3.40, 0.18), p["gal_white"])
    scope.box((9.78, 6.5, 4.00), (0.14, 3.40, 7.00), p["gal_white"])
    scope.box((8.72, 4.84, 4.00), (2.28, 0.14, 7.00), p["gal_warm_wall"])
    scope.box((8.72, 8.16, 4.00), (2.28, 0.14, 7.00), p["gal_warm_wall"])
    # Artworks, oak console & bright ceiling linear LED wash panels inside 1F & 2F corner alcoves
    scope.box((8.65, 6.5, 3.44), (0.34, 2.30, 0.05), p["gallery_wash"])
    scope.box((8.65, 6.5, 7.16), (0.34, 2.30, 0.05), p["gallery_wash"])
    scope.box((9.66, 6.5, 2.10), (0.06, 1.95, 1.38), p["canvas_gold"])
    scope.box((9.62, 6.5, 2.10), (0.03, 1.78, 1.22), p["canvas_red"])
    scope.box((9.66, 6.5, 5.85), (0.06, 1.95, 1.35), p["steel_black"])
    scope.box((9.62, 6.5, 5.85), (0.03, 1.80, 1.20), p["canvas_teal"])
    scope.box((8.85, 6.5, 0.96), (0.56, 1.70, 0.06), p["oak_wood"])

    # Hollow 4-bar steel-sash frames, soldier-brick sills (立砖出挑窗台), 3x2 muntins & 6-tone IGU glass at lx=7.56
    for wz0_c, wz1_c, f_off in ((0.65, 3.55, 0), (4.55, 7.25, 3)):
        w_h = wz1_c - wz0_c
        w_zc = 0.5 * (wz0_c + wz1_c)
        # Precast concrete lintel & projecting vertical soldier-brick sill
        scope.box((7.56, 6.5, wz1_c + 0.08), (0.28, 3.28, 0.14), p["conc_band"])
        scope.box((7.54, 6.5, wz0_c - 0.03), (0.26, 3.24, 0.06), p["conc_weathered"])
        for sb_idx in range(11):
            scope.box((7.44, 5.02 + sb_idx * 0.295, wz0_c - 0.10), (0.10, 0.13, 0.11), p["brick_dark"])
        # Hollow perimeter steel frame (jambs + head + sill — zero opaque plate blocking glass!)
        scope.box((7.54, 4.99, w_zc), (0.14, 0.08, w_h), p["steel_dark"])
        scope.box((7.54, 8.01, w_zc), (0.14, 0.08, w_h), p["steel_dark"])
        scope.box((7.54, 6.50, wz1_c - 0.04), (0.14, 3.06, 0.08), p["steel_dark"])
        scope.box((7.54, 6.50, wz0_c + 0.04), (0.14, 3.06, 0.08), p["steel_dark"])
        # 3 cols x 2 rows of proud thin steel muntins + individual 6-tone IGU transmissive panes
        col_ys = (5.03, 5.99, 6.99, 7.97)
        mid_z = wz0_c + 0.52 * w_h
        scope.box((7.52, 6.50, mid_z), (0.09, 2.94, 0.052), p["steel_black"])
        for ci_w in range(3):
            if ci_w > 0:
                scope.box((7.52, col_ys[ci_w], w_zc), (0.09, 0.052, w_h - 0.08), p["steel_black"])
            _quad_x(scope, 7.56, col_ys[ci_w] + 0.02, col_ys[ci_w + 1] - 0.02,
                    wz0_c + 0.08, mid_z - 0.025, p["igu_glass"][(ci_w + f_off) % 6], face_east=False)
            _quad_x(scope, 7.56, col_ys[ci_w] + 0.02, col_ys[ci_w + 1] - 0.02,
                    mid_z + 0.025, wz1_c - 0.08, p["igu_glass"][(ci_w + f_off + 2) % 6], face_east=False)

    # =========================================================================
    # 1B. FOREGROUND-RIGHT 2-STORY DARK-MULLIONED GLASS CREATIVE STUDIO (lx in [6.30, 24.5], ly in [9.6, 21.4])
    #     Full 5.6 m deep 1F & 2F occupied art/design studio + Glazed South Return Cheek (lx=6.46..7.50)!
    # =========================================================================
    scope.box((19.2, 15.5, 4.15), (10.6, 11.8, 8.30), p["brick_main"])  # rear eastern brick core
    # 1F floor slab, 2F floor slab with stairwell opening, exposed steel I-beams & roof deck
    scope.box((10.10, 15.5, 0.10), (7.20, 11.7, 0.20), p["gal_concrete"])
    scope.box((10.10, 13.4, 3.94), (7.20, 7.5, 0.24), p["gal_concrete"])   # 2F main floor (leaves stairwell y=17.2..21.1!)
    scope.box((12.35, 19.2, 3.94), (2.70, 4.1, 0.24), p["gal_concrete"])   # 2F landing east of stairwell
    scope.box((10.10, 15.5, 7.96), (7.20, 11.7, 0.26), p["interior_wall"])
    scope.box((13.68, 15.5, 4.08), (0.24, 11.6, 7.84), p["gal_white"])     # bright white gallery back wall!
    scope.box((10.10, 21.30, 4.08), (7.20, 0.22, 7.84), p["brick_dark"])
    # Interior south party wall starts at lx = 7.54 (behind 1A brick corner) so lx in [6.46, 7.50] is OPEN GLASS!
    scope.box((10.62, 9.68, 4.08), (6.16, 0.22, 7.84), p["gal_warm_wall"])

    # Exposed dark-steel ceiling I-beams spanning X across 1F & 2F studio ceilings + wide warm LED wall-wash panels
    for bm_y in (11.6, 14.2, 16.8, 19.4):
        scope.box((10.05, bm_y, 3.74), (6.90, 0.16, 0.22), p["steel_black"])
        scope.box((10.05, bm_y, 7.72), (6.90, 0.16, 0.22), p["steel_black"])
    scope.box((12.60, 15.4, 3.78), (0.42, 9.20, 0.05), p["gallery_wash"])
    scope.box((12.60, 15.4, 7.76), (0.42, 9.20, 0.05), p["gallery_wash"])

    # Suspended warm linear LED pendant luminaire rafts & black track-light spotlights (emit=1.68..1.95)
    for iz_ceil in (3.44, 7.42):
        for py_raf in (12.8, 16.2):
            scope.box((8.85, py_raf, iz_ceil), (0.22, 2.45, 0.07), p["steel_black"])
            scope.box((8.85, py_raf, iz_ceil - 0.045), (0.16, 2.35, 0.03), p["pendant_glow"])
            for dy_rod in (-1.0, 1.0):
                scope.cylinder((8.85, py_raf + dy_rod, iz_ceil + 0.04),
                               (8.85, py_raf + dy_rod, iz_ceil + 0.36), 0.010, p["steel_dark"], segments=6)
        _track_spotlight_bar(scope, p, 11.4, 10.6, 11.4, 20.2, iz_ceil + 0.14, n_spots=5, aim_dz=-0.26, aim_dy=0.0)

    # Open-riser black-steel & oak-tread internal staircase climbing 1F -> 2F (ly=17.0..20.6, lx=7.6..9.6)!
    n_steps = 13
    for st in range(n_steps):
        frac = (st + 0.5) / n_steps
        sy_st = 17.05 + frac * 3.35
        sz_st = 0.22 + frac * 3.72
        scope.box((8.55, sy_st, sz_st), (1.28, 0.30, 0.055), p["oak_wood"])
    # Twin diagonal black steel stringers + handrail + vertical balusters
    for sx_str in (7.94, 9.16):
        scope.beam((sx_str, 16.95, 0.20), (sx_str, 20.50, 3.94), 0.07, 0.16, p["steel_black"])
    scope.beam((7.92, 16.95, 1.12), (7.92, 20.50, 4.86), 0.042, 0.042, p["steel_black"])
    for bal in range(8):
        bf = (bal + 0.5) / 8.0
        scope.cylinder((7.92, 16.95 + bf * 3.55, 0.22 + bf * 3.72),
                       (7.92, 16.95 + bf * 3.55, 1.12 + bf * 3.72), 0.014, p["steel_dark"], segments=6)
    # 2F mezzanine steel guardrail overlooking stairwell
    scope.beam((9.20, 17.15, 4.92), (11.00, 17.15, 4.92), 0.04, 0.04, p["steel_black"])

    # 1F Occupied Studio Furniture: Long oak design worktable + 6 chairs + monitors + books + easel + sculpture + ficus!
    scope.box((9.25, 13.30, 0.92), (1.45, 3.60, 0.07), p["oak_wood"])
    for lx_t in (8.62, 9.88):
        for ly_t in (11.75, 14.85):
            scope.box((lx_t, ly_t, 0.54), (0.07, 0.07, 0.72), p["steel_black"])
    # Dual studio monitors & open art monographs on 1F worktable
    for my_mon in (12.45, 13.85):
        scope.box((9.35, my_mon, 1.18), (0.06, 0.62, 0.38), p["steel_black"])
        scope.box((9.31, my_mon, 1.18), (0.02, 0.56, 0.33), p["gallery_wash"])
        scope.box((8.95, my_mon + 0.35, 0.97), (0.34, 0.44, 0.04), p["board_red"])
    # 6 Studio chairs around the 1F oak worktable
    for ch_x, sgn_ch in ((8.22, 1.0), (10.28, -1.0)):
        for ch_y in (12.1, 13.3, 14.5):
            scope.box((ch_x, ch_y, 0.62), (0.44, 0.44, 0.05), p["walnut_wood"])
            scope.box((ch_x - sgn_ch * 0.20, ch_y, 0.86), (0.05, 0.44, 0.44), p["walnut_wood"])
            scope.box((ch_x, ch_y, 0.39), (0.06, 0.06, 0.42), p["steel_black"])
    # Wooden artist easel + canvas near front-south studio window (lx=7.75, ly=10.85)
    scope.beam((7.55, 10.65, 0.20), (7.85, 10.85, 1.95), 0.045, 0.045, p["oak_wood"])
    scope.beam((7.55, 11.05, 0.20), (7.85, 10.85, 1.95), 0.045, 0.045, p["oak_wood"])
    scope.beam((8.15, 10.85, 0.20), (7.85, 10.85, 1.95), 0.045, 0.045, p["oak_wood"])
    scope.box((7.68, 10.85, 1.32), (0.06, 0.92, 1.15), p["gal_white"])
    scope.box((7.64, 10.85, 1.32), (0.03, 0.78, 0.98), p["canvas_teal"])
    # Indoor ceramic pot + multi-leaf ficus plant at (7.55, 16.15)
    scope.cylinder((7.55, 16.15, 0.20), (7.55, 16.15, 0.68), 0.24, p["plant_pot"], segments=14, r2=0.29)
    for lf_i in range(9):
        la = lf_i * (2.0 * math.pi / 9.0)
        scope.beam((7.55, 16.15, 0.64),
                   (7.55 + 0.38 * math.cos(la), 16.15 + 0.38 * math.sin(la), 1.15 + 0.18 * (lf_i % 3)),
                   0.18, 0.03, p["plant_leaf"])

    # Large yellow-framed & black-framed contemporary artworks on 1F & 2F bright gallery back walls (art798_ref_01)!
    art_specs = (
        (13.52, 11.8, 2.05, 2.10, 1.55, "canvas_red", "canvas_gold"),
        (13.52, 15.2, 2.05, 2.40, 1.60, "canvas_blue", "steel_black"),
        (13.52, 18.6, 2.05, 1.85, 1.45, "canvas_gold", "canvas_gold"),
        (13.52, 12.0, 5.85, 2.35, 1.65, "canvas_teal", "canvas_gold"),
        (13.52, 15.6, 5.85, 2.50, 1.70, "board_ochre", "canvas_gold"),
        (13.52, 19.0, 5.85, 1.90, 1.50, "canvas_red", "steel_black"),
    )
    for ax, ay, az, aw, ah, amat, fmat in art_specs:
        scope.box((ax, ay, az), (0.07, aw + 0.16, ah + 0.16), p[fmat])
        scope.box((ax - 0.04, ay, az), (0.04, aw, ah), p[amat])
    # 2F Gallery low square coffee table, dark charcoal cube ottomans & white sculpture plinth (art798_ref_01!)
    scope.box((9.20, 12.10, 4.56), (0.58, 0.58, 0.96), p["gal_white"])
    scope.cylinder((9.20, 12.10, 5.04), (9.20, 12.10, 5.74), 0.15, p["board_ochre"], segments=16, r2=0.06)
    scope.box((9.45, 14.90, 4.38), (1.15, 1.15, 0.07), p["oak_wood"])
    scope.box((9.45, 14.90, 4.20), (0.85, 0.85, 0.30), p["steel_black"])
    for ox_ot, oy_ot in ((8.45, 14.40), (8.45, 15.40), (10.45, 14.40), (10.45, 15.40)):
        scope.box((ox_ot, oy_ot, 4.28), (0.46, 0.46, 0.44), p["sign_charcoal"])

    # Exterior 6-Bay x 4-Tier Shimmering Multi-Tint Glass Curtain Wall (lx = 6.46, zero coplanar planes!)
    n_mull = 6
    y_cw0, y_cw1 = 9.75, 21.22
    cw_span = (y_cw1 - y_cw0) / n_mull
    tier_zs = ((0.20, 1.33), (1.37, 2.63), (2.67, 3.78), (4.06, 5.28), (5.32, 6.53), (6.57, 7.72))
    for m in range(n_mull):
        ya = y_cw0 + m * cw_span + 0.045
        yb = y_cw0 + (m + 1) * cw_span - 0.045
        for t_idx, (za_t, zb_t) in enumerate(tier_zs):
            g_mat = p["igu_glass"][(m * 2 + t_idx) % 6]
            _quad_x(scope, 6.46, ya, yb, za_t, zb_t, g_mat, face_east=False)
        # Randomized partial cream-linen roller blind drops inside selected 2F bays (recessed at lx=6.66!)
        if m in (0, 2, 4):
            drop_h = (1.05, 0.72, 1.38)[m // 2]
            _quad_x(scope, 6.66, ya + 0.04, yb - 0.04, 7.70 - drop_h, 7.70, p["linen_blind"], face_east=False)
            scope.box((6.66, 0.5 * (ya + yb), 7.69 - drop_h), (0.04, yb - ya - 0.06, 0.035), p["alu_brushed"])

    # Projecting dark steel I-beam spandrel, overhanging fascia cornice & vertical/horizontal mullions
    scope.box((6.38, 15.5, 3.92), (0.26, 11.76, 0.30), p["steel_black"])
    scope.box((6.22, 15.5, 8.02), (0.60, 11.98, 0.36), p["steel_black"])
    scope.box((6.40, 15.5, 0.14), (0.22, 11.76, 0.16), p["plinth"])
    for m in range(n_mull + 1):
        my = y_cw0 + cw_span * m
        scope.box((6.37, my, 4.05), (0.22, 0.088, 7.76), p["steel_black"])
    for tz in (1.35, 2.65, 5.30, 6.55):
        scope.box((6.41, 15.5, tz), (0.13, 11.50, 0.055), p["steel_dark"])

    # Glazed South Return Cheek of 2-Story Glass Studio (lx in [6.46, 7.50], ly = 9.68) — Offset sees straight inside!
    scope.box((7.46, 9.68, 4.05), (0.12, 0.18, 7.76), p["steel_black"])
    scope.box((6.95, 9.66, 3.92), (1.16, 0.24, 0.30), p["steel_black"])
    scope.box((6.92, 9.64, 8.02), (1.28, 0.36, 0.36), p["steel_black"])
    scope.box((6.95, 9.68, 0.14), (1.12, 0.18, 0.16), p["plinth"])
    for tz in (1.35, 2.65, 5.30, 6.55):
        scope.box((6.95, 9.67, tz), (1.06, 0.11, 0.055), p["steel_dark"])
    for t_idx, (za_t, zb_t) in enumerate(tier_zs):
        _quad_y(scope, 6.49, 7.41, 9.68, za_t, zb_t, p["igu_glass"][(t_idx + 1) % 6], face_south=True)

    # =========================================================================
    # 2. MID-ALLEY 2-STORY 3D-BRICK GALLERY & CAFE WING (lx in [6.65, 26.5], ly in [22.2, 68.5])
    # =========================================================================
    scope.box((16.6, 45.35, 3.98), (19.8, 46.3, 7.96), p["brick_main"])
    scope.box((16.6, 45.35, 0.15), (19.9, 46.4, 0.30), p["plinth"])
    # Corbelled brick dentil cornice + precast coping + pitched industrial roof
    for dy_dent in range(23, 68):
        scope.box((6.56, dy_dent + 0.3, 7.68), (0.16, 0.24, 0.16), p["brick_kiln"])
    scope.box((16.5, 45.35, 7.88), (20.1, 46.5, 0.24), p["conc_weathered"])
    scope.quad((6.50, 22.15, 7.98), (6.50, 68.55, 7.98), (16.5, 68.55, 8.85), (16.5, 22.15, 8.85), p["roof_felt"])

    # Occupied 1F & 2F gallery/cafe interior corridor behind mid-alley windows (lx in [6.9, 10.6])
    scope.box((8.80, 45.35, 3.95), (3.6, 45.0, 0.22), p["gal_concrete"])
    scope.box((10.55, 45.35, 4.00), (0.20, 45.0, 7.60), p["gal_warm_wall"])

    # Projecting 1F concrete/brick gallery porch canopy (lx in [5.88, 6.68], ly in [23.2, 37.5])
    scope.box((6.28, 30.35, 3.48), (0.84, 14.3, 0.24), p["conc_weathered"])
    scope.box((5.92, 30.35, 3.56), (0.14, 14.35, 0.14), p["steel_dark"])
    scope.box((6.30, 30.35, 3.34), (0.48, 13.6, 0.04), p["pendant_glow"])
    for py_col in (23.6, 28.1, 32.6, 37.1):
        _brick_masonry_x(scope, p, 5.92, 6.28, py_col - 0.19, py_col + 0.19, 0.16, 3.36, rng,
                         face_east=False, density=0.50)

    for b in range(10):
        by = 24.4 + b * 4.45
        by0_p = by - 2.22
        # True 3D running-bond brick pilaster & spandrel wall around windows!
        _brick_masonry_x(scope, p, 6.50, 6.68, by0_p, by0_p + 0.36, 0.45, 7.62, rng,
                         face_east=False, density=0.22)
        _brick_masonry_x(scope, p, 6.62, 6.72, by - 1.85, by + 1.85, 3.24, 4.46, rng,
                         face_east=False, density=0.20)
        _brick_masonry_x(scope, p, 6.62, 6.72, by - 1.85, by + 1.85, 6.58, 7.62, rng,
                         face_east=False, density=0.18)

        # 2F recessed 3-col x 2-row steel-sash studio window + soldier-brick sill (立砖出挑窗台)
        scope.box((6.59, by, 5.55), (0.14, 2.38, 2.06), p["steel_dark"])
        scope.box((6.53, by, 4.49), (0.24, 2.54, 0.08), p["conc_weathered"])
        for sb_k in range(9):
            scope.box((6.47, by - 1.08 + sb_k * 0.27, 4.40), (0.09, 0.12, 0.11), p["brick_dark"])
        scope.box((6.54, by, 6.64), (0.22, 2.52, 0.12), p["conc_band"])
        for ck in range(3):
            ya_w = by - 1.10 + ck * 0.75
            yb_w = ya_w + 0.69
            _quad_x(scope, 6.56, ya_w, yb_w, 4.58, 5.52, p["igu_glass"][(b + ck) % 6], face_east=False)
            _quad_x(scope, 6.56, ya_w, yb_w, 5.58, 6.50, p["igu_glass"][(b + ck + 2) % 6], face_east=False)
        for ck in (1, 2):
            scope.box((6.52, by - 1.10 + ck * 0.735, 5.55), (0.08, 0.048, 1.94), p["steel_black"])
        scope.box((6.52, by, 5.55), (0.08, 2.24, 0.048), p["steel_black"])
        scope.box((8.40, by, 7.15), (0.16, 1.65, 0.05), p["pendant_glow"])
        if b % 3 == 1:
            _quad_x(scope, 6.74, by - 1.05, by + 1.05, 5.75, 6.48, p["linen_blind"], face_east=False)

        # 1F transmissive gallery/cafe shopfront window + occupied interior table/artwork/pendant
        scope.box((6.59, by, 1.78), (0.14, 2.18, 2.86), p["steel_dark"])
        _quad_x(scope, 6.56, by - 1.00, by - 0.03, 0.38, 3.14, p["igu_glass"][(b + 1) % 6], face_east=False)
        _quad_x(scope, 6.56, by + 0.03, by + 1.00, 0.38, 3.14, p["igu_glass"][(b + 4) % 6], face_east=False)
        scope.box((6.52, by, 1.78), (0.08, 0.055, 2.78), p["steel_black"])
        # Interior cafe table, warm pendant lamp & framed gallery painting inside 1F window!
        scope.box((8.10, by, 0.90), (0.75, 0.85, 0.05), p["oak_wood"])
        scope.cylinder((8.10, by, 0.20), (8.10, by, 0.88), 0.05, p["steel_black"], segments=8)
        scope.cylinder((8.10, by, 2.55), (8.10, by, 2.35), 0.16, p["pendant_glow"], segments=12, r2=0.22)
        scope.box((10.38, by, 1.85), (0.06, 1.55, 1.25),
                  p[("canvas_gold", "canvas_red", "canvas_blue", "canvas_teal")[b % 4]])

    # Projecting gallery blade banners + 3D West-facing gallery typography (local_yaw=-pi/2, zero mirroring!)
    blade_specs = (
        (47.5, 4.35, "banner_lime", "steel_black", "ART"),
        (52.8, 3.95, "board_white", "board_red", "画廊"),
        (61.2, 4.20, "board_red", "sign_white", "798"),
    )
    for by_bl, bz_bl, bg_k, fg_k, txt_bl in blade_specs:
        scope.box((6.12, by_bl, bz_bl), (0.94, 0.12, 2.25), p[bg_k])
        scope.box((6.55, by_bl, bz_bl + 0.85), (0.30, 0.06, 0.06), p["steel_black"])
        scope.box((6.55, by_bl, bz_bl - 0.85), (0.30, 0.06, 0.06), p["steel_black"])
        scope.text_3d(txt_bl, (6.10, by_bl - 0.08, bz_bl), 0.40, p[fg_k],
                      local_yaw=0.0, max_width=0.75, bold=True, depth=0.03)

    # =========================================================================
    # 3. UPPER ALLEY 4-SIDED INDUSTRIAL HALLS WITH SAWTOOTH SKYLIGHT ROOFS (ly in [70.5, 213.2])
    # =========================================================================
    upper_east = (
        (70.5, 116.0, 6.55, 29.0, 9.30, "brick_grey", "conc_band", 501),
        (118.5, 168.0, 6.50, 30.5, 10.75, "brick_main", "conc_weathered", 502),
        (170.5, 213.2, 6.60, 32.0, 12.10, "conc_cream", "brick_dark", 503),
    )
    for y0, y1, x0, x1, h, wall_k, trim_k, sd in upper_east:
        _context_industrial_block(scope, p, x0, x1, y0, y1, h, wall_k, trim_k, seed=sd, sawtooth=True)

    upper_west = (
        (98.5, 149.0, -25.5, -4.25, 10.45, "brick_main", "conc_band", 511),
        (151.5, 213.2, -26.5, -4.35, 13.80, "brick_grey", "conc_weathered", 512),
    )
    for y0, y1, x0, x1, h, wall_k, trim_k, sd in upper_west:
        _context_industrial_block(scope, p, x0, x1, y0, y1, h, wall_k, trim_k, seed=sd, sawtooth=True)


def _context_industrial_block(scope, p, x0, x1, y0, y1, h, wall_key, trim_key, seed=0, sawtooth=False):
    """4-sided zgc-grade 798 industrial hall with steel-sash muntins, 6-tone glass, blinds & sawtooth roof."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_key])
    scope.box((cx, cy, 0.18), (w + 0.22, d + 0.22, 0.36), p["plinth"])
    scope.box((cx, cy, h + 0.16), (w + 0.38, d + 0.38, 0.32), p[trim_key])
    scope.box((cx, cy, h + 0.44), (w - 0.16, d - 0.16, 0.26), p[wall_key])

    # Rooftop Bauhaus North-light sawtooth skylights OR louvered mechanical HVAC penthouse
    if sawtooth and d >= 24.0:
        n_teeth = min(6, max(3, int(d // 9.5)))
        t_span = (d - 4.0) / n_teeth
        sw = w * 0.72
        for ti in range(n_teeth):
            ty0 = y0 + 2.0 + ti * t_span
            ty1 = ty0 + 0.88 * t_span
            tz_pk = h + 2.05
            # Sloped south roof deck + vertical north skylight glass + gable cheeks
            scope.quad((cx - 0.5 * sw, ty0, h + 0.50), (cx + 0.5 * sw, ty0, h + 0.50),
                       (cx + 0.5 * sw, ty1, tz_pk), (cx - 0.5 * sw, ty1, tz_pk), p["roof_felt"])
            _quad_y(scope, cx - 0.5 * sw, cx + 0.5 * sw, ty1, h + 0.50, tz_pk,
                    p["facade_glass"][ti % 6], face_south=False)
            for sx_g in (-1.0, 1.0):
                gx_t = cx + sx_g * 0.5 * sw
                pts_tri = ((gx_t, ty0, h + 0.50), (gx_t, ty1, h + 0.50), (gx_t, ty1, tz_pk))
                scope.poly3d(pts_tri if sx_g > 0 else tuple(reversed(pts_tri)), p[wall_key])
    else:
        pw, pd = min(9.5, w * 0.38), min(8.5, d * 0.34)
        px_c, py_c = cx + 0.12 * w, cy + 0.08 * d
        scope.box((px_c, py_c, h + 1.25), (pw, pd, 1.65), p["brick_grey_lt"])
        scope.box((px_c, py_c, h + 2.14), (pw + 0.24, pd + 0.24, 0.14), p["conc_weathered"])
        for lv in range(4):
            scope.box((px_c, py_c - 0.5 * pd - 0.04, h + 0.78 + lv * 0.30),
                      (pw * 0.65, 0.08, 0.09), p["steel_dark"])

    n_fl = max(2, int(h // 3.65))

    # Full 4-sided fenestration: South (-Y), North (+Y), West (-X), East (+X)
    n_bx = max(3, int(w // 4.8))
    step_x = w / n_bx
    for face_south, fy, sgn in ((True, y0, -1.0), (False, y1, 1.0)):
        for k in range(n_bx):
            wx = x0 + (k + 0.5) * step_x
            scope.box((wx - 0.5 * step_x, fy + sgn * 0.08, 0.5 * h), (0.28, 0.16, h), p[trim_key])
            for fl in range(n_fl):
                wz0 = 0.92 + fl * 3.60
                if wz0 + 2.05 < h - 0.35:
                    ww = step_x * 0.64
                    scope.box((wx, fy + sgn * 0.05, wz0 + 0.98), (ww + 0.12, 0.10, 1.98), p["steel_dark"])
                    scope.box((wx, fy + sgn * 0.09, wz0 - 0.04), (ww + 0.26, 0.18, 0.11), p["conc_weathered"])
                    scope.box((wx, fy + sgn * 0.08, wz0 + 2.02), (ww + 0.24, 0.16, 0.12), p[trim_key])
                    tint = p["facade_glass"][(k + fl + rng.randrange(3)) % 6]
                    if rng.random() < 0.22:
                        drop = rng.uniform(0.45, 0.95)
                        _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn * 0.11,
                                wz0 + 0.04, wz0 + 1.92 - drop, tint, face_south=face_south)
                        _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn * 0.115,
                                wz0 + 1.92 - drop, wz0 + 1.92, p["linen_blind"], face_south=face_south)
                    else:
                        _quad_y(scope, wx - 0.5 * ww, wx + 0.5 * ww, fy + sgn * 0.11,
                                wz0 + 0.04, wz0 + 1.92, tint, face_south=face_south)
                    # Steel muntin cross
                    scope.box((wx, fy + sgn * 0.12, wz0 + 0.98), (0.05, 0.04, 1.88), p["steel_black"])
                    scope.box((wx, fy + sgn * 0.12, wz0 + 0.98), (ww, 0.04, 0.05), p["steel_black"])

    n_by = max(3, int(d // 5.0))
    step_y = d / n_by
    for face_east, fx, sgn in ((False, x0, -1.0), (True, x1, 1.0)):
        for k in range(n_by):
            wy = y0 + (k + 0.5) * step_y
            scope.box((fx + sgn * 0.08, wy - 0.5 * step_y, 0.5 * h), (0.16, 0.28, h), p[trim_key])
            for fl in range(n_fl):
                wz0 = 0.92 + fl * 3.60
                if wz0 + 2.05 < h - 0.35:
                    ww = step_y * 0.64
                    scope.box((fx + sgn * 0.05, wy, wz0 + 0.98), (0.10, ww + 0.12, 1.98), p["steel_dark"])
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


def _build_district_context(root, p):
    """Surrounding 798 industrial skyline & horizon-closing buildings strictly inside safe bounds.

    Safe local bounds: lx in [-168.0, +92.0], ly in [-70.0, +226.0].
    All vertices here stay inside lx in [-142.0, +90.4], ly in [-63.0, +225.2].
    """
    scope = root

    # 1. North Alley T-Junction Termination Building (ly in [215.2, 224.8], closing the 215m alley horizon!)
    _context_industrial_block(
        scope, p, -34.0, 38.0, 215.2, 224.8, 17.8, "conc_cream", "conc_weathered", seed=401, sawtooth=False
    )

    # 2. West 798 Industrial Hall Cluster & 32-Segment Banded 1950s Brick Smokestack
    west_blocks = (
        (-102.0, -68.0, 16.5, 62.0, 11.8, "brick_main", "conc_band", True),
        (-140.0, -106.0, 15.0, 68.0, 13.4, "brick_grey", "conc_weathered", True),
        (-98.0, -54.0, 72.0, 128.0, 10.6, "brick_salmon", "conc_band", True),
        (-138.0, -102.0, 78.0, 146.0, 15.2, "conc_cream", "brick_dark", False),
        (-92.0, -34.0, 138.0, 198.0, 12.6, "brick_grey", "conc_weathered", True),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk, st) in enumerate(west_blocks):
        _context_industrial_block(scope, p, x0, x1, y0, y1, h, wk, tk, seed=410 + idx, sawtooth=st)

    # 32-segment weathered 1950s red-brick factory smokestack with tension bands & caged iron ladder!
    cx_s, cy_s = -78.0, 104.0
    scope.cylinder((cx_s, cy_s, 0.0), (cx_s, cy_s, 4.6), 2.38, p["brick_dark"], segments=32, r2=2.16)
    scope.cylinder((cx_s, cy_s, 4.6), (cx_s, cy_s, 26.4), 2.14, p["brick_main"], segments=32, r2=1.18)
    scope.cylinder((cx_s, cy_s, 26.2), (cx_s, cy_s, 26.9), 1.32, p["brick_kiln"], segments=32, r2=1.24)
    for ring_z in (8.0, 12.0, 16.0, 20.0, 24.0):
        rr = 2.14 - (2.14 - 1.18) * ((ring_z - 4.6) / 21.8) + 0.06
        scope.cylinder((cx_s, cy_s, ring_z - 0.10), (cx_s, cy_s, ring_z + 0.10), rr, p["steel_rust"], segments=32)
    # Iron climbing ladder + safety hoops on south side of smokestack
    for rail_dx in (-0.22, 0.22):
        scope.beam((cx_s + rail_dx, cy_s - 2.22, 3.0), (cx_s + rail_dx, cy_s - 1.28, 26.2),
                   0.04, 0.04, p["steel_rust"])
    for hz_l in range(6, 26, 2):
        ry_l = cy_s - (2.14 - (2.14 - 1.18) * ((hz_l - 4.6) / 21.8)) - 0.32
        scope.cylinder((cx_s, ry_l, hz_l - 0.03), (cx_s, ry_l, hz_l + 0.03), 0.36, p["steel_rust"], segments=14)

    # 3. East 798 Studio & Factory Context (lx in [+32.0, +90.0], strictly <= +92.0!)
    east_blocks = (
        (32.0, 62.0, 4.0, 46.0, 11.2, "brick_main", "conc_weathered", True),
        (65.0, 89.8, 4.5, 56.0, 14.2, "brick_grey", "conc_band", False),
        (33.0, 66.0, 52.0, 106.0, 10.4, "brick_terracotta", "conc_band", True),
        (68.5, 89.8, 64.0, 132.0, 15.8, "conc_cream", "conc_weathered", False),
        (35.0, 88.0, 114.0, 182.0, 13.0, "brick_grey", "brick_dark", True),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk, st) in enumerate(east_blocks):
        _context_industrial_block(scope, p, x0, x1, y0, y1, h, wk, tk, seed=430 + idx, sawtooth=st)

    # 4. South Opposite-Street 798 Galleries across 706 North 1st St (ly in [-62.0, -16.5])
    south_blocks = (
        (-132.0, -78.0, -58.0, -16.8, 10.8, "brick_grey", "conc_weathered", False),
        (-73.0, -26.0, -56.0, -16.5, 9.6, "brick_main", "conc_band", True),
        (-21.0, 26.0, -60.0, -16.5, 11.2, "brick_terracotta", "conc_weathered", True),
        (31.0, 86.0, -62.0, -16.8, 12.4, "brick_grey", "conc_band", False),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk, st) in enumerate(south_blocks):
        _context_industrial_block(scope, p, x0, x1, y0, y1, h, wk, tk, seed=450 + idx, sawtooth=st)


def build_landmark(ir, root):
    """Build all Wave-2 GTA-grade C01 art798 landmark and industrial context architecture."""
    p = _palette(ir)
    _build_enjoy_art_museum(root, p)
    _build_west_monolith_and_annex(root, p)
    _build_east_alley_frontage(root, p)
    _build_district_context(root, p)
