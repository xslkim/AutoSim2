"""Futong East Ave (阜通东大街) — Wangjing SOHO Boulevard & Sweeping Dual-Tone Granite Forecourt (Wave-2 GTA / R72 1080p64 Craft).

Local coordinate frame (declared by lead):
  origin = (1788.0, 9372.6, 0.0), rotation_deg = 22.37
  +Y = 337.63 deg NNW up Futong East Ave; -Y = 157.63 deg SSE down WJ_01_axis; -X = 247.63 deg WSW into Wangjing SOHO
  Safe local bounds: lx in [-214.0, +110.0], ly in [-184.0, +174.0]
  Roadway datum Z = 0.0; sidewalks Z = 0.15; Wangjing SOHO granite forecourt plaza Z = 0.16.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal clamp margin inside lead's safe box [-214.0, +110.0] x [-184.0, +174.0]
_LX_MIN, _LX_MAX = -213.5, 109.5
_LY_MIN, _LY_MAX = -183.5, 173.5


def build_street(ir, root) -> None:
    rng = Random(206201)
    wear_rng = Random(206202)

    def mat(
        name: str,
        color: str,
        rough: float = 0.80,
        metal: float = 0.0,
        kind: str = "plain",
        emit: float = 0.0,
    ) -> int:
        return ir.mat(f"WS_S_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit)

    # -------------------------------------------------------------------------
    # 5-Layer Futong East Ave Boulevard Asphalt & Patina Palette
    # -------------------------------------------------------------------------
    asphalt_base = mat("AsphaltBoulevard", "#505256", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#47494d", rough=0.80, kind="asphalt")
    asphalt_joint = mat("AsphaltColdJoint", "#4c4e52", rough=0.82, kind="asphalt")
    asphalt_dust = mat("AsphaltGutterDust", "#615f5a", rough=0.88, kind="asphalt")
    asphalt_damp = mat("AsphaltDrainDamp", "#3b3c3f", rough=0.75, kind="asphalt")
    # Natural low-contrast tire polish (rough=0.73..0.79 -> zero artificial pale-blue stripes!)
    asphalt_polish = mat("AsphaltWheelPolish", "#46484c", rough=0.73, kind="asphalt")
    asphalt_worn = mat("AsphaltWheelWorn", "#4b4d51", rough=0.79, kind="asphalt")
    center_bed = mat("DoubleYellowDustBed", "#6b6250", rough=0.86, kind="asphalt")
    tar_seam = mat("BitumenCrackSeal", "#242526", rough=0.44)
    gutter_conc = mat("GutterConc", "#7c7974", rough=0.82)

    # -------------------------------------------------------------------------
    # Zaha Hadid Dual-Tone Granite Plaza, Winter Lawn Mesh Mound & Curbs
    # -------------------------------------------------------------------------
    mortar_dark = mat("MortarBedDark", "#383b3e", rough=0.92)
    lot_apron = mat("LotApron", "#73706b", rough=0.86)
    planter_soil = mat("PlanterSoil", "#463e35", rough=0.91)
    winter_turf = mat("WinterDormantLawn", "#756e54", rough=0.89)
    lawn_meshes = [
        mat("LawnAntiFrostMesh0", "#2f6b5b", rough=0.83),
        mat("LawnAntiFrostMesh1", "#387564", rough=0.82),
        mat("LawnAntiFrostMesh2", "#265c4d", rough=0.85),
        mat("LawnMeshSeam", "#1f4c3f", rough=0.86),
    ]

    granite_light = [
        mat("GraniteSilver0", "#b2b6bb", rough=0.70),
        mat("GraniteSilver1", "#a6abb1", rough=0.72),
        mat("GraniteSilver2", "#bcc0c5", rough=0.68),
        mat("GraniteSilver3", "#9ea3a9", rough=0.74),
    ]
    granite_dark = [
        mat("GraniteCharcoal0", "#686d73", rough=0.73),
        mat("GraniteCharcoal1", "#73787e", rough=0.71),
        mat("GraniteCharcoal2", "#5e6368", rough=0.75),
    ]
    planter_white_stone = mat("PlanterHonedStone", "#d9dce0", rough=0.56)
    planter_stone_alt = mat("PlanterHonedAlt", "#cdd1d6", rough=0.60)
    curb_stones = [
        mat("CurbGranite0", "#918e88", rough=0.75),
        mat("CurbGranite1", "#85827c", rough=0.78),
        mat("CurbGranite2", "#9a9790", rough=0.74),
        mat("CurbGranite3", "#7a7771", rough=0.80),
    ]
    sw_pavers = [
        mat("SidewalkPaver0", "#98958f", rough=0.79),
        mat("SidewalkPaver1", "#8d8a84", rough=0.81),
        mat("SidewalkPaver2", "#a29e98", rough=0.77),
        mat("SidewalkPaver3", "#83807a", rough=0.83),
    ]

    # -------------------------------------------------------------------------
    # Road Markings, Beijing White Guardrail, Bollards & Cast-Iron Hardware
    # -------------------------------------------------------------------------
    paint_white = mat("PaintThermoWhite", "#dfdcd2", rough=0.62, kind="paint")
    paint_faded = mat("PaintThermoWorn", "#bfbcb3", rough=0.70, kind="paint")
    paint_yellow = mat("PaintDoubleYellow0", "#d9a638", rough=0.60, kind="paint")
    paint_yellow_worn = mat("PaintDoubleYellow1", "#bf9132", rough=0.68, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.62, kind="paint")
    tactile_yellow_alt = mat("TactileYellowAlt", "#c5952b", rough=0.65, kind="paint")

    white_rail = mat("WhiteGuardrail", "#e8ebed", rough=0.33, metal=0.18, kind="paint")
    rail_shoe = mat("GuardrailShoe", "#46494d", rough=0.54, metal=0.50, kind="metal")
    bollard_inox = mat("BollardInox", "#b9bec3", rough=0.24, metal=0.82, kind="metal")
    bollard_gold = mat("BollardGoldRing", "#cfa23a", rough=0.32, metal=0.70, kind="metal")
    bollard_dark = mat("BollardBaseDark", "#2d3034", rough=0.48, metal=0.48, kind="metal")
    bolt_steel = mat("HexBoltSteel", "#5d6064", rough=0.44, metal=0.70, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.58, metal=0.54, kind="metal")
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

    def curb_stone_y(x_road: float, x_back: float, y0: float, y1: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.026 if z_top - z_bot > 0.08 else 0.008
        z_sh = z_top - cham
        if x_road > x_back:  # road on +X (West SOHO curb x_road=-12.60, x_back=-12.86)
            prof = ((x_back, z_bot), (x_road, z_bot), (x_road, z_sh), (x_road - cham, z_top), (x_back, z_top))
        else:  # road on -X (East curb x_road=+15.80, x_back=+16.06)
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

    def quad_xy(x0: float, x1: float, y0: float, y1: float, z: float, m: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4:
            return
        root.mesh(((xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z)), ((0, 1, 2, 3),), m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS Z>=0.0 GROUND SEAL & PERIPHERAL CBD LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(-213.5, -155.0, -183.5, 173.5, 0.0, 0.140, lot_apron)
    box_xy(-155.0, -15.5, -183.5, -132.0, 0.0, 0.140, lot_apron)
    box_xy(-155.0, -15.5, -116.0, -42.0, 0.0, 0.140, lot_apron)
    box_xy(-155.0, -15.5, 115.0, 173.5, 0.0, 0.140, lot_apron)
    box_xy(21.05, 109.5, -183.5, -132.0, 0.0, 0.140, lot_apron)
    box_xy(21.05, 109.5, -116.0, 79.0, 0.0, 0.140, lot_apron)
    box_xy(21.05, 109.5, 95.0, 173.5, 0.0, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. 5-LAYER FUTONG EAST AVE BOULEVARD ASPHALT (Z=0.0), CURB PARKING STALLS
    #    (lx in [-12.3, -9.8]), CROSSWALKS, GUARDRAILS & CAST-IRON KIT
    # -------------------------------------------------------------------------
    quad_xy(-12.60, 15.80, -183.5, 173.5, 0.0, asphalt_base)
    quad_xy(-19.60, -12.60, 72.0, 79.0, 0.0, asphalt_base)
    quad_xy(-155.0, -12.60, 79.0, 95.0, 0.0, asphalt_base)
    quad_xy(15.80, 109.5, 79.0, 95.0, 0.0, asphalt_base)
    quad_xy(-155.0, -12.60, -132.0, -116.0, 0.0, asphalt_base)
    quad_xy(15.80, 109.5, -132.0, -116.0, 0.0, asphalt_base)

    # Concrete gutter bands & narrow curb dust windrows
    for gy0, gy1 in ((-182.8, -132.2), (-115.8, 78.8), (95.2, 172.8)):
        box_xy(-12.60, -12.32, gy0, gy1, 0.0003, 0.0014, gutter_conc)
        box_xy(15.52, 15.80, gy0, gy1, 0.0003, 0.0014, gutter_conc)
    box_xy(-12.32, -11.78, -115.0, 78.0, 0.0003, 0.0009, asphalt_dust)
    box_xy(-12.30, -9.80, -48.0, 52.0, 0.0002, 0.0008, asphalt_joint)
    box_xy(14.95, 15.52, -115.0, 78.0, 0.0003, 0.0009, asphalt_dust)

    # Paving-machine longitudinal cold seams & tar-rimmed utility patches
    for jx in (-9.78, -5.90, -2.02, 5.35, 8.85, 12.35):
        box_xy(jx - 0.03, jx + 0.03, -180.0, 170.0, 0.0003, 0.0011, asphalt_joint)
    for tx0, tx1, ty0, ty1 in (
        (-5.4, -1.8, -18.5, -10.5),
        (-8.8, -5.6, 4.0, 13.5),
        (2.4, 5.8, -32.0, -23.0),
        (-4.8, -0.8, 22.0, 30.5),
        (6.0, 11.2, 8.0, 17.5),
    ):
        box_xy(tx0, tx1, ty0, ty1, 0.0003, 0.0015, asphalt_joint)
        for bx0, bx1, by0, by1 in (
            (tx0 - 0.02, tx1 + 0.02, ty0 - 0.018, ty0 + 0.018),
            (tx0 - 0.02, tx1 + 0.02, ty1 - 0.018, ty1 + 0.018),
            (tx0 - 0.018, tx0 + 0.018, ty0, ty1),
            (tx1 - 0.018, tx1 + 0.018, ty0, ty1),
        ):
            box_xy(bx0, bx1, by0, by1, 0.0006, 0.0027, tar_seam)
    for _ in range(46):
        py = rng.uniform(-172.0, 162.0)
        px = rng.uniform(-11.6, 14.6)
        pw = rng.uniform(0.8, 2.7)
        pl = rng.uniform(2.4, 9.2)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0003, 0.0012, asphalt_patch)

    # Low-contrast dual wheel-track polish ribbons along visible W-side/center motor lanes (lx < +3.5)
    for lane_c in (-7.85, -3.95, -0.10):
        for w_off in (-0.82, 0.82):
            for y_start, n_s, step_y in ((-168.0, 22, 3.0), (-96.0, 22, 2.8), (-34.0, 24, 2.6), (30.0, 22, 2.8), (102.0, 22, 3.0)):
                cx = lane_c + w_off + wear_rng.uniform(-0.04, 0.04)
                v_in, v_out = [], []
                for j in range(n_s):
                    hw = wear_rng.uniform(0.14, 0.23) if 0 < j < n_s - 1 else 0.04
                    cx += wear_rng.uniform(-0.025, 0.025)
                    cy = min(172.0, y_start + j * step_y + wear_rng.uniform(-0.25, 0.25))
                    v_in.extend(((cx - hw, cy, 0.0021), (cx + hw, cy, 0.0021)))
                    v_out.extend(((cx - hw * 1.45, cy, 0.0016), (cx + hw * 1.45, cy, 0.0016)))
                f_q = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_s - 1)]
                mesh_safe(v_out, f_q, asphalt_worn)
                mesh_safe(v_in, f_q, [asphalt_polish if k % 6 != 3 else asphalt_worn for k in range(n_s - 1)])

    # Meandering 3 mm proud bitumen crack-seal snakes (visible W-side/center carriageway)
    for px, py, dx, dy, steps in (
        (-2.8, -28.0, 0.03, 0.88, 26),
        (-6.4, -14.0, -0.025, 0.86, 26),
        (-4.5, 11.0, 0.36, 0.04, 13),
        (-1.2, -4.0, 0.025, 0.90, 24),
        (0.8, -22.0, 0.03, 0.92, 24),
        (-7.9, 18.0, 0.02, 0.88, 22),
    ):
        for _ in range(steps):
            qx = px + dx + wear_rng.uniform(-0.045, 0.045)
            qy = min(170.0, py + dy + wear_rng.uniform(-0.055, 0.055))
            root.beam(clamp_pt(px, py, 0.0028), clamp_pt(qx, qy, 0.0028), wear_rng.uniform(0.016, 0.032), 0.0018, tar_seam)
            px, py = qx, qy

    # Worn Double-Yellow Centerline at lx = +1.85 over warm dusty tar-milled rumble band (WJ_01_axis!)
    for y_seg0, y_seg1 in ((-182.5, -133.5), (-114.5, -54.5), (-48.5, 77.5), (96.5, 172.5)):
        box_xy(1.53, 2.17, y_seg0, y_seg1, 0.0004, 0.0017, center_bed)
        yy_c = y_seg0
        yk_i = 0
        while yy_c < y_seg1 - 0.05:
            yn_c = min(y_seg1, yy_c + 3.40)
            box_xy(1.65, 1.79, yy_c + 0.01, yn_c - 0.01, 0.0006, 0.0036, paint_yellow if yk_i % 3 != 1 else paint_yellow_worn)
            box_xy(1.91, 2.05, yy_c + 0.01, yn_c - 0.01, 0.0006, 0.0036, paint_yellow_worn if yk_i % 4 == 2 else paint_yellow)
            yy_c = yn_c
            yk_i += 1

    # Dashed white motor-lane dividers & solid intersection channel lines (WJ_01_facade, step_41_se1 & step_43_se2!)
    for lx_div in (-5.90, -2.02, 5.35, 8.85):
        if lx_div < 1.85:
            box_xy(lx_div - 0.075, lx_div + 0.075, -114.0, -84.0, 0.0005, 0.0034, paint_faded)
        else:
            box_xy(lx_div - 0.075, lx_div + 0.075, 50.0, 77.0, 0.0005, 0.0034, paint_faded)
        yd = -80.0 if lx_div < 1.85 else -112.0
        y_lim = 76.0 if lx_div < 1.85 else 48.0
        di = 0
        while yd + 3.8 <= y_lim:
            if not (-54.8 <= yd <= -48.2):
                mm = paint_faded if (lx_div < 0 or di % 4 == 2) else paint_white
                box_xy(lx_div - 0.075, lx_div + 0.075, yd, yd + 3.8, 0.0005, 0.0035, mm)
            yd += 9.2
            di += 1
        for y_tail0, y_tail1 in ((-181.0, -135.0), (98.0, 171.0)):
            yd = y_tail0
            while yd + 3.8 <= y_tail1:
                box_xy(lx_div - 0.075, lx_div + 0.075, yd, yd + 3.8, 0.0005, 0.0035, paint_white)
                yd += 9.4

    # Solid white outer lane / parking-edge lines
    for sx_line in (-9.80, 12.35, 15.48):
        for y_seg0, y_seg1 in ((-182.0, -133.5), (-114.5, -54.5), (-48.5, 77.5), (96.5, 172.0)):
            box_xy(sx_line - 0.075, sx_line + 0.075, y_seg0, y_seg1, 0.0005, 0.0034, paint_white)

    # White Curbside Parallel-Parking Bay Boxes along Wangjing SOHO curb (lx in [-12.30, -9.80], 6.20 m bays!)
    yp = -46.8
    pk_i = 0
    while yp + 6.10 <= 52.5:
        yp_n = yp + 6.20
        pm_p = paint_white if pk_i % 2 == 0 else paint_faded
        box_xy(-12.30, -9.80, yp - 0.06, yp + 0.06, 0.0005, 0.0035, pm_p)
        box_xy(-12.30, -9.80, yp_n - 0.06, yp_n + 0.06, 0.0005, 0.0035, pm_p)
        box_xy(-9.90, -9.78, yp, yp + 0.90, 0.0005, 0.0036, pm_p)
        box_xy(-9.90, -9.78, yp_n - 0.90, yp_n, 0.0005, 0.0036, pm_p)
        if pk_i % 2 == 1:
            root.cylinder((-11.08, 0.5 * (yp + yp_n), 0.0003), (-11.08, 0.5 * (yp + yp_n), 0.0018), 0.40, asphalt_damp, segments=14)
        yp = yp_n
        pk_i += 1

    # Raised chamfered granite separator islands dividing west main & auxiliary lanes north/south of SOHO parking zone
    for iy0, iy1 in ((-112.0, -55.0), (54.5, 76.5), (98.0, 165.0)):
        yc_is = iy0
        ii = 0
        while yc_is < iy1 - 0.05:
            yn_is = min(iy1, yc_is + 1.20)
            curb_stone_y(-9.42, -9.68, yc_is + 0.004, yn_is - 0.004, 0.001, 0.165, curb_stones[ii % 4])
            curb_stone_y(-10.18, -9.92, yc_is + 0.004, yn_is - 0.004, 0.001, 0.165, curb_stones[(ii + 1) % 4])
            box_xy(-9.92, -9.68, yc_is + 0.005, yn_is - 0.005, 0.001, 0.162, sw_pavers[ii % 4])
            yc_is = yn_is
            ii += 1

    # Wide Zebra Crosswalks (including SE plaza approach crossing at ly=-53.5..-49.3 per SV30 + NNW/SSE intersections!)
    box_xy(2.05, 12.25, 76.8, 77.2, 0.0005, 0.0036, paint_white)
    box_xy(-9.75, 1.65, 96.4, 96.8, 0.0005, 0.0036, paint_white)
    box_xy(-9.75, 1.65, -48.4, -48.0, 0.0005, 0.0036, paint_faded)
    box_xy(-9.75, 1.65, -114.4, -114.0, 0.0005, 0.0036, paint_white)
    box_xy(2.05, 12.25, -133.8, -133.4, 0.0005, 0.0036, paint_white)
    for y_cw, cw_len in ((-53.6, 4.3), (-131.6, 3.9), (-118.8, 3.9), (79.4, 3.9), (91.8, 3.9)):
        cx_z = -11.9
        zi = 0
        while cx_z + 0.60 <= 15.0:
            box_xy(cx_z, cx_z + 0.60, y_cw, y_cw + cw_len, 0.0005, 0.0035, paint_white if zi % 3 != 1 else paint_faded)
            cx_z += 1.24
            zi += 1
    cy_z = 80.4
    while cy_z + 0.58 <= 93.6:
        box_xy(-20.2, -16.2, cy_z, cy_z + 0.58, 0.0005, 0.0035, paint_white)
        cy_z += 1.25

    for ay_arr, dir_s, lanes_x in ((-38.0, -1.0, (-7.85, -3.95, -0.10)), (-96.0, -1.0, (-7.85, -3.95, -0.10)), (64.0, 1.0, (3.60, 7.10, 10.60))):
        for ax_a in lanes_x:
            box_xy(ax_a - 0.14, ax_a + 0.14, ay_arr - 1.4, ay_arr + 1.4, 0.0005, 0.0035, paint_faded if ay_arr > -50 else paint_white)
            tip_y = ay_arr + dir_s * 2.45
            base_y = ay_arr + dir_s * 1.35
            pts = [(ax_a - 0.44, base_y, 0.0036), (ax_a + 0.44, base_y, 0.0036), (ax_a, tip_y, 0.0036)]
            if dir_s < 0:
                pts.reverse()
            mesh_safe(pts, [(0, 1, 2)], paint_faded if ay_arr > -50 else paint_white)

    # Low-poly behind-camera East Bike-Lane Guardrail (lx = +12.35, behind both W-looking cameras)
    for y_g0, y_g1 in ((-180.0, -134.5), (-113.0, -54.5), (-48.2, 76.0), (98.0, 170.0)):
        box_xy(12.332, 12.368, y_g0, y_g1, 0.145, 0.180, white_rail)
        box_xy(12.335, 12.365, y_g0, y_g1, 0.420, 0.450, white_rail)
        box_xy(12.328, 12.372, y_g0, y_g1, 0.690, 0.730, white_rail)
        span = y_g1 - y_g0
        n_bays = max(1, int(round(span / 2.50)))
        bl = span / n_bays
        for bi in range(n_bays + 1):
            py = y_g0 + bi * bl
            box_xy(12.26, 12.44, py - 0.065, py + 0.065, 0.001, 0.045, rail_shoe)
            box_xy(12.316, 12.384, py - 0.034, py + 0.034, 0.045, 0.77, white_rail)

    # 32-seg concentric waffle-ribbed cast-iron manholes & 12-bar recessed storm-drain grates
    def add_manhole(cx: float, cy: float, radius: float = 0.37) -> None:
        root.cylinder((cx, cy, 0.0004), (cx, cy, 0.0024), radius + 0.16, asphalt_damp, segments=32)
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
        box_xy(cx - 0.28, cx + 0.28, cy - 0.54, cy + 0.54, 0.0004, 0.0018, asphalt_damp)
        box_xy(cx - 0.20, cx + 0.20, cy - 0.42, cy + 0.42, 0.0005, 0.0055, gutter_conc)
        box_xy(cx - 0.16, cx + 0.16, cy - 0.37, cy + 0.37, 0.0006, 0.0040, drain_pit)
        for y_fr in (cy - 0.38, cy + 0.35):
            box_xy(cx - 0.17, cx + 0.17, y_fr, y_fr + 0.03, 0.002, 0.010, cast_iron)
        for x_fr in (cx - 0.17, cx + 0.145):
            box_xy(x_fr, x_fr + 0.025, cy - 0.38, cy + 0.38, 0.002, 0.010, cast_iron)
        for k in range(12):
            by = cy - 0.315 + k * 0.0573
            box_xy(cx - 0.15, cx + 0.15, by - 0.012, by + 0.012, 0.0045, 0.0105, cast_iron_rib)

    for mx, my in ((-3.4, -7.5), (-4.8, -16.8), (-6.8, 12.5), (-10.6, 21.0), (0.4, -44.0), (-2.6, 38.0)):
        add_manhole(mx, my, 0.37)
    for dy_s in range(-70, 74, 18):
        add_storm_drain(-12.43, float(dy_s))

    # -------------------------------------------------------------------------
    # 3. 0.60m 3-SLOPE CHAMFERED GRANITE CURBS, R=7.0m ROUNDED SOHO CORNER CURB,
    #    3D RIBBED/BLISTERED YELLOW TACTILE TILES & SIDEWALK BEVEL PAVERS
    # -------------------------------------------------------------------------
    for wy0, wy1 in ((-183.5, -132.0), (-116.0, 72.0), (95.0, 173.5)):
        box_xy(-15.55, -12.60, wy0, wy1, 0.0, 0.143, mortar_dark)
    for ey0, ey1 in ((-183.5, -132.0), (-116.0, 79.0), (95.0, 173.5)):
        box_xy(15.80, 21.05, ey0, ey1, 0.0, 0.143, mortar_dark)

    # 0.60 m 3-slope chamfered granite curbstones along visible West (-12.60) & coarse East (+15.80) curb
    ci = 0
    for wy0, wy1 in ((-183.2, -132.2), (-115.6, 72.0), (95.2, 173.2)):
        yc = wy0
        while yc < wy1 - 0.05:
            step_c = 0.60 if -58.0 <= yc <= 68.0 else 1.50
            yn = min(wy1, yc + step_c)
            is_ramp = -53.8 <= yc <= -49.2
            curb_stone_y(-12.60, -12.86, yc + 0.0035, yn - 0.0035, 0.0, 0.035 if is_ramp else 0.156, curb_stones[ci % 4])
            yc = yn
            ci += 1
    for ey0, ey1 in ((-183.2, -132.2), (-115.6, 78.8), (95.2, 173.2)):
        box_xy(15.80, 16.06, ey0, ey1, 0.0, 0.156, curb_stones[2])

    # Sweeping Rounded 3-Slope Chamfered Granite Corner Curb (R = 7.0 m) at NE corner of Wangjing SOHO block!
    cc_x, cc_y, cc_r = -19.60, 72.00, 7.00
    r_cc_in = cc_r - 0.28
    n_cc = 18
    for i in range(n_cc):
        a0 = 0.5 * math.pi * (i / n_cc) + 0.003
        a1 = 0.5 * math.pi * ((i + 1) / n_cc) - 0.003
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        cham = 0.026
        p0 = (
            (cc_x + c0 * r_cc_in, cc_y + s0 * r_cc_in, 0.0),
            (cc_x + c0 * cc_r, cc_y + s0 * cc_r, 0.0),
            (cc_x + c0 * cc_r, cc_y + s0 * cc_r, 0.162 - cham),
            (cc_x + c0 * (cc_r - cham), cc_y + s0 * (cc_r - cham), 0.162),
            (cc_x + c0 * r_cc_in, cc_y + s0 * r_cc_in, 0.162),
        )
        p1 = (
            (cc_x + c1 * r_cc_in, cc_y + s1 * r_cc_in, 0.0),
            (cc_x + c1 * cc_r, cc_y + s1 * cc_r, 0.0),
            (cc_x + c1 * cc_r, cc_y + s1 * cc_r, 0.162 - cham),
            (cc_x + c1 * (cc_r - cham), cc_y + s1 * (cc_r - cham), 0.162),
            (cc_x + c1 * r_cc_in, cc_y + s1 * r_cc_in, 0.162),
        )
        c_faces = ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 0, 5, 6), (2, 1, 6, 7), (3, 2, 7, 8), (4, 3, 8, 9), (0, 4, 9, 5))
        mesh_safe(list(p0) + list(p1), c_faces, curb_stones[i % 4])
        fan_pts = (
            (cc_x, cc_y, 0.152),
            (cc_x + c0 * (r_cc_in - 0.01), cc_y + s0 * (r_cc_in - 0.01), 0.152),
            (cc_x + c1 * (r_cc_in - 0.01), cc_y + s1 * (r_cc_in - 0.01), 0.152),
            (cc_x, cc_y, 0.160),
            (cc_x + c0 * (r_cc_in - 0.02), cc_y + s0 * (r_cc_in - 0.02), 0.160),
            (cc_x + c1 * (r_cc_in - 0.02), cc_y + s1 * (r_cc_in - 0.02), 0.160),
        )
        mesh_safe(fan_pts, [(3, 4, 5), (1, 2, 5, 4)], granite_light[i % 4])

    # North cross-street SOHO curb along ly = 79.0 (lx in [-155.0, -19.6])
    xc_n = -155.0
    while xc_n < -19.65:
        xn_n = min(-19.60, xc_n + 2.40)
        curb_stone_x(xc_n + 0.004, xn_n - 0.004, 79.00, 78.72, 0.0, 0.162, curb_stones[ci % 4])
        xc_n = xn_n
        ci += 1

    # Low granite hedge & pollarded-tree planter kerbs along lx in [-14.48, -13.10] (broken cleanly at plaza openings!)
    for hy0, hy1 in ((-46.5, -18.2), (-11.8, 20.2), (28.8, 70.2)):
        box_xy(-14.50, -13.10, hy0, hy1, 0.148, 0.192, curb_stones[1])
        box_xy(-14.38, -13.22, hy0 + 0.12, hy1 - 0.12, 0.148, 0.198, planter_soil)

    # Unbroken 0.40 m 3D ribbed & 3x3-blistered yellow tactile tiles on visible West walk (xc=-15.05); coarse bar on East (+17.50)
    def add_tactile_tile_y(xc_t: float, yc_t: float, zt: float, blister: bool) -> None:
        tm = tactile_yellow if int(round((yc_t + 200.0) * 2.5)) % 2 == 0 else tactile_yellow_alt
        bevel_tile(xc_t - 0.196, xc_t + 0.196, yc_t - 0.196, yc_t + 0.196, zt - 0.009, zt, 0.006, tm)
        if blister:
            for bx in (-0.11, 0.0, 0.11):
                for by in (-0.11, 0.0, 0.11):
                    bevel_tile(xc_t + bx - 0.026, xc_t + bx + 0.026, yc_t + by - 0.026, yc_t + by + 0.026, zt, zt + 0.0045, 0.008, tm)
        else:
            for rx in (-0.115, -0.038, 0.038, 0.115):
                bevel_tile(xc_t + rx - 0.014, xc_t + rx + 0.014, yc_t - 0.155, yc_t + 0.155, zt, zt + 0.0040, 0.004, tm)

    for ya_s, yb_s in ((-182.5, -132.6), (-115.2, 71.8), (95.6, 172.5)):
        box_xy(-15.24, -14.86, ya_s, yb_s, 0.143, 0.150, tactile_yellow_alt)
        y_det0, y_det1 = -56.0, 62.0
        if yb_s < y_det0 or ya_s > y_det1:
            box_xy(-15.23, -14.87, ya_s, yb_s, 0.145, 0.154, tactile_yellow)
        else:
            if ya_s < y_det0:
                box_xy(-15.23, -14.87, ya_s, y_det0 - 0.2, 0.145, 0.154, tactile_yellow)
            if yb_s > y_det1:
                box_xy(-15.23, -14.87, y_det1 + 0.2, yb_s, 0.145, 0.154, tactile_yellow)
            yt = max(ya_s + 0.2, y_det0)
            while yt <= min(yb_s - 0.2, y_det1):
                is_bl = (-53.8 <= yt <= -49.2) or (-18.0 <= yt <= -12.0) or (20.5 <= yt <= 28.5)
                add_tactile_tile_y(-15.05, yt, 0.154, blister=is_bl)
                yt += 0.40
    for ya_e, yb_e in ((-182.5, -132.6), (-115.2, 78.4), (95.6, 172.5)):
        box_xy(17.31, 17.69, ya_e, yb_e, 0.143, 0.154, tactile_yellow)

    # Individual 3D bevel pavers on visible West curbside walk (-15.50..-12.865); coarse slabs on unseen East sidewalk
    def fill_strip_pavers(xa: float, xb: float, ya: float, yb: float, pw: float, ph: float, skip_x: tuple[float, float]) -> None:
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
                if x1 - x0 >= 0.045 and y1 - yy >= 0.040:
                    cx_p = 0.5 * (x0 + x1)
                    if not (skip_x[0] <= cx_p <= skip_x[1]):
                        bevel_tile(x0, x1, yy, y1, 0.143, 0.150 + rng.uniform(-0.001, 0.001), 0.005, sw_pavers[(rk * 3 + ck) % 4])
                xx += pw
                ck += 1
            yy += ph
            rk += 1

    fill_strip_pavers(-15.50, -12.865, -58.0, 64.0, 0.29, 0.19, (-15.26, -14.84))
    box_xy(-15.50, -12.865, -115.6, -58.0, 0.143, 0.150, sw_pavers[1])
    box_xy(-15.50, -12.865, 64.0, 72.0, 0.143, 0.150, sw_pavers[2])
    box_xy(-15.50, -12.865, -183.2, -132.2, 0.143, 0.150, sw_pavers[0])
    box_xy(-15.50, -12.865, 95.2, 173.2, 0.143, 0.150, sw_pavers[1])

    for ey0, ey1, em in ((-183.2, -132.2, sw_pavers[1]), (-115.6, 78.8, sw_pavers[0]), (95.2, 173.2, sw_pavers[2])):
        box_xy(16.06, 21.05, ey0, ey1, 0.143, 0.150, em)

    # -------------------------------------------------------------------------
    # 4. WANGJING SOHO SWEEPING DUAL-TONE 3D BEVEL GRANITE FORECOURT PLAZA (Z=0.16m),
    #    EXTENDED 3D WRINKLED WINTER LAWN ANTI-FROST MESH MOUND, PLANTERS & BOLLARDS
    # -------------------------------------------------------------------------
    box_xy(-155.0, -15.50, -42.0, 72.0, 0.0, 0.153, mortar_dark)
    box_xy(-155.0, -19.60, 72.0, 78.72, 0.0, 0.153, mortar_dark)
    box_xy(-155.0, -15.50, 95.0, 115.0, 0.0, 0.160, granite_light[1])

    # Zaha Hadid radial/elliptical dual-tone granite band selector centered on rounded P2 pavilion (-31.5, +30.5)
    # and secondary S-curve prow focus (-46.0, +6.0)!
    pav_cx, pav_cy = -31.5, 30.5
    prow_cx, prow_cy = -46.0, 6.0

    def soho_plaza_mat(xm: float, ym: float, ri: int, ci_p: int) -> int:
        d1 = math.hypot((xm - pav_cx) * 1.06, (ym - pav_cy) * 0.84)
        d2 = math.hypot((xm - prow_cx) * 0.92, (ym - prow_cy) * 0.78)
        field = min(d1, d2 * 1.05) + 0.18 * math.sin(ym * 0.14)
        ring_b = int(field / 2.15)
        ang_d = math.atan2(ym - pav_cy, xm - pav_cx)
        spoke = abs(((ang_d + math.pi) / (math.pi / 10.0)) - round((ang_d + math.pi) / (math.pi / 10.0))) < 0.058
        if ring_b % 4 == 2 or spoke:
            return granite_dark[(ring_b + ri + ci_p) % len(granite_dark)]
        return granite_light[(ring_b + ri * 3 + ci_p) % len(granite_light)]

    # Extended winter anti-frost green mesh mound footprint: lx in [-57.5, -22.5], ly in [-30.0, -5.0] (step_43_se2!)
    mc_x, mc_y, m_rx, m_ry = -40.0, -17.5, 17.5, 12.4

    def in_mound_footprint(xm: float, ym: float) -> bool:
        if -57.6 <= xm <= -22.4 and -30.1 <= ym <= -4.9:
            ang_m = math.atan2((ym - mc_y) / m_ry, (xm - mc_x) / m_rx)
            rad_mod = 1.0 + 0.06 * math.cos(2.0 * ang_m - 0.35) + 0.04 * math.sin(3.0 * ang_m)
            ux = (xm - mc_x) / (m_rx * rad_mod)
            uy = (ym - mc_y) / (m_ry * rad_mod)
            return (ux * ux + uy * uy) <= 0.95
        return False

    # Hero Forecourt Zone A (lx in [-36.0, -15.52], ly in [-42.0, +52.0]):
    # Crisp 340 x 530 mm individual 5-face bevel-crowned 3D light-silver & charcoal granite pavers in camera foreground!
    pw_a, ph_a = 0.34, 0.53
    row_a = 0
    yy = -41.95
    while yy < 51.98:
        y1 = min(52.0, yy + ph_a - 0.007)
        stag = (pw_a * 0.5) if (row_a % 2 == 1) else 0.0
        xx = -36.0 - stag
        col_a = 0
        while xx < -15.53:
            x0 = max(-36.0, xx)
            x1 = min(-15.52, xx + pw_a - 0.007)
            if x1 - x0 >= 0.05 and y1 - yy >= 0.05:
                xm, ym = 0.5 * (x0 + x1), 0.5 * (yy + y1)
                if not in_mound_footprint(xm, ym):
                    bevel_tile(x0, x1, yy, y1, 0.153, 0.160 + rng.uniform(-0.0011, 0.0011), 0.006, soho_plaza_mat(xm, ym, row_a, col_a))
            xx += pw_a
            col_a += 1
        yy += ph_a
        row_a += 1

    # Visible Mid-Depth Forecourt Zone B (lx in [-70.0, -36.0], ly in [-42.0, +62.0] & lx in [-36.0, -15.52], ly in [52.0, 62.0]):
    def fill_soho_zone(xa: float, xb: float, ya: float, yb: float, pw_z: float, ph_z: float) -> None:
        rk = 0
        yv_z = ya
        while yv_z < yb - 0.02:
            y1_z = min(yb, yv_z + ph_z - 0.008)
            stag = (pw_z * 0.5) if (rk % 2 == 1) else 0.0
            xv_z = xa - stag
            ck = 0
            while xv_z < xb - 0.02:
                x0_z = max(xa, xv_z)
                x1_z = min(xb, xv_z + pw_z - 0.008)
                if x1_z - x0_z >= 0.06 and y1_z - yv_z >= 0.06:
                    xm, ym = 0.5 * (x0_z + x1_z), 0.5 * (yv_z + y1_z)
                    if not (xm > -19.62 and ym > 71.98) and not in_mound_footprint(xm, ym):
                        bevel_tile(x0_z, x1_z, yv_z, y1_z, 0.153, 0.160 + rng.uniform(-0.001, 0.001), 0.007, soho_plaza_mat(xm, ym, rk, ck))
                xv_z += pw_z
                ck += 1
            yv_z += ph_z
            rk += 1

    fill_soho_zone(-70.0, -36.0, -41.95, 62.0, 0.64, 0.98)
    fill_soho_zone(-36.0, -15.52, 52.0, 62.0, 0.62, 0.94)

    # Far off-camera deep plaza (lx < -70.0 or ly > 62.0): clean dual-tone granite slab bands
    for band_i in range(10):
        bx0 = -155.0 + band_i * 8.50
        bx1 = min(-70.0, bx0 + 8.48)
        box_xy(bx0, bx1, -41.95, 78.70, 0.153, 0.160, granite_dark[band_i % 3] if band_i % 4 == 2 else granite_light[band_i % 4])
    for nband_i in range(4):
        ny0 = 62.0 + nband_i * 4.18
        ny1 = min(78.70, ny0 + 4.16)
        x_east_lim = -19.60 if ny0 >= 71.9 else -15.52
        box_xy(-70.0, x_east_lim, ny0, ny1, 0.153, 0.160, granite_dark[nband_i % 3] if nband_i % 3 == 1 else granite_light[nband_i % 4])

    # Flush SE corner dormant-turf granite-framed terrace bed for @landmark's relocated 1.30 m "望京 SOHO" letters
    # (centered at (-23.0, -33.5) per SV30 & wj-soho_ref_03; flush Z=0.161..0.165 so zero kerb collision with 0.14m plinth!)
    bevel_tile(-26.8, -19.2, -38.4, -29.8, 0.156, 0.162, 0.025, winter_turf)
    for kx_b, kx_e, ky_b, ky_e in (
        (-27.05, -18.95, -38.65, -38.40),
        (-27.05, -18.95, -29.80, -29.55),
        (-27.05, -26.80, -38.40, -29.80),
        (-19.20, -18.95, -38.40, -29.80),
    ):
        bevel_tile(kx_b, kx_e, ky_b, ky_e, 0.155, 0.168, 0.006, planter_white_stone)

    # SIGNATURE EXTENDED 3D WRINKLED TEAL-GREEN WINTER LAWN ANTI-FROST MESH MOUND (冬季草坪防寒绿网, WJ_01_facade & step_43_se2!)
    # Broad low undulating green mesh sheet (lx in [-57.5, -22.5], ly in [-30.0, -5.0], crown Z = 0.48..0.70 m)
    n_mr, n_ma = 26, 72
    mound_verts = [(mc_x, mc_y, 0.64)]
    for ri_m in range(1, n_mr + 1):
        rf = ri_m / n_mr
        # Broad undulating low plateau-hillock sheet (0.48..0.70 m across crown, tapering smoothly to 0.185 m kerb!)
        taper = max(0.0, 1.0 - (rf ** 2.65))
        h_sheet = 0.455 * taper
        for ai_m in range(n_ma):
            ang = 2.0 * math.pi * ai_m / n_ma
            ca, sa = math.cos(ang), math.sin(ang)
            rad_mod = 1.0 + 0.06 * math.cos(2.0 * ang - 0.35) + 0.04 * math.sin(3.0 * ang)
            px_m = mc_x + ca * m_rx * rf * rad_mod
            py_m = mc_y + sa * m_ry * rf * rad_mod
            undul = taper * (
                0.065 * math.cos((px_m + 30.5) * 0.21)
                + 0.042 * math.sin((py_m + 17.0) * 0.29)
            )
            wrinkle = (1.0 - rf * 0.58) * (
                0.020 * math.sin(px_m * 1.55 + py_m * 0.90)
                + 0.013 * math.cos(px_m * 2.85 - py_m * 2.05)
            )
            pz_m = 0.182 + h_sheet + undul + wrinkle
            mound_verts.append((px_m, py_m, pz_m))

    mound_faces = []
    mound_mats = []
    for ai_m in range(n_ma):
        an = (ai_m + 1) % n_ma
        mound_faces.append((0, 1 + ai_m, 1 + an))
        mound_mats.append(lawn_meshes[ai_m % 3])
    for ri_m in range(1, n_mr):
        b0 = 1 + (ri_m - 1) * n_ma
        b1 = 1 + ri_m * n_ma
        for ai_m in range(n_ma):
            an = (ai_m + 1) % n_ma
            mound_faces.append((b0 + ai_m, b1 + ai_m, b1 + an, b0 + an))
            xm_f = mound_verts[b1 + ai_m][0]
            # Longitudinal anti-frost fabric roll overlap seams every ~2.85 m!
            is_seam = abs((xm_f / 2.85) - round(xm_f / 2.85)) < 0.075
            mound_mats.append(lawn_meshes[3] if is_seam else lawn_meshes[(ri_m + ai_m // 3) % 3])
    mesh_safe(mound_verts, mound_faces, mound_mats, smooth=True)

    # Streamlined white honed-stone perimeter kerb & perimeter hold-down ballast bricks around the anti-frost mesh sheet
    b_outer = 1 + (n_mr - 1) * n_ma
    b_skirt = 1 + (n_mr - 2) * n_ma
    for ai_m in range(n_ma):
        an = (ai_m + 1) % n_ma
        p_a = mound_verts[b_outer + ai_m]
        p_b = mound_verts[b_outer + an]
        root.beam((p_a[0], p_a[1], 0.195), (p_b[0], p_b[1], 0.195), 0.30, 0.09, planter_white_stone if ai_m % 2 == 0 else planter_stone_alt)
        if ai_m % 2 == 0:
            ps_a = mound_verts[b_skirt + ai_m]
            ps_b = mound_verts[b_skirt + an]
            mx_w = 0.5 * (ps_a[0] + ps_b[0])
            my_w = 0.5 * (ps_a[1] + ps_b[1])
            mz_w = 0.5 * (ps_a[2] + ps_b[2])
            dx_t = p_b[0] - p_a[0]
            dy_t = p_b[1] - p_a[1]
            dl_t = max(1e-4, math.hypot(dx_t, dy_t))
            ux_t, uy_t = dx_t / dl_t, dy_t / dl_t
            root.beam(
                (mx_w - ux_t * 0.14, my_w - uy_t * 0.14, mz_w + 0.032),
                (mx_w + ux_t * 0.14, my_w + uy_t * 0.14, mz_w + 0.032),
                0.15,
                0.068,
                curb_stones[(ai_m // 2) % 4],
            )

    # Streamlined Zaha Superellipse Curved White Honed-Stone Forecourt Planter Islands
    def add_pebble_planter(cx: float, cy: float, rx: float, ry: float, yaw_p: float) -> None:
        n_pt = 28
        c_p, s_p = math.cos(yaw_p), math.sin(yaw_p)
        outer_2d, lip_2d, inner_2d = [], [], []
        for k in range(n_pt):
            a = 2.0 * math.pi * k / n_pt
            ca, sa = math.cos(a), math.sin(a)
            ux = math.copysign(abs(ca) ** 0.78, ca) * rx
            uy = math.copysign(abs(sa) ** 0.78, sa) * ry
            outer_2d.append((cx + ux * c_p - uy * s_p, cy + ux * s_p + uy * c_p))
            ux_l = ux * ((rx + 0.04) / rx)
            uy_l = uy * ((ry + 0.04) / ry)
            lip_2d.append((cx + ux_l * c_p - uy_l * s_p, cy + ux_l * s_p + uy_l * c_p))
            ux_i = ux * max(0.4, (rx - 0.34) / rx)
            uy_i = uy * max(0.4, (ry - 0.34) / ry)
            inner_2d.append((cx + ux_i * c_p - uy_i * s_p, cy + ux_i * s_p + uy_i * c_p))
        mesh_safe([(x, y, 0.39) for x, y in inner_2d], [tuple(range(n_pt))], planter_soil)
        p_verts = (
            [(x, y, 0.16) for x, y in outer_2d]
            + [(x, y, 0.42) for x, y in outer_2d]
            + [(x, y, 0.45) for x, y in lip_2d]
            + [(x, y, 0.49) for x, y in lip_2d]
            + [(x, y, 0.49) for x, y in inner_2d]
            + [(x, y, 0.39) for x, y in inner_2d]
        )
        p_faces, p_mats = [], []
        for k in range(n_pt):
            kn = (k + 1) % n_pt
            sm = planter_white_stone if (k // 2) % 2 == 0 else planter_stone_alt
            for r_off in range(5):
                p_faces.append((r_off * n_pt + k, r_off * n_pt + kn, (r_off + 1) * n_pt + kn, (r_off + 1) * n_pt + k))
                p_mats.append(sm)
        mesh_safe(p_verts, p_faces, p_mats, smooth=True)

    add_pebble_planter(-18.8, 36.5, 1.85, 5.40, yaw_p=0.12)
    add_pebble_planter(-19.4, 54.0, 2.05, 6.20, yaw_p=-0.08)
    add_pebble_planter(-42.5, 48.0, 2.30, 5.80, yaw_p=0.22)

    # Brushed Stainless-Steel & Reflective Gold-Ring Security Bollards (防撞柱) at plaza pedestrian openings
    for by_bol in (-17.4, -15.9, -14.4, -12.9, 20.8, 22.4, 24.0, 25.6, 27.2, 28.6, 65.5, 67.5, 69.5):
        bx_bol = -15.75
        root.cylinder((bx_bol, by_bol, 0.16), (bx_bol, by_bol, 0.195), 0.11, bollard_dark, segments=16)
        root.cylinder((bx_bol, by_bol, 0.195), (bx_bol, by_bol, 0.75), 0.074, bollard_inox, segments=16)
        root.cylinder((bx_bol, by_bol, 0.75), (bx_bol, by_bol, 0.82), 0.076, bollard_gold, segments=16)
        root.cylinder((bx_bol, by_bol, 0.82), (bx_bol, by_bol, 0.90), 0.074, bollard_inox, segments=16)
        root.cylinder((bx_bol, by_bol, 0.90), (bx_bol, by_bol, 0.92), 0.056, bollard_inox, segments=16)
