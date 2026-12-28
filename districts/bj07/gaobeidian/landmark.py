"""BJ07 C11 `gaobeidian` landmarks — Upgraded high-voltage towers + power lines, distant skyline & through-arch inner street.

Key BJ07 upgrades:
  1. High-Voltage Transmission Towers & Overhead Lines (`补高压塔`):
     - Double-circuit 4-tier lattice pylons with 6 tapered cross-arms, hanging porcelain insulator strings (`绝缘子串`),
       lightning ground peak, and sagging multi-wire catenary high-voltage transmission spans in BOTH Sub-Site A
       (`(108, 52)` -> `(216, 53.5)`) and Sub-Site B (`(86, -4.0)` -> `(18, -62.0)`, sweeping diagonally above the
       `高碑店古家具街` gatehouse roof just as in `E12_facade`!).
  2. Distant Articulated Building Cluster (`远端楼群` in `E12_axis`):
     - Replaces the 2 blank horizon cubes with fenestrated mid-rise curtain-wall office & stepped residential towers
       featuring horizontal spandrels, dark window grids, vertical cores, and rooftop crowns.
  3. Through-Arch Inner Antique Furniture Street (`门楼下内街` in `E12_facade`):
     - Adds stone drum bases (`抱鼓石`) & carved stone courtyard lions/stools at the gatehouse & wing piers, and
       transforms the inner street (`xb in [34, 174]`) seen through the 3 archway portals into a detailed 2-story
       classical grey-brick & white-plaster antique street with 1F glazed red-wood lattice shopfronts, crimson columns,
       painted friezes, 2F lattice windows, gold-lettered shop plaques, vertical hanging signboards & red lanterns!
     - Preserves all 4 registered `storefront.display` bays (`0 / 4` blocked!).
"""
from __future__ import annotations

from beijing_assets.storefront import display as storefront_display
from street import site_a_scope, site_b_scope


def _palette(ir):
    return {
        # Sub-Site A: Viaduct, acoustic gallery, gantry, pylons & distant skyline
        "via_conc": ir.mat("GBD_L_ViaductConc", "#9d9a92", kind="plain", rough=0.78),
        "via_conc_dk": ir.mat("GBD_L_ViaductShadow", "#737069", kind="plain", rough=0.82),
        "acoustic_cream": ir.mat("GBD_L_AcousticCream", "#dddad1", kind="plain", rough=0.52),
        "acoustic_rib": ir.mat("GBD_L_AcousticRib", "#b5b2a9", kind="metal", rough=0.44, metal=0.28),
        "acoustic_slot": ir.mat("GBD_L_AcousticWindow", "#2a353f", kind="facade_glass", rough=0.12),
        "gantry_steel": ir.mat("GBD_L_GantrySteel", "#9aa1a8", kind="metal", rough=0.38, metal=0.65),
        "sign_green": ir.mat("GBD_L_HighwayGreen", "#1c6841", kind="paint", rough=0.36),
        "sign_amber": ir.mat("GBD_L_GantryAmber", "#3a3528", kind="plain", rough=0.45),
        "pylon_steel": ir.mat("GBD_L_PylonSteel", "#788088", kind="metal", rough=0.42, metal=0.58),
        "insulator": ir.mat("GBD_L_Insulator", "#4b555c", kind="plain", rough=0.48),
        "cable_wire": ir.mat("GBD_L_PowerCable", "#3f444a", kind="metal", rough=0.45, metal=0.50),
        "dist_glass": ir.mat("GBD_L_DistOfficeGlass", "#2f475c", kind="facade_glass", rough=0.09, metal=0.26),
        "dist_wall": ir.mat("GBD_L_DistWall", "#cfc8bc", kind="plain", rough=0.68),
        "dist_warm": ir.mat("GBD_L_DistSandstone", "#c4b29c", kind="plain", rough=0.70),
        "dist_trim": ir.mat("GBD_L_DistTrim", "#eae6dd", kind="plain", rough=0.58),
        # Sub-Site B: Traditional Beijing classical archway & grey-brick antique street
        "qing_brick": ir.mat("GBD_L_QingBrick", "#827e78", kind="plain", rough=0.78),
        "qing_brick_dk": ir.mat("GBD_L_QingBrickDark", "#585550", kind="plain", rough=0.82),
        "stone_base": ir.mat("GBD_L_CarvedStone", "#b9b5ac", kind="plain", rough=0.72),
        "pillar_red": ir.mat("GBD_L_ImperialRed", "#9e2b27", kind="paint", rough=0.40),
        "window_red": ir.mat("GBD_L_LatticeRed", "#8c2826", kind="paint", rough=0.44),
        "caihua_teal": ir.mat("GBD_L_CaihuaTeal", "#2a6259", kind="paint", rough=0.48),
        "caihua_blue": ir.mat("GBD_L_CaihuaBlue", "#22467a", kind="paint", rough=0.46),
        "plaque_royal": ir.mat("GBD_L_PlaqueBlue", "#1b449c", kind="paint", rough=0.34),
        "plaque_gold": ir.mat("GBD_L_PlaqueGold", "#e2b23b", kind="metal", rough=0.32, metal=0.48, emit=0.16),
        "roof_tile": ir.mat("GBD_L_GreyRoofTile", "#43464b", kind="plain", rough=0.74),
        "roof_ridge": ir.mat("GBD_L_RoofRidge", "#686b70", kind="plain", rough=0.68),
        "lantern_red": ir.mat("GBD_L_LanternRed", "#c92722", kind="plain", rough=0.38, emit=0.35),
        "shop_glass": ir.mat("GBD_L_ShopGlass", "#25333d", kind="glass", rough=0.07),
        "shop_wood": ir.mat("GBD_L_Rosewood", "#5c2e22", kind="plain", rough=0.58),
        "shop_warm": ir.mat("GBD_L_ShopWarm", "#dfae68", kind="plain", rough=0.48, emit=0.28),
        "white_wall": ir.mat("GBD_L_CourtyardWhite", "#e4e2dc", kind="plain", rough=0.68),
    }


def _quad_v(scope, x0, y0, x1, y1, z0, z1, mat):
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _lattice_transmission_pylon(
    scope,
    mat_steel: int,
    mat_ins: int,
    cx: float,
    cy: float,
    height: float = 34.5,
    arm_along_x: bool = False,
) -> list[tuple[float, float, float]]:
    """Double-circuit 4-leg lattice high-voltage pylon with 6 cross-arms & hanging insulator strings (`补高压塔`)."""
    scale_h = height / 34.5
    tiers = (
        (0.0, 2.95),
        (9.5 * scale_h, 2.10),
        (18.5 * scale_h, 1.42),
        (25.5 * scale_h, 1.05),
        (31.5 * scale_h, 0.78),
        (height, 0.42),
    )
    for ti in range(len(tiers) - 1):
        z0, w0 = tiers[ti]
        z1, w1 = tiers[ti + 1]
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                scope.beam((cx + sx * w0, cy + sy * w0, z0), (cx + sx * w1, cy + sy * w1, z1), 0.15, 0.15, mat_steel)
        zm = 0.5 * (z0 + z1)
        wm = 0.5 * (w0 + w1)
        for s_side in (-1.0, 1.0):
            scope.beam((cx - w1, cy + s_side * w1, z1), (cx + w1, cy + s_side * w1, z1), 0.10, 0.10, mat_steel)
            scope.beam((cx + s_side * w1, cy - w1, z1), (cx + s_side * w1, cy + w1, z1), 0.10, 0.10, mat_steel)
            # Double-X lattice diagonals per tier for crisp silhouette against sky
            scope.beam((cx - w0, cy + s_side * w0, z0), (cx + wm, cy + s_side * wm, zm), 0.075, 0.075, mat_steel)
            scope.beam((cx + w0, cy + s_side * w0, z0), (cx - wm, cy + s_side * wm, zm), 0.075, 0.075, mat_steel)
            scope.beam((cx - wm, cy + s_side * wm, zm), (cx + w1, cy + s_side * w1, z1), 0.07, 0.07, mat_steel)
            scope.beam((cx + wm, cy + s_side * wm, zm), (cx - w1, cy + s_side * w1, z1), 0.07, 0.07, mat_steel)
            scope.beam((cx + s_side * w0, cy - w0, z0), (cx + s_side * wm, cy + wm, zm), 0.075, 0.075, mat_steel)
            scope.beam((cx + s_side * w0, cy + w0, z0), (cx + s_side * wm, cy - wm, zm), 0.075, 0.075, mat_steel)

    tips: list[tuple[float, float, float]] = []
    for za_raw, span_a in ((21.2, 5.2), (26.4, 4.5), (31.4, 3.7)):
        za = za_raw * scale_h
        if arm_along_x:
            scope.beam((cx - span_a, cy, za), (cx + span_a, cy, za), 0.16, 0.22, mat_steel)
            for sgn in (-1.0, 1.0):
                tx, ty = cx + sgn * (span_a - 0.18), cy
                scope.beam((cx + sgn * 0.95, cy, za + 1.35), (tx, ty, za), 0.09, 0.09, mat_steel)
                # Hanging insulator string (`1.45 m` drop)
                scope.cylinder((tx, ty, za - 1.42), (tx, ty, za), 0.09, mat_ins, 8)
                tips.append((tx, ty, za - 1.40))
        else:
            scope.beam((cx, cy - span_a, za), (cx, cy + span_a, za), 0.16, 0.22, mat_steel)
            for sgn in (-1.0, 1.0):
                tx, ty = cx, cy + sgn * (span_a - 0.18)
                scope.beam((cx, cy + sgn * 0.95, za + 1.35), (tx, ty, za), 0.09, 0.09, mat_steel)
                scope.cylinder((tx, ty, za - 1.42), (tx, ty, za), 0.09, mat_ins, 8)
                tips.append((tx, ty, za - 1.40))
    # Top lightning ground peaktip
    tips.append((cx, cy, height))
    return tips


def _power_line_span(scope, tips_a: list[tuple[float, float, float]], tips_b: list[tuple[float, float, float]], mat_cable: int, sag: float = 1.65) -> None:
    """Sagging multi-segment catenary high-voltage transmission cables between two pylons."""
    n_seg = 6
    for p0, p1 in zip(tips_a, tips_b):
        pts = []
        for k in range(n_seg + 1):
            u = k / n_seg
            s_drop = 4.0 * sag * u * (1.0 - u)
            pts.append((
                p0[0] + (p1[0] - p0[0]) * u,
                p0[1] + (p1[1] - p0[1]) * u,
                p0[2] + (p1[2] - p0[2]) * u - s_drop,
            ))
        for a, b in zip(pts, pts[1:]):
            scope.beam(a, b, 0.032, 0.032, mat_cable)


def _articulated_distant_building(sa, p, cx: float, cy: float, wx: float, wy: float, z_top: float, wall_mat: int, glass_mat: int, office: bool = False) -> None:
    """Fenestrated mid/high-rise building for `E12_axis` distant skyline (`远端楼群`)."""
    sa.box((cx, cy, 0.5 * z_top), (wx, wy, z_top), wall_mat)
    sa.box((cx, cy, z_top + 0.45), (wx + 0.5, wy + 0.5, 0.90), p["dist_trim"])
    sa.box((cx - 0.15 * wx, cy, z_top + 1.65), (0.48 * wx, 0.52 * wy, 1.80), p["acoustic_rib"] if office else wall_mat)
    step_z = 3.6 if office else 3.1
    n_fl = max(3, int((z_top - 4.0) // step_z))
    y_south = cy - 0.5 * wy - 0.05
    x_west = cx - 0.5 * wx - 0.05
    for fi in range(n_fl):
        fz0 = 3.8 + fi * step_z
        fz1 = fz0 + (2.4 if office else 1.85)
        sa.box((cx, y_south + 0.02, fz0 - 0.18), (wx + 0.2, 0.16, 0.24), p["dist_trim"])
        if office:
            _quad_v(sa, cx - 0.46 * wx, y_south, cx + 0.46 * wx, y_south, fz0, fz1, glass_mat)
            _quad_v(sa, x_west, cy + 0.44 * wy, x_west, cy - 0.44 * wy, fz0, fz1, glass_mat)
        else:
            n_col = max(3, int(wx // 4.8))
            bw = (wx - 2.0) / n_col
            for ci in range(n_col):
                bx0 = cx - 0.5 * wx + 1.0 + ci * bw + 0.35
                _quad_v(sa, bx0, y_south, bx0 + bw - 0.7, y_south, fz0, fz1, glass_mat)
            for ry in (-0.28 * wy, 0.28 * wy):
                _quad_v(sa, x_west, cy + ry + 1.2, x_west, cy + ry - 1.2, fz0, fz1, glass_mat)


def _build_site_a_landmarks(sa, p) -> None:
    """Sub-Site A (`E12_axis`): Batong Line Elevated Acoustic Gallery, Gantry, Twin High-Voltage Pylons & Distant Cluster."""
    xa0, xa1 = -92.0, 236.0
    xam, xspan = 0.5 * (xa0 + xa1), xa1 - xa0
    yc = 31.5

    # 1. Concrete T-Piers every 24 m (`Z = 0.0..6.2 m`) + Continuous Prestressed Box Girder (`Z = 6.1..8.0 m`)
    for px in range(-84, 235, 24):
        fpx = float(px)
        sa.box((fpx, yc, 0.45), (2.8, 3.6, 0.90), p["via_conc_dk"])
        sa.box((fpx, yc, 3.15), (1.85, 2.55, 5.10), p["via_conc"])
        sa.box((fpx, yc, 5.85), (2.15, 7.6, 0.78), p["via_conc"])
        sa.box((fpx, yc, 6.15), (2.25, 9.2, 0.34), p["via_conc_dk"])

    sa.box((xam, yc, 6.65), (xspan, 6.4, 0.82), p["via_conc_dk"])
    sa.box((xam, yc, 7.45), (xspan, 8.6, 0.85), p["via_conc"])
    sa.box((xam, yc, 7.98), (xspan, 9.8, 0.26), p["via_conc"])

    # 2. Signature Batong Line Cream-White Acoustic Sound-Barrier Gallery (`Z = 8.10..11.55 m`, `E12_axis` left!)
    for side in (-1.0, 1.0):
        yw = yc + side * 4.72
        sa.box((xam, yw, 8.58), (xspan, 0.22, 0.96), p["acoustic_cream"])
        sa.box((xam, yw, 10.72), (xspan, 0.22, 1.12), p["acoustic_cream"])
        sa.box((xam, yw + side * (-0.04), 9.61), (xspan - 0.4, 0.12, 1.10), p["acoustic_slot"])
        sa.beam((xa0, yw, 11.26), (xa1, yw, 11.26), 0.38, 0.24, p["acoustic_cream"])
        sa.box((xam, yw - side * 0.45, 11.52), (xspan, 0.95, 0.16), p["acoustic_cream"])

    for rx in range(int(xa0) + 2, int(xa1), 3):
        frx = float(rx)
        sa.box((frx, yc - 4.78, 9.75), (0.24, 0.28, 3.30), p["acoustic_rib"])
        if rx % 6 == 0:
            sa.box((frx, yc + 4.78, 9.75), (0.24, 0.28, 3.30), p["acoustic_rib"])

    # 3. Overhead Galvanized Truss Traffic-Sign Gantry across Jingtong Expressway (`xa = 94.0 m`)
    gx = 94.0
    for gy_leg in (3.6, 25.8):
        sa.cylinder((gx - 0.35, gy_leg, 0.15), (gx - 0.35, gy_leg, 7.55), 0.14, p["gantry_steel"], 10)
        sa.cylinder((gx + 0.35, gy_leg, 0.15), (gx + 0.35, gy_leg, 7.55), 0.14, p["gantry_steel"], 10)
    sa.beam((gx, 3.4, 7.35), (gx, 26.0, 7.35), 0.65, 0.18, p["gantry_steel"])
    sa.beam((gx, 3.4, 6.45), (gx, 26.0, 6.45), 0.65, 0.18, p["gantry_steel"])
    for ky in range(4, 26, 2):
        sa.beam((gx, float(ky), 6.45), (gx, float(ky) + 2.0, 7.35), 0.12, 0.10, p["gantry_steel"])
    sa.box((gx - 0.42, 11.2, 6.95), (0.14, 4.6, 1.85), p["sign_amber"])
    sa.box((gx - 0.50, 11.2, 7.25), (0.04, 3.8, 0.42), p["plaque_gold"])
    sa.cylinder((186.0, 3.6, 0.15), (186.0, 3.6, 6.8), 0.14, p["gantry_steel"], 8)
    sa.beam((186.0, 3.6, 6.4), (186.0, 11.5, 6.4), 0.16, 0.18, p["gantry_steel"])
    sa.box((185.85, 8.2, 6.4), (0.10, 4.4, 2.1), p["sign_green"])

    # 4. Twin High-Voltage Lattice Transmission Pylons + Catenary Power Lines (`补高压塔`)!
    tips_p0 = _lattice_transmission_pylon(sa, p["pylon_steel"], p["insulator"], -18.0, 51.0, height=34.5)
    tips_p1 = _lattice_transmission_pylon(sa, p["pylon_steel"], p["insulator"], 108.0, 52.0, height=35.0)
    tips_p2 = _lattice_transmission_pylon(sa, p["pylon_steel"], p["insulator"], 214.0, 53.2, height=34.0)
    _power_line_span(sa, tips_p0, tips_p1, p["cable_wire"], sag=1.75)
    _power_line_span(sa, tips_p1, tips_p2, p["cable_wire"], sag=1.60)

    # 5. Articulated Distant Office & Residential Cluster (`远端楼群` above viaduct & flanking corridor ahead!)
    _articulated_distant_building(sa, p, 168.0, 54.0, 26.0, 17.0, 30.0, p["dist_glass"], p["dist_glass"], office=True)
    _articulated_distant_building(sa, p, 198.0, 49.5, 22.0, 15.0, 34.5, p["dist_warm"], p["dist_glass"], office=False)
    _articulated_distant_building(sa, p, 224.0, 45.0, 24.0, 16.0, 38.0, p["dist_wall"], p["dist_glass"], office=False)


def _pitched_classical_roof(sb, p, x_mid: float, y_mid: float, span_x: float, span_y: float, z_eave: float, z_ridge: float, upturn: float = 0.65) -> None:
    """Traditional Beijing grey-tile hip-and-gable roof (`歇山飞檐坡顶`) with upturned corner eaves & ridge finials."""
    hx, hy = 0.5 * span_x, 0.5 * span_y
    ry = max(0.8, hy - hx * 0.65)
    sb.box((x_mid, y_mid, z_eave - 0.34), (span_x - 1.3, span_y - 1.3, 0.42), p["caihua_teal"])
    sb.box((x_mid, y_mid, z_eave - 0.08), (span_x - 0.7, span_y - 0.7, 0.22), p["pillar_red"])
    v = [
        (x_mid - hx, y_mid - hy, z_eave + 0.12),
        (x_mid + hx, y_mid - hy, z_eave + 0.12),
        (x_mid + hx, y_mid + hy, z_eave + 0.12),
        (x_mid - hx, y_mid + hy, z_eave + 0.12),
        (x_mid, y_mid - ry, z_ridge),
        (x_mid, y_mid + ry, z_ridge),
    ]
    faces = ((0, 3, 5, 4), (1, 4, 5, 2), (0, 1, 4), (2, 5, 3))
    sb.mesh(v, faces, p["roof_tile"])
    sb.box((x_mid, y_mid, z_ridge + 0.18), (0.38, 2.0 * ry + 0.5, 0.38), p["roof_ridge"])
    for sy in (-1.0, 1.0):
        sb.box((x_mid, y_mid + sy * (ry + 0.18), z_ridge + 0.52), (0.44, 0.46, 0.62), p["roof_ridge"])
        for sx in (-1.0, 1.0):
            c_base = (x_mid + sx * (hx - 0.4), y_mid + sy * (hy - 0.4), z_eave + 0.24)
            c_tip = (x_mid + sx * (hx + 0.75), y_mid + sy * (hy + 0.85), z_eave + 0.24 + upturn)
            sb.beam((x_mid, y_mid + sy * ry, z_ridge), c_base, 0.26, 0.24, p["roof_ridge"])
            sb.beam(c_base, c_tip, 0.30, 0.26, p["roof_ridge"])


def _chinese_lantern(sb, p, x: float, y: float, z: float, scale: float = 1.0) -> None:
    """Festive crimson & gold hanging palace lantern (`红灯笼`)."""
    sb.cylinder((x, y, z + 0.34 * scale), (x, y, z + 0.65 * scale), 0.025 * scale, p["plaque_gold"], 6)
    sb.cylinder((x, y, z + 0.26 * scale), (x, y, z + 0.35 * scale), 0.24 * scale, p["plaque_gold"], 10)
    sb.cylinder((x, y, z - 0.26 * scale), (x, y, z + 0.26 * scale), 0.46 * scale, p["lantern_red"], 14)
    sb.cylinder((x, y, z - 0.35 * scale), (x, y, z - 0.26 * scale), 0.24 * scale, p["plaque_gold"], 10)
    sb.cylinder((x, y, z - 0.62 * scale), (x, y, z - 0.35 * scale), 0.06 * scale, p["pillar_red"], 8)


def _stone_drum_and_lion(sb, p, x: float, y: float, z0: float = 0.0) -> None:
    """Traditional Beijing carved stone drum pier block (`抱鼓石`) at classical doorway."""
    sb.box((x, y, z0 + 0.18), (0.62, 0.34, 0.36), p["stone_base"])
    sb.cylinder((x - 0.06, y - 0.16, z0 + 0.56), (x - 0.06, y + 0.16, z0 + 0.56), 0.26, p["stone_base"], 12)


def _build_inner_antique_street_buildings(sb, p) -> None:
    """Detailed 2F Classical Grey-Brick & Courtyard-White Shopfronts visible through the 3 Archway Portals (`门楼下内街`)!"""
    shop_names_n = ("明清古典家具", "京作红木馆", "紫檀博古轩", "皇木艺术坊", "古韵楠木堂")
    shop_names_s = ("老北京榆木坊", "宫廷红木艺苑", "太师椅博物馆", "京华古玩字画", "盛世雕漆阁")

    for side in (-1.0, 1.0):
        names = shop_names_n if side > 0 else shop_names_s
        y_face = side * 10.25       # Front shopfront line facing inner street sidewalk (`yb = ±5.7..10.2`)
        y_center = side * 15.65     # Building depth `10.8 m` (`±10.25 .. ±21.05`)
        yaw_sign = -0.5 * 3.14159265 + side * (-0.5 * 3.14159265)  # Faces toward `yb = 0` street centerline

        for k_s, (bx0, bspan) in enumerate(((35.0, 22.0), (59.0, 24.0), (85.0, 24.0), (111.0, 25.0), (138.0, 26.0))):
            bxm = bx0 + 0.5 * bspan
            wall_m = p["qing_brick"] if k_s % 2 == 0 else p["white_wall"]
            z_eave = 8.75 if k_s % 2 == 0 else 8.35

            # Main 2-story classical masonry body & painted teal-blue belt frieze (`腰线彩画`)
            sb.box((bxm, y_center, 0.5 * z_eave), (bspan, 10.8, z_eave), wall_m)
            sb.box((bxm, y_face - side * 0.14, 4.32), (bspan + 0.3, 0.32, 0.44), p["caihua_teal"])
            _pitched_classical_roof(sb, p, bxm, y_center, bspan + 1.8, 12.6, z_eave, z_eave + 1.85, upturn=0.45)

            # 4 bays per building: crimson columns, 1F dark glazed antique shopfronts + warm glow, 2F red lattice windows!
            n_bays = 4
            bay_w = (bspan - 1.2) / n_bays
            for bi in range(n_bays + 1):
                cx_p = bx0 + 0.6 + bi * bay_w
                sb.cylinder((cx_p, y_face - side * 0.16, 0.15), (cx_p, y_face - side * 0.16, z_eave - 0.15), 0.16, p["pillar_red"], 10)
                if bi < n_bays:
                    bx_bay = cx_p + 0.5 * bay_w
                    # 1F antique display window + warm interior backing + red-wood lattice door frame
                    sb.box((bx_bay, y_face + side * 0.35, 2.05), (bay_w - 0.7, 0.45, 3.35), p["shop_warm"] if bi % 2 == 0 else p["shop_wood"])
                    if side > 0:
                        _quad_v(sb, bx_bay - 0.5 * (bay_w - 0.65), y_face - 0.06, bx_bay + 0.5 * (bay_w - 0.65), y_face - 0.06, 0.22, 3.68, p["shop_glass"])
                    else:
                        _quad_v(sb, bx_bay + 0.5 * (bay_w - 0.65), y_face + 0.06, bx_bay - 0.5 * (bay_w - 0.65), y_face + 0.06, 0.22, 3.68, p["shop_glass"])
                    sb.box((bx_bay, y_face - side * 0.09, 2.02), (0.10, 0.08, 3.42), p["window_red"])
                    sb.box((bx_bay, y_face - side * 0.09, 3.74), (bay_w - 0.55, 0.14, 0.18), p["window_red"])

                    # 2F traditional red-framed lattice windows (`Z = 5.15..7.25 m`)
                    sb.box((bx_bay, y_face - side * 0.08, 6.20), (bay_w - 1.35, 0.18, 2.05), p["window_red"])
                    sb.box((bx_bay, y_face - side * 0.12, 6.20), (bay_w - 1.62, 0.10, 1.78), p["shop_glass"])
                    sb.box((bx_bay, y_face - side * 0.16, 6.20), (bay_w - 1.58, 0.06, 0.07), p["window_red"])

                    # Hanging festive red palace lanterns under shopfront eave (`近中景两侧红灯笼列`)
                    if k_s < 3 and bi in (0, 2):
                        _chinese_lantern(sb, p, bx_bay, y_face - side * 0.65, 3.82, scale=0.62)

            # Horizontal gold-on-black / rosewood plaque over building center + projecting vertical shop banner (`招幌`)!
            sb.box((bxm, y_face - side * 0.24, 4.18), (6.4, 0.22, 0.78), p["qing_brick_dk"])
            if k_s < 3:
                sb.text_3d(
                    names[k_s],
                    (bxm, y_face - side * 0.38, 4.18),
                    0.34,
                    p["plaque_gold"],
                    local_yaw=0.0 if side < 0 else 3.14159265,
                    max_width=5.6,
                    bold=True,
                    depth=0.03,
                )
            # Projecting perpendicular antique-shop banner visible directly down the archway vista!
            y_ban = y_face - side * 1.05
            sb.beam((bx0 + 2.2, y_face, 5.35), (bx0 + 2.2, y_ban - side * 0.45, 5.35), 0.10, 0.10, p["pillar_red"])
            sb.box((bx0 + 2.2, y_ban, 4.15), (0.20, 0.82, 2.25), p["pillar_red"] if k_s % 2 == 0 else p["plaque_royal"])
            sb.box((bx0 + 2.2, y_ban, 4.15), (0.24, 0.64, 1.98), p["plaque_gold"])

    # Far eastern street-end classical pavilion (`xb = 176, yb = 0`) closing the distant through-arch horizon cleanly
    sb.box((178.0, 0.0, 5.2), (10.0, 22.0, 10.4), p["qing_brick"])
    _pitched_classical_roof(sb, p, 178.0, 0.0, 12.2, 24.4, 10.4, 12.8, upturn=0.55)


def _build_site_b_landmarks(sb, p) -> None:
    """Sub-Site B (`E12_facade`): `高碑店古家具街` Gatehouse, 2F Classical Wings, Inner Street & Twin High-Voltage Pylons."""
    gx0, gx1 = 23.2, 30.8
    gxm = 0.5 * (gx0 + gx1)

    # 1. Central 3-Bay Monumental Gatehouse (`yb in [-12.0, +12.0], Z = 0.0..15.2 m`)
    for py_pier, pw_y in ((-10.85, 2.30), (-5.40, 1.35), (5.40, 1.35), (10.85, 2.30)):
        sb.box((gxm, py_pier, 0.32), (7.8, pw_y + 0.24, 0.64), p["stone_base"])
        sb.box((gxm, py_pier, 2.55), (7.5, pw_y, 4.30), p["qing_brick_dk"])
        for cx_col in (gx0 - 0.15, gx1 + 0.15):
            sb.cylinder((cx_col, py_pier, 0.0), (cx_col, py_pier, 0.58), 0.44, p["stone_base"], 12)
            sb.cylinder((cx_col, py_pier, 0.58), (cx_col, py_pier, 12.15), 0.34, p["pillar_red"], 14)
            # Painted blue-green `箍头彩画` collar around column below intermediate eave (`E12_facade` detail!)
            sb.cylinder((cx_col, py_pier, 4.15), (cx_col, py_pier, 5.10), 0.365, p["caihua_blue"], 14)
        # Carved stone drum blocks (`抱鼓石`) flanking the front portal columns (`Z = 0.00 m` grounded!)
        _stone_drum_and_lion(sb, p, gx0 - 0.72, py_pier, z0=0.0)

    sb.box((gxm, 0.0, 4.98), (7.6, 24.2, 0.92), p["caihua_blue"])
    sb.box((gx0 - 0.22, 0.0, 5.02), (0.22, 23.8, 0.68), p["caihua_teal"])
    sb.box((gx0 - 0.38, 0.0, 5.12), (0.14, 4.6, 0.64), p["qing_brick_dk"])
    sb.text_3d("古韵新风", (gx0 - 0.48, 0.0, 5.12), 0.34, p["plaque_gold"], local_yaw=-1.5707963, max_width=3.8, bold=True, depth=0.04)

    pent_v = [
        (gx0 - 1.58, -12.6, 5.48), (gx0 + 0.15, -12.2, 6.08),
        (gx0 + 0.15, 12.2, 6.08), (gx0 - 1.58, 12.6, 5.48),
    ]
    sb.mesh(pent_v, ((0, 3, 2, 1),), p["roof_tile"])
    sb.box((gx0 - 1.54, 0.0, 5.42), (0.20, 25.2, 0.16), p["pillar_red"])

    for ly_lan in (-7.85, -3.25, 3.25, 7.85):
        _chinese_lantern(sb, p, gx0 - 0.35, ly_lan, 4.18)

    sb.box((gxm, 0.0, 8.90), (7.4, 23.6, 6.90), p["qing_brick"])
    for wy_c in (-9.0, -4.5, 0.0, 4.5, 9.0):
        sb.box((gx0 - 0.08, wy_c, 7.75), (0.22, 2.25, 2.35), p["window_red"])
        sb.box((gx0 - 0.16, wy_c, 7.75), (0.12, 1.98, 2.08), p["shop_glass"])
        sb.box((gx0 - 0.22, wy_c, 7.75), (0.08, 2.02, 0.08), p["window_red"])
        sb.box((gx0 - 0.22, wy_c, 7.75), (0.08, 0.08, 2.12), p["window_red"])
    for wy_top in (-9.0, 9.0):
        sb.box((gx0 - 0.08, wy_top, 10.75), (0.20, 2.10, 1.20), p["window_red"])
        sb.box((gx0 - 0.15, wy_top, 10.75), (0.10, 1.86, 0.98), p["shop_glass"])

    # Royal-Blue & Gold-Framed Imperial Plaque (`高碑店古家具街` + gold subtitle line)
    sb.box((gx0 - 0.20, 0.0, 10.60), (0.24, 14.6, 2.36), p["plaque_gold"])
    sb.box((gx0 - 0.30, 0.0, 10.60), (0.16, 13.9, 1.88), p["plaque_royal"])
    sb.cylinder((gx0 - 0.40, 5.85, 10.35), (gx0 - 0.40, 5.85, 10.85), 0.32, p["lantern_red"], 10)
    sb.text_3d("高碑店古家具街", (gx0 - 0.40, -0.55, 10.78), 1.02, p["plaque_gold"], local_yaw=-1.5707963, max_width=11.4, bold=True, depth=0.09)
    sb.box((gx0 - 0.39, -0.55, 9.95), (0.04, 10.2, 0.12), p["plaque_gold"])

    _pitched_classical_roof(sb, p, gxm, 0.0, 10.8, 27.6, 12.40, 15.10, upturn=0.88)

    for side_s, stxt in ((1.0, "古典红木馆"), (-1.0, "紫檀艺术轩")):
        sy_sh = side_s * 10.45
        sb.box((gx0 - 0.14, sy_sh, 3.65), (0.24, 3.10, 0.68), p["shop_wood"])
        sb.text_3d(stxt, (gx0 - 0.28, sy_sh, 3.65), 0.28, p["plaque_gold"], local_yaw=-1.5707963, max_width=2.7, bold=True, depth=0.03)
        sb.box((gx0 - 0.06, sy_sh, 1.65), (0.14, 2.65, 3.10), p["shop_glass"])

    # 2. Symmetric 2-Story Grey-Brick (`青砖`) Classical Wings (`yb in [±12.0, ±34.4]`, 4 `storefront.display` bays!)
    disp_tones = (p["shop_wood"], p["plaque_gold"], p["pillar_red"], p["stone_base"])
    shop_idx = 1
    for side in (-1.0, 1.0):
        wy0, wy1 = (12.0, 34.4) if side > 0 else (-34.4, -12.0)
        wym, wyspan = 0.5 * (wy0 + wy1), wy1 - wy0
        wx0, wx1 = 23.8, 31.2
        wxm = 0.5 * (wx0 + wx1)

        sb.box((29.3, wym, 4.85), (3.8, wyspan, 9.70), p["qing_brick"])
        sb.box((25.6, wym, 7.15), (3.6, wyspan, 4.90), p["qing_brick"])
        sb.box((25.6, wym, 4.55), (3.7, wyspan + 0.3, 0.48), p["caihua_teal"])
        sb.box((wx0 - 0.12, wym, 4.55), (0.18, wyspan, 0.56), p["caihua_blue"])

        bay_ys = [wy0 + (k + 0.5) * (wyspan / 3.0) for k in range(3)]
        for k_p in range(4):
            py_w = wy0 + k_p * (wyspan / 3.0)
            sb.cylinder((wx0 - 0.08, py_w, 0.0), (wx0 - 0.08, py_w, 9.35), 0.24, p["pillar_red"], 12)
        sb.quad((wx0, wy1, 0.15), (wx0, wy0, 0.15), (wx0, wy0, 4.25), (wx0, wy1, 4.25), p["shop_glass"])

        for b_i, by_c in enumerate(bay_ys):
            for dy_w in (-1.65, 1.65):
                sb.box((wx0 - 0.06, by_c + dy_w, 6.75), (0.18, 1.95, 2.25), p["window_red"])
                sb.box((wx0 - 0.12, by_c + dy_w, 6.75), (0.10, 1.72, 1.98), p["shop_glass"])
                sb.box((wx0 - 0.16, by_c + dy_w, 6.75), (0.06, 1.74, 0.07), p["window_red"])
            if b_i < 2:
                storefront_display(
                    sb.child((wx0 + 0.15, by_c, 0.15), -1.5707963),
                    3.40,
                    shop_idx,
                    p["shop_wood"],
                    p["shop_warm"],
                    p["stone_base"],
                    disp_tones,
                    clear_depth=2.30,
                )
                shop_idx += 1

        # Traditional stone table & carved stone lions along the wing plinth (`E12_facade` right forecourt detail!)
        for sy_orn in (wy0 + 2.2, wy1 - 2.2):
            _stone_drum_and_lion(sb, p, 22.95, sy_orn, z0=0.14)
        if side < 0:
            sb.cylinder((22.55, -27.0, 0.14), (22.55, -27.0, 0.78), 0.52, p["stone_base"], 12)
            for dy_st in (-0.85, 0.85):
                sb.cylinder((22.55, -27.0 + dy_st, 0.14), (22.55, -27.0 + dy_st, 0.52), 0.22, p["stone_base"], 10)

        _pitched_classical_roof(sb, p, wxm, wym, 9.4, wyspan + 2.2, 9.35, 10.65, upturn=0.55)
        for mc in range(11):
            my_c = wy0 + 1.0 + mc * 2.05
            sb.box((wx0 + 0.35, my_c, 10.65), (0.36, 1.15, 0.65), p["qing_brick"])
            sb.box((wx0 + 0.35, my_c, 11.02), (0.42, 1.24, 0.14), p["white_wall"])

    # Far-right white courtyard wall with grey-tile coping (`yb in [-58.0, -35.5], xb in [25.0, 42.0]`)
    sb.box((33.5, -46.8, 1.55), (17.0, 22.4, 2.80), p["white_wall"])
    sb.box((24.9, -46.8, 3.05), (0.55, 22.8, 0.32), p["roof_tile"])

    # 3. Detailed Through-Arch Inner Antique Furniture Street (`门楼下内街`, `xb in [35.0, 178.0]`)!
    _build_inner_antique_street_buildings(sb, p)

    # 4. High-Voltage Lattice Transmission Pylons & Overhead Diagonal Power Lines above Gatehouse Roof (`补高压塔`, `E12_facade`!)
    tips_b0 = _lattice_transmission_pylon(sb, p["pylon_steel"], p["insulator"], 136.0, 44.0, height=35.0, arm_along_x=True)
    tips_b1 = _lattice_transmission_pylon(sb, p["pylon_steel"], p["insulator"], 86.0, -3.8, height=35.5, arm_along_x=True)
    tips_b2 = _lattice_transmission_pylon(sb, p["pylon_steel"], p["insulator"], 18.0, -62.0, height=35.0, arm_along_x=True)
    _power_line_span(sb, tips_b0, tips_b1, p["cable_wire"], sag=1.35)
    _power_line_span(sb, tips_b1, tips_b2, p["cable_wire"], sag=1.45)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_site_a_landmarks(site_a_scope(root), p)
    _build_site_b_landmarks(site_b_scope(root), p)
