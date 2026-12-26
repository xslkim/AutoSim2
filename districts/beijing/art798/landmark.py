"""798 Art Zone — 706 North 1st St Bauhaus Red-Brick Factory & Gallery Alley Landmarks.

Implements Enjoy Art Museum (悦·美术馆) shallow segmental-arch red-brick gable,
two light horizontal concrete tie-bands meeting 3D perforated brick screens (镂空砖墙),
recessed glass entrance with swung steel grille gate, west exhibition monolith (智象),
east alley vitrine portals & continuous steel-sash long windows (侧墙长窗), east alley
brick/glass gallery studios, and surrounding 798 industrial context buildings.

All geometry stays strictly inside lx in [-150.0, +92.0], ly in [-70.0, +228.0].
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.78, metal=0.0, emit=0.0):
        return ir.mat(
            f"ART798_LM_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Weathered 1950s Beijing factory red & grey brickwork
        "brick_main": make("brick_main", "#9b4d3b", rough=0.83),
        "brick_warm": make("brick_warm", "#b35f49", rough=0.81),
        "brick_terracotta": make("brick_terracotta", "#a7543f", rough=0.82),
        "brick_dark": make("brick_dark", "#743729", rough=0.86),
        "brick_deep": make("brick_deep", "#5c2c21", rough=0.88),
        "brick_efflor": make("brick_efflor", "#ad8c7c", rough=0.85),
        "brick_grey": make("brick_grey", "#7d7973", rough=0.84),
        "brick_grey_lt": make("brick_grey_lt", "#949088", rough=0.82),
        "mortar": make("mortar", "#b8b0a3", rough=0.83),
        # Precast & cast-in-place concrete bands, copings, plinths
        "conc_band": make("conc_band", "#cfc9be", rough=0.74),
        "conc_weathered": make("conc_weathered", "#a8a196", rough=0.80),
        "conc_cream": make("conc_cream", "#c8c0b1", rough=0.77),
        "plinth": make("plinth", "#5e5c58", rough=0.82),
        "roof_felt": make("roof_felt", "#454442", rough=0.85),
        "roof_rib": make("roof_rib", "#5b5956", "metal", rough=0.52, metal=0.35),
        # Architectural steelwork, pipes, white vitrine portals & AC units
        "steel_dark": make("steel_dark", "#2b2f34", "metal", rough=0.43, metal=0.56),
        "steel_black": make("steel_black", "#1f2226", "metal", rough=0.40, metal=0.52),
        "steel_rust": make("steel_rust", "#543f36", "metal", rough=0.58, metal=0.42),
        "galv": make("galv_pipe", "#9da2a6", "metal", rough=0.36, metal=0.68),
        "frame_white": make("frame_white", "#ecebe6", "paint", rough=0.27, metal=0.05),
        "ac_body": make("ac_body", "#dedcd5", "paint", rough=0.34, metal=0.08),
        # 3D Signage & Exhibition graphics (matte canvas on monolith avoids clearcoat sky washout)
        "sign_white": make("sign_white", "#f2f0ea", "paint", rough=0.26, metal=0.06),
        "sign_charcoal": make("sign_charcoal", "#22252a", "metal", rough=0.32, metal=0.45),
        "sign_rim": make("sign_rim", "#e6e0d4", "plain", rough=0.56, metal=0.0),
        "sign_shadow": make("sign_shadow", "#1d2024", "metal", rough=0.38, metal=0.35),
        "board_white": make("board_white", "#ebe8e1", "plain", rough=0.70),
        "board_red": make("board_red", "#9e1c20", "plain", rough=0.72),
        "board_ochre": make("board_ochre", "#cc731d", "plain", rough=0.72),
        "text_crimson": make("text_crimson", "#5c1215", "plain", rough=0.66),
        "banner_magenta": make("banner_magenta", "#8e2764", rough=0.50),
        "banner_pink": make("banner_pink", "#da6b9b", rough=0.44),
        "banner_coral": make("banner_coral", "#efa3c0", rough=0.40),
        "banner_lime": make("banner_lime", "#b7c445", rough=0.46),
        # Glazing & deep recessed interior rooms (never coplanar with opaque walls)
        "glass_clear": make("glass_clear", "#8ca4ad", "glass", rough=0.09, metal=0.04),
        "glass_studio": make("glass_studio", "#6e858f", "glass", rough=0.10, metal=0.06),
        "interior_dark": make("interior_dark", "#171a1f", rough=0.84),
        "interior_wall": make("interior_wall", "#383633", rough=0.79),
        "interior_light_wall": make("interior_light_wall", "#8a8984", rough=0.74),
        "interior_floor": make("interior_floor", "#494845", rough=0.68),
        "interior_glow": make("interior_glow", "#eadec8", rough=0.42, emit=0.55),
    }
    p["facade_glass"] = [
        make(f"fglass_{i}", col, "facade_glass", rough=0.14 + 0.015 * i, metal=0.34)
        for i, col in enumerate(("#3e4d57", "#485964", "#394750", "#51636e"))
    ]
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


def _brick_wall_y(scope, p, x0, x1, y0, y1, z0, z1, rng, course_step=0.26):
    """Solid weathered red-brick wall block with mortar-course reliefs & multi-tone brick patchwork."""
    w = x1 - x0
    d = y1 - y0
    h = z1 - z0
    if w <= 0.01 or d <= 0.01 or h <= 0.01:
        return
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    scope.box((cx, cy, 0.5 * (z0 + z1)), (w, d, h), p["brick_main"])
    tones = (
        p["brick_warm"],
        p["brick_dark"],
        p["brick_terracotta"],
        p["brick_deep"],
        p["brick_efflor"],
    )
    # Continuous subtle horizontal mortar-course shadow reliefs every ~4 brick courses
    zc = z0 + 0.24
    row_i = 0
    while zc < z1 - 0.10:
        if row_i % 2 == 0:
            scope.box(
                (cx, y0 - 0.006, zc),
                (w - 0.03, 0.012, 0.022),
                p["mortar"] if row_i % 6 == 0 else p["brick_dark"],
            )
        # Scattered individual weathered brick clusters along this course band
        n_patches = max(2, int(w / 1.45))
        for k in range(n_patches):
            if rng.random() < 0.72:
                pw = min(w - 0.08, rng.uniform(0.36, 1.35))
                px = rng.uniform(x0 + 0.5 * pw + 0.02, x1 - 0.5 * pw - 0.02)
                ph = rng.uniform(0.075, 0.145)
                pz = min(z1 - 0.08, max(z0 + 0.08, zc + rng.uniform(-0.08, 0.08)))
                t_mat = tones[rng.randrange(len(tones))]
                if t_mat == p["brick_efflor"] and rng.random() < 0.65:
                    t_mat = p["brick_warm"]
                scope.box((px, y0 - 0.010, pz), (pw, 0.020, ph), t_mat)
        zc += course_step
        row_i += 1


def _perforated_brick_screen_south(scope, p, x0, x1, y_front, z0, z1, seed=10):
    """Real 3D Flemish-honeycomb perforated red-brick screen (镂空砖墙) backed by dark cavity."""
    rng = Random(seed)
    w = x1 - x0
    h = z1 - z0
    cx = 0.5 * (x0 + x1)
    cz = 0.5 * (z0 + z1)

    # Recessed dark shadow cavity behind the perforated screen (never coplanar)
    cav_y0 = y_front + 0.36
    cav_y1 = y_front + 1.45
    scope.box((cx, cav_y1, cz), (w + 0.18, 0.12, h + 0.12), p["interior_dark"])
    scope.box((x0 - 0.06, 0.5 * (cav_y0 + cav_y1), cz), (0.12, cav_y1 - cav_y0, h + 0.12), p["interior_dark"])
    scope.box((x1 + 0.06, 0.5 * (cav_y0 + cav_y1), cz), (0.12, cav_y1 - cav_y0, h + 0.12), p["interior_dark"])
    scope.box((cx, 0.5 * (cav_y0 + cav_y1), z0 - 0.05), (w + 0.18, cav_y1 - cav_y0, 0.10), p["interior_dark"])
    scope.box((cx, 0.5 * (cav_y0 + cav_y1), z1 + 0.05), (w + 0.18, cav_y1 - cav_y0, 0.10), p["interior_dark"])

    # Inner recessed steel mullions inside the shadow gap for realistic industrial depth
    n_inner = max(2, int(round(w / 1.15)))
    for k in range(1, n_inner):
        mx = x0 + w * k / n_inner
        scope.box((mx, y_front + 0.42, cz), (0.055, 0.08, h), p["steel_black"])

    # 3D staggered brick courses with recessed mortar beds
    course_h = 0.132
    brick_h = 0.104
    brick_w = 0.235
    brick_d = 0.195
    pitch_x = 0.365
    tones = (p["brick_main"], p["brick_warm"], p["brick_dark"], p["brick_main"])

    n_courses = max(2, int(math.floor(h / course_h)))
    actual_step = h / n_courses
    for row in range(n_courses):
        zc = z0 + (row + 0.5) * actual_step
        # Thin mortar bed under row
        if row > 0:
            scope.box(
                (cx, y_front + 0.12, z0 + row * actual_step),
                (w - 0.02, 0.13, 0.024),
                p["mortar"],
            )
        offset = 0.5 * pitch_x if (row % 2 == 1) else 0.0
        bx = x0 + 0.14 + offset
        while bx - 0.5 * brick_w < x1 - 0.03:
            left = max(x0 + 0.01, bx - 0.5 * brick_w)
            right = min(x1 - 0.01, bx + 0.5 * brick_w)
            bw = right - left
            if bw >= 0.075:
                mat = tones[rng.randrange(len(tones))]
                jy = rng.uniform(-0.005, 0.005)
                scope.box(
                    (0.5 * (left + right), y_front + 0.5 * brick_d + jy, zc),
                    (bw, brick_d, min(brick_h, actual_step * 0.80)),
                    mat,
                )
            bx += pitch_x


def _ac_unit_east(scope, p, x_wall, y_c, z_c):
    """Split-system white outdoor AC unit mounted on steel brackets on an east-facing wall (+X)."""
    # Wall brackets
    for dy in (-0.31, 0.31):
        scope.box((x_wall + 0.02, y_c + dy, z_c - 0.12), (0.04, 0.045, 0.42), p["steel_rust"])
        scope.box((x_wall + 0.19, y_c + dy, z_c - 0.29), (0.36, 0.045, 0.04), p["steel_rust"])
    # Main white condenser box
    scope.box((x_wall + 0.20, y_c, z_c), (0.34, 0.84, 0.54), p["ac_body"])
    # Dark circular fan grille on east front (+X)
    scope.cylinder(
        (x_wall + 0.365, y_c - 0.11, z_c),
        (x_wall + 0.382, y_c - 0.11, z_c),
        0.19,
        p["steel_black"],
        segments=14,
    )
    # Side louver vent & copper/insulated refrigerant pipe
    scope.box((x_wall + 0.374, y_c + 0.25, z_c + 0.03), (0.015, 0.18, 0.36), p["steel_dark"])
    scope.cylinder(
        (x_wall + 0.06, y_c + 0.46, z_c - 0.05),
        (x_wall + 0.06, y_c + 0.46, z_c + 0.62),
        0.022,
        p["conc_weathered"],
        segments=8,
    )


def _build_enjoy_art_museum(root, p):
    """Main hero landmark: Enjoy Art Museum (悦·美术馆) Bauhaus arch-gable red-brick factory.

    Footprint: lx in [-22.5, -4.0], ly in [20.0, 96.0].
    South gable at ly = 20.0, side eaves Z = 9.85, shallow segmental arch peaking at Z = 11.25.
    """
    rng = Random(79801)
    x_w, x_e = -22.5, -4.0
    x_mid = 0.5 * (x_w + x_e)  # -13.25
    half_w = 0.5 * (x_e - x_w)  # 9.25
    y_s, y_n = 20.0, 96.0
    wall_t = 0.38

    # 1. Plinth base along solid south gable piers (grounded to Z=0.0, meeting Z=0.16 plaza cleanly)
    scope = root
    scope.box((-19.65, y_s + 0.20, 0.14), (5.70, 0.42, 0.28), p["plinth"])  # [-22.5, -16.8]
    scope.box((-12.30, y_s + 0.20, 0.14), (0.40, 0.42, 0.28), p["plinth"])  # [-12.5, -12.1]
    scope.box((-8.40, y_s + 0.20, 0.12), (7.40, 0.42, 0.24), p["plinth"])   # [-12.1, -4.7] sill
    scope.box((-4.35, y_s + 0.20, 0.14), (0.70, 0.42, 0.28), p["plinth"])   # [-4.7, -4.0]

    # 2. South Gable Ground Tier (Z = 0.28..3.56)
    _brick_wall_y(scope, p, -22.5, -16.8, y_s, y_s + wall_t, 0.28, 3.56, rng)
    _brick_wall_y(scope, p, -12.5, -12.1, y_s, y_s + wall_t, 0.28, 3.56, rng)
    _brick_wall_y(scope, p, -4.7, -4.0, y_s, y_s + wall_t, 0.28, 3.56, rng)

    # Wide right ground-floor 3D perforated brick screen (lx in [-12.1, -4.7], Z in [0.24, 3.56])
    _perforated_brick_screen_south(scope, p, -12.1, -4.7, y_s + 0.03, 0.24, 3.56, seed=101)
    # Small white museum hours/info plaque on right perforated brick screen
    scope.box((-7.65, y_s + 0.012, 1.48), (0.46, 0.025, 0.58), p["sign_shadow"])
    scope.box((-7.65, y_s - 0.004, 1.48), (0.42, 0.016, 0.54), p["sign_white"])

    # 3. Recessed Double Glass Entrance & Gallery Vestibule (lx in [-16.8, -12.5], Z in [0.16, 3.56])
    # Vestibule interior room (ly in [20.38, 26.6]) — real dark & cool-lit gallery walls, zero coplanarity
    scope.box((-14.65, 23.50, 0.08), (5.40, 6.40, 0.16), p["interior_floor"])
    scope.box((-14.65, 23.50, 3.70), (5.40, 6.40, 0.24), p["interior_wall"])
    scope.box((-17.25, 23.50, 1.90), (0.20, 6.40, 3.60), p["interior_dark"])
    scope.box((-12.05, 23.50, 1.90), (0.20, 6.40, 3.60), p["interior_light_wall"])
    scope.box((-14.65, 26.65, 1.90), (5.40, 0.20, 3.60), p["interior_wall"])
    # Inner exhibition feature canvas & overhead gallery track light strip deep inside vestibule
    scope.box((-13.65, 25.40, 1.95), (2.10, 0.12, 1.75), p["interior_light_wall"])
    scope.box((-13.65, 24.80, 3.52), (2.40, 0.18, 0.06), p["interior_glow"])
    # Brick/dark-steel doorway reveal jambs (ly in [20.0, 20.38])
    scope.box((-16.74, y_s + 0.20, 1.86), (0.12, 0.40, 3.40), p["steel_dark"])
    scope.box((-12.56, y_s + 0.20, 1.86), (0.12, 0.40, 3.40), p["steel_dark"])
    scope.box((-14.65, y_s + 0.20, 3.51), (4.30, 0.42, 0.10), p["steel_dark"])
    # Double glass entrance doors recessed at ly = 20.26 (left leaf ajar inward, right leaf closed)
    # Right glazed door leaf (lx in [-14.62, -12.62])
    scope.box((-14.62, 20.26, 1.85), (0.08, 0.08, 3.36), p["steel_dark"])
    scope.box((-13.62, 20.26, 1.48), (1.96, 0.07, 0.07), p["steel_dark"])
    scope.box((-13.62, 20.26, 0.22), (1.96, 0.08, 0.11), p["steel_dark"])
    _quad_y(scope, -14.58, -12.62, 20.25, 0.28, 3.46, p["glass_clear"], face_south=True)
    # Left glazed door leaf swung inward into vestibule for authentic open gallery look
    left_door = scope.child((-16.68, 20.28, 0.0), delta_yaw=0.62)
    left_door.box((1.00, 0.0, 1.48), (1.98, 0.07, 0.07), p["steel_dark"])
    left_door.box((1.00, 0.0, 0.22), (1.98, 0.08, 0.11), p["steel_dark"])
    left_door.box((1.98, 0.0, 1.85), (0.07, 0.08, 3.36), p["steel_dark"])
    _quad_y(left_door, 0.04, 1.95, -0.01, 0.28, 3.46, p["glass_clear"], face_south=True)

    # Outer swung-open black steel security grille gate leaf on left of doorway (swung outward -Y!)
    for hz in (0.38, 3.32):
        scope.box((-16.82, y_s - 0.03, hz), (0.07, 0.08, 0.11), p["steel_black"])
    gate_l = scope.child((-16.82, y_s - 0.06, 0.0), delta_yaw=math.pi + 0.16)
    gate_w = 2.12
    gate_l.box((0.5 * gate_w, 0.0, 0.21), (gate_w, 0.06, 0.07), p["steel_black"])
    gate_l.box((0.5 * gate_w, 0.0, 3.48), (gate_w, 0.06, 0.07), p["steel_black"])
    gate_l.box((0.5 * gate_w, 0.0, 1.50), (gate_w, 0.06, 0.07), p["steel_black"])
    for sub_z in (0.86, 2.16, 2.82):
        gate_l.box((0.5 * gate_w, 0.0, sub_z), (gate_w, 0.042, 0.036), p["steel_dark"])
    gate_l.box((0.035, 0.0, 1.845), (0.07, 0.06, 3.34), p["steel_black"])
    gate_l.box((gate_w - 0.035, 0.0, 1.845), (0.07, 0.06, 3.34), p["steel_black"])
    for b_idx in range(1, 16):
        bx = gate_w * b_idx / 16.0
        gate_l.box((bx, 0.0, 1.845), (0.028, 0.038, 3.24), p["steel_black"])

    # Concrete lintel course over ground openings (Z = 3.56..3.70)
    scope.box((x_mid, y_s + 0.19, 3.63), (x_e - x_w, wall_t, 0.14), p["brick_dark"])
    scope.box((-14.65, y_s + 0.18, 3.62), (4.42, wall_t + 0.03, 0.12), p["conc_weathered"])

    # 4. Mid-Lower Tier (Z = 3.70..6.02): solid flanks + central lower perforated screen + 3D Museum Sign
    _brick_wall_y(scope, p, -22.5, -16.8, y_s, y_s + wall_t, 3.70, 6.02, rng)
    _perforated_brick_screen_south(scope, p, -16.8, -12.5, y_s + 0.03, 3.70, 6.02, seed=202)
    _brick_wall_y(scope, p, -12.5, -4.0, y_s, y_s + wall_t, 3.70, 6.02, rng)

    # 3D Sign: 6-dot logo + "悦·美术馆" + "ENJOY ART MUSEUM" (dark charcoal metal on light stand-off rim, local_yaw=0)
    for gx_i in range(2):
        for gz_i in range(3):
            lx_dot = -10.62 + gx_i * 0.20
            lz_dot = 4.98 + gz_i * 0.18
            scope.box((lx_dot + 0.012, y_s - 0.014, lz_dot - 0.010), (0.124, 0.026, 0.124), p["sign_rim"])
            scope.box((lx_dot, y_s - 0.042, lz_dot), (0.108, 0.030, 0.108), p["sign_charcoal"])
    # Warm-light stand-off mounting rim + dark charcoal metal raised front channel letters
    scope.text_3d(
        "悦·美术馆",
        (-8.17, y_s - 0.010, 5.18),
        0.51,
        p["sign_rim"],
        local_yaw=0.0,
        max_width=3.68,
        bold=True,
        depth=0.030,
    )
    scope.text_3d(
        "悦·美术馆",
        (-8.20, y_s - 0.044, 5.20),
        0.50,
        p["sign_charcoal"],
        local_yaw=0.0,
        max_width=3.65,
        bold=True,
        depth=0.036,
    )
    scope.text_3d(
        "ENJOY ART MUSEUM",
        (-8.42, y_s - 0.010, 4.69),
        0.215,
        p["sign_rim"],
        local_yaw=0.0,
        max_width=4.18,
        bold=True,
        depth=0.024,
    )
    scope.text_3d(
        "ENJOY ART MUSEUM",
        (-8.45, y_s - 0.038, 4.71),
        0.21,
        p["sign_charcoal"],
        local_yaw=0.0,
        max_width=4.15,
        bold=True,
        depth=0.030,
    )

    # 5. FIRST SIGNATURE LIGHT CONCRETE HORIZONTAL BAND (Z = 6.02..6.26)
    scope.box((x_mid, y_s + 0.18, 6.14), (x_e - x_w + 0.04, wall_t + 0.06, 0.24), p["conc_band"])

    # 6. Mid-Upper Tier (Z = 6.26..8.42): solid flanks + central upper perforated screen
    _brick_wall_y(scope, p, -22.5, -16.8, y_s, y_s + wall_t, 6.26, 8.42, rng)
    _perforated_brick_screen_south(scope, p, -16.8, -12.5, y_s + 0.03, 6.26, 8.42, seed=303)
    _brick_wall_y(scope, p, -12.5, -4.0, y_s, y_s + wall_t, 6.26, 8.42, rng)

    # 7. SECOND SIGNATURE LIGHT CONCRETE HORIZONTAL BAND (Z = 8.42..8.66)
    scope.box((x_mid, y_s + 0.18, 8.54), (x_e - x_w + 0.04, wall_t + 0.06, 0.24), p["conc_band"])

    # 8. Upper Curved Bauhaus Segmental-Arch Gable Tympanum & Concrete Coping (Z = 8.66 to 11.25)
    n_arch = 28

    def arch_brick_z(x_val):
        u = (x_val - x_mid) / half_w
        return 9.85 + 1.12 * max(0.0, 1.0 - u * u)

    # Extrude south brick arch tympanum in XZ (from y_s to y_s + wall_t)
    xs = [x_w + (x_e - x_w) * i / n_arch for i in range(n_arch + 1)]
    for i in range(n_arch):
        xa, xb = xs[i], xs[i + 1]
        za, zb = arch_brick_z(xa), arch_brick_z(xb)
        # Front brick quad (-Y), back brick quad (+Y), top slope
        scope.quad((xa, y_s, 8.66), (xb, y_s, 8.66), (xb, y_s, zb), (xa, y_s, za), p["brick_main"])
        scope.quad(
            (xb, y_s + wall_t, 8.66),
            (xa, y_s + wall_t, 8.66),
            (xa, y_s + wall_t, za),
            (xb, y_s + wall_t, zb),
            p["brick_dark"],
        )
        # Denser weathered brick courses & mortar-joint shadow reliefs across upper arch tympanum
        z_cap = min(za, zb) - 0.08
        zt = 8.82
        t_row = 0
        while zt + 0.09 < z_cap:
            if t_row % 2 == 0:
                scope.box(
                    (0.5 * (xa + xb), y_s - 0.006, zt),
                    (xb - xa - 0.01, 0.012, 0.020),
                    p["mortar"] if (t_row + i) % 4 == 0 else p["brick_dark"],
                )
            if rng.random() < 0.74:
                tym_tones = (
                    p["brick_warm"],
                    p["brick_dark"],
                    p["brick_deep"],
                    p["brick_terracotta"],
                    p["brick_efflor"],
                )
                pw = (xb - xa) * rng.uniform(0.52, 0.96)
                scope.box(
                    (0.5 * (xa + xb), y_s - 0.010, zt + 0.06),
                    (pw, 0.020, rng.uniform(0.08, 0.14)),
                    tym_tones[rng.randrange(len(tym_tones))],
                )
            zt += 0.24
            t_row += 1
        # Lower precast concrete arch fascia (proud 4 cm in -Y)
        scope.beam((xa, y_s + 0.18, za + 0.08), (xb, y_s + 0.18, zb + 0.08), 0.48, 0.17, p["conc_band"])
        # Upper overhanging precast concrete coping cap (proud 9 cm in -Y, peaking at Z = 11.25)
        scope.beam((xa, y_s + 0.17, za + 0.22), (xb, y_s + 0.17, zb + 0.22), 0.58, 0.13, p["conc_weathered"])

    # Side walls of tympanum at x_w and x_e (Z = 8.66..9.85) + concrete corner corbel shoulders!
    _quad_x(scope, x_w, y_s, y_s + wall_t, 8.66, 9.85, p["brick_dark"], face_east=False)
    _quad_x(scope, x_e, y_s, y_s + wall_t, 8.66, 9.85, p["brick_dark"], face_east=True)
    # Stepped concrete eave corbels at SW and SE gable corners (prominent in photo!)
    for sx, cx_corbel in ((-1, x_w + 0.08), (1, x_e - 0.08)):
        scope.box((cx_corbel + sx * 0.14, y_s + 0.20, 9.82), (0.52, 0.56, 0.46), p["conc_band"])
        scope.box((cx_corbel + sx * 0.10, y_s + 0.20, 9.46), (0.40, 0.50, 0.30), p["conc_weathered"])

    # 9. Factory Hall Main Spine (ly in [20.38, 96.0]): West wall, North rear gable, and Barrel Roof
    scope.box((x_w + 0.22, 0.5 * (20.38 + y_n), 4.88), (0.44, y_n - 20.38, 9.76), p["brick_main"])
    scope.box((x_mid, y_n - 0.24, 4.88), (x_e - x_w, 0.48, 9.76), p["brick_dark"])
    # Upper west clerestory ribbon windows for 3D completeness
    for wy_b in range(24, 92, 6):
        scope.box((x_w - 0.02, wy_b + 2.2, 5.70), (0.08, 3.6, 2.1), p["facade_glass"][wy_b % 4])
        scope.box((x_w - 0.05, wy_b + 2.2, 4.60), (0.14, 3.8, 0.12), p["conc_weathered"])

    # Smooth barrel-vaulted industrial roof behind the south gable parapet
    n_roof = 20
    r_xs = [x_w - 0.18 + (x_e - x_w + 0.36) * i / n_roof for i in range(n_roof + 1)]
    for i in range(n_roof):
        ra, rb = r_xs[i], r_xs[i + 1]
        ua = (ra - x_mid) / (half_w + 0.18)
        ub = (rb - x_mid) / (half_w + 0.18)
        rza = 9.70 + 1.10 * max(0.0, 1.0 - ua * ua)
        rzb = 9.70 + 1.10 * max(0.0, 1.0 - ub * ub)
        scope.quad((ra, 20.42, rza), (rb, 20.42, rzb), (rb, y_n + 0.15, rzb), (ra, y_n + 0.15, rza), p["roof_felt"])
        for rib_y in range(26, 95, 7):
            scope.beam((ra, rib_y, rza + 0.03), (rb, rib_y, rzb + 0.03), 0.14, 0.06, p["roof_rib"])

    # 10. East Alley Side Wall (lx = -4.0, ly in [20.0, 96.0]) — Signature Vitrines, Banner & Long Windows!
    # Continuous overhanging eave soffit & fascia along east alley wall
    scope.box((-3.96, 0.5 * (y_s + y_n), 9.68), (0.52, y_n - y_s, 0.32), p["conc_weathered"])
    scope.box((-3.82, 0.5 * (y_s + y_n), 9.50), (0.28, y_n - y_s, 0.10), p["steel_dark"])

    # South-East corner solid brick bay (ly in [20.0, 25.8])
    scope.box((-4.22, 22.90, 4.82), (0.44, 5.80, 9.64), p["brick_main"])
    # SE corner galvanized metal rainwater downspout pipe + hopper + wall clamps
    scope.box((-3.90, 20.24, 9.36), (0.22, 0.24, 0.28), p["galv"])
    scope.cylinder((-3.91, 20.24, 0.16), (-3.91, 20.24, 9.25), 0.052, p["galv"], segments=10)
    for clamp_z in (1.2, 3.0, 4.8, 6.6, 8.4):
        scope.box((-3.95, 20.24, clamp_z), (0.12, 0.15, 0.045), p["steel_dark"])

    # Upper Magenta/Purple Exhibition Banner on east wall (ly in [21.2, 25.4], Z in [4.55, 8.78])
    scope.box((-3.96, 23.30, 6.66), (0.08, 4.24, 4.26), p["frame_white"])
    scope.box((-3.91, 23.30, 6.66), (0.05, 4.10, 4.12), p["banner_magenta"])
    # Sculptural biomorphic pink/coral layered relief on banner (matching photo)
    scope.box((-3.875, 23.05, 6.25), (0.025, 2.35, 2.65), p["banner_pink"])
    scope.cylinder((-3.88, 22.75, 5.55), (-3.855, 22.75, 5.55), 0.85, p["banner_coral"], segments=16)
    scope.cylinder((-3.88, 23.75, 7.15), (-3.86, 23.75, 7.15), 0.68, p["banner_pink"], segments=16)

    # Ground-floor Pink Freestanding Exhibition Poster Stand on SE corner of brick plaza (lx=-4.46, ly=19.36)
    scope.box((-4.46, 19.36, 0.22), (0.86, 0.34, 0.13), p["frame_white"])
    scope.box((-4.46, 19.36, 1.30), (0.76, 0.13, 2.04), p["banner_pink"])
    scope.box((-4.46, 19.288, 1.12), (0.58, 0.02, 1.18), p["banner_coral"])
    scope.box((-4.46, 19.282, 1.88), (0.52, 0.02, 0.22), p["board_white"])

    # Two Projecting Glass Vitrine Portals on East Alley Wall (lx in [-4.0, -3.38], ly in [21.3, 28.9])
    # Portal 1 (south vitrine, dark/white steel frame, ly in [21.35, 24.35], Z in [0.15, 3.62])
    scope.box((-4.85, 22.85, 1.90), (1.30, 2.90, 3.50), p["interior_dark"])
    scope.box((-4.32, 22.85, 1.85), (0.06, 1.85, 2.55), p["banner_pink"])  # inner pink art display
    scope.box((-3.80, 21.42, 1.88), (0.44, 0.14, 3.46), p["steel_dark"])
    scope.box((-3.80, 24.28, 1.88), (0.44, 0.14, 3.46), p["steel_dark"])
    scope.box((-3.80, 22.85, 3.55), (0.46, 3.00, 0.14), p["steel_dark"])
    scope.box((-3.80, 22.85, 0.20), (0.46, 3.00, 0.10), p["plinth"])
    _quad_x(scope, -3.60, 21.49, 24.21, 0.25, 3.48, p["glass_clear"], face_east=True)

    # Portal 2 (prominent projecting white box-frame glass portal, ly in [24.85, 28.85], Z in [0.15, 3.82])
    scope.box((-4.95, 26.85, 1.96), (1.50, 3.90, 3.65), p["interior_dark"])
    scope.box((-4.95, 26.85, 0.18), (1.50, 3.90, 0.08), p["interior_floor"])
    # Pink poster panel visible inside south/east vitrine window (as seen behind the blue sign in photo!)
    scope.box((-3.78, 25.55, 1.88), (0.52, 0.05, 2.75), p["banner_pink"])
    scope.box((-3.78, 25.52, 1.65), (0.38, 0.02, 1.45), p["banner_coral"])
    # Crisp white architectural portal frame projecting to lx = -3.38
    scope.box((-3.72, 24.94, 1.98), (0.68, 0.18, 3.66), p["frame_white"])
    scope.box((-3.72, 28.76, 1.98), (0.68, 0.18, 3.66), p["frame_white"])
    scope.box((-3.72, 26.85, 3.73), (0.70, 4.00, 0.18), p["frame_white"])
    scope.box((-3.44, 26.85, 3.32), (0.12, 3.64, 0.10), p["frame_white"])
    scope.box((-3.72, 26.85, 0.20), (0.68, 4.00, 0.10), p["frame_white"])
    _quad_x(scope, -3.41, 25.03, 28.67, 0.25, 3.64, p["glass_clear"], face_east=True)
    _quad_y(scope, -4.02, -3.42, 24.85, 0.25, 3.64, p["glass_clear"], face_south=True)

    # Continuous East Alley Wall & Signature Upper Steel-Sash Long Windows (侧墙长窗, ly in [25.8, 96.0])
    # Dark 2F factory interior backing corridor behind ALL east long windows (lx in [-7.6, -4.42])
    scope.box((-6.05, 60.5, 4.22), (3.10, 70.0, 0.18), p["interior_floor"])
    scope.box((-7.55, 60.5, 6.70), (0.20, 70.0, 4.80), p["interior_dark"])
    scope.box((-6.05, 60.5, 9.05), (3.10, 70.0, 0.20), p["interior_wall"])

    # Upper spandrel brick header above long windows (Z = 6.96..9.56)
    scope.box((-4.22, 60.90, 8.26), (0.44, 70.20, 2.60), p["brick_main"])
    # Continuous concrete sill band under upper long windows (Z = 4.44..4.56)
    scope.box((-4.14, 60.90, 4.50), (0.52, 70.20, 0.12), p["conc_weathered"])

    bay_pitch = 4.35
    n_bays = 16
    for b in range(n_bays):
        by0 = 25.80 + b * bay_pitch
        by1 = by0 + bay_pitch
        w_y0 = by0 + 0.24
        w_y1 = by1 - 0.24
        w_cy = 0.5 * (w_y0 + w_y1)
        w_len = w_y1 - w_y0

        # Brick pilaster between upper long windows (Z = 4.56..6.96)
        scope.box((-4.20, by0 + 0.12, 5.76), (0.44, 0.24, 2.40), p["brick_dark"])
        if b == n_bays - 1:
            scope.box((-4.20, by1 - 0.12, 5.76), (0.44, 0.24, 2.40), p["brick_dark"])

        # Recessed steel-sash multi-pane industrial window (Z = 4.56..6.96, glass at lx = -4.22)
        _quad_x(scope, -4.22, w_y0, w_y1, 4.56, 6.96, p["glass_clear"], face_east=True)
        # Outer dark steel sash perimeter + 4 vertical mullions + 2 horizontal transoms
        for sub_k in range(5):
            my = w_y0 + w_len * sub_k / 4.0
            scope.box((-4.15, my, 5.76), (0.09, 0.055, 2.40), p["steel_dark"])
        for tz in (4.60, 5.36, 6.16, 6.92):
            scope.box((-4.15, w_cy, tz), (0.09, w_len, 0.055), p["steel_dark"])

        # Ground-floor wall below Z = 4.44 (skipping Portal 2 at b == 0)
        if b == 0:
            scope.box((-4.22, w_cy, 4.12), (0.44, bay_pitch, 0.64), p["brick_main"])
        elif b in (2, 5, 8, 11, 14):
            # Secondary ground-floor gallery storefront / industrial steel door with recessed dark interior
            scope.box((-5.15, w_cy, 1.95), (1.40, bay_pitch - 0.30, 3.60), p["interior_dark"])
            scope.box((-4.22, by0 + 0.38, 2.22), (0.44, 0.76, 4.44), p["brick_main"])
            scope.box((-4.22, by1 - 0.38, 2.22), (0.44, 0.76, 4.44), p["brick_main"])
            scope.box((-4.22, w_cy, 3.92), (0.44, bay_pitch - 1.52, 1.04), p["brick_dark"])
            scope.box((-4.10, w_cy, 3.38), (0.32, bay_pitch - 1.40, 0.12), p["conc_weathered"])
            _quad_x(scope, -4.18, by0 + 0.76, by1 - 0.76, 0.15, 3.34, p["glass_clear"], face_east=True)
            scope.box((-4.13, w_cy, 1.75), (0.08, 0.06, 3.20), p["steel_dark"])
            scope.box((-4.13, w_cy, 2.35), (0.08, bay_pitch - 1.52, 0.06), p["steel_dark"])
        else:
            # Solid weathered brick ground bay with plinth
            scope.box((-4.22, w_cy, 2.22), (0.44, bay_pitch, 4.44), p["brick_main"])
            scope.box((-4.18, w_cy, 0.18), (0.46, bay_pitch, 0.36), p["plinth"])

    # Exterior White Split-System AC Units along East Alley Wall (matching photo pair above portal + down alley)
    for ac_y in (26.05, 27.35, 35.8, 45.2, 58.6, 71.4):
        _ac_unit_east(scope, p, -4.00, ac_y, 4.18)


def _build_west_monolith_and_annex(root, p):
    """West plaza tall exhibition monolith ('智象 当代艺术展') & 2-story red-brick industrial annex."""
    rng = Random(79802)
    scope = root

    # 1. Tall Exhibition Monolith: lx in [-27.8, -22.6], ly in [18.45, 19.88], Z in [0.15, 9.42]
    x0, x1 = -27.80, -22.60
    y0, y1 = 18.45, 19.88
    z0, z1 = 0.15, 9.42
    cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)

    # Structural white monolith core + steel rear/gap framing + crimson west side return
    scope.box((cx, cy, cz), (x1 - x0, y1 - y0, z1 - z0), p["board_white"])
    scope.box((x0 - 0.02, cy, cz), (0.04, y1 - y0 + 0.02, z1 - z0), p["board_red"])
    scope.box((x1 + 0.015, cy, cz), (0.03, y1 - y0 - 0.08, z1 - z0 - 0.06), p["steel_dark"])
    scope.box((cx, y0 + 0.02, 0.19), (x1 - x0 + 0.04, 0.10, 0.08), p["steel_dark"])

    # Geometric color polygons on south face (proud by 2.5..3.5 cm in -Y, matte deep crimson/ochre)
    yf1 = y0 - 0.024
    yf2 = y0 - 0.032
    # Bold deep crimson upper-left triangle sweeping across top-left of monolith
    scope.poly3d(
        ((x0 - 0.03, yf2, z1), (x0 - 0.03, yf2, 6.28), (-23.35, yf2, z1)),
        p["board_red"],
    )
    # Lower-left warm ochre-orange sweeping polygon
    scope.poly3d(
        ((x0 - 0.03, yf1, 6.28), (x0 - 0.03, yf1, z0), (-24.15, yf1, 2.28), (-25.55, yf1, 5.05)),
        p["board_ochre"],
    )
    # Lower-right deep crimson red triangle
    scope.poly3d(
        ((x0 + 0.05, yf2, z0), (x1, yf2, z0), (-23.45, yf2, 2.72)),
        p["board_red"],
    )
    # Thin dark horizontal divider line under Chinese subtitle
    scope.box((-25.15, yf2 - 0.008, 4.98), (3.45, 0.015, 0.028), p["text_crimson"])

    # Non-mirrored 3D exhibition typography facing South (-Y, local_yaw=0.0)
    yt = yf2 - 0.012
    scope.text_3d(
        "智 象",
        (-25.18, yt, 6.38),
        1.08,
        p["text_crimson"],
        local_yaw=0.0,
        max_width=3.65,
        bold=True,
        depth=0.042,
    )
    scope.text_3d(
        "当代艺术展",
        (-25.18, yt, 5.26),
        0.42,
        p["text_crimson"],
        local_yaw=0.0,
        max_width=3.50,
        bold=True,
        depth=0.032,
    )
    scope.text_3d(
        "Contemporary Art Exhibition",
        (-25.18, yt, 4.78),
        0.16,
        p["steel_dark"],
        local_yaw=0.0,
        max_width=3.50,
        bold=False,
        depth=0.022,
    )
    scope.text_3d(
        "12/20 - 01/20",
        (-23.82, yt, 3.16),
        0.20,
        p["steel_dark"],
        local_yaw=0.0,
        max_width=1.80,
        bold=True,
        depth=0.024,
    )

    # 2. Elevated AC condenser on steel stand + utility cabinet & dark banner immediately left of 智象!
    # Positioned forward at ly ~ 17.05..17.95 (unoccluded in front of annex wall ly=17.5, matching photo)
    scope.box((-28.58, 17.35, 1.32), (0.92, 0.68, 2.32), p["frame_white"])
    scope.box((-28.58, 16.99, 1.55), (0.76, 0.04, 1.45), p["board_red"])
    scope.box((-28.58, 17.28, 3.42), (1.12, 0.76, 1.42), p["ac_body"])
    scope.box((-28.58, 16.88, 3.42), (0.94, 0.04, 1.16), p["steel_dark"])
    for post_x in (-29.08, -28.08):
        for post_y in (16.96, 17.62):
            scope.box((post_x, post_y, 2.08), (0.085, 0.085, 3.85), p["steel_rust"])

    # 3. 2-Story Red-Brick Industrial Annex (lx in [-48.0, -28.2], ly in [17.5, 48.0], Z in [0.0, 8.40])
    _brick_wall_y(scope, p, -48.0, -28.2, 17.5, 48.0, 0.25, 8.10, rng, course_step=0.32)
    scope.box((-38.1, 32.75, 0.14), (19.9, 30.6, 0.28), p["plinth"])
    # Corbelled brick & concrete roof cornice
    scope.box((-38.1, 32.70, 8.20), (20.1, 30.8, 0.22), p["brick_dark"])
    scope.box((-38.1, 32.66, 8.38), (20.3, 30.9, 0.16), p["conc_weathered"])
    scope.box((-38.1, 32.75, 8.50), (19.4, 30.0, 0.12), p["roof_felt"])

    # South facade pilasters, upper industrial windows, and dark exhibition banner (visible left of monolith!)
    for idx, wx in enumerate((-30.4, -33.6, -36.8, -40.0, -43.2, -46.2)):
        scope.box((wx + 1.55, 17.42, 4.20), (0.38, 0.18, 7.90), p["brick_dark"])
        # Upper industrial steel-sash window (recessed frame proud, dark pane inside frame)
        scope.box((wx, 17.45, 5.75), (1.92, 0.14, 2.28), p["steel_dark"])
        scope.box((wx, 17.40, 4.56), (2.06, 0.22, 0.12), p["conc_weathered"])
        _quad_y(scope, wx - 0.88, wx + 0.88, 17.37, 4.66, 6.82, p["facade_glass"][idx % 4], face_south=True)
        scope.box((wx, 17.355, 5.75), (0.05, 0.04, 2.16), p["steel_black"])
        scope.box((wx, 17.355, 5.75), (1.76, 0.04, 0.05), p["steel_black"])
        # Ground floor gallery window/door
        if idx in (1, 3, 5):
            scope.box((wx, 17.45, 1.95), (1.88, 0.14, 3.10), p["steel_dark"])
            _quad_y(scope, wx - 0.86, wx + 0.86, 17.37, 0.45, 3.45, p["facade_glass"][(idx + 1) % 4], face_south=True)

    # Tall dark vertical portrait exhibition banner frame on annex brick wall just left of AC stand
    scope.box((-31.05, 17.26, 4.35), (1.58, 0.12, 4.85), p["steel_black"])
    scope.box((-31.05, 17.19, 4.35), (1.42, 0.04, 4.65), p["sign_charcoal"])
    scope.box((-31.05, 17.16, 4.75), (1.05, 0.025, 2.45), p["conc_band"])
    # Low stone/brick garden terrace wall in front of west annex (lx in [-48.0, -34.2], ly in [15.0, 17.4])
    scope.box((-41.1, 15.25, 0.44), (13.8, 0.48, 0.88), p["brick_grey"])
    scope.box((-41.1, 15.25, 0.92), (13.9, 0.56, 0.09), p["conc_weathered"])

    # 4. Far-Left Stepped Grey-Brick Industrial Gable Hall (lx in [-65.0, -48.6], ly in [15.8, 56.0])
    scope.box((-56.8, 35.9, 4.55), (16.4, 40.2, 9.10), p["brick_grey"])
    scope.box((-56.8, 15.95, 9.45), (10.6, 0.55, 0.78), p["brick_grey_lt"])
    scope.box((-56.8, 15.95, 9.90), (11.0, 0.65, 0.14), p["conc_weathered"])
    for gx in (-62.2, -58.6, -55.0, -51.4):
        scope.box((gx, 15.74, 5.10), (1.85, 0.14, 5.40), p["steel_dark"])
        _quad_y(scope, gx - 0.84, gx + 0.84, 15.66, 2.48, 7.72, p["facade_glass"][2], face_south=True)


def _build_east_alley_frontage(root, p):
    """East side of narrow gallery alley (lx in [+5.85, +29.5], ly in [3.4, 213.5]).

    Includes:
    1) Foreground 3-story red-brick & 2-story floor-to-ceiling dark-mullioned glass studio (ly=3.4..21.4)
    2) Mid-alley 2-story red-brick gallery wing with entrance porch canopy & banners (ly=22.2..68.5)
    3) Upper alley industrial studio halls framing the perspective down to ly=213.5.
    """
    rng = Random(79803)
    scope = root

    # 1A. Foreground SE 3-story Red-Brick Studio Corner Mass (lx in [+7.6, +26.0], ly in [3.4, 9.6], Z=0..11.4)
    _brick_wall_y(scope, p, 7.6, 26.0, 3.4, 9.6, 0.25, 11.20, rng)
    scope.box((16.8, 6.5, 0.14), (18.5, 6.3, 0.28), p["plinth"])
    scope.box((16.8, 6.5, 11.30), (18.7, 6.5, 0.22), p["steel_dark"])
    # West-facing brick relief panel & dark steel window on the 3-story brick corner
    scope.box((7.54, 6.5, 6.20), (0.12, 4.4, 7.60), p["brick_dark"])
    scope.box((7.52, 6.5, 2.10), (0.16, 2.8, 3.40), p["steel_dark"])
    _quad_x(scope, 7.43, 5.2, 7.8, 0.48, 3.68, p["facade_glass"][0], face_east=False)

    # 1B. Foreground 2-Story Dark-Mullioned Glass Curtain-Wall Studio (lx in [+6.35, +24.5], ly in [9.6, 21.4])
    # Real 1F & 2F interior rooms behind glass (lx in [+6.55, +13.2]) — zero coplanar walls!
    scope.box((19.0, 15.5, 4.10), (11.0, 11.8, 8.20), p["brick_main"])  # rear eastern solid core
    scope.box((9.95, 15.5, 0.10), (6.70, 11.7, 0.20), p["interior_floor"])  # 1F slab
    scope.box((9.95, 15.5, 3.92), (6.70, 11.7, 0.26), p["interior_floor"])  # 2F slab
    scope.box((9.95, 15.5, 7.88), (6.70, 11.7, 0.30), p["interior_wall"])   # Roof ceiling slab
    scope.box((13.30, 15.5, 4.05), (0.24, 11.6, 7.80), p["interior_wall"])  # Interior back wall
    scope.box((9.95, 21.30, 4.05), (6.70, 0.22, 7.80), p["brick_dark"])     # North party wall
    scope.box((9.95, 9.68, 4.05), (6.70, 0.20, 7.80), p["brick_dark"])      # South return wall
    # Interior warm art panels & ceiling coves visible through studio glass
    for iz in (2.05, 5.85):
        scope.box((13.10, 13.5, iz), (0.08, 2.8, 1.65), p["conc_band"])
        scope.box((13.10, 17.8, iz), (0.08, 2.4, 1.55), p["board_ochre"])
        scope.box((9.60, 15.5, iz + 1.62), (2.20, 8.4, 0.06), p["interior_glow"])

    # Exterior dark steel curtain-wall mullions, spandrel beam, eave overhang & transparent glass
    _quad_x(scope, 6.46, 9.75, 21.22, 0.20, 3.78, p["glass_studio"], face_east=False)
    _quad_x(scope, 6.46, 9.75, 21.22, 4.06, 7.72, p["glass_studio"], face_east=False)
    # Projecting dark steel fascia & intermediate floor spandrel I-beam
    scope.box((6.38, 15.5, 3.92), (0.24, 11.76, 0.28), p["steel_black"])
    scope.box((6.24, 15.5, 8.02), (0.56, 11.96, 0.34), p["steel_black"])
    scope.box((6.40, 15.5, 0.14), (0.22, 11.76, 0.16), p["plinth"])
    n_mull = 6
    for m in range(n_mull + 1):
        my = 9.75 + (21.22 - 9.75) * m / n_mull
        scope.box((6.38, my, 4.05), (0.20, 0.085, 7.76), p["steel_black"])
    for tz in (1.35, 2.65, 5.30, 6.55):
        scope.box((6.41, 15.5, tz), (0.12, 11.50, 0.055), p["steel_dark"])

    # 2. Mid-Alley 2-Story Red-Brick Gallery Wing (lx in [+6.65, +26.5], ly in [22.2, 68.5], Z=0..7.95)
    scope.box((16.6, 45.35, 3.98), (19.8, 46.3, 7.96), p["brick_main"])
    scope.box((16.6, 45.35, 0.15), (19.9, 46.4, 0.30), p["plinth"])
    # Brick cornice + shallow pitched industrial roof
    scope.box((16.5, 45.35, 7.86), (20.1, 46.5, 0.24), p["conc_weathered"])
    scope.prism(
        ((6.50, 22.15), (16.5, 22.15), (16.5, 68.55), (6.50, 68.55)),
        7.98,
        8.65,
        p["roof_felt"],
    )
    # Projecting ground-floor concrete/brick gallery porch canopy (lx in [+5.88, +6.68], ly in [23.2, 37.5])
    scope.box((6.28, 30.35, 3.48), (0.84, 14.3, 0.24), p["conc_weathered"])
    scope.box((5.92, 30.35, 3.56), (0.14, 14.35, 0.14), p["steel_dark"])
    for py_col in (23.6, 28.1, 32.6, 37.1):
        scope.box((6.10, py_col, 1.70), (0.36, 0.38, 3.36), p["brick_dark"])

    # 2nd-floor rhythmic recessed windows & 1st-floor gallery windows along west wall (lx = +6.65)
    for b in range(10):
        by = 24.4 + b * 4.45
        # Pilaster strip
        scope.box((6.58, by - 2.22, 3.98), (0.16, 0.34, 7.60), p["brick_dark"])
        # 2F window frame & dark glass
        scope.box((6.59, by, 5.55), (0.14, 2.35, 2.05), p["steel_dark"])
        scope.box((6.54, by, 4.48), (0.22, 2.50, 0.11), p["conc_weathered"])
        _quad_x(scope, 6.51, by - 1.08, by + 1.08, 4.58, 6.48, p["facade_glass"][b % 4], face_east=False)
        scope.box((6.495, by, 5.55), (0.04, 0.05, 1.90), p["steel_black"])
        # 1F window / door frame
        scope.box((6.59, by, 1.78), (0.14, 2.15, 2.85), p["steel_dark"])
        _quad_x(scope, 6.51, by - 0.98, by + 0.98, 0.38, 3.12, p["facade_glass"][(b + 2) % 4], face_east=False)

    # Projecting gallery blade banners along mid-alley east frontage (visible down the alley in photo!)
    scope.box((6.12, 47.5, 4.35), (0.96, 0.14, 2.35), p["banner_lime"])
    scope.box((6.12, 52.8, 3.95), (0.82, 0.14, 2.10), p["board_white"])
    scope.box((6.12, 52.72, 3.65), (0.64, 0.03, 1.15), p["steel_black"])
    scope.box((6.18, 61.2, 4.20), (0.78, 0.14, 2.25), p["board_red"])

    # 3. Upper Alley Flanking Factory/Gallery Halls (ly in [70.0, 213.5], strictly clear of alley [-3.1, +4.3])
    upper_east = (
        (70.5, 116.0, 6.55, 29.0, 9.30, "brick_grey", "conc_band"),
        (118.5, 168.0, 6.50, 30.5, 10.75, "brick_main", "conc_weathered"),
        (170.5, 213.2, 6.60, 32.0, 12.10, "conc_cream", "brick_dark"),
    )
    for y0, y1, x0, x1, h, wall_k, trim_k in upper_east:
        scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * h), (x1 - x0, y1 - y0, h), p[wall_k])
        scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), h + 0.14), (x1 - x0 + 0.30, y1 - y0 + 0.30, 0.28), p[trim_k])
        n_w = max(4, int((y1 - y0) / 5.2))
        step_y = (y1 - y0) / n_w
        n_fl = max(2, int(h / 3.6))
        for k in range(n_w):
            wy = y0 + (k + 0.5) * step_y
            scope.box((x0 - 0.06, wy - 0.5 * step_y, 0.5 * h), (0.14, 0.28, h), p[trim_k])
            for fl in range(n_fl):
                wz0 = 0.85 + fl * 3.55
                if wz0 + 2.0 < h - 0.4:
                    scope.box((x0 - 0.05, wy, wz0 + 0.95), (0.10, step_y * 0.66, 1.92), p["steel_dark"])
                    _quad_x(
                        scope,
                        x0 - 0.11,
                        wy - step_y * 0.30,
                        wy + step_y * 0.30,
                        wz0 + 0.05,
                        wz0 + 1.85,
                        p["facade_glass"][(k + fl) % 4],
                        face_east=False,
                    )

    upper_west = (
        (98.5, 149.0, -25.5, -4.25, 10.45, "brick_main", "conc_band"),
        (151.5, 213.2, -26.5, -4.35, 13.80, "brick_grey", "conc_weathered"),
    )
    for y0, y1, x0, x1, h, wall_k, trim_k in upper_west:
        scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * h), (x1 - x0, y1 - y0, h), p[wall_k])
        scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), h + 0.14), (x1 - x0 + 0.30, y1 - y0 + 0.30, 0.28), p[trim_k])
        n_w = max(4, int((y1 - y0) / 5.4))
        step_y = (y1 - y0) / n_w
        n_fl = max(2, int(h / 3.5))
        for k in range(n_w):
            wy = y0 + (k + 0.5) * step_y
            scope.box((x1 + 0.06, wy - 0.5 * step_y, 0.5 * h), (0.14, 0.28, h), p[trim_k])
            for fl in range(n_fl):
                wz0 = 0.85 + fl * 3.45
                if wz0 + 2.0 < h - 0.4:
                    scope.box((x1 + 0.05, wy, wz0 + 0.95), (0.10, step_y * 0.66, 1.92), p["steel_dark"])
                    _quad_x(
                        scope,
                        x1 + 0.11,
                        wy - step_y * 0.30,
                        wy + step_y * 0.30,
                        wz0 + 0.05,
                        wz0 + 1.85,
                        p["facade_glass"][(k + fl + 1) % 4],
                        face_east=True,
                    )


def _context_industrial_block(scope, p, x0, x1, y0, y1, h, wall_key, trim_key, seed=0):
    """Articulated 798 industrial/creative context building with cornice, pilasters & non-coplanar windows."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[wall_key])
    scope.box((cx, cy, 0.18), (w + 0.20, d + 0.20, 0.36), p["plinth"])
    scope.box((cx, cy, h + 0.16), (w + 0.36, d + 0.36, 0.32), p[trim_key])
    # Mechanical roof penthouse
    scope.box((cx + 0.1 * w, cy + 0.08 * d, h + 1.10), (w * 0.38, d * 0.36, 1.60), p["brick_grey_lt"])

    n_fl = max(2, int(h // 3.7))
    # Articulate south/north faces
    n_bx = max(3, int(w // 4.8))
    step_x = w / n_bx
    for face_south, fy, sgn in ((True, y0, -1.0), (False, y1, 1.0)):
        for k in range(n_bx):
            wx = x0 + (k + 0.5) * step_x
            scope.box((wx - 0.5 * step_x, fy + sgn * 0.07, 0.5 * h), (0.28, 0.14, h), p[trim_key])
            for fl in range(n_fl):
                wz0 = 0.95 + fl * 3.65
                if wz0 + 2.05 < h - 0.35:
                    scope.box((wx, fy + sgn * 0.05, wz0 + 0.98), (step_x * 0.64, 0.10, 1.96), p["steel_dark"])
                    _quad_y(
                        scope,
                        wx - step_x * 0.29,
                        wx + step_x * 0.29,
                        fy + sgn * 0.11,
                        wz0 + 0.08,
                        wz0 + 1.88,
                        p["facade_glass"][(k + fl + rng.randrange(2)) % 4],
                        face_south=face_south,
                    )


def _build_district_context(root, p):
    """Surrounding 798 industrial skyline & horizon-closing buildings strictly within safe local bounds.

    Safe local bounds: lx in [-175.0, +96.0], ly in [-75.0, +230.0].
    All vertices here stay inside lx in [-142.0, +90.0], ly in [-65.0, +227.5].
    """
    scope = root

    # 1. North Alley T-Junction Termination Building (ly in [215.6, 227.2], closing the 215m alley horizon!)
    _context_industrial_block(
        scope, p, -34.0, 38.0, 215.6, 227.2, 17.8, "conc_cream", "conc_weathered", seed=401
    )

    # 2. West 798 Industrial Hall Cluster & Iconic Red-Brick Smokestack (lx in [-142.0, -68.0])
    west_blocks = (
        (-102.0, -68.0, 16.5, 62.0, 11.8, "brick_main", "conc_band"),
        (-140.0, -106.0, 15.0, 68.0, 13.4, "brick_grey", "conc_weathered"),
        (-98.0, -54.0, 72.0, 128.0, 10.6, "brick_warm", "conc_band"),
        (-138.0, -102.0, 78.0, 146.0, 15.2, "conc_cream", "brick_dark"),
        (-92.0, -34.0, 138.0, 198.0, 12.6, "brick_grey", "conc_weathered"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk) in enumerate(west_blocks):
        _context_industrial_block(scope, p, x0, x1, y0, y1, h, wk, tk, seed=410 + idx)

    # Weathered 1950s red-brick factory chimney in mid-west skyline (lx=-78.0, ly=104.0, Z=0..26.5)
    scope.cylinder((-78.0, 104.0, 0.0), (-78.0, 104.0, 4.5), 2.35, p["brick_dark"], segments=18, r2=2.15)
    scope.cylinder((-78.0, 104.0, 4.5), (-78.0, 104.0, 26.2), 2.12, p["brick_main"], segments=18, r2=1.18)
    for ring_z, ring_r in ((12.0, 1.82), (19.5, 1.50), (26.0, 1.28)):
        scope.cylinder(
            (-78.0, 104.0, ring_z - 0.18),
            (-78.0, 104.0, ring_z + 0.18),
            ring_r,
            p["conc_band"],
            segments=18,
        )

    # 3. East 798 Studio & Factory Context (lx in [+33.0, +90.0], well inside lx_max = +96.0!)
    east_blocks = (
        (32.0, 62.0, 4.0, 46.0, 11.2, "brick_main", "conc_weathered"),
        (65.0, 90.0, 4.5, 56.0, 14.2, "brick_grey", "conc_band"),
        (33.0, 66.0, 52.0, 106.0, 10.4, "brick_warm", "conc_band"),
        (68.5, 90.0, 64.0, 132.0, 15.8, "conc_cream", "conc_weathered"),
        (35.0, 88.0, 114.0, 182.0, 13.0, "brick_grey", "brick_dark"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk) in enumerate(east_blocks):
        _context_industrial_block(scope, p, x0, x1, y0, y1, h, wk, tk, seed=430 + idx)

    # 4. South Opposite-Street 798 Galleries across 706 North 1st St (ly in [-64.0, -16.5])
    south_blocks = (
        (-132.0, -78.0, -58.0, -16.8, 10.8, "brick_grey", "conc_weathered"),
        (-73.0, -26.0, -56.0, -16.5, 9.6, "brick_main", "conc_band"),
        (-21.0, 26.0, -60.0, -16.5, 11.2, "brick_warm", "conc_weathered"),
        (31.0, 86.0, -62.0, -16.8, 12.4, "brick_grey", "conc_band"),
    )
    for idx, (x0, x1, y0, y1, h, wk, tk) in enumerate(south_blocks):
        _context_industrial_block(scope, p, x0, x1, y0, y1, h, wk, tk, seed=450 + idx)


def build_landmark(ir, root):
    """Build all C01 art798 landmark and industrial context architecture."""
    p = _palette(ir)
    _build_enjoy_art_museum(root, p)
    _build_west_monolith_and_annex(root, p)
    _build_east_alley_frontage(root, p)
    _build_district_context(root, p)
