"""Wangjing St (望京街) — Wangjing Xiyuan Zone 4 Retail Podium, Curb Parking & Dedicated Bike Lane.

Local coordinate frame (declared by lead):
  origin = (908.5, 9661.8, 0.0), rotation_deg = 50.57
  +Y = NW down Wangjing St (heading 309.43 deg); -X = SW left (2F Koreatown retail podium & towers); +X = NE right
  Safe local bounds: lx in [-140.0, +65.0], ly in [-45.0, +210.0]
  Roadway datum Z = 0.0; SW/NE sidewalks Z = 0.15.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal margin inside lead's safe box [-140, +65] x [-45, +210]
_LX_MIN, _LX_MAX = -136.0, 62.0
_LY_MIN, _LY_MAX = -42.0, 206.0


def build_street(ir, root) -> None:
    rng = Random(20501)
    wear_rng = Random(20502)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"WJ_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Roadway, dedicated bikeway & ground materials
    asphalt = mat("AsphaltMain", "#545658", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#484a4c", rough=0.80, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#64625d", rough=0.88, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#424446", rough=0.72, kind="asphalt")
    bikelane_red = mat("BikeLaneRedCoat", "#6f473f", rough=0.83, kind="asphalt")
    center_dust = mat("DoubleYellowBed", "#6b6251", rough=0.86, kind="asphalt")
    tar_seam = mat("TarSeam", "#2a2b2a", rough=0.56)
    gutter_conc = mat("GutterConc", "#7c7973", rough=0.83)
    subgrade = mat("Subgrade", "#43403c", rough=0.92)
    lot_apron = mat("LotApron", "#73706a", rough=0.86)

    # Curbs, commercial sidewalk pavers & road markings
    curb_granite = mat("CurbGranite", "#8c8881", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#7f7b75", rough=0.79)
    shop_apron_stone = mat("ShopThresholdGranite", "#686663", rough=0.74)
    sw_pavers = [
        mat("SidewalkPaver0", "#959089", rough=0.80),
        mat("SidewalkPaver1", "#8a8680", rough=0.82),
        mat("SidewalkPaver2", "#9e978f", rough=0.79),
        mat("SidewalkPaver3", "#837f7a", rough=0.83),
    ]
    paint_white = mat("PaintWhite", "#dcd9ce", rough=0.63, kind="paint")
    paint_faded = mat("PaintWhiteWorn", "#bfbcb2", rough=0.69, kind="paint")
    paint_yellow = mat("PaintDoubleYellow", "#d6a438", rough=0.61, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a232", rough=0.64, kind="paint")

    # Guardrails, queue rails, storm drains & manholes
    white_rail = mat("WhiteBikeGuardrail", "#e5e8ea", rough=0.35, metal=0.16, kind="paint")
    rail_shoe = mat("GuardrailShoe", "#46494c", rough=0.55, metal=0.46, kind="metal")
    inox_rail = mat("BusStopInoxRail", "#a6acb0", rough=0.34, metal=0.72, kind="metal")
    cast_iron = mat("CastIron", "#474340", rough=0.60, metal=0.52, kind="metal")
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
    # 1. CONTINUOUS SUB-GRADE SKIRT & RESIDENTIAL COMPOUND LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, subgrade)

    # SW Wangjing Xiyuan Zone 4 residential & podium parcel apron (lx in [-136.0, -20.5], Z = 0.140)
    box_xy(-136.0, -20.5, -41.8, 205.5, -0.005, 0.140, lot_apron)
    # NE Wangjing Xiyuan Zone 3 residential parcel apron (lx in [+16.5, +62.0], Z = 0.140)
    box_xy(16.5, 62.0, -41.8, 162.0, -0.005, 0.140, lot_apron)
    box_xy(16.5, 62.0, 176.0, 205.5, -0.005, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. WANGJING ST CARRIAGEWAY (Z = 0.0), PARALLEL PARKING & DEDICATED BIKE LANE
    # -------------------------------------------------------------------------
    # Full Wangjing St roadway width: lx in [-14.20, +11.80], ly in [-41.8, +205.5]
    box_xy(-14.20, 11.80, -41.8, 205.5, -0.045, 0.0, asphalt)
    # Far NW Hongchang Rd (宏昌路口) T-junction east branch mouth: lx in [11.80, 61.5], ly in [162.0, 176.0]
    box_xy(11.80, 61.5, 162.0, 176.0, -0.045, 0.0, asphalt)

    # Dedicated NE Non-Motorized Bike Lane colored/marked surface (lx in [+8.84, +11.56], referencing WJ_04_bikelane!)
    box_xy(8.84, 11.56, -41.5, 156.5, 0.0, 0.0013, bikelane_red)
    box_xy(8.84, 11.56, 177.0, 204.5, 0.0, 0.0013, bikelane_red)

    # Concrete gutter strips hugging SW (-14.20) & NE (+11.80) curbs
    box_xy(-14.20, -13.92, -41.5, 204.5, 0.0, 0.0014, gutter_conc)
    box_xy(11.54, 11.80, -41.5, 161.5, 0.0, 0.0014, gutter_conc)
    box_xy(11.54, 11.80, 176.5, 204.5, 0.0, 0.0014, gutter_conc)

    # Dusty curb-parking strip wear & non-uniform asphalt repair patches
    box_xy(-13.90, -11.60, -40.0, 195.0, 0.0, 0.0009, asphalt_dust)
    for jx in (-8.88, -5.35, 1.65, 5.15, 8.55):
        box_xy(jx - 0.02, jx + 0.02, -40.0, 195.0, 0.0, 0.0010, asphalt_patch)
    for _ in range(40):
        py = rng.uniform(-35.0, 190.0)
        px = rng.uniform(-11.2, 8.2)
        pw = rng.uniform(0.75, 2.4)
        pl = rng.uniform(2.2, 8.8)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0012, asphalt_patch)

    # Wheel-track wear ribbons along all 5 driving lanes
    for lane_c in (-7.10, -3.60, -0.10, 3.40, 6.90):
        for w_off in (-0.84, 0.84):
            for y_start in (-34.0, 22.0, 82.0, 140.0):
                cx = lane_c + w_off + wear_rng.uniform(-0.05, 0.05)
                verts = []
                n_s = 16
                for j in range(n_s):
                    hw = wear_rng.uniform(0.12, 0.22) if 0 < j < n_s - 1 else 0.03
                    cx += wear_rng.uniform(-0.03, 0.03)
                    cy = min(203.0, y_start + j * 3.1 + wear_rng.uniform(-0.35, 0.35))
                    verts.extend(((cx - hw, cy, 0.0019), (cx + hw, cy, 0.0019)))
                faces = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_s - 1)]
                root.mesh(verts, faces, asphalt_wear)

    # Non-uniform tar crack sealant seams across foreground & driving lanes
    for px, py, dx, dy, steps in (
        (-4.6, -4.0, 0.03, 0.85, 20),
        (0.75, -2.5, -0.02, 0.90, 22),
        (-2.8, 12.0, 0.34, 0.04, 12),
        (3.8, 6.0, 0.03, 0.88, 20),
        (-7.4, 24.0, 0.03, 0.86, 22),
        (1.9, 38.0, -0.32, 0.03, 11),
    ):
        for _ in range(steps):
            qx = px + dx + wear_rng.uniform(-0.04, 0.04)
            qy = min(201.0, py + dy + wear_rng.uniform(-0.05, 0.05))
            root.beam((px, py, 0.0024), (qx, qy, 0.0024), wear_rng.uniform(0.015, 0.030), 0.0015, tar_seam)
            px, py = qx, qy

    # -------------------------------------------------------------------------
    # 3. DOUBLE-YELLOW CENTERLINES, PARALLEL PARKING BAYS (路缘临停带) & LANE PAINT
    # -------------------------------------------------------------------------
    # Signature Double-Yellow Center Lines at lx = -1.85 (WJ_04_facade & WJ_04_axis foreground anchor!)
    # Includes subtle warm dusty center rumble/wear band between the two 0.13 m yellow lines
    for y_seg0, y_seg1 in ((-41.5, -26.5), (-20.8, 156.5), (176.8, 204.5)):
        box_xy(-2.14, -1.56, y_seg0, y_seg1, 0.0, 0.0016, center_dust)
        box_xy(-2.05, -1.91, y_seg0, y_seg1, 0.0, 0.0036, paint_yellow)
        box_xy(-1.79, -1.65, y_seg0, y_seg1, 0.0, 0.0036, paint_yellow)

    # Dashed white lane dividers: SW inbound (lx = -5.35) & NE outbound (lx = +1.65, +5.15)
    for dash_x, p_mat in ((-5.35, paint_faded), (1.65, paint_faded), (5.15, paint_white)):
        yd = -39.0
        while yd + 3.8 <= 152.0:
            if not (-27.0 <= yd <= -20.0):
                box_xy(dash_x - 0.075, dash_x + 0.075, yd, yd + 3.8, 0.0, 0.0034, p_mat)
            yd += 9.4
        yd = 179.0
        while yd + 3.8 <= 203.0:
            box_xy(dash_x - 0.075, dash_x + 0.075, yd, yd + 3.8, 0.0, 0.0034, p_mat)
            yd += 9.4

    # Solid white outer lane lines & NE dedicated bike-lane markings (WJ_04_bikelane)
    for solid_x in (-8.88, -11.58, 8.46, 8.84, 11.54):
        box_xy(solid_x - 0.07, solid_x + 0.07, -41.0, 156.5, 0.0, 0.0034, paint_white)
        box_xy(solid_x - 0.07, solid_x + 0.07, 177.0, 204.5, 0.0, 0.0034, paint_white)
    # Dashed bike-lane sub-divider along lx = +10.20 (matching WJ_04_bikelane center dashes!)
    yb_d = -38.0
    while yb_d + 2.2 <= 154.0:
        if not (-27.0 <= yb_d <= -20.0):
            box_xy(10.14, 10.26, yb_d, yb_d + 2.2, 0.0, 0.0035, paint_white)
        yb_d += 6.2

    # SW Roadside Parallel Parking Bay Stall Markings (路缘临停带: lx in [-11.58, -8.88], 6.20 m bays)
    # Pauses cleanly across bus-stop bay ly in [-2.0, +12.5] (marked with yellow bus-bay dashes)
    for y_run0, y_run1 in ((-39.2, -28.0), (-19.6, -2.2), (12.8, 155.4)):
        yp = y_run0
        while yp + 6.15 <= y_run1 + 0.05:
            yp_n = min(y_run1, yp + 6.20)
            # Transverse white T-tick / stall divider bars + corner L-ticks
            box_xy(-11.58, -8.88, yp - 0.06, yp + 0.06, 0.0, 0.0035, paint_white)
            box_xy(-11.58, -8.88, yp_n - 0.06, yp_n + 0.06, 0.0, 0.0035, paint_white)
            # Directional parking stall corner ticks on outer edge
            box_xy(-8.98, -8.86, yp, min(yp_n, yp + 0.85), 0.0, 0.0036, paint_white)
            box_xy(-8.98, -8.86, max(yp, yp_n - 0.85), yp_n, 0.0, 0.0036, paint_white)
            yp += 6.20

    # Yellow dashed bus-stop pull-in zone markings along ly in [-2.0, +12.5] in front of SW bus shelter
    yb_bus = -1.6
    while yb_bus + 1.4 <= 12.4:
        box_xy(-11.55, -11.41, yb_bus, yb_bus + 1.4, 0.0, 0.0035, paint_yellow)
        yb_bus += 2.6
    box_xy(-13.85, -11.45, -1.80, -1.66, 0.0, 0.0035, paint_yellow)
    box_xy(-13.85, -11.45, 12.34, 12.48, 0.0, 0.0035, paint_yellow)

    # Stop bars, zebra crosswalks (ly = -25.8..-21.5 & +157.5..+161.8) & directional lane arrows
    box_xy(-1.65, 8.46, 156.2, 156.55, 0.0, 0.0035, paint_white)
    box_xy(-8.88, -2.05, -20.6, -20.25, 0.0, 0.0035, paint_white)
    for y_cw in (-25.6, 157.6):
        cx_z = -13.2
        while cx_z + 0.58 <= 11.2:
            box_xy(cx_z, cx_z + 0.58, y_cw, y_cw + 3.9, 0.0, 0.0035, paint_white)
            cx_z += 1.25

    for ay_arr in (34.0, 142.0):
        for ax_arr in (-0.10, 3.40, 6.90):
            box_xy(ax_arr - 0.14, ax_arr + 0.14, ay_arr - 1.5, ay_arr + 1.2, 0.0, 0.0035, paint_white)
            root.poly3d(
                [(ax_arr - 0.44, ay_arr + 1.15, 0.0036), (ax_arr + 0.44, ay_arr + 1.15, 0.0036), (ax_arr, ay_arr + 2.35, 0.0036)],
                paint_white,
            )

    # Roadway cast-iron manholes (including (+1.25, +16.5) visible in WJ_04_axis foreground!) & curb storm drains
    for mx, my in ((1.25, 16.5), (-3.85, 8.4), (4.55, 44.0), (-6.2, 72.0), (2.1, 108.0), (-12.7, 29.0)):
        root.cylinder((mx, my, 0.0), (mx, my, 0.006), 0.40, subgrade, segments=22)
        root.cylinder((mx, my, 0.003), (mx, my, 0.011), 0.36, cast_iron, segments=22)
    for dy_s in range(-32, 198, 22):
        if 161 <= dy_s <= 177:
            continue
        for sx in (-14.03, 11.63):
            box_xy(sx - 0.15, sx + 0.15, dy_s - 0.36, dy_s + 0.36, -0.025, 0.004, drain_pit)
            for k in range(8):
                by = dy_s - 0.245 + k * 0.07
                box_xy(sx - 0.14, sx + 0.14, by - 0.012, by + 0.012, 0.004, 0.010, cast_iron)

    # -------------------------------------------------------------------------
    # 4. CONTINUOUS WHITE BEIJING BIKE-LANE SEPARATOR GUARDRAIL (lx = +8.65)
    # -------------------------------------------------------------------------
    for y_g0, y_g1 in ((-40.0, -26.8), (-20.0, 155.5), (177.5, 203.0)):
        gy = y_g0
        while gy < y_g1 - 0.2:
            gyn = min(y_g1, gy + 2.50)
            root.box((8.65, gy, 0.028), (0.24, 0.15, 0.056), rail_shoe)
            root.box((8.65, gy, 0.42), (0.06, 0.06, 0.74), white_rail)
            root.cylinder((8.65, gy + 0.04, 0.16), (8.65, gyn - 0.04, 0.16), 0.018, white_rail, segments=8)
            root.cylinder((8.65, gy + 0.04, 0.73), (8.65, gyn - 0.04, 0.73), 0.022, white_rail, segments=8)
            n_pk = 7
            for pk in range(n_pk):
                py_k = gy + 0.22 + pk * ((gyn - gy - 0.44) / max(1, n_pk - 1))
                root.cylinder((8.65, py_k, 0.16), (8.65, py_k, 0.72), 0.013, white_rail, segments=6)
            gy = gyn
        root.box((8.65, y_g1, 0.028), (0.24, 0.15, 0.056), rail_shoe)
        root.box((8.65, y_g1, 0.42), (0.06, 0.06, 0.74), white_rail)

    # -------------------------------------------------------------------------
    # 5. WIDE SW COMMERCIAL SIDEWALK (lx in [-20.5, -14.2]) & NE SIDEWALK (Z = 0.15)
    # -------------------------------------------------------------------------
    # SW commercial sidewalk base bed (Z = 0.0 .. 0.144) + segmented granite curb along lx = -14.20
    box_xy(-20.55, -14.20, -41.6, 205.0, -0.02, 0.144, subgrade)
    yc = -41.5
    idx = 0
    while yc < 204.8:
        yn = min(204.9, yc + 1.20)
        cm = curb_granite if idx % 2 == 0 else curb_granite_alt
        # Lowered flush curb ramps at zebra crosswalks (-25.6..-21.7 & 157.6..161.5)
        is_ramp = (-25.7 <= yc <= -21.6) or (157.5 <= yc <= 161.6)
        zc = 0.030 if is_ramp else 0.154
        box_xy(-14.46, -14.20, yc + 0.005, yn - 0.005, -0.01, zc, cm)
        # Modular commercial paver slabs across lx in [-19.65, -14.465] + dark granite shop threshold strip [-20.52, -19.65]
        box_xy(-16.95, -14.465, yc + 0.006, yn - 0.006, 0.143, 0.150, sw_pavers[idx % 4])
        box_xy(-19.65, -16.955, yc + 0.006, yn - 0.006, 0.143, 0.150, sw_pavers[(idx + 2) % 4])
        box_xy(-20.52, -19.655, yc + 0.005, yn - 0.005, 0.143, 0.151, shop_apron_stone)
        yc = yn
        idx += 1

    # Brushed-steel passenger queue guardrails at SW bus stop curb edge (lx = -14.52, ly in [0.6, 4.2] & [5.8, 9.6])
    for qy0, qy1 in ((0.60, 4.20), (5.80, 9.60)):
        for qp in (qy0, 0.5 * (qy0 + qy1), qy1):
            root.cylinder((-14.52, qp, 0.15), (-14.52, qp, 0.94), 0.024, inox_rail, segments=8)
        root.cylinder((-14.52, qy0, 0.94), (-14.52, qy1, 0.94), 0.024, inox_rail, segments=8)
        root.cylinder((-14.52, qy0, 0.28), (-14.52, qy1, 0.28), 0.018, inox_rail, segments=8)
        yk = qy0 + 0.22
        while yk < qy1 - 0.15:
            root.cylinder((-14.52, yk, 0.28), (-14.52, yk, 0.93), 0.012, inox_rail, segments=6)
            yk += 0.22

    # NE sidewalk (lx in [+11.80, +16.55], Z = 0.15), split cleanly around Hongchang Rd T-junction [162.0, 176.0]
    for ny_seg0, ny_seg1 in ((-41.5, 162.0), (176.0, 205.0)):
        box_xy(11.80, 16.55, ny_seg0, ny_seg1, -0.02, 0.144, subgrade)
        yc = ny_seg0
        while yc < ny_seg1 - 0.05:
            yn = min(ny_seg1, yc + 1.50)
            cm = curb_granite if idx % 2 == 0 else curb_granite_alt
            is_ramp = (-25.7 <= yc <= -21.6) or (157.5 <= yc <= 161.6)
            box_xy(11.80, 12.06, yc + 0.005, yn - 0.005, -0.01, 0.030 if is_ramp else 0.154, cm)
            box_xy(12.065, 16.55, yc + 0.006, yn - 0.006, 0.143, 0.150, sw_pavers[idx % 4])
            yc = yn
            idx += 1
    # Hongchang Rd T-junction return curbs along ly = 162.0 and ly = 176.0 (lx in [12.06, 61.2])
    box_xy(12.06, 61.2, 161.74, 162.00, -0.01, 0.154, curb_granite)
    box_xy(12.06, 61.2, 176.00, 176.26, -0.01, 0.154, curb_granite)

    # Continuous Unbroken Yellow Tactile Paving (盲道: SW at lx = -16.20, NE at lx = +13.60)
    def build_tactile_y(xc_t: float, ya_t: float, yb_t: float) -> None:
        box_xy(xc_t - 0.19, xc_t + 0.19, ya_t, yb_t, 0.145, 0.154, tactile_yellow)
        for rx in (-0.11, -0.036, 0.036, 0.11):
            box_xy(xc_t + rx - 0.013, xc_t + rx + 0.013, ya_t + 0.04, yb_t - 0.04, 0.154, 0.1575, tactile_yellow)

    build_tactile_y(-16.20, -41.2, 204.4)
    build_tactile_y(13.60, -41.2, 161.6)
    build_tactile_y(13.60, 176.4, 204.4)
