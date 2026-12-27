"""Siyuanqiao Multi-Level Interchange & North 4th Ring Rd East (IKEA Frontage).

Local coordinate frame (near-border X<=0 lock declared by lead):
  origin = (-135.0, 7191.0, 0.0), rotation_deg = -42.0
  +X = SE along North 4th Ring Rd toward Siyuanqiao overpass; +Y = NE across road toward IKEA
  Safe local bounds: lx in [-150.0, +94.0], ly in [-30.0, +82.0] (max wx <= -10.2 <= 0)
  Roadway datum Z = 0.0; sidewalks Z = 0.15; separator islands Z = 0.18..0.22.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal clamp margin inside lead's safe box [-150, +94] x [-30, +82]
_LX_MIN, _LX_MAX = -146.0, 91.2
_LY_MIN, _LY_MAX = -27.5, 79.8


def build_street(ir, root) -> None:
    rng = Random(20401)
    wear_rng = Random(20402)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"SYQ_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Roadway, islands & ground materials
    asphalt = mat("AsphaltMain", "#545557", rough=0.83, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#48494b", rough=0.79, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#62605c", rough=0.87, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#414244", rough=0.71, kind="asphalt")
    tar_seam = mat("TarSeam", "#2a2a29", rough=0.55)
    gutter_conc = mat("GutterConc", "#7b7872", rough=0.83)
    subgrade = mat("Subgrade", "#44413c", rough=0.92)
    lot_apron = mat("LotApron", "#73706a", rough=0.86)
    tree_earth = mat("TreeBeltEarth", "#575044", rough=0.90)
    winter_turf = mat("WinterTurf", "#5e5a46", rough=0.89)

    # Concrete islands, curbs, sidewalks & markings
    island_top = mat("IslandConcTop", "#a39f96", rough=0.76)
    island_alt = mat("IslandConcAlt", "#98948b", rough=0.78)
    curb_conc = mat("CurbConc", "#928e86", rough=0.77)
    curb_conc_alt = mat("CurbConcAlt", "#858179", rough=0.80)
    sw_pavers = [
        mat("Sidewalk0", "#95918a", rough=0.80),
        mat("Sidewalk1", "#8b8780", rough=0.82),
        mat("Sidewalk2", "#9e9a93", rough=0.79),
    ]
    paint_white = mat("PaintWhite", "#dfdcd1", rough=0.63, kind="paint")
    paint_faded = mat("PaintFaded", "#bdbab0", rough=0.70, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.64, kind="paint")

    # Guardrails (central galvanized W-beam + NE white modular rail + bright white ramp rail)
    galv_wbeam = mat("GalvWBeam", "#95999d", rough=0.42, metal=0.64, kind="metal")
    galv_post = mat("GalvPost", "#767b7f", rough=0.48, metal=0.60, kind="metal")
    white_rail = mat("WhiteGuardrail", "#e5e8ea", rough=0.36, metal=0.16, kind="paint")
    ramp_rail_white = mat("RampRailWhite", "#eff2f4", rough=0.33, metal=0.14, kind="paint")

    # Multi-level concrete interchange bridges, soffits, piers & crash barriers
    br_soffit = mat("BridgeSoffit", "#5d6165", rough=0.84)
    br_web = mat("BridgeWeb", "#7f8387", rough=0.78)
    br_fascia = mat("BridgeFascia", "#9aa0a5", rough=0.74)
    br_groove = mat("BridgeGroove", "#3d4145", rough=0.86)
    br_pier = mat("BridgePier", "#868a8e", rough=0.79)
    br_cap = mat("BridgePierCap", "#75797d", rough=0.81)
    br_rain = mat("BridgeRainStain", "#3b3f43", rough=0.86)
    br_rail_dark = mat("BridgeTopRail", "#4c5156", rough=0.44, metal=0.58, kind="metal")
    ramp_conc = mat("AccessRampConc", "#afb3b6", rough=0.74)
    cast_iron = mat("CastIron", "#46423f", rough=0.60, metal=0.52, kind="metal")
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
    # 1. CONTINUOUS SUB-GRADE SEAL & PERIPHERAL LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, subgrade)

    # IKEA & NE commercial parcel plinth apron (ly in [50.5, 79.8], Z = 0.140)
    box_xy(-145.5, 91.0, 50.5, 79.8, -0.005, 0.140, lot_apron)
    # NE landscaped winter tree-belt ground bed (ly in [44.2, 50.5], Z = 0.150)
    box_xy(-145.5, 91.0, 44.2, 50.5, -0.005, 0.150, tree_earth)
    for k_t in range(18):
        tx0 = -135.0 + k_t * 12.5
        box_xy(tx0, min(90.5, tx0 + 9.5), 44.6, 50.1, 0.150, 0.156, winter_turf)
    # SW urban flank lot apron (ly in [-27.5, -11.5], Z = 0.140)
    box_xy(-145.5, 91.0, -27.5, -11.5, -0.005, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. NORTH 4TH RING RD EAST MULTI-CARRIAGEWAY ASPHALT CROSS-SECTION (Z = 0.0)
    # -------------------------------------------------------------------------
    # 4 parallel asphalt carriageways along X (lx in [-145.5, +91.0]):
    # (1) SW auxiliary road: ly in [-5.5, +4.2]
    # (2) SE-bound main ring road: ly in [+6.6, +18.2]
    # (3) NW-bound main ring road: ly in [+20.4, +31.8]
    # (4) NE auxiliary service road (IKEA frontage): ly in [+33.6, +41.5]
    for cy0, cy1 in ((-5.50, 4.20), (6.60, 18.20), (20.40, 31.80), (33.60, 41.50)):
        box_xy(-145.5, 91.0, cy0, cy1, -0.045, 0.0, asphalt)

    # Under-bridge cross-road & interchange merge aprons beyond lx = +54.0 (Z = 0.001)
    box_xy(54.0, 74.0, -26.5, 79.0, -0.04, -0.001, asphalt_patch)

    # Concrete gutter strips along island & sidewalk edges
    for gy in (-5.36, 4.06, 6.74, 18.06, 20.54, 31.66, 33.74, 41.36):
        box_xy(-145.0, 90.5, gy - 0.13, gy + 0.13, 0.0, 0.0014, gutter_conc)

    # Dusty shoulder bands & non-uniform asphalt repair patches
    for dy0, dy1 in ((-5.25, -4.40), (3.35, 4.05), (6.75, 7.45), (40.5, 41.35)):
        box_xy(-140.0, 90.0, dy0, dy1, 0.0, 0.0009, asphalt_dust)
    for _ in range(44):
        px = rng.uniform(-132.0, 86.0)
        py = rng.choice((rng.uniform(-4.8, 3.6), rng.uniform(7.2, 17.6), rng.uniform(21.0, 31.2), rng.uniform(34.2, 40.8)))
        pw = rng.uniform(2.4, 9.2)
        pl = rng.uniform(0.65, 2.2)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0012, asphalt_patch)

    # Longitudinal wheel-track wear strips across all carriageways
    lane_centers = (-3.1, 1.6, 8.6, 12.3, 16.0, 22.5, 26.1, 29.7, 35.6, 39.4)
    for lc in lane_centers:
        for w_off in (-0.82, 0.82):
            for x_start in (-118.0, -48.0, 8.0):
                cy = lc + w_off + wear_rng.uniform(-0.05, 0.05)
                verts = []
                n_s = 17
                for j in range(n_s):
                    hw = wear_rng.uniform(0.13, 0.23) if 0 < j < n_s - 1 else 0.03
                    cy += wear_rng.uniform(-0.03, 0.03)
                    cx = min(90.2, x_start + j * 3.4 + wear_rng.uniform(-0.4, 0.4))
                    verts.extend(((cx, cy - hw, 0.0019), (cx, cy + hw, 0.0019)))
                faces = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_s - 1)]
                root.mesh(verts, faces, asphalt_wear)

    # Non-uniform tar crack sealant seams in foreground SW auxiliary & main lanes
    for px, py, dx, dy, steps in (
        (-5.5, 0.8, 0.72, 0.04, 18),
        (1.2, -1.6, 0.68, -0.03, 16),
        (4.5, 2.4, 0.05, -0.35, 11),
        (10.0, 9.4, 0.82, 0.03, 20),
        (-12.0, 13.5, 0.85, -0.02, 22),
    ):
        for _ in range(steps):
            qx = min(89.5, px + dx + wear_rng.uniform(-0.05, 0.05))
            qy = py + dy + wear_rng.uniform(-0.04, 0.04)
            root.beam((px, py, 0.0024), (qx, qy, 0.0024), wear_rng.uniform(0.016, 0.032), 0.0015, tar_seam)
            px, py = qx, qy

    # Roadway paint markings (matching SYQ_01_facade foreground faded dashes & expressway lane lines)
    # Solid white carriageway edge lines
    for sy_line in (-5.20, 3.88, 6.90, 17.90, 20.70, 31.50, 33.90, 41.20):
        box_xy(-145.0, 90.5, sy_line - 0.075, sy_line + 0.075, 0.0, 0.0033, paint_white)
    # Foreground SW auxiliary faded dashed divider at ly = -0.65 (visible bottom-left & center-right of SYQ_01_facade!)
    xd = -140.0
    while xd + 3.8 <= 89.5:
        box_xy(xd, xd + 3.8, -0.73, -0.57, 0.0, 0.0033, paint_faded)
        xd += 9.4
    # Main expressway & NE service road dashed lane dividers
    for dy_dash in (10.45, 14.15, 24.30, 27.95, 37.55):
        xd = -142.0 + (2.5 if dy_dash > 20.0 else 0.0)
        while xd + 4.0 <= 89.5:
            box_xy(xd, xd + 4.0, dy_dash - 0.075, dy_dash + 0.075, 0.0, 0.0034, paint_white)
            xd += 10.0

    # Foreground manhole (lx=+3.65, ly=+1.95) & storm drain grate (lx=-2.85, ly=+4.02) matching SYQ_01_facade!
    for mx, my in ((3.65, 1.95), (19.5, -1.8), (-16.0, 1.4), (14.2, 11.8), (38.0, 36.2)):
        root.cylinder((mx, my, 0.0), (mx, my, 0.006), 0.40, subgrade, segments=22)
        root.cylinder((mx, my, 0.003), (mx, my, 0.011), 0.36, cast_iron, segments=22)
    for sx, sy in ((-2.85, 4.02), (16.5, 4.02), (35.0, 4.02), (-24.0, 4.02), (8.0, -5.32), (28.0, -5.32), (12.0, 41.32), (34.0, 41.32)):
        box_xy(sx - 0.36, sx + 0.36, sy - 0.15, sy + 0.15, -0.025, 0.004, drain_pit)
        for k in range(8):
            bx = sx - 0.245 + k * 0.07
            box_xy(bx - 0.012, bx + 0.012, sy - 0.14, sy + 0.14, 0.004, 0.010, cast_iron)

    # -------------------------------------------------------------------------
    # 3. SEPARATOR ISLANDS, SIDEWALKS, W-BEAM BARRIER & WHITE BEIJING GUARDRAIL
    # -------------------------------------------------------------------------
    # SW concrete main-auxiliary separator island: ly in [+4.20, +6.60], Z = 0.0 .. 0.22 (prominent diagonal in SYQ_01_facade!)
    xc = -145.0
    idx = 0
    while xc < 90.4:
        xn = min(90.5, xc + 0.90)
        cm = curb_conc if idx % 2 == 0 else curb_conc_alt
        im = island_top if (idx // 2) % 2 == 0 else island_alt
        # Chamfered South (4.20) & North (6.60) curb stones + pale concrete island top slabs
        box_xy(xc + 0.005, xn - 0.005, 4.20, 4.46, -0.01, 0.20, cm)
        box_xy(xc + 0.005, xn - 0.005, 4.24, 4.46, 0.20, 0.222, cm)
        box_xy(xc + 0.005, xn - 0.005, 6.34, 6.60, -0.01, 0.20, cm)
        box_xy(xc + 0.005, xn - 0.005, 6.34, 6.56, 0.20, 0.222, cm)
        box_xy(xc + 0.006, xn - 0.006, 4.465, 6.335, -0.01, 0.220, im)
        xc = xn
        idx += 1

    # Central expressway median (ly in [+18.20, +20.40], Z = 0.18) + Double-sided Galvanized Steel W-Beam Crash Barrier
    box_xy(-145.0, 90.5, 18.20, 20.40, -0.01, 0.180, curb_conc_alt)
    box_xy(-145.0, 90.5, 18.46, 20.14, 0.180, 0.186, island_alt)
    # 3D Double-sided corrugated W-beam highway guardrail centered at ly = 19.30 (Z = 0.18 .. 0.78)
    xp = -144.0
    while xp <= 90.0:
        root.box((xp, 19.30, 0.49), (0.09, 0.14, 0.62), galv_post)
        root.box((xp, 19.30, 0.63), (0.11, 0.42, 0.12), galv_post)
        xp += 2.50
    for side_s in (-1.0, 1.0):
        wy = 19.30 + side_s * 0.23
        # Upper & lower rolled W-beam ridges + recessed center valley
        box_xy(-144.5, 90.2, wy - 0.022, wy + 0.022, 0.69, 0.77, galv_wbeam)
        box_xy(-144.5, 90.2, wy - 0.014 * side_s - 0.018, wy - 0.014 * side_s + 0.018, 0.60, 0.69, galv_post)
        box_xy(-144.5, 90.2, wy - 0.022, wy + 0.022, 0.51, 0.60, galv_wbeam)

    # NE main-auxiliary separator island (ly in [+31.80, +33.60], Z = 0.18) + Low White Modular Beijing Guardrail
    xc = -145.0
    while xc < 90.4:
        xn = min(90.5, xc + 1.20)
        cm = curb_conc if idx % 2 == 0 else curb_conc_alt
        box_xy(xc + 0.005, xn - 0.005, 31.80, 32.04, -0.01, 0.182, cm)
        box_xy(xc + 0.005, xn - 0.005, 33.36, 33.60, -0.01, 0.182, cm)
        box_xy(xc + 0.006, xn - 0.006, 32.045, 33.355, -0.01, 0.178, island_top)
        xc = xn
        idx += 1

    # Low white modular guardrail along NE separator island (ly = 32.70, lx in [-8.0, +54.0]) per SYQ_01_facade!
    gx = -8.0
    while gx < 53.9:
        gxn = min(54.0, gx + 2.40)
        root.box((gx, 32.70, 0.21), (0.14, 0.22, 0.06), cast_iron)
        root.box((gx, 32.70, 0.49), (0.06, 0.06, 0.58), white_rail)
        root.cylinder((gx + 0.04, 32.70, 0.28), (gxn - 0.04, 32.70, 0.28), 0.018, white_rail, segments=8)
        root.cylinder((gx + 0.04, 32.70, 0.74), (gxn - 0.04, 32.70, 0.74), 0.022, white_rail, segments=8)
        n_pk = 6
        for pk in range(n_pk):
            px_k = gx + 0.24 + pk * ((gxn - gx - 0.48) / max(1, n_pk - 1))
            root.cylinder((px_k, 32.70, 0.28), (px_k, 32.70, 0.73), 0.014, white_rail, segments=6)
        gx = gxn
    root.box((54.0, 32.70, 0.49), (0.06, 0.06, 0.58), white_rail)

    # SW outer sidewalk (ly in [-11.5, -5.5], Z = 0.15) & NE IKEA-side sidewalk (ly in [41.5, 44.2], Z = 0.15)
    xc = -145.0
    while xc < 90.4:
        xn = min(90.5, xc + 1.50)
        cm = curb_conc if idx % 2 == 0 else curb_conc_alt
        box_xy(xc + 0.005, xn - 0.005, -5.76, -5.50, -0.01, 0.154, cm)
        box_xy(xc + 0.006, xn - 0.006, -11.50, -5.765, -0.01, 0.150, sw_pavers[idx % 3])
        box_xy(xc + 0.005, xn - 0.005, 41.50, 41.76, -0.01, 0.154, cm)
        box_xy(xc + 0.006, xn - 0.006, 41.765, 44.20, -0.01, 0.150, sw_pavers[(idx + 1) % 3])
        xc = xn
        idx += 1

    # Continuous unbroken yellow tactile paving (盲道) on both SW and NE sidewalks
    for ty_c in (-7.20, 42.85):
        box_xy(-144.5, 90.0, ty_c - 0.18, ty_c + 0.18, 0.144, 0.154, tactile_yellow)
        for ry in (-0.10, -0.033, 0.033, 0.10):
            box_xy(-144.4, 89.9, ty_c + ry - 0.013, ty_c + ry + 0.013, 0.154, 0.1575, tactile_yellow)

    # -------------------------------------------------------------------------
    # 4. SIGNATURE #1A: UPPER MAIN SIYUANQIAO OVERPASS BRIDGE (lx in [+55.5, +72.5])
    #    Spans ly in [-26.5, +79.2]; piers strictly on islands (ZERO lane blockage!)
    # -------------------------------------------------------------------------
    # Multi-cell concrete box-girder cross-section (x along ring-road axis, z elevation) extruded along ly:
    # Bottom soffit Z = 7.45 m (x in [57.2, 70.8]); sloped side webs to (56.0, 8.55) & (72.0, 8.55);
    # Cantilever wings to (55.5, 8.65..8.82) & (72.5, 8.65..8.82); precast crash parapets up to Z = 9.60.
    upper_prof = (
        (57.20, 7.45),  # 0: NW soffit edge
        (70.80, 7.45),  # 1: SE soffit edge
        (72.00, 8.55),  # 2: SE web top
        (72.50, 8.64),  # 3: SE wing drip
        (72.50, 8.85),  # 4: SE slab fascia
        (72.42, 8.92),  # 5: SE dark reveal groove
        (72.48, 9.02),  # 6: SE parapet lower
        (72.48, 9.60),  # 7: SE parapet top outer
        (72.16, 9.60),  # 8: SE parapet top inner
        (72.16, 8.80),  # 9: SE deck inner
        (55.84, 8.80),  # 10: NW deck inner
        (55.84, 9.60),  # 11: NW parapet top inner
        (55.52, 9.60),  # 12: NW parapet top outer
        (55.52, 9.02),  # 13: NW parapet lower
        (55.58, 8.92),  # 14: NW dark reveal groove
        (55.50, 8.85),  # 15: NW slab fascia
        (55.50, 8.64),  # 16: NW wing drip
        (56.00, 8.55),  # 17: NW web top
    )
    upper_mats = (
        br_soffit,  # 0->1 soffit
        br_web,     # 1->2 SE web
        br_soffit,  # 2->3 SE wing soffit
        br_fascia,  # 3->4 SE fascia
        br_groove,  # 4->5 groove
        br_groove,  # 5->6 groove
        br_fascia,  # 6->7 SE parapet
        br_fascia,  # 7->8 SE coping
        br_web,     # 8->9 inner wall
        asphalt,    # 9->10 upper roadway deck
        br_web,     # 10->11 inner wall
        br_fascia,  # 11->12 NW coping
        br_fascia,  # 12->13 NW parapet (camera-facing!)
        br_groove,  # 13->14 NW dark shadow reveal
        br_groove,  # 14->15 NW dark shadow reveal
        br_fascia,  # 15->16 NW slab fascia
        br_soffit,  # 16->17 NW wing soffit
        br_web,     # 17->0 NW sloped web
    )
    nu = len(upper_prof)
    u_ys = [round(-26.5 + k * 3.9, 3) for k in range(28)]  # -26.5 .. +78.8
    u_verts = [(px, yv, pz) for yv in u_ys for px, pz in upper_prof]
    u_faces = []
    u_fmats = []
    for k in range(len(u_ys) - 1):
        ba, bb = k * nu, (k + 1) * nu
        for i in range(nu):
            j = (i + 1) % nu
            u_faces.append((ba + i, ba + j, bb + j, bb + i))
            u_fmats.append(upper_mats[i])
    root.mesh(u_verts, u_faces, u_fmats)

    # Precast parapet panel vertical relief joints & dark steel top safety rail on camera-facing NW side (x = 55.50)
    yp_r = -25.0
    while yp_r <= 77.5:
        box_xy(55.47, 55.53, yp_r - 0.03, yp_r + 0.03, 8.85, 9.58, br_groove)
        root.box((55.66, yp_r, 9.72), (0.06, 0.06, 0.25), br_rail_dark)
        yp_r += 2.60
    root.cylinder((55.66, -26.2, 9.83), (55.66, 78.6, 9.83), 0.035, br_rail_dark, segments=8)
    root.cylinder((72.34, -26.2, 9.83), (72.34, 78.6, 9.83), 0.035, br_rail_dark, segments=8)

    # Longitudinal soffit stiffening ribs under upper bridge (visible in underpass perspective!)
    for rx_rib in (59.8, 64.0, 68.2):
        box_xy(rx_rib - 0.24, rx_rib + 0.24, -26.2, 78.6, 7.28, 7.45, br_soffit)

    # Upper Overpass Pier Bents — STRICTLY landed on separator islands & verges (ZERO columns in driving lanes!)
    island_pier_ys = (-8.2, 5.40, 19.30, 32.70, 45.20, 60.50, 75.20)
    for py_b in island_pier_ys:
        # Transverse concrete pier cap beam under soffit (lx in [57.0, 71.0], Z = 6.45 .. 7.42)
        box_xy(57.0, 71.0, py_b - 0.62, py_b + 0.62, 6.48, 7.38, br_cap)
        # Elastomeric bearing pads
        for bx_p in (58.2, 62.0, 66.0, 69.8):
            box_xy(bx_p - 0.34, bx_p + 0.34, py_b - 0.36, py_b + 0.36, 7.38, 7.45, br_groove)
        # Paired cylindrical concrete pier columns (r = 0.56 m -> diameter 1.12 m, fits cleanly inside 1.8..2.4 m islands!)
        for cx_p in (59.2, 64.0, 68.8):
            root.cylinder((cx_p, py_b, 0.15), (cx_p, py_b, 6.50), 0.54, br_pier, segments=16)
            root.cylinder((cx_p, py_b, 0.15), (cx_p, py_b, 0.42), 0.62, curb_conc_alt, segments=16)
            # Subtle rainwater stain collar under pier cap
            root.cylinder((cx_p, py_b, 5.85), (cx_p, py_b, 6.48), 0.546, br_rain, segments=16)

    # -------------------------------------------------------------------------
    # 5. SIGNATURE #1B: INTERMEDIATE SWEEPING CURVED INTERCHANGE RAMP VIADUCT
    #    Grade-separated lower elevation Z_soffit = 3.95 -> 6.30 m (passes under upper bridge!)
    # -------------------------------------------------------------------------
    # Quadratic Bezier centerline from NE ramp approach (30.5, 76.0, Z=3.95) across (58.0, 56.0, Z=5.12) to (87.8, 43.2, Z=6.30)
    p0 = (30.5, 76.0, 3.95)
    p1 = (58.0, 55.5, 5.12)
    p2 = (87.8, 43.2, 6.30)

    def bezier_ramp(t: float) -> tuple[float, float, float, float, float]:
        u = 1.0 - t
        bx = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
        by = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
        bz = u * u * p0[2] + 2.0 * u * t * p1[2] + t * t * p2[2]
        tx = 2.0 * u * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * u * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tl = max(1e-6, math.hypot(tx, ty))
        # Perpendicular horizontal normal (nx, ny)
        return bx, by, bz, -ty / tl, tx / tl

    ramp_ring = (
        (-2.10, 0.00),  # 0: bottom soffit left
        (2.10, 0.00),   # 1: bottom soffit right
        (3.15, 0.92),   # 2: sloped web right
        (3.55, 0.98),   # 3: wing drip right
        (3.55, 1.56),   # 4: crash parapet outer right
        (3.26, 1.56),   # 5: crash parapet inner right
        (3.26, 1.02),   # 6: ramp roadway right
        (-3.26, 1.02),  # 7: ramp roadway left
        (-3.26, 1.56),  # 8: crash parapet inner left
        (-3.55, 1.56),  # 9: crash parapet outer left
        (-3.55, 0.98),  # 10: wing drip left
        (-3.15, 0.92),  # 11: sloped web left
    )
    ramp_rmats = (
        br_soffit, br_web, br_soffit, br_fascia, br_fascia, br_web,
        asphalt, br_web, br_fascia, br_fascia, br_soffit, br_web,
    )
    nr = len(ramp_ring)
    n_rt = 24
    r_verts = []
    for k in range(n_rt + 1):
        bx, by, bz, nx, ny = bezier_ramp(k / n_rt)
        for u_off, dz_off in ramp_ring:
            vx = max(_LX_MIN + 0.2, min(_LX_MAX - 0.2, bx + nx * u_off))
            vy = max(_LY_MIN + 0.2, min(_LY_MAX - 0.2, by + ny * u_off))
            r_verts.append((vx, vy, bz + dz_off))
    r_faces = []
    r_fmats = []
    for k in range(n_rt):
        ba, bb = k * nr, (k + 1) * nr
        for i in range(nr):
            j = (i + 1) % nr
            r_faces.append((ba + i, ba + j, bb + j, bb + i))
            r_fmats.append(ramp_rmats[i])
    root.mesh(r_verts, r_faces, r_fmats)

    # Single-column flared piers under curved interchange ramp (all in NE verge ly >= 43.2, clear of all lanes & upper piers!)
    for t_pier in (0.10, 0.30, 0.50, 0.74, 0.94):
        bx, by, bz, nx, ny = bezier_ramp(t_pier)
        if 55.2 <= bx <= 72.8 and any(abs(by - py_u) < 3.2 for py_u in island_pier_ys):
            continue
        yaw_p = math.atan2(ny, nx)
        root.cylinder((bx, by, 0.14), (bx, by, bz - 0.68), 0.58, br_pier, segments=16)
        root.box((bx, by, bz - 0.36), (4.30, 1.30, 0.66), br_cap, local_yaw=yaw_p)
        root.box((bx, by, bz - 0.03), (3.40, 0.92, 0.06), br_groove, local_yaw=yaw_p)

    # -------------------------------------------------------------------------
    # 6. SIGNATURE #1C: TWO-STAGE SLOPED CONCRETE ACCESS RAMPS WITH WHITE RAILINGS
    #    Climbing along ly in [41.95, 43.95] from lx=+9.5 (Z=0.16) -> landing -> upper bridge (lx=+55.5, Z=8.80)
    # -------------------------------------------------------------------------
    ry0, ry1 = 42.00, 43.90
    ry_mid = 0.5 * (ry0 + ry1)

    def add_inclined_ramp_flight(xa: float, za: float, xb: float, zb: float, thick: float = 0.44) -> None:
        # Solid inclined concrete channel girder slab
        f_verts = [
            (xa, ry0, za),
            (xb, ry0, zb),
            (xb, ry0, max(0.15, zb - thick)),
            (xa, ry0, max(0.15, za - thick)),
            (xa, ry1, za),
            (xb, ry1, zb),
            (xb, ry1, max(0.15, zb - thick)),
            (xa, ry1, max(0.15, za - thick)),
        ]
        f_faces = [
            (0, 1, 5, 4),  # top deck
            (3, 7, 6, 2),  # bottom soffit
            (0, 3, 2, 1),  # camera-facing SW fascia (-Y)
            (4, 5, 6, 7),  # NE fascia (+Y)
            (0, 4, 7, 3),  # start cap
            (1, 2, 6, 5),  # end cap
        ]
        root.mesh(f_verts, f_faces, [asphalt_dust, br_soffit, ramp_conc, ramp_conc, ramp_conc, ramp_conc])

        # Crisp bright-white steel balustrades along both SW (ry0+0.07) and NE (ry1-0.07) edges (SYQ_01_facade anchor!)
        span = xb - xa
        n_posts = max(2, int(round(span / 1.35)))
        for ry_r in (ry0 + 0.07, ry1 - 0.07):
            for k in range(n_posts + 1):
                f = k / n_posts
                px = xa + span * f
                pz = za + (zb - za) * f
                root.box((px, ry_r, pz + 0.54), (0.055, 0.055, 1.08), ramp_rail_white)
            for h_off, rad_r in ((0.26, 0.016), (0.62, 0.016), (1.06, 0.026)):
                root.cylinder((xa, ry_r, za + h_off), (xb, ry_r, zb + h_off), rad_r, ramp_rail_white, segments=8)

    # Lower Flight 1: lx = 9.5 (Z = 0.20) -> lx = 32.8 (Z = 4.65)
    add_inclined_ramp_flight(9.50, 0.20, 32.80, 4.65, thick=0.42)
    # Intermediate Horizontal Concrete Landing: lx in [32.80, 36.80], Z = 4.65
    add_inclined_ramp_flight(32.80, 4.65, 36.80, 4.65, thick=0.46)
    # Upper Flight 2: lx = 36.80 (Z = 4.65) -> lx = 55.52 (Z = 8.82, meeting upper main overpass deck!)
    add_inclined_ramp_flight(36.80, 4.65, 55.52, 8.82, thick=0.46)

    # Slender concrete support columns under the two-stage sloped access ramp (all at ly = 42.95 > 41.5 curb!)
    for cx_r, z_top_r in (
        (15.2, 1.02),
        (21.0, 2.12),
        (26.8, 3.24),
        (32.8, 4.22),
        (36.8, 4.22),
        (42.8, 5.56),
        (49.0, 6.94),
    ):
        box_xy(cx_r - 0.24, cx_r + 0.24, ry0 + 0.16, ry1 - 0.16, 0.15, z_top_r, ramp_conc)
        box_xy(cx_r - 0.30, cx_r + 0.30, ry0 + 0.06, ry1 - 0.06, max(0.15, z_top_r - 0.22), z_top_r + 0.04, br_cap)
