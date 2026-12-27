"""China University of Mining & Technology (Beijing) East Arch Gate & Magnolia Lamps (A06 xueyuan).

Local ENU coordinate contract (`origin = (-9389.3, 9417.2, 0.0)`, `rotation_deg = 0.0`):
  Authored inside `xy = root.child((0.0, 0.0, 0.0), radians(11.98))` so:
    +Y_xy = NNW along Xueyuan Road (`WDK_02_axis`),
    +X_xy = ENE toward Xueyuan Road carriageways,
    -X_xy = WSW into CUMT East Gate (`WDK_02_facade`).
  All geometry stays strictly inside x_xy in [-33.5, -5.2], y_xy in [-18.2, +17.4].
"""

from math import cos, pi, radians, sin, sqrt, tau


def _magnolia_lamp(xy, cx, cy, mats):
    """Ornate 9-globe Beijing campus golden magnolia streetlamp (玉兰灯, Z = 0.16..6.82m)."""
    # Tapered octagonal beige-stone pedestal plinth (Z = 0.16..1.18m)
    xy.cylinder((cx, cy, 0.16), (cx, cy, 0.30), 0.44, mats["plinth_stone"], 8)
    xy.cylinder((cx, cy, 0.30), (cx, cy, 1.10), 0.38, mats["plinth_stone"], 8, r2=0.25)
    xy.cylinder((cx, cy, 1.10), (cx, cy, 1.20), 0.28, mats["plinth_stone"], 8)
    # Small red-and-white municipal inspection plaque on road-facing plinth facet
    xy.box((cx + 0.30, cy, 0.68), (0.04, 0.18, 0.22), mats["sign_white"])
    xy.box((cx + 0.315, cy, 0.74), (0.02, 0.15, 0.07), mats["crimson"])

    # Tall cream-white tapered shaft (Z = 1.20..5.38m) + golden-bronze floral neck collar
    xy.cylinder((cx, cy, 1.20), (cx, cy, 5.38), 0.142, mats["cream_pole"], 14, r2=0.102)
    xy.cylinder((cx, cy, 5.22), (cx, cy, 5.58), 0.155, mats["gold_bronze"], 12, r2=0.130)
    xy.cylinder((cx, cy, 5.58), (cx, cy, 6.42), 0.078, mats["gold_bronze"], 10, r2=0.055)

    # 2 tiers of 4 scrolling golden-bronze candelabra arms + 1 central crown globe = 9 magnolia globes!
    tiers = (
        (5.38, 5.76, 0.74, 0.0),
        (5.76, 6.22, 0.50, pi * 0.25),
    )
    for z_stem, z_cup, rad, phase in tiers:
        for k in range(4):
            ang = phase + k * pi * 0.5
            gx = cx + rad * cos(ang)
            gy = cy + rad * sin(ang)
            mx = cx + 0.56 * rad * cos(ang)
            my = cy + 0.56 * rad * sin(ang)
            # Curved scrolling arm + golden calyx cup + ovoid ivory magnolia lantern globe
            xy.cylinder((cx, cy, z_stem), (mx, my, z_stem - 0.06), 0.026, mats["gold_bronze"], 7)
            xy.cylinder((mx, my, z_stem - 0.06), (gx, gy, z_cup), 0.022, mats["gold_bronze"], 7)
            xy.cylinder((gx, gy, z_cup - 0.04), (gx, gy, z_cup + 0.07), 0.055, mats["gold_bronze"], 10, r2=0.105)
            xy.cylinder((gx, gy, z_cup + 0.06), (gx, gy, z_cup + 0.24), 0.115, mats["magnolia_globe"], 12, r2=0.168)
            xy.cylinder((gx, gy, z_cup + 0.24), (gx, gy, z_cup + 0.44), 0.168, mats["magnolia_globe"], 12, r2=0.048)
            xy.cylinder((gx, gy, z_cup + 0.43), (gx, gy, z_cup + 0.51), 0.045, mats["gold_bronze"], 8, r2=0.012)

    # 9th central crown magnolia globe at Z = 6.40..6.86m
    xy.cylinder((cx, cy, 6.36), (cx, cy, 6.47), 0.062, mats["gold_bronze"], 10, r2=0.115)
    xy.cylinder((cx, cy, 6.46), (cx, cy, 6.64), 0.125, mats["magnolia_globe"], 12, r2=0.180)
    xy.cylinder((cx, cy, 6.64), (cx, cy, 6.84), 0.180, mats["magnolia_globe"], 12, r2=0.052)
    xy.cylinder((cx, cy, 6.83), (cx, cy, 6.92), 0.046, mats["gold_bronze"], 8, r2=0.012)


def _chinese_lantern(xy, cx, cy, z_hang_top, z_center, mats):
    """Large festive crimson-red oblate Chinese lantern (大红灯笼) with gold caps & silk tassel."""
    xy.cylinder((cx, cy, z_center + 0.52), (cx, cy, z_hang_top), 0.022, mats["gold_bronze"], 8)
    # Top and bottom golden drum collars
    xy.cylinder((cx, cy, z_center + 0.44), (cx, cy, z_center + 0.54), 0.28, mats["gold_bright"], 16)
    xy.cylinder((cx, cy, z_center - 0.53), (cx, cy, z_center - 0.43), 0.27, mats["gold_bright"], 16)

    # Smooth 6-band oblate crimson lantern body (horizontal radius = 0.72m, half-height = 0.46m)
    rings = (
        (-0.44, 0.28),
        (-0.32, 0.54),
        (-0.14, 0.69),
        (0.00, 0.73),
        (0.14, 0.69),
        (0.32, 0.54),
        (0.44, 0.28),
    )
    for (dz0, r0), (dz1, r1) in zip(rings, rings[1:]):
        xy.cylinder((cx, cy, z_center + dz0), (cx, cy, z_center + dz1), r0, mats["lantern_red"], 20, r2=r1)

    # Golden meridian ribs & hanging lower gold-and-red tassel
    for k in range(8):
        ang = tau * k / 8
        rx, ry = cx + 0.735 * cos(ang), cy + 0.735 * sin(ang)
        xy.beam((cx + 0.27 * cos(ang), cy + 0.27 * sin(ang), z_center + 0.44), (rx, ry, z_center), 0.018, 0.018, mats["gold_bright"])
        xy.beam((rx, ry, z_center), (cx + 0.26 * cos(ang), cy + 0.26 * sin(ang), z_center - 0.44), 0.018, 0.018, mats["gold_bright"])
    xy.cylinder((cx, cy, z_center - 0.64), (cx, cy, z_center - 0.52), 0.075, mats["gold_bright"], 10)
    xy.cylinder((cx, cy, z_center - 1.02), (cx, cy, z_center - 0.64), 0.095, mats["lantern_red"], 10, r2=0.065)
    xy.cylinder((cx, cy, z_center - 1.08), (cx, cy, z_center - 1.00), 0.088, mats["gold_bright"], 10)


def _security_tent_and_guard(xy, tx, ty, mats):
    """White pointed-pyramid campus security tent (白色尖顶帐篷) with dark-coated guard inside."""
    hw = 1.68
    z0 = 0.16
    z_eave = 2.24
    z_val = 2.04
    z_peak = 3.88

    # 4 white tubular corner legs + perimeter horizontal frame
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = tx + sx * hw, ty + sy * hw
            xy.cylinder((px, py, z0), (px, py, z_eave), 0.036, mats["sign_white"], 8)
    # Scalloped/valance white canvas skirt around eaves
    xy.box((tx, ty + hw, 0.5 * (z_val + z_eave)), (2 * hw + 0.06, 0.03, z_eave - z_val), mats["tent_white"])
    xy.box((tx, ty - hw, 0.5 * (z_val + z_eave)), (2 * hw + 0.06, 0.03, z_eave - z_val), mats["tent_white"])
    xy.box((tx + hw, ty, 0.5 * (z_val + z_eave)), (0.03, 2 * hw + 0.06, z_eave - z_val), mats["tent_white"])
    xy.box((tx - hw, ty, 0.5 * (z_val + z_eave)), (0.03, 2 * hw + 0.06, z_eave - z_val), mats["tent_white"])
    # Back/side canvas wind-curtain wall (warm cream-lit interior translucency in WDK_02_facade!)
    xy.box((tx - hw + 0.03, ty, 0.5 * (z0 + z_val)), (0.03, 2 * hw - 0.1, z_val - z0), mats["tent_cream"])
    xy.box((tx, ty - hw + 0.03, 0.5 * (z0 + z_val)), (2 * hw - 0.1, 0.03, z_val - z0), mats["tent_cream"])

    # Curved 2-tier pagoda pyramid canopy roof (eaves -> mid inflection -> sharp pinnacle at Z=3.88m)
    c0 = [
        (tx + hw, ty - hw, z_eave),
        (tx + hw, ty + hw, z_eave),
        (tx - hw, ty + hw, z_eave),
        (tx - hw, ty - hw, z_eave),
    ]
    hm = 0.72
    zm = 2.86
    c1 = [
        (tx + hm, ty - hm, zm),
        (tx + hm, ty + hm, zm),
        (tx - hm, ty + hm, zm),
        (tx - hm, ty - hm, zm),
    ]
    apex = (tx, ty, z_peak)
    verts = c0 + c1 + [apex]
    outer_faces = []
    inner_faces = []
    for k in range(4):
        kn = (k + 1) % 4
        outer_faces.append((k, kn, 4 + kn, 4 + k))
        outer_faces.append((4 + k, 4 + kn, 8))
        inner_faces.append((k, 4 + k, 4 + kn, kn))
        inner_faces.append((4 + k, 8, 4 + kn))
    xy.mesh(verts, outer_faces, mats["tent_white"], smooth=True)
    xy.mesh([(vx, vy, vz - 0.012) for vx, vy, vz in verts], inner_faces, mats["tent_cream"], smooth=False)
    xy.cylinder((tx, ty, z_peak - 0.05), (tx, ty, z_peak + 0.14), 0.035, mats["silver_col"], 8, r2=0.012)

    # Grounded security guard standing on duty at Z = +0.16m inside the tent
    gx, gy = tx + 0.35, ty - 0.25
    for sy_leg in (-0.10, 0.10):
        xy.box((gx, gy + sy_leg, z0 + 0.045), (0.24, 0.11, 0.09), mats["guard_coat"])
        xy.cylinder((gx, gy + sy_leg, z0 + 0.09), (gx, gy + sy_leg * 0.85, z0 + 0.86), 0.078, mats["guard_coat"], 8)
    xy.cylinder((gx, gy, z0 + 0.84), (gx, gy, z0 + 1.44), 0.185, mats["guard_coat"], 10, r2=0.165)
    for sy_arm in (-0.21, 0.21):
        xy.cylinder((gx, gy + sy_arm * 0.85, z0 + 1.38), (gx + 0.04, gy + sy_arm, z0 + 0.92), 0.058, mats["guard_coat"], 7)
    xy.cylinder((gx, gy, z0 + 1.44), (gx, gy, z0 + 1.64), 0.088, mats["skin"], 10)
    xy.cylinder((gx, gy, z0 + 1.60), (gx, gy, z0 + 1.71), 0.105, mats["guard_coat"], 10)


def _lane_barrier(xy, x0, y0, x1, y1, mats):
    """Movable white steel pedestrian/lane guide fence with red reflective top stripe."""
    n_p = 3
    for k in range(n_p + 1):
        t = k / n_p
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        if k in (0, n_p):
            xy.box((px, py, 0.185), (0.42, 0.36, 0.05), mats["charcoal_granite"])
        xy.cylinder((px, py, 0.18), (px, py, 1.00), 0.024, mats["sign_white"], 6)
    xy.beam((x0, y0, 0.96), (x1, y1, 0.96), 0.042, 0.055, mats["sign_white"])
    xy.beam((x0, y0, 0.88), (x1, y1, 0.88), 0.044, 0.045, mats["crimson"])
    xy.beam((x0, y0, 0.32), (x1, y1, 0.32), 0.038, 0.040, mats["sign_white"])
    bars = 14
    for i in range(1, bars):
        t = i / bars
        bx, by = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        xy.cylinder((bx, by, 0.32), (bx, by, 0.87), 0.012, mats["sign_white"], 5)


def build_landmark(ir, root):
    """Build CUMT (Beijing) wide-span silver arch gate, glazed guard booth, tent & magnolia lamps."""
    mats = {
        "arch_silver": ir.mat("XY_L_ArchSilver", "#a6adb3", kind="metal", rough=0.33, metal=0.62),
        "arch_edge": ir.mat("XY_L_ArchFascia", "#bac1c7", kind="metal", rough=0.29, metal=0.68),
        "arch_soffit": ir.mat("XY_L_ArchSoffit", "#858d94", kind="metal", rough=0.40, metal=0.52),
        "arch_seam": ir.mat("XY_L_ArchSeam", "#42484f", kind="metal", rough=0.50, metal=0.36),
        "silver_col": ir.mat("XY_L_StainlessCol", "#c4cbd0", kind="metal", rough=0.24, metal=0.78),
        "charcoal_granite": ir.mat("XY_L_AbutGranite", "#35383d", kind="plain", rough=0.62, metal=0.06),
        "granite_seam": ir.mat("XY_L_AbutSeam", "#23262a", kind="plain", rough=0.74, metal=0.04),
        "plaza_stone": ir.mat("XY_L_PlazaStone", "#989a97", kind="plain", rough=0.76, metal=0.0),
        "plaza_band": ir.mat("XY_L_PlazaBand", "#767977", kind="plain", rough=0.78, metal=0.0),
        "booth_glass": ir.mat("XY_L_BoothGlass", "#557476", kind="glass", rough=0.08, metal=0.08),
        "booth_frame": ir.mat("XY_L_BoothFrame", "#262c31", kind="metal", rough=0.38, metal=0.45),
        "booth_in": ir.mat("XY_L_BoothInterior", "#24292e", kind="plain", rough=0.72, metal=0.03),
        "crimson": ir.mat("XY_L_CUMTCrimson", "#841e24", kind="paint", rough=0.30, metal=0.12),
        "lantern_red": ir.mat("XY_L_LanternRed", "#c92422", kind="paint", rough=0.32, metal=0.06, emit=0.18),
        "gold_bronze": ir.mat("XY_L_GoldBronze", "#b98c32", kind="metal", rough=0.32, metal=0.70),
        "gold_bright": ir.mat("XY_L_GoldBright", "#dfb23c", kind="metal", rough=0.26, metal=0.76),
        "magnolia_globe": ir.mat("XY_L_MagnoliaGlobe", "#e8dfc7", kind="paint", rough=0.32, metal=0.04, emit=0.32),
        "cream_pole": ir.mat("XY_L_CreamPole", "#dcdad2", kind="paint", rough=0.36, metal=0.12),
        "plinth_stone": ir.mat("XY_L_LampPlinth", "#bfb8a8", kind="plain", rough=0.72, metal=0.0),
        "sign_white": ir.mat("XY_L_SignWhite", "#e8e8e3", kind="paint", rough=0.30, metal=0.06),
        "tent_white": ir.mat("XY_L_TentWhite", "#e2e3df", kind="plain", rough=0.56, metal=0.0),
        "tent_cream": ir.mat("XY_L_TentCream", "#cfc5ad", kind="plain", rough=0.64, metal=0.0),
        "bollard_yel": ir.mat("XY_L_BollardYellow", "#d8ad28", kind="paint", rough=0.38, metal=0.08),
        "coffer_led": ir.mat("XY_L_CofferLED", "#e8dec4", kind="plain", rough=0.34, emit=0.45),
        "guard_coat": ir.mat("XY_L_GuardCoat", "#20242a", kind="plain", rough=0.80, metal=0.0),
        "skin": ir.mat("XY_L_GuardSkin", "#bf8a6a", kind="plain", rough=0.64, metal=0.0),
        "notice_blue": ir.mat("XY_L_NoticeBlue", "#28588e", kind="paint", rough=0.36, metal=0.06),
    }

    # Xueyuan Road local child scope (+Y_xy = heading 348.02 deg NNW, -X_xy = WSW into CUMT gate)
    xy = root.child((0.0, 0.0, 0.0), radians(11.98))

    # =========================================================================
    # 0. GATEWAY FORECOURT GRANITE PAVING (x_xy in [-33.5, -5.25], y_xy in [-17.6, +11.4])
    # =========================================================================
    px0, px1 = -33.50, -5.28
    py0, py1 = -17.60, 17.40
    xy.box((0.5 * (px0 + px1), 0.5 * (py0 + py1), 0.06), (px1 - px0, py1 - py0, 0.20), mats["plaza_stone"])
    for y_drv in (-10.6, -7.0, 1.0, 4.6):
        xy.box((-19.4, y_drv, 0.162), (27.8, 0.65, 0.004), mats["plaza_band"])
    for x_band in (-7.5, -13.2, -19.5, -26.2, -31.8):
        xy.box((x_band, -3.10, 0.162), (0.72, 28.0, 0.004), mats["plaza_band"])

    # =========================================================================
    # 1. CUMT WIDE-SPAN CRESCENT/PARABOLIC SILVER ARCH CANOPY
    # Estimate from the shared arch-to-lamp sightline and the east gate
    # profile. In the northbound view the near lip passes behind the lamp.
    yc = 0.41
    z_ground = 0.16
    a_out, h_out = 16.37, 7.40
    a_in, h_in = 15.90, 6.62
    ax0, ax1 = -17.95, -11.28

    def arch_out(th):
        return (yc - a_out * cos(th), z_ground + h_out * sin(th))

    def arch_in(th):
        return (yc - a_in * cos(th), z_ground + h_in * sin(th))

    n_seg = 56
    verts = []
    # 4 longitudinal curves: 0=(ax0, in), 1=(ax0, out), 2=(ax1, in), 3=(ax1, out)
    for xv in (ax0, ax1):
        for fn in (arch_in, arch_out):
            for k in range(n_seg + 1):
                th = pi * k / n_seg
                yv, zv = fn(th)
                verts.append((xv, yv, zv))

    m_ring = n_seg + 1
    o_w_in, o_w_out, o_e_in, o_e_out = 0, m_ring, 2 * m_ring, 3 * m_ring
    faces, f_mats, smooth = [], [], []
    for k in range(n_seg):
        # Outer silver top shell (+R / +Z normal)
        faces.append((o_w_out + k, o_e_out + k, o_e_out + k + 1, o_w_out + k + 1))
        f_mats.append(mats["arch_silver"])
        smooth.append(True)
        # Inner curved silver soffit (-R / -Z normal)
        faces.append((o_w_in + k, o_w_in + k + 1, o_e_in + k + 1, o_e_in + k))
        f_mats.append(mats["arch_soffit"])
        smooth.append(True)
        # East road-facing fascia (+X_xy normal, facing Xueyuan Rd & Gate camera!)
        faces.append((o_e_in + k, o_e_in + k + 1, o_e_out + k + 1, o_e_out + k))
        f_mats.append(mats["arch_edge"])
        smooth.append(True)
        # West campus-facing fascia (-X_xy normal)
        faces.append((o_w_in + k, o_w_out + k, o_w_out + k + 1, o_w_in + k + 1))
        f_mats.append(mats["arch_edge"])
        smooth.append(True)
    # Ground base caps at South (k=0) and North (k=n_seg) toes
    faces.append((o_w_in, o_e_in, o_e_out, o_w_out))
    f_mats.append(mats["arch_seam"])
    smooth.append(False)
    faces.append((o_w_in + n_seg, o_w_out + n_seg, o_e_out + n_seg, o_e_in + n_seg))
    f_mats.append(mats["arch_seam"])
    smooth.append(False)
    xy.mesh(verts, faces, f_mats, smooth=smooth)

    # Crisp dark panel reveal seams & projecting outer lip along the East/West arch brows
    for k in range(n_seg):
        th0, th1 = pi * k / n_seg, pi * (k + 1) / n_seg
        yo0, zo0 = arch_out(th0)
        yo1, zo1 = arch_out(th1)
        yi0, zi0 = arch_in(th0)
        yi1, zi1 = arch_in(th1)
        for x_rim in (ax1 + 0.03, ax0 - 0.03):
            xy.beam((x_rim, yo0, zo0 - 0.05), (x_rim, yo1, zo1 - 0.05), 0.10, 0.12, mats["arch_edge"])
            xy.beam((x_rim, yi0, zi0 + 0.05), (x_rim, yi1, zi1 + 0.05), 0.08, 0.09, mats["arch_seam"])
        # Transverse soffit panel seams & 14 recessed dark coffer downlight bays under the arch!
        if 4 <= k <= n_seg - 4 and k % 4 == 0:
            thm = 0.5 * (th0 + th1)
            ym, zm = arch_in(thm)
            xy.box((0.5 * (ax0 + ax1), ym, zm + 0.03), (2.85, 0.62, 0.08), mats["arch_seam"])
            xy.box((0.5 * (ax0 + ax1), ym, zm + 0.005), (2.45, 0.44, 0.03), mats["coffer_led"])

    # Dark charcoal-granite abutment wing pavilions tucked beneath South & North arch haunches
    for ya_ab, yb_ab, is_north in ((-14.40, -10.35, False), (10.65, 15.28, True)):
        ym_ab = 0.5 * (ya_ab + yb_ab)
        yw_ab = yb_ab - ya_ab
        xy.box((-15.40, ym_ab, 1.50), (4.86, yw_ab, 2.68), mats["charcoal_granite"])
        xy.box((-15.40, ym_ab, 2.87), (5.00, yw_ab + 0.12, 0.10), mats["granite_seam"])
        y_in_w = yb_ab + 0.02 if not is_north else ya_ab - 0.02
        xy.box((-14.6, y_in_w, 1.72), (1.35, 0.08, 1.05), mats["booth_glass"])
        for xr in (-17.65, -13.15):
            xy.beam((xr, ya_ab + 0.40, 3.44), (xr, yb_ab - 0.40, 3.44), 0.04, 0.04, mats["silver_col"])
        xy.beam((-17.65, y_in_w, 3.44), (-13.15, y_in_w, 3.44), 0.04, 0.04, mats["silver_col"])
        for px_r in (-17.65, -15.40, -13.15):
            xy.cylinder((px_r, y_in_w, 2.90), (px_r, y_in_w, 3.46), 0.022, mats["silver_col"], 6)
        if is_north:
            # Dark return at the haunch and a lower, separate pedestrian
            # inspection canopy between the north abutment and the drive.
            xy.box((-12.17, ym_ab, 1.51), (1.66, yw_ab, 2.70), mats["charcoal_granite"])
            for z in (.54, 1.18, 1.82, 2.46):
                xy.box((-11.33, ym_ab, z), (.035, yw_ab, .023), mats["granite_seam"])
            for y in (11.72, 13.29, 14.90):
                xy.box((-11.33, y, 1.51), (.033, .028, 2.68), mats["granite_seam"])
            xy.box((-13.51, 8.82, 3.04), (7.38, 4.97, .26), mats["booth_frame"])
            xy.box((-13.51, 8.82, 3.19), (7.54, 5.06, .055), mats["arch_soffit"])
            for xp in (-16.74, -10.25):
                for yp in (6.68, 10.44):
                    xy.box((xp,yp,1.56),(.122,.122,2.80),mats["booth_frame"])
                    xy.box((xp,yp,.32),(.25,.25,.32),mats["charcoal_granite"])
            for y in (7.08,8.79,10.0):
                xy.box((-13.62,y,2.89),(4.95,.12,.065),mats["coffer_led"])
                xy.box((-12.46,y,.65),(1.18,.24,.98),mats["arch_soffit"])
                xy.box((-11.85,y,1.07),(.052,.17,.14),mats["notice_blue"])
            xy.box((-10.22,10.41,1.39),(.10,.95,1.49),mats["sign_white"])
            xy.box((-10.15,10.41,1.91),(.045,.91,.28),mats["notice_blue"])
            xy.box((-11.30, 11.28, 1.82), (0.05, 0.46, 1.75), mats["sign_white"])
            xy.text_3d(
                "安全科学与工程学院",
                (-11.25, 11.28, 1.82),
                0.14,
                mats["booth_frame"],
                local_yaw=pi * 0.5,
                max_width=0.40,
                depth=0.015,
            )

    # Perforated dark wind screen set behind the turnstiles. Keep the viewing
    # corridor between the booth and the gate attendant open from the road.
    for y in (6.68,10.42):
        xy.box((-13.38,y,1.59),(6.24,.06,.72),mats["booth_glass"])
        xy.box((-13.38,y,.67),(6.24,.09,.88),mats["booth_frame"])
        for z in (1.14,2.03,2.68):
            xy.box((-13.38,y,z),(6.27,.107,.072),mats["arch_soffit"])
        for k in range(8):
            xy.box((-16.42+k*.87,y,1.89),(.046,.10,1.85),mats["booth_frame"])
    for y in (7.35,8.21,9.45):
        xy.box((-10.32,y,2.46),(.114,.047,.49),mats["booth_frame"])
    xy.box((-10.32,8.55,2.19),(.126,3.79,.066),mats["booth_frame"])
    xy.box((-10.29,8.42,2.79),(.13,3.75,.258),mats["booth_frame"])
    # 6 Slender brushed-stainless cylindrical columns supporting the arch soffit!
    def soffit_z_at(yv):
        u = max(-0.995, min(0.995, (yv - yc) / a_in))
        return z_ground + h_in * sqrt(max(0.0, 1.0 - u * u))

    for y_col, z_col_bot in ((-10.75, 2.88), (-4.15, 3.20), (0.35, 3.20), (11.03, 2.88)):
        x_list = (-13.60, -17.20) if abs(y_col - yc) > 4.0 else (-13.55,)
        if abs(y_col + 4.15) < 0.1:
            x_list = (-13.55, -17.25)
        z_top_c = soffit_z_at(y_col) + 0.08
        for xc_p in x_list:
            xy.cylinder((xc_p, y_col, z_col_bot), (xc_p, y_col, z_top_c), 0.168, mats["silver_col"], 18)
            xy.cylinder((xc_p, y_col, z_col_bot), (xc_p, y_col, z_col_bot + 0.10), 0.205, mats["arch_seam"], 18)

    # Two large festive crimson-red Chinese lanterns suspended under the arch!
    for y_lan in (-6.55, 2.95):
        z_sof = soffit_z_at(y_lan)
        _chinese_lantern(xy, -15.25, y_lan, z_sof + 0.04, z_sof - 0.84, mats)

    # 6 Calligraphic Crimson 3D Characters "中 国 矿 业 大 学" mounted on double-leg brackets atop arch!
    for y_ch, ch_txt in (
        (-7.75, "中"),
        (-5.35, "国"),
        (-2.95, "矿"),
        (-0.55, "业"),
        (1.85, "大"),
        (4.25, "学"),
    ):
        u_o = (y_ch - yc) / a_out
        z_arch_top = z_ground + h_out * sqrt(max(0.0, 1.0 - u_o * u_o))
        x_ch = -11.74
        for dy_leg in (-0.22, 0.22):
            xy.cylinder((x_ch - 0.06, y_ch + dy_leg, z_arch_top - 0.06), (x_ch, y_ch + dy_leg, z_arch_top + 0.50), 0.022, mats["silver_col"], 6)
            xy.cylinder((x_ch - 0.45, y_ch + dy_leg, z_arch_top - 0.08), (x_ch - 0.02, y_ch + dy_leg, z_arch_top + 0.42), 0.018, mats["silver_col"], 6)
        xy.text_3d(
            ch_txt,
            (x_ch + 0.08, y_ch, z_arch_top + 0.64),
            0.82,
            mats["crimson"],
            local_yaw=pi * 0.5,
            bold=True,
            depth=0.10,
        )

    # =========================================================================
    # 2. CENTRAL GLAZED SECURITY GUARD PAVILION (Z = 0.18..3.22m, < 0.43x arch crest!)
    # =========================================================================
    bx0, bx1 = -17.75, -13.20
    by0, by1 = -4.25, 0.45
    bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
    bdx, bdy = bx1 - bx0, by1 - by0

    xy.box((bcx, bcy, 0.25), (bdx + 0.14, bdy + 0.14, 0.18), mats["charcoal_granite"])
    xy.box((bcx, bcy, 3.16), (bdx + 0.18, bdy + 0.18, 0.14), mats["booth_frame"])
    xy.box((bcx - 0.35, bcy, 0.80), (bdx - 1.4, bdy - 1.2, 0.92), mats["booth_in"])
    xy.box((bcx - 0.75, bcy, 1.68), (0.65, 2.00, 1.72), mats["booth_in"])
    # Single thin panes keep the interior legible from both approach directions.
    corners = ((bx0,by0), (bx1,by0), (bx1,by1), (bx0,by1))
    for k,(x,y) in enumerate(corners):
        u,v = corners[(k+1)%4]
        xy.quad((x,y,.34),(u,v,.34),(u,v,3.09),(x,y,3.09),mats["booth_glass"])
    xy.box((bcx,bcy,3.07),(bdx-.42,bdy-.32,.04),mats["arch_soffit"])
    xy.box((bx1-.51,bcy,1.18),(.65,4.24,.081),mats["arch_silver"])
    for z in (1.16,1.24):
        xy.box((bx1+.02,bcy,z),(.021,bdy,.035),mats["sign_white"])

    for zm_b in (0.92, 1.70, 2.48, 3.08):
        for x in (bx0, bx1):
            xy.box((x,bcy,zm_b),(.064,bdy,.052),mats["booth_frame"])
        for y in (by0,by1):
            xy.box((bcx,y,zm_b),(bdx,.064,.052),mats["booth_frame"])
    for ym_b in (-4.22, -3.05, -1.90, -0.75, 0.42):
        xy.box((bx1 + 0.01, ym_b, 1.72), (0.07, 0.07, 2.82), mats["booth_frame"])
        xy.box((bx0 - 0.01, ym_b, 1.72), (0.07, 0.07, 2.82), mats["booth_frame"])
    for xm_b in (-17.72, -16.22, -14.72, -13.23):
        xy.box((xm_b, by0 - 0.01, 1.72), (0.07, 0.07, 2.82), mats["booth_frame"])
        xy.box((xm_b, by1 + 0.01, 1.72), (0.07, 0.07, 2.82), mats["booth_frame"])

    ex_s = bx1 + 0.04
    xy.cylinder((ex_s - 0.02, bcy, 2.14), (ex_s + 0.03, bcy, 2.14), 0.58, mats["sign_white"], 28)
    xy.cylinder((ex_s + 0.01, bcy, 2.14), (ex_s + 0.045, bcy, 2.14), 0.51, mats["crimson"], 28)
    xy.cylinder((ex_s + 0.03, bcy, 2.14), (ex_s + 0.056, bcy, 2.14), 0.34, mats["sign_white"], 24)
    xy.cylinder((ex_s + 0.045, bcy, 2.14), (ex_s + 0.066, bcy, 2.14), 0.30, mats["crimson"], 24)
    for sgn in (-1.0, 1.0):
        xy.beam((ex_s + 0.070, bcy - sgn * 0.15, 2.04),
                (ex_s + 0.070, bcy + sgn * 0.14, 2.25), 0.012, 0.030, mats["sign_white"])
        xy.beam((ex_s + 0.071, bcy + sgn * 0.04, 2.08),
                (ex_s + 0.071, bcy + sgn * 0.20, 2.17), 0.012, 0.040, mats["sign_white"])
    xy.cylinder((ex_s + 0.068, bcy, 2.05), (ex_s + 0.068, bcy, 2.28), 0.026, mats["sign_white"], 8, r2=0.048)
    xy.text_3d("1909", (ex_s + 0.076, bcy, 1.94), 0.082, mats["sign_white"], local_yaw=pi * 0.5, bold=True, depth=0.012)

    # Two-section long white-and-red movable driveway barriers stretching across the deep forecourt!
    for x_a, y_a, x_b, y_b in (
        (-5.85, -10.85, -9.60, -10.55), (-9.75, -10.54, -13.45, -10.25),
        (-5.85, -4.85, -9.50, -4.55), (-9.65, -4.54, -13.25, -4.25),
        (-5.85, 0.55, -9.50, 0.50), (-9.65, 0.50, -13.20, 0.42),
        (-5.85, 4.35, -9.65, 4.45), (-9.80, 4.46, -13.45, 4.55),
        (-5.55, 6.75, -9.15, 6.85),
    ):
        _lane_barrier(xy, x_a, y_a, x_b, y_b, mats)

    for yb_bol in (-13.6, -12.2, -7.8, -6.4, -5.1, 7.2, 8.4):
        xy.cylinder((-5.52, yb_bol, 0.16), (-5.52, yb_bol, 0.58), 0.075, mats["bollard_yel"], 10)
        xy.cylinder((-5.52, yb_bol, 0.44), (-5.52, yb_bol, 0.52), 0.078, mats["granite_seam"], 10)

    for y in (4.91,6.39):
        xy.box((-11.85,y,.39),(.045,.045,.46),mats["booth_frame"])
    xy.box((-11.85, 5.65, 0.98), (0.08, 1.85, 0.92), mats["sign_white"])
    xy.box((-11.81, 5.15, 0.98), (0.04, 0.78, 0.78), mats["crimson"])
    xy.box((-11.81, 6.10, 0.98), (0.04, 0.78, 0.78), mats["notice_blue"])

    # Signature white pointed-pyramid security tent & standing guard at (x_xy=-20.8, y_xy=+3.55)
    _security_tent_and_guard(xy, -15.65, 3.55, mats)

    # =========================================================================
    # 3. PAIR OF 9-GLOBE GOLDEN MAGNOLIA STREETLAMPS (校门侧可见玉兰灯)
    # =========================================================================
    _magnolia_lamp(xy, -6.65, 10.15, mats)
    _magnolia_lamp(xy, -8.85, -13.15, mats)
