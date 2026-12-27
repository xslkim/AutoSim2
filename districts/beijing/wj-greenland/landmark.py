"""Wangjing Greenland Center (望京绿地中心) — SOM Crystalline Diagrid Skyscraper, Folded Podium & Alibaba Center.

Authored in the rotated local metric frame:
  origin = (2051.3, 9715.3, 0.0), rotation_deg = -43.09
  +X = SE (133.09 deg) down Hongtai East St (`Ref_WJ_02_axis`),
  +Y = NE (43.09 deg) toward Wangjing Greenland Center folded podium & diagrid skyscraper.

Key multi-view calibrated relationships:
  1. Multi-station Podium-to-Tower Occlusion (`C07-F` SE -> `Main`/`WJ_02_facade` -> `C07-R` & `C07-D` NW):
     - From SE (`C07-F`), the 4-story folded glass commercial podium (`Z = 0.15..17.50 m`, front `ly ~ 34.2..34.7 m`)
       completely occludes the lower base of the 181.5 m crystalline white diagrid skyscraper (`(34.6, 110.0)`).
     - In `Ref_WJ_02_facade`, the slender 38-tier diagrid skyscraper crown reaches ~6.8% from the top of frame
       with authentic shaft exposure above and left of the podium roof (separating 16:9 `Main`/`Offset` top-frame
       cropping from physical podium occlusion).
     - Moving NW (`C07-R` & `C07-D`), parallax shifts the diagrid tower leftward past the podium's NW
       parapet corner, revealing the lower white 3D diagrid landing trunk down to its 1F glass lobby!
  2. Folded Glass Commercial Podium Construction (`C07-D` & `WJ_detail_02`):
     - NW corner dark-charcoal horizontal louver face (`深灰百叶面`) under 4F mint-jade glass & stepped terrace;
     - SW convex folded wing with dark/silver exposed vertical mullions (`外凸竖框`) & two-tier frosted
       mint-jade glazing + 4F clear dark-backed exhibition gallery;
     - Center inward-folded triangular/hexagonal diagrid structural-glass entrance atrium (`内凹三角折面玻璃中庭`)
       above a cantilevered 1F marquee canopy & recessed lobby/retail arcade with 6 `storefront.display` bays;
     - Right recessed matte-black LED media screen under a mint-jade 4F crown.
  3. Neighboring Skyscraper Hierarchy:
     - West across the NE branch street: rectangular chamfered vertical-mullion glass skyscraper
       Alibaba Center (`西侧阿里中心竖框玻璃塔楼`, `C07-F` left!) with cantilevered lobby canopy & sign wall;
     - East/NE: POSCO Center (`浦项中心`) twin curved sky-blue glass towers with chamfered white vent-slot corners,
       warm-bronze curved mid-gap high-rise (`C07-D`), SE horizontal-louvered pavilion & striped towers (`WJ_02_axis`).
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.storefront import display as storefront_display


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
        "diagrid_alu": make("diagrid_alu", "#eaf0f5", "paint", rough=0.24, metal=0.22),
        "crown_white": make("crown_white", "#eef2f6", "paint", rough=0.26, metal=0.16),
        "mullion_silver": make("mullion_silver", "#c5cdd4", "metal", rough=0.32, metal=0.62),
        "mullion_dark": make("mullion_dark", "#222830", "metal", rough=0.40, metal=0.52),
        "louver_charcoal": make("louver_charcoal", "#2d3238", "metal", rough=0.46, metal=0.42),
        "sign_gold": make("sign_gold", "#c7ab78", "metal", rough=0.36, metal=0.45),
        "ali_orange": make("ali_orange", "#d94f28", "paint", rough=0.34, metal=0.08, emit=0.15),
        "rust_stone": make("rust_stone", "#6e4736", rough=0.74),
        # Folded commercial podium: frosted mint-jade glass, clear gallery glass, LED screen
        "glass_jade": make("glass_jade", "#87a99e", "facade_glass", rough=0.16, metal=0.36),
        "glass_jade_lt": make("glass_jade_lt", "#99bab0", "facade_glass", rough=0.14, metal=0.38),
        "glass_clear": make("glass_clear", "#7e9ba9", "glass", rough=0.08, metal=0.06),
        "glass_atrium": make("glass_atrium", "#4c687d", "glass", rough=0.07, metal=0.10),
        "glass_mirror": make("glass_mirror", "#b5cad9", "facade_glass", rough=0.07, metal=0.52),
        "led_black": make("led_black", "#17191d", "plain", rough=0.52, metal=0.05),
        "podium_alu": make("podium_alu", "#cfd5db", "metal", rough=0.30, metal=0.54),
        # Interior backing rooms, shelves & slabs (strictly zero coplanar opaque walls!)
        "interior_dark": make("interior_dark", "#151920", rough=0.84),
        "interior_wall": make("interior_wall", "#2e333b", rough=0.78),
        "interior_slab": make("interior_slab", "#494e54", rough=0.70),
        "interior_glow": make("interior_glow", "#ebd9bd", rough=0.40, emit=0.50),
        "shelf_wood": make("shelf_wood", "#bfa487", rough=0.62),
        "merch_teal": make("merch_teal", "#2b737c", "paint", rough=0.42),
        "merch_amber": make("merch_amber", "#cf8335", "paint", rough=0.42),
        # Flanking Wangjing skyscrapers (Alibaba vertical-mullion tower, POSCO twin blue towers, SE canyon)
        "ali_mullion": make("ali_mullion", "#d6dde4", "metal", rough=0.28, metal=0.64),
        "rib_bronze": make("rib_bronze", "#a68e78", "metal", rough=0.34, metal=0.52),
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
        for i, col in enumerate(("#8fb4d0", "#a8c7df", "#769dba", "#c0d8ea"))
    ]
    p["posco_glass"] = [
        make(f"pglass_{i}", col, "facade_glass", rough=0.09 + 0.012 * i, metal=0.46)
        for i, col in enumerate(("#6e96b3", "#82a9c4", "#587f9c", "#95b9d1"))
    ]
    p["ali_glass"] = [
        make(f"aliglass_{i}", col, "facade_glass", rough=0.09 + 0.014 * i, metal=0.48)
        for i, col in enumerate(("#5c829e", "#6d95b2", "#4c708b", "#7fa6c2"))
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
    """Wangjing Greenland Center Crystalline Diagrid Skyscraper at (34.6, 110.0), Z = 0.15..181.5 m.

    Calibrated to `WJ_02_facade`, `WJ_detail_02`, `C07-F`, `C07-R`, `C07-D`, and GIS tower/podium setback:
      - In `Ref_WJ_02_facade`, the slender tapered diagrid crown peaks at ~6.8% from the top edge (`X = 41.1%..49.5%`),
        with crisp exposed 3D diagrid shaft above and left of the 4-story folded podium (`Z = 17.50 m`).
      - Separates 16:9 `Main`/`Offset` camera-frame top cropping from physical podium occlusion.
      - Lower 3D white diagrid exoskeleton extends down to the 1F glazed tower lobby (`Z = 0.15..4.15 m`)
        so `C07-R`/`C07-D` (NW) expose the lower diagrid landing trunk while `C07-F` (SE) occludes the base behind the podium!
    """
    scope = root
    cx, cy = 34.6, 110.0
    z_base = 4.15
    z_diag_top = 173.2
    z_crown_top = 181.5
    n_tiers = 38  # 38 crisp SOM diamond diagrid tiers (~4.45 m per module)
    n_bays = 9    # 9 diamond modules across each face
    hw_base = 14.6
    hw_top = 10.7

    def hw_at(z_val):
        s = max(0.0, min(1.0, (z_val - z_base) / (z_diag_top - z_base)))
        return hw_base + (hw_top - hw_base) * s

    dh = (z_diag_top - z_base) / n_tiers

    # 1F Tower Base Lobby (Z = 0.15..4.15 m, visible when looking from NW in `C07-R`!)
    scope.box((cx, cy, 0.22), (2.0 * hw_base + 0.4, 2.0 * hw_base + 0.4, 0.24), p["plinth"])
    scope.box((cx, cy, 0.5 * z_diag_top), (2.0 * hw_top - 1.8, 2.0 * hw_top - 1.8, z_diag_top - 0.2), p["interior_wall"])
    _quad_x(scope, cx - hw_base + 0.45, cy - hw_base + 0.6, cy + hw_base - 0.6, 0.25, z_base, p["glass_clear"], face_east=False)
    _quad_y(scope, cx - hw_base + 0.6, cx + hw_base - 0.6, cy - hw_base + 0.45, 0.25, z_base, p["glass_clear"], face_south=True)
    # Ground-level V-brace diagrid transfer struts framing the tower base (`塔身下部斜网格落地段` in `C07-R`!)
    for k_v in range(n_bays):
        fa = -1.0 + 2.0 * k_v / n_bays
        fb = -1.0 + 2.0 * (k_v + 1) / n_bays
        fm = 0.5 * (fa + fb)
        y_a, y_b, y_m = cy + fa * hw_base, cy + fb * hw_base, cy + fm * hw_base
        x_w = cx - hw_base
        scope.beam((x_w, y_m, 0.20), (x_w, y_a, z_base), 0.22, 0.24, p["diagrid_alu"])
        scope.beam((x_w, y_m, 0.20), (x_w, y_b, z_base), 0.22, 0.24, p["diagrid_alu"])

    for fl in range(0, n_tiers + 1, 2):
        zf = z_base + fl * dh
        hw_f = hw_at(zf) - 0.58
        scope.box((cx, cy, zf), (2.0 * hw_f, 2.0 * hw_f, 0.22), p["interior_slab"])

    faces_def = (
        ((1.0, 0.0), (0.0, -1.0)),
        ((0.0, 1.0), (1.0, 0.0)),
        ((-1.0, 0.0), (0.0, 1.0)),
        ((0.0, -1.0), (-1.0, 0.0)),
    )
    fold_out = 0.36  # 3D crystalline pyramidal/trapezoidal outward facet projection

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
                    scope.beam(p00, pm, 0.14, 0.15, p["diagrid_alu"])
                    scope.beam(pm, p11, 0.14, 0.15, p["diagrid_alu"])
                    scope.beam(p10, pm, 0.14, 0.15, p["diagrid_alu"])
                    scope.beam(pm, p01, 0.14, 0.15, p["diagrid_alu"])
            c_l = (cx + hw1 * nx - hw1 * ux, cy + hw1 * ny - hw1 * uy, z1)
            c_r = (cx + hw1 * nx + hw1 * ux, cy + hw1 * ny + hw1 * uy, z1)
            scope.beam(c_l, c_r, 0.09, 0.10, p["diagrid_alu"])

        e_bot = (cx + hw_base * nx - hw_base * ux, cy + hw_base * ny - hw_base * uy, 0.15)
        e_top = (cx + hw_top * nx - hw_top * ux, cy + hw_top * ny - hw_top * uy, z_crown_top)
        scope.beam(e_bot, e_top, 0.28, 0.28, p["diagrid_alu"])

    # Chamfered White Aluminum Crown Band (Z = 173.2..181.5 m) + non-mirrored '绿地中心' crest
    hw_c = hw_top - 0.15
    z_cmid = 0.5 * (z_diag_top + z_crown_top)
    ch_h = z_crown_top - z_diag_top
    scope.box((cx, cy, z_cmid), (2.0 * hw_c, 2.0 * hw_c, ch_h), p["crown_white"])
    for cz_r in (z_diag_top + 0.18, z_cmid, z_crown_top - 0.18):
        scope.box((cx, cy, cz_r), (2.0 * hw_top + 0.18, 2.0 * hw_top + 0.18, 0.28), p["diagrid_alu"])
    for k_c in range(10):
        u_off = -hw_top + (2.0 * hw_top) * k_c / 9.0
        scope.box((cx + u_off, cy - hw_top, z_cmid), (0.16, 0.22, ch_h), p["diagrid_alu"])
        scope.box((cx - hw_top, cy + u_off, z_cmid), (0.22, 0.16, ch_h), p["diagrid_alu"])
    scope.text_3d(
        "绿地中心",
        (cx, cy - hw_top - 0.10, z_cmid),
        2.10,
        p["sign_gold"],
        local_yaw=0.0,
        max_width=14.0,
        bold=True,
        depth=0.12,
    )


def _build_folded_glass_podium(root, p):
    """4-Story Folded/Faceted Glass Commercial Podium (`C07-D`, `C07-R`, `C07-F`, `WJ_02_facade`, `WJ_detail_02`)."""
    scope = root
    dx = 2.10
    dy = 6.40
    y_rear = 68.00
    z_1f = 4.15
    z_jade_top = 13.05
    z_top = 17.50

    # 1. Ground-Floor Recessed Arcade, 6 `storefront.display` Bays & Upper Backing Core
    scope.box((31.9 + dx, 51.1, 0.14), (47.8, 34.4, 0.28), p["plinth"])
    # Upper floors (Z = 4.20..17.32) full interior backing core
    scope.box((32.0 + dx, 51.6, 0.5 * (z_1f + z_top)), (45.2, 31.8, z_top - z_1f - 0.35), p["interior_dark"])
    # 1F (Z = 0.15..4.15) deeply recessed solid interior core (>= 3.4 m behind 1F glass & storefront displays!)
    scope.box((35.6, 53.0, 2.15), (42.4, 28.0, 3.95), p["interior_dark"])
    scope.box((31.9 + dx, 51.0, z_1f - 0.07), (47.2, 33.4, 0.14), p["interior_slab"])

    # 1F clear retail glass & silver pilasters along SW (ly = 35.25) & NW branch street (lx = 10.65)
    _quad_y(scope, 8.60 + dx, 55.0 + dx, 28.85 + dy, 0.20, z_1f - 0.12, p["glass_clear"], face_south=True)
    _quad_x(scope, 8.55 + dx, 28.85 + dy, y_rear - 0.50, 0.20, z_1f - 0.12, p["glass_clear"], face_east=False)
    scope.box((31.8 + dx, 28.45 + dy, z_1f), (47.6, 1.15, 0.34), p["podium_alu"])
    scope.box((8.35 + dx, 51.1, z_1f), (1.05, 34.2, 0.34), p["podium_alu"])

    # SW arcade columns spaced so storefront bays at bx = (15.5, 22.7, 48.6) have zero ray occlusion!
    for px_col in (9.0, 17.0, 24.4, 39.8, 43.0, 50.2, 55.0):
        scope.box((px_col + dx, 28.35 + dy, 2.10), (0.40, 0.56, 3.95), p["podium_alu"])
    # NW branch-street arcade columns spaced around storefront bays at by = (41.2, 51.2, 61.2)
    for py_col in (29.5, 39.8, 49.8, 59.8):
        scope.box((8.25 + dx, py_col + dy, 2.10), (0.56, 0.40, 3.95), p["podium_alu"])

    # 3 SW-facing `beijing_assets.storefront.display` bays (`delta_yaw = 0.0` -> local +Y points +Y into podium!)
    for idx_sw, bx_s in enumerate((13.4, 20.6, 46.5)):
        storefront_display(
            scope.child((bx_s + dx, 29.18 + dy, 0.20), 0.0),
            4.6,
            idx_sw + 1,
            p["mullion_dark"],
            p["interior_glow"],
            p["shelf_wood"],
            (p["merch_teal"], p["merch_amber"], p["crown_white"]),
            clear_depth=1.85,
        )
    # 3 NW branch-street `storefront.display` bays (`delta_yaw = -pi/2` -> local +Y points +X into podium!)
    for idx_nw, by_s in enumerate((34.8, 44.8, 54.8)):
        storefront_display(
            scope.child((8.88 + dx, by_s + dy, 0.20), -math.pi * 0.5),
            4.8,
            idx_nw + 10,
            p["mullion_dark"],
            p["interior_glow"],
            p["shelf_wood"],
            (p["merch_amber"], p["crown_white"], p["merch_teal"]),
            clear_depth=1.85,
        )

    # 2. LEFT CONVEX FOLDED FROSTED-JADE & 4F CLEAR-DARK GALLERY WING (`C07-D` & `WJ_detail_02`)
    # Outer convex fold at (17.50, 34.20): (10.10, 34.65) -> (17.50, 34.20) -> (26.70, 34.75)
    left_fold = ((8.00 + dx, 28.25 + dy), (15.40 + dx, 27.80 + dy), (24.60 + dx, 28.35 + dy))
    for seg_k in range(2):
        xa, ya = left_fold[seg_k]
        xb, yb = left_fold[seg_k + 1]
        j_mat = p["glass_jade_lt"] if seg_k == 0 else p["glass_jade"]
        scope.quad((xa, ya, z_1f + 0.12), (xb, yb, z_1f + 0.12), (xb, yb, z_jade_top), (xa, ya, z_jade_top), j_mat)

        # Prominent dark-charcoal exposed vertical metal mullions (`外凸转角竖向深色金属明框`, `C07-D`!)
        seg_w = math.hypot(xb - xa, yb - ya)
        n_m = max(5, int(round(seg_w / 1.24)))
        for m_i in range(n_m + 1):
            t = m_i / n_m
            mx = xa + (xb - xa) * t
            my = ya + (yb - ya) * t
            is_edge = m_i in (0, n_m)
            scope.box(
                (mx, my - 0.05, 0.5 * (z_1f + z_top)),
                (0.11 if is_edge else 0.075, 0.16, z_top - z_1f),
                p["podium_alu" if is_edge else "mullion_dark"],
            )
        for tz in (8.60, z_jade_top, z_top - 0.08):
            scope.beam((xa, ya - 0.04, tz), (xb, yb - 0.04, tz), 0.11, 0.12, p["podium_alu"])

        # 4F Upper Band (Z = 13.05..17.40): Left facet sky-reflective glass; Right facet clear dark-backed gallery (`C07-D`!)
        if seg_k == 0:
            scope.quad((xa, ya, z_jade_top), (xb, yb, z_jade_top), (xb, yb, z_top - 0.10), (xa, ya, z_top - 0.10), p["glass_mirror"])
        else:
            scope.box((20.0 + dx, 31.3 + dy, z_jade_top + 0.03), (9.0, 5.2, 0.22), p["interior_slab"])
            scope.box((20.0 + dx, 31.3 + dy, z_top - 0.20), (9.0, 5.2, 0.22), p["interior_wall"])
            scope.box((20.0 + dx, 33.7 + dy, 0.5 * (z_jade_top + z_top)), (9.0, 0.25, z_top - z_jade_top - 0.15), p["interior_dark"])
            for col_4f in (17.2 + dx, 20.0 + dx, 22.8 + dx):
                scope.box((col_4f, 30.1 + dy, 0.5 * (z_jade_top + z_top)), (0.44, 0.44, z_top - z_jade_top - 0.20), p["interior_wall"])
            scope.quad((xa, ya, z_jade_top), (xb, yb, z_jade_top), (xb, yb, z_top - 0.10), (xa, ya, z_top - 0.10), p["glass_clear"])

    # 3. NW BRANCH-STREET RETURN FACE (`C07-D` & `C07-R` left side of podium!):
    #    - Front bay (ly in [34.65, 46.5]): 2F-3F DARK CHARCOAL HORIZONTAL LOUVER WALL (`深灰百叶面`!) + 4F mint-jade vertical-mullion glass!
    #    - Mid bay (ly in [46.5, 59.0]): 2F-3F mint-jade glass + 4F recessed clerestory terrace (`C07-D` upper-left)!
    #    - Rear bay (ly in [59.0, 68.0]): silver-grey metal flank wall meeting tower court.
    y_l0, y_l1, y_l2 = 28.25 + dy, 46.50, 59.00
    scope.box((8.04 + dx, 0.5 * (y_l0 + y_l1), 0.5 * (z_1f + z_jade_top)), (0.12, y_l1 - y_l0, z_jade_top - z_1f), p["interior_dark"])
    for zl_blade in [z_1f + 0.28 + 0.35 * k for k in range(int((z_jade_top - z_1f - 0.35) / 0.35))]:
        scope.beam((7.95 + dx, y_l0 + 0.05, zl_blade), (7.95 + dx, y_l1 - 0.05, zl_blade), 0.12, 0.10, p["louver_charcoal"])
    _quad_x(scope, 8.00 + dx, y_l0, y_l1, z_jade_top, z_top - 0.10, p["glass_jade_lt"], face_east=False)
    for my_l in [y_l0 + (y_l1 - y_l0) * k / 9.0 for k in range(10)]:
        scope.box((7.95 + dx, my_l, 0.5 * (z_jade_top + z_top)), (0.12, 0.075, z_top - z_jade_top), p["mullion_dark"])

    # Mid bay with 4F open terrace setback (`C07-D` upper-left!)
    _quad_x(scope, 8.05 + dx, y_l1, y_l2, z_1f + 0.12, z_jade_top, p["glass_jade"], face_east=False)
    for my_m in [y_l1 + (y_l2 - y_l1) * k / 9.0 for k in range(10)]:
        scope.box((8.00 + dx, my_m, 0.5 * (z_1f + z_jade_top)), (0.12, 0.07, z_jade_top - z_1f), p["mullion_dark"])
    _quad_x(scope, 8.05 + dx, y_l1, y_l2, z_jade_top, z_jade_top + 1.10, p["glass_clear"], face_east=False)
    _quad_x(scope, 9.85 + dx, y_l1 + 0.20, y_l2 - 0.20, z_jade_top, z_top - 0.35, p["glass_clear"], face_east=False)
    scope.box((8.95 + dx, 0.5 * (y_l1 + y_l2), z_top - 0.22), (2.10, y_l2 - y_l1 + 0.2, 0.36), p["louver_charcoal"])
    # Rear silver-grey metal flank (ly in [59.00, 68.00])
    scope.box((8.10 + dx, 0.5 * (y_l2 + y_rear), 0.5 * (z_1f + z_top)), (0.24, y_rear - y_l2, z_top - z_1f), p["podium_alu"])

    # 4. CENTER INWARD-FOLDED TRIANGULAR / HEXAGONAL DIAGRID GLASS ENTRANCE ATRIUM (`内凹三角折面玻璃中庭`)
    atrium_fold = ((24.60 + dx, 28.35 + dy), (32.60 + dx, 30.85 + dy), (40.20 + dx, 28.30 + dy))
    z_atrium_top = z_top - 0.25
    for az_sl in (8.60, z_jade_top, z_atrium_top - 0.05):
        scope.box((32.4 + dx, 33.4 + dy, az_sl), (15.0, 5.2, 0.24), p["interior_slab"])
    scope.box((32.4 + dx, 35.8 + dy, 0.5 * (z_1f + z_atrium_top)), (15.2, 0.30, z_atrium_top - z_1f + 0.4), p["interior_dark"])
    # Bold cantilevered 1F office/mall entrance marquee canopy & recessed double-height lobby doors (`门厅退进空间`!)
    scope.box((32.4 + dx, 27.55 + dy, 4.55), (15.2, 4.10, 0.36), p["louver_charcoal"])
    scope.box((32.4 + dx, 25.48 + dy, 4.55), (15.3, 0.14, 0.40), p["podium_alu"])
    for cx_ent in (27.2 + dx, 32.4 + dx, 37.6 + dx):
        scope.cylinder((cx_ent, 29.8 + dy, 0.15), (cx_ent, 29.8 + dy, z_atrium_top - 0.15), 0.30, p["interior_wall"], segments=12)

    for seg_k in range(2):
        xa, ya = atrium_fold[seg_k]
        xb, yb = atrium_fold[seg_k + 1]
        scope.quad((xa, ya, 4.72), (xb, yb, 4.72), (xb, yb, z_atrium_top), (xa, ya, z_atrium_top), p["glass_atrium"])
        n_cols = 4
        n_rows = 3
        for r_i in range(n_rows):
            za = 4.72 + (z_atrium_top - 4.72) * r_i / n_rows
            zb = 4.72 + (z_atrium_top - 4.72) * (r_i + 1) / n_rows
            z_mid = 0.5 * (za + zb)
            scope.beam((xa, ya - 0.04, zb), (xb, yb - 0.04, zb), 0.085, 0.085, p["mullion_silver"])
            for c_i in range(n_cols):
                ta, tb = c_i / n_cols, (c_i + 1) / n_cols
                tm = 0.5 * (ta + tb)
                pa_x, pa_y = xa + (xb - xa) * ta, ya + (yb - ya) * ta - 0.04
                pb_x, pb_y = xa + (xb - xa) * tb, ya + (yb - ya) * tb - 0.04
                pm_x, pm_y = xa + (xb - xa) * tm, ya + (yb - ya) * tm - 0.05
                # Triangulated vertical + diagonal structural glass ribs (`C07-D`!)
                scope.beam((pa_x, pa_y, za), (pa_x, pa_y, zb), 0.06, 0.07, p["mullion_silver"])
                scope.beam((pa_x, pa_y, z_mid), (pm_x, pm_y, zb), 0.08, 0.085, p["mullion_silver"])
                scope.beam((pm_x, pm_y, zb), (pb_x, pb_y, z_mid), 0.08, 0.085, p["mullion_silver"])
                scope.beam((pa_x, pa_y, z_mid), (pm_x, pm_y, za), 0.08, 0.085, p["mullion_silver"])
                scope.beam((pm_x, pm_y, za), (pb_x, pb_y, z_mid), 0.08, 0.085, p["mullion_silver"])

    # 5. RIGHT MATTE-BLACK LED MEDIA SCREEN & MINT-JADE CROWN WING (lx in [42.3, 57.9], ly = 34.70)
    rx0, rx1 = 40.20 + dx, 55.80 + dx
    rcx = 0.5 * (rx0 + rx1)
    ry_f = 28.30 + dy
    scope.box((rcx, ry_f + 0.16, 0.5 * (z_1f + z_jade_top)), (rx1 - rx0, 0.36, z_jade_top - z_1f), p["podium_alu"])
    scope.box((rcx, ry_f - 0.03, 0.5 * (z_1f + z_jade_top) + 0.15), (rx1 - rx0 - 1.3, 0.08, z_jade_top - z_1f - 1.15), p["led_black"])
    _quad_y(scope, rx0, rx1, ry_f, z_jade_top, z_top - 0.10, p["glass_jade"], face_south=True)
    for mx_r in [rx0 + 1.30 * k for k in range(13)]:
        if mx_r <= rx1 + 0.05:
            scope.box((mx_r, ry_f - 0.04, 0.5 * (z_jade_top + z_top)), (0.075, 0.12, z_top - z_jade_top), p["mullion_dark"])
    _quad_x(scope, rx1, ry_f, y_rear, z_1f + 0.12, z_top - 0.10, p["glass_jade"], face_east=True)

    # Podium Roof Parapet Coping (`裙房女儿墙`, Z = 17.50..17.74 m) & low mechanical skylight curbs (`C07-D`!)
    scope.box((31.9 + dx, 51.1, z_top + 0.04), (48.0, 34.2, 0.22), p["podium_alu"])
    scope.box((18.5 + dx, 31.5 + dy, z_top + 0.36), (3.4, 2.2, 0.46), p["louver_charcoal"])
    scope.box((44.5 + dx, 31.5 + dy, z_top + 0.32), (3.0, 2.0, 0.40), p["louver_charcoal"])


def _build_alibaba_vertical_mullion_block(
    scope, p, *, x0, x1, y0, y1, h, dark_tone=False, red_logo=True, coarse=False
):
    """Alibaba Center (`西侧阿里中心竖框玻璃塔楼`, `C07-F.png` left!) rectangular vertical-mullion glass skyscraper."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    glass_bank = p["dark_glass"] if dark_tone else p["ali_glass"]
    mull_mat = p["mullion_silver"] if dark_tone else p["ali_mullion"]

    # Recessed dark interior core & floor slab bands (zero coplanar glass!)
    scope.box((cx, cy, 0.5 * h), (w - 0.7, d - 0.7, h - 0.2), p["interior_dark"])
    scope.box((cx, cy, 0.22), (w + 0.24, d + 0.24, 0.44), p["plinth"])
    fl_h = 4.05
    n_fl = max(4, int((h - 4.8) // fl_h))
    for fl in range(n_fl):
        zf0 = 4.50 + fl * fl_h
        zf1 = min(h - 0.35, zf0 + fl_h - 0.22)
        if not coarse or fl % 2 == 0:
            scope.box((cx, cy, zf0 - 0.10), (w - 0.25, d - 0.25, 0.20), p["interior_slab"])
        gmat = glass_bank[fl % 4]
        _quad_y(scope, x0, x1, y0, zf0, zf1, gmat, face_south=True)
        _quad_y(scope, x0, x1, y1, zf0, zf1, gmat, face_south=False)
        _quad_x(scope, x0, y0, y1, zf0, zf1, gmat, face_east=False)
        _quad_x(scope, x1, y0, y1, zf0, zf1, gmat, face_east=True)

    # Signature dense vertical silver aluminum curtain-wall fins (`竖框玻璃塔楼`!)
    step_m = 2.20 if coarse else 1.25
    n_mx = max(4, int(round(w / step_m)))
    for k in range(n_mx + 1):
        mx = x0 + w * k / n_mx
        scope.box((mx, y0 - 0.08, 0.5 * (h + 4.4)), (0.11, 0.22, h - 4.4), mull_mat)
        if not coarse:
            scope.box((mx, y1 + 0.08, 0.5 * (h + 4.4)), (0.11, 0.22, h - 4.4), mull_mat)
    n_my = max(5, int(round(d / step_m)))
    for k in range(n_my + 1):
        my = y0 + d * k / n_my
        scope.box((x1 + 0.08, my, 0.5 * (h + 4.4)), (0.22, 0.11, h - 4.4), mull_mat)
        scope.box((x0 - 0.08, my, 0.5 * (h + 4.4)), (0.22, 0.11, h - 4.4), mull_mat)

    # 1F Recessed Lobby Colonnade & Cantilevered Glass/Metal Entrance Canopy (`C07-F.png` bottom-left!)
    _quad_y(scope, x0 + 0.6, x1 - 0.6, y0 + 0.8, 0.22, 4.40, p["glass_clear"], face_south=True)
    _quad_x(scope, x1 - 0.8, y0 + 0.6, y1 - 0.6, 0.22, 4.40, p["glass_clear"], face_east=True)
    for kx in range(4):
        px_c = x0 + 1.4 + kx * ((w - 2.8) / 3.0)
        scope.box((px_c, y0 + 0.35, 2.25), (0.46, 0.46, 4.30), p["podium_alu"])
    scope.box((cx, y0 - 0.85, 4.55), (w + 2.8, 2.60, 0.28), p["louver_charcoal"])
    scope.box((x1 + 0.85, cy, 4.55), (2.20, d + 1.6, 0.28), p["louver_charcoal"])

    # Crisp silver crown frieze + subtle warm orange-red rooftop brand bar (`C07-F.png` top of Alibaba tower!)
    scope.box((cx, cy, h + 0.20), (w + 0.32, d + 0.32, 0.40), mull_mat)
    if red_logo:
        scope.box((cx, y0 - 0.16, h - 3.6), (w * 0.52, 0.12, 0.68), p["ali_orange"])
        scope.box((x1 + 0.16, cy - d * 0.12, h - 3.6), (0.12, d * 0.38, 0.68), p["ali_orange"])


def _build_posco_curved_tower(scope, p, x0, x1, y0, y1, h, seed=0):
    """POSCO Center (浦项中心) curved sky-blue glass tower with chamfered white vent-slot corner bands."""
    rng = Random(seed)
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    w, d = x1 - x0, y1 - y0
    scope.box((cx, cy, 0.5 * h), (w - 0.6, d - 0.6, h), p["interior_wall"])
    scope.box((cx, cy, 0.22), (w + 0.2, d + 0.2, 0.44), p["plinth"])
    scope.box((cx, cy, h + 0.22), (w + 0.1, d + 0.1, 0.44), p["posco_silver"])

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
        nx, ny = dy / seg_l, -dx / seg_l
        yaw = math.atan2(dy, dx)
        for z_slot in [3.2 + 2.65 * k for k in range(int((h - 4.0) // 2.65))]:
            scope.box((mx + 0.04 * nx, my + 0.04 * ny, z_slot), (seg_l * 0.66, 0.08, 0.58), p["posco_vent"], local_yaw=yaw)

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

    for mx in [x0 + ch + 2.0 * k for k in range(int((w - 2 * ch) // 2.0) + 1)]:
        scope.box((mx, y0 - 0.03, 0.5 * h), (0.07, 0.08, h), p["mullion_silver"])
    for my in [y0 + ch + 2.0 * k for k in range(int((d - 2 * ch) // 2.0) + 1)]:
        scope.box((x0 - 0.03, my, 0.5 * h), (0.08, 0.07, h), p["mullion_silver"])


def _build_vertical_fin_elliptical_tower(scope, p, cx, cy, rx, ry, yaw_deg, h, fin_mat, glass_list, n_seg=28):
    """Curved elliptical vertical-ribbed tower (background mid-gap bronze-ribbed towers in `WJ_02_facade` & `C07-D`)."""
    c_y, s_y = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    pts = []
    for k in range(n_seg):
        th = 2.0 * math.pi * k / n_seg
        u, v = rx * math.cos(th), ry * math.sin(th)
        pts.append((cx + c_y * u - s_y * v, cy + s_y * u + c_y * v))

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
    """Flanking Alibaba Center, POSCO twin towers & Hongtai East St canyon strictly inside tile bounds."""
    scope = root

    # 1. West Across NE Branch Street (`西侧阿里中心竖框玻璃塔楼`, lx in [-36.6, -19.8], `C07-F.png` left!):
    _build_alibaba_vertical_mullion_block(
        scope, p, x0=-36.6, x1=-19.8, y0=22.5, y1=64.0, h=88.5, dark_tone=False, red_logo=True
    )
    # Alibaba Center North Annex Block (lx in [-36.6, -20.2], ly in [72.0, 114.0]) + street-level rust-stone sign wall (`C07-F`!)
    _build_alibaba_vertical_mullion_block(
        scope, p, x0=-36.6, x1=-20.2, y0=72.0, y1=114.0, h=46.0, dark_tone=True, red_logo=False, coarse=True
    )
    scope.box((-28.5, 16.2, 1.15), (9.6, 0.85, 2.00), p["rust_stone"])
    scope.text_3d("阿里中心", (-28.5, 15.72, 1.25), 0.58, p["ali_orange"], local_yaw=0.0, max_width=5.4, depth=0.04)

    # 2. Mid-Left & Mid-Gap Slender Vertical-Ribbed Bronze/Silver Towers (`WJ_02_facade`, `WJ_detail_02` & `C07-D`!)
    _build_vertical_fin_elliptical_tower(
        scope, p, cx=13.4, cy=152.0, rx=5.2, ry=11.8, yaw_deg=4.0, h=86.0, fin_mat=p["rib_bronze"], glass_list=p["dark_glass"], n_seg=28
    )
    _build_vertical_fin_elliptical_tower(
        scope, p, cx=13.0, cy=184.0, rx=4.8, ry=9.2, yaw_deg=0.0, h=66.0, fin_mat=p["rib_bronze"], glass_list=p["dark_glass"], n_seg=24
    )
    _build_vertical_fin_elliptical_tower(
        scope, p, cx=73.0, cy=136.0, rx=6.2, ry=10.0, yaw_deg=-10.0, h=84.0, fin_mat=p["rib_bronze"], glass_list=p["dark_glass"], n_seg=26
    )

    # 3. Right Side: POSCO Center (`浦项中心`) Twin Curved Sky-Blue Glass Towers with Horizontal Vent-Slot Corners!
    _build_posco_curved_tower(scope, p, 60.0, 84.0, 70.0, 98.0, 68.5, seed=801)
    _build_posco_curved_tower(scope, p, 78.0, 104.0, 36.0, 64.0, 59.5, seed=802)

    # 4. SE Hongtai East St Canyon (`WJ_02_axis` & `C07-R` midground: outward-leaning louvered glass pavilion + striped high-rises)
    scope.box((126.0, 34.0, 8.40), (36.0, 20.0, 16.80), p["interior_dark"])
    _quad_y(scope, 108.0, 144.0, 23.85, 0.4, 16.7, p["glass_atrium"], face_south=True)
    _quad_x(scope, 107.85, 24.0, 44.0, 0.4, 16.7, p["glass_atrium"], face_east=False)
    for lz in [1.2 + 0.90 * k for k in range(18)]:
        scope.box((126.0, 23.75, lz), (36.2, 0.22, 0.14), p["mullion_silver"])
        scope.box((107.75, 34.0, lz), (0.22, 20.2, 0.14), p["mullion_silver"])

    for ax0, ax1, ay0, ay1, ah in (
        (154.0, 182.0, 24.0, 52.0, 50.0),
        (188.0, 216.0, 24.0, 52.0, 47.0),
        (160.0, 194.0, 58.0, 88.0, 44.0),
    ):
        acx, acy = 0.5 * (ax0 + ax1), 0.5 * (ay0 + ay1)
        scope.box((acx, acy, 0.5 * ah), (ax1 - ax0, ay1 - ay0, ah), p["apt_stripe_g"])
        scope.box((acx, acy, ah + 0.3), (ax1 - ax0 + 0.4, ay1 - ay0 + 0.4, 0.6), p["apt_stripe_w"])
        for sx_p in [ax0 + 3.8 * k for k in range(int((ax1 - ax0) // 3.8) + 1)]:
            scope.box((sx_p, ay0 - 0.12, 0.5 * ah), (0.95, 0.24, ah), p["apt_stripe_w"])
        for sy_p in [ay0 + 3.8 * k for k in range(int((ay1 - ay0) // 3.8) + 1)]:
            scope.box((ax0 - 0.12, sy_p, 0.5 * ah), (0.24, 0.95, ah), p["apt_stripe_w"])

    # 5. SW Side of Hongtai East St (`WJ_02_axis` & `C07-R` right: brown & white-crown high-rise residential towers!)
    # Core front face sits at ly in [-20.2, -13.8] (strictly inside X >= 2000 m!); `context.py` deepens them to ly = -45 m!
    for bx0, bx1, bh in ((32.0, 78.0, 52.0), (92.0, 138.0, 48.0), (150.0, 196.0, 44.0)):
        bcx = 0.5 * (bx0 + bx1)
        bw = bx1 - bx0
        scope.box((bcx, -17.0, 0.5 * bh), (bw, 6.2, bh), p["apt_brown"])
        # Distinctive white upper crown floors seen at top-right of `C07-R.png`!
        scope.box((bcx, -17.0, bh + 3.2), (bw - 0.4, 6.1, 6.4), p["apt_stripe_w"])
        scope.box((bcx, -17.0, bh + 6.5), (bw + 0.2, 6.4, 0.36), p["apt_stripe_w"])
        n_cols = int(bw // 4.2)
        for kc in range(n_cols):
            wx = bx0 + (kc + 0.5) * (bw / n_cols)
            scope.box((wx, -13.84, 0.5 * (bh + 6.0)), (1.55, 0.10, bh + 4.4), p["dark_glass"][kc % 4])
            scope.box((wx - 0.95, -13.82, 0.5 * (bh + 6.2)), (0.28, 0.16, bh + 6.2), p["apt_stripe_w"])

    # 6. Articulated fenestrated residential/office blocks flanking NE branch street (road ends left open for `context.py`!)
    ne_branch_blocks = (
        (-36.6, -20.4, 126.0, 158.0, 26.0, "apt_stripe_w", "mullion_silver"),
        (-36.6, -20.2, 166.0, 197.5, 29.5, "apt_brown", "apt_stripe_w"),
        (8.4, 24.5, 112.0, 134.0, 24.0, "apt_stripe_g", "apt_stripe_w"),
    )
    for bx0, bx1, by0, by1, bh, bwk, btk in ne_branch_blocks:
        bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
        bw, bd = bx1 - bx0, by1 - by0
        scope.box((bcx, bcy, 0.5 * bh), (bw, bd, bh), p[bwk])
        scope.box((bcx, bcy, bh + 0.20), (bw + 0.28, bd + 0.28, 0.40), p[btk])
        fl_p = 3.0
        n_f = int((bh - 1.0) // fl_p)
        face_e = bcx < 0.0
        fx_p = bx1 + 0.06 if face_e else bx0 - 0.06
        for fl in range(n_f):
            zf0 = 1.0 + fl * fl_p
            for ky in range(4):
                wy_p = by0 + (ky + 0.5) * (bd / 4.0)
                _quad_x(scope, fx_p, wy_p - 1.6, wy_p + 1.6, zf0 + 0.08, zf0 + 1.82, p["dark_glass"][(fl + ky) % 4], face_east=face_e)


def build_landmark(ir, root):
    """Build C07 `wj-greenland` Greenland Center diagrid tower, folded podium, Alibaba Center & CBD canyon."""
    p = _palette(ir)
    _build_greenland_diagrid_tower(root, p)
    _build_folded_glass_podium(root, p)
    _build_wangjing_skyscraper_canyon(root, p)
