"""Wangjing Greenland Center (望京绿地中心) — SOM Crystalline Diagrid Skyscraper & Folded Glass Podium.

Authored in the rotated local metric frame:
  origin = (2051.3, 9715.3, 0.0), rotation_deg = -43.09
  +X = SE (133.09 deg) down Hongtai East St, +Y = NE (43.09 deg) toward Wangjing Greenland Center.

Implements:
- Signature #1A: Wangjing Greenland Center 101 m crystalline diagrid skyscraper centered at
  (lx=+25.0, ly=+86.0), 100% uncut in 16:9 Main.png, built with 23 tiers of real 3D 4-facet
  pyramidal/trapezoidal glass units (+0.38 m outward fold) crossed by silver-white aluminum
  diagrid exoskeleton struts, recessed interior core/floor slabs, and chamfered white crown.
- Signature #1B: 4-story folded/faceted glass commercial podium (Z=0.15..18.8 m, sharp 1:5.4
  scale contrast against the 101 m tower), frustum-calibrated across lx in [+7.8, +55.5],
  ly in [+28.1, +63.5] (clear of NE branch street lx<=4.5 and corner plaza/hoarding ly<=28.0):
  1F recessed silver-pilaster arcade, 2F-3F folded frosted mint-jade glass volume with vertical
  fins, 4F clear/dark-backed gallery glass revealing interior columns & slabs, center inward-folded
  hexagonal-diagrid structural-glass entrance atrium, and right recessed matte-black LED media
  screen under a mint-jade upper glass crown.
- Flanking Wangjing Skyscraper Canyon: Poly vertical-fin curved glass tower across the NE branch
  street (lx in [-37.0, -20.2]), slender vertical-ribbed bronze-silver tower in the mid-left gap,
  POSCO Center twin curved sky-blue glass towers with ladder vent slots on the right, and SE/SW/NE
  canyon buildings sealing 100% of ground horizons strictly inside lx in [-38.0, +228.0],
  ly in [-22.0, +205.0].
"""

from __future__ import annotations

import math
from random import Random


def _palette(ir):
    def make(name, color, kind="plain", rough=0.72, metal=0.0, emit=0.0):
        return ir.mat(
            f"WJGL_LM_{name}",
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # Greenland Center diagrid aluminum struts & bright crown
        "diagrid_alu": make("diagrid_alu", "#e8edf2", "paint", rough=0.25, metal=0.22),
        "crown_white": make("crown_white", "#eef2f6", "paint", rough=0.27, metal=0.16),
        "mullion_silver": make("mullion_silver", "#c5cdd4", "metal", rough=0.32, metal=0.62),
        "mullion_dark": make("mullion_dark", "#242a32", "metal", rough=0.40, metal=0.52),
        "sign_gold": make("sign_gold", "#c7ab78", "metal", rough=0.36, metal=0.45),
        # Folded commercial podium: frosted mint-jade glass, clear gallery glass, LED screen
        "glass_jade": make("glass_jade", "#89a89e", "facade_glass", rough=0.17, metal=0.36),
        "glass_jade_lt": make("glass_jade_lt", "#9ab9af", "facade_glass", rough=0.15, metal=0.38),
        "glass_clear": make("glass_clear", "#7e99a8", "glass", rough=0.08, metal=0.06),
        "glass_atrium": make("glass_atrium", "#4c677c", "glass", rough=0.07, metal=0.10),
        "glass_mirror": make("glass_mirror", "#b5cad9", "facade_glass", rough=0.07, metal=0.52),
        "led_black": make("led_black", "#17191d", "plain", rough=0.52, metal=0.05),
        "podium_alu": make("podium_alu", "#cfd5db", "metal", rough=0.30, metal=0.54),
        # Interior backing rooms & slabs (strictly zero coplanar opaque walls!)
        "interior_dark": make("interior_dark", "#151920", rough=0.84),
        "interior_wall": make("interior_wall", "#2f343c", rough=0.78),
        "interior_slab": make("interior_slab", "#494e54", rough=0.70),
        "interior_glow": make("interior_glow", "#e8dac0", rough=0.42, emit=0.48),
        # Flanking Wangjing skyscrapers (Poly curved fin tower, POSCO twin blue towers, SE canyon)
        "poly_fin": make("poly_fin", "#d5dce2", "metal", rough=0.30, metal=0.56),
        "rib_bronze": make("rib_bronze", "#9e968e", "metal", rough=0.36, metal=0.48),
        "posco_silver": make("posco_silver", "#dce3ea", "paint", rough=0.28, metal=0.24),
        "posco_vent": make("posco_vent", "#26303a", "metal", rough=0.46, metal=0.40),
        "apt_stripe_w": make("apt_stripe_w", "#dcdad3", rough=0.74),
        "apt_stripe_g": make("apt_stripe_g", "#474c52", rough=0.78),
        "apt_brown": make("apt_brown", "#5c4a42", rough=0.80),
        "plinth": make("plinth", "#53575c", rough=0.80),
        "roof_dark": make("roof_dark", "#3e4247", rough=0.84),
    }
    p["diagrid_glass"] = [
        make(f"dglass_{i}", col, "facade_glass", rough=0.07 + 0.012 * i, metal=0.48)
        for i, col in enumerate(("#8eb3cf", "#a6c5dd", "#759cb9", "#bed6e8"))
    ]
    p["posco_glass"] = [
        make(f"pglass_{i}", col, "facade_glass", rough=0.09 + 0.012 * i, metal=0.46)
        for i, col in enumerate(("#6e96b3", "#82a9c4", "#587f9c", "#95b9d1"))
    ]
    p["dark_glass"] = [
        make(f"dkglass_{i}", col, "facade_glass", rough=0.12 + 0.015 * i, metal=0.42)
        for i, col in enumerate(("#364958", "#415666", "#2c3c49", "#4b6273"))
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
    """Signature #1A: Wangjing Greenland Center Crystalline Diagrid Skyscraper at (27.0, 91.5), Z=0..82.4m.

    Frustum-calibrated so all 4 corners of the chamfered white crown + '绿地中心' crest sit 100% uncut
    inside 16:9 Main.png (~93..95% height, leaving ~5..7% blue sky above) with fine 9x25 diagrid facets!
    """
    scope = root
    cx, cy = 27.0, 91.5
    z_base = 4.0
    z_diag_top = 77.8
    z_crown_top = 82.4
    n_tiers = 25  # 25 fine diagrid tiers
    n_bays = 9    # 9 fine diamond modules across each face
    hw_base = 15.2
    hw_top = 12.2

    def hw_at(z_val):
        s = max(0.0, min(1.0, (z_val - z_base) / (z_diag_top - z_base)))
        return hw_base + (hw_top - hw_base) * s

    dh = (z_diag_top - z_base) / n_tiers

    # Recessed interior core & floor slabs (inset 0.75 m behind diagrid glass — zero coplanarity!)
    scope.box((cx, cy, 0.5 * z_diag_top), (2.0 * hw_top - 1.6, 2.0 * hw_top - 1.6, z_diag_top), p["interior_wall"])
    for fl in range(0, n_tiers + 1, 2):
        zf = z_base + fl * dh
        hw_f = hw_at(zf) - 0.55
        scope.box((cx, cy, zf), (2.0 * hw_f, 2.0 * hw_f, 0.22), p["interior_slab"])

    faces_def = (
        ((1.0, 0.0), (0.0, -1.0)),
        ((0.0, 1.0), (1.0, 0.0)),
        ((-1.0, 0.0), (0.0, 1.0)),
        ((0.0, -1.0), (-1.0, 0.0)),
    )

    fold_out = 0.34  # 3D crystalline pyramidal/trapezoidal outward facet projection!

    for f_idx, ((ux, uy), (nx, ny)) in enumerate(faces_def):
        for t_j in range(n_tiers):
            z0 = z_base + t_j * dh
            z1 = z0 + dh
            zm = 0.5 * (z0 + z1)
            hw0 = hw_at(z0)
            hw1 = hw_at(z1)
            hwm = hw_at(zm)

            for b_i in range(n_bays):
                fa = -1.0 + 2.0 * b_i / n_bays
                fb = -1.0 + 2.0 * (b_i + 1) / n_bays
                fm = 0.5 * (fa + fb)

                p00 = (cx + hw0 * nx + (fa * hw0) * ux, cy + hw0 * ny + (fa * hw0) * uy, z0)
                p10 = (cx + hw0 * nx + (fb * hw0) * ux, cy + hw0 * ny + (fb * hw0) * uy, z0)
                p11 = (cx + hw1 * nx + (fb * hw1) * ux, cy + hw1 * ny + (fb * hw1) * uy, z1)
                p01 = (cx + hw1 * nx + (fa * hw1) * ux, cy + hw1 * ny + (fa * hw1) * uy, z1)
                pm = (
                    cx + (hwm + fold_out) * nx + (fm * hwm) * ux,
                    cy + (hwm + fold_out) * ny + (fm * hwm) * uy,
                    zm,
                )

                scope.mesh(
                    (p00, p10, p11, p01, pm),
                    ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)),
                    (
                        p["diagrid_glass"][2],
                        p["diagrid_glass"][3],
                        p["diagrid_glass"][1],
                        p["diagrid_glass"][0],
                    ),
                    smooth=False,
                )

                if f_idx in (0, 1, 3):
                    scope.beam(p00, pm, 0.13, 0.14, p["diagrid_alu"])
                    scope.beam(pm, p11, 0.13, 0.14, p["diagrid_alu"])
                    scope.beam(p10, pm, 0.13, 0.14, p["diagrid_alu"])
                    scope.beam(pm, p01, 0.13, 0.14, p["diagrid_alu"])
            c_l = (cx + hw1 * nx - hw1 * ux, cy + hw1 * ny - hw1 * uy, z1)
            c_r = (cx + hw1 * nx + hw1 * ux, cy + hw1 * ny + hw1 * uy, z1)
            scope.beam(c_l, c_r, 0.09, 0.10, p["diagrid_alu"])

        e_bot = (cx + hw_base * nx - hw_base * ux, cy + hw_base * ny - hw_base * uy, 0.0)
        e_top = (cx + hw_top * nx - hw_top * ux, cy + hw_top * ny - hw_top * uy, z_crown_top)
        scope.beam(e_bot, e_top, 0.26, 0.26, p["diagrid_alu"])

    # Sleek Chamfered White Aluminum Crown Band (Z = 77.8..82.4 m) + non-mirrored '绿地中心' crest!
    hw_c = hw_top - 0.15
    z_cmid = 0.5 * (z_diag_top + z_crown_top)
    ch_h = z_crown_top - z_diag_top
    scope.box((cx, cy, z_cmid), (2.0 * hw_c, 2.0 * hw_c, ch_h), p["crown_white"])
    for cz_r in (z_diag_top + 0.15, z_cmid, z_crown_top - 0.14):
        scope.box((cx, cy, cz_r), (2.0 * hw_top + 0.16, 2.0 * hw_top + 0.16, 0.24), p["diagrid_alu"])
    for k_c in range(10):
        u_off = -hw_top + (2.0 * hw_top) * k_c / 9.0
        scope.box((cx + u_off, cy - hw_top, z_cmid), (0.16, 0.22, ch_h), p["diagrid_alu"])
        scope.box((cx - hw_top, cy + u_off, z_cmid), (0.22, 0.16, ch_h), p["diagrid_alu"])
    scope.text_3d(
        "绿地中心",
        (cx, cy - hw_top - 0.08, z_cmid),
        1.68,
        p["sign_gold"],
        local_yaw=0.0,
        max_width=13.0,
        bold=True,
        depth=0.10,
    )


def _build_folded_glass_podium(root, p):
    """Signature #1B: 4-Story Folded/Faceted Glass Commercial Podium (玻璃裙房折面, Z = 0.15..18.8 m).

    Frustum-calibrated across lx in [+7.8, +55.5], ly in [+28.1, +63.5] (100% clear of NE branch
    street lx<=4.5 and corner plaza/hoarding ly<=28.0) matching WJ_02_facade & WJ_detail_02!
    """
    scope = root
    z_1f = 4.25
    z_jade_top = 13.85
    z_top = 18.80

    # 1. Ground-Floor Recessed Silver-Pilaster Arcade & Interior Backing Core (Z = 0.0..4.25)
    scope.box((31.65, 46.5, 0.14), (47.5, 35.5, 0.28), p["plinth"])
    scope.box((31.65, 47.2, 0.5 * z_top), (45.2, 33.0, z_top - 0.4), p["interior_dark"])
    # 1F recessed retail glass & silver aluminum columns along SW (ly=28.8) & NW (lx=8.4) arcades
    _quad_y(scope, 8.6, 54.8, 28.85, 0.28, z_1f - 0.15, p["glass_clear"], face_south=True)
    _quad_x(scope, 8.55, 28.85, 62.5, 0.28, z_1f - 0.15, p["glass_clear"], face_east=False)
    scope.box((31.65, 28.45, z_1f), (47.6, 1.15, 0.34), p["podium_alu"])
    scope.box((8.35, 45.8, z_1f), (1.05, 35.2, 0.34), p["podium_alu"])
    for px_col in range(9, 56, 4):
        scope.box((float(px_col), 28.35, 2.15), (0.38, 0.55, 4.05), p["podium_alu"])
    for py_col in range(29, 63, 4):
        scope.box((8.25, float(py_col), 2.15), (0.55, 0.38, 4.05), p["podium_alu"])

    # 2. LEFT CORNER FOLDED FROSTED-JADE & 4F CLEAR-DARK GALLERY WING (lx in [7.8, 24.6], ly in [27.85, 63.0])
    # Folded SW front polyline: (7.8, 28.25) -> (15.4, 27.82) [convex fold!] -> (24.6, 28.35)
    left_fold = ((7.80, 28.25), (15.40, 27.82), (24.60, 28.35))
    for seg_k in range(2):
        xa, ya = left_fold[seg_k]
        xb, yb = left_fold[seg_k + 1]
        # 2F-3F frosted mint-jade glass (Z = 4.35..13.85)
        j_mat = p["glass_jade_lt"] if seg_k == 0 else p["glass_jade"]
        scope.quad((xa, ya, z_1f + 0.12), (xb, yb, z_1f + 0.12), (xb, yb, z_jade_top), (xa, ya, z_jade_top), j_mat)
        # Vertical silver aluminum mullions every ~1.28 m along folded plane
        seg_w = math.hypot(xb - xa, yb - ya)
        n_m = max(4, int(round(seg_w / 1.28)))
        for m_i in range(n_m + 1):
            t = m_i / n_m
            mx = xa + (xb - xa) * t
            my = ya + (yb - ya) * t
            scope.box((mx, my - 0.04, 0.5 * (z_1f + z_top)), (0.065, 0.12, z_top - z_1f), p["mullion_silver"])
        for tz in (8.95, z_jade_top, z_top - 0.08):
            scope.beam((xa, ya - 0.03, tz), (xb, yb - 0.03, tz), 0.10, 0.11, p["podium_alu"])

        # 4F Crown Band (Z = 13.85..18.80): Left facet bright sky-mirror glass; Right facet transparent dark-backed gallery!
        if seg_k == 0:
            scope.quad((xa, ya, z_jade_top), (xb, yb, z_jade_top), (xb, yb, z_top - 0.10), (xa, ya, z_top - 0.10), p["glass_mirror"])
        else:
            # Deep 4F exhibition room behind clear glass (ly in [28.4, 33.8], Z = 13.85..18.7) — visible in WJ_detail_02!
            scope.box((20.0, 31.2, 13.88), (9.0, 5.2, 0.24), p["interior_slab"])
            scope.box((20.0, 31.2, 18.62), (9.0, 5.2, 0.24), p["interior_wall"])
            scope.box((20.0, 33.6, 16.25), (9.0, 0.25, 4.70), p["interior_dark"])
            for col_4f in (17.2, 20.0, 22.8):
                scope.box((col_4f, 30.0, 16.25), (0.42, 0.42, 4.65), p["interior_wall"])
            scope.quad((xa, ya, z_jade_top), (xb, yb, z_jade_top), (xb, yb, z_top - 0.10), (xa, ya, z_top - 0.10), p["glass_clear"])

    # NW side return along NE branch street (lx = 7.80, ly in [28.25, 63.0]): folded frosted jade & sky-reflective glass
    _quad_x(scope, 7.80, 28.25, 63.0, z_1f + 0.12, z_jade_top, p["glass_jade_lt"], face_east=False)
    _quad_x(scope, 7.80, 28.25, 63.0, z_jade_top, z_top - 0.10, p["glass_mirror"], face_east=False)
    for my_nw in [28.25 + 1.45 * k for k in range(25)]:
        if my_nw <= 63.0:
            scope.box((7.76, my_nw, 0.5 * (z_1f + z_top)), (0.10, 0.065, z_top - z_1f), p["mullion_silver"])

    # 3. CENTER INWARD-FOLDED HEXAGONAL/DIAGRID STRUCTURAL-GLASS ATRIUM (lx in [24.6, 39.6], Z = 4.4..18.55)
    # Inward V-fold: (24.6, 28.35) -> (32.1, 30.15) [recessed V-apex!] -> (39.6, 28.30), matching WJ_detail_02!
    atrium_fold = ((24.60, 28.35), (32.10, 30.15), (39.60, 28.30))
    # Deep atrium lobby slabs & dark columns visible inside
    for az_sl in (8.95, 13.85, 18.45):
        scope.box((32.1, 32.8, az_sl), (14.6, 5.2, 0.24), p["interior_slab"])
    scope.box((32.1, 35.2, 11.4), (14.8, 0.30, 14.2), p["interior_dark"])
    # Projecting dark charcoal entrance canopy at Z = 4.65 over entry doors
    scope.box((32.1, 28.15, 4.62), (14.4, 3.20, 0.32), p["mullion_dark"])

    for seg_k in range(2):
        xa, ya = atrium_fold[seg_k]
        xb, yb = atrium_fold[seg_k + 1]
        scope.quad((xa, ya, 4.75), (xb, yb, 4.75), (xb, yb, 18.50), (xa, ya, 18.50), p["glass_atrium"])
        # Elongated 3D silver hexagonal/diamond structural mullion lattice across atrium glass (WJ_detail_02!)
        n_cols = 4
        n_rows = 3
        for r_i in range(n_rows):
            za = 4.75 + (18.50 - 4.75) * r_i / n_rows
            zb = 4.75 + (18.50 - 4.75) * (r_i + 1) / n_rows
            z_mid = 0.5 * (za + zb)
            scope.beam((xa, ya - 0.04, zb), (xb, yb - 0.04, zb), 0.08, 0.08, p["mullion_silver"])
            for c_i in range(n_cols):
                ta = c_i / n_cols
                tb = (c_i + 1) / n_cols
                tm = 0.5 * (ta + tb)
                pa_x, pa_y = xa + (xb - xa) * ta, ya + (yb - ya) * ta - 0.04
                pb_x, pb_y = xa + (xb - xa) * tb, ya + (yb - ya) * tb - 0.04
                pm_x, pm_y = xa + (xb - xa) * tm, ya + (yb - ya) * tm - 0.05
                # Diamond/hexagonal X-ribs
                scope.beam((pa_x, pa_y, z_mid), (pm_x, pm_y, zb), 0.075, 0.08, p["mullion_silver"])
                scope.beam((pm_x, pm_y, zb), (pb_x, pb_y, z_mid), 0.075, 0.08, p["mullion_silver"])
                scope.beam((pa_x, pa_y, z_mid), (pm_x, pm_y, za), 0.075, 0.08, p["mullion_silver"])
                scope.beam((pm_x, pm_y, za), (pb_x, pb_y, z_mid), 0.075, 0.08, p["mullion_silver"])

    # 4. RIGHT MATTE-BLACK LED MEDIA SCREEN & MINT-JADE CROWN WING (lx in [39.6, 55.5], ly = 28.30, Z = 4.25..18.80)
    rx0, rx1 = 39.60, 55.50
    rcx = 0.5 * (rx0 + rx1)
    ry_f = 28.30
    # Silver aluminum outer frame around matte-black recessed LED screen (Z = 4.65..13.85)
    scope.box((rcx, ry_f + 0.16, 0.5 * (z_1f + z_jade_top)), (rx1 - rx0, 0.36, z_jade_top - z_1f), p["podium_alu"])
    scope.box((rcx, ry_f - 0.02, 9.25), (rx1 - rx0 - 1.4, 0.08, 8.20), p["led_black"])
    # Upper 4F frosted mint-jade glass crown band above LED screen (Z = 13.85..18.80, matching WJ_02_facade right!)
    _quad_y(scope, rx0, rx1, ry_f, z_jade_top, z_top - 0.10, p["glass_jade"], face_south=True)
    for mx_r in [rx0 + 1.325 * k for k in range(13)]:
        if mx_r <= rx1 + 0.05:
            scope.box((mx_r, ry_f - 0.04, 0.5 * (z_jade_top + z_top)), (0.065, 0.10, z_top - z_jade_top), p["mullion_silver"])
    # SE return wall of podium (lx = 55.50, ly in [28.30, 63.0])
    _quad_x(scope, rx1, ry_f, 63.0, z_1f + 0.12, z_top - 0.10, p["glass_jade"], face_east=True)
    # Podium roof cap & recessed mechanical screen
    scope.box((31.65, 45.8, z_top - 0.04), (47.8, 35.0, 0.16), p["podium_alu"])


def _build_posco_curved_tower(scope, p, x0, x1, y0, y1, h, seed=0):
    """POSCO Center (浦项中心) curved sky-blue glass tower with chamfered white vent-slot corner bands!"""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w - 0.6, d - 0.6, h), p["interior_wall"])
    scope.box((cx, cy, 0.22), (w + 0.2, d + 0.2, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.22), (w + 0.1, d + 0.1, 0.44), p["posco_silver"])

    # Chamfered/curved bright white-silver corner bands with horizontal dark mechanical vent slots (WJ_02_facade right!)
    ch = 3.2
    corners = (
        ((x0, y0 + ch), (x0 + ch, y0)),
        ((x1 - ch, y0), (x1, y0 + ch)),
        ((x1, y1 - ch), (x1 - ch, y1)),
        ((x0 + ch, y1), (x0, y1 - ch)),
    )
    for (ax, ay), (bx, by) in corners:
        scope.quad((ax, ay, 0.3), (bx, by, 0.3), (bx, by, h), (ax, ay, h), p["posco_silver"])
        mx, my = 0.5 * (ax + bx), 0.5 * (ay + by)
        dx, dy = bx - ax, by - ay
        seg_l = math.hypot(dx, dy)
        nx, ny = dy / seg_l, -dx / seg_l  # outward normal
        yaw = math.atan2(dy, dx)
        for z_slot in [3.2 + 2.65 * k for k in range(int((h - 4.0) // 2.65))]:
            scope.box((mx + 0.04 * nx, my + 0.04 * ny, z_slot), (seg_l * 0.66, 0.08, 0.58), p["posco_vent"], local_yaw=yaw)

    # Sky-blue curtain-wall glass faces between chamfered white corners
    fl_h = 3.65
    n_fl = int((h - 0.8) // fl_h)
    for fl in range(n_fl):
        zf0 = 0.50 + fl * fl_h
        zf1 = min(h - 0.2, zf0 + fl_h - 0.18)
        gmat = p["posco_glass"][(fl + rng.randrange(2)) % 4]
        _quad_y(scope, x0 + ch, x1 - ch, y0, zf0, zf1, gmat, face_south=True)
        _quad_y(scope, x0 + ch, x1 - ch, y1, zf0, zf1, gmat, face_south=False)
        _quad_x(scope, x0, y0 + ch, y1 - ch, zf0, zf1, gmat, face_east=False)
        _quad_x(scope, x1, y0 + ch, y1 - ch, zf0, zf1, gmat, face_east=True)
        scope.box((cx, cy, zf1 + 0.09), (w - 0.2, d - 0.2, 0.16), p["mullion_silver"])

    for mx in [x0 + ch + 1.8 * k for k in range(int((w - 2 * ch) // 1.8) + 1)]:
        scope.box((mx, y0 - 0.03, 0.5 * h), (0.07, 0.08, h), p["mullion_silver"])
    for my in [y0 + ch + 1.8 * k for k in range(int((d - 2 * ch) // 1.8) + 1)]:
        scope.box((x0 - 0.03, my, 0.5 * h), (0.08, 0.07, h), p["mullion_silver"])


def _build_vertical_fin_elliptical_tower(scope, p, cx, cy, rx, ry, yaw_deg, h, fin_mat, glass_list, n_seg=36):
    """Curved elliptical vertical-ribbed skyscraper (Poly International left & mid-left slender tower!)."""
    c_y, s_y = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    pts = []
    for k in range(n_seg):
        th = 2.0 * math.pi * k / n_seg
        u, v = rx * math.cos(th), ry * math.sin(th)
        pts.append((cx + c_y * u - s_y * v, cy + s_y * u + c_y * v))

    # Smooth curved glass skin + vertical exterior aluminum fins every vertex
    verts = [(x, y, 0.3) for x, y in pts] + [(x, y, h) for x, y in pts]
    faces = [(k, (k + 1) % n_seg, n_seg + (k + 1) % n_seg, n_seg + k) for k in range(n_seg)]
    mats = [glass_list[k % len(glass_list)] for k in range(n_seg)]
    scope.mesh(verts, faces, mats, smooth=True)
    scope.poly3d([(x, y, h) for x, y in pts], p["roof_dark"])

    for k in range(n_seg):
        px, py = pts[k]
        nx, ny = px - cx, py - cy
        nl = max(1e-4, math.hypot(nx, ny))
        nx, ny = nx / nl, ny / nl
        scope.box((px + 0.12 * nx, py + 0.12 * ny, 0.5 * h), (0.14, 0.24, h), fin_mat, local_yaw=math.atan2(ny, nx))


def _build_wangjing_skyscraper_canyon(root, p):
    """Flanking Poly, POSCO & Hongtai East St canyon towers strictly within [-38, +228] x [-22, +205]."""
    scope = root

    # 1. Left Across NE Cross-Street Branch (lx in [-37.0, -20.0]): Giant Curved Vertical-Fin Poly Skyscraper!
    # Footprint strictly >= -37.2 (> -38.0 safe bound!) and <= -20.0 (clear of lx=-18.5 branch street!)
    _build_vertical_fin_elliptical_tower(
        scope, p, cx=-28.6, cy=58.0, rx=8.2, ry=24.0, yaw_deg=6.0, h=91.0, fin_mat=p["poly_fin"], glass_list=p["posco_glass"], n_seg=40
    )

    # 2. Mid-Left Slender Vertical-Ribbed Tower + Companion Block (x_pixel ~ 0.18..0.30 in WJ_02_facade!)
    _build_vertical_fin_elliptical_tower(
        scope, p, cx=11.5, cy=124.0, rx=5.8, ry=13.5, yaw_deg=4.0, h=66.5, fin_mat=p["rib_bronze"], glass_list=p["dark_glass"], n_seg=32
    )
    _build_vertical_fin_elliptical_tower(
        scope, p, cx=9.8, cy=158.0, rx=5.2, ry=11.0, yaw_deg=0.0, h=48.0, fin_mat=p["rib_bronze"], glass_list=p["dark_glass"], n_seg=28
    )

    # 3. Mid-Gap Slender Curved Ribbed Tower peeking visibly between Greenland Diagrid & POSCO Tower 1!
    _build_vertical_fin_elliptical_tower(
        scope, p, cx=44.5, cy=122.0, rx=6.2, ry=10.2, yaw_deg=-12.0, h=52.0, fin_mat=p["poly_fin"], glass_list=p["dark_glass"], n_seg=28
    )

    # 4. Right Side: POSCO Center Twin Curved Sky-Blue Glass Towers with Horizontal Vent-Slot Corner Bands!
    # POSCO Tower 1 (center-right behind podium, lx in [56.0, 80.0], ly in [68.0, 96.0], Z = 0..63.5 m)
    _build_posco_curved_tower(scope, p, 56.0, 80.0, 68.0, 96.0, 63.5, seed=801)
    # POSCO Tower 2 (right of podium, lx in [76.0, 102.0], ly in [35.0, 63.0], Z = 0..57.5 m)
    _build_posco_curved_tower(scope, p, 76.0, 102.0, 35.0, 63.0, 57.5, seed=802)

    # 5. SE Hongtai East St Canyon (WJ_02_axis vista for Offset & SE horizon closure, lx in [108.0, 224.5])
    # Outward-leaning horizontal-louvered glass commercial pavilion (lx in [108.0, 144.0], ly in [24.0, 44.0], Z=0..16.8 m)
    scope.box((126.0, 34.0, 8.40), (36.0, 20.0, 16.80), p["interior_dark"])
    _quad_y(scope, 108.0, 144.0, 23.85, 0.4, 16.7, p["glass_atrium"], face_south=True)
    _quad_x(scope, 107.85, 24.0, 44.0, 0.4, 16.7, p["glass_atrium"], face_east=False)
    for lz in [1.2 + 0.85 * k for k in range(19)]:
        scope.box((126.0, 23.75, lz), (36.2, 0.22, 0.14), p["mullion_silver"])
        scope.box((107.75, 34.0, lz), (0.22, 20.2, 0.14), p["mullion_silver"])

    # Modern Grey-and-White Vertical-Striped High-Rise Residential Towers (center of WJ_02_axis, lx in [154, 216])
    for idx, (ax0, ax1, ay0, ay1, ah) in enumerate((
        (154.0, 182.0, 24.0, 52.0, 49.0),
        (188.0, 216.0, 22.0, 50.0, 46.0),
        (160.0, 194.0, 58.0, 88.0, 44.0),
    )):
        acx, acy = 0.5 * (ax0 + ax1), 0.5 * (ay0 + ay1)
        scope.box((acx, acy, 0.5 * ah), (ax1 - ax0, ay1 - ay0, ah), p["apt_stripe_g"])
        scope.box((acx, acy, ah + 0.3), (ax1 - ax0 + 0.4, ay1 - ay0 + 0.4, 0.6), p["apt_stripe_w"])
        for sx_p in [ax0 + 3.5 * k for k in range(int((ax1 - ax0) // 3.5) + 1)]:
            scope.box((sx_p, ay0 - 0.12, 0.5 * ah), (0.95, 0.24, ah), p["apt_stripe_w"])
        for sy_p in [ay0 + 3.5 * k for k in range(int((ay1 - ay0) // 3.5) + 1)]:
            scope.box((ax0 - 0.12, sy_p, 0.5 * ah), (0.24, 0.95, ah), p["apt_stripe_w"])

    # SW Side of Hongtai East St (ly in [-20.6, -14.8], strictly >= -21.0 > -22.0 safe bound!): dark-brown towers
    for bx0, bx1, bh in ((46.0, 88.0, 46.0), (98.0, 142.0, 42.0), (152.0, 198.0, 38.0)):
        scope.box((0.5 * (bx0 + bx1), -17.7, 0.5 * bh), (bx1 - bx0, 5.8, bh), p["apt_brown"])
        scope.box((0.5 * (bx0 + bx1), -17.7, bh + 0.2), (bx1 - bx0 + 0.2, 6.0, 0.4), p["apt_stripe_w"])

    # Road-end horizon seals & articulated fenestrated NE branch-street blocks (WJ_02_facade bottom-left!)
    scope.box((223.8, 8.0, 4.2), (2.4, 54.0, 8.4), p["apt_stripe_g"])
    # Low Z=0..3.4m cross-street horizon/hedgerow seal across the NE branch road (lx in [-22, +8], ly=200.2)
    # Seals 100% of ground horizon while opening sky down the branch street axis!
    scope.box((-7.0, 200.2, 1.70), (30.0, 2.6, 3.40), p["apt_stripe_g"])
    scope.box((-7.0, 200.2, 3.48), (30.4, 2.9, 0.18), p["apt_stripe_w"])

    # Articulated fenestrated mid/high-rise residential blocks flanking far NE branch street (lx in [-37.0, -20.0])
    ne_branch_blocks = (
        (-37.0, -20.4, 156.0, 178.0, 23.5, "apt_stripe_w", "mullion_silver"),
        (-36.8, -20.2, 181.5, 201.2, 28.2, "apt_brown", "apt_stripe_w"),
        (6.8, 23.5, 184.0, 201.2, 22.0, "apt_stripe_g", "apt_stripe_w"),
    )
    for bx0, bx1, by0, by1, bh, bwk, btk in ne_branch_blocks:
        bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
        bw, bd = bx1 - bx0, by1 - by0
        scope.box((bcx, bcy, 0.5 * bh), (bw, bd, bh), p[bwk])
        scope.box((bcx, bcy, bh + 0.20), (bw + 0.28, bd + 0.28, 0.40), p[btk])
        scope.box((bcx, bcy, bh + 0.95), (bw * 0.52, bd * 0.48, 1.15), p[bwk])
        fl_p = 2.85
        n_f = int((bh - 1.0) // fl_p)
        for fl in range(n_f):
            zf0 = 0.95 + fl * fl_p
            scope.box((bcx, bcy, zf0 - 0.10), (bw + 0.12, bd + 0.12, 0.14), p[btk])
            for kw in range(3):
                wx_p = bx0 + (kw + 0.5) * (bw / 3.0)
                _quad_y(scope, wx_p - 1.6, wx_p + 1.6, by0 - 0.06, zf0 + 0.08, zf0 + 1.78, p["dark_glass"][(fl + kw) % 4], face_south=True)
            face_e = bcx < 0.0
            fx_p = bx1 + 0.06 if face_e else bx0 - 0.06
            for ky in range(4):
                wy_p = by0 + (ky + 0.5) * (bd / 4.0)
                _quad_x(scope, fx_p, wy_p - 1.5, wy_p + 1.5, zf0 + 0.08, zf0 + 1.78, p["dark_glass"][(fl + ky) % 4], face_east=face_e)

    # NW rear street closure behind cameras (lx in [-36.5, -24.0], ly in [-20.5, +10.0])
    scope.box((-30.5, -5.0, 9.0), (11.5, 30.0, 18.0), p["apt_stripe_g"])


def build_landmark(ir, root):
    """Build all C07 wj-greenland Wangjing Greenland Center diagrid tower, folded podium & CBD canyon."""
    p = _palette(ir)
    _build_greenland_diagrid_tower(root, p)
    _build_folded_glass_podium(root, p)
    _build_wangjing_skyscraper_canyon(root, p)
