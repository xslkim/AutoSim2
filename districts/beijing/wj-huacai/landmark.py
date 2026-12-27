"""Wave-2 GTA-grade procedural landmark & urban context architecture for BJ03 C08 wj-huacai.

Covers:
1. Wangjing Huacai Commercial Center (望京华彩商业中心) & Holiday Inn Express Portal Tower:
   - Wide front hotel slab tower (lx in [-32.5, -3.8], ly in [60.0, 87.5], z_top = 38.8 m,
     100% uncut in 16:9 Main & Offset) framed by a panel-seamed 3D dark-charcoal fluorocarbon
     aluminum monumental portal (12 mm open-joint shadow seams + deep 0.85 m panelized soffit),
     green backlit square 'H' emblem + white 3D 'Holiday Inn Express' channel letters,
     22 x 12 deeply recessed guestroom window bays (6-tone Low-E transmissive glass, extruded
     mullions, 3D interior slabs/partitions/pleated curtains, and 2 double-height silver-blue
     micro-louvered crown rows), plus 6 bright silver-white vertical aluminum fins on the South
     flank (step_61_s2).
   - 4F commercial mall podium (Z = 0..16.2 m, ly = 54.05..87.5) + 22-seg smooth curved 4F dark
     aluminum-and-glass right corner wing (lx in [-3.8, +9.2]):
     * Orange-gold 'CSC' + crimson-red '望京华彩商业中心' 3D channel letters on 4F fascia;
     * Left/center 2F-4F 6-tone transmissive Low-E glass revealing 4.8 m deep warm-lit mall
       corridors, coffered light coves, glass balustrades, 2 diagonal 3D escalators, interior
       tenant headers, and far-left golden-yellow 2F/3F window accents (step_59_n2);
     * Right 2F-4F architectural burnt-orange faceted vertical-fin promotional banner + recessed
       dark-slate 3D brand cassette directory (呷哺呷哺 / T·ONE / 江边城外 / 汉拿山);
     * 1F deeply recessed dark-granite & clear-glass retail colonnade (吉野家 / COSTA COFFEE /
       STARBUCKS / 呷哺呷哺 / BURGER KING) with stocked warm-lit (emit=2.25) interiors & doors;
     * 3 tapered 16-seg stainless-steel forecourt flagpoles with sculpted 3D cloth flags +
       smooth 28-seg multi-ring lofted 2023 Year-of-the-Rabbit white rabbit mascot on a 2-tier
       octagonal crimson-and-gold lantern plinth at (-5.8, 48.2).
2. Donghuwan (东湖湾) Soaring Narrow-End 26F Residential High-Rise Slab (z_top = 48.7 m, uncut!)
   + Companion Stepped Slabs + Wrought-Iron Perimeter Fence with 3 Crimson Civic Display Cases.
3. North/Left Context (strictly lx >= -47.15 so wy <= 10995.05 < 11000.0): low grey stone
   entrance pavilion, warm terracotta 5F mid-rise, sunlit warm-ivory 7F neoclassical office
   building, and full 4-sided Wangjing horizon & reflection closure inside safe local bounds.
"""

import math


def _palette(ir):
    return {
        # Wangjing Huacai Portal & Aluminum Cassette System
        "hc_joint_dark": ir.mat("hc_joint_dark", "#0d1014", kind="metal", rough=0.45),
        "hc_alu_0": ir.mat("hc_alu_0", "#1f242b", kind="metal", rough=0.33),
        "hc_alu_1": ir.mat("hc_alu_1", "#252b33", kind="metal", rough=0.31),
        "hc_alu_2": ir.mat("hc_alu_2", "#2b313a", kind="metal", rough=0.35),
        "hc_soffit": ir.mat("hc_soffit", "#303741", kind="metal", rough=0.34),
        "hc_silver_fin": ir.mat("hc_silver_fin", "#cfd6df", kind="metal", rough=0.24),
        "hc_mullion": ir.mat("hc_mullion", "#15191e", kind="metal", rough=0.27),
        "hc_sash": ir.mat("hc_sash", "#242a32", kind="metal", rough=0.30),
        "hc_spandrel": ir.mat("hc_spandrel", "#1a2129", kind="plain", rough=0.42),
        "hc_granite_dark": ir.mat("hc_granite_dark", "#1c1f24", kind="stone", rough=0.36),
        "hc_granite_step": ir.mat("hc_granite_step", "#353940", kind="stone", rough=0.54),
        # 6-tone Transmissive Low-E Hotel & Mall IGU Shimmer (kind="glass", zero opaque coplanar!)
        "hc_glass_0": ir.mat("hc_glass_0", "#1e2f3f", kind="glass", rough=0.05),
        "hc_glass_1": ir.mat("hc_glass_1", "#233648", kind="glass", rough=0.04),
        "hc_glass_2": ir.mat("hc_glass_2", "#283d51", kind="glass", rough=0.06),
        "hc_glass_3": ir.mat("hc_glass_3", "#1b2b3a", kind="glass", rough=0.05),
        "hc_glass_4": ir.mat("hc_glass_4", "#2d445a", kind="glass", rough=0.05),
        "hc_glass_5": ir.mat("hc_glass_5", "#213344", kind="glass", rough=0.06),
        "hc_clear_glass": ir.mat("hc_clear_glass", "#2a3844", kind="glass", rough=0.04),
        # Hotel & Mall Deep 3D Interiors
        "hc_room_dark": ir.mat("hc_room_dark", "#1e232a", kind="plain", rough=0.82),
        "hc_room_slab": ir.mat("hc_room_slab", "#464c54", kind="plain", rough=0.70),
        "hc_room_warm": ir.mat("hc_room_warm", "#c8c0b2", kind="plain", rough=0.68, emit=0.12),
        "hc_curtain_cream": ir.mat("hc_curtain_cream", "#cfc8bc", kind="plain", rough=0.76),
        "hc_curtain_slate": ir.mat("hc_curtain_slate", "#6f7d8c", kind="plain", rough=0.72),
        "hc_crown_louver": ir.mat("hc_crown_louver", "#88a0b8", kind="metal", rough=0.28),
        "hc_crown_back": ir.mat("hc_crown_back", "#4c5d70", kind="plain", rough=0.52),
        "hc_mall_floor": ir.mat("hc_mall_floor", "#8c8479", kind="stone", rough=0.48),
        "hc_mall_wall": ir.mat("hc_mall_wall", "#3c3128", kind="plain", rough=0.72),
        "hc_mall_wood": ir.mat("hc_mall_wood", "#6e4e35", kind="plain", rough=0.58),
        "hc_mall_cove": ir.mat("hc_mall_cove", "#f5c77e", kind="plain", rough=0.40, emit=0.82),
        "hc_mall_header": ir.mat("hc_mall_header", "#f2c684", kind="plain", rough=0.42, emit=0.75),
        "hc_wing_dark": ir.mat("hc_wing_dark", "#1d2229", kind="plain", rough=0.65),
        "hc_wing_glass": ir.mat("hc_wing_glass", "#182430", kind="facade_glass", rough=0.05),
        "hc_shop_glow": ir.mat("hc_shop_glow", "#ffd99c", kind="plain", rough=0.32, emit=2.05),
        "hc_steel_bright": ir.mat("hc_steel_bright", "#d6dce2", kind="metal", rough=0.18),
        "hc_escalator_step": ir.mat("hc_escalator_step", "#3a3f46", kind="metal", rough=0.38),
        # Signage & Architectural Promotional / Brand Cassette Directory
        "hc_hi_green": ir.mat("hc_hi_green", "#1d753b", kind="plain", rough=0.36, emit=0.38),
        "hc_hi_lime": ir.mat("hc_hi_lime", "#c8f7b0", kind="plain", rough=0.28, emit=0.75),
        "hc_sign_white": ir.mat("hc_sign_white", "#f6f7f9", kind="plain", rough=0.28, emit=0.82),
        "hc_csc_orange": ir.mat("hc_csc_orange", "#f47920", kind="plain", rough=0.32, emit=0.78),
        "hc_csc_red": ir.mat("hc_csc_red", "#e2291d", kind="plain", rough=0.32, emit=0.72),
        "ad_rust_base": ir.mat("ad_rust_base", "#7a2912", kind="plain", rough=0.58),
        "ad_rust_fin0": ir.mat("ad_rust_fin0", "#b64218", kind="metal", rough=0.42),
        "ad_rust_fin1": ir.mat("ad_rust_fin1", "#d45a21", kind="metal", rough=0.38),
        "ad_rust_amber": ir.mat("ad_rust_amber", "#e88a25", kind="plain", rough=0.40, emit=0.32),
        "ad_dir_frame": ir.mat("ad_dir_frame", "#1a1a1f", kind="metal", rough=0.36),
        "ad_dir_box": ir.mat("ad_dir_box", "#252329", kind="plain", rough=0.48),
        "ad_tone_gold": ir.mat("ad_tone_gold", "#f7a824", kind="plain", rough=0.28, emit=0.92),
        "ad_sbux_green": ir.mat("ad_sbux_green", "#0b6b45", kind="plain", rough=0.34, emit=0.58),
        "ad_costa_plum": ir.mat("ad_costa_plum", "#5e1928", kind="plain", rough=0.44, emit=0.30),
        "ad_yellow_acc": ir.mat("ad_yellow_acc", "#ecc132", kind="plain", rough=0.40, emit=0.48),
        # Mascot & Forecourt Flagpoles
        "rb_white": ir.mat("rb_white", "#f6f5f0", kind="plain", rough=0.22),
        "rb_pink": ir.mat("rb_pink", "#efb0b6", kind="plain", rough=0.30),
        "rb_eye": ir.mat("rb_eye", "#151619", kind="plain", rough=0.12),
        "rb_crimson": ir.mat("rb_crimson", "#b81d18", kind="plain", rough=0.34, emit=0.16),
        "rb_gold": ir.mat("rb_gold", "#e8b938", kind="metal", rough=0.24),
        "rb_gold_emit": ir.mat("rb_gold_emit", "#ffd662", kind="plain", rough=0.28, emit=0.72),
        "flag_red": ir.mat("flag_red", "#c9201d", kind="plain", rough=0.58),
        "flag_blue": ir.mat("flag_blue", "#1d5aa6", kind="plain", rough=0.58),
        "flag_teal": ir.mat("flag_teal", "#167a5b", kind="plain", rough=0.58),
        # Donghuwan 26F Residential High-Rise Complex
        "dh_taupe_spine": ir.mat("dh_taupe_spine", "#8d7f71", kind="plain", rough=0.70),
        "dh_taupe_band": ir.mat("dh_taupe_band", "#9f9182", kind="plain", rough=0.62),
        "dh_gable_band": ir.mat("dh_gable_band", "#6e574d", kind="plain", rough=0.70),
        "dh_gable_glass": ir.mat("dh_gable_glass", "#263642", kind="facade_glass", rough=0.07),
        "dh_taupe_dark": ir.mat("dh_taupe_dark", "#6b5f54", kind="plain", rough=0.74),
        "dh_brick_0": ir.mat("dh_brick_0", "#5d352d", kind="plain", rough=0.76),
        "dh_brick_1": ir.mat("dh_brick_1", "#683c33", kind="plain", rough=0.74),
        "dh_base_stone": ir.mat("dh_base_stone", "#6d6257", kind="stone", rough=0.64),
        "dh_sash": ir.mat("dh_sash", "#252322", kind="metal", rough=0.34),
        "dh_ac_body": ir.mat("dh_ac_body", "#cfc9bf", kind="metal", rough=0.46),
        "dh_ac_grille": ir.mat("dh_ac_grille", "#353432", kind="metal", rough=0.50),
        # 6-tone Daytime Sky-Reflective Residential Bay Glazing
        "dh_sky_0": ir.mat("dh_sky_0", "#567894", kind="facade_glass", rough=0.06),
        "dh_sky_1": ir.mat("dh_sky_1", "#6487a4", kind="facade_glass", rough=0.05),
        "dh_sky_2": ir.mat("dh_sky_2", "#7296b3", kind="facade_glass", rough=0.07),
        "dh_sky_3": ir.mat("dh_sky_3", "#4b6b85", kind="facade_glass", rough=0.06),
        "dh_sky_4": ir.mat("dh_sky_4", "#7fa3bf", kind="facade_glass", rough=0.06),
        "dh_sky_5": ir.mat("dh_sky_5", "#5d809c", kind="facade_glass", rough=0.07),
        # North/Left & 360-deg Wangjing Context
        "ctx_pav_stone": ir.mat("ctx_pav_stone", "#57585b", kind="stone", rough=0.58),
        "ctx_pav_trim": ir.mat("ctx_pav_trim", "#737579", kind="stone", rough=0.50),
        "ctx_terra": ir.mat("ctx_terra", "#9c5340", kind="plain", rough=0.72),
        "ctx_terra_dark": ir.mat("ctx_terra_dark", "#7c3f30", kind="plain", rough=0.75),
        "ctx_ivory": ir.mat("ctx_ivory", "#eee9df", kind="plain", rough=0.60),
        "ctx_ivory_trim": ir.mat("ctx_ivory_trim", "#d5cec0", kind="stone", rough=0.56),
        "ctx_slate": ir.mat("ctx_slate", "#464d56", kind="plain", rough=0.66),
        "ctx_warm_grey": ir.mat("ctx_warm_grey", "#8a857d", kind="plain", rough=0.68),
        "site_plinth": ir.mat("site_plinth", "#52555a", kind="stone", rough=0.76),
        "iron_fence": ir.mat("iron_fence", "#202327", kind="metal", rough=0.36),
        "civic_red": ir.mat("civic_red", "#8f1d19", kind="metal", rough=0.38),
        "civic_board": ir.mat("civic_board", "#f2efe9", kind="plain", rough=0.45, emit=0.25),
    }


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    """Vertical quad whose outward normal is +90 deg CW from (x0,y0)->(x1,y1)."""
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _sash_frame_y(scope, x0, x1, y_face, z0, z1, fw, fd, mat, mid_v=False, mid_h=None):
    """True 4-bar hollow 3D window sash along a constant-Y plane."""
    cx = 0.5 * (x0 + x1)
    cz = 0.5 * (z0 + z1)
    w = x1 - x0
    h = z1 - z0
    scope.box((cx, y_face, z0 + 0.5 * fw), (w, fd, fw), mat)
    scope.box((cx, y_face, z1 - 0.5 * fw), (w, fd, fw), mat)
    scope.box((x0 + 0.5 * fw, y_face, cz), (fw, fd, h - 2.0 * fw), mat)
    scope.box((x1 - 0.5 * fw, y_face, cz), (fw, fd, h - 2.0 * fw), mat)
    if mid_v:
        scope.box((cx, y_face, cz), (0.85 * fw, 0.85 * fd, h - 2.0 * fw), mat)
    if mid_h is not None:
        scope.box((cx, y_face, mid_h), (w - 2.0 * fw, 0.85 * fd, 0.85 * fw), mat)


def _sash_frame_x(scope, x_face, y0, y1, z0, z1, fw, fd, mat, mid_v=False, mid_h=None):
    """True 4-bar hollow 3D window sash along a constant-X plane."""
    cy = 0.5 * (y0 + y1)
    cz = 0.5 * (z0 + z1)
    w = y1 - y0
    h = z1 - z0
    scope.box((x_face, cy, z0 + 0.5 * fw), (fd, w, fw), mat)
    scope.box((x_face, cy, z1 - 0.5 * fw), (fd, w, fw), mat)
    scope.box((x_face, y0 + 0.5 * fw, cz), (fd, fw, h - 2.0 * fw), mat)
    scope.box((x_face, y1 - 0.5 * fw, cz), (fd, fw, h - 2.0 * fw), mat)
    if mid_v:
        scope.box((x_face, cy, cz), (0.85 * fd, 0.85 * fw, h - 2.0 * fw), mat)
    if mid_h is not None:
        scope.box((x_face, cy, mid_h), (0.85 * fd, w - 2.0 * fw, 0.85 * fw), mat)


def _cassette_grid_y(scope, x0, x1, y_face, z0, z1, nx, nz, depth, gap, mats, sign=-1.0):
    """Open-joint 3D aluminum cassette cladding along constant-Y face (sign=-1 faces -Y)."""
    dx = (x1 - x0) / nx
    dz = (z1 - z0) / nz
    for ix in range(nx):
        for iz in range(nz):
            cx = x0 + (ix + 0.5) * dx
            cz = z0 + (iz + 0.5) * dz
            m = mats[(ix * 3 + iz * 5) % len(mats)]
            scope.box((cx, y_face + 0.5 * sign * depth, cz),
                      (dx - gap, depth, dz - gap), m)


def _cassette_grid_x(scope, x_face, y0, y1, z0, z1, ny, nz, depth, gap, mats, sign=1.0):
    """Open-joint 3D aluminum cassette cladding along constant-X face (sign=+1 faces +X)."""
    dy = (y1 - y0) / ny
    dz = (z1 - z0) / nz
    for iy in range(ny):
        for iz in range(nz):
            cy = y0 + (iy + 0.5) * dy
            cz = z0 + (iz + 0.5) * dz
            m = mats[(iy * 3 + iz * 5) % len(mats)]
            scope.box((x_face + 0.5 * sign * depth, cy, cz),
                      (depth, dy - gap, dz - gap), m)


def _ac_unit_y(scope, p, cx, y_wall, cz, sign=-1.0):
    """3D wall-bracketed split-system AC condenser unit with 12-seg fan shroud on a constant-Y wall."""
    yc = y_wall + sign * 0.22
    scope.box((cx, yc, cz), (0.84, 0.34, 0.58), p["dh_ac_body"])
    qy = yc + sign * 0.172
    scope.cylinder((cx - 0.15, qy, cz), (cx - 0.15, qy + sign * 0.022, cz), 0.19, p["dh_ac_grille"], segments=12)
    scope.box((cx + 0.24, qy + sign * 0.01, cz + 0.08), (0.18, 0.02, 0.28), p["dh_ac_grille"])
    for sl in (-0.12, -0.04, 0.04, 0.12):
        scope.box((cx - 0.15, qy + sign * 0.026, cz + sl), (0.34, 0.012, 0.02), p["dh_sash"])
    for bx in (cx - 0.30, cx + 0.30):
        scope.box((bx, y_wall + sign * 0.19, cz - 0.31), (0.05, 0.36, 0.05), p["dh_sash"])
        scope.box((bx, y_wall + sign * 0.03, cz - 0.14), (0.05, 0.05, 0.34), p["dh_sash"])


def _ac_unit_x(scope, p, x_wall, cy, cz, sign=-1.0):
    """3D wall-bracketed split-system AC condenser unit with 12-seg fan shroud on a constant-X wall."""
    xc = x_wall + sign * 0.22
    scope.box((xc, cy, cz), (0.34, 0.84, 0.58), p["dh_ac_body"])
    qx = xc + sign * 0.172
    scope.cylinder((qx, cy - 0.15, cz), (qx + sign * 0.022, cy - 0.15, cz), 0.19, p["dh_ac_grille"], segments=12)
    scope.box((qx + sign * 0.01, cy + 0.24, cz + 0.08), (0.02, 0.18, 0.28), p["dh_ac_grille"])
    for sl in (-0.12, -0.04, 0.04, 0.12):
        scope.box((qx + sign * 0.026, cy - 0.15, cz + sl), (0.012, 0.34, 0.02), p["dh_sash"])
    for by in (cy - 0.30, cy + 0.30):
        scope.box((x_wall + sign * 0.19, by, cz - 0.31), (0.36, 0.05, 0.05), p["dh_sash"])
        scope.box((x_wall + sign * 0.03, by, cz - 0.14), (0.05, 0.05, 0.34), p["dh_sash"])


def _pleated_curtain_y(scope, x0, x1, y_c, z0, z1, n_folds, amp, mat):
    """Corrugated 3D pleated hotel drapery visible behind transmissive guestroom glass."""
    verts = []
    faces = []
    for k in range(n_folds + 1):
        xk = x0 + (x1 - x0) * (k / n_folds)
        yk = y_c + (amp if k % 2 == 0 else -amp)
        verts.append((xk, yk, z0))
        verts.append((xk, yk, z1))
    for k in range(n_folds):
        b = 2 * k
        faces.append((b, b + 2, b + 3, b + 1))
    scope.mesh(verts, faces, mat, smooth=True)


def _loft_rings(scope, rings, mat, cap_bot=False, cap_top=False):
    """Smooth-shaded quad loft through list of equal-length 3D vertex rings."""
    n_seg = len(rings[0])
    verts = []
    for r in rings:
        verts.extend(r)
    faces = []
    for ri in range(len(rings) - 1):
        b0 = ri * n_seg
        b1 = (ri + 1) * n_seg
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            faces.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
    if cap_bot:
        c_idx = len(verts)
        bx = sum(v[0] for v in rings[0]) / n_seg
        by = sum(v[1] for v in rings[0]) / n_seg
        bz = sum(v[2] for v in rings[0]) / n_seg
        verts.append((bx, by, bz))
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            faces.append((c_idx, jn, j))
    if cap_top:
        c_idx = len(verts)
        top_b = (len(rings) - 1) * n_seg
        tx = sum(v[0] for v in rings[-1]) / n_seg
        ty = sum(v[1] for v in rings[-1]) / n_seg
        tz = sum(v[2] for v in rings[-1]) / n_seg
        verts.append((tx, ty, tz))
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            faces.append((c_idx, top_b + j, top_b + jn))
    scope.mesh(verts, faces, mat, smooth=True)


def _build_site_plinths_and_donghuwan_fence(scope, p):
    """Ground-sealing parcel plinths (clear of @street roads/parking/plaza) + Donghuwan fence & 3 civic cases."""
    # 1. North-West parcel plinth outside @street parking lot (lx in [-47.0, -33.7], ly in [24.0, 55.0])
    scope.box((-40.35, 39.5, 0.065), (13.3, 31.0, 0.13), p["site_plinth"])
    # 2. North-East parcel plinth behind @street forecourt plaza (lx in [-47.0, +9.4], ly in [55.0, 218.0])
    scope.box((-18.8, 136.5, 0.065), (56.4, 163.0, 0.13), p["site_plinth"])
    # 3. South-East Donghuwan residential parcel plinth south of E-W cross-street (lx in [21.9, 202.0], ly in [23.8, 218.0])
    scope.box((111.95, 120.9, 0.07), (180.1, 194.2, 0.14), p["site_plinth"])

    # 4. Donghuwan Street Perimeter Wrought-Iron Fence (ly = 24.15, lx in [22.2, 110.0])
    #    + 3 Crimson-Red Glazed Civic Display Cases (step_61_s2 right at lx = 27.6, 33.8, 40.0, ly = 23.85!)
    scope.box((66.1, 24.15, 0.30), (87.8, 0.38, 0.46), p["dh_base_stone"])
    scope.box((66.1, 24.15, 0.56), (87.9, 0.44, 0.07), p["dh_taupe_band"])
    for i in range(16):
        px = 22.5 + i * 5.8
        scope.box((px, 24.15, 1.18), (0.52, 0.52, 2.12), p["dh_base_stone"])
        scope.box((px, 24.15, 2.28), (0.64, 0.64, 0.12), p["dh_taupe_band"])
        if i < 15:
            mid_x = px + 2.9
            scope.box((mid_x, 24.15, 2.02), (5.28, 0.06, 0.06), p["iron_fence"])
            scope.box((mid_x, 24.15, 1.84), (5.28, 0.05, 0.04), p["iron_fence"])
            scope.box((mid_x, 24.15, 0.68), (5.28, 0.06, 0.06), p["iron_fence"])
            for r in range(14):
                rx = px + 0.44 + r * 0.378
                scope.box((rx, 24.15, 1.38), (0.036, 0.036, 1.46), p["iron_fence"])
                scope.box((rx, 24.15, 2.15), (0.06, 0.06, 0.10), p["rb_gold"])

    # 3 Crimson-Red Glazed Community Civic Display Cases (step_61_s2!)
    case_specs = [
        (27.6, "东湖湾文明社区", p["rb_crimson"]),
        (33.8, "望京街道宣传栏", p["civic_board"]),
        (40.0, "社会主义核心价值观", p["rb_crimson"]),
    ]
    for cx, ctxt, panel_mat in case_specs:
        yc = 23.82
        # Left & right crimson steel posts
        for sx in (-1.75, 1.75):
            scope.box((cx + sx, yc, 1.24), (0.12, 0.14, 2.48), p["civic_red"])
        # Display box cabinet (Z = 0.86..2.30)
        scope.box((cx, yc + 0.05, 1.58), (3.44, 0.16, 1.44), p["civic_red"])
        # Illuminated internal poster panel (recessed behind clear glass!)
        _quad_v(scope, cx - 1.56, yc - 0.04, cx + 1.56, yc - 0.04, 0.96, 2.18, panel_mat)
        if panel_mat == p["civic_board"]:
            _quad_v(scope, cx - 1.46, yc - 0.05, cx - 0.10, yc - 0.05, 1.12, 2.02, p["rb_crimson"])
        else:
            _quad_v(scope, cx - 1.38, yc - 0.05, cx + 1.38, yc - 0.05, 1.06, 1.42, p["civic_board"])
        scope.text_3d(
            ctxt,
            (cx, yc - 0.06, 1.78),
            0.24,
            p["hc_sign_white"] if panel_mat != p["civic_board"] else p["rb_gold_emit"],
            local_yaw=0.0,
            max_width=2.85,
            bold=True,
            depth=0.03,
        )
        # Clear protective glazing proud of poster by 0.06 m (zero coplanar!)
        _quad_v(scope, cx - 1.58, yc - 0.11, cx + 1.58, yc - 0.11, 0.94, 2.20, p["hc_clear_glass"])
        _sash_frame_y(scope, cx - 1.62, cx + 1.62, yc - 0.11, 0.92, 2.22, 0.05, 0.05, p["civic_red"], mid_v=True)
        # Eaved crimson rain canopy & gold trim
        scope.box((cx, yc - 0.04, 2.36), (3.86, 0.48, 0.10), p["civic_red"])
        scope.box((cx, yc - 0.06, 2.44), (3.94, 0.54, 0.06), p["rb_gold"])

    # Return fence along E-W cross-street south sidewalk edge (lx = 22.15, ly in [24.2, 52.0])
    scope.box((22.15, 38.1, 0.30), (0.38, 27.8, 0.46), p["dh_base_stone"])
    for j in range(6):
        py = 24.5 + j * 5.45
        scope.box((22.15, py, 1.18), (0.52, 0.52, 2.12), p["dh_base_stone"])
        scope.box((22.15, py, 2.28), (0.64, 0.64, 0.12), p["dh_taupe_band"])
        if j < 5:
            mid_y = py + 2.725
            scope.box((22.15, mid_y, 2.02), (0.06, 4.92, 0.06), p["iron_fence"])
            scope.box((22.15, mid_y, 0.68), (0.06, 4.92, 0.06), p["iron_fence"])
            for r in range(11):
                ry = py + 0.48 + r * 0.45
                scope.box((22.15, ry, 1.38), (0.036, 0.036, 1.46), p["iron_fence"])


def _build_forecourt_flagpoles_and_rabbit_mascot(scope, p):
    """3 tapered stainless forecourt flagpoles (step_59_n2) + 28-seg smooth lofted 2023 Rabbit Mascot."""
    # 1. Three Tapered Stainless-Steel Forecourt Flagpoles (lx = -20.4, -18.5, -16.6, ly = 48.0)
    pole_specs = [
        (-20.4, 11.8, p["flag_blue"]),
        (-18.5, 12.7, p["flag_red"]),
        (-16.6, 11.8, p["flag_teal"]),
    ]
    n_pseg = 16
    for px, ph, fmat in pole_specs:
        py = 48.0
        # Stepped dark-granite plinth grounded at Z = 0.00
        scope.box((px, py, 0.18), (0.76, 0.76, 0.36), p["hc_granite_dark"])
        scope.box((px, py, 0.42), (0.54, 0.54, 0.14), p["hc_granite_step"])
        scope.cylinder((px, py, 0.49), (px, py, 0.73), 0.14, p["hc_steel_bright"], segments=n_pseg)
        # Smooth tapered 16-seg stainless-steel mast
        mast_rings = []
        for k in range(6):
            t = k / 5.0
            zk = 0.70 + t * (ph - 0.70)
            rk = 0.072 * (1.0 - 0.56 * t)
            ring = [
                (px + rk * math.cos(2.0 * math.pi * j / n_pseg),
                 py + rk * math.sin(2.0 * math.pi * j / n_pseg),
                 zk)
                for j in range(n_pseg)
            ]
            mast_rings.append(ring)
        _loft_rings(scope, mast_rings, p["hc_steel_bright"], cap_top=True)
        # Finial sphere (4-ring loft)
        fin_rings = []
        for k in range(5):
            ang = -0.45 * math.pi + 0.90 * math.pi * (k / 4.0)
            rk = 0.085 * math.cos(ang)
            zk = ph + 0.08 + 0.085 * math.sin(ang)
            fin_rings.append([
                (px + rk * math.cos(2.0 * math.pi * j / n_pseg),
                 py + rk * math.sin(2.0 * math.pi * j / n_pseg),
                 zk)
                for j in range(n_pseg)
            ])
        _loft_rings(scope, fin_rings, p["hc_steel_bright"], cap_bot=True, cap_top=True)

        # Sculpted 3D multi-wave cloth flag draping naturally in winter breeze
        f_verts = []
        f_faces = []
        nu, nv = 8, 6
        for iv in range(nv + 1):
            tv = iv / nv
            zf = ph - 0.18 - tv * 1.65
            for iu in range(nu + 1):
                tu = iu / nu
                reach = tu * (1.15 - 0.25 * tv)
                wave = 0.14 * math.sin(2.4 * math.pi * tu + 1.1 * tv) * tu
                fx = px + 0.05 + 0.78 * reach
                fy = py - 0.36 * reach + wave
                f_verts.append((fx, fy, zf - 0.22 * tu * tu))
        stride = nu + 1
        for iv in range(nv):
            for iu in range(nu):
                a = iv * stride + iu
                b = a + 1
                c = a + stride + 1
                d = a + stride
                f_faces.append((a, b, c, d))
                f_faces.append((d, c, b, a))
        scope.mesh(f_verts, f_faces, fmat, smooth=True)

    # 2. 2023 Year-of-the-Rabbit Festive Plinth & Smooth Multi-Ring Lofted 3D White Rabbit Mascot
    #    Centered at (-5.8, 48.2) right in front of the burnt-orange ad banner (step_57 & step_59!)
    rx, ry = -5.8, 48.2

    def _oct_poly(cx, cy, rad):
        return [
            (cx + rad * math.cos(math.pi / 8.0 + k * math.pi / 4.0),
             cy + rad * math.sin(math.pi / 8.0 + k * math.pi / 4.0))
            for k in range(8)
        ]

    # Grounded 2-tier octagonal crimson-and-gold lantern pedestal (Z = 0.00..2.82 m)
    scope.prism(_oct_poly(rx, ry, 1.92), 0.00, 0.34, p["hc_granite_dark"])
    scope.prism(_oct_poly(rx, ry, 1.76), 0.34, 0.48, p["rb_gold"])
    scope.prism(_oct_poly(rx, ry, 1.62), 0.48, 1.66, p["rb_crimson"])
    scope.prism(_oct_poly(rx, ry, 1.74), 1.66, 1.82, p["rb_gold"])
    scope.prism(_oct_poly(rx, ry, 1.38), 1.82, 2.66, p["rb_crimson"])
    scope.prism(_oct_poly(rx, ry, 1.52), 2.66, 2.82, p["rb_gold"])

    # 8 golden corner colonnettes & 8 miniature hanging festive red-and-gold lanterns
    for k in range(8):
        ang = math.pi / 8.0 + k * math.pi / 4.0
        kx = rx + 1.58 * math.cos(ang)
        ky = ry + 1.58 * math.sin(ang)
        scope.cylinder((kx, ky, 0.48), (kx, ky, 1.66), 0.065, p["rb_gold"], segments=12)
        lx = rx + 1.48 * math.cos(ang)
        ly = ry + 1.48 * math.sin(ang)
        scope.cylinder((lx, ly, 2.38), (lx, ly, 2.66), 0.02, p["rb_gold"], segments=8)
        # Mini hanging lantern sphere
        lan_rings = []
        for s in range(5):
            sa = -0.44 * math.pi + 0.88 * math.pi * (s / 4.0)
            lr = 0.14 * math.cos(sa)
            lz = 2.24 + 0.11 * math.sin(sa)
            lan_rings.append([
                (lx + lr * math.cos(2.0 * math.pi * j / 12),
                 ly + lr * math.sin(2.0 * math.pi * j / 12),
                 lz)
                for j in range(12)
            ])
        _loft_rings(scope, lan_rings, p["hc_csc_red"], cap_bot=True, cap_top=True)
        scope.cylinder((lx, ly, 2.34), (lx, ly, 2.38), 0.065, p["rb_gold"], segments=12)
        scope.cylinder((lx, ly, 2.10), (lx, ly, 2.14), 0.065, p["rb_gold"], segments=12)
        scope.cylinder((lx, ly, 1.94), (lx, ly, 2.10), 0.018, p["rb_gold"], segments=8)

    # Front (-Y) festive plaque '2023 新春大吉' on pedestal (local_yaw=0.0, non-mirrored!)
    scope.box((rx, ry - 1.53, 1.08), (1.72, 0.10, 0.86), p["rb_crimson"])
    _sash_frame_y(scope, rx - 0.90, rx + 0.90, ry - 1.56, 0.62, 1.54, 0.06, 0.06, p["rb_gold"])
    scope.text_3d("2023", (rx, ry - 1.60, 1.24), 0.28, p["rb_gold_emit"],
                  local_yaw=0.0, max_width=1.40, bold=True, depth=0.04)
    scope.text_3d("新春大吉", (rx, ry - 1.60, 0.88), 0.28, p["rb_gold_emit"],
                  local_yaw=0.0, max_width=1.52, bold=True, depth=0.04)

    # Smooth 28-seg Multi-Ring Lofted White Rabbit Torso (Z = 2.80..4.35 m)
    n_rb = 28
    torso_profile = [
        (2.80, 0.72, 0.66, 0.00),
        (2.96, 0.88, 0.82, -0.02),
        (3.22, 0.94, 0.88, -0.04),
        (3.54, 0.86, 0.80, -0.03),
        (3.86, 0.72, 0.68, -0.01),
        (4.14, 0.56, 0.54, 0.00),
        (4.32, 0.44, 0.42, 0.00),
    ]
    torso_rings = []
    for zk, rx_s, ry_s, dy_off in torso_profile:
        torso_rings.append([
            (rx + rx_s * math.cos(2.0 * math.pi * j / n_rb),
             ry + dy_off + ry_s * math.sin(2.0 * math.pi * j / n_rb),
             zk)
            for j in range(n_rb)
        ])
    _loft_rings(scope, torso_rings, p["rb_white"], cap_bot=True, cap_top=True)

    # Festive crimson-and-gold vest band & collar around rabbit's chest
    vest_rings = []
    for zk, rx_s, ry_s in ((3.46, 0.89, 0.83), (3.72, 0.80, 0.75), (3.98, 0.67, 0.63)):
        vest_rings.append([
            (rx + rx_s * math.cos(2.0 * math.pi * j / n_rb),
             ry - 0.02 + ry_s * math.sin(2.0 * math.pi * j / n_rb),
             zk)
            for j in range(n_rb)
        ])
    _loft_rings(scope, vest_rings, p["rb_crimson"])

    # Smooth 28-seg Multi-Ring Lofted Chubby Rabbit Head (Z = 4.18..5.34 m)
    head_rings = []
    for k in range(10):
        t = k / 9.0
        ang = -0.46 * math.pi + 0.92 * math.pi * t
        c = math.cos(ang)
        cheek = 1.14 if t < 0.48 else 1.0
        rx_h = 0.74 * c * cheek
        ry_h = 0.68 * c
        zh = 4.76 + 0.58 * math.sin(ang)
        head_rings.append([
            (rx + rx_h * math.cos(2.0 * math.pi * j / n_rb),
             ry - 0.04 + ry_h * math.sin(2.0 * math.pi * j / n_rb),
             zh)
            for j in range(n_rb)
        ])
    _loft_rings(scope, head_rings, p["rb_white"], cap_bot=True, cap_top=True)

    # Two Tall Smooth-Lofted Upright Rabbit Ears (Z = 5.18..6.22 m) + Coral-Pink Inner Hollows
    n_ear = 18
    for sign_x in (-1.0, 1.0):
        ear_rings = []
        pink_rings = []
        for k in range(8):
            t = k / 7.0
            ze = 5.18 + t * 1.04
            taper = math.sin(math.pi * (0.12 + 0.82 * t))
            ex_c = rx + sign_x * (0.27 + 0.12 * t)
            ey_c = ry - 0.02 + 0.04 * t
            ew = 0.19 * taper
            ed = 0.11 * taper
            yaw_e = sign_x * 0.18
            ce, se = math.cos(yaw_e), math.sin(yaw_e)
            ring_w = []
            ring_p = []
            for j in range(n_ear):
                a = 2.0 * math.pi * j / n_ear
                lx_e = ew * math.cos(a)
                ly_e = ed * math.sin(a)
                ring_w.append((ex_c + lx_e * ce - ly_e * se, ey_c + lx_e * se + ly_e * ce, ze))
                px_e = 0.62 * ew * math.cos(a)
                py_e = 0.35 * ed * math.sin(a) - 0.075 * taper
                ring_p.append((ex_c + px_e * ce - py_e * se, ey_c + px_e * se + py_e * ce, ze))
            ear_rings.append(ring_w)
            if 1 <= k <= 6:
                pink_rings.append(ring_p)
        _loft_rings(scope, ear_rings, p["rb_white"], cap_bot=True, cap_top=True)
        _loft_rings(scope, pink_rings, p["rb_pink"], cap_bot=True, cap_top=True)

    # Glossy dark eyes, pink nose, raised paws holding golden ingot & fluffy tail (all smooth lofts)
    def _ellipsoid(cx, cy, cz, sx, sy, sz, mat, seg=14):
        rings = []
        for k in range(6):
            ang = -0.45 * math.pi + 0.90 * math.pi * (k / 5.0)
            ca = math.cos(ang)
            zk = cz + sz * math.sin(ang)
            rings.append([
                (cx + sx * ca * math.cos(2.0 * math.pi * j / seg),
                 cy + sy * ca * math.sin(2.0 * math.pi * j / seg),
                 zk)
                for j in range(seg)
            ])
        _loft_rings(scope, rings, mat, cap_bot=True, cap_top=True)

    for sign_x in (-1.0, 1.0):
        _ellipsoid(rx + sign_x * 0.28, ry - 0.66, 4.82, 0.075, 0.055, 0.095, p["rb_eye"])
        _ellipsoid(rx + sign_x * 0.44, ry - 0.62, 4.66, 0.10, 0.04, 0.065, p["rb_pink"])
        # Raised festive front paws & rounded hind feet
        _ellipsoid(rx + sign_x * 0.46, ry - 0.58, 3.74, 0.20, 0.34, 0.18, p["rb_white"])
        _ellipsoid(rx + sign_x * 0.44, ry - 0.42, 2.94, 0.24, 0.42, 0.16, p["rb_white"])
    _ellipsoid(rx, ry - 0.72, 4.68, 0.08, 0.06, 0.055, p["rb_pink"])
    _ellipsoid(rx, ry - 0.76, 3.72, 0.34, 0.20, 0.16, p["rb_gold"])  # Festive gold ingot
    _ellipsoid(rx, ry + 0.86, 3.08, 0.24, 0.22, 0.22, p["rb_white"])  # Fluffy tail


def _build_huacai_center(scope, p):
    """Wangjing Huacai Commercial Center: 4F podium + ad wall + curved wing + uncut portal tower."""
    alu_mats = (p["hc_alu_0"], p["hc_alu_1"], p["hc_alu_2"])
    glass_mats = (
        p["hc_glass_0"], p["hc_glass_1"], p["hc_glass_2"],
        p["hc_glass_3"], p["hc_glass_4"], p["hc_glass_5"],
    )

    # =========================================================================
    # A. 4F COMMERCIAL MALL PODIUM (lx in [-32.5, -3.8], ly in [54.05, 87.5], Z = 0.0..16.2 m)
    # =========================================================================
    # Rear dark core volume behind the 4.8 m deep front atrium (ly in [59.0, 87.5])
    scope.box((-18.15, 73.25, 8.10), (28.7, 28.5, 16.20), p["hc_joint_dark"])
    # Left (-X = -32.5) podium side cladding in 3D cassettes
    scope.box((-32.15, 56.60, 8.10), (0.70, 5.10, 16.20), p["hc_joint_dark"])
    _cassette_grid_x(scope, -32.50, 54.05, 60.20, 0.20, 16.15, 5, 11, 0.04, 0.014, alu_mats, sign=-1.0)

    # 1. Deep Warm-Lit 2F-4F Mall Atrium Interior (lx in [-31.8, -11.4], ly in [54.35, 59.0], Z = 4.40..13.55)
    _quad_v(scope, -31.8, 58.96, -11.4, 58.96, 4.40, 13.55, p["hc_mall_wall"])
    mall_z = [4.40, 7.45, 10.50, 13.55]
    for fi in range(3):
        zf0, zf1 = mall_z[fi], mall_z[fi + 1]
        # Polished mall floor slab (starts at ly = 54.42, clear behind glass at ly = 54.18!)
        scope.box((-21.6, 56.70, zf0 + 0.11), (20.3, 4.52, 0.22), p["hc_mall_floor"])
        # Glass atrium balustrade + stainless posts & handrail along gallery edge (ly = 55.10)
        _quad_v(scope, -31.2, 55.10, -12.0, 55.10, zf0 + 0.24, zf0 + 1.12, p["hc_clear_glass"])
        scope.box((-21.6, 55.10, zf0 + 1.14), (19.2, 0.08, 0.06), p["hc_steel_bright"])
        for bpx in range(-31, -11, 2):
            scope.box((float(bpx), 55.08, zf0 + 0.68), (0.05, 0.06, 0.90), p["hc_steel_bright"])
        # Warm golden-amber coffered ceiling light coves + recessed circular LED downlights
        scope.box((-21.6, 56.65, zf1 - 0.14), (19.8, 4.30, 0.14), p["hc_mall_cove"])
        for dlx in range(-30, -12, 3):
            for dly in (55.2, 57.6):
                scope.cylinder((float(dlx) + 0.3, dly, zf1 - 0.22),
                               (float(dlx) + 0.3, dly, zf1 - 0.19), 0.14, p["hc_mall_cove"], segments=10)
        for cx in (-28.8, -24.2, -19.6, -15.0):
            scope.box((cx, 56.90, 0.5 * (zf0 + zf1)), (0.58, 0.58, zf1 - zf0 - 0.34), p["hc_mall_wood"])
            # Illuminated rear shopfront header & shelving along ly = 58.85 (soft daytime emit=0.75)
            scope.box((cx + 1.1, 58.86, zf1 - 0.65), (3.4, 0.14, 0.55), p["hc_mall_header"])
            for sh_z in (zf0 + 0.85, zf0 + 1.55):
                scope.box((cx + 1.1, 58.65, sh_z), (3.0, 0.36, 0.06), p["hc_mall_wood"])

    # Two Diagonal 3D Mall Escalators visible right through center 2F-3F & 3F-4F transmissive glass!
    for (ex0, ez0, ex1, ez1, ey) in ((-23.8, 4.55, -18.8, 7.50, 56.25), (-18.4, 7.60, -23.4, 10.55, 56.55)):
        scope.beam((ex0, ey, ez0), (ex1, ey, ez1), 1.08, 0.42, p["hc_steel_bright"])
        scope.beam((ex0, ey - 0.48, ez0 + 0.55), (ex1, ey - 0.48, ez1 + 0.55), 0.10, 0.62, p["hc_steel_bright"])
        scope.beam((ex0, ey + 0.48, ez0 + 0.55), (ex1, ey + 0.48, ez1 + 0.55), 0.10, 0.62, p["hc_steel_bright"])
        scope.beam((ex0, ey - 0.48, ez0 + 0.88), (ex1, ey - 0.48, ez1 + 0.88), 0.13, 0.07, p["hc_mullion"])
        scope.beam((ex0, ey + 0.48, ez0 + 0.88), (ex1, ey + 0.48, ez1 + 0.88), 0.13, 0.07, p["hc_mullion"])
        for st in range(22):
            ts = (st + 0.5) / 22.0
            sx = ex0 + ts * (ex1 - ex0)
            sz = ez0 + 0.16 + ts * (ez1 - ez0)
            scope.box((sx, ey, sz), (0.24, 0.92, 0.10), p["hc_escalator_step"])

    # Far-left bay 2F/3F warm golden-yellow window accents & tenant letters (step_59_n2!)
    _quad_v(scope, -31.3, 54.48, -26.2, 54.48, 7.95, 9.55, p["ad_yellow_acc"])
    scope.text_3d("乐高活动中心", (-28.75, 54.43, 8.75), 0.42, p["hc_mullion"],
                  local_yaw=0.0, max_width=4.4, bold=True, depth=0.04)
    scope.box((-28.75, 54.52, 5.75), (4.6, 0.08, 0.92), p["hc_granite_dark"])
    scope.text_3d("吉野家 · 萨莉亚", (-28.75, 54.45, 5.75), 0.42, p["hc_sign_white"],
                  local_yaw=0.0, max_width=4.3, bold=True, depth=0.04)

    # 2. Front 2F-4F Transmissive Low-E Mall Curtain Wall (lx in [-32.5, -11.4], ly = 54.18, Z = 4.40..13.55)
    mall_bays = [(-31.85, -25.45), (-24.75, -18.45), (-17.75, -11.45)]
    for b_idx, (bx0, bx1) in enumerate(mall_bays):
        n_sub = 5
        sw = (bx1 - bx0) / n_sub
        for si in range(n_sub):
            sx0 = bx0 + si * sw
            sx1 = sx0 + sw
            for fi in range(3):
                zf0, zf1 = mall_z[fi], mall_z[fi + 1]
                gmat = glass_mats[(b_idx * 5 + si * 2 + fi * 3) % len(glass_mats)]
                _quad_v(scope, sx0, 54.18, sx1, 54.18, zf0 + 0.24, zf1 - 0.24, gmat)
            if si > 0:
                scope.box((sx0, 54.09, 8.98), (0.10, 0.22, 9.15), p["hc_mullion"])

    # Panelized 3D dark-charcoal structural piers & horizontal spandrels (watertight overlap!)
    for px in (-32.18, -25.10, -18.10, -11.40):
        scope.box((px, 54.14, 7.38), (0.72, 0.36, 14.76), p["hc_joint_dark"])
        _cassette_grid_y(scope, px - 0.35, px + 0.35, 53.96, 0.15, 14.72, 1, 11, 0.04, 0.012, alu_mats)
    for sz in mall_z:
        scope.box((-21.95, 54.12, sz), (21.14, 0.32, 0.52), p["hc_joint_dark"])
        _cassette_grid_y(scope, -31.86, -11.42, 53.96, sz - 0.25, sz + 0.25, 15, 1, 0.04, 0.012, alu_mats)

    # Row of 6 small white tenant logo medallions above 1F left bay (step_59_n2!)
    for mi in range(6):
        mcx = -31.25 + mi * 0.96
        scope.cylinder((mcx, 53.91, 4.38), (mcx, 53.96, 4.38), 0.24, p["hc_sign_white"], segments=14)

    # 3. 4F Top Fascia ('CSC 望京华彩商业中心') & Recessed Clerestory Collar (Z = 13.55..16.20 m)
    scope.box((-18.15, 54.22, 14.22), (28.70, 0.64, 1.36), p["hc_joint_dark"])
    _cassette_grid_y(scope, -32.50, -3.80, 53.90, 13.56, 14.88, 22, 2, 0.04, 0.012, alu_mats)
    scope.box((-18.15, 54.14, 14.92), (28.82, 0.72, 0.14), p["hc_alu_2"])

    # Orange-gold 'CSC' + Crimson-red '望京华彩商业中心' 3D channel letters on standoff rails (local_yaw=0.0)
    for rail_z in (13.94, 14.52):
        scope.box((-20.4, 53.83, rail_z), (16.2, 0.06, 0.05), p["hc_mullion"])
    scope.text_3d("CSC", (-26.4, 53.77, 14.24), 0.96, p["hc_csc_orange"],
                  local_yaw=0.0, max_width=4.0, bold=True, depth=0.09)
    scope.text_3d("望京华彩商业中心", (-18.0, 53.77, 14.24), 0.84, p["hc_csc_red"],
                  local_yaw=0.0, max_width=11.4, bold=True, depth=0.09)

    # Recessed clerestory window collar between 4F podium terrace & wide hotel portal (Z = 14.98..16.20 m)
    scope.box((-18.15, 57.50, 15.04), (28.70, 6.80, 0.16), p["hc_alu_1"])  # 4F podium terrace deck!
    scope.box((-18.15, 59.85, 15.60), (28.40, 2.20, 1.20), p["hc_spandrel"])
    for fx in range(20):
        fcx = -31.1 + fx * 1.36
        _quad_v(scope, fcx - 0.50, 58.72, fcx + 0.50, 58.72, 15.14, 16.04, glass_mats[fx % 6])
        _quad_v(scope, fcx - 0.44, 58.92, fcx + 0.44, 58.92, 15.18, 16.00, p["hc_crown_louver"])
        _sash_frame_y(scope, fcx - 0.54, fcx + 0.54, 58.70, 15.12, 16.06, 0.05, 0.06, p["hc_mullion"])

    # =========================================================================
    # B. RIGHT 2F-4F PROMOTIONAL BANNER + RECESSED 3D BRAND CASSETTE DIRECTORY
    #    (lx in [-11.4, -3.8], ly = 54.05, Z = 4.40..13.55 m — step_57, step_59, step_61!)
    # =========================================================================
    scope.box((-7.60, 56.60, 8.98), (7.60, 5.10, 9.20), p["hc_joint_dark"])

    # 1. Left Half (lx in [-11.35, -8.05]): Architectural Burnt-Orange Faceted Vertical-Fin Wall!
    scope.box((-9.70, 54.08, 8.98), (3.30, 0.16, 9.12), p["ad_rust_base"])
    # Geometric warm amber architectural accent chevrons recessed between vertical fins
    for gz0, gz1, gx0, gx1 in (
        (11.35, 13.20, -11.18, -8.22),
        (8.60, 10.25, -10.95, -8.45),
        (5.15, 6.85, -11.15, -8.25),
    ):
        _quad_v(scope, gx0, 53.97, gx1, 53.97, gz0, gz1, p["ad_rust_amber"])
    # 28 extruded 3D burnt-orange architectural aluminum vertical fins + horizontal tie shadow bars
    for hz in (5.6, 7.2, 8.8, 10.4, 12.0):
        scope.box((-9.70, 53.95, hz), (3.16, 0.08, 0.06), p["ad_dir_frame"])
    for fi in range(28):
        fx = -11.26 + fi * (3.12 / 27.0)
        fmat = p["ad_rust_fin0"] if fi % 2 == 0 else p["ad_rust_fin1"]
        scope.box((fx, 53.89, 8.98), (0.048, 0.24, 9.04), fmat)

    # 2. Right Half (lx in [-8.02, -3.82]): Dark-Slate Recessed 3D Backlit Brand Cassette Directory!
    scope.box((-5.92, 54.06, 8.98), (4.20, 0.24, 9.14), p["ad_dir_frame"])
    brand_cassettes = [
        (12.35, "呷哺呷哺", p["hc_sign_white"], p["hc_csc_orange"]),
        (10.12, "T·ONE", p["ad_tone_gold"], p["ad_tone_gold"]),
        (7.88, "江边城外", p["hc_sign_white"], p["hc_csc_red"]),
        (5.65, "汉拿山烤肉", p["ad_tone_gold"], p["hc_csc_red"]),
    ]
    for bz, btxt, fg_mat, badge_mat in brand_cassettes:
        # Deeply framed dark-slate 3D cassette box + recessed reveal
        _sash_frame_y(scope, -7.86, -3.98, 53.90, bz - 0.96, bz + 0.96, 0.10, 0.16, p["ad_dir_frame"])
        scope.box((-5.92, 53.96, bz), (3.68, 0.10, 1.72), p["ad_dir_box"])
        # Side brand accent emblem & glowing 3D channel letters (local_yaw=0.0, non-mirrored!)
        scope.box((-4.34, 53.88, bz), (0.34, 0.08, 0.72), badge_mat)
        scope.text_3d(
            btxt,
            (-6.12, 53.85, bz),
            0.54 if btxt != "T·ONE" else 0.64,
            fg_mat,
            local_yaw=0.0,
            max_width=3.05,
            bold=True,
            depth=0.07,
        )

    # =========================================================================
    # C. 1F DEEPLY RECESSED DARK-GRANITE & CLEAR-GLASS RETAIL COLONNADE (Z = 0.0..4.40 m)
    # =========================================================================
    # Grounded dark-granite entry apron & step sealing onto @street's ly = 45.5..55.0 plaza
    scope.box((-18.15, 54.65, 0.10), (28.70, 2.30, 0.20), p["hc_granite_step"])
    # Projecting 1F dark-aluminum entrance canopy (ly = 52.85..54.25, Z = 4.12..4.42 m) + LED downlights
    scope.box((-18.15, 53.55, 4.27), (28.60, 1.40, 0.28), p["hc_alu_0"])
    scope.box((-18.15, 52.84, 4.28), (28.68, 0.12, 0.34), p["hc_alu_2"])
    for dx in range(-31, -4, 2):
        scope.cylinder((float(dx) + 0.4, 53.45, 4.10), (float(dx) + 0.4, 53.45, 4.13), 0.11, p["hc_shop_glow"], segments=10)

    # 6 Honed Dark-Granite Colonnade Piers at ly = 54.10
    col_xs = [-32.15, -26.45, -20.75, -15.05, -9.35, -4.15]
    for cx in col_xs:
        scope.box((cx, 54.10, 2.15), (0.76, 0.72, 4.30), p["hc_granite_dark"])

    # 5 Deep Warm-Lit 1F Storefronts (recessed glass at ly = 55.45, interior ly = 55.60..59.05!)
    shops_1f = [
        (-29.30, 4.90, "吉野家 YOSHINOYA", p["hc_granite_dark"], p["hc_csc_orange"]),
        (-23.60, 4.90, "COSTA COFFEE", p["ad_costa_plum"], p["hc_sign_white"]),
        (-17.90, 4.90, "STARBUCKS", p["hc_granite_dark"], p["hc_sign_white"]),
        (-12.20, 4.90, "呷哺呷哺 XIABU", p["hc_granite_dark"], p["hc_csc_orange"]),
        (-6.75, 4.40, "BURGER KING 汉堡王", p["hc_granite_dark"], p["ad_tone_gold"]),
    ]
    for sx, sw, stxt, sbg, sfg in shops_1f:
        # Warm-lit interior floor, back menu wall, counter & ceiling glow (emit=2.25!)
        scope.box((sx, 57.30, 0.22), (sw + 0.2, 3.45, 0.08), p["hc_mall_floor"])
        scope.box((sx, 57.25, 3.92), (sw, 3.30, 0.12), p["hc_shop_glow"])
        _quad_v(scope, sx - 0.48 * sw, 58.95, sx + 0.48 * sw, 58.95, 0.26, 3.90, p["hc_mall_wood"])
        _quad_v(scope, sx - 0.36 * sw, 58.88, sx + 0.36 * sw, 58.88, 2.25, 3.35, p["hc_shop_glow"])
        scope.box((sx + 0.18 * sw, 57.60, 0.78), (0.52 * sw, 0.68, 1.04), p["hc_mall_wood"])
        # Pendant lamps, interior cafe tables & chairs visible through clear 1F storefront glass
        for plx in (sx - 0.26 * sw, sx + 0.26 * sw):
            scope.cylinder((plx, 56.45, 2.85), (plx, 56.45, 3.90), 0.015, p["hc_mullion"], segments=8)
            scope.cylinder((plx, 56.45, 2.68), (plx, 56.45, 2.86), 0.16, p["hc_shop_glow"], segments=12)
            scope.cylinder((plx, 56.45, 0.24), (plx, 56.45, 0.96), 0.05, p["hc_steel_bright"], segments=10)
            scope.cylinder((plx, 56.45, 0.96), (plx, 56.45, 1.00), 0.42, p["hc_mall_floor"], segments=14)
            for ch_a in (0.0, 0.5 * math.pi, math.pi, 1.5 * math.pi):
                chx = plx + 0.54 * math.cos(ch_a)
                chy = 56.45 + 0.54 * math.sin(ch_a)
                scope.cylinder((chx, chy, 0.24), (chx, chy, 0.62), 0.035, p["hc_steel_bright"], segments=8)
                scope.cylinder((chx, chy, 0.62), (chx, chy, 0.67), 0.19, p["hc_mall_wood"], segments=12)
        # Clear transmissive storefront glass at ly = 55.45 + double glass entrance doors + stainless handles
        _quad_v(scope, sx - 0.5 * sw, 55.45, sx + 0.5 * sw, 55.45, 0.24, 3.96, p["hc_clear_glass"])
        _sash_frame_y(scope, sx - 0.5 * sw, sx + 0.5 * sw, 55.43, 0.22, 3.98, 0.07, 0.08, p["hc_mullion"],
                      mid_h=2.55)
        _sash_frame_y(scope, sx - 0.92, sx + 0.92, 55.41, 0.22, 2.52, 0.06, 0.09, p["hc_steel_bright"],
                      mid_v=True)
        for hx in (sx - 0.12, sx + 0.12):
            scope.cylinder((hx, 55.34, 0.85), (hx, 55.34, 1.31), 0.018, p["hc_steel_bright"], segments=8)
        # Storefront fascia signboard under canopy brow (ly = 54.02, local_yaw=0.0)
        scope.box((sx, 54.02, 3.68), (sw - 0.16, 0.14, 0.72), sbg)
        if "STARBUCKS" in stxt:
            scope.cylinder((sx - 0.38 * sw, 53.90, 3.68), (sx - 0.38 * sw, 53.95, 3.68), 0.28, p["ad_sbux_green"], segments=16)
        scope.text_3d(stxt, (sx + (0.22 if "STARBUCKS" in stxt else 0.0), 53.93, 3.68),
                      0.34, sfg, local_yaw=0.0, max_width=sw - 0.85, bold=True, depth=0.05)

    # =========================================================================
    # D. 22-SEG CURVED 4F DARK ALUMINUM-AND-GLASS RIGHT CORNER WING
    #    (lx in [-3.8, +9.2], ly in [54.25, 86.5], Z = 0.0..15.55 m — step_57, step_59, step_61!)
    # =========================================================================
    n_arc = 22
    cx_arc, cy_arc = -3.8, 64.25
    rx_arc, ry_arc = 13.0, 10.0

    def _wing_arc(rad_off, n_pts=n_arc):
        pts = []
        for k in range(n_pts + 1):
            ang = 0.5 * math.pi * (k / n_pts)
            pts.append((cx_arc + (rx_arc + rad_off) * math.sin(ang),
                        cy_arc - (ry_arc + rad_off) * math.cos(ang)))
        return pts

    # Recessed moody dark interior core inside curved wing (zero bright orange 2F-4F glow per WJ_03_facade!)
    core_poly = [(-3.8, 86.2)] + _wing_arc(-1.90) + [(7.30, 86.2)]
    scope.prism(core_poly, 0.14, 15.20, p["hc_wing_dark"])
    # Base plinth & top roof cap + subtle curved rooftop parapet rail of curved wing
    outer_poly = [(-3.8, 86.5)] + _wing_arc(0.0) + [(9.20, 86.5)]
    scope.prism(outer_poly, 0.00, 0.30, p["hc_granite_dark"])
    scope.prism(outer_poly, 14.85, 15.55, p["hc_alu_0"])
    coping_poly = [(-3.8, 86.55)] + _wing_arc(0.08) + [(9.28, 86.55)]
    scope.prism(coping_poly, 15.44, 15.62, p["hc_alu_2"])

    # Dark charcoal floor slabs on 2F-4F (emit=0.0!) + subtle warm retail accent on 1F only
    slab_poly = [(-3.8, 86.3)] + _wing_arc(-0.26) + [(8.94, 86.3)]
    cove_1f_poly = [(-3.8, 86.25)] + _wing_arc(-0.65) + [(8.55, 86.25)]
    wing_floors = [(0.30, 4.10), (4.55, 7.35), (7.80, 10.60), (11.05, 13.85)]
    for w_idx, (wf0, wf1) in enumerate(wing_floors):
        scope.prism(slab_poly, wf0 - 0.16, wf0, p["hc_room_slab"] if w_idx > 0 else p["hc_mall_floor"])
        if w_idx == 0:
            scope.prism(cove_1f_poly, wf1 - 0.12, wf1, p["hc_mall_cove"])

    # Curved 3D aluminum spandrel cassette bands + smoked dark sky-reflective Low-E ribbon glass + mullions
    pts_sp_out = _wing_arc(0.04)
    pts_sp_in = _wing_arc(-0.18)
    pts_gl = _wing_arc(-0.06)
    spandrel_bands = [(4.10, 4.55), (7.35, 7.80), (10.60, 11.05), (13.85, 14.85)]
    for k in range(n_arc):
        x0, y0 = pts_sp_out[k]
        x1, y1 = pts_sp_out[k + 1]
        xi0, yi0 = pts_sp_in[k]
        xi1, yi1 = pts_sp_in[k + 1]
        # Narrow open-joint 2x2 sub-cassette grid along curved spandrels for 1080p close-up realism
        tx, ty = x1 - x0, y1 - y0
        xm, ym = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        xim, yim = 0.5 * (xi0 + xi1), 0.5 * (yi0 + yi1)
        sub_segs = [
            ((xi0, yi0), (x0 + 0.03 * tx, y0 + 0.03 * ty), (xm - 0.015 * tx, ym - 0.015 * ty), (xim, yim)),
            ((xim, yim), (xm + 0.015 * tx, ym + 0.015 * ty), (x1 - 0.03 * tx, y1 - 0.03 * ty), (xi1, yi1)),
        ]
        for s_idx, quad_pts in enumerate(sub_segs):
            cmat = alu_mats[(k + s_idx) % 3]
            for sb0, sb1 in spandrel_bands:
                if sb1 - sb0 > 0.7:
                    sbm = 0.5 * (sb0 + sb1)
                    scope.prism(quad_pts, sb0, sbm - 0.008, cmat)
                    scope.prism(quad_pts, sbm + 0.008, sb1, alu_mats[(k + s_idx + 1) % 3])
                else:
                    scope.prism(quad_pts, sb0, sb1, cmat)
        gx0, gy0 = pts_gl[k]
        gx1, gy1 = pts_gl[k + 1]
        for fi, (wf0, wf1) in enumerate(wing_floors):
            gmat = glass_mats[(k * 2 + fi) % 6] if fi == 0 else p["hc_wing_glass"]
            _quad_v(scope, gx0, gy0, gx1, gy1, wf0 + 0.02, wf1 - 0.02, gmat)
        if k > 0:
            ang = 0.5 * math.pi * (k / n_arc)
            nx, ny = math.sin(ang), -math.cos(ang)
            scope.box((gx0 + 0.03 * nx, gy0 + 0.03 * ny, 7.60), (0.10, 0.10, 14.60), p["hc_mullion"])
            if k % 2 == 0:
                scope.box((gx0 - 0.08 * nx, gy0 - 0.08 * ny, 15.80), (0.06, 0.06, 0.40), p["hc_alu_2"])
        if k < n_arc:
            scope.beam((gx0, gy0, 15.98), (gx1, gy1, 15.98), 0.05, 0.05, p["hc_alu_2"])

    # South Cross-Street Straight Flank of Curved Wing (lx = +9.2, ly in [64.25, 86.5] — step_61_s2!)
    for sy_i in range(6):
        by0 = 64.5 + sy_i * 3.60
        by1 = by0 + 3.05
        scope.box((9.12, by0 - 0.28, 7.75), (0.28, 0.56, 15.10), p["hc_alu_1"])
        for sb0, sb1 in spandrel_bands:
            scope.box((9.14, 0.5 * (by0 + by1), 0.5 * (sb0 + sb1)), (0.24, 3.10, sb1 - sb0), alu_mats[sy_i % 3])
        for fi, (wf0, wf1) in enumerate(wing_floors):
            gmat_s = glass_mats[(sy_i + fi) % 6] if fi == 0 else p["hc_wing_glass"]
            _quad_v(scope, 9.08, by0, 9.08, by1, wf0 + 0.02, wf1 - 0.02, gmat_s)
            _sash_frame_x(scope, 9.10, by0, by1, wf0 + 0.02, wf1 - 0.02, 0.06, 0.08, p["hc_mullion"], mid_v=True)
    # East rear closure of curved wing (ly = 86.5) & rooftop mechanical penthouses (step_57 center!)
    scope.box((2.7, 86.35, 7.75), (13.0, 0.36, 15.20), p["hc_alu_0"])
    for mcx, mcy, mw, md, mh in ((0.8, 65.2, 3.2, 3.8, 1.15), (4.4, 68.8, 2.5, 3.2, 0.85)):
        scope.box((mcx, mcy, 15.55 + 0.5 * mh), (mw, md, mh), p["hc_alu_1"])
        for lz in range(4):
            scope.box((mcx, mcy - 0.5 * md - 0.02, 15.72 + lz * 0.22), (mw - 0.3, 0.05, 0.08), p["hc_silver_fin"])

    # =========================================================================
    # E. WIDE FRONT HOLIDAY INN EXPRESS PORTAL TOWER
    #    (lx in [-32.5, -3.8], ly in [60.0, 87.5], Z = 16.20..38.80 m — 100% UNCUT!)
    # =========================================================================
    tx0, tx1 = -32.50, -3.80
    ty0, ty1 = 60.00, 87.50
    tz0, tz_win_top, tz_top = 16.20, 35.60, 38.80
    pier_w = 2.70
    wx0, wx1 = tx0 + pier_w, tx1 - pier_w  # [-29.80, -6.50], width = 23.30 m

    # 1. True 3D Panel-Seamed Dark Charcoal Monumental Portal Frame (12 mm dark open-joint seams!)
    # Left portal pier backing + fine 1.0 x 0.9 m 3D cassettes (-Y front & -X outer flank & +X inner soffit reveal!)
    scope.box((tx0 + 0.5 * pier_w, 0.5 * (ty0 + ty1), 0.5 * (tz0 + tz_win_top)),
              (pier_w, ty1 - ty0, tz_win_top - tz0), p["hc_joint_dark"])
    _cassette_grid_y(scope, tx0, wx0, ty0, tz0, tz_win_top, 3, 22, 0.05, 0.014, alu_mats)
    _cassette_grid_x(scope, tx0, ty0, ty1, tz0, tz_win_top, 12, 12, 0.04, 0.014, alu_mats, sign=-1.0)
    _cassette_grid_x(scope, wx0, ty0, ty0 + 0.88, tz0, tz_win_top, 1, 22, 0.03, 0.012, (p["hc_soffit"],), sign=1.0)

    # Right front & rear portal corner piers (leaving +X South flank open for 7 window bays & 6 silver fins!)
    scope.box((tx1 - 0.5 * pier_w, ty0 + 1.55, 0.5 * (tz0 + tz_win_top)),
              (pier_w, 3.10, tz_win_top - tz0), p["hc_joint_dark"])
    scope.box((tx1 - 0.5 * pier_w, ty1 - 1.40, 0.5 * (tz0 + tz_win_top)),
              (pier_w, 2.80, tz_win_top - tz0), p["hc_joint_dark"])
    _cassette_grid_y(scope, wx1, tx1, ty0, tz0, tz_win_top, 3, 22, 0.05, 0.014, alu_mats)
    _cassette_grid_x(scope, tx1, ty0, ty0 + 3.10, tz0, tz_win_top, 3, 22, 0.04, 0.014, alu_mats, sign=1.0)
    _cassette_grid_x(scope, tx1, ty1 - 2.80, ty1, tz0, tz_win_top, 3, 22, 0.04, 0.014, alu_mats, sign=1.0)
    _cassette_grid_x(scope, wx1, ty0, ty0 + 0.88, tz0, tz_win_top, 1, 22, 0.03, 0.012, (p["hc_soffit"],), sign=-1.0)

    # Flat Top Monumental Lintel Crown (Z = 35.60..38.80 m) + Deep Panelized Portal Soffit + Crisp Coping
    scope.box((0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1), 0.5 * (tz_win_top + tz_top)),
              (tx1 - tx0, ty1 - ty0, tz_top - tz_win_top), p["hc_joint_dark"])
    _cassette_grid_y(scope, tx0, tx1, ty0, tz_win_top, tz_top - 0.14, 28, 4, 0.05, 0.014, alu_mats)
    _cassette_grid_x(scope, tx0, ty0, ty1, tz_win_top, tz_top - 0.14, 26, 3, 0.04, 0.014, alu_mats, sign=-1.0)
    _cassette_grid_x(scope, tx1, ty0, ty1, tz_win_top, tz_top - 0.14, 26, 3, 0.04, 0.014, alu_mats, sign=1.0)
    # Deep 0.88 m inner portal soffit cassettes above top crown windows
    for bi in range(22):
        scx = wx0 + (bi + 0.5) * ((wx1 - wx0) / 22.0)
        scope.box((scx, ty0 + 0.44, tz_win_top - 0.02), (1.03, 0.86, 0.05), p["hc_soffit"])
    # Razor-crisp top coping drip-edge cap (Z = 38.68..38.80 m)
    scope.box((0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1), 38.74),
              (tx1 - tx0 + 0.16, ty1 - ty0 + 0.16, 0.12), p["hc_alu_2"])
    # Far-setback rooftop mechanical chiller penthouse (ly in [70.5, 79.5], hidden behind Z=38.8 front crown!)
    scope.box((-18.15, 75.0, 39.55), (12.4, 8.2, 1.50), p["hc_alu_0"])

    # 2. Top-Left Lintel Signage: Green Square 'H' Badge + White 3D 'Holiday Inn Express' (local_yaw=0.0)
    scope.box((-30.95, ty0 - 0.10, 37.38), (1.88, 0.12, 1.72), p["hc_hi_green"])
    _sash_frame_y(scope, -31.93, -29.97, ty0 - 0.12, 36.48, 38.28, 0.06, 0.14, p["hc_alu_2"])
    scope.box((-30.95, ty0 - 0.18, 36.82), (1.42, 0.05, 0.10), p["hc_hi_lime"])
    scope.text_3d("H", (-30.95, ty0 - 0.19, 37.46), 1.18, p["hc_hi_lime"],
                  local_yaw=0.0, max_width=1.40, bold=True, depth=0.07)
    for rz in (37.05, 37.68):
        scope.box((-23.5, ty0 - 0.09, rz), (11.2, 0.05, 0.05), p["hc_mullion"])
    scope.text_3d("Holiday Inn Express", (-23.5, ty0 - 0.15, 37.38), 0.90, p["hc_sign_white"],
                  local_yaw=0.0, max_width=11.0, bold=True, depth=0.08)

    # 3. 22 x 12 Deeply Recessed Hotel Window Matrix (10 guestroom rows + 2 double-height silver-blue crown rows)
    y_glass = ty0 + 0.86  # 60.86 m (0.86 m recessed inside dark portal!)
    # Interior hotel core room backing wall at ly = 63.85 (2.99 m deep behind glass — zero coplanar!)
    scope.box((0.5 * (wx0 + wx1), 75.20, 0.5 * (tz0 + tz_win_top)),
              (wx1 - wx0 + 0.4, 22.70, tz_win_top - tz0), p["hc_room_dark"])

    n_bays = 22
    bay_w = (wx1 - wx0) / n_bays
    row_bounds = [16.20 + i * 1.54 for i in range(11)] + [33.58, 35.60]  # 10 std + 2 tall crown rows = 12 rows!

    # Interior floor slabs, room partitions & horizontal exterior spandrel cassettes
    for ri in range(13):
        rz = row_bounds[ri]
        scope.box((0.5 * (wx0 + wx1), y_glass + 1.55, rz), (wx1 - wx0, 2.75, 0.20), p["hc_room_slab"])
        if 0 < ri < 12:
            scope.box((0.5 * (wx0 + wx1), y_glass - 0.10, rz), (wx1 - wx0 + 0.04, 0.22, 0.30), p["hc_spandrel"])
    for pi in range(1, n_bays, 2):
        px = wx0 + pi * bay_w
        scope.box((px, y_glass + 1.55, 23.90), (0.14, 2.70, 15.40), p["hc_room_slab"])

    # 23 Continuous Extruded Dark-Anodized Vertical Mullions (web + proud front nose cap!)
    for bi in range(n_bays + 1):
        mx = wx0 + bi * bay_w
        scope.box((mx, ty0 + 0.56, 0.5 * (tz0 + tz_win_top)), (0.13, 0.64, tz_win_top - tz0), p["hc_mullion"])
        scope.box((mx, ty0 + 0.22, 0.5 * (tz0 + tz_win_top)), (0.08, 0.08, tz_win_top - tz0), p["hc_sash"])

    # 264 Individual Recessed Window Bays: hollow sash + 6-tone Low-E glass + 3D interior curtains / crown louvers
    for bi in range(n_bays):
        bx0 = wx0 + bi * bay_w + 0.065
        bx1 = wx0 + (bi + 1) * bay_w - 0.065
        bcx = 0.5 * (bx0 + bx1)
        for ri in range(12):
            rz0 = row_bounds[ri] + (0.04 if ri == 0 else 0.15)
            rz1 = row_bounds[ri + 1] - (0.04 if ri == 11 else 0.15)
            gmat = glass_mats[(bi * 7 + ri * 5) % 6]
            _quad_v(scope, bx0, y_glass, bx1, y_glass, rz0, rz1, gmat)
            _sash_frame_y(scope, bx0, bx1, y_glass - 0.04, rz0, rz1, 0.045, 0.08, p["hc_sash"],
                          mid_h=rz0 + 0.28 * (rz1 - rz0))
            # Exterior aluminum drip sill & operable casement inner stile
            scope.box((bcx, y_glass - 0.11, rz0 - 0.015), (bx1 - bx0 + 0.03, 0.14, 0.03), p["hc_sash"])
            if ri < 10:
                scope.box((bcx, y_glass - 0.04, 0.5 * (rz0 + rz0 + 0.28 * (rz1 - rz0))),
                          (0.038, 0.06, 0.28 * (rz1 - rz0)), p["hc_sash"])

            if ri >= 10:
                # Signature Double-Row Silver-Blue 14-Slat Micro-Louvered Crown Frieze (0.26 m behind glass!)
                _quad_v(scope, bx0 + 0.04, y_glass + 0.36, bx1 - 0.04, y_glass + 0.36,
                        rz0 + 0.04, rz1 - 0.04, p["hc_crown_back"])
                for sl in range(14):
                    lz = rz0 + 0.09 + sl * ((rz1 - rz0 - 0.16) / 13.0)
                    scope.box((bcx, y_glass + 0.25, lz), (bx1 - bx0 - 0.08, 0.08, 0.055), p["hc_crown_louver"])
                for vr in (bcx - 0.24, bcx + 0.24):
                    scope.box((vr, y_glass + 0.28, 0.5 * (rz0 + rz1)), (0.025, 0.04, rz1 - rz0 - 0.08), p["hc_sash"])
            else:
                # Deterministic 3D 12-fold pleated guestroom curtains, roller shades, or daytime room depth
                h_seed = (bi * 13 + ri * 17 + 5) % 11
                if h_seed in (0, 3, 7):
                    _pleated_curtain_y(scope, bx0 + 0.04, bcx - 0.02, y_glass + 0.26,
                                       rz0 + 0.04, rz1 - 0.04, 12, 0.045, p["hc_curtain_cream"])
                elif h_seed in (2, 6):
                    _pleated_curtain_y(scope, bcx + 0.02, bx1 - 0.04, y_glass + 0.26,
                                       rz0 + 0.04, rz1 - 0.04, 12, 0.045, p["hc_curtain_cream"])
                elif h_seed in (1, 5):
                    _quad_v(scope, bx0 + 0.04, y_glass + 0.24, bx1 - 0.04, y_glass + 0.24,
                            0.46 * rz0 + 0.54 * rz1, rz1 - 0.04, p["hc_curtain_slate"])
                    scope.box((bcx, y_glass + 0.24, 0.46 * rz0 + 0.54 * rz1),
                              (bx1 - bx0 - 0.08, 0.04, 0.03), p["hc_sash"])
                elif h_seed in (9, 10):
                    _quad_v(scope, bx0 + 0.06, y_glass + 1.45, bx1 - 0.06, y_glass + 1.45,
                            rz0 + 0.10, rz1 - 0.10, p["hc_room_warm"])
                    _pleated_curtain_y(scope, bx0 + 0.04, bx0 + 0.32, y_glass + 0.26,
                                       rz0 + 0.04, rz1 - 0.04, 8, 0.04, p["hc_curtain_cream"])
                    _pleated_curtain_y(scope, bx1 - 0.32, bx1 - 0.04, y_glass + 0.26,
                                       rz0 + 0.04, rz1 - 0.04, 8, 0.04, p["hc_curtain_cream"])

    # 4. South (+X = -3.8) Flank of Wide Tower: 7 Recessed Window Bays + 6 Bright Silver-White Vertical Fins!
    #    (Directly matching unoccluded close-up step_61_s2.png upper-left!)
    fy0, fy1 = ty0 + 3.10, ty1 - 2.80  # [63.10, 84.70], span = 21.60 m -> 7 bays!
    n_fbays = 7
    fb_w = (fy1 - fy0) / n_fbays
    x_fglass = tx1 - 0.42
    for fbi in range(n_fbays):
        by0 = fy0 + fbi * fb_w + 0.16
        by1 = fy0 + (fbi + 1) * fb_w - 0.16
        for ri in range(12):
            rz0 = row_bounds[ri] + 0.14
            rz1 = row_bounds[ri + 1] - 0.14
            _quad_v(scope, x_fglass, by0, x_fglass, by1, rz0, rz1, glass_mats[(fbi * 3 + ri) % 6])
            _sash_frame_x(scope, x_fglass + 0.04, by0, by1, rz0, rz1, 0.05, 0.08, p["hc_sash"], mid_v=True)
            if ri >= 10:
                _quad_v(scope, x_fglass - 0.24, by0 + 0.06, x_fglass - 0.24, by1 - 0.06,
                        rz0 + 0.05, rz1 - 0.05, p["hc_crown_louver"])
        if fbi > 0:
            fin_y = fy0 + fbi * fb_w
            # Bold bright silver-white vertical aluminum fin standing proud of South flank (step_61_s2!)
            scope.box((tx1 - 0.14, fin_y, 0.5 * (tz0 + tz_win_top)),
                      (0.44, 0.32, tz_win_top - tz0), p["hc_silver_fin"])
    for ri in range(1, 12):
        scope.box((tx1 - 0.28, 0.5 * (fy0 + fy1), row_bounds[ri]), (0.26, fy1 - fy0, 0.28), p["hc_spandrel"])

    # East (+Y = 87.5) rear tower closure with recessed window bands
    scope.box((0.5 * (tx0 + tx1), ty1 - 0.35, 0.5 * (tz0 + tz_win_top)),
              (tx1 - tx0 - 0.4, 0.70, tz_win_top - tz0), p["hc_alu_0"])
    for ri in range(0, 12, 2):
        _quad_v(scope, wx1, ty1 + 0.03, wx0, ty1 + 0.03,
                row_bounds[ri] + 0.25, row_bounds[ri + 1] - 0.25, p["dh_sky_3"])


def _build_donghuwan_slab_tower(scope, p, x0, y0, width_x, length_y, z_top, n_floors, n_bays, detailed=True):
    """Donghuwan residential high-rise slab:
    - Narrow West (-Y) gable split into warm taupe-beige concrete shear-wall spine (with recessed
      corridor punch windows & slab reveals) + deep red-brown terracotta brick-banded south half
      with paired recessed 3D-sashed casement windows & AC units (step_57/59/61).
    - Long North (-X) facade clad in a 3D projecting 3-faceted glass bay-window (三折面飘窗) matrix
      with 6-tone daytime sky-reflective glazing, transom sash bars, ledges & 3D AC condensers.
    """
    sky_mats = (
        p["dh_sky_0"], p["dh_sky_1"], p["dh_sky_2"],
        p["dh_sky_3"], p["dh_sky_4"], p["dh_sky_5"],
    )
    x1 = x0 + width_x
    y1 = y0 + length_y
    z_base = 2.40
    spine_w = 4.45
    xs_split = x0 + spine_w
    z_brick_top = z_top - 1.10

    # 1. Grounded Residential Stone Base (Z = 0.00..2.40 m)
    scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), 1.20), (width_x, length_y, 2.40), p["dh_base_stone"])
    scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), 2.38), (width_x + 0.16, length_y + 0.16, 0.18), p["dh_taupe_band"])

    # 2. Left Warm Taupe-Beige Concrete Shear-Wall Spine (x in [x0, xs_split], Z = 2.40..z_top)
    #    Build with recessed stairwell window strip on West (-Y) gable so windows sit in real 0.26 m niches!
    sw0, sw1 = x0 + 1.48, x0 + 2.92
    scope.box((0.5 * (x0 + sw0), 0.5 * (y0 - 0.16 + y1), 0.5 * (z_base + z_top - 1.2)),
              (sw0 - x0, length_y + 0.16, z_top - 1.2 - z_base), p["dh_taupe_spine"])
    scope.box((0.5 * (sw1 + xs_split), 0.5 * (y0 - 0.16 + y1), 0.5 * (z_base + z_top - 1.2)),
              (xs_split - sw1, length_y + 0.16, z_top - 1.2 - z_base), p["dh_taupe_spine"])
    scope.box((0.5 * (sw0 + sw1), 0.5 * (y0 + 0.20 + y1), 0.5 * (z_base + z_top - 1.2)),
              (sw1 - sw0, length_y - 0.20, z_top - 1.2 - z_base), p["dh_taupe_dark"])
    # Articulated mechanical crown & open corner architectural slot atop taupe spine (step_57 & step_61!)
    scope.box((0.5 * (x0 + xs_split), 0.5 * (y0 - 0.16 + y1), z_top - 0.60),
              (spine_w, length_y + 0.16, 1.20), p["dh_taupe_spine"])
    scope.box((0.5 * (x0 + xs_split), 0.5 * (y0 - 0.18 + y1), z_top - 0.06),
              (spine_w + 0.16, length_y + 0.24, 0.14), p["dh_taupe_band"])
    _quad_v(scope, x0 + 0.90, y0 - 0.19, xs_split - 0.75, y0 - 0.19, z_top - 0.95, z_top - 0.30, p["dh_sash"])

    # 3. Right Deep Red-Brown Terracotta Brick-Banded Volume (x in [xs_split, x1], Z = 2.40..z_brick_top)
    brick_w = x1 - xs_split
    z_step_top = z_brick_top - 1.45  # Top floor steps inward slightly on right per step_61_s2!
    scope.box((0.5 * (xs_split + x1), 0.5 * (y0 + y1), 0.5 * (z_base + z_step_top)),
              (brick_w, length_y, z_step_top - z_base), p["dh_brick_0"])
    scope.box((0.5 * (xs_split + x1 - 1.35), 0.5 * (y0 + y1), 0.5 * (z_step_top + z_brick_top)),
              (brick_w - 1.35, length_y - 0.4, z_brick_top - z_step_top), p["dh_brick_1"])
    scope.box((0.5 * (xs_split + x1 - 1.35), 0.5 * (y0 + y1), z_brick_top + 0.10),
              (brick_w - 1.15, length_y - 0.2, 0.20), p["dh_gable_band"])
    scope.box((x1 - 0.68, 0.5 * (y0 + y1), z_step_top + 0.10),
              (1.42, length_y + 0.12, 0.20), p["dh_gable_band"])

    fh = (z_brick_top - z_base) / n_floors

    # 4. West (-Y = y0) Gable End Articulation (muted brown-taupe belt courses + dark smoked gable glass per WJ_03_facade!)
    for fi in range(n_floors):
        fz0 = z_base + fi * fh
        fz1 = fz0 + fh
        x_max_fl = x1 - 1.35 if fi == n_floors - 1 else x1
        bw_fl = x_max_fl - xs_split

        # Subtle brown-taupe belt course across shaded terracotta West gable + floor reveal on spine
        scope.box((0.5 * (xs_split + x_max_fl), y0 - 0.07, fz1 - 0.14),
                  (bw_fl + 0.14, 0.18, 0.22), p["dh_gable_band"])
        scope.box((0.5 * (sw0 + sw1), y0 - 0.02, fz0 + 0.18), (sw1 - sw0 + 0.04, 0.36, 0.36), p["dh_taupe_spine"])
        scope.box((0.5 * (x0 + xs_split), y0 - 0.18, fz1 - 0.14),
                  (spine_w + 0.04, 0.05, 0.08), p["dh_taupe_dark"])

        # Recessed stairwell punch window inside taupe spine cavity (y = y0 + 0.12, dark smoked glass!)
        _quad_v(scope, sw0 + 0.02, y0 + 0.12, sw1 - 0.02, y0 + 0.12,
                fz0 + 0.38, fz1 - 0.22, p["dh_gable_glass"])
        if detailed:
            _sash_frame_y(scope, sw0 + 0.02, sw1 - 0.02, y0 + 0.08,
                          fz0 + 0.38, fz1 - 0.22, 0.05, 0.07, p["dh_sash"], mid_v=True)
            scope.box((0.5 * (sw0 + sw1), y0 - 0.06, fz0 + 0.35), (sw1 - sw0 + 0.12, 0.28, 0.07), p["dh_taupe_dark"])

        # Paired 3D-sashed casement windows with dark smoked gable glass on terracotta West gable
        win_cs = [xs_split + 0.26 * brick_w, xs_split + 0.66 * brick_w]
        if fi == n_floors - 1:
            win_cs = [xs_split + 0.32 * brick_w]
        for wi, wx_c in enumerate(win_cs):
            wz0, wz1 = fz0 + 0.34, fz1 - 0.34
            _quad_v(scope, wx_c - 0.54, y0 - 0.03, wx_c + 0.54, y0 - 0.03,
                    wz0, wz1, p["dh_gable_glass"])
            if detailed:
                _sash_frame_y(scope, wx_c - 0.58, wx_c + 0.58, y0 - 0.07,
                              wz0 - 0.03, wz1 + 0.03, 0.055, 0.10, p["dh_sash"],
                              mid_v=True, mid_h=wz0 + 0.64 * (wz1 - wz0))
                scope.box((wx_c, y0 - 0.08, wz0 - 0.06), (1.24, 0.12, 0.07), p["dh_gable_band"])
        if detailed and fi % 2 == 1 and fi < n_floors - 1:
            _ac_unit_y(scope, p, xs_split + 0.87 * brick_w, y0, fz0 + 0.62)

    # 5. Long North (-X = x0) Cross-Street Facade: 3D Projecting 3-Faceted Bay-Window Matrix (三折面飘窗!)
    bay_span = (length_y - 2.6) / n_bays
    proj = 0.78
    chamfer = 0.58
    for bi in range(n_bays):
        by_c = y0 + 1.5 + (bi + 0.5) * bay_span
        bw_half = 0.38 * bay_span
        y_nw0, y_nw1 = by_c - bw_half, by_c - bw_half + chamfer
        y_ne0, y_ne1 = by_c + bw_half - chamfer, by_c + bw_half

        # Continuous vertical dark-bronze corner & front mullions along the 3-facet bay stack
        for my in (y_nw1, y_ne0):
            scope.box((x0 - proj - 0.02, my, 0.5 * (z_base + z_top - 1.1)),
                      (0.11, 0.11, z_top - 1.1 - z_base), p["dh_sash"])
        if detailed:
            scope.box((x0 - proj - 0.03, by_c, 0.5 * (z_base + z_top - 1.1)),
                      (0.08, 0.08, z_top - 1.1 - z_base), p["dh_sash"])
        for my in (y_nw0, y_ne1):
            scope.box((x0 - 0.04, my, 0.5 * (z_base + z_top - 1.1)),
                      (0.10, 0.10, z_top - 1.1 - z_base), p["dh_sash"])

        # Vertical warm-taupe masonry shear pier + rainwater downspout & 3D AC condensers between bay stacks
        if bi < n_bays - 1:
            slot_y = by_c + 0.5 * bay_span
            scope.box((x0 - 0.12, slot_y, 0.5 * (z_base + z_top - 0.8)),
                      (0.26, 0.22 * bay_span, z_top - 0.8 - z_base), p["dh_taupe_spine"])
            if detailed:
                scope.box((x0 - 0.27, slot_y + 0.32, 0.5 * (z_base + z_top - 1.0)),
                          (0.06, 0.06, z_top - 1.0 - z_base), p["dh_ac_body"])

        # Stepped open concrete roof parapet crown frames over alternate bay stacks (step_57 & step_59!)
        if bi % 2 == 0:
            scope.box((x0 - 0.34, by_c, z_top - 0.20), (0.72, 2.0 * bw_half, 0.22), p["dh_taupe_band"])
            for py_p in (by_c - bw_half + 0.18, by_c + bw_half - 0.18):
                scope.box((x0 - 0.34, py_p, z_top - 0.72), (0.68, 0.32, 0.84), p["dh_taupe_spine"])

        for fi in range(n_floors):
            fz0 = z_base + fi * fh
            gz0 = fz0 + 0.34
            gz1 = fz0 + fh - 0.22
            z_tr = gz0 + 0.64 * (gz1 - gz0)
            bay_poly = [
                (x0 + 0.04, y_ne1),
                (x0 - proj, y_ne0),
                (x0 - proj, y_nw1),
                (x0 + 0.04, y_nw0),
            ]
            # Molded cantilevered bay floor ledge & upper soffit hood + glazing sash beads
            scope.prism(bay_poly, fz0, gz0, p["dh_taupe_band"])
            scope.prism(bay_poly, gz1, fz0 + fh, p["dh_sash"])
            if detailed:
                # Lower sill bead, safety guardrail & upper transom sash ring across all 3 facets + casement stiles!
                scope.prism(bay_poly, gz0, gz0 + 0.045, p["dh_sash"])
                scope.prism(bay_poly, gz1 - 0.045, gz1, p["dh_sash"])
                scope.prism(bay_poly, z_tr - 0.038, z_tr + 0.038, p["dh_sash"])
                scope.box((x0 - proj + 0.04, by_c, gz0 + 0.36), (0.03, y_ne0 - y_nw1, 0.03), p["dh_ac_body"])
                for op_y in (by_c - 0.42 * (y_ne0 - y_nw1), by_c + 0.42 * (y_ne0 - y_nw1)):
                    scope.box((x0 - proj - 0.025, op_y, 0.5 * (gz0 + gz1)),
                              (0.05, 0.05, gz1 - gz0), p["dh_sash"])
                # Chamfer mid-mullions on NW & NE angled facets
                scope.box((x0 - 0.5 * proj - 0.01, 0.5 * (y_nw0 + y_nw1), 0.5 * (gz0 + gz1)),
                          (0.045, 0.045, gz1 - gz0), p["dh_sash"])
                scope.box((x0 - 0.5 * proj - 0.01, 0.5 * (y_ne0 + y_ne1), 0.5 * (gz0 + gz1)),
                          (0.045, 0.045, gz1 - gz0), p["dh_sash"])
                if bi < n_bays - 1 and fi % 2 == 0:
                    scope.box((x0 - 0.25, by_c + 0.5 * bay_span + 0.32, fz0 + 0.5 * fh),
                              (0.09, 0.10, 0.04), p["dh_sash"])

            # 3 Sky-Reflective Low-E Facets (6-tone shimmer catching bright winter sky highlights!)
            m_nw = sky_mats[(bi * 3 + fi * 5) % 6]
            m_n = sky_mats[(bi * 5 + fi * 2 + 1) % 6]
            m_ne = sky_mats[(bi * 7 + fi * 3 + 2) % 6]
            _quad_v(scope, x0 + 0.01, y_nw0 - 0.01, x0 - proj - 0.02, y_nw1 - 0.01, gz0, gz1, m_nw)
            _quad_v(scope, x0 - proj - 0.02, y_nw1, x0 - proj - 0.02, y_ne0, gz0, gz1, m_n)
            _quad_v(scope, x0 - proj - 0.02, y_ne0 + 0.01, x0 + 0.01, y_ne1 + 0.01, gz0, gz1, m_ne)

            if detailed and bi < n_bays - 1 and (fi + bi) % 2 == 0:
                _ac_unit_x(scope, p, x0 - 0.24, by_c + 0.5 * bay_span - 0.10, fz0 + 0.72, sign=-1.0)

    # 6. Unseen South (+X = x1) & East (+Y = y1) Backsides: Lightweight 4-Sided Closure (omit off-camera 5-bar sashes!)
    for fi in range(0, n_floors, 2):
        fz0 = z_base + fi * fh
        x_s = x1 - 1.35 if fi >= n_floors - 1 else x1
        scope.box((x_s + 0.05, 0.5 * (y0 + y1), fz0 + fh - 0.14), (0.12, length_y, 0.22), p["dh_gable_band"])
        for bi in range(0, n_bays, 2):
            by_c = y0 + 1.5 + (bi + 0.5) * bay_span
            _quad_v(scope, x_s + 0.04, by_c - 1.15, x_s + 0.04, by_c + 1.15,
                    fz0 + 0.36, fz0 + fh - 0.28, p["dh_gable_glass"])
        _quad_v(scope, xs_split - 1.8, y1 + 0.04, x0 + 1.4, y1 + 0.04,
                fz0 + 0.38, fz0 + fh - 0.28, p["dh_gable_glass"])


def _build_context_building(scope, p, x0, x1, y0, y1, z_top, wall_mat, trim_mat,
                            n_floors=6, n_cols_x=5, n_cols_y=5, faces=("-Y", "-X", "+X", "+Y"),
                            sashed=True):
    """4-sided articulated Wangjing urban context block with strict bounds-safe cornice & 3D window sashes."""
    sky_mats = (
        p["dh_sky_0"], p["dh_sky_1"], p["dh_sky_2"],
        p["dh_sky_3"], p["dh_sky_4"], p["dh_sky_5"],
    )
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    z_base = min(3.4, 0.24 * z_top)
    scope.box((cx, cy, 0.5 * z_base), (wx, wy, z_base), p["dh_base_stone"])
    scope.box((cx, cy, 0.5 * (z_base + z_top)), (wx - 0.12, wy - 0.12, z_top - z_base), wall_mat)
    # Cornice overhang capped at 0.16 m so x0 >= -46.90 guarantees lx >= -47.06 >= -47.50!
    scope.box((cx, cy, z_top + 0.14), (wx + 0.20, wy + 0.20, 0.28), trim_mat)
    scope.box((cx, cy, z_top + 0.44), (wx - 0.08, wy - 0.08, 0.32), wall_mat)
    # Rooftop mechanical unit
    if wx > 8.0 and wy > 8.0 and z_top > 10.0:
        scope.box((cx + 0.8, cy + 1.2, z_top + 1.05), (min(4.2, 0.35 * wx), min(5.0, 0.32 * wy), 1.10), trim_mat)

    fh = (z_top - z_base) / max(1, n_floors)
    for fi in range(n_floors):
        fz0 = z_base + fi * fh
        gz0, gz1 = fz0 + 0.24 * fh, fz0 + 0.78 * fh
        scope.box((cx, cy, fz0 + 0.89 * fh), (wx + 0.08, wy + 0.08, 0.11 * fh), trim_mat)

        if "-Y" in faces and n_cols_x > 0:
            step = (wx - 1.4) / n_cols_x
            for ci in range(n_cols_x):
                w0 = x0 + 0.7 + (ci + 0.16) * step
                w1 = x0 + 0.7 + (ci + 0.84) * step
                _quad_v(scope, w0, y0 - 0.03, w1, y0 - 0.03, gz0, gz1, sky_mats[(fi * 3 + ci) % 6])
                if sashed:
                    _sash_frame_y(scope, w0 - 0.04, w1 + 0.04, y0 - 0.06, gz0 - 0.03, gz1 + 0.03,
                                  0.05, 0.08, p["dh_sash"], mid_v=(w1 - w0 > 1.3))
        if "+Y" in faces and n_cols_x > 0:
            step = (wx - 1.4) / n_cols_x
            for ci in range(n_cols_x):
                w0 = x1 - 0.7 - (ci + 0.16) * step
                w1 = x1 - 0.7 - (ci + 0.84) * step
                _quad_v(scope, w0, y1 + 0.03, w1, y1 + 0.03, gz0, gz1, sky_mats[(fi * 2 + ci) % 6])
                if sashed:
                    _sash_frame_y(scope, w1 - 0.04, w0 + 0.04, y1 + 0.06, gz0 - 0.03, gz1 + 0.03,
                                  0.05, 0.08, p["dh_sash"], mid_v=(w0 - w1 > 1.3))
        if "-X" in faces and n_cols_y > 0:
            step = (wy - 1.4) / n_cols_y
            for ci in range(n_cols_y):
                w0 = y1 - 0.7 - (ci + 0.16) * step
                w1 = y1 - 0.7 - (ci + 0.84) * step
                _quad_v(scope, x0 - 0.03, w0, x0 - 0.03, w1, gz0, gz1, sky_mats[(fi + ci * 2) % 6])
                if sashed:
                    _sash_frame_x(scope, x0 - 0.06, w1 - 0.04, w0 + 0.04, gz0 - 0.03, gz1 + 0.03,
                                  0.05, 0.08, p["dh_sash"], mid_v=(w0 - w1 > 1.3))
        if "+X" in faces and n_cols_y > 0:
            step = (wy - 1.4) / n_cols_y
            for ci in range(n_cols_y):
                w0 = y0 + 0.7 + (ci + 0.16) * step
                w1 = y0 + 0.7 + (ci + 0.84) * step
                _quad_v(scope, x1 + 0.03, w0, x1 + 0.03, w1, gz0, gz1, sky_mats[(fi * 5 + ci) % 6])
                if sashed:
                    _sash_frame_x(scope, x1 + 0.06, w0 - 0.04, w1 + 0.04, gz0 - 0.03, gz1 + 0.03,
                                  0.05, 0.08, p["dh_sash"], mid_v=(w1 - w0 > 1.3))


def _build_donghuwan_and_wangjing_context(scope, p):
    """Donghuwan 26F Hero Slab + Companion Slabs + North/Left Context (lx >= -47.15!) + 360 Closure."""
    # =========================================================================
    # 1. HERO 26F NARROW-END DONGHUWAN SLAB #1 (lx in [23.0, 37.5], ly in [52.0, 118.0], z_top = 48.7 m)
    #    100% UNCUT in 16:9 Main (y_ndc=+0.89) & Offset (y_ndc=+0.81), towering over Huacai 38.8 m!
    # =========================================================================
    _build_donghuwan_slab_tower(
        scope, p,
        x0=23.0, y0=52.0, width_x=14.5, length_y=66.0,
        z_top=48.7, n_floors=25, n_bays=9, detailed=True,
    )

    # =========================================================================
    # 2. SE PARALLEL COMPANION SLAB #2 (lx in [56.5, 71.5], ly in [66.0, 126.0], z_top = 37.8 m)
    #    Shifted to x0=56.5 so x/y = 0.856 > 0.721 opens a crisp blue V-sky notch right of Hero Slab #1
    #    in Main.png while cleanly framing the right edge with real 3-faceted bay windows (step_57_seed)!
    # =========================================================================
    _build_donghuwan_slab_tower(
        scope, p,
        x0=56.5, y0=66.0, width_x=15.0, length_y=60.0,
        z_top=37.8, n_floors=19, n_bays=8, detailed=True,
    )
    # Low 2F community gatehouse sealing ground gap between Slab #1 & Slab #2 while keeping V-sky notch wide open!
    _build_context_building(
        scope, p, 37.4, 56.8, 74.0, 88.0, 5.4,
        p["dh_taupe_spine"], p["dh_gable_band"],
        n_floors=2, n_cols_x=4, n_cols_y=2, faces=("-Y",), sashed=True,
    )

    # =========================================================================
    # 3. EAST RECEDING CROSS-STREET CANYON SLABS #3 & #4 (peeking into center V-canyon in step_57 & step_59,
    #    strictly lx >= 22.3 so @street's cross-street lx in [10.0, 21.5] stays 100% clear!)
    # =========================================================================
    _build_donghuwan_slab_tower(
        scope, p,
        x0=22.4, y0=129.0, width_x=14.2, length_y=53.0,
        z_top=42.0, n_floors=21, n_bays=7, detailed=True,
    )
    _build_donghuwan_slab_tower(
        scope, p,
        x0=22.8, y0=187.0, width_x=14.0, length_y=29.5,
        z_top=37.5, n_floors=18, n_bays=5, detailed=False,
    )
    # Mid-SE courtyard slab deep behind right V-notch
    _build_donghuwan_slab_tower(
        scope, p,
        x0=50.5, y0=142.0, width_x=14.5, length_y=46.0,
        z_top=33.5, n_floors=16, n_bays=6, detailed=False,
    )

    # =========================================================================
    # 4. NORTH / LEFT CONTEXT (STRICTLY lx >= -47.00 -> wy <= 10994.90 < 11000.0!)
    #    Pushed 5F terracotta & 8F sunlit ivory blocks East into background (ly = 86..148) so wide
    #    open winter sky frames Holiday Inn Express's left flank above the dark pine grove & pavilion!
    # =========================================================================
    # 4A. Low Grey Stone Entrance Pavilion (lx in [-46.4, -34.2], ly in [30.6, 43.0], z_top = 5.8 m — step_59_n2!)
    pav_mats = (p["ctx_pav_stone"], p["ctx_pav_trim"])
    scope.box((-40.3, 36.8, 2.70), (12.2, 12.4, 5.40), p["hc_joint_dark"])
    _cassette_grid_y(scope, -46.4, -34.2, 30.60, 0.16, 5.30, 10, 6, 0.05, 0.016, pav_mats)
    _cassette_grid_x(scope, -34.2, 30.60, 43.00, 0.16, 5.30, 10, 6, 0.05, 0.016, pav_mats, sign=1.0)
    # Broad overhanging stone fascia cornice (x0 = -46.60 >= -47.15!) + rooftop parapet coping
    scope.box((-40.3, 36.7, 5.55), (12.6, 12.8, 0.50), p["ctx_pav_trim"])
    scope.box((-40.3, 36.7, 5.90), (12.2, 12.4, 0.22), p["ctx_pav_stone"])
    # Recessed glass entrance portal facing -Y & +X + subtle silver fascia emblem (step_59_n2 bottom-left!)
    _quad_v(scope, -43.2, 30.72, -37.2, 30.72, 0.16, 3.85, p["hc_clear_glass"])
    _sash_frame_y(scope, -43.25, -37.15, 30.66, 0.14, 3.88, 0.08, 0.12, p["hc_mullion"], mid_v=True)
    _quad_v(scope, -34.28, 33.0, -34.28, 39.8, 0.16, 3.85, p["hc_clear_glass"])
    _sash_frame_x(scope, -34.24, 32.95, 39.85, 0.14, 3.88, 0.08, 0.12, p["hc_mullion"], mid_v=True)
    scope.box((-36.5, 30.48, 4.55), (3.2, 0.08, 0.58), p["ctx_pav_stone"])
    scope.text_3d("华彩北院", (-36.5, 30.41, 4.55), 0.34, p["hc_sign_white"],
                  local_yaw=0.0, max_width=2.8, bold=True, depth=0.04)

    # 4B. Warm Terracotta 5F Mid-Rise pushed East to ly in [86.0, 114.0], z_top = 14.2 m (step_59_n2 background left!)
    _build_context_building(
        scope, p, -46.6, -34.4, 86.0, 114.0, 14.2,
        p["ctx_terra"], p["ctx_ivory_trim"],
        n_floors=5, n_cols_x=4, n_cols_y=6, faces=("-Y", "+X"), sashed=True,
    )
    for qx in (-46.35, -34.65):
        scope.box((qx, 85.96, 8.4), (0.50, 0.14, 11.4), p["ctx_ivory_trim"])

    # 4C. Sunlit Pale Warm-Ivory 8F Neoclassical Office Building pushed East to ly in [108.0, 148.0], z_top = 24.5 m
    #     (step_57_seed & step_59_n2 far-left edge behind terracotta mid-rise, strictly lx >= -46.9!)
    _build_context_building(
        scope, p, -46.8, -32.8, 108.0, 148.0, 24.5,
        p["ctx_ivory"], p["ctx_ivory_trim"],
        n_floors=8, n_cols_x=4, n_cols_y=8, faces=("-Y", "+X"), sashed=True,
    )
    for px in (-46.5, -42.1, -37.7, -33.3):
        scope.box((px, 107.90, 13.5), (0.46, 0.22, 21.4), p["ctx_ivory_trim"])
    scope.box((-39.8, 118.0, 25.85), (9.8, 14.0, 2.10), p["ctx_ivory"])
    scope.box((-39.8, 118.0, 27.00), (10.1, 14.3, 0.24), p["ctx_ivory_trim"])

    # =========================================================================
    # 5. NORTH SIDE OF E-W CROSS-STREET CANYON BEHIND HUACAI & EAST HORIZON CLOSURE (ly <= 218.5!)
    #    Recessed deeper (ly >= 118, z_top = 16.5 m) so open sky stays crisp above curved 4F wing!
    # =========================================================================
    _build_context_building(
        scope, p, -22.0, 8.6, 118.0, 158.0, 16.5,
        p["ctx_slate"], p["hc_alu_2"],
        n_floors=5, n_cols_x=5, n_cols_y=6, faces=("-Y", "+X"), sashed=False,
    )
    _build_context_building(
        scope, p, -46.6, -24.0, 152.0, 196.0, 18.0,
        p["ctx_warm_grey"], p["ctx_ivory_trim"],
        n_floors=5, n_cols_x=5, n_cols_y=6, faces=("-Y", "+X"), sashed=False,
    )
    _build_context_building(
        scope, p, -18.5, 8.6, 166.0, 204.0, 20.5,
        p["ctx_ivory"], p["ctx_ivory_trim"],
        n_floors=6, n_cols_x=5, n_cols_y=6, faces=("-Y", "+X"), sashed=False,
    )
    # Distant East cross-avenue building closing E-W cross-street horizon slit at ly = 210..218.5
    _build_context_building(
        scope, p, -4.0, 26.0, 210.0, 218.5, 22.0,
        p["ctx_ivory"], p["ctx_ivory_trim"],
        n_floors=6, n_cols_x=6, n_cols_y=2, faces=("-Y",), sashed=False,
    )

    # =========================================================================
    # 6. FAR-SOUTH GUANGSHUN NORTH ST CORRIDOR (pushed SE x0 >= 96, y0 >= 104, z_top <= 24 m so zero
    #    flat stripe boxes enter Main/Offset right edge!) & BEHIND-CAMERA WEST REFLECTION BLOCKS (sashed=False!)
    # =========================================================================
    _build_context_building(
        scope, p, 96.0, 128.0, 104.0, 146.0, 23.5,
        p["dh_brick_0"], p["dh_gable_band"],
        n_floors=8, n_cols_x=5, n_cols_y=6, faces=("-Y", "-X"), sashed=False,
    )
    _build_context_building(
        scope, p, 134.0, 174.0, 86.0, 132.0, 24.0,
        p["ctx_ivory"], p["ctx_ivory_trim"],
        n_floors=8, n_cols_x=5, n_cols_y=6, faces=("-Y", "-X"), sashed=False,
    )
    _build_context_building(
        scope, p, 168.0, 201.0, 56.0, 104.0, 22.5,
        p["ctx_warm_grey"], p["ctx_ivory_trim"],
        n_floors=7, n_cols_x=5, n_cols_y=5, faces=("-Y", "-X"), sashed=False,
    )

    # 4-sided behind-camera West blocks across Guangshun N St (ly in [-33.0, -14.8], sashed=False!)
    _build_context_building(
        scope, p, -46.6, -4.0, -33.0, -14.8, 27.5,
        p["ctx_ivory"], p["ctx_ivory_trim"],
        n_floors=8, n_cols_x=7, n_cols_y=3, faces=("+Y", "+X", "-Y", "-X"), sashed=False,
    )
    _build_context_building(
        scope, p, 4.0, 56.0, -33.0, -14.8, 30.5,
        p["ctx_slate"], p["hc_alu_2"],
        n_floors=9, n_cols_x=8, n_cols_y=3, faces=("+Y", "+X", "-Y", "-X"), sashed=False,
    )
    _build_context_building(
        scope, p, 64.0, 138.0, -33.0, -14.8, 26.5,
        p["ctx_terra"], p["dh_gable_band"],
        n_floors=8, n_cols_x=8, n_cols_y=3, faces=("+Y", "-X", "-Y", "+X"), sashed=False,
    )


def build_landmark(ir, root):
    """Entry point invoked by beijing_pack.assemble for C08 wj-huacai."""
    p = _palette(ir)
    _build_site_plinths_and_donghuwan_fence(root, p)
    _build_forecourt_flagpoles_and_rabbit_mascot(root, p)
    _build_huacai_center(root, p)
    _build_donghuwan_and_wangjing_context(root, p)
