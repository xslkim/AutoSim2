"""Hongtai East St & SOM Wangjing Greenland Center Skyscraper Canyon (C07 wj-greenland) Wave-2 GTA Landmarks.

Authored in the rotated local metric frame:
  origin = (2051.3, 9715.3, 0.0), rotation_deg = -43.09
  +X = 133.09 deg SE down Hongtai East St (WJ_02_axis)
  +Y = 43.09 deg NE up the branch street & into Wangjing Greenland Center corner.

CRITICAL NEAR-WEST-BORDER GUARDRAIL (bounds_xy_m = [2000, 9000, 3000, 10000]):
  Every vertex is kept strictly inside lx in [-35.6, +214.0], ly in [-19.6, +194.0], lz >= 0.000
  (inside @lead's [-36.0, +215.0] x [-20.0, +195.0] safe box) so min world X stays >= 2011.8 m > 2000.0!

Wave-2 GTA / zgc / R72 1080p64 Multi-Angle Upgrades (WJ_02 + step_47/51/55 + 4K wj-greenland_ref_01):
1. Slender Soaring SOM Wangjing Greenland Center Tower (27.6 x 27.6 m -> 22.8 x 22.8 m at (27.0, 96.0),
   z_top = 98.5 m, 100% uncut in Main & Offset!):
   - 10 x 28 tiers of true 3D SOM bas-relief alternating upward/downward-tilted isosceles-trapezoid
     prismatic crystal glass modules (wj-greenland_ref_01!), 6-tone sky-reflective & transmissive Low-E
     shimmer, silver-white aluminum diagrid exoskeleton ribs, sub-mullions, 3D interior floor slabs,
     open white diagrid parapet crown, and non-mirrored '绿地中心' 3D channel signs.
2. 4F Folded Multi-Material Glass Commercial Podium (Z = 0.0..18.8 m):
   - 1F recessed dark-mullioned clear glass retail colonnade behind crisp white square columns;
   - 2F–3F folded pale jade-mint vertical-channel fritted glass (#b7cfc8..#cbe0d8) with internal
     vertical structural shadow fins & crisp aluminum reveals;
   - 4F clear dark-tinted transmissive gallery revealing 3.8 m deep coffered ceiling, columns &
     warm emit=1.90 lights;
   - Center V-recessed atrium with crisp white elongated hexagonal/diamond structural mullions over
     transmissive glass revealing 3D atrium escalators, mezzanine bridges & warm lobby lights;
   - Right recessed matte-black fine-pitch 3D LED media screen (1.2 m cabinet seam reliefs + dark bezel).
3. Surrounding Dawangjing CBD Canyon:
   - Alibaba Group Beijing HQ (阿里中心, lx in [-35.5, -18.6], ly in [6.0, 52.0]): crisp rectangular
     6-tone silver-blue curtain-wall office tower, 1F cantilevered glass canopy, street-level dark
     granite monument wall with bold orange 3D 'Alibaba' letters (step_55_nw2!) & rooftop 'Alibaba' sign;
   - Twin slender fluted bronze-silver Poly towers (lx in [-34.5, -19.2], ly in [82.0, 148.0]) + open
     4-sided NE branch-street vista;
   - POSCO Center (浦项中心) twin smooth 10-seg rounded-corner silver-blue towers with flush vertical
     ladders of dark horizontal louver slots + iconic outward-cantilevered horizontal-louvered glass
     wedge podium (lx in [77.0, 134.0], ly in [21.4, 49.0], Z = 0..19.4 m, step_51_se2 & ref_01!),
     plus full 4-sided SE luxury black/cream residential cluster & SW behind-camera high-rises.
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.72, metal=0.0, emit=0.0):
        return ir.mat(
            f"WJGL_GTA_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # SOM Wangjing Greenland Center Silver-White Diagrid Exoskeleton & Crown
        "diagrid_alu": make("diagrid_alu", "#edf1f6", "paint", rough=0.22, metal=0.22),
        "diagrid_sub": make("diagrid_sub", "#c9d2db", "metal", rough=0.28, metal=0.58),
        "crown_white": make("crown_white", "#f2f5f9", "paint", rough=0.24, metal=0.16),
        "mullion_white": make("mullion_white", "#f1f4f8", "paint", rough=0.24, metal=0.16),
        "mullion_silver": make("mullion_silver", "#c4ccd4", "metal", rough=0.28, metal=0.66),
        "louver_bright": make("louver_bright", "#d8e0e8", "metal", rough=0.23, metal=0.54),
        "mullion_dark": make("mullion_dark", "#222830", "metal", rough=0.38, metal=0.56),
        "crown_spandrel": make("crown_spandrel", "#7b8692", "metal", rough=0.36, metal=0.38),
        "sign_gold": make("sign_gold", "#8a6938", "metal", rough=0.34, metal=0.46),
        "alibaba_orange": make("alibaba_orange", "#f26419", "plain", rough=0.34, emit=0.35),
        "monument_granite": make("monument_granite", "#25282c", "stone", rough=0.56),
        # 4F Folded Podium: Celadon-Seafoam Jade U-Channel Glass, Clear 4F Vision Gallery, Honeycomb Atrium & LED
        "jade_0": make("jade_0", "#8fb3a8", "facade_glass", rough=0.10, metal=0.32),
        "jade_1": make("jade_1", "#9bbeaf", "facade_glass", rough=0.09, metal=0.34),
        "jade_2": make("jade_2", "#a7c8bd", "facade_glass", rough=0.11, metal=0.30),
        "jade_fin": make("jade_fin", "#4d615c", "metal", rough=0.46, metal=0.32),
        "panel_1f_silver": make("panel_1f_silver", "#bcc3c9", "metal", rough=0.32, metal=0.42),
        "panel_1f_seam": make("panel_1f_seam", "#7e868e", "metal", rough=0.44, metal=0.40),
        "glass_mirror": make("glass_mirror", "#9ab7ca", "facade_glass", rough=0.07, metal=0.46),
        "glass_4f_clear": make("glass_4f_clear", "#648193", "glass", rough=0.058, metal=0.14),
        "glass_atrium": make("glass_atrium", "#3d5568", "glass", rough=0.060, metal=0.12),
        "glass_1f": make("glass_1f", "#738e9c", "glass", rough=0.065, metal=0.06),
        "glass_wedge": make("glass_wedge", "#6c8ea3", "glass", rough=0.058, metal=0.18),
        "led_cab_0": make("led_cab_0", "#16181c", "plain", rough=0.48, metal=0.08),
        "led_cab_1": make("led_cab_1", "#1c1f24", "plain", rough=0.44, metal=0.10),
        "led_bezel": make("led_bezel", "#343941", "metal", rough=0.36, metal=0.58),
        "podium_col_white": make("podium_col_white", "#e9edf1", "paint", rough=0.28, metal=0.14),
        "podium_alu": make("podium_alu", "#cdd4dc", "metal", rough=0.29, metal=0.56),
        # Deep Occupied 3D Interiors, Escalators, Coffered Ceilings & Warm Lobby Lights
        "interior_dark": make("interior_dark", "#14181f", rough=0.84),
        "interior_wall": make("interior_wall", "#333942", rough=0.76, emit=0.06),
        "interior_slab": make("interior_slab", "#50565e", rough=0.68),
        "atrium_warm": make("atrium_warm", "#ffe7bd", rough=0.22, emit=1.95),
        "gallery_warm": make("gallery_warm", "#fce4b8", rough=0.24, emit=1.90),
        "office_troffer": make("office_troffer", "#f5ebd2", rough=0.30, emit=0.92),
        "office_blind": make("office_blind", "#b4bec7", rough=0.72, emit=0.06),
        # Surrounding Dawangjing CBD Towers & Luxury High-Rise Residential Cluster
        "poly_champagne": make("poly_champagne", "#cfd3d6", "metal", rough=0.27, metal=0.54),
        "mid_champagne": make("mid_champagne", "#c9bfb2", "metal", rough=0.30, metal=0.48),
        "posco_silver": make("posco_silver", "#e1e7ee", "paint", rough=0.25, metal=0.26),
        "posco_vent": make("posco_vent", "#1e2730", "metal", rough=0.46, metal=0.42),
        "res_frame_white": make("res_frame_white", "#e6e3db", rough=0.70),
        "res_charcoal": make("res_charcoal", "#3a3f46", rough=0.76),
        "res_brown": make("res_brown", "#6b5449", rough=0.78),
        "res_cream": make("res_cream", "#dcd4c6", rough=0.74),
        "res_terracotta": make("res_terracotta", "#a47462", rough=0.78),
        "plinth": make("plinth", "#50545a", "stone", rough=0.80),
        "roof_dark": make("roof_dark", "#3b3f45", rough=0.84),
    }

    # 6-tone crystalline sky-reflective SOM diagrid Low-E glass (alternating sunlit sky vs deep sapphire facets!)
    p["diagrid_glass"] = [
        make(f"dglass_{i}", col, "facade_glass", rough=rgh, metal=0.48)
        for i, (col, rgh) in enumerate((
            ("#7ea6c4", 0.062),
            ("#9fc1da", 0.074),
            ("#638dad", 0.086),
            ("#b8d3e6", 0.068),
            ("#7199b8", 0.096),
            ("#aac9df", 0.080),
        ))
    ]
    # 6-tone Alibaba & POSCO silver-blue Low-E curtain-wall glass
    p["cbd_blue_glass"] = [
        make(f"cbd_bg_{i}", col, "facade_glass", rough=0.075 + 0.014 * i, metal=0.46)
        for i, col in enumerate((
            "#6892b0", "#7ba4c0", "#557e9c", "#8cb3cd", "#5f88a6", "#739cb9"
        ))
    ]
    # 6-tone warm-slate & residential apartment glass
    p["dark_glass"] = [
        make(f"dkglass_{i}", col, "facade_glass", rough=0.10 + 0.016 * i, metal=0.40)
        for i, col in enumerate((
            "#354757", "#415667", "#2b3b48", "#4c6274", "#3a4e5e", "#465c6e"
        ))
    ]
    # 6-tone bright sky-reflective pale silver-blue Poly curtain-wall glass (step_47 & step_51_se2 left!)
    p["poly_sky_glass"] = [
        make(f"poly_sg_{i}", col, "facade_glass", rough=0.07 + 0.012 * i, metal=0.46)
        for i, col in enumerate((
            "#88aec8", "#9bc0d7", "#799fb9", "#b4cfe0", "#91b7d0", "#a6c7dc"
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


def _build_greenland_diagrid_tower(root, p):
    """Slender Soaring SOM Wangjing Greenland Center Tower at (27.0, 96.0), ~27.6x27.6m, z_top=98.5m!

    Models SOM's signature 10 x 28 bas-relief alternating upward/downward-tilted 3D isosceles-trapezoid
    prismatic glass curtain wall (wj-greenland_ref_01!), 6-tone Low-E shimmer, silver-white diagrid
    exoskeleton struts, 3D interior floor slabs, open white diagrid crown parapet & '绿地中心' signs.
    """
    rng = Random(70701)
    scope = root
    cx, cy = 27.0, 96.0
    z_base = 4.0
    z_diag_top = 85.5
    z_crown_top = 90.8
    n_tiers = 26
    n_bays = 10
    hw_base = 13.85
    hw_top = 11.45

    def hw_at(z_val):
        s = max(0.0, min(1.0, (z_val - z_base) / (z_diag_top - z_base)))
        return hw_base + (hw_top - hw_base) * s

    dh = (z_diag_top - z_base) / n_tiers

    # Recessed interior core, floor slabs & subtle warm office ceiling troffers (zero coplanarity!)
    scope.box((cx, cy, 0.5 * z_diag_top), (2.0 * hw_top - 2.2, 2.0 * hw_top - 2.2, z_diag_top), p["interior_wall"])
    for fl in range(n_tiers + 1):
        zf = z_base + fl * dh
        hw_f = hw_at(zf) - 0.52
        scope.box((cx, cy, zf), (2.0 * hw_f, 2.0 * hw_f, 0.20), p["interior_slab"])
        if fl < n_tiers and fl % 3 == 1:
            scope.box((cx, cy - hw_f + 0.9, zf + dh - 0.18), (2.0 * hw_f - 2.4, 0.28, 0.05), p["office_troffer"])
            scope.box((cx - hw_f + 0.9, cy, zf + dh - 0.18), (0.28, 2.0 * hw_f - 2.4, 0.05), p["office_troffer"])

    faces_def = (
        ((1.0, 0.0), (0.0, -1.0)),   # 0: SW front (-Y)
        ((0.0, 1.0), (1.0, 0.0)),    # 1: SE right (+X)
        ((-1.0, 0.0), (0.0, 1.0)),   # 2: NE rear (+Y, unseen back -> leaner ribs)
        ((0.0, -1.0), (-1.0, 0.0)),  # 3: NW left (-X)
    )

    relief = 0.36  # 3D SOM bas-relief trapezoidal tilt depth!

    for f_idx, ((ux, uy), (nx, ny)) in enumerate(faces_def):
        is_visible_face = f_idx in (0, 1, 3)
        for t_j in range(n_tiers):
            z0 = z_base + t_j * dh
            z1 = z0 + dh
            hw0 = hw_at(z0)
            hw1 = hw_at(z1)

            # Build SOM alternating wide-base/narrow-top vs narrow-base/wide-top isosceles-trapezoid nodes!
            # At z0: nodes alternate tight pairs vs wide spans; at z1: shifted by 1 bay so diagrid lines run continuously!
            u0_nodes = []
            u1_nodes = []
            for k in range(n_bays + 1):
                u_lin = -1.0 + 2.0 * k / n_bays
                # Subtle trapezoidal pinch at alternating nodes creates authentic SOM isosceles trapezoids (ref_01!)
                if 0 < k < n_bays:
                    s0 = 0.032 if ((k + t_j) % 2 == 1) else -0.032
                    s1 = -s0
                else:
                    s0 = s1 = 0.0
                u0_nodes.append(max(-1.0, min(1.0, u_lin + s0)))
                u1_nodes.append(max(-1.0, min(1.0, u_lin + s1)))

            for b_i in range(n_bays):
                ua0, ub0 = u0_nodes[b_i], u0_nodes[b_i + 1]
                ua1, ub1 = u1_nodes[b_i], u1_nodes[b_i + 1]
                # Alternating SOM bas-relief tilt: even modules tilt outward at top (+relief),
                # odd modules tilt outward at base (+relief), casting crisp diagonal & horizontal crystal facets!
                up_tilt = ((t_j + b_i) % 2 == 0)
                d_bot = 0.04 if up_tilt else relief
                d_top = relief if up_tilt else 0.04

                q00 = (cx + (hw0 + d_bot) * nx + (ua0 * hw0) * ux, cy + (hw0 + d_bot) * ny + (ua0 * hw0) * uy, z0)
                q10 = (cx + (hw0 + d_bot) * nx + (ub0 * hw0) * ux, cy + (hw0 + d_bot) * ny + (ub0 * hw0) * uy, z0)
                q11 = (cx + (hw1 + d_top) * nx + (ub1 * hw1) * ux, cy + (hw1 + d_top) * ny + (ub1 * hw1) * uy, z1)
                q01 = (cx + (hw1 + d_top) * nx + (ua1 * hw1) * ux, cy + (hw1 + d_top) * ny + (ua1 * hw1) * uy, z1)

                # Base wall points for 3D side-cheek return triangles of each protruding trapezoid prism!
                b00 = (cx + hw0 * nx + (ua0 * hw0) * ux, cy + hw0 * ny + (ua0 * hw0) * uy, z0)
                b10 = (cx + hw0 * nx + (ub0 * hw0) * ux, cy + hw0 * ny + (ub0 * hw0) * uy, z0)
                b11 = (cx + hw1 * nx + (ub1 * hw1) * ux, cy + hw1 * ny + (ub1 * hw1) * uy, z1)
                b01 = (cx + hw1 * nx + (ua1 * hw1) * ux, cy + hw1 * ny + (ua1 * hw1) * uy, z1)

                # Main 3x2 unitized SOM cold-bent IGU sub-grid on each tilted trapezoidal crystal prism
                # + 4 watertight 3D prismatic perimeter step/cheek quads (wj-greenland_ref_01 4K detail!)
                if is_visible_face:
                    for su in range(3):
                        fu0, fu1 = su / 3.0, (su + 1) / 3.0
                        for sv in range(2):
                            fv0, fv1 = sv / 2.0, (sv + 1) / 2.0

                            def _bilerp(fu, fv):
                                bx0 = (1.0 - fu) * q00[0] + fu * q10[0]
                                by0 = (1.0 - fu) * q00[1] + fu * q10[1]
                                bx1 = (1.0 - fu) * q01[0] + fu * q11[0]
                                by1 = (1.0 - fu) * q01[1] + fu * q11[1]
                                return (
                                    (1.0 - fv) * bx0 + fv * bx1,
                                    (1.0 - fv) * by0 + fv * by1,
                                    (1.0 - fv) * z0 + fv * z1,
                                )

                            sp00 = _bilerp(fu0, fv0)
                            sp10 = _bilerp(fu1, fv0)
                            sp11 = _bilerp(fu1, fv1)
                            sp01 = _bilerp(fu0, fv1)
                            if up_tilt:
                                smat = p["diagrid_glass"][(1 + ((b_i + su + sv + rng.randrange(2)) % 3) * 2) % 6]
                            else:
                                smat = p["diagrid_glass"][(0 + ((b_i + su + sv + rng.randrange(2)) % 3) * 2) % 6]
                            if rng.random() < 0.07:
                                smat = p["office_blind"]
                            scope.quad(sp00, sp10, sp11, sp01, smat)

                    # Watertight 3D top/bottom step ledges + left/right prismatic side-cheek return quads!
                    scope.quad(b01, b11, q11, q01, p["diagrid_alu"])
                    scope.quad(q00, q10, b10, b00, p["diagrid_sub"])
                    scope.quad(b00, q00, q01, b01, p["diagrid_sub"])
                    scope.quad(q10, b10, b11, q11, p["diagrid_sub"])

                    # Crisp silver-white SOM diagonal exoskeleton strut + 2 inner vertical mullions + mid-transom!
                    scope.beam(q00, q01, 0.13, 0.15, p["diagrid_alu"])
                    if b_i == n_bays - 1:
                        scope.beam(q10, q11, 0.13, 0.15, p["diagrid_alu"])
                    for mf_u in (1.0 / 3.0, 2.0 / 3.0):
                        mb = ((1.0 - mf_u) * q00[0] + mf_u * q10[0], (1.0 - mf_u) * q00[1] + mf_u * q10[1], z0)
                        mt = ((1.0 - mf_u) * q01[0] + mf_u * q11[0], (1.0 - mf_u) * q01[1] + mf_u * q11[1], z1)
                        scope.beam(mb, mt, 0.048, 0.055, p["diagrid_sub"])
                    ml = (0.5 * (q00[0] + q01[0]), 0.5 * (q00[1] + q01[1]), 0.5 * (z0 + z1))
                    mr = (0.5 * (q10[0] + q11[0]), 0.5 * (q10[1] + q11[1]), 0.5 * (z0 + z1))
                    scope.beam(ml, mr, 0.048, 0.052, p["diagrid_sub"])
                else:
                    scope.quad(q00, q10, q11, q01, p["diagrid_glass"][(t_j + b_i) % 6])

            if is_visible_face:
                c_l = (cx + (hw1 + 0.18) * nx - hw1 * ux, cy + (hw1 + 0.18) * ny - hw1 * uy, z1)
                c_r = (cx + (hw1 + 0.18) * nx + hw1 * ux, cy + (hw1 + 0.18) * ny + hw1 * uy, z1)
                scope.beam(c_l, c_r, 0.11, 0.12, p["diagrid_alu"])

        # Continuous corner silver-white structural mega-column (clamped z >= 0.05 so min_z >= 0.000!)
        e_bot = (cx + hw_base * nx - hw_base * ux, cy + hw_base * ny - hw_base * uy, 0.05)
        e_top = (cx + hw_top * nx - hw_top * ux, cy + hw_top * ny - hw_top * uy, z_crown_top)
        scope.beam(e_bot, e_top, 0.28, 0.28, p["diagrid_alu"])

    # Open White Aluminum Diagrid Parapet Crown (Z = 85.5..90.8 m) + Warm Silver-Grey Spandrel & Crisp '绿地中心'!
    z_cmid = 0.5 * (z_diag_top + z_crown_top)
    ch_h = z_crown_top - z_diag_top
    scope.box((cx, cy, z_cmid - 0.10), (2.0 * hw_top - 0.85, 2.0 * hw_top - 0.85, ch_h - 0.45), p["crown_spandrel"])
    for cz_r in (z_diag_top + 0.12, z_cmid, z_crown_top - 0.12):
        for f_idx, ((ux, uy), (nx, ny)) in enumerate(faces_def):
            p_l = (cx + hw_top * nx - hw_top * ux, cy + hw_top * ny - hw_top * uy, cz_r)
            p_r = (cx + hw_top * nx + hw_top * ux, cy + hw_top * ny + hw_top * uy, cz_r)
            scope.beam(p_l, p_r, 0.22, 0.22, p["crown_white"])
    for (ux, uy), (nx, ny) in faces_def:
        for b_i in range(n_bays):
            ua = -1.0 + 2.0 * b_i / n_bays
            ub = -1.0 + 2.0 * (b_i + 1) / n_bays
            pa0 = (cx + hw_top * nx + (ua * hw_top) * ux, cy + hw_top * ny + (ua * hw_top) * uy, z_diag_top)
            pb0 = (cx + hw_top * nx + (ub * hw_top) * ux, cy + hw_top * ny + (ub * hw_top) * uy, z_diag_top)
            pa1 = (cx + hw_top * nx + (ua * hw_top) * ux, cy + hw_top * ny + (ua * hw_top) * uy, z_crown_top)
            pb1 = (cx + hw_top * nx + (ub * hw_top) * ux, cy + hw_top * ny + (ub * hw_top) * uy, z_crown_top)
            scope.beam(pa0, pb1, 0.15, 0.16, p["crown_white"])
            scope.beam(pb0, pa1, 0.15, 0.16, p["crown_white"])

    # Non-mirrored 3D bronze-gold '绿地中心' crown channel sign backed by silver-grey spandrel for crisp legibility!
    scope.text_3d("绿地中心", (cx, cy - hw_top - 0.16, z_cmid + 0.12), 1.92, p["sign_gold"],
                  local_yaw=0.0, max_width=14.0, bold=True, depth=0.14)
    scope.text_3d("绿地中心", (cx - hw_top - 0.16, cy, z_cmid + 0.12), 1.92, p["sign_gold"],
                  local_yaw=-0.5 * math.pi, max_width=14.0, bold=True, depth=0.14)


def _build_folded_glass_podium(root, p):
    """4-Story Folded Multi-Material Glass Commercial Podium (lx in [7.8, 55.5], ly in [28.0, 63.5], Z=0..18.8m)."""
    scope = root
    z_1f = 4.25
    z_jade_top = 13.85
    z_top = 18.80
    jade_tones = (p["jade_0"], p["jade_1"], p["jade_2"])

    # 1. Plinth & Non-Coplanar Recessed Interior Core (set 4.5–6.5 m behind ALL transmissive glass bays!)
    scope.box((31.65, 46.2, 0.14), (47.8, 35.6, 0.28), p["plinth"])
    scope.box((32.20, 49.8, 0.5 * z_top), (44.0, 26.8, z_top - 0.35), p["interior_dark"])

    # 1F Left Corner Architectural Silver-Grey Metallic Panels (lx = 7.8..24.6, WJ_detail_02 bottom-left!)
    # + Recessed Dark-Mullioned Clear Glass Colonnade under Center Marquee & Right Wing (lx = 24.6..54.8)!
    scope.box((39.5, 31.8, 4.08), (30.5, 6.2, 0.22), p["interior_wall"])
    for lx_sp in range(25, 54, 4):
        scope.box((float(lx_sp), 30.2, 3.94), (0.95, 0.45, 0.05), p["atrium_warm"])
    # Silver-grey metallic panelized 1F corner bays (lx in [8.4, 24.5] on SW & ly in [28.4, 44.5] on NW)
    for px_pan in range(9, 24, 2):
        scope.box((float(px_pan) + 0.75, 28.62, 2.16), (1.88, 0.18, 3.82), p["panel_1f_silver"])
        scope.box((float(px_pan) - 0.20, 28.56, 2.16), (0.04, 0.08, 3.82), p["panel_1f_seam"])
    for py_pan in range(29, 44, 2):
        scope.box((8.42, float(py_pan) + 0.75, 2.16), (0.18, 1.88, 3.82), p["panel_1f_silver"])
        scope.box((8.36, float(py_pan) - 0.20, 2.16), (0.08, 0.04, 3.82), p["panel_1f_seam"])
    _quad_y(scope, 24.6, 54.8, 29.25, 0.28, z_1f - 0.16, p["glass_1f"], face_south=True)
    _quad_x(scope, 9.05, 44.6, 62.4, 0.28, z_1f - 0.16, p["glass_1f"], face_east=False)
    for mx_1f in range(25, 55, 2):
        scope.box((float(mx_1f), 29.18, 2.15), (0.07, 0.12, 3.82), p["mullion_dark"])
    for my_1f in range(45, 63, 2):
        scope.box((8.98, float(my_1f), 2.15), (0.12, 0.07, 3.82), p["mullion_dark"])

    # Crisp white square 1F arcade columns & silver soffit fascia
    scope.box((31.65, 28.55, z_1f), (47.7, 1.35, 0.32), p["podium_alu"])
    scope.box((8.45, 45.8, z_1f), (1.30, 35.2, 0.32), p["podium_alu"])
    for px_col in range(8, 56, 4):
        scope.box((float(px_col) + 0.3, 28.28, 2.14), (0.52, 0.52, 4.00), p["podium_col_white"])
    for py_col in range(32, 63, 4):
        scope.box((8.18, float(py_col), 2.14), (0.52, 0.52, 4.00), p["podium_col_white"])

    # 2. LEFT CORNER FOLDED CELADON-JADE 3D U-CHANNEL GLASS & CONTINUOUS 4F COFFERED VISION GALLERY (lx in [7.8, 24.6])
    # Continuous 3.8 m deep 4F exhibition gallery across BOTH seg_k==0 & seg_k==1 (lx in [8.2, 24.6])!
    scope.box((16.4, 30.8, 13.90), (16.2, 4.6, 0.22), p["interior_slab"])
    scope.box((16.4, 30.8, 18.60), (16.2, 4.6, 0.20), p["interior_wall"])
    scope.box((16.4, 33.0, 16.25), (16.2, 0.24, 4.65), p["interior_wall"])
    for cx_4f in (9.6, 12.2, 14.8, 17.2, 19.6, 22.0, 23.8):
        scope.box((cx_4f, 30.8, 18.38), (0.24, 4.2, 0.28), p["interior_slab"])
        if cx_4f < 23.0:
            scope.box((cx_4f + 1.1, 30.4, 18.44), (0.95, 1.45, 0.05), p["gallery_warm"])
    for col_4f in (11.2, 16.8, 22.2):
        scope.cylinder((col_4f, 29.8, 13.95), (col_4f, 29.8, 18.55), 0.24, p["podium_col_white"], segments=12)

    left_fold = ((7.80, 28.25), (15.40, 27.80), (24.60, 28.35))
    for seg_k in range(2):
        xa, ya = left_fold[seg_k]
        xb, yb = left_fold[seg_k + 1]
        seg_w = math.hypot(xb - xa, yb - ya)
        n_ch = max(16, int(round(seg_w / 0.38)))
        for c_i in range(n_ch):
            ta, tb = c_i / n_ch, (c_i + 1) / n_ch
            cxa, cya = xa + (xb - xa) * ta, ya + (yb - ya) * ta
            cxb, cyb = xa + (xb - xa) * tb, ya + (yb - ya) * tb
            scope.quad((cxa, cya, z_1f + 0.14), (cxb, cyb, z_1f + 0.14),
                       (cxb, cyb, z_jade_top), (cxa, cya, z_jade_top), jade_tones[(seg_k + c_i) % 3])
            is_maj = (c_i % 3 == 0)
            scope.box((cxa, cya - (0.035 if is_maj else 0.012), 0.5 * (z_1f + (z_top if is_maj else z_jade_top))),
                      (0.055 if is_maj else 0.022, 0.11 if is_maj else 0.045, (z_top if is_maj else z_jade_top) - z_1f),
                      p["mullion_silver"])
        # 4 distinct internal vertical structural column shadow fins behind the celadon-jade U-channel glass!
        for fin_f in (0.20, 0.45, 0.70, 0.90):
            fx_j = xa + (xb - xa) * fin_f
            fy_j = ya + (yb - ya) * fin_f
            scope.box((fx_j, fy_j + 0.24, 0.5 * (z_1f + z_jade_top)),
                      (0.28, 0.34, z_jade_top - z_1f - 0.25), p["jade_fin"])
        scope.box((xb, yb - 0.035, 0.5 * (z_1f + z_top)), (0.065, 0.12, z_top - z_1f), p["mullion_silver"])
        for tz in (8.98, z_jade_top, z_top - 0.08):
            scope.beam((xa, ya - 0.03, tz), (xb, yb - 0.03, tz), 0.10, 0.12, p["podium_alu"])

        # Continuous transmissive/sky-reflective 4F vision glass across BOTH seg_k==0 & seg_k==1 (WJ_detail_02!)
        scope.quad((xa, ya, z_jade_top), (xb, yb, z_jade_top),
                   (xb, yb, z_top - 0.10), (xa, ya, z_top - 0.10), p["glass_4f_clear"])

    # NW Return along NE Branch Street (lx = 7.80, ly in [28.25, 63.0] — fine 0.42 m 3D U-channel glass ribs!)
    _quad_x(scope, 7.80, 28.25, 36.5, z_1f + 0.14, z_jade_top, p["jade_1"], face_east=False)
    _quad_x(scope, 7.84, 36.5, 49.5, z_1f + 0.14, z_jade_top, p["mullion_dark"], face_east=False)
    _quad_x(scope, 7.80, 49.5, 63.0, z_1f + 0.14, z_jade_top, p["jade_0"], face_east=False)
    _quad_x(scope, 7.80, 28.25, 63.0, z_jade_top, z_top - 0.10, p["glass_mirror"], face_east=False)
    n_nw_ch = 82
    for k_nw in range(n_nw_ch + 1):
        my_nw = 28.25 + (63.0 - 28.25) * k_nw / n_nw_ch
        is_maj = (k_nw % 3 == 0)
        scope.box((7.76, my_nw, 0.5 * (z_1f + (z_top if is_maj else z_jade_top))),
                  (0.10 if is_maj else 0.045, 0.055 if is_maj else 0.022, (z_top if is_maj else z_jade_top) - z_1f),
                  p["mullion_silver"])

    # 3. CENTER V-RECESSED WHITE HEXAGONAL STRUCTURAL-GLASS ATRIUM + 3D ESCALATORS (lx in [24.6, 39.6])
    atrium_fold = ((24.60, 28.35), (32.10, 30.40), (39.60, 28.30))
    # Cantilevered entrance marquee canopy (step_51_se2 center!)
    scope.box((32.10, 27.85, 4.56), (14.8, 3.60, 0.28), p["podium_alu"])
    scope.box((32.10, 26.10, 4.58), (14.85, 0.14, 0.34), p["mullion_dark"])
    for ex_sp in (26.5, 29.3, 32.1, 34.9, 37.7):
        scope.box((ex_sp, 27.4, 4.40), (0.55, 0.55, 0.04), p["atrium_warm"])

    # Deep 6.5 m 3D Atrium Mezzanine Slabs, Criss-Crossing 3D Escalators & Warm Chandeliers!
    for az_sl in (8.98, 13.85, 18.50):
        scope.box((32.10, 34.2, az_sl), (14.8, 4.8, 0.26), p["interior_slab"])
        scope.box((32.10, 32.6, az_sl - 0.16), (12.6, 0.48, 0.06), p["atrium_warm"])
    scope.box((32.10, 36.5, 11.4), (15.0, 0.28, 14.4), p["interior_wall"])
    # Criss-crossing 3D atrium escalators (with 20 individual 3D steps & glass balustrades!)
    scope.beam((27.2, 31.8, 4.35), (35.4, 33.0, 8.98), 1.02, 0.44, p["podium_alu"])
    scope.beam((36.6, 32.4, 8.98), (28.0, 33.4, 13.85), 1.02, 0.44, p["podium_alu"])
    for es_k in range(20):
        tf = (es_k + 0.5) / 20.0
        scope.box((27.2 + 8.2 * tf, 31.8 + 1.2 * tf, 4.55 + 4.63 * tf), (0.42, 0.78, 0.18), p["mullion_dark"])
        scope.box((36.6 - 8.6 * tf, 32.4 + 1.0 * tf, 9.18 + 4.87 * tf), (0.42, 0.78, 0.18), p["mullion_dark"])
    for col_at in (26.4, 37.8):
        scope.cylinder((col_at, 32.2, 4.35), (col_at, 32.2, 18.50), 0.30, p["podium_col_white"], segments=12)

    for seg_k in range(2):
        xa, ya = atrium_fold[seg_k]
        xb, yb = atrium_fold[seg_k + 1]
        scope.quad((xa, ya, 4.70), (xb, yb, 4.70), (xb, yb, 18.60), (xa, ya, 18.60), p["glass_atrium"])
        # True 3-column bold white elongated honeycomb hexagon structural mullions (NO horizontal zb crossbar!)
        n_cols = 3
        n_rows = 3
        scope.beam((xa, ya - 0.04, 18.62), (xb, yb - 0.04, 18.62), 0.095, 0.10, p["mullion_white"])
        for r_i in range(n_rows):
            za = 4.70 + (18.60 - 4.70) * r_i / n_rows
            zb = 4.70 + (18.60 - 4.70) * (r_i + 1) / n_rows
            zh_lo = za + 0.24 * (zb - za)
            zh_hi = za + 0.76 * (zb - za)
            for c_i in range(n_cols):
                ta, tb = c_i / n_cols, (c_i + 1) / n_cols
                tm = 0.5 * (ta + tb)
                pax, pay = xa + (xb - xa) * ta, ya + (yb - ya) * ta - 0.045
                pbx, pby = xa + (xb - xa) * tb, ya + (yb - ya) * tb - 0.045
                pmx, pmy = xa + (xb - xa) * tm, ya + (yb - ya) * tm - 0.055
                scope.beam((pax, pay, zh_lo), (pax, pay, zh_hi), 0.088, 0.095, p["mullion_white"])
                if c_i == n_cols - 1:
                    scope.beam((pbx, pby, zh_lo), (pbx, pby, zh_hi), 0.088, 0.095, p["mullion_white"])
                scope.beam((pax, pay, zh_hi), (pmx, pmy, zb), 0.088, 0.095, p["mullion_white"])
                scope.beam((pmx, pmy, zb), (pbx, pby, zh_hi), 0.088, 0.095, p["mullion_white"])
                scope.beam((pax, pay, zh_lo), (pmx, pmy, za), 0.088, 0.095, p["mullion_white"])
                scope.beam((pmx, pmy, za), (pbx, pby, zh_lo), 0.088, 0.095, p["mullion_white"])

    # 4. RIGHT RECESSED 3D FINE-PITCH LED MEDIA SCREEN & JADE-MINT 4F CROWN WING (lx in [39.6, 55.5])
    rx0, rx1 = 39.60, 55.50
    rcx = 0.5 * (rx0 + rx1)
    ry_f = 28.30
    # Dark metallic outer bezel frame + recessed 3D fine-pitch 0.62m cabinet-seamed matte-black LED display matrix!
    scope.box((rcx, ry_f + 0.16, 0.5 * (z_1f + z_jade_top)), (rx1 - rx0, 0.36, z_jade_top - z_1f), p["led_bezel"])
    led_x0, led_x1 = rx0 + 0.55, rx1 - 0.55
    led_z0, led_z1 = z_1f + 0.45, z_jade_top - 0.35
    n_cx, n_cz = 24, 14
    cw_l = (led_x1 - led_x0) / n_cx
    ch_l = (led_z1 - led_z0) / n_cz
    for ix in range(n_cx):
        for iz in range(n_cz):
            scope.box(
                (led_x0 + (ix + 0.5) * cw_l, ry_f - 0.015, led_z0 + (iz + 0.5) * ch_l),
                (cw_l - 0.018, 0.05, ch_l - 0.018),
                p["led_cab_0"] if ((ix + iz) % 2 == 0) else p["led_cab_1"],
            )

    # Upper 4F pale jade-mint vertical-channel fritted glass crown above LED screen
    n_rj = 13
    rw_j = (rx1 - rx0) / n_rj
    for rj in range(n_rj):
        jxa, jxb = rx0 + rj * rw_j, rx0 + (rj + 1) * rw_j
        _quad_y(scope, jxa, jxb, ry_f, z_jade_top, z_top - 0.10, jade_tones[rj % 3], face_south=True)
        scope.box((jxa, ry_f - 0.035, 0.5 * (z_jade_top + z_top)), (0.055, 0.10, z_top - z_jade_top), p["mullion_silver"])
    scope.box((rx1, ry_f - 0.035, 0.5 * (z_jade_top + z_top)), (0.065, 0.11, z_top - z_jade_top), p["mullion_silver"])

    # SE Return Wall (lx = 55.50, ly in [28.30, 63.0]) & Podium Roof Coping
    _quad_x(scope, rx1, ry_f, 63.0, z_1f + 0.14, z_top - 0.10, p["jade_0"], face_east=True)
    for my_se in range(30, 63, 2):
        scope.box((rx1 + 0.035, float(my_se), 0.5 * (z_1f + z_top)), (0.10, 0.055, z_top - z_1f), p["mullion_silver"])
    scope.box((31.65, 45.8, z_top - 0.04), (47.9, 35.1, 0.16), p["podium_alu"])


def _build_alibaba_hq_tower(scope, p):
    """Alibaba Group Beijing HQ (阿里中心, lx in [-35.5, -18.6], ly in [6.0, 52.0], Z=0..86.0m).

    Matches step_47, step_55_nw2 & 4K wj-greenland_ref_01: crisp rectangular silver-blue unitized
    curtain-wall office tower, cantilevered 1F curved-corner canopy, street-level dark granite
    monument wall with bold orange 3D 'Alibaba' letters (step_55_nw2!), and rooftop 'Alibaba' sign!
    """
    rng = Random(70711)
    x0, x1 = -35.4, -18.6
    y0, y1 = 6.2, 52.0
    h = 85.5
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0

    scope.box((cx, cy, 0.5 * h), (w - 0.8, d - 0.8, h), p["interior_wall"])
    scope.box((cx, cy, 0.22), (w + 0.2, d + 0.2, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.24), (w + 0.24, d + 0.24, 0.48), p["mullion_silver"])
    scope.box((cx, cy, h - 1.6), (w - 0.3, d - 0.3, 3.0), p["interior_dark"])  # open crown louver zone (ref_01!)

    fl_h = 3.70
    n_fl = int((h - 4.5) // fl_h)
    n_mx = 10
    n_my = 24
    dx_m, dy_m = w / n_mx, d / n_my

    for fl in range(n_fl):
        zf0 = 4.50 + fl * fl_h
        zf1 = zf0 + fl_h - 0.16
        scope.box((cx, cy, zf0 - 0.08), (w - 0.1, d - 0.1, 0.16), p["interior_slab"])
        for i in range(n_mx):
            xa, xb = x0 + i * dx_m + 0.03, x0 + (i + 1) * dx_m - 0.03
            _quad_y(scope, xa, xb, y0, zf0, zf1, p["cbd_blue_glass"][(fl + i + rng.randrange(2)) % 6], face_south=True)
            _quad_y(scope, xa, xb, y1, zf0, zf1, p["cbd_blue_glass"][(fl + i) % 6], face_south=False)
        for j in range(n_my):
            ya, yb = y0 + j * dy_m + 0.03, y0 + (j + 1) * dy_m - 0.03
            _quad_x(scope, x1, ya, yb, zf0, zf1, p["cbd_blue_glass"][(fl * 2 + j + rng.randrange(2)) % 6], face_east=True)
            _quad_x(scope, x0, ya, yb, zf0, zf1, p["cbd_blue_glass"][(fl + j) % 6], face_east=False)

    # Unitized extruded T-profile silver aluminum mullions & horizontal transoms on Alibaba HQ!
    for fl in range(n_fl + 1):
        zt = 4.50 + fl * fl_h
        scope.box((cx, y0 - 0.02, zt), (w + 0.08, 0.08, 0.08), p["mullion_silver"])
        scope.box((x1 + 0.02, cy, zt), (0.08, d + 0.08, 0.08), p["mullion_silver"])
    for i in range(n_mx + 1):
        mx = x0 + i * dx_m
        scope.box((mx, y0 - 0.03, 0.5 * h), (0.065, 0.11, h), p["mullion_silver"])
        scope.box((mx, y0 - 0.08, 0.5 * h), (0.095, 0.024, h), p["mullion_silver"])
        scope.box((mx, y1 + 0.03, 0.5 * h), (0.065, 0.10, h), p["mullion_silver"])
    for j in range(n_my + 1):
        my = y0 + j * dy_m
        scope.box((x1 + 0.03, my, 0.5 * h), (0.11, 0.065, h), p["mullion_silver"])
        scope.box((x1 + 0.08, my, 0.5 * h), (0.024, 0.095, h), p["mullion_silver"])

    # 1F Glazed Lobby + Cantilevered Silver/Glass Canopy + Dark Granite 'Alibaba' Monument Wall (step_55_nw2!)
    _quad_x(scope, x1 - 0.35, y0 + 0.5, y1 - 0.5, 0.35, 4.35, p["glass_1f"], face_east=True)
    scope.box((x1 + 0.85, 22.0, 4.48), (2.40, 31.0, 0.24), p["podium_alu"])
    scope.box((-27.2, 5.55, 2.05), (15.6, 0.85, 4.10), p["monument_granite"])
    scope.box((-27.2, 5.55, 4.18), (15.9, 1.02, 0.16), p["mullion_silver"])
    # Bold non-mirrored orange 3D 'Alibaba' sign at street level (local_yaw=0.0 facing -Y) AND rooftop crown (local_yaw=+pi/2 facing +X)!
    scope.text_3d("Alibaba", (-26.8, 5.06, 2.05), 1.45, p["alibaba_orange"],
                  local_yaw=0.0, max_width=10.5, bold=True, depth=0.10)
    scope.text_3d("Alibaba", (x1 + 0.14, 29.0, h - 3.2), 2.35, p["alibaba_orange"],
                  local_yaw=0.5 * math.pi, max_width=14.5, bold=True, depth=0.14)


def _build_posco_rounded_tower(scope, p, x0, x1, y0, y1, h, seed=0):
    """POSCO Center (浦项中心) aerodynamic smooth 10-seg rounded-corner silver-blue tower + louver ladders!"""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    r_c = 3.50
    n_arc = 8  # 8 segments per corner -> 36-pt smooth rounded rectangle ring (ZERO jagged black notches!)

    ring_pts = []
    corners_c = (
        (x0 + r_c, y0 + r_c, math.pi, 1.5 * math.pi),
        (x1 - r_c, y0 + r_c, 1.5 * math.pi, 2.0 * math.pi),
        (x1 - r_c, y1 - r_c, 0.0, 0.5 * math.pi),
        (x0 + r_c, y1 - r_c, 0.5 * math.pi, math.pi),
    )
    for ccx, ccy, a0, a1 in corners_c:
        for i in range(n_arc + 1):
            ang = a0 + (a1 - a0) * (i / n_arc)
            ring_pts.append((ccx + r_c * math.cos(ang), ccy + r_c * math.sin(ang)))

    n_p = len(ring_pts)
    nrms = []
    for k in range(n_p):
        px0, py0 = ring_pts[(k - 1) % n_p]
        px1, py1 = ring_pts[(k + 1) % n_p]
        tx, ty = px1 - px0, py1 - py0
        tl = max(1e-5, math.hypot(tx, ty))
        nrms.append((ty / tl, -tx / tl))

    core_pts = [(x - 0.75 * nx, y - 0.75 * ny) for (x, y), (nx, ny) in zip(ring_pts, nrms)]
    v_core = [(x, y, 0.0) for x, y in core_pts] + [(x, y, h) for x, y in core_pts]
    f_core = [(k, (k + 1) % n_p, n_p + (k + 1) % n_p, n_p + k) for k in range(n_p)]
    scope.mesh(v_core, f_core, p["interior_wall"], smooth=True)
    scope.poly3d([(x, y, h + 0.36) for x, y in ring_pts], p["posco_silver"])

    fl_h = 3.25
    n_fl = int((h - 0.6) // fl_h)
    for fl in range(n_fl):
        zf0 = 0.45 + fl * fl_h
        zf1 = min(h - 0.15, zf0 + fl_h - 0.22)
        v_gl = [(x, y, zf0) for x, y in ring_pts] + [(x, y, zf1) for x, y in ring_pts]
        m_gl = [p["cbd_blue_glass"][(fl * 2 + k + rng.randrange(2)) % 6] for k in range(n_p)]
        scope.mesh(v_gl, f_core, m_gl, smooth=True)
        # Thin silver horizontal spandrel ring
        sp_pts = [(x + 0.04 * nx, y + 0.04 * ny) for (x, y), (nx, ny) in zip(ring_pts, nrms)]
        v_sp = [(x, y, zf1) for x, y in sp_pts] + [(x, y, zf1 + 0.22) for x, y in sp_pts]
        scope.mesh(v_sp, f_core, p["posco_silver"], smooth=True)

    # Fine vertical silver mullions around flat & rounded segments
    for k in range(n_p):
        px, py = ring_pts[k]
        nx, ny = nrms[k]
        scope.box((px + 0.03 * nx, py + 0.03 * ny, 0.5 * h), (0.065, 0.065, h), p["mullion_silver"])
    scope.box((cx, cy, h + 0.18), (w - 1.2, d - 1.2, 0.36), p["posco_silver"])

    # Signature POSCO vertical ladders of flush dark horizontal mechanical louver slots (step_47 & step_51_se2!)
    # Placed cleanly on the flat SW (-Y = y0) & NW (-X = x0) faces just inside the rounded corners!
    slot_w = 2.85
    sw_ladder_x = x0 + r_c + 2.2
    nw_ladder_y = y0 + r_c + 2.2
    for lx_fr in (sw_ladder_x - 0.5 * slot_w, sw_ladder_x + 0.5 * slot_w):
        scope.box((lx_fr, y0 - 0.05, 0.5 * h), (0.14, 0.12, h), p["posco_silver"])
    for ly_fr in (nw_ladder_y - 0.5 * slot_w, nw_ladder_y + 0.5 * slot_w):
        scope.box((x0 - 0.05, ly_fr, 0.5 * h), (0.12, 0.14, h), p["posco_silver"])
    for fl in range(1, n_fl):
        zs = 0.45 + fl * fl_h + 0.45 * fl_h
        _quad_y(scope, sw_ladder_x - 0.48 * slot_w, sw_ladder_x + 0.48 * slot_w, y0 - 0.025,
                zs - 0.30, zs + 0.30, p["posco_vent"], face_south=True)
        _quad_x(scope, x0 - 0.025, nw_ladder_y - 0.48 * slot_w, nw_ladder_y + 0.48 * slot_w,
                zs - 0.30, zs + 0.30, p["posco_vent"], face_east=False)
        # 4 real 3D horizontal mechanical louver blades inside every POSCO vent slot!
        for lb_k in range(4):
            z_lb = zs - 0.22 + lb_k * 0.145
            scope.box((sw_ladder_x, y0 - 0.045, z_lb), (0.94 * slot_w, 0.055, 0.032), p["posco_vent"])
            scope.box((x0 - 0.045, nw_ladder_y, z_lb), (0.055, 0.94 * slot_w, 0.032), p["posco_vent"])


def _build_posco_cantilevered_wedge_podium(scope, p):
    """Iconic POSCO Outward-Cantilevered Horizontal-Louvered Glass Wedge Podium (step_51_se2 & 4K ref_01 right!).

    Shifted NW (x0_b=73.5 -> x0_t=69.2) with gleaming #d8e0e8 0.30x0.09 m horizontal silver sun-louvers,
    sky-catching wedge glass, upper clear gridded clerestory & lit interior slabs/columns!
    """
    x0_b, x1_b = 73.5, 134.0
    y0_b, y1_b = 25.0, 49.0
    x0_t, x1_t = 69.2, 134.0
    y0_t, y1_t = 21.4, 49.0
    z0, z_top = 0.25, 19.40

    scope.box((104.5, 41.2, 0.5 * z_top), (56.0, 14.8, z_top - 0.4), p["podium_alu"])
    for z_sl in (4.8, 9.6, 14.4, 19.0):
        scope.box((103.0, 35.8, z_sl), (58.0, 22.2, 0.30), p["podium_col_white"])
        scope.box((102.0, 27.5, z_sl - 0.16), (54.0, 0.42, 0.06), p["office_troffer"])
    for col_x in range(76, 133, 6):
        scope.cylinder((float(col_x), 26.8, 0.30), (float(col_x), 26.8, 19.0), 0.34, p["podium_col_white"], segments=10)

    scope.quad((x0_b, y0_b, z0), (x1_b, y0_b, z0), (x1_t, y0_t, z_top), (x0_t, y0_t, z_top), p["glass_wedge"])
    scope.quad((x0_b, y1_b, z0), (x0_b, y0_b, z0), (x0_t, y0_t, z_top), (x0_t, y1_t, z_top), p["glass_wedge"])
    _quad_x(scope, x1_b, y0_b, y1_b, z0, z_top, p["cbd_blue_glass"][1], face_east=True)
    scope.poly3d([(x0_t, y0_t, z_top), (x1_t, y0_t, z_top), (x1_t, y1_t, z_top), (x0_t, y1_t, z_top)], p["podium_alu"])

    n_wx = 22
    for i in range(n_wx + 1):
        t = i / n_wx
        xb = x0_b + (x1_b - x0_b) * t
        xt = x0_t + (x1_t - x0_t) * t
        scope.beam((xb, y0_b - 0.04, z0), (xt, y0_t - 0.04, z_top), 0.085, 0.12, p["louver_bright"])
    n_wy = 9
    for j in range(n_wy + 1):
        t = j / n_wy
        yb = y0_b + (y1_b - y0_b) * t
        yt = y0_t + (y1_t - y0_t) * t
        scope.beam((x0_b - 0.04, yb, z0), (x0_t - 0.04, yt, z_top), 0.12, 0.085, p["louver_bright"])

    for k in range(21):
        zl = 1.00 + k * 0.72
        s = (zl - z0) / (z_top - z0)
        xl = x0_b + (x0_t - x0_b) * s
        yl = y0_b + (y0_t - y0_b) * s
        scope.beam((xl - 0.20, yl - 0.20, zl), (x1_b, yl - 0.20, zl), 0.30, 0.09, p["louver_bright"])
        scope.beam((xl - 0.20, yl - 0.20, zl), (xl - 0.20, y1_b, zl), 0.30, 0.09, p["louver_bright"])
    for zc in (16.65, 17.95, 19.32):
        s = (zc - z0) / (z_top - z0)
        xl = x0_b + (x0_t - x0_b) * s
        yl = y0_b + (y0_t - y0_b) * s
        scope.beam((xl - 0.08, yl - 0.08, zc), (x1_b, yl - 0.08, zc), 0.16, 0.11, p["louver_bright"])
        scope.beam((xl - 0.08, yl - 0.08, zc), (xl - 0.08, y1_b, zc), 0.16, 0.11, p["louver_bright"])


def _build_faceted_vertical_fin_tower(scope, p, cx, cy, rx, ry, yaw_deg, h, fin_mat, glass_list, n_seg=44):
    """Chamfered/faceted superellipse vertical-fin skyscraper (Poly International / Dawangjing towers!).

    Uses a superellipse exponent (|cos|^0.62) + dense ~1.4 m bright champagne-silver vertical fins over
    sky-reflective pale silver-blue glass so it reads as a crisp modern faceted tower, NOT a dark smokestack!
    """
    c_y, s_y = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    pts = []
    for k in range(n_seg):
        th = 2.0 * math.pi * k / n_seg
        ct, st = math.cos(th), math.sin(th)
        u = rx * (1.0 if ct >= 0 else -1.0) * (abs(ct) ** 0.62)
        v = ry * (1.0 if st >= 0 else -1.0) * (abs(st) ** 0.62)
        pts.append((cx + c_y * u - s_y * v, cy + s_y * u + c_y * v))

    fl_h = 3.60
    n_fl = max(5, int(h // fl_h))
    faces = [(k, (k + 1) % n_seg, n_seg + (k + 1) % n_seg, n_seg + k) for k in range(n_seg)]
    for fl in range(n_fl):
        z0 = 0.30 + fl * fl_h
        z1 = min(h, z0 + fl_h - 0.16)
        verts = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]
        mats = [glass_list[(fl + k) % len(glass_list)] for k in range(n_seg)]
        scope.mesh(verts, faces, mats, smooth=False)
        sp_v = [(x, y, z1) for x, y in pts] + [(x, y, min(h, z1 + 0.16)) for x, y in pts]
        scope.mesh(sp_v, faces, fin_mat, smooth=False)
    scope.poly3d([(x, y, h) for x, y in pts], fin_mat)

    for k in range(n_seg):
        px, py = pts[k]
        px_prev, py_prev = pts[(k - 1) % n_seg]
        px_next, py_next = pts[(k + 1) % n_seg]
        tx, ty = px_next - px_prev, py_next - py_prev
        tl = max(1e-4, math.hypot(tx, ty))
        nx, ny = ty / tl, -tx / tl
        scope.box((px + 0.10 * nx, py + 0.10 * ny, 0.5 * (h + 0.9)),
                  (0.22, 0.10, h + 0.9), fin_mat, local_yaw=math.atan2(ny, nx))


def _luxury_wangjing_residential_4sided(scope, p, x0, x1, y0, y1, h, body_k="res_charcoal", frame_k="res_frame_white", seed=0):
    """4-sided articulated Wangjing luxury residential high-rise (WJ_02_axis center & step_51_se2 far-right!)."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w, d, h), p[body_k])
    scope.box((cx, cy, 0.22), (w + 0.22, d + 0.22, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.24), (w + 0.36, d + 0.36, 0.48), p[frame_k])
    # Twin stepped crown frames (WJ_02_axis center!)
    for sx_c in (-0.26, 0.26):
        scope.box((cx + sx_c * w, cy, h + 1.35), (w * 0.32, d * 0.56, 1.80), p[frame_k])
        scope.box((cx + sx_c * w, cy, h + 1.30), (w * 0.24, d * 0.62, 1.30), p[body_k])

    fl_h = 2.95
    n_fl = max(5, int((h - 1.2) // fl_h))
    n_bx = max(3, int(round(w / 3.6)))
    n_by = max(3, int(round(d / 3.6)))
    dx_b, dy_b = w / n_bx, d / n_by

    # Bold proud vertical white/cream architectural frame pilasters + horizontal balcony spandrels + 6-tone glass!
    for i in range(n_bx + 1):
        mx = x0 + i * dx_b
        scope.box((mx, y0 - 0.10, 0.5 * h), (0.58, 0.24, h), p[frame_k])
        scope.box((mx, y1 + 0.10, 0.5 * h), (0.58, 0.24, h), p[frame_k])
    for j in range(n_by + 1):
        my = y0 + j * dy_b
        scope.box((x0 - 0.10, my, 0.5 * h), (0.24, 0.58, h), p[frame_k])
        scope.box((x1 + 0.10, my, 0.5 * h), (0.24, 0.58, h), p[frame_k])

    for fl in range(n_fl):
        zf0 = 0.95 + fl * fl_h
        if zf0 + 2.15 > h - 0.25:
            continue
        scope.box((cx, cy, zf0 - 0.12), (w + 0.16, d + 0.16, 0.22), p[frame_k] if (fl % 2 == 0) else p["mullion_silver"])
        for i in range(n_bx):
            xa, xb = x0 + i * dx_b + 0.34, x0 + (i + 1) * dx_b - 0.34
            wcx = 0.5 * (xa + xb)
            ww_i = xb - xa
            _quad_y(scope, xa, xb, y0 - 0.04, zf0 + 0.04, zf0 + 2.12,
                    p["dark_glass"][(fl + i + rng.randrange(2)) % 6], face_south=True)
            _quad_y(scope, xa, xb, y1 + 0.04, zf0 + 0.04, zf0 + 2.12,
                    p["dark_glass"][(fl + i) % 6], face_south=False)
            # 3D hollow 4-bar window casement stiles, central mullion, upper transom & balcony guardrail bar!
            for f_sgn, fy_w in ((-1.0, y0), (1.0, y1)):
                if f_sgn < 0:
                    scope.box((xa + 0.02, fy_w + f_sgn * 0.055, zf0 + 1.08), (0.045, 0.06, 2.08), p["mullion_silver"])
                    scope.box((xb - 0.02, fy_w + f_sgn * 0.055, zf0 + 1.08), (0.045, 0.06, 2.08), p["mullion_silver"])
                scope.box((wcx, fy_w + f_sgn * 0.055, zf0 + 1.08), (0.048, 0.06, 2.08), p["mullion_silver"])
                scope.box((wcx, fy_w + f_sgn * 0.055, zf0 + 1.56), (ww_i, 0.06, 0.045), p["mullion_silver"])
                scope.box((wcx, fy_w + f_sgn * 0.085, zf0 + 0.62), (ww_i, 0.04, 0.036), p[frame_k])
        for j in range(n_by):
            ya, yb = y0 + j * dy_b + 0.34, y0 + (j + 1) * dy_b - 0.34
            wcy = 0.5 * (ya + yb)
            ww_j = yb - ya
            _quad_x(scope, x0 - 0.04, ya, yb, zf0 + 0.04, zf0 + 2.12,
                    p["dark_glass"][(fl + j) % 6], face_east=False)
            _quad_x(scope, x1 + 0.04, ya, yb, zf0 + 0.04, zf0 + 2.12,
                    p["dark_glass"][(fl + j + 2) % 6], face_east=True)
            for f_sgn, fx_w in ((-1.0, x0), (1.0, x1)):
                if f_sgn < 0 or cx < 0:
                    scope.box((fx_w + f_sgn * 0.055, ya + 0.02, zf0 + 1.08), (0.06, 0.045, 2.08), p["mullion_silver"])
                    scope.box((fx_w + f_sgn * 0.055, yb - 0.02, zf0 + 1.08), (0.06, 0.045, 2.08), p["mullion_silver"])
                scope.box((fx_w + f_sgn * 0.055, wcy, zf0 + 1.08), (0.06, 0.048, 2.08), p["mullion_silver"])
                scope.box((fx_w + f_sgn * 0.055, wcy, zf0 + 1.56), (0.06, ww_j, 0.045), p["mullion_silver"])
                scope.box((fx_w + f_sgn * 0.085, wcy, zf0 + 0.62), (0.04, ww_j, 0.036), p[frame_k])


def _build_wangjing_skyscraper_canyon(root, p):
    """Alibaba HQ, twin fluted Poly towers, POSCO twin rounded towers + wedge podium & 4-sided residential canyon."""
    scope = root

    # 1. Left Across NE Branch Street (lx in [-35.5, -18.6]): Alibaba Group Beijing HQ + Twin Champagne-Silver Faceted Poly Towers!
    #    (Misplaced east-branch cylinder at cx=10.5 DELETED so Greenland's left flank opens cleanly to sky!)
    _build_alibaba_hq_tower(scope, p)
    _build_faceted_vertical_fin_tower(
        scope, p, cx=-26.5, cy=102.0, rx=7.2, ry=15.0, yaw_deg=4.0, h=76.5,
        fin_mat=p["poly_champagne"], glass_list=p["poly_sky_glass"], n_seg=48
    )
    _build_faceted_vertical_fin_tower(
        scope, p, cx=-27.4, cy=140.0, rx=6.5, ry=13.2, yaw_deg=2.0, h=58.5,
        fin_mat=p["poly_champagne"], glass_list=p["poly_sky_glass"], n_seg=42
    )

    # 2. Mid-Gap Slender Champagne-Ribbed Tower Peeking Between Greenland & POSCO Tower 1 (step_47 & step_51_se2!)
    _build_faceted_vertical_fin_tower(
        scope, p, cx=47.5, cy=132.0, rx=6.4, ry=10.8, yaw_deg=-10.0, h=66.0,
        fin_mat=p["mid_champagne"], glass_list=p["poly_sky_glass"], n_seg=36
    )

    # 3. Right Side: POSCO Center Twin Rounded-Corner Silver-Blue Towers + Outward-Cantilevered Louvered Wedge Podium!
    _build_posco_rounded_tower(scope, p, 56.0, 80.5, 67.0, 96.0, 64.5, seed=801)
    _build_posco_rounded_tower(scope, p, 76.5, 103.5, 36.0, 65.0, 59.5, seed=802)
    _build_posco_cantilevered_wedge_podium(scope, p)

    # 4. SE Hongtai East St Luxury High-Rise Residential Cluster (step_51_se2 far-right & WJ_02_axis center!)
    #    Strictly inside lx <= 214.0!
    _luxury_wangjing_residential_4sided(scope, p, 128.0, 152.0, 54.0, 82.0, 48.5,
                                        body_k="res_brown", frame_k="res_cream", seed=810)
    _luxury_wangjing_residential_4sided(scope, p, 148.0, 178.0, 24.5, 52.0, 51.0,
                                        body_k="res_charcoal", frame_k="res_frame_white", seed=811)
    _luxury_wangjing_residential_4sided(scope, p, 184.0, 211.0, 23.0, 50.0, 47.0,
                                        body_k="res_charcoal", frame_k="res_frame_white", seed=812)
    _luxury_wangjing_residential_4sided(scope, p, 162.0, 194.0, 58.0, 88.0, 45.0,
                                        body_k="res_brown", frame_k="res_cream", seed=813)

    # 5. 4-Sided SW Behind-Camera High-Rise Residential Slabs (ly in [-19.4, -13.4], strictly >= -19.6 > -20.0!)
    for idx_sw, (bx0, bx1, bh) in enumerate(((46.0, 86.0, 46.5), (96.0, 138.0, 43.0), (148.0, 190.0, 39.5))):
        _luxury_wangjing_residential_4sided(scope, p, bx0, bx1, -19.2, -13.5, bh,
                                            body_k="res_brown", frame_k="res_cream", seed=820 + idx_sw)
    _luxury_wangjing_residential_4sided(scope, p, -34.5, -21.5, -19.0, 1.5, 28.0,
                                        body_k="res_charcoal", frame_k="res_frame_white", seed=825)

    # 6. Close Blank White Sky Gap at NE Branch-Street T-Intersection (ly in [184.8, 193.5], step_47_seed!)
    #    4-sided pale-stone/terracotta & glass T-junction mid-rise closing the asphalt road end cleanly!
    _luxury_wangjing_residential_4sided(scope, p, -19.2, 8.8, 184.8, 193.5, 26.5,
                                        body_k="res_terracotta", frame_k="res_cream", seed=829)
    scope.box((213.2, 6.0, 0.65), (1.40, 46.0, 1.30), p["interior_slab"])
    scope.box((212.4, 6.0, 1.38), (0.28, 46.2, 0.24), p["res_frame_white"])

    # Warm terracotta/cream & glass 4-sided Wangjing towers flanking far NE branch street (WJ_02_facade bottom-left!)
    _luxury_wangjing_residential_4sided(scope, p, -34.8, -19.6, 158.0, 174.5, 26.5,
                                        body_k="res_terracotta", frame_k="res_cream", seed=830)
    _luxury_wangjing_residential_4sided(scope, p, -34.5, -19.6, 176.5, 192.8, 31.0,
                                        body_k="res_brown", frame_k="res_frame_white", seed=831)
    _luxury_wangjing_residential_4sided(scope, p, 9.4, 24.8, 174.0, 192.8, 24.5,
                                        body_k="res_charcoal", frame_k="res_frame_white", seed=832)


def build_landmark(ir, root):
    """Build all Wave-2 GTA-grade C07 wj-greenland SOM diagrid tower, folded podium & Dawangjing CBD canyon."""
    p = _palette(ir)
    _build_greenland_diagrid_tower(root, p)
    _build_folded_glass_podium(root, p)
    _build_wangjing_skyscraper_canyon(root, p)
