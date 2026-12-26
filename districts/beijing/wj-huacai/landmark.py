"""Procedural landmark & urban context architecture for BJ03 C08 wj-huacai.

Covers:
1. Wangjing Huacai Commercial Center (望京华彩商业中心 / Holiday Inn Express):
   - Wide front hotel/office slab tower framed by a projecting dark charcoal-slate
     3D architectural portal with a complete flat horizontal roof crown
     (正面宽塔楼完整屋顶收边, 100% uncut in 16:9 Main & Offset), Holiday Inn Express
     green 'H' badge + white 3D fascia sign, 22 vertical mullion bays, recessed
     transmissive hotel glazing backed by deep interior slabs/curtains, and the
     signature double-row silver-blue top crown window frieze.
   - 4-story commercial mall podium with recessed warm amber-lit 2F-4F retail
     atrium behind transmissive glass, dark fascia bearing 3D red-orange
     'CSC 望京华彩商业中心', ground-floor retail arcade, prominent 3D lower
     commercial advertising band (下层商业广告带: crimson-orange vertical
     promotional lightbox + deep-burgundy 4-tier tenant brand directory +
     BURGER KING ground canopy), and smoothly curved 4-story right podium wing.
2. Right-Side Tall Narrow-End Residential High-Rise Complex (东湖湾 Donghuwan,
   右侧窄长楼体的高差):
   - Foreground hero tall narrow-end slab tower (Z=48.0 m vs Huacai 38.8 m,
     100% uncut in both Main & Offset) with split West gable end wall (warm tan
     vertical shear-wall spine + deep terracotta-red horizontal-banded brick bay)
     and 21-story x 8-bay projecting 3-facet sky-reflecting bay windows along
     its receding North cross-street facade.
   - Two receding stepped canyon residential towers along the E-W cross-street,
     second parallel far-right Donghuwan slab tower, sunlit ivory-cream &
     stepped terracotta North-left blocks (strictly lx >= -48.1 for Y < 11000
     near-border safety), and full 360-degree fenestrated horizon closure.
"""

import math


def _palette(ir):
    return {
        # Wangjing Huacai Commercial Center (wide slab tower & mall podium)
        "hc_portal_dark": ir.mat("hc_portal_dark", (0.13, 0.15, 0.18), kind="metal", rough=0.36),
        "hc_portal_trim": ir.mat("hc_portal_trim", (0.20, 0.23, 0.27), kind="metal", rough=0.30),
        "hc_mullion": ir.mat("hc_mullion", (0.09, 0.11, 0.13), kind="metal", rough=0.28),
        "hc_spandrel": ir.mat("hc_spandrel", (0.11, 0.15, 0.19), kind="plain", rough=0.42),
        "hc_crown_blind": ir.mat("hc_crown_blind", (0.48, 0.56, 0.65), kind="plain", rough=0.38),
        "hc_hotel_glass": ir.mat("hc_hotel_glass", (0.14, 0.22, 0.30), kind="glass", rough=0.06),
        "hc_hotel_room": ir.mat("hc_hotel_room", (0.16, 0.19, 0.23), kind="plain", rough=0.80),
        "hc_hotel_slab": ir.mat("hc_hotel_slab", (0.24, 0.27, 0.31), kind="plain", rough=0.74),
        "hc_mall_glass": ir.mat("hc_mall_glass", (0.18, 0.24, 0.28), kind="glass", rough=0.05),
        "hc_mall_soffit": ir.mat("hc_mall_soffit", (0.84, 0.58, 0.28), kind="plain", rough=0.52),
        "hc_mall_wall": ir.mat("hc_mall_wall", (0.34, 0.24, 0.17), kind="plain", rough=0.74),
        "hc_mall_col": ir.mat("hc_mall_col", (0.68, 0.55, 0.40), kind="plain", rough=0.62),
        "hc_canopy": ir.mat("hc_canopy", (0.15, 0.17, 0.20), kind="metal", rough=0.33),
        "hc_csc_red": ir.mat("hc_csc_red", (0.96, 0.24, 0.14), kind="plain", rough=0.36, emit=0.52),
        "hc_hi_green": ir.mat("hc_hi_green", (0.16, 0.58, 0.29), kind="plain", rough=0.42, emit=0.22),
        "hc_hi_lime": ir.mat("hc_hi_lime", (0.68, 0.94, 0.56), kind="plain", rough=0.34, emit=0.42),
        "hc_sign_white": ir.mat("hc_sign_white", (0.97, 0.97, 0.99), kind="plain", rough=0.32, emit=0.46),
        # Lower Commercial Advertising Band (backlit matte plain with emit=0.35..0.52 for crisp shaded-facade readability)
        "ad_crimson": ir.mat("ad_crimson", (0.84, 0.24, 0.11), kind="plain", rough=0.56, emit=0.36),
        "ad_orange": ir.mat("ad_orange", (0.96, 0.53, 0.14), kind="plain", rough=0.50, emit=0.46),
        "ad_gold": ir.mat("ad_gold", (0.98, 0.80, 0.26), kind="plain", rough=0.36, emit=0.52),
        "ad_burgundy": ir.mat("ad_burgundy", (0.24, 0.11, 0.12), kind="plain", rough=0.64, emit=0.10),
        "ad_plaque": ir.mat("ad_plaque", (0.17, 0.15, 0.18), kind="plain", rough=0.52, emit=0.14),
        "ad_green": ir.mat("ad_green", (0.16, 0.60, 0.30), kind="plain", rough=0.46, emit=0.35),
        "ad_blue": ir.mat("ad_blue", (0.16, 0.42, 0.78), kind="plain", rough=0.48, emit=0.35),
        # Donghuwan Right-Side Tall Narrow-End Residential High-Rises
        "dh_tan_spine": ir.mat("dh_tan_spine", (0.52, 0.45, 0.39), kind="plain", rough=0.72),
        "dh_tan_band": ir.mat("dh_tan_band", (0.60, 0.53, 0.46), kind="plain", rough=0.64),
        "dh_brick_red": ir.mat("dh_brick_red", (0.37, 0.21, 0.18), kind="plain", rough=0.76),
        "dh_frame": ir.mat("dh_frame", (0.15, 0.14, 0.14), kind="metal", rough=0.34),
        "dh_bay_glass": ir.mat("dh_bay_glass", (0.19, 0.28, 0.36), kind="facade_glass", rough=0.07),
        "dh_slot_glass": ir.mat("dh_slot_glass", (0.14, 0.20, 0.26), kind="facade_glass", rough=0.09),
        "dh_base_stone": ir.mat("dh_base_stone", (0.43, 0.38, 0.33), kind="stone", rough=0.66),
        # Context & Perimeter Horizon Closure
        "ctx_ivory": ir.mat("ctx_ivory", "#ece7dc", kind="plain", rough=0.64),
        "ctx_ivory_trim": ir.mat("ctx_ivory_trim", (0.78, 0.74, 0.67), kind="plain", rough=0.60),
        "ctx_terracotta": ir.mat("ctx_terracotta", (0.52, 0.33, 0.27), kind="plain", rough=0.74),
        "ctx_slate": ir.mat("ctx_slate", (0.28, 0.31, 0.35), kind="plain", rough=0.68),
        "ctx_warm_grey": ir.mat("ctx_warm_grey", (0.48, 0.46, 0.43), kind="plain", rough=0.70),
        "ctx_glass": ir.mat("ctx_glass", (0.17, 0.24, 0.31), kind="facade_glass", rough=0.09),
        "site_plinth": ir.mat("site_plinth", (0.36, 0.37, 0.38), kind="stone", rough=0.78),
        "iron_fence": ir.mat("iron_fence", (0.14, 0.15, 0.16), kind="metal", rough=0.38),
    }


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    """Vertical quad with outward normal rotated +90 deg CW from (x0,y0)->(x1,y1),
    so left-to-right along +X at constant Y faces -Y (toward camera)."""
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _build_site_plinths_and_fences(scope, p):
    """Ground-sealing architectural plinths strictly outside @street's roads/parking/plaza."""
    # North-East parcel plinth behind plaza/parking (lx in [-48.1, +9.3], ly in [55.6, 232.0])
    scope.box((-19.4, 143.8, 0.07), (57.4, 176.4, 0.14), p["site_plinth"])
    # Far-North roadside parcel plinth clear of parking lot (lx in [-48.1, -44.2], ly in [24.2, 55.6])
    scope.box((-46.15, 39.9, 0.07), (3.9, 31.4, 0.14), p["site_plinth"])
    # South-East Donghuwan residential parcel plinth (lx in [21.7, 201.5], ly in [25.2, 232.0])
    scope.box((111.6, 128.6, 0.075), (179.8, 206.8, 0.15), p["site_plinth"])

    # Donghuwan residential community stone-pier & wrought-iron fence along Guangshun N St
    # (ly = 26.2, lx in [22.4, 96.0]) and along E-W cross-street south edge (lx = 22.2, ly in [26.2, 54.8])
    scope.box((59.2, 26.2, 0.35), (73.6, 0.42, 0.42), p["dh_base_stone"])
    for i in range(13):
        px = 23.0 + i * 6.0
        scope.box((px, 26.2, 1.18), (0.58, 0.58, 2.08), p["dh_base_stone"])
        scope.box((px, 26.2, 2.28), (0.70, 0.70, 0.14), p["dh_tan_band"])
        if i < 12:
            mid_x = px + 3.0
            scope.box((mid_x, 26.2, 2.02), (5.4, 0.08, 0.08), p["iron_fence"])
            scope.box((mid_x, 26.2, 0.65), (5.4, 0.08, 0.08), p["iron_fence"])
            for r in range(9):
                rx = px + 0.60 + r * 0.58
                scope.box((rx, 26.2, 1.34), (0.06, 0.06, 1.32), p["iron_fence"])

    # Return fence along E-W cross-street south sidewalk (lx = 22.3, ly in [26.2, 54.6])
    scope.box((22.3, 40.4, 0.35), (0.42, 28.4, 0.42), p["dh_base_stone"])
    for j in range(6):
        py = 26.4 + j * 5.6
        scope.box((22.3, py, 1.18), (0.58, 0.58, 2.08), p["dh_base_stone"])
        scope.box((22.3, py, 2.28), (0.70, 0.70, 0.14), p["dh_tan_band"])
        if j < 5:
            mid_y = py + 2.8
            scope.box((22.3, mid_y, 2.02), (0.08, 5.0, 0.08), p["iron_fence"])
            for r in range(7):
                ry = py + 0.65 + r * 0.72
                scope.box((22.3, ry, 1.34), (0.06, 0.06, 1.32), p["iron_fence"])


def _build_huacai_center(scope, p):
    """Wangjing Huacai Commercial Center: 4F podium + ad band + curved wing + uncut wide slab tower."""
    # =========================================================================
    # A. 4-STORY COMMERCIAL MALL PODIUM (lx in [-32.8, -3.5], ly in [55.6, 81.5], Z=0.14..16.8)
    # =========================================================================
    # Deep dark rear/core podium envelope (set well back at ly in [62.2, 81.5] so front glass is 100% open!)
    scope.box((-18.15, 71.85, 8.47), (29.3, 19.3, 16.66), p["hc_portal_dark"])
    # Left (-X) outer flank wall of podium (lx in [-32.8, -31.9], ly in [55.6, 62.5])
    scope.box((-32.35, 59.05, 8.47), (0.90, 6.9, 16.66), p["hc_portal_dark"])

    # Warm-lit interior mall atrium behind 1F-4F transmissive glass (lx in [-31.9, -11.4], ly in [56.2, 62.2])
    # Rear warm interior wall at ly = 62.05 (6.0 m behind front glass — zero coplanar faces!)
    _quad_v(scope, -31.8, 62.05, -11.4, 62.05, 0.15, 14.60, p["hc_mall_wall"])
    # Floor slabs & warm golden-amber glowing ceiling soffits for 1F, 2F, 3F, 4F
    floor_zs = [0.15, 4.40, 7.80, 11.20, 14.55]
    for fi in range(len(floor_zs) - 1):
        zf0, zf1 = floor_zs[fi], floor_zs[fi + 1]
        # Floor top slab
        scope.box((-21.65, 59.2, zf0 + 0.12), (20.3, 5.8, 0.24), p["hc_hotel_slab"])
        # Warm golden-amber mall ceiling soffit visible upward through glass!
        scope.box((-21.65, 59.1, zf1 - 0.16), (20.1, 5.6, 0.20), p["hc_mall_soffit"])
        # Interior illuminated mall atrium columns at ly = 58.6 & 60.6
        for cx in (-28.6, -24.0, -19.4, -14.8):
            scope.box((cx, 58.8, 0.5 * (zf0 + zf1)), (0.62, 0.62, zf1 - zf0 - 0.36), p["hc_mall_col"])

    # Front Mall Curtain Wall Structure (lx in [-32.8, -11.4], ly = 55.6..56.15)
    # 1F recessed retail arcade glazing (ly = 56.55, Z = 0.20..4.15)
    _quad_v(scope, -31.8, 56.55, -11.5, 56.55, 0.20, 4.15, p["hc_mall_glass"])
    for mx in range(-31, -11, 2):
        scope.box((float(mx), 56.48, 2.18), (0.10, 0.18, 3.96), p["hc_mullion"])

    # Projecting 1F entrance canopy across mall & ad-band arcade (lx in [-32.6, -3.6], ly in [53.9, 55.9])
    scope.box((-18.1, 54.9, 4.30), (29.0, 2.0, 0.34), p["hc_canopy"])
    scope.box((-18.1, 54.0, 4.30), (29.08, 0.24, 0.42), p["hc_portal_trim"])
    # Warm soffit strip underneath 1F canopy
    scope.box((-18.1, 54.85, 4.11), (28.4, 1.65, 0.05), p["hc_mall_soffit"])

    # 1F Shopfront fascia signs along canopy brow (local_yaw=0.0 facing -Y, separate backing!)
    shop_signs = [
        (-28.4, 5.2, "华彩生活超市", p["ad_plaque"], p["hc_sign_white"]),
        (-21.2, 4.8, "COSTA COFFEE", p["ad_burgundy"], p["ad_gold"]),
        (-14.8, 4.6, "STARBUCKS", p["ad_green"], p["hc_sign_white"]),
        (-6.2, 5.4, "BURGER KING", p["ad_crimson"], p["ad_gold"]),
    ]
    for sx, sw, stxt, sbg, sfg in shop_signs:
        scope.box((sx, 53.84, 3.86), (sw, 0.10, 0.74), sbg)
        scope.box((sx, 53.82, 4.24), (sw + 0.08, 0.12, 0.06), p["ad_gold"])
        scope.text_3d(
            stxt,
            (sx, 53.75, 3.86),
            0.38,
            sfg,
            local_yaw=0.0,
            max_width=sw - 0.36,
            bold=True,
            depth=0.06,
        )

    # 2F-4F Wide Mall Curtain Wall Grid (lx in [-32.8, -11.4], Z = 4.45..14.55)
    # Transmissive glass plane at ly = 56.08 (clear of interior slabs which stop at ly = 56.30!)
    _quad_v(scope, -31.9, 56.08, -11.5, 56.08, 4.50, 14.50, p["hc_mall_glass"])
    # Bold dark charcoal structural bay piers (4 main piers framing 3 wide mall bays)
    for px in (-32.35, -25.45, -18.45, -11.45):
        scope.box((px, 55.78, 7.45), (0.85, 0.68, 14.62), p["hc_portal_dark"])
    # Intermediate slim vertical mullions within each wide mall bay
    for bx0, bx1 in ((-31.9, -25.9), (-25.0, -18.9), (-18.0, -11.9)):
        for k in range(1, 5):
            mx = bx0 + k * (bx1 - bx0) / 5.0
            scope.box((mx, 55.98, 9.50), (0.11, 0.24, 10.0), p["hc_mullion"])
    # Horizontal dark charcoal spandrel beams at Z = 4.45, 7.80, 11.20, 14.50
    for sz, sh in ((4.48, 0.56), (7.80, 0.64), (11.20, 0.64), (14.48, 0.54)):
        scope.box((-21.9, 55.82, sz), (21.3, 0.56, sh), p["hc_portal_dark"])

    # Podium Top Sign Fascia & Upper Frieze (lx in [-32.8, -3.5], Z = 14.55..16.80)
    scope.box((-18.15, 55.75, 15.18), (29.3, 0.75, 1.28), p["hc_portal_dark"])
    scope.box((-18.15, 55.66, 15.82), (29.4, 0.82, 0.16), p["hc_portal_trim"])
    # Recessed narrow clerestory frieze strip between podium sign beam & tower portal (Z=15.85..16.75)
    scope.box((-18.15, 56.60, 16.30), (28.6, 1.20, 0.90), p["hc_spandrel"])
    for fx in range(-31, -4, 2):
        scope.box((float(fx) + 0.4, 56.12, 16.30), (0.85, 0.14, 0.68), p["hc_crown_blind"])

    # 3D Red-Orange 'CSC 望京华彩商业中心' Channel Letters on Podium Fascia (local_yaw=0.0)
    scope.box((-20.6, 55.34, 15.20), (16.4, 0.10, 1.14), p["ad_plaque"])
    scope.text_3d(
        "CSC",
        (-26.5, 55.24, 15.20),
        0.92,
        p["hc_csc_red"],
        local_yaw=0.0,
        max_width=3.9,
        bold=True,
        depth=0.09,
    )
    scope.text_3d(
        "望京华彩商业中心",
        (-18.2, 55.24, 15.20),
        0.82,
        p["hc_csc_red"],
        local_yaw=0.0,
        max_width=11.4,
        bold=True,
        depth=0.09,
    )

    # =========================================================================
    # B. SIGNATURE #2: LOWER COMMERCIAL ADVERTISING BAND (lx in [-11.4, -3.5], Z=4.45..14.55)
    # =========================================================================
    # Solid backing wall behind ad zone (ly in [55.75, 62.2])
    scope.box((-7.45, 59.0, 9.50), (7.9, 6.4, 10.2), p["hc_portal_dark"])

    # Left Vertical Lightbox Banner (lx in [-11.3, -7.75], Z = 4.65..14.35) — Rich Crimson-Orange!
    scope.box((-9.52, 55.62, 9.50), (3.56, 0.32, 9.70), p["hc_mullion"])
    _quad_v(scope, -11.16, 55.43, -7.88, 55.43, 4.80, 14.20, p["ad_crimson"])
    # Layered warm orange & gold promotional graphic blocks inside the crimson lightbox
    _quad_v(scope, -11.02, 55.39, -8.02, 55.39, 11.40, 13.85, p["ad_orange"])
    _quad_v(scope, -10.90, 55.39, -8.14, 55.39, 5.10, 6.65, p["ad_orange"])
    scope.box((-9.52, 55.36, 11.32), (2.96, 0.06, 0.14), p["ad_gold"])
    scope.box((-9.52, 55.36, 6.72), (2.96, 0.06, 0.14), p["ad_gold"])
    scope.text_3d(
        "华彩生活季",
        (-9.52, 55.31, 12.60),
        0.52,
        p["hc_sign_white"],
        local_yaw=0.0,
        max_width=2.75,
        bold=True,
        depth=0.05,
    )
    scope.text_3d(
        "HUACAI",
        (-9.52, 55.31, 9.55),
        0.54,
        p["ad_gold"],
        local_yaw=0.0,
        max_width=2.70,
        bold=True,
        depth=0.05,
    )
    scope.text_3d(
        "美食嘉年华",
        (-9.52, 55.31, 8.20),
        0.48,
        p["hc_sign_white"],
        local_yaw=0.0,
        max_width=2.75,
        bold=True,
        depth=0.05,
    )
    scope.text_3d(
        "5折起",
        (-9.52, 55.31, 5.85),
        0.56,
        p["hc_sign_white"],
        local_yaw=0.0,
        max_width=2.40,
        bold=True,
        depth=0.05,
    )

    # Right Vertical Multi-Tenant Brand Directory Wall (lx in [-7.60, -3.70], Z = 4.65..14.35)
    scope.box((-5.65, 55.62, 9.50), (3.90, 0.32, 9.70), p["hc_mullion"])
    _quad_v(scope, -7.46, 55.43, -3.84, 55.43, 4.80, 14.20, p["ad_burgundy"])
    tenants = [
        (12.85, "呷哺呷哺", p["ad_crimson"], p["hc_sign_white"]),
        (10.55, "T-LIVE 7-11", p["ad_green"], p["ad_gold"]),
        (8.25, "汉拿山烤肉", p["ad_plaque"], p["hc_sign_white"]),
        (5.95, "必胜客欢乐餐厅", p["ad_crimson"], p["ad_gold"]),
    ]
    for tz, tname, tbg, tfg in tenants:
        scope.box((-5.65, 55.37, tz), (3.36, 0.08, 1.62), tbg)
        scope.box((-5.65, 55.34, tz + 0.81), (3.40, 0.10, 0.07), p["ad_gold"])
        scope.box((-5.65, 55.34, tz - 0.81), (3.40, 0.10, 0.07), p["ad_gold"])
        scope.text_3d(
            tname,
            (-5.65, 55.28, tz),
            0.52,
            tfg,
            local_yaw=0.0,
            max_width=3.12,
            bold=True,
            depth=0.06,
        )

    # =========================================================================
    # C. CURVED DARK-CHARCOAL 4-STORY RIGHT PODIUM WING (lx in [-3.5, +8.6], ly in [55.8, 80.5])
    # =========================================================================
    # Quarter-ellipse smooth curve from (-3.5, 55.8) curving around corner to (+8.6, 63.8..80.5)
    n_arc = 10
    arc_outer = [(-3.5, 80.5), (-3.5, 55.85)]
    arc_pts = []
    for k in range(n_arc + 1):
        ang = 0.5 * math.pi * (k / n_arc)  # 0 at front (-Y) to pi/2 at right (+X)
        ax = -3.5 + 12.1 * math.sin(ang)
        ay = 63.85 - 8.00 * math.cos(ang)
        arc_pts.append((ax, ay))
    poly_wing = [(-3.5, 80.5)] + arc_pts + [(8.6, 80.5)]
    scope.prism(poly_wing, 0.14, 15.40, p["hc_portal_dark"])
    # Upper cornice coping band on curved wing
    scope.prism(poly_wing, 15.40, 15.72, p["hc_portal_trim"])

    # Vertical recessed window slots & horizontal floor bands along the curved corner
    for k in range(1, n_arc):
        x0, y0 = arc_pts[k]
        x1, y1 = arc_pts[k + 1]
        mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        dx, dy = x1 - x0, y1 - y0
        seg_len = math.hypot(dx, dy)
        if seg_len > 0.3:
            nx, ny = dy / seg_len, -dx / seg_len  # outward normal
            # Proud vertical dark-glass window slot panel (0.04 m proud so zero z-fighting)
            wx0 = mx - 0.28 * (dx / seg_len) + 0.04 * nx
            wy0 = my - 0.28 * (dy / seg_len) + 0.04 * ny
            wx1 = mx + 0.28 * (dx / seg_len) + 0.04 * nx
            wy1 = my + 0.28 * (dy / seg_len) + 0.04 * ny
            for fz0, fz1 in ((1.0, 3.8), (5.0, 7.3), (8.3, 10.6), (11.6, 13.9)):
                _quad_v(scope, wx0, wy0, wx1, wy1, fz0, fz1, p["ctx_glass"])

    # Windows along South (+X = 8.6) flank of curved wing facing E-W cross-street
    for sy in range(66, 79, 3):
        for fz0, fz1 in ((1.0, 3.8), (5.0, 7.3), (8.3, 10.6), (11.6, 13.9)):
            _quad_v(scope, 8.64, float(sy), 8.64, float(sy) + 1.6, fz0, fz1, p["ctx_glass"])
    # Rooftop mechanical penthouses on curved right podium wing (visible in WJ_03_facade center!)
    scope.box((1.2, 65.0, 16.22), (3.4, 4.2, 1.02), p["hc_portal_dark"])
    scope.box((4.8, 68.5, 16.05), (2.4, 3.2, 0.72), p["hc_portal_trim"])

    # =========================================================================
    # D. SIGNATURE #1A: WIDE FRONT HOTEL/OFFICE SLAB TOWER (Holiday Inn Express)
    #    lx in [-32.5, -3.8], ly in [57.15, 77.5], Z = 16.8..38.8 m (100% UNCUT ROOF CROWN!)
    # =========================================================================
    tx0, tx1 = -32.5, -3.8
    ty0, ty1 = 57.15, 77.50
    tz0, tz_win_top, tz_top = 16.80, 35.65, 38.80
    pier_w = 2.75  # bold dark left & right portal piers

    # 1. Bold Projecting Dark Charcoal-Slate 3D Portal Frame (正面宽塔楼完整屋顶收边)
    # Left vertical portal pier (lx in [-32.5, -29.75], Z = 16.8..35.65)
    scope.box((tx0 + 0.5 * pier_w, 0.5 * (ty0 + ty1), 0.5 * (tz0 + tz_win_top)),
              (pier_w, ty1 - ty0, tz_win_top - tz0), p["hc_portal_dark"])
    # Right vertical portal pier (lx in [-6.55, -3.8], Z = 16.8..35.65) — thin front & back piers so +X flank has recessed windows!
    scope.box((tx1 - 0.5 * pier_w, ty0 + 1.25, 0.5 * (tz0 + tz_win_top)),
              (pier_w, 2.50, tz_win_top - tz0), p["hc_portal_dark"])
    scope.box((tx1 - 0.5 * pier_w, ty1 - 1.25, 0.5 * (tz0 + tz_win_top)),
              (pier_w, 2.50, tz_win_top - tz0), p["hc_portal_dark"])
    # Complete Horizontal Top Roof Crown Beam (lx in [-32.5, -3.8], ly in [57.15, 77.5], Z = 35.65..38.80)
    scope.box((0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1), 0.5 * (tz_win_top + tz_top)),
              (tx1 - tx0, ty1 - ty0, tz_top - tz_win_top), p["hc_portal_dark"])
    # Razor-crisp architectural roof coping & portal inner shadow-line reveal trim
    scope.box((0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1), tz_top - 0.14),
              (tx1 - tx0 + 0.24, ty1 - ty0 + 0.24, 0.28), p["hc_portal_trim"])
    scope.box((0.5 * (tx0 + tx1), ty0 + 0.08, tz_win_top + 0.08),
              (tx1 - tx0 - 2.0 * pier_w + 0.30, 0.32, 0.16), p["hc_portal_trim"])
    # Subtle horizontal cladding panel seam ribs on left/right dark piers
    for pz in range(19, 36, 3):
        scope.box((tx0 + 0.5 * pier_w, ty0 - 0.02, float(pz)), (pier_w + 0.04, 0.06, 0.08), p["hc_portal_trim"])
        scope.box((tx1 - 0.5 * pier_w, ty0 - 0.02, float(pz)), (pier_w + 0.04, 0.06, 0.08), p["hc_portal_trim"])

    # Setback mechanical penthouse at ly in [65.5, 73.5] (100% hidden behind Z=38.8 front crown from street!)
    scope.box((-18.15, 69.5, 39.65), (13.0, 7.6, 1.70), p["hc_portal_dark"])

    # 2. Holiday Inn Express Green Square 'H' Badge & White 3D Roof Fascia Sign (top-left of crown!)
    scope.box((-30.85, ty0 - 0.07, 37.38), (1.95, 0.14, 1.75), p["hc_hi_green"])
    scope.text_3d(
        "H",
        (-30.85, ty0 - 0.17, 37.38),
        1.28,
        p["hc_hi_lime"],
        local_yaw=0.0,
        max_width=1.45,
        bold=True,
        depth=0.07,
    )
    scope.box((-23.5, ty0 - 0.05, 37.38), (11.6, 0.08, 1.32), p["hc_portal_dark"])
    scope.text_3d(
        "Holiday Inn Express",
        (-23.5, ty0 - 0.14, 37.38),
        0.92,
        p["hc_sign_white"],
        local_yaw=0.0,
        max_width=11.0,
        bold=True,
        depth=0.07,
    )

    # 3. Recessed 22-Bay Hotel Curtain Wall Inside Portal (lx in [-29.75, -6.55], Z = 16.80..35.65)
    wx0, wx1 = tx0 + pier_w, tx1 - pier_w  # [-29.75, -6.55], width = 23.20 m
    y_glass = ty0 + 0.52  # recessed 0.52 m behind outer dark portal face!
    # Deep recessed interior hotel backing room core at ly in [58.55, 76.2] (0.88 m behind glass!)
    scope.box((0.5 * (wx0 + wx1), 67.35, 0.5 * (tz0 + tz_win_top)),
              (wx1 - wx0 + 0.4, 17.6, tz_win_top - tz0), p["hc_hotel_room"])

    # Transmissive glass curtain wall sheet (ly = y_glass = 57.67, zero coplanar planes!)
    _quad_v(scope, wx0, y_glass, wx1, y_glass, tz0, tz_win_top, p["hc_hotel_glass"])

    # 9 standard hotel floors (Z = 16.80..31.83) + 2 signature silver-blue crown frieze floors (Z = 31.83..35.65)
    n_std_floors = 9
    z_crown_band = 31.83
    fh = (z_crown_band - tz0) / n_std_floors
    for fi in range(n_std_floors + 1):
        fz = tz0 + fi * fh
        # Interior hotel floor slab recessed behind glass (starts at y_glass + 0.18)
        scope.box((0.5 * (wx0 + wx1), y_glass + 1.05, fz), (wx1 - wx0, 1.70, 0.22), p["hc_hotel_slab"])
        # Exterior slim horizontal transom spandrel proud of glass (at y_glass - 0.10)
        scope.box((0.5 * (wx0 + wx1), y_glass - 0.10, fz + 0.12), (wx1 - wx0, 0.16, 0.28), p["hc_spandrel"])

    # Double-row silver-blue top crown window frieze right under dark roof portal (Z = 31.83..35.65)
    n_bays = 22
    bay_w = (wx1 - wx0) / n_bays
    for row_z0, row_z1 in ((32.05, 33.55), (33.90, 35.42)):
        scope.box((0.5 * (wx0 + wx1), y_glass - 0.10, row_z0 - 0.12), (wx1 - wx0, 0.16, 0.24), p["hc_spandrel"])
        for bi in range(n_bays):
            bcx = wx0 + (bi + 0.5) * bay_w
            # Recessed bright silver-blue louver/blind panel 0.28 m behind glass!
            _quad_v(scope, bcx - 0.36 * bay_w, y_glass + 0.28, bcx + 0.36 * bay_w, y_glass + 0.28,
                    row_z0 + 0.10, row_z1 - 0.08, p["hc_crown_blind"])

    # 21 Continuous Razor-Crisp Vertical Mullions standing proud of spandrels & glass (ly = ty0 + 0.26)
    for bi in range(1, n_bays):
        mx = wx0 + bi * bay_w
        scope.box((mx, ty0 + 0.28, 0.5 * (tz0 + tz_win_top)),
                  (0.15, 0.32, tz_win_top - tz0), p["hc_mullion"])

    # 4. South (+X = -3.8) Return Flank of Wide Tower (visible in perspective from Main & Offset!)
    fy0, fy1 = ty0 + 2.50, ty1 - 2.50
    x_flank_glass = tx1 - 0.38
    _quad_v(scope, x_flank_glass, fy0, x_flank_glass, fy1, tz0, tz_win_top, p["hc_hotel_glass"])
    for fi in range(n_std_floors + 2):
        fz = min(tz_win_top - 0.2, tz0 + fi * fh)
        scope.box((tx1 - 0.26, 0.5 * (fy0 + fy1), fz + 0.10), (0.18, fy1 - fy0, 0.26), p["hc_spandrel"])
    for k in range(1, 9):
        my = fy0 + k * (fy1 - fy0) / 9.0
        scope.box((tx1 - 0.18, my, 0.5 * (tz0 + tz_win_top)), (0.28, 0.15, tz_win_top - tz0), p["hc_mullion"])
    # Rear (+Y) facade closure of Huacai tower
    scope.box((0.5 * (tx0 + tx1), ty1 - 0.6, 0.5 * (tz0 + tz_win_top)),
              (tx1 - tx0 - 0.4, 1.2, tz_win_top - tz0), p["hc_spandrel"])


def _build_donghuwan_slab_tower(scope, p, x0, y0, width_x, length_y, z_top, n_floors, n_bays, detailed=True):
    """Donghuwan residential high-rise slab tower:
    - Narrow West (-Y) gable split into left warm tan vertical shear spine (z_top)
      and right terracotta-reddish-brown horizontal-banded brick bay (z_top - 0.8 m).
    - Long North (-X) apartment facade lined with 3D projecting sky-reflecting
      glazed bay windows catching crisp cyan-blue sky reflections.
    """
    x1 = x0 + width_x
    y1 = y0 + length_y
    z_base = 2.10
    spine_w = 4.35
    xs_split = x0 + spine_w
    z_brick_top = z_top - 0.85

    # Ground stone residential base (Z = 0.14..2.10)
    scope.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), 1.12), (width_x, length_y, 1.96), p["dh_base_stone"])

    # Left Tan-Taupe Vertical Shear Spine Volume (x in [x0, xs_split], y in [y0 - 0.15, y1], Z = 2.10..z_top)
    scope.box((0.5 * (x0 + xs_split), 0.5 * (y0 - 0.15 + y1), 0.5 * (z_base + z_top)),
              (spine_w, length_y + 0.15, z_top - z_base), p["dh_tan_spine"])
    # Stepped architectural crown cap atop the tan spine
    scope.box((0.5 * (x0 + xs_split), y0 + 2.8, z_top + 0.35), (spine_w + 0.20, 5.8, 0.70), p["dh_tan_band"])
    scope.box((0.5 * (x0 + xs_split), 0.5 * (y0 + y1), z_top - 0.12),
              (spine_w + 0.18, length_y + 0.28, 0.24), p["dh_tan_band"])

    # Right Terracotta-Reddish-Brown Main Brick Volume (x in [xs_split, x1], y in [y0, y1], Z = 2.10..z_brick_top)
    brick_w = x1 - xs_split
    scope.box((0.5 * (xs_split + x1), 0.5 * (y0 + y1), 0.5 * (z_base + z_brick_top)),
              (brick_w, length_y, z_brick_top - z_base), p["dh_brick_red"])
    scope.box((0.5 * (xs_split + x1), 0.5 * (y0 + y1), z_brick_top + 0.16),
              (brick_w + 0.22, length_y + 0.22, 0.32), p["dh_tan_band"])

    fh = (z_brick_top - z_base) / n_floors

    # West (-Y = y0) Gable End Articulation:
    # - Vertical stack of recessed dark stair windows down the tan spine
    # - 21 crisp projecting warm-stone horizontal belt bands + paired slot windows on the red-brick bay!
    for fi in range(n_floors):
        fz0 = z_base + fi * fh
        fz_band = fz0 + fh - 0.22
        # Horizontal floor belt across red-brick West gable (and wrapping +X corner)
        scope.box((0.5 * (xs_split + x1), y0 - 0.08, fz_band), (brick_w + 0.16, 0.20, 0.26), p["dh_tan_band"])
        # Thin shadow reveal joint across tan spine
        scope.box((0.5 * (x0 + xs_split), y0 - 0.19, fz_band), (spine_w + 0.06, 0.06, 0.12), p["dh_tan_band"])

        # Stairwell window in tan spine (facing -Y)
        sw0, sw1 = x0 + 1.55, x0 + 2.80
        _quad_v(scope, sw0, y0 - 0.20, sw1, y0 - 0.20, fz0 + 0.45, fz0 + fh - 0.48, p["dh_slot_glass"])
        scope.box((0.5 * (sw0 + sw1), y0 - 0.18, fz0 + 0.38), (1.42, 0.10, 0.12), p["dh_frame"])

        # Paired vertical slot windows in terracotta-red brick West gable (facing -Y)
        for wx_c in (xs_split + 0.28 * brick_w, xs_split + 0.68 * brick_w):
            _quad_v(scope, wx_c - 0.52, y0 - 0.05, wx_c + 0.52, y0 - 0.05,
                    fz0 + 0.34, fz0 + fh - 0.44, p["dh_slot_glass"])
            if detailed:
                scope.box((wx_c, y0 - 0.05, 0.5 * (fz0 + 0.34 + fz0 + fh - 0.44)),
                          (0.08, 0.08, fh - 0.78), p["dh_frame"])

    # Long North (-X = x0) Apartment Facade: 3D Projecting Chamfered Glazed Bay Windows!
    # Each bay projects 0.68 m in -X with angled 45-deg NW (-X,-Y) & NE (-X,+Y) glass facets
    # so foreshortened views from Guangshun N St catch vivid sky reflections!
    bay_span = (length_y - 2.4) / n_bays
    proj = 0.68
    chamfer = 0.52
    for bi in range(n_bays):
        by_c = y0 + 1.4 + (bi + 0.5) * bay_span
        bw_half = 0.37 * bay_span
        # Continuous vertical dark structural mullion ribs framing the projecting bay stack
        scope.box((x0 - 0.5 * proj, by_c - bw_half + chamfer, 0.5 * (z_base + z_top - 0.4)),
                  (proj + 0.06, 0.12, z_top - z_base - 0.4), p["dh_frame"])
        scope.box((x0 - 0.5 * proj, by_c + bw_half - chamfer, 0.5 * (z_base + z_top - 0.4)),
                  (proj + 0.06, 0.12, z_top - z_base - 0.4), p["dh_frame"])
        # Vertical warm-tan shear pier between adjacent bay stacks
        if bi < n_bays - 1:
            pier_y = by_c + 0.5 * bay_span
            scope.box((x0 - 0.12, pier_y, 0.5 * (z_base + z_top)),
                      (0.28, 0.24 * bay_span, z_top - z_base), p["dh_tan_spine"])

        # Stepped roof balcony parapet crown block over alternate bay pairs
        if bi % 2 == 0:
            scope.box((x0 - 0.30, by_c, z_top + 0.38), (0.68, 2.0 * bw_half, 0.76), p["dh_tan_spine"])

        for fi in range(n_floors):
            fz0 = z_base + fi * fh
            gz0 = fz0 + 0.38
            gz1 = fz0 + fh - 0.26
            # Projecting trapezoidal concrete spandrel apron under each floor's bay window
            bay_poly = [
                (x0, by_c + bw_half),
                (x0 - proj, by_c + bw_half - chamfer),
                (x0 - proj, by_c - bw_half + chamfer),
                (x0, by_c - bw_half),
            ]
            scope.prism(bay_poly, fz0, gz0, p["dh_tan_band"])
            scope.prism(bay_poly, gz1, fz0 + fh, p["dh_frame"])

            # 3 Sky-Reflecting Facade-Glass Facets (proud by 0.03 m so zero z-fighting!):
            # 1) NW chamfer facet facing (-X, -Y) directly toward camera!
            _quad_v(scope,
                    x0 + 0.01, by_c - bw_half - 0.02,
                    x0 - proj - 0.03, by_c - bw_half + chamfer - 0.02,
                    gz0, gz1, p["dh_bay_glass"])
            # 2) North front facet facing (-X) into E-W cross-street canyon!
            _quad_v(scope,
                    x0 - proj - 0.03, by_c - bw_half + chamfer,
                    x0 - proj - 0.03, by_c + bw_half - chamfer,
                    gz0, gz1, p["dh_bay_glass"])
            # 3) NE chamfer facet facing (-X, +Y)
            _quad_v(scope,
                    x0 - proj - 0.03, by_c + bw_half - chamfer + 0.02,
                    x0 + 0.01, by_c + bw_half + 0.02,
                    gz0, gz1, p["dh_bay_glass"])

    # South (+X = x1) Apartment Facade (clean horizontal bands + window columns for full 3D closure)
    for fi in range(0, n_floors, 1 if detailed else 2):
        fz0 = z_base + fi * fh
        scope.box((x1 + 0.06, 0.5 * (y0 + y1), fz0 + fh - 0.20), (0.14, length_y, 0.24), p["dh_tan_band"])
        for bi in range(0, n_bays, 1 if detailed else 2):
            by_c = y0 + 1.4 + (bi + 0.5) * bay_span
            _quad_v(scope, x1 + 0.05, by_c - 1.1, x1 + 0.05, by_c + 1.1,
                    fz0 + 0.40, fz0 + fh - 0.32, p["dh_bay_glass"])


def _build_fenestrated_block(scope, p, x0, x1, y0, y1, z_top, wall_mat, trim_mat, glass_mat,
                             n_floors=6, n_cols_x=5, n_cols_y=5, faces=("-Y", "-X", "+X", "+Y")):
    """Articulated urban context building with plinth, cornice, roof parapet, spandrel bands & proud windows."""
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    z_base = min(3.2, 0.22 * z_top)
    scope.box((cx, cy, 0.5 * z_base), (wx, wy, z_base), p["dh_base_stone"])
    scope.box((cx, cy, 0.5 * (z_base + z_top)), (wx - 0.16, wy - 0.16, z_top - z_base), wall_mat)
    # Cornice & roof parapet rim
    scope.box((cx, cy, z_top + 0.18), (wx + 0.26, wy + 0.26, 0.36), trim_mat)
    scope.box((cx, cy, z_top + 0.52), (wx - 0.10, wy - 0.10, 0.34), wall_mat)

    fh = (z_top - z_base) / max(1, n_floors)
    for fi in range(n_floors):
        fz0 = z_base + fi * fh
        gz0, gz1 = fz0 + 0.26 * fh, fz0 + 0.80 * fh
        scope.box((cx, cy, fz0 + 0.90 * fh), (wx + 0.08, wy + 0.08, 0.12 * fh), trim_mat)

        if "-Y" in faces and n_cols_x > 0:
            step = (wx - 1.6) / n_cols_x
            for ci in range(n_cols_x):
                w0 = x0 + 0.8 + ci * step + 0.18 * step
                w1 = x0 + 0.8 + (ci + 1) * step - 0.18 * step
                _quad_v(scope, w0, y0 - 0.04, w1, y0 - 0.04, gz0, gz1, glass_mat)
        if "+Y" in faces and n_cols_x > 0:
            step = (wx - 1.6) / n_cols_x
            for ci in range(n_cols_x):
                w0 = x1 - 0.8 - ci * step - 0.18 * step
                w1 = x1 - 0.8 - (ci + 1) * step + 0.18 * step
                _quad_v(scope, w0, y1 + 0.04, w1, y1 + 0.04, gz0, gz1, glass_mat)
        if "-X" in faces and n_cols_y > 0:
            step = (wy - 1.6) / n_cols_y
            for ci in range(n_cols_y):
                w0 = y1 - 0.8 - ci * step - 0.18 * step
                w1 = y1 - 0.8 - (ci + 1) * step + 0.18 * step
                _quad_v(scope, x0 - 0.04, w0, x0 - 0.04, w1, gz0, gz1, glass_mat)
        if "+X" in faces and n_cols_y > 0:
            step = (wy - 1.6) / n_cols_y
            for ci in range(n_cols_y):
                w0 = y0 + 0.8 + ci * step + 0.18 * step
                w1 = y0 + 0.8 + (ci + 1) * step - 0.18 * step
                _quad_v(scope, x1 + 0.04, w0, x1 + 0.04, w1, gz0, gz1, glass_mat)


def _build_donghuwan_complex_and_context(scope, p):
    """Right-side tall narrow-end Donghuwan residential complex + 360-deg horizon closure."""
    # =========================================================================
    # 1. SIGNATURE #1B: HERO TALL NARROW-END RESIDENTIAL TOWER #1
    #    lx in [23.0, 37.5], ly in [55.0, 99.5], Z = 48.0 m (9.2 m taller than Huacai 38.8 m,
    #    100% UNCUT in BOTH 16:9 Main [y_pix~0.91] AND Offset [y_pix~0.97]!)
    # =========================================================================
    _build_donghuwan_slab_tower(
        scope, p,
        x0=23.0, y0=55.0, width_x=14.5, length_y=44.5,
        z_top=48.0, n_floors=21, n_bays=8, detailed=True,
    )

    # =========================================================================
    # 2. RECEDING E-W CROSS-STREET CANYON TOWERS #2 & #3 (visible in center-right notch!)
    # =========================================================================
    _build_donghuwan_slab_tower(
        scope, p,
        x0=23.6, y0=108.0, width_x=14.2, length_y=39.0,
        z_top=45.2, n_floors=19, n_bays=7, detailed=False,
    )
    _build_donghuwan_slab_tower(
        scope, p,
        x0=24.2, y0=156.0, width_x=14.2, length_y=39.0,
        z_top=42.2, n_floors=18, n_bays=7, detailed=False,
    )

    # =========================================================================
    # 3. FAR-RIGHT PARALLEL DONGHUWAN RESIDENTIAL SLAB TOWER #4 (WJ_03_facade far right!)
    #    Pushed right & deeper to (x0=52.5, y0=78.0, z_top=38.5) to open a wide V-shaped
    #    blue sky notch beside Hero Narrow Tower #1 (x0=23.0..37.5, y0=55.0, z_top=48.0)!
    # =========================================================================
    _build_donghuwan_slab_tower(
        scope, p,
        x0=58.0, y0=78.0, width_x=15.2, length_y=45.5,
        z_top=38.5, n_floors=17, n_bays=8, detailed=True,
    )
    # Low 2-story courtyard gatehouse & landscaped podium sealing ground horizon in [37.5, 58.2]
    # while keeping the upper V-shaped sky notch wide open!
    _build_fenestrated_block(
        scope, p, 37.4, 58.2, 66.0, 79.0, 5.8,
        p["dh_tan_spine"], p["dh_tan_band"], p["dh_slot_glass"],
        n_floors=2, n_cols_x=5, n_cols_y=2, faces=("-Y",),
    )
    # Distant courtyard residential tower deep behind the V-notch (ly in [142.0, 182.0], Z=34.0)
    _build_donghuwan_slab_tower(
        scope, p,
        x0=44.0, y0=142.0, width_x=14.5, length_y=40.0,
        z_top=34.0, n_floors=15, n_bays=6, detailed=False,
    )

    # =========================================================================
    # 4. FAR-LEFT NORTH CONTEXT (WJ_03_facade far left — strictly lx >= -48.1 for Y < 11000!)
    #    Receded deeper & lower (ly=72.0..106.0, Z=18.2, sunlit warm ivory #ece7dc) so open blue
    #    sky & dark evergreen pines cleanly frame Huacai's left portal edge!
    # =========================================================================
    _build_fenestrated_block(
        scope, p, -48.1, -40.2, 65.0, 102.0, 18.2,
        p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=5, n_cols_x=3, n_cols_y=7, faces=("-Y", "+X"),
    )
    # Vertical classical pilasters on sunlit ivory building (-Y face at ly=64.92)
    for px in (-47.6, -45.2, -42.8, -40.5):
        scope.box((px, 64.92, 9.3), (0.48, 0.22, 17.8), p["ctx_ivory_trim"])
    # Low 1-story garden wall / gatehouse along far-North boundary (lx in [-48.1, -44.4], ly in [24.6, 65.0], Z=4.2m)
    # Clear of @street's parking lot (lx >= -44.0), seals ground horizon in Offset while keeping full open sky above!
    _build_fenestrated_block(
        scope, p, -48.1, -44.4, 24.6, 65.0, 4.2,
        p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=1, n_cols_x=2, n_cols_y=6, faces=("-Y", "+X"),
    )
    # Mid-left stepped terracotta & cream residential annex tucked deeper behind pines (ly=78.0..110.0, Z=15.0m)
    _build_fenestrated_block(
        scope, p, -40.2, -34.0, 78.0, 110.0, 15.0,
        p["ctx_terracotta"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=5, n_cols_x=3, n_cols_y=6, faces=("-Y", "+X"),
    )
    scope.box((-37.1, 94.0, 16.1), (5.4, 29.0, 1.6), p["ctx_ivory"])

    # =========================================================================
    # 5. NORTH SIDE OF E-W CROSS-STREET CANYON BEHIND HUACAI (ly in [86.0, 200.0], lx in [-47.8, +8.6])
    # =========================================================================
    _build_fenestrated_block(
        scope, p, -16.0, 8.5, 86.5, 134.0, 26.5,
        p["ctx_slate"], p["hc_portal_trim"], p["ctx_glass"],
        n_floors=7, n_cols_x=5, n_cols_y=8, faces=("-Y", "+X"),
    )
    _build_fenestrated_block(
        scope, p, -47.8, -20.0, 114.0, 160.0, 17.5,
        p["ctx_warm_grey"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=5, n_cols_x=6, n_cols_y=7, faces=("-Y", "+X"),
    )
    _build_fenestrated_block(
        scope, p, -20.0, 8.5, 142.0, 196.0, 24.0,
        p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=7, n_cols_x=5, n_cols_y=8, faces=("-Y", "+X"),
    )

    # =========================================================================
    # 6. EAST HORIZON SEAL (ly in [210.0, 232.5]) — Open sky down E-W cross-street axis above Z=4.0m!
    # =========================================================================
    # Low distant cross-avenue embankment/overpass deck sealing Z=0..4.0 m across E-W cross-street end
    # (above camera eye Z=2.50 m so zero ground-to-sky horizon slit, while keeping natural open sky above!)
    scope.box((15.5, 228.5, 1.85), (22.0, 4.5, 3.70), p["ctx_slate"])
    scope.box((15.5, 226.1, 3.82), (22.4, 0.45, 0.42), p["ctx_ivory_trim"])
    # Articulated fenestrated residential blocks flanking North & South of the E-W cross-street end
    _build_fenestrated_block(
        scope, p, -47.5, 8.6, 208.0, 231.5, 18.0,
        p["ctx_warm_grey"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=5, n_cols_x=8, n_cols_y=3, faces=("-Y", "+X"),
    )
    _build_fenestrated_block(
        scope, p, 22.4, 96.0, 208.0, 231.5, 22.0,
        p["ctx_terracotta"], p["dh_tan_band"], p["dh_slot_glass"],
        n_floors=6, n_cols_x=9, n_cols_y=3, faces=("-Y", "-X"),
    )

    # =========================================================================
    # 7. SOUTH GUANGSHUN NORTH ST CORRIDOR & WEST REAR REFLECTION SKYLINE
    # =========================================================================
    # South-East Donghuwan frontage & towers along +X (receded behind Tower #4 x0=52.5, y0=78.0!)
    _build_fenestrated_block(
        scope, p, 74.0, 99.0, 44.0, 70.0, 7.6,
        p["dh_tan_spine"], p["dh_tan_band"], p["ctx_glass"],
        n_floors=2, n_cols_x=6, n_cols_y=4, faces=("-Y", "-X"),
    )
    _build_fenestrated_block(
        scope, p, 78.0, 100.0, 88.0, 134.0, 35.0,
        p["dh_brick_red"], p["dh_tan_band"], p["dh_bay_glass"],
        n_floors=12, n_cols_x=5, n_cols_y=7, faces=("-Y", "-X"),
    )
    _build_fenestrated_block(
        scope, p, 102.0, 142.0, 36.0, 88.0, 36.0,
        p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=11, n_cols_x=6, n_cols_y=6, faces=("-Y", "-X"),
    )
    _build_fenestrated_block(
        scope, p, 150.0, 198.0, 34.0, 96.0, 32.0,
        p["ctx_warm_grey"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=10, n_cols_x=6, n_cols_y=6, faces=("-Y", "-X"),
    )

    # Distant North & South pedestrian overpass portals across Guangshun N St (clear Z>=5.4m over lanes!)
    for ox in (-46.6, 198.5):
        scope.box((ox, -13.4, 3.20), (2.2, 1.8, 6.40), p["ctx_ivory_trim"])
        scope.box((ox, 24.8, 3.20), (2.2, 1.8, 6.40), p["ctx_ivory_trim"])
        scope.box((ox, 5.7, 6.05), (2.0, 40.0, 1.30), p["ctx_slate"])

    # West side of Guangshun N St behind cameras (ly in [-39.5, -14.0]) for authentic glass reflections
    _build_fenestrated_block(
        scope, p, -47.5, -4.0, -39.0, -14.5, 28.0,
        p["ctx_ivory"], p["ctx_ivory_trim"], p["ctx_glass"],
        n_floors=8, n_cols_x=7, n_cols_y=4, faces=("+Y",),
    )
    _build_fenestrated_block(
        scope, p, 4.0, 56.0, -39.0, -14.5, 31.0,
        p["ctx_slate"], p["hc_portal_trim"], p["ctx_glass"],
        n_floors=9, n_cols_x=8, n_cols_y=4, faces=("+Y",),
    )
    _build_fenestrated_block(
        scope, p, 64.0, 140.0, -39.0, -14.5, 27.0,
        p["ctx_terracotta"], p["dh_tan_band"], p["ctx_glass"],
        n_floors=8, n_cols_x=8, n_cols_y=4, faces=("+Y",),
    )


def build_landmark(ir, root):
    """Entry point invoked by beijing_pack.assemble for C08 wj-huacai."""
    p = _palette(ir)
    _build_site_plinths_and_fences(root, p)
    _build_huacai_center(root, p)
    _build_donghuwan_complex_and_context(root, p)
