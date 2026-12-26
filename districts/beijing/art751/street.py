"""751 D-Park — Overhead Steam Pipelines, Steel Trestle Towers & Park Street Section.

Local coordinate frame (declared by lead):
  origin = (3145.0, 8278.0, 0.0), rotation_deg = 0.0
  +X = East down street, +Y = North/Left factory & pipe-rack side, -Y = South/Right plaza
  Safe local bounds: lx in [-132.0, +235.0], ly in [-115.0, +115.0]
  Roadway datum Z = 0.0; north apron Z = 0.15; south plaza Z = 0.16; north brick platform Z = 0.72.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal margin inside lead's safe box [-132, +235] x [-115, +115]
_LX_MIN, _LX_MAX = -126.0, 228.0
_LY_MIN, _LY_MAX = -110.0, 110.0


def build_street(ir, root) -> None:
    rng = Random(75101)
    wear_rng = Random(75102)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"A751_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Roadway & ground materials
    asphalt = mat("AsphaltBase", "#5c5b58", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#4f4e4c", rough=0.80, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#696660", rough=0.88, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#484846", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#2c2b29", rough=0.56)
    gutter_conc = mat("GutterConc", "#7d7a74", rough=0.83)
    subgrade = mat("Subgrade", "#44403c", rough=0.92)
    lot_apron = mat("LotApron", "#706d68", rough=0.86)
    verge_grass = mat("VergeGrass", "#3c472e", rough=0.90)
    verge_soil = mat("VergeSoil", "#433a31", rough=0.92)

    # Masonry, curbs & plaza pavers
    curb_granite = mat("CurbGranite", "#88847d", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#7c7871", rough=0.79)
    conc_coping = mat("ConcCoping", "#938f87", rough=0.78)
    grey_bricks = [
        mat("GreyBrick0", "#696864", rough=0.86),
        mat("GreyBrick1", "#5d5c58", rough=0.88),
        mat("GreyBrick2", "#75736e", rough=0.84),
        mat("GreyBrick3", "#52514e", rough=0.89),
    ]
    plaza_pavers = [
        mat("PlazaPaver0", "#8e8880", rough=0.81),
        mat("PlazaPaver1", "#827c75", rough=0.83),
        mat("PlazaPaver2", "#968a80", rough=0.80),
        mat("PlazaPaver3", "#79746e", rough=0.84),
        mat("PlazaPaver4", "#8b7b71", rough=0.82),
    ]
    tactile_yellow = mat("TactileYellow", "#d4a234", rough=0.63, kind="paint")

    # Structural steel, rust patinas & overhead steam pipe jackets
    rust_deep = mat("RustDeep", "#54362a", rough=0.72, metal=0.40, kind="metal")
    rust_ochre = mat("RustOchre", "#8e5634", rough=0.75, metal=0.32, kind="metal")
    rust_bright = mat("RustBrightOchre", "#9e6238", rough=0.78, metal=0.26, kind="metal")
    peeled_primer = mat("PeeledGreyPrimer", "#858b7e", rough=0.74, metal=0.22, kind="paint")
    rust_oxide = mat("RustOxide", "#6b412e", rough=0.70, metal=0.38, kind="metal")
    stair_red_steel = mat("StairRedSteel", "#764638", rough=0.66, metal=0.42, kind="metal")
    pale_truss = mat("PaleGreyTruss", "#b3b6ae", rough=0.60, metal=0.32, kind="metal")
    dark_truss = mat("DarkChannelTruss", "#3c3936", rough=0.64, metal=0.46, kind="metal")
    galv_shiny = mat("GalvTracerPipe", "#bcc2c6", rough=0.28, metal=0.80, kind="metal")
    silver_rack = mat("SilverTubular", "#aeb4b8", rough=0.36, metal=0.68, kind="metal")
    white_rail = mat("WhiteLowRail", "#e1e3e5", rough=0.38, metal=0.18, kind="paint")

    pipe_jackets = [
        mat("SteamJacket0", "#584e46", rough=0.71, metal=0.25, kind="metal"),
        mat("SteamJacket1", "#534942", rough=0.73, metal=0.23, kind="metal"),
        mat("SteamJacket2", "#5c5249", rough=0.70, metal=0.26, kind="metal"),
        mat("SteamJacket3", "#504740", rough=0.74, metal=0.22, kind="metal"),
    ]
    pipe_seam_soft = mat("SteamSeamSoft", "#4d433c", rough=0.72, metal=0.28, kind="metal")
    mid_pipe_tones = [
        mat("MidPipeOlive", "#574e42", rough=0.74, metal=0.26, kind="metal"),
        mat("MidPipeUmber", "#51463b", rough=0.75, metal=0.28, kind="metal"),
        mat("MidPipeRust", "#634836", rough=0.76, metal=0.30, kind="metal"),
        mat("MidPipeSoot", "#484037", rough=0.78, metal=0.25, kind="metal"),
        mat("MidPipeDust", "#5e5447", rough=0.74, metal=0.24, kind="metal"),
    ]
    flange_dark = mat("FlangeDark", "#35312e", rough=0.58, metal=0.54, kind="metal")
    valve_red = mat("ValveWheelRed", "#8e2f26", rough=0.48, metal=0.35, kind="paint")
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
    # 1. SUB-GRADE SEAL & INDUSTRIAL COMPOUND APRONS (closes all horizons)
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, subgrade)

    # North & South industrial compound sub-plinths (Z = 0.140 m, clear of Z=0.15/0.16 floors)
    box_xy(-124.0, 224.0, 8.8, 108.0, -0.005, 0.140, lot_apron)
    box_xy(-124.0, 224.0, -108.0, -12.0, -0.005, 0.140, lot_apron)
    box_xy(155.0, 224.0, -12.0, 8.8, -0.005, 0.140, lot_apron)
    box_xy(-124.0, -35.0, -12.0, -3.4, -0.005, 0.140, lot_apron)
    box_xy(-124.0, -25.0, 3.4, 8.8, -0.005, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. E-W 751 PARK ASPHALT CARRIAGEWAY (Z = 0.0) & SOUTH PARKING RECESS
    # -------------------------------------------------------------------------
    # Main carriageway ly in [-3.4, +3.4], lx in [-124.0, +160.0]
    box_xy(-124.0, 160.0, -3.40, 3.40, -0.045, 0.0, asphalt)
    # South roadside loading/parking bay recess: lx in [11.5, 29.5], ly in [-5.4, -3.4], Z = 0.018
    box_xy(9.70, 29.50, -5.40, -3.40, -0.04, 0.018, asphalt_dust)
    # South cross-alley mouth at lx in [29.5, 38.0], ly in [-12.0, -3.4]
    box_xy(29.50, 38.00, -12.00, -3.40, -0.04, 0.015, asphalt)
    # East compound cross-street behind vista wall
    box_xy(118.0, 124.0, -28.0, 32.0, -0.04, 0.0, asphalt_patch)

    # Concrete gutter strips hugging North (+3.40) and South (-3.40 / -5.40) curbs
    box_xy(-90.0, 124.0, 3.12, 3.40, 0.0, 0.0014, gutter_conc)
    box_xy(-90.0, 9.80, -3.40, -3.12, 0.0, 0.0014, gutter_conc)
    box_xy(11.40, 29.50, -5.40, -5.12, 0.018, 0.0195, gutter_conc)
    box_xy(38.00, 124.0, -3.40, -3.12, 0.0, 0.0014, gutter_conc)

    # Dusty shoulders & non-uniform asphalt repair patches
    box_xy(-30.0, 120.0, 2.65, 3.25, 0.0, 0.0009, asphalt_dust)
    box_xy(-30.0, 9.6, -3.25, -2.70, 0.0, 0.0009, asphalt_dust)
    for _ in range(34):
        px = rng.uniform(-45.0, 118.0)
        py = rng.uniform(-2.8, 2.8)
        pw = rng.uniform(1.4, 5.8)
        pl = rng.uniform(0.55, 1.95)
        box_xy(px - pw * 0.5, px + pw * 0.5, max(-3.1, py - pl * 0.5), min(3.1, py + pl * 0.5), 0.0, 0.0012, asphalt_patch)

    # Longitudinal wheel-track wear strips along E-W 751 street
    for track_y in (-2.05, -0.55, 0.60, 2.10):
        for x_start, n_seg in ((-22.0, 18), (34.0, 18), (88.0, 12)):
            cy = track_y + wear_rng.uniform(-0.06, 0.06)
            verts = []
            for j in range(n_seg):
                hw = wear_rng.uniform(0.12, 0.22) if 0 < j < n_seg - 1 else 0.03
                cy = max(-3.0, min(3.0, cy + wear_rng.uniform(-0.035, 0.035)))
                cx = x_start + j * 2.9 + wear_rng.uniform(-0.35, 0.35)
                verts.extend(((cx, cy - hw, 0.0019), (cx, cy + hw, 0.0019)))
            faces = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_seg - 1)]
            mats = [asphalt_wear if k % 5 != 3 else asphalt_patch for k in range(n_seg - 1)]
            root.mesh(verts, faces, mats)

    # Irregular tar crack sealant seams (visible in ART_01_facade foreground asphalt)
    tar_paths = (
        (2.4, -1.8, 0.58, 0.03, 16),
        (5.5, 1.2, 0.65, -0.04, 18),
        (7.8, -2.6, 0.04, 0.38, 13),
        (14.0, 0.4, 0.72, 0.03, 20),
        (21.5, -1.5, 0.05, 0.36, 12),
        (33.0, 1.6, 0.68, -0.03, 18),
    )
    for px, py, dx, dy, steps in tar_paths:
        for _ in range(steps):
            qx = px + dx + wear_rng.uniform(-0.05, 0.05)
            qy = max(-3.2, min(3.2, py + dy + wear_rng.uniform(-0.05, 0.05)))
            root.beam((px, py, 0.0024), (qx, qy, 0.0024), wear_rng.uniform(0.016, 0.032), 0.0015, tar_seam)
            px, py = qx, qy

    def add_manhole(cx: float, cy: float, z_base: float, radius: float = 0.37) -> None:
        root.cylinder((cx, cy, z_base), (cx, cy, z_base + 0.006), radius + 0.05, subgrade, segments=22)
        root.cylinder((cx, cy, z_base + 0.002), (cx, cy, z_base + 0.009), radius + 0.012, cast_iron, segments=22)
        root.cylinder((cx, cy, z_base + 0.004), (cx, cy, z_base + 0.011), radius - 0.025, drain_pit, segments=22)
        root.cylinder((cx, cy, z_base + 0.006), (cx, cy, z_base + 0.013), radius - 0.04, flange_dark, segments=22)

    def add_storm_drain(cx: float, cy: float, z_base: float = 0.0) -> None:
        box_xy(cx - 0.36, cx + 0.36, cy - 0.16, cy + 0.16, z_base - 0.025, z_base + 0.004, drain_pit)
        box_xy(cx - 0.38, cx - 0.34, cy - 0.18, cy + 0.18, z_base, z_base + 0.009, cast_iron)
        box_xy(cx + 0.34, cx + 0.38, cy - 0.18, cy + 0.18, z_base, z_base + 0.009, cast_iron)
        for k in range(9):
            bx = cx - 0.28 + k * 0.07
            box_xy(bx - 0.013, bx + 0.013, cy - 0.15, cy + 0.15, z_base + 0.004, z_base + 0.010, cast_iron)

    # Manhole right beside rounded South curb corner (10.55, -2.82) per ART_01_facade + others down street
    for mx, my in ((10.55, -2.82), (25.4, 1.35), (49.0, -1.45), (78.0, 0.95), (-9.5, 0.6)):
        add_manhole(mx, my, 0.0, 0.36)
    for sx in (-14.0, 2.2, 15.1, 28.2, 44.5, 68.0, 94.0):
        add_storm_drain(sx, -3.52 if 12.0 <= sx <= 29.0 else -3.23, 0.018 if 12.0 <= sx <= 29.0 else 0.0)
    for nx in (-12.0, 14.2, 31.0, 55.0, 82.0, 108.0):
        add_storm_drain(nx, 3.23, 0.0)

    # -------------------------------------------------------------------------
    # 3. SOUTH BRICK/STONE PLAZA (Z = 0.16), ROUNDED CORNER & LOW BARRIERS
    # -------------------------------------------------------------------------
    # West-South foreground plaza base: lx in [-35.0, +9.85], ly in [-12.0, -3.40]
    box_xy(-35.0, 9.85, -12.00, -3.40, -0.02, 0.153, subgrade)
    box_xy(9.85, 11.50, -12.00, -5.05, -0.02, 0.153, subgrade)
    # Rounded quarter-circle curb & plaza corner centered at (9.85, -5.05) with radius R = 1.65 m -> tangent to ly=-3.40 and lx=11.50!
    rc_cx, rc_cy, rc_r = 9.85, -5.05, 1.65
    n_arc = 12
    for i in range(n_arc):
        a0 = 0.5 * math.pi * (i / n_arc)
        a1 = 0.5 * math.pi * ((i + 1) / n_arc)
        x_in0, y_in0 = rc_cx + math.sin(a0) * (rc_r - 0.26), rc_cy + math.cos(a0) * (rc_r - 0.26)
        x_in1, y_in1 = rc_cx + math.sin(a1) * (rc_r - 0.26), rc_cy + math.cos(a1) * (rc_r - 0.26)
        x_out0, y_out0 = rc_cx + math.sin(a0) * rc_r, rc_cy + math.cos(a0) * rc_r
        x_out1, y_out1 = rc_cx + math.sin(a1) * rc_r, rc_cy + math.cos(a1) * rc_r
        # Interior fan wedge filling plaza out to inner curb arc
        fan_v = [
            (rc_cx, rc_cy, 0.0),
            (x_in1, y_in1, 0.0),
            (x_in0, y_in0, 0.0),
            (rc_cx, rc_cy, 0.160),
            (x_in1, y_in1, 0.160),
            (x_in0, y_in0, 0.160),
        ]
        root.mesh(fan_v, [(3, 4, 5), (0, 2, 1), (1, 2, 5, 4)], plaza_pavers[i % len(plaza_pavers)])
        # Curved granite curb block
        curb_v = [
            (x_in0, y_in0, 0.0),
            (x_out0, y_out0, 0.0),
            (x_out1, y_out1, 0.0),
            (x_in1, y_in1, 0.0),
            (x_in0, y_in0, 0.163),
            (x_out0, y_out0, 0.163),
            (x_out1, y_out1, 0.163),
            (x_in1, y_in1, 0.163),
        ]
        cm = curb_granite if i % 2 == 0 else curb_granite_alt
        root.mesh(
            curb_v,
            [(4, 7, 6, 5), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            cm,
        )

    # Straight South granite curb stones along ly = -3.40 (lx in [-35.0, 9.85]) and return along lx = 11.50
    xc = -35.0
    c_i = 0
    while xc < 9.84:
        xn = min(9.85, xc + 0.60)
        box_xy(xc + 0.004, xn - 0.004, -3.66, -3.40, -0.01, 0.163, curb_granite if c_i % 2 == 0 else curb_granite_alt)
        xc = xn
        c_i += 1
    box_xy(11.24, 11.50, -5.40, -5.05, -0.01, 0.163, curb_granite)

    # Recessed South sidewalk behind parking bay: lx in [11.5, 29.5], ly in [-12.0, -5.4], Z = 0.16
    box_xy(11.50, 29.50, -12.00, -5.40, -0.02, 0.153, subgrade)
    xc = 11.50
    while xc < 29.49:
        xn = min(29.50, xc + 0.75)
        box_xy(xc + 0.004, xn - 0.004, -5.64, -5.40, 0.015, 0.163, curb_granite if c_i % 2 == 0 else curb_granite_alt)
        xc = xn
        c_i += 1

    # East South sidewalk: lx in [38.0, 155.0], ly in [-12.0, -3.4], Z = 0.16 (with flush ramp at lx=38.0..39.4)
    box_xy(38.00, 155.0, -12.00, -3.40, -0.02, 0.153, subgrade)
    xc = 38.00
    while xc < 154.99:
        xn = min(155.0, xc + 1.0)
        z_curb = 0.035 if xc < 39.2 else 0.163
        box_xy(xc + 0.004, xn - 0.004, -3.66, -3.40, -0.01, z_curb, curb_granite if c_i % 2 == 0 else curb_granite_alt)
        xc = xn
        c_i += 1

    # 3D running-bond brick/stone pavers on South foreground plaza (lx in [-18.0, 11.2], ly in [-10.8, -3.67])
    row_s = 0
    ys = -10.80
    while ys < -3.68:
        dy = 0.28
        y_end = min(-3.67, ys + dy - 0.009)
        x_lim = 11.22 if ys < -5.06 else 9.84
        stag = 0.28 if row_s % 2 == 1 else 0.0
        xs = -18.0 + stag
        while xs < x_lim - 0.05:
            xe = min(x_lim, xs + 0.56 - 0.009)
            if xe - xs > 0.05:
                box_xy(xs, xe, ys, y_end, 0.153, 0.160 + rng.uniform(-0.001, 0.001), rng.choice(plaza_pavers))
            xs += 0.56
        ys += dy
        row_s += 1
    # Coarser modular pavers on outer/far south plaza strips
    box_xy(-35.0, -18.0, -12.0, -3.67, 0.153, 0.160, plaza_pavers[0])
    box_xy(-18.0, 11.4, -12.0, -10.80, 0.153, 0.160, plaza_pavers[1])
    for kx in range(18):
        xa = 11.52 + kx * 1.0
        box_xy(xa, min(29.48, xa + 0.988), -11.95, -5.65, 0.153, 0.160, plaza_pavers[kx % len(plaza_pavers)])
    for kx in range(58):
        xa = 38.02 + kx * 2.0
        box_xy(xa, min(154.95, xa + 1.985), -11.95, -3.67, 0.153, 0.160, plaza_pavers[kx % len(plaza_pavers)])

    # Continuous unbroken yellow tactile paving (盲道) along South pedestrian promenade
    def tactile_x(xa: float, xb: float, yc: float, zt: float = 0.164) -> None:
        box_xy(xa, xb, yc - 0.18, yc + 0.18, zt - 0.012, zt, tactile_yellow)
        for ry in (-0.10, -0.033, 0.033, 0.10):
            box_xy(xa + 0.03, xb - 0.03, yc + ry - 0.013, yc + ry + 0.013, zt, zt + 0.0035, tactile_yellow)

    tactile_x(-34.5, 9.20, -4.85, 0.164)
    # Clean unbroken L-jog around the south parking bay recess
    box_xy(9.02, 9.38, -6.33, -4.67, 0.152, 0.165, tactile_yellow)
    tactile_x(9.02, 29.35, -6.15, 0.164)
    tactile_x(38.20, 154.0, -4.85, 0.164)

    # Low silver tubular bike-rack / separator barrier in south recess (lx in [16.5, 27.5], ly = -3.65)
    rack_y = -3.65
    for end_x in (16.50, 22.00, 27.50):
        root.box((end_x, rack_y, 0.042), (0.14, 0.22, 0.048), cast_iron)
        root.cylinder((end_x, rack_y - 0.12, 0.06), (end_x, rack_y - 0.12, 0.54), 0.022, silver_rack, segments=8)
        root.cylinder((end_x, rack_y + 0.12, 0.06), (end_x, rack_y + 0.12, 0.54), 0.022, silver_rack, segments=8)
        root.cylinder((end_x, rack_y - 0.12, 0.54), (end_x, rack_y + 0.12, 0.54), 0.022, silver_rack, segments=8)
    root.cylinder((16.50, rack_y - 0.12, 0.11), (27.50, rack_y - 0.12, 0.11), 0.018, silver_rack, segments=8)
    root.cylinder((16.50, rack_y + 0.12, 0.11), (27.50, rack_y + 0.12, 0.11), 0.018, silver_rack, segments=8)
    root.cylinder((16.50, rack_y, 0.52), (27.50, rack_y, 0.52), 0.020, silver_rack, segments=8)
    x_loop = 16.82
    while x_loop <= 27.20:
        root.cylinder((x_loop, rack_y - 0.12, 0.11), (x_loop, rack_y, 0.52), 0.013, silver_rack, segments=6)
        root.cylinder((x_loop, rack_y + 0.12, 0.11), (x_loop, rack_y, 0.52), 0.013, silver_rack, segments=6)
        x_loop += 0.34

    # Far low white curb guardrail (lx in [42.0, 82.0], ly = -3.56, Z = 0.16 .. 0.64)
    for bx_i in range(17):
        px = 42.0 + bx_i * 2.5
        root.box((px, -3.56, 0.185), (0.12, 0.18, 0.05), cast_iron)
        root.box((px, -3.56, 0.41), (0.05, 0.05, 0.44), white_rail)
        if bx_i < 16:
            nx_p = px + 2.5
            root.cylinder((px, -3.56, 0.24), (nx_p, -3.56, 0.24), 0.016, white_rail, segments=6)
            root.cylinder((px, -3.56, 0.61), (nx_p, -3.56, 0.61), 0.018, white_rail, segments=6)
            for h_i in range(7):
                hx = px + 0.28 + h_i * 0.32
                root.cylinder((hx, -3.56, 0.24), (hx, -3.56, 0.61), 0.012, white_rail, segments=6)

    # -------------------------------------------------------------------------
    # 4. NORTH CURB, STEPPED GREY-BRICK LOADING PLATFORM, STAIR & CLEAR APRON
    # -------------------------------------------------------------------------
    # North sidewalk curb & narrow concrete paver apron from lx = -25.0 to +118.0 (ly in [3.40, 4.25], Z = 0.15)
    # Lowered driveway lip (Z = 0.045) across unobstructed doorway/minivan zone lx in [16.0, 26.8]!
    xc = -25.0
    while xc < 117.99:
        xn = min(118.0, xc + 0.80)
        is_driveway = (16.0 <= xc < 26.8) or (41.6 <= xc < 45.8)
        zc = 0.048 if is_driveway else 0.153
        box_xy(xc + 0.004, xn - 0.004, 3.40, 3.64, -0.01, zc, curb_granite if c_i % 2 == 0 else curb_granite_alt)
        box_xy(xc + 0.005, xn - 0.005, 3.645, 4.25, -0.01, 0.148 if not is_driveway else 0.125, plaza_pavers[c_i % 3])
        xc = xn
        c_i += 1

    # Unobstructed North doorway & minivan forecourt apron: lx in [15.6, 28.8], ly in [4.25, 8.85], Z = 0.15
    box_xy(15.60, 28.80, 4.25, 8.85, -0.01, 0.150, plaza_pavers[1])
    # Low dark rusted tubular wheel-stop barriers along curb edge (lx = 16.2..24.8, ly = 3.85) per ART_01_facade
    for wx0 in (16.3, 18.9, 21.5, 24.1):
        wx1 = wx0 + 1.15
        for leg_x in (wx0, wx1):
            root.box((leg_x, 3.85, 0.162), (0.10, 0.10, 0.026), cast_iron)
            root.cylinder((leg_x, 3.85, 0.16), (leg_x, 3.85, 0.34), 0.026, dark_truss, segments=8)
        root.cylinder((wx0 - 0.04, 3.85, 0.34), (wx1 + 0.04, 3.85, 0.34), 0.028, dark_truss, segments=8)

    # North park green/moss verge under mid-tier pipe rack east of gatehouse (lx in [35.5, 115.0], ly in [4.25, 8.85])
    box_xy(28.80, 35.55, 4.25, 8.85, -0.01, 0.150, plaza_pavers[3])
    box_xy(35.55, 115.0, 4.25, 8.85, -0.01, 0.152, verge_grass)
    # Paved walkway gaps from north curb to second workshop doorway (lx in [41.8, 45.8])
    box_xy(41.80, 45.80, 4.25, 8.85, 0.0, 0.156, plaza_pavers[0])

    # Stepped grey-brick pier base for Trestle Tower #1: lx in [3.80, 5.70], ly in [3.45, 5.25], Z = 0.0 .. 0.54
    box_xy(3.82, 5.68, 3.47, 5.23, 0.0, 0.495, subgrade)
    for row_g in range(7):
        za = row_g * 0.068 + 0.005
        zb = (row_g + 1) * 0.068 - 0.004
        stag = 0.12 if row_g % 2 == 1 else 0.0
        xb = 3.80 + stag
        while xb < 5.69:
            xe = min(5.70, xb + 0.24 - 0.008)
            if xe - xb > 0.03:
                box_xy(xb, xe, 3.45, 3.55, za, zb, rng.choice(grey_bricks))
            xb += 0.24
        yb = 3.45 + stag * 0.5
        while yb < 5.24:
            ye = min(5.25, yb + 0.24 - 0.008)
            if ye - yb > 0.03:
                box_xy(3.80, 3.90, yb, ye, za, zb, rng.choice(grey_bricks))
                box_xy(5.60, 5.70, yb, ye, za, zb, rng.choice(grey_bricks))
            yb += 0.24
    # Concrete coping slab on Trestle #1 brick pier base (Z = 0.485 .. 0.545)
    box_xy(3.76, 5.74, 3.42, 5.28, 0.485, 0.545, conc_coping)

    # Raised grey-brick loading platform: lx in [3.40, 15.60], ly in [4.25, 8.85], Z = 0.0 .. 0.72
    box_xy(-6.0, 3.40, 4.25, 8.85, 0.0, 0.72, grey_bricks[1])
    box_xy(3.40, 15.60, 4.25, 8.85, 0.0, 0.665, subgrade)
    for row_p in range(9):
        za = row_p * 0.072 + 0.006
        zb = (row_p + 1) * 0.072 - 0.004
        stag = 0.13 if row_p % 2 == 1 else 0.0
        # South front wall along ly = 4.25 (east of pier base lx = 5.70 .. 15.60)
        xb = 5.70 + stag
        while xb < 15.59:
            xe = min(15.60, xb + 0.26 - 0.008)
            if xe - xb > 0.03:
                box_xy(xb, xe, 4.23, 4.33, za, zb, rng.choice(grey_bricks))
            xb += 0.26
        # East end wall along lx = 15.60 (ly in [4.25, 8.85])
        yb = 4.25 + stag
        while yb < 8.84:
            ye = min(8.85, yb + 0.26 - 0.008)
            if ye - yb > 0.03:
                box_xy(15.50, 15.60, yb, ye, za, zb, rng.choice(grey_bricks))
            yb += 0.26
    # Overhanging weathered concrete coping & grey brick deck on loading platform (Z = 0.665 .. 0.722)
    box_xy(3.36, 15.65, 4.20, 4.46, 0.665, 0.722, conc_coping)
    box_xy(15.38, 15.65, 4.20, 8.85, 0.665, 0.722, conc_coping)
    box_xy(3.40, 15.40, 4.45, 8.85, 0.665, 0.720, plaza_pavers[3])

    # Rusted steel industrial staircase on loading platform (lx in [5.6, 11.8], ly in [4.65, 5.85], Z = 0.72 .. 2.95)
    # Climbs from East bottom toe (lx=11.6, Z=0.72) UP to West landing (lx=5.6, Z=2.95), matching ART_01_facade!
    st_x_bot, st_x_top = 11.65, 5.75
    st_z_bot, st_z_top = 0.72, 2.95
    st_y0, st_y1 = 4.68, 5.78
    # Two heavy inclined rusty steel channel stringers
    for sy in (st_y0, st_y1):
        s_verts = [
            (st_x_bot, sy - 0.04, st_z_bot),
            (st_x_bot - 0.55, sy - 0.04, st_z_bot),
            (st_x_top, sy - 0.04, st_z_top - 0.24),
            (st_x_top, sy - 0.04, st_z_top + 0.04),
            (st_x_bot, sy + 0.04, st_z_bot),
            (st_x_bot - 0.55, sy + 0.04, st_z_bot),
            (st_x_top, sy + 0.04, st_z_top - 0.24),
            (st_x_top, sy + 0.04, st_z_top + 0.04),
        ]
        root.mesh(
            s_verts,
            [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            stair_red_steel,
        )
    # 13 steel checkered treads + top catwalk landing (lx in [3.85, 5.75], Z = 2.95)
    n_steps = 13
    for s_i in range(n_steps):
        t = (s_i + 0.5) / n_steps
        tx = st_x_bot + (st_x_top - st_x_bot) * t
        tz = st_z_bot + (st_z_top - st_z_bot) * t
        box_xy(tx - 0.21, tx + 0.21, st_y0 + 0.04, st_y1 - 0.04, tz - 0.035, tz, rust_deep)
    box_xy(3.85, 5.78, st_y0 - 0.02, st_y1 + 0.02, 2.86, 2.95, stair_red_steel)
    # Support legs under top landing
    for lx_p in (3.95, 5.65):
        for ly_p in (st_y0 + 0.03, st_y1 - 0.03):
            box_xy(lx_p - 0.05, lx_p + 0.05, ly_p - 0.05, ly_p + 0.05, 0.72, 2.88, rust_oxide)
    # Inclined 3-rail rusted tubular handrails & posts
    for sy in (st_y0, st_y1):
        for p_k in range(5):
            pt = p_k / 4.0
            px = st_x_bot + (st_x_top - st_x_bot) * pt
            pz = st_z_bot + (st_z_top - st_z_bot) * pt
            root.cylinder((px, sy, pz), (px, sy, pz + 0.98), 0.020, rust_deep, segments=8)
        for h_off in (0.34, 0.66, 0.98):
            r_rad = 0.022 if h_off > 0.9 else 0.015
            root.cylinder((st_x_bot, sy, st_z_bot + h_off), (st_x_top, sy, st_z_top + h_off), r_rad, rust_deep, segments=8)
            root.cylinder((st_x_top, sy, st_z_top + h_off), (3.88, sy, st_z_top + h_off), r_rad, rust_deep, segments=8)
        root.cylinder((3.88, sy, st_z_top), (3.88, sy, st_z_top + 0.98), 0.020, rust_deep, segments=8)

    # -------------------------------------------------------------------------
    # 5. SIGNATURE SYSTEM A: GIANT CURBSIDE OVERHEAD STEAM PIPELINE (r=0.49 m)
    #    ly = +4.05, Z = 7.55, lx = -18.0 .. +118.0 + Heavy X-Lattice Towers
    # -------------------------------------------------------------------------
    big_y = 4.05
    big_z = 7.55
    big_r = 0.49

    def build_jacketed_pipe_run(
        xa: float,
        ya: float,
        xb: float,
        yb: float,
        zc: float,
        rad: float,
        drum_len: float,
        palette: list[int],
        segs: int = 22,
        soft_seams: bool = False,
    ) -> None:
        dx, dy = xb - xa, yb - ya
        total = math.hypot(dx, dy)
        if total < 0.05:
            return
        ux, uy = dx / total, dy / total
        n_drums = max(1, int(round(total / drum_len)))
        dl = total / n_drums
        pipe_rng = Random(int(round((xa + 200.0) * 31 + zc * 17 + rad * 100)))
        cur_tone = pipe_rng.randrange(len(palette))
        hold_left = pipe_rng.randint(2, 4)
        for i in range(n_drums):
            s0 = i * dl
            s1 = (i + 1) * dl
            p0 = (xa + ux * s0, ya + uy * s0, zc)
            p1 = (xa + ux * s1, ya + uy * s1, zc)
            if hold_left <= 0:
                cur_tone = (cur_tone + pipe_rng.choice((1, 2, len(palette) - 1))) % len(palette)
                hold_left = pipe_rng.randint(2, 4)
            hold_left -= 1
            m_drum = palette[cur_tone]
            # Subtle radial insulation overlap step (+4 mm) on occasional mid-tier drums per ART_02_closeup
            r_eff = rad + (0.004 if (not soft_seams and i % 3 == 1) else 0.0)
            root.cylinder(p0, p1, r_eff, m_drum, segments=segs)
            if i > 0:
                if soft_seams:
                    # Thin, low-relief lapped sheet-metal seam ring (~0.034 m wide, +0.007 m lip, close dusty brown)
                    ps_a = (xa + ux * (s0 - 0.017), ya + uy * (s0 - 0.017), zc)
                    ps_b = (xa + ux * (s0 + 0.017), ya + uy * (s0 + 0.017), zc)
                    root.cylinder(ps_a, ps_b, rad + 0.007, pipe_seam_soft, segments=segs)
                    if i % 8 == 0:
                        pf_a = (xa + ux * (s0 - 0.032), ya + uy * (s0 - 0.032), zc)
                        pf_b = (xa + ux * (s0 + 0.032), ya + uy * (s0 + 0.032), zc)
                        root.cylinder(pf_a, pf_b, rad + 0.018, pipe_jackets[3], segments=segs)
                else:
                    # Mottled rust bleed sleeve or bolted collar on mid-tier industrial pipes
                    if pipe_rng.random() < 0.45:
                        bleed_w = pipe_rng.uniform(0.11, 0.26)
                        pb_a = (xa + ux * max(0.0, s0 - bleed_w * 0.4), ya + uy * max(0.0, s0 - bleed_w * 0.4), zc)
                        pb_b = (xa + ux * min(total, s0 + bleed_w * 0.6), ya + uy * min(total, s0 + bleed_w * 0.6), zc)
                        root.cylinder(pb_a, pb_b, r_eff + 0.003, rust_deep if pipe_rng.random() < 0.5 else mid_pipe_tones[2], segments=segs)
                    if i % 5 == 0:
                        pf_a = (xa + ux * (s0 - 0.035), ya + uy * (s0 - 0.035), zc)
                        pf_b = (xa + ux * (s0 + 0.035), ya + uy * (s0 + 0.035), zc)
                        root.cylinder(pf_a, pf_b, rad + 0.028, flange_dark, segments=segs)

    # West-to-loop main run: lx = -18.0 .. 84.0 (soft continuous insulated seams)
    build_jacketed_pipe_run(-18.0, big_y, 84.0, big_y, big_z, big_r, 1.85, pipe_jackets, segs=24, soft_seams=True)
    # East U-expansion loop (lx = 84.0 .. 92.0, stepping north to ly = +6.85)
    loop_y = 6.85
    build_jacketed_pipe_run(84.0, big_y - 0.15, 84.0, loop_y + 0.15, big_z, big_r * 0.96, 1.4, pipe_jackets, segs=20, soft_seams=True)
    build_jacketed_pipe_run(83.85, loop_y, 92.15, loop_y, big_z, big_r, 1.6, pipe_jackets, segs=20, soft_seams=True)
    build_jacketed_pipe_run(92.0, loop_y + 0.15, 92.0, big_y - 0.15, big_z, big_r * 0.96, 1.4, pipe_jackets, segs=20, soft_seams=True)
    # Mitered/bolted elbow collars at the 4 corners of U-expansion loop
    for ex, ey in ((84.0, big_y), (84.0, loop_y), (92.0, loop_y), (92.0, big_y)):
        root.cylinder((ex - 0.54, ey, big_z), (ex + 0.54, ey, big_z), big_r + 0.016, pipe_seam_soft, segments=20)
    # Post-loop east continuation into compound: lx = 92.0 .. 118.0
    build_jacketed_pipe_run(92.0, big_y, 118.0, big_y, big_z, big_r, 1.85, pipe_jackets, segs=22, soft_seams=True)

    # Heavy 4-leg X-lattice rusted steel trestle towers at lx = 4.75, 28.5, 52.5, 76.5, 102.0
    tower_stations = (4.75, 28.5, 52.5, 76.5, 102.0)
    rust_cycle = (rust_ochre, rust_oxide, rust_deep)
    for t_idx, tx in enumerate(tower_stations):
        ty = 4.20 if t_idx == 0 else big_y
        if t_idx == 0:
            z_base = 0.545  # rests on Trestle #1 stepped grey-brick pier base
        else:
            # Stepped grey-brick & concrete pedestal strictly north of curb (ly >= 3.43)
            box_xy(tx - 0.66, tx + 0.66, 3.43, 4.72, 0.0, 0.39, grey_bricks[t_idx % 3])
            box_xy(tx - 0.70, tx + 0.70, 3.41, 4.75, 0.39, 0.45, conc_coping)
            z_base = 0.45

        z_cap = big_z - big_r - 0.03  # 7.03 m
        dx_lo, dy_lo = 0.52, 0.52
        dx_hi, dy_hi = 0.42, 0.46

        def leg_pos(sx: int, sy: int, frac: float) -> tuple[float, float, float]:
            hx = dx_lo + (dx_hi - dx_lo) * frac
            hy = dy_lo + (dy_hi - dy_lo) * frac
            return (tx + sx * hx, ty + sy * hy, z_base + (z_cap - z_base) * frac)

        # 4 corner steel channel legs with patchy rust segments + base gusset shoes
        n_panels = 6
        for sx in (-1, 1):
            for sy in (-1, 1):
                p_bot = leg_pos(sx, sy, 0.0)
                root.box((p_bot[0], p_bot[1], z_base + 0.04), (0.22, 0.22, 0.08), flange_dark)
                for pk in range(n_panels):
                    pa = leg_pos(sx, sy, pk / n_panels)
                    pb = leg_pos(sx, sy, (pk + 1) / n_panels)
                    m_leg = rust_cycle[(pk + sx + sy + t_idx) % 3]
                    root.beam(pa, pb, 0.135, 0.135, m_leg)
                    # Foreground Trestle #1 (lx=4.75): weathered ochre-rust & peeled grey-green primer patches (ART_01_facade)
                    if t_idx == 0 and pk < 4:
                        for sub_k, p_mat in enumerate((peeled_primer, rust_bright, peeled_primer)):
                            f_a = (pk + 0.08 + sub_k * 0.28) / n_panels
                            f_b = (pk + 0.29 + sub_k * 0.28) / n_panels
                            if (pk + sub_k + sx + sy) % 2 == 0:
                                qa = leg_pos(sx, sy, f_a)
                                qb = leg_pos(sx, sy, f_b)
                                off_x = -0.004 if sx < 0 else 0.004
                                off_y = -0.004 if sy < 0 else 0.004
                                root.beam(
                                    (qa[0] + off_x, qa[1] + off_y, qa[2]),
                                    (qb[0] + off_x, qb[1] + off_y, qb[2]),
                                    0.137,
                                    0.137,
                                    p_mat,
                                )

        # 6 tiers of horizontal angle-iron struts & full 4-face diagonal X-bracing
        for pk in range(n_panels):
            f0 = pk / n_panels
            f1 = (pk + 1) / n_panels
            c00_a, c10_a, c11_a, c01_a = leg_pos(-1, -1, f0), leg_pos(1, -1, f0), leg_pos(1, 1, f0), leg_pos(-1, 1, f0)
            c00_b, c10_b, c11_b, c01_b = leg_pos(-1, -1, f1), leg_pos(1, -1, f1), leg_pos(1, 1, f1), leg_pos(-1, 1, f1)
            mb = rust_cycle[(pk + t_idx + 1) % 3]
            # Horizontal batten frame at f1
            for qa, qb in ((c00_b, c10_b), (c10_b, c11_b), (c11_b, c01_b), (c01_b, c00_b)):
                root.beam(qa, qb, 0.068, 0.068, rust_deep)
            # Diagonal X-bracing on all 4 faces
            for a0, b0, a1, b1 in (
                (c00_a, c10_a, c00_b, c10_b),
                (c11_a, c01_a, c11_b, c01_b),
                (c10_a, c11_a, c10_b, c11_b),
                (c01_a, c00_a, c01_b, c00_b),
            ):
                root.beam(a0, b1, 0.052, 0.048, mb)
                root.beam(b0, a1, 0.052, 0.048, rust_oxide)

        # Heavy crosshead cap beam & curved steel saddle cradle hugging giant steam pipe
        box_xy(tx - 0.54, tx + 0.54, big_y - 0.68, big_y + 0.68, z_cap - 0.08, z_cap + 0.05, rust_deep)
        # Saddle cheek plates & curved U-strap over pipe
        for ang_i in range(-4, 4):
            a_0 = math.radians(-90 + ang_i * 16)
            a_1 = math.radians(-90 + (ang_i + 1) * 16)
            y_s0, z_s0 = big_y + math.cos(a_0) * (big_r + 0.025), big_z + math.sin(a_0) * (big_r + 0.025)
            y_s1, z_s1 = big_y + math.cos(a_1) * (big_r + 0.025), big_z + math.sin(a_1) * (big_r + 0.025)
            root.beam((tx - 0.22, y_s0, z_s0), (tx - 0.22, y_s1, z_s1), 0.08, 0.05, flange_dark)
            root.beam((tx + 0.22, y_s0, z_s0), (tx + 0.22, y_s1, z_s1), 0.08, 0.05, flange_dark)

    # -------------------------------------------------------------------------
    # 6. SIGNATURE SYSTEM B: MULTI-LAYER RUSTED PIPE RACK (ly = +5.85)
    #    Staggered clear of doorways lx in [15.8, 27.2] & [41.5, 46.0]!
    # -------------------------------------------------------------------------
    mid_y = 5.85
    # Layer 1 (Top): Shiny galvanized steel tracer pipe Z = 4.82, r = 0.075 (ART_02_closeup)
    root.cylinder((4.5, 5.74, 4.82), (105.0, 5.74, 4.82), 0.075, galv_shiny, segments=14)
    for gx in range(8, 104, 6):
        root.cylinder((gx - 0.03, 5.74, 4.82), (gx + 0.03, 5.74, 4.82), 0.098, flange_dark, segments=14)

    # Layer 2 (Upper-Mid): Continuous rusted steam pipe Z = 4.25, r = 0.24 (clears doorway zone with 4.01 m headroom)
    build_jacketed_pipe_run(4.5, mid_y, 105.0, mid_y, 4.25, 0.24, 1.55, mid_pipe_tones, segs=18)

    # Layer 3 (Middle): Rusted condensate pipe Z = 3.45, r = 0.20
    # Stopped across lx in [15.2, 27.6] with vertical riser headers so lx in [15.8, 27.2] stays 100% open below Z = 3.95!
    # Also routed above gatehouse roof (lx=28.8..35.5 is Z=0.15..4.15 -> start east leg at lx=35.75!)
    build_jacketed_pipe_run(4.5, mid_y + 0.04, 15.05, mid_y + 0.04, 3.45, 0.20, 1.45, mid_pipe_tones, segs=16)
    root.cylinder((15.0, mid_y + 0.02, 3.38), (15.0, mid_y + 0.02, 4.25), 0.17, rust_oxide, segments=14)
    build_jacketed_pipe_run(35.75, mid_y + 0.04, 104.0, mid_y + 0.04, 3.45, 0.20, 1.50, mid_pipe_tones, segs=16)
    root.cylinder((35.80, mid_y + 0.02, 3.38), (35.80, mid_y + 0.02, 4.25), 0.17, rust_oxide, segments=14)

    # Layer 4 (Lower): Heavy weathered grey/rusted pipe Z = 2.55, r = 0.26 (ART_02_closeup bottom tier)
    # Runs east of gatehouse (lx = 35.75 .. 41.2) and (lx = 46.3 .. 88.0), stepping cleanly over second doorway [41.5, 46.0]!
    build_jacketed_pipe_run(35.75, mid_y - 0.03, 41.20, mid_y - 0.03, 2.55, 0.26, 1.35, mid_pipe_tones[::-1], segs=18)
    build_jacketed_pipe_run(46.30, mid_y - 0.03, 88.00, mid_y - 0.03, 2.55, 0.26, 1.45, mid_pipe_tones[::-1], segs=18)
    # Vertical portal expansion bridge over doorway lx = 43.8 (rises to Z = 3.92)
    root.cylinder((41.15, mid_y - 0.03, 2.45), (41.15, mid_y - 0.03, 3.95), 0.21, rust_deep, segments=16)
    root.cylinder((46.35, mid_y - 0.03, 2.45), (46.35, mid_y - 0.03, 3.95), 0.21, rust_deep, segments=16)
    build_jacketed_pipe_run(41.05, mid_y - 0.03, 46.45, mid_y - 0.03, 3.92, 0.21, 1.35, mid_pipe_tones, segs=16)

    # Type 1 Supports: Dark rusted H-beam portal frames (staggered clear of [15.8, 27.2], gatehouse [28.8, 35.5], and [41.5, 46.0])
    h_portal_xs = (8.5, 14.8, 27.8, 40.5, 53.5, 66.5, 80.0, 94.0)
    for hx in h_portal_xs:
        on_plat = hx < 15.5
        z0 = 0.72 if on_plat else 0.28
        if not on_plat:
            for fy in (5.22, 6.48):
                box_xy(hx - 0.20, hx + 0.20, fy - 0.20, fy + 0.20, 0.14, 0.28, conc_coping)
        # Front & rear H-beam columns (flanges + web)
        for fy in (5.22, 6.48):
            box_xy(hx - 0.09, hx + 0.09, fy - 0.085, fy - 0.062, z0, 5.04, rust_deep)
            box_xy(hx - 0.09, hx + 0.09, fy + 0.062, fy + 0.085, z0, 5.04, rust_deep)
            box_xy(hx - 0.016, hx + 0.016, fy - 0.062, fy + 0.062, z0, 5.04, rust_oxide)
        # Cross-bearer beams under active pipe elevations
        tiers = [3.98, 4.72, 5.00]
        if hx < 15.2 or hx > 35.6:
            tiers.append(3.22)
        if 35.6 < hx < 88.5 and not (41.3 < hx < 46.2):
            tiers.append(2.26)
        for tz in tiers:
            box_xy(hx - 0.08, hx + 0.08, 5.14, 6.56, tz - 0.06, tz + 0.02, rust_deep)
        # Top cantilever outrigger tying back toward factory pilaster wall (ly = 8.8)
        box_xy(hx - 0.065, hx + 0.065, 6.48, 8.78, 4.92, 5.04, rust_oxide)

    # Type 2 Supports: Slender pale-grey angle-iron X-lattice truss posts (ART_02_closeup hero detail!)
    # Placed at lx = 11.8 (on platform), 36.6 (just east of gatehouse), 47.2, 60.0, 73.2
    truss_xs = (11.8, 36.6, 47.2, 60.0, 73.2)
    for lx_t in truss_xs:
        on_plat = lx_t < 15.5
        z0 = 0.72 if on_plat else 0.30
        if not on_plat:
            box_xy(lx_t - 0.22, lx_t + 0.22, 4.96, 5.42, 0.14, 0.30, conc_coping)
            box_xy(lx_t - 0.20, lx_t + 0.20, 6.32, 6.72, 0.14, 0.30, conc_coping)

        # Front pale-grey 4-angle X-laced lattice post (centered at ly = 5.18, Z = z0 .. 4.96)
        fy_c = 5.18
        for sx in (-0.11, 0.11):
            for sy in (-0.11, 0.11):
                box_xy(lx_t + sx - 0.020, lx_t + sx + 0.020, fy_c + sy - 0.020, fy_c + sy + 0.020, z0, 4.94, pale_truss)
        z_cur = z0 + 0.04
        while z_cur + 0.38 <= 4.90:
            zn = z_cur + 0.38
            # X-lacing on front, back, left, right faces
            root.beam((lx_t - 0.11, fy_c - 0.11, z_cur), (lx_t + 0.11, fy_c - 0.11, zn), 0.022, 0.014, pale_truss)
            root.beam((lx_t + 0.11, fy_c - 0.11, z_cur), (lx_t - 0.11, fy_c - 0.11, zn), 0.022, 0.014, pale_truss)
            root.beam((lx_t - 0.11, fy_c - 0.11, z_cur), (lx_t - 0.11, fy_c + 0.11, zn), 0.022, 0.014, pale_truss)
            root.beam((lx_t - 0.11, fy_c + 0.11, z_cur), (lx_t - 0.11, fy_c - 0.11, zn), 0.022, 0.014, pale_truss)
            root.beam((lx_t + 0.11, fy_c - 0.11, z_cur), (lx_t + 0.11, fy_c + 0.11, zn), 0.022, 0.014, pale_truss)
            root.beam((lx_t + 0.11, fy_c + 0.11, z_cur), (lx_t + 0.11, fy_c - 0.11, zn), 0.022, 0.014, pale_truss)
            box_xy(lx_t - 0.125, lx_t + 0.125, fy_c - 0.125, fy_c + 0.125, zn - 0.012, zn + 0.012, pale_truss)
            z_cur = zn
        # Pale-grey cantilever bracket box near top (Z = 4.62 .. 4.78) per ART_02_closeup
        box_xy(lx_t - 0.22, lx_t + 0.22, fy_c - 0.30, fy_c + 0.18, 4.62, 4.77, pale_truss)

        # Rear dark steel X-laced support post behind pipes (ly = 6.50) + connecting cross-arms
        ry_c = 6.50
        for sx in (-0.10, 0.10):
            for sy in (-0.10, 0.10):
                box_xy(lx_t + sx - 0.022, lx_t + sx + 0.022, ry_c + sy - 0.022, ry_c + sy + 0.022, z0, 4.98, dark_truss)
        z_cur = z0 + 0.05
        while z_cur + 0.44 <= 4.92:
            zn = z_cur + 0.44
            root.beam((lx_t - 0.10, ry_c - 0.10, z_cur), (lx_t + 0.10, ry_c - 0.10, zn), 0.024, 0.016, dark_truss)
            root.beam((lx_t + 0.10, ry_c - 0.10, z_cur), (lx_t - 0.10, ry_c - 0.10, zn), 0.024, 0.016, dark_truss)
            z_cur = zn
        for arm_z in (3.22, 3.99, 4.72):
            if arm_z > 3.5 or lx_t < 15.2 or lx_t > 35.6:
                box_xy(lx_t - 0.07, lx_t + 0.07, fy_c, ry_c + 0.10, arm_z - 0.05, arm_z + 0.02, dark_truss)

    # Industrial Valve Handwheels & vertical steam branch tees along mid-tier rack
    def add_valve_wheel(vx: float, vy: float, vz: float) -> None:
        root.cylinder((vx, vy, vz), (vx, vy - 0.34, vz), 0.055, flange_dark, segments=10)
        root.cylinder((vx, vy - 0.24, vz), (vx, vy - 0.42, vz), 0.022, galv_shiny, segments=8)
        # Circular red valve handwheel facing -Y (toward street & Offset camera)
        n_rim = 12
        r_wh = 0.17
        for i in range(n_rim):
            a0 = 2.0 * math.pi * i / n_rim
            a1 = 2.0 * math.pi * (i + 1) / n_rim
            p0 = (vx + math.cos(a0) * r_wh, vy - 0.42, vz + math.sin(a0) * r_wh)
            p1 = (vx + math.cos(a1) * r_wh, vy - 0.42, vz + math.sin(a1) * r_wh)
            root.cylinder(p0, p1, 0.018, valve_red, segments=6)
        for sp_a in (0.0, math.pi * 0.5):
            dx, dz = math.cos(sp_a) * r_wh, math.sin(sp_a) * r_wh
            root.cylinder((vx - dx, vy - 0.42, vz - dz), (vx + dx, vy - 0.42, vz + dz), 0.014, valve_red, segments=6)

    for vx, vz in ((13.4, 3.45), (26.4, 4.25), (38.4, 3.45), (49.6, 2.55), (62.8, 4.25)):
        add_valve_wheel(vx, mid_y - 0.16, vz)
