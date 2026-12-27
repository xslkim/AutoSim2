"""Hongtai East St (宏泰东街) — SOM Wangjing Greenland Center Streetscape, 3D Granite Plaza, Pallets & Corrugated Hoarding (Wave-2 GTA / R72 1080p64 Craft).

Local coordinate frame (near-border X>=2000 lock declared by lead):
  origin = (2051.3, 9715.3, 0.0), rotation_deg = -43.09
  +X = 133.09 deg SE down Hongtai East St (WJ_02_axis); +Y = 43.09 deg NE up branch street & into Greenland Center corner
  Strict safe local bounds: lx in [-36.0, +215.0], ly in [-20.0, +195.0], min_z >= 0.000
  Roadway datum Z = 0.0; sidewalks & corner granite plaza Z = 0.15; yellow-white bullnose island Z = 0.182.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal margin inside lead's safe box [-36.0, +215.0] x [-20.0, +195.0]
_LX_MIN, _LX_MAX = -35.6, 214.5
_LY_MIN, _LY_MAX = -19.6, 194.5


def build_street(ir, root) -> None:
    rng = Random(207201)
    wear_rng = Random(207202)

    def mat(
        name: str,
        color: str,
        rough: float = 0.80,
        metal: float = 0.0,
        kind: str = "plain",
        emit: float = 0.0,
    ) -> int:
        return ir.mat(f"WJG_S_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit)

    # -------------------------------------------------------------------------
    # 5-Layer Hongtai East St & Branch-Street Asphalt Patina Palette
    # -------------------------------------------------------------------------
    asphalt_base = mat("AsphaltMain", "#505256", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#47494d", rough=0.80, kind="asphalt")
    asphalt_joint = mat("AsphaltColdJoint", "#4c4e52", rough=0.82, kind="asphalt")
    asphalt_dust = mat("AsphaltGutterDust", "#62605b", rough=0.88, kind="asphalt")
    asphalt_damp = mat("AsphaltDrainDamp", "#3b3c3f", rough=0.75, kind="asphalt")
    # Natural low-contrast tire polish (rough=0.73..0.79 -> zero pale-blue sky stripes!)
    asphalt_polish = mat("AsphaltWheelPolish", "#46484c", rough=0.73, kind="asphalt")
    asphalt_worn = mat("AsphaltWheelWorn", "#4b4d51", rough=0.79, kind="asphalt")
    center_bed = mat("FourLineRumbleBed", "#686050", rough=0.86, kind="asphalt")
    tar_seam = mat("BitumenCrackSeal", "#242526", rough=0.44)
    gutter_conc = mat("GutterConc", "#7c7973", rough=0.82)

    # -------------------------------------------------------------------------
    # Two-Tone Granite Plaza, Curbs, Bullnose Island & Palletized Stone Stacks
    # -------------------------------------------------------------------------
    mortar_dark = mat("MortarBedDark", "#373a3d", rough=0.92)
    lot_apron = mat("LotApron", "#73706a", rough=0.86)
    plaza_light = [
        mat("PlazaGraniteLight0", "#a6a39c", rough=0.74),
        mat("PlazaGraniteLight1", "#9c9891", rough=0.76),
        mat("PlazaGraniteLight2", "#b0aca5", rough=0.72),
        mat("PlazaGraniteLight3", "#928e87", rough=0.78),
    ]
    plaza_dark = [
        mat("PlazaGraniteBand0", "#767572", rough=0.76),
        mat("PlazaGraniteBand1", "#6c6b68", rough=0.78),
    ]
    curb_stones = [
        mat("CurbGranite0", "#918d86", rough=0.75),
        mat("CurbGranite1", "#85817a", rough=0.78),
        mat("CurbGranite2", "#9a968f", rough=0.74),
        mat("CurbGranite3", "#7b7770", rough=0.80),
    ]
    island_yellow = mat("BullnoseYellow", "#d5a135", rough=0.62, kind="paint")
    island_yellow_worn = mat("BullnoseYellowWorn", "#be8f2e", rough=0.68, kind="paint")
    island_white = mat("BullnoseWhite", "#dcd8ce", rough=0.66, kind="paint")
    island_white_worn = mat("BullnoseWhiteWorn", "#c2beb5", rough=0.72, kind="paint")
    island_top = mat("BullnoseCoreStone", "#96928a", rough=0.78)

    pallet_stones = [
        mat("PalletGranite0", "#a09e98", rough=0.78),
        mat("PalletGranite1", "#8e8c86", rough=0.80),
        mat("PalletGranite2", "#aba8a2", rough=0.76),
        mat("PalletGranite3", "#7f7d78", rough=0.82),
    ]
    pallet_wood = mat("PalletTimber", "#7d664a", rough=0.86)
    pallet_wood_dark = mat("PalletTimberDark", "#634f38", rough=0.88)
    strap_band = mat("PalletSteelStrap", "#272b2e", rough=0.45, metal=0.65, kind="metal")

    kiosk_plinth = mat("KioskConcPlinth", "#86837c", rough=0.82)
    kiosk_green = mat("KioskCabinetGreen", "#2f7447", rough=0.48, metal=0.28, kind="paint")
    kiosk_dark = mat("KioskLouverDark", "#1d4a2d", rough=0.56, metal=0.35, kind="metal")
    kiosk_latch = mat("KioskInoxLatch", "#bcc1c6", rough=0.26, metal=0.85, kind="metal")

    lawn_meshes = [
        mat("GapAntiFrostMesh0", "#2f6d5c", rough=0.83),
        mat("GapAntiFrostMesh1", "#397967", rough=0.82),
        mat("GapAntiFrostMesh2", "#255b4c", rough=0.85),
    ]

    # -------------------------------------------------------------------------
    # Road Markings, Beijing White Guardrail, Cast-Iron & 3D Corrugated Hoarding
    # -------------------------------------------------------------------------
    paint_white = mat("PaintThermoWhite", "#e1ded4", rough=0.62, kind="paint")
    paint_faded = mat("PaintThermoWorn", "#c0bdb3", rough=0.70, kind="paint")
    paint_orange = mat("PaintCenterOrange0", "#da9a35", rough=0.60, kind="paint")
    paint_orange_worn = mat("PaintCenterOrange1", "#c2882e", rough=0.67, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.62, kind="paint")
    tactile_yellow_alt = mat("TactileYellowAlt", "#c5952b", rough=0.65, kind="paint")

    white_rail = mat("BranchWhiteRail", "#e8ebed", rough=0.33, metal=0.18, kind="paint")
    rail_shoe = mat("GuardrailShoe", "#46494c", rough=0.54, metal=0.50, kind="metal")
    cast_iron = mat("CastIron", "#474441", rough=0.58, metal=0.54, kind="metal")
    cast_iron_rib = mat("CastIronRib", "#5a544f", rough=0.51, metal=0.60, kind="metal")
    drain_pit = mat("DrainPit", "#1b1c1d", rough=0.92)

    hoard_emerald = [
        mat("HoardEmerald0", "#227a44", rough=0.56, metal=0.22),
        mat("HoardEmerald1", "#29884e", rough=0.54, metal=0.22),
        mat("HoardEmerald2", "#1d6c3c", rough=0.58, metal=0.24),
    ]
    hoard_deep = [
        mat("HoardDeepGreen0", "#1b5d35", rough=0.60, metal=0.24),
        mat("HoardDeepGreen1", "#20683c", rough=0.58, metal=0.24),
    ]
    hoard_frame = mat("HoardSteelFrame", "#163822", rough=0.52, metal=0.40, kind="metal")
    hoard_trim_white = mat("HoardWhitePostTrim", "#dcdfe2", rough=0.44, metal=0.18, kind="paint")
    hoard_olive = [
        mat("HoardCornerOlive0", "#454b43", rough=0.58, metal=0.38, kind="metal"),
        mat("HoardCornerOlive1", "#3a4038", rough=0.61, metal=0.40, kind="metal"),
    ]
    hoard_olive_frame = mat("HoardOliveFrame", "#2a2f29", rough=0.54, metal=0.46, kind="metal")
    haz_yellow = mat("HazardYellow", "#d8aa28", rough=0.56, kind="paint")
    haz_black = mat("HazardBlack", "#1d1f1e", rough=0.72)
    placard_red = mat("PlacardRed", "#b92e28", rough=0.52, kind="paint")
    placard_blue = mat("PlacardBlue", "#25589c", rough=0.52, kind="paint")
    placard_white = mat("PlacardWhite", "#eceee9", rough=0.48, kind="paint")
    lamp_hood = mat("LampHoodMetal", "#25282a", rough=0.46, metal=0.62, kind="metal")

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
    # Greenland Center & POSCO NE parcel ground aprons (Z = 0.0 .. 0.142)
    box_xy(18.25, 186.0, 22.25, 194.5, 0.0, 0.142, lot_apron)
    box_xy(7.50, 18.25, 34.0, 194.5, 0.0, 0.142, lot_apron)
    box_xy(202.0, 214.5, 17.40, 194.5, 0.0, 0.142, lot_apron)
    # Alibaba HQ & Poly International Plaza NW parcel ground apron (lx in [-35.6, -19.2])
    box_xy(-35.6, -24.5, 17.40, 194.5, 0.0, 0.142, lot_apron)
    box_xy(-24.5, -19.20, 56.0, 182.5, 0.0, 0.142, lot_apron)
    # SW residential/office parcel ground apron (ly in [-19.6, -14.5])
    box_xy(-35.6, 186.0, -19.6, -14.50, 0.0, 0.142, lot_apron)
    box_xy(202.0, 214.5, -19.6, -14.50, 0.0, 0.142, lot_apron)

    # Hongtai East St & NE Branch Street Base Asphalt (exact Z = 0.0000, zero overlap; branch terminates at ly=182.50!)
    quad_xy(-35.6, 214.5, -8.20, 17.40, 0.0, asphalt_base)
    quad_xy(-19.20, 4.50, 17.40, 182.50, 0.0, asphalt_base)
    quad_xy(4.50, 7.70, 17.40, 20.60, 0.0, asphalt_base)
    quad_xy(186.0, 202.0, -19.6, -8.20, 0.0, asphalt_base)
    quad_xy(186.0, 202.0, 17.40, 194.5, 0.0, asphalt_base)

    # -------------------------------------------------------------------------
    # 2. 5-LAYER HONGTAI EAST ST & BRANCH-STREET ASPHALT PATINA (Z = 0.0003+)
    # -------------------------------------------------------------------------
    # Concrete gutter strips hugging curbs
    box_xy(-35.5, 185.5, -8.20, -7.92, 0.0003, 0.0014, gutter_conc)
    box_xy(7.7, 185.5, 17.12, 17.40, 0.0003, 0.0014, gutter_conc)
    box_xy(-19.20, -18.92, 17.5, 182.5, 0.0003, 0.0014, gutter_conc)
    box_xy(4.22, 4.50, 20.6, 182.5, 0.0003, 0.0014, gutter_conc)
    box_xy(-19.20, 4.50, 182.22, 182.50, 0.0003, 0.0014, gutter_conc)

    # Dusty auxiliary parking/curb bands & longitudinal paver cold-joints
    box_xy(9.6, 185.0, 13.08, 17.10, 0.0003, 0.0009, asphalt_dust)
    box_xy(-35.0, 185.0, -7.90, -5.05, 0.0003, 0.0009, asphalt_dust)
    for jy in (-4.85, -1.75, 1.65, 5.05, 8.45, 11.65):
        box_xy(-35.0, 185.0, jy - 0.03, jy + 0.03, 0.0003, 0.0011, asphalt_joint)
    for jx_b in (-13.20, -7.20, -1.35):
        box_xy(jx_b - 0.03, jx_b + 0.03, 17.5, 178.0, 0.0003, 0.0011, asphalt_joint)

    # Tar-rimmed utility trench cuts & weathered asphalt patches
    for tx0, tx1, ty0, ty1 in (
        (-2.5, 5.8, 2.2, 4.2),
        (11.5, 19.5, 6.2, 8.2),
        (24.0, 33.5, -3.6, -1.5),
        (-15.5, -9.2, 22.0, 29.5),
        (38.0, 47.0, 9.0, 11.2),
    ):
        box_xy(tx0, tx1, ty0, ty1, 0.0003, 0.0015, asphalt_joint)
        for bx0, bx1, by0, by1 in (
            (tx0 - 0.02, tx1 + 0.02, ty0 - 0.018, ty0 + 0.018),
            (tx0 - 0.02, tx1 + 0.02, ty1 - 0.018, ty1 + 0.018),
            (tx0 - 0.018, tx0 + 0.018, ty0, ty1),
            (tx1 - 0.018, tx1 + 0.018, ty0, ty1),
        ):
            box_xy(bx0, bx1, by0, by1, 0.0006, 0.0027, tar_seam)
    for _ in range(44):
        px = rng.uniform(-32.0, 182.0)
        py = rng.uniform(-7.6, 16.5)
        pw = rng.uniform(2.2, 8.8)
        pl = rng.uniform(0.7, 2.3)
        box_xy(px - pw * 0.5, px + pw * 0.5, max(-7.9, py - pl * 0.5), min(17.0, py + pl * 0.5), 0.0003, 0.0012, asphalt_patch)

    # Low-contrast dual wheel-track tire-polish ribbons on Hongtai East St & NE branch street
    for lane_y in (-3.30, -0.05, 3.15, 6.95, 10.00):
        for w_off in (-0.80, 0.80):
            for x_start, n_s, step_x in ((-26.0, 18, 2.6), (20.0, 22, 2.7), (80.0, 20, 3.0)):
                cy = lane_y + w_off + wear_rng.uniform(-0.04, 0.04)
                v_in, v_out = [], []
                for j in range(n_s):
                    hw = wear_rng.uniform(0.14, 0.22) if 0 < j < n_s - 1 else 0.04
                    cy += wear_rng.uniform(-0.025, 0.025)
                    cx = min(184.0, x_start + j * step_x + wear_rng.uniform(-0.25, 0.25))
                    v_in.extend(((cx, cy - hw, 0.0021), (cx, cy + hw, 0.0021)))
                    v_out.extend(((cx, cy - hw * 1.45, 0.0016), (cx, cy + hw * 1.45, 0.0016)))
                f_q = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_s - 1)]
                mesh_safe(v_out, f_q, asphalt_worn)
                mesh_safe(v_in, f_q, [asphalt_polish if k % 6 != 3 else asphalt_worn for k in range(n_s - 1)])

    for lane_bx in (-15.8, -10.2, -4.3, 1.4):
        for w_off in (-0.75, 0.75):
            cx = lane_bx + w_off
            v_in, v_out = [], []
            n_sb = 22
            for j in range(n_sb):
                hw = wear_rng.uniform(0.13, 0.20) if 0 < j < n_sb - 1 else 0.04
                cx += wear_rng.uniform(-0.02, 0.02)
                cy = 16.0 + j * 3.0 + wear_rng.uniform(-0.2, 0.2)
                v_in.extend(((cx - hw, cy, 0.0021), (cx + hw, cy, 0.0021)))
                v_out.extend(((cx - hw * 1.42, cy, 0.0016), (cx + hw * 1.42, cy, 0.0016)))
            f_qb = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_sb - 1)]
            mesh_safe(v_out, f_qb, asphalt_worn)
            mesh_safe(v_in, f_qb, asphalt_polish)

    # Meandering 3 mm proud bitumen crack-seal snakes in foreground T-junction (step_47 & step_55_nw2!)
    for px, py, dx, dy, steps in (
        (-5.2, 4.2, 0.76, 0.04, 22),
        (1.8, 8.6, 0.72, -0.03, 24),
        (6.4, 2.6, 0.04, 0.46, 18),
        (12.2, -1.2, 0.80, 0.03, 22),
        (-12.5, 7.8, 0.68, 0.05, 20),
        (21.5, 5.4, 0.78, -0.03, 20),
        (-3.5, 11.2, 0.05, 0.55, 16),
    ):
        for _ in range(steps):
            qx = min(190.0, px + dx + wear_rng.uniform(-0.05, 0.05))
            qy = py + dy + wear_rng.uniform(-0.04, 0.04)
            root.beam(clamp_pt(px, py, 0.0028), clamp_pt(qx, qy, 0.0028), wear_rng.uniform(0.016, 0.032), 0.0018, tar_seam)
            px, py = qx, qy

    # -------------------------------------------------------------------------
    # 3. 4-LINE DOUBLE-ORANGE/DOUBLE-WHITE MEDIAN STRIPE, ZEBRA CROSSWALKS,
    #    YELLOW-WHITE 3-SLOPE CHAMFERED BULLNOSE ISLAND & BRANCH GUARDRAIL
    # -------------------------------------------------------------------------
    # Signature 4-stripe Beijing Dawangjing CBD centerline bundle at ly = +5.05 (2 motor lanes ~6.7m from ly=11.80 bullnose island per WJ_02_axis & step_55_nw2!)
    for x_seg0, x_seg1 in ((-35.4, -20.8), (6.8, 184.5), (203.0, 214.2)):
        box_xy(x_seg0, x_seg1, 4.60, 5.50, 0.0004, 0.0016, center_bed)
        xx_c = x_seg0
        xk_i = 0
        while xx_c < x_seg1 - 0.05:
            xn_c = min(x_seg1, xx_c + 3.60)
            mw = paint_white if xk_i % 4 != 2 else paint_faded
            mo = paint_orange if xk_i % 3 != 1 else paint_orange_worn
            box_xy(xx_c + 0.01, xn_c - 0.01, 4.66, 4.77, 0.0006, 0.0035, mw)
            box_xy(xx_c + 0.01, xn_c - 0.01, 4.88, 5.01, 0.0006, 0.0037, mo)
            box_xy(xx_c + 0.01, xn_c - 0.01, 5.09, 5.22, 0.0006, 0.0037, mo)
            box_xy(xx_c + 0.01, xn_c - 0.01, 5.33, 5.44, 0.0006, 0.0035, mw)
            xx_c = xn_c
            xk_i += 1

    # Dashed white lane dividers & solid bike/auxiliary edge lines on Hongtai East St
    for ly_dash in (-1.75, 1.65, 8.45):
        xd = 9.0
        di = 0
        while xd + 3.8 <= 182.0:
            box_xy(xd, xd + 3.8, ly_dash - 0.075, ly_dash + 0.075, 0.0005, 0.0035, paint_faded if (ly_dash < 5.05 and di % 3 == 1) else paint_white)
            xd += 9.2
            di += 1
        xd = -35.2
        while xd + 3.5 <= -21.5:
            box_xy(xd, xd + 3.5, ly_dash - 0.075, ly_dash + 0.075, 0.0005, 0.0035, paint_faded)
            xd += 8.4
    for sy_solid in (-4.85, -7.88, 11.56):
        box_xy(-35.4, -20.8, sy_solid - 0.07, sy_solid + 0.07, 0.0005, 0.0034, paint_white)
        box_xy(8.6, 184.5, sy_solid - 0.07, sy_solid + 0.07, 0.0005, 0.0034, paint_white)

    # NE Auxiliary Parking Stall boxes & T-ticks along ly in [13.20, 16.95] (under white & royal-blue parked SUVs!)
    xp_st = 13.8
    pk_i = 0
    while xp_st + 6.20 <= 176.0:
        xpn = xp_st + 6.20
        pm_s = paint_white if pk_i % 2 == 0 else paint_faded
        box_xy(xp_st - 0.055, xp_st + 0.055, 13.25, 16.85, 0.0005, 0.0035, pm_s)
        box_xy(xp_st, xp_st + 0.85, 13.20, 13.31, 0.0005, 0.0035, pm_s)
        box_xy(xpn - 0.85, xpn, 13.20, 13.31, 0.0005, 0.0035, pm_s)
        if pk_i < 12 and pk_i % 2 == 0:
            root.cylinder((0.5 * (xp_st + xpn), 15.10, 0.0003), (0.5 * (xp_st + xpn), 15.10, 0.0018), 0.42, asphalt_damp, segments=14)
        xp_st = xpn
        pk_i += 1

    # Foreground Zebra Crosswalk across NE Branch Street Mouth (lx in [-18.2, +3.8], ly in [12.5, 16.8], step_47 & step_55!)
    cx_z = -18.1
    zi = 0
    while cx_z + 0.60 <= 3.8:
        box_xy(cx_z, cx_z + 0.60, 12.5, 16.75, 0.0005, 0.0036, paint_white if zi % 3 != 1 else paint_faded)
        cx_z += 1.24
        zi += 1
    box_xy(-18.8, -7.4, 17.85, 18.22, 0.0005, 0.0036, paint_white)

    # Far SE intersection crosswalks & stop bars (lx = 184..202)
    box_xy(184.2, 184.55, -4.85, 4.62, 0.0005, 0.0035, paint_white)
    for x_cw in (186.2, 198.2):
        cy_z = -7.6
        while cy_z + 0.58 <= 16.8:
            box_xy(x_cw, x_cw + 3.6, cy_z, cy_z + 0.58, 0.0005, 0.0035, paint_white)
            cy_z += 1.25

    # Distant NE Branch-Street End Zebra Crosswalk & Stop Bar at ly = 176.5..181.6 (in front of ly=182.5 transverse curb!)
    box_xy(-7.0, 4.25, 176.4, 176.8, 0.0005, 0.0036, paint_white)
    cx_zb = -18.3
    zbi = 0
    while cx_zb + 0.60 <= 3.8:
        box_xy(cx_zb, cx_zb + 0.60, 178.0, 181.6, 0.0005, 0.0036, paint_white if zbi % 3 != 1 else paint_faded)
        cx_zb += 1.24
        zbi += 1

    # NE Branch Street lane dashes & Beijing White Curved-Loop Modular Center Guardrail (lx = -7.20, ly in [18.6, 152.0])
    for bx_d in (-13.2, -1.35):
        yd = 19.5
        while yd + 3.6 <= 174.5:
            box_xy(bx_d - 0.07, bx_d + 0.07, yd, yd + 3.6, 0.0005, 0.0034, paint_white)
            yd += 9.0

    gy = 18.60
    g_end = 152.0
    n_gbays = int(round((g_end - gy) / 2.50))
    g_bl = (g_end - gy) / n_gbays
    for bi in range(n_gbays + 1):
        py = gy + bi * g_bl
        if py <= 84.0:
            bevel_tile(-7.31, -7.09, py - 0.075, py + 0.075, 0.001, 0.048, 0.007, rail_shoe)
            box_xy(-7.234, -7.166, py - 0.034, py + 0.034, 0.048, 0.76, white_rail)
            bevel_tile(-7.243, -7.157, py - 0.043, py + 0.043, 0.76, 0.785, 0.006, white_rail)
            if bi < n_gbays:
                ny_p = py + g_bl
                root.cylinder((-7.20, py + 0.03, 0.16), (-7.20, ny_p - 0.03, 0.16), 0.017, white_rail, segments=8)
                root.cylinder((-7.20, py + 0.03, 0.71), (-7.20, ny_p - 0.03, 0.71), 0.021, white_rail, segments=8)
                mid_y = 0.5 * (py + ny_p)
                root.cylinder((-7.20, mid_y, 0.16), (-7.20, mid_y, 0.71), 0.014, white_rail, segments=6)
                r_z, r_y, z_mid = 0.27, min(0.46, (g_bl - 0.22) * 0.24), 0.435
                for cy_arc, sgn_a in ((py + 0.06, 1.0), (mid_y - 0.02, -1.0), (mid_y + 0.02, 1.0), (ny_p - 0.06, -1.0)):
                    prev_a = (-7.20, cy_arc, z_mid - r_z)
                    for ci_a in range(1, 7):
                        th = math.pi * ci_a / 6.0
                        cur_a = (-7.20, cy_arc + sgn_a * math.sin(th) * r_y, z_mid - math.cos(th) * r_z)
                        root.cylinder(prev_a, cur_a, 0.013, white_rail, segments=6)
                        prev_a = cur_a
        else:
            box_xy(-7.29, -7.11, py - 0.065, py + 0.065, 0.001, 0.045, rail_shoe)
            box_xy(-7.232, -7.168, py - 0.032, py + 0.032, 0.045, 0.77, white_rail)
    box_xy(-7.218, -7.182, 84.0, g_end, 0.145, 0.180, white_rail)
    box_xy(-7.216, -7.184, 84.0, g_end, 0.425, 0.455, white_rail)
    box_xy(-7.220, -7.180, 84.0, g_end, 0.695, 0.730, white_rail)

    # SIGNATURE YELLOW-AND-WHITE 3-SLOPE CHAMFERED BULLNOSE SEPARATOR ISLAND
    # (lx in [9.00, 178.0], ly in [11.80, 13.00], Z = 0.0 .. 0.182 m — step_47 & step_51_se2 foreground!)
    bn_cx, bn_cy, bn_r = 9.60, 12.40, 0.60
    r_bn_in = bn_r - 0.24
    n_bn = 16
    for i in range(n_bn):
        a0 = 0.5 * math.pi + math.pi * (i / n_bn) + 0.008
        a1 = 0.5 * math.pi + math.pi * ((i + 1) / n_bn) - 0.008
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        cham = 0.026
        p0 = (
            (bn_cx + c0 * r_bn_in, bn_cy + s0 * r_bn_in, 0.001),
            (bn_cx + c0 * bn_r, bn_cy + s0 * bn_r, 0.001),
            (bn_cx + c0 * bn_r, bn_cy + s0 * bn_r, 0.182 - cham),
            (bn_cx + c0 * (bn_r - cham), bn_cy + s0 * (bn_r - cham), 0.182),
            (bn_cx + c0 * r_bn_in, bn_cy + s0 * r_bn_in, 0.182),
        )
        p1 = (
            (bn_cx + c1 * r_bn_in, bn_cy + s1 * r_bn_in, 0.001),
            (bn_cx + c1 * bn_r, bn_cy + s1 * bn_r, 0.001),
            (bn_cx + c1 * bn_r, bn_cy + s1 * bn_r, 0.182 - cham),
            (bn_cx + c1 * (bn_r - cham), bn_cy + s1 * (bn_r - cham), 0.182),
            (bn_cx + c1 * r_bn_in, bn_cy + s1 * r_bn_in, 0.182),
        )
        c_faces = ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 0, 5, 6), (2, 1, 6, 7), (3, 2, 7, 8), (4, 3, 8, 9), (0, 4, 9, 5))
        bm_n = (island_yellow if i % 4 < 2 else island_white)
        mesh_safe(list(p0) + list(p1), c_faces, bm_n)
        fan_pts = (
            (bn_cx, bn_cy, 0.002),
            (bn_cx + c0 * (r_bn_in - 0.005), bn_cy + s0 * (r_bn_in - 0.005), 0.002),
            (bn_cx + c1 * (r_bn_in - 0.005), bn_cy + s1 * (r_bn_in - 0.005), 0.002),
            (bn_cx, bn_cy, 0.175),
            (bn_cx + c0 * (r_bn_in - 0.005), bn_cy + s0 * (r_bn_in - 0.005), 0.175),
            (bn_cx + c1 * (r_bn_in - 0.005), bn_cy + s1 * (r_bn_in - 0.005), 0.175),
        )
        mesh_safe(fan_pts, [(3, 4, 5), (1, 2, 5, 4)], island_top)

    xb_i = 9.60
    seg_k = 0
    while xb_i < 177.95:
        step_b = 0.72 if xb_i < 82.0 else 1.50
        xbn = min(178.0, xb_i + step_b)
        if seg_k % 2 == 0:
            bm = island_yellow if seg_k % 6 != 2 else island_yellow_worn
        else:
            bm = island_white if seg_k % 5 != 3 else island_white_worn
        # Scupper drainage break at lx = 11.76..12.48 (visible in step_47 right under lamppost!)
        is_scupper = (seg_k == 3)
        z_curb_b = 0.045 if is_scupper else 0.182
        curb_stone_x(xb_i + 0.004, xbn - 0.004, 11.80, 12.04, 0.001, z_curb_b, bm)
        curb_stone_x(xb_i + 0.004, xbn - 0.004, 13.00, 12.76, 0.001, z_curb_b, bm)
        if xb_i < 82.0:
            bevel_tile(xb_i + 0.008, xbn - 0.008, 12.045, 12.755, 0.145 if not is_scupper else 0.01, 0.176 if not is_scupper else 0.042, 0.008, island_top)
        else:
            box_xy(xb_i + 0.006, xbn - 0.006, 12.045, 12.755, 0.002, 0.175, island_top)
        xb_i = xbn
        seg_k += 1
    box_xy(9.60, 82.0, 12.04, 12.76, 0.001, 0.146, mortar_dark)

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

    def add_storm_drain_y(cx: float, cy: float) -> None:
        box_xy(cx - 0.26, cx + 0.26, cy - 0.52, cy + 0.52, 0.0004, 0.0018, asphalt_damp)
        box_xy(cx - 0.19, cx + 0.19, cy - 0.42, cy + 0.42, 0.0005, 0.0055, gutter_conc)
        box_xy(cx - 0.15, cx + 0.15, cy - 0.37, cy + 0.37, 0.0006, 0.0040, drain_pit)
        for y_fr in (cy - 0.38, cy + 0.35):
            box_xy(cx - 0.16, cx + 0.16, y_fr, y_fr + 0.03, 0.002, 0.010, cast_iron)
        for x_fr in (cx - 0.16, cx + 0.135):
            box_xy(x_fr, x_fr + 0.025, cy - 0.38, cy + 0.38, 0.002, 0.010, cast_iron)
        for k in range(12):
            by = cy - 0.315 + k * 0.0573
            box_xy(cx - 0.14, cx + 0.14, by - 0.012, by + 0.012, 0.0045, 0.0105, cast_iron_rib)

    for mx, my in ((5.2, 6.7), (14.2, 9.8), (-4.8, 3.2), (22.5, 3.4), (20.4, 14.8), (36.0, 9.8), (-10.5, 22.0)):
        add_manhole(mx, my, 0.37)
    for sx_d in range(13, 118, 16):
        add_storm_drain_x(float(sx_d), 17.24)
    for sy_b in (24.0, 40.0, 58.0):
        add_storm_drain_y(4.36, sy_b)
        add_storm_drain_y(-19.06, sy_b)

    # -------------------------------------------------------------------------
    # 4. 3D BEVEL GRANITE CORNER PLAZA & SIDEWALKS (Z = 0.150m), 0.60m 3-SLOPE
    #    CHAMFERED GRANITE CURBS & UNBROKEN 0.40m 3D YELLOW TACTILE TILES
    # -------------------------------------------------------------------------
    # Dark mortar beds under visible sidewalks & corner forecourts
    box_xy(7.70, 185.5, 17.40, 22.25, 0.0, 0.143, mortar_dark)
    box_xy(4.50, 18.25, 20.60, 34.00, 0.0, 0.143, mortar_dark)
    box_xy(46.30, 58.70, 22.20, 29.20, 0.0, 0.143, mortar_dark)
    box_xy(4.50, 7.50, 34.00, 182.50, 0.0, 0.143, mortar_dark)
    box_xy(-24.5, 7.50, 182.50, 194.5, 0.0, 0.143, mortar_dark)
    box_xy(-35.6, -19.20, 11.80, 17.40, 0.0, 0.143, mortar_dark)
    box_xy(-24.5, -19.20, 17.40, 56.00, 0.0, 0.143, mortar_dark)
    box_xy(-35.6, 186.0, -14.50, -8.20, 0.0, 0.143, mortar_dark)
    box_xy(202.0, 214.5, -14.50, -8.20, 0.0, 0.143, mortar_dark)

    # Rounded T-junction Corner Curb (R = 3.20 m centered at (7.70, 20.60)) with 3-slope chamfer & crosswalk ramp
    rc_x, rc_y, rc_r = 7.70, 20.60, 3.20
    r_rc_in = rc_r - 0.26
    n_rc = 16
    for i in range(n_rc):
        a0 = math.pi + 0.5 * math.pi * (i / n_rc) + 0.004
        a1 = math.pi + 0.5 * math.pi * ((i + 1) / n_rc) - 0.004
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        is_ramp_c = (i < 5)
        zt_rc = 0.034 if is_ramp_c else 0.156
        cham = 0.010 if is_ramp_c else 0.026
        p0 = (
            (rc_x + c0 * r_rc_in, rc_y + s0 * r_rc_in, 0.0),
            (rc_x + c0 * rc_r, rc_y + s0 * rc_r, 0.0),
            (rc_x + c0 * rc_r, rc_y + s0 * rc_r, zt_rc - cham),
            (rc_x + c0 * (rc_r - cham), rc_y + s0 * (rc_r - cham), zt_rc),
            (rc_x + c0 * r_rc_in, rc_y + s0 * r_rc_in, zt_rc),
        )
        p1 = (
            (rc_x + c1 * r_rc_in, rc_y + s1 * r_rc_in, 0.0),
            (rc_x + c1 * rc_r, rc_y + s1 * rc_r, 0.0),
            (rc_x + c1 * rc_r, rc_y + s1 * rc_r, zt_rc - cham),
            (rc_x + c1 * (rc_r - cham), rc_y + s1 * (rc_r - cham), zt_rc),
            (rc_x + c1 * r_rc_in, rc_y + s1 * r_rc_in, zt_rc),
        )
        c_faces = ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 0, 5, 6), (2, 1, 6, 7), (3, 2, 7, 8), (4, 3, 8, 9), (0, 4, 9, 5))
        mesh_safe(list(p0) + list(p1), c_faces, curb_stones[i % 4])
        fan_pts = (
            (rc_x, rc_y, 0.143),
            (rc_x + c0 * (r_rc_in - 0.01), rc_y + s0 * (r_rc_in - 0.01), 0.143),
            (rc_x + c1 * (r_rc_in - 0.01), rc_y + s1 * (r_rc_in - 0.01), 0.143),
            (rc_x, rc_y, 0.150),
            (rc_x + c0 * (r_rc_in - 0.02), rc_y + s0 * (r_rc_in - 0.02), 0.150),
            (rc_x + c1 * (r_rc_in - 0.02), rc_y + s1 * (r_rc_in - 0.02), 0.150),
        )
        mesh_safe(fan_pts, [(3, 4, 5), (1, 2, 5, 4)], plaza_light[i % 4])

    # 0.60 m 3-slope chamfered granite curbstones along Hongtai East St NE curb (ly=17.40), Branch East (lx=4.50) & Alibaba West (lx=-19.20)
    ci = 0
    xc = 7.70
    while xc < 185.45:
        step_c = 0.60 if xc < 86.0 else 1.80
        xn = min(185.5, xc + step_c)
        curb_stone_x(xc + 0.0035, xn - 0.0035, 17.40, 17.66, 0.0, 0.156, curb_stones[ci % 4])
        xc = xn
        ci += 1

    yc = 20.60
    while yc < 182.45:
        step_c = 0.60 if yc < 68.0 else 1.80
        yn = min(182.50, yc + step_c)
        curb_stone_y(4.50, 4.76, yc + 0.0035, yn - 0.0035, 0.0, 0.156, curb_stones[ci % 4])
        yc = yn
        ci += 1

    yc = 11.80
    while yc < 182.45:
        step_c = 0.60 if yc < 58.0 else 1.80
        yn = min(182.50, yc + step_c)
        is_ramp_w = (12.4 <= yc <= 16.8)
        curb_stone_y(-19.20, -19.46, yc + 0.0035, yn - 0.0035, 0.0, 0.034 if is_ramp_w else 0.156, curb_stones[ci % 4])
        yc = yn
        ci += 1

    # Transverse chamfered granite curb & sidewalk apron across NE branch-street end at ly = 182.50
    xc_t = -19.20
    while xc_t < 4.45:
        xn_t = min(4.50, xc_t + 1.20)
        curb_stone_x(xc_t + 0.0035, xn_t - 0.0035, 182.50, 182.76, 0.0, 0.156, curb_stones[ci % 4])
        xc_t = xn_t
        ci += 1

    xc_a = -35.5
    while xc_a < -19.25:
        xn_a = min(-19.20, xc_a + 0.60)
        curb_stone_x(xc_a + 0.0035, xn_a - 0.0035, 17.40, 17.14, 0.0, 0.156, curb_stones[ci % 4])
        xc_a = xn_a
        ci += 1

    # Far/SW sidewalk curbstones & modular slabs
    box_xy(-35.5, 185.5, -8.46, -8.20, 0.0, 0.155, curb_stones[1])
    box_xy(202.0, 214.5, -8.46, -8.20, 0.0, 0.155, curb_stones[1])
    box_xy(-35.6, 186.0, -14.50, -8.46, 0.143, 0.150, plaza_light[1])
    box_xy(202.0, 214.5, -14.50, -8.46, 0.143, 0.150, plaza_light[0])
    box_xy(118.0, 185.5, 17.665, 22.25, 0.143, 0.150, plaza_light[1])
    box_xy(4.765, 7.50, 62.0, 182.50, 0.143, 0.150, plaza_light[0])
    box_xy(-24.5, 7.50, 182.76, 194.5, 0.143, 0.150, plaza_light[1])

    # Unbroken 0.40 m 3D ribbed & 3x3-blistered yellow tactile tiles (盲道)
    def add_tactile_tile(xc_t: float, yc_t: float, zt: float, axis_x: bool, blister: bool) -> None:
        tm = tactile_yellow if int(round((xc_t + yc_t + 100.0) * 2.5)) % 2 == 0 else tactile_yellow_alt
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

    # Hongtai East St NE tactile path along yc = 20.35 (3D tiles lx=5.80..98.0, unbroken bar 98.0..185.0)
    box_xy(5.60, 185.0, 20.16, 20.54, 0.143, 0.150, tactile_yellow_alt)
    xt = 5.80
    while xt <= 98.0:
        is_bl = (xt <= 6.30) or (46.2 <= xt <= 58.8)
        add_tactile_tile(xt, 20.35, 0.154, axis_x=True, blister=is_bl)
        xt += 0.40
    box_xy(98.20, 185.0, 20.17, 20.53, 0.145, 0.154, tactile_yellow)
    # Ramp spur connecting corner junction (5.80, 20.35) to zebra crosswalk ramp (4.90..5.40, 19.95)
    for rx_sp in (5.00, 5.40):
        add_tactile_tile(rx_sp, 20.35, 0.154, axis_x=True, blister=True)

    # NE Branch East tactile path along xc = 5.80 (3D tiles ly=20.75..58.0, unbroken bar 58.0..183.8)
    box_xy(5.61, 5.99, 20.55, 183.8, 0.143, 0.150, tactile_yellow_alt)
    yt = 20.75
    while yt <= 58.0:
        add_tactile_tile(5.80, yt, 0.154, axis_x=False, blister=(yt <= 21.2))
        yt += 0.40
    box_xy(5.62, 5.98, 58.2, 183.8, 0.145, 0.154, tactile_yellow)

    # Alibaba West Branch tactile path along xc = -20.80 (3D tiles ly=12.6..48.0, unbroken bar 48.0..183.8 + transverse link)
    box_xy(-20.99, -20.61, 12.4, 183.8, 0.143, 0.150, tactile_yellow_alt)
    yt_w = 12.60
    while yt_w <= 48.0:
        add_tactile_tile(-20.80, yt_w, 0.154, axis_x=False, blister=(yt_w <= 16.8))
        yt_w += 0.40
    box_xy(-20.98, -20.62, 48.2, 183.8, 0.145, 0.154, tactile_yellow)
    box_xy(-20.98, 5.98, 183.42, 183.78, 0.145, 0.154, tactile_yellow)
    box_xy(-35.4, 185.0, -10.28, -9.92, 0.145, 0.154, tactile_yellow)

    # Helper for two-tone architectural granite paver pattern
    def granite_paver_mat(xm: float, ym: float, rk: int, ck: int) -> int:
        # Subtle dark-grey architectural border/grid bands every 3.6 m matching Beijing CBD plazas
        if abs((xm / 3.6) - round(xm / 3.6)) < 0.065 or abs(((ym - 17.66) / 3.6) - round((ym - 17.66) / 3.6)) < 0.075:
            return plaza_dark[(rk + ck) % 2]
        return plaza_light[(rk * 3 + ck) % 4]

    def fill_granite_bevel(
        xa: float,
        xb: float,
        ya: float,
        yb: float,
        pw: float,
        ph: float,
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
                            0.143,
                            0.150 + rng.uniform(-0.0010, 0.0010),
                            0.005,
                            granite_paver_mat(xm, ym, rk, ck),
                        )
                xx += pw
                ck += 1
            yy += ph
            rk += 1

    # Zone 1: Hongtai East St Foreground & Midground Sidewalk (lx in [7.70, 68.5], ly in [17.665, 22.18])
    fill_granite_bevel(
        7.70,
        68.50,
        17.665,
        22.18,
        0.22,
        0.15,
        skip_fn=lambda xm, ym: (20.14 <= ym <= 20.56),
    )
    # Zone 1B: POSCO Sidewalk Continuation visible in Offset (lx in [68.5, 118.0], ly in [17.665, 22.18])
    fill_granite_bevel(
        68.50,
        118.0,
        17.665,
        22.18,
        0.35,
        0.24,
        skip_fn=lambda xm, ym: (20.14 <= ym <= 20.56 and xm <= 98.3),
    )

    # Zone 2: Wide T-Junction Corner Plaza Apron & NE Branch East Walk (clipped cleanly to olive return hoarding!)
    def skip_corner_plaza(xm: float, ym: float) -> bool:
        if xm < 7.70 and ym < 20.60 and math.hypot(xm - 7.70, ym - 20.60) >= 2.93:
            return True
        if 20.14 <= ym <= 20.56 and 4.78 <= xm <= 7.75:
            return True
        if 5.59 <= xm <= 6.01 and ym >= 20.15:
            return True
        # Olive-charcoal hoarding return line from (18.20, 22.20) -> (16.50, 22.45) -> (12.40, 33.80)
        if ym >= 22.20:
            x_hoard_lim = 16.50 - (ym - 22.45) * (4.10 / 11.35) if ym >= 22.45 else 18.20 - (ym - 22.20) * (1.70 / 0.25)
            if xm > x_hoard_lim + 0.05:
                return True
        return False

    fill_granite_bevel(4.765, 18.25, 19.60, 33.80, 0.25, 0.175, skip_fn=skip_corner_plaza)
    fill_granite_bevel(4.765, 7.50, 33.80, 62.00, 0.28, 0.20, skip_fn=lambda xm, ym: (5.59 <= xm <= 6.01))

    # Zone 2B: Podium Entrance Gap Forecourt (lx in [46.40, 58.60], ly in [22.18, 29.00], step_51_se2 center!)
    def in_gap_mesh_mound(xm: float, ym: float) -> bool:
        if 47.4 <= xm <= 56.8 and 24.3 <= ym <= 28.3:
            ux = (xm - 52.1) / 4.6
            uy = (ym - 26.3) / 1.9
            return (ux * ux + uy * uy) <= 0.96
        return False

    fill_granite_bevel(46.40, 58.60, 22.18, 29.00, 0.30, 0.22, skip_fn=in_gap_mesh_mound)

    # Subtle 3D wrinkled teal-green anti-frost mesh bed in the podium entrance gap (visible in step_51_se2!)
    gmc_x, gmc_y, gm_rx, gm_ry = 52.1, 26.3, 4.6, 1.9
    gn_r, gn_a = 10, 28
    gm_verts = [(gmc_x, gmc_y, 0.41)]
    for ri_g in range(1, gn_r + 1):
        rf_g = ri_g / gn_r
        h_g = 0.24 * max(0.0, 1.0 - (rf_g ** 2.3))
        for ai_g in range(gn_a):
            ang_g = 2.0 * math.pi * ai_g / gn_a
            px_g = gmc_x + math.cos(ang_g) * gm_rx * rf_g
            py_g = gmc_y + math.sin(ang_g) * gm_ry * rf_g
            wr_g = (1.0 - rf_g * 0.6) * 0.014 * math.sin(px_g * 2.1 + py_g * 1.6)
            gm_verts.append((px_g, py_g, 0.165 + h_g + wr_g))
    gm_faces, gm_mats = [], []
    for ai_g in range(gn_a):
        gm_faces.append((0, 1 + ai_g, 1 + (ai_g + 1) % gn_a))
        gm_mats.append(lawn_meshes[ai_g % 3])
    for ri_g in range(1, gn_r):
        b0 = 1 + (ri_g - 1) * gn_a
        b1 = 1 + ri_g * gn_a
        for ai_g in range(gn_a):
            an_g = (ai_g + 1) % gn_a
            gm_faces.append((b0 + ai_g, b1 + ai_g, b1 + an_g, b0 + an_g))
            gm_mats.append(lawn_meshes[(ri_g + ai_g // 2) % 3])
    mesh_safe(gm_verts, gm_faces, gm_mats, smooth=True)

    # Zone 3: Alibaba HQ Corner Sidewalk Apron across NE Branch Street (step_47 left & step_55_nw2 foreground!)
    fill_granite_bevel(
        -24.50,
        -19.465,
        11.80,
        52.00,
        0.34,
        0.24,
        skip_fn=lambda xm, ym: (-21.01 <= xm <= -20.59 and ym >= 12.35),
    )
    fill_granite_bevel(-35.40, -24.50, 11.80, 17.13, 0.36, 0.26)

    # -------------------------------------------------------------------------
    # 5. 5 DETAILED PALLETIZED GRANITE BLOCK STACKS & LOUVERED GREEN KIOSK
    #    (ZERO green placeholder cubes — true slatted skids, 3D blocks & straps!)
    # -------------------------------------------------------------------------
    def add_granite_pallet_stack(cx: float, cy: float, pw: float, pd: float, n_courses: int, yaw_deg: float) -> None:
        # Timber pallet skid base (Z = 0.150 .. 0.255): 3 stringer beams + 5 top deck boards + 3 bottom runners
        th = math.radians(yaw_deg)
        ct, st = math.cos(th), math.sin(th)

        def loc_pt(ux: float, uy: float, uz: float) -> tuple[float, float, float]:
            return (cx + ux * ct - uy * st, cy + ux * st + uy * ct, uz)

        def rot_beam_x(x_a: float, x_b: float, y_c: float, z_c: float, w_y: float, h_z: float, m_b: int) -> None:
            root.beam(loc_pt(x_a, y_c, z_c), loc_pt(x_b, y_c, z_c), w_y, h_z, m_b)

        def rot_beam_y(x_c: float, y_a: float, y_b: float, z_c: float, w_x: float, h_z: float, m_b: int) -> None:
            root.beam(loc_pt(x_c, y_a, z_c), loc_pt(x_c, y_b, z_c), w_x, h_z, m_b)

        hw, hd = pw * 0.5, pd * 0.5
        for sy_r in (-hd + 0.08, 0.0, hd - 0.08):
            rot_beam_x(-hw, hw, sy_r, 0.160, 0.11, 0.020, pallet_wood_dark)
        for sx_s in (-hw + 0.09, 0.0, hw - 0.09):
            rot_beam_y(sx_s, -hd, hd, 0.198, 0.09, 0.056, pallet_wood_dark)
        for dk in range(5):
            yd_k = -hd + 0.07 + dk * ((pd - 0.14) / 4.0)
            rot_beam_x(-hw, hw, yd_k, 0.237, 0.12, 0.022, pallet_wood)

        # Individual 3D bevel-edged granite curb/paver blocks stacked in alternating cross-bonded courses!
        ch = 0.098
        z_base = 0.248
        for ck_l in range(n_courses):
            zb_c = z_base + ck_l * ch + 0.002
            zt_c = z_base + (ck_l + 1) * ch - 0.003
            n_bx = 4 if ck_l % 2 == 0 else 3
            n_by = 3 if ck_l % 2 == 0 else 4
            bw_u = (pw - 0.04) / n_bx
            bd_u = (pd - 0.04) / n_by
            for ix in range(n_bx):
                for iy in range(n_by):
                    ux0 = -hw + 0.02 + ix * bw_u + 0.004
                    ux1 = ux0 + bw_u - 0.008
                    uy0 = -hd + 0.02 + iy * bd_u + 0.004
                    uy1 = uy0 + bd_u - 0.008
                    bev_s = 0.006
                    p_b = (
                        loc_pt(ux0, uy0, zb_c),
                        loc_pt(ux1, uy0, zb_c),
                        loc_pt(ux1, uy1, zb_c),
                        loc_pt(ux0, uy1, zb_c),
                        loc_pt(ux0 + bev_s, uy0 + bev_s, zt_c),
                        loc_pt(ux1 - bev_s, uy0 + bev_s, zt_c),
                        loc_pt(ux1 - bev_s, uy1 - bev_s, zt_c),
                        loc_pt(ux0 + bev_s, uy1 - bev_s, zt_c),
                    )
                    mesh_safe(p_b, _BEVEL_FACES, pallet_stones[(ck_l + ix * 2 + iy) % 4])

        # Tight steel/PET strapping bands wrapping vertically & horizontally around the stone stack
        z_top_st = z_base + n_courses * ch
        for sx_st in (-hw * 0.52, hw * 0.52):
            rot_beam_y(sx_st, -hd - 0.006, hd + 0.006, z_top_st + 0.004, 0.018, 0.006, strap_band)
            for sy_side in (-hd - 0.004, hd + 0.004):
                root.beam(loc_pt(sx_st, sy_side, 0.195), loc_pt(sx_st, sy_side, z_top_st + 0.004), 0.018, 0.006, strap_band)
        z_mid_st = 0.5 * (z_base + z_top_st)
        for sy_h in (-hd - 0.005, hd + 0.005):
            rot_beam_x(-hw - 0.005, hw + 0.005, sy_h, z_mid_st, 0.006, 0.018, strap_band)
        for sx_h in (-hw - 0.005, hw + 0.005):
            rot_beam_y(sx_h, -hd - 0.005, hd + 0.005, z_mid_st, 0.006, 0.018, strap_band)

    # 5 corner granite stone pallets matching step_47, step_55_nw2 & WJ_detail_02 ((8.5..14.5, 18.2..21.5))
    for px_p, py_p, pw_p, pd_p, nc_p, yaw_p in (
        (8.75, 18.95, 1.04, 0.94, 6, 3.5),
        (10.05, 18.80, 1.08, 0.96, 7, -2.0),
        (11.38, 19.08, 1.02, 0.94, 6, 4.0),
        (9.65, 20.95, 1.08, 1.00, 8, -3.0),
        (13.35, 21.15, 1.36, 1.16, 11, 1.5),
    ):
        add_granite_pallet_stack(px_p, py_p, pw_p, pd_p, nc_p, yaw_p)

    # Detailed Louvered Dark-Green Electrical Transformer Kiosk on Concrete Plinth at (16.45, 18.85)
    kx0, kx1, ky0, ky1 = 15.77, 17.13, 18.43, 19.27
    bevel_tile(kx0 - 0.08, kx1 + 0.08, ky0 - 0.08, ky1 + 0.08, 0.150, 0.245, 0.014, kiosk_plinth)
    box_xy(kx0, kx1, ky0, ky1, 0.245, 1.16, kiosk_green)
    # Overhanging pitched/chamfered rain-drip roof cap
    bevel_tile(kx0 - 0.055, kx1 + 0.055, ky0 - 0.055, ky1 + 0.055, 1.16, 1.225, 0.025, kiosk_green)
    # Recessed twin cabinet doors on street (-Y) & plaza (+Y) faces + 8-slat ventilation louver grilles + inox latches
    for door_xc in (kx0 + 0.35, kx1 - 0.35):
        for y_face, dy_out in ((ky0, -1.0), (ky1, 1.0)):
            yf0 = y_face + dy_out * 0.014
            box_xy(door_xc - 0.26, door_xc + 0.26, min(y_face, yf0), max(y_face, yf0), 0.31, 1.09, kiosk_dark)
            box_xy(door_xc - 0.24, door_xc + 0.24, min(y_face, yf0 + dy_out * 0.005), max(y_face, yf0 + dy_out * 0.005), 0.33, 1.07, kiosk_green)
            for lk_v in range(7):
                zl_v = 0.76 + lk_v * 0.038
                box_xy(door_xc - 0.18, door_xc + 0.18, yf0 - 0.008, yf0 + 0.008, zl_v, zl_v + 0.016, kiosk_dark)
        box_xy(door_xc + (0.19 if door_xc < 16.45 else -0.23), door_xc + (0.23 if door_xc < 16.45 else -0.19), ky0 - 0.028, ky0 - 0.012, 0.66, 0.75, kiosk_latch)
    # Hazard voltage badge on left door
    box_xy(kx0 + 0.28, kx0 + 0.42, ky0 - 0.024, ky0 - 0.016, 0.54, 0.64, haz_yellow)

    # -------------------------------------------------------------------------
    # 6. TRUE 3D TRAPEZOIDAL-CORRUGATED EMERALD-GREEN SITE HOARDING (ly = 22.22,
    #    with step_51_se2 Entrance Gap [46.4..58.6]) + DARK OLIVE NW RETURN HOARDING
    # -------------------------------------------------------------------------
    def build_corrugated_panel_seg(
        x_a: float,
        y_a: float,
        x_b: float,
        y_b: float,
        z_bot: float,
        z_top: float,
        amp: float,
        panel_mat: int,
        frame_mat: int,
        post_trim_mat: int | None,
        add_hazard: bool,
        add_lamp: bool,
        placard_kind: int,
    ) -> None:
        dx, dy = x_b - x_a, y_b - y_a
        seg_len = math.hypot(dx, dy)
        if seg_len < 0.15:
            return
        ux, uy = dx / seg_len, dy / seg_len
        # Outward street-facing normal (-Y when running +X)
        nx, ny = uy, -ux

        # True 3D trapezoidal vertical corrugations: 4 profile vertices per 0.13 m pitch!
        pitch = 0.13
        n_waves = max(2, int(round((seg_len - 0.08) / pitch)))
        wp = (seg_len - 0.08) / n_waves
        # Sub-stations within one wave: (fraction, normal_offset) -> crisp flat crests & flat troughs with 45-deg webs!
        sub_prof = ((0.00, -amp), (0.20, -amp), (0.32, amp), (0.70, amp), (0.82, -amp))
        p_verts = []
        for wi in range(n_waves):
            s_base = 0.04 + wi * wp
            pts_sub = sub_prof[:-1] if wi < n_waves - 1 else sub_prof
            for sf, noff in pts_sub:
                s = s_base + sf * wp
                px = x_a + ux * s + nx * noff
                py = y_a + uy * s + ny * noff
                p_verts.append((px, py, z_bot))
                p_verts.append((px, py, z_top))
        n_cols = len(p_verts) // 2
        p_faces = [(2 * k, 2 * (k + 1), 2 * (k + 1) + 1, 2 * k + 1) for k in range(n_cols - 1)]
        mesh_safe(p_verts, p_faces, panel_mat)

        # Top & bottom steel C-channels + intermediate horizontal stiffening walers + vertical steel post
        root.beam((x_a, y_a, z_top + 0.025), (x_b, y_b, z_top + 0.025), 0.10, 0.055, frame_mat)
        root.beam((x_a, y_a, z_bot - 0.020), (x_b, y_b, z_bot - 0.020), 0.10, 0.045, frame_mat)
        for z_w in (1.00, 1.64):
            root.beam(
                (x_a + ux * 0.04 + nx * (amp + 0.008), y_a + uy * 0.04 + ny * (amp + 0.008), z_w),
                (x_b - ux * 0.04 + nx * (amp + 0.008), y_b - uy * 0.04 + ny * (amp + 0.008), z_w),
                0.020,
                0.026,
                frame_mat,
            )
        p_mat_col = post_trim_mat if post_trim_mat is not None else frame_mat
        root.beam((x_a, y_a, 0.15), (x_a, y_a, z_top + 0.06), 0.085, 0.085, frame_mat)
        box_xy(x_a - 0.045, x_a + 0.045, y_a - 0.052, y_a + 0.052, 0.15, z_top + 0.06, p_mat_col)
        # Rear raking steel wind-brace strut behind hoarding panel
        root.beam(
            (x_a - nx * 0.04, y_a - ny * 0.04, 1.85),
            (x_a - nx * 0.68, y_a - ny * 0.68, 0.16),
            0.042,
            0.042,
            frame_mat,
        )

        # Overhanging black gooseneck floodlight arm mounted at post top (WJ_detail_02 & step_51_se2!)
        if add_lamp:
            lx_p, ly_p = x_a + ux * 0.5 * seg_len, y_a + uy * 0.5 * seg_len
            root.cylinder((lx_p, ly_p, z_top + 0.04), (lx_p, ly_p, z_top + 0.36), 0.018, haz_black, segments=6)
            tip_x, tip_y = lx_p + nx * 0.42, ly_p + ny * 0.42
            root.cylinder((lx_p, ly_p, z_top + 0.36), (tip_x, tip_y, z_top + 0.44), 0.015, haz_black, segments=6)
            box_xy(tip_x - 0.08, tip_x + 0.08, tip_y - 0.06, tip_y + 0.06, z_top + 0.39, z_top + 0.45, lamp_hood)

        # Civic safety / no-parking placard mounted on upper hoarding face (visible in step_51_se2!)
        if placard_kind > 0:
            pc_s = 0.50 * seg_len
            px_c = x_a + ux * pc_s + nx * (amp + 0.016)
            py_c = y_a + uy * pc_s + ny * (amp + 0.016)
            pm_hdr = placard_red if placard_kind == 1 else placard_blue
            root.beam(
                (px_c - ux * 0.28, py_c - uy * 0.28, 1.82),
                (px_c + ux * 0.28, py_c + uy * 0.28, 1.82),
                0.016,
                0.36,
                placard_white,
            )
            root.beam(
                (px_c - ux * 0.26, py_c - uy * 0.26, 1.93),
                (px_c + ux * 0.26, py_c + uy * 0.26, 1.93),
                0.020,
                0.10,
                pm_hdr,
            )

        # 3D 45-degree Yellow-and-Black Diagonal Hazard Chevron Base Skirt (Z = 0.150 .. 0.345)
        if add_hazard:
            root.beam((x_a, y_a, 0.248), (x_b, y_b, 0.248), 0.082, 0.195, haz_black)
            sw_st = 0.16
            sh_st = 0.19
            n_st = int(seg_len / sw_st) + 2
            off_n = 0.044
            for sk in range(-1, n_st):
                if sk % 2 != 0:
                    continue
                sb0 = max(0.0, min(seg_len, sk * sw_st))
                sb1 = max(0.0, min(seg_len, (sk + 1) * sw_st))
                st0 = max(0.0, min(seg_len, sk * sw_st - sh_st))
                st1 = max(0.0, min(seg_len, (sk + 1) * sw_st - sh_st))
                if (sb1 - sb0) < 0.015 and (st1 - st0) < 0.015:
                    continue
                pts_h = []
                for sv_c, zv_c in ((sb0, 0.153), (sb1, 0.153), (st1, 0.340), (st0, 0.340)):
                    px_h = x_a + ux * sv_c + nx * off_n
                    py_h = y_a + uy * sv_c + ny * off_n
                    if not pts_h or math.hypot(px_h - pts_h[-1][0], py_h - pts_h[-1][1]) > 1e-4 or abs(zv_c - pts_h[-1][2]) > 1e-4:
                        pts_h.append((px_h, py_h, zv_c))
                if len(pts_h) >= 3:
                    mesh_safe(pts_h, [tuple(range(len(pts_h)))], haz_yellow)

    # Section A: Front Emerald-Green 3D Corrugated Hoarding West of Podium Entrance (lx = 18.20 .. 46.40, ly = 22.22)
    hx = 18.20
    bay_k = 0
    while hx < 46.35:
        hxn = min(46.40, hx + 2.82)
        p_mat = hoard_emerald[bay_k % 3] if hx < 32.5 else hoard_deep[bay_k % 2]
        plac = 1 if bay_k in (3, 7) else (2 if bay_k == 5 else 0)
        build_corrugated_panel_seg(
            hx,
            22.22,
            hxn,
            22.22,
            0.365,
            2.29,
            0.024,
            p_mat,
            hoard_frame,
            None,
            add_hazard=True,
            add_lamp=(bay_k % 2 == 0),
            placard_kind=plac,
        )
        # Corner wind-brace cross-rod on first sunlit emerald bay (WJ_detail_02!)
        if bay_k == 0:
            root.beam((hx + 0.06, 22.17, 2.28), (hx + 0.68, 22.17, 0.38), 0.030, 0.020, haz_black)
            root.beam((hx + 0.06, 22.17, 1.35), (hx + 0.44, 22.17, 2.28), 0.026, 0.018, haz_black)
        hx = hxn
        bay_k += 1
    box_xy(46.36, 46.45, 22.17, 22.27, 0.15, 2.35, hoard_frame)

    # Section B: Front Emerald-Green 3D Corrugated Hoarding East of Podium Entrance (lx = 58.60 .. 73.60, step_51_se2 right!)
    hx_e = 58.60
    eb_k = 0
    while hx_e < 73.55:
        hxn_e = min(73.60, hx_e + 3.00)
        build_corrugated_panel_seg(
            hx_e,
            22.22,
            hxn_e,
            22.22,
            0.365,
            2.29,
            0.024,
            hoard_deep[eb_k % 2],
            hoard_frame,
            hoard_trim_white,
            add_hazard=True,
            add_lamp=(eb_k % 2 == 1),
            placard_kind=(1 if eb_k == 2 else 0),
        )
        hx_e = hxn_e
        eb_k += 1
    box_xy(73.56, 73.65, 22.17, 22.27, 0.15, 2.35, hoard_trim_white)

    # Section C: Dark Olive-Charcoal 3D Corrugated NW Corner Return Hoarding (WJ_detail_02 center-left & step_47!)
    return_segs = (
        (16.50, 22.45, 18.20, 22.22),
        (15.15, 26.20, 16.50, 22.45),
        (13.80, 30.00, 15.15, 26.20),
        (12.45, 33.80, 13.80, 30.00),
    )
    for ri_s, (rx0, ry0, rx1, ry1) in enumerate(return_segs):
        build_corrugated_panel_seg(
            rx0,
            ry0,
            rx1,
            ry1,
            0.16,
            2.30,
            0.024,
            hoard_olive[ri_s % 2],
            hoard_olive_frame,
            None,
            add_hazard=False,
            add_lamp=True,
            placard_kind=(2 if ri_s == 1 else 0),
        )

    # Granite & Stainless-Cap Perimeter Bollards along POSCO Forecourt & Alibaba Crosswalk Corner (wj-greenland_ref_01!)
    for bx_p, by_p in (
        (48.2, 22.35),
        (50.8, 22.35),
        (53.4, 22.35),
        (56.0, 22.35),
        (76.5, 22.10),
        (79.5, 22.10),
        (82.5, 22.10),
        (85.5, 22.10),
        (-19.85, 13.0),
        (-19.85, 14.8),
        (-19.85, 16.6),
    ):
        root.cylinder((bx_p, by_p, 0.150), (bx_p, by_p, 0.185), 0.115, curb_stones[3], segments=16)
        root.cylinder((bx_p, by_p, 0.185), (bx_p, by_p, 0.720), 0.088, curb_stones[0], segments=16)
        root.cylinder((bx_p, by_p, 0.720), (bx_p, by_p, 0.765), 0.090, kiosk_latch, segments=16)
        root.cylinder((bx_p, by_p, 0.765), (bx_p, by_p, 0.805), 0.072, curb_stones[2], segments=16)
