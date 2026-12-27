"""Guangshun North St (广顺北大街) — Wangjing Huacai Commercial Center, Median Slate Wall, 52-Stall Parking Lot & 3D Granite Forecourt (Wave-2 GTA / R72 1080p64 Craft).

Local coordinate frame (CRITICAL near-north-border Y<=11000 lock declared by lead):
  origin = (399.2, 10947.9, 0.0), rotation_deg = -90.0
  wx = 399.2 + ly (+Y = DUE EAST 90 deg into Wangjing Huacai Center)
  wy = 10947.9 - lx (+X = DUE SOUTH 180 deg; -X = DUE NORTH 0 deg toward Y = 11000!)
  Strict safe local bounds: lx in [-47.5, +205.0], ly in [-34.0, +220.0], min_z >= 0.000 (wy_max <= 10995.0 < 11000.0)
  Roadway datum Z = 0.0; surface parking lot Z = 0.040; sidewalks & mall forecourt plaza Z = 0.150.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal margin inside lead's safe box [-47.5, +205.0] x [-34.0, +220.0]
_LX_MIN, _LX_MAX = -47.1, 204.2
_LY_MIN, _LY_MAX = -33.5, 219.2


def build_street(ir, root) -> None:
    rng = Random(208201)
    wear_rng = Random(208202)

    def mat(
        name: str,
        color: str,
        rough: float = 0.80,
        metal: float = 0.0,
        kind: str = "plain",
        emit: float = 0.0,
    ) -> int:
        return ir.mat(f"WJH_S_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit)

    # -------------------------------------------------------------------------
    # 5-Layer Guangshun North St & Surface-Parking-Lot Asphalt Patina Palette
    # -------------------------------------------------------------------------
    asphalt_base = mat("AsphaltAvenue", "#4f5155", rough=0.84, kind="asphalt")
    asphalt_lot = mat("AsphaltParkingLot", "#55585c", rough=0.83, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#46484c", rough=0.80, kind="asphalt")
    asphalt_joint = mat("AsphaltColdJoint", "#4b4d51", rough=0.82, kind="asphalt")
    asphalt_dust = mat("AsphaltGutterDust", "#615f5a", rough=0.88, kind="asphalt")
    asphalt_damp = mat("AsphaltOilDamp", "#3a3b3e", rough=0.75, kind="asphalt")
    # Natural low-contrast tire polish (rough=0.73..0.79 -> zero pale-blue sky stripes!)
    asphalt_polish = mat("AsphaltWheelPolish", "#45474b", rough=0.73, kind="asphalt")
    asphalt_worn = mat("AsphaltWheelWorn", "#4a4c50", rough=0.79, kind="asphalt")
    tar_seam = mat("BitumenCrackSeal", "#242526", rough=0.44)
    gutter_conc = mat("GutterConc", "#7c7974", rough=0.82)

    # -------------------------------------------------------------------------
    # Foreground Panel-Seamed Dark Slate-Teal Median Wall, Brick Path & Granite
    # -------------------------------------------------------------------------
    mortar_dark = mat("MortarBedDark", "#36393c", rough=0.92)
    lot_apron = mat("LotApron", "#726f6a", rough=0.86)
    hedge_soil = mat("PlanterSoil", "#3f372e", rough=0.91)

    slate_panels = [
        mat("MedianSlateTeal0", "#223c45", rough=0.56),
        mat("MedianSlateTeal1", "#27434d", rough=0.54),
        mat("MedianSlateTeal2", "#1e363f", rough=0.58),
    ]
    slate_coping = mat("MedianSlateCoping", "#2f4d58", rough=0.50)
    slate_seam = mat("MedianSlateSeam", "#111e23", rough=0.78)

    path_bricks = [
        mat("MedianBrickRed0", "#8e5144", rough=0.80),
        mat("MedianBrickRed1", "#7d463b", rough=0.82),
        mat("MedianBrickWarm", "#99604f", rough=0.79),
        mat("MedianBrickEdge", "#7e7b75", rough=0.78),
    ]

    plaza_light = [
        mat("PlazaGraniteLight0", "#a4a099", rough=0.73),
        mat("PlazaGraniteLight1", "#98948d", rough=0.75),
        mat("PlazaGraniteLight2", "#aeaaa3", rough=0.71),
        mat("PlazaGraniteLight3", "#8e8a83", rough=0.77),
    ]
    plaza_dark = [
        mat("PlazaGraniteDark0", "#6c6d70", rough=0.75),
        mat("PlazaGraniteDark1", "#616265", rough=0.77),
    ]
    plaza_accent = mat("PlazaWarmRoseGranite", "#96746a", rough=0.72)
    curb_stones = [
        mat("CurbGranite0", "#908d86", rough=0.75),
        mat("CurbGranite1", "#84817a", rough=0.78),
        mat("CurbGranite2", "#99958e", rough=0.74),
        mat("CurbGranite3", "#7a7770", rough=0.80),
    ]

    # -------------------------------------------------------------------------
    # Road Markings, Wheel Stops, Electronic Parking Toll Island & Hardware
    # -------------------------------------------------------------------------
    paint_white = mat("PaintThermoWhite", "#e1ded4", rough=0.62, kind="paint")
    paint_faded = mat("PaintThermoWorn", "#c0bdb3", rough=0.70, kind="paint")
    paint_yellow = mat("PaintBusYellow0", "#d9a536", rough=0.60, kind="paint")
    paint_yellow_worn = mat("PaintBusYellow1", "#c0912f", rough=0.67, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.62, kind="paint")
    tactile_yellow_alt = mat("TactileYellowAlt", "#c5952b", rough=0.65, kind="paint")

    wheel_rubber = mat("WheelStopRubber", "#222426", rough=0.78)
    bolt_steel = mat("AnchorBoltSteel", "#62666a", rough=0.42, metal=0.75, kind="metal")
    booth_alum = mat("TollBoothAlum", "#aeb4ba", rough=0.36, metal=0.62, kind="metal")
    booth_dark = mat("TollBoothFrame", "#34393e", rough=0.46, metal=0.52, kind="metal")
    booth_glass = mat("TollBoothGlass", "#3e5564", rough=0.08, kind="glass")
    booth_glow = mat("TollBoothInteriorGlow", "#ffe2b0", rough=0.40, emit=1.15)
    led_screen = mat("TollQrLedScreen", "#2588d8", rough=0.25, emit=1.45)
    lpr_ring = mat("LprLedFill", "#e8f2ff", rough=0.25, emit=1.60)
    boom_red = mat("BoomGateRed", "#c92e28", rough=0.46, kind="paint")

    bollard_inox = mat("BollardInox", "#b9bec3", rough=0.25, metal=0.82, kind="metal")
    bollard_gold = mat("BollardGoldRing", "#d2a53a", rough=0.32, metal=0.70, kind="metal")
    bollard_base = mat("BollardBaseDark", "#2d3034", rough=0.48, metal=0.48, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.58, metal=0.54, kind="metal")
    cast_iron_rib = mat("CastIronRib", "#5a544f", rough=0.51, metal=0.60, kind="metal")
    drain_pit = mat("DrainPit", "#1b1c1d", rough=0.92)

    def clamp_pt(px: float, py: float, pz: float) -> tuple[float, float, float]:
        return (max(_LX_MIN, min(_LX_MAX, px)), max(_LY_MIN, min(_LY_MAX, py)), max(0.0, pz))

    def mesh_safe(verts, faces, m, smooth: bool = False) -> None:
        root.mesh([clamp_pt(vx, vy, vz) for vx, vy, vz in verts], faces, m, smooth=smooth)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        za = max(0.0, min(z0, z1))
        zb = max(0.0, max(z0, z1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or zb - za < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (za + zb) * 0.5), (xb - xa, yb - ya, zb - za), m)

    def quad_xy(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        zz = max(0.0, z)
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.mesh(((xa, ya, zz), (xb, ya, zz), (xb, yb, zz), (xa, yb, zz)), ((0, 1, 2, 3),), m)

    _BEVEL_FACES = ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))

    def bevel_tile(x0: float, x1: float, y0: float, y1: float, z_bed: float, z_top: float, bev: float, m: int) -> None:
        xa = max(_LX_MIN, x0)
        xb = min(_LX_MAX, x1)
        ya = max(_LY_MIN, y0)
        yb = min(_LY_MAX, y1)
        w = xb - xa
        h = yb - ya
        b = min(bev, w * 0.32, h * 0.32)
        if w < 0.018 or h < 0.018 or b < 1e-4:
            return
        zb = max(0.0, z_bed)
        zt = max(zb + 1e-4, z_top)
        pts = (
            (xa, ya, zb),
            (xb, ya, zb),
            (xb, yb, zb),
            (xa, yb, zb),
            (xa + b, ya + b, zt),
            (xb - b, ya + b, zt),
            (xb - b, yb - b, zt),
            (xa + b, yb - b, zt),
        )
        root.mesh(pts, _BEVEL_FACES, m)

    def curb_stone_x(x0: float, x1: float, y_road: float, y_back: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.026 if z_top - z_bot > 0.08 else 0.008
        z_sh = z_top - cham
        if y_road > y_back:
            prof = ((y_back, z_bot), (y_road, z_bot), (y_road, z_sh), (y_road - cham, z_top), (y_back, z_top))
        else:
            prof = ((y_road, z_bot), (y_back, z_bot), (y_back, z_top), (y_road + cham, z_top), (y_road, z_sh))
        faces = ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 0, 5, 6), (2, 1, 6, 7), (3, 2, 7, 8), (4, 3, 8, 9), (0, 4, 9, 5))
        pts = [(x0, py, pz) for py, pz in prof] + [(x1, py, pz) for py, pz in prof]
        mesh_safe(pts, faces, m)

    def curb_stone_y(x_road: float, x_back: float, y0: float, y1: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.026 if z_top - z_bot > 0.08 else 0.008
        z_sh = z_top - cham
        if x_road > x_back:
            prof = ((x_back, z_bot), (x_road, z_bot), (x_road, z_sh), (x_road - cham, z_top), (x_back, z_top))
        else:
            prof = ((x_road, z_bot), (x_back, z_bot), (x_back, z_top), (x_road + cham, z_top), (x_road, z_sh))
        faces = ((4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9))
        pts = [(px, y0, pz) for px, pz in prof] + [(px, y1, pz) for px, pz in prof]
        mesh_safe(pts, faces, m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS Z>=0.0 PARCEL LOT APRONS & NON-OVERLAPPING ASPHALT DATUM
    # -------------------------------------------------------------------------
    # Wangjing Huacai & North office/terracotta parcel ground apron (lx in [-47.1, +10.0], ly in [55.5, 219.2])
    box_xy(-47.1, 8.80, 55.50, 219.2, 0.0, 0.148, lot_apron)
    # Donghuwan 26F residential complex parcel ground apron (lx in [23.5, 204.2], ly in [26.5, 219.2])
    box_xy(23.50, 204.2, 26.50, 219.2, 0.0, 0.148, lot_apron)
    # Behind-camera West parcel ground apron (ly in [-33.5, -16.5])
    box_xy(-47.1, 204.2, -33.5, -16.50, 0.0, 0.142, lot_apron)

    # Guangshun North St West/Southbound (-12.0..4.55), East/Northbound (7.25..21.80) & E-W Cross-Street (lx=10.0..21.5)
    quad_xy(-47.1, 204.2, -12.00, 4.55, 0.0, asphalt_base)
    quad_xy(-47.1, 204.2, 7.25, 21.80, 0.0, asphalt_base)
    quad_xy(10.00, 21.50, 21.80, 219.2, 0.0, asphalt_base)

    # -------------------------------------------------------------------------
    # 2. FOREGROUND CENTRAL MEDIAN DARK SLATE-TEAL STONE KERB WALL (ly=4.55..5.15,
    #    Z=0..0.58m) & MEDIAN PLANTER WITH step_61_s2 BRICK PEDESTRIAN PASS-THROUGH
    # -------------------------------------------------------------------------
    # Median pass-through gap at lx in [19.40, 21.20] (exposed in step_61_shot_1_c08_s2.png!)
    for mx0, mx1 in ((-47.1, 19.40), (21.20, 204.2)):
        # Raised dark winter soil trough for @lead's z_base=0.48 3D winter boxwood hedge (ly in [5.15, 6.99], Z = 0.0 .. 0.500 m)
        box_xy(mx0, mx1, 5.15, 6.99, 0.0, 0.500, hedge_soil)
        # Continuous dark shadow-reveal core behind open-joint slate panels
        box_xy(mx0 + 0.02, mx1 - 0.02, 4.57, 5.13, 0.0, 0.530, slate_seam)

        # Panel-seamed honed dark slate-teal wall panels (Z=0..0.53m) & chamfered overhanging coping stones (Z=0.53..0.58m)
        xp_m = mx0
        pi_m = 0
        while xp_m < mx1 - 0.05:
            step_m = 1.55 if -38.0 <= xp_m <= 42.0 else 3.10
            xpn_m = min(mx1, xp_m + step_m)
            s_mat = slate_panels[pi_m % 3]
            if -38.0 <= xp_m <= 42.0:
                bevel_tile(xp_m + 0.008, xpn_m - 0.008, 4.55, 5.15, 0.001, 0.530, 0.010, s_mat)
                bevel_tile(xp_m + 0.005, xpn_m - 0.005, 4.515, 5.185, 0.530, 0.580, 0.014, slate_coping)
            else:
                box_xy(xp_m + 0.010, xpn_m - 0.010, 4.55, 5.15, 0.001, 0.530, s_mat)
                box_xy(xp_m + 0.006, xpn_m - 0.006, 4.515, 5.185, 0.530, 0.580, slate_coping)
            xp_m = xpn_m
            pi_m += 1

        # East median slate/granite retaining wall along ly = 6.99 .. 7.25 (Z = 0.0 .. 0.545 m enclosing 0.50m soil bed!)
        xc_me = mx0
        ci_me = 0
        while xc_me < mx1 - 0.05:
            step_ce = 1.55 if -36.0 <= xc_me <= 42.0 else 3.10
            xne_m = min(mx1, xc_me + step_ce)
            curb_stone_x(xc_me + 0.004, xne_m - 0.004, 7.25, 6.99, 0.0, 0.545, slate_panels[ci_me % 3])
            xc_me = xne_m
            ci_me += 1

    # Return end-walls framing the step_61_s2 brick pedestrian pass-through (lx in [19.40, 21.20], ly in [4.55, 7.25])
    for rx_end, rx_in in ((19.40, 19.16), (21.20, 21.44)):
        curb_stone_y(rx_end, rx_in, 5.15, 6.99, 0.0, 0.545, slate_coping)
    box_xy(19.40, 21.20, 4.55, 7.25, 0.0, 0.052, mortar_dark)
    curb_stone_x(19.41, 21.19, 4.55, 4.77, 0.0, 0.058, curb_stones[0])
    curb_stone_x(19.41, 21.19, 7.25, 7.03, 0.0, 0.058, curb_stones[2])
    # Individual 3D running-bond terracotta & warm-red brick pavers cutting through the hedge break!
    by_p = 4.78
    brk_r = 0
    while by_p < 7.01:
        byn_p = min(7.02, by_p + 0.115)
        stag_b = 0.11 if (brk_r % 2 == 1) else 0.0
        bx_p = 19.42 - stag_b
        brk_c = 0
        while bx_p < 21.17:
            bx0_b = max(19.42, bx_p)
            bx1_b = min(21.18, bx_p + 0.214)
            if bx1_b - bx0_b >= 0.045:
                is_edge_b = (bx0_b <= 19.56) or (bx1_b >= 21.04)
                bm_p = path_bricks[3] if is_edge_b else path_bricks[(brk_r + brk_c) % 3]
                bevel_tile(bx0_b, bx1_b, by_p, byn_p - 0.005, 0.050, 0.060 + rng.uniform(-0.001, 0.001), 0.004, bm_p)
            bx_p += 0.22
            brk_c += 1
        by_p += 0.115
        brk_r += 1

    # -------------------------------------------------------------------------
    # 3. 5-LAYER GUANGSHUN NORTH ST (ly=7.25..21.80) & CROSS-STREET (lx=10..21.5)
    #    ASPHALT PATINA, BUS LANE MARKINGS, MANHOLES & STORM DRAINS
    # -------------------------------------------------------------------------
    for gy in (-11.86, 4.41, 7.39, 21.66):
        box_xy(-47.0, 204.0, gy - 0.14, gy + 0.14, 0.0003, 0.0014, gutter_conc)
    box_xy(10.00, 10.28, 22.0, 218.5, 0.0003, 0.0014, gutter_conc)
    box_xy(21.22, 21.50, 22.0, 218.5, 0.0003, 0.0014, gutter_conc)

    # Dusty curb/bus-stop wear bands & longitudinal paver cold seams
    box_xy(-46.8, 203.8, 17.35, 21.50, 0.0003, 0.0009, asphalt_dust)
    for jy in (10.60, 13.92, 17.25):
        box_xy(-46.8, 203.8, jy - 0.03, jy + 0.03, 0.0003, 0.0011, asphalt_joint)
    box_xy(15.72, 15.78, 22.0, 216.0, 0.0003, 0.0011, asphalt_joint)

    # Tar-rimmed utility trench cuts & weathered asphalt patches
    for tx0, tx1, ty0, ty1 in (
        (-16.0, -7.5, 9.2, 11.4),
        (-2.5, 6.2, 12.6, 15.0),
        (14.5, 23.0, 8.8, 11.0),
        (12.2, 18.8, 28.5, 35.5),
        (-28.0, -19.5, 15.2, 17.6),
    ):
        box_xy(tx0, tx1, ty0, ty1, 0.0003, 0.0015, asphalt_joint)
        for bx0, bx1, by0, by1 in (
            (tx0 - 0.02, tx1 + 0.02, ty0 - 0.018, ty0 + 0.018),
            (tx0 - 0.02, tx1 + 0.02, ty1 - 0.018, ty1 + 0.018),
            (tx0 - 0.018, tx0 + 0.018, ty0, ty1),
            (tx1 - 0.018, tx1 + 0.018, ty0, ty1),
        ):
            box_xy(bx0, bx1, by0, by1, 0.0006, 0.0027, tar_seam)
    for _ in range(42):
        px = rng.uniform(-44.0, 196.0)
        py = rng.uniform(7.8, 21.2)
        pw = rng.uniform(2.2, 8.6)
        pl = rng.uniform(0.7, 2.2)
        box_xy(px - pw * 0.5, px + pw * 0.5, max(7.5, py - pl * 0.5), min(21.5, py + pl * 0.5), 0.0003, 0.0012, asphalt_patch)

    # Low-contrast dual wheel-track tire-polish ribbons on visible Northbound avenue & E-W cross-street
    for lane_y in (8.95, 12.25, 15.58, 19.35):
        for w_off in (-0.82, 0.82):
            for x_start, n_s, step_x in ((-44.0, 20, 2.6), (8.0, 22, 2.8), (72.0, 20, 3.2)):
                cy = lane_y + w_off + wear_rng.uniform(-0.04, 0.04)
                v_in, v_out = [], []
                for j in range(n_s):
                    hw = wear_rng.uniform(0.14, 0.22) if 0 < j < n_s - 1 else 0.04
                    cy += wear_rng.uniform(-0.025, 0.025)
                    cx = min(202.0, x_start + j * step_x + wear_rng.uniform(-0.25, 0.25))
                    v_in.extend(((cx, cy - hw, 0.0021), (cx, cy + hw, 0.0021)))
                    v_out.extend(((cx, cy - hw * 1.45, 0.0016), (cx, cy + hw * 1.45, 0.0016)))
                f_q = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_s - 1)]
                mesh_safe(v_out, f_q, asphalt_worn)
                mesh_safe(v_in, f_q, [asphalt_polish if k % 6 != 3 else asphalt_worn for k in range(n_s - 1)])

    for lane_cx in (12.85, 18.60):
        for w_off in (-0.75, 0.75):
            cx = lane_cx + w_off
            v_in, v_out = [], []
            n_sc = 22
            for j in range(n_sc):
                hw = wear_rng.uniform(0.13, 0.20) if 0 < j < n_sc - 1 else 0.04
                cx += wear_rng.uniform(-0.02, 0.02)
                cy = 22.0 + j * 3.0 + wear_rng.uniform(-0.2, 0.2)
                v_in.extend(((cx - hw, cy, 0.0021), (cx + hw, cy, 0.0021)))
                v_out.extend(((cx - hw * 1.42, cy, 0.0016), (cx + hw * 1.42, cy, 0.0016)))
            f_qc = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_sc - 1)]
            mesh_safe(v_out, f_qc, asphalt_worn)
            mesh_safe(v_in, f_qc, asphalt_polish)

    # Meandering 3 mm proud bitumen crack-seal snakes
    for px, py, dx, dy, steps in (
        (-18.0, 9.8, 0.80, 0.03, 22),
        (-6.5, 13.4, 0.84, -0.03, 24),
        (4.5, 16.2, 0.78, 0.04, 22),
        (-11.0, 2.8, 0.76, 0.03, 18),
        (13.5, 24.5, 0.04, 0.78, 20),
        (17.2, 11.2, 0.82, -0.03, 20),
    ):
        for _ in range(steps):
            qx = min(200.0, px + dx + wear_rng.uniform(-0.05, 0.05))
            qy = py + dy + wear_rng.uniform(-0.04, 0.04)
            root.beam(clamp_pt(px, py, 0.0028), clamp_pt(qx, qy, 0.0028), wear_rng.uniform(0.016, 0.032), 0.0018, tar_seam)
            px, py = qx, qy

    # Roadway paint markings: solid median/curb lines, dashed lane dividers & dedicated yellow dashed bus lane
    for sy_solid in (-11.72, 4.28, 7.54):
        box_xy(-46.8, 203.5, sy_solid - 0.075, sy_solid + 0.075, 0.0005, 0.0034, paint_white)
    for ox0, ox1 in ((-46.8, -44.2), (-39.4, 2.5), (21.6, 203.5)):
        box_xy(ox0, ox1, 21.42, 21.56, 0.0005, 0.0034, paint_white)

    for dy_dash in (-8.0, -4.2, -0.4, 10.60, 13.92):
        xd = -46.0
        di = 0
        while xd + 3.8 <= 201.0:
            box_xy(xd, xd + 3.8, dy_dash - 0.075, dy_dash + 0.075, 0.0005, 0.0035, paint_faded if di % 3 == 1 else paint_white)
            xd += 9.2
            di += 1

    # Dedicated Northbound Transit Bus Lane yellow dashed divider at ly = +17.25
    xd_b = -46.0
    bi_y = 0
    while xd_b + 3.8 <= 201.0:
        if not (2.8 <= xd_b <= 21.4):
            box_xy(xd_b, xd_b + 3.8, 17.17, 17.33, 0.0005, 0.0036, paint_yellow if bi_y % 3 != 1 else paint_yellow_worn)
        xd_b += 7.6
        bi_y += 1

    # E-W Cross-Street mouth zebra crosswalk (lx in [10.4, 21.1], ly in [22.3, 26.3]), stop bars & dashed centerline
    cx_z = 10.45
    zi = 0
    while cx_z + 0.60 <= 21.05:
        box_xy(cx_z, cx_z + 0.60, 22.3, 26.3, 0.0005, 0.0036, paint_white if zi % 3 != 1 else paint_faded)
        cx_z += 1.22
        zi += 1
    box_xy(15.85, 21.20, 27.3, 27.68, 0.0005, 0.0036, paint_white)
    # Northbound avenue stop bar south of cross-street & median brick crossing
    box_xy(22.40, 22.78, 7.55, 21.40, 0.0005, 0.0035, paint_faded)

    yd_cs = 29.0
    while yd_cs + 3.6 <= 215.0:
        box_xy(15.68, 15.82, yd_cs, yd_cs + 3.6, 0.0005, 0.0034, paint_faded)
        yd_cs += 8.8

    # 32-seg concentric waffle-ribbed cast-iron manholes & 12-bar recessed storm-drain grates
    def add_manhole(cx: float, cy: float, radius: float = 0.37, z_base: float = 0.0) -> None:
        root.cylinder((cx, cy, z_base + 0.0004), (cx, cy, z_base + 0.0024), radius + 0.16, asphalt_damp, segments=32)
        for i in range(16):
            a0 = 2.0 * math.pi * i / 16 + 0.012
            a1 = 2.0 * math.pi * (i + 1) / 16 - 0.012
            r_in, r_out = radius + 0.022, radius + 0.12
            pts = (
                (cx + math.cos(a0) * r_in, cy + math.sin(a0) * r_in, z_base + 0.001),
                (cx + math.cos(a0) * r_out, cy + math.sin(a0) * r_out, z_base + 0.001),
                (cx + math.cos(a1) * r_out, cy + math.sin(a1) * r_out, z_base + 0.001),
                (cx + math.cos(a1) * r_in, cy + math.sin(a1) * r_in, z_base + 0.001),
                (cx + math.cos(a0) * (r_in + 0.005), cy + math.sin(a0) * (r_in + 0.005), z_base + 0.0055),
                (cx + math.cos(a0) * (r_out - 0.005), cy + math.sin(a0) * (r_out - 0.005), z_base + 0.0055),
                (cx + math.cos(a1) * (r_out - 0.005), cy + math.sin(a1) * (r_out - 0.005), z_base + 0.0055),
                (cx + math.cos(a1) * (r_in + 0.005), cy + math.sin(a1) * (r_in + 0.005), z_base + 0.0055),
            )
            mesh_safe(pts, _BEVEL_FACES, curb_stones[i % 4])
        root.cylinder((cx, cy, z_base + 0.002), (cx, cy, z_base + 0.0085), radius + 0.018, cast_iron, segments=32)
        root.cylinder((cx, cy, z_base + 0.004), (cx, cy, z_base + 0.0095), radius - 0.012, drain_pit, segments=32)
        root.cylinder((cx, cy, z_base + 0.006), (cx, cy, z_base + 0.0110), radius - 0.024, cast_iron, segments=32)
        for rr in (radius * 0.74, radius * 0.45):
            for k in range(20):
                b0 = 2.0 * math.pi * k / 20
                b1 = 2.0 * math.pi * (k + 0.72) / 20
                root.beam(
                    (cx + math.cos(b0) * rr, cy + math.sin(b0) * rr, z_base + 0.0122),
                    (cx + math.cos(b1) * rr, cy + math.sin(b1) * rr, z_base + 0.0122),
                    0.016,
                    0.003,
                    cast_iron_rib,
                )
        for k in range(16):
            ang = 2.0 * math.pi * k / 16
            ca, sa = math.cos(ang), math.sin(ang)
            root.beam(
                (cx + ca * radius * 0.22, cy + sa * radius * 0.22, z_base + 0.0122),
                (cx + ca * (radius - 0.045), cy + sa * (radius - 0.045), z_base + 0.0122),
                0.018,
                0.003,
                cast_iron_rib,
            )

    def add_storm_drain_x(cx: float, cy: float) -> None:
        box_xy(cx - 0.52, cx + 0.52, cy - 0.26, cy + 0.26, 0.0004, 0.0018, asphalt_damp)
        box_xy(cx - 0.42, cx + 0.42, cy - 0.19, cy + 0.19, 0.0005, 0.0055, gutter_conc)
        box_xy(cx - 0.37, cx + 0.37, cy - 0.15, cy + 0.15, 0.0006, 0.0040, drain_pit)
        for x_fr in (cx - 0.38, cx + 0.35):
            box_xy(x_fr, x_fr + 0.03, cy - 0.16, cy + 0.16, 0.002, 0.010, cast_iron)
        for y_fr in (cy - 0.16, cy + 0.135):
            box_xy(cx - 0.38, cx + 0.38, y_fr, y_fr + 0.025, 0.002, 0.010, cast_iron)
        for k in range(12):
            bx = cx - 0.315 + k * 0.0573
            box_xy(bx - 0.012, bx + 0.012, cy - 0.14, cy + 0.14, 0.0045, 0.0105, cast_iron_rib)

    for mx, my, mz in (
        (-10.5, 9.2, 0.0),
        (-1.8, 12.4, 0.0),
        (5.4, 15.6, 0.0),
        (16.8, 11.8, 0.0),
        (-22.5, 14.2, 0.0),
        (14.6, 31.5, 0.0),
        (-12.5, 31.8, 0.040),
        (-1.2, 32.0, 0.040),
    ):
        add_manhole(mx, my, 0.37, z_base=mz)
    for sx_d in range(-36, 76, 16):
        add_storm_drain_x(float(sx_d), 7.42)
        if not (2 <= sx_d <= 22):
            add_storm_drain_x(float(sx_d), 21.63)

    # -------------------------------------------------------------------------
    # 4. OUTER PLANTER KERBS (ly in [21.80, 23.40]), 52-STALL SURFACE PARKING LOT
    #    (ly in [24.00, 45.50], Z=0.040m) & ELECTRONIC PARKING TOLL ISLAND (6.5, 25.5)
    # -------------------------------------------------------------------------
    # Outer Roadside Planter Strip (ly in [21.80, 23.40]): broken at North Exit [-44.2, -39.5],
    # Main Toll Entrance [2.60, 10.00] & E-W Cross-Street [10.00, 21.50]
    for gx0, gx1 in ((-47.1, -44.2), (-39.5, 2.60), (21.50, 204.2)):
        box_xy(gx0, gx1, 21.80, 22.35, 0.0, 0.143, mortar_dark)
        box_xy(gx0 + 0.14, gx1 - 0.14, 22.35, 23.16, 0.0, 0.182, hedge_soil)
        xc_g = gx0
        ci_g = 0
        while xc_g < gx1 - 0.05:
            step_g = 0.60 if -38.0 <= xc_g <= 72.0 else 1.80
            xng = min(gx1, xc_g + step_g)
            curb_stone_x(xc_g + 0.0035, xng - 0.0035, 21.80, 22.06, 0.0, 0.160, curb_stones[ci_g % 4])
            curb_stone_x(xc_g + 0.0035, xng - 0.0035, 23.40, 23.16, 0.0, 0.162, curb_stones[(ci_g + 1) % 4])
            xc_g = xng
            ci_g += 1
        curb_stone_y(gx0, gx0 + 0.24, 21.80, 23.40, 0.0, 0.162, curb_stones[0])
        curb_stone_y(gx1, gx1 - 0.24, 21.80, 23.40, 0.0, 0.162, curb_stones[2])

    # Behind-camera West sidewalk (ly in [-16.5, -12.0], modular low-poly slabs)
    box_xy(-47.1, 204.2, -16.50, -12.26, 0.0, 0.150, plaza_light[1])
    box_xy(-47.1, 204.2, -12.26, -12.00, 0.0, 0.154, curb_stones[1])
    box_xy(-47.1, 204.2, -14.18, -13.82, 0.145, 0.154, tactile_yellow)

    # Surface Parking Lot Base Slab (lx in [-47.1, +10.0], ly in [23.40, 45.50], Z = 0.0 .. 0.040 m)
    # + Toll Driveway Throat (lx in [2.60, 10.00], ly in [21.80, 23.45]) & North Exit Throat ([-44.2, -39.5])
    box_xy(-47.1, 9.74, 23.40, 45.50, 0.0, 0.040, asphalt_lot)
    box_xy(2.60, 10.00, 21.80, 23.45, 0.0, 0.038, asphalt_lot)
    box_xy(-44.2, -39.5, 21.80, 23.45, 0.0, 0.038, asphalt_lot)

    # Low-contrast 5-layer parking-aisle patina (oil patches & wheel polish along main aisle ly = 31.8)
    for px_l in range(22):
        lx_p = rng.uniform(-44.0, 7.5)
        ly_p = rng.uniform(24.5, 44.8)
        box_xy(lx_p - 1.4, lx_p + 1.4, ly_p - 0.8, ly_p + 0.8, 0.0402, 0.0412, asphalt_patch)
    for w_off_l in (-0.85, 0.85):
        v_pl = []
        n_sl = 28
        cy_l = 31.85 + w_off_l
        for j in range(n_sl):
            hw_l = 0.18 if 0 < j < n_sl - 1 else 0.04
            cx_l = -41.0 + j * 1.75 + wear_rng.uniform(-0.15, 0.15)
            cy_l += wear_rng.uniform(-0.02, 0.02)
            v_pl.extend(((cx_l, cy_l - hw_l, 0.0418), (cx_l, cy_l + hw_l, 0.0418)))
        mesh_safe(v_pl, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_sl - 1)], asphalt_polish)

    # ELECTRONIC PARKING TOLL-GATE ISLAND at (6.5, 25.5) (booth + red/white boom arms + LPR plate cameras!)
    ix0, ix1, iy0, iy1 = 5.82, 7.18, 23.25, 28.95
    box_xy(ix0 + 0.14, ix1 - 0.14, iy0 + 0.14, iy1 - 0.14, 0.040, 0.184, mortar_dark)
    # Yellow-and-black 3-slope chamfered splitter-island curbstones
    yi_k = iy0
    ik_c = 0
    while yi_k < iy1 - 0.05:
        yin_k = min(iy1, yi_k + 0.57)
        km_i = paint_yellow if ik_c % 2 == 0 else wheel_rubber
        curb_stone_y(ix0, ix0 + 0.18, yi_k + 0.004, yin_k - 0.004, 0.040, 0.192, km_i)
        curb_stone_y(ix1, ix1 - 0.18, yi_k + 0.004, yin_k - 0.004, 0.040, 0.192, km_i)
        yi_k = yin_k
        ik_c += 1
    curb_stone_x(ix0 + 0.02, ix1 - 0.02, iy0, iy0 + 0.20, 0.040, 0.192, paint_yellow)
    curb_stone_x(ix0 + 0.02, ix1 - 0.02, iy1, iy1 - 0.20, 0.040, 0.192, paint_yellow)

    # Glazed Silver-Aluminum Attendant Toll Booth on Island (lx in [5.98, 7.02], ly in [25.65, 27.75], Z = 0.19..2.36 m)
    bx0, bx1, by0, by1 = 5.98, 7.02, 25.65, 27.75
    box_xy(bx0, bx1, by0, by1, 0.188, 1.02, booth_alum)
    # Corner structural mullions & upper fascia roof overhang
    for cx_b in (bx0 + 0.045, bx1 - 0.045):
        for cy_b in (by0 + 0.045, by1 - 0.045):
            box_xy(cx_b - 0.045, cx_b + 0.045, cy_b - 0.045, cy_b + 0.045, 1.02, 2.22, booth_dark)
    box_xy(bx0 + 0.03, bx1 - 0.03, by0 + 0.03, by1 - 0.03, 1.02, 2.20, booth_glass)
    # Interior attendant desk & warm ceiling light panel visible through glass
    box_xy(bx0 + 0.14, bx1 - 0.14, by0 + 0.14, by0 + 0.65, 0.88, 0.96, booth_dark)
    box_xy(bx0 + 0.22, bx1 - 0.22, by0 + 0.35, by1 - 0.35, 2.12, 2.17, booth_glow)
    bevel_tile(bx0 - 0.10, bx1 + 0.10, by0 - 0.12, by1 + 0.12, 2.20, 2.36, 0.028, booth_alum)
    box_xy(bx0 - 0.11, bx1 + 0.11, by0 - 0.13, by1 + 0.13, 2.24, 2.29, booth_dark)

    # Smart QR/Ticket Dispenser Pedestals, HD License-Plate Cameras (车牌识别) & Red-White Boom Arms
    for side_g, gx_cab, gy_boom, arm_len in ((-1.0, 6.04, 24.85, 2.75), (1.0, 6.96, 25.15, 2.45)):
        # Yellow-and-dark smart barrier drive cabinet
        bevel_tile(gx_cab - 0.18, gx_cab + 0.18, gy_boom - 0.18, gy_boom + 0.18, 0.188, 1.16, 0.015, paint_yellow)
        bevel_tile(gx_cab - 0.19, gx_cab + 0.19, gy_boom - 0.19, gy_boom + 0.19, 1.02, 1.22, 0.016, booth_dark)
        box_xy(gx_cab - 0.10, gx_cab + 0.10, gy_boom - 0.195, gy_boom - 0.175, 0.78, 0.98, led_screen)
        # Red-and-white striped octagonal boom barrier bar + red folding tip rest
        n_bseg = 6
        seg_l = arm_len / n_bseg
        for sb in range(n_bseg):
            ax0 = gx_cab + side_g * (0.18 + sb * seg_l)
            ax1 = gx_cab + side_g * (0.18 + (sb + 1) * seg_l)
            box_xy(min(ax0, ax1), max(ax0, ax1), gy_boom - 0.024, gy_boom + 0.024, 0.94, 1.015, boom_red if sb % 2 == 0 else paint_white)
        tip_ax = gx_cab + side_g * (0.18 + arm_len - 0.22)
        root.cylinder((tip_ax, gy_boom, 0.06), (tip_ax, gy_boom, 0.94), 0.014, boom_red, segments=8)

        # License-Plate Recognition (LPR) camera mast & hooded lens unit facing approaching cars
        cam_y = iy0 + 0.55 if side_g < 0 else iy1 - 0.55
        root.cylinder((gx_cab, cam_y, 0.188), (gx_cab, cam_y, 1.54), 0.038, booth_dark, segments=12)
        box_xy(gx_cab - 0.13, gx_cab + 0.13, cam_y - 0.18, cam_y + 0.18, 1.52, 1.68, booth_alum)
        lens_y = cam_y - 0.19 if side_g < 0 else cam_y + 0.19
        root.cylinder((gx_cab, lens_y, 1.60), (gx_cab, lens_y - 0.03 * (-side_g), 1.60), 0.045, booth_dark, segments=12)
        root.cylinder((gx_cab - 0.07, lens_y, 1.57), (gx_cab - 0.07, lens_y - 0.02 * (-side_g), 1.57), 0.026, lpr_ring, segments=10)

    # 52-Stall Surface Parking Lot (2.50 m x 4.90 m crisp white bays + 3D chamfered yellow-black rubber wheel stops!)
    def add_wheel_stop(xc_w: float, yc_w: float) -> None:
        # Low Z = 0.040..0.114 m chamfered trapezoidal rubber wheel stop with yellow reflective bands & hex anchor bolts
        bevel_tile(xc_w - 0.82, xc_w + 0.82, yc_w - 0.085, yc_w + 0.085, 0.040, 0.112, 0.026, wheel_rubber)
        for sx_y in (-0.52, 0.0, 0.52):
            bevel_tile(xc_w + sx_y - 0.13, xc_w + sx_y + 0.13, yc_w - 0.088, yc_w + 0.088, 0.044, 0.114, 0.022, paint_yellow)
        for bx_anc in (-0.34, 0.34):
            root.cylinder((xc_w + bx_anc, yc_w, 0.110), (xc_w + bx_anc, yc_w, 0.118), 0.018, bolt_steel, segments=6)

    def build_parking_row(x_start: float, x_end: float, y_front: float, y_back: float, skip_walk: bool) -> None:
        xp = x_start
        y_lo, y_hi = min(y_front, y_back), max(y_front, y_back)
        y_stop = y_back - 0.65 if y_back > y_front else y_back + 0.65
        st_idx = 0
        while xp + 2.48 <= x_end + 0.02:
            xpn = xp + 2.50
            xm_s = 0.5 * (xp + xpn)
            if not (skip_walk and -8.60 <= xm_s <= -4.90):
                pm_l = paint_white if st_idx % 3 != 1 else paint_faded
                box_xy(xp - 0.055, xp + 0.055, y_lo, y_hi, 0.0403, 0.0436, pm_l)
                box_xy(xpn - 0.055, xpn + 0.055, y_lo, y_hi, 0.0403, 0.0436, pm_l)
                box_xy(xp, xpn, y_back - 0.055, y_back + 0.055, 0.0403, 0.0436, pm_l)
                add_wheel_stop(xm_s, y_stop)
                if st_idx % 2 == 0:
                    root.cylinder((xm_s, 0.5 * (y_lo + y_hi), 0.0402), (xm_s, 0.5 * (y_lo + y_hi), 0.0416), 0.36, asphalt_damp, segments=12)
            xp = xpn
            st_idx += 1

    # Row 1 (16 stalls backing against outer hedge, lx in [-38.0, 2.0], ly in [24.25, 29.15])
    build_parking_row(-38.0, 2.0, y_front=29.15, y_back=24.25, skip_walk=False)
    # Row 2 & Row 3 (18 + 18 = 36 stalls in central double-loaded bay, lx in [-44.5, 3.0] skipping [-8.6, -4.9] walkway -> 16+18+18 = 52 stalls!)
    build_parking_row(-44.5, 3.0, y_front=34.45, y_back=39.35, skip_walk=True)
    build_parking_row(-44.5, 3.0, y_front=44.35, y_back=39.45, skip_walk=True)

    # Parking lot flush pedestrian zebra walkway (lx in [-8.3, -5.3], ly in [29.5, 45.2], Z=0.040..0.044 -> zero car clipping!)
    yp_w = 29.6
    while yp_w + 0.55 <= 45.2:
        box_xy(-8.25, -5.35, yp_w, yp_w + 0.55, 0.0404, 0.0438, paint_white)
        yp_w += 1.12

    # Directional white parking aisle arrows along ly = 31.85 & toll throat
    for ax_p, ay_p, dir_x, dir_y in ((-24.0, 31.85, 1.0, 0.0), (-2.0, 31.85, 1.0, 0.0), (4.4, 26.2, 0.0, 1.0), (8.3, 26.2, 0.0, -1.0)):
        if abs(dir_x) > 0.5:
            box_xy(ax_p - 1.15, ax_p + 1.15, ay_p - 0.12, ay_p + 0.12, 0.0404, 0.0436, paint_white)
            pts_a = [(ax_p + 1.10 * dir_x, ay_p - 0.38, 0.0438), (ax_p + 2.05 * dir_x, ay_p, 0.0438), (ax_p + 1.10 * dir_x, ay_p + 0.38, 0.0438)]
            if dir_x < 0:
                pts_a.reverse()
            mesh_safe(pts_a, [(0, 1, 2)], paint_white)
        else:
            box_xy(ax_p - 0.12, ax_p + 0.12, ay_p - 1.05, ay_p + 1.05, 0.0404, 0.0436, paint_white)
            pts_a = [(ax_p - 0.38, ay_p + 1.00 * dir_y, 0.0438), (ax_p + 0.38, ay_p + 1.00 * dir_y, 0.0438), (ax_p, ay_p + 1.90 * dir_y, 0.0438)]
            if dir_y < 0:
                pts_a.reverse()
            mesh_safe(pts_a, [(0, 1, 2)], paint_white)

    # -------------------------------------------------------------------------
    # 5. 3D BEVEL GRANITE MALL FORECOURT PLAZA (ly in [45.50, 55.50], Z=0.150m),
    #    CROSS-STREET & DONGHUWAN SIDEWALKS, 3D TACTILE TILES & BOLLARDS
    # -------------------------------------------------------------------------
    # Dark mortar beds under mall forecourt, cross-street sidewalks & Donghuwan fence apron
    box_xy(-47.1, 10.00, 45.50, 55.50, 0.0, 0.143, mortar_dark)
    box_xy(8.60, 10.00, 23.40, 219.2, 0.0, 0.143, mortar_dark)
    box_xy(21.50, 23.60, 23.40, 219.2, 0.0, 0.143, mortar_dark)
    box_xy(21.50, 204.2, 23.25, 26.55, 0.0, 0.143, mortar_dark)

    # 0.60 m 3-slope chamfered granite curbstones along Mall Forecourt (ly=45.50) & E-W Cross-Street (lx=10.00 & 21.50)
    ci = 0
    xc_f = -47.1
    while xc_f < 9.70:
        step_f = 0.60 if -38.0 <= xc_f <= 9.70 else 1.80
        xnf = min(9.74, xc_f + step_f)
        is_ramp_f = (-8.55 <= xc_f <= -5.05)
        curb_stone_x(xc_f + 0.0035, xnf - 0.0035, 45.50, 45.76, 0.038, 0.056 if is_ramp_f else 0.156, curb_stones[ci % 4])
        xc_f = xnf
        ci += 1

    yc_cs = 21.80
    while yc_cs < 219.1:
        step_cs = 0.60 if yc_cs < 56.0 else 1.80
        ync = min(219.2, yc_cs + step_cs)
        is_ramp_cs = (22.2 <= yc_cs <= 26.4)
        curb_stone_y(10.00, 9.74, yc_cs + 0.0035, ync - 0.0035, 0.0, 0.036 if is_ramp_cs else 0.156, curb_stones[ci % 4])
        curb_stone_y(21.50, 21.76, yc_cs + 0.0035, ync - 0.0035, 0.0, 0.036 if is_ramp_cs else 0.156, curb_stones[(ci + 2) % 4])
        yc_cs = ync
        ci += 1

    # Modular granite slabs on unseen far-north/south/east sidewalks (lx < -36.0, lx > 34.0, ly > 56.0)
    box_xy(-47.1, -36.0, 45.76, 55.50, 0.143, 0.150, plaza_light[1])
    box_xy(8.60, 9.74, 55.20, 219.2, 0.143, 0.150, plaza_light[0])
    box_xy(21.76, 23.60, 56.0, 219.2, 0.143, 0.150, plaza_light[1])
    box_xy(34.0, 204.2, 23.25, 26.55, 0.143, 0.150, plaza_light[0])
    box_xy(34.0, 204.2, 22.06, 22.36, 0.143, 0.150, plaza_light[1])

    # Unbroken 0.40 m 3D ribbed & 3x3-blistered yellow tactile tiles (盲道)
    def add_tactile_tile(xc_t: float, yc_t: float, zt: float, axis_x: bool, blister: bool) -> None:
        tm = tactile_yellow if int(round((xc_t + yc_t + 120.0) * 2.5)) % 2 == 0 else tactile_yellow_alt
        bevel_tile(xc_t - 0.196, xc_t + 0.196, yc_t - 0.196, yc_t + 0.196, zt - 0.009, zt, 0.006, tm)
        if blister:
            for bx in (-0.11, 0.0, 0.11):
                for by in (-0.11, 0.0, 0.11):
                    bevel_tile(xc_t + bx - 0.026, xc_t + bx + 0.026, yc_t + by - 0.026, yc_t + by + 0.026, zt, zt + 0.0045, 0.008, tm)
        elif axis_x:
            for ry in (-0.115, -0.038, 0.038, 0.115):
                bevel_tile(xc_t - 0.155, xc_t + 0.155, yc_t + ry - 0.014, yc_t + ry + 0.014, zt, zt + 0.0040, 0.004, tm)
        else:
            for rx in (-0.115, -0.038, 0.038, 0.115):
                bevel_tile(xc_t + rx - 0.014, xc_t + rx + 0.014, yc_t - 0.155, yc_t + 0.155, zt, zt + 0.0040, 0.004, tm)

    # Mall forecourt tactile path along yc = 46.60 (lx = -47.0 .. +9.25)
    box_xy(-47.0, 9.45, 46.41, 46.79, 0.143, 0.150, tactile_yellow_alt)
    box_xy(-47.0, -35.8, 46.42, 46.78, 0.145, 0.154, tactile_yellow)
    xt_f = -35.6
    while xt_f <= 9.25:
        is_bl_f = (-8.6 <= xt_f <= -5.0) or (xt_f >= 8.85)
        add_tactile_tile(xt_f, 46.60, 0.154, axis_x=True, blister=is_bl_f)
        xt_f += 0.40

    # Cross-street North tactile path along xc = 9.25 (3D tiles ly = 22.4..55.6, unbroken bar 55.8..219.0)
    box_xy(9.06, 9.44, 22.2, 219.0, 0.143, 0.150, tactile_yellow_alt)
    yt_cn = 22.4
    while yt_cn <= 55.6:
        if abs(yt_cn - 46.60) > 0.22:
            add_tactile_tile(9.25, yt_cn, 0.154, axis_x=False, blister=(yt_cn <= 26.6))
        yt_cn += 0.40
    box_xy(9.07, 9.43, 55.8, 219.0, 0.145, 0.154, tactile_yellow)

    # Cross-street South tactile path along xc = 22.45 (3D tiles ly = 22.4..55.6) & Donghuwan frontage (lx <= 34.0)
    box_xy(22.26, 22.64, 22.2, 219.0, 0.143, 0.150, tactile_yellow_alt)
    yt_cs = 22.4
    while yt_cs <= 55.6:
        add_tactile_tile(22.45, yt_cs, 0.154, axis_x=False, blister=(yt_cs <= 26.6))
        yt_cs += 0.40
    box_xy(22.27, 22.63, 55.8, 219.0, 0.145, 0.154, tactile_yellow)

    box_xy(22.65, 204.0, 24.26, 24.64, 0.143, 0.150, tactile_yellow_alt)
    xt_dw = 22.85
    while xt_dw <= 34.0:
        add_tactile_tile(xt_dw, 24.45, 0.154, axis_x=True, blister=(xt_dw <= 23.4))
        xt_dw += 0.40
    box_xy(34.2, 204.0, 24.27, 24.63, 0.145, 0.154, tactile_yellow)

    # Architectural two-tone granite paver selector (with ceremonial circular medallion inlay under @landmark's (-5.8, 48.2) rabbit plinth!)
    def huacai_plaza_mat(xm: float, ym: float, rk: int, ck: int) -> int:
        dr = math.hypot(xm - (-5.80), ym - 48.20)
        if 1.95 <= dr <= 2.38 or 2.85 <= dr <= 3.18:
            return plaza_accent if (rk + ck) % 2 == 0 else plaza_dark[0]
        if abs((xm / 3.6) - round(xm / 3.6)) < 0.068 or abs(((ym - 45.76) / 3.2) - round((ym - 45.76) / 3.2)) < 0.078:
            return plaza_dark[(rk + ck) % 2]
        return plaza_light[(rk * 3 + ck) % 4]

    def fill_granite_bevel(
        xa: float,
        xb: float,
        ya: float,
        yb: float,
        pw: float,
        ph: float,
        z_bed: float = 0.143,
        z_top: float = 0.150,
        skip_fn=None,
    ) -> None:
        rk = 0
        yy = ya
        while yy < yb - 0.015:
            y1 = min(yb, yy + ph - 0.006)
            stag = (pw * 0.5) if (rk % 2 == 1) else 0.0
            xx = xa - stag
            ck = 0
            while xx < xb - 0.015:
                x0 = max(xa, xx)
                x1 = min(xb, xx + pw - 0.006)
                if x1 - x0 >= 0.040 and y1 - yy >= 0.040:
                    xm, ym = 0.5 * (x0 + x1), 0.5 * (yy + y1)
                    if skip_fn is None or not skip_fn(xm, ym):
                        bevel_tile(
                            x0,
                            x1,
                            yy,
                            y1,
                            z_bed,
                            z_top + rng.uniform(-0.0010, 0.0010),
                            0.005,
                            huacai_plaza_mat(xm, ym, rk, ck),
                        )
                xx += pw
                ck += 1
            yy += ph
            rk += 1

    # Zone A: Visible Mall Forecourt Granite Plaza (lx in [-36.0, +9.74], ly in [45.765, 55.20])
    fill_granite_bevel(
        -36.0,
        9.74,
        45.765,
        55.20,
        0.190,
        0.145,
        skip_fn=lambda xm, ym: (46.39 <= ym <= 46.81) or (9.04 <= xm <= 9.46),
    )

    # Zone B: Toll-Island Top Paving (Z=0.190m) & Visible Outer Roadside Curb Walkways (lx <= 34.0)
    fill_granite_bevel(6.00, 7.00, 23.45, 28.75, 0.22, 0.18, z_bed=0.184, z_top=0.190, skip_fn=lambda xm, ym: (25.63 <= ym <= 27.77))
    fill_granite_bevel(-36.0, 2.58, 22.065, 22.36, 0.24, 0.14)
    box_xy(-39.5, -36.0, 22.065, 22.36, 0.143, 0.150, plaza_light[0])
    fill_granite_bevel(21.52, 34.0, 22.065, 22.36, 0.26, 0.14)

    # Zone C: Visible Cross-Street North/South Sidewalks (ly <= 56.0) & Donghuwan Frontage Walk (lx <= 34.0)
    fill_granite_bevel(
        8.60,
        9.735,
        22.00,
        45.76,
        0.22,
        0.18,
        skip_fn=lambda xm, ym: (9.04 <= xm <= 9.46),
    )
    fill_granite_bevel(
        21.765,
        23.58,
        23.40,
        56.00,
        0.23,
        0.18,
        skip_fn=lambda xm, ym: (22.24 <= xm <= 22.66) or (24.24 <= ym <= 24.66),
    )
    fill_granite_bevel(
        23.58,
        34.00,
        23.40,
        26.50,
        0.24,
        0.18,
        skip_fn=lambda xm, ym: (24.24 <= ym <= 24.66),
    )

    # Brushed Stainless-Steel & Gold-Ring Mall Forecourt Security Bollards (ly = 45.98 & cross-street corner)
    for bx_pl in range(-32, 10, 2):
        if -9 <= bx_pl <= -5:
            continue
        xf_b = float(bx_pl)
        root.cylinder((xf_b, 45.98, 0.150), (xf_b, 45.98, 0.185), 0.105, bollard_base, segments=16)
        root.cylinder((xf_b, 45.98, 0.185), (xf_b, 45.98, 0.740), 0.072, bollard_inox, segments=16)
        root.cylinder((xf_b, 45.98, 0.740), (xf_b, 45.98, 0.805), 0.074, bollard_gold, segments=16)
        root.cylinder((xf_b, 45.98, 0.805), (xf_b, 45.98, 0.885), 0.072, bollard_inox, segments=16)
        root.cylinder((xf_b, 45.98, 0.885), (xf_b, 45.98, 0.905), 0.054, bollard_inox, segments=16)
