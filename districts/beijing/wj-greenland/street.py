"""Hongtai East St (宏泰东街) — Wangjing Greenland Center Street Section & Temporary Green Hoarding.

Local coordinate frame (near-border X >= 2000 m lock):
  origin = (2051.3, 9715.3, 0.0), rotation_deg = -43.09
  +X = SE down Hongtai East St (heading 133.09 deg, `Ref_WJ_02_axis`);
  +Y = NE toward Wangjing Greenland Center folded glass podium & diagrid skyscraper.
  Core bounds strictly inside tile `[2000, 9000, 3000, 10000]`:
    lx in [-36.2, +221.5], ly in [-20.2, +198.5].
  Roadway datum Z = 0.0; sidewalks & corner plaza apron Z = 0.15; bullnose island Z = 0.18.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

_LX_MIN, _LX_MAX = -36.2, 221.5
_LY_MIN, _LY_MAX = -20.2, 198.5


def build_street(ir, root) -> None:
    rng = Random(20701)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"WJG_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Roadway & ground materials
    asphalt = mat("AsphaltMain", "#4f5256", rough=0.83, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#44474b", rough=0.79, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#62605b", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3e4145", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292b", rough=0.58)
    gutter_conc = mat("GutterConc", "#7c7973", rough=0.83)
    subgrade = mat("Subgrade", "#44413d", rough=0.92)
    lot_apron = mat("LotApron", "#75726c", rough=0.85)
    corner_sand = mat("CornerDustEarth", "#9a8f7e", rough=0.89)
    winter_shrub = mat("CornerLowHedge", "#7b7447", rough=0.88, kind="leaf")

    # Curbs, bullnose island, granite sidewalks & stacked stone pallets
    curb_granite = mat("CurbGranite", "#918d86", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#837f78", rough=0.79)
    island_yellow = mat("BullnoseAmber", "#d2a138", rough=0.52, kind="paint")
    island_white = mat("BullnoseWhite", "#d8d5cc", rough=0.56, kind="paint")
    island_top = mat("BullnoseTopConc", "#9b978f", rough=0.78)
    sw_granite = [
        mat("SidewalkGranite0", "#9e9a93", rough=0.77),
        mat("SidewalkGranite1", "#938f88", rough=0.79),
        mat("SidewalkGranite2", "#a7a39c", rough=0.76),
    ]
    sw_joint = mat("SidewalkJoint", "#62605c", rough=0.84)
    pallet_stone_a = mat("PalletStoneA", "#989691", rough=0.81)
    pallet_stone_b = mat("PalletStoneB", "#82807b", rough=0.83)
    pallet_wood = mat("PalletWood", "#7b654b", rough=0.86)
    util_green = mat("UtilityBoxGreen", "#49965d", rough=0.52, kind="paint")

    # Roadway paint (`PaintDoubleYellow` ends in `DoubleYellow` for `beijing_view_checks.py`!)
    paint_white = mat("PaintWhite", "#e0ddd3", rough=0.44, kind="paint")
    paint_faded = mat("PaintWhiteWorn", "#c1beb4", rough=0.50, kind="paint")
    paint_yellow = mat("PaintDoubleYellow", "#da9d38", rough=0.42, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.56, kind="paint")
    white_rail = mat("BranchWhiteRail", "#e6e9eb", rough=0.35, metal=0.16, kind="paint")
    rail_shoe = mat("GuardrailShoe", "#46494c", rough=0.55, metal=0.46, kind="metal")

    # Temporary Green Site Hoarding (`绿围挡属临时设施`: emerald front + olive-charcoal corner return)
    hoard_emerald = [
        mat("HoardEmerald0", "#389a4f", rough=0.70),
        mat("HoardEmerald1", "#2f8944", rough=0.73),
        mat("HoardEmerald2", "#42a659", rough=0.69),
    ]
    hoard_deep = [
        mat("HoardDeepGreen0", "#225836", rough=0.76),
        mat("HoardDeepGreen1", "#28663f", rough=0.74),
    ]
    hoard_frame = mat("HoardDarkFrame", "#193824", rough=0.64, metal=0.25)
    hoard_olive = mat("HoardCornerOlive", "#494f46", rough=0.68, metal=0.34, kind="metal")
    hoard_olive_dark = mat("HoardCornerRib", "#393e37", rough=0.70, metal=0.36, kind="metal")
    haz_yellow = mat("HazardStripes", "#d6a828", rough=0.52, kind="paint")
    haz_black = mat("HazardBlack", "#1e201f", rough=0.76)
    cast_iron = mat("CastIron", "#474441", rough=0.58, metal=0.54, kind="metal")
    cast_inset = mat("CastInset", "#2e3032", rough=0.68, metal=0.38, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f20", rough=0.90)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    def flat_strip_x(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        """Single-quad flat road marking strip aligned with local +X (`beijing_view_checks.py` compliant)."""
        root.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS SUB-GRADE SEAL & SKYSCRAPER PARCEL LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.008, subgrade)

    box_xy(7.2, 221.2, 22.2, 198.2, -0.005, 0.145, lot_apron)
    box_xy(-36.0, -19.2, 11.8, 198.2, -0.005, 0.145, lot_apron)
    box_xy(-36.0, 221.2, -20.0, -13.6, -0.005, 0.148, lot_apron)

    # -------------------------------------------------------------------------
    # 2. HONGTAI EAST ST & NE BRANCH STREET ASPHALT CARRIAGEWAYS (Z = 0.0)
    #    Calibrated to `Ref_WJ_02_axis` & `C07-R`:
    #      - SW granite curb at ly = -6.35 m (projects to 0.71H on right edge of `WJ_02_axis`!)
    #      - SW bike lane ly in [-6.35, -3.90] (blue delivery rider!); SE motor lanes [-3.90, -0.35] & [-0.35, +3.18]
    #      - Continuous 4-stripe centerline centered at ly = +3.55 m across T-junction (`WJ_02_axis` & `C07-R`!)
    #      - NW motor lanes [+3.98, +11.80], bullnose island [+11.80, +13.00], NE parking bay [+13.00, +17.40]
    # -------------------------------------------------------------------------
    box_xy(-36.0, 221.2, -6.35, 17.40, -0.045, 0.0, asphalt)
    box_xy(-19.2, 4.50, 11.80, 198.2, -0.045, 0.0, asphalt)
    box_xy(186.0, 202.0, -20.0, 198.0, -0.045, 0.0, asphalt)

    # Concrete gutter strips hugging curbs
    box_xy(-36.0, 185.5, -6.35, -6.07, 0.0, 0.0012, gutter_conc)
    box_xy(7.5, 185.5, 17.12, 17.40, 0.0, 0.0012, gutter_conc)
    box_xy(-19.2, -18.92, 17.5, 197.5, 0.0, 0.0012, gutter_conc)
    box_xy(4.22, 4.50, 21.0, 197.5, 0.0, 0.0012, gutter_conc)

    # Dusty auxiliary parking/curb shoulders & repair patches
    box_xy(9.5, 185.0, 13.05, 17.10, 0.0, 0.0008, asphalt_dust)
    box_xy(-35.0, 185.0, -6.06, -3.95, 0.0, 0.0008, asphalt_dust)
    for _ in range(30):
        px = rng.uniform(-32.0, 205.0)
        py = rng.uniform(-5.8, 16.5)
        pw = rng.uniform(2.5, 9.2)
        pl = rng.uniform(0.8, 2.4)
        box_xy(px - pw * 0.5, px + pw * 0.5, max(-6.1, py - pl * 0.5), min(17.0, py + pl * 0.5), 0.0, 0.0009, asphalt_patch)

    # Shared `beijing_assets.road` worn wheel-tracks, tar crack seals & cast-iron manhole covers!
    worn_tracks(root, -34.0, 216.0, (-2.15, 1.40, 5.90, 9.80), asphalt_wear, seed=20711)
    worn_tracks(root.child((0.0, 0.0, 0.0), math.pi * 0.5), 20.0, 192.0, (13.2, 1.4), asphalt_wear, seed=20712)
    crack_seals(
        root,
        (
            (-6.5, 4.2, 9.5, 4.8),
            (2.0, 8.6, 17.5, 8.1),
            (6.4, 1.5, 7.2, 9.2),
            (11.5, -1.6, 28.0, -1.1),
            (-12.0, 7.4, 1.5, 8.2),
        ),
        tar_seam,
        seed=20713,
    )
    for mx, my in ((4.8, 5.2), (16.5, 1.4), (-6.0, 2.2), (28.5, 9.8), (20.2, 14.8), (54.0, 6.2)):
        iron_cover(root, mx, my, cast_iron, cast_inset)

    # -------------------------------------------------------------------------
    # 3. CONTINUOUS 4-STRIPE CENTERLINE (ly = +3.55 m), MARKINGS & BULLNOSE ISLAND
    # -------------------------------------------------------------------------
    # Unbroken across the right-in/right-out T-junction (`WJ_02_axis` & `C07-R`), broken only at far SE junction [184.5, 203.5]
    for x_seg0, x_seg1 in ((-35.8, 184.5), (203.5, 221.0)):
        flat_strip_x(x_seg0, x_seg1, 3.12, 3.24, 0.0034, paint_white)
        flat_strip_x(x_seg0, x_seg1, 3.36, 3.49, 0.0036, paint_yellow)
        flat_strip_x(x_seg0, x_seg1, 3.61, 3.74, 0.0036, paint_yellow)
        flat_strip_x(x_seg0, x_seg1, 3.86, 3.98, 0.0034, paint_white)

    # Dashed white motor lane dividers:
    #   SE-bound: ly = -0.35 m (projects directly ahead of car hood at 0.534W in `Ref_WJ_02_axis`!)
    #   NW-bound: ly = +7.85 m
    for ly_dash in (-0.35, 7.85):
        xd = -34.0 if ly_dash < 0 else 10.0
        m_use = paint_faded if ly_dash < 0 else paint_white
        while xd + 3.8 <= 182.0:
            if not (ly_dash > 0 and -20.5 < xd < 8.5):
                flat_strip_x(xd, xd + 3.8, ly_dash - 0.07, ly_dash + 0.07, 0.0034, m_use)
            xd += 9.2

    # Solid white bike-lane / separator edge lines
    flat_strip_x(-35.5, 184.5, -3.97, -3.83, 0.0034, paint_white)
    flat_strip_x(-35.5, 184.5, -6.08, -5.95, 0.0034, paint_faded)
    flat_strip_x(9.5, 184.5, 11.48, 11.61, 0.0034, paint_white)

    # NE Auxiliary Parking Stall T-ticks along ly in [13.25, 15.95] (under white & blue parked SUVs!)
    xp_st = 14.0
    while xp_st + 6.2 <= 178.0:
        flat_strip_x(xp_st - 0.055, xp_st + 0.055, 13.25, 15.95, 0.0034, paint_faded)
        xp_st += 6.20

    # Left Foreground Zebra Crosswalk across NE Branch Street Mouth (`WJ_02_facade` bottom-left & `C07-R`!)
    cx_z = -18.0
    while cx_z + 0.60 <= 3.5:
        flat_strip_x(cx_z, cx_z + 0.60, 12.6, 16.7, 0.0036, paint_white)
        cx_z += 1.28
    flat_strip_x(-18.8, -7.4, 17.8, 18.15, 0.0035, paint_white)

    # Far SE intersection crosswalks & stop bars (lx = 185..203)
    flat_strip_x(184.2, 184.55, -3.90, 3.12, 0.0035, paint_white)
    for x_cw in (186.2, 198.2):
        cy_z = -5.8
        while cy_z + 0.58 <= 16.8:
            flat_strip_x(x_cw, x_cw + 3.6, cy_z, cy_z + 0.58, 0.0035, paint_white)
            cy_z += 1.25

    # NE Branch Street lane dashes & Central White Modular Beijing Guardrail (lx = -7.20, ly in [19.5, 195.0])
    for bx_d in (-13.2, -1.35):
        yd = 20.0
        while yd + 3.6 <= 194.0:
            root.quad((bx_d - 0.07, yd, 0.0034), (bx_d + 0.07, yd, 0.0034), (bx_d + 0.07, yd + 3.6, 0.0034), (bx_d - 0.07, yd + 3.6, 0.0034), paint_white)
            yd += 9.0
    gy = 19.5
    while gy < 194.5:
        gyn = min(195.0, gy + 2.80)
        root.box((-7.20, gy, 0.028), (0.24, 0.15, 0.056), rail_shoe)
        root.box((-7.20, gy, 0.42), (0.055, 0.055, 0.74), white_rail)
        root.beam((-7.20, gy + 0.04, 0.16), (-7.20, gyn - 0.04, 0.16), 0.034, 0.034, white_rail)
        root.beam((-7.20, gy + 0.04, 0.73), (-7.20, gyn - 0.04, 0.73), 0.040, 0.040, white_rail)
        for pk in range(4):
            py_k = gy + 0.34 + pk * ((gyn - gy - 0.68) / 3.0)
            root.beam((-7.20, py_k, 0.16), (-7.20, py_k, 0.72), 0.024, 0.024, white_rail)
        gy = gyn

    # SIGNATURE YELLOW-AND-WHITE SEGMENTED BULLNOSE SEPARATOR ISLAND (ly in [11.80, 13.00], lx in [9.0, 184.5])
    bn_cx, bn_cy, bn_r = 9.60, 12.40, 0.60
    n_bn = 10
    for i in range(n_bn):
        a0 = 0.5 * math.pi + math.pi * (i / n_bn)
        a1 = 0.5 * math.pi + math.pi * ((i + 1) / n_bn)
        x0_b, y0_b = bn_cx + math.cos(a0) * bn_r, bn_cy + math.sin(a0) * bn_r
        x1_b, y1_b = bn_cx + math.cos(a1) * bn_r, bn_cy + math.sin(a1) * bn_r
        w_v = [
            (bn_cx, bn_cy, 0.0), (x0_b, y0_b, 0.0), (x1_b, y1_b, 0.0),
            (bn_cx, bn_cy, 0.182), (x0_b, y0_b, 0.182), (x1_b, y1_b, 0.182),
        ]
        b_mat = island_yellow if (i // 2) % 2 == 0 else island_white
        root.mesh(w_v, [(3, 4, 5), (0, 2, 1), (1, 2, 5, 4)], b_mat)
    xb_i = 9.60
    seg_k = 0
    while xb_i < 184.45:
        xbn = min(184.5, xb_i + 1.05)
        bm = island_yellow if seg_k % 2 == 0 else island_white
        box_xy(xb_i + 0.005, xbn - 0.005, 11.80, 12.04, -0.01, 0.182, bm)
        box_xy(xb_i + 0.005, xbn - 0.005, 12.76, 13.00, -0.01, 0.182, bm)
        box_xy(xb_i + 0.006, xbn - 0.006, 12.045, 12.755, -0.01, 0.178, island_top)
        xb_i = xbn
        seg_k += 1

    # Curb storm-drain grates
    for sx_d in range(14, 182, 24):
        for sy_d in (-6.19, 17.24):
            box_xy(sx_d - 0.34, sx_d + 0.34, sy_d - 0.15, sy_d + 0.15, -0.02, 0.003, drain_pit)
            for k in range(6):
                bx = sx_d - 0.22 + k * 0.088
                box_xy(bx - 0.014, bx + 0.014, sy_d - 0.13, sy_d + 0.13, 0.003, 0.009, cast_iron)

    # -------------------------------------------------------------------------
    # 4. GRANITE SIDEWALKS (Z = 0.15), CORNER PLAZA APRON & PAVER PALLETS
    # -------------------------------------------------------------------------
    # NE Hongtai East St granite sidewalk: lx in [7.70, 185.5], ly in [17.40, 22.25] (clean continuous slab + joint strips)
    box_xy(7.70, 185.5, 17.40, 22.25, -0.02, 0.150, sw_granite[0])
    box_xy(7.70, 185.5, 17.40, 17.66, -0.01, 0.154, curb_granite)
    for xc_j in range(10, 184, 2):
        box_xy(xc_j - 0.015, xc_j + 0.015, 17.67, 22.20, 0.150, 0.153, sw_joint)

    # Rounded T-junction Corner Curb (R = 3.20 m centered at (7.70, 20.60)) & Corner Plaza Apron
    rc_x, rc_y, rc_r = 7.70, 20.60, 3.20
    n_rc = 12
    for i in range(n_rc):
        a0 = math.pi + 0.5 * math.pi * (i / n_rc)
        a1 = math.pi + 0.5 * math.pi * ((i + 1) / n_rc)
        xi0, yi0 = rc_x + math.cos(a0) * (rc_r - 0.26), rc_y + math.sin(a0) * (rc_r - 0.26)
        xi1, yi1 = rc_x + math.cos(a1) * (rc_r - 0.26), rc_y + math.sin(a1) * (rc_r - 0.26)
        xo0, yo0 = rc_x + math.cos(a0) * rc_r, rc_y + math.sin(a0) * rc_r
        xo1, yo1 = rc_x + math.cos(a1) * rc_r, rc_y + math.sin(a1) * rc_r
        root.poly3d([(rc_x, rc_y, 0.150), (xi0, yi0, 0.150), (xi1, yi1, 0.150)], sw_granite[i % 3])
        zc_lip = 0.035 if i < 4 else 0.154
        cv = [
            (xi0, yi0, 0.0), (xo0, yo0, 0.0), (xo1, yo1, 0.0), (xi1, yi1, 0.0),
            (xi0, yi0, zc_lip), (xo0, yo0, zc_lip), (xo1, yo1, zc_lip), (xi1, yi1, zc_lip),
        ]
        root.mesh(cv, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], curb_granite)

    box_xy(4.50, 19.60, 20.60, 35.40, -0.01, 0.150, sw_granite[0])
    box_xy(5.20, 14.20, 19.20, 25.50, 0.150, 0.154, corner_sand)

    # Stacked Grey Granite Paver-Stone Construction Pallets & Green Utility Box at corner (`WJ_02_facade` & `WJ_detail_02`!)
    pallets = (
        (5.90, 19.55, 1.05, 0.95, 0.72),
        (7.15, 19.45, 1.10, 0.98, 0.84),
        (8.45, 19.85, 1.02, 0.95, 0.76),
        (6.60, 21.05, 1.08, 1.02, 0.92),
        (10.35, 22.85, 1.45, 1.25, 1.42),
    )
    for px_p, py_p, pw_p, pd_p, ph_p in pallets:
        box_xy(px_p - pw_p * 0.5, px_p + pw_p * 0.5, py_p - pd_p * 0.5, py_p + pd_p * 0.5, 0.152, 0.24, pallet_wood)
        n_layers = max(3, int(round((ph_p - 0.09) / 0.14)))
        lh = (ph_p - 0.09) / n_layers
        for lk in range(n_layers):
            zl0 = 0.24 + lk * lh + 0.004
            zl1 = 0.24 + (lk + 1) * lh - 0.004
            pm = pallet_stone_a if lk % 2 == 0 else pallet_stone_b
            box_xy(px_p - pw_p * 0.49, px_p + pw_p * 0.49, py_p - pd_p * 0.49, py_p + pd_p * 0.49, zl0, zl1, pm)

    box_xy(11.65, 12.75, 19.75, 20.55, 0.152, 0.74, util_green)
    box_xy(11.60, 12.80, 19.70, 20.60, 0.74, 0.80, util_green)
    box_xy(14.80, 18.00, 20.65, 21.80, 0.152, 0.58, winter_shrub)

    # NE Branch Street East & West Sidewalks (Z = 0.15)
    box_xy(4.50, 7.80, 20.60, 198.0, -0.01, 0.150, sw_granite[1])
    box_xy(4.50, 4.76, 20.60, 198.0, -0.01, 0.154, curb_granite)
    box_xy(-23.20, -19.20, 11.80, 198.0, -0.01, 0.150, sw_granite[2])
    box_xy(-19.46, -19.20, 17.00, 198.0, -0.01, 0.154, curb_granite)

    # SW Hongtai East St Sidewalk & Sidewalk Parking Apron (ly in [-13.65, -6.35], Z = 0.15, `WJ_02_axis` & `C07-R` right!)
    for sx0, sx1 in ((-36.0, 185.5), (202.5, 221.2)):
        box_xy(sx0, sx1, -13.65, -6.35, -0.02, 0.150, sw_granite[1])
        box_xy(sx0, sx1, -6.61, -6.35, -0.01, 0.154, curb_granite)

    # Continuous Unbroken Yellow Tactile Paving (盲道)
    def tactile_x(xa_t: float, xb_t: float, yc_t: float) -> None:
        box_xy(xa_t, xb_t, yc_t - 0.18, yc_t + 0.18, 0.146, 0.154, tactile_yellow)
        for ry in (-0.10, -0.033, 0.033, 0.10):
            flat_strip_x(xa_t + 0.04, xb_t - 0.04, yc_t + ry - 0.012, yc_t + ry + 0.012, 0.156, tactile_yellow)

    tactile_x(7.80, 185.0, 20.35)
    tactile_x(-35.6, 185.0, -8.85)
    box_xy(5.62, 5.98, 20.35, 197.5, 0.146, 0.155, tactile_yellow)
    box_xy(-21.18, -20.82, 12.2, 197.5, 0.146, 0.155, tactile_yellow)

    # -------------------------------------------------------------------------
    # 5. TEMPORARY GREEN SITE HOARDING (`绿围挡属临时设施`, ly = +22.20 & angled corner return)
    # -------------------------------------------------------------------------
    hx = 18.20
    bay_k = 0
    while hx < 77.95:
        hxn = min(78.00, hx + 3.00)
        blen = hxn - hx
        p_mat = hoard_emerald[bay_k % 3] if hx < 36.5 else hoard_deep[bay_k % 2]
        box_xy(hx + 0.04, hxn - 0.04, 22.18, 22.26, 0.36, 2.30, p_mat)
        for rz in (0.98, 1.62):
            box_xy(hx + 0.05, hxn - 0.05, 22.165, 22.185, rz - 0.015, rz + 0.015, hoard_frame)
        box_xy(hx - 0.045, hx + 0.045, 22.15, 22.28, 0.15, 2.36, hoard_frame)
        box_xy(hx, hxn, 22.15, 22.28, 2.29, 2.35, hoard_frame)
        box_xy(hx, hxn, 22.15, 22.28, 0.34, 0.39, hoard_frame)
        if bay_k == 0:
            root.beam((hx + 0.06, 22.155, 2.28), (hx + 0.65, 22.155, 0.38), 0.032, 0.020, haz_black)
            root.beam((hx + 0.06, 22.155, 1.35), (hx + 0.42, 22.155, 2.28), 0.028, 0.018, haz_black)

        # 3D 45-degree Yellow-and-Black Diagonal Hazard Chevron Base Skirt (Z = 0.15 .. 0.35)
        box_xy(hx, hxn, 22.17, 22.27, 0.15, 0.35, haz_black)
        sw_st = 0.18
        sh_st = 0.19
        n_st = int(blen / sw_st) + 2
        for sk in range(-1, n_st):
            if sk % 2 != 0:
                continue
            xb0 = max(hx, min(hxn, hx + sk * sw_st))
            xb1 = max(hx, min(hxn, hx + (sk + 1) * sw_st))
            xt0 = max(hx, min(hxn, hx + sk * sw_st - sh_st))
            xt1 = max(hx, min(hxn, hx + (sk + 1) * sw_st - sh_st))
            if (xb1 - xb0) < 0.015 and (xt1 - xt0) < 0.015:
                continue
            pts = []
            for xv_c, zv_c in ((xb0, 0.154), (xb1, 0.154), (xt1, 0.342), (xt0, 0.342)):
                if not pts or abs(xv_c - pts[-1][0]) > 1e-4 or abs(zv_c - pts[-1][2]) > 1e-4:
                    pts.append((xv_c, 22.162, zv_c))
            if len(pts) >= 3:
                root.poly3d(pts, haz_yellow)

        hx = hxn
        bay_k += 1
    box_xy(77.95, 78.05, 22.15, 22.28, 0.15, 2.36, hoard_frame)

    # Angled Olive-Charcoal Corrugated Metal Hoarding Return (`WJ_detail_02` center-left!)
    return_segs = (
        (18.20, 22.20, 16.50, 22.45),
        (16.50, 22.45, 15.35, 25.10),
        (15.35, 25.10, 13.85, 34.30),
    )
    for rx0, ry0, rx1, ry1 in return_segs:
        dx_r, dy_r = rx1 - rx0, ry1 - ry0
        r_len = math.hypot(dx_r, dy_r)
        r_yaw = math.atan2(dy_r, dx_r)
        rmx, rmy = 0.5 * (rx0 + rx1), 0.5 * (ry0 + ry1)
        root.box((rmx, rmy, 1.24), (r_len, 0.07, 2.18), hoard_olive, local_yaw=r_yaw)
        root.box((rmx, rmy, 2.33), (r_len + 0.04, 0.10, 0.05), hoard_olive_dark, local_yaw=r_yaw)
        root.box((rx0, ry0, 1.25), (0.08, 0.10, 2.22), hoard_olive_dark, local_yaw=r_yaw)
        n_ribs = max(3, int(round(r_len / 0.30)))
        for rk in range(1, n_ribs):
            rf = rk / n_ribs
            root.box((rx0 + dx_r * rf, ry0 + dy_r * rf, 1.24), (0.035, 0.09, 2.14), hoard_olive_dark, local_yaw=r_yaw)
        root.cylinder((rx1, ry1, 2.32), (rx1, ry1, 2.74), 0.022, haz_black, segments=6)
        root.cylinder((rx1, ry1, 2.74), (rx1 - 0.36, ry1 - 0.15, 2.86), 0.018, haz_black, segments=6)
