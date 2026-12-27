"""Shengxi 8 / Xinchenli Shopping Center (圣熙8号购物中心 · 新辰里) & South Forecourt Plaza (A07 xueqing).

Local ENU coordinate contract (`origin = (-9406.4, 10702.7, 0.0)`, `rotation_deg = 0.0`):
  +X = East, +Y = North (up Xueqing Rd), +Z = Up.
  All geometry in this module stays strictly inside x in [+22.0, +172.0], y in [-38.4, +88.0].
  Views served:
    - Main / Offset at (0,0) looking North up Xueqing Rd past the 98.5m West elevation (x = +25.5)
    - Facade at (+106.9, -50.6) looking North at the 141m South elevation (y = -18.5)
"""

from math import pi
from random import Random


def _rooftop_truss_run(root, x0, x1, y_front, z0, z1, step, mats, along_y=False):
    """Open galvanized-silver 3D steel space-frame rooftop billboard/screen truss."""
    span = (x1 - x0)
    n = max(2, int(round(span / step)))
    ds = span / n
    depth = 1.35
    if not along_y:
        for k in range(n + 1):
            xk = x0 + k * ds
            root.beam((xk, y_front, z0), (xk, y_front, z1), 0.11, 0.11, mats["truss_silver"])
            if k % 2 == 0:
                root.beam((xk, y_front, z1 - 0.15), (xk, y_front + depth, z0), 0.085, 0.085, mats["truss_dark"])
                root.beam((xk, y_front, z0 + 0.15), (xk, y_front + depth, z0 + 0.15), 0.08, 0.08, mats["truss_dark"])
            # Fine vertical screen slats inside each truss bay
            if k < n:
                for sub in (0.25, 0.50, 0.75):
                    xs = xk + sub * ds
                    root.box((xs, y_front + 0.06, 0.5 * (z0 + z1)), (0.035, 0.04, z1 - z0 - 0.12), mats["truss_silver"])
        for zr in (z0 + 0.12, z0 + 0.38 * (z1 - z0), z0 + 0.70 * (z1 - z0), z1 - 0.08):
            root.beam((x0, y_front, zr), (x1, y_front, zr), 0.09, 0.09, mats["truss_silver"])
    else:
        # Along West facade (x_front = y_front arg, running y from x0 to x1)
        xf = y_front
        for k in range(n + 1):
            yk = x0 + k * ds
            root.beam((xf, yk, z0), (xf, yk, z1), 0.11, 0.11, mats["truss_silver"])
            if k % 2 == 0:
                root.beam((xf, yk, z1 - 0.15), (xf + depth, yk, z0), 0.085, 0.085, mats["truss_dark"])
            if k < n:
                for sub in (0.33, 0.67):
                    ys = yk + sub * ds
                    root.box((xf + 0.06, ys, 0.5 * (z0 + z1)), (0.04, 0.04, z1 - z0 - 0.12), mats["truss_silver"])
        for zr in (z0 + 0.12, 0.5 * (z0 + z1), z1 - 0.08):
            root.beam((xf, x0, zr), (xf, x1, zr), 0.09, 0.09, mats["truss_silver"])


def _south_shopfront_bay(root, x0, x1, y_wall, fascia_mat, label, txt_mat, mats):
    """Human-scale 1F retail shopfront (Z = 0.16..4.35m) contrasting with 14.9m upper stone wall."""
    cx = 0.5 * (x0 + x1)
    w = x1 - x0
    # Dividing stone/charcoal piers
    root.box((x0 + 0.22, y_wall + 0.20, 2.25), (0.44, 0.52, 4.18), mats["charcoal"])
    # Fascia signboard band (Z = 3.35..4.32m)
    root.box((cx, y_wall + 0.04, 3.83), (w - 0.36, 0.24, 0.96), fascia_mat)
    if label:
        # local_yaw = 0.0 faces South (-Y) cleanly without mirroring!
        root.text_3d(
            label,
            (cx, y_wall - 0.09, 3.82),
            0.44,
            txt_mat,
            local_yaw=0.0,
            max_width=w * 0.78,
            bold=True,
            depth=0.035,
        )
    # Recessed clear-glass storefront showcase & doors (Z = 0.16..3.34m) + lit retail interior
    root.box((cx, y_wall + 0.52, 1.75), (w - 0.48, 0.08, 3.16), mats["clear_glass"])
    root.box((cx, y_wall + 1.85, 3.18), (w - 1.10, 1.40, 0.06), mats["warm_led"])
    root.box((cx, y_wall + 2.35, 1.10), (w - 1.30, 0.75, 1.80), mats["retail_back"])
    # Mullion doorframe bars
    for dm in (-0.22 * w, 0.0, 0.22 * w):
        root.box((cx + dm, y_wall + 0.48, 1.75), (0.07, 0.10, 3.16), mats["silver_trim"])


def _build_south_forecourt(root, mats):
    """South forecourt plaza (x in [23.0, 170.0], y in [-38.2, -18.45], Z_top = +0.16m)."""
    px0, px1 = 23.0, 170.0
    py0, py1 = -38.20, -18.45
    pcx, pcy = 0.5 * (px0 + px1), 0.5 * (py0 + py1)
    pdx, pdy = px1 - px0, py1 - py0

    root.box((pcx, pcy, 0.06), (pdx, pdy, 0.20), mats["plaza_grey"])
    # Darker granite pedestrian walkway bands & transverse plaza grid
    for yb in (-37.70, -29.2, -21.2):
        root.box((pcx, yb, 0.1615), (pdx - 0.8, 0.95, 0.003), mats["plaza_dark"])
    for xb in range(30, 168, 12):
        root.box((float(xb), pcy, 0.1615), (0.75, pdy - 0.5, 0.003), mats["plaza_dark"])
    # Wide central red-grey granite ceremonial entry carpet leading to Xinchenli south portal
    root.box((107.2, -28.0, 0.162), (16.5, 18.8, 0.0035), mats["plaza_dark"])

    # White parking stall lines (+2.5mm proud, aligned with corridor.py parking rows)
    for sx in range(36, 163, 3):
        if 100 <= sx <= 115:
            continue
        root.box((float(sx), -32.2, 0.1622), (0.11, 4.6, 0.003), mats["stall_white"])
        root.box((float(sx), -25.0, 0.1622), (0.11, 4.6, 0.003), mats["stall_white"])

    # 1. Classical cream-stone rectangular ventilation plinth box (QH_01_facade bottom-left!)
    vx, vy = 56.5, -36.45
    root.box((vx, vy, 0.26), (3.65, 2.05, 0.20), mats["plaza_dark"])
    root.box((vx, vy, 1.00), (3.32, 1.76, 1.30), mats["stone_cream_dk"])
    root.box((vx, vy, 1.71), (3.74, 2.16, 0.14), mats["stone_cream"])
    for ox in (-0.82, 0.82):
        root.box((vx + ox, vy - 0.89, 1.00), (1.12, 0.04, 0.82), mats["stone_seam"])

    # 2. Warm terracotta-red promotional display booth cube (QH_01_facade left-center behind taxi!)
    bx, by = 77.2, -36.25
    root.box((bx, by, 1.44), (2.75, 2.15, 2.56), mats["promo_red"])
    root.box((bx, by, 2.76), (2.92, 2.30, 0.12), mats["charcoal"])
    root.box((bx, by - 1.09, 1.46), (1.95, 0.04, 1.65), mats["brand_orange"])

    # 3. Dark-framed glass underpass/elevator pavilion & blue 'P' parking sign (QH_01_facade right-center!)
    gx, gy = 128.0, -36.15
    root.box((gx, gy, 1.68), (3.10, 2.25, 3.04), mats["clear_glass"])
    root.box((gx, gy, 3.24), (3.36, 2.48, 0.14), mats["charcoal"])
    for cx_p in (-1.50, 0.0, 1.50):
        root.box((gx + cx_p, gy - 1.12, 1.68), (0.10, 0.10, 3.04), mats["charcoal"])
    # Blue circular/rectangular 'P' parking guide totem at (133.5, -36.3)
    root.cylinder((133.5, -36.3, 0.16), (133.5, -36.3, 2.75), 0.055, mats["silver_trim"], 8)
    root.box((133.5, -36.3, 2.95), (0.68, 0.08, 0.82), mats["parking_blue"])
    root.text_3d("P", (133.5, -36.36, 2.98), 0.46, mats["sign_white"], local_yaw=0.0, bold=True, depth=0.02)


def build_landmark(ir, root):
    """Build Shengxi 8 / Xinchenli Shopping Mall superblock & South Forecourt Plaza."""
    mats = {
        "stone_cream": ir.mat("XQ_L_CreamStone", "#e2dacb", kind="plain", rough=0.68, metal=0.0),
        "stone_cream_lt": ir.mat("XQ_L_CreamStoneLt", "#e7e0d2", kind="plain", rough=0.66, metal=0.0),
        "stone_cream_dk": ir.mat("XQ_L_CreamStoneDk", "#d6cdbc", kind="plain", rough=0.72, metal=0.0),
        "stone_seam": ir.mat("XQ_L_StoneSeam", "#b3aa99", kind="plain", rough=0.78, metal=0.0),
        "plaza_grey": ir.mat("XQ_L_PlazaGrey", "#9c9d99", kind="plain", rough=0.76, metal=0.0),
        "plaza_dark": ir.mat("XQ_L_PlazaBand", "#787a77", kind="plain", rough=0.78, metal=0.0),
        "stall_white": ir.mat("XQ_L_StallLine", "#dad8d0", kind="plain", rough=0.62, metal=0.0),
        "charcoal": ir.mat("XQ_L_Charcoal", "#282c31", kind="metal", rough=0.40, metal=0.38),
        "led_matrix": ir.mat("XQ_L_LEDMatrix", "#3c3b38", kind="plain", rough=0.34, metal=0.14),
        "truss_silver": ir.mat("XQ_L_TrussSilver", "#bcc3c9", kind="metal", rough=0.32, metal=0.64),
        "truss_dark": ir.mat("XQ_L_TrussDark", "#6e767e", kind="metal", rough=0.44, metal=0.48),
        "silver_trim": ir.mat("XQ_L_SilverTrim", "#aeb5bc", kind="metal", rough=0.30, metal=0.66),
        "clear_glass": ir.mat("XQ_L_ShopGlass", "#748f99", kind="glass", rough=0.08, metal=0.08),
        "retail_back": ir.mat("XQ_L_RetailInterior", "#24282e", kind="plain", rough=0.72, metal=0.03),
        "warm_led": ir.mat("XQ_L_InteriorLED", "#efe2c6", kind="plain", rough=0.32, emit=0.52),
        # Brand fascias, rooftop channel letters & festive pink mural
        "roof_letter": ir.mat("XQ_L_RoofLetter", "#cfd6dc", kind="paint", rough=0.28, metal=0.24),
        "xinchen_red": ir.mat("XQ_L_XinchenCrimson", "#bd2b4c", kind="paint", rough=0.30, metal=0.08),
        "brand_red": ir.mat("XQ_L_BrandRed", "#c42927", kind="paint", rough=0.30, metal=0.08),
        "brand_orange": ir.mat("XQ_L_BrandOrange", "#dc6a26", kind="paint", rough=0.32, metal=0.08),
        "promo_red": ir.mat("XQ_L_PromoBooth", "#b94938", kind="paint", rough=0.44, metal=0.04),
        "mural_pink": ir.mat("XQ_L_MuralPink", "#e38da3", kind="paint", rough=0.36, metal=0.04, emit=0.14),
        "mural_coral": ir.mat("XQ_L_MuralCoral", "#d66882", kind="paint", rough=0.36, metal=0.04, emit=0.12),
        "mural_white": ir.mat("XQ_L_MuralWhite", "#ebe8e4", kind="paint", rough=0.34, metal=0.04, emit=0.16),
        "sign_white": ir.mat("XQ_L_SignWhite", "#eae9e3", kind="paint", rough=0.28, metal=0.06),
        "parking_blue": ir.mat("XQ_L_ParkingBlue", "#1e5698", kind="paint", rough=0.32, metal=0.08),
        "oppo_green": ir.mat("XQ_L_OppoGreen", "#1f6e4a", kind="paint", rough=0.32, metal=0.08),
    }

    _build_south_forecourt(root, mats)

    # =========================================================================
    # SHENGXI 8 SHOPPING CENTER MAIN MASS (x in [25.5, 166.5], y in [-18.5, +80.0])
    # =========================================================================
    mx0, mx1 = 25.50, 166.50
    my0, my1 = -18.50, 80.00
    z_1f = 4.35
    z_wall = 19.25

    # Core upper stone-wall backing block (Z = z_1f..z_wall, leaving 1F glass arcade open!)
    root.box((0.5 * (mx0 + mx1), 0.5 * (my0 + my1), 0.5 * (z_1f + z_wall)), (mx1 - mx0 - 0.06, my1 - my0 - 0.06, z_wall - z_1f), mats["stone_seam"])
    # 1F dark interior retail hall perimeter backing (Z = 0.16..4.35m, recessed 0.85m behind glass)
    root.box((0.5 * (mx0 + mx1), 0.5 * (my0 + my1), 2.25), (mx1 - mx0 - 1.70, my1 - my0 - 1.70, 4.16), mats["retail_back"])

    rng = Random(808)
    stone_tones = (mats["stone_cream"], mats["stone_cream_lt"], mats["stone_cream"], mats["stone_cream_dk"])

    # -------------------------------------------------------------------------
    # A. SOUTH MAIN ELEVATION (141m wide: SW [25.5..90.0], Center [90.0..124.5], SE [124.5..166.5])
    # -------------------------------------------------------------------------
    # 1. South-West Section (x in [25.5, 90.0], y = -18.5, Z = 4.35..19.25m)
    sw_cols = 20
    sw_rows = 9
    sw_dx = (90.0 - 25.5) / sw_cols
    sw_dz = (z_wall - z_1f) / sw_rows
    for ci in range(sw_cols):
        xc = 25.5 + (ci + 0.5) * sw_dx
        for ri in range(sw_rows):
            zc = z_1f + (ri + 0.5) * sw_dz
            root.box((xc, my0 - 0.02, zc), (sw_dx - 0.035, 0.08, sw_dz - 0.032), stone_tones[(ci + ri + rng.randrange(2)) % 4])
    root.box((57.75, my0 - 0.10, z_wall - 0.12), (64.6, 0.24, 0.26), mats["stone_cream_dk"])

    # Large dark-framed rectangular outdoor LED video screen (x in [33.5, 53.5], Z = 8.4..15.4m)
    root.box((43.5, my0 - 0.22, 11.90), (20.4, 0.42, 7.20), mats["charcoal"])
    root.box((43.5, my0 - 0.45, 11.90), (19.3, 0.08, 6.35), mats["led_matrix"])
    # Pinwheel mall logo & red/orange '新辰里 · 圣熙8号' letters above LED screen (Z = 16.65m)
    root.cylinder((34.8, my0 - 0.04, 16.65), (34.8, my0 - 0.16, 16.65), 0.62, mats["brand_orange"], 12)
    root.text_3d(
        "新辰里 · 圣熙8号",
        (44.2, my0 - 0.10, 16.65),
        0.96,
        mats["brand_orange"],
        local_yaw=0.0,
        max_width=15.6,
        bold=True,
        depth=0.08,
    )

    # SW Rooftop silver steel space-frame truss & giant '圣熙8号购物中心' channel letters (Z = 19.25..22.9m)
    _rooftop_truss_run(root, 26.2, 90.0, my0 + 0.12, z_wall, 22.90, 2.45, mats)
    root.text_3d(
        "圣熙 8 号 购 物 中 心",
        (46.5, my0 - 0.02, 21.05),
        2.15,
        mats["roof_letter"],
        local_yaw=0.0,
        max_width=33.5,
        bold=True,
        depth=0.16,
    )

    # 2. South-Center Slightly Projecting Portal Section (x in [90.0, 124.5], y = -19.20, Z = 4.35..19.45m)
    yc_port = -19.20
    root.box((107.25, -18.85, 0.5 * (z_1f + 19.45)), (34.5, 0.72, 19.45 - z_1f), mats["stone_seam"])
    ct_cols = 11
    ct_rows = 9
    ct_dx = 34.5 / ct_cols
    ct_dz = (19.45 - z_1f) / ct_rows
    for ci in range(ct_cols):
        xc = 90.0 + (ci + 0.5) * ct_dx
        for ri in range(ct_rows):
            zc = z_1f + (ri + 0.5) * ct_dz
            root.box((xc, yc_port - 0.02, zc), (ct_dx - 0.035, 0.08, ct_dz - 0.032), stone_tones[(ci + 2 * ri) % 4])
    root.box((107.25, yc_port - 0.10, 19.34), (34.7, 0.24, 0.24), mats["stone_cream_dk"])

    # Framed festive rose-pink & white geometric lightbox mural (x in [94.0, 120.5], Z = 6.55..13.85m)
    root.box((107.25, yc_port - 0.12, 10.20), (26.8, 0.22, 7.46), mats["stone_cream_dk"])
    root.box((107.25, yc_port - 0.25, 10.20), (25.8, 0.06, 6.76), mats["mural_pink"])
    # Geometric white/coral festive arches & medallions across the 8 mural panels
    for mp_i in range(8):
        xm_p = 94.35 + (mp_i + 0.5) * (25.8 / 8.0)
        root.box((xm_p + 0.5 * (25.8 / 8.0), yc_port - 0.29, 10.20), (0.06, 0.04, 6.76), mats["silver_trim"])
        if mp_i in (1, 6):
            root.box((xm_p, yc_port - 0.29, 9.8), (2.2, 0.03, 4.8), mats["mural_white"])
        if mp_i in (2, 5):
            root.cylinder((xm_p, yc_port - 0.26, 10.4), (xm_p, yc_port - 0.31, 10.4), 1.45, mats["mural_coral"], 16)
    root.cylinder((107.25, yc_port - 0.27, 10.30), (107.25, yc_port - 0.33, 10.30), 2.55, mats["mural_white"], 22)
    root.text_3d(
        "新辰里",
        (107.25, yc_port - 0.35, 10.35),
        1.25,
        mats["mural_coral"],
        local_yaw=0.0,
        max_width=4.4,
        bold=True,
        depth=0.04,
    )
    _rooftop_truss_run(root, 90.0, 124.5, yc_port + 0.12, 19.45, 22.65, 2.30, mats)

    # 3. South-East Section (x in [124.5, 166.5], y = -18.5, Z = 4.35..19.25m)
    se_cols = 13
    se_dx = (166.5 - 124.5) / se_cols
    for ci in range(se_cols):
        xc = 124.5 + (ci + 0.5) * se_dx
        for ri in range(sw_rows):
            zc = z_1f + (ri + 0.5) * sw_dz
            root.box((xc, my0 - 0.02, zc), (se_dx - 0.035, 0.08, sw_dz - 0.032), stone_tones[(ci + ri) % 4])
    # Vertical expansion-joint pilasters casting crisp vertical lines on SE sunlit wall
    for x_exp in (134.8, 145.2, 155.8):
        root.box((x_exp, my0 - 0.08, 0.5 * (z_1f + z_wall)), (0.28, 0.18, z_wall - z_1f), mats["stone_seam"])
    root.box((145.5, my0 - 0.10, z_wall - 0.12), (42.1, 0.24, 0.26), mats["stone_cream_dk"])

    # 3 Tall slender white flagpoles in front of SE wall (x in (140, 143, 146), y = -20.6, Z = 0.16..18.5m)
    root.box((143.0, -20.6, 0.34), (7.6, 0.95, 0.36), mats["stone_cream_dk"])
    for fx in (140.0, 143.0, 146.0):
        root.cylinder((fx, -20.6, 0.52), (fx, -20.6, 18.55), 0.078, mats["sign_white"], 10, r2=0.036)
        root.cylinder((fx, -20.6, 18.55), (fx, -20.6, 18.68), 0.055, mats["silver_trim"], 8)

    # SE Rooftop silver steel space-frame truss & '美廉美超市' channel letters (Z = 19.25..22.55m)
    _rooftop_truss_run(root, 124.5, 165.8, my0 + 0.12, z_wall, 22.55, 2.45, mats)
    root.text_3d(
        "美 廉 美 超 市",
        (153.5, my0 - 0.02, 20.92),
        1.95,
        mats["roof_letter"],
        local_yaw=0.0,
        max_width=19.5,
        bold=True,
        depth=0.15,
    )

    # 4. Continuous 141m South 1F Retail Storefront Ribbon (Z = 0.16..4.35m, left-to-right per QH_01_facade!)
    south_shops = (
        (25.7, 34.5, my0, mats["sign_white"], "数码生活", mats["charcoal"]),
        (34.5, 42.5, my0, mats["silver_trim"], "运动潮牌", mats["charcoal"]),
        (42.5, 52.0, my0, mats["sign_white"], "OPPO", mats["oppo_green"]),
        (52.0, 65.5, my0, mats["charcoal"], "HONOR 荣耀", mats["sign_white"]),
        (65.5, 78.5, my0, mats["sign_white"], "潮流服饰", mats["charcoal"]),
        (78.5, 90.0, my0, mats["stone_cream_dk"], "黄金珠宝", mats["brand_red"]),
        (90.0, 102.2, yc_port, mats["sign_white"], "好利来 烘焙", mats["brand_red"]),
        (113.8, 124.5, yc_port, mats["silver_trim"], "HUAWEI 华为", mats["brand_red"]),
        (124.5, 134.8, my0, mats["brand_orange"], "呷哺呷哺", mats["sign_white"]),
        (134.8, 145.2, my0, mats["charcoal"], "精品咖啡 烘焙", mats["sign_white"]),
        (145.2, 152.5, my0, mats["silver_trim"], "宝岛眼镜", mats["parking_blue"]),
        (152.5, 160.8, my0, mats["brand_red"], "美廉美超市", mats["sign_white"]),
        (160.8, 166.3, my0, mats["brand_orange"], "茶百道 鲜果", mats["sign_white"]),
    )
    for sx0, sx1, sy_w, f_mat, lbl, t_mat in south_shops:
        _south_shopfront_bay(root, sx0, sx1, sy_w, f_mat, lbl, t_mat, mats)

    # Central Main Entrance Projecting Crimson-Pink Marquee Canopy ('新辰里', x in [102.2, 113.8])
    root.box((108.0, yc_port - 1.15, 4.18), (11.6, 2.55, 0.72), mats["xinchen_red"])
    root.box((108.0, yc_port - 1.15, 3.80), (11.2, 2.35, 0.06), mats["warm_led"])
    root.text_3d(
        "新辰里  XINCHENLI",
        (108.0, yc_port - 2.46, 4.18),
        0.52,
        mats["sign_white"],
        local_yaw=0.0,
        max_width=9.6,
        bold=True,
        depth=0.04,
    )
    root.box((108.0, yc_port + 0.35, 1.98), (10.8, 0.12, 3.62), mats["clear_glass"])
    # Sloped red-and-white striped cafe awning over left portal bay (x in [90.4, 101.8])
    root.beam((96.1, yc_port - 0.05, 4.32), (96.1, yc_port - 1.15, 3.72), 11.0, 0.09, mats["mural_coral"])
    # Blue mall directory board standing in front of central entrance (112.5, -22.2)
    root.box((112.5, -22.2, 1.55), (2.45, 0.18, 1.75), mats["parking_blue"])

    # -------------------------------------------------------------------------
    # B. WEST AVENUE ELEVATION along Xueqing Road (x = +25.5, y in [-18.5, +80.0])
    # -------------------------------------------------------------------------
    w_cols = 28
    w_dy = (my1 - my0) / w_cols
    for cj in range(w_cols):
        yc_w = my0 + (cj + 0.5) * w_dy
        for ri in range(sw_rows):
            zc_w = z_1f + (ri + 0.5) * sw_dz
            root.box((mx0 - 0.02, yc_w, zc_w), (0.08, w_dy - 0.035, sw_dz - 0.032), stone_tones[(cj + ri) % 4])
    root.box((mx0 - 0.10, 0.5 * (my0 + my1), z_wall - 0.12), (0.24, my1 - my0 + 0.2, 0.26), mats["stone_cream_dk"])

    # Continuous West Rooftop Silver Lattice Crown (visible above spring willow branches in QH_01_axis!)
    _rooftop_truss_run(root, my0 + 0.4, my1 - 0.4, mx0 + 0.12, z_wall, 22.65, 2.55, mats, along_y=True)

    # West 1F Retail Arcade Shopfronts (facing -X West toward Xueqing Rd, local_yaw = -pi/2!)
    west_fascias = (
        mats["xinchen_red"],
        mats["charcoal"],
        mats["brand_orange"],
        mats["sign_white"],
        mats["brand_red"],
        mats["silver_trim"],
    )
    west_labels = ("肯德基 KFC", "星巴克咖啡", "圣熙8号 西门", "优衣库", "华为体验店", "必胜客")
    n_wbays = 14
    wb_dy = (my1 - my0) / n_wbays
    for wi in range(n_wbays):
        ya_w = my0 + wi * wb_dy
        ym_w = ya_w + 0.5 * wb_dy
        f_m = west_fascias[wi % len(west_fascias)]
        t_m = mats["charcoal"] if f_m == mats["sign_white"] else mats["sign_white"]
        root.box((mx0 + 0.20, ya_w + 0.22, 2.25), (0.52, 0.44, 4.18), mats["charcoal"])
        root.box((mx0 + 0.04, ym_w, 3.83), (0.24, wb_dy - 0.42, 0.96), f_m)
        root.box((mx0 + 0.52, ym_w, 1.75), (0.08, wb_dy - 0.52, 3.16), mats["clear_glass"])
        root.box((mx0 + 1.65, ym_w, 3.18), (1.20, wb_dy - 1.20, 0.06), mats["warm_led"])
        if wi < 10:
            root.text_3d(
                west_labels[wi % len(west_labels)],
                (mx0 - 0.10, ym_w, 3.82),
                0.42,
                t_m,
                local_yaw=-pi * 0.5,
                max_width=wb_dy * 0.72,
                bold=True,
                depth=0.035,
            )

    # Clean East & North secondary perimeter walls closing the L-shaped mall block
    root.box((mx1, 0.5 * (my0 + my1), 0.5 * (0.15 + z_wall)), (0.12, my1 - my0, z_wall - 0.15), mats["stone_cream_dk"])
    root.box((0.5 * (mx0 + mx1), my1, 0.5 * (0.15 + z_wall)), (mx1 - mx0, 0.12, z_wall - 0.15), mats["stone_cream_dk"])
