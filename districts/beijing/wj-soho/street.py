"""Futong East Ave (阜通东大街) — Wangjing SOHO Boulevard Cross-Section & Curved Granite Plaza.

Local coordinate frame:
  origin = (1788.0, 9372.6, 0.0), rotation_deg = 22.37
  -Y = SSE down Futong East Ave (heading 157.63 deg, `Ref_WJ_01_axis`);
  -X = WSW into Wangjing SOHO forecourt; +X = ENE across Futong East Ave.
  Core bounds strictly inside tile `[1000, 9000, 2000, 10000]`:
    lx in [-214.0, +108.0], ly in [-184.0, +208.0].
  Roadway datum Z = 0.0; sidewalks Z = 0.15; Wangjing SOHO granite forecourt plaza Z = 0.16.
"""

from __future__ import annotations

import math
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks

_LX_MIN, _LX_MAX = -214.0, 108.0
_LY_MIN, _LY_MAX = -184.0, 208.0


def build_street(ir, root) -> None:
    rng = Random(20601)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"WS_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Boulevard asphalt & ground materials
    asphalt = mat("AsphaltBoulevard", "#4c4f53", rough=0.83, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#424549", rough=0.79, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#5d5b57", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#3e4145", rough=0.73, kind="asphalt")
    center_dust = mat("DoubleYellowBed", "#675e4e", rough=0.86, kind="asphalt")
    tar_seam = mat("TarSeam", "#27282a", rough=0.58)
    gutter_conc = mat("GutterConc", "#7b7873", rough=0.83)
    subgrade = mat("Subgrade", "#43413e", rough=0.92)
    lot_apron = mat("LotApron", "#74716c", rough=0.85)
    planter_soil = mat("PlanterSoil", "#473f36", rough=0.91)
    winter_mesh_lawn = mat("WinterMeshLawn", "#2f6b5b", rough=0.85)
    garage_ramp = mat("GarageRamp", "#3d4044", rough=0.82)

    # Granite plaza, smooth radial bands, curbs & sidewalks
    plaza_base = mat("PlazaGraniteBase", "#a8abb0", rough=0.72)
    granite_light = [
        mat("GraniteLight0", "#aeb1b6", rough=0.71),
        mat("GraniteLight1", "#a1a5aa", rough=0.74),
        mat("GraniteLight2", "#b7babf", rough=0.69),
    ]
    granite_dark = [
        mat("GraniteDark0", "#71757a", rough=0.75),
        mat("GraniteDark1", "#7e8288", rough=0.74),
    ]
    plaza_joint = mat("PlazaJoint", "#575b60", rough=0.84)
    planter_white_stone = mat("PlanterWhiteStone", "#d6d9dd", rough=0.60)
    curb_granite = mat("CurbGranite", "#8f8c86", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#817e78", rough=0.79)
    sw_pavers = [
        mat("Sidewalk0", "#96938d", rough=0.80),
        mat("Sidewalk1", "#8d8a84", rough=0.82),
        mat("Sidewalk2", "#9f9c96", rough=0.79),
    ]

    # Roadway paint (`PaintDoubleYellow` ends in `DoubleYellow` for `beijing_view_checks.py`)
    paint_white = mat("PaintWhite", "#dfdcd2", rough=0.44, kind="paint")
    paint_faded = mat("PaintWhiteWorn", "#c2bfb6", rough=0.50, kind="paint")
    paint_yellow = mat("PaintDoubleYellow", "#daa738", rough=0.42, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.56, kind="paint")
    white_rail = mat("WhiteGuardrail", "#e8ebed", rough=0.34, metal=0.16, kind="paint")
    rail_shoe = mat("GuardrailShoe", "#45484c", rough=0.54, metal=0.48, kind="metal")
    bollard_inox = mat("BollardInox", "#b5bac0", rough=0.28, metal=0.78, kind="metal")
    bollard_dark = mat("BollardDark", "#2e3135", rough=0.48, metal=0.45, kind="metal")
    cast_iron = mat("CastIron", "#474542", rough=0.58, metal=0.54, kind="metal")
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

    def flat_strip_y(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        """Single-quad flat road marking strip aligned with local Y (`beijing_view_checks.py` compliant)."""
        root.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS SUB-GRADE SEAL & PERIPHERAL CBD LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.008, subgrade)

    # Peripheral urban block & Wangjing SOHO South Park aprons (Z = 0.145 m)
    box_xy(-213.5, -172.0, -183.5, 207.5, -0.006, 0.145, lot_apron)
    box_xy(-172.0, -15.5, -183.5, -132.0, -0.006, 0.145, lot_apron)
    box_xy(-172.0, -15.5, -116.0, -35.0, -0.006, 0.145, lot_apron)
    box_xy(-172.0, -15.5, 95.0, 207.5, -0.006, 0.160, plaza_base)
    # East-side residential & CBD office parcel aprons (lx in [+24.0, +107.5], Z = 0.148 m)
    box_xy(24.0, 107.5, -183.5, -132.0, -0.006, 0.148, lot_apron)
    box_xy(24.0, 107.5, -116.0, 79.0, -0.006, 0.148, lot_apron)
    box_xy(24.0, 107.5, 95.0, 207.5, -0.006, 0.148, lot_apron)

    # -------------------------------------------------------------------------
    # 2. FUTONG EAST AVE CARRIAGEWAY (lx in [-12.60, +18.80], Z = 0.0)
    # -------------------------------------------------------------------------
    box_xy(-12.60, 18.80, -183.5, 207.5, -0.05, 0.0, asphalt)
    box_xy(-172.0, 107.5, 79.0, 95.0, -0.05, 0.0, asphalt)
    box_xy(-172.0, 107.5, -132.0, -116.0, -0.05, 0.0, asphalt)

    for gy0, gy1 in ((-183.0, -132.2), (-115.8, 78.8), (95.2, 207.0)):
        box_xy(-12.60, -12.32, gy0, gy1, 0.0, 0.0012, gutter_conc)
        box_xy(18.52, 18.80, gy0, gy1, 0.0, 0.0012, gutter_conc)

    box_xy(-12.30, -8.80, -115.0, 78.0, 0.0, 0.0008, asphalt_dust)
    box_xy(15.45, 18.50, -115.0, 78.0, 0.0, 0.0008, asphalt_dust)
    for _ in range(32):
        py = rng.uniform(-172.0, 196.0)
        px = rng.uniform(-11.4, 17.5)
        pw = rng.uniform(1.0, 2.8)
        pl = rng.uniform(3.2, 10.5)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0009, asphalt_patch)

    road_y = root.child((0.0, 0.0, 0.0), math.pi * 0.5)
    worn_tracks(
        road_y,
        -178.0,
        202.0,
        (-13.65, -10.25, -6.85, -3.40, 0.02, 3.45, 6.90, 10.45),
        asphalt_wear,
        seed=20611,
    )
    crack_seals(
        road_y,
        (
            (-26.0, 0.8, -4.0, 1.3),
            (-18.0, -3.1, 6.0, -2.5),
            (2.0, 5.4, 24.0, 6.1),
            (-48.0, -0.4, -22.0, 0.3),
            (14.0, 9.6, 38.0, 10.2),
        ),
        tar_seam,
        seed=20612,
    )
    for mx, my in ((-0.4, -9.5), (-3.6, 11.5), (3.4, -22.0), (10.2, 28.0), (-10.4, 20.5), (6.8, -52.0)):
        iron_cover(root, mx, my, cast_iron, cast_inset)

    # -------------------------------------------------------------------------
    # 3. DOUBLE-YELLOW CENTERLINE (lx = +5.10 m), LANE MARKINGS & GUARDRAIL
    # -------------------------------------------------------------------------
    for y_seg0, y_seg1 in ((-183.0, -133.5), (-114.5, 77.5), (96.5, 207.0)):
        flat_strip_y(4.82, 5.38, y_seg0, y_seg1, 0.0018, center_dust)
        flat_strip_y(4.89, 5.02, y_seg0, y_seg1, 0.0036, paint_yellow)
        flat_strip_y(5.18, 5.31, y_seg0, y_seg1, 0.0036, paint_yellow)

    for lx_div in (-5.18, -1.72, 1.68, 8.55, 11.95):
        if lx_div < 5.10:
            flat_strip_y(lx_div - 0.07, lx_div + 0.07, -114.0, -86.0, 0.0034, paint_faded)
            yd, y_lim = -82.0, 76.0
        else:
            flat_strip_y(lx_div - 0.07, lx_div + 0.07, 50.0, 77.0, 0.0034, paint_white)
            yd, y_lim = -112.0, 46.0
        m_use = paint_faded if lx_div < 2.0 else paint_white
        while yd + 3.8 <= y_lim:
            flat_strip_y(lx_div - 0.07, lx_div + 0.07, yd, yd + 3.8, 0.0034, m_use)
            yd += 9.2
        for y_tail0, y_tail1 in ((-181.0, -135.0), (98.0, 204.0)):
            yt = y_tail0
            while yt + 3.8 <= y_tail1:
                flat_strip_y(lx_div - 0.07, lx_div + 0.07, yt, yt + 3.8, 0.0034, paint_white)
                yt += 9.2

    for sx_line in (-8.65, 15.35, 18.48):
        for y_seg0, y_seg1 in ((-182.0, -133.5), (-114.5, 77.5), (96.5, 206.0)):
            flat_strip_y(sx_line - 0.07, sx_line + 0.07, y_seg0, y_seg1, 0.0034, paint_white)

    for yp_s in range(-36, 54, 6):
        flat_strip_y(-12.25, -8.80, yp_s - 0.055, yp_s + 0.055, 0.0034, paint_faded)
    for yp_e in range(-48, 6, 6):
        flat_strip_y(15.55, 18.45, yp_e - 0.055, yp_e + 0.055, 0.0034, paint_faded)

    for iy0, iy1 in ((-112.0, -52.0), (63.5, 76.5), (98.0, 198.0)):
        box_xy(-9.12, -8.42, iy0, iy1, -0.01, 0.155, curb_granite)

    flat_strip_y(5.35, 15.25, 76.8, 77.25, 0.0035, paint_white)
    flat_strip_y(-8.55, 4.85, 96.4, 96.85, 0.0035, paint_white)
    flat_strip_y(-8.55, 4.85, -114.45, -114.0, 0.0035, paint_white)
    flat_strip_y(5.35, 15.25, -133.85, -133.4, 0.0035, paint_white)
    for y_cw in (-131.6, -118.8, 79.4, 91.8):
        cx_z = -11.8
        while cx_z + 0.58 <= 18.0:
            flat_strip_y(cx_z, cx_z + 0.58, y_cw, y_cw + 3.8, 0.0035, paint_white)
            cx_z += 1.28

    for ay_arr, dir_s, lanes_x in (
        (-94.0, -1.0, (-6.90, -3.45, -0.02, 3.40)),
        (64.0, 1.0, (6.95, 10.25, 13.65)),
    ):
        for ax_a in lanes_x:
            flat_strip_y(ax_a - 0.13, ax_a + 0.13, ay_arr - 1.4, ay_arr + 1.4, 0.0035, paint_white)
            tip_y = ay_arr + dir_s * 2.45
            base_y = ay_arr + dir_s * 1.35
            pts = [(ax_a - 0.42, base_y, 0.0036), (ax_a + 0.42, base_y, 0.0036), (ax_a, tip_y, 0.0036)]
            if dir_s < 0:
                pts.reverse()
            root.poly3d(pts, paint_white)

    def build_guardrail_run(rx: float, ry0: float, ry1: float, low_arch: bool = False) -> None:
        gy = ry0
        step = 2.20 if low_arch else 2.80
        h_top = 0.56 if low_arch else 0.74
        while gy < ry1 - 0.2:
            gyn = min(ry1, gy + step)
            root.box((rx, gy, 0.026), (0.22, 0.14, 0.052), rail_shoe)
            root.box((rx, gy, 0.5 * h_top + 0.04), (0.055, 0.055, h_top), white_rail)
            root.beam((rx, gy + 0.03, 0.14), (rx, gyn - 0.03, 0.14), 0.032, 0.032, white_rail)
            root.beam((rx, gy + 0.03, h_top), (rx, gyn - 0.03, h_top), 0.038, 0.038, white_rail)
            n_p = 4 if low_arch else 5
            for pk in range(n_p):
                py_k = gy + 0.28 + pk * ((gyn - gy - 0.56) / max(1, n_p - 1))
                root.beam((rx, py_k, 0.14), (rx, py_k, h_top - 0.01), 0.022, 0.022, white_rail)
            gy = gyn

    for y_g0, y_g1 in ((-180.0, -134.5), (-113.0, 76.0), (98.0, 204.0)):
        build_guardrail_run(15.35, y_g0, y_g1, low_arch=False)
    # Low white parking arch fence (`C06-R` & `C06-D`), broken cleanly at garage driveway [54.2, 62.2]!
    build_guardrail_run(-12.38, 34.0, 53.8, low_arch=True)
    build_guardrail_run(-12.38, 62.6, 71.0, low_arch=True)

    for dy_s in range(-106, 74, 24):
        for sx in (-12.44, 18.64):
            box_xy(sx - 0.15, sx + 0.15, dy_s - 0.34, dy_s + 0.34, -0.02, 0.003, drain_pit)
            for k in range(6):
                by = dy_s - 0.22 + k * 0.088
                box_xy(sx - 0.13, sx + 0.13, by - 0.014, by + 0.014, 0.003, 0.009, cast_iron)

    # -------------------------------------------------------------------------
    # 4. WEST PLANTED SIDEWALK EDGE, GARAGE DRIVEWAY CUT & EAST SIDEWALK (Z = 0.15)
    # -------------------------------------------------------------------------
    for wy0, wy1 in ((-183.0, -132.2), (-115.5, 54.0), (62.4, 72.0), (95.2, 207.0)):
        box_xy(-15.55, -12.60, wy0, wy1, -0.02, 0.150, sw_pavers[0])
        box_xy(-12.86, -12.60, wy0, wy1, -0.01, 0.154, curb_granite)
        yc = wy0 + 1.8
        while yc < wy1 - 0.4:
            box_xy(-15.52, -12.60, yc - 0.015, yc + 0.015, 0.150, 0.153, plaza_joint)
            yc += 1.8

    # Depressed SOHO garage access driveway apron connecting street (Z=0.0) into set-back pavilion portal (`C06-D`)
    root.quad((-12.60, 54.0, 0.01), (-12.60, 62.4, 0.01), (-18.5, 62.4, 0.14), (-18.5, 54.0, 0.14), garage_ramp)
    box_xy(-46.5, -18.5, 54.0, 62.4, -0.02, 0.14, garage_ramp)
    for dy_edge in (54.0, 62.4):
        box_xy(-43.0, -12.65, dy_edge - 0.16, dy_edge + 0.16, 0.0, 0.158, curb_granite_alt)

    for hy0, hy1 in ((-42.0, -18.2), (-11.8, 20.2), (25.5, 53.7), (62.7, 70.8)):
        box_xy(-14.50, -13.10, hy0, hy1, 0.150, 0.188, curb_granite_alt)
        box_xy(-14.40, -13.20, hy0 + 0.10, hy1 - 0.10, 0.150, 0.194, planter_soil)

    cc_x, cc_y, cc_r = -19.60, 72.00, 7.00
    n_cc = 14
    for i in range(n_cc):
        a0 = 0.5 * math.pi * (i / n_cc)
        a1 = 0.5 * math.pi * ((i + 1) / n_cc)
        x_in0, y_in0 = cc_x + math.cos(a0) * (cc_r - 0.30), cc_y + math.sin(a0) * (cc_r - 0.30)
        x_in1, y_in1 = cc_x + math.cos(a1) * (cc_r - 0.30), cc_y + math.sin(a1) * (cc_r - 0.30)
        x_out0, y_out0 = cc_x + math.cos(a0) * cc_r, cc_y + math.sin(a0) * cc_r
        x_out1, y_out1 = cc_x + math.cos(a1) * cc_r, cc_y + math.sin(a1) * cc_r
        root.poly3d([(cc_x, cc_y, 0.160), (x_in0, y_in0, 0.160), (x_in1, y_in1, 0.160)], granite_light[i % 3])
        cv = [
            (x_in0, y_in0, 0.0), (x_out0, y_out0, 0.0), (x_out1, y_out1, 0.0), (x_in1, y_in1, 0.0),
            (x_in0, y_in0, 0.162), (x_out0, y_out0, 0.162), (x_out1, y_out1, 0.162), (x_in1, y_in1, 0.162),
        ]
        root.mesh(
            cv,
            [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            curb_granite if i % 2 == 0 else curb_granite_alt,
        )
    box_xy(-172.0, -19.6, 78.72, 79.00, -0.01, 0.162, curb_granite)

    for ey0, ey1 in ((-183.0, -132.2), (-115.8, 78.8), (95.2, 207.0)):
        box_xy(18.80, 24.20, ey0, ey1, -0.02, 0.150, sw_pavers[1])
        box_xy(18.80, 19.06, ey0, ey1, -0.01, 0.154, curb_granite)
        yc = ey0 + 2.0
        while yc < ey1 - 0.4:
            box_xy(19.06, 24.18, yc - 0.016, yc + 0.016, 0.150, 0.153, plaza_joint)
            yc += 2.0

    def tactile_y(xc_t: float, ya_t: float, yb_t: float, zt: float = 0.154) -> None:
        box_xy(xc_t - 0.18, xc_t + 0.18, ya_t, yb_t, zt - 0.008, zt, tactile_yellow)
        for rx in (-0.10, -0.033, 0.033, 0.10):
            flat_strip_y(xc_t + rx - 0.012, xc_t + rx + 0.012, ya_t + 0.04, yb_t - 0.04, zt + 0.002, tactile_yellow)

    for wy0, wy1 in ((-182.5, -132.6), (-115.2, 53.7), (62.7, 72.0), (95.6, 206.5)):
        tactile_y(-15.05, wy0, wy1, 0.154)
    for ey0, ey1 in ((-182.5, -132.6), (-115.2, 78.4), (95.6, 206.5)):
        tactile_y(20.30, ey0, ey1, 0.154)

    # -------------------------------------------------------------------------
    # 5. WANGJING SOHO CURVED / RADIAL GRANITE FORECOURT PLAZA (Z = 0.160 m)
    # -------------------------------------------------------------------------
    box_xy(-196.0, -15.50, -35.0, 54.0, -0.02, 0.160, plaza_base)
    box_xy(-196.0, -46.50, 54.0, 62.4, -0.02, 0.160, plaza_base)
    box_xy(-196.0, -15.50, 62.4, 72.0, -0.02, 0.160, plaza_base)
    box_xy(-196.0, -19.60, 72.0, 78.72, -0.02, 0.160, plaza_base)

    # Concentric elliptical granite paving bands radiating from the set-back 3F pavilion (-43.0, +48.5)
    pav_cx, pav_cy = -43.0, 48.5
    n_arc = 56

    def clip_plaza(wx: float, wy: float) -> tuple[float, float]:
        wx = max(-192.0, min(-15.55, wx))
        wy = max(-34.8, min(78.5, wy))
        if wx > -19.60 and wy > 72.00:
            dx, dy = wx - (-19.60), wy - 72.00
            r = math.hypot(dx, dy)
            if r > 6.68:
                wx = -19.60 + dx * (6.68 / r)
                wy = 72.00 + dy * (6.68 / r)
        return wx, wy

    for b_idx in range(20):
        r0 = 14.5 + b_idx * 3.10
        r1 = r0 + 2.98
        mat_ring = granite_dark[b_idx % 2] if (b_idx % 3 == 1) else granite_light[b_idx % 3]
        z_ring = 0.1618 if (b_idx % 3 == 1) else 0.1610
        verts, faces = [], []
        for k in range(n_arc + 1):
            ang = -0.85 * math.pi + (1.70 * math.pi) * (k / n_arc)
            ca, sa = math.cos(ang), math.sin(ang)
            x0, y0 = clip_plaza(pav_cx + r0 * 0.92 * ca, pav_cy + r0 * 1.16 * sa)
            x1, y1 = clip_plaza(pav_cx + r1 * 0.92 * ca, pav_cy + r1 * 1.16 * sa)
            verts.extend(((x0, y0, z_ring), (x1, y1, z_ring)))
            if k:
                j = (k - 1) * 2
                ym_q = 0.25 * (verts[j][1] + verts[j + 1][1] + verts[j + 2][1] + verts[j + 3][1])
                xm_q = 0.25 * (verts[j][0] + verts[j + 1][0] + verts[j + 2][0] + verts[j + 3][0])
                if not (xm_q > -46.2 and 53.9 < ym_q < 62.5):
                    faces.append((j, j + 1, j + 3, j + 2))
        if faces:
            root.mesh(verts, faces, mat_ring)

    for xg_s in range(-184, -84, 10):
        flat_strip_y(xg_s - 0.04, xg_s + 0.04, -34.5, 78.0, 0.1615, plaza_joint)

    box_xy(-55.0, -34.5, -28.0, -6.0, 0.160, 0.175, winter_mesh_lawn)
    box_xy(-55.2, -34.3, -28.2, -27.85, 0.160, 0.34, planter_white_stone)
    box_xy(-34.65, -34.3, -28.2, -5.8, 0.160, 0.34, planter_white_stone)

    def add_pebble_planter(cx: float, cy: float, rx: float, ry: float, yaw_p: float) -> None:
        n_pt = 20
        c_p, s_p = math.cos(yaw_p), math.sin(yaw_p)
        outer_2d, inner_2d = [], []
        for k in range(n_pt):
            a = 2.0 * math.pi * k / n_pt
            ca, sa = math.cos(a), math.sin(a)
            ux = math.copysign(abs(ca) ** 0.78, ca) * rx
            uy = math.copysign(abs(sa) ** 0.78, sa) * ry
            outer_2d.append((cx + ux * c_p - uy * s_p, cy + ux * s_p + uy * c_p))
            ux_i = ux * max(0.4, (rx - 0.32) / rx)
            uy_i = uy * max(0.4, (ry - 0.32) / ry)
            inner_2d.append((cx + ux_i * c_p - uy_i * s_p, cy + ux_i * s_p + uy_i * c_p))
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
            p_faces.extend((
                (k, kn, n_pt + kn, n_pt + k),
                (n_pt + k, n_pt + kn, 2 * n_pt + kn, 2 * n_pt + k),
                (2 * n_pt + k, 2 * n_pt + kn, 3 * n_pt + kn, 3 * n_pt + k),
            ))
        root.mesh(p_verts, p_faces, planter_white_stone, smooth=True)

    add_pebble_planter(-18.8, 30.5, 1.75, 5.10, yaw_p=0.14)
    add_pebble_planter(-19.6, 45.5, 1.85, 5.20, yaw_p=-0.06)

    for by_bol in (-17.2, -15.6, -14.0, -12.4, 21.0, 22.8, 24.6, 65.5, 67.5, 69.5):
        bx_bol = -15.75
        root.cylinder((bx_bol, by_bol, 0.16), (bx_bol, by_bol, 0.19), 0.105, bollard_dark, segments=10)
        root.cylinder((bx_bol, by_bol, 0.19), (bx_bol, by_bol, 0.76), 0.072, bollard_inox, segments=10)
        root.cylinder((bx_bol, by_bol, 0.76), (bx_bol, by_bol, 0.83), 0.074, paint_yellow, segments=10)
        root.cylinder((bx_bol, by_bol, 0.83), (bx_bol, by_bol, 0.90), 0.072, bollard_inox, segments=10)

    # Striped black/yellow traffic cones lining the underground garage ramp entry apron (`C06-D`)
    for kx in range(7):
        cx_c = -17.0 - kx * 3.10
        for cy_c in (54.55, 61.85):
            zc = 0.14
            root.box((cx_c, cy_c, zc + 0.018), (0.34, 0.34, 0.036), bollard_dark)
            root.cylinder((cx_c, cy_c, zc + 0.036), (cx_c, cy_c, zc + 0.28), 0.105, bollard_dark, segments=8, r2=0.068)
            root.cylinder((cx_c, cy_c, zc + 0.28), (cx_c, cy_c, zc + 0.44), 0.068, paint_yellow, segments=8, r2=0.046)
            root.cylinder((cx_c, cy_c, zc + 0.44), (cx_c, cy_c, zc + 0.62), 0.046, bollard_dark, segments=8, r2=0.026)
