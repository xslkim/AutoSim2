"""Guangshun North St (广顺北大街) — Multi-Tier Greenbelts, Recessed Bus Stop Bay & 7-Step Elevated Huacai Forecourt (`wj-huacai`).

Local coordinate frame (`origin = (399.2, 10947.9, 0.0)`, `rotation_deg = -90.0`):
  wx = 399.2 + ly, wy = 10947.9 - lx
  +X = South (right in `WJ_03_facade`), -X = North (left, `lx >= -50.5` keeps `wy <= 10998.4 < 11000`!)
  +Y = East (forward toward Wangjing Huacai Center / Holiday Inn Express), -Y = West (behind cameras).

Upgraded street & forecourt cross-section (`WJ_03_facade`, `C08-F`, `C08-R`, `C08-D`):
  1. Guangshun North St Westbound/Southbound (`ly in [-12.0, +4.40]`) & Eastbound/Northbound (`ly in [+7.60, +21.20]`)
     main carriageways (`Z = 0.00 m`) reusing `beijing_assets.road` (`worn_tracks`, `crack_seals`, `iron_cover`),
     separated by the blue-grey median barrier curb wall (`ly in [4.40, 4.95], Z = 0.50 m`) & planted hedge bed (`[4.95, 7.34]`).
  2. Outer Roadside Multi-Layer Greenbelt (`ly in [21.20, 24.00], Z = 0.15 m`) + Recessed Bus Pull-In Bay & Transit
     Platform (`港湾式公交停靠区`: `lx in [+19.8, +48.5]`, bay indenting to `ly = 22.35 m` with tapered granite curbs,
     yellow bus-stop box markings, granite waiting platform `ly in [22.35, 25.4]`, queue railings & tactile paving, `C08-R`!).
  3. East Auxiliary Service / Bike Lane (`辅路`, `ly in [24.00, 29.60], Z = 0.00 m`) & Lower Sidewalk (`ly in [29.60, 32.40], Z = 0.15 m`),
     rising via the **7-Step Continuous Granite Forecourt Staircase (`前广场七级花岗岩通长台阶`, `ly in [32.40, 34.64], Z = 0.15 -> 1.05 m`)**
     and dark-granite **`智选假日酒店` retaining/signage plinth wall** (`C08-D`!) onto the **Elevated Forecourt Parking
     Terrace & Commercial Plaza (`ly in [34.64, 56.05], Z = 1.05 m`)** with sloped vehicular ramps, painted stalls,
     wheel stops, and the 2023 festive white rabbit sculpture on its red-and-gold drum pedestal (`Z = 1.05..5.35 m`).
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

# Safe core bounds keeping wy = 10947.9 - lx <= 10998.1 (< 11000.0 m North tile boundary!)
_LX_MIN, _LX_MAX = -50.2, 203.0
_LY_MIN, _LY_MAX = -40.5, 233.0
TERRACE_Z = 1.05  # Elevated Huacai forecourt parking & plaza datum (7 granite steps above 0.15 m sidewalk, C08-D!)


def build_street(ir, root) -> None:
    rng = Random(20801)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"WJH_S_{name}", color, kind=kind, rough=rough, metal=metal)

    asphalt = mat("AsphaltMain", "#4d5055", rough=0.83, kind="asphalt")
    asphalt_lot = mat("AsphaltService", "#53565b", rough=0.82, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#434549", rough=0.79, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#605e5a", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3d3f44", rough=0.72, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292a", rough=0.56)
    gutter_conc = mat("GutterConc", "#7c7974", rough=0.83)
    subgrade = mat("Subgrade", "#42403c", rough=0.92)
    lot_apron = mat("LotApron", "#726f6a", rough=0.86)
    hedge_soil = mat("HedgeSoil", "#3f372e", rough=0.91)

    median_wall_blue = mat("MedianWallBlueGrey", "#263e47", rough=0.62)
    median_wall_cap = mat("MedianWallCoping", "#314b55", rough=0.58)
    curb_granite = mat("CurbGranite", "#8f8c85", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#817e78", rough=0.79)
    step_granite_lt = mat("ForecourtStepLight", "#aba8a1", rough=0.73)
    step_granite_dk = mat("ForecourtStepRiser", "#76736d", rough=0.78)
    hotel_wall_black = mat("HotelPlinthBlackStone", "#22252a", rough=0.52)
    plaza_granite = [
        mat("PlazaGranite0", "#99958e", rough=0.77),
        mat("PlazaGranite1", "#8c8881", rough=0.79),
        mat("PlazaGranite2", "#a5a19a", rough=0.75),
    ]

    paint_white = mat("PaintWhite", "#e0ddd3", rough=0.62, kind="paint")
    paint_faded = mat("PaintWhiteWorn", "#bfbcb2", rough=0.69, kind="paint")
    paint_yellow = mat("PaintBusYellow", "#d6a434", rough=0.60, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    wheel_black = mat("WheelStopBlack", "#232526", rough=0.82)
    booth_metal = mat("TollBoothGrey", "#555a5e", rough=0.46, metal=0.45, kind="metal")
    boom_red = mat("BoomGateRed", "#c4302b", rough=0.50, kind="paint")
    inox_rail = mat("TransitInoxRail", "#adb3b7", rough=0.30, metal=0.76, kind="metal")
    fest_red = mat("FestiveCrimson", "#ad2321", rough=0.52, kind="paint")
    fest_gold = mat("FestiveGold", "#e5b83b", rough=0.36, metal=0.42, kind="paint")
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

    def flat_quad(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        xa, xb = max(_LX_MIN, min(x0, x1)), min(_LX_MAX, max(x0, x1))
        ya, yb = max(_LY_MIN, min(y0, y1)), min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.quad((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z), m)

    # -------------------------------------------------------------------------
    # 1. SUB-GRADE SEAL & PARCEL LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, subgrade)
    box_xy(-50.0, 9.5, 56.0, 232.5, -0.005, 0.145, lot_apron)
    box_xy(-50.0, -43.5, 29.6, 56.0, -0.005, 0.145, lot_apron)
    box_xy(23.0, 202.5, 26.2, 232.5, -0.005, 0.145, lot_apron)
    box_xy(-50.0, 202.5, -40.2, -16.2, -0.005, 0.145, lot_apron)

    # -------------------------------------------------------------------------
    # 2. GUANGSHUN NORTH ST MAIN CARRIAGEWAYS, SERVICE LANE & RECESSED BUS BAY
    # -------------------------------------------------------------------------
    # West / Southbound carriageway (camera side): ly in [-12.00, +4.40]
    box_xy(-50.0, 202.5, -12.00, 4.40, -0.05, 0.0, asphalt)
    # West / Southbound opposing recessed bus bay (`C08-R` far-left!): lx in [+8.0, +34.0], ly in [-13.15, -12.00]
    box_xy(8.0, 34.0, -13.15, -12.00, -0.05, 0.0, asphalt)

    # East / Northbound main carriageway: ly in [+7.60, +21.20]
    box_xy(-50.0, 202.5, 7.60, 21.20, -0.05, 0.0, asphalt)
    # East / Northbound Recessed Bus Pull-In Bay (`港湾式公交停靠区`, `C08-R` right foreground!):
    # Indents +1.15 m into the outer verge across lx in [+19.8, +48.5], ly in [+21.20, +22.35]!
    box_xy(19.8, 48.5, 21.20, 22.35, -0.05, 0.0, asphalt)

    # East Auxiliary Service & Non-Motorized Bike Lane (`辅路`, `C08-D` foreground!):
    # Runs behind the outer greenbelt across lx in [-50.0, +11.3], ly in [+24.00, +29.60], Z = 0.00 m
    box_xy(-50.0, 11.3, 24.00, 29.60, -0.05, 0.0, asphalt_lot)
    # North vehicular access throat connecting main carriageway to service lane at lx in [-39.5, -33.0]
    box_xy(-39.5, -33.0, 21.20, 24.05, -0.05, 0.0, asphalt_lot)

    # E-W Cross-Street canyon between Huacai & Donghuwan residential towers: lx in [+11.3, +19.7], ly in [+21.2, +232.5]
    box_xy(11.30, 19.70, 21.20, 232.5, -0.05, 0.0, asphalt)

    # Shared `beijing_assets.road` tire-polish tracks, tar crack seals & cast-iron manhole covers
    worn_tracks(root, -48.0, 200.0, (-9.8, -6.2, -2.6, 1.4, 9.5, 12.8, 16.1, 19.4), asphalt_wear, seed=20802)
    worn_tracks(root, -46.0, 9.5, (25.6, 28.1), asphalt_wear, seed=20803)
    crack_seals(
        root,
        (
            (-14.0, 1.8, 6.0, 2.2),
            (2.5, -2.4, 21.0, -2.8),
            (-8.0, 12.5, 15.0, 12.9),
            (12.0, 15.8, 32.0, 15.3),
            (-18.0, 26.8, 4.0, 27.1),
        ),
        tar_seam,
        seed=20804,
    )
    for _ in range(30):
        px = rng.uniform(-46.0, 195.0)
        py = rng.choice((rng.uniform(-11.2, 3.8), rng.uniform(8.2, 20.6)))
        pw, pl = rng.uniform(2.4, 8.6), rng.uniform(0.8, 2.2)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0010, asphalt_patch)

    for mx, my in ((-3.5, 1.9), (6.5, -2.2), (1.8, 11.5), (14.2, 18.6), (-11.5, 26.8)):
        iron_cover(root, mx, my, cast_iron, drain_pit)

    # Concrete gutters & roadway paint markings (layered at Z = 0.0035 m, zero z-fighting)
    for gy in (-11.86, 4.26, 7.74):
        box_xy(-49.8, 202.0, gy - 0.13, gy + 0.13, 0.0, 0.0013, gutter_conc)
    box_xy(-49.8, 19.8, 20.93, 21.19, 0.0, 0.0013, gutter_conc)
    box_xy(48.5, 202.0, 20.93, 21.19, 0.0, 0.0013, gutter_conc)
    box_xy(19.8, 48.5, 22.10, 22.34, 0.0, 0.0013, gutter_conc)
    box_xy(-49.8, 201.5, 17.85, 20.90, 0.0, 0.0008, asphalt_dust)

    for sy_solid in (-11.72, 4.12, 7.88):
        flat_quad(-49.5, 202.0, sy_solid - 0.075, sy_solid + 0.075, 0.0034, paint_white)
    flat_quad(-49.5, 19.6, 20.85, 21.00, 0.0034, paint_white)
    flat_quad(48.7, 202.0, 20.85, 21.00, 0.0034, paint_white)

    for dy_dash in (-8.0, -4.4, -0.8, 11.20, 14.50):
        for k_d in range(27):
            xd = -48.0 + k_d * 9.4
            if xd + 3.8 <= 201.0:
                flat_quad(xd, xd + 3.8, dy_dash - 0.075, dy_dash + 0.075, 0.0034, paint_white)

    # Dedicated Northbound Bus Lane yellow dashed divider (ly = +17.75) + Recessed Bus-Bay Yellow Box Markings!
    for k_b in range(33):
        xb_d = -48.0 + k_b * 7.6
        if xb_d + 3.6 <= 201.0:
            flat_quad(xb_d, xb_d + 3.6, 17.67, 17.83, 0.0035, paint_yellow)

    # Recessed Bus Stop Bay (`港湾式公交停靠区`, lx in [20.2, 48.0], ly in [18.10, 22.25]):
    # Yellow dashed pull-in boundary + transverse yellow end bars + zig-zag / box markings (`C08-R`!)
    flat_quad(20.4, 20.58, 18.15, 22.22, 0.0036, paint_yellow)
    flat_quad(47.82, 48.0, 18.15, 22.22, 0.0036, paint_yellow)
    for kb_s in range(11):
        xs_b = 21.0 + kb_s * 2.5
        if xs_b + 1.4 <= 47.6:
            flat_quad(xs_b, xs_b + 1.4, 20.92, 21.08, 0.0036, paint_yellow)
            flat_quad(xs_b, xs_b + 1.4, 18.08, 18.22, 0.0036, paint_yellow)
    # Opposing Westbound/Southbound bus bay yellow box markings (`lx in [8.4, 33.6], ly in [-13.05, -9.2]`)
    flat_quad(8.4, 8.56, -13.05, -9.20, 0.0036, paint_yellow)
    flat_quad(33.44, 33.6, -13.05, -9.20, 0.0036, paint_yellow)
    for kb_w in range(10):
        xw_b = 9.0 + kb_w * 2.5
        if xw_b + 1.4 <= 33.2:
            flat_quad(xw_b, xw_b + 1.4, -11.82, -11.68, 0.0036, paint_yellow)

    # Service lane (`辅路`) curb-parking bay ticks & bikeway dashes (`ly in [24.2, 29.4]`, `C08-D` foreground!)
    flat_quad(-48.5, 9.5, 26.82, 26.94, 0.0034, paint_faded)
    for kp_s in range(9):
        x_st = -31.0 + kp_s * 6.2
        if x_st + 6.0 <= 9.2:
            flat_quad(x_st - 0.05, x_st + 0.05, 27.00, 29.45, 0.0034, paint_faded)

    # E-W Cross-Street mouth zebra crosswalk (ly in [21.8, 25.6], lx in [11.6, 19.4]) & centerline dashes
    for kz_c in range(6):
        cx_z = 11.85 + kz_c * 1.28
        flat_quad(cx_z, cx_z + 0.58, 21.8, 25.6, 0.0035, paint_white)
    for ky_c in range(23):
        yd_cs = 28.0 + ky_c * 8.8
        if yd_cs + 3.5 <= 228.0:
            flat_quad(15.43, 15.57, yd_cs, yd_cs + 3.5, 0.0034, paint_faded)

    # -------------------------------------------------------------------------
    # 3. MULTI-LAYER GREENBELT CURBS & BUS STOP PLATFORM (`港湾站台与路缘`)
    # -------------------------------------------------------------------------
    # Layer 1: Foreground Dark Blue-Grey Median Barrier Curb Wall (`ly in [4.40, 4.95], Z = 0.0..0.50 m`)
    for w_idx in range(101):
        xm_w = -50.0 + w_idx * 2.50
        xmn = min(202.3, xm_w + 2.50)
        if xmn - xm_w < 0.1:
            break
        box_xy(xm_w + 0.008, xmn - 0.008, 4.40, 4.92, -0.01, 0.46, median_wall_blue)
        box_xy(xm_w + 0.004, xmn - 0.004, 4.37, 4.96, 0.46, 0.505, median_wall_cap)
        box_xy(xm_w + 0.006, xmn - 0.006, 7.34, 7.60, -0.01, 0.22, curb_granite if w_idx % 2 == 0 else curb_granite_alt)
    box_xy(-50.0, 202.3, 4.92, 7.34, -0.01, 0.195, hedge_soil)

    # Layer 2A: Outer Roadside Greenbelt Planter Islands (`ly in [21.20, 24.00], Z = 0.15 m`)
    # Segment 1 (north of throat `[-50.0, -39.5]`), Segment 2 (in front of Huacai `[-33.0, +9.5]`), Segment 3 (south of bus bay `[+48.5, +202.3]`)
    for gx0, gx1 in ((-50.0, -39.5), (-33.0, 9.50), (48.50, 202.3)):
        box_xy(gx0, gx1, 21.20, 21.46, -0.01, 0.156, curb_granite)
        box_xy(gx0, gx1, 23.74, 24.00, -0.01, 0.156, curb_granite)
        box_xy(gx0, gx1, 21.46, 22.12, -0.01, 0.150, plaza_granite[0])
        box_xy(gx0 + 0.14, gx1 - 0.14, 22.12, 23.74, -0.01, 0.180, hedge_soil)
        box_xy(gx0, gx0 + 0.16, 21.20, 24.00, -0.01, 0.160, curb_granite_alt)
        box_xy(gx1 - 0.16, gx1, 21.20, 24.00, -0.01, 0.160, curb_granite_alt)

    # Layer 2B: Northbound Recessed Bus Stop Platform, Tapered Granite Curbs & Rear Hedge Bed (`lx in [19.8, 48.5]`, `C08-R`!)
    # Granite waiting platform (`ly in [22.35, 25.40], Z = 0.15 m`) behind recessed bay curb `ly = 22.35`
    box_xy(19.80, 48.50, 22.35, 22.61, -0.01, 0.156, curb_granite)
    box_xy(19.80, 48.50, 22.61, 25.40, -0.01, 0.150, plaza_granite[1])
    # Tapered north & south bus-bay curb transitions connecting `ly = 22.35` out to `ly = 21.20`
    root.prism([(19.70, 21.20), (21.60, 22.35), (21.60, 25.40), (19.70, 25.40)], -0.01, 0.154, curb_granite)
    root.prism([(46.60, 22.35), (48.55, 21.20), (48.55, 25.40), (46.60, 25.40)], -0.01, 0.154, curb_granite)
    # Segmented granite curb blocks along bus bay boarding edge (`ly = 22.35..22.61`) for crisp visual rhythm
    for kb_c in range(18):
        xc_b = 21.6 + kb_c * 1.40
        if xc_b + 1.36 <= 46.6:
            box_xy(xc_b, xc_b + 1.36, 22.34, 22.60, 0.150, 0.158, curb_granite if kb_c % 2 == 0 else curb_granite_alt)
    # Brushed-steel passenger boarding queue guardrails at bus platform edge (`ly = 22.72`)
    for qx0, qx1 in ((23.0, 27.2), (30.2, 35.4)):
        for qp in (qx0, 0.5 * (qx0 + qx1), qx1):
            root.cylinder((qp, 22.72, 0.15), (qp, 22.72, 0.96), 0.024, inox_rail, segments=8)
        root.cylinder((qx0, 22.72, 0.96), (qx1, 22.72, 0.96), 0.024, inox_rail, segments=8)
        root.cylinder((qx0, 22.72, 0.28), (qx1, 22.72, 0.28), 0.018, inox_rail, segments=8)
        n_q = int((qx1 - qx0) / 0.24)
        for kq in range(1, n_q):
            xk = qx0 + kq * ((qx1 - qx0) / n_q)
            root.cylinder((xk, 22.72, 0.28), (xk, 22.72, 0.95), 0.012, inox_rail, segments=6)
    # Planted hedge backdrop strip between bus stop platform and Donghuwan compound fence (`ly in [25.40, 26.15]`)
    box_xy(21.8, 202.3, 25.40, 26.15, -0.01, 0.180, hedge_soil)
    box_xy(48.5, 202.3, 24.00, 25.40, -0.01, 0.150, plaza_granite[0])

    # West behind-camera sidewalk & opposing southbound bus platform (`ly in [-16.5, -12.0], Z = 0.15 m`, `C08-R` left!)
    box_xy(-50.0, 8.0, -16.50, -12.26, -0.01, 0.150, plaza_granite[1])
    box_xy(-50.0, 8.0, -12.26, -12.00, -0.01, 0.156, curb_granite)
    box_xy(8.0, 34.0, -16.50, -13.15, -0.01, 0.150, plaza_granite[0])
    box_xy(8.0, 34.0, -13.40, -13.15, -0.01, 0.156, curb_granite)
    box_xy(34.0, 202.3, -16.50, -12.26, -0.01, 0.150, plaza_granite[1])
    box_xy(34.0, 202.3, -12.26, -12.00, -0.01, 0.156, curb_granite)
    box_xy(-49.8, 202.0, -14.88, -14.52, 0.149, 0.155, tactile_yellow)

    # E-W Cross-Street North & South Sidewalks (`lx in [9.5, 11.3]` & `[19.7, 23.0]`, `ly in [21.5, 232.0]`)
    box_xy(11.04, 11.30, 21.5, 232.0, -0.01, 0.154, curb_granite)
    box_xy(9.50, 11.04, 21.5, 232.0, -0.01, 0.150, plaza_granite[0])
    box_xy(19.70, 19.96, 21.5, 232.0, -0.01, 0.154, curb_granite)
    box_xy(19.96, 23.05, 21.5, 232.0, -0.01, 0.150, plaza_granite[1])

    # -------------------------------------------------------------------------
    # 4. LOWER SERVICE SIDEWALK, 7-STEP GRANITE STAIRCASE & ELEVATED FORECOURT (`Z = 1.05 m`, `C08-D`!)
    # -------------------------------------------------------------------------
    # Lower service-lane sidewalk (`lx in [-43.5, +9.5], ly in [29.60, 32.40], Z = 0.15 m`)
    box_xy(-43.5, 9.50, 29.60, 29.86, -0.01, 0.154, curb_granite)
    box_xy(-43.5, 9.50, 29.86, 32.42, -0.01, 0.150, plaza_granite[1])
    box_xy(-43.2, 9.40, 30.82, 31.18, 0.149, 0.155, tactile_yellow)

    # Continuous 7-Step Light-Grey Granite Forecourt Staircase (`前广场七级花岗岩通长台阶`, `C08-D`!)
    # Spans `lx in [-25.5, +4.2]`, rising 7 equal steps from `ly = 32.40 (Z = 0.15 m)` to `ly = 34.64 (Z = 1.05 m)`!
    n_steps = 7
    dz_step = (TERRACE_Z - 0.15) / n_steps  # 0.1286 m per riser
    dy_step = 0.32  # 0.32 m tread depth -> 2.24 m total run
    for s_i in range(n_steps):
        sy0 = 32.40 + s_i * dy_step
        sy1 = 34.68
        sz0 = 0.15 + s_i * dz_step
        sz1 = 0.15 + (s_i + 1) * dz_step
        box_xy(-25.5, 4.20, sy0, sy1, sz0, sz1 - 0.025, step_granite_dk)
        box_xy(-25.5, 4.20, sy0 - 0.015, sy1, sz1 - 0.025, sz1, step_granite_lt)

    # Dark Charcoal-Granite `智选假日酒店` Retaining & Signage Plinth Wall flanking the left of the 7 steps (`C08-D` left!)
    # `lx in [-34.8, -25.5], ly in [32.35, 34.70], Z = 0.15 .. 1.42 m`
    box_xy(-34.8, -25.45, 32.35, 34.70, 0.14, 1.36, hotel_wall_black)
    box_xy(-34.9, -25.40, 32.30, 34.75, 1.36, 1.43, curb_granite)
    root.text_3d(
        "智选假日酒店",
        (-29.8, 32.31, 0.82),
        0.44,
        fest_gold,
        local_yaw=0.0,
        max_width=7.8,
        bold=True,
        depth=0.04,
    )
    # Matching South granite cheek wall & sloped vehicular driveway ramps on North (`lx in [-42.5, -35.0]`) & South (`lx in [+4.2, +9.4]`)
    box_xy(4.15, 4.65, 32.35, 34.70, 0.14, 1.22, hotel_wall_black)
    for rx0, rx1 in ((-42.5, -34.9), (4.65, 9.45)):
        pts_ramp = [
            (rx0, 29.65, 0.02), (rx1, 29.65, 0.02), (rx1, 35.20, TERRACE_Z), (rx0, 35.20, TERRACE_Z),
            (rx0, 29.65, -0.08), (rx1, 29.65, -0.08), (rx1, 35.20, -0.08), (rx0, 35.20, -0.08),
        ]
        root.mesh(pts_ramp, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), asphalt_lot)

    # Automatic Parking Boom-Barrier Island at top of North ramp (`(-38.7, 35.6)`, `Z = TERRACE_Z`)
    box_xy(-39.05, -38.35, 34.8, 38.2, TERRACE_Z, TERRACE_Z + 0.16, paint_yellow)
    box_xy(-38.70 - 0.20, -38.70 + 0.20, 36.2 - 0.20, 36.2 + 0.20, TERRACE_Z + 0.16, TERRACE_Z + 1.15, booth_metal)
    for seg_b in range(5):
        ax0 = -38.45 + seg_b * 0.54
        box_xy(ax0, ax0 + 0.54, 36.17, 36.23, TERRACE_Z + 0.92, TERRACE_Z + 0.99, boom_red if seg_b % 2 == 0 else paint_white)

    # Elevated Forecourt Granite Parking Terrace & Commercial Plaza (`lx in [-43.5, +9.5], ly in [34.64, 56.05], Z = 1.05 m`)
    # Built as clean wide granite course bands (lean polygon count, zero brute-force micro-boxes!)
    box_xy(-43.5, 9.50, 34.64, 56.05, 0.0, TERRACE_Z - 0.012, subgrade)
    n_courses = 11
    dy_course = (56.05 - 34.64) / n_courses
    for c_i in range(n_courses):
        cy0 = 34.64 + c_i * dy_course
        cy1 = cy0 + dy_course - 0.016
        box_xy(-43.5, 9.50, cy0, cy1, TERRACE_Z - 0.012, TERRACE_Z, plaza_granite[c_i % 3])

    # Elevated Forecourt Parking Stalls & Yellow-Black Wheel Stops (`Z = 1.05 m`, directly matching `C08-D`!)
    def build_terrace_stalls(x_start: float, x_end: float, y_front: float, y_back: float) -> None:
        y_lo, y_hi = min(y_front, y_back), max(y_front, y_back)
        y_stop = y_back - 0.62 if y_back > y_front else y_back + 0.62
        n_st = int((x_end - x_start) // 2.65)
        for ks in range(n_st):
            xp = x_start + ks * 2.65
            xpn = xp + 2.65
            if -9.2 <= 0.5 * (xp + xpn) <= -4.4:
                continue
            flat_quad(xp - 0.055, xp + 0.055, y_lo, y_hi, TERRACE_Z + 0.003, paint_white)
            flat_quad(xpn - 0.055, xpn + 0.055, y_lo, y_hi, TERRACE_Z + 0.003, paint_white)
            flat_quad(xp, xpn, y_back - 0.055, y_back + 0.055, TERRACE_Z + 0.003, paint_white)
            xm_s = 0.5 * (xp + xpn)
            box_xy(xm_s - 0.80, xm_s + 0.80, y_stop - 0.08, y_stop + 0.08, TERRACE_Z, TERRACE_Z + 0.085, wheel_black)
            for ws_off in (-0.50, 0.0, 0.50):
                box_xy(xm_s + ws_off - 0.13, xm_s + ws_off + 0.13, y_stop - 0.084, y_stop + 0.084, TERRACE_Z + 0.002, TERRACE_Z + 0.087, paint_yellow)

    # Front terrace parking row right at top of the 7 granite steps (`ly in [34.9, 39.9]`, `C08-D`!) + inner row (`ly in [45.2, 50.2]`)
    build_terrace_stalls(-33.5, 3.6, y_front=39.9, y_back=34.95)
    build_terrace_stalls(-33.5, -10.2, y_front=45.2, y_back=50.1)

    # Continuous Unbroken Yellow Tactile Paving across bus platform, cross-street & elevated terrace promenade
    flat_quad(20.6, 202.0, 23.95, 24.31, 0.153, tactile_yellow)
    flat_quad(10.24, 10.60, 22.0, 231.5, 0.153, tactile_yellow)
    flat_quad(21.12, 21.48, 22.0, 231.5, 0.153, tactile_yellow)
    flat_quad(-42.5, 8.80, 51.60, 51.96, TERRACE_Z + 0.003, tactile_yellow)

    # -------------------------------------------------------------------------
    # 5. 3D FESTIVE WHITE 2023 RABBIT MASCOT SCULPTURE ON TERRACE (`(-6.8, 48.0, Z = 1.05..5.38 m)`, `WJ_03_facade` & `C08-D`!)
    # -------------------------------------------------------------------------
    rx_c, ry_c = -6.80, 48.00
    bz = TERRACE_Z
    for z_p0, z_p1, rad_p, m_p in (
        (bz + 0.00, bz + 0.22, 1.95, fest_gold),
        (bz + 0.22, bz + 1.58, 1.72, fest_red),
        (bz + 1.58, bz + 1.72, 1.84, fest_gold),
        (bz + 1.72, bz + 1.84, 1.52, fest_red),
    ):
        root.cylinder((rx_c, ry_c, z_p0), (rx_c, ry_c, z_p1), rad_p, m_p, segments=10, smooth=False)
    for ang_f in (-0.75, -0.25, 0.25, 0.75):
        px_f = rx_c + math.sin(ang_f * math.pi) * 1.68
        py_f = ry_c - math.cos(ang_f * math.pi) * 1.68
        root.cylinder((px_f, py_f, bz + 0.22), (px_f, py_f, bz + 1.58), 0.065, fest_gold, segments=8)
    box_xy(rx_c - 0.85, rx_c + 0.85, ry_c - 1.76, ry_c - 1.68, bz + 0.58, bz + 1.28, fest_gold)
    box_xy(rx_c - 0.74, rx_c + 0.74, ry_c - 1.78, ry_c - 1.74, bz + 0.66, bz + 1.20, fest_red)

    for fx_off in (-0.38, 0.38):
        root.cylinder((rx_c + fx_off, ry_c - 0.32, bz + 1.84), (rx_c + fx_off, ry_c + 0.12, bz + 2.08), 0.26, rabbit_white, segments=12)
    root.cylinder((rx_c, ry_c, bz + 1.88), (rx_c, ry_c, bz + 2.82), 0.78, rabbit_white, segments=16, r2=0.64)
    root.cylinder((rx_c, ry_c, bz + 2.68), (rx_c, ry_c, bz + 2.92), 0.67, fest_red, segments=16, r2=0.60)
    root.cylinder((rx_c, ry_c - 0.04, bz + 2.66), (rx_c, ry_c - 0.04, bz + 2.73), 0.69, fest_gold, segments=16)
    for side_a in (-1.0, 1.0):
        root.cylinder((rx_c + side_a * 0.54, ry_c - 0.05, bz + 2.62), (rx_c + side_a * 0.98, ry_c - 0.38, bz + 2.98), 0.20, rabbit_white, segments=10, r2=0.17)
    root.cylinder((rx_c, ry_c - 0.04, bz + 2.88), (rx_c, ry_c - 0.04, bz + 3.60), 0.62, rabbit_white, segments=16, r2=0.50)
    for side_e in (-1.0, 1.0):
        root.cylinder((rx_c + side_e * 0.28, ry_c - 0.52, bz + 3.10), (rx_c + side_e * 0.28, ry_c - 0.60, bz + 3.14), 0.19, rabbit_white, segments=10)
        root.cylinder((rx_c + side_e * 0.22, ry_c - 0.57, bz + 3.30), (rx_c + side_e * 0.22, ry_c - 0.62, bz + 3.30), 0.065, wheel_black, segments=10)
        ex0, ez0 = rx_c + side_e * 0.24, bz + 3.54
        ex1, ez1 = rx_c + side_e * 0.38, bz + 4.34
        root.cylinder((ex0, ry_c - 0.02, ez0), (ex1, ry_c - 0.06, ez1), 0.17, rabbit_white, segments=12, r2=0.11)
        root.cylinder((ex0, ry_c - 0.12, ez0 + 0.08), (ex1 * 0.98, ry_c - 0.15, ez1 - 0.10), 0.09, rabbit_pink, segments=10, r2=0.05)
