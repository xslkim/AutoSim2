"""Wangjing St (望京街) — Wangjing Xiyuan Zone 4 Koreatown Retail Podium, Curb Parking & Bikeway (Wave-2 GTA / R72 1080p64 Craft).

Local coordinate frame (declared by lead):
  origin = (908.5, 9661.8, 0.0), rotation_deg = 50.57
  +Y = 309.43 deg NW down Wangjing St; -X = SW left Koreatown podium & Zone 4 towers; +X = NE right Zone 3 & bus lane
  Safe local bounds: lx in [-136.0, +62.0], ly in [-42.0, +206.0]
  Roadway datum Z = 0.0; SW/NE sidewalks Z = 0.15; shop threshold steps Z = 0.168.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal clamp margin inside lead's safe box [-136.0, +62.0] x [-42.0, +206.0]
_LX_MIN, _LX_MAX = -135.5, 61.5
_LY_MIN, _LY_MAX = -41.5, 205.5


def build_street(ir, root) -> None:
    rng = Random(205201)
    wear_rng = Random(205202)

    def mat(
        name: str,
        color: str,
        rough: float = 0.80,
        metal: float = 0.0,
        kind: str = "plain",
        emit: float = 0.0,
    ) -> int:
        return ir.mat(f"WJ_S_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit)

    # -------------------------------------------------------------------------
    # 5-Layer Urban Asphalt, Red-Oxide Bikeway & Worn Double-Yellow Palette
    # -------------------------------------------------------------------------
    asphalt_base = mat("AsphaltBase", "#525457", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#494b4e", rough=0.80, kind="asphalt")
    asphalt_trench = mat("AsphaltTrench", "#4e5053", rough=0.82, kind="asphalt")
    asphalt_dust = mat("AsphaltGutterDust", "#63615c", rough=0.88, kind="asphalt")
    asphalt_damp = mat("AsphaltDrainDamp", "#3c3d3f", rough=0.75, kind="asphalt")
    # Low-contrast urban tire polish (rough=0.73..0.79 -> zero artificial pale-blue stripes!)
    asphalt_polish = mat("AsphaltWheelPolish", "#484a4d", rough=0.73, kind="asphalt")
    asphalt_worn = mat("AsphaltWheelWorn", "#4d4f52", rough=0.79, kind="asphalt")
    bikelane_red = mat("BikeLaneRedOxide", "#6e463e", rough=0.83, kind="asphalt")
    bikelane_red_worn = mat("BikeLaneRedWorn", "#63433c", rough=0.85, kind="asphalt")
    center_bed = mat("DoubleYellowDustBed", "#6e6452", rough=0.86, kind="asphalt")
    tar_seam = mat("BitumenCrackSeal", "#252625", rough=0.44)
    gutter_conc = mat("GutterConc", "#7c7973", rough=0.82)

    # -------------------------------------------------------------------------
    # Multi-Tone Commercial Sidewalk Pavers, Granite Thresholds & Curbstones
    # -------------------------------------------------------------------------
    mortar_dark = mat("MortarBedDark", "#3a3733", rough=0.92)
    lot_apron = mat("LotApron", "#73706a", rough=0.86)

    curb_stones = [
        mat("CurbGranite0", "#8e8a83", rough=0.75),
        mat("CurbGranite1", "#827e77", rough=0.78),
        mat("CurbGranite2", "#97938b", rough=0.74),
        mat("CurbGranite3", "#77736d", rough=0.80),
    ]
    threshold_granite = [
        mat("ShopThreshold0", "#585755", rough=0.58),
        mat("ShopThreshold1", "#4e4d4b", rough=0.55),
        mat("ShopThreshold2", "#63615e", rough=0.61),
    ]
    sw_pavers = [
        mat("SidewalkPaver0", "#959089", rough=0.79),
        mat("SidewalkPaver1", "#89857f", rough=0.81),
        mat("SidewalkPaver2", "#9e9890", rough=0.77),
        mat("SidewalkPaver3", "#7f7b76", rough=0.83),
        mat("SidewalkPaver4", "#908a82", rough=0.80),
        mat("SidewalkPaver5", "#a39d95", rough=0.76),
    ]

    paint_white = mat("PaintThermoWhite", "#dedbd0", rough=0.62, kind="paint")
    paint_faded = mat("PaintThermoWorn", "#bfbcb2", rough=0.70, kind="paint")
    paint_yellow = mat("PaintDoubleYellow0", "#d8a538", rough=0.60, kind="paint")
    paint_yellow_worn = mat("PaintDoubleYellow1", "#be9032", rough=0.68, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a232", rough=0.62, kind="paint")
    tactile_yellow_alt = mat("TactileYellowAlt", "#c5952b", rough=0.65, kind="paint")

    # -------------------------------------------------------------------------
    # Beijing White Bike-Lane Guardrail, Stainless Queue Rails & Cast-Iron Kit
    # -------------------------------------------------------------------------
    white_rail = mat("WhiteBikeGuardrail", "#e7eaec", rough=0.33, metal=0.18, kind="paint")
    rail_shoe = mat("GuardrailShoe", "#46494d", rough=0.54, metal=0.50, kind="metal")
    rail_reflect = mat("GuardrailReflector", "#c93b2b", rough=0.34, kind="paint")
    inox_rail = mat("BusStopInoxRail", "#b2b8bc", rough=0.28, metal=0.78, kind="metal")
    bolt_steel = mat("HexBoltSteel", "#5d6064", rough=0.44, metal=0.70, kind="metal")
    cast_iron = mat("CastIron", "#484340", rough=0.58, metal=0.54, kind="metal")
    cast_iron_rib = mat("CastIronRib", "#5a544f", rough=0.51, metal=0.60, kind="metal")
    drain_pit = mat("DrainPit", "#1b1c1d", rough=0.92)

    def clamp_pt(px: float, py: float, pz: float) -> tuple[float, float, float]:
        return (max(_LX_MIN, min(_LX_MAX, px)), max(_LY_MIN, min(_LY_MAX, py)), pz)

    def mesh_safe(verts, faces, m, smooth: bool = False) -> None:
        root.mesh([clamp_pt(vx, vy, vz) for vx, vy, vz in verts], faces, m, smooth=smooth)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    _BEVEL_FACES = ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))

    def bevel_tile(x0: float, x1: float, y0: float, y1: float, z_bed: float, z_top: float, bev: float, m: int) -> None:
        xa = max(_LX_MIN, x0)
        xb = min(_LX_MAX, x1)
        ya = max(_LY_MIN, y0)
        yb = min(_LY_MAX, y1)
        w = xb - xa
        h = yb - ya
        b = min(bev, w * 0.32, h * 0.32)
        if w < 0.02 or h < 0.02 or b < 1e-4:
            return
        pts = (
            (xa, ya, z_bed),
            (xb, ya, z_bed),
            (xb, yb, z_bed),
            (xa, yb, z_bed),
            (xa + b, ya + b, z_top),
            (xb - b, ya + b, z_top),
            (xb - b, yb - b, z_top),
            (xa + b, yb - b, z_top),
        )
        root.mesh(pts, _BEVEL_FACES, m)

    # 3-slope chamfered granite curbstone helpers
    def curb_stone_y(x_road: float, x_back: float, y0: float, y1: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.026 if z_top - z_bot > 0.08 else 0.008
        z_sh = z_top - cham
        if x_road > x_back:  # road on +X (SW curb x_road=-14.20, x_back=-14.46)
            prof = ((x_back, z_bot), (x_road, z_bot), (x_road, z_sh), (x_road - cham, z_top), (x_back, z_top))
        else:  # road on -X (NE curb x_road=+11.80, x_back=+12.06)
            prof = ((x_road, z_bot), (x_back, z_bot), (x_back, z_top), (x_road + cham, z_top), (x_road, z_sh))
        faces = ((4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9))
        pts = [(px, y0, pz) for px, pz in prof] + [(px, y1, pz) for px, pz in prof]
        mesh_safe(pts, faces, m)

    def curb_stone_x(x0: float, x1: float, y_road: float, y_back: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.026
        z_sh = z_top - cham
        if y_road > y_back:
            prof = ((y_back, z_bot), (y_road, z_bot), (y_road, z_sh), (y_road - cham, z_top), (y_back, z_top))
        else:
            prof = ((y_road, z_bot), (y_back, z_bot), (y_back, z_top), (y_road + cham, z_top), (y_road, z_sh))
        faces = ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 0, 5, 6), (2, 1, 6, 7), (3, 2, 7, 8), (4, 3, 8, 9), (0, 4, 9, 5))
        pts = [(x0, py, pz) for py, pz in prof] + [(x1, py, pz) for py, pz in prof]
        mesh_safe(pts, faces, m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS SUB-GRADE SKIRT & RESIDENTIAL COMPOUND LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, mortar_dark)
    box_xy(-135.2, -20.5, -41.3, 205.2, -0.005, 0.140, lot_apron)
    box_xy(16.5, 61.2, -41.3, 162.0, -0.005, 0.140, lot_apron)
    box_xy(16.5, 61.2, 176.0, 205.2, -0.005, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. 5-LAYER WANGJING ST ASPHALT PATINA (Z = 0.0) & RED-OXIDE BIKE LANE
    # -------------------------------------------------------------------------
    # Full Wangjing St roadway width: lx in [-14.20, +11.80], ly in [-41.3, +205.2]
    box_xy(-14.20, 11.80, -41.3, 205.2, -0.045, 0.0, asphalt_base)
    # Far NW Hongchang Rd (宏昌路口) T-junction east branch mouth: lx in [11.80, 61.2], ly in [162.0, 176.0]
    box_xy(11.80, 61.2, 162.0, 176.0, -0.045, 0.0, asphalt_base)

    # Dedicated NE Non-Motorized Red-Oxide Bike Lane (lx in [+8.84, +11.56], WJ_04_bikelane!)
    box_xy(8.84, 11.56, -41.0, 156.5, 0.0, 0.0013, bikelane_red)
    box_xy(8.84, 11.56, 177.0, 204.8, 0.0, 0.0013, bikelane_red)
    for yb_w in (-22.0, 14.0, 52.0, 96.0, 134.0):
        box_xy(9.25, 11.15, yb_w, yb_w + 16.0, 0.0, 0.0016, bikelane_red_worn)

    # Concrete gutter strips & narrow curb dust windrows
    box_xy(-14.20, -13.92, -41.2, 204.8, 0.0, 0.0014, gutter_conc)
    box_xy(11.54, 11.80, -41.2, 161.6, 0.0, 0.0014, gutter_conc)
    box_xy(11.54, 11.80, 176.4, 204.8, 0.0, 0.0014, gutter_conc)
    box_xy(-13.92, -13.35, -40.5, 198.0, 0.0, 0.0009, asphalt_dust)
    box_xy(-13.88, -11.45, -39.5, 155.5, 0.0, 0.0008, asphalt_trench)

    # Longitudinal paving-machine cold joints & tar-bordered utility trench cuts
    for jx in (-11.38, -6.62, 1.65, 5.15, 8.54):
        box_xy(jx - 0.03, jx + 0.03, -40.5, 198.0, 0.0, 0.0011, asphalt_trench)
    for tx0, tx1, ty0, ty1 in (
        (-5.8, -2.4, 3.5, 11.2),
        (1.8, 4.9, 18.0, 26.5),
        (-10.8, -7.2, 31.0, 39.0),
        (2.2, 7.6, 56.0, 62.5),
        (-6.2, -1.9, 82.0, 91.0),
    ):
        box_xy(tx0, tx1, ty0, ty1, 0.0, 0.0015, asphalt_trench)
        for bx0, bx1, by0, by1 in (
            (tx0 - 0.02, tx1 + 0.02, ty0 - 0.018, ty0 + 0.018),
            (tx0 - 0.02, tx1 + 0.02, ty1 - 0.018, ty1 + 0.018),
            (tx0 - 0.018, tx0 + 0.018, ty0, ty1),
            (tx1 - 0.018, tx1 + 0.018, ty0, ty1),
        ):
            box_xy(bx0, bx1, by0, by1, 0.0005, 0.0027, tar_seam)

    for _ in range(40):
        py = rng.uniform(-36.0, 192.0)
        px = rng.uniform(-11.0, 8.1)
        pw = rng.uniform(0.75, 2.4)
        pl = rng.uniform(2.2, 8.6)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0012, asphalt_patch)

    # Subtle low-contrast dual wheel-track polish ribbons along all 5 motor lanes
    for lane_c in (-9.00, -4.25, -0.10, 3.40, 6.85):
        for w_off in (-0.82, 0.82):
            for y_start, n_s, step_y in ((-36.0, 22, 2.7), (24.0, 24, 2.7), (89.0, 22, 2.8), (150.0, 18, 2.9)):
                cx = lane_c + w_off + wear_rng.uniform(-0.04, 0.04)
                v_in, v_out = [], []
                for j in range(n_s):
                    hw = wear_rng.uniform(0.14, 0.23) if 0 < j < n_s - 1 else 0.04
                    cx += wear_rng.uniform(-0.025, 0.025)
                    cy = min(203.5, y_start + j * step_y + wear_rng.uniform(-0.25, 0.25))
                    v_in.extend(((cx - hw, cy, 0.0021), (cx + hw, cy, 0.0021)))
                    v_out.extend(((cx - hw * 1.45, cy, 0.0016), (cx + hw * 1.45, cy, 0.0016)))
                f_q = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_s - 1)]
                mesh_safe(v_out, f_q, asphalt_worn)
                mesh_safe(v_in, f_q, [asphalt_polish if k % 6 != 3 else asphalt_worn for k in range(n_s - 1)])

    # Meandering 3 mm proud bitumen crack-seal snakes across foreground & driving lanes
    for px, py, dx, dy, steps in (
        (-4.5, -8.5, 0.03, 0.82, 24),
        (0.85, -7.0, -0.025, 0.86, 26),
        (-2.9, 9.5, 0.34, 0.04, 13),
        (3.7, 3.0, 0.03, 0.88, 24),
        (-7.6, 18.0, 0.03, 0.86, 24),
        (1.8, 34.0, -0.32, 0.03, 12),
        (-4.1, 46.0, 0.025, 0.90, 22),
        (5.4, 22.0, -0.02, 0.88, 22),
    ):
        for _ in range(steps):
            qx = px + dx + wear_rng.uniform(-0.045, 0.045)
            qy = min(201.0, py + dy + wear_rng.uniform(-0.055, 0.055))
            root.beam(clamp_pt(px, py, 0.0028), clamp_pt(qx, qy, 0.0028), wear_rng.uniform(0.016, 0.032), 0.0018, tar_seam)
            px, py = qx, qy

    # -------------------------------------------------------------------------
    # 3. WORN DOUBLE-YELLOW CENTERLINE (双黄线), CURBSIDE PARALLEL PARKING BOXES
    #    (lx in [-13.9, -11.4]), BIKEWAY MARKINGS, ARROWS & CAST-IRON HARDWARE
    # -------------------------------------------------------------------------
    # Hero Worn Double-Yellow Centerline at lx = -1.85 over warm dusty tar-milled rumble band (WJ_04_facade & WJ_04_axis!)
    for y_seg0, y_seg1 in ((-41.0, -26.4), (-20.8, 156.2), (176.8, 204.5)):
        box_xy(-2.18, -1.52, y_seg0, y_seg1, 0.0, 0.0017, center_bed)
        box_xy(-2.21, -2.17, y_seg0, y_seg1, 0.0004, 0.0024, tar_seam)
        box_xy(-1.53, -1.49, y_seg0, y_seg1, 0.0004, 0.0024, tar_seam)
        yy_c = y_seg0
        yk_i = 0
        while yy_c < y_seg1 - 0.05:
            yn_c = min(y_seg1, yy_c + 3.20)
            ym0 = paint_yellow if yk_i % 3 != 1 else paint_yellow_worn
            ym1 = paint_yellow_worn if yk_i % 4 == 2 else paint_yellow
            box_xy(-2.05, -1.91, yy_c + 0.01, yn_c - 0.01, 0.0, 0.0036, ym0)
            box_xy(-1.79, -1.65, yy_c + 0.01, yn_c - 0.01, 0.0, 0.0036, ym1)
            yy_c = yn_c
            yk_i += 1

    # Dashed white lane dividers: SW inbound (lx = -6.62) & NE outbound (lx = +1.65, +5.15)
    for dash_x, p_mat in ((-6.62, paint_faded), (1.65, paint_faded), (5.15, paint_white)):
        yd = -39.0
        di = 0
        while yd + 3.8 <= 152.0:
            if not (-27.0 <= yd <= -20.0):
                mm = p_mat if di % 3 != 1 else paint_faded
                box_xy(dash_x - 0.075, dash_x + 0.075, yd, yd + 3.8, 0.0, 0.0035, mm)
            yd += 9.4
            di += 1
        yd = 179.0
        while yd + 3.8 <= 203.5:
            box_xy(dash_x - 0.075, dash_x + 0.075, yd, yd + 3.8, 0.0, 0.0035, p_mat)
            yd += 9.4

    # Solid white outer motor/bikeway edge lines & dashed bike-lane sub-divider (WJ_04_bikelane)
    for solid_x in (-11.40, 8.54, 8.88, 11.52):
        box_xy(solid_x - 0.07, solid_x + 0.07, -41.0, 156.2, 0.0, 0.0034, paint_white)
        box_xy(solid_x - 0.07, solid_x + 0.07, 177.0, 204.5, 0.0, 0.0034, paint_white)
    yb_d = -38.0
    while yb_d + 2.2 <= 154.0:
        if not (-27.0 <= yb_d <= -20.0):
            box_xy(10.14, 10.26, yb_d, yb_d + 2.2, 0.0, 0.0035, paint_white)
        yb_d += 6.2

    # White bicycle pavement stencil icons along dedicated NE red-oxide bikeway
    for by_ic in (-12.0, 18.0, 48.0, 84.0, 122.0):
        for wy_off in (-0.52, 0.52):
            root.cylinder((10.20, by_ic + wy_off, 0.001), (10.20, by_ic + wy_off, 0.0042), 0.34, paint_white, segments=16)
            root.cylinder((10.20, by_ic + wy_off, 0.0012), (10.20, by_ic + wy_off, 0.0045), 0.25, bikelane_red, segments=16)
        root.beam((10.20, by_ic - 0.52, 0.004), (9.92, by_ic + 0.04, 0.004), 0.07, 0.003, paint_white)
        root.beam((9.92, by_ic + 0.04, 0.004), (10.20, by_ic + 0.52, 0.004), 0.07, 0.003, paint_white)
        root.beam((9.78, by_ic + 0.44, 0.004), (10.25, by_ic + 0.54, 0.004), 0.07, 0.003, paint_white)

    # SW Curbside Parallel-Parking Bay Boxes (路缘临停带: lx in [-13.90, -11.40], 6.20 m bays, pauses across bus stop!)
    for y_run0, y_run1 in ((-39.2, -28.0), (-19.6, -4.2), (13.0, 155.2)):
        yp = y_run0
        st_k = 0
        while yp + 6.10 <= y_run1 + 0.05:
            yp_n = min(y_run1, yp + 6.20)
            pm_s = paint_white if st_k % 2 == 0 else paint_faded
            # Transverse stall end lines + curb & outer corner L-ticks
            box_xy(-13.90, -11.40, yp - 0.06, yp + 0.06, 0.0, 0.0035, pm_s)
            box_xy(-13.90, -11.40, yp_n - 0.06, yp_n + 0.06, 0.0, 0.0035, pm_s)
            box_xy(-11.50, -11.38, yp, min(yp_n, yp + 0.90), 0.0, 0.0036, pm_s)
            box_xy(-11.50, -11.38, max(yp, yp_n - 0.90), yp_n, 0.0, 0.0036, pm_s)
            # Subtle parked-car oil/damp drip spot inside stall center
            if st_k % 2 == 0:
                root.cylinder((-12.68, 0.5 * (yp + yp_n), 0.0), (-12.68, 0.5 * (yp + yp_n), 0.0018), 0.42, asphalt_damp, segments=14)
            yp += 6.20
            st_k += 1

    # Yellow dashed bus-stop pull-in zone markings along ly in [-4.0, +12.8] in front of SW bus shelters
    yb_bus = -3.8
    while yb_bus + 1.4 <= 12.6:
        box_xy(-11.48, -11.34, yb_bus, yb_bus + 1.4, 0.0, 0.0035, paint_yellow)
        yb_bus += 2.6
    box_xy(-13.90, -11.35, -3.95, -3.80, 0.0, 0.0035, paint_yellow)
    box_xy(-13.90, -11.35, 12.55, 12.70, 0.0, 0.0035, paint_yellow)

    # Stop bars, zebra crosswalks & directional lane-turn arrows approaching Hongchang Rd (ly = 135..156)!
    box_xy(-1.65, 8.54, 156.1, 156.48, 0.0, 0.0036, paint_white)
    box_xy(-11.40, -2.05, -20.6, -20.22, 0.0, 0.0036, paint_white)
    for y_cw in (-25.6, 157.6):
        cx_z = -13.4
        zi = 0
        while cx_z + 0.58 <= 11.2:
            box_xy(cx_z, cx_z + 0.58, y_cw, y_cw + 3.9, 0.0, 0.0035, paint_white if zi % 3 != 1 else paint_faded)
            cx_z += 1.22
            zi += 1

    # Straight & straight+right-turn pavement arrows (ly = 38.0, 136.0, 148.0)
    for ay_arr in (38.0, 136.0, 148.0):
        for ax_arr, has_right in ((-0.10, False), (3.40, False), (6.85, ay_arr > 100.0)):
            box_xy(ax_arr - 0.14, ax_arr + 0.14, ay_arr - 1.8, ay_arr + 1.25, 0.0, 0.0035, paint_white)
            mesh_safe(
                [(ax_arr - 0.44, ay_arr + 1.20, 0.0036), (ax_arr + 0.44, ay_arr + 1.20, 0.0036), (ax_arr, ay_arr + 2.45, 0.0036)],
                [(0, 1, 2)],
                paint_white,
            )
            if has_right:
                box_xy(ax_arr + 0.14, ax_arr + 0.72, ay_arr + 0.10, ay_arr + 0.42, 0.0, 0.0035, paint_white)
                mesh_safe(
                    [(ax_arr + 0.68, ay_arr - 0.14, 0.0036), (ax_arr + 1.22, ay_arr + 0.26, 0.0036), (ax_arr + 0.68, ay_arr + 0.66, 0.0036)],
                    [(0, 1, 2)],
                    paint_white,
                )

    # 32-seg concentric waffle-ribbed cast-iron manholes (including (3.8, 15.2) in WJ_04_axis foreground!) & 12-bar drains
    def add_manhole(cx: float, cy: float, radius: float = 0.37) -> None:
        root.cylinder((cx, cy, 0.0), (cx, cy, 0.0024), radius + 0.16, asphalt_damp, segments=32)
        for i in range(16):
            a0 = 2.0 * math.pi * i / 16 + 0.012
            a1 = 2.0 * math.pi * (i + 1) / 16 - 0.012
            r_in, r_out = radius + 0.022, radius + 0.12
            pts = (
                (cx + math.cos(a0) * r_in, cy + math.sin(a0) * r_in, 0.001),
                (cx + math.cos(a0) * r_out, cy + math.sin(a0) * r_out, 0.001),
                (cx + math.cos(a1) * r_out, cy + math.sin(a1) * r_out, 0.001),
                (cx + math.cos(a1) * r_in, cy + math.sin(a1) * r_in, 0.001),
                (cx + math.cos(a0) * (r_in + 0.005), cy + math.sin(a0) * (r_in + 0.005), 0.0055),
                (cx + math.cos(a0) * (r_out - 0.005), cy + math.sin(a0) * (r_out - 0.005), 0.0055),
                (cx + math.cos(a1) * (r_out - 0.005), cy + math.sin(a1) * (r_out - 0.005), 0.0055),
                (cx + math.cos(a1) * (r_in + 0.005), cy + math.sin(a1) * (r_in + 0.005), 0.0055),
            )
            mesh_safe(pts, _BEVEL_FACES, curb_stones[i % 4])
        root.cylinder((cx, cy, 0.002), (cx, cy, 0.0085), radius + 0.018, cast_iron, segments=32)
        root.cylinder((cx, cy, 0.004), (cx, cy, 0.0095), radius - 0.012, drain_pit, segments=32)
        root.cylinder((cx, cy, 0.006), (cx, cy, 0.0110), radius - 0.024, cast_iron, segments=32)
        for rr in (radius * 0.74, radius * 0.45):
            for k in range(20):
                b0 = 2.0 * math.pi * k / 20
                b1 = 2.0 * math.pi * (k + 0.72) / 20
                root.beam(
                    (cx + math.cos(b0) * rr, cy + math.sin(b0) * rr, 0.0122),
                    (cx + math.cos(b1) * rr, cy + math.sin(b1) * rr, 0.0122),
                    0.016,
                    0.003,
                    cast_iron_rib,
                )
        for k in range(16):
            ang = 2.0 * math.pi * k / 16
            ca, sa = math.cos(ang), math.sin(ang)
            root.beam(
                (cx + ca * radius * 0.22, cy + sa * radius * 0.22, 0.0122),
                (cx + ca * (radius - 0.045), cy + sa * (radius - 0.045), 0.0122),
                0.018,
                0.003,
                cast_iron_rib,
            )

    def add_storm_drain(cx: float, cy: float) -> None:
        box_xy(cx - 0.28, cx + 0.28, cy - 0.54, cy + 0.54, 0.0, 0.0018, asphalt_damp)
        box_xy(cx - 0.20, cx + 0.20, cy - 0.42, cy + 0.42, 0.0, 0.0055, gutter_conc)
        box_xy(cx - 0.16, cx + 0.16, cy - 0.37, cy + 0.37, -0.035, 0.003, drain_pit)
        for y_fr in (cy - 0.38, cy + 0.35):
            box_xy(cx - 0.17, cx + 0.17, y_fr, y_fr + 0.03, 0.002, 0.010, cast_iron)
        for x_fr in (cx - 0.17, cx + 0.145):
            box_xy(x_fr, x_fr + 0.025, cy - 0.38, cy + 0.38, 0.002, 0.010, cast_iron)
        for k in range(12):
            by = cy - 0.315 + k * 0.0573
            box_xy(cx - 0.15, cx + 0.15, by - 0.012, by + 0.012, 0.0045, 0.0105, cast_iron_rib)

    for mx, my in ((3.8, 15.2), (-4.6, 22.0), (1.1, 4.8), (-8.2, 11.5), (4.4, 46.0), (-5.8, 68.0), (2.2, 106.0), (-9.6, 36.5)):
        add_manhole(mx, my, 0.37)
    for dy_s in range(-32, 198, 16):
        if 160 <= dy_s <= 177:
            continue
        add_storm_drain(-14.03, float(dy_s))
        add_storm_drain(11.63, float(dy_s + 4))

    # -------------------------------------------------------------------------
    # 4. BEIJING WHITE CURVED-LOOP BIKE-LANE GUARDRAIL (lx = +8.70) &
    #    STAINLESS-STEEL TUBULAR BUS-STOP QUEUE RAILINGS (lx = -14.55)
    # -------------------------------------------------------------------------
    def build_white_bike_guardrail_y(xc_g: float, ya: float, yb: float, bay_l: float = 2.45) -> None:
        span = yb - ya
        n_bays = max(1, int(round(span / bay_l)))
        bl = span / n_bays
        for bi in range(n_bays + 1):
            py = ya + bi * bl
            bevel_tile(xc_g - 0.11, xc_g + 0.11, py - 0.075, py + 0.075, 0.0, 0.048, 0.007, rail_shoe)
            if py < 95.0:
                for sx_b in (-0.08, 0.08):
                    for sy_b in (-0.05, 0.05):
                        root.cylinder((xc_g + sx_b, py + sy_b, 0.048), (xc_g + sx_b, py + sy_b, 0.059), 0.008, bolt_steel, segments=6)
            box_xy(xc_g - 0.034, xc_g + 0.034, py - 0.034, py + 0.034, 0.048, 0.76, white_rail)
            bevel_tile(xc_g - 0.043, xc_g + 0.043, py - 0.043, py + 0.043, 0.76, 0.785, 0.006, white_rail)
            if bi % 4 == 0 and py < 120.0:
                box_xy(xc_g - 0.038, xc_g + 0.038, py - 0.018, py + 0.018, 0.62, 0.71, rail_reflect)

            if bi < n_bays:
                ny_p = py + bl
                root.cylinder((xc_g, py + 0.03, 0.16), (xc_g, ny_p - 0.03, 0.16), 0.017, white_rail, segments=8)
                root.cylinder((xc_g, py + 0.03, 0.71), (xc_g, ny_p - 0.03, 0.71), 0.021, white_rail, segments=8)
                mid_y = 0.5 * (py + ny_p)
                if py < 105.0:
                    # Curved C-arch / loop Beijing modular motif + center vertical stile
                    root.cylinder((xc_g, mid_y, 0.16), (xc_g, mid_y, 0.71), 0.014, white_rail, segments=6)
                    r_z = 0.27
                    r_y = min(0.46, (bl - 0.22) * 0.24)
                    z_mid = 0.435
                    for cy_arc, sgn_a in ((py + 0.06, 1.0), (mid_y - 0.02, -1.0), (mid_y + 0.02, 1.0), (ny_p - 0.06, -1.0)):
                        prev_a = (xc_g, cy_arc, z_mid - r_z)
                        for ci_a in range(1, 7):
                            th = math.pi * ci_a / 6.0
                            cur_a = (xc_g, cy_arc + sgn_a * math.sin(th) * r_y, z_mid - math.cos(th) * r_z)
                            root.cylinder(prev_a, cur_a, 0.013, white_rail, segments=6)
                            prev_a = cur_a
                else:
                    for pk in range(5):
                        py_k = py + 0.26 + pk * ((bl - 0.52) / 4.0)
                        root.cylinder((xc_g, py_k, 0.16), (xc_g, py_k, 0.71), 0.013, white_rail, segments=6)

    for y_g0, y_g1 in ((-40.0, -26.8), (-20.0, 155.5), (177.5, 203.2)):
        build_white_bike_guardrail_y(8.76, y_g0, y_g1, bay_l=2.45)

    # Brushed stainless-steel tubular passenger queue railings beside SW bus shelters (lx = -14.55, WJ_04_axis & WJ_04_bikelane!)
    for qy0, qy1 in ((-3.40, 0.20), (1.80, 5.60), (7.20, 11.00)):
        r_elb = 0.12
        for qp in (qy0, 0.5 * (qy0 + qy1), qy1):
            bevel_tile(-14.61, -14.49, qp - 0.06, qp + 0.06, 0.150, 0.168, 0.004, cast_iron)
        # Vertical end legs + smooth 4-chord 90° stainless elbows into horizontal top bar (Z = 0.96 m)
        root.cylinder((-14.55, qy0, 0.165), (-14.55, qy0, 0.96 - r_elb), 0.025, inox_rail, segments=12)
        root.cylinder((-14.55, qy1, 0.165), (-14.55, qy1, 0.96 - r_elb), 0.025, inox_rail, segments=12)
        root.cylinder((-14.55, 0.5 * (qy0 + qy1), 0.165), (-14.55, 0.5 * (qy0 + qy1), 0.95), 0.022, inox_rail, segments=10)
        for end_y, dir_y in ((qy0 + r_elb, -1.0), (qy1 - r_elb, 1.0)):
            prev_e = (-14.55, end_y + dir_y * r_elb, 0.96 - r_elb)
            for ei in range(1, 5):
                ang_e = 0.5 * math.pi * (ei / 4.0)
                cur_e = (-14.55, end_y + dir_y * math.cos(ang_e) * r_elb, (0.96 - r_elb) + math.sin(ang_e) * r_elb)
                root.cylinder(prev_e, cur_e, 0.025, inox_rail, segments=10)
                prev_e = cur_e
        root.cylinder((-14.55, qy0 + r_elb, 0.96), (-14.55, qy1 - r_elb, 0.96), 0.025, inox_rail, segments=12)
        root.cylinder((-14.55, qy0 + 0.02, 0.28), (-14.55, qy1 - 0.02, 0.28), 0.018, inox_rail, segments=10)
        yk_q = qy0 + 0.18
        while yk_q < qy1 - 0.14:
            if abs(yk_q - 0.5 * (qy0 + qy1)) > 0.08:
                root.cylinder((-14.55, yk_q, 0.28), (-14.55, yk_q, 0.95), 0.012, inox_rail, segments=8)
            yk_q += 0.18

    # -------------------------------------------------------------------------
    # 5. FOREGROUND 3D SIDEWALK PAVERS, 0.60m CHAMFERED GRANITE CURBS,
    #    POLISHED SHOP THRESHOLD STEPS & 3D RIBBED/BLISTERED TACTILE PAVING
    # -------------------------------------------------------------------------
    box_xy(-20.55, -14.20, -41.2, 204.8, -0.02, 0.143, mortar_dark)
    box_xy(11.80, 16.55, -41.2, 162.0, -0.02, 0.143, mortar_dark)
    box_xy(11.80, 16.55, 176.0, 204.8, -0.02, 0.143, mortar_dark)

    # 0.60 m 3-slope chamfered granite curbstones along SW (-14.20) & NE (+11.80) curbs + T-junction returns
    yc = -41.2
    ci = 0
    while yc < 204.7:
        step_c = 0.60 if -28.0 <= yc <= 115.0 else 1.20
        yn = min(204.8, yc + step_c)
        is_ramp = (-25.7 <= yc <= -21.6) or (157.5 <= yc <= 161.6)
        zc = 0.032 if is_ramp else 0.155
        curb_stone_y(-14.20, -14.46, yc + 0.0035, yn - 0.0035, -0.01, zc, curb_stones[ci % 4])
        if not (161.95 <= yc < 176.0):
            yn_ne = min(162.0, yn) if yc < 162.0 else yn
            if yn_ne - yc > 0.08:
                curb_stone_y(11.80, 12.06, yc + 0.0035, yn_ne - 0.0035, -0.01, zc, curb_stones[(ci + 2) % 4])
        yc = yn
        ci += 1

    # Hongchang Rd T-junction return curbstones along ly = 162.0 & ly = 176.0 (lx in [12.06, 61.0])
    xc_t = 12.06
    while xc_t < 60.9:
        xn_t = min(61.0, xc_t + 1.00)
        curb_stone_x(xc_t + 0.004, xn_t - 0.004, 162.00, 161.74, -0.01, 0.155, curb_stones[ci % 4])
        curb_stone_x(xc_t + 0.004, xn_t - 0.004, 176.00, 176.26, -0.01, 0.155, curb_stones[(ci + 1) % 4])
        xc_t = xn_t
        ci += 1

    # Dark polished granite shop-entrance threshold steps along Koreatown podium (lx in [-20.52, -19.50], ly in [-28..+65.5])
    yt_s = -28.0
    ti_s = 0
    while yt_s < 65.4:
        yn_s = min(65.5, yt_s + 0.56)
        tm_s = threshold_granite[ti_s % 3]
        # Lower apron stone + slightly raised (Z = 0.168 m) chamfered shopfront entrance sill step
        bevel_tile(-19.92, -19.50, yt_s + 0.004, yn_s - 0.004, 0.143, 0.155, 0.006, tm_s)
        bevel_tile(-20.52, -19.91, yt_s + 0.004, yn_s - 0.004, 0.148, 0.168, 0.007, threshold_granite[(ti_s + 1) % 3])
        yt_s = yn_s
        ti_s += 1
    box_xy(-20.52, -19.50, -41.2, -28.0, 0.143, 0.152, threshold_granite[0])
    box_xy(-20.52, -19.50, 65.5, 204.6, 0.143, 0.152, sw_pavers[3])

    # Unbroken 0.40 m 3D ribbed & 3x3-blistered yellow tactile tiles (盲道砖: SW at xc=-16.35, NE at xc=+13.60)
    def add_tactile_tile_y(xc_t: float, yc_t: float, zt: float, blister: bool) -> None:
        tm = tactile_yellow if int(round((yc_t + 100.0) * 2.5)) % 2 == 0 else tactile_yellow_alt
        bevel_tile(xc_t - 0.196, xc_t + 0.196, yc_t - 0.196, yc_t + 0.196, zt - 0.009, zt, 0.006, tm)
        if blister:
            for bx in (-0.11, 0.0, 0.11):
                for by in (-0.11, 0.0, 0.11):
                    bevel_tile(xc_t + bx - 0.026, xc_t + bx + 0.026, yc_t + by - 0.026, yc_t + by + 0.026, zt, zt + 0.0045, 0.008, tm)
        else:
            for rx in (-0.115, -0.038, 0.038, 0.115):
                bevel_tile(xc_t + rx - 0.014, xc_t + rx + 0.014, yc_t - 0.155, yc_t + 0.155, zt, zt + 0.0040, 0.004, tm)

    # Continuous base backing strips under tactile paths (zero broken floating strips!)
    box_xy(-16.54, -16.16, -41.0, 204.5, 0.143, 0.149, tactile_yellow_alt)
    box_xy(13.41, 13.79, -41.0, 161.7, 0.143, 0.149, tactile_yellow_alt)
    box_xy(13.41, 13.79, 176.3, 204.5, 0.143, 0.149, tactile_yellow_alt)

    yt = -26.2
    while yt <= 84.0:
        is_blist = -25.8 <= yt <= -21.4
        add_tactile_tile_y(-16.35, yt, 0.153, blister=is_blist)
        yt += 0.40
    box_xy(-16.53, -16.17, -41.0, -26.4, 0.145, 0.153, tactile_yellow)
    box_xy(-16.53, -16.17, 84.2, 204.5, 0.145, 0.153, tactile_yellow)

    yt = -18.2
    while yt <= 66.0:
        add_tactile_tile_y(13.60, yt, 0.153, blister=(-25.8 <= yt <= -21.4))
        yt += 0.40
    box_xy(13.42, 13.78, -41.0, -18.4, 0.145, 0.153, tactile_yellow)
    box_xy(13.42, 13.78, 66.2, 161.7, 0.145, 0.153, tactile_yellow)
    box_xy(13.42, 13.78, 176.3, 204.5, 0.145, 0.153, tactile_yellow)

    # Individual 5-face bevel-crowned 3D granite/concrete pavers across SW Koreatown & NE sidewalks!
    def fill_sidewalk_pavers_y(
        xa: float,
        xb: float,
        ya: float,
        yb: float,
        pw_x: float,
        ph_y: float,
        skip_x_band: tuple[float, float],
    ) -> None:
        row_k = 0
        yy = ya
        while yy < yb - 0.015:
            y1 = min(yb, yy + ph_y - 0.006)
            stag = (pw_x * 0.5) if (row_k % 2 == 1) else 0.0
            xx = xa - stag
            col_k = 0
            while xx < xb - 0.015:
                x0 = max(xa, xx)
                x1 = min(xb, xx + pw_x - 0.006)
                if x1 - x0 >= 0.045 and y1 - yy >= 0.040:
                    cx_p = 0.5 * (x0 + x1)
                    if not (skip_x_band[0] <= cx_p <= skip_x_band[1]):
                        mp = sw_pavers[(row_k * 5 + col_k * 3 + rng.randrange(2)) % len(sw_pavers)]
                        bevel_tile(x0, x1, yy, y1, 0.143, 0.150 + rng.uniform(-0.0011, 0.0011), 0.0055, mp)
                xx += pw_x
                col_k += 1
            yy += ph_y
            row_k += 1

    # SW Koreatown commercial sidewalk (lx in [-19.49, -14.465]):
    fill_sidewalk_pavers_y(-19.49, -14.465, -18.0, 48.0, 0.24, 0.145, (-16.56, -16.14))
    fill_sidewalk_pavers_y(-19.49, -14.465, -26.5, -18.0, 0.34, 0.19, (-16.56, -16.14))
    fill_sidewalk_pavers_y(-19.49, -14.465, 48.0, 86.0, 0.34, 0.19, (-16.56, -16.14))
    fill_sidewalk_pavers_y(-19.49, -14.465, 86.0, 142.0, 0.68, 0.38, (-16.56, -16.14))
    box_xy(-19.49, -14.465, -41.2, -26.5, 0.143, 0.150, sw_pavers[1])
    box_xy(-19.49, -14.465, 142.0, 204.6, 0.143, 0.150, sw_pavers[2])

    # NE sidewalk (lx in [12.065, 16.52]):
    fill_sidewalk_pavers_y(12.065, 16.52, -16.0, 44.0, 0.30, 0.175, (13.39, 13.81))
    fill_sidewalk_pavers_y(12.065, 16.52, 44.0, 118.0, 0.66, 0.36, (13.39, 13.81))
    box_xy(12.065, 16.52, -41.2, -16.0, 0.143, 0.150, sw_pavers[0])
    box_xy(12.065, 16.52, 118.0, 161.8, 0.143, 0.150, sw_pavers[1])
    box_xy(12.065, 16.52, 176.2, 204.6, 0.143, 0.150, sw_pavers[2])
