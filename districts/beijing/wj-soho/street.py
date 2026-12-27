"""Futong East Ave (阜通东大街) — Wangjing SOHO Boulevard Cross-Section & Curved Granite Plaza.

Local coordinate frame (declared by lead):
  origin = (1788.0, 9372.6, 0.0), rotation_deg = 22.37
  -Y = SSE down Futong East Ave (heading 157.63 deg); -X = WSW into Wangjing SOHO; +X = ENE
  Safe local bounds: lx in [-220.0, +115.0], ly in [-190.0, +180.0]
  Roadway datum Z = 0.0; sidewalks Z = 0.15; Wangjing SOHO granite forecourt plaza Z = 0.16.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal margin inside lead's safe box [-220, +115] x [-190, +180]
_LX_MIN, _LX_MAX = -214.0, 110.0
_LY_MIN, _LY_MAX = -184.0, 174.0


def build_street(ir, root) -> None:
    rng = Random(20601)
    wear_rng = Random(20602)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"WS_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Boulevard asphalt & ground materials
    asphalt = mat("AsphaltBoulevard", "#4e5053", rough=0.83, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#434548", rough=0.79, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#5f5d59", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3d3f42", rough=0.71, kind="asphalt")
    center_dust = mat("DoubleYellowBed", "#69604f", rough=0.86, kind="asphalt")
    tar_seam = mat("TarSeam", "#28292a", rough=0.55)
    gutter_conc = mat("GutterConc", "#7c7974", rough=0.83)
    subgrade = mat("Subgrade", "#43413e", rough=0.92)
    lot_apron = mat("LotApron", "#73706b", rough=0.86)
    planter_soil = mat("PlanterSoil", "#473f36", rough=0.91)
    winter_mesh_lawn = mat("WinterMeshLawn", "#2f6b5b", rough=0.85)

    # Granite plaza, radial bands, curbs & sidewalks
    plaza_joint_bed = mat("PlazaJointBed", "#505458", rough=0.85)
    granite_light = [
        mat("GraniteLight0", "#acafb3", rough=0.72),
        mat("GraniteLight1", "#a0a4a9", rough=0.74),
        mat("GraniteLight2", "#b6b9bd", rough=0.70),
    ]
    granite_dark = [
        mat("GraniteDark0", "#707479", rough=0.75),
        mat("GraniteDark1", "#7e8287", rough=0.74),
    ]
    planter_white_stone = mat("PlanterWhiteStone", "#d4d7db", rough=0.62)
    curb_granite = mat("CurbGranite", "#8f8c86", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#817e78", rough=0.79)
    sw_pavers = [
        mat("Sidewalk0", "#96938d", rough=0.80),
        mat("Sidewalk1", "#8c8983", rough=0.82),
        mat("Sidewalk2", "#9f9c96", rough=0.79),
    ]

    # Roadway paint, guardrails & bollards
    paint_white = mat("PaintWhite", "#dfdcd2", rough=0.62, kind="paint")
    paint_faded = mat("PaintWhiteWorn", "#bfbcb3", rough=0.69, kind="paint")
    paint_yellow = mat("PaintDoubleYellow", "#d8a638", rough=0.60, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")
    white_rail = mat("WhiteGuardrail", "#e7eaec", rough=0.35, metal=0.16, kind="paint")
    rail_shoe = mat("GuardrailShoe", "#46494c", rough=0.55, metal=0.48, kind="metal")
    bollard_inox = mat("BollardInox", "#b3b8bc", rough=0.28, metal=0.78, kind="metal")
    bollard_dark = mat("BollardDark", "#2f3235", rough=0.48, metal=0.45, kind="metal")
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
    # 1. CONTINUOUS SUB-GRADE SEAL & PERIPHERAL CBD LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, subgrade)

    # Far WSW & N/S urban block sub-plinth aprons (Z = 0.140 m)
    box_xy(-213.5, -155.0, -183.5, 173.5, -0.005, 0.140, lot_apron)
    box_xy(-155.0, -15.5, -183.5, -35.0, -0.005, 0.140, lot_apron)
    box_xy(-155.0, -15.5, 95.0, 173.5, -0.005, 0.140, lot_apron)
    # East-side residential & CBD office parcel aprons (lx in [+21.0, +109.5], Z = 0.140 m)
    box_xy(21.0, 109.5, -183.5, -132.0, -0.005, 0.140, lot_apron)
    box_xy(21.0, 109.5, -116.0, 79.0, -0.005, 0.140, lot_apron)
    box_xy(21.0, 109.5, 95.0, 173.5, -0.005, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. FUTONG EAST AVE BOULEVARD CARRIAGEWAYS (Z = 0.0) & CROSS-STREETS
    # -------------------------------------------------------------------------
    # Main NNW-SSE boulevard asphalt: lx in [-12.60, +15.80], ly in [-183.5, +173.5]
    box_xy(-12.60, 15.80, -183.5, 173.5, -0.045, 0.0, asphalt)
    # NNW cross-street / SOHO north boulevard intersection (ly in [+79.0, +95.0])
    box_xy(-155.0, 109.5, 79.0, 95.0, -0.045, 0.0, asphalt)
    # SSE cross-street intersection visible down WJ_01_axis vista (ly in [-132.0, -116.0])
    box_xy(-155.0, 109.5, -132.0, -116.0, -0.045, 0.0, asphalt)

    # Concrete gutter strips hugging West (-12.60) & East (+15.80) curbs
    for gy0, gy1 in ((-183.0, -132.2), (-115.8, 78.8), (95.2, 173.0)):
        box_xy(-12.60, -12.32, gy0, gy1, 0.0, 0.0014, gutter_conc)
        box_xy(15.52, 15.80, gy0, gy1, 0.0, 0.0014, gutter_conc)

    # Dusty curb shoulders & non-uniform asphalt repair patches
    box_xy(-12.30, -9.10, -115.0, 78.0, 0.0, 0.0009, asphalt_dust)
    box_xy(12.55, 15.50, -115.0, 78.0, 0.0, 0.0009, asphalt_dust)
    for jx in (-8.65, -5.15, -1.65, 5.35, 8.85, 12.35):
        box_xy(jx - 0.02, jx + 0.02, -180.0, 170.0, 0.0, 0.0010, asphalt_patch)
    for _ in range(48):
        py = rng.uniform(-175.0, 165.0)
        px = rng.uniform(-11.8, 14.8)
        pw = rng.uniform(0.8, 2.8)
        pl = rng.uniform(2.5, 9.5)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0012, asphalt_patch)

    # Wheel-track wear ribbons along all 6 main lanes + auxiliary lanes
    for lane_c in (-10.6, -6.90, -3.40, 0.10, 3.60, 7.10, 10.60):
        for w_off in (-0.84, 0.84):
            if abs(lane_c) > 9.0 and abs(w_off) > 0.8:
                continue
            for y_start in (-170.0, -98.0, -32.0, 24.0, 104.0):
                cx = lane_c + w_off + wear_rng.uniform(-0.05, 0.05)
                verts = []
                n_s = 17
                for j in range(n_s):
                    hw = wear_rng.uniform(0.13, 0.23) if 0 < j < n_s - 1 else 0.03
                    cx += wear_rng.uniform(-0.03, 0.03)
                    cy = min(172.0, y_start + j * 3.1 + wear_rng.uniform(-0.35, 0.35))
                    verts.extend(((cx - hw, cy, 0.0019), (cx + hw, cy, 0.0019)))
                faces = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_s - 1)]
                root.mesh(verts, faces, asphalt_wear)

    # Irregular tar crack sealant seams across foreground & avenue
    for px, py, dx, dy, steps in (
        (-2.8, -6.0, 0.03, 0.90, 20),
        (-6.2, 3.0, -0.02, 0.88, 22),
        (-4.5, 14.0, 0.36, 0.04, 12),
        (0.6, -18.0, 0.03, 0.92, 22),
        (4.8, -12.0, -0.03, 0.86, 20),
    ):
        for _ in range(steps):
            qx = px + dx + wear_rng.uniform(-0.04, 0.04)
            qy = min(170.0, py + dy + wear_rng.uniform(-0.05, 0.05))
            root.beam((px, py, 0.0024), (qx, qy, 0.0024), wear_rng.uniform(0.015, 0.030), 0.0015, tar_seam)
            px, py = qx, qy

    # -------------------------------------------------------------------------
    # 3. DOUBLE-YELLOW CENTERLINE (lx=+1.85), LANE MARKINGS & GUARDRAILS
    # -------------------------------------------------------------------------
    # Double-Yellow Centerline at lx = +1.85 (WJ_01_axis left-foreground anchor!)
    for y_seg0, y_seg1 in ((-183.0, -133.5), (-114.5, 77.5), (96.5, 173.0)):
        box_xy(1.56, 2.14, y_seg0, y_seg1, 0.0, 0.0016, center_dust)
        box_xy(1.65, 1.79, y_seg0, y_seg1, 0.0, 0.0036, paint_yellow)
        box_xy(1.91, 2.05, y_seg0, y_seg1, 0.0, 0.0036, paint_yellow)

    # Dashed white lane dividers in mid-block + solid white channel lines near intersections (WJ_01_axis & WJ_01_facade!)
    for lx_div in (-5.15, -1.65, 5.35, 8.85):
        # Solid approach guide lines before SSE (-114.5..-86.0) and NNW (52.0..77.5) intersections
        if lx_div < 1.85:
            box_xy(lx_div - 0.075, lx_div + 0.075, -114.0, -84.0, 0.0, 0.0034, paint_faded)
        else:
            box_xy(lx_div - 0.075, lx_div + 0.075, 50.0, 77.0, 0.0, 0.0034, paint_faded)
        # Dashed mid-block lane dividers (visible in Main & Offset foreground!)
        yd = -80.0 if lx_div < 1.85 else -112.0
        y_lim = 76.0 if lx_div < 1.85 else 48.0
        while yd + 3.8 <= y_lim:
            box_xy(lx_div - 0.075, lx_div + 0.075, yd, yd + 3.8, 0.0, 0.0034, paint_faded if lx_div < 0 else paint_white)
            yd += 9.4
        for y_tail0, y_tail1 in ((-181.0, -135.0), (98.0, 171.0)):
            yd = y_tail0
            while yd + 3.8 <= y_tail1:
                box_xy(lx_div - 0.075, lx_div + 0.075, yd, yd + 3.8, 0.0, 0.0034, paint_white)
                yd += 9.4

    # Solid white outer lane / service-strip lines
    for sx_line in (-8.65, 12.35, 15.48):
        for y_seg0, y_seg1 in ((-182.0, -133.5), (-114.5, 77.5), (96.5, 172.0)):
            box_xy(sx_line - 0.075, sx_line + 0.075, y_seg0, y_seg1, 0.0, 0.0034, paint_white)

    # West auxiliary service/drop-off bay stall ticks along lx in [-12.30, -8.75] & raised end islands
    for yp_s in range(-36, 48, 6):
        box_xy(-12.25, -8.80, yp_s - 0.055, yp_s + 0.055, 0.0, 0.0034, paint_faded)
    # Raised granite separator islands dividing west main & auxiliary lanes at south (-112..-50) and north (54..76)
    for iy0, iy1 in ((-112.0, -50.0), (54.0, 76.5), (98.0, 165.0)):
        box_xy(-9.15, -8.40, iy0, iy1, -0.01, 0.16, curb_granite)

    # Stop bars, zebra crosswalks & directional pavement arrows at NNW (+78..+96) and SSE (-133..-115) intersections
    box_xy(2.05, 12.25, 76.8, 77.2, 0.0, 0.0035, paint_white)
    box_xy(-8.55, 1.65, 96.4, 96.8, 0.0, 0.0035, paint_white)
    box_xy(-8.55, 1.65, -114.4, -114.0, 0.0, 0.0035, paint_white)
    box_xy(2.05, 12.25, -133.8, -133.4, 0.0, 0.0035, paint_white)
    for y_cw in (-131.6, -118.8, 79.4, 91.8):
        cx_z = -11.8
        while cx_z + 0.58 <= 15.0:
            box_xy(cx_z, cx_z + 0.58, y_cw, y_cw + 3.8, 0.0, 0.0035, paint_white)
            cx_z += 1.25
    # Cross-walk across SOHO north driveway mouth (lx = -17.5, ly in [80.2, 93.8])
    cy_z = 80.4
    while cy_z + 0.58 <= 93.6:
        box_xy(-20.2, -16.4, cy_z, cy_z + 0.58, 0.0, 0.0035, paint_white)
        cy_z += 1.25

    for ay_arr, dir_s, lanes_x in ((-96.0, -1.0, (-6.90, -3.40, 0.10)), (64.0, 1.0, (3.60, 7.10, 10.60))):
        for ax_a in lanes_x:
            box_xy(ax_a - 0.14, ax_a + 0.14, ay_arr - 1.4, ay_arr + 1.4, 0.0, 0.0035, paint_white)
            tip_y = ay_arr + dir_s * 2.45
            base_y = ay_arr + dir_s * 1.35
            pts = [(ax_a - 0.44, base_y, 0.0036), (ax_a + 0.44, base_y, 0.0036), (ax_a, tip_y, 0.0036)]
            if dir_s < 0:
                pts.reverse()
            root.poly3d(pts, paint_white)

    # Continuous White Modular Beijing Street Guardrail separating East bike/parking strip along lx = +12.35
    for y_g0, y_g1 in ((-180.0, -134.5), (-113.0, 76.0), (98.0, 170.0)):
        gy = y_g0
        while gy < y_g1 - 0.2:
            gyn = min(y_g1, gy + 2.60)
            root.box((12.35, gy, 0.028), (0.24, 0.15, 0.056), rail_shoe)
            root.box((12.35, gy, 0.42), (0.06, 0.06, 0.74), white_rail)
            root.cylinder((12.35, gy + 0.04, 0.16), (12.35, gyn - 0.04, 0.16), 0.018, white_rail, segments=8)
            root.cylinder((12.35, gy + 0.04, 0.73), (12.35, gyn - 0.04, 0.73), 0.022, white_rail, segments=8)
            for pk in range(6):
                py_k = gy + 0.26 + pk * ((gyn - gy - 0.52) / 5.0)
                root.cylinder((12.35, py_k, 0.16), (12.35, py_k, 0.72), 0.013, white_rail, segments=6)
            gy = gyn

    # Manholes & curb storm drain inlets
    for mx, my in ((-3.2, -5.5), (-6.8, 12.5), (4.2, -24.0), (7.5, 32.0), (-10.5, 21.0), (0.4, -54.0)):
        root.cylinder((mx, my, 0.0), (mx, my, 0.006), 0.40, subgrade, segments=22)
        root.cylinder((mx, my, 0.003), (mx, my, 0.011), 0.36, cast_iron, segments=22)
    for dy_s in range(-106, 74, 20):
        for sx in (-12.43, 15.63):
            box_xy(sx - 0.15, sx + 0.15, dy_s - 0.36, dy_s + 0.36, -0.025, 0.004, drain_pit)
            for k in range(8):
                by = dy_s - 0.245 + k * 0.07
                box_xy(sx - 0.14, sx + 0.14, by - 0.012, by + 0.012, 0.004, 0.010, cast_iron)

    # -------------------------------------------------------------------------
    # 4. WEST PLANTED SIDEWALK EDGE, CURVED CORNER CURB & EAST SIDEWALK (Z = 0.15)
    # -------------------------------------------------------------------------
    # West planted sidewalk strip: lx in [-15.50, -12.60], ly in [-115.5, +72.0] (+ south/north extensions)
    for wy0, wy1 in ((-183.0, -132.2), (-115.5, 72.0), (95.2, 173.0)):
        box_xy(-15.55, -12.60, wy0, wy1, -0.02, 0.144, subgrade)
        yc = wy0
        idx = 0
        while yc < wy1 - 0.05:
            yn = min(wy1, yc + 1.40)
            cm = curb_granite if idx % 2 == 0 else curb_granite_alt
            box_xy(-12.86, -12.60, yc + 0.005, yn - 0.005, -0.01, 0.154, cm)
            box_xy(-15.52, -12.865, yc + 0.006, yn - 0.006, 0.143, 0.150, sw_pavers[idx % 3])
            yc = yn
            idx += 1

    # Low granite hedge/tree planter beds along lx in [-14.48, -13.12] (for env_traffic.py hedge & pollarded trees)
    # Broken cleanly at pedestrian plaza entrances ly in [-18.0, -12.0] and [20.5, 28.5]!
    for hy0, hy1 in ((-42.0, -18.2), (-11.8, 20.2), (28.8, 70.5)):
        box_xy(-14.50, -13.10, hy0, hy1, 0.150, 0.186, curb_granite_alt)
        box_xy(-14.40, -13.20, hy0 + 0.10, hy1 - 0.10, 0.150, 0.192, planter_soil)

    # Sweeping Rounded Granite Corner Curb (R = 7.0 m) at NE corner of Wangjing SOHO block (lx=-12.60 -> ly=+79.0)!
    cc_x, cc_y, cc_r = -19.60, 72.00, 7.00
    n_cc = 14
    for i in range(n_cc):
        a0 = 0.5 * math.pi * (i / n_cc)
        a1 = 0.5 * math.pi * ((i + 1) / n_cc)
        x_in0, y_in0 = cc_x + math.cos(a0) * (cc_r - 0.30), cc_y + math.sin(a0) * (cc_r - 0.30)
        x_in1, y_in1 = cc_x + math.cos(a1) * (cc_r - 0.30), cc_y + math.sin(a1) * (cc_r - 0.30)
        x_out0, y_out0 = cc_x + math.cos(a0) * cc_r, cc_y + math.sin(a0) * cc_r
        x_out1, y_out1 = cc_x + math.cos(a1) * cc_r, cc_y + math.sin(a1) * cc_r
        fan_v = [
            (cc_x, cc_y, 0.0), (x_in0, y_in0, 0.0), (x_in1, y_in1, 0.0),
            (cc_x, cc_y, 0.160), (x_in0, y_in0, 0.160), (x_in1, y_in1, 0.160),
        ]
        root.mesh(fan_v, [(3, 4, 5), (0, 2, 1), (1, 2, 5, 4)], granite_light[i % 3])
        cv = [
            (x_in0, y_in0, 0.0), (x_out0, y_out0, 0.0), (x_out1, y_out1, 0.0), (x_in1, y_in1, 0.0),
            (x_in0, y_in0, 0.162), (x_out0, y_out0, 0.162), (x_out1, y_out1, 0.162), (x_in1, y_in1, 0.162),
        ]
        root.mesh(cv, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], curb_granite if i % 2 == 0 else curb_granite_alt)

    # North cross-street SOHO curb along ly = 79.0 (lx in [-155.0, -19.6])
    box_xy(-155.0, -19.6, 78.72, 79.00, -0.01, 0.162, curb_granite)

    # East Boulevard Sidewalk (lx in [+15.80, +21.05], Z = 0.15)
    for ey0, ey1 in ((-183.0, -132.2), (-115.8, 78.8), (95.2, 173.0)):
        box_xy(15.80, 21.05, ey0, ey1, -0.02, 0.144, subgrade)
        yc = ey0
        idx = 0
        while yc < ey1 - 0.05:
            yn = min(ey1, yc + 1.50)
            box_xy(15.80, 16.06, yc + 0.005, yn - 0.005, -0.01, 0.154, curb_granite if idx % 2 == 0 else curb_granite_alt)
            box_xy(16.065, 21.05, yc + 0.006, yn - 0.006, 0.143, 0.150, sw_pavers[idx % 3])
            yc = yn
            idx += 1

    # Continuous Unbroken Yellow Tactile Paving (盲道: West at lx = -15.05, East at lx = +17.50)
    def tactile_y(xc_t: float, ya_t: float, yb_t: float, zt: float = 0.155) -> None:
        box_xy(xc_t - 0.18, xc_t + 0.18, ya_t, yb_t, zt - 0.011, zt, tactile_yellow)
        for rx in (-0.10, -0.033, 0.033, 0.10):
            box_xy(xc_t + rx - 0.012, xc_t + rx + 0.012, ya_t + 0.04, yb_t - 0.04, zt, zt + 0.0035, tactile_yellow)

    tactile_y(-15.05, -182.5, -132.6, 0.155)
    tactile_y(-15.05, -115.2, 72.2, 0.155)
    tactile_y(-15.05, 95.6, 172.5, 0.155)
    tactile_y(17.50, -182.5, -132.6, 0.155)
    tactile_y(17.50, -115.2, 78.4, 0.155)
    tactile_y(17.50, 95.6, 172.5, 0.155)

    # -------------------------------------------------------------------------
    # 5. WANGJING SOHO CURVED / RADIAL GRANITE FORECOURT PLAZA (Z = 0.16 m)
    #    lx in [-155.0, -15.5], ly in [-35.0, +78.7] (+ north parcel [95.0, 115.0])
    # -------------------------------------------------------------------------
    # Dark granite joint substrate under main SOHO forecourt plaza
    box_xy(-155.0, -15.50, -35.0, 72.0, -0.02, 0.154, plaza_joint_bed)
    box_xy(-155.0, -19.60, 72.0, 78.72, -0.02, 0.154, plaza_joint_bed)
    box_xy(-155.0, -15.50, 95.0, 115.0, -0.02, 0.160, granite_light[1])

    # Orthogonal modular granite paving slabs across deep tower court (lx in [-154.8, -56.0], ly in [-34.8, +78.5])
    xg = -154.8
    g_row = 0
    while xg < -56.05:
        xgn = min(-56.0, xg + 3.60)
        yg = -34.8
        g_col = 0
        while yg < 78.45:
            ygn = min(78.5, yg + 2.40)
            gm = granite_dark[0] if (g_row + g_col) % 5 == 0 else granite_light[(g_row + g_col) % 3]
            box_xy(xg + 0.012, xgn - 0.012, yg + 0.012, ygn - 0.012, 0.154, 0.160, gm)
            yg = ygn
            g_col += 1
        xg = xgn
        g_row += 1

    # Foreground Forecourt Plaza (lx in [-56.0, -15.52], ly in [-34.8, +78.5]):
    # Flowing radial/concentric granite paving bands centered on rounded 3-tier corner pavilion (-31.5, +30.5)!
    pav_cx, pav_cy = -31.5, 30.5
    xf = -55.98
    r_i = 0
    while xf < -15.54:
        xfn = min(-15.52, xf + 1.15)
        yf = -34.8
        c_i = 0
        while yf < 78.45:
            yfn = min(78.5, yf + 1.15)
            xm, ym = 0.5 * (xf + xfn), 0.5 * (yf + yfn)
            # Exclude corner-curb cutoff outside quarter-circle at NE corner (xm > -19.6 and ym > 72.0)
            if not (xm > -19.62 and ym > 71.98):
                rad_d = math.hypot((xm - pav_cx) * 1.08, (ym - pav_cy) * 0.86)
                ang_d = math.atan2(ym - pav_cy, xm - pav_cx)
                # Subtle concentric ribbon bands + radial spoke accents framing the rounded podium!
                ring_band = int(rad_d / 2.35)
                spoke_hit = abs(((ang_d + math.pi) / (math.pi / 8.0)) - round((ang_d + math.pi) / (math.pi / 8.0))) < 0.065
                if ring_band % 4 == 2 or spoke_hit:
                    pm = granite_dark[(ring_band + c_i) % 2]
                else:
                    pm = granite_light[(ring_band + r_i + c_i) % 3]
                box_xy(xf + 0.009, xfn - 0.009, yf + 0.009, yfn - 0.009, 0.154, 0.160, pm)
            yf = yfn
            c_i += 1
        xf = xfn
        r_i += 1

    # Far-left winter teal-green protective lawn cover terrace (lx in [-55.0, -34.5], ly in [-28.0, -6.0]) per WJ_01_facade left!
    box_xy(-55.0, -34.5, -28.0, -6.0, 0.160, 0.172, winter_mesh_lawn)
    box_xy(-55.2, -34.3, -28.2, -27.85, 0.160, 0.34, planter_white_stone)
    box_xy(-34.65, -34.3, -28.2, -5.8, 0.160, 0.34, planter_white_stone)

    # Low Zaha-style Streamlined Curved White-Stone Forecourt Planter Islands (clear of pavilion & glass canopy!)
    def add_pebble_planter(cx: float, cy: float, rx: float, ry: float, yaw_p: float) -> None:
        n_pt = 20
        c_p, s_p = math.cos(yaw_p), math.sin(yaw_p)
        outer_2d = []
        inner_2d = []
        for k in range(n_pt):
            a = 2.0 * math.pi * k / n_pt
            # Superellipse rounded pebble shape (exponent ~ 1.65)
            ca, sa = math.cos(a), math.sin(a)
            ux = math.copysign(abs(ca) ** 0.78, ca) * rx
            uy = math.copysign(abs(sa) ** 0.78, sa) * ry
            wx = cx + ux * c_p - uy * s_p
            wy = cy + ux * s_p + uy * c_p
            outer_2d.append((wx, wy))
            ux_i = ux * max(0.4, (rx - 0.32) / rx)
            uy_i = uy * max(0.4, (ry - 0.32) / ry)
            inner_2d.append((cx + ux_i * c_p - uy_i * s_p, cy + ux_i * s_p + uy_i * c_p))
        # Soil core poly + raised white honed stone coping wall (Z = 0.16 .. 0.46)
        root.poly3d([(x, y, 0.38) for x, y in inner_2d], planter_soil)
        p_verts = (
            [(x, y, 0.16) for x, y in outer_2d]
            + [(x, y, 0.46) for x, y in outer_2d]
            + [(x, y, 0.46) for x, y in inner_2d]
            + [(x, y, 0.38) for x, y in inner_2d]
        )
        p_faces = []
        for k in range(n_pt):
            kn = (k + 1) % n_pt
            p_faces.append((k, kn, n_pt + kn, n_pt + k))
            p_faces.append((n_pt + k, n_pt + kn, 2 * n_pt + kn, 2 * n_pt + k))
            p_faces.append((2 * n_pt + k, 2 * n_pt + kn, 3 * n_pt + kn, 3 * n_pt + k))
        root.mesh(p_verts, p_faces, planter_white_stone, smooth=True)

    add_pebble_planter(-18.8, 36.5, 1.85, 5.40, yaw_p=0.12)
    add_pebble_planter(-19.4, 54.0, 2.05, 6.20, yaw_p=-0.08)

    # Brushed Stainless-Steel & Reflective Gold-Ring Security Bollards (防撞柱) at plaza pedestrian openings
    for by_bol in (-17.2, -15.6, -14.0, -12.4, 21.0, 22.8, 24.6, 26.4, 28.2, 66.0, 68.0, 70.0):
        bx_bol = -15.75
        root.cylinder((bx_bol, by_bol, 0.16), (bx_bol, by_bol, 0.19), 0.105, bollard_dark, segments=12)
        root.cylinder((bx_bol, by_bol, 0.19), (bx_bol, by_bol, 0.76), 0.072, bollard_inox, segments=12)
        root.cylinder((bx_bol, by_bol, 0.76), (bx_bol, by_bol, 0.83), 0.074, paint_yellow, segments=12)
        root.cylinder((bx_bol, by_bol, 0.83), (bx_bol, by_bol, 0.90), 0.072, bollard_inox, segments=12)
