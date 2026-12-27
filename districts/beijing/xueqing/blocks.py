"""Xueqing Road west frontages, 22F white horizon tower & Shengxi 8 urban context.

Authored in local metric ENU coordinates relative to `origin = (-9406.4, 10702.7, 0.0)`:
  +X = East, +Y = North (along Xueqing Road toward Jianting Bridge), +Z = Up.

Strict spatial exclusions honored:
  1. Xueqing Road arterial corridor (`x in [-21.5, +22.0]`) completely clear across all `y`.
  2. Shibanfang South Road (`y in [-57.0, -38.4], x >= +12.0`) completely clear.
  3. Shengxi 8 Shopping Mall superblock (`x in [+21.8, +172.5], y in [-38.5, +88.5]`)
     completely clear for `landmark.py`.
"""

from math import pi
from random import Random

from beijing_assets.storefront import display as storefront_display


def _palette(ir):
    def make(name, color, kind="plain", rough=0.64, metal=0.0, emit=0.0):
        return ir.mat(
            "XQ_B_" + name,
            color,
            kind=kind,
            rough=rough,
            metal=metal,
            emit=emit,
        )

    p = {
        # High-rise crisp white ribs, classical tan sandstone & west masonry
        "tower_white": make("tower_white", "#e2e1da", rough=0.60),
        "tower_sub": make("tower_sub", "#cccdc6", rough=0.65),
        "podium_taupe": make("podium_taupe", "#676561", rough=0.72),
        "west_stone": make("west_stone", "#736d66", rough=0.75),
        "west_cornice": make("west_cornice", "#4c4946", rough=0.76),
        "pavilion_dark": make("pavilion_dark", "#3e4247", rough=0.70),
        "classic_tan": make("classic_tan", "#c5af8e", rough=0.66),
        "classic_tan_dk": make("classic_tan_dk", "#a89272", rough=0.70),
        "beige_slab": make("beige_slab", "#cabda6", rough=0.69),
        "granite_dark": make("granite_dark", "#4a4d51", rough=0.74),
        "granite_pad": make("granite_pad", "#9b9c97", rough=0.76),
        # Interior cavities, slabs & blinds
        "interior_dark": make("interior_dark", "#20252b", rough=0.84),
        "floor_slab": make("floor_slab", "#3a3f47", rough=0.75),
        "wood_counter": make("wood_counter", "#785a42", rough=0.62),
        "blind_warm": make("blind_warm", "#b4ad9f", rough=0.78),
        # Metals & signage
        "alloy": make("alloy", "#a5aaae", "metal", 0.33, 0.64),
        "iron_dark": make("iron_dark", "#34383e", "metal", 0.43, 0.46),
        "totem_red": make("totem_red", "#b32428", "paint", 0.34, 0.10, emit=0.14),
        "sign_navy": make("sign_navy", "#1d3f68", "paint", 0.36, 0.12),
        "sign_burgundy": make("sign_burgundy", "#82252d", "paint", 0.38, 0.10),
        "sign_teal": make("sign_teal", "#1c686e", "paint", 0.38, 0.10),
        "sign_white": make("sign_white", "#eceae2", "plain", 0.33, 0.0, emit=0.26),
        "sign_gold": make("sign_gold", "#e7bd62", "metal", 0.30, 0.50, emit=0.16),
        "cove_lamp": make("cove_lamp", "#f6e3b6", "plain", 0.34, 0.0, emit=0.88),
        # Glazing
        "shop_glass": make("shop_glass", "#8cb0b8", "glass", 0.10, 0.06),
    }
    for key, tones in (
        ("win_dark", ("#394752", "#435360", "#495966", "#33404a")),
        ("hotel_blue", ("#4e6b80", "#5b798f", "#537186", "#466275")),
    ):
        p[key] = [
            make(f"{key}_{i}", c, "facade_glass", 0.14 + 0.018 * i, 0.34)
            for i, c in enumerate(tones)
        ]
    return p


def _pane(scope, x, y, z, width, height, mat):
    """Outward vertical quad in scope XZ plane facing local -Y."""
    a, b = x - width * 0.5, x + width * 0.5
    scope.quad((a, y, z), (b, y, z), (b, y, z + height), (a, y, z + height), mat)


def _storefront_bay(bay, p, pitch, idx, label, fascia_key, *, z_base=0.15):
    """Ground-floor retail bay with clear shop_glass, recessed dark room & signage."""
    half = pitch * 0.5
    room_h = 3.86
    bay.box((0.0, 2.80, z_base + room_h * 0.5), (pitch - 0.24, 0.20, room_h), p["interior_dark"])
    bay.box((0.0, 1.50, z_base + 0.04), (pitch - 0.24, 2.60, 0.08), p["floor_slab"])
    bay.box((0.0, 0.88, z_base + room_h - 0.12), (pitch * 0.64, 0.18, 0.05), p["cove_lamp"])

    for sgn in (-1.0, 1.0):
        px = sgn * (half - 0.16)
        bay.box((px, 1.32, z_base + room_h * 0.5), (0.30, 2.85, room_h), p["granite_dark"])
        wx = sgn * (half * 0.5 + 0.38)
        ww = max(0.85, half - 1.14)
        bay.box((wx, 0.14, z_base + 0.22), (ww, 0.28, 0.44), p["granite_dark"])
        _pane(bay, wx, 0.10, z_base + 0.46, ww, 3.16, p["shop_glass"])
        storefront_display(
            bay.child((wx, 0.16, z_base + 0.04), 0.0),
            ww,
            idx * 2 + (0 if sgn < 0 else 1),
            p["iron_dark"],
            p["cove_lamp"],
            p["wood_counter"],
            (p["sign_burgundy"], p["sign_teal"], p["classic_tan"]),
        )
        _pane(bay, sgn * 0.44, 0.60, z_base + 0.04, 0.84, 2.52, p["shop_glass"])
        bay.box((sgn * 0.88, 0.34, z_base + 1.80), (0.07, 0.62, 3.60), p["iron_dark"])

    _pane(bay, 0.0, 0.10, z_base + 2.62, 1.72, 0.98, p["shop_glass"])
    bay.box((0.0, -0.06, z_base + 4.28), (pitch - 0.05, 0.32, 0.92), p["iron_dark"])
    bay.box((0.0, -0.24, z_base + 4.28), (pitch - 0.10, 0.05, 0.82), p[fascia_key])
    if label:
        bay.text_3d(
            label,
            (0.0, -0.28, z_base + 4.27),
            0.46,
            p["sign_gold" if idx % 2 else "sign_white"],
            local_yaw=0.0,
            max_width=pitch * 0.78,
            depth=0.03,
        )


def _midrise_slab(root, p, xc, yc, w, d, floors, wall_key, glass_key, *, base=0.15, step=3.35, seed=0):
    """Articulated mid-rise commercial/residential slab with recessed dark core & windows."""
    rng = Random(seed)
    h = floors * step
    blk = root.child((xc, yc, base))
    blk.box((0.0, 0.0, h * 0.5), (max(2.0, w - 0.56), max(2.0, d - 0.56), h - 0.08), p["interior_dark"])
    for fl in range(0, floors, 2):
        blk.box((0.0, 0.0, fl * step + 0.12), (max(2.2, w - 0.28), max(2.2, d - 0.28), 0.20), p["floor_slab"])

    sides = ((0.0, -d * 0.5, w), (w * 0.5, 0.0, d), (0.0, d * 0.5, w), (-w * 0.5, 0.0, d))
    for f_i, (dx, dy, sp) in enumerate(sides):
        sd = blk.child((dx, dy, 0.0), f_i * pi * 0.5)
        nc = max(3, round(sp / 3.5))
        md = sp / nc
        win_w = md * 0.58
        pw = md - win_w
        for fl in range(floors):
            zf = fl * step
            sd.box((0.0, 0.08, zf + 0.44), (sp, 0.20, 0.88), p[wall_key])
            sd.box((0.0, 0.08, zf + step - 0.28), (sp, 0.20, 0.56), p[wall_key])
            for c_i in range(nc):
                uc = (c_i + 0.5) * md - 0.5 * sp
                _pane(sd, uc, 0.15, zf + 0.88, win_w - 0.03, step - 1.44, p[glass_key][rng.randrange(4)])
                if rng.random() < 0.18:
                    _pane(sd, uc, 0.21, zf + 1.55, win_w - 0.12, step - 2.15, p["blind_warm"])
        for c_i in range(nc + 1):
            px = -0.5 * sp + (pw * 0.25 if c_i == 0 else (sp - pw * 0.25 if c_i == nc else c_i * md))
            sd.box((px, 0.09, h * 0.5), (pw * 0.5 if c_i in (0, nc) else pw, 0.18, h - 0.02), p[wall_key])
    blk.box((0.0, 0.0, h + 0.16), (w + 0.34, d + 0.34, 0.32), p["tower_sub"])
    blk.box((0.05 * w, -0.05 * d, h + 1.05), (w * 0.44, d * 0.42, 1.50), p["podium_taupe"])


def _build_west_xueqing_frontage(root, p):
    """West side of Xueqing Rd (`x <= -21.8`, `QH_01_axis` left & center-left horizon!)."""
    # West urban ground apron (`x in [-76.0, -21.8], y in [-82.0, +295.0], Z_top = +0.15 m`)
    root.box((-48.9, 106.5, 0.075), (54.2, 377.0, 0.15), p["granite_pad"])

    # -------------------------------------------------------------------------
    # 1. Foreground/Midground 4F Weathered Grey-Brown Stone Institutional Block
    #    (`x in [-52.0, -24.6], y in [-24.0, +66.0], Z = 0.15..14.95 m`, `QH_01_axis` left!)
    # -------------------------------------------------------------------------
    wb_y0, wb_y1 = -24.0, 66.0
    wb_ym, wb_span = 0.5 * (wb_y0 + wb_y1), wb_y1 - wb_y0  # +21.0, 90.0 m
    wb_h = 14.50
    root.box((-39.5, wb_ym, 0.15 + wb_h * 0.5), (24.4, wb_span - 0.4, wb_h), p["interior_dark"])
    root.box((-44.5, wb_ym, 0.15 + wb_h * 0.5), (15.0, wb_span, wb_h), p["west_stone"])

    # East-facing street wall (`x = -24.6`, facing `+X` East toward Xueqing Rd, yaw = +pi/2)
    wf = root.child((-24.6, wb_ym, 0.0), pi * 0.5)
    shops_w = (
        ("便民超市", "sign_navy"), ("药房健康", "sign_teal"), ("图文快印", "iron_dark"),
        ("清河美食城", "sign_burgundy"), ("烘焙咖啡", "west_cornice"), ("眼镜视光", "sign_navy"),
        ("通讯服务", "sign_teal"), ("书店文具", "sign_burgundy"), ("社区银行", "sign_navy"),
        ("运动生活", "iron_dark"), ("家常菜馆", "sign_burgundy"),
    )
    w_pitch = wb_span / len(shops_w)
    for i, (nm, fk) in enumerate(shops_w):
        u = (i + 0.5) * w_pitch - 0.5 * wb_span
        _storefront_bay(wf.child((u, 0.0, 0.0)), p, w_pitch, i, nm, fk)
        # Upper 3 stories (`Z = 5.15..14.60 m`) with recessed windows, floor slabs, mullions & sills
        wf.box((u - 0.5 * w_pitch, 0.08, 9.88), (0.88, 0.24, 9.45), p["west_stone"])
        for fl in range(3):
            zb = 5.15 + fl * 3.15
            wf.box((u, 0.08, zb + 0.38), (w_pitch - 0.84, 0.22, 0.76), p["west_stone"])
            wf.box((u, 0.08, zb + 2.98), (w_pitch - 0.84, 0.22, 0.34), p["west_stone"])
            wf.box((u, 1.25, zb + 0.12), (w_pitch - 0.90, 2.10, 0.20), p["floor_slab"])
            for sub in (-0.24, 0.24):
                ux_w = u + sub * w_pitch
                ww_s = w_pitch * 0.36
                _pane(wf, ux_w, 0.18, zb + 0.78, ww_s, 2.04, p["win_dark"][(i + fl) % 4])
                wf.box((ux_w, 0.07, zb + 0.75), (ww_s + 0.10, 0.20, 0.07), p["tower_sub"])
                wf.box((ux_w, 0.14, zb + 1.80), (0.06, 0.10, 2.04), p["iron_dark"])
                wf.box((ux_w, 0.14, zb + 2.15), (ww_s, 0.09, 0.055), p["iron_dark"])
    # Prominent overhanging dark cornice along roof (`Z = 14.60..15.05 m`, `QH_01_axis` left!)
    wf.box((0.0, -0.22, 14.82), (wb_span + 0.6, 0.72, 0.44), p["west_cornice"])

    # -------------------------------------------------------------------------
    # 2. Mid-North 2-3F Dark-Grey Courtyard Dining Pavilion (`云尊府`) & Red Sign Totem
    #    (`x in [-48.0, -22.5], y in [+72.0, +118.0]`, `QH_01_axis` center-left!)
    # -------------------------------------------------------------------------
    pv_ym, pv_span = 95.0, 44.0
    root.box((-35.5, pv_ym, 5.15), (24.5, pv_span, 10.0), p["pavilion_dark"])
    pf = root.child((-23.2, pv_ym, 0.0), pi * 0.5)
    pf.box((0.0, -0.25, 10.25), (pv_span + 0.8, 0.85, 0.42), p["west_cornice"])
    pf.box((0.0, -0.18, 5.25), (pv_span + 0.5, 0.55, 0.30), p["alloy"])
    for k in range(7):
        uk = (k - 3.0) * 6.0
        _pane(pf, uk, 0.10, 0.65, 4.6, 3.85, p["shop_glass"])
        _pane(pf, uk, 0.10, 5.65, 4.4, 3.60, p["win_dark"][k % 4])
        pf.box((uk, 1.2, 3.95), (3.8, 0.3, 0.08), p["cove_lamp"])
    pf.text_3d("云尊府  ·  云南蒸汽石锅鱼", (0.0, -0.48, 5.28), 0.62, p["sign_gold"], local_yaw=0.0, max_width=19.5)

    # Signature Vertical Crimson-Red Sign Totem at `(x = -22.25, y = +116.0, Z = 0.15..9.8 m)`!
    # Projects right below the left flank of the 22F white tower in `QH_01_axis` (`40.7%` X)!
    tx_t, ty_t = -22.25, 116.0
    root.box((tx_t, ty_t, 0.45), (0.86, 0.96, 0.60), p["granite_dark"])
    root.box((tx_t, ty_t, 5.15), (0.64, 0.78, 8.90), p["totem_red"])
    root.box((tx_t, ty_t, 9.72), (0.80, 0.94, 0.24), p["sign_gold"])
    for idx_ch, ch in enumerate("云尊府食府"):
        zc = 8.45 - idx_ch * 1.42
        root.text_3d(ch, (tx_t, ty_t - 0.42, zc), 0.56, p["sign_gold"], local_yaw=0.0, max_width=0.58, depth=0.03)
        root.text_3d(ch, (tx_t + 0.35, ty_t, zc), 0.56, p["sign_gold"], local_yaw=pi * 0.5, max_width=0.62, depth=0.03)

    # 5F Beige Commercial Blocks north of dining pavilion (`y in [+126.0, +232.0]`)
    _midrise_slab(root, p, -40.0, 152.0, 28.0, 48.0, 5, "beige_slab", "win_dark", step=3.35, seed=801)
    _midrise_slab(root, p, -40.0, 208.0, 28.0, 46.0, 5, "beige_slab", "win_dark", step=3.30, seed=803)
    # South-west context block (`y in [-76.0, -32.0]`)
    _midrise_slab(root, p, -40.0, -54.0, 30.0, 40.0, 5, "beige_slab", "win_dark", step=3.30, seed=802)

    # -------------------------------------------------------------------------
    # 3. Signature North-Center-Left 15-Story White Vertical-Ribbed High-Rise Tower
    #    Triangulated to `y in [+266.0, +288.0], x in [-47.8, -22.2]` (`Z_top = 47.2 m`)
    #    so its screen width (`40.5%..45.6%` X) and height (`37.5%` Y) lock onto `QH_01_axis`!
    # -------------------------------------------------------------------------
    # 5F Horizontal Dark-Grey Roofed Podium Slab directly in front of the white tower (`y in [+242, +263]`)
    _midrise_slab(root, p, -35.0, 252.5, 25.4, 20.0, 5, "podium_taupe", "win_dark", step=3.35, seed=805)

    tw_x0, tw_x1 = -47.8, -22.2
    tw_y0, tw_y1 = 266.0, 288.0
    tw_xm, tw_w = 0.5 * (tw_x0 + tw_x1), tw_x1 - tw_x0  # -35.0, 25.6 m
    tw_ym, tw_d = 0.5 * (tw_y0 + tw_y1), tw_y1 - tw_y0  # +277.0, 22.0 m
    tw_fl = 15
    tw_st = 2.95
    tw_h = tw_fl * tw_st  # 44.25 m

    root.box((tw_xm, tw_ym, 0.15 + tw_h * 0.5), (tw_w - 0.70, tw_d - 0.70, tw_h - 0.10), p["interior_dark"])
    # Articulate all 4 faces with 6 residential vertical white pilaster/balcony bays (`QH_01_axis`!)
    t_faces = (
        (tw_xm, tw_y0, tw_w, 0.0),         # South face directly toward `Main`!
        (tw_x1, tw_ym, tw_d, pi * 0.5),    # East face toward Xueqing Road!
        (tw_xm, tw_y1, tw_w, pi),
        (tw_x0, tw_ym, tw_d, -pi * 0.5),
    )
    for fx, fy, fsp, fyaw in t_faces:
        tsd = root.child((fx, fy, 0.0), fyaw)
        n_b = 6
        bm = fsp / n_b
        for b_i in range(n_b + 1):
            ur = -0.5 * fsp + b_i * bm
            rw = 0.92 if b_i in (0, n_b, 2, 4) else 0.58
            tsd.box((ur, -0.12, 0.15 + tw_h * 0.5), (rw, 0.48, tw_h), p["tower_white"])
        for b_i in range(n_b):
            uc = (b_i + 0.5) * bm - 0.5 * fsp
            is_recess = b_i in (2, 3)
            y_rec = 0.24 if is_recess else 0.06
            for fl in range(tw_fl):
                zb = 0.15 + fl * tw_st
                tsd.box((uc, y_rec, zb + 0.42), (bm - 0.54, 0.22, 0.84), p["tower_white" if not is_recess else "tower_sub"])
                _pane(tsd, uc, y_rec + 0.14, zb + 0.86, bm - 0.72, tw_st - 1.06, p["win_dark"][(b_i + fl) % 4])
                tsd.box((uc, y_rec + 0.10, zb + 1.85), (0.08, 0.10, tw_st - 1.06), p["tower_sub"])
    # Roof parapet & centered stepped mechanical crown (`QH_01_axis` silhouette!)
    root.box((tw_xm, tw_ym, 0.15 + tw_h + 0.24), (tw_w + 0.40, tw_d + 0.40, 0.48), p["tower_white"])
    root.box((tw_xm, tw_ym - 1.2, 0.15 + tw_h + 1.55), (11.5, 8.6, 2.25), p["tower_white"])
    root.box((tw_xm, tw_ym - 1.2, 0.15 + tw_h + 2.78), (12.0, 9.1, 0.20), p["tower_sub"])

    # Lower 12F secondary wing peeking behind NE flank (`y in [+281, +296.5], x in [-31.0, -21.9]`)
    _midrise_slab(root, p, -26.5, 288.5, 9.0, 15.0, 12, "tower_sub", "win_dark", step=2.92, seed=808)


def _build_east_and_south_context(root, p):
    """East north continuation, classical tan neighbor of Shengxi 8 & south closure blocks."""
    # -------------------------------------------------------------------------
    # 1. Far-Right Neighbor of Shengxi 8 in `QH_01_facade`:
    #    5F Warm Tan Classical Pilastered/Colonnaded Commercial Annex (`x in [+173.4, +201.4], y in [-19.4, +24.6]`)
    # -------------------------------------------------------------------------
    cx0, cx1 = 173.4, 201.4
    cy0, cy1 = -19.4, 24.6
    cxm, cw = 0.5 * (cx0 + cx1), cx1 - cx0  # +187.4, 28.0 m
    cym, cd = 0.5 * (cy0 + cy1), cy1 - cy0  # +2.6, 44.0 m
    ch = 18.20

    root.box((cxm, cym, 0.15 + ch * 0.5), (cw - 0.6, cd - 0.6, ch - 0.1), p["interior_dark"])
    root.box((cxm, cym + 1.5, 0.15 + ch * 0.5), (cw - 0.3, cd - 3.2, ch), p["classic_tan"])

    # South & West classical pilastered elevations (`QH_01_facade` far-right edge!)
    for fx, fy, fsp, fyaw in ((cxm, cy0, cw, 0.0), (cx0, cym, cd, -pi * 0.5)):
        cs = root.child((fx, fy, 0.0), fyaw)
        cs.box((0.0, 0.10, 2.25), (fsp, 0.28, 4.20), p["classic_tan_dk"])
        n_col = max(5, round(fsp / 3.5))
        cm = fsp / n_col
        for k in range(n_col + 1):
            uk = -0.5 * fsp + k * cm
            # Tall classical half-round/fluted stone columns spanning 2F-4F (`Z = 4.35..15.6 m`)
            cs.cylinder((uk, -0.08, 4.35), (uk, -0.08, 15.55), 0.34, p["classic_tan"], 12)
            cs.box((uk, -0.08, 15.68), (0.86, 0.44, 0.28), p["classic_tan"])
        for k in range(n_col):
            uc = (k + 0.5) * cm - 0.5 * fsp
            _pane(cs, uc, 0.12, 0.65, cm - 0.85, 3.10, p["shop_glass"])
            for fl in range(3):
                zb = 4.55 + fl * 3.65
                cs.box((uc, 0.12, zb + 0.35), (cm - 0.65, 0.24, 0.70), p["classic_tan_dk"])
                _pane(cs, uc, 0.22, zb + 0.72, cm - 0.88, 2.65, p["win_dark"][(k + fl) % 4])
        # Classical molded entablature frieze & bold projecting cornice (`Z = 15.8..18.35 m`)
        cs.box((0.0, 0.02, 16.55), (fsp + 0.2, 0.36, 1.45), p["classic_tan"])
        cs.box((0.0, -0.26, 17.55), (fsp + 0.8, 0.82, 0.52), p["classic_tan_dk"])
        cs.box((0.0, -0.10, 18.08), (fsp + 0.4, 0.48, 0.48), p["classic_tan"])

    # -------------------------------------------------------------------------
    # 2. East Side North of Shengxi 8 (`x in [+26.5, +88.0], y in [+91.5, +198.0]`)
    #    Strictly north of `y = +88.5` (`landmark.py` boundary)!
    # -------------------------------------------------------------------------
    root.box((58.0, 148.0, 0.075), (66.0, 116.0, 0.15), p["granite_pad"])
    _midrise_slab(root, p, 46.0, 116.0, 36.0, 44.0, 7, "beige_slab", "hotel_blue", step=3.65, seed=821)
    _midrise_slab(root, p, 48.0, 170.0, 38.0, 46.0, 8, "tower_sub", "hotel_blue", step=3.60, seed=822)

    # -------------------------------------------------------------------------
    # 3. South of Shibanfang South Road (`x in [+26.0, +186.0], y in [-89.0, -58.0]`)
    #    Strictly south of `y = -57.0` behind `Facade` camera for realistic glass reflections!
    # -------------------------------------------------------------------------
    root.box((106.0, -74.0, 0.075), (168.0, 33.0, 0.15), p["granite_pad"])
    _midrise_slab(root, p, 54.0, -73.0, 46.0, 26.0, 6, "beige_slab", "win_dark", step=3.35, seed=831)
    _midrise_slab(root, p, 110.0, -73.5, 50.0, 26.0, 7, "tower_sub", "hotel_blue", step=3.35, seed=832)
    _midrise_slab(root, p, 164.0, -73.0, 42.0, 26.0, 6, "classic_tan", "win_dark", step=3.35, seed=833)


def build_blocks(ir, root):
    """Assemble Xueqing Road west frontages, 22F white tower & Shengxi 8 urban context."""
    p = _palette(ir)
    _build_west_xueqing_frontage(root, p)
    _build_east_and_south_context(root, p)
