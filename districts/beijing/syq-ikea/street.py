"""Siyuanqiao Multi-Level Interchange, Siyuan West Bridge & North 4th Ring Rd East (Wave-2 GTA / R72 1080p64 Craft).

Local coordinate frame (near-border X<=0 lock declared by lead):
  origin = (-135.0, 7191.0, 0.0), rotation_deg = -42.0
  +X = 132 deg SE along North 4th Ring Rd toward Siyuan West Bridge; +Y = 42 deg NE across ring road toward IKEA
  Safe local bounds: lx in [-146.0, +91.2], ly in [-27.5, +79.8] (max wx <= -13.8 m < 0.0)
  Roadway datum Z = 0.0; sidewalks Z = 0.15; separator islands Z = 0.18..0.20.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal clamp margin inside lead's safe box [-146.0, +91.2] x [-27.5, +79.8]
_LX_MIN, _LX_MAX = -145.5, 90.8
_LY_MIN, _LY_MAX = -27.2, 79.4


def build_street(ir, root) -> None:
    rng = Random(204201)
    wear_rng = Random(204202)

    def mat(
        name: str,
        color: str,
        rough: float = 0.80,
        metal: float = 0.0,
        kind: str = "plain",
        emit: float = 0.0,
    ) -> int:
        return ir.mat(f"SYQ_S_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit)

    # -------------------------------------------------------------------------
    # 5-Layer North 4th Ring Asphalt, Separator Island & Sidewalk Palette
    # -------------------------------------------------------------------------
    asphalt_base = mat("AsphaltBase", "#535456", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#4a4b4d", rough=0.80, kind="asphalt")
    asphalt_joint = mat("AsphaltColdJoint", "#4f5052", rough=0.82, kind="asphalt")
    asphalt_dust = mat("AsphaltGutterDust", "#63605b", rough=0.88, kind="asphalt")
    asphalt_damp = mat("AsphaltDrainDamp", "#3d3e40", rough=0.75, kind="asphalt")
    # Subtle low-contrast tire polish (rough=0.73..0.78 -> zero overly bright blue stripes!)
    asphalt_polish = mat("AsphaltWheelPolish", "#494a4d", rough=0.73, kind="asphalt")
    asphalt_worn = mat("AsphaltWheelWorn", "#4e4f52", rough=0.78, kind="asphalt")
    tar_seam = mat("BitumenCrackSeal", "#262625", rough=0.45)
    gutter_conc = mat("GutterConc", "#7b7872", rough=0.82)

    mortar_dark = mat("MortarBedDark", "#3c3935", rough=0.92)
    lot_apron = mat("LotApron", "#73706a", rough=0.86)
    tree_earth = mat("TreeBeltEarth", "#575044", rough=0.90)
    winter_turf = mat("WinterTurf", "#5f5b47", rough=0.89)

    curb_stones = [
        mat("CurbGranite0", "#959189", rough=0.75),
        mat("CurbGranite1", "#89857d", rough=0.78),
        mat("CurbGranite2", "#9e9a92", rough=0.74),
        mat("CurbGranite3", "#7e7a73", rough=0.80),
    ]
    island_pavers = [
        mat("IslandPaver0", "#a6a299", rough=0.76),
        mat("IslandPaver1", "#9b978e", rough=0.78),
        mat("IslandPaver2", "#aead9f"[:7], rough=0.75),
        mat("IslandPaver3", "#918d84", rough=0.80),
        mat("IslandPaver4", "#a19c93", rough=0.77),
    ]
    sw_pavers = [
        mat("SidewalkPaver0", "#96928b", rough=0.79),
        mat("SidewalkPaver1", "#8b8780", rough=0.81),
        mat("SidewalkPaver2", "#9f9b94", rough=0.77),
        mat("SidewalkPaver3", "#817d77", rough=0.83),
        mat("SidewalkPaver4", "#928c84", rough=0.80),
    ]
    paint_white = mat("PaintThermoWhite", "#e0ddd2", rough=0.62, kind="paint")
    paint_faded = mat("PaintThermoFaded", "#bfbcb1", rough=0.70, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d4a233", rough=0.62, kind="paint")
    tactile_yellow_alt = mat("TactileYellowAlt", "#c5952b", rough=0.65, kind="paint")

    # -------------------------------------------------------------------------
    # Galvanized 3D W-Beam Crash Barrier & Beijing White Loop Guardrails
    # -------------------------------------------------------------------------
    galv_wbeam = mat("GalvWBeam", "#9ba0a5", rough=0.38, metal=0.68, kind="metal")
    galv_valley = mat("GalvWValley", "#7d8287", rough=0.44, metal=0.64, kind="metal")
    galv_post = mat("GalvPost", "#73787d", rough=0.46, metal=0.62, kind="metal")
    bolt_steel = mat("HexBoltSteel", "#5c5f63", rough=0.42, metal=0.72, kind="metal")
    white_rail = mat("WhiteGuardrail", "#e8ebed", rough=0.33, metal=0.18, kind="paint")
    ramp_rail_white = mat("RampRailWhite", "#f1f3f5", rough=0.30, metal=0.16, kind="paint")

    # -------------------------------------------------------------------------
    # Siyuan West Bridge (四元西桥), Elastomeric Bearings & Access Stair/Ramp
    # -------------------------------------------------------------------------
    br_soffit = mat("BridgeSoffit", "#62666b", rough=0.83)
    br_web = mat("BridgeWeb", "#868a8f", rough=0.77)
    br_fascia = mat("BridgeFascia", "#9fa4a9", rough=0.73)
    br_fascia_alt = mat("BridgeFasciaAlt", "#969ba0", rough=0.75)
    br_groove = mat("BridgeGroove", "#313539", rough=0.87)
    br_pier = mat("BridgePier0", "#8c9095", rough=0.78)
    br_pier_alt = mat("BridgePier1", "#85898e", rough=0.80)
    br_cap = mat("BridgePierCap", "#7d8186", rough=0.80)
    br_pedestal = mat("BearingPedestal", "#aeb2b7", rough=0.74)
    br_elastomer = mat("BearingElastomer", "#222528", rough=0.75, metal=0.18)
    br_rain = mat("BridgeRainStain", "#43474c", rough=0.86)
    br_rail_dark = mat("BridgeTopRail", "#454a4f", rough=0.42, metal=0.62, kind="metal")
    ramp_conc = mat("AccessRampConc", "#b3b7ba", rough=0.74)
    tread_conc = mat("StairTreadConc", "#9b9fa3", rough=0.79)

    sign_blue = mat("BridgeNameBlue", "#1c4b8c", rough=0.42, kind="paint")
    sign_white = mat("BridgeNameWhite", "#f0f2f4", rough=0.38, kind="paint")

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

    # 3-slope chamfered granite curbstone along X
    def curb_stone_x(x0: float, x1: float, y_road: float, y_back: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.028
        z_sh = z_top - cham
        if y_road < y_back:  # road on -Y (e.g. SW separator south curb y_road=4.20, y_back=4.48)
            prof = ((y_road, z_bot), (y_back, z_bot), (y_back, z_top), (y_road + cham, z_top), (y_road, z_sh))
        else:  # road on +Y (e.g. SW separator north curb y_road=6.60, y_back=6.32)
            prof = ((y_back, z_bot), (y_road, z_bot), (y_road, z_sh), (y_road - cham, z_top), (y_back, z_top))
        faces = ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 0, 5, 6), (2, 1, 6, 7), (3, 2, 7, 8), (4, 3, 8, 9), (0, 4, 9, 5))
        pts = [(x0, py, pz) for py, pz in prof] + [(x1, py, pz) for py, pz in prof]
        mesh_safe(pts, faces, m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS SUB-GRADE SEAL & PERIPHERAL LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, mortar_dark)
    box_xy(-145.2, 90.6, 50.5, 79.3, -0.005, 0.140, lot_apron)
    box_xy(-145.2, 90.6, 44.2, 50.5, -0.005, 0.150, tree_earth)
    for k_t in range(18):
        tx0 = -135.0 + k_t * 12.5
        box_xy(tx0, min(90.4, tx0 + 9.5), 44.6, 50.1, 0.150, 0.156, winter_turf)
    box_xy(-145.2, 90.6, -27.1, -11.5, -0.005, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. NORTH 4TH RING RD EAST 4-CARRIAGEWAY 5-LAYER ASPHALT PATINA (Z = 0.0)
    # -------------------------------------------------------------------------
    # (1) SW service [-5.5, 4.2]; (2) SE mainline [6.6, 18.2];
    # (3) NW mainline [20.4, 31.8]; (4) NE IKEA service [33.6, 41.5]
    for cy0, cy1 in ((-5.50, 4.20), (6.60, 18.20), (20.40, 31.80), (33.60, 41.50)):
        box_xy(-145.2, 90.7, cy0, cy1, -0.045, 0.0, asphalt_base)
    # Under-bridge cross-arterial intersection apron (keeps underpass 100% open & continuous to lx=+90.7!)
    box_xy(53.5, 73.5, -27.0, 79.0, -0.042, -0.001, asphalt_patch)

    # Concrete gutter strips & narrow 0.45 m curb dust windrows
    for gy in (-5.35, 4.05, 6.75, 18.05, 20.55, 31.65, 33.75, 41.35):
        box_xy(-145.0, 90.6, gy - 0.14, gy + 0.14, 0.0, 0.0014, gutter_conc)
    for dy0, dy1 in ((-5.22, -4.75), (3.50, 3.92), (6.88, 7.32), (40.80, 41.22)):
        box_xy(-142.0, 90.4, dy0, dy1, 0.0, 0.0010, asphalt_dust)

    # Paving-machine longitudinal cold seams & tar-bordered utility patches
    for jy in (-0.65, 10.45, 14.15, 24.30, 27.95, 37.55):
        box_xy(-144.0, 90.4, jy - 0.035, jy + 0.035, 0.0, 0.0012, asphalt_joint)
    for tx0, tx1, ty0, ty1 in (
        (-16.5, -8.2, -3.8, -1.2),
        (8.4, 15.6, 1.4, 3.6),
        (19.0, 28.5, 8.2, 11.4),
        (-6.0, 4.5, 13.8, 16.9),
        (24.0, 33.5, 34.8, 37.6),
    ):
        box_xy(tx0, tx1, ty0, ty1, 0.0, 0.0015, asphalt_joint)
        for bx0, bx1, by0, by1 in (
            (tx0 - 0.02, tx1 + 0.02, ty0 - 0.018, ty0 + 0.018),
            (tx0 - 0.02, tx1 + 0.02, ty1 - 0.018, ty1 + 0.018),
            (tx0 - 0.018, tx0 + 0.018, ty0, ty1),
            (tx1 - 0.018, tx1 + 0.018, ty0, ty1),
        ):
            box_xy(bx0, bx1, by0, by1, 0.0005, 0.0027, tar_seam)
    for _ in range(42):
        px = rng.uniform(-132.0, 86.0)
        py = rng.choice((rng.uniform(-4.8, 3.6), rng.uniform(7.2, 17.6), rng.uniform(21.0, 31.2), rng.uniform(34.2, 40.8)))
        pw = rng.uniform(2.5, 9.0)
        pl = rng.uniform(0.65, 2.1)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, py + pl * 0.5, 0.0, 0.0012, asphalt_patch)

    # Low-contrast dual wheel-track polish ribbons across all 4 carriageways
    lane_centers = (-3.1, 1.6, 8.6, 12.3, 16.0, 22.5, 26.1, 29.7, 35.6, 39.4)
    for lc in lane_centers:
        for w_off in (-0.82, 0.82):
            for x_start, n_s, step_x in ((-122.0, 22, 3.3), (-46.0, 24, 2.8), (22.0, 24, 2.8)):
                cy = lc + w_off + wear_rng.uniform(-0.04, 0.04)
                v_in, v_out = [], []
                for j in range(n_s):
                    hw = wear_rng.uniform(0.14, 0.23) if 0 < j < n_s - 1 else 0.04
                    cy += wear_rng.uniform(-0.025, 0.025)
                    cx = min(90.4, x_start + j * step_x + wear_rng.uniform(-0.28, 0.28))
                    v_in.extend(((cx, cy - hw, 0.0021), (cx, cy + hw, 0.0021)))
                    v_out.extend(((cx, cy - hw * 1.45, 0.0016), (cx, cy + hw * 1.45, 0.0016)))
                f_q = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_s - 1)]
                mesh_safe(v_out, f_q, asphalt_worn)
                mesh_safe(v_in, f_q, [asphalt_polish if k % 6 != 3 else asphalt_worn for k in range(n_s - 1)])

    # Meandering 3 mm proud bitumen crack-seal snakes
    for px, py, dx, dy, steps in (
        (-14.5, -1.2, 0.74, 0.03, 20),
        (-5.5, 0.85, 0.70, 0.035, 22),
        (1.4, -1.65, 0.68, -0.03, 20),
        (4.8, 2.45, 0.05, -0.34, 12),
        (11.2, 0.45, 0.75, 0.025, 22),
        (9.5, 9.40, 0.82, 0.03, 24),
        (-12.0, 13.5, 0.84, -0.02, 24),
        (16.0, 15.2, 0.80, 0.02, 22),
    ):
        for _ in range(steps):
            qx = min(89.8, px + dx + wear_rng.uniform(-0.05, 0.05))
            qy = py + dy + wear_rng.uniform(-0.04, 0.04)
            root.beam(clamp_pt(px, py, 0.0027), clamp_pt(qx, qy, 0.0027), wear_rng.uniform(0.017, 0.032), 0.0018, tar_seam)
            px, py = qx, qy

    # Roadway thermoplastic markings: solid edge lines, lane dashes & step_30_r2 SW service-road V-gore chevron striping!
    for sy_line in (-5.18, 3.86, 6.92, 17.88, 20.72, 31.48, 33.92, 41.18):
        box_xy(-144.8, 90.4, sy_line - 0.075, sy_line + 0.075, 0.0, 0.0034, paint_white)

    # SW service-road V-gore / chevron merge striping (step_30_shot_1_c04_r2.png foreground!)
    # Converges from lx = -34.0 (ly in [-2.85, +0.15]) to sharp nose apex at (lx = -8.2, ly = -0.65)
    gore_x0, gore_x_apex, gore_y_apex = -34.0, -8.2, -0.65
    for off_g in (0.0, -0.24):
        root.beam((gore_x0, 0.35 + off_g * 0.4, 0.0035), (gore_x_apex, gore_y_apex + off_g * 0.4, 0.0035), 0.13, 0.0032, paint_faded)
        root.beam((gore_x0, -2.85 - off_g * 0.4, 0.0035), (gore_x_apex, gore_y_apex - off_g * 0.4, 0.0035), 0.13, 0.0032, paint_faded)
    xg_c = -32.2
    while xg_c < gore_x_apex - 1.4:
        frac = (gore_x_apex - xg_c) / (gore_x_apex - gore_x0)
        y_hi = gore_y_apex + (0.35 - gore_y_apex) * frac - 0.12
        y_lo = gore_y_apex + (-2.85 - gore_y_apex) * frac + 0.12
        y_mid = 0.5 * (y_hi + y_lo)
        if y_hi - y_lo > 0.30:
            x_tip = min(gore_x_apex - 0.3, xg_c + 1.35 * frac + 0.45)
            root.beam((xg_c, y_hi, 0.0035), (x_tip, y_mid, 0.0035), 0.15, 0.0032, paint_faded)
            root.beam((xg_c, y_lo, 0.0035), (x_tip, y_mid, 0.0035), 0.15, 0.0032, paint_faded)
        xg_c += 2.35

    # Foreground SW service faded dashed lane divider east of gore apex (lx = -6.0 .. +90.0 at ly = -0.65)
    xd = -5.8
    while xd + 3.8 <= 89.8:
        box_xy(xd, xd + 3.8, -0.73, -0.57, 0.0, 0.0034, paint_faded)
        xd += 9.4
    for dy_dash in (10.45, 14.15, 24.30, 27.95, 37.55):
        xd = -142.0 + (2.5 if dy_dash > 20.0 else 0.0)
        di = 0
        while xd + 4.0 <= 89.8:
            box_xy(xd, xd + 4.0, dy_dash - 0.075, dy_dash + 0.075, 0.0, 0.0035, paint_white if di % 4 != 2 else paint_faded)
            xd += 10.0
            di += 1

    # 32-seg concentric waffle-ribbed cast-iron manholes & 12-bar recessed storm-drain grates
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
        box_xy(cx - 0.54, cx + 0.54, cy - 0.28, cy + 0.28, 0.0, 0.0018, asphalt_damp)
        box_xy(cx - 0.42, cx + 0.42, cy - 0.20, cy + 0.20, 0.0, 0.0055, gutter_conc)
        box_xy(cx - 0.37, cx + 0.37, cy - 0.16, cy + 0.16, -0.035, 0.003, drain_pit)
        for x_fr in (cx - 0.38, cx + 0.35):
            box_xy(x_fr, x_fr + 0.03, cy - 0.17, cy + 0.17, 0.002, 0.010, cast_iron)
        for y_fr in (cy - 0.17, cy + 0.145):
            box_xy(cx - 0.38, cx + 0.38, y_fr, y_fr + 0.025, 0.002, 0.010, cast_iron)
        for k in range(12):
            bx = cx - 0.315 + k * 0.0573
            box_xy(bx - 0.012, bx + 0.012, cy - 0.15, cy + 0.15, 0.0045, 0.0105, cast_iron_rib)

    for mx, my in ((6.8, 1.9), (21.5, 11.4), (-9.5, 1.2), (-4.2, -1.6), (19.5, -1.8), (14.2, 25.8), (38.0, 36.2)):
        add_manhole(mx, my, 0.37)
    for sx, sy in (
        (-3.2, 4.05),
        (18.5, 4.05),
        (-22.0, 4.05),
        (36.5, 4.05),
        (8.0, -5.33),
        (28.0, -5.33),
        (12.0, 6.77),
        (32.0, 6.77),
        (12.0, 41.33),
        (34.0, 41.33),
    ):
        add_storm_drain(sx, sy)

    # -------------------------------------------------------------------------
    # 3. FOREGROUND SW SEPARATOR ISLAND (ly in [+4.2, +6.6], Z=0.20 m), 3-SLOPE
    #    CHAMFERED CURBS, INDIVIDUAL 3D BEVEL PAVERS & 3D YELLOW TACTILE PAVING
    # -------------------------------------------------------------------------
    # Mortar sub-beds under separator islands & sidewalks
    box_xy(-145.0, 90.5, 4.20, 6.60, -0.02, 0.193, mortar_dark)
    box_xy(-145.0, 90.5, 18.20, 20.40, -0.02, 0.180, curb_stones[1])
    box_xy(-145.0, 90.5, 18.46, 20.14, 0.180, 0.186, island_pavers[1])
    box_xy(-145.0, 90.5, 31.80, 33.60, -0.02, 0.174, mortar_dark)
    box_xy(-145.0, 90.5, -11.50, -5.50, -0.02, 0.143, mortar_dark)
    box_xy(-145.0, 90.5, 41.50, 44.20, -0.02, 0.143, mortar_dark)

    # 0.65 m 3-slope chamfered granite curbstones along ALL 8 carriageway edges!
    xc = -144.8
    ci = 0
    while xc < 90.3:
        step_c = 0.65 if -48.0 <= xc <= 68.0 else 1.30
        xn = min(90.4, xc + step_c)
        x0_s, x1_s = xc + 0.0035, xn - 0.0035
        # SW separator island South (4.20..4.48) & North (6.32..6.60) chamfered curbs (Z = 0.205)
        curb_stone_x(x0_s, x1_s, 4.20, 4.48, -0.01, 0.205, curb_stones[ci % 4])
        curb_stone_x(x0_s, x1_s, 6.60, 6.32, -0.01, 0.205, curb_stones[(ci + 1) % 4])
        # Central median South (18.20..18.46) & North (20.14..20.40) chamfered curbs (Z = 0.185)
        curb_stone_x(x0_s, x1_s, 18.20, 18.46, -0.01, 0.185, curb_stones[(ci + 2) % 4])
        curb_stone_x(x0_s, x1_s, 20.40, 20.14, -0.01, 0.185, curb_stones[(ci + 3) % 4])
        # NE separator South (31.80..32.06) & North (33.34..33.60) chamfered curbs (Z = 0.184)
        curb_stone_x(x0_s, x1_s, 31.80, 32.06, -0.01, 0.184, curb_stones[ci % 4])
        curb_stone_x(x0_s, x1_s, 33.60, 33.34, -0.01, 0.184, curb_stones[(ci + 2) % 4])
        # SW outer sidewalk (-5.50..-5.76) & NE IKEA sidewalk (41.50..41.76) chamfered curbs (Z = 0.155)
        curb_stone_x(x0_s, x1_s, -5.50, -5.76, -0.01, 0.155, curb_stones[(ci + 1) % 4])
        curb_stone_x(x0_s, x1_s, 41.50, 41.76, -0.01, 0.155, curb_stones[(ci + 3) % 4])
        xc = xn
        ci += 1

    def fill_bevel_pavers(
        xa: float,
        xb: float,
        ya: float,
        yb: float,
        pw: float,
        ph: float,
        z_bed: float,
        z_nom: float,
        palette: list[int],
        skip_y_band: tuple[float, float] | None = None,
    ) -> None:
        row_i = 0
        yy = ya
        while yy < yb - 0.015:
            y1 = min(yb, yy + ph - 0.006)
            cy_p = 0.5 * (yy + y1)
            if skip_y_band is None or not (skip_y_band[0] <= cy_p <= skip_y_band[1]):
                stag = (pw * 0.5) if (row_i % 2 == 1) else 0.0
                xx = xa - stag
                col_i = 0
                while xx < xb - 0.015:
                    x0 = max(xa, xx)
                    x1 = min(xb, xx + pw - 0.006)
                    if x1 - x0 >= 0.045 and y1 - yy >= 0.040:
                        mp = palette[(row_i * 5 + col_i * 3 + rng.randrange(2)) % len(palette)]
                        bevel_tile(x0, x1, yy, y1, z_bed, z_nom + rng.uniform(-0.0011, 0.0011), 0.0055, mp)
                    xx += pw
                    col_i += 1
            yy += ph
            row_i += 1

    # HERO FOREGROUND SW SEPARATOR ISLAND (ly in [4.485, 6.315], Z = 0.200 m):
    # Fine individual 5-face bevel-crowned 3D concrete/granite pavers right under Main & Offset!
    fill_bevel_pavers(-18.0, 40.0, 4.485, 6.315, 0.22, 0.135, 0.193, 0.200, island_pavers)
    fill_bevel_pavers(-42.0, -18.0, 4.485, 6.315, 0.36, 0.20, 0.193, 0.200, island_pavers)
    fill_bevel_pavers(40.0, 62.0, 4.485, 6.315, 0.36, 0.20, 0.193, 0.200, island_pavers)
    box_xy(-144.8, -42.0, 4.485, 6.315, 0.193, 0.200, island_pavers[0])
    box_xy(62.0, 90.4, 4.485, 6.315, 0.193, 0.200, island_pavers[1])

    # NE separator island deck pavers alongside @lead's winter boxwood hedge ribbon (ly in [32.065, 33.335])
    fill_bevel_pavers(-40.0, 56.0, 32.065, 33.335, 0.38, 0.21, 0.174, 0.181, island_pavers)
    box_xy(-144.8, -40.0, 32.065, 33.335, 0.174, 0.181, island_pavers[1])
    box_xy(56.0, 90.4, 32.065, 33.335, 0.174, 0.181, island_pavers[0])

    # Unbroken 0.40 m 3D 4-ribbed yellow tactile tiles on NE IKEA sidewalk (yc=42.85) & SW sidewalk (yc=-7.20)
    for ty_c, x_lo, x_hi in ((42.85, -40.0, 56.0), (-7.20, -24.0, 46.0)):
        box_xy(-144.5, 90.2, ty_c - 0.195, ty_c + 0.195, 0.143, 0.149, tactile_yellow_alt)
        xt = x_lo
        while xt <= x_hi:
            tm = tactile_yellow if int((xt + 100.0) * 2.5) % 2 == 0 else tactile_yellow_alt
            bevel_tile(xt - 0.195, xt + 0.195, ty_c - 0.195, ty_c + 0.195, 0.144, 0.152, 0.006, tm)
            for ry in (-0.112, -0.037, 0.037, 0.112):
                bevel_tile(xt - 0.155, xt + 0.155, ty_c + ry - 0.014, ty_c + ry + 0.014, 0.152, 0.156, 0.004, tm)
            xt += 0.40
        box_xy(-144.5, x_lo - 0.2, ty_c - 0.18, ty_c + 0.18, 0.145, 0.153, tactile_yellow)
        box_xy(x_hi + 0.2, 90.2, ty_c - 0.18, ty_c + 0.18, 0.145, 0.153, tactile_yellow)

    # Individual 3D bevel granite pavers on NE IKEA sidewalk (ly in [41.765, 44.18]) & SW foreground sidewalk
    fill_bevel_pavers(-42.0, 58.0, 41.765, 44.18, 0.28, 0.17, 0.143, 0.150, sw_pavers, skip_y_band=(42.64, 43.06))
    box_xy(-144.8, -42.0, 41.765, 44.18, 0.143, 0.150, sw_pavers[1])
    box_xy(58.0, 90.4, 41.765, 44.18, 0.143, 0.150, sw_pavers[2])

    fill_bevel_pavers(-26.0, 48.0, -9.80, -5.765, 0.30, 0.18, 0.143, 0.150, sw_pavers, skip_y_band=(-7.41, -6.99))
    box_xy(-26.0, 48.0, -11.48, -9.80, 0.143, 0.150, sw_pavers[0])
    box_xy(-144.8, -26.0, -11.48, -5.765, 0.143, 0.150, sw_pavers[1])
    box_xy(48.0, 90.4, -11.48, -5.765, 0.143, 0.150, sw_pavers[2])

    # -------------------------------------------------------------------------
    # 4. TRUE 3D CORRUGATED GALVANIZED W-BEAM CRASH BARRIER (波形梁护栏)
    #    & BEIJING WHITE CURVED-LOOP GUARDRAILS (step_22 & step_28_f2!)
    # -------------------------------------------------------------------------
    def build_true_wbeam_barrier(xa: float, xb: float, yc: float, z_deck: float, double_sided: bool = True) -> None:
        # Flanged steel H-posts + C-channel offset spacer blocks every 2.0 m
        xp = xa + 0.35
        while xp <= xb - 0.30:
            # H-post flanges & web
            box_xy(xp - 0.055, xp + 0.055, yc - 0.075, yc - 0.055, z_deck - 0.01, z_deck + 0.63, galv_post)
            box_xy(xp - 0.055, xp + 0.055, yc + 0.055, yc + 0.075, z_deck - 0.01, z_deck + 0.63, galv_post)
            box_xy(xp - 0.012, xp + 0.012, yc - 0.055, yc + 0.055, z_deck - 0.01, z_deck + 0.63, galv_post)
            # Offset spacer blocks (防阻块) + center hex bolt
            y_lo_sp = yc - 0.21 if double_sided else yc - 0.21
            y_hi_sp = yc + 0.21 if double_sided else yc + 0.06
            box_xy(xp - 0.065, xp + 0.065, y_lo_sp, y_hi_sp, z_deck + 0.36, z_deck + 0.54, galv_post)
            if xp > -45.0:
                root.cylinder((xp, yc - 0.26, z_deck + 0.45), (xp, yc - 0.22, z_deck + 0.45), 0.014, bolt_steel, segments=6)
                if double_sided:
                    root.cylinder((xp, yc + 0.22, z_deck + 0.45), (xp, yc + 0.26, z_deck + 0.45), 0.014, bolt_steel, segments=6)
            xp += 2.00

        # True 10-point closed 3D rolled W-beam cross-section lofted in 4.0 m bolted panels!
        sides = (-1.0, 1.0) if double_sided else (-1.0,)
        # Profile offsets (dy_outward, dz_above_deck) for rolled W-beam (310 mm tall, 83 mm wave depth)
        w_front = (
            (0.185, 0.300),  # 0: bottom flare lip
            (0.252, 0.338),  # 1: lower convex ridge bottom
            (0.256, 0.382),  # 2: lower convex ridge crown
            (0.204, 0.425),  # 3: center bolt valley lower
            (0.204, 0.475),  # 4: center bolt valley upper
            (0.256, 0.518),  # 5: upper convex ridge crown
            (0.252, 0.562),  # 6: upper convex ridge top
            (0.185, 0.600),  # 7: top flare lip
        )
        # Closed loop with 8 mm sheet thickness return
        w_loop = list(w_front) + [(dy - 0.009, dz) for dy, dz in reversed(w_front)]
        nw_p = len(w_loop)
        w_edge_mats = [
            galv_wbeam, galv_wbeam, galv_valley, galv_valley, galv_valley, galv_wbeam, galv_wbeam, galv_post,
            galv_post, galv_post, galv_post, galv_post, galv_post, galv_post, galv_post, galv_post,
        ]

        for sgn_y in sides:
            xs_p = xa
            while xs_p < xb - 0.05:
                xe_p = min(xb, xs_p + 3.985)
                v_wb = []
                for xx_w in (xs_p, xe_p):
                    for dy_w, dz_w in w_loop:
                        v_wb.append((xx_w, yc + sgn_y * dy_w, z_deck + dz_w))
                f_wb = []
                for i in range(nw_p):
                    j = (i + 1) % nw_p
                    if sgn_y < 0:
                        f_wb.append((i, nw_p + i, nw_p + j, j))
                    else:
                        f_wb.append((i, j, nw_p + j, nw_p + i))
                mesh_safe(v_wb, f_wb, w_edge_mats)
                # Splice overlap collar & 4 splice bolts at panel joint
                if xe_p < xb - 0.1 and xe_p > -45.0:
                    box_xy(xe_p - 0.04, xe_p + 0.055, yc + sgn_y * 0.258 - 0.006, yc + sgn_y * 0.258 + 0.006, z_deck + 0.33, z_deck + 0.57, galv_valley)
                xs_p += 4.00

            # Rolled bullnose flare terminal wing at ends (xa & xb)
            for end_x, dir_x in ((xa, -1.0), (xb, 1.0)):
                if end_x < -100.0:
                    continue
                prev_t = (end_x, yc + sgn_y * 0.23, z_deck + 0.45)
                for ti in range(1, 6):
                    ang_t = 0.5 * math.pi * (ti / 5.0)
                    cur_t = (
                        end_x + dir_x * math.sin(ang_t) * 0.38,
                        yc + sgn_y * (0.23 - (1.0 - math.cos(ang_t)) * 0.21),
                        z_deck + 0.45,
                    )
                    root.beam(clamp_pt(*prev_t), clamp_pt(*cur_t), 0.045, 0.28, galv_wbeam)
                    prev_t = cur_t

    # Central median galvanized W-beam crash barrier (lx = -135.0 .. +14.0, ly = 19.30)
    build_true_wbeam_barrier(-135.0, 14.0, 19.30, 0.185, double_sided=True)
    # Short galvanized W-beam approach pier guard on SW separator island (lx = +42.0 .. +55.5, step_28_f2 right!)
    build_true_wbeam_barrier(42.0, 55.5, 5.15, 0.200, double_sided=False)

    # Modular Beijing White Curved-Loop Steel Guardrails (step_22 & step_28_f2 central median transition + NE separator!)
    def build_white_loop_guardrail(xa: float, xb: float, yc: float, z_deck: float, bay_w: float = 2.25) -> None:
        span = xb - xa
        n_bays = max(1, int(round(span / bay_w)))
        bw = span / n_bays
        for bi in range(n_bays + 1):
            px = xa + bi * bw
            bevel_tile(px - 0.075, px + 0.075, yc - 0.11, yc + 0.11, z_deck, z_deck + 0.045, 0.007, cast_iron)
            for sx_b in (-0.05, 0.05):
                for sy_b in (-0.08, 0.08):
                    root.cylinder((px + sx_b, yc + sy_b, z_deck + 0.045), (px + sx_b, yc + sy_b, z_deck + 0.056), 0.008, bolt_steel, segments=6)
            box_xy(px - 0.035, px + 0.035, yc - 0.035, yc + 0.035, z_deck + 0.045, z_deck + 0.72, white_rail)
            bevel_tile(px - 0.044, px + 0.044, yc - 0.044, yc + 0.044, z_deck + 0.72, z_deck + 0.745, 0.006, white_rail)

            if bi < n_bays:
                nx_p = px + bw
                # Top & bottom horizontal white steel rails
                root.cylinder((px + 0.03, yc, z_deck + 0.15), (nx_p - 0.03, yc, z_deck + 0.15), 0.017, white_rail, segments=8)
                root.cylinder((px + 0.03, yc, z_deck + 0.67), (nx_p - 0.03, yc, z_deck + 0.67), 0.021, white_rail, segments=8)
                # Twin symmetrical curved C-arch / oval loop motifs + center vertical stile inside each panel (step_28_f2 left!)
                mid_x = 0.5 * (px + nx_p)
                root.cylinder((mid_x, yc, z_deck + 0.15), (mid_x, yc, z_deck + 0.67), 0.014, white_rail, segments=6)
                r_z = 0.255
                r_x = min(0.42, (bw - 0.22) * 0.24)
                z_mid = z_deck + 0.41
                for cx_arc, sgn_a in ((px + 0.06, 1.0), (mid_x - 0.02, -1.0), (mid_x + 0.02, 1.0), (nx_p - 0.06, -1.0)):
                    n_ch = 8
                    prev_a = (cx_arc, yc, z_mid - r_z)
                    for ci_a in range(1, n_ch + 1):
                        th = math.pi * ci_a / n_ch
                        cur_a = (cx_arc + sgn_a * math.sin(th) * r_x, yc, z_mid - math.cos(th) * r_z)
                        root.cylinder(prev_a, cur_a, 0.013, white_rail, segments=6)
                        prev_a = cur_a

    # Central median transition white loop guardrail: lx = +14.35 .. +53.3 (step_22 & step_28_f2!)
    build_white_loop_guardrail(14.35, 53.30, 19.30, 0.186, bay_w=2.20)
    # NE separator continuous white loop guardrail alongside @lead's winter boxwood hedge (ly = 32.04, lx = -42..+53.2)
    build_white_loop_guardrail(-42.0, 53.20, 32.04, 0.182, bay_w=2.35)

    # -------------------------------------------------------------------------
    # 5. SIYUAN WEST BRIDGE (四元西桥, lx in [53.5, 72.5]), BLUE NAMEPLATE,
    #    MULTI-COLUMN ISLAND PIER BENTS + 12cm ELASTOMERIC BEARING PADS & RAMP
    # -------------------------------------------------------------------------
    # Multi-cell continuous concrete box-girder overpass (Z_soffit = 7.35 m, Z_deck = 8.85 m, ly = -27.0 .. +79.1)
    upper_prof = (
        (55.20, 7.35),  # 0: NW soffit edge
        (70.80, 7.35),  # 1: SE soffit edge
        (72.00, 8.52),  # 2: SE sloped web top
        (72.36, 8.60),  # 3: SE drip groove inner
        (72.39, 8.63),  # 4: SE drip groove apex
        (72.42, 8.60),  # 5: SE drip groove outer
        (72.50, 8.62),  # 6: SE wing drip toe
        (72.50, 8.88),  # 7: SE slab fascia
        (72.42, 8.94),  # 8: SE shadow reveal
        (72.48, 9.02),  # 9: SE parapet lower
        (72.48, 9.60),  # 10: SE parapet upper
        (72.53, 9.63),  # 11: SE coping lip
        (72.53, 9.72),  # 12: SE coping top outer
        (72.16, 9.72),  # 13: SE coping top inner
        (72.16, 8.85),  # 14: SE deck inner
        (53.84, 8.85),  # 15: NW deck inner
        (53.84, 9.72),  # 16: NW coping top inner
        (53.47, 9.72),  # 17: NW coping top outer
        (53.47, 9.63),  # 18: NW coping lip
        (53.52, 9.60),  # 19: NW parapet upper (camera-facing!)
        (53.52, 9.02),  # 20: NW parapet lower
        (53.58, 8.94),  # 21: NW shadow reveal
        (53.50, 8.88),  # 22: NW slab fascia
        (53.50, 8.62),  # 23: NW wing drip toe
        (53.58, 8.60),  # 24: NW drip groove outer
        (53.61, 8.63),  # 25: NW drip groove apex
        (53.64, 8.60),  # 26: NW drip groove inner
        (54.80, 8.52),  # 27: NW sloped web top
    )
    upper_mats = (
        br_soffit, br_web, br_soffit, br_groove, br_groove, br_soffit, br_fascia,
        br_groove, br_groove, br_fascia, br_fascia, br_fascia, br_fascia, br_web,
        asphalt_base, br_web, br_fascia, br_fascia, br_fascia, br_fascia, br_groove,
        br_groove, br_fascia, br_soffit, br_groove, br_groove, br_soffit, br_web,
    )
    nu = len(upper_prof)
    island_pier_ys = (-8.20, 5.40, 19.30, 32.70, 46.20, 61.00, 75.50)

    raw_uys = {-27.0, 79.1}
    yk = -27.0
    while yk < 79.1:
        raw_uys.add(round(yk, 3))
        yk += 2.2
    for py_b in island_pier_ys:
        for off_y in (-0.09, -0.035, 0.035, 0.09):
            raw_uys.add(round(py_b + off_y, 3))
    u_ys = sorted(y for y in raw_uys if -27.01 <= y <= 79.11)

    u_verts = []
    for yv in u_ys:
        in_gap = any(abs(yv - py_b) < 0.05 for py_b in island_pier_ys)
        dx_in = 0.03 if in_gap else 0.0
        for px, pz in upper_prof:
            px_adj = px + (dx_in if px < 60.0 else (-dx_in if px > 66.0 else 0.0))
            u_verts.append((px_adj, yv, pz))
    u_faces = []
    u_fmats = []
    for k in range(len(u_ys) - 1):
        ym_u = 0.5 * (u_ys[k] + u_ys[k + 1])
        is_exp = any(abs(ym_u - py_b) < 0.07 for py_b in island_pier_ys)
        alt_p = (int((ym_u + 40.0) // 2.5) % 2) == 1
        ba, bb = k * nu, (k + 1) * nu
        for i in range(nu):
            j = (i + 1) % nu
            u_faces.append((ba + i, ba + j, bb + j, bb + i))
            if is_exp:
                u_fmats.append(br_groove)
            elif alt_p and i in (9, 19):
                u_fmats.append(br_fascia_alt)
            else:
                u_fmats.append(upper_mats[i])
    mesh_safe(u_verts, u_faces, u_fmats)

    # 4 Longitudinal box-girder soffit stiffening ribs + parapet scupper drip stains + dense dark steel top safety railing!
    for rx_rib in (57.6, 61.2, 64.8, 68.4):
        box_xy(rx_rib - 0.24, rx_rib + 0.24, -26.8, 78.9, 7.18, 7.35, br_soffit)

    yp_r = -26.4
    p_cnt = 0
    while yp_r <= 78.6:
        if p_cnt % 8 == 0:
            box_xy(53.45, 53.52, yp_r - 0.025, yp_r + 0.025, 8.88, 9.70, br_groove)
            # Subtle vertical scupper rainwater streak on camera-facing NW fascia
            mesh_safe(
                [(53.495, yp_r - 0.16, 9.02), (53.495, yp_r + 0.16, 9.02), (53.495, yp_r, 8.63)],
                [(0, 1, 2)],
                br_rain,
            )
        # Fine dark-charcoal steel bridge parapet balusters every 0.32 m (prominent skyline silhouette in step_28_f2!)
        box_xy(53.60, 53.65, yp_r - 0.018, yp_r + 0.018, 9.72, 10.18, br_rail_dark)
        if p_cnt % 3 == 0:
            box_xy(72.35, 72.40, yp_r - 0.022, yp_r + 0.022, 9.72, 10.18, br_rail_dark)
        yp_r += 0.32
        p_cnt += 1
    for rz_bar, rad_b in ((9.94, 0.020), (10.18, 0.032)):
        root.cylinder((53.625, -26.8, rz_bar), (53.625, 78.9, rz_bar), rad_b, br_rail_dark, segments=8)
        root.cylinder((72.375, -26.8, rz_bar), (72.375, 78.9, rz_bar), rad_b, br_rail_dark, segments=8)

    # AUTHENTIC HIGHWAY-BLUE "四元西桥" BRIDGE NAMEPLATE PLAQUE ON NW FASCIA (step_28_shot_1_c04_f2.png!)
    # Centered over mainline at ly = 27.60, lx = 53.40, Z = 9.28 m; facing -X (local_yaw = -0.5 * pi, non-mirrored!)
    np_y, np_z = 27.60, 9.28
    for by_br in (np_y - 0.95, np_y + 0.95):
        box_xy(53.44, 53.54, by_br - 0.05, by_br + 0.05, np_z - 0.46, np_z + 0.46, br_rail_dark)
    box_xy(53.41, 53.47, np_y - 1.28, np_y + 1.28, np_z - 0.44, np_z + 0.44, sign_white)
    box_xy(53.392, 53.418, np_y - 1.21, np_y + 1.21, np_z - 0.38, np_z + 0.38, sign_blue)
    root.text_3d(
        "四元西桥",
        (53.382, np_y, np_z + 0.07),
        0.34,
        sign_white,
        local_yaw=-0.5 * math.pi,
        max_width=2.14,
        bold=True,
        depth=0.022,
    )
    root.text_3d(
        "SIYUAN WEST BRIDGE",
        (53.382, np_y, np_z - 0.23),
        0.105,
        sign_white,
        local_yaw=-0.5 * math.pi,
        max_width=2.04,
        bold=True,
        depth=0.016,
    )

    # Multi-Column Circular Concrete Pier Bents + Stepped Crossbeam Caps + 4 Raised Bearing Pedestals & Elastomeric Pads
    # Landed STRICTLY on separator islands & verges (100% clear of all 4 carriageways!)
    for py_b in island_pier_ys:
        # Stepped transverse concrete pier-cap crossbeam (Z = 6.38 .. 7.23 m -> real 12 cm daylight gap below Z=7.35!)
        box_xy(55.0, 71.0, py_b - 0.64, py_b + 0.64, 6.46, 7.23, br_cap)
        bevel_tile(55.3, 70.7, py_b - 0.58, py_b + 0.58, 6.36, 6.46, 0.04, br_soffit)
        # 4 Raised concrete bearing pedestals (支座垫石) + steel-plated dark elastomeric bearing pads (Z = 7.23 .. 7.35)
        for bx_p in (56.6, 60.8, 65.2, 69.4):
            bevel_tile(bx_p - 0.42, bx_p + 0.42, py_b - 0.42, py_b + 0.42, 7.23, 7.285, 0.012, br_pedestal)
            box_xy(bx_p - 0.32, bx_p + 0.32, py_b - 0.32, py_b + 0.32, 7.285, 7.300, bolt_steel)
            box_xy(bx_p - 0.28, bx_p + 0.28, py_b - 0.28, py_b + 0.28, 7.300, 7.336, br_elastomer)
            box_xy(bx_p - 0.33, bx_p + 0.33, py_b - 0.33, py_b + 0.33, 7.336, 7.351, bolt_steel)
        # 3 Cylindrical 24-seg concrete pier columns per bent (diameter 1.04 m fits cleanly inside 1.8..2.4 m islands!)
        for ci_p, cx_p in enumerate((57.4, 63.0, 68.6)):
            root.cylinder((cx_p, py_b, 0.16), (cx_p, py_b, 0.46), 0.60, curb_stones[1], segments=24)
            root.cylinder((cx_p, py_b, 0.44), (cx_p, py_b, 6.00), 0.52, br_pier if ci_p % 2 == 0 else br_pier_alt, segments=24)
            root.cylinder((cx_p, py_b, 6.00), (cx_p, py_b, 6.38), 0.525, br_rain, segments=24)

    # Lower Curved Under-Bridge Interchange Ramp Viaduct (ly = 44..77, lx = 38..86, Z_soffit = 4.15 -> 6.15 m)
    p0 = (38.0, 77.2, 4.15)
    p1 = (60.0, 56.5, 5.15)
    p2 = (86.5, 45.2, 6.18)

    def bezier_ramp(t: float) -> tuple[float, float, float, float, float]:
        u = 1.0 - t
        bx = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
        by = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
        bz = u * u * p0[2] + 2.0 * u * t * p1[2] + t * t * p2[2]
        tx = 2.0 * u * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * u * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tl = max(1e-6, math.hypot(tx, ty))
        return bx, by, bz, -ty / tl, tx / tl

    ramp_ring = (
        (-2.05, 0.00),
        (2.05, 0.00),
        (3.08, 0.90),
        (3.48, 0.96),
        (3.48, 1.54),
        (3.20, 1.54),
        (3.20, 1.00),
        (-3.20, 1.00),
        (-3.20, 1.54),
        (-3.48, 1.54),
        (-3.48, 0.96),
        (-3.08, 0.90),
    )
    ramp_rmats = (
        br_soffit, br_web, br_soffit, br_fascia, br_fascia, br_web,
        asphalt_base, br_web, br_fascia, br_fascia, br_soffit, br_web,
    )
    nr = len(ramp_ring)
    n_rt = 28
    r_verts = []
    for k in range(n_rt + 1):
        bx, by, bz, nx, ny = bezier_ramp(k / n_rt)
        for u_off, dz_off in ramp_ring:
            r_verts.append((bx + nx * u_off, by + ny * u_off, bz + dz_off))
    r_faces = []
    r_fmats = []
    for k in range(n_rt):
        ba, bb = k * nr, (k + 1) * nr
        for i in range(nr):
            j = (i + 1) % nr
            r_faces.append((ba + i, ba + j, bb + j, bb + i))
            r_fmats.append(ramp_rmats[i])
    mesh_safe(r_verts, r_faces, r_fmats)

    # Single-column flared hammerhead piers + elastomeric bearings under lower curved ramp (all in NE verge ly >= 45!)
    for t_pier in (0.12, 0.34, 0.56, 0.78, 0.94):
        bx, by, bz, nx, ny = bezier_ramp(t_pier)
        if 53.2 <= bx <= 72.8 and any(abs(by - py_u) < 3.2 for py_u in island_pier_ys):
            continue
        yaw_p = math.atan2(ny, nx)
        root.cylinder(clamp_pt(bx, by, 0.14), clamp_pt(bx, by, bz - 0.74), 0.54, br_pier, segments=20)
        root.box(clamp_pt(bx, by, bz - 0.42), (4.25, 1.28, 0.62), br_cap, local_yaw=yaw_p)
        for sgn_b in (-1.15, 1.15):
            px_b, py_b_r = bx + nx * sgn_b, by + ny * sgn_b
            root.box(clamp_pt(px_b, py_b_r, bz - 0.08), (0.58, 0.52, 0.06), br_pedestal, local_yaw=yaw_p)
            root.box(clamp_pt(px_b, py_b_r, bz - 0.025), (0.44, 0.40, 0.05), br_elastomer, local_yaw=yaw_p)

    # -------------------------------------------------------------------------
    # 6. DUAL WHITE-RAILED CONCRETE BRIDGE ACCESS STRUCTURES (step_22 & step_28_f2!):
    #    (A) Right/Front Steep 2-Flight White-Railed Concrete Pedestrian Stair (lx=36.5..53.5)
    #    (B) Left/Behind Gently-Sloping Curved White-Railed Concrete Bike/Ped Ramp (lx=15.5..42.2)
    # -------------------------------------------------------------------------
    def build_white_balustrade_path(pts_xyz: list[tuple[float, float, float]], bal_step: float = 0.20) -> None:
        # Builds fine vertical white steel pickets + bottom shoe rail + mid & double top handrails along a 3D polyline
        for k_seg in range(len(pts_xyz) - 1):
            ax, ay, az = pts_xyz[k_seg]
            bx, by, bz = pts_xyz[k_seg + 1]
            seg_h = math.hypot(bx - ax, by - ay)
            if seg_h < 0.05:
                continue
            # Continuous inclined bottom curb rail, mid safety bar & bright-white tubular handrails
            for h_off, rad_h in ((0.12, 0.015), (0.54, 0.014), (0.86, 0.016), (1.06, 0.026)):
                root.cylinder(
                    clamp_pt(ax, ay, az + h_off),
                    clamp_pt(bx, by, bz + h_off),
                    rad_h,
                    ramp_rail_white,
                    segments=8,
                )
            n_bal = max(1, int(round(seg_h / bal_step)))
            for bi in range(n_bal + 1):
                if bi == n_bal and k_seg < len(pts_xyz) - 2:
                    continue
                f = bi / n_bal
                px = ax + (bx - ax) * f
                py = ay + (by - ay) * f
                pz = az + (bz - az) * f
                is_post = bi % 6 == 0
                w_p = 0.048 if is_post else 0.020
                box_xy(px - w_p * 0.5, px + w_p * 0.5, py - w_p * 0.5, py + w_p * 0.5, pz + 0.02, pz + 1.06, ramp_rail_white)

    # (A) RIGHT/FRONT STEEP 2-FLIGHT WHITE-RAILED CONCRETE PEDESTRIAN STAIR (折返/两段步梯)
    # Sits cleanly along outer edge of NE sidewalk (ly in [41.58, 43.18], 100% clear of NE service road ly <= 41.50!)
    st_y0, st_y1 = 41.58, 43.18

    def add_stepped_stair_flight(xa: float, za: float, xb: float, zb: float, n_treads: int) -> None:
        # Sloped concrete waist slab + cheek stringers + individual 3D serrated concrete treads!
        thick = 0.36
        s_verts = [
            (xa, st_y0, za),
            (xb, st_y0, zb),
            (xb, st_y0, max(0.15, zb - thick)),
            (xa, st_y0, max(0.15, za - thick)),
            (xa, st_y1, za),
            (xb, st_y1, zb),
            (xb, st_y1, max(0.15, zb - thick)),
            (xa, st_y1, max(0.15, za - thick)),
        ]
        s_faces = [(0, 1, 5, 4), (3, 7, 6, 2), (0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5)]
        mesh_safe(s_verts, s_faces, [tread_conc, br_soffit, ramp_conc, ramp_conc, ramp_conc, ramp_conc])
        # Raised concrete side stringer curbs
        for sy_c in (st_y0 + 0.06, st_y1 - 0.06):
            root.beam((xa, sy_c, za + 0.07), (xb, sy_c, zb + 0.07), 0.12, 0.16, ramp_conc)
        # Individual 3D stepped concrete stair treads
        dx_t = (xb - xa) / n_treads
        dz_t = (zb - za) / n_treads
        for ti in range(n_treads):
            tx0 = xa + ti * dx_t
            tx1 = tx0 + dx_t + 0.015
            tz0 = za + ti * dz_t
            tz1 = tz0 + dz_t
            bevel_tile(tx0, tx1, st_y0 + 0.12, st_y1 - 0.12, tz0 - 0.02, tz1 + 0.01, 0.006, tread_conc if ti % 2 == 0 else ramp_conc)
        build_white_balustrade_path([(xa, st_y0 + 0.06, za + 0.12), (xb, st_y0 + 0.06, zb + 0.12)], bal_step=0.20)
        build_white_balustrade_path([(xa, st_y1 - 0.06, za + 0.12), (xb, st_y1 - 0.06, zb + 0.12)], bal_step=0.22)

    # Flight 1: lx = 36.60 (Z = 0.18) -> lx = 43.20 (Z = 4.35, 23 steps)
    add_stepped_stair_flight(36.60, 0.18, 43.20, 4.35, n_treads=23)
    # Shared Mid-Level Concrete Transfer Landing: lx in [42.00, 45.60], ly in [41.58, 45.10], Z = 4.35
    box_xy(43.20, 45.60, st_y0, 45.10, 3.92, 4.36, ramp_conc)
    box_xy(41.80, 43.25, 43.18, 45.10, 3.92, 4.36, ramp_conc)
    build_white_balustrade_path([(43.20, st_y0 + 0.06, 4.36), (45.60, st_y0 + 0.06, 4.36)], bal_step=0.20)
    build_white_balustrade_path([(45.54, 43.18, 4.36), (45.54, 45.04, 4.36), (43.20, 45.04, 4.36)], bal_step=0.22)
    # Flight 2: lx = 45.60 (Z = 4.35) -> lx = 53.52 (Z = 8.85, meeting Siyuan West Bridge deck, 25 steps!)
    add_stepped_stair_flight(45.60, 4.35, 53.52, 8.85, n_treads=25)

    # Slender square concrete columns + flared capitals supporting the 2-flight pedestrian stair
    for cx_st, cy_st, z_cap_st in (
        (39.8, 42.38, 1.92),
        (43.4, 42.38, 3.92),
        (43.4, 44.35, 3.92),
        (45.3, 42.38, 3.92),
        (49.5, 42.38, 6.22),
    ):
        box_xy(cx_st - 0.22, cx_st + 0.22, cy_st - 0.22, cy_st + 0.22, 0.15, z_cap_st, ramp_conc)
        bevel_tile(cx_st - 0.32, cx_st + 0.32, cy_st - 0.32, cy_st + 0.32, z_cap_st - 0.22, z_cap_st + 0.02, 0.04, br_cap)

    # (B) LEFT/BEHIND GENTLY-SLOPING CURVED WHITE-RAILED CONCRETE BICYCLE/PEDESTRIAN RAMP (缓坡斜坡引道)
    # Sweeps smoothly from (lx=15.5, ly=48.5, Z=0.18) -> (lx=29.0, ly=46.6, Z=2.30) -> (lx=41.85, ly=44.14, Z=4.35)!
    bk0 = (15.50, 48.50, 0.18)
    bk1 = (28.80, 46.70, 2.28)
    bk2 = (41.85, 44.14, 4.35)
    n_bk = 22
    bk_ring = (
        (-0.92, -0.38),  # 0: SW soffit
        (0.92, -0.38),   # 1: NE soffit
        (0.96, 0.12),    # 2: NE curb outer top
        (0.84, 0.12),    # 3: NE curb inner top
        (0.84, 0.00),    # 4: NE deck edge
        (-0.84, 0.00),   # 5: SW deck edge
        (-0.84, 0.12),   # 6: SW curb inner top
        (-0.96, 0.12),   # 7: SW curb outer top
    )
    nbk_r = len(bk_ring)
    bk_rmats = (br_soffit, ramp_conc, ramp_conc, ramp_conc, tread_conc, ramp_conc, ramp_conc, ramp_conc)
    bk_verts = []
    rail_sw_pts = []
    rail_ne_pts = []
    for k in range(n_bk + 1):
        t = k / n_bk
        u = 1.0 - t
        bx = u * u * bk0[0] + 2.0 * u * t * bk1[0] + t * t * bk2[0]
        by = u * u * bk0[1] + 2.0 * u * t * bk1[1] + t * t * bk2[1]
        bz = u * u * bk0[2] + 2.0 * u * t * bk1[2] + t * t * bk2[2]
        tx = 2.0 * u * (bk1[0] - bk0[0]) + 2.0 * t * (bk2[0] - bk1[0])
        ty = 2.0 * u * (bk1[1] - bk0[1]) + 2.0 * t * (bk2[1] - bk1[1])
        tl = max(1e-6, math.hypot(tx, ty))
        nx_b, ny_b = -ty / tl, tx / tl
        for v_off, dz_b in bk_ring:
            z_cl = max(0.15, bz + dz_b)
            bk_verts.append((bx + nx_b * v_off, by + ny_b * v_off, z_cl))
        rail_sw_pts.append((bx - nx_b * 0.89, by - ny_b * 0.89, bz + 0.12))
        rail_ne_pts.append((bx + nx_b * 0.89, by + ny_b * 0.89, bz + 0.12))

    bk_faces = []
    bk_fmats = []
    for k in range(n_bk):
        ba, bb = k * nbk_r, (k + 1) * nbk_r
        for i in range(nbk_r):
            j = (i + 1) % nbk_r
            bk_faces.append((ba + i, ba + j, bb + j, bb + i))
            bk_fmats.append(bk_rmats[i])
    mesh_safe(bk_verts, bk_faces, bk_fmats)
    build_white_balustrade_path(rail_sw_pts, bal_step=0.24)
    build_white_balustrade_path(rail_ne_pts, bal_step=0.28)

    # 4 Slender square concrete columns + flared capitals under curved bike/pedestrian ramp (step_22 & step_28_f2!)
    for t_col in (0.20, 0.44, 0.68, 0.88):
        u = 1.0 - t_col
        cx_b = u * u * bk0[0] + 2.0 * u * t_col * bk1[0] + t_col * t_col * bk2[0]
        cy_b = u * u * bk0[1] + 2.0 * u * t_col * bk1[1] + t_col * t_col * bk2[1]
        cz_b = u * u * bk0[2] + 2.0 * u * t_col * bk1[2] + t_col * t_col * bk2[2] - 0.38
        if cz_b > 0.35:
            box_xy(cx_b - 0.21, cx_b + 0.21, cy_b - 0.21, cy_b + 0.21, 0.15, cz_b, ramp_conc)
            bevel_tile(cx_b - 0.32, cx_b + 0.32, cy_b - 0.48, cy_b + 0.48, max(0.16, cz_b - 0.20), cz_b + 0.02, 0.04, br_cap)
