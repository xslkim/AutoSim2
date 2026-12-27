"""Guangshun North Ave (广顺北大街) — Wangjing Huacai Commercial Center, Parking Zone & Greenbelt Hedges.

Local coordinate frame (near-north-border Y<=11000 lock declared by lead):
  origin = (399.2, 10947.9, 0.0), rotation_deg = -90.0
  wx = 399.2 + ly, wy = 10947.9 - lx
  +X = South (right in WJ_03_facade); -X = North (left, wy -> 11000); +Y = East (forward toward Huacai)
  Safe local bounds: lx in [-48.5, +205.0], ly in [-42.0, +235.0] (NEVER set lx < -48.5!)
  Roadway datum Z = 0.0; surface parking lot Z = 0.04; plaza & sidewalks Z = 0.15.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal clamp margin inside lead's safe box [-48.5, +205.0] x [-42.0, +235.0]
_LX_MIN, _LX_MAX = -47.8, 203.0
_LY_MIN, _LY_MAX = -40.5, 233.0


def build_street(ir, root) -> None:
    rng = Random(20801)
    wear_rng = Random(20802)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"WJH_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Roadway, surface parking & ground materials
    asphalt = mat("AsphaltMain", "#4e5054", rough=0.83, kind="asphalt")
    asphalt_lot = mat("AsphaltParkingLot", "#55575b", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#434549", rough=0.79, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#605e5a", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3d3f43", rough=0.71, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292a", rough=0.55)
    gutter_conc = mat("GutterConc", "#7c7974", rough=0.83)
    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    lot_apron = mat("LotApron", "#726f6a", rough=0.86)
    hedge_soil = mat("HedgeSoil", "#3f372e", rough=0.91)

    # Foreground dark blue-grey median barrier wall & granite curbs/plaza pavers
    median_wall_blue = mat("MedianWallBlueGrey", "#263e47", rough=0.62)
    median_wall_cap = mat("MedianWallCoping", "#314b55", rough=0.58)
    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#817e78", rough=0.79)
    plaza_granite = [
        mat("PlazaGranite0", "#9c9891", rough=0.77),
        mat("PlazaGranite1", "#8e8a83", rough=0.79),
        mat("PlazaGranite2", "#a7a39c", rough=0.75),
    ]

    # Markings, parking equipment & festive rabbit plaza sculpture
    paint_white = mat("PaintWhite", "#e0ddd3", rough=0.62, kind="paint")
    paint_faded = mat("PaintWhiteWorn", "#bfbcb2", rough=0.69, kind="paint")
    paint_yellow = mat("PaintYellow", "#d6a434", rough=0.61, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    wheel_black = mat("WheelStopBlack", "#232526", rough=0.82)
    booth_metal = mat("TollBoothGrey", "#555a5e", rough=0.46, metal=0.45, kind="metal")
    boom_red = mat("BoomGateRed", "#c4302b", rough=0.50, kind="paint")
    bollard_inox = mat("BollardInox", "#adb3b7", rough=0.30, metal=0.76, kind="metal")
    fest_red = mat("FestiveCrimson", "#ad2321", rough=0.52, kind="paint")
    fest_gold = mat("FestiveGold", "#e3b538", rough=0.38, metal=0.42, kind="paint")
    rabbit_white = mat("RabbitSnowWhite", "#eceef1", rough=0.48)
    rabbit_pink = mat("RabbitInnerEar", "#d86e73", rough=0.55)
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
    # 1. CONTINUOUS SUB-GRADE SEAL & PERIPHERAL PARCEL LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, subgrade)

    # Huacai building & North flank parcel apron (lx in [-47.6, +9.5], ly in [+56.0, +232.5], Z = 0.140)
    box_xy(-47.6, 9.5, 56.0, 232.5, -0.005, 0.140, lot_apron)
    box_xy(-47.6, -44.0, 24.0, 56.0, -0.005, 0.140, lot_apron)
    # Donghuwan South-East residential complex parcel apron (lx in [+23.0, +202.5], ly in [+24.0, +232.5], Z = 0.140)
    box_xy(23.0, 202.5, 24.0, 232.5, -0.005, 0.140, lot_apron)
    # West-side parcel apron behind camera (ly in [-40.2, -16.5], Z = 0.140)
    box_xy(-47.6, 202.5, -40.2, -16.5, -0.005, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. GUANGSHUN NORTH ST WEST & EAST CARRIAGEWAYS (Z = 0.0) & MEDIAN HEDGE BED
    # -------------------------------------------------------------------------
    # West / Southbound carriageway (camera side): ly in [-12.0, +4.40], lx in [-47.6, +202.5]
    box_xy(-47.6, 202.5, -12.00, 4.40, -0.045, 0.0, asphalt)
    # East / Northbound main & bus carriageway: ly in [+7.60, +21.20], lx in [-47.6, +202.5]
    box_xy(-47.6, 202.5, 7.60, 21.20, -0.045, 0.0, asphalt)
    # E-W Cross-Street (side canyon between Huacai & tall narrow residential tower): lx in [+11.3, +19.7], ly in [+21.2, +232.5]
    box_xy(11.30, 19.70, 21.20, 232.5, -0.045, 0.0, asphalt)

    # Concrete gutter strips hugging curbs & median
    for gy in (-11.86, 4.26, 7.74, 21.06):
        box_xy(-47.5, 202.0, gy - 0.13, gy + 0.13, 0.0, 0.0014, gutter_conc)
    box_xy(11.30, 11.56, 24.0, 232.0, 0.0, 0.0014, gutter_conc)
    box_xy(19.44, 19.70, 24.0, 232.0, 0.0, 0.0014, gutter_conc)

    # Dusty curb shoulders & non-uniform asphalt repair patches
    box_xy(-47.0, 201.0, 17.85, 20.95, 0.0, 0.0009, asphalt_dust)
    for _ in range(38):
        px = rng.uniform(-44.0, 195.0)
        py = rng.choice((rng.uniform(-11.2, 3.8), rng.uniform(8.2, 20.6)))
        pw = rng.uniform(2.2, 8.8)
        pl = rng.uniform(0.7, 2.3)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0012, asphalt_patch)

    # Wheel-track wear ribbons along Guangshun North St
    for lane_y in (-9.8, -6.2, -2.6, 1.4, 9.5, 12.8, 16.1, 19.4):
        for w_off in (-0.80, 0.80):
            for x_start in (-42.0, 14.0, 74.0, 134.0):
                cy = lane_y + w_off + wear_rng.uniform(-0.05, 0.05)
                verts = []
                n_s = 16
                for j in range(n_s):
                    hw = wear_rng.uniform(0.12, 0.22) if 0 < j < n_s - 1 else 0.03
                    cy += wear_rng.uniform(-0.03, 0.03)
                    cx = min(201.5, x_start + j * 3.2 + wear_rng.uniform(-0.35, 0.35))
                    verts.extend(((cx, cy - hw, 0.0019), (cx, cy + hw, 0.0019)))
                faces = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_s - 1)]
                root.mesh(verts, faces, asphalt_wear)

    # Irregular tar crack sealant seams
    for px, py, dx, dy, steps in (
        (-12.0, 1.8, 0.78, 0.03, 20),
        (3.5, -2.4, 0.82, -0.03, 18),
        (-4.0, 12.5, 0.85, 0.03, 22),
        (14.0, 15.8, 0.75, -0.04, 18),
    ):
        for _ in range(steps):
            qx = min(200.0, px + dx + wear_rng.uniform(-0.05, 0.05))
            qy = py + dy + wear_rng.uniform(-0.04, 0.04)
            root.beam((px, py, 0.0024), (qx, qy, 0.0024), wear_rng.uniform(0.015, 0.030), 0.0015, tar_seam)
            px, py = qx, qy

    # Roadway paint markings: solid median/curb lines, dashed lane dividers & dedicated yellow dashed bus lane
    for sy_solid in (-11.72, 4.12, 7.88, 20.92):
        box_xy(-47.2, 202.0, sy_solid - 0.075, sy_solid + 0.075, 0.0, 0.0034, paint_white)
    for dy_dash in (-8.0, -4.4, -0.8, 11.20, 14.50):
        xd = -46.0
        while xd + 3.8 <= 200.0:
            box_xy(xd, xd + 3.8, dy_dash - 0.075, dy_dash + 0.075, 0.0, 0.0034, paint_white)
            xd += 9.4
    # Dedicated Northbound Bus Lane yellow dashed divider at ly = +17.75
    xd = -45.0
    while xd + 3.6 <= 200.0:
        box_xy(xd, xd + 3.6, 17.67, 17.83, 0.0, 0.0035, paint_yellow)
        xd += 7.6

    # E-W Cross-Street mouth zebra crosswalk (ly in [21.8, 25.6], lx in [11.6, 19.4]) & dashed centerline
    cx_z = 11.75
    while cx_z + 0.58 <= 19.3:
        box_xy(cx_z, cx_z + 0.58, 21.8, 25.6, 0.0, 0.0035, paint_white)
        cx_z += 1.25
    yd_cs = 28.0
    while yd_cs + 3.5 <= 228.0:
        box_xy(15.43, 15.57, yd_cs, yd_cs + 3.5, 0.0, 0.0034, paint_faded)
        yd_cs += 8.8

    # Manholes & storm drains
    for mx, my in ((-3.5, 1.9), (6.5, -2.2), (1.8, 11.5), (14.2, 18.6), (15.5, 34.0)):
        root.cylinder((mx, my, 0.0), (mx, my, 0.006), 0.40, subgrade, segments=20)
        root.cylinder((mx, my, 0.003), (mx, my, 0.011), 0.36, cast_iron, segments=20)
    for sx_d in range(-38, 196, 22):
        if 10 <= sx_d <= 21 or -37 <= sx_d <= -29:
            continue
        for sy_d in (4.24, 21.04):
            box_xy(sx_d - 0.36, sx_d + 0.36, sy_d - 0.15, sy_d + 0.15, -0.025, 0.004, drain_pit)
            for k in range(8):
                bx = sx_d - 0.245 + k * 0.07
                box_xy(bx - 0.012, bx + 0.012, sy_d - 0.14, sy_d + 0.14, 0.004, 0.010, cast_iron)

    # -------------------------------------------------------------------------
    # 3. LAYER 1B & 2B: FOREGROUND MEDIAN WALL & OUTER GREENBELT HEDGE CURBS
    # -------------------------------------------------------------------------
    # Foreground Dark Blue-Grey Median Barrier Curb Wall (ly in [4.40, 4.95], Z = 0.0 .. 0.50 m, WJ_03_facade bottom!)
    xm_w = -47.5
    w_idx = 0
    while xm_w < 202.2:
        xmn = min(202.3, xm_w + 2.50)
        box_xy(xm_w + 0.008, xmn - 0.008, 4.40, 4.92, -0.01, 0.46, median_wall_blue)
        box_xy(xm_w + 0.004, xmn - 0.004, 4.37, 4.96, 0.46, 0.505, median_wall_cap)
        # East median curb retaining lip along ly = 7.60
        box_xy(xm_w + 0.006, xmn - 0.006, 7.34, 7.60, -0.01, 0.22, curb_granite if w_idx % 2 == 0 else curb_granite_alt)
        xm_w = xmn
        w_idx += 1
    # Foreground median planting soil bed (ly in [4.92, 7.34], Z = 0.15 .. 0.20) for env_traffic.py dark-green hedge!
    box_xy(-47.5, 202.3, 4.92, 7.34, -0.01, 0.195, hedge_soil)

    # Outer Roadside Greenbelt Curb & Hedge Planter Strip: ly in [21.20, 24.00], Z = 0.15
    # Split cleanly at Parking Lot North Entrance [-36.0, -29.5] and E-W Cross-Street Mouth [+9.5, +21.5]!
    for gx0, gx1 in ((-47.5, -36.0), (-29.5, 9.50), (21.50, 202.3)):
        xc = gx0
        idx = 0
        while xc < gx1 - 0.05:
            xn = min(gx1, xc + 1.25)
            cm = curb_granite if idx % 2 == 0 else curb_granite_alt
            box_xy(xc + 0.005, xn - 0.005, 21.20, 21.46, -0.01, 0.158, cm)
            box_xy(xc + 0.005, xn - 0.005, 23.74, 24.00, -0.01, 0.158, cm)
            box_xy(xc + 0.006, xn - 0.006, 21.465, 22.15, -0.01, 0.150, plaza_granite[idx % 3])
            xc = xn
            idx += 1
        # Planted soil trough for outer roadside green hedge & lampposts (ly in [22.15, 23.74], Z = 0.175)
        box_xy(gx0 + 0.12, gx1 - 0.12, 22.15, 23.74, -0.01, 0.175, hedge_soil)
        box_xy(gx0, gx0 + 0.16, 21.20, 24.00, -0.01, 0.160, curb_granite)
        box_xy(gx1 - 0.16, gx1, 21.20, 24.00, -0.01, 0.160, curb_granite)

    # West behind-camera sidewalk (ly in [-16.5, -12.0], Z = 0.15) + East sidewalk south of cross-street (lx > 21.5, ly in [24.0, 27.5])
    box_xy(-47.5, 202.3, -16.50, -12.26, -0.01, 0.150, plaza_granite[1])
    box_xy(-47.5, 202.3, -12.26, -12.00, -0.01, 0.154, curb_granite)
    box_xy(21.50, 202.3, 24.00, 27.50, -0.01, 0.150, plaza_granite[0])
    box_xy(-47.5, 202.3, -14.18, -13.82, 0.145, 0.155, tactile_yellow)

    # E-W Cross-Street North & South Sidewalks (lx in [9.5, 11.3] & [19.7, 23.0], ly in [21.5, 232.0], Z = 0.15)
    yc = 21.50
    idx = 0
    while yc < 231.9:
        yn = min(232.0, yc + 1.50)
        cm = curb_granite if idx % 2 == 0 else curb_granite_alt
        zc_cs = 0.035 if yc < 25.8 else 0.154
        box_xy(11.04, 11.30, yc + 0.005, yn - 0.005, -0.01, zc_cs, cm)
        box_xy(9.50, 11.035, yc + 0.006, yn - 0.006, -0.01, 0.150, plaza_granite[idx % 3])
        box_xy(19.70, 19.96, yc + 0.005, yn - 0.005, -0.01, zc_cs, cm)
        box_xy(19.965, 23.05, yc + 0.006, yn - 0.006, -0.01, 0.150, plaza_granite[(idx + 1) % 3])
        yc = yn
        idx += 1

    # -------------------------------------------------------------------------
    # 4. LAYER 3A: FORECOURT SURFACE PARKING ZONE (停车区, Z = 0.04 m)
    #    lx in [-44.5, +9.5], ly in [+24.0, +44.5] + Driveway Entry Boom Gate
    # -------------------------------------------------------------------------
    # Parking lot asphalt apron + North driveway throat (lx in [-36.0, -29.5], ly in [21.2, 24.0])
    box_xy(-44.5, 9.50, 24.00, 44.50, -0.03, 0.040, asphalt_lot)
    box_xy(-36.0, -29.5, 21.20, 24.05, -0.03, 0.035, asphalt_lot)

    # Parking Entry/Exit Splitter Island & Automatic Yellow-Black Boom Barrier Gate at (-32.75, 25.5)
    box_xy(-33.15, -32.35, 23.80, 28.10, 0.035, 0.19, paint_yellow)
    for ky_b in range(4):
        box_xy(-33.16, -32.34, 24.10 + ky_b * 1.0, 24.55 + ky_b * 1.0, 0.038, 0.193, wheel_black)
    # Automatic ticket housings & red-white horizontal barrier boom arms
    for bx_g, arm_dir in ((-32.75, -1.0), (-32.75, 1.0)):
        gy_g = 25.2 if arm_dir < 0 else 26.8
        box_xy(bx_g - 0.20, bx_g + 0.20, gy_g - 0.20, gy_g + 0.20, 0.19, 1.18, paint_yellow)
        box_xy(bx_g - 0.21, bx_g + 0.21, gy_g - 0.21, gy_g + 0.21, 0.98, 1.20, booth_metal)
        for seg_b in range(5):
            ax0 = bx_g + arm_dir * (0.20 + seg_b * 0.52)
            ax1 = bx_g + arm_dir * (0.20 + (seg_b + 1) * 0.52)
            box_xy(min(ax0, ax1), max(ax0, ax1), gy_g - 0.03, gy_g + 0.03, 0.94, 1.01, boom_red if seg_b % 2 == 0 else paint_white)

    # Painted White Parking Stalls (2.60 m wide x 5.0 m deep) & Concrete/Rubber Wheel Stops (Z = 0.04 .. 0.125)
    def build_parking_row(x_start: float, x_end: float, y_front: float, y_back: float, skip_walk: bool = False) -> None:
        xp = x_start
        y_lo, y_hi = min(y_front, y_back), max(y_front, y_back)
        y_stop = y_back - 0.65 if y_back > y_front else y_back + 0.65
        while xp + 2.58 <= x_end + 0.02:
            xpn = xp + 2.60
            if not (skip_walk and -10.6 <= 0.5 * (xp + xpn) <= -5.2):
                # Left, right, and back white stall lines (0.11 m wide)
                box_xy(xp - 0.055, xp + 0.055, y_lo, y_hi, 0.040, 0.0435, paint_white)
                box_xy(xpn - 0.055, xpn + 0.055, y_lo, y_hi, 0.040, 0.0435, paint_white)
                box_xy(xp, xpn, y_back - 0.055, y_back + 0.055, 0.040, 0.0435, paint_white)
                # Yellow-and-black chamfered wheel stop block (low Z <= 0.125 m so parked cars never clip!)
                xm_s = 0.5 * (xp + xpn)
                box_xy(xm_s - 0.82, xm_s + 0.82, y_stop - 0.08, y_stop + 0.08, 0.040, 0.122, wheel_black)
                for ws_off in (-0.52, 0.0, 0.52):
                    box_xy(xm_s + ws_off - 0.14, xm_s + ws_off + 0.14, y_stop - 0.083, y_stop + 0.083, 0.042, 0.124, paint_yellow)
            xp = xpn

    # West stall row backing against outer greenbelt (ly in [24.25, 29.25])
    build_parking_row(-28.4, 8.2, y_front=29.25, y_back=24.25, skip_walk=False)
    # Central double-loaded stall row (ly in [34.35, 39.20] & [39.30, 44.15], leaving pedestrian walkway [-10.6, -5.2])
    build_parking_row(-41.4, 8.2, y_front=34.35, y_back=39.20, skip_walk=True)
    build_parking_row(-41.4, 8.2, y_front=44.15, y_back=39.30, skip_walk=True)

    # Central parking lot pedestrian zebra walkway leading to Huacai plaza & rabbit display (lx in [-9.8, -6.0])
    yp_w = 29.6
    while yp_w + 0.55 <= 44.2:
        box_xy(-9.6, -6.2, yp_w, yp_w + 0.55, 0.040, 0.0436, paint_white)
        yp_w += 1.15
    # Parking aisle directional white arrows along ly = 31.8
    for ax_p, dir_p in ((-20.0, 1.0), (-1.5, 1.0)):
        box_xy(ax_p - 1.2, ax_p + 1.2, 31.68, 31.92, 0.040, 0.0435, paint_white)
        root.poly3d(
            [(ax_p + 1.15 * dir_p, 31.42, 0.0436), (ax_p + 2.15 * dir_p, 31.80, 0.0436), (ax_p + 1.15 * dir_p, 32.18, 0.0436)],
            paint_white,
        )

    # -------------------------------------------------------------------------
    # 5. LAYER 3B: HUACAI GRANITE COMMERCIAL PLAZA (Z = 0.15) & RABBIT SCULPTURE
    # -------------------------------------------------------------------------
    # Granite commercial plaza apron: lx in [-47.5, +9.5], ly in [+44.5, +56.05], Z = 0.15
    box_xy(-47.5, 9.50, 44.50, 56.05, -0.02, 0.144, subgrade)
    xc = -47.5
    p_row = 0
    while xc < 9.45:
        xn = min(9.50, xc + 1.90)
        is_ramp = -9.8 <= xc <= -6.0
        box_xy(xc + 0.005, xn - 0.005, 44.50, 44.76, 0.035, 0.055 if is_ramp else 0.154, curb_granite if p_row % 2 == 0 else curb_granite_alt)
        yc = 44.765
        p_col = 0
        while yc < 56.02:
            yn = min(56.05, yc + 1.90)
            box_xy(xc + 0.008, xn - 0.008, yc + 0.008, yn - 0.008, 0.143, 0.150, plaza_granite[(p_row + p_col) % 3])
            yc = yn
            p_col += 1
        xc = xn
        p_row += 1

    # Stainless-steel plaza perimeter bollards along ly = 44.95
    for bx_pl in range(-28, 9, 2):
        if -10 <= bx_pl <= -6:
            continue
        root.cylinder((float(bx_pl), 44.95, 0.15), (float(bx_pl), 44.95, 0.86), 0.068, bollard_inox, segments=10)
        root.cylinder((float(bx_pl), 44.95, 0.74), (float(bx_pl), 44.95, 0.80), 0.070, fest_gold, segments=10)

    # Continuous Unbroken Yellow Tactile Paving (盲道) across commercial promenade & E-W cross-street
    box_xy(-47.2, 10.60, 46.22, 46.58, 0.145, 0.154, tactile_yellow)
    box_xy(10.24, 10.60, 22.0, 231.5, 0.145, 0.154, tactile_yellow)
    box_xy(21.12, 21.48, 22.0, 231.5, 0.145, 0.154, tactile_yellow)
    box_xy(21.12, 202.0, 25.42, 25.78, 0.145, 0.154, tactile_yellow)

    # 3D Festive White 2023 Rabbit Mascot Sculpture on Red-and-Gold Tiered Pedestal at (-6.8, 48.0) (WJ_03_facade!)
    rx_c, ry_c = -6.80, 48.00
    # Tiered octagonal crimson-and-gold festive stage pedestal (Z = 0.15 .. 1.95 m)
    for z_p0, z_p1, rad_p, m_p in (
        (0.15, 0.36, 1.95, fest_gold),
        (0.36, 1.72, 1.72, fest_red),
        (1.72, 1.86, 1.84, fest_gold),
        (1.86, 1.98, 1.52, fest_red),
    ):
        root.cylinder((rx_c, ry_c, z_p0), (rx_c, ry_c, z_p1), rad_p, m_p, segments=8, smooth=False)
    # Decorative gold vertical pillars & festive front plaque on West (-Y) face of pedestal
    for ang_f in (-0.75, -0.25, 0.25, 0.75):
        px_f = rx_c + math.sin(ang_f * math.pi) * 1.68
        py_f = ry_c - math.cos(ang_f * math.pi) * 1.68
        root.cylinder((px_f, py_f, 0.36), (px_f, py_f, 1.72), 0.065, fest_gold, segments=8)
    box_xy(rx_c - 0.85, rx_c + 0.85, ry_c - 1.76, ry_c - 1.68, 0.72, 1.42, fest_gold)
    box_xy(rx_c - 0.74, rx_c + 0.74, ry_c - 1.78, ry_c - 1.74, 0.80, 1.34, fest_red)

    # Sculpted Chubby White Rabbit Mascot Figure facing West (-Y toward camera, Z = 1.98 .. 4.48 m)
    # Feet & lower body
    for fx_off in (-0.38, 0.38):
        root.cylinder((rx_c + fx_off, ry_c - 0.32, 1.98), (rx_c + fx_off, ry_c + 0.12, 2.22), 0.26, rabbit_white, segments=12)
    root.cylinder((rx_c, ry_c, 2.02), (rx_c, ry_c, 2.96), 0.78, rabbit_white, segments=16, r2=0.64)
    # Festive red-and-gold waistcoat / collar scarf around neck
    root.cylinder((rx_c, ry_c, 2.82), (rx_c, ry_c, 3.06), 0.67, fest_red, segments=16, r2=0.60)
    root.cylinder((rx_c, ry_c - 0.04, 2.80), (rx_c, ry_c - 0.04, 2.87), 0.69, fest_gold, segments=16)
    # Outstretched welcoming white arms/paws
    for side_a in (-1.0, 1.0):
        root.cylinder(
            (rx_c + side_a * 0.54, ry_c - 0.05, 2.76),
            (rx_c + side_a * 0.98, ry_c - 0.38, 3.12),
            0.20,
            rabbit_white,
            segments=10,
            r2=0.17,
        )
    # Rounded white rabbit head + chubby cheeks + dark eyes facing -Y
    root.cylinder((rx_c, ry_c - 0.04, 3.02), (rx_c, ry_c - 0.04, 3.74), 0.62, rabbit_white, segments=16, r2=0.50)
    for side_e in (-1.0, 1.0):
        # Chubby cheek puff & dark eye disc
        root.cylinder((rx_c + side_e * 0.28, ry_c - 0.52, 3.24), (rx_c + side_e * 0.28, ry_c - 0.60, 3.28), 0.19, rabbit_white, segments=10)
        root.cylinder((rx_c + side_e * 0.22, ry_c - 0.57, 3.44), (rx_c + side_e * 0.22, ry_c - 0.62, 3.44), 0.065, wheel_black, segments=10)
        # Tall upright rabbit ears with pink-red inner ear recesses (peaking at Z = 4.48 m!)
        ex0, ez0 = rx_c + side_e * 0.24, 3.68
        ex1, ez1 = rx_c + side_e * 0.38, 4.48
        root.cylinder((ex0, ry_c - 0.02, ez0), (ex1, ry_c - 0.06, ez1), 0.17, rabbit_white, segments=12, r2=0.11)
        root.cylinder((ex0, ry_c - 0.12, ez0 + 0.08), (ex1 * 0.98, ry_c - 0.15, ez1 - 0.10), 0.09, rabbit_pink, segments=10, r2=0.05)
