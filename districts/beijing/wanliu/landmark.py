"""BHG Mall Wanliu curved corner rotunda, floral glazed atrium, forecourt plaza & NE green-wall pavilion.

Local ENU coordinate contract (`origin = (-14298.1, 6932.9, 0.0)`, `rotation_deg = 0.0`):
  +X = East, +Y = North, +Z = Up.
  The shopping centre setback is estimated from the angular width of the rotunda.
"""

from math import atan2, cos, hypot, pi, radians, sin
from random import Random

from beijing_assets.storefront import display

# WL_01_facade has the drum near the left third and the whole roof in frame.
# Keep the street, reference camera and pavilion fixed. Only the shop frontage
# and its radial paving move together, with an unbroken deck at their feet.
MALL_OFFSET = (-9., -21.5, 0.)


def _plaza_lamp(root, x, y, pole_mat, led_mat):
    """Slender modern dark-iron plaza light pole (Z = 0.16..6.15m) with T-bar luminaire."""
    root.cylinder((x, y, 0.16), (x, y, 0.42), 0.11, pole_mat, 10)
    root.cylinder((x, y, 0.42), (x, y, 6.08), 0.062, pole_mat, 10, r2=0.046)
    root.box((x, y, 6.10), (1.16, 0.11, 0.07), pole_mat)
    root.box((x - 0.36, y, 6.055), (0.38, 0.085, 0.024), led_mat)
    root.box((x + 0.36, y, 6.055), (0.38, 0.085, 0.024), led_mat)


def _build_plaza(root, mats):
    """Open granite forecourt with an apron underneath the recessed shops."""
    px0, px1 = -85.0, 62.0
    py0, py1 = -88.0, -13.60
    pcx, pcy = 0.5 * (px0 + px1), 0.5 * (py0 + py1)
    pdx, pdy = px1 - px0, py1 - py0
    # Main pale-grey granite deck slab (Z = -0.04..+0.16m)
    root.box((pcx, pcy, 0.06), (pdx, pdy, 0.20), mats["plaza_light"])
    root.box((pcx, py1 - 0.14, 0.082), (pdx, 0.28, 0.164), mats["plaza_dark"])

    # Darker bush-hammered granite grid & radial paving inlay bands (+3mm proud, zero Z-fighting)
    for xb in (-66.0, -56.0, -46.0, -36.0, -28.0, -18.0, -8.5, 1.0, 10.5, 20.0, 30.0, 41.0, 52.0):
        root.box((xb, pcy, 0.1615), (1.15, pdy - 0.4, 0.003), mats["plaza_dark"])
    for yb in (-18.5, -26.5, -34.5, -42.2, -50.3, -58.3, -66.3):
        root.box((pcx, yb, 0.162), (pdx - 0.6, 1.05, 0.0035), mats["plaza_dark"])

    # Concentric curved dark-stone apron band sweeping around the BHG Mall drum rotunda
    cx, cy = 6.5+MALL_OFFSET[0], -66.5+MALL_OFFSET[1]
    rx_p, ry_p = 24.4, 24.9
    n_seg = 22
    for i in range(n_seg):
        a0 = radians(18.0 + 144.0 * i / n_seg)
        a1 = radians(18.0 + 144.0 * (i + 1) / n_seg)
        am = 0.5 * (a0 + a1)
        bx0, by0 = cx + rx_p * cos(a0), cy + ry_p * sin(a0)
        bx1, by1 = cx + rx_p * cos(a1), cy + ry_p * sin(a1)
        if max(by0, by1) < -13.8:
            root.beam((bx0, by0, 0.1625), (bx1, by1, 0.1625), 1.25, 0.004, mats["plaza_dark"])
            # Short radial granite inlays connecting drum colonnade to outer ring
            ix, iy = cx + (rx_p - 2.4) * cos(am), cy + (ry_p - 2.4) * sin(am)
            ox, oy = cx + (rx_p + 5.5) * cos(am), cy + (ry_p + 5.5) * sin(am)
            if i % 2 == 0 and max(iy, oy) < -14.0:
                root.beam((ix, iy, 0.1622), (ox, oy, 0.1622), 0.72, 0.0035, mats["plaza_dark"])

    # Slender dark-iron plaza light poles visible across WL_01_facade forecourt
    for lx, ly in ((-20.5, -26.8), (-6.2, -23.8), (8.4, -23.6), (21.5, -27.2), (31.5, -33.0)):
        _plaza_lamp(root, lx, ly, mats["charcoal"], mats["warm_led"])

    # Short granite perimeter bollards at north plaza threshold
    for bx in (-34.0, -31.5, -14.0, -11.5, -9.0, 14.0, 16.5, 19.0):
        root.cylinder((bx, -14.35, 0.16), (bx, -14.35, 0.70), 0.105, mats["stone_mid"], 10)
        root.cylinder((bx, -14.35, 0.70), (bx, -14.35, 0.74), 0.088, mats["plaza_light"], 10)

    # Low granite utility/transformer kiosk box on east forecourt edge (WL_01_axis bottom-right!)
    kx, ky = 26.8, -15.55
    root.box((kx, ky, 0.25), (3.15, 2.10, 0.18), mats["plaza_dark"])
    root.box((kx, ky, 1.02), (2.92, 1.88, 1.38), mats["stone_mid"])
    root.box((kx, ky, 1.76), (3.24, 2.18, 0.12), mats["plaza_light"])
    for sx in (-0.68, 0.68):
        root.box((kx + sx, ky + 0.945, 0.98), (0.86, 0.03, 0.96), mats["charcoal"])
    for sy in (-0.42, 0.42):
        root.box((kx - 1.465, ky + sy, 0.98), (0.03, 0.56, 0.92), mats["charcoal"])


def _build_drum_rotunda(root, mats):
    """BHG Mall Wanliu pale-grey 28-segment curved corner drum rotunda (Z = 0.16..27.4m)."""
    cx, cy = 6.5, -66.5
    rx, ry = 22.0, 22.7
    z_base = 0.16
    z_arcade = 5.18
    z_top = 27.35

    # Generate curved perimeter stations from East-South (-22 deg) around North (+90 deg) to West (+182 deg)
    n_seg = 28
    ang0, ang1 = radians(-22.0), radians(180.0)
    ring_out = []
    ring_in = []
    ring_glass = []
    for k in range(n_seg + 1):
        a = ang0 + (ang1 - ang0) * (k / n_seg)
        ca, sa = cos(a), sin(a)
        ring_out.append((cx + rx * ca, cy + ry * sa, a))
        ring_in.append((cx + (rx - 0.06) * ca, cy + (ry - 0.06) * sa, a))
        ring_glass.append((cx + (rx - 1.15) * ca, cy + (ry - 1.15) * sa, a))

    # Solid dark interior drum backing core & south closure mass (y in [-92.0, -66.5])
    # Keep the interior clear for lit displays. The backing used to bisect the windows.
    core_pts = [(cx+(rx-3.1)*cos(a), cy+(ry-3.1)*sin(a)) for _, _, a in ring_glass]
    core_pts += [(-15.5, -91.5), (27.8, -91.5)]
    root.prism(core_pts, z_base, z_top - 0.25, mats["interior_dark"])
    # Upper drum recessed dark reveal shell (Z = 5.18..27.30m) behind pale-grey panels
    upper_core_pts = [(x, y) for x, y, _ in ring_in] + [(-15.5, -91.6), (28.3, -91.6)]
    root.prism(upper_core_pts, z_arcade, z_top - 0.08, mats["drum_seam"])
    # Arcade soffit ceiling slab (Z = 5.05..5.22m) and curved roof parapet coping
    outer_poly_pts = [(x, y) for x, y, _ in ring_out] + [(-15.5, -91.8), (28.5, -91.8)]
    root.prism(outer_poly_pts, 5.02, 5.24, mats["drum_grey"])
    root.prism(outer_poly_pts, 26.68, z_top, mats["drum_grey_dark"])

    # Stepped East-Rear grey & glazed wing peeking out on far left of WL_01_facade (x in [27.2, 33.2])
    root.box((30.2, -82.0, 11.2), (5.8, 18.2, 22.1), mats["drum_grey_dark"])
    root.box((30.3, -72.85, 11.0), (4.6, 0.14, 19.8), mats["facade_glass"])
    for fz in range(5):
        root.box((30.3, -72.80, 4.5 + fz * 3.8), (4.8, 0.20, 0.24), mats["drum_grey"])

    # 1F Recessed curved storefront glass arcade, perimeter columns & C&A teal window graphics
    poster_mats = (
        mats["poster_ice"],
        mats["poster_sky"],
        mats["poster_pink"],
        mats["poster_lav"],
        mats["poster_ice"],
        mats["poster_pink"],
    )
    floor_courses = (
        (5.26, 6.12),
        (6.16, 7.42),
        (7.46, 8.76),
        (8.86, 10.22),
        (10.26, 11.58),
        (11.62, 12.94),
        (13.04, 14.36),
        (14.40, 15.72),
        (15.76, 17.08),
        (17.18, 18.50),
        (18.54, 19.86),
        (19.90, 21.22),
        (21.32, 22.64),
        (22.68, 24.00),
        (24.04, 25.34),
        (25.38, 26.64),
    )

    for k in range(n_seg):
        x0, y0, a0 = ring_out[k]
        x1, y1, a1 = ring_out[k + 1]
        gx0, gy0, _ = ring_glass[k]
        gx1, gy1, _ = ring_glass[k + 1]
        seg_w = hypot(x1 - x0, y1 - y0)
        mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        gmx, gmy = 0.5 * (gx0 + gx1), 0.5 * (gy0 + gy1)
        # Outward segment normal angle phi_n
        nx, ny = (y1 - y0), -(x1 - x0)
        # Ensure normal points away from (cx, cy)
        if nx * (mx - cx) + ny * (my - cy) < 0.0:
            nx, ny = -nx, -ny
        phi_n = atan2(ny, nx)
        # TransformScope with local -Y facing outward (phi_n): yaw = phi_n + pi/2!
        seg_yaw = phi_n + pi * 0.5

        # 1F perimeter column at segment boundary
        if k % 2 == 0:
            col_x = cx + (rx - 0.38) * cos(a0)
            col_y = cy + (ry - 0.38) * sin(a0)
            root.cylinder((col_x, col_y, z_base), (col_x, col_y, 5.05), 0.30, mats["drum_grey_dark"], 14)

        # 1F curved storefront glazing & retail interior light backdrop
        g_scope = root.child((gmx, gmy, 0.0), seg_yaw)
        g_w = hypot(gx1 - gx0, gy1 - gy0)
        g_scope.box((0.0, 0.0, 2.60), (g_w - 0.08, 0.04, 4.82), mats["clear_glass"])
        g_scope.box((0.0, 0.03, 0.30), (g_w, 0.10, 0.28), mats["charcoal"])
        g_scope.box((-0.5 * g_w + 0.03, -0.02, 2.60), (0.06, 0.08, 4.84), mats["charcoal"])
        if 4 <= k <= 23:
            display(g_scope.child((0, 0, .23)), g_w, k, mats["charcoal"], mats["warm_led"],
                    mats["silver_trim"], (mats["sign_red"], mats["ca_teal"],
                                          mats["poster_lav"], mats["poster_ice"]))
        if k in (11, 16, 19):
            g_scope.box((0.0, -0.03, 2.48), (g_w * 0.86, 0.03, 3.40), mats["ca_teal"])
            g_scope.cylinder((0.0, -0.035, 2.48), (0.0, -0.055, 2.48), 0.62, mats["sign_white"], 18)
            g_scope.text_3d("C&A", (0.0, -0.058, 2.48), 0.34, mats["ca_teal"], max_width=0.95, depth=0.015)

        # Upper curved pale-grey horizontal cladding panels (Z = 5.26..26.64m)
        f_scope = root.child((mx, my, 0.0), seg_yaw)
        is_poster_bay = 5 <= k <= 21
        for c_idx, (za, zb) in enumerate(floor_courses):
            zc_p = 0.5 * (za + zb)
            zh_p = zb - za
            if is_poster_bay and c_idx in (1, 2):
                continue
            tone = mats["drum_grey"] if ((c_idx + k) % 4 != 0) else mats["drum_grey_lt"]
            f_scope.box((0.0, 0.0, zc_p), (seg_w - 0.028, 0.07, zh_p - 0.026), tone)

        # 2F Curved fashion poster lightbox ribbon (Z = 6.18..8.74m, pink C&A + ice-blue panels!)
        if is_poster_bay:
            p_mat = poster_mats[(k - 5) % len(poster_mats)]
            f_scope.box((0.0, 0.02, 7.46), (seg_w - 0.04, 0.08, 2.56), mats["silver_trim"])
            f_scope.box((0.0, -0.025, 7.46), (seg_w - 0.16, 0.03, 2.34), p_mat)
            if p_mat == mats["poster_pink"] and k in (15, 18):
                f_scope.cylinder((0.0, -0.032, 7.46), (0.0, -0.052, 7.46), 0.54, mats["sign_white"], 16)
                f_scope.text_3d("C&A", (0.0, -0.054, 7.46), 0.30, mats["poster_pink"], max_width=0.82, depth=0.014)

    # Helper to mount 3D channel-letter signs tangentially on the drum curve at angle deg_c
    def mount_drum_sign(deg_c, z_c, text, h_txt, txt_mat, back_mat=None, back_w=0.0, back_h=0.0, max_w=None):
        a = radians(deg_c)
        px = cx + (rx + 0.06) * cos(a)
        py = cy + (ry + 0.06) * sin(a)
        # Exact outward normal on ellipse (cos(a)/rx, sin(a)/ry)
        phi_n = atan2(sin(a) / ry, cos(a) / rx)
        sc = root.child((px, py, z_c), phi_n + pi * 0.5)
        if back_mat is not None and back_w > 0.0:
            sc.box((0.0, 0.0, 0.0), (back_w, 0.10, back_h), back_mat)
            sc.text_3d(text, (0.0, -0.06, 0.0), h_txt, txt_mat, max_width=max_w or (back_w * 0.88), depth=0.035)
        else:
            sc.text_3d(text, (0.0, -0.02, 0.0), h_txt, txt_mat, max_width=max_w, depth=0.065)

    # 3F-5F Signature Brand Signs on BHG Mall Drum (matching WL_01_facade!)
    mount_drum_sign(101.0, 11.45, "九毛九 4F", 1.12, mats["sign_burgundy"], max_w=6.8)
    mount_drum_sign(101.0, 10.35, "山西面馆", 0.38, mats["sign_red"], max_w=2.4)

    mount_drum_sign(99.0, 16.55, "橙天嘉禾影城", 0.96, mats["bhg_orange"], max_w=6.8)
    mount_drum_sign(99.0, 15.65, "OSGH CINEMAS", 0.34, mats["bhg_orange"], max_w=5.6)
    mount_drum_sign(58.0, 15.95, "唱吧麦颂 KTV", 0.88, mats["sign_white"], max_w=6.2)

    mount_drum_sign(
        68.0, 23.15, "优衣库 UNIQLO", 0.72, mats["sign_red"],
        back_mat=mats["sign_white"], back_w=5.4, back_h=2.15,
    )
    mount_drum_sign(
        98.0, 23.15, "海底捞火锅 4F", 0.78, mats["sign_white"],
        back_mat=mats["sign_navy"], back_w=6.4, back_h=2.15,
    )
    mount_drum_sign(
        99.5, 23.20, "海底捞", 0.68, mats["sign_white"],
        back_mat=mats["sign_red"], back_w=2.8, back_h=1.35,
    )
    mount_drum_sign(
        130.0, 22.90, "绿茶餐厅", 0.76, mats["sign_white"],
        back_mat=mats["ca_teal"], back_w=5.0, back_h=2.05,
    )

    # Rooftop steel frame & bright orange-and-green channel letters ("北京华联 BHG Mall") atop east curve!
    roof_chars = (
        (30.0, "北", mats["bhg_orange"]),
        (36.5, "京", mats["bhg_orange"]),
        (43.0, "华", mats["bhg_orange"]),
        (49.5, "联", mats["bhg_orange"]),
        (57.5, "BHG", mats["bhg_green"]),
        (65.5, "Mall", mats["bhg_orange"]),
    )
    prev_p = None
    for deg_r, ch_str, c_mat in roof_chars:
        ar = radians(deg_r)
        rx_r, ry_r = rx - 0.65, ry - 0.65
        px, py = cx + rx_r * cos(ar), cy + ry_r * sin(ar)
        phi_n = atan2(sin(ar) / ry_r, cos(ar) / rx_r)
        # Galvanized rooftop support post + rear diagonal brace
        root.beam((px, py, z_top - 0.1), (px, py, z_top + 3.05), 0.12, 0.12, mats["silver_trim"])
        root.beam(
            (px, py, z_top + 2.65),
            (px - 1.35 * cos(ar), py - 1.35 * sin(ar), z_top - 0.05),
            0.09,
            0.09,
            mats["silver_trim"],
        )
        if prev_p is not None:
            for hz in (z_top + 0.95, z_top + 2.45):
                root.beam((prev_p[0], prev_p[1], hz), (px, py, hz), 0.09, 0.09, mats["silver_trim"])
        prev_p = (px, py)
        rsc = root.child((px, py, z_top + 1.75), phi_n + pi * 0.5)
        w_lim = 2.8 if len(ch_str) > 1 else 1.85
        rsc.text_3d(ch_str, (0.0, -0.10, 0.0), 1.85, c_mat, max_width=w_lim, bold=True, depth=0.18)


def _build_central_atrium(root, mats):
    """Full-height mullioned glass entrance atrium & procedural floral 6th Anniversary mosaic frame."""
    ax0, ax1 = -30.5, -15.5
    ay_back, ay_front = -86.0, -47.3
    acx, adx = 0.5 * (ax0 + ax1), ax1 - ax0
    acy, ady = 0.5 * (ay_back + ay_front), ay_front - ay_back

    # Rear dark atrium envelope & multi-story interior gallery floor slabs behind clear glass
    root.box((acx, ay_back + 8.0, 13.2), (adx, 16.0, 26.0), mats["interior_dark"])
    root.box((acx, acy, 26.05), (adx + 0.2, ady, 0.42), mats["drum_grey"])
    for side_x in (ax0 + 0.2, ax1 - 0.2):
        root.box((side_x, acy, 13.1), (0.4, ady, 25.8), mats["drum_grey_dark"])
    for f_i, fz in enumerate((5.2, 9.6, 14.0, 18.4, 22.8)):
        root.box((acx, -56.5, fz), (adx - 0.6, 16.8, 0.34), mats["plaza_light"])
        root.box((acx, -48.3, fz + 0.55), (adx - 1.2, 0.08, 1.02), mats["clear_glass"])
        if f_i < 4:
            root.box((acx, -53.5, fz + 4.15), (adx - 2.4, 1.2, 0.06), mats["warm_led"])

    # 1F Entrance vestibule, projecting dark canopy & 4 pairs of glass entrance doors
    root.box((acx, -46.1, 4.92), (adx - 0.3, 2.85, 0.36), mats["charcoal"])
    root.box((acx, -44.65, 4.92), (adx - 0.2, 0.12, 0.42), mats["silver_trim"])
    for px in (-29.4, -25.1, -20.9, -16.6):
        root.box((px, -47.1, 2.55), (0.48, 0.68, 4.78), mats["charcoal"])
    for dx_door in (-27.25, -23.0, -18.75):
        root.box((dx_door, -47.2, 1.96), (3.65, 0.10, 3.60), mats["clear_glass"])
        root.box((dx_door, -47.14, 3.85), (3.75, 0.16, 0.22), mats["silver_trim"])

    # Full-height atrium glass curtain wall (Z = 5.15..25.9m) with silver steel spider mullions
    root.box((acx, ay_front, 15.55), (adx - 0.2, 0.07, 20.75), mats["clear_glass"])
    n_cols = 6
    n_rows = 9
    col_step = (adx - 0.3) / n_cols
    row_step = 20.7 / n_rows
    for ci in range(n_cols + 1):
        xm = ax0 + 0.15 + ci * col_step
        root.box((xm, ay_front + 0.04, 15.55), (0.09, 0.12, 20.8), mats["silver_trim"])
    for ri in range(n_rows + 1):
        zm = 5.20 + ri * row_step
        root.box((acx, ay_front + 0.04, zm), (adx - 0.2, 0.11, 0.09), mats["silver_trim"])

    # Tall procedural floral-mosaic "6TH ANNIVERSARY" garland frame across center atrium glass!
    fx0, fx1 = -28.8, -17.2
    fz0, fz1 = 6.25, 25.65
    bw = 2.15  # floral border thickness leaving center glass open
    y_fl = ay_front + 0.12
    # White/blush translucent backing strips along the 4 frame edges
    root.box((0.5 * (fx0 + fx1), y_fl, fz0 + 0.5 * bw), (fx1 - fx0, 0.05, bw), mats["floral_cream"])
    root.box((0.5 * (fx0 + fx1), y_fl, fz1 - 0.5 * bw), (fx1 - fx0, 0.05, bw), mats["floral_cream"])
    mid_h = (fz1 - fz0) - 2.0 * bw
    root.box((fx0 + 0.5 * bw, y_fl, 0.5 * (fz0 + fz1)), (bw, 0.05, mid_h), mats["floral_cream"])
    root.box((fx1 - 0.5 * bw, y_fl, 0.5 * (fz0 + fz1)), (bw, 0.05, mid_h), mats["floral_cream"])

    rng = Random(606)
    blossom_mats = (
        mats["floral_rose"],
        mats["floral_blush"],
        mats["floral_crimson"],
        mats["floral_cream"],
        mats["floral_gold"],
    )
    for _ in range(165):
        edge = rng.randrange(4)
        if edge == 0:
            bx = rng.uniform(fx0 + 0.3, fx1 - 0.3)
            bz = rng.uniform(fz0 + 0.25, fz0 + bw + 0.25)
        elif edge == 1:
            bx = rng.uniform(fx0 + 0.3, fx1 - 0.3)
            bz = rng.uniform(fz1 - bw - 0.25, fz1 - 0.25)
        elif edge == 2:
            bx = rng.uniform(fx0 + 0.25, fx0 + bw + 0.2)
            bz = rng.uniform(fz0 + bw, fz1 - bw)
        else:
            bx = rng.uniform(fx1 - bw - 0.2, fx1 - 0.25)
            bz = rng.uniform(fz0 + bw, fz1 - bw)
        rad = rng.uniform(0.32, 0.92)
        b_mat = blossom_mats[rng.randrange(len(blossom_mats))]
        if rng.random() < 0.26:
            # Botanical green leaf cluster behind blossom
            root.box(
                (bx + rng.uniform(-0.25, 0.25), y_fl + 0.02, bz + rng.uniform(-0.25, 0.25)),
                (rad * 1.45, 0.04, rad * 0.68),
                mats["floral_leaf"],
            )
        root.cylinder((bx, y_fl + 0.01, bz), (bx, y_fl + 0.065, bz), rad, b_mat, 8)
        if rad > 0.58:
            root.cylinder(
                (bx, y_fl + 0.06, bz),
                (bx, y_fl + 0.09, bz),
                rad * 0.42,
                mats["floral_gold"] if b_mat != mats["floral_gold"] else mats["floral_crimson"],
                7,
            )

    # Central floral "6" + golden "TH / ANNIVERSARY" lettering facing North (+Y, local_yaw=pi!)
    root.text_3d(
        "6",
        (-23.3, y_fl + 0.06, 16.3),
        6.2,
        mats["floral_gold"],
        local_yaw=pi,
        bold=True,
        depth=0.09,
    )
    root.text_3d(
        "TH",
        (-20.4, y_fl + 0.06, 13.8),
        1.15,
        mats["floral_gold"],
        local_yaw=pi,
        bold=True,
        depth=0.06,
    )
    root.text_3d(
        "ANNIVERSARY",
        (-23.0, y_fl + 0.06, 11.9),
        0.78,
        mats["floral_gold"],
        local_yaw=pi,
        max_width=7.2,
        bold=True,
        depth=0.05,
    )


def _build_west_wing(root, mats):
    """West charcoal-black commercial wing, porte-cochere, green stone totem & landscape screen."""
    wx0, wx1 = -57.6, -30.5
    wy0, wy1 = -86.0, -46.8
    wcx, wdx = 0.5 * (wx0 + wx1), wx1 - wx0
    wcy, wdy = 0.5 * (wy0 + wy1), wy1 - wy0

    # Main anthracite-black stone commercial volume (Z = 0.16..24.5m) + recessed joint grid
    root.box((wcx, wcy, 14.75), (wdx - .06, wdy - .06, 19.5), mats["drum_seam"])
    root.box((wcx, wcy - 1.17, 2.58), (wdx - .06, wdy - 2.4, 4.84), mats["interior_dark"])
    cols = 10
    rows = 8
    cw = wdx / cols
    rh = 19.3 / rows
    for ci in range(cols):
        xc = wx0 + (ci + 0.5) * cw
        for ri in range(rows):
            zc = 5.15 + (ri + 0.5) * rh
            root.box((xc, wy1, zc), (cw - 0.035, 0.08, rh - 0.035), mats["black_stone"])
    # Far-west glazed corner stair/curtain-wall bay (x in [-61.2, -57.6], WL_01_facade right edge of mall)
    root.box((-59.4, wcy + 1.0, 12.45), (3.6, wdy - 2.2, 24.58), mats["drum_grey_dark"])
    root.box((-59.4, wy1 + 0.05, 12.5), (3.1, 0.12, 23.8), mats["facade_glass"])
    for r_z in range(6):
        root.box((-59.4, wy1 + 0.10, 4.8 + r_z * 3.8), (3.4, 0.16, 0.18), mats["silver_trim"])

    # Rooftop mechanical guardrail along west wing
    root.box((wcx - 1.8, wy1 - 0.2, 25.05), (wdx + 3.4, 0.08, 0.95), mats["clear_glass"])
    for gx in range(12):
        root.box((-60.6 + gx * 2.7, wy1 - 0.2, 25.05), (0.08, 0.10, 1.05), mats["silver_trim"])

    # Left vertical MUJI banner + lower kids/fashion poster on black stone wall (x in [-37.6, -32.2])
    root.box((-34.9, wy1 + 0.10, 18.2), (5.2, 0.14, 5.2), mats["sign_burgundy"])
    root.text_3d(
        "MUJI",
        (-34.9, wy1 + 0.19, 18.85),
        1.15,
        mats["sign_white"],
        local_yaw=pi,
        max_width=4.2,
        bold=True,
        depth=0.04,
    )
    root.text_3d(
        "无印良品",
        (-34.9, wy1 + 0.19, 17.35),
        0.64,
        mats["sign_white"],
        local_yaw=pi,
        max_width=3.8,
        bold=True,
        depth=0.03,
    )
    root.box((-34.9, wy1 + 0.10, 12.8), (5.2, 0.14, 5.3), mats["poster_ice"])
    root.box((-33.6, wy1 + 0.17, 12.8), (2.3, 0.04, 4.7), mats["floral_blush"])
    root.text_3d(
        "同聚宝贝",
        (-36.2, wy1 + 0.18, 12.8),
        0.68,
        mats["ca_teal"],
        local_yaw=pi,
        max_width=2.1,
        bold=True,
        depth=0.03,
    )

    # Tenant brand badge matrix & twin red square UNIQLO badges (x in [-56.2, -40.0])
    for bx, bz, bcol, txt in (
        (-42.0, 16.2, mats["sign_white"], "C&A"),
        (-45.4, 16.2, mats["bhg_orange"], "BK"),
        (-48.8, 16.2, mats["charcoal"], "丝芙兰"),
        (-52.0, 16.2, mats["sign_burgundy"], "热风"),
        (-42.0, 13.0, mats["ca_teal"], "西贝"),
        (-45.4, 13.0, mats["floral_gold"], "外婆家"),
        (-48.8, 13.0, mats["sign_navy"], "屈臣氏"),
        (-52.0, 13.0, mats["charcoal"], "麦颂"),
    ):
        root.box((bx, wy1 + 0.10, bz), (2.4, 0.12, 1.45), bcol)
        t_mat = mats["sign_red"] if bcol == mats["sign_white"] else mats["sign_white"]
        root.text_3d(txt, (bx, wy1 + 0.18, bz), 0.52, t_mat, local_yaw=pi, max_width=2.0, depth=0.03)
    # Signature stacked red square UNIQLO plaques on right edge of black facade
    for uz, utxt in ((15.8, "优衣库"), (13.4, "UNIQLO")):
        root.box((-55.3, wy1 + 0.11, uz), (2.05, 0.14, 2.05), mats["sign_red"])
        root.text_3d(utxt, (-55.3, wy1 + 0.20, uz), 0.54, mats["sign_white"], local_yaw=pi, max_width=1.8, depth=0.03)

    # 1F West storefront glazing, projecting dark porte-cochere canopy & pale-green stone totem
    root.box((wcx, wy1 - 0.15, 2.58), (wdx - 1.2, 0.25, 4.80), mats["clear_glass"])
    for k in range(10):
        bay = root.child((wcx+(k-4.5)*2.59, wy1-.28, .16), pi)
        bay.box((-1.26, -.26, 2.42), (.085, .17, 4.84), mats["charcoal"])
        bay.box((0, -.28, 3.5), (2.59, .15, .07), mats["silver_trim"])
        if not 2 <= k <= 4:
            display(bay, 2.55, k, mats["charcoal"], mats["warm_led"], mats["silver_trim"],
                    (mats["ca_teal"], mats["sign_navy"], mats["poster_ice"], mats["sign_red"]))
    pc_x = -49.2
    root.box((pc_x, -44.6, 4.72), (10.6, 4.5, 0.86), mats["black_stone"])
    root.box((pc_x, -42.32, 4.72), (10.7, 0.12, 0.92), mats["charcoal"])
    for sx in (-4.6, 4.6):
        root.box((pc_x + sx, -42.9, 2.30), (0.72, 0.72, 4.28), mats["black_stone"])

    # Signature tall pale celadon-green vertical stone totem monolith (x = -43.2, y = -42.0)
    root.box((-43.2, -42.0, 4.05), (1.48, 1.12, 7.78), mats["celadon_stone"])
    root.box((-43.2, -41.42, 4.35), (0.86, 0.06, 5.40), mats["charcoal"])
    root.text_3d("万柳华联", (-43.2, -41.36, 4.6), 0.42, mats["celadon_stone"], local_yaw=pi, max_width=0.78, depth=0.02)

    # Decorative perforated stone & 3 green-poster landscape screen wall (x in [-74.5, -56.4], y = -44.6)
    sx0, sx1 = -74.5, -56.4
    scx, sdx = 0.5 * (sx0 + sx1), sx1 - sx0
    sy = -44.6
    root.box((scx, sy, 0.48), (sdx, 0.76, 0.64), mats["charcoal"])
    root.box((scx, sy, 4.36), (sdx + 0.2, 0.82, 0.26), mats["celadon_stone"])
    root.box((scx, sy, 2.52), (sdx - 0.3, 0.52, 3.46), mats["black_stone"])
    for px_p in (sx0 + 0.28, sx0 + 6.1, sx0 + 12.0, sx1 - 0.28):
        root.box((px_p, sy, 2.35), (0.56, 0.78, 4.38), mats["celadon_stone"])
    # 3 bright spring-green landscape poster panels inset into the perforated stone screen
    for gx_p in (-71.3, -65.4, -59.5):
        root.box((gx_p, sy + 0.28, 2.55), (3.45, 0.08, 2.25), mats["celadon_stone"])
        root.box((gx_p, sy + 0.33, 2.55), (3.18, 0.04, 1.98), mats["poster_green"])


def _build_ne_pavilion(root, mats):
    """NE Plaza fluted light-grey stone pavilion with '中国梦' billboard & recessed living green wall."""
    # Rotated +26 deg CCW at (43.6, -20.5) so left visible face (+Y_pav) faces Bagou Rd & Main camera,
    # and right visible face (-X_pav) displays the deeply recessed lush living green wall!
    pav = root.child((43.6, -20.5, 0.16), radians(26.0))

    # Rounded clipped privet hedge island (Z_local = 0.0..0.92m -> Z_world = 0.16..1.08m)
    pav.box((0.0, 0.0, 0.10), (9.6, 8.6, 0.20), mats["plaza_dark"])
    pav.box((0.0, 0.0, 0.48), (9.2, 8.2, 0.74), mats["hedge_green"])
    pav.box((0.0, 0.0, 0.86), (8.8, 7.8, 0.12), mats["hedge_sun"])

    # Recessed dark pedestal neck (Z_local = 0.0..1.18m)
    pav.box((0.0, 0.0, 0.62), (6.6, 5.8, 1.24), mats["charcoal"])

    # Main fluted light-grey stone cube body (Z_local = 1.18..8.95m, 8.0m x 7.0m)
    bw, bd = 8.0, 7.0
    pav.box((0.0, 0.0, 5.06), (bw, bd, 7.76), mats["pav_stone"])
    # Horizontal rustication cornice bands & corner fluted pilasters
    for z_band in (1.32, 2.15, 8.15, 8.86):
        pav.box((0.0, 0.0, z_band), (bw + 0.14, bd + 0.14, 0.16), mats["plaza_light"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            pav.box((sx * (0.5 * bw - 0.55), sy * (0.5 * bd - 0.55), 5.06), (1.16, 1.16, 7.80), mats["pav_stone_lt"])
            for fl in (-0.30, 0.0, 0.30):
                pav.box(
                    (sx * (0.5 * bw + 0.03), sy * (0.5 * bd - 0.55) + fl, 5.06),
                    (0.05, 0.12, 7.50),
                    mats["stone_mid"],
                )
                pav.box(
                    (sx * (0.5 * bw - 0.55) + fl, sy * (0.5 * bd + 0.03), 5.06),
                    (0.12, 0.05, 7.50),
                    mats["stone_mid"],
                )

    # Crown of vertical fluted louver fins (Z_local = 8.95..10.32m -> Z_world up to 10.48m)
    cw, cd = 6.9, 5.9
    pav.box((0.0, 0.0, 9.62), (cw - 0.24, cd - 0.24, 1.32), mats["charcoal"])
    pav.box((0.0, 0.0, 10.31), (cw + 0.16, cd + 0.16, 0.10), mats["pav_stone_lt"])
    n_fx = int(cw / 0.24)
    for i in range(n_fx + 1):
        xf = -0.5 * cw + cw * i / n_fx
        for sy in (-0.5 * cd, 0.5 * cd):
            pav.box((xf, sy, 9.62), (0.085, 0.16, 1.30), mats["pav_stone_lt"])
    n_fy = int(cd / 0.24)
    for i in range(n_fy + 1):
        yf = -0.5 * cd + cd * i / n_fy
        for sx in (-0.5 * bw + 0.55, 0.5 * bw - 0.55):
            pav.box((sx, yf, 9.62), (0.16, 0.085, 1.30), mats["pav_stone_lt"])

    # LEFT visible face (+Y_pav, facing Bagou Road): White/red public-service billboard ("中国梦")
    y_bill = 0.5 * bd + 0.02
    pav.box((0.0, y_bill, 5.15), (5.35, 0.10, 5.75), mats["silver_trim"])
    pav.box((0.0, y_bill + 0.04, 5.15), (5.08, 0.05, 5.48), mats["billboard_white"])
    # Unmirrored text facing +Y_pav -> local_yaw = pi!
    pav.text_3d(
        "中国梦",
        (-0.25, y_bill + 0.08, 6.75),
        0.72,
        mats["sign_red"],
        local_yaw=pi,
        max_width=2.8,
        bold=True,
        depth=0.03,
    )
    pav.text_3d(
        "讲文明 树新风",
        (0.0, y_bill + 0.08, 7.52),
        0.26,
        mats["charcoal"],
        local_yaw=pi,
        max_width=3.2,
        bold=False,
        depth=0.02,
    )
    # Stylized terracotta-red & ink traditional figurine illustration on lower half of billboard
    pav.cylinder((0.15, y_bill + 0.06, 3.35), (0.15, y_bill + 0.11, 3.35), 1.05, mats["figurine_red"], 14)
    pav.cylinder((-0.35, y_bill + 0.07, 3.55), (-0.35, y_bill + 0.12, 3.55), 0.78, mats["floral_blush"], 12)
    pav.cylinder((0.05, y_bill + 0.07, 4.58), (0.05, y_bill + 0.12, 4.58), 0.52, mats["floral_cream"], 12)
    pav.cylinder((0.05, y_bill + 0.08, 4.86), (0.05, y_bill + 0.13, 4.86), 0.44, mats["charcoal"], 10)

    # RIGHT visible face (-X_pav) & East face (+X_pav): Deeply recessed vertical living-plant green wall!
    rng_g = Random(918)
    leaf_palette = (mats["gw_dark"], mats["gw_mid"], mats["gw_olive"], mats["gw_lime"])
    for s_side in (-1, 1):
        x_open = s_side * (0.5 * bw - 0.22)
        # Dark recessed shadow frame alcoves (0.48m deep!)
        pav.box((s_side * (0.5 * bw - 0.18), 0.0, 5.15), (0.44, 4.25, 5.68), mats["charcoal"])
        pav.box((x_open, 0.0, 5.15), (0.12, 3.95, 5.40), mats["gw_dark"])
        # Textured 3D vertical living foliage modules across the recessed wall
        for gy_i in range(11):
            yc_t = -1.78 + gy_i * 0.356
            for gz_i in range(15):
                zc_t = 2.66 + gz_i * 0.355
                l_mat = leaf_palette[(gy_i * 3 + gz_i + rng_g.randrange(3)) % 4]
                protrude = rng_g.uniform(0.08, 0.22)
                pav.box(
                    (x_open + s_side * (0.06 + 0.5 * protrude), yc_t + rng_g.uniform(-0.04, 0.04), zc_t),
                    (protrude, rng_g.uniform(0.28, 0.40), rng_g.uniform(0.28, 0.40)),
                    l_mat,
                )


def build_landmark(ir, root):
    """Build BHG Mall Wanliu curved corner rotunda, floral atrium, open plaza & NE pavilion."""
    mats = {
        "plaza_light": ir.mat("WL_L_PlazaGranite", "#b7b6b0", kind="plain", rough=0.75, metal=0.0),
        "plaza_dark": ir.mat("WL_L_PlazaBand", "#828480", kind="plain", rough=0.78, metal=0.0),
        "stone_mid": ir.mat("WL_L_StoneMid", "#969894", kind="plain", rough=0.76, metal=0.0),
        "drum_grey": ir.mat("WL_L_DrumGrey", "#9ba0a4", kind="metal", rough=0.42, metal=0.24),
        "drum_grey_lt": ir.mat("WL_L_DrumGreyLt", "#a5aaae", kind="metal", rough=0.40, metal=0.22),
        "drum_grey_dark": ir.mat("WL_L_DrumGreyDk", "#7a8085", kind="metal", rough=0.46, metal=0.26),
        "drum_seam": ir.mat("WL_L_DrumSeam", "#43484e", kind="metal", rough=0.54, metal=0.25),
        "black_stone": ir.mat("WL_L_BlackStone", "#2b2e33", kind="plain", rough=0.44, metal=0.10),
        "charcoal": ir.mat("WL_L_Charcoal", "#23262b", kind="metal", rough=0.42, metal=0.38),
        "interior_dark": ir.mat("WL_L_InteriorDk", "#20252b", kind="plain", rough=0.72, metal=0.04),
        "silver_trim": ir.mat("WL_L_SilverTrim", "#b8bfc5", kind="metal", rough=0.30, metal=0.68),
        "clear_glass": ir.mat("WL_L_ClearGlass", "#7a959f", kind="glass", rough=0.08, metal=0.08),
        "facade_glass": ir.mat("WL_L_FacadeGlass", "#556f7a", kind="facade_glass", rough=0.10, metal=0.42),
        "celadon_stone": ir.mat("WL_L_CeladonTotem", "#b7c4b6", kind="plain", rough=0.64, metal=0.04),
        "pav_stone": ir.mat("WL_L_PavStone", "#b4b8b6", kind="plain", rough=0.70, metal=0.02),
        "pav_stone_lt": ir.mat("WL_L_PavStoneLt", "#c5c9c7", kind="plain", rough=0.68, metal=0.02),
        "billboard_white": ir.mat("WL_L_BillboardWh", "#e3e5e6", kind="paint", rough=0.38, metal=0.04),
        "figurine_red": ir.mat("WL_L_FigurineRed", "#b24c4a", kind="paint", rough=0.42, metal=0.04),
        # Brand signage & lightbox poster tones
        "bhg_orange": ir.mat("WL_L_BHGOrange", "#e36c1e", kind="paint", rough=0.29, metal=0.10, emit=0.15),
        "bhg_green": ir.mat("WL_L_BHGGreen", "#248748", kind="paint", rough=0.30, metal=0.10, emit=0.12),
        "sign_white": ir.mat("WL_L_SignWhite", "#eaeae5", kind="paint", rough=0.28, metal=0.06, emit=0.12),
        "sign_red": ir.mat("WL_L_SignRed", "#ba2528", kind="paint", rough=0.30, metal=0.08),
        "sign_burgundy": ir.mat("WL_L_SignBurgundy", "#562024", kind="paint", rough=0.34, metal=0.10),
        "sign_navy": ir.mat("WL_L_SignNavy", "#1f3a68", kind="paint", rough=0.32, metal=0.10),
        "ca_teal": ir.mat("WL_L_CATeal", "#2e787a", kind="paint", rough=0.32, metal=0.08),
        "poster_ice": ir.mat("WL_L_PosterIce", "#acc4d8", kind="paint", rough=0.36, metal=0.04, emit=0.14),
        "poster_sky": ir.mat("WL_L_PosterSky", "#7ba2c4", kind="paint", rough=0.36, metal=0.04, emit=0.12),
        "poster_pink": ir.mat("WL_L_PosterPink", "#d46386", kind="paint", rough=0.34, metal=0.04, emit=0.14),
        "poster_lav": ir.mat("WL_L_PosterLav", "#d6d0de", kind="paint", rough=0.36, metal=0.04, emit=0.14),
        "poster_green": ir.mat("WL_L_PosterGreen", "#7db643", kind="paint", rough=0.40, metal=0.04),
        "warm_led": ir.mat("WL_L_WarmLED", "#efe3c8", kind="plain", rough=0.32, emit=0.55),
        # Floral anniversary mosaic garland & living green wall foliage
        "floral_rose": ir.mat("WL_L_FloralRose", "#d95b73", kind="paint", rough=0.44, metal=0.02),
        "floral_blush": ir.mat("WL_L_FloralBlush", "#eab2be", kind="paint", rough=0.46, metal=0.02),
        "floral_crimson": ir.mat("WL_L_FloralCrim", "#a6293a", kind="paint", rough=0.44, metal=0.02),
        "floral_cream": ir.mat("WL_L_FloralCream", "#ebe0d6", kind="paint", rough=0.48, metal=0.02),
        "floral_gold": ir.mat("WL_L_FloralGold", "#e3b438", kind="paint", rough=0.30, metal=0.36),
        "floral_leaf": ir.mat("WL_L_FloralLeaf", "#396a47", kind="leaf", rough=0.66, metal=0.0),
        "hedge_green": ir.mat("WL_L_HedgeGreen", "#426327", kind="leaf", rough=0.76, metal=0.0),
        "hedge_sun": ir.mat("WL_L_HedgeSun", "#6d8e33", kind="leaf", rough=0.72, metal=0.0),
        "gw_dark": ir.mat("WL_L_GreenWallDk", "#2b4a21", kind="leaf", rough=0.74, metal=0.0),
        "gw_mid": ir.mat("WL_L_GreenWallMid", "#42682a", kind="leaf", rough=0.72, metal=0.0),
        "gw_olive": ir.mat("WL_L_GreenWallOlv", "#5b8032", kind="leaf", rough=0.70, metal=0.0),
        "gw_lime": ir.mat("WL_L_GreenWallLm", "#769a3d", kind="leaf", rough=0.68, metal=0.0),
    }

    _build_plaza(root, mats)
    mall = root.child(MALL_OFFSET)
    _build_drum_rotunda(mall, mats)
    _build_central_atrium(mall, mats)
    _build_west_wing(mall, mats)
    _build_ne_pavilion(root, mats)
