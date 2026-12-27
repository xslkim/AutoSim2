"""Hongtai East St (宏泰东街) — Wangjing Greenland Center Street Section & Corner Green Hoarding.

Local coordinate frame (near-border X>=2000 lock declared by lead):
  origin = (2051.3, 9715.3, 0.0), rotation_deg = -43.09
  +X = SE down Hongtai East St (heading 133.09 deg); +Y = NE toward Greenland Center podium & diagrid tower
  Safe local bounds: lx in [-38.0, +228.0], ly in [-22.0, +205.0]
  Roadway datum Z = 0.0; sidewalks & corner plaza apron Z = 0.15; bullnose island Z = 0.18.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal margin inside lead's safe box [-38, +228] x [-22, +205]
_LX_MIN, _LX_MAX = -36.2, 221.5
_LY_MIN, _LY_MAX = -20.2, 198.5


def build_street(ir, root) -> None:
    rng = Random(20701)
    wear_rng = Random(20702)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"WJG_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Roadway & ground materials
    asphalt = mat("AsphaltMain", "#515356", rough=0.83, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#45474a", rough=0.79, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#63615c", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3f4144", rough=0.71, kind="asphalt")
    tar_seam = mat("TarSeam", "#292a2a", rough=0.55)
    gutter_conc = mat("GutterConc", "#7c7973", rough=0.83)
    subgrade = mat("Subgrade", "#44413d", rough=0.92)
    lot_apron = mat("LotApron", "#74716b", rough=0.86)
    corner_sand = mat("CornerDustEarth", "#9a8f7e", rough=0.89)
    winter_shrub = mat("CornerLowHedge", "#7d7648", rough=0.88, kind="leaf")

    # Curbs, bullnose island, granite sidewalks & stacked stone pallets
    curb_granite = mat("CurbGranite", "#918d86", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#837f78", rough=0.79)
    island_yellow = mat("BullnoseYellow", "#d2a138", rough=0.64, kind="paint")
    island_white = mat("BullnoseWhite", "#d8d5cc", rough=0.68, kind="paint")
    island_top = mat("BullnoseTopConc", "#9b978f", rough=0.78)
    sw_granite = [
        mat("SidewalkGranite0", "#9e9a93", rough=0.77),
        mat("SidewalkGranite1", "#938f88", rough=0.79),
        mat("SidewalkGranite2", "#a7a39c", rough=0.76),
    ]
    pallet_stone_a = mat("PalletStoneA", "#989691", rough=0.81)
    pallet_stone_b = mat("PalletStoneB", "#82807b", rough=0.83)
    pallet_wood = mat("PalletWood", "#7b654b", rough=0.86)
    util_green = mat("UtilityBoxGreen", "#49965d", rough=0.56, kind="paint")

    # Roadway paint & branch-street white Beijing guardrail
    paint_white = mat("PaintWhite", "#e0ddd3", rough=0.62, kind="paint")
    paint_faded = mat("PaintWhiteWorn", "#bfbcb2", rough=0.69, kind="paint")
    paint_orange = mat("PaintCenterOrange", "#d99b38", rough=0.60, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    white_rail = mat("BranchWhiteRail", "#e6e9eb", rough=0.35, metal=0.16, kind="paint")
    rail_shoe = mat("GuardrailShoe", "#46494c", rough=0.55, metal=0.46, kind="metal")

    # Signature #2: Green Site Hoarding (vivid emerald-green front + dark forest frame + olive-grey corner return)
    hoard_emerald = [
        mat("HoardEmerald0", "#389a4f", rough=0.72),
        mat("HoardEmerald1", "#2f8944", rough=0.74),
        mat("HoardEmerald2", "#42a659", rough=0.70),
    ]
    hoard_deep = [
        mat("HoardDeepGreen0", "#225836", rough=0.78),
        mat("HoardDeepGreen1", "#28663f", rough=0.76),
    ]
    hoard_frame = mat("HoardDarkFrame", "#193824", rough=0.66, metal=0.25)
    hoard_olive = mat("HoardCornerOlive", "#494f46", rough=0.68, metal=0.34, kind="metal")
    hoard_olive_dark = mat("HoardCornerRib", "#393e37", rough=0.70, metal=0.36, kind="metal")
    haz_yellow = mat("HazardYellow", "#d6a828", rough=0.58, kind="paint")
    haz_black = mat("HazardBlack", "#1e201f", rough=0.76)
    cast_iron = mat("CastIron", "#474441", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f20", rough=0.90)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS SUB-GRADE SEAL & SKYSCRAPER PARCEL LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, subgrade)

    # Greenland Center & POSCO NE parcel ground apron (lx in [+4.5, +221.2], ly in [+22.2, +198.2], Z = 0.140)
    box_xy(7.2, 221.2, 22.2, 198.2, -0.005, 0.140, lot_apron)
    # Poly Center NW parcel ground apron across branch street (lx in [-36.0, -19.2], ly in [+11.8, +198.2], Z = 0.140)
    box_xy(-36.0, -19.2, 11.8, 198.2, -0.005, 0.140, lot_apron)
    # SW residential/office parcel ground apron (lx in [-36.0, +221.2], ly in [-20.0, -14.5], Z = 0.140)
    box_xy(-36.0, 221.2, -20.0, -14.5, -0.005, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. HONGTAI EAST ST & NE BRANCH STREET ASPHALT CARRIAGEWAYS (Z = 0.0)
    # -------------------------------------------------------------------------
    # Hongtai East St main & auxiliary roadway: lx in [-36.0, +221.2], ly in [-8.20, +17.40]
    box_xy(-36.0, 221.2, -8.20, 17.40, -0.045, 0.0, asphalt)
    # NE Cross-Street Branch (left of Greenland Center): lx in [-19.2, +4.5], ly in [+11.8, +198.2]
    box_xy(-19.2, 4.50, 11.80, 198.2, -0.045, 0.0, asphalt)
    # Far SE cross-avenue intersection mouth down WJ_02_axis (lx in [186.0, 202.0])
    box_xy(186.0, 202.0, -20.0, 198.0, -0.045, 0.0, asphalt)

    # Concrete gutter strips hugging curbs
    box_xy(-36.0, 185.5, -8.20, -7.92, 0.0, 0.0014, gutter_conc)
    box_xy(7.5, 185.5, 17.12, 17.40, 0.0, 0.0014, gutter_conc)
    box_xy(-19.2, -18.92, 17.5, 197.5, 0.0, 0.0014, gutter_conc)
    box_xy(4.22, 4.50, 21.0, 197.5, 0.0, 0.0014, gutter_conc)

    # Dusty auxiliary parking/curb bands & non-uniform asphalt repair patches
    box_xy(9.5, 185.0, 13.15, 17.10, 0.0, 0.0009, asphalt_dust)
    box_xy(-35.0, 185.0, -7.90, -5.10, 0.0, 0.0009, asphalt_dust)
    for _ in range(42):
        px = rng.uniform(-32.0, 205.0)
        py = rng.uniform(-7.6, 16.5)
        pw = rng.uniform(2.2, 8.8)
        pl = rng.uniform(0.7, 2.3)
        box_xy(px - pw * 0.5, px + pw * 0.5, max(-7.9, py - pl * 0.5), min(17.0, py + pl * 0.5), 0.0, 0.0012, asphalt_patch)

    # Wheel-track wear ribbons along Hongtai East St & NE branch street
    for lane_y in (-6.4, -3.0, 0.6, 4.0, 7.2, 10.3):
        for w_off in (-0.80, 0.80):
            if abs(lane_y) > 9.5 and w_off > 0:
                continue
            for x_start in (-32.0, 22.0, 82.0, 138.0):
                cy = lane_y + w_off + wear_rng.uniform(-0.05, 0.05)
                verts = []
                n_s = 16
                for j in range(n_s):
                    hw = wear_rng.uniform(0.12, 0.22) if 0 < j < n_s - 1 else 0.03
                    cy += wear_rng.uniform(-0.03, 0.03)
                    cx = min(218.0, x_start + j * 3.2 + wear_rng.uniform(-0.35, 0.35))
                    verts.extend(((cx, cy - hw, 0.0019), (cx, cy + hw, 0.0019)))
                faces = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_s - 1)]
                root.mesh(verts, faces, asphalt_wear)

    # Non-uniform tar repair seams in foreground T-junction asphalt (visible in WJ_02_facade bottom!)
    for px, py, dx, dy, steps in (
        (-4.5, 4.2, 0.78, 0.04, 18),
        (2.0, 8.6, 0.72, -0.03, 20),
        (6.4, 2.5, 0.04, 0.48, 15),
        (12.5, -1.8, 0.82, 0.03, 18),
        (-11.0, 7.5, 0.65, 0.05, 16),
    ):
        for _ in range(steps):
            qx = min(215.0, px + dx + wear_rng.uniform(-0.05, 0.05))
            qy = py + dy + wear_rng.uniform(-0.04, 0.04)
            root.beam((px, py, 0.0024), (qx, qy, 0.0024), wear_rng.uniform(0.015, 0.030), 0.0015, tar_seam)
            px, py = qx, qy

    # -------------------------------------------------------------------------
    # 3. ROADWAY MARKINGS, ZEBRA CROSSWALKS & YELLOW-WHITE BULLNOSE ISLAND
    # -------------------------------------------------------------------------
    # 4-stripe Beijing CBD centerline bundle at ly = +2.40 (double orange-yellow + flanking white solid lines, WJ_02_axis!)
    for x_seg0, x_seg1 in ((-35.8, -21.0), (8.0, 184.5), (203.5, 221.0)):
        box_xy(x_seg0, x_seg1, 2.02, 2.13, 0.0, 0.0034, paint_white)
        box_xy(x_seg0, x_seg1, 2.23, 2.36, 0.0, 0.0036, paint_orange)
        box_xy(x_seg0, x_seg1, 2.46, 2.59, 0.0, 0.0036, paint_orange)
        box_xy(x_seg0, x_seg1, 2.69, 2.80, 0.0, 0.0034, paint_white)

    # Dashed white lane dividers & solid bike/auxiliary edge lines on Hongtai East St
    for ly_dash in (-1.25, 5.65, 8.80):
        xd = 10.0
        while xd + 3.8 <= 182.0:
            box_xy(xd, xd + 3.8, ly_dash - 0.075, ly_dash + 0.075, 0.0, 0.0034, paint_faded if ly_dash < 0 else paint_white)
            xd += 9.4
        xd = -35.5
        while xd + 3.5 <= -22.0:
            box_xy(xd, xd + 3.5, ly_dash - 0.075, ly_dash + 0.075, 0.0, 0.0034, paint_faded)
            xd += 8.5
    for sy_solid in (-4.85, -7.88, 11.56):
        box_xy(-35.5, -21.0, sy_solid - 0.07, sy_solid + 0.07, 0.0, 0.0034, paint_white)
        box_xy(8.5, 184.5, sy_solid - 0.07, sy_solid + 0.07, 0.0, 0.0034, paint_white)

    # NE Auxiliary Parking Stall T-ticks along ly in [13.25, 15.85] (under white & blue parked SUVs!)
    xp_st = 14.0
    while xp_st + 6.2 <= 178.0:
        box_xy(xp_st - 0.055, xp_st + 0.055, 13.25, 15.95, 0.0, 0.0034, paint_faded)
        xp_st += 6.20

    # Left Foreground Zebra Crosswalk across NE Branch Street Mouth (lx in [-18.2, +3.6], ly in [12.6, 16.8], WJ_02_facade bottom-left!)
    cx_z = -18.0
    while cx_z + 0.60 <= 3.5:
        box_xy(cx_z, cx_z + 0.60, 12.6, 16.7, 0.0, 0.0036, paint_white)
        cx_z += 1.28
    box_xy(-18.8, -7.4, 17.8, 18.15, 0.0, 0.0035, paint_white)

    # Far SE intersection crosswalks & stop bars (lx = 185..203)
    box_xy(184.2, 184.55, -4.85, 2.02, 0.0, 0.0035, paint_white)
    for x_cw in (186.2, 198.2):
        cy_z = -7.6
        while cy_z + 0.58 <= 16.8:
            box_xy(x_cw, x_cw + 3.6, cy_z, cy_z + 0.58, 0.0, 0.0035, paint_white)
            cy_z += 1.25

    # NE Branch Street lane dashes & Central White Modular Beijing Divider Guardrail (lx = -7.20, ly in [19.5, 178.0])
    for bx_d in (-13.2, -1.35):
        yd = 20.0
        while yd + 3.6 <= 190.0:
            box_xy(bx_d - 0.07, bx_d + 0.07, yd, yd + 3.6, 0.0, 0.0034, paint_white)
            yd += 9.0
    gy = 19.5
    while gy < 177.9:
        gyn = min(178.0, gy + 2.60)
        root.box((-7.20, gy, 0.028), (0.24, 0.15, 0.056), rail_shoe)
        root.box((-7.20, gy, 0.42), (0.06, 0.06, 0.74), white_rail)
        root.cylinder((-7.20, gy + 0.04, 0.16), (-7.20, gyn - 0.04, 0.16), 0.018, white_rail, segments=8)
        root.cylinder((-7.20, gy + 0.04, 0.73), (-7.20, gyn - 0.04, 0.73), 0.022, white_rail, segments=8)
        for pk in range(5):
            py_k = gy + 0.28 + pk * ((gyn - gy - 0.56) / 4.0)
            root.cylinder((-7.20, py_k, 0.16), (-7.20, py_k, 0.72), 0.013, white_rail, segments=6)
        gy = gyn

    # SIGNATURE YELLOW-AND-WHITE SEGMENTED BULLNOSE SEPARATOR ISLAND (ly in [11.80, 13.00], lx in [9.0, 184.5], Z = 0..0.18)
    # Semicircular bullnose nose centered at (9.60, 12.40) with R = 0.60 m (WJ_02_facade bottom-right foreground!)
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
    # Segmented yellow-and-white alternating curb blocks along lx in [9.60, 184.5]
    xb_i = 9.60
    seg_k = 0
    while xb_i < 184.45:
        xbn = min(184.5, xb_i + 0.85)
        bm = island_yellow if seg_k % 2 == 0 else island_white
        box_xy(xb_i + 0.005, xbn - 0.005, 11.80, 12.04, -0.01, 0.182, bm)
        box_xy(xb_i + 0.005, xbn - 0.005, 12.76, 13.00, -0.01, 0.182, bm)
        box_xy(xb_i + 0.006, xbn - 0.006, 12.045, 12.755, -0.01, 0.178, island_top)
        xb_i = xbn
        seg_k += 1

    # Manholes & curb storm drains
    for mx, my in ((4.8, 5.2), (16.5, 1.4), (-6.0, 2.2), (28.5, 9.8), (20.2, 14.8), (54.0, 6.5)):
        root.cylinder((mx, my, 0.0), (mx, my, 0.006), 0.40, subgrade, segments=22)
        root.cylinder((mx, my, 0.003), (mx, my, 0.011), 0.36, cast_iron, segments=22)
    for sx_d in range(14, 182, 22):
        for sy_d in (-8.04, 17.24):
            box_xy(sx_d - 0.36, sx_d + 0.36, sy_d - 0.15, sy_d + 0.15, -0.025, 0.004, drain_pit)
            for k in range(8):
                bx = sx_d - 0.245 + k * 0.07
                box_xy(bx - 0.012, bx + 0.012, sy_d - 0.14, sy_d + 0.14, 0.004, 0.010, cast_iron)

    # -------------------------------------------------------------------------
    # 4. GRANITE SIDEWALKS (Z = 0.15), CORNER PLAZA APRON & PAVER PALLETS
    # -------------------------------------------------------------------------
    # NE Hongtai East St granite sidewalk: lx in [7.7, 185.5], ly in [17.40, 22.25], Z = 0.15
    box_xy(7.70, 185.5, 17.40, 22.25, -0.02, 0.144, subgrade)
    xc = 7.70
    idx = 0
    while xc < 185.45:
        xn = min(185.5, xc + 1.25)
        box_xy(xc + 0.005, xn - 0.005, 17.40, 17.66, -0.01, 0.154, curb_granite if idx % 2 == 0 else curb_granite_alt)
        box_xy(xc + 0.006, xn - 0.006, 17.665, 22.25, 0.143, 0.150, sw_granite[idx % 3])
        xc = xn
        idx += 1

    # Rounded T-junction Corner Curb (R = 3.20 m centered at (7.70, 20.60)) & Wide Corner Plaza Apron (lx in [4.5, 18.2], ly in [17.4, 28.0])
    rc_x, rc_y, rc_r = 7.70, 20.60, 3.20
    n_rc = 12
    for i in range(n_rc):
        a0 = math.pi + 0.5 * math.pi * (i / n_rc)
        a1 = math.pi + 0.5 * math.pi * ((i + 1) / n_rc)
        xi0, yi0 = rc_x + math.cos(a0) * (rc_r - 0.26), rc_y + math.sin(a0) * (rc_r - 0.26)
        xi1, yi1 = rc_x + math.cos(a1) * (rc_r - 0.26), rc_y + math.sin(a1) * (rc_r - 0.26)
        xo0, yo0 = rc_x + math.cos(a0) * rc_r, rc_y + math.sin(a0) * rc_r
        xo1, yo1 = rc_x + math.cos(a1) * rc_r, rc_y + math.sin(a1) * rc_r
        fan_v = [
            (rc_x, rc_y, 0.0), (xi0, yi0, 0.0), (xi1, yi1, 0.0),
            (rc_x, rc_y, 0.150), (xi0, yi0, 0.150), (xi1, yi1, 0.150),
        ]
        root.mesh(fan_v, [(3, 4, 5), (0, 2, 1), (1, 2, 5, 4)], sw_granite[i % 3])
        zc_lip = 0.035 if i < 4 else 0.154  # lowered flush ramp facing zebra crosswalk!
        cv = [
            (xi0, yi0, 0.0), (xo0, yo0, 0.0), (xo1, yo1, 0.0), (xi1, yi1, 0.0),
            (xi0, yi0, zc_lip), (xo0, yo0, zc_lip), (xo1, yo1, zc_lip), (xi1, yi1, zc_lip),
        ]
        root.mesh(cv, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], curb_granite)

    # Corner granite plaza apron between branch street and corner hoarding (lx in [4.50, 18.25], ly in [20.60, 28.00])
    box_xy(4.50, 18.25, 20.60, 28.00, -0.01, 0.150, sw_granite[0])
    box_xy(5.20, 14.20, 19.20, 25.50, 0.150, 0.154, corner_sand)

    # Stacked Grey Granite Paver-Stone Construction Pallets & Green Utility Box at corner (WJ_02_facade & WJ_detail_02!)
    pallets = (
        (5.90, 19.55, 1.05, 0.95, 0.72),
        (7.15, 19.45, 1.10, 0.98, 0.84),
        (8.45, 19.85, 1.02, 0.95, 0.76),
        (6.60, 21.05, 1.08, 1.02, 0.92),
        (10.35, 22.85, 1.45, 1.25, 1.42),
    )
    for px_p, py_p, pw_p, pd_p, ph_p in pallets:
        # Timber pallet base skid
        box_xy(px_p - pw_p * 0.5, px_p + pw_p * 0.5, py_p - pd_p * 0.5, py_p + pd_p * 0.5, 0.152, 0.24, pallet_wood)
        # Layered granite brick tiers
        n_layers = max(3, int(round((ph_p - 0.09) / 0.13)))
        lh = (ph_p - 0.09) / n_layers
        for lk in range(n_layers):
            zl0 = 0.24 + lk * lh + 0.004
            zl1 = 0.24 + (lk + 1) * lh - 0.004
            pm = pallet_stone_a if lk % 2 == 0 else pallet_stone_b
            box_xy(px_p - pw_p * 0.49, px_p + pw_p * 0.49, py_p - pd_p * 0.49, py_p + pd_p * 0.49, zl0, zl1, pm)

    # Small bright-green utility / sand box at corner (lx = 12.15, ly = 20.15) + low winter hedge patch (15.0..18.0, 20.7..21.8)
    box_xy(11.65, 12.75, 19.75, 20.55, 0.152, 0.74, util_green)
    box_xy(11.60, 12.80, 19.70, 20.60, 0.74, 0.80, util_green)
    box_xy(14.80, 18.00, 20.65, 21.80, 0.152, 0.58, winter_shrub)

    # NE Branch Street East & West Sidewalks (Z = 0.15) + SW Hongtai East St Sidewalk (ly in [-14.5, -8.2], Z = 0.15)
    yc = 20.60
    while yc < 197.9:
        yn = min(198.0, yc + 1.50)
        box_xy(4.50, 4.76, yc + 0.005, yn - 0.005, -0.01, 0.154, curb_granite if idx % 2 == 0 else curb_granite_alt)
        box_xy(4.765, 7.30, yc + 0.006, yn - 0.006, -0.01, 0.150, sw_granite[idx % 3])
        yc = yn
        idx += 1
    yc = 11.80
    while yc < 197.9:
        yn = min(198.0, yc + 1.50)
        box_xy(-19.46, -19.20, yc + 0.005, yn - 0.005, -0.01, 0.035 if yc < 17.0 else 0.154, curb_granite)
        box_xy(-23.20, -19.465, yc + 0.006, yn - 0.006, -0.01, 0.150, sw_granite[(idx + 1) % 3])
        yc = yn
        idx += 1
    for sx0, sx1 in ((-36.0, 185.5), (202.5, 221.2)):
        box_xy(sx0, sx1, -14.55, -8.20, -0.02, 0.144, subgrade)
        xc = sx0
        while xc < sx1 - 0.05:
            xn = min(sx1, xc + 1.50)
            box_xy(xc + 0.005, xn - 0.005, -8.46, -8.20, -0.01, 0.154, curb_granite if idx % 2 == 0 else curb_granite_alt)
            box_xy(xc + 0.006, xn - 0.006, -14.55, -8.465, 0.143, 0.150, sw_granite[idx % 3])
            xc = xn
            idx += 1

    # Continuous Unbroken Yellow Tactile Paving (盲道) on all sidewalks
    def tactile_x(xa_t: float, xb_t: float, yc_t: float) -> None:
        box_xy(xa_t, xb_t, yc_t - 0.18, yc_t + 0.18, 0.145, 0.154, tactile_yellow)
        for ry in (-0.10, -0.033, 0.033, 0.10):
            box_xy(xa_t + 0.04, xb_t - 0.04, yc_t + ry - 0.012, yc_t + ry + 0.012, 0.154, 0.1575, tactile_yellow)

    tactile_x(7.80, 185.0, 20.35)
    tactile_x(-35.6, 185.0, -10.10)
    box_xy(5.62, 5.98, 20.35, 197.5, 0.145, 0.155, tactile_yellow)
    box_xy(-21.18, -20.82, 12.2, 197.5, 0.145, 0.155, tactile_yellow)

    # -------------------------------------------------------------------------
    # 5. SIGNATURE #2: CONTINUOUS GREEN SITE HOARDING AT PODIUM CORNER SETBACK
    #    Layered behind ly = +18.8 tree row: ly = +22.2 (lx in [18.2, 78.0]) + corner return!
    # -------------------------------------------------------------------------
    # Front Emerald-Green Ribbed Site Hoarding along ly = +22.20, lx in [+18.20, +78.00], Z = 0.15 .. 2.35
    hx = 18.20
    bay_k = 0
    while hx < 77.95:
        hxn = min(78.00, hx + 3.00)
        blen = hxn - hx
        mx = 0.5 * (hx + hxn)
        # Sunlit vivid emerald-green panels on foreground-left bays [18.2..36.2] & deeper emerald behind parked SUVs [36.2..78.0]
        p_mat = hoard_emerald[bay_k % 3] if hx < 36.5 else hoard_deep[bay_k % 2]
        box_xy(hx + 0.04, hxn - 0.04, 22.18, 22.26, 0.36, 2.30, p_mat)
        # Horizontal fine mesh/rib relief strips & dark forest-green steel frame posts + top/bottom channels
        for rz in (0.98, 1.62):
            box_xy(hx + 0.05, hxn - 0.05, 22.165, 22.185, rz - 0.015, rz + 0.015, hoard_frame)
        box_xy(hx - 0.045, hx + 0.045, 22.15, 22.28, 0.15, 2.36, hoard_frame)
        box_xy(hx, hxn, 22.15, 22.28, 2.29, 2.35, hoard_frame)
        box_xy(hx, hxn, 22.15, 22.28, 0.34, 0.39, hoard_frame)
        # Diagonal black wind-brace rod on corner-most bright green bay (visible in WJ_detail_02!)
        if bay_k == 0:
            root.beam((hx + 0.06, 22.155, 2.28), (hx + 0.65, 22.155, 0.38), 0.032, 0.020, haz_black)
            root.beam((hx + 0.06, 22.155, 1.35), (hx + 0.42, 22.155, 2.28), 0.028, 0.018, haz_black)

        # 3D 45-degree Yellow-and-Black Diagonal Hazard Chevron Base Skirt (Z = 0.15 .. 0.35)
        box_xy(hx, hxn, 22.17, 22.27, 0.15, 0.35, haz_black)
        sw_st = 0.16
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

    # Corner Setback Angled Olive-Charcoal Corrugated Metal Hoarding Return (WJ_detail_02 center-left!)
    # Steps from (18.20, 22.20) -> (16.50, 22.45) -> (14.20, 27.80) with vertical ribs & overhanging lamp arms!
    return_segs = (
        (18.20, 22.20, 16.50, 22.45),
        (16.50, 22.45, 15.35, 25.10),
        (15.35, 25.10, 14.20, 27.80),
    )
    for rx0, ry0, rx1, ry1 in return_segs:
        dx_r, dy_r = rx1 - rx0, ry1 - ry0
        r_len = math.hypot(dx_r, dy_r)
        r_yaw = math.atan2(dy_r, dx_r)
        rmx, rmy = 0.5 * (rx0 + rx1), 0.5 * (ry0 + ry1)
        root.box((rmx, rmy, 1.24), (r_len, 0.07, 2.18), hoard_olive, local_yaw=r_yaw)
        root.box((rmx, rmy, 2.33), (r_len + 0.04, 0.10, 0.05), hoard_olive_dark, local_yaw=r_yaw)
        root.box((rx0, ry0, 1.25), (0.08, 0.10, 2.22), hoard_olive_dark, local_yaw=r_yaw)
        # Vertical corrugation ribs & overhanging gooseneck security lamp arm (visible in WJ_detail_02!)
        n_ribs = max(3, int(round(r_len / 0.28)))
        for rk in range(1, n_ribs):
            rf = rk / n_ribs
            px_r = rx0 + dx_r * rf
            py_r = ry0 + dy_r * rf
            root.box((px_r, py_r, 1.24), (0.035, 0.09, 2.14), hoard_olive_dark, local_yaw=r_yaw)
        # Overhanging black security lamp mast at post top
        root.cylinder((rx1, ry1, 2.32), (rx1, ry1, 2.74), 0.022, haz_black, segments=6)
        root.cylinder((rx1, ry1, 2.74), (rx1 - 0.36, ry1 - 0.15, 2.86), 0.018, haz_black, segments=6)
