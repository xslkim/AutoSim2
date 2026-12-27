"""Siyuanqiao North — Jingmi Rd (G101) & Curving Capital Airport Express Viaduct (Wave-2 GTA / R72 1080p64 Craft).

Local coordinate frame (near-border X<=1000, Y>=7000 lock declared by lead):
  origin = (859.2, 7035.6, 0.0), rotation_deg = -40.23
  +Y = 40.23 deg NE outbound along Jingmi Rd G101, +X = SE right viaduct side, -X = NW left hotel side
  Mandatory Two-Zone Safe Local Bounds:
    Zone 1 (ly in [-2.5, +154.0]): lx in [-114.0, +39.8]
    Zone 2 (ly in [154.0, +181.0]): lx in [-84.0, +17.5] (viaduct deck capped at ly <= 173.5)
"""

from __future__ import annotations

import math
from random import Random


def _x_viaduct(y: float) -> float:
    dy = max(0.0, y - 15.0)
    return 12.2 + 0.000155 * dy * dy


def _dx_viaduct(y: float) -> float:
    return 0.00031 * max(0.0, y - 15.0)


def build_street(ir, root) -> None:
    rng = Random(203201)
    wear_rng = Random(203202)

    def mat(
        name: str,
        color: str,
        rough: float = 0.80,
        metal: float = 0.0,
        kind: str = "plain",
        emit: float = 0.0,
    ) -> int:
        return ir.mat(f"JM_S_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit)

    # -------------------------------------------------------------------------
    # 5-Layer G101 Arterial Asphalt, Median Anti-Dust Mesh & Curb/Paver Palette
    # -------------------------------------------------------------------------
    asphalt_base = mat("AsphaltBase", "#5a5956", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#52514f", rough=0.81, kind="asphalt")
    asphalt_joint = mat("AsphaltColdJoint", "#555451", rough=0.82, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#66625b", rough=0.88, kind="asphalt")
    asphalt_damp = mat("AsphaltDrainDamp", "#42413f", rough=0.76, kind="asphalt")
    asphalt_polish = mat("AsphaltWheelPolish", "#51514f", rough=0.74, kind="asphalt")
    asphalt_worn = mat("AsphaltWheelWorn", "#565553", rough=0.79, kind="asphalt")
    tar_seam = mat("BitumenCrackSeal", "#282827", rough=0.46)
    gutter_conc = mat("GutterConc", "#7d7a74", rough=0.82)

    mortar_dark = mat("MortarBedDark", "#3c3834", rough=0.92)
    lot_apron = mat("LotApron", "#726e68", rough=0.86)
    grove_earth = mat("GroveEarth", "#595146", rough=0.91)
    median_soil = mat("MedianSoil", "#685c4e", rough=0.90)
    mesh_teals = [
        mat("MedianAntiDustMesh0", "#5f786e", rough=0.86),
        mat("MedianAntiDustMesh1", "#667e74", rough=0.85),
        mat("MedianAntiDustMesh2", "#536b61", rough=0.88),
        mat("MedianSoilPeek", "#695d4e", rough=0.90),
    ]

    curb_stones = [
        mat("CurbGranite0", "#918d86", rough=0.75),
        mat("CurbGranite1", "#85817a", rough=0.78),
        mat("CurbGranite2", "#9a968e", rough=0.74),
        mat("CurbGranite3", "#7b7770", rough=0.80),
    ]
    sw_pavers = [
        mat("SidewalkPaver0", "#96928b", rough=0.79),
        mat("SidewalkPaver1", "#8a867f", rough=0.81),
        mat("SidewalkPaver2", "#9f9b94", rough=0.77),
        mat("SidewalkPaver3", "#807c76", rough=0.83),
        mat("SidewalkPaver4", "#918b83", rough=0.80),
    ]
    paint_white = mat("PaintThermoWhite", "#e2dfd4", rough=0.61, kind="paint")
    paint_worn = mat("PaintThermoWorn", "#c7c3b8", rough=0.69, kind="paint")
    tactile_yellow = mat("TactileYellow", "#d2a134", rough=0.62, kind="paint")
    tactile_yellow_alt = mat("TactileYellowAlt", "#c4942c", rough=0.65, kind="paint")

    # -------------------------------------------------------------------------
    # True 3D Wave-Corrugated Green Hoardings, Hazard Skirt & Civic Plaques
    # -------------------------------------------------------------------------
    hoard_greens = [
        mat("HoardGreen0", "#224635", rough=0.76, metal=0.14),
        mat("HoardGreen1", "#1e3e2f", rough=0.78, metal=0.14),
        mat("HoardGreen2", "#274e3c", rough=0.74, metal=0.15),
        mat("HoardGreen3", "#1b382a", rough=0.80, metal=0.13),
    ]
    hoard_trim = mat("HoardPostTrim", "#173125", rough=0.68, metal=0.22)
    hoard_steel = mat("HoardBackSteel", "#7e8589", rough=0.42, metal=0.66, kind="metal")
    haz_yellow = mat("HazardYellow", "#d9aa26", rough=0.52, kind="paint")
    haz_black = mat("HazardBlack", "#1e1f1e", rough=0.72)

    plaque_border = mat("PlaqueMintBorder", "#c5dcd3", rough=0.48, kind="paint")
    plaque_white = mat("PlaqueWhite", "#ebf0ee", rough=0.46, kind="paint")
    plaque_red = mat("PlaqueCrimson", "#b4423b", rough=0.50, kind="paint")
    plaque_gold = mat("PlaqueGold", "#e4c267", rough=0.45, kind="paint")
    plaque_green = mat("PlaqueParkGreen", "#4a8e60", rough=0.54)
    plaque_green_lt = mat("PlaqueParkLight", "#77b57e", rough=0.54)
    plaque_sky = mat("PlaqueCitySky", "#88b6cc", rough=0.52)
    plaque_teal = mat("PlaqueTextTeal", "#245552", rough=0.50)
    notice_blue = mat("SafetyNoticeBlue", "#1d4e8f", rough=0.44, kind="paint")

    # -------------------------------------------------------------------------
    # Airport Express Precast Box-Girder Viaduct, Bearings & PVC Downspout
    # -------------------------------------------------------------------------
    conc_soffit = mat("ViaductSoffit", "#797d82", rough=0.82)
    conc_web = mat("ViaductWeb", "#9b9fa5", rough=0.76)
    conc_web_alt = mat("ViaductWebAlt", "#94989e", rough=0.78)
    conc_bright = mat("ViaductCoping", "#aeb2b7", rough=0.72)
    conc_groove = mat("ViaductExpJoint", "#2c2f32", rough=0.88)
    conc_pier = mat("ViaductPier0", "#95999f", rough=0.77)
    conc_pier_alt = mat("ViaductPier1", "#91959b", rough=0.78)
    conc_pier_flute = mat("ViaductPierFlute", "#7f8389", rough=0.81)
    conc_cap_top = mat("ViaductCapTop", "#a3a7ac", rough=0.75)
    conc_cap_under = mat("ViaductCapUnder", "#787c82", rough=0.82)
    pedestal_conc = mat("BearingPedestalConc", "#b2b5ba", rough=0.73)
    bearing_rubber = mat("ElastomericBearing", "#232528", rough=0.74, metal=0.18)
    bearing_steel = mat("BearingSolePlate", "#45494e", rough=0.48, metal=0.65, kind="metal")

    # Subtle graduated rainwater runoff stains (NO thick black zebra stripes!)
    stain_core = mat("RainRunoffCore", "#2b2e32", rough=0.88)
    stain_mid = mat("RainRunoffMid", "#41454a", rough=0.86)
    stain_wash = mat("RainRunoffWash", "#5f6369", rough=0.84)

    pipe_pvc = mat("DownspoutPVC", "#9da3a9", rough=0.38, metal=0.12)
    pipe_pvc_collar = mat("DownspoutSocket", "#8c9298", rough=0.42, metal=0.14)
    strap_rust = mat("StrapCollarRust", "#382b26", rough=0.58, metal=0.56, kind="metal")
    track_bed = mat("TrackSlab", "#64676a", rough=0.85)
    steel_rail = mat("TrackRail", "#767a7e", rough=0.36, metal=0.78, kind="metal")
    lim_rail = mat("LimReactionRail", "#999fa5", rough=0.34, metal=0.72, kind="metal")
    cast_iron = mat("CastIron", "#484340", rough=0.58, metal=0.54, kind="metal")
    cast_iron_rib = mat("CastIronRib", "#5a544f", rough=0.51, metal=0.60, kind="metal")
    drain_pit = mat("DrainPit", "#1b1c1d", rough=0.92)

    # Strict Two-Zone vertex clamp helper (Zone 1: ly<=154 -> [-114, 39.8]; Zone 2: ly>154 -> [-84, 17.5])
    def safe_x_bounds(yv: float) -> tuple[float, float]:
        if yv <= 153.96:
            return (-113.0, 39.4)
        return (-83.0, 17.18)

    def clamp_pt(px: float, py: float, pz: float) -> tuple[float, float, float]:
        cy = max(-2.35, min(180.6, py))
        xmin, xmax = safe_x_bounds(cy)
        cx = max(xmin, min(xmax, px))
        return (cx, cy, pz)

    def mesh_safe(verts, faces, m, smooth: bool = False) -> None:
        root.mesh([clamp_pt(vx, vy, vz) for vx, vy, vz in verts], faces, m, smooth=smooth)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        ya = max(-2.3, min(y0, y1))
        yb = min(180.5, max(y0, y1))
        if yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        # Split automatically across Zone 1 / Zone 2 boundary y = 153.95 if spanning both!
        if ya < 153.95 < yb:
            box_xy(x0, x1, ya, 153.95, z0, z1, m)
            box_xy(x0, x1, 153.95, yb, z0, z1, m)
            return
        xmin, xmax = safe_x_bounds(yb)
        xa = max(xmin, min(x0, x1))
        xb = min(xmax, max(x0, x1))
        if xb - xa < 1e-4:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    _BEVEL_FACES = ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7))

    def bevel_tile(x0: float, x1: float, y0: float, y1: float, z_bed: float, z_top: float, bev: float, m: int) -> None:
        ya = max(-2.3, y0)
        yb = min(180.5, y1)
        if yb - ya < 0.02:
            return
        xmin, xmax = safe_x_bounds(yb)
        xa = max(xmin, x0)
        xb = min(xmax, x1)
        w = xb - xa
        h = yb - ya
        b = min(bev, w * 0.32, h * 0.32)
        if w < 0.02 or b < 1e-4:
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

    # 3-slope chamfered granite curbstone along Y
    def curb_stone_y(x_road: float, x_back: float, y0: float, y1: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.028
        z_sh = z_top - cham
        if x_road < x_back:  # road on -X (e.g. outbound right curb x_road=8.80, x_back=9.06; median west face -7.40..-7.14)
            prof = ((x_road, z_bot), (x_back, z_bot), (x_back, z_top), (x_road + cham, z_top), (x_road, z_sh))
        else:  # road on +X (e.g. outbound median east face x_road=-5.60, x_back=-5.86; inbound left curb -19.60..-19.86)
            prof = ((x_back, z_bot), (x_road, z_bot), (x_road, z_sh), (x_road - cham, z_top), (x_back, z_top))
        faces = ((4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9))
        pts = [(px, y0, pz) for px, pz in prof] + [(px, y1, pz) for px, pz in prof]
        mesh_safe(pts, faces, m)

    # -------------------------------------------------------------------------
    # 1. TWO-ZONE SUB-GRADE GROUND SEAL & ROADSIDE LOT APRONS
    # -------------------------------------------------------------------------
    box_xy(-113.0, 39.4, -2.2, 153.95, -0.35, -0.006, mortar_dark)
    box_xy(-83.0, 17.35, 153.95, 180.4, -0.35, -0.006, mortar_dark)

    # Left (NW) auto-workshop / hotel compound aprons behind left hoarding (lx < -20.5)
    box_xy(-113.0, -20.5, -1.9, 153.95, -0.005, 0.140, lot_apron)
    box_xy(-83.0, -20.5, 153.95, 180.0, -0.005, 0.140, lot_apron)

    # Right (SE) winter poplar grove earth & Lido skyline lot aprons behind right hoarding
    box_xy(11.6, 26.2, -1.9, 153.95, -0.005, 0.120, grove_earth)
    box_xy(26.2, 39.4, -1.9, 153.95, -0.005, 0.140, lot_apron)
    box_xy(12.2, 17.35, 153.95, 179.0, -0.005, 0.120, grove_earth)

    # -------------------------------------------------------------------------
    # 2. JINGMI RD (G101) 5-LAYER ARTERIAL ASPHALT PATINA, MANHOLES & DRAINS
    # -------------------------------------------------------------------------
    # Outbound NE carriageway: lx in [-5.60, +8.80]; Inbound SW carriageway: lx in [-19.60, -7.40]
    box_xy(-5.60, 8.80, -2.1, 180.2, -0.045, 0.0, asphalt_base)
    box_xy(-19.60, -7.40, -2.1, 180.2, -0.045, 0.0, asphalt_base)
    box_xy(-20.6, 12.2, 178.0, 180.4, 0.0, 0.12, lot_apron)

    # Concrete gutter bands & narrow 0.47 m curb gutter dust windrows (SYQ_01_axis)
    for gx0, gx1 in ((8.50, 8.80), (-5.60, -5.34), (-7.66, -7.40), (-19.60, -19.32)):
        box_xy(gx0, gx1, -1.9, 178.0, 0.0, 0.0014, gutter_conc)
    for ox0, ox1 in ((8.05, 8.52), (-5.34, -4.98), (-7.98, -7.66), (-19.32, -18.75)):
        box_xy(ox0, ox1, -1.8, 172.0, 0.0, 0.0010, asphalt_dust)

    # Longitudinal paving-machine cold joints & tar-rimmed utility patches
    for jx in (-1.95, 1.72, 5.38, -11.15, -14.70):
        box_xy(jx - 0.035, jx + 0.035, -1.8, 174.0, 0.0, 0.0013, asphalt_joint)
    for tx0, tx1, ty0, ty1 in (
        (2.4, 5.1, 14.5, 21.0),
        (-4.8, -2.1, 29.0, 35.5),
        (5.6, 8.3, 42.0, 51.0),
        (-14.2, -11.4, 18.0, 26.5),
    ):
        box_xy(tx0, tx1, ty0, ty1, 0.0, 0.0015, asphalt_joint)
        for bx0, bx1, by0, by1 in (
            (tx0 - 0.02, tx1 + 0.02, ty0 - 0.018, ty0 + 0.018),
            (tx0 - 0.02, tx1 + 0.02, ty1 - 0.018, ty1 + 0.018),
            (tx0 - 0.018, tx0 + 0.018, ty0, ty1),
            (tx1 - 0.018, tx1 + 0.018, ty0, ty1),
        ):
            box_xy(bx0, bx1, by0, by1, 0.0006, 0.0028, tar_seam)
    for _ in range(34):
        py = rng.uniform(1.0, 166.0)
        px = rng.choice((rng.uniform(-5.1, 8.2), rng.uniform(-19.0, -7.9)))
        pw = rng.uniform(0.7, 2.3)
        pl = rng.uniform(2.2, 8.5)
        box_xy(px - pw * 0.5, px + pw * 0.5, py - pl * 0.5, min(176.0, py + pl * 0.5), 0.0, 0.0012, asphalt_patch)

    # Dual glossy wheel-track polish ribbons per lane (rough=0.62 & 0.70, matching SYQ_01_axis specular streaks!)
    for lane_c in (-3.75, -0.10, 3.55, 6.95, -9.30, -12.90, -16.25):
        for w_off in (-0.82, 0.82):
            if abs(lane_c - 6.95) < 0.2 and w_off > 0:
                continue
            for y_start, n_seg, step_y in ((-0.5, 24, 2.5), (59.0, 22, 2.6), (116.0, 18, 3.1)):
                cx = lane_c + w_off + wear_rng.uniform(-0.04, 0.04)
                v_in, v_out = [], []
                for j in range(n_seg):
                    hw = wear_rng.uniform(0.14, 0.24) if 0 < j < n_seg - 1 else 0.04
                    cx += wear_rng.uniform(-0.026, 0.026)
                    cy = min(176.0, y_start + j * step_y + wear_rng.uniform(-0.25, 0.25))
                    v_in.extend(((cx - hw, cy, 0.0022), (cx + hw, cy, 0.0022)))
                    v_out.extend(((cx - hw * 1.48, cy, 0.0017), (cx + hw * 1.48, cy, 0.0017)))
                f_q = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_seg - 1)]
                mesh_safe(v_out, f_q, asphalt_worn)
                mesh_safe(v_in, f_q, [asphalt_polish if k % 6 != 4 else asphalt_worn for k in range(n_seg - 1)])

    # Meandering 3 mm proud glossy bitumen crack-seal snakes
    for px, py, dx, dy, steps in (
        (-2.5, 4.5, 0.03, 0.84, 24),
        (1.5, 6.2, -0.025, 0.88, 26),
        (3.6, 16.5, 0.34, 0.04, 12),
        (6.2, 9.0, 0.02, 0.86, 20),
        (-0.9, 31.0, 0.03, 0.90, 22),
        (2.8, 44.0, -0.03, 0.88, 20),
        (-10.4, 11.0, 0.03, 0.92, 24),
        (-14.6, 24.0, -0.02, 0.90, 20),
    ):
        for _ in range(steps):
            qx = px + dx + wear_rng.uniform(-0.045, 0.045)
            qy = min(174.0, py + dy + wear_rng.uniform(-0.055, 0.055))
            root.beam(clamp_pt(px, py, 0.0028), clamp_pt(qx, qy, 0.0028), wear_rng.uniform(0.017, 0.032), 0.0018, tar_seam)
            px, py = qx, qy

    # 4 mm proud worn thermoplastic lane markings (solid median/shoulder lines + dashed lane lines)
    for solid_x in (-5.30, 5.42, -7.70, -17.65):
        y_l = -1.8
        li = 0
        while y_l < 176.5:
            yn_l = min(177.0, y_l + 4.5)
            box_xy(solid_x - 0.08, solid_x + 0.08, y_l, yn_l, 0.0, 0.0036, paint_white if li % 4 != 2 else paint_worn)
            y_l = yn_l
            li += 1
    for dash_x in (-1.92, 1.75, -11.15, -14.70):
        y_d = 0.0
        di = 0
        while y_d + 4.0 <= 176.0:
            box_xy(dash_x - 0.075, dash_x + 0.075, y_d, y_d + 4.0, 0.0, 0.0036, paint_white if di % 3 != 1 else paint_worn)
            y_d += 10.0
            di += 1

    # 32-segment concentric waffle-ribbed cast-iron manholes (including step_18_f1 foreground right lane!)
    def add_manhole(cx: float, cy: float, radius: float = 0.37) -> None:
        root.cylinder((cx, cy, 0.0), (cx, cy, 0.0025), radius + 0.16, asphalt_damp, segments=32)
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

    for mx, my in ((4.85, 11.8), (6.95, 23.5), (2.25, 47.0), (-3.15, 82.0), (7.05, 96.0), (-12.5, 29.0), (-16.0, 74.0)):
        add_manhole(mx, my, 0.37)
    for dy_s in range(8, 170, 18):
        add_storm_drain(8.62, float(dy_s))
        add_storm_drain(-19.42, float(dy_s + 6))

    # -------------------------------------------------------------------------
    # 3. FOREGROUND 3D CHAMFERED CURBS, BEVEL SIDEWALK PAVERS, TACTILE TILES
    #    & UNDULATING 3D WRINKLED TEAL-GREEN MEDIAN ANTI-DUST MESH
    # -------------------------------------------------------------------------
    # Central raised median (lx in [-7.40, -5.60], Z = 0.0 .. 0.25): 0.60 m chamfered granite curbstones
    y_c = -1.8
    ci = 0
    while y_c < 176.9:
        step_c = 0.60 if y_c < 90.0 else 1.20
        yn = min(177.0, y_c + step_c)
        curb_stone_y(-5.60, -5.88, y_c + 0.004, yn - 0.004, -0.01, 0.255, curb_stones[ci % 4])
        curb_stone_y(-7.40, -7.12, y_c + 0.004, yn - 0.004, -0.01, 0.255, curb_stones[(ci + 1) % 4])
        curb_stone_y(8.80, 9.06, y_c + 0.004, yn - 0.004, -0.01, 0.156, curb_stones[(ci + 2) % 4])
        curb_stone_y(-19.60, -19.86, y_c + 0.004, yn - 0.004, -0.01, 0.156, curb_stones[(ci + 3) % 4])
        y_c = yn
        ci += 1

    # Median soil bed + true undulating 3D wrinkled teal-green anti-dust mesh (防尘绿网)!
    box_xy(-7.12, -5.88, -1.8, 177.0, 0.0, 0.215, median_soil)
    n_mu = 16
    y_vals_m = [round(-1.6 + k * 0.20, 3) for k in range(885)]  # -1.6 .. 175.20
    m_verts = []
    for yv in y_vals_m:
        for ui in range(n_mu + 1):
            uf = ui / n_mu
            xv = -7.11 + uf * 1.22
            # Tuck down into soil edges at uf=0 and uf=1; billow & wrinkle organically across middle
            edge_env = math.sin(math.pi * uf) ** 0.52
            wrinkle = (
                0.022 * math.sin(yv * 2.15 + uf * 4.8)
                + 0.014 * math.cos(yv * 4.10 - uf * 7.2)
                + 0.009 * math.sin(yv * 0.68 + uf * 2.3)
            )
            zv = 0.210 + edge_env * (0.034 + wrinkle)
            m_verts.append((xv, yv, zv))
    m_faces = []
    m_mats = []
    stride_m = n_mu + 1
    for r_k in range(len(y_vals_m) - 1):
        yv_m = y_vals_m[r_k]
        for ui in range(n_mu):
            a = r_k * stride_m + ui
            b = a + 1
            c = a + stride_m + 1
            d = a + stride_m
            m_faces.append((a, b, c, d))
            # Occasional weathered gap/tear revealing winter soil clods underneath (step_16_seed & step_18_f1!)
            patch_h = math.sin(yv_m * 0.43 + ui * 1.3) + 0.5 * math.cos(yv_m * 1.13 - ui * 0.7)
            if patch_h > 1.24 and 1 < ui < n_mu - 1:
                m_mats.append(mesh_teals[3])
            else:
                m_mats.append(mesh_teals[(r_k // 6 + ui) % 3])
    mesh_safe(m_verts, m_faces, m_mats, smooth=True)
    # Concrete hold-down bricks pinning the green anti-dust mesh along the median edges every ~2.2 m
    y_wt = 0.2
    wi = 0
    while y_wt < 162.0:
        wx_p = -6.02 if wi % 2 == 0 else -6.98
        bevel_tile(wx_p - 0.11, wx_p + 0.11, y_wt - 0.06, y_wt + 0.06, 0.215, 0.272, 0.006, curb_stones[wi % 4])
        y_wt += 2.15 + (wi % 3) * 0.35
        wi += 1

    # Right & Left sidewalk mortar beds + individual 5-face 3D bevel granite pavers
    box_xy(9.05, 13.8, -1.9, 132.0, -0.02, 0.144, mortar_dark)
    box_xy(9.05, 16.5, 132.0, 153.85, -0.02, 0.150, sw_pavers[1])
    box_xy(9.05, 16.5, 153.85, 174.5, -0.02, 0.150, sw_pavers[2])
    box_xy(-20.65, -19.85, -1.9, 126.0, -0.02, 0.144, mortar_dark)
    box_xy(-20.65, -19.85, 126.0, 175.0, -0.02, 0.150, sw_pavers[1])

    # Individual 0.40 m 3D ribbed yellow tactile paving along right shoulder (ly = 18..126)
    box_xy(9.26, 9.62, 18.0, 174.0, 0.143, 0.150, tactile_yellow_alt)
    yt = 18.2
    while yt <= 122.0:
        tm = tactile_yellow if int(yt * 2.5) % 2 == 0 else tactile_yellow_alt
        bevel_tile(9.26, 9.62, yt - 0.195, yt + 0.195, 0.144, 0.153, 0.006, tm)
        for rx in (-0.112, -0.037, 0.037, 0.112):
            bevel_tile(9.44 + rx - 0.014, 9.44 + rx + 0.014, yt - 0.155, yt + 0.155, 0.153, 0.157, 0.004, tm)
        yt += 0.40
    box_xy(9.27, 9.61, 122.2, 174.0, 0.145, 0.154, tactile_yellow)

    # Individual 3D bevel granite pavers on Right shoulder/bike apron (ly = -1.6 .. 98.0) & Left apron (ly = -1.6 .. 92.0)
    box_xy(9.05, 14.5, 98.0, 132.0, -0.02, 0.150, sw_pavers[1])
    box_xy(-20.65, -19.85, 92.0, 126.0, -0.02, 0.150, sw_pavers[1])
    row_y = -1.6
    r_idx = 0
    while row_y < 97.9:
        dy_p = 0.19 if row_y < 54.0 else 0.36
        y1_p = min(98.0, row_y + dy_p - 0.006)
        xh_cur = _x_viaduct(0.5 * (row_y + y1_p)) - 2.42
        dx_p = 0.21 if row_y < 54.0 else 0.34
        stag = (dx_p * 0.5) if (r_idx % 2 == 1) else 0.0
        xx = 9.065 - stag
        c_k = 0
        while xx < xh_cur - 0.03:
            x0_p = max(9.065, xx)
            x1_p = min(xh_cur, xx + dx_p - 0.006)
            if x1_p - x0_p >= 0.040:
                cx_m = 0.5 * (x0_p + x1_p)
                if not (row_y >= 17.95 and 9.25 <= cx_m <= 9.63):
                    mp = sw_pavers[(r_idx * 5 + c_k * 3 + rng.randrange(2)) % 5]
                    bevel_tile(x0_p, x1_p, row_y, y1_p, 0.144, 0.151 + rng.uniform(-0.001, 0.001), 0.005, mp)
            xx += dx_p
            c_k += 1
        # Left apron pavers (-20.52 .. -19.865)
        if row_y < 91.9:
            for lx_a, lx_b in ((-20.52, -20.20), (-20.19, -19.865)):
                mp_l = sw_pavers[(r_idx * 3 + int(abs(lx_a) * 10)) % 5]
                bevel_tile(lx_a, lx_b, row_y, y1_p, 0.144, 0.151, 0.0045, mp_l)
        row_y += dy_p
        r_idx += 1

    # -------------------------------------------------------------------------
    # 4. TRUE 3D WAVE-CORRUGATED GREEN MUNICIPAL HOARDINGS (左右两侧绿色施工围挡)
    #    + 3D 45° HAZARD STRIPES + OCTAGONAL CIVIC & BLUE SAFETY NOTICE PLAQUES
    # -------------------------------------------------------------------------
    oct_angles = [math.pi * (0.125 + 0.25 * k) for k in range(8)]
    civic_slogans = (
        ("创建文明城区", "人人参与 共建共享"),
        ("文明健康", "绿色环保"),
        ("光盘行动", "拒绝餐饮浪费"),
        ("关爱未成年人", "健康快乐成长"),
        ("文明交通", "礼让斑马线"),
    )

    def add_octagon_plaque(
        cx: float,
        cy: float,
        cz: float,
        nx: float,
        ny: float,
        tx_read: float,
        ty_read: float,
        text_yaw: float,
        bay_k: int,
        is_red: bool = False,
        detailed_text: bool = True,
    ) -> None:
        # 3D bevel-extruded mint octagonal outer frame + crisp white/crimson inner board (proud of 28mm corrugations!)
        for r_out, r_in, z_b, z_f, pm in (
            (0.56, 0.545, 0.016, 0.032, plaque_border),
            (0.51, 0.502, 0.030, 0.038, plaque_red if is_red else plaque_white),
        ):
            pts_b = [
                (cx + nx * z_b + tx_read * (math.cos(a) * r_out), cy + ny * z_b + ty_read * (math.cos(a) * r_out), cz + math.sin(a) * r_out)
                for a in oct_angles
            ]
            pts_f = [
                (cx + nx * z_f + tx_read * (math.cos(a) * r_in), cy + ny * z_f + ty_read * (math.cos(a) * r_in), cz + math.sin(a) * r_in)
                for a in oct_angles
            ]
            faces_o = [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)] + [tuple(range(8, 16))]
            mesh_safe(pts_b + pts_f, faces_o, pm)

        def put_quad(u0: float, u1: float, w0: float, w1: float, off_n: float, qm: int) -> None:
            q_pts = [
                (cx + nx * off_n + tx_read * u0, cy + ny * off_n + ty_read * u0, cz + w0),
                (cx + nx * off_n + tx_read * u1, cy + ny * off_n + ty_read * u1, cz + w0),
                (cx + nx * off_n + tx_read * u1, cy + ny * off_n + ty_read * u1, cz + w1),
                (cx + nx * off_n + tx_read * u0, cy + ny * off_n + ty_read * u0, cz + w1),
            ]
            mesh_safe(q_pts, [(0, 1, 2, 3)], qm)

        if not is_red:
            # Multi-layer 3D low-relief park/trees/cityscape silhouette at bottom of white octagon (SYQ_01_closeup!)
            g_pts = [
                (cx + nx * 0.041 + tx_read * u, cy + ny * 0.041 + ty_read * u, cz + w)
                for u, w in ((-0.42, -0.17), (0.42, -0.17), (0.37, -0.34), (0.20, -0.46), (-0.20, -0.46), (-0.37, -0.34))
            ]
            mesh_safe(g_pts, [tuple(range(len(g_pts)))], plaque_green)
            # Miniature skyline towers & park tree crowns above green hill base
            for bu0, bu1, bh, bm in (
                (-0.30, -0.20, 0.01, plaque_sky),
                (-0.18, -0.07, 0.05, plaque_green_lt),
                (0.06, 0.16, 0.03, plaque_sky),
                (0.19, 0.31, -0.01, plaque_green_lt),
            ):
                put_quad(bu0, bu1, -0.22, bh - 0.15, 0.043, bm)
            # Red civic emblem seal at top center
            put_quad(-0.07, 0.07, 0.27, 0.38, 0.043, plaque_red)
            if detailed_text:
                h_txt, sub_txt = civic_slogans[bay_k % len(civic_slogans)]
                root.text_3d(
                    h_txt,
                    clamp_pt(cx + nx * 0.046, cy + ny * 0.046, cz + 0.11),
                    0.105,
                    plaque_teal,
                    local_yaw=text_yaw,
                    max_width=0.72,
                    bold=True,
                    depth=0.012,
                )
                root.text_3d(
                    sub_txt,
                    clamp_pt(cx + nx * 0.046, cy + ny * 0.046, cz - 0.03),
                    0.068,
                    plaque_teal,
                    local_yaw=text_yaw,
                    max_width=0.66,
                    bold=True,
                    depth=0.010,
                )
            else:
                put_quad(-0.31, 0.31, 0.07, 0.14, 0.043, plaque_teal)
                put_quad(-0.25, 0.25, -0.05, 0.00, 0.043, plaque_teal)
        else:
            put_quad(-0.10, 0.10, 0.26, 0.34, 0.042, plaque_gold)
            if detailed_text:
                root.text_3d(
                    "文明北京",
                    clamp_pt(cx + nx * 0.046, cy + ny * 0.046, cz + 0.08),
                    0.11,
                    plaque_gold,
                    local_yaw=text_yaw,
                    max_width=0.66,
                    bold=True,
                    depth=0.012,
                )
                root.text_3d(
                    "共建美好家园",
                    clamp_pt(cx + nx * 0.046, cy + ny * 0.046, cz - 0.06),
                    0.072,
                    plaque_white,
                    local_yaw=text_yaw,
                    max_width=0.66,
                    bold=True,
                    depth=0.010,
                )
            else:
                put_quad(-0.28, 0.28, 0.05, 0.12, 0.043, plaque_gold)
                put_quad(-0.24, 0.24, -0.08, -0.02, 0.043, plaque_white)

    # Highway-blue rectangular municipal safety notice plaque with twin prohibition roundels (step_20_r1 & step_18_f1!)
    def add_blue_safety_plaque(
        cx: float,
        cy: float,
        cz: float,
        nx: float,
        ny: float,
        tx_read: float,
        ty_read: float,
        text_yaw: float,
        detailed_text: bool = True,
    ) -> None:
        yaw_b = math.atan2(ty_read, tx_read)
        root.box(clamp_pt(cx + nx * 0.022, cy + ny * 0.022, cz), (0.80, 0.022, 0.56), plaque_white, local_yaw=yaw_b)
        root.box(clamp_pt(cx + nx * 0.028, cy + ny * 0.028, cz), (0.75, 0.018, 0.51), notice_blue, local_yaw=yaw_b)
        # Twin red-and-white circular prohibition roundels at upper half
        for u_c in (-0.18, 0.18):
            rcx = cx + nx * 0.038 + tx_read * u_c
            rcy = cy + ny * 0.038 + ty_read * u_c
            rcz = cz + 0.09
            root.cylinder(
                clamp_pt(rcx - nx * 0.005, rcy - ny * 0.005, rcz),
                clamp_pt(rcx + nx * 0.008, rcy + ny * 0.008, rcz),
                0.105,
                plaque_red,
                segments=16,
            )
            root.cylinder(
                clamp_pt(rcx, rcy, rcz),
                clamp_pt(rcx + nx * 0.011, rcy + ny * 0.011, rcz),
                0.080,
                plaque_white,
                segments=16,
            )
            # Red diagonal slash across roundel
            root.beam(
                clamp_pt(rcx + nx * 0.013 - tx_read * 0.06, rcy + ny * 0.013 - ty_read * 0.06, rcz + 0.06),
                clamp_pt(rcx + nx * 0.013 + tx_read * 0.06, rcy + ny * 0.013 + ty_read * 0.06, rcz - 0.06),
                0.020,
                0.012,
                plaque_red,
            )
        if detailed_text:
            root.text_3d(
                "施工重地 禁止攀爬",
                clamp_pt(cx + nx * 0.042, cy + ny * 0.042, cz - 0.10),
                0.062,
                plaque_white,
                local_yaw=text_yaw,
                max_width=0.66,
                bold=True,
                depth=0.010,
            )
            root.text_3d(
                "注意安全 车辆慢行",
                clamp_pt(cx + nx * 0.042, cy + ny * 0.042, cz - 0.19),
                0.056,
                plaque_white,
                local_yaw=text_yaw,
                max_width=0.64,
                bold=True,
                depth=0.010,
            )

    def build_corrugated_hoarding_bay(
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        face_sign: float,
        bay_idx: int,
        allow_red: bool = False,
        allow_blue: bool = False,
    ) -> None:
        # face_sign = -1.0 for Right hoarding (road normal points -X); +1.0 for Left hoarding (road normal points +X)
        dx, dy = x1 - x0, y1 - y0
        blen = math.hypot(dx, dy)
        if blen < 0.25:
            return
        tx, ty = dx / blen, dy / blen
        nx, ny = (ty * face_sign, -tx * face_sign)
        yaw = math.atan2(dy, dx)
        mx, my = 0.5 * (x0 + x1), 0.5 * (y0 + y1)

        # True 3D vertical 6-point rounded-trapezoidal wave-corrugated green hoarding sheet (Z = 0.55 .. 2.59)!
        rib_pitch = 0.115 if my < 96.0 else (0.19 if my < 142.0 else 0.34)
        n_ribs = max(4, int(round((blen - 0.07) / rib_pitch)))
        rp = (blen - 0.07) / n_ribs
        # 6 profile stations per rib period: deep valley -> mid slope -> crest -> crest -> mid slope -> deep valley (30 mm relief!)
        prof_sn = [(0.035, -0.015)]
        for rk in range(n_ribs):
            s_base = 0.035 + rk * rp
            prof_sn.extend(
                (
                    (s_base + rp * 0.14, -0.015),
                    (s_base + rp * 0.24, 0.002),
                    (s_base + rp * 0.34, 0.015),
                    (s_base + rp * 0.66, 0.015),
                    (s_base + rp * 0.76, 0.002),
                    (s_base + rp * 0.86, -0.015),
                )
            )
        prof_sn.append((blen - 0.035, -0.015))

        z_rows = (0.55, 1.06, 1.57, 2.08, 2.59) if my < 110.0 else (0.55, 1.57, 2.59)
        h_verts = []
        for zv in z_rows:
            for sv, nv_off in prof_sn:
                h_verts.append((x0 + tx * sv + nx * nv_off, y0 + ty * sv + ny * nv_off, zv))
        np_s = len(prof_sn)
        h_faces = []
        h_mats = []
        g_main = hoard_greens[bay_idx % len(hoard_greens)]
        g_slope = hoard_greens[(bay_idx + 2) % len(hoard_greens)]
        g_valley = hoard_greens[(bay_idx + 1) % len(hoard_greens)]
        for zr in range(len(z_rows) - 1):
            b0, b1 = zr * np_s, (zr + 1) * np_s
            for pi in range(np_s - 1):
                if face_sign < 0:
                    h_faces.append((b0 + pi, b1 + pi, b1 + pi + 1, b0 + pi + 1))
                else:
                    h_faces.append((b0 + pi, b0 + pi + 1, b1 + pi + 1, b1 + pi))
                mod6 = pi % 6
                h_mats.append(g_main if mod6 in (2, 3) else (g_slope if mod6 in (1, 4) else g_valley))
        mesh_safe(h_verts, h_faces, h_mats)

        # Horizontal sheet-lap shadow strip & self-tapping fastener heads on foreground bays (my < 52 m)
        if my < 52.0:
            for z_screw in (0.92, 2.22):
                for rk_s in range(0, n_ribs, 3):
                    sv_s = 0.035 + (rk_s + 0.5) * rp
                    sx_p = x0 + tx * sv_s + nx * 0.017
                    sy_p = y0 + ty * sv_s + ny * 0.017
                    root.box(clamp_pt(sx_p, sy_p, z_screw), (0.016, 0.016, 0.016), hoard_steel, local_yaw=yaw)

        # Back closure sheet, horizontal C-channel top/bottom/mid girts, dark-green C-post seam & rear steel post
        root.box(clamp_pt(mx - nx * 0.032, my - ny * 0.032, 1.57), (blen - 0.03, 0.030, 2.04), hoard_greens[3], local_yaw=yaw)
        root.box(clamp_pt(mx - nx * 0.010, my - ny * 0.010, 2.615), (blen, 0.11, 0.055), hoard_trim, local_yaw=yaw)
        root.box(clamp_pt(mx - nx * 0.010, my - ny * 0.010, 0.545), (blen, 0.10, 0.045), hoard_trim, local_yaw=yaw)
        root.box(clamp_pt(x0 - nx * 0.006, y0 - ny * 0.006, 1.39), (0.075, 0.095, 2.50), hoard_trim, local_yaw=yaw)
        root.box(clamp_pt(x0 - nx * 0.095, y0 - ny * 0.095, 1.38), (0.075, 0.075, 2.48), hoard_steel, local_yaw=yaw)
        if my < 95.0:
            # Rear galvanized steel diagonal wind-brace strut anchored to concrete block
            root.beam(
                clamp_pt(x0 - nx * 0.10, y0 - ny * 0.10, 2.05),
                clamp_pt(x0 - nx * 0.72, y0 - ny * 0.72, 0.16),
                0.048,
                0.048,
                hoard_steel,
            )

        # True 3D individual-stripe 0.42 m 45° yellow-and-black diagonal hazard kickplate (Z = 0.145 .. 0.545)!
        root.box(clamp_pt(mx - nx * 0.025, my - ny * 0.025, 0.345), (blen, 0.065, 0.40), haz_black, local_yaw=yaw)
        stripe_w = 0.135 if my < 115.0 else 0.21
        shear = 0.28
        n_st = int(blen / stripe_w) + 3
        for k in range(-2, n_st):
            is_yel = k % 2 == 0
            if not is_yel and my >= 115.0:
                continue
            sb0 = max(0.01, min(blen - 0.01, k * stripe_w + 0.003))
            sb1 = max(0.01, min(blen - 0.01, (k + 1) * stripe_w - 0.003))
            st0 = max(0.01, min(blen - 0.01, k * stripe_w - shear + 0.003))
            st1 = max(0.01, min(blen - 0.01, (k + 1) * stripe_w - shear - 0.003))
            if (sb1 - sb0) < 0.018 and (st1 - st0) < 0.018:
                continue
            off_f = 0.016 if is_yel else 0.011
            off_b = 0.004
            b_quad = []
            f_quad = []
            for sv, zv in ((sb0, 0.150), (sb1, 0.150), (st1, 0.535), (st0, 0.535)):
                b_quad.append((x0 + tx * sv + nx * off_b, y0 + ty * sv + ny * off_b, zv))
                f_quad.append((x0 + tx * sv + nx * off_f, y0 + ty * sv + ny * off_f, zv))
            if face_sign < 0:
                b_quad = list(reversed(b_quad))
                f_quad = list(reversed(f_quad))
            s_faces = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]
            mesh_safe(b_quad + f_quad, s_faces, haz_yellow if is_yel else haz_black)

        # Civic octagonal & highway-blue safety notice plaques (step_18_f1 & step_20_r1!)
        if blen >= 2.4:
            tx_read, ty_read = (-tx, -ty) if face_sign < 0 else (tx, ty)
            text_yaw = math.atan2(ty_read, tx_read)
            det_t = my < 50.0
            if allow_blue and bay_idx in (1, 9, 17, 26):
                # Pair an octagonal civic plaque + highway-blue rectangular safety notice plaque in one bay (step_20_r1 right!)
                p_oct_x, p_oct_y = x0 + tx * (blen * 0.68), y0 + ty * (blen * 0.68)
                p_blu_x, p_blu_y = x0 + tx * (blen * 0.24), y0 + ty * (blen * 0.24)
                add_octagon_plaque(p_oct_x, p_oct_y, 1.56, nx, ny, tx_read, ty_read, text_yaw, bay_idx, is_red=False, detailed_text=det_t)
                add_blue_safety_plaque(p_blu_x, p_blu_y, 1.60, nx, ny, tx_read, ty_read, text_yaw, detailed_text=det_t)
            else:
                is_red_p = (allow_red and bay_idx % 3 == 1) or (allow_blue and bay_idx in (4, 14, 23))
                add_octagon_plaque(mx, my, 1.56, nx, ny, tx_read, ty_read, text_yaw, bay_idx, is_red=is_red_p, detailed_text=det_t)

    # Right curving green hoarding: x_h(y) = _x_viaduct(y) - 2.55 (starts at lx = 9.65!), ly in [-1.5, 173.4]
    y_h = -1.5
    b_idx = 0
    while y_h < 173.3:
        yn = min(173.4, y_h + 3.65)
        build_corrugated_hoarding_bay(
            _x_viaduct(y_h) - 2.55,
            y_h,
            _x_viaduct(yn) - 2.55,
            yn,
            face_sign=-1.0,
            bay_idx=b_idx,
            allow_red=False,
            allow_blue=True,
        )
        y_h = yn
        b_idx += 1

    # Left continuous green hoarding: lx = -20.50, ly in [-1.5, 165.0]
    y_h = -1.5
    b_idx = 0
    while y_h < 164.9:
        yn = min(165.0, y_h + 3.70)
        build_corrugated_hoarding_bay(
            -20.50,
            y_h,
            -20.50,
            yn,
            face_sign=1.0,
            bay_idx=b_idx,
            allow_red=True,
            allow_blue=True,
        )
        y_h = yn
        b_idx += 1

    # -------------------------------------------------------------------------
    # 5. CURVING AIRPORT EXPRESS CONCRETE BOX-GIRDER VIADUCT (ly = -2.0 .. 173.4)
    #    Smooth multi-station loft, drip grooves, expansion-joint gaps & trackway
    # -------------------------------------------------------------------------
    # Detailed 26-point cross-section (u perpendicular to curve, z elevation; soffit at Z = 7.69 m!)
    girder_ring = (
        (-2.10, 7.69),   # 0: left soffit corner
        (2.10, 7.69),    # 1: right soffit corner
        (3.26, 9.08),    # 2: right web top
        (3.74, 9.14),    # 3: right drip groove inner
        (3.77, 9.17),    # 4: right drip groove apex
        (3.81, 9.14),    # 5: right drip groove outer
        (3.90, 9.15),    # 6: right wing drip toe
        (3.90, 9.43),    # 7: right slab fascia top
        (3.83, 9.47),    # 8: right shadow reveal inner
        (3.88, 9.53),    # 9: right parapet base
        (3.88, 10.23),   # 10: right parapet upper
        (3.94, 10.26),   # 11: right coping lip outer
        (3.94, 10.36),   # 12: right coping top outer
        (3.62, 10.36),   # 13: right coping top inner
        (3.62, 9.36),    # 14: right inner deck wall
        (-3.62, 9.36),   # 15: left inner deck wall
        (-3.62, 10.36),  # 16: left coping top inner
        (-3.94, 10.36),  # 17: left coping top outer
        (-3.94, 10.26),  # 18: left coping lip outer
        (-3.88, 10.23),  # 19: left parapet upper
        (-3.88, 9.53),   # 20: left parapet base
        (-3.83, 9.47),   # 21: left shadow reveal inner
        (-3.90, 9.43),   # 22: left slab fascia top
        (-3.90, 9.15),   # 23: left wing drip toe
        (-3.81, 9.14),   # 24: left drip groove outer
        (-3.77, 9.17),   # 25: left drip groove apex
        (-3.74, 9.14),   # 26: left drip groove inner
        (-3.26, 9.08),   # 27: left web top
    )
    edge_mats = (
        conc_soffit,  # 0->1 bottom soffit
        conc_web,     # 1->2 right web
        conc_soffit,  # 2->3 right wing
        conc_groove,  # 3->4 drip groove
        conc_groove,  # 4->5 drip groove
        conc_soffit,  # 5->6 drip toe
        conc_bright,  # 6->7 right fascia
        conc_groove,  # 7->8 shadow reveal
        conc_groove,  # 8->9 shadow reveal
        conc_web,     # 9->10 right parapet
        conc_bright,  # 10->11 coping soffit
        conc_bright,  # 11->12 coping outer
        conc_bright,  # 12->13 coping top
        conc_web,     # 13->14 inner parapet
        track_bed,    # 14->15 deck slab
        conc_web,     # 15->16 left inner parapet
        conc_bright,  # 16->17 left coping top
        conc_bright,  # 17->18 left coping outer
        conc_bright,  # 18->19 left coping soffit
        conc_web,     # 19->20 left parapet
        conc_groove,  # 20->21 left shadow reveal
        conc_groove,  # 21->22 left shadow reveal
        conc_bright,  # 22->23 left fascia
        conc_soffit,  # 23->24 left drip toe
        conc_groove,  # 24->25 left drip groove
        conc_groove,  # 25->26 left drip groove
        conc_soffit,  # 26->27 left wing
        conc_web,     # 27->0 left web
    )
    n_gr = len(girder_ring)

    def viaduct_frame(yv: float) -> tuple[float, float, float, float]:
        xv = _x_viaduct(yv)
        d = _dx_viaduct(yv)
        inv = 1.0 / math.hypot(1.0, d)
        return xv, yv, inv, -d * inv

    pier_stations = (14.0, 38.0, 62.0, 86.0, 110.0, 134.0, 158.0)
    # Build dense station list with crisp expansion-joint notches (+/- 0.05 m) over every pier!
    raw_ys = {-2.0, 173.4}
    yk = -2.0
    while yk < 173.4:
        raw_ys.add(round(yk, 3))
        yk += 1.5
    for py_s in pier_stations:
        for off_y in (-0.10, -0.04, 0.04, 0.10):
            raw_ys.add(round(py_s + off_y, 3))
    y_stations = sorted(y for y in raw_ys if -2.01 <= y <= 173.41)

    g_verts = []
    for ys_v in y_stations:
        xv, yv, nx, ny = viaduct_frame(ys_v)
        in_exp_gap = any(abs(ys_v - py_s) < 0.055 for py_s in pier_stations)
        inset = 0.035 if in_exp_gap else 0.0
        for u_off, z_off in girder_ring:
            u_adj = u_off - math.copysign(inset, u_off) if abs(u_off) > 0.5 else u_off
            z_adj = z_off + (0.025 if (in_exp_gap and z_off < 7.8) else (-0.025 if (in_exp_gap and z_off > 10.1) else 0.0))
            g_verts.append((xv + nx * u_adj, yv + ny * u_adj, z_adj))

    g_faces = []
    g_mats = []
    for s_k in range(len(y_stations) - 1):
        ya_s, yb_s = y_stations[s_k], y_stations[s_k + 1]
        ym_s = 0.5 * (ya_s + yb_s)
        is_exp_slot = any(abs(ym_s - py_s) < 0.08 for py_s in pier_stations)
        alt_seg = (int(ym_s // 3.0) % 2) == 1
        base_a = s_k * n_gr
        base_b = (s_k + 1) * n_gr
        for e_i in range(n_gr):
            e_j = (e_i + 1) % n_gr
            g_faces.append((base_a + e_i, base_a + e_j, base_b + e_j, base_b + e_i))
            if is_exp_slot:
                g_mats.append(conc_groove)
            elif alt_seg and e_i in (1, 9, 19, 27):
                g_mats.append(conc_web_alt)
            else:
                g_mats.append(edge_mats[e_i])
    mesh_safe(g_verts, g_faces, g_mats)

    # Capital Airport Express upper deck track slabs, sleepers, Pandrol rail clips, 4 running rails & 2 LIM plates
    y_sl = -1.2
    while y_sl <= 152.5:
        xs_c, ys_c, nxs, nys = viaduct_frame(y_sl)
        sl_yaw = -math.atan(_dx_viaduct(y_sl))
        for tr_c in (-1.335, 1.335):
            root.box(clamp_pt(xs_c + nxs * tr_c, ys_c + nys * tr_c, 9.38), (1.76, 0.26, 0.06), conc_pier, local_yaw=sl_yaw)
        for ru in (-2.05, -0.62, 0.62, 2.05):
            root.box(clamp_pt(xs_c + nxs * ru, ys_c + nys * ru, 9.42), (0.20, 0.16, 0.035), cast_iron, local_yaw=sl_yaw)
        y_sl += 0.85

    y_tr = -1.5
    while y_tr + 2.5 <= 173.0:
        x0, y0, nx0, ny0 = viaduct_frame(y_tr)
        x1, y1, nx1, ny1 = viaduct_frame(y_tr + 2.5)
        for ru in (-2.05, -0.62, 0.62, 2.05):
            if ru > 1.5 and y_tr > 151.0:
                continue
            root.beam(
                clamp_pt(x0 + nx0 * ru, y0 + ny0 * ru, 9.47),
                clamp_pt(x1 + nx1 * ru, y1 + ny1 * ru, 9.47),
                0.08,
                0.13,
                steel_rail,
            )
        for lu in (-1.335, 1.335):
            if lu > 0.5 and y_tr > 151.0:
                continue
            root.beam(
                clamp_pt(x0 + nx0 * lu, y0 + ny0 * lu, 9.43),
                clamp_pt(x1 + nx1 * lu, y1 + ny1 * lu, 9.43),
                0.34,
                0.05,
                lim_rail,
            )
        # Parapet top maintenance safety handrail & inner cable duct brackets along NW & SE copings
        for hu in (-3.78, 3.78):
            if hu > 0 and y_tr > 148.0:
                continue
            root.beam(
                clamp_pt(x0 + nx0 * hu, y0 + ny0 * hu, 10.50),
                clamp_pt(x1 + nx1 * hu, y1 + ny1 * hu, 10.50),
                0.036,
                0.036,
                hoard_steel,
            )
            root.cylinder(
                clamp_pt(x0 + nx0 * hu, y0 + ny0 * hu, 10.36),
                clamp_pt(x0 + nx0 * hu, y0 + ny0 * hu, 10.52),
                0.018,
                hoard_steel,
                segments=6,
            )
        y_tr += 2.5

    # -------------------------------------------------------------------------
    # 6. T-PIERS (圆端形凹槽墩柱 + 双坡外张T形盖梁), 4 RAISED BEARING PEDESTALS +
    #    ELASTOMERIC PADS (13cm GAP!), TAPERED RAIN FANS & 20-SEG PVC DOWNSPOUTS
    # -------------------------------------------------------------------------
    for py_st in pier_stations:
        xv, yv, nx, ny = viaduct_frame(py_st)
        d_sl = _dx_viaduct(py_st)
        p_yaw = -math.atan(d_sl)
        c_p, s_p = math.cos(p_yaw), math.sin(p_yaw)

        def p_world(u_l: float, v_l: float, z_l: float) -> tuple[float, float, float]:
            return clamp_pt(xv + c_p * u_l - s_p * v_l, yv + s_p * u_l + c_p * v_l, z_l)

        def p_mesh(verts_l, faces_l, m_l, smooth: bool = False) -> None:
            root.mesh([p_world(ul, vl, zl) for ul, vl, zl in verts_l], faces_l, m_l, smooth=smooth)

        def p_box(cu: float, cv: float, cz: float, su: float, sv: float, sz: float, m_l: int) -> None:
            hu, hv, hz = su * 0.5, sv * 0.5, sz * 0.5
            pts = [
                (cu - hu, cv - hv, cz - hz),
                (cu + hu, cv - hv, cz - hz),
                (cu + hu, cv + hv, cz - hz),
                (cu - hu, cv + hv, cz - hz),
                (cu - hu, cv - hv, cz + hz),
                (cu + hu, cv - hv, cz + hz),
                (cu + hu, cv + hv, cz + hz),
                (cu - hu, cv + hv, cz + hz),
            ]
            p_mesh(pts, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m_l)

        def p_cyl(p1_l, p2_l, r_l: float, m_l: int, segs: int = 20) -> None:
            root.cylinder(p_world(*p1_l), p_world(*p2_l), r_l, m_l, segments=segs)

        # Concrete footing plinth
        p_box(0.0, 0.0, 0.16, 2.38, 1.68, 0.32, conc_soffit)

        # 28-segment round-ended concrete pier shaft with subtle central vertical form recess (NO zebra bars!)
        col_ring = []
        r_end = 0.69
        u_flat = 0.36  # total width 2.10 m, depth 1.38 m
        # Front (-v) flat with subtle 22 mm vertical recessed flute groove
        for u_pt, v_pt in ((-0.26, -r_end), (-0.11, -r_end), (-0.08, -r_end + 0.022), (0.08, -r_end + 0.022), (0.11, -r_end), (0.26, -r_end)):
            col_ring.append((u_pt, v_pt))
        # Right (+u) semicircular nose (10 segs) with crisp vertical recess groove at k=3 (ang=-36 deg) for side PVC downspout!
        for k in range(11):
            ang = -0.5 * math.pi + math.pi * k / 10.0
            r_loc = r_end - (0.042 if k == 3 else (0.018 if k == 5 else 0.0))
            col_ring.append((u_flat + math.cos(ang) * r_loc, math.sin(ang) * r_loc))
        # Back (+v) flat with subtle vertical recessed flute groove
        for u_pt, v_pt in ((0.26, r_end), (0.11, r_end), (0.08, r_end - 0.022), (-0.08, r_end - 0.022), (-0.11, r_end), (-0.26, r_end)):
            col_ring.append((u_pt, v_pt))
        # Left (-u) semicircular nose (10 segs) with central vertical recess notch at tip (visible in SYQ_01_closeup!)
        for k in range(11):
            ang = 0.5 * math.pi + math.pi * k / 10.0
            r_loc = r_end - (0.022 if k == 5 else 0.0)
            col_ring.append((-u_flat + math.cos(ang) * r_loc, math.sin(ang) * r_loc))

        nc = len(col_ring)
        z_levels_c = (0.25, 1.45, 2.65, 3.85, 5.05, 5.82, 6.18)
        c_verts = [(u, v, zv) for zv in z_levels_c for u, v in col_ring]
        c_faces = []
        c_mats = []
        for zk in range(len(z_levels_c) - 1):
            ba, bb = zk * nc, (zk + 1) * nc
            is_top_shadow = zk == len(z_levels_c) - 2
            for i in range(nc):
                j = (i + 1) % nc
                c_faces.append((ba + i, ba + j, bb + j, bb + i))
                u_mid = 0.5 * (col_ring[i][0] + col_ring[j][0])
                is_flute = abs(u_mid) < 0.10 or i in (8, 9) or abs(abs(u_mid) - (u_flat + r_end - 0.02)) < 0.03
                if is_top_shadow:
                    c_mats.append(stain_wash if not is_flute else stain_mid)
                elif is_flute:
                    c_mats.append(conc_pier_flute)
                else:
                    c_mats.append(conc_pier if (i // 3) % 2 == 0 else conc_pier_alt)
        p_mesh(c_verts, c_faces, c_mats, smooth=True)

        # Flared 2-slope chamfered hammerhead T-pier cap (T形盖梁, Z = 6.18 -> 7.22 -> 7.56 -> 13 cm gap to 7.69!)
        def oct_rect_ring(hu: float, hv: float, ch: float, zv: float) -> list[tuple[float, float, float]]:
            return [
                (-hu + ch, -hv, zv),
                (hu - ch, -hv, zv),
                (hu, -hv + ch, zv),
                (hu, hv - ch, zv),
                (hu - ch, hv, zv),
                (-hu + ch, hv, zv),
                (-hu, hv - ch, zv),
                (-hu, -hv + ch, zv),
            ]

        r0 = oct_rect_ring(1.06, 0.78, 0.10, 6.18)
        r1 = oct_rect_ring(2.92, 0.88, 0.08, 7.22)
        r2 = oct_rect_ring(2.56, 0.84, 0.07, 7.56)
        cap_v = r0 + r1 + r2
        cap_f = [tuple(reversed(range(8))), tuple(range(16, 24))]
        cap_m = [conc_cap_under, conc_cap_top]
        for k in range(8):
            kn = (k + 1) % 8
            cap_f.append((k, kn, 8 + kn, 8 + k))
            cap_m.append(conc_cap_under if k in (2, 6) else conc_pier)
            cap_f.append((8 + k, 8 + kn, 16 + kn, 16 + k))
            cap_m.append(conc_bright if k in (2, 6) else conc_cap_top)
        p_mesh(cap_v, cap_f, cap_m)

        # Realistic Tapered Triangular Rainwater Runoff Fans (NO black zebra bars — feathered 3-tone triangles!)
        def p_tri_fan(p_top_a, p_top_b, p_apex, m_st: int) -> None:
            p_mesh([p_top_a, p_top_b, p_apex], [(0, 1, 2)], m_st)

        # Outer-left (-u) & outer-right (+u) hammerhead corner & sloped-wing rainwater runoff streaks (SYQ_01_closeup!)
        for sgn_u in (-1.0, 1.0):
            if sgn_u > 0 and py_st > 140.0:
                continue
            # Upper bevel & front (-v) outer corner feathered rainwater drip fans (center of -v face stays clean!)
            p_tri_fan((sgn_u * 2.55, -0.844, 7.55), (sgn_u * 1.92, -0.855, 7.55), (sgn_u * 2.87, -0.884, 7.22), stain_mid)
            p_tri_fan((sgn_u * 2.52, -0.846, 7.55), (sgn_u * 2.18, -0.852, 7.55), (sgn_u * 2.80, -0.886, 7.23), stain_core)
            p_tri_fan((sgn_u * 2.86, -0.884, 7.21), (sgn_u * 2.12, -0.872, 7.21), (sgn_u * 1.04, -0.785, 6.20), stain_wash)
            p_tri_fan((sgn_u * 2.82, -0.886, 7.21), (sgn_u * 2.42, -0.878, 7.21), (sgn_u * 1.05, -0.787, 6.21), stain_core)
            # Sloped lower hammerhead under-wing dark soot runoff streaks converging toward pier neck
            for v_off, w_top, m_s in ((-0.54, 0.36, stain_core), (-0.12, 0.44, stain_mid), (0.34, 0.32, stain_core)):
                p_tri_fan(
                    (sgn_u * 2.88, v_off - w_top * 0.5, 7.205),
                    (sgn_u * 2.88, v_off + w_top * 0.5, 7.205),
                    (sgn_u * 1.06, v_off * 0.88, 6.185),
                    m_s,
                )
            # Tapered corner runoff tail down upper 3.2 m of pier column corners
            p_tri_fan((sgn_u * 1.053, -0.32, 6.17), (sgn_u * 1.053, 0.16, 6.17), (sgn_u * 1.053, -0.08, 3.10), stain_core)

        # Sloped box-girder web expansion-joint triangular drip fan above pier center (SYQ_01_closeup top-center!)
        p_tri_fan((-3.25, -0.34, 9.06), (-3.25, 0.34, 9.06), (-2.12, 0.0, 7.71), stain_wash)
        p_tri_fan((-3.255, -0.15, 9.06), (-3.255, 0.15, 9.06), (-2.125, 0.0, 7.74), stain_core)

        # Subtle cast-in-place concrete formwork tie-rod dimples (对拉螺栓孔) on pier shaft & hammerhead cheeks
        if py_st <= 115.0:
            for z_tie in (1.25, 2.35, 3.45, 4.55, 5.55):
                for u_tie in (-0.30, 0.30):
                    p_cyl((u_tie, -0.692, z_tie), (u_tie, -0.675, z_tie), 0.022, conc_groove, segs=8)
                    p_cyl((u_tie, 0.675, z_tie), (u_tie, 0.692, z_tie), 0.022, conc_groove, segs=8)
            for u_cap_t in (-2.05, -1.15, 0.0, 1.15, 2.05):
                p_cyl((u_cap_t, -0.875, 7.05), (u_cap_t, -0.850, 7.05), 0.024, conc_groove, segs=8)
                p_cyl((u_cap_t, 0.850, 7.05), (u_cap_t, 0.875, 7.05), 0.024, conc_groove, segs=8)

        # CRITICAL SYQ_01_closeup & step_18_f1 STRUCTURAL DETAIL:
        # 4 Raised Concrete Bearing Pedestals (支座垫石, Z=7.56..7.625) + Dark Elastomeric/Pot Bearings (Z=7.625..7.69)
        # creating an authentic 13 cm open daylight/shadow gap beneath the box-girder soffit!
        for bu in (-1.38, 1.38):
            if bu > 0 and py_st > 145.0:
                continue
            for bv in (-0.42, 0.42):
                # Chamfered light-grey concrete bearing pedestal
                p_box(bu, bv, 7.592, 0.72, 0.58, 0.066, pedestal_conc)
                # Bottom steel sole plate + anchor bolt heads
                p_box(bu, bv, 7.633, 0.56, 0.46, 0.016, bearing_steel)
                for ab_u in (-0.23, 0.23):
                    for ab_v in (-0.18, 0.18):
                        p_cyl((bu + ab_u, bv + ab_v, 7.625), (bu + ab_u, bv + ab_v, 7.650), 0.014, strap_rust, segs=6)
                # Dark elastomeric / pot bearing core
                p_box(bu, bv, 7.658, 0.48, 0.38, 0.036, bearing_rubber)
                # Top steel masonry plate flush against girder soffit (Z = 7.69)
                p_box(bu, bv, 7.683, 0.58, 0.48, 0.016, bearing_steel)

        # CRITICAL Ø0.15 m (r=0.075) SINGLE SIDE GREY PVC RAINWATER DOWNSPOUT (侧面落水管, SYQ_01_closeup!):
        # Front (-v) sloped hammerhead face has ZERO pipe! Single PVC downspout hugs the visible right (+u) side
        # hammerhead notch & right (+u, v=-0.41) vertical recess groove of the pier column with rusted strap hoops!
        # Short dark deck-scupper connector stub in the 13 cm top gap above left-front expansion joint (SYQ_01_closeup top)
        p_cyl((-1.78, -0.58, 7.72), (-1.78, -0.58, 7.54), 0.068, bearing_rubber, segs=14)
        if py_st <= 145.0:
            p_cyl((1.72, -0.41, 7.72), (1.72, -0.41, 7.54), 0.076, pipe_pvc, segs=18)
            pvc_side_pts = (
                (1.72, -0.41, 6.55),
                (1.66, -0.41, 6.42),
                (1.04, -0.41, 6.08),
                (0.985, -0.41, 5.86),
                (0.985, -0.41, 0.25),
            )
            for pa, pb in zip(pvc_side_pts, pvc_side_pts[1:]):
                p_cyl(pa, pb, 0.075, pipe_pvc, segs=20)
            # Molded 45° PVC bell-socket elbow collars at hammerhead under-wing & pier neck bends
            for elb_p, elb_q in (
                ((1.70, -0.41, 6.49), (1.58, -0.41, 6.38)),
                ((1.09, -0.41, 6.12), (0.99, -0.41, 5.95)),
            ):
                p_cyl(elb_p, elb_q, 0.088, pipe_pvc_collar, segs=20)
            # Dark rusted flat-steel omega strap collars (扁钢抱箍) bolted every ~1.25 m down the right side flank!
            for cz_s, cu_s in (
                (6.32, 1.48),
                (5.96, 0.99),
                (4.78, 0.985),
                (3.56, 0.985),
                (2.34, 0.985),
                (1.12, 0.985),
            ):
                p_cyl((cu_s, -0.41, cz_s - 0.024), (cu_s, -0.41, cz_s + 0.024), 0.089, strap_rust, segs=18)
                p_box(cu_s - 0.045, -0.41, cz_s, 0.09, 0.28, 0.046, strap_rust)
                for bv_s in (-0.11, 0.11):
                    p_cyl((cu_s - 0.09, -0.41 + bv_s, cz_s), (cu_s + 0.02, -0.41 + bv_s, cz_s), 0.011, bearing_steel, segs=6)
