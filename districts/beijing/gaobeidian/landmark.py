"""Landmarks for BJ06 C11 `gaobeidian` — split cleanly across Sub-Site A (`E12_axis`) & Sub-Site B (`E12_facade`).

Sub-Site A (`site_a_scope`, `E12_axis` at `(5636.5, -1102.1)`):
  - Subway Batong Line (`地铁八通线`) continuous elevated concrete box-girder viaduct on T-piers (`ya = +31.5 m`)
    crowned by the signature cream-white enclosed acoustic sound-barrier gallery with horizontal window slots (`Z = 8.0..11.4 m`).
  - Overhead galvanized steel lattice traffic-sign gantry spanning Jingtong Expressway (`xa = +96.0 m`),
    distant steel high-voltage transmission tower (`xa = +108.0, ya = +54.0`), and distant office/residential blocks.

Sub-Site B (`site_b_scope`, `E12_facade` at `(5183.0, -1893.5)`):
  - Monumental 3-bay 3-story traditional Beijing painted gatehouse (`高碑店古家具街`, `xb in [+23.0, +31.2]`)
    with crimson columns, `旋子彩画` blue-green-gold painted beams, overhanging grey-tile intermediate & upturned
    main hip-and-gable roofs (`Z = 15.0 m`), 4 hanging red lanterns, royal-blue & gold plaque `高碑店古家具街`,
    flanking 2-story grey-brick (`青砖`) pitched-roof commercial wings with 4 `storefront.display` antique shopfronts,
    inner classical furniture street buildings visible through the open central archway, and lattice transmission pylon behind.
"""
from __future__ import annotations

import math

from beijing_assets.storefront import display as storefront_display
from street import site_a_scope, site_b_scope


def _palette(ir):
    return {
        # Sub-Site A: Viaduct, acoustic gallery, gantry & pylon
        "via_conc": ir.mat("GBD_L_ViaductConc", "#9d9a92", kind="plain", rough=0.78),
        "via_conc_dk": ir.mat("GBD_L_ViaductShadow", "#737069", kind="plain", rough=0.82),
        "acoustic_cream": ir.mat("GBD_L_AcousticCream", "#dddad1", kind="plain", rough=0.52),
        "acoustic_rib": ir.mat("GBD_L_AcousticRib", "#b5b2a9", kind="metal", rough=0.44, metal=0.28),
        "acoustic_slot": ir.mat("GBD_L_AcousticWindow", "#2a353f", kind="facade_glass", rough=0.12),
        "gantry_steel": ir.mat("GBD_L_GantrySteel", "#9aa1a8", kind="metal", rough=0.38, metal=0.65),
        "sign_green": ir.mat("GBD_L_HighwayGreen", "#1c6841", kind="paint", rough=0.36),
        "sign_amber": ir.mat("GBD_L_GantryAmber", "#3a3528", kind="plain", rough=0.45),
        "pylon_steel": ir.mat("GBD_L_PylonSteel", "#7f868d", kind="metal", rough=0.44, metal=0.58),
        "dist_glass": ir.mat("GBD_L_DistOfficeGlass", "#344c61", kind="facade_glass", rough=0.10, metal=0.25),
        "dist_wall": ir.mat("GBD_L_DistWall", "#c9c3b8", kind="plain", rough=0.70),
        # Sub-Site B: Traditional Beijing classical archway & grey-brick street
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


def _lattice_transmission_pylon(scope, mat_steel: int, cx: float, cy: float, height: float = 33.0) -> None:
    """ tapered 4-leg steel lattice high-voltage transmission tower visible in BOTH `E12_axis` & `E12_facade`!"""
    tiers = ((0.0, 2.8), (11.0, 1.9), (21.0, 1.25), (27.5, 0.92), (height, 0.62))
    for ti in range(len(tiers) - 1):
        z0, w0 = tiers[ti]
        z1, w1 = tiers[ti + 1]
        for sx in (-1.0, 1.0):
            for sy in (-1.0, 1.0):
                p0 = (cx + sx * w0, cy + sy * w0, z0)
                p1 = (cx + sx * w1, cy + sy * w1, z1)
                scope.beam(p0, p1, 0.14, 0.14, mat_steel)
        # Horizontal collar & X-bracing on front/side faces
        for s_side in (-1.0, 1.0):
            scope.beam((cx - w1, cy + s_side * w1, z1), (cx + w1, cy + s_side * w1, z1), 0.10, 0.10, mat_steel)
            scope.beam((cx + s_side * w1, cy - w1, z1), (cx + s_side * w1, cy + w1, z1), 0.10, 0.10, mat_steel)
            scope.beam((cx - w0, cy + s_side * w0, z0), (cx + w1, cy + s_side * w1, z1), 0.08, 0.08, mat_steel)
            scope.beam((cx + w0, cy + s_side * w0, z0), (cx - w1, cy + s_side * w1, z1), 0.08, 0.08, mat_steel)
    # Cross-arms carrying insulators (`3 tiers` at top)
    for za, span_a in ((21.5, 4.8), (26.5, 4.2), (31.2, 3.5)):
        scope.beam((cx, cy - span_a, za), (cx, cy + span_a, za), 0.16, 0.22, mat_steel)
        scope.beam((cx, cy - 0.9, za + 1.1), (cx, cy - span_a, za), 0.10, 0.10, mat_steel)
        scope.beam((cx, cy + 0.9, za + 1.1), (cx, cy + span_a, za), 0.10, 0.10, mat_steel)


def _build_site_a_landmarks(sa, p) -> None:
    """Sub-Site A (`E12_axis`): Subway Batong Line Elevated Viaduct + Acoustic Sound-Barrier Gallery & Gantry."""
    xa0, xa1 = -92.0, 236.0
    xam, xspan = 0.5 * (xa0 + xa1), xa1 - xa0
    yc = 31.5  # Viaduct centerline on left (`+Y`) of Jingtong Expressway

    # 1. Concrete T-Piers every 24 m (`Z = 0.0..6.2 m`) + Continuous Prestressed Box Girder (`Z = 6.1..8.0 m`)
    for px in range(-84, 235, 24):
        fpx = float(px)
        sa.box((fpx, yc, 0.45), (2.8, 3.6, 0.90), p["via_conc_dk"])
        sa.box((fpx, yc, 3.15), (1.85, 2.55, 5.10), p["via_conc"])
        # Flared pier cap hammerhead (`Z = 5.45..6.25 m`)
        cap_pts = [(-4.1, 5.95), (4.1, 5.95), (4.6, 6.25), (-4.6, 6.25)]
        # Extrude hammerhead along X (`fpx - 1.1 .. fpx + 1.1`)
        sa.box((fpx, yc, 5.85), (2.15, 7.6, 0.78), p["via_conc"])
        sa.box((fpx, yc, 6.15), (2.25, 9.2, 0.34), p["via_conc_dk"])

    # Continuous trapezoidal box-girder soffit, web & deck slab (`Z = 6.25..8.05 m`)
    sa.box((xam, yc, 6.65), (xspan, 6.4, 0.82), p["via_conc_dk"])
    sa.box((xam, yc, 7.45), (xspan, 8.6, 0.85), p["via_conc"])
    sa.box((xam, yc, 7.98), (xspan, 9.8, 0.26), p["via_conc"])

    # 2. Signature Batong Line Cream-White Acoustic Sound-Barrier Gallery (`Z = 8.10..11.45 m`, `E12_axis` left!)
    # Both south (`yc - 4.75`, facing camera!) and north (`yc + 4.75`) walls + curved top acoustic hood
    for side in (-1.0, 1.0):
        yw = yc + side * 4.72
        sa.box((xam, yw, 8.58), (xspan, 0.22, 0.96), p["acoustic_cream"])
        sa.box((xam, yw, 10.72), (xspan, 0.22, 1.12), p["acoustic_cream"])
        # Continuous dark inspection/daylight window band (`Z = 9.06..10.16 m`) divided by vertical acoustic ribs!
        sa.box((xam, yw + side * (-0.04), 9.61), (xspan - 0.4, 0.12, 1.10), p["acoustic_slot"])
        # Top inward-curved acoustic hood lip (`Z = 11.25..11.65 m`)
        sa.beam((xa0, yw, 11.26), (xa1, yw, 11.26), 0.38, 0.24, p["acoustic_cream"])
        sa.box((xam, yw - side * 0.45, 11.52), (xspan, 0.95, 0.16), p["acoustic_cream"])

    # Vertical structural acoustic posts every 3.0 m (`E12_axis` left rhythmic window bays!)
    for rx in range(int(xa0) + 2, int(xa1), 3):
        frx = float(rx)
        sa.box((frx, yc - 4.78, 9.75), (0.24, 0.28, 3.30), p["acoustic_rib"])
        if rx % 6 == 0:
            sa.box((frx, yc + 4.78, 9.75), (0.24, 0.28, 3.30), p["acoustic_rib"])

    # 3. Overhead Galvanized Truss Traffic-Sign Gantry across Jingtong Expressway (`xa = 94.0 m`, `E12_axis` center-left!)
    gx = 94.0
    for gy_leg in (3.6, 25.8):
        sa.cylinder((gx - 0.35, gy_leg, 0.15), (gx - 0.35, gy_leg, 7.55), 0.14, p["gantry_steel"], 10)
        sa.cylinder((gx + 0.35, gy_leg, 0.15), (gx + 0.35, gy_leg, 7.55), 0.14, p["gantry_steel"], 10)
    sa.beam((gx, 3.4, 7.35), (gx, 26.0, 7.35), 0.65, 0.18, p["gantry_steel"])
    sa.beam((gx, 3.4, 6.45), (gx, 26.0, 6.45), 0.65, 0.18, p["gantry_steel"])
    for ky in range(4, 26, 2):
        sa.beam((gx, float(ky), 6.45), (gx, float(ky) + 2.0, 7.35), 0.12, 0.10, p["gantry_steel"])
    # Amber variable-message matrix board (`E12_axis` center-left!) + green expressway sign further east (`xa = 186.0`)
    sa.box((gx - 0.42, 11.2, 6.95), (0.14, 4.6, 1.85), p["sign_amber"])
    sa.box((gx - 0.50, 11.2, 7.25), (0.04, 3.8, 0.42), p["plaque_gold"])
    sa.cylinder((186.0, 3.6, 0.15), (186.0, 3.6, 6.8), 0.14, p["gantry_steel"], 8)
    sa.beam((186.0, 3.6, 6.4), (186.0, 11.5, 6.4), 0.16, 0.18, p["gantry_steel"])
    sa.box((185.85, 8.2, 6.4), (0.10, 4.4, 2.1), p["sign_green"])

    # 4. High-Voltage Transmission Pylon & Distant Mid-Rise Office Block (`E12_axis` left-midground behind viaduct!)
    _lattice_transmission_pylon(sa, p["pylon_steel"], 108.0, 52.0, height=34.0)
    # Dark blue-grey glass office block peeking above Batong Line viaduct (`xa in [168, 198], ya in [44, 64], Z = 0..29 m`)
    sa.box((183.0, 54.0, 14.5), (28.0, 18.0, 29.0), p["dist_glass"])
    sa.box((183.0, 54.0, 27.6), (28.4, 18.4, 2.2), p["acoustic_rib"])
    # Distant residential slabs ahead near horizon (`xa in [205, 234]`)
    sa.box((220.0, 48.0, 13.0), (24.0, 15.0, 26.0), p["dist_wall"])


def _pitched_classical_roof(sb, p, x_mid: float, y_mid: float, span_x: float, span_y: float, z_eave: float, z_ridge: float, upturn: float = 0.65) -> None:
    """Traditional Beijing grey-tile hip-and-gable roof (`歇山飞檐坡顶`) with upturned corner eaves & ridge finials."""
    hx, hy = 0.5 * span_x, 0.5 * span_y
    ry = max(0.8, hy - hx * 0.65)
    # Crimson carved eave-rafter & teal-blue painted dougong frieze beneath roof overhang
    sb.box((x_mid, y_mid, z_eave - 0.34), (span_x - 1.3, span_y - 1.3, 0.42), p["caihua_teal"])
    sb.box((x_mid, y_mid, z_eave - 0.08), (span_x - 0.7, span_y - 0.7, 0.22), p["pillar_red"])
    # Main pitched roof prism (front `-X`, back `+X`, north `+Y`, south `-Y` slopes)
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
    # Main horizontal roof ridge (`正脊`), chiwen finials (`吻兽`), and 4 upturned flying corner eaves (`翘角飞檐`)!
    sb.box((x_mid, y_mid, z_ridge + 0.18), (0.38, 2.0 * ry + 0.5, 0.38), p["roof_ridge"])
    for sy in (-1.0, 1.0):
        sb.box((x_mid, y_mid + sy * (ry + 0.18), z_ridge + 0.52), (0.44, 0.46, 0.62), p["roof_ridge"])
        for sx in (-1.0, 1.0):
            c_base = (x_mid + sx * (hx - 0.4), y_mid + sy * (hy - 0.4), z_eave + 0.24)
            c_tip = (x_mid + sx * (hx + 0.75), y_mid + sy * (hy + 0.85), z_eave + 0.24 + upturn)
            sb.beam((x_mid, y_mid + sy * ry, z_ridge), c_base, 0.26, 0.24, p["roof_ridge"])
            sb.beam(c_base, c_tip, 0.30, 0.26, p["roof_ridge"])


def _chinese_lantern(sb, p, x: float, y: float, z: float) -> None:
    """Festive crimson & gold hanging palace lantern (`红灯笼`, `E12_facade` archway portals!)."""
    sb.cylinder((x, y, z + 0.34), (x, y, z + 0.65), 0.025, p["plaque_gold"], 6)
    sb.cylinder((x, y, z + 0.26), (x, y, z + 0.35), 0.24, p["plaque_gold"], 10)
    sb.cylinder((x, y, z - 0.26), (x, y, z + 0.26), 0.46, p["lantern_red"], 14)
    sb.cylinder((x, y, z - 0.35), (x, y, z - 0.26), 0.24, p["plaque_gold"], 10)
    sb.cylinder((x, y, z - 0.62), (x, y, z - 0.35), 0.06, p["pillar_red"], 8)


def _build_site_b_landmarks(sb, p) -> None:
    """Sub-Site B (`E12_facade`): `高碑店古家具街` Monumental Gatehouse, 2F Grey-Brick Wings & Inner Street."""
    gx0, gx1 = 23.2, 30.8
    gxm = 0.5 * (gx0 + gx1)

    # 1. Central 3-Bay Monumental Gatehouse (`yb in [-12.0, +12.0], Z = 0.0..15.2 m`)
    # Ground-floor portal piers leaving central carriageway (`yb in [-4.7, +4.7]`) & two side portals (`[-9.6, -6.1]`, `[+6.1, +9.6]`) open!
    for py_pier, pw_y in ((-10.85, 2.30), (-5.40, 1.35), (5.40, 1.35), (10.85, 2.30)):
        sb.box((gxm, py_pier, 0.32), (7.8, pw_y + 0.24, 0.64), p["stone_base"])
        sb.box((gxm, py_pier, 2.55), (7.5, pw_y, 4.30), p["qing_brick_dk"])
        # Front & rear crimson cylindrical columns (`朱红大柱`)
        for cx_col in (gx0 - 0.15, gx1 + 0.15):
            sb.cylinder((cx_col, py_pier, 0.0), (cx_col, py_pier, 0.58), 0.44, p["stone_base"], 12)
            sb.cylinder((cx_col, py_pier, 0.58), (cx_col, py_pier, 12.15), 0.34, p["pillar_red"], 14)

    # Painted `旋子彩画` lintel beams (`Z = 4.55..5.45 m`) + Overhanging Intermediate Grey-Tile Pent Eave (`腰檐`, `Z = 5.45..6.15 m`)
    sb.box((gxm, 0.0, 4.98), (7.6, 24.2, 0.92), p["caihua_blue"])
    sb.box((gx0 - 0.22, 0.0, 5.02), (0.22, 23.8, 0.68), p["caihua_teal"])
    # Central small gold-on-black eave tablet above middle portal (`E12_facade` lower lintel!)
    sb.box((gx0 - 0.38, 0.0, 5.12), (0.14, 4.6, 0.64), p["qing_brick_dk"])
    sb.text_3d("古韵新风", (gx0 - 0.48, 0.0, 5.12), 0.34, p["plaque_gold"], local_yaw=-1.5707963, max_width=3.8, bold=True, depth=0.04)

    # Projecting West & East intermediate pent-roof eaves (`腰檐`, `gx0 - 1.55 .. gx0 + 0.2`)
    pent_v = [
        (gx0 - 1.58, -12.6, 5.48), (gx0 + 0.15, -12.2, 6.08),
        (gx0 + 0.15, 12.2, 6.08), (gx0 - 1.58, 12.6, 5.48),
    ]
    sb.mesh(pent_v, ((0, 3, 2, 1),), p["roof_tile"])
    sb.box((gx0 - 1.54, 0.0, 5.42), (0.20, 25.2, 0.16), p["pillar_red"])

    # 4 Hanging Festive Red Chinese Lanterns (`红灯笼`) across the archway openings (`E12_facade`!)
    for ly_lan in (-7.85, -3.25, 3.25, 7.85):
        _chinese_lantern(sb, p, gx0 - 0.35, ly_lan, 4.18)

    # Upper 2F/3F Grey-Brick Gatehouse Body (`Z = 5.45..12.35 m`)
    sb.box((gxm, 0.0, 8.90), (7.4, 23.6, 6.90), p["qing_brick"])
    # 5 Upper Red-Framed Lattice Windows (`Z = 6.55..8.95 m`) + Top Clerestory Windows (`Z = 10.15..11.45 m` at outer bays)
    for wy_c in (-9.0, -4.5, 0.0, 4.5, 9.0):
        sb.box((gx0 - 0.08, wy_c, 7.75), (0.22, 2.25, 2.35), p["window_red"])
        sb.box((gx0 - 0.16, wy_c, 7.75), (0.12, 1.98, 2.08), p["shop_glass"])
        sb.box((gx0 - 0.22, wy_c, 7.75), (0.08, 2.02, 0.08), p["window_red"])
        sb.box((gx0 - 0.22, wy_c, 7.75), (0.08, 0.08, 2.12), p["window_red"])
    for wy_top in (-9.0, 9.0):
        sb.box((gx0 - 0.08, wy_top, 10.75), (0.20, 2.10, 1.20), p["window_red"])
        sb.box((gx0 - 0.15, wy_top, 10.75), (0.10, 1.86, 0.98), p["shop_glass"])

    # Royal-Blue & Gold-Framed Imperial Plaque (`高碑店古家具街`, `yb in [-7.2, +7.2], Z = 9.45..11.75 m`, `E12_facade` centerpiece!)
    sb.box((gx0 - 0.20, 0.0, 10.60), (0.24, 14.6, 2.36), p["plaque_gold"])
    sb.box((gx0 - 0.30, 0.0, 10.60), (0.16, 13.9, 1.88), p["plaque_royal"])
    # Crimson palace lantern emblem at left of plaque + bold gold 3D Chinese characters `高碑店古家具街`!
    sb.cylinder((gx0 - 0.40, 5.85, 10.35), (gx0 - 0.40, 5.85, 10.85), 0.32, p["lantern_red"], 10)
    sb.text_3d("高碑店古家具街", (gx0 - 0.40, -0.55, 10.68), 1.02, p["plaque_gold"], local_yaw=-1.5707963, max_width=11.4, bold=True, depth=0.09)

    # Grand Sweeping Upturned Grey-Tile Hip-and-Gable Roof (`Z = 12.35..15.25 m`, `upturn = 0.88 m`!)
    _pitched_classical_roof(sb, p, gxm, 0.0, 10.8, 27.6, 12.40, 15.10, upturn=0.88)

    # Ground-floor flank shop doors inside outer left & right piers (`yb = ±10.85`)
    for side_s, stxt in ((1.0, "古典红木馆"), (-1.0, "紫檀艺术轩")):
        sy_sh = side_s * 10.45
        sb.box((gx0 - 0.14, sy_sh, 3.65), (0.24, 3.10, 0.68), p["shop_wood"])
        sb.text_3d(stxt, (gx0 - 0.28, sy_sh, 3.65), 0.28, p["plaque_gold"], local_yaw=-1.5707963, max_width=2.7, bold=True, depth=0.03)
        sb.box((gx0 - 0.06, sy_sh, 1.65), (0.14, 2.65, 3.10), p["shop_glass"])

    # 2. Symmetric 2-Story Grey-Brick (`青砖`) Classical Wings (`yb in [+12.0, +34.5]` & `[-34.5, -12.0], Z = 0..10.4 m`)
    disp_tones = (p["shop_wood"], p["plaque_gold"], p["pillar_red"], p["stone_base"])
    shop_idx = 1
    for side in (-1.0, 1.0):
        wy0, wy1 = (12.0, 34.4) if side > 0 else (-34.4, -12.0)
        wym, wyspan = 0.5 * (wy0 + wy1), wy1 - wy0
        wx0, wx1 = 23.8, 31.2
        wxm = 0.5 * (wx0 + wx1)

        # Rear solid interior backing (`wx in [27.4, 31.2]` — leaves 3.45 m clear depth behind `wx = 23.95` displays!)
        sb.box((29.3, wym, 4.85), (3.8, wyspan, 9.70), p["qing_brick"])
        sb.box((25.6, wym, 7.15), (3.6, wyspan, 4.90), p["qing_brick"])
        sb.box((25.6, wym, 4.55), (3.7, wyspan + 0.3, 0.48), p["caihua_teal"])

        # Crimson wing pilasters (`3 bays per wing`) & 1F clear antique-furniture `storefront.display` windows!
        bay_ys = [wy0 + (k + 0.5) * (wyspan / 3.0) for k in range(3)]
        for k_p in range(4):
            py_w = wy0 + k_p * (wyspan / 3.0)
            sb.cylinder((wx0 - 0.08, py_w, 0.0), (wx0 - 0.08, py_w, 9.35), 0.24, p["pillar_red"], 12)
        sb.quad((wx0, wy1, 0.15), (wx0, wy0, 0.15), (wx0, wy0, 4.25), (wx0, wy1, 4.25), p["shop_glass"])

        for b_i, by_c in enumerate(bay_ys):
            # 2F paired red-mullioned windows (`Z = 5.55..7.95 m`)
            for dy_w in (-1.65, 1.65):
                sb.box((wx0 - 0.06, by_c + dy_w, 6.75), (0.18, 1.95, 2.25), p["window_red"])
                sb.box((wx0 - 0.12, by_c + dy_w, 6.75), (0.10, 1.72, 1.98), p["shop_glass"])
            # Register 2 storefront displays per wing (4 total, `local_yaw = -pi/2` so `+Y` points `+X` into shop!)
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

        # Projecting grey-tile eave (`Z = 9.35..10.05 m`) + traditional white-capped crenellated grey-brick parapet (`垛口女儿墙`, `E12_facade` wings!)
        _pitched_classical_roof(sb, p, wxm, wym, 9.4, wyspan + 2.2, 9.35, 10.65, upturn=0.55)
        for mc in range(11):
            my_c = wy0 + 1.0 + mc * 2.05
            sb.box((wx0 + 0.35, my_c, 10.65), (0.36, 1.15, 0.65), p["qing_brick"])
            sb.box((wx0 + 0.35, my_c, 11.02), (0.42, 1.24, 0.14), p["white_wall"])

    # Far-right courtyard wall with grey-tile coping (`yb in [-58.0, -35.5], xb in [25.0, 42.0]`, visible on far right of `E12_facade`!)
    sb.box((33.5, -46.8, 1.55), (17.0, 22.4, 2.80), p["white_wall"])
    sb.box((24.9, -46.8, 3.05), (0.55, 22.8, 0.32), p["roof_tile"])

    # 3. Inner Antique Furniture Street Buildings (`xb in [+38.0, +168.0]`, visible through the central archway!)
    for side in (-1.0, 1.0):
        for k_s, bx0 in enumerate((40.0, 72.0, 106.0, 140.0)):
            bxm = bx0 + 13.5
            bym = side * 15.8
            sb.box((bxm, bym, 4.4), (25.0, 10.8, 8.8), p["qing_brick"] if k_s % 2 == 0 else p["white_wall"])
            _pitched_classical_roof(sb, p, bxm, bym, 26.8, 12.6, 8.8, 10.6, upturn=0.40)
            # Red vertical antique-shop signboards flanking the inner street
            sb.box((bx0 + 3.0, side * 9.8, 4.8), (0.45, 0.65, 2.6), p["pillar_red"])

    # High-voltage steel lattice transmission pylon rising behind the gatehouse roof (`xb = 88.0, yb = -4.2`, exact match to `E12_facade`!)
    _lattice_transmission_pylon(sb, p["pylon_steel"], 88.0, -4.2, height=34.5)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_site_a_landmarks(site_a_scope(root), p)
    _build_site_b_landmarks(site_b_scope(root), p)
