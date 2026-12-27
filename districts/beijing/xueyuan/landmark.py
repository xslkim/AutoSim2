"""China University of Mining & Technology (Beijing) East Arch Gate & Magnolia Lamps (A06 xueyuan).

Local ENU coordinate contract (`origin = (-9389.3, 9417.2, 0.0)`, `rotation_deg = 0.0`):
  Authored inside `xy = root.child((0.0, 0.0, 0.0), radians(11.98))` so:
    +Y_xy = NNW along Xueyuan Road (`WDK_02_axis`),
    +X_xy = ENE toward Xueyuan Road carriageways,
    -X_xy = WSW into CUMT East Gate (`WDK_02_facade`).
  All geometry stays strictly inside x_xy in [-32.0, -5.2], y_xy in [-18.2, +9.4].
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
    # 0. GATEWAY FORECOURT GRANITE PAVING (x_xy in [-31.5, -5.25], y_xy in [-17.6, +9.1])
    # =========================================================================
    px0, px1 = -31.50, -5.28
    py0, py1 = -17.60, 9.10
    xy.box((0.5 * (px0 + px1), 0.5 * (py0 + py1), 0.06), (px1 - px0, py1 - py0, 0.20), mats["plaza_stone"])
    # Driveway stone runner strips through South Exit (-9.2) and North Entry (+2.0) lanes
    for y_drv in (-11.0, -7.4, 0.2, 3.8):
        xy.box((-18.4, y_drv, 0.162), (25.8, 0.65, 0.004), mats["plaza_band"])
    for x_band in (-7.2, -13.8, -20.5, -27.2):
        xy.box((x_band, -4.25, 0.162), (0.72, 25.8, 0.004), mats["plaza_band"])

    # =========================================================================
    # 1. CUMT WIDE-SPAN CRESCENT/PARABOLIC SILVER ARCH CANOPY (crest Z=8.86m at y_xy=-3.60)
    # =========================================================================
    yc = -3.60
    z_ground = 0.16
    a_out, h_out = 12.82, 8.70   # Outer curve: y in [-16.42, +9.22], peak Z = 8.86m
    a_in, h_in = 12.38, 7.82     # Inner soffit: y in [-15.98, +8.78], peak Z = 7.98m
    ax0, ax1 = -13.55, -8.45     # 5.10 m deep vaulted arch deck

    def arch_out(th):
        return (yc - a_out * cos(th), z_ground + h_out * sin(th))

    def arch_in(th):
        return (yc - a_in * cos(th), z_ground + h_in * sin(th))

    n_seg = 32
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
        if 4 <= k <= n_seg - 4 and k % 2 == 0:
            thm = 0.5 * (th0 + th1)
            ym, zm = arch_in(thm)
            xy.box((0.5 * (ax0 + ax1), ym, zm + 0.03), (2.85, 0.68, 0.09), mats["arch_seam"])
            xy.box((0.5 * (ax0 + ax1), ym, zm + 0.005), (2.45, 0.48, 0.03), mats["coffer_led"])

    # Dark charcoal-granite abutment wing pavilions tucked beneath South & North arch haunches
    for ya_ab, yb_ab, is_north in ((-15.90, -12.35, False), (5.15, 8.70, True)):
        ym_ab = 0.5 * (ya_ab + yb_ab)
        yw_ab = yb_ab - ya_ab
        xy.box((-11.00, ym_ab, 1.60), (4.86, yw_ab, 2.88), mats["charcoal_granite"])
        xy.box((-11.00, ym_ab, 3.07), (5.00, yw_ab + 0.12, 0.10), mats["granite_seam"])
        # Recessed service window on inner driveway face + stainless flat-roof balustrade railings
        y_in_w = yb_ab + 0.02 if not is_north else ya_ab - 0.02
        xy.box((-10.2, y_in_w, 1.85), (1.35, 0.08, 1.15), mats["booth_glass"])
        for xr in (-13.25, -8.75):
            xy.beam((xr, ya_ab + 0.45, 3.68), (xr, yb_ab - 0.45, 3.68), 0.04, 0.04, mats["silver_col"])
        xy.beam((-13.25, y_in_w, 3.68), (-8.75, y_in_w, 3.68), 0.04, 0.04, mats["silver_col"])
        for px_r in (-13.25, -11.0, -8.75):
            xy.cylinder((px_r, y_in_w, 3.10), (px_r, y_in_w, 3.70), 0.022, mats["silver_col"], 6)
        if is_north:
            # Vertical white institutional nameplate on North abutment road-facing wall (WDK_02_facade right!)
            xy.box((-8.54, 6.25, 1.95), (0.05, 0.48, 1.85), mats["sign_white"])
            xy.text_3d(
                "安全科学与工程学院",
                (-8.50, 6.25, 1.95),
                0.15,
                mats["booth_frame"],
                local_yaw=pi * 0.5,
                max_width=0.42,
                depth=0.015,
            )

    # 6 Slender brushed-stainless cylindrical columns (3 front/back pairs) supporting the arch soffit!
    def soffit_z_at(yv):
        u = max(-0.995, min(0.995, (yv - yc) / a_in))
        return z_ground + h_in * sqrt(max(0.0, 1.0 - u * u))

    for y_col, z_col_bot in ((-12.80, 3.08), (-5.80, 3.36), (-1.40, 3.36), (5.60, 3.08)):
        # Outer abutment pairs + central guardhouse front columns (6 prominent columns total, plus rear symmetry)
        x_list = (-9.25, -12.75) if abs(y_col - yc) > 4.0 else (-9.20,)
        if abs(y_col + 5.80) < 0.1:
            x_list = (-9.20, -12.80)
        z_top_c = soffit_z_at(y_col) + 0.08
        for xc_p in x_list:
            xy.cylinder((xc_p, y_col, z_col_bot), (xc_p, y_col, z_top_c), 0.175, mats["silver_col"], 18)
            xy.cylinder((xc_p, y_col, z_col_bot), (xc_p, y_col, z_col_bot + 0.10), 0.215, mats["arch_seam"], 18)

    # Two large festive crimson-red Chinese lanterns suspended under the arch!
    for y_lan in (-8.20, 1.00):
        z_sof = soffit_z_at(y_lan)
        _chinese_lantern(xy, -10.80, y_lan, z_sof + 0.04, z_sof - 0.92, mats)

    # 6 Calligraphic Crimson 3D Characters "中 国 矿 业 大 学" mounted on double-leg brackets atop arch!
    # local_yaw = +pi/2 in xy scope faces +X_xy (toward Xueyuan Rd) and advances along +Y_xy (left-to-right!)
    for y_ch, ch_txt in (
        (-9.60, "中"),
        (-7.20, "国"),
        (-4.80, "矿"),
        (-2.40, "业"),
        (0.00, "大"),
        (2.40, "学"),
    ):
        u_o = (y_ch - yc) / a_out
        z_arch_top = z_ground + h_out * sqrt(max(0.0, 1.0 - u_o * u_o))
        x_ch = -8.72
        # Twin slender galvanized steel pin-legs + rear diagonal brace supporting each character
        for dy_leg in (-0.24, 0.24):
            xy.cylinder((x_ch - 0.06, y_ch + dy_leg, z_arch_top - 0.06), (x_ch, y_ch + dy_leg, z_arch_top + 0.58), 0.022, mats["silver_col"], 6)
            xy.cylinder((x_ch - 0.48, y_ch + dy_leg, z_arch_top - 0.08), (x_ch - 0.02, y_ch + dy_leg, z_arch_top + 0.48), 0.018, mats["silver_col"], 6)
        xy.text_3d(
            ch_txt,
            (x_ch + 0.08, y_ch, z_arch_top + 0.72),
            1.04,
            mats["crimson"],
            local_yaw=pi * 0.5,
            bold=True,
            depth=0.11,
        )

    # =========================================================================
    # 2. CENTRAL GLAZED SECURITY GUARD PAVILION (Z = 0.18..3.38m, 2.6x below arch crest!)
    # =========================================================================
    bx0, bx1 = -13.35, -8.80
    by0, by1 = -6.05, -1.15
    bcx, bcy = 0.5 * (bx0 + bx1), 0.5 * (by0 + by1)
    bdx, bdy = bx1 - bx0, by1 - by0

    # Granite base plinth, interior security desk/ceiling, clear tinted glass walls & mullion grid
    xy.box((bcx, bcy, 0.25), (bdx + 0.14, bdy + 0.14, 0.18), mats["charcoal_granite"])
    xy.box((bcx, bcy, 3.31), (bdx + 0.18, bdy + 0.18, 0.14), mats["booth_frame"])
    xy.box((bcx - 0.35, bcy, 0.82), (bdx - 1.4, bdy - 1.2, 0.96), mats["booth_in"])
    xy.box((bcx - 0.75, bcy, 1.75), (0.65, 2.10, 1.85), mats["booth_in"])
    xy.box((bcx, bcy, 1.80), (bdx, bdy, 2.94), mats["booth_glass"])

    for zm_b in (0.95, 1.78, 2.62, 3.22):
        xy.box((bcx, bcy, zm_b), (bdx + 0.06, bdy + 0.06, 0.065), mats["booth_frame"])
    for ym_b in (-6.02, -4.82, -3.60, -2.38, -1.18):
        xy.box((bx1 + 0.01, ym_b, 1.80), (0.07, 0.07, 2.98), mats["booth_frame"])
        xy.box((bx0 - 0.01, ym_b, 1.80), (0.07, 0.07, 2.98), mats["booth_frame"])
    for xm_b in (-13.32, -11.82, -10.32, -8.83):
        xy.box((xm_b, by0 - 0.01, 1.80), (0.07, 0.07, 2.98), mats["booth_frame"])
        xy.box((xm_b, by1 + 0.01, 1.80), (0.07, 0.07, 2.98), mats["booth_frame"])

    # Circular crimson-and-white CUMT University Seal mounted on east glass front (x_xy=-8.75, Z=2.24m)
    ex_s = bx1 + 0.04
    xy.cylinder((ex_s - 0.02, yc, 2.24), (ex_s + 0.03, yc, 2.24), 0.60, mats["sign_white"], 24)
    xy.cylinder((ex_s + 0.01, yc, 2.24), (ex_s + 0.045, yc, 2.24), 0.52, mats["crimson"], 24)
    xy.cylinder((ex_s + 0.03, yc, 2.24), (ex_s + 0.058, yc, 2.24), 0.34, mats["sign_white"], 22)
    xy.cylinder((ex_s + 0.05, yc, 2.24), (ex_s + 0.072, yc, 2.24), 0.22, mats["crimson"], 3)
    xy.text_3d("1909", (ex_s + 0.078, yc, 2.04), 0.09, mats["sign_white"], local_yaw=pi * 0.5, bold=True, depth=0.012)

    # White-and-red movable driveway barriers, yellow-black bollards, notice boards & white pyramid tent!
    _lane_barrier(xy, -5.85, -11.95, -9.20, -11.45, mats)
    _lane_barrier(xy, -5.85, -6.45, -8.90, -5.95, mats)
    _lane_barrier(xy, -5.85, -1.05, -8.85, -1.25, mats)
    _lane_barrier(xy, -5.85, 2.35, -9.50, 2.55, mats)
    _lane_barrier(xy, -5.55, 4.95, -8.40, 5.15, mats)

    for yb_bol in (-14.2, -13.1, -8.8, -7.5, -6.3, 5.6, 6.8):
        xy.cylinder((-5.52, yb_bol, 0.16), (-5.52, yb_bol, 0.58), 0.075, mats["bollard_yel"], 10)
        xy.cylinder((-5.52, yb_bol, 0.44), (-5.52, yb_bol, 0.52), 0.078, mats["granite_seam"], 10)

    # Campus entry notice boards flanking north pedestrian wicket (y_xy in [3.1, 4.9])
    xy.box((-8.55, 4.05, 0.98), (0.08, 1.85, 0.92), mats["sign_white"])
    xy.box((-8.51, 3.55, 0.98), (0.04, 0.78, 0.78), mats["crimson"])
    xy.box((-8.51, 4.50, 0.98), (0.04, 0.78, 0.78), mats["notice_blue"])

    # Signature white pointed-pyramid security tent & standing guard at (x_xy=-16.8, y_xy=+2.15)
    _security_tent_and_guard(xy, -16.80, 2.15, mats)

    # =========================================================================
    # 3. PAIR OF 9-GLOBE GOLDEN MAGNOLIA STREETLAMPS (校门侧可见玉兰灯)
    # =========================================================================
    _magnolia_lamp(xy, -6.16, 7.45, mats)
    _magnolia_lamp(xy, -6.16, -15.10, mats)
