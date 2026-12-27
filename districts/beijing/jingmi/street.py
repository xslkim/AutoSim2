"""Siyuanqiao North — Jingmi Rd (G101) & Curving Airport Express Concrete Viaduct.

Local coordinate frame (near-border X<=1000 lock declared by lead):
  origin = (859.2, 7035.6, 0.0), rotation_deg = -40.23
  +Y = NE outbound along Jingmi Rd (heading 40.23 deg), +X = SE right viaduct side
  Two-zone safe local bounds:
    Zone 1: ly in [-2.5, +154.0] -> lx in [-115.0, +40.5]
    Zone 2: ly in [154.0, +182.0] -> lx in [-85.0, +18.0] (viaduct deck capped at ly <= 174.0)
"""

from __future__ import annotations

import math
from random import Random


def _x_viaduct(y: float) -> float:
    dy = max(0.0, y - 15.0)
    return 12.0 + 0.00016 * dy * dy


def _dx_viaduct(y: float) -> float:
    return 0.00032 * max(0.0, y - 15.0)


def build_street(ir, root) -> None:
    rng = Random(20301)
    wear_rng = Random(20302)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"JM_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Roadway, median & ground materials
    asphalt = mat("AsphaltMain", "#5d5c59", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#504f4d", rough=0.80, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#6c675f", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#494947", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#2c2b2a", rough=0.56)
    gutter_conc = mat("GutterConc", "#7d7a74", rough=0.83)
    subgrade = mat("Subgrade", "#45423d", rough=0.92)
    lot_apron = mat("LotApron", "#726e68", rough=0.86)
    grove_earth = mat("GroveEarth", "#595146", rough=0.91)
    median_soil = mat("MedianSoil", "#675b4d", rough=0.90)
    median_mesh = mat("MedianGreenMesh", "#65847a", rough=0.87)

    # Curbs, sidewalks & road markings
    curb_conc = mat("CurbConc", "#918d86", rough=0.77)
    curb_conc_alt = mat("CurbConcAlt", "#848079", rough=0.80)
    sw_pavers = [
        mat("Sidewalk0", "#95918a", rough=0.80),
        mat("Sidewalk1", "#8a867f", rough=0.82),
        mat("Sidewalk2", "#9e9a93", rough=0.79),
    ]
    paint_white = mat("PaintWhite", "#e1ded3", rough=0.62, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d3a133", rough=0.64, kind="paint")

    # Green corrugated hoarding, yellow-black chevron skirt & octagonal civic plaques
    hoard_greens = [
        mat("HoardGreen0", "#244636", rough=0.85),
        mat("HoardGreen1", "#203e30", rough=0.86),
        mat("HoardGreen2", "#294d3c", rough=0.84),
    ]
    hoard_trim = mat("HoardTrim", "#1b3428", rough=0.82)
    hoard_steel = mat("HoardBackSteel", "#7e8488", rough=0.45, metal=0.62, kind="metal")
    haz_yellow = mat("HazardYellow", "#d5a728", rough=0.58, kind="paint")
    haz_black = mat("HazardBlack", "#1f201f", rough=0.76)
    plaque_border = mat("PlaqueBorder", "#c5dad1", rough=0.56)
    plaque_white = mat("PlaqueWhite", "#e7edeb", rough=0.52)
    plaque_red = mat("PlaqueRed", "#b84942", rough=0.54)
    plaque_green = mat("PlaqueParkGreen", "#4d8e62", rough=0.58)
    plaque_teal = mat("PlaqueTextTeal", "#2c5a57", rough=0.55)

    # Airport Express concrete viaduct, rainwater stains & drainage pipes
    conc_soffit = mat("ViaductSoffit", "#75797d", rough=0.82)
    conc_web = mat("ViaductWeb", "#999da2", rough=0.76)
    conc_bright = mat("ViaductFascia", "#adb1b6", rough=0.73)
    conc_groove = mat("ViaductGroove", "#424649", rough=0.85)
    conc_pier = mat("ViaductPier", "#93979c", rough=0.78)
    conc_cap_top = mat("ViaductCapTop", "#a4a8ad", rough=0.75)
    conc_cap_under = mat("ViaductCapUnder", "#777b80", rough=0.83)
    rain_stain = mat("PierRainStain", "#232629", rough=0.88)
    rain_stain_soft = mat("PierRainStainSoft", "#35393d", rough=0.85)
    bearing_pad = mat("BearingPad", "#222426", rough=0.78)
    pipe_pvc = mat("DownspoutPVC", "#9ea4aa", rough=0.42, metal=0.14)
    pipe_hdpe = mat("DrainLeaderDark", "#1f2225", rough=0.50)
    clamp_steel = mat("PipeClampSteel", "#1d2023", rough=0.48, metal=0.62, kind="metal")
    track_bed = mat("TrackSlab", "#646668", rough=0.86)
    steel_rail = mat("TrackRail", "#74787b", rough=0.40, metal=0.72, kind="metal")
    cast_iron = mat("CastIron", "#474340", rough=0.60, metal=0.52, kind="metal")
    drain_pit = mat("DrainPit", "#1e1f20", rough=0.90)

    def safe_x_max(y_hi: float) -> float:
        return 39.6 if y_hi <= 154.01 else 17.6

    def safe_x_min(y_hi: float) -> float:
        return -112.0 if y_hi <= 154.01 else -82.0

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        ya = max(-2.2, min(y0, y1))
        yb = min(181.0, max(y0, y1))
        if yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        xa = max(safe_x_min(yb), min(x0, x1))
        xb = min(safe_x_max(yb), max(x0, x1))
        if xb - xa < 1e-4:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    # -------------------------------------------------------------------------
    # 1. TWO-ZONE SUB-GRADE GROUND SEAL & ROADSIDE LOT APRONS (strictly inside X<=1000, Y>=7000)
    # -------------------------------------------------------------------------
    # Zone 1: ly in [-2.0, 154.0], lx in [-112.0, +39.5]
    box_xy(-112.0, 39.5, -2.0, 154.0, -0.35, -0.006, subgrade)
    # Zone 2: ly in [154.0, 180.5], lx in [-82.0, +17.5]
    box_xy(-82.0, 17.5, 154.0, 180.5, -0.35, -0.006, subgrade)

    # Left (NW) industrial/urban building ground aprons behind left hoarding (lx < -20.6)
    box_xy(-112.0, -20.6, -1.8, 154.0, -0.005, 0.140, lot_apron)
    box_xy(-82.0, -20.6, 154.0, 180.0, -0.005, 0.140, lot_apron)

    # Right (SE) poplar-grove earth & urban lot aprons behind right hoarding (strictly respecting X<=1000 diagonal)
    box_xy(12.0, 21.0, -1.8, 154.0, -0.005, 0.120, grove_earth)
    box_xy(21.0, 39.5, -1.8, 150.0, -0.005, 0.140, lot_apron)
    box_xy(12.5, 17.5, 154.0, 178.0, -0.005, 0.120, grove_earth)

    # -------------------------------------------------------------------------
    # 2. JINGMI RD (G101) OUTBOUND & INBOUND CARRIAGEWAYS (Z = 0.0) & MEDIAN
    # -------------------------------------------------------------------------
    # Outbound NE carriageway: lx in [-5.40, +8.60], ly in [-2.0, 180.5]
    box_xy(-5.40, 8.60, -2.0, 180.5, -0.045, 0.0, asphalt)
    # Inbound SW carriageway: lx in [-19.80, -7.60], ly in [-2.0, 180.5]
    box_xy(-19.80, -7.60, -2.0, 180.5, -0.045, 0.0, asphalt)
    # Far horizon road-end apron
    box_xy(-20.6, 12.0, 178.0, 180.8, 0.0, 0.12, lot_apron)

    # Concrete gutter strips hugging curbs & median
    for gx0, gx1 in ((8.32, 8.60), (-5.40, -5.16), (-7.84, -7.60), (-19.80, -19.52)):
        box_xy(gx0, gx1, -1.8, 178.0, 0.0, 0.0014, gutter_conc)

    # Warm dusty tire-path oxidation bands & asphalt resurfacing patches (matching SYQ_01_axis foreground)
    for ox0, ox1 in ((1.90, 3.30), (5.45, 8.20), (-19.4, -17.7)):
        box_xy(ox0, ox1, -1.5, 165.0, 0.0, 0.0009, asphalt_dust)
    for jx in (-1.70, 1.80, 5.28, -11.25, -14.75):
        box_xy(jx - 0.02, jx + 0.02, -1.5, 170.0, 0.0, 0.0011, asphalt_patch)
    for _ in range(36):
        py = rng.uniform(1.0, 166.0)
        px = rng.choice((rng.uniform(-4.9, 8.1), rng.uniform(-19.2, -8.1)))
        pw = rng.uniform(0.65, 2.2)
        pl = rng.uniform(2.0, 8.5)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, min(176.0, py + pl * 0.5), 0.0, 0.0012, asphalt_patch)

    # Wheel-track wear ribbons along outbound & inbound lanes
    for lane_c in (-3.50, 0.0, 3.50, 6.75, -9.45, -13.05, -16.20):
        for w_off in (-0.84, 0.84):
            if abs(lane_c) > 6.0 and abs(w_off) > 0.8:
                continue
            for y_start in (0.5, 58.0, 116.0):
                cx = lane_c + w_off + wear_rng.uniform(-0.05, 0.05)
                verts = []
                n_s = 16
                for j in range(n_s):
                    hw = wear_rng.uniform(0.12, 0.22) if 0 < j < n_s - 1 else 0.03
                    cx += wear_rng.uniform(-0.03, 0.03)
                    cy = min(176.0, y_start + j * 3.1 + wear_rng.uniform(-0.35, 0.35))
                    verts.extend(((cx - hw, cy, 0.0019), (cx + hw, cy, 0.0019)))
                faces = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_s - 1)]
                root.mesh(verts, faces, asphalt_wear)

    # Irregular tar repair seams
    for px, py, dx, dy, steps in (
        (-2.4, 5.0, 0.03, 0.85, 22),
        (1.6, 8.0, -0.02, 0.90, 24),
        (3.8, 18.0, 0.35, 0.04, 11),
        (-0.8, 34.0, 0.03, 0.88, 20),
        (-10.6, 12.0, 0.03, 0.92, 22),
    ):
        for _ in range(steps):
            qx = px + dx + wear_rng.uniform(-0.04, 0.04)
            qy = min(174.0, py + dy + wear_rng.uniform(-0.05, 0.05))
            root.beam((px, py, 0.0024), (qx, qy, 0.0024), wear_rng.uniform(0.015, 0.030), 0.0015, tar_seam)
            px, py = qx, qy

    # Roadway paint markings (SYQ_01_axis: crisp solid median/outer white lines + dashed lane dividers)
    for solid_x in (-5.14, 5.25, -7.86, -17.55):
        box_xy(solid_x - 0.08, solid_x + 0.08, -1.8, 177.0, 0.0, 0.0034, paint_white)
    for dash_x in (-1.75, 1.75, -11.30, -14.80):
        y_d = 0.0
        while y_d + 4.0 <= 176.0:
            box_xy(dash_x - 0.075, dash_x + 0.075, y_d, y_d + 4.0, 0.0, 0.0034, paint_white)
            y_d += 10.0

    # Manholes & right/left curb storm drains
    for mx, my in ((6.85, 15.5), (2.2, 47.0), (-3.1, 82.0), (6.95, 96.0), (-12.5, 29.0), (-16.0, 74.0)):
        root.cylinder((mx, my, 0.0), (mx, my, 0.007), 0.40, subgrade, segments=20)
        root.cylinder((mx, my, 0.003), (mx, my, 0.011), 0.36, cast_iron, segments=20)
    for dy_s in range(8, 172, 22):
        for sx in (8.43, -19.63):
            box_xy(sx - 0.15, sx + 0.15, dy_s - 0.35, dy_s + 0.35, -0.025, 0.004, drain_pit)
            for k in range(8):
                by = dy_s - 0.245 + k * 0.07
                box_xy(sx - 0.14, sx + 0.14, by - 0.012, by + 0.012, 0.004, 0.010, cast_iron)

    # Central raised concrete median planter: lx in [-7.60, -5.40], Z = 0.0 .. 0.38
    y_m = -1.8
    m_i = 0
    while y_m < 177.9:
        yn = min(178.0, y_m + 1.50)
        cm = curb_conc if m_i % 2 == 0 else curb_conc_alt
        # Battered/stepped concrete barrier curbs on East (-5.40) & West (-7.60) faces of median
        box_xy(-5.74, -5.40, y_m + 0.006, yn - 0.006, -0.01, 0.22, cm)
        box_xy(-5.74, -5.45, y_m + 0.006, yn - 0.006, 0.22, 0.38, cm)
        box_xy(-7.60, -7.26, y_m + 0.006, yn - 0.006, -0.01, 0.22, cm)
        box_xy(-7.55, -7.26, y_m + 0.006, yn - 0.006, 0.22, 0.38, cm)
        y_m = yn
        m_i += 1
    # Median soil bed + winter teal-green dust-control mesh patches (visible in SYQ_01_axis bottom-left!)
    box_xy(-7.26, -5.74, -1.8, 178.0, 0.0, 0.33, median_soil)
    for k_mesh in range(28):
        ym0 = -1.0 + k_mesh * 6.2
        ym1 = min(177.5, ym0 + rng.uniform(3.4, 5.5))
        box_xy(-7.22, -5.78, ym0, ym1, 0.33, 0.342, median_mesh)

    # Right & Left roadside curbs (Z = 0.15) & narrow paved sidewalks
    y_s = -1.8
    s_i = 0
    while y_s < 175.9:
        yn = min(176.0, y_s + 1.50)
        cm = curb_conc if s_i % 2 == 0 else curb_conc_alt
        # Right curb at lx = +8.60 & paved sidewalk apron out to right hoarding x_h(y) + 0.35
        box_xy(8.60, 8.86, y_s + 0.005, yn - 0.005, -0.01, 0.154, cm)
        xh_mid = _x_viaduct(0.5 * (y_s + yn)) - 2.65
        box_xy(8.865, min(safe_x_max(yn), xh_mid + 0.35), y_s + 0.006, yn - 0.006, -0.01, 0.150, sw_pavers[s_i % 3])
        # Left curb at lx = -19.80 & narrow apron to left hoarding (-20.6)
        box_xy(-20.06, -19.80, y_s + 0.005, yn - 0.005, -0.01, 0.154, cm)
        box_xy(-20.85, -20.065, y_s + 0.006, yn - 0.006, -0.01, 0.150, sw_pavers[(s_i + 1) % 3])
        y_s = yn
        s_i += 1

    # Continuous unbroken yellow tactile paving strip along right sidewalk where width permits (ly in [45.0, 175.0])
    box_xy(9.18, 9.52, -1.5, 175.5, 0.145, 0.154, tactile_yellow)

    # -------------------------------------------------------------------------
    # 3. CONTINUOUS GREEN CORRUGATED CONSTRUCTION HOARDING (绿色围挡沿桥墩连续延伸)
    #    Right side: x_h(y) = x_v(y) - 2.65; Left side: lx = -20.60
    # -------------------------------------------------------------------------
    oct_angles = [math.pi * (0.125 + 0.25 * k) for k in range(8)]

    def add_octagon_plaque(
        cx: float,
        cy: float,
        cz: float,
        nx: float,
        ny: float,
        tx: float,
        ty: float,
        is_red: bool = False,
    ) -> None:
        # Regular 8-sided civic slogan plaque facing road normal (nx, ny)
        for rad, off_n, p_mat in (
            (0.55, 0.010, plaque_border),
            (0.51, 0.014, plaque_red if is_red else plaque_white),
        ):
            pts = [
                (
                    cx + nx * off_n + tx * (math.cos(a) * rad),
                    cy + ny * off_n + ty * (math.cos(a) * rad),
                    cz + math.sin(a) * rad,
                )
                for a in oct_angles
            ]
            root.poly3d(pts, p_mat)
        if not is_red:
            # Lower green park/cityscape motif inside bottom of white octagon (matching SYQ_01_closeup)
            g_pts = [
                (cx + nx * 0.017 + tx * u, cy + ny * 0.017 + ty * u, cz + w)
                for u, w in ((-0.41, -0.18), (0.41, -0.18), (0.36, -0.34), (0.19, -0.45), (-0.19, -0.45), (-0.36, -0.34))
            ]
            root.poly3d(g_pts, plaque_green)
            # Crisp civic slogan horizontal header & text bars
            for bar_w, bar_z, bar_h, b_mat in (
                (0.18, 0.30, 0.055, plaque_red),
                (0.62, 0.11, 0.055, plaque_teal),
                (0.52, -0.02, 0.042, plaque_teal),
            ):
                hw, hh = bar_w * 0.5, bar_h * 0.5
                q_pts = [
                    (cx + nx * 0.018 - tx * hw, cy + ny * 0.018 - ty * hw, cz + bar_z - hh),
                    (cx + nx * 0.018 + tx * hw, cy + ny * 0.018 + ty * hw, cz + bar_z - hh),
                    (cx + nx * 0.018 + tx * hw, cy + ny * 0.018 + ty * hw, cz + bar_z + hh),
                    (cx + nx * 0.018 - tx * hw, cy + ny * 0.018 - ty * hw, cz + bar_z + hh),
                ]
                root.poly3d(q_pts, b_mat)
        else:
            # White inner text bar on left-side coral-red civic octagon
            for bar_w, bar_z in ((0.56, 0.08), (0.42, -0.08)):
                hw, hh = bar_w * 0.5, 0.048
                q_pts = [
                    (cx + nx * 0.018 - tx * hw, cy + ny * 0.018 - ty * hw, cz + bar_z - hh),
                    (cx + nx * 0.018 + tx * hw, cy + ny * 0.018 + ty * hw, cz + bar_z - hh),
                    (cx + nx * 0.018 + tx * hw, cy + ny * 0.018 + ty * hw, cz + bar_z + hh),
                    (cx + nx * 0.018 - tx * hw, cy + ny * 0.018 - ty * hw, cz + bar_z + hh),
                ]
                root.poly3d(q_pts, plaque_white)

    def build_hoarding_bay(
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        face_sign: float,
        bay_idx: int,
        allow_red: bool = False,
    ) -> None:
        # face_sign = -1.0 when road-facing normal points toward -X (right hoarding); +1.0 for left hoarding
        dx, dy = x1 - x0, y1 - y0
        blen = math.hypot(dx, dy)
        if blen < 0.2:
            return
        tx, ty = dx / blen, dy / blen
        # Road-facing unit normal
        nx, ny = (ty * face_sign, -tx * face_sign)  # for tx=0,ty=1: face_sign=-1 -> nx=-1,ny=0 (-X road)
        yaw = math.atan2(dy, dx)
        mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)

        # Upper dark-green hoarding wall panel (Z = 0.54 .. 2.60, thickness 0.07 m) + top coping trim
        g_mat = hoard_greens[bay_idx % len(hoard_greens)]
        root.box((mx - nx * 0.035, my - ny * 0.035, 1.57), (blen - 0.02, 0.07, 2.06), g_mat, local_yaw=yaw)
        root.box((mx - nx * 0.035, my - ny * 0.035, 2.62), (blen, 0.11, 0.05), hoard_trim, local_yaw=yaw)
        # Vertical post seam strip & rear galvanized steel post/girts
        root.box((x0 - nx * 0.035, y0 - ny * 0.035, 1.39), (0.07, 0.09, 2.48), hoard_trim, local_yaw=yaw)
        root.box((x0 - nx * 0.11, y0 - ny * 0.11, 1.38), (0.08, 0.08, 2.46), hoard_steel, local_yaw=yaw)

        # Base skirt backing (Z = 0.15 .. 0.54) + 3D 45-degree yellow-and-black diagonal hazard chevron slats!
        root.box((mx - nx * 0.04, my - ny * 0.04, 0.345), (blen, 0.08, 0.39), haz_black, local_yaw=yaw)
        stripe_w = 0.17
        shear = 0.26
        n_st = int(blen / stripe_w) + 2
        for k in range(-1, n_st):
            if k % 2 != 0:
                continue  # black backing shows between yellow diagonal chevrons -> zero coplanar overlap!
            s_bot0 = max(0.0, min(blen, k * stripe_w))
            s_bot1 = max(0.0, min(blen, (k + 1) * stripe_w))
            s_top0 = max(0.0, min(blen, k * stripe_w - shear))
            s_top1 = max(0.0, min(blen, (k + 1) * stripe_w - shear))
            if (s_bot1 - s_bot0) < 0.015 and (s_top1 - s_top0) < 0.015:
                continue
            pts = []
            for s_v, z_v in ((s_bot0, 0.155), (s_bot1, 0.155), (s_top1, 0.535), (s_top0, 0.535)):
                px = x0 + tx * s_v + nx * 0.008
                py = y0 + ty * s_v + ny * 0.008
                if not pts or math.hypot(px - pts[-1][0], py - pts[-1][1]) > 1e-4 or abs(z_v - pts[-1][2]) > 1e-4:
                    pts.append((px, py, z_v))
            if len(pts) >= 3:
                if face_sign < 0:
                    root.poly3d(pts, haz_yellow)
                else:
                    root.poly3d(list(reversed(pts)), haz_yellow)

        # Octagonal civic slogan plaque centered on bay (Z = 1.54)
        if blen >= 2.6:
            tx_p, ty_p = (-tx, -ty) if face_sign < 0 else (tx, ty)
            is_red_p = allow_red and (bay_idx % 3 == 1)
            add_octagon_plaque(mx, my, 1.54, nx, ny, tx_p, ty_p, is_red=is_red_p)

    # Right curving construction hoarding: x_h(y) = x_v(y) - 2.65, ly in [-1.5, 175.5]
    # Note: at ly=175.5, x_h(175.5) = 16.12 - 2.65 = 13.47 <= +18.0 (strictly inside Zone 2 safe box!)
    y_h = -1.5
    b_idx = 0
    while y_h < 175.4:
        yn = min(175.5, y_h + 4.10)
        build_hoarding_bay(_x_viaduct(y_h) - 2.65, y_h, _x_viaduct(yn) - 2.65, yn, face_sign=-1.0, bay_idx=b_idx, allow_red=False)
        y_h = yn
        b_idx += 1

    # Left continuous green construction hoarding: lx = -20.60, ly in [-1.5, 165.0]
    y_h = -1.5
    b_idx = 0
    while y_h < 164.9:
        yn = min(165.0, y_h + 4.30)
        build_hoarding_bay(-20.60, y_h, -20.60, yn, face_sign=1.0, bay_idx=b_idx, allow_red=True)
        y_h = yn
        b_idx += 1

    # -------------------------------------------------------------------------
    # 4. SIGNATURE CURVING AIRPORT EXPRESS CONCRETE VIADUCT (ly in [-2.0, +174.0])
    #    Trapezoidal box-girder soffit, T-shaped pier caps, rain stains & downspouts
    # -------------------------------------------------------------------------
    # Cross-section profile (u perpendicular to curve, z elevation) traced CCW looking +Y:
    # Flat bottom soffit width = 4.20 m (u in [-2.10, +2.10]) at Z = 7.68 m;
    # Outward-sloping side webs to (u = +/-3.28, Z = 9.08);
    # Cantilever wing underside to (u = +/-3.90, Z = 9.16), fascia + recessed shadow reveal + parapet rail Z = 10.35.
    girder_ring = (
        (-2.10, 7.68),   # 0: left soffit corner
        (2.10, 7.68),    # 1: right soffit corner
        (3.28, 9.08),    # 2: right web top
        (3.90, 9.16),    # 3: right wing drip toe
        (3.90, 9.42),    # 4: right slab fascia top
        (3.83, 9.46),    # 5: right recessed shadow groove inner
        (3.88, 9.52),    # 6: right parapet base
        (3.88, 10.23),   # 7: right parapet upper
        (3.94, 10.26),   # 8: right coping lip outer
        (3.94, 10.36),   # 9: right coping top outer
        (3.64, 10.36),   # 10: right coping top inner
        (3.64, 9.36),    # 11: right inner deck wall
        (-3.64, 9.36),   # 12: left inner deck wall
        (-3.64, 10.36),  # 13: left coping top inner
        (-3.94, 10.36),  # 14: left coping top outer
        (-3.94, 10.26),  # 15: left coping lip outer
        (-3.88, 10.23),  # 16: left parapet upper
        (-3.88, 9.52),   # 17: left parapet base
        (-3.83, 9.46),   # 18: left recessed shadow groove inner
        (-3.90, 9.42),   # 19: left slab fascia top
        (-3.90, 9.16),   # 20: left wing drip toe
        (-3.28, 9.08),   # 21: left web top
    )
    edge_mats = (
        conc_soffit,  # 0->1 bottom soffit
        conc_web,     # 1->2 right sloped web
        conc_soffit,  # 2->3 right wing underside
        conc_bright,  # 3->4 right slab fascia
        conc_groove,  # 4->5 groove lower
        conc_groove,  # 5->6 groove upper
        conc_web,     # 6->7 right parapet face
        conc_bright,  # 7->8 coping soffit
        conc_bright,  # 8->9 coping outer face
        conc_bright,  # 9->10 coping top
        conc_web,     # 10->11 inner parapet
        track_bed,    # 11->12 upper track deck
        conc_web,     # 12->13 left inner parapet
        conc_bright,  # 13->14 left coping top
        conc_bright,  # 14->15 left coping outer face
        conc_bright,  # 15->16 left coping soffit
        conc_web,     # 16->17 left parapet face
        conc_groove,  # 17->18 left groove upper
        conc_groove,  # 18->19 left groove lower
        conc_bright,  # 19->20 left slab fascia
        conc_soffit,  # 20->21 left wing underside
        conc_web,     # 21->0 left sloped web
    )
    n_gr = len(girder_ring)

    def viaduct_frame(yv: float) -> tuple[float, float, float, float]:
        xv = _x_viaduct(yv)
        d = _dx_viaduct(yv)
        inv = 1.0 / math.hypot(1.0, d)
        # Tangent along +Y curve = (d*inv, 1*inv); perpendicular right (+X) normal = (1*inv, -d*inv)
        return xv, yv, inv, -d * inv

    y_stations = [round(-2.0 + k * 4.0, 3) for k in range(45)]  # -2.0 .. +174.0
    g_verts = []
    for ys_v in y_stations:
        xv, yv, nx, ny = viaduct_frame(ys_v)
        for u_off, z_off in girder_ring:
            g_verts.append((xv + nx * u_off, yv + ny * u_off, z_off))

    g_faces = []
    g_mats = []
    for s_k in range(len(y_stations) - 1):
        base_a = s_k * n_gr
        base_b = (s_k + 1) * n_gr
        for e_i in range(n_gr):
            e_j = (e_i + 1) % n_gr
            g_faces.append((base_a + e_i, base_a + e_j, base_b + e_j, base_b + e_i))
            # Subtle weathering/expansion seam band near pier stations
            ym_seg = 0.5 * (y_stations[s_k] + y_stations[s_k + 1])
            near_pier = any(abs(ym_seg - py_st) < 2.2 for py_st in (14.0, 38.0, 62.0, 86.0, 110.0, 134.0, 158.0))
            if near_pier and e_i in (0, 1, 21):
                g_mats.append(rain_stain_soft if e_i != 0 else conc_groove)
            else:
                g_mats.append(edge_mats[e_i])
    root.mesh(g_verts, g_faces, g_mats)

    # Track rails atop viaduct deck (u = -1.75, -0.35, +0.35, +1.75 at Z = 9.44)
    for s_k in range(len(y_stations) - 1):
        x0, y0, nx0, ny0 = viaduct_frame(y_stations[s_k])
        x1, y1, nx1, ny1 = viaduct_frame(y_stations[s_k + 1])
        for ru in (-1.75, -0.35, 0.35, 1.75):
            root.beam((x0 + nx0 * ru, y0 + ny0 * ru, 9.44), (x1 + nx1 * ru, y1 + ny1 * ru, 9.44), 0.08, 0.12, steel_rail)

    # -------------------------------------------------------------------------
    # 5. PIERS, T-SHAPED PIER CAPS (T 形盖梁), RAIN STAINS & SIDE DOWNSPOUTS (侧面落水管)
    # -------------------------------------------------------------------------
    pier_stations = (14.0, 38.0, 62.0, 86.0, 110.0, 134.0, 158.0)
    for py_st in pier_stations:
        xv, yv, nx, ny = viaduct_frame(py_st)
        d_sl = _dx_viaduct(py_st)
        p_yaw = -math.atan(d_sl)
        ps = root.child((xv, yv, 0.0), delta_yaw=p_yaw)

        # Concrete footing plinth at ground
        ps.box((0.0, 0.0, 0.16), (2.35, 1.65, 0.32), conc_soffit)

        # Round-ended / chamfered oblong concrete pier column shaft (2.04 m x 1.36 m, Z = 0.25 .. 6.22)
        col_ring = []
        r_end = 0.68
        u_flat = 1.02 - r_end  # 0.34 m half-flat + 0.68 m semicircular ends -> total width 2.04 m, depth 1.36 m
        for k in range(7):
            ang = -0.5 * math.pi + math.pi * k / 6.0
            col_ring.append((u_flat + math.cos(ang) * r_end, math.sin(ang) * r_end))
        for k in range(7):
            ang = 0.5 * math.pi + math.pi * k / 6.0
            col_ring.append((-u_flat + math.cos(ang) * r_end, math.sin(ang) * r_end))
        nc = len(col_ring)
        c_verts = [(u, v, 0.25) for u, v in col_ring] + [(u, v, 6.22) for u, v in col_ring]
        c_faces = [(i, (i + 1) % nc, nc + (i + 1) % nc, nc + i) for i in range(nc)]
        c_mats = [rain_stain_soft if i in (2, 5, 9, 12) else conc_pier for i in range(nc)]
        ps.mesh(c_verts, c_faces, c_mats, smooth=True)

        # Vertical rainwater black stain streaks on pier column shaft (SYQ_01_closeup signature detail!)
        for su, sv, sw, sh, sm, sy_w in (
            (-0.46, -0.686, 0.28, 3.9, rain_stain, 0.016),
            (-0.10, -0.687, 0.34, 4.6, rain_stain_soft, 0.016),
            (0.28, -0.686, 0.24, 3.7, rain_stain, 0.016),
            (-1.025, -0.18, 0.018, 4.3, rain_stain, 0.26),
            (-0.96, -0.44, 0.16, 4.1, rain_stain_soft, 0.16),
            (0.22, 0.686, 0.28, 3.9, rain_stain_soft, 0.016),
        ):
            ps.box((su, sv, 6.22 - sh * 0.5), (sw, sy_w, sh), sm)

        # Flared 2-slope chamfered T-shaped pier cap (T 形盖梁, Z = 6.22 .. 7.60):
        # Level A (Z = 6.22): neck matching shaft (-1.08..+1.08, -0.80..+0.80)
        # Level B (Z = 7.26): wide outer cantilever knuckle (-2.94..+2.94, -0.90..+0.90) -> width 5.88 m!
        # Level C (Z = 7.60): inward-beveled upper seat (-2.60..+2.60, -0.86..+0.86)
        def rect_ring(hu: float, hv: float, z_val: float) -> list[tuple[float, float, float]]:
            return [(-hu, -hv, z_val), (hu, -hv, z_val), (hu, hv, z_val), (-hu, hv, z_val)]

        cap_v = rect_ring(1.08, 0.80, 6.22) + rect_ring(2.94, 0.90, 7.26) + rect_ring(2.60, 0.86, 7.60)
        cap_f = [
            (3, 2, 1, 0),    # bottom collar
            (8, 9, 10, 11),  # top seat
            # Lower flared soffit & front/back cheeks (Z = 6.22 -> 7.26)
            (0, 1, 5, 4),    # SW front cheek
            (1, 2, 6, 5),    # SE right flared cantilever soffit
            (2, 3, 7, 6),    # NE back cheek
            (3, 0, 4, 7),    # NW left flared cantilever soffit
            # Upper inward-tilted bevel faces (Z = 7.26 -> 7.60)
            (4, 5, 9, 8),    # SW upper bevel
            (5, 6, 10, 9),   # SE right ear upper bevel
            (6, 7, 11, 10),  # NE upper bevel
            (7, 4, 8, 11),   # NW left ear upper bevel
        ]
        cap_m = [
            conc_cap_under,
            conc_cap_top,
            conc_pier,
            conc_cap_under,
            conc_pier,
            conc_cap_under,
            conc_cap_top,
            conc_bright,
            conc_cap_top,
            conc_bright,
        ]
        ps.mesh(cap_v, cap_f, cap_m)

        # Rainwater black drip streaks running down T-cap sloped underside, SW front cheek & box-girder web (SYQ_01_closeup!)
        for u_st, v_st, w_st, m_st in (
            (-2.62, -0.58, 0.28, rain_stain),
            (-2.35, -0.18, 0.34, rain_stain_soft),
            (-2.55, 0.26, 0.26, rain_stain),
            (-2.15, -0.82, 0.24, rain_stain),
        ):
            ps.beam((u_st, v_st, 7.12), (-1.06, v_st * 0.92, 6.22), w_st, 0.022, m_st)
        for u_st, m_st in ((-1.85, rain_stain), (-1.15, rain_stain_soft), (-0.48, rain_stain), (0.38, rain_stain_soft), (1.35, rain_stain)):
            ps.beam((u_st * 1.18, -0.896, 7.25), (u_st * 0.72, -0.806, 6.23), 0.26, 0.020, m_st)
        # Web drip stain streaks above pier cap on NW sloped box-girder web
        for wy_off, w_st, m_st in ((-0.52, 0.24, rain_stain), (0.08, 0.30, rain_stain_soft), (0.62, 0.18, rain_stain)):
            ps.beam((-3.26, wy_off, 9.05), (-2.12, wy_off, 7.70), w_st, 0.018, m_st)

        # Recessed elastomeric bridge bearing plinths between T-cap top (Z=7.60) and box-girder soffit (Z=7.68)
        for bu in (-1.42, 1.42):
            for bv in (-0.42, 0.42):
                ps.box((bu, bv, 7.64), (0.58, 0.48, 0.085), bearing_pad)

        # SIGNATURE SIDE DRAINAGE DOWNSPOUTS (侧面落水管) hugging T-cap & pier column shaft (SYQ_01_closeup!)
        # 1) Main cool-grey PVC vertical drainage downspout on SW front-left cheek & pier shaft (high contrast clamps)
        ds_u = -0.24
        ds_pts = (
            (ds_u, -0.80, 8.05),  # deck scupper outlet inside girder soffit
            (ds_u, -0.95, 7.26),  # hugs SW cheek knuckle of T-cap
            (ds_u, -0.84, 6.22),  # bends cleanly onto pier neck
            (ds_u, -0.75, 5.95),  # hugs pier column shaft face
            (ds_u, -0.75, 0.25),  # runs straight down behind green hoarding to drain boot
        )
        for p_a, p_b in zip(ds_pts, ds_pts[1:]):
            ps.cylinder(p_a, p_b, 0.084, pipe_pvc, segments=12)
        # Elbow collars & dark charcoal steel omega pipe-clamp brackets bolted into concrete
        for cz_b, vy_b in ((7.26, -0.92), (6.24, -0.82), (5.35, -0.72), (4.40, -0.72), (3.45, -0.72), (2.50, -0.72)):
            ps.cylinder((ds_u, vy_b - 0.03, cz_b - 0.035), (ds_u, vy_b - 0.03, cz_b + 0.035), 0.105, clamp_steel, segments=10)
            ps.box((ds_u, vy_b + 0.04, cz_b), (0.26, 0.09, 0.052), clamp_steel)

        # 2) Outer-left dark HDPE deck scupper leader descending sloped box-girder web onto left T-cap ear (SYQ_01_closeup top-center!)
        wl_pts = (
            (-3.35, -0.52, 9.14),  # emerges under left cantilever wing drip line
            (-2.34, -0.52, 7.56),  # runs down inclined left box-girder web into T-cap top bevel
            (-2.86, -0.52, 7.22),  # turns around left T-cap knuckle
            (-1.08, -0.52, 6.18),  # hugs left T-cap soffit slope to column shaft
            (-1.08, -0.44, 0.25),  # vertical drop down NW nose of pier shaft
        )
        for p_a, p_b in zip(wl_pts, wl_pts[1:]):
            ps.cylinder(p_a, p_b, 0.070, pipe_hdpe, segments=10)
        for cz_l in (5.25, 4.10, 2.95):
            ps.box((-1.05, -0.44, cz_l), (0.12, 0.22, 0.050), clamp_steel)
