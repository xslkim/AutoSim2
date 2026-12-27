"""751 D-Park — Overhead Steam Pipelines, Lattice Trestles & Park Street (Wave-2 GTA / R72 1080p64 Craft).

Local coordinate frame (declared by lead):
  origin = (3145.0, 8278.0, 0.0), rotation_deg = 0.0 (+X East, +Y North, +Z Up)
  Safe local bounds: lx in [-126.0, +228.0], ly in [-110.0, +110.0]
  Roadway datum Z = 0.0; north apron Z = 0.15; south plaza Z = 0.16; north brick dock Z = 0.72.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal clamp margin inside lead's safe box [-126, +228] x [-110, +110]
_LX_MIN, _LX_MAX = -125.0, 226.0
_LY_MIN, _LY_MAX = -109.0, 109.0


def build_street(ir, root) -> None:
    rng = Random(751201)
    wear_rng = Random(751202)

    def mat(
        name: str,
        color: str,
        rough: float = 0.80,
        metal: float = 0.0,
        kind: str = "plain",
        emit: float = 0.0,
    ) -> int:
        return ir.mat(f"A751_S_{name}", color, kind=kind, rough=rough, metal=metal, emit=emit)

    # -------------------------------------------------------------------------
    # 5-Layer Stratified Industrial Asphalt & Drainage Hardware Palette
    # -------------------------------------------------------------------------
    asphalt_base = mat("AsphaltBase", "#5b5a57", rough=0.85, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#4d4c4a", rough=0.79, kind="asphalt")
    asphalt_trench = mat("AsphaltTrench", "#53524f", rough=0.81, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#6b6861", rough=0.89, kind="asphalt")
    asphalt_damp = mat("AsphaltDrainDamp", "#3d3c3a", rough=0.73, kind="asphalt")
    asphalt_polish = mat("AsphaltWheelPolish", "#444546", rough=0.63, kind="asphalt")
    asphalt_worn = mat("AsphaltWheelWorn", "#4c4d4e", rough=0.70, kind="asphalt")
    tar_seam = mat("BitumenCrackSeal", "#242423", rough=0.42)
    gutter_conc = mat("GutterConc", "#7c7973", rough=0.82)

    # -------------------------------------------------------------------------
    # Multi-Tone Bevel Pavers, Grey-Blue Masonry, Curbs & Tactile Tiles
    # -------------------------------------------------------------------------
    mortar_dark = mat("MortarBedDark", "#3a3633", rough=0.92)
    lime_mortar = mat("LimeBrickMortar", "#86827a", rough=0.89)
    lot_apron = mat("LotApron", "#706d68", rough=0.86)
    verge_grass = mat("VergeGrass", "#3d492f", rough=0.90)
    parking_turf = mat("WestParkingTurf", "#355834", rough=0.86)

    curb_stones = [
        mat("CurbGranite0", "#8b8780", rough=0.75),
        mat("CurbGranite1", "#7f7b74", rough=0.78),
        mat("CurbGranite2", "#949088", rough=0.74),
        mat("CurbGranite3", "#76726c", rough=0.80),
    ]
    conc_coping = mat("ConcCoping", "#969289", rough=0.77)
    conc_coping_stain = mat("ConcCopingStain", "#7d7971", rough=0.82)

    plaza_pavers = [
        mat("PlazaPaver0", "#8d8881", rough=0.80),
        mat("PlazaPaver1", "#817c75", rough=0.82),
        mat("PlazaPaver2", "#969088", rough=0.78),
        mat("PlazaPaver3", "#77736d", rough=0.84),
        mat("PlazaPaver4", "#8a827a", rough=0.81),
        mat("PlazaPaver5", "#9d968d", rough=0.77),
    ]
    terra_pavers = [
        mat("TerraPaver0", "#8b5d4e", rough=0.81),
        mat("TerraPaver1", "#7d5346", rough=0.83),
        mat("TerraPaver2", "#966656", rough=0.79),
        mat("TerraPaver3", "#6f4a3f", rough=0.85),
    ]
    grey_bricks = [
        mat("GreyBlueBrick0", "#696a66", rough=0.85),
        mat("GreyBlueBrick1", "#5d5e5a", rough=0.87),
        mat("GreyBlueBrick2", "#757570", rough=0.83),
        mat("GreyBlueBrick3", "#525350", rough=0.89),
        mat("GreyBlueBrick4", "#7e7d77", rough=0.82),
        mat("GreyBlueBrick5", "#63625d", rough=0.86),
    ]
    tactile_yellow = mat("TactileYellow", "#cfa038", rough=0.62, kind="paint")
    tactile_yellow_alt = mat("TactileYellowAlt", "#c19330", rough=0.65, kind="paint")

    # -------------------------------------------------------------------------
    # Industrial Structural Steel, Rust Patinas, Pipe Jackets & Valve Fittings
    # -------------------------------------------------------------------------
    rust_deep = mat("RustDeep", "#523529", rough=0.71, metal=0.42, kind="metal")
    rust_ochre = mat("RustOchre", "#8d5533", rough=0.74, metal=0.33, kind="metal")
    rust_bright = mat("RustBrightOchre", "#a16439", rough=0.77, metal=0.26, kind="metal")
    peeled_primer = mat("PeeledGreyGreenPrimer", "#848c7e", rough=0.73, metal=0.22, kind="paint")
    rust_oxide = mat("RustOxide", "#6a402d", rough=0.69, metal=0.40, kind="metal")
    stair_red_steel = mat("StairRedSteel", "#784739", rough=0.64, metal=0.44, kind="metal")
    tread_iron = mat("TreadCheckered", "#473730", rough=0.62, metal=0.50, kind="metal")
    pale_truss = mat("PaleGreyTruss", "#b5b8b0", rough=0.58, metal=0.34, kind="metal")
    dark_truss = mat("DarkChannelTruss", "#3a3734", rough=0.62, metal=0.48, kind="metal")
    galv_shiny = mat("GalvTracerPipe", "#c1c7cb", rough=0.26, metal=0.82, kind="metal")
    silver_rack = mat("SilverTubular", "#b6bcc0", rough=0.32, metal=0.72, kind="metal")
    white_rail = mat("WhiteLowRail", "#e5e7e9", rough=0.34, metal=0.20, kind="paint")

    pipe_jackets = [
        mat("SteamJacket0", "#594f47", rough=0.69, metal=0.28, kind="metal"),
        mat("SteamJacket1", "#524841", rough=0.72, metal=0.25, kind="metal"),
        mat("SteamJacket2", "#60564d", rough=0.67, metal=0.30, kind="metal"),
        mat("SteamJacket3", "#4d443d", rough=0.74, metal=0.24, kind="metal"),
        mat("SteamJacket4", "#665c53", rough=0.66, metal=0.31, kind="metal"),
        mat("SteamJacket5", "#483f39", rough=0.75, metal=0.23, kind="metal"),
    ]
    pipe_seam_strap = mat("SteamLockSeam", "#463d36", rough=0.64, metal=0.36, kind="metal")
    mid_pipe_tones = [
        mat("MidPipeOlive", "#584f43", rough=0.72, metal=0.28, kind="metal"),
        mat("MidPipeUmber", "#50453a", rough=0.74, metal=0.30, kind="metal"),
        mat("MidPipeRust", "#654936", rough=0.75, metal=0.32, kind="metal"),
        mat("MidPipeSoot", "#463e36", rough=0.77, metal=0.26, kind="metal"),
        mat("MidPipeTin", "#686258", rough=0.66, metal=0.38, kind="metal"),
        mat("MidPipeChalk", "#746e64", rough=0.73, metal=0.24, kind="metal"),
    ]
    flange_dark = mat("FlangeDark", "#332f2c", rough=0.54, metal=0.58, kind="metal")
    bolt_steel = mat("HexBoltSteel", "#5e5a55", rough=0.46, metal=0.68, kind="metal")
    valve_red = mat("ValveWheelRed", "#962e24", rough=0.44, metal=0.36, kind="paint")
    brass_nut = mat("ValveBrass", "#9e8144", rough=0.38, metal=0.74, kind="metal")
    gauge_white = mat("GaugeDialWhite", "#eceae2", rough=0.38, kind="paint")
    cast_iron = mat("CastIron", "#484340", rough=0.58, metal=0.54, kind="metal")
    cast_iron_rib = mat("CastIronRib", "#5a544f", rough=0.51, metal=0.60, kind="metal")
    drain_pit = mat("DrainPit", "#1b1c1d", rough=0.92)

    # Trestle #2 NU.D vertical exhibition poster & CCTV housing materials (step_10_f1)
    poster_white = mat("PosterFieldWhite", "#eae6df", rough=0.46, kind="paint", emit=0.08)
    poster_red = mat("PosterCrimson", "#a82828", rough=0.48, kind="paint", emit=0.06)
    poster_ink = mat("PosterCharcoal", "#242224", rough=0.55)
    cctv_white = mat("CctvHousingWhite", "#e4e6e8", rough=0.36, kind="paint")

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    # 5-face 3D chamfered-crown horizontal paver / deck brick helper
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

    # 5-face 3D bevel wall brick helpers (for stepped grey-blue brick pedestals & loading dock walls)
    def wall_brick_y(x0: float, x1: float, y_back: float, y_face: float, z0: float, z1: float, bev: float, m: int) -> None:
        # Extrudes from y_back toward outer face y_face with 45-deg arris bevel
        if abs(x1 - x0) < 0.02 or abs(z1 - z0) < 0.015:
            return
        b = min(bev, abs(x1 - x0) * 0.28, abs(z1 - z0) * 0.28)
        if y_face < y_back:  # facing -Y (south wall)
            pts = (
                (x0, y_back, z0),
                (x1, y_back, z0),
                (x1, y_back, z1),
                (x0, y_back, z1),
                (x0 + b, y_face, z0 + b),
                (x1 - b, y_face, z0 + b),
                (x1 - b, y_face, z1 - b),
                (x0 + b, y_face, z1 - b),
            )
        else:  # facing +Y (north wall)
            pts = (
                (x1, y_back, z0),
                (x0, y_back, z0),
                (x0, y_back, z1),
                (x1, y_back, z1),
                (x1 - b, y_face, z0 + b),
                (x0 + b, y_face, z0 + b),
                (x0 + b, y_face, z1 - b),
                (x1 - b, y_face, z1 - b),
            )
        root.mesh(pts, _BEVEL_FACES, m)

    def wall_brick_x(x_back: float, x_face: float, y0: float, y1: float, z0: float, z1: float, bev: float, m: int) -> None:
        if abs(y1 - y0) < 0.02 or abs(z1 - z0) < 0.015:
            return
        b = min(bev, abs(y1 - y0) * 0.28, abs(z1 - z0) * 0.28)
        if x_face > x_back:  # facing +X (east wall)
            pts = (
                (x_back, y0, z0),
                (x_back, y1, z0),
                (x_back, y1, z1),
                (x_back, y0, z1),
                (x_face, y0 + b, z0 + b),
                (x_face, y1 - b, z0 + b),
                (x_face, y1 - b, z1 - b),
                (x_face, y0 + b, z1 - b),
            )
        else:  # facing -X (west wall)
            pts = (
                (x_back, y1, z0),
                (x_back, y0, z0),
                (x_back, y0, z1),
                (x_back, y1, z1),
                (x_face, y1 - b, z0 + b),
                (x_face, y0 + b, z0 + b),
                (x_face, y0 + b, z1 - b),
                (x_face, y1 - b, z1 - b),
            )
        root.mesh(pts, _BEVEL_FACES, m)

    # 3-slope chamfered granite curbstone helpers
    def curb_stone_x(x0: float, x1: float, y_road: float, y_back: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.026 if z_top - z_bot > 0.08 else 0.008
        z_sh = z_top - cham
        if y_road < y_back:  # road on -Y (North street curb, y_road=+3.40, y_back=+3.64)
            prof = ((y_road, z_bot), (y_back, z_bot), (y_back, z_top), (y_road + cham, z_top), (y_road, z_sh))
        else:  # road on +Y (South street curb, y_road=-3.40, y_back=-3.66)
            prof = ((y_back, z_bot), (y_road, z_bot), (y_road, z_sh), (y_road - cham, z_top), (y_back, z_top))
        faces = ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 0, 5, 6), (2, 1, 6, 7), (3, 2, 7, 8), (4, 3, 8, 9), (0, 4, 9, 5))
        pts = [(x0, py, pz) for py, pz in prof] + [(x1, py, pz) for py, pz in prof]
        root.mesh(pts, faces, m)

    def curb_stone_y(x_road: float, x_back: float, y0: float, y1: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.025
        z_sh = z_top - cham
        if x_road > x_back:  # road on +X
            prof = ((x_back, z_bot), (x_road, z_bot), (x_road, z_sh), (x_road - cham, z_top), (x_back, z_top))
        else:  # road on -X
            prof = ((x_road, z_bot), (x_back, z_bot), (x_back, z_top), (x_road + cham, z_top), (x_road, z_sh))
        faces = ((4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9))
        pts = [(px, y0, pz) for px, pz in prof] + [(px, y1, pz) for px, pz in prof]
        root.mesh(pts, faces, m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS SUB-GRADE SEAL & INDUSTRIAL COMPOUND APRONS
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, mortar_dark)
    box_xy(-124.0, 224.0, 8.80, 108.0, -0.005, 0.140, lot_apron)
    box_xy(-124.0, 224.0, -108.0, -12.0, -0.005, 0.140, lot_apron)
    box_xy(155.0, 224.0, -12.0, 8.80, -0.005, 0.140, lot_apron)
    box_xy(-124.0, -35.0, -12.0, -3.40, -0.005, 0.140, lot_apron)
    box_xy(-124.0, -25.0, 3.40, 8.80, -0.005, 0.140, lot_apron)

    # -------------------------------------------------------------------------
    # 2. 5-LAYER ASPHALT CARRIAGEWAY (Z = 0.0), DRAINAGE & CRACK-SEAL PATINA
    # -------------------------------------------------------------------------
    box_xy(-124.0, 160.0, -3.40, 3.40, -0.045, 0.0, asphalt_base)
    box_xy(9.70, 29.50, -5.40, -3.40, -0.040, 0.016, asphalt_dust)
    box_xy(29.50, 38.00, -12.00, -3.40, -0.040, 0.012, asphalt_base)
    box_xy(118.0, 124.0, -28.0, 32.0, -0.040, 0.0, asphalt_patch)

    # Concrete gutter bands & dusty shoulder windrows
    box_xy(-90.0, 124.0, 3.12, 3.40, 0.0, 0.0014, gutter_conc)
    box_xy(-90.0, 9.85, -3.40, -3.12, 0.0, 0.0014, gutter_conc)
    box_xy(11.45, 29.50, -5.40, -5.12, 0.016, 0.0175, gutter_conc)
    box_xy(38.00, 124.0, -3.40, -3.12, 0.0, 0.0014, gutter_conc)
    box_xy(-35.0, 120.0, 2.66, 3.16, 0.0, 0.0010, asphalt_dust)
    box_xy(-35.0, 9.70, -3.16, -2.68, 0.0, 0.0010, asphalt_dust)
    box_xy(38.0, 120.0, -3.16, -2.72, 0.0, 0.0010, asphalt_dust)

    # Utility trench cuts with tar-sealed borders + organic resurfacing patches
    trench_rects = (
        (-8.2, -5.4, -3.2, 2.6),
        (6.4, 7.3, -2.9, 3.1),
        (17.8, 23.4, 0.8, 3.2),
        (30.4, 34.8, -3.2, -0.4),
        (51.0, 56.5, -1.8, 2.9),
    )
    for tx0, tx1, ty0, ty1 in trench_rects:
        box_xy(tx0, tx1, ty0, ty1, 0.0, 0.0015, asphalt_trench)
        for bx0, bx1, by0, by1 in (
            (tx0 - 0.025, tx1 + 0.025, ty0 - 0.018, ty0 + 0.018),
            (tx0 - 0.025, tx1 + 0.025, ty1 - 0.018, ty1 + 0.018),
            (tx0 - 0.018, tx0 + 0.018, ty0, ty1),
            (tx1 - 0.018, tx1 + 0.018, ty0, ty1),
        ):
            box_xy(bx0, bx1, by0, by1, 0.0005, 0.0028, tar_seam)

    for _ in range(32):
        px = rng.uniform(-42.0, 116.0)
        py = rng.uniform(-2.75, 2.75)
        pw = rng.uniform(1.3, 5.4)
        pl = rng.uniform(0.55, 1.85)
        box_xy(px - pw * 0.5, px + pw * 0.5, max(-3.08, py - pl * 0.5), min(3.08, py + pl * 0.5), 0.0, 0.0012, asphalt_patch)

    # Multi-segment curved glossy dual wheel-track polish ribbons (rough=0.63 & 0.70)
    for track_y in (-2.05, -0.62, 0.64, 2.08):
        for x_start, n_seg, step_x in ((-26.0, 26, 2.3), (33.0, 24, 2.4), (90.0, 12, 2.6)):
            cy = track_y + wear_rng.uniform(-0.05, 0.05)
            verts_in, verts_out = [], []
            for j in range(n_seg):
                hw = wear_rng.uniform(0.14, 0.23) if 0 < j < n_seg - 1 else 0.04
                hw_outer = hw * 1.48
                cy = max(-2.95, min(2.95, cy + wear_rng.uniform(-0.032, 0.032)))
                cx = x_start + j * step_x + wear_rng.uniform(-0.22, 0.22)
                verts_in.extend(((cx, cy - hw, 0.0022), (cx, cy + hw, 0.0022)))
                verts_out.extend(((cx, cy - hw_outer, 0.0017), (cx, cy + hw_outer, 0.0017)))
            f_quads = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_seg - 1)]
            root.mesh(verts_out, f_quads, asphalt_worn)
            root.mesh(verts_in, f_quads, [asphalt_polish if k % 6 != 4 else asphalt_worn for k in range(n_seg - 1)])

    # Transverse thermal saw-cut tar joints across carriageway (visible in step_14_r1 & seed!)
    x_joint = -20.5
    while x_joint <= 96.0:
        jx = x_joint + wear_rng.uniform(-0.18, 0.18)
        y_lo = -5.10 if 11.6 <= jx <= 29.2 else -3.32
        z_jt = 0.0182 if (11.6 <= jx <= 29.2 and y_lo < -3.5) else 0.0026
        pts_prev = (jx, -3.32, 0.0026)
        for seg_k in range(1, 7):
            yy = -3.32 + (6.64 * seg_k / 6.0)
            xx = jx + wear_rng.uniform(-0.035, 0.035)
            pt_cur = (xx, yy, 0.0026)
            root.beam(pts_prev, pt_cur, 0.022, 0.0018, tar_seam)
            pts_prev = pt_cur
        if y_lo < -3.5:
            root.beam((jx, -5.10, z_jt), (jx, -3.42, z_jt), 0.020, 0.0018, tar_seam)
        x_joint += 4.85

    # Meandering 3 mm proud glossy bitumen crack-seal snakes
    tar_snakes = (
        (-11.0, -1.3, 0.62, 0.04, 15),
        (-3.5, 1.5, 0.58, -0.05, 16),
        (2.2, -1.85, 0.54, 0.035, 18),
        (5.4, 1.18, 0.62, -0.04, 20),
        (8.1, -2.55, 0.05, 0.36, 13),
        (13.8, 0.38, 0.68, 0.03, 22),
        (21.2, -1.48, 0.06, 0.35, 13),
        (27.5, -0.85, 0.64, -0.03, 18),
        (36.0, 1.55, 0.66, -0.03, 19),
        (48.5, -1.10, 0.70, 0.04, 16),
    )
    for px, py, dx, dy, steps in tar_snakes:
        for _ in range(steps):
            qx = px + dx + wear_rng.uniform(-0.055, 0.055)
            qy = max(-3.22, min(3.22, py + dy + wear_rng.uniform(-0.055, 0.055)))
            root.beam((px, py, 0.0029), (qx, qy, 0.0029), wear_rng.uniform(0.018, 0.034), 0.0018, tar_seam)
            px, py = qx, qy

    # 32-segment concentric waffle-ribbed cast-iron manholes + radial brick/concrete collars
    def add_manhole(cx: float, cy: float, z_base: float, radius: float = 0.37) -> None:
        root.cylinder((cx, cy, z_base), (cx, cy, z_base + 0.0025), radius + 0.16, asphalt_damp, segments=32)
        # 16-block radial header collar
        for i in range(16):
            a0 = 2.0 * math.pi * i / 16 + 0.012
            a1 = 2.0 * math.pi * (i + 1) / 16 - 0.012
            r_in, r_out = radius + 0.022, radius + 0.125
            pts = (
                (cx + math.cos(a0) * r_in, cy + math.sin(a0) * r_in, z_base + 0.001),
                (cx + math.cos(a0) * r_out, cy + math.sin(a0) * r_out, z_base + 0.001),
                (cx + math.cos(a1) * r_out, cy + math.sin(a1) * r_out, z_base + 0.001),
                (cx + math.cos(a1) * r_in, cy + math.sin(a1) * r_in, z_base + 0.001),
                (cx + math.cos(a0) * (r_in + 0.005), cy + math.sin(a0) * (r_in + 0.005), z_base + 0.0055),
                (cx + math.cos(a0) * (r_out - 0.005), cy + math.sin(a0) * (r_out - 0.005), z_base + 0.0055),
                (cx + math.cos(a1) * (r_out - 0.005), cy + math.sin(a1) * (r_out - 0.005), z_base + 0.0055),
                (cx + math.cos(a1) * (r_in + 0.005), cy + math.sin(a1) * (r_in + 0.005), z_base + 0.0055),
            )
            root.mesh(pts, _BEVEL_FACES, grey_bricks[i % 4])
        root.cylinder((cx, cy, z_base + 0.002), (cx, cy, z_base + 0.0085), radius + 0.018, cast_iron, segments=32)
        root.cylinder((cx, cy, z_base + 0.004), (cx, cy, z_base + 0.0095), radius - 0.012, drain_pit, segments=32)
        root.cylinder((cx, cy, z_base + 0.006), (cx, cy, z_base + 0.0110), radius - 0.024, cast_iron, segments=32)
        # Concentric anti-slip rings & 16 radial waffle lugs + 2 lifting pick-slots
        for rr in (radius * 0.76, radius * 0.48, radius * 0.22):
            for k in range(24):
                b0 = 2.0 * math.pi * k / 24
                b1 = 2.0 * math.pi * (k + 0.72) / 24
                root.beam(
                    (cx + math.cos(b0) * rr, cy + math.sin(b0) * rr, z_base + 0.0122),
                    (cx + math.cos(b1) * rr, cy + math.sin(b1) * rr, z_base + 0.0122),
                    0.016,
                    0.003,
                    cast_iron_rib,
                )
        for k in range(16):
            ang = 2.0 * math.pi * k / 16
            ca, sa = math.cos(ang), math.sin(ang)
            root.beam(
                (cx + ca * radius * 0.24, cy + sa * radius * 0.24, z_base + 0.0122),
                (cx + ca * (radius - 0.045), cy + sa * (radius - 0.045), z_base + 0.0122),
                0.018,
                0.0032,
                cast_iron_rib,
            )
        for sx in (-1, 1):
            box_xy(cx + sx * (radius * 0.80) - 0.022, cx + sx * (radius * 0.80) + 0.022, cy - 0.012, cy + 0.012, z_base + 0.008, z_base + 0.0128, drain_pit)

    # 12-bar recessed cast-iron storm-drain grates in concrete collars with damp wash halo
    def add_storm_drain(cx: float, cy: float, z_base: float = 0.0) -> None:
        box_xy(cx - 0.56, cx + 0.56, cy - 0.30, cy + 0.30, z_base, z_base + 0.0018, asphalt_damp)
        box_xy(cx - 0.43, cx + 0.43, cy - 0.21, cy + 0.21, z_base, z_base + 0.0055, gutter_conc)
        box_xy(cx - 0.38, cx + 0.38, cy - 0.17, cy + 0.17, z_base - 0.035, z_base + 0.003, drain_pit)
        for x_fr in (cx - 0.38, cx + 0.35):
            box_xy(x_fr, x_fr + 0.03, cy - 0.18, cy + 0.18, z_base + 0.002, z_base + 0.010, cast_iron)
        for y_fr in (cy - 0.18, cy + 0.155):
            box_xy(cx - 0.38, cx + 0.38, y_fr, y_fr + 0.025, z_base + 0.002, z_base + 0.010, cast_iron)
        box_xy(cx - 0.35, cx + 0.35, cy - 0.012, cy + 0.012, z_base + 0.004, z_base + 0.0095, cast_iron)
        for k in range(12):
            bx = cx - 0.315 + k * 0.0573
            box_xy(bx - 0.012, bx + 0.012, cy - 0.155, cy + 0.155, z_base + 0.0045, z_base + 0.0105, cast_iron_rib)

    for mx, my in ((10.55, -2.82), (-8.4, 0.72), (18.8, -0.95), (25.6, 1.38), (49.0, -1.42), (78.0, 0.92)):
        add_manhole(mx, my, 0.0, 0.36)
    for sx in (-15.0, 2.2, 15.1, 22.4, 28.3, 44.5, 68.0, 94.0):
        in_bay = 11.8 <= sx <= 29.2
        add_storm_drain(sx, -5.20 if in_bay else -3.22, 0.016 if in_bay else 0.0)
    for nx in (-12.0, 2.6, 14.2, 31.0, 55.0, 82.0):
        add_storm_drain(nx, 3.22, 0.0)

    # -------------------------------------------------------------------------
    # 3. SOUTH FOREGROUND PLAZA (Z = 0.16), R=1.65m RADIAL BULLNOSE, CURBS,
    #    3D TACTILE PAVING, 26-LOOP BIKE RACK & WHITE U-ARCH CURB GUARDRAILS
    # -------------------------------------------------------------------------
    box_xy(-35.0, 9.85, -12.00, -3.40, -0.02, 0.153, mortar_dark)
    box_xy(9.85, 11.50, -12.00, -5.05, -0.02, 0.153, mortar_dark)
    box_xy(11.50, 29.50, -12.00, -5.40, -0.02, 0.153, mortar_dark)
    box_xy(38.00, 155.0, -12.00, -3.40, -0.02, 0.153, mortar_dark)

    # R = 1.65 m rounded bullnose corner centered at (9.85, -5.05):
    # 16 curved 3-slope chamfered granite curbstones + 5-ring radial bevel-paver fan!
    rc_cx, rc_cy, rc_r = 9.85, -5.05, 1.65
    r_curb_in = rc_r - 0.26  # 1.39 m
    n_arc = 16
    for i in range(n_arc):
        a0 = 0.5 * math.pi * (i / n_arc) + 0.004
        a1 = 0.5 * math.pi * ((i + 1) / n_arc) - 0.004
        s0, c0 = math.sin(a0), math.cos(a0)
        s1, c1 = math.sin(a1), math.cos(a1)
        cham = 0.026
        prof0 = (
            (rc_cx + s0 * r_curb_in, rc_cy + c0 * r_curb_in, 0.0),
            (rc_cx + s0 * rc_r, rc_cy + c0 * rc_r, 0.0),
            (rc_cx + s0 * rc_r, rc_cy + c0 * rc_r, 0.163 - cham),
            (rc_cx + s0 * (rc_r - cham), rc_cy + c0 * (rc_r - cham), 0.163),
            (rc_cx + s0 * r_curb_in, rc_cy + c0 * r_curb_in, 0.163),
        )
        prof1 = (
            (rc_cx + s1 * r_curb_in, rc_cy + c1 * r_curb_in, 0.0),
            (rc_cx + s1 * rc_r, rc_cy + c1 * rc_r, 0.0),
            (rc_cx + s1 * rc_r, rc_cy + c1 * rc_r, 0.163 - cham),
            (rc_cx + s1 * (rc_r - cham), rc_cy + c1 * (rc_r - cham), 0.163),
            (rc_cx + s1 * r_curb_in, rc_cy + c1 * r_curb_in, 0.163),
        )
        c_faces = ((4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9))
        root.mesh(list(prof0) + list(prof1), c_faces, curb_stones[i % len(curb_stones)])

    # Radial bevel-crowned stone fan inside bullnose quadrant [0, R=1.385]
    ring_radii = (0.0, 0.32, 0.60, 0.87, 1.13, 1.382)
    for r_idx in range(len(ring_radii) - 1):
        ra = ring_radii[r_idx] + 0.004
        rb = ring_radii[r_idx + 1] - 0.004
        n_w = 6 if r_idx == 0 else (10 if r_idx < 3 else 14)
        for wi in range(n_w):
            wa0 = 0.5 * math.pi * (wi / n_w) + 0.006
            wa1 = 0.5 * math.pi * ((wi + 1) / n_w) - 0.006
            if wa1 <= wa0:
                continue
            rm0, rm1 = ra + 0.006, rb - 0.006
            wm0, wm1 = wa0 + 0.010, wa1 - 0.010
            if wm1 <= wm0 or rm1 <= rm0:
                wm0, wm1, rm0, rm1 = wa0, wa1, ra, rb
            zt = 0.160 + rng.uniform(-0.001, 0.001)
            pts = (
                (rc_cx + math.sin(wa0) * ra, rc_cy + math.cos(wa0) * ra, 0.152),
                (rc_cx + math.sin(wa0) * rb, rc_cy + math.cos(wa0) * rb, 0.152),
                (rc_cx + math.sin(wa1) * rb, rc_cy + math.cos(wa1) * rb, 0.152),
                (rc_cx + math.sin(wa1) * ra, rc_cy + math.cos(wa1) * ra, 0.152),
                (rc_cx + math.sin(wm0) * rm0, rc_cy + math.cos(wm0) * rm0, zt),
                (rc_cx + math.sin(wm0) * rm1, rc_cy + math.cos(wm0) * rm1, zt),
                (rc_cx + math.sin(wm1) * rm1, rc_cy + math.cos(wm1) * rm1, zt),
                (rc_cx + math.sin(wm1) * rm0, rc_cy + math.cos(wm1) * rm0, zt),
            )
            root.mesh(pts, _BEVEL_FACES, plaza_pavers[(r_idx * 3 + wi) % len(plaza_pavers)])

    # Straight 0.50 m 3-slope chamfered granite curbstones along all South curbs
    c_idx = 0
    xc = -35.0
    while xc < 9.84:
        xn = min(9.85, xc + 0.50)
        curb_stone_x(xc + 0.003, xn - 0.003, -3.40, -3.66, -0.01, 0.163, curb_stones[c_idx % 4])
        xc = xn
        c_idx += 1
    curb_stone_y(11.50, 11.24, -5.40, -5.05, -0.01, 0.163, curb_stones[1])
    xc = 11.50
    while xc < 29.49:
        xn = min(29.50, xc + 0.50)
        curb_stone_x(xc + 0.003, xn - 0.003, -5.40, -5.66, 0.012, 0.163, curb_stones[c_idx % 4])
        xc = xn
        c_idx += 1
    curb_stone_y(29.50, 29.24, -12.00, -5.40, 0.01, 0.163, curb_stones[2])
    curb_stone_y(38.00, 38.26, -12.00, -3.40, 0.01, 0.163, curb_stones[0])
    xc = 38.00
    while xc < 154.99:
        xn = min(155.0, xc + (0.50 if xc < 88.0 else 1.00))
        z_curb = 0.038 if xc < 39.5 else 0.163
        curb_stone_x(xc + 0.003, xn - 0.003, -3.40, -3.66, -0.01, z_curb, curb_stones[c_idx % 4])
        xc = xn
        c_idx += 1

    # Individual 0.40 x 0.40 m 3D ribbed & 3x3-blistered yellow tactile tiles (盲道)
    def add_tactile_tile(xc_t: float, yc_t: float, zt: float, blister: bool, along_y: bool = False) -> None:
        tm = tactile_yellow if int(round((xc_t + yc_t) * 5)) % 2 == 0 else tactile_yellow_alt
        bevel_tile(xc_t - 0.196, xc_t + 0.196, yc_t - 0.196, yc_t + 0.196, zt - 0.009, zt, 0.006, tm)
        if blister:
            for bx in (-0.11, 0.0, 0.11):
                for by in (-0.11, 0.0, 0.11):
                    bevel_tile(xc_t + bx - 0.026, xc_t + bx + 0.026, yc_t + by - 0.026, yc_t + by + 0.026, zt, zt + 0.0045, 0.008, tm)
        elif along_y:
            for rx in (-0.115, -0.038, 0.038, 0.115):
                bevel_tile(xc_t + rx - 0.015, xc_t + rx + 0.015, yc_t - 0.155, yc_t + 0.155, zt, zt + 0.0040, 0.004, tm)
        else:
            for ry in (-0.115, -0.038, 0.038, 0.115):
                bevel_tile(xc_t - 0.155, xc_t + 0.155, yc_t + ry - 0.015, yc_t + ry + 0.015, zt, zt + 0.0040, 0.004, tm)

    # Continuous base strip under tactile tiles so zero floating gaps ever appear
    box_xy(-34.6, 9.42, -5.04, -4.66, 0.151, 0.157, tactile_yellow_alt)
    box_xy(9.01, 9.41, -6.35, -4.66, 0.151, 0.157, tactile_yellow_alt)
    box_xy(9.01, 29.22, -6.35, -5.95, 0.151, 0.157, tactile_yellow_alt)
    box_xy(38.18, 154.0, -5.04, -4.66, 0.151, 0.157, tactile_yellow_alt)

    xt = -22.2
    while xt <= 8.81:
        add_tactile_tile(xt, -4.85, 0.162, blister=(xt > 8.55))
        xt += 0.40
    for yt_j in (-4.85, -5.28, -5.72, -6.15):
        add_tactile_tile(9.21, yt_j, 0.162, blister=(abs(yt_j + 4.85) < 0.05 or abs(yt_j + 6.15) < 0.05), along_y=True)
    xt = 9.61
    while xt <= 29.02:
        add_tactile_tile(xt, -6.15, 0.162, blister=(xt > 28.7))
        xt += 0.40
    xt = 38.40
    while xt <= 52.0:
        add_tactile_tile(xt, -4.85, 0.162, blister=(xt < 39.3))
        xt += 0.40
    # Graduated tactile paving beyond lx = 52 m (>52 m from cameras)
    box_xy(52.2, 154.0, -5.03, -4.67, 0.153, 0.162, tactile_yellow)

    # Individual 5-face bevel-crowned 3D pavers across South Plaza (lx in [-22.0, +42.0], ly in [-11.95, -3.67])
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
        skip_fn=None,
    ) -> None:
        row_i = 0
        yy = ya
        while yy < yb - 0.015:
            y1 = min(yb, yy + ph - 0.006)
            stag = (pw * 0.5) if (row_i % 2 == 1) else 0.0
            xx = xa - stag
            col_i = 0
            while xx < xb - 0.015:
                x0 = max(xa, xx)
                x1 = min(xb, xx + pw - 0.006)
                if x1 - x0 >= 0.045 and y1 - yy >= 0.045:
                    cx_p, cy_p = (x0 + x1) * 0.5, (yy + y1) * 0.5
                    if skip_fn is None or not skip_fn(cx_p, cy_p):
                        m_p = palette[(row_i * 5 + col_i * 3 + rng.randrange(2)) % len(palette)]
                        bevel_tile(x0, x1, yy, y1, z_bed, z_nom + rng.uniform(-0.0012, 0.0012), 0.0055, m_p)
                xx += pw
                col_i += 1
            yy += ph
            row_i += 1

    def skip_west_plaza(px: float, py: float) -> bool:
        # Skip bullnose quadrant centered at (9.85, -5.05) and tactile strips
        if px >= 9.84 and py >= -5.06:
            return True
        if px <= 9.43 and -5.06 <= py <= -4.64:
            return True
        if 8.99 <= px <= 9.43 and -6.36 <= py <= -4.64:
            return True
        if px >= 9.00 and -6.36 <= py <= -5.94:
            return True
        return False

    # Hero foreground bullnose & flagpole plaza (lx in [-5.0, +11.48], ly in [-9.20, -3.67]): fine 0.28 x 0.14 m bricks!
    fill_bevel_pavers(-5.0, 11.48, -9.20, -3.67, 0.28, 0.14, 0.153, 0.160, plaza_pavers, skip_fn=skip_west_plaza)
    # Mid-west foreground plaza (lx in [-15.0, -5.0], ly in [-10.80, -3.67]): 0.38 x 0.19 m pavers
    fill_bevel_pavers(
        -15.0,
        -5.0,
        -10.80,
        -3.67,
        0.38,
        0.19,
        0.153,
        0.160,
        plaza_pavers,
        skip_fn=lambda px, py: -5.06 <= py <= -4.64,
    )
    fill_bevel_pavers(
        -22.0,
        -15.0,
        -10.80,
        -3.67,
        0.64,
        0.32,
        0.153,
        0.160,
        plaza_pavers,
        skip_fn=lambda px, py: -5.06 <= py <= -4.64,
    )
    # South gallery warm terracotta brick apron along 751 colonnade (ly in [-11.95, -9.20], lx in [-5.0, 29.45])
    fill_bevel_pavers(-5.0, 29.45, -11.95, -9.20, 0.34, 0.17, 0.153, 0.160, terra_pavers)
    # Recessed lay-by pedestrian promenade (lx in [11.50, 29.46], ly in [-9.20, -5.67]): 0.34 x 0.17 m stone pavers
    fill_bevel_pavers(
        11.50,
        29.46,
        -9.20,
        -5.67,
        0.34,
        0.17,
        0.153,
        0.160,
        plaza_pavers,
        skip_fn=lambda px, py: -6.36 <= py <= -5.94,
    )
    # East promenade & 2F glass-cube forecourt (lx in [38.04, 48.0], ly in [-11.95, -3.67])
    fill_bevel_pavers(
        38.04,
        48.0,
        -9.20,
        -3.67,
        0.44,
        0.22,
        0.153,
        0.160,
        plaza_pavers,
        skip_fn=lambda px, py: -5.06 <= py <= -4.64,
    )
    fill_bevel_pavers(38.04, 48.0, -11.95, -9.20, 0.44, 0.22, 0.153, 0.160, terra_pavers)
    # Graduated far-south pavers (lx < -22 and lx in [48, 154])
    box_xy(-35.0, -22.0, -12.0, -3.67, 0.153, 0.160, plaza_pavers[1])
    box_xy(-22.0, -5.0, -12.0, -10.80, 0.153, 0.160, plaza_pavers[2])
    fill_bevel_pavers(
        48.0,
        88.0,
        -11.95,
        -3.67,
        0.82,
        0.42,
        0.153,
        0.160,
        plaza_pavers,
        skip_fn=lambda px, py: -5.06 <= py <= -4.64,
    )
    box_xy(88.0, 154.9, -11.95, -3.67, 0.153, 0.160, plaza_pavers[0])

    # Galvanized 26-loop tubular bicycle rack in South lay-by (lx in [16.5, 27.5], ly = -3.65)
    rack_y = -3.65
    for end_x in (16.50, 22.00, 27.50):
        bevel_tile(end_x - 0.08, end_x + 0.08, rack_y - 0.14, rack_y + 0.14, 0.015, 0.052, 0.008, cast_iron)
        for bx_o in (-0.055, 0.055):
            for by_o in (-0.10, 0.10):
                root.cylinder((end_x + bx_o, rack_y + by_o, 0.052), (end_x + bx_o, rack_y + by_o, 0.062), 0.009, bolt_steel, segments=6)
    root.cylinder((16.50, rack_y - 0.11, 0.075), (27.50, rack_y - 0.11, 0.075), 0.018, silver_rack, segments=10)
    root.cylinder((16.50, rack_y + 0.11, 0.075), (27.50, rack_y + 0.11, 0.075), 0.018, silver_rack, segments=10)
    root.cylinder((16.50, rack_y, 0.50), (27.50, rack_y, 0.50), 0.019, silver_rack, segments=10)
    for k_loop in range(26):
        xl = 16.72 + k_loop * 0.422
        # Smooth 8-chord curved galvanized U-arch wheel loop straddling base rails
        n_ch = 8
        pts_l = []
        for ci in range(n_ch + 1):
            th = math.pi * ci / n_ch
            yy = rack_y - math.cos(th) * 0.11
            zz = 0.075 + (math.sin(th) ** 0.72) * 0.425
            pts_l.append((xl + (0.025 if k_loop % 2 == 0 else -0.025) * math.sin(th), yy, zz))
        for ci in range(n_ch):
            root.cylinder(pts_l[ci], pts_l[ci + 1], 0.012, silver_rack, segments=8)

    # Low white U-arch tubular curb guardrails at lx = -14.0..+1.5 AND lx = 42.0..86.0 (ly = -3.56, step_10_f1!)
    def build_white_u_arch_barrier(xa: float, xb: float, yc: float, z_deck: float, hoop_step: float) -> None:
        span = xb - xa
        n_bays = max(1, int(round(span / 5.5)))
        bay_l = span / n_bays
        for bi in range(n_bays + 1):
            px = xa + bi * bay_l
            bevel_tile(px - 0.075, px + 0.075, yc - 0.12, yc + 0.12, z_deck, z_deck + 0.042, 0.007, cast_iron)
            for sx in (-0.05, 0.05):
                for sy in (-0.085, 0.085):
                    root.cylinder((px + sx, yc + sy, z_deck + 0.042), (px + sx, yc + sy, z_deck + 0.052), 0.008, bolt_steel, segments=6)
        root.cylinder((xa, yc - 0.075, z_deck + 0.068), (xb, yc - 0.075, z_deck + 0.068), 0.016, white_rail, segments=8)
        root.cylinder((xa, yc + 0.075, z_deck + 0.068), (xb, yc + 0.075, z_deck + 0.068), 0.016, white_rail, segments=8)
        xh = xa + 0.20
        while xh <= xb - 0.18:
            # 7-chord rounded white U-hoop rising to +0.46 m above deck (matching step_10_f1 foreground!)
            prev_a = (xh - 0.13, yc - 0.075, z_deck + 0.068)
            prev_b = (xh - 0.13, yc + 0.075, z_deck + 0.068)
            for ci in range(1, 8):
                th = math.pi * ci / 7.0
                xx = xh - math.cos(th) * 0.13
                zz = z_deck + 0.068 + (math.sin(th) ** 0.65) * 0.39
                cur_a = (xx, yc - 0.075 * (1.0 - 0.55 * math.sin(th)), zz)
                cur_b = (xx, yc + 0.075 * (1.0 - 0.55 * math.sin(th)), zz)
                root.cylinder(prev_a, cur_a, 0.012, white_rail, segments=8)
                if ci in (1, 7):
                    root.cylinder(prev_b, cur_b, 0.011, white_rail, segments=6)
                prev_a, prev_b = cur_a, cur_b
            xh += hoop_step

    build_white_u_arch_barrier(-14.0, 1.50, -3.56, 0.160, 0.42)
    build_white_u_arch_barrier(42.0, 86.0, -3.56, 0.160, 0.56)

    # -------------------------------------------------------------------------
    # 4. NORTH CURB APRON, 3D STEPPED GREY-BLUE BRICK PIER & LOADING DOCK,
    #    INCLINED CHANNEL STAIRCASE & WEST H-BEAM MEZZANINE (step_14_r1!)
    # -------------------------------------------------------------------------
    box_xy(-25.0, 118.0, 3.40, 4.26, -0.02, 0.143, mortar_dark)
    box_xy(15.60, 28.85, 4.25, 8.82, -0.02, 0.143, mortar_dark)
    box_xy(28.85, 35.80, 4.25, 8.82, -0.02, 0.150, plaza_pavers[3])
    box_xy(35.80, 115.0, 4.25, 8.82, -0.02, 0.152, verge_grass)
    box_xy(41.55, 46.05, 4.25, 8.82, -0.01, 0.145, mortar_dark)

    # North 0.50 m 3-slope chamfered granite curbstones (flush driveway drops across [16.0, 26.8] & [41.6, 45.8])
    xc = -25.0
    while xc < 117.99:
        xn = min(118.0, xc + (0.50 if xc < 80.0 else 1.00))
        is_drive = (16.0 <= xc < 26.8) or (41.6 <= xc < 45.8)
        zc = 0.048 if is_drive else 0.153
        curb_stone_x(xc + 0.003, xn - 0.003, 3.40, 3.64, -0.01, zc, curb_stones[c_idx % 4])
        xc = xn
        c_idx += 1

    # Curved bullnose granite curb collar around Trestle #2 island (lx = 28.30, step_10_f1!)
    t2_cx, t2_cy = 28.30, 4.18
    for ki in range(10):
        a0 = math.pi + math.pi * (ki / 10.0)
        a1 = math.pi + math.pi * ((ki + 1) / 10.0)
        x0_i, y0_i = t2_cx + math.cos(a0) * 0.92, t2_cy + math.sin(a0) * 0.62
        x1_i, y1_i = t2_cx + math.cos(a1) * 0.92, t2_cy + math.sin(a1) * 0.62
        root.beam((x0_i, max(3.43, y0_i), 0.19), (x1_i, max(3.43, y1_i), 0.19), 0.18, 0.10, curb_stones[ki % 4])

    # Individual 3D bevel pavers on North sidewalk strip, unobstructed doorway apron & 2nd doorway walk
    fill_bevel_pavers(-16.0, 16.0, 3.65, 4.24, 0.30, 0.19, 0.143, 0.150, plaza_pavers)
    box_xy(-25.0, -16.0, 3.65, 4.24, 0.143, 0.150, plaza_pavers[2])
    fill_bevel_pavers(16.0, 26.8, 3.65, 4.24, 0.32, 0.19, 0.118, 0.126, plaza_pavers)
    fill_bevel_pavers(26.8, 52.0, 3.65, 4.24, 0.36, 0.19, 0.143, 0.150, plaza_pavers)
    fill_bevel_pavers(52.0, 86.0, 3.65, 4.24, 0.72, 0.28, 0.143, 0.150, plaza_pavers)
    box_xy(86.0, 118.0, 3.65, 4.24, 0.143, 0.150, plaza_pavers[1])
    fill_bevel_pavers(15.62, 28.80, 4.25, 8.80, 0.36, 0.18, 0.143, 0.150, plaza_pavers)
    fill_bevel_pavers(41.60, 46.00, 4.25, 8.80, 0.34, 0.18, 0.145, 0.154, plaza_pavers)

    # Low dark-rusted bent-pipe curb wheel-stops along doorway apron (lx=16.3..25.3) & west mezzanine curb (step_14_r1)
    def add_pipe_wheelstop(wx0: float, wx1: float, wy: float, z_deck: float, h_top: float = 0.19) -> None:
        for lx_e in (wx0, wx1):
            bevel_tile(lx_e - 0.055, lx_e + 0.055, wy - 0.055, wy + 0.055, z_deck, z_deck + 0.018, 0.004, cast_iron)
            root.cylinder((lx_e, wy, z_deck + 0.016), (lx_e, wy, z_deck + h_top - 0.03), 0.025, dark_truss, segments=10)
        # Smooth 3-segment 90-deg pipe elbows into horizontal top bar
        root.cylinder((wx0, wy, z_deck + h_top - 0.03), (wx0 + 0.04, wy, z_deck + h_top), 0.025, dark_truss, segments=10)
        root.cylinder((wx1, wy, z_deck + h_top - 0.03), (wx1 - 0.04, wy, z_deck + h_top), 0.025, dark_truss, segments=10)
        root.cylinder((wx0 + 0.04, wy, z_deck + h_top), (wx1 - 0.04, wy, z_deck + h_top), 0.027, rust_deep, segments=12)

    for wx0 in (16.30, 18.95, 21.60, 24.20):
        add_pipe_wheelstop(wx0, wx0 + 1.15, 3.85, 0.126, 0.21)
    # Continuous low rusted pipe curb rail in front of West mezzanine parking bay (lx = -14.0..+3.2, step_14_r1!)
    for wx0 in (-13.8, -9.5, -5.2, -0.9):
        add_pipe_wheelstop(wx0, min(3.25, wx0 + 4.10), 3.72, 0.150, 0.17)

    # Helper to build a 4-sided 3D grey-blue brick masonry pedestal with recessed lime mortar
    def build_grey_brick_pedestal(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
        box_xy(x0 + 0.018, x1 - 0.018, y0 + 0.018, y1 - 0.018, z0, z1 - 0.004, lime_mortar)
        ch = 0.058
        n_rows = max(1, int(round((z1 - z0) / ch)))
        dz = (z1 - z0) / n_rows
        for r_i in range(n_rows):
            za = z0 + r_i * dz + 0.0035
            zb = z0 + (r_i + 1) * dz - 0.0035
            stag = 0.12 if (r_i % 2 == 1) else 0.0
            xx = x0 - stag
            ci = 0
            while xx < x1 - 0.02:
                xa_b = max(x0, xx + 0.0035)
                xb_b = min(x1, xx + 0.24 - 0.0035)
                if xb_b - xa_b >= 0.035:
                    wall_brick_y(xa_b, xb_b, y0 + 0.018, y0, za, zb, 0.004, grey_bricks[(r_i * 3 + ci) % 6])
                    wall_brick_y(xa_b, xb_b, y1 - 0.018, y1, za, zb, 0.004, grey_bricks[(r_i * 5 + ci + 1) % 6])
                xx += 0.24
                ci += 1
            yy = y0 - stag * 0.5
            while yy < y1 - 0.02:
                ya_b = max(y0 + 0.02, yy + 0.0035)
                yb_b = min(y1 - 0.02, yy + 0.24 - 0.0035)
                if yb_b - ya_b >= 0.035:
                    wall_brick_x(x0 + 0.018, x0, ya_b, yb_b, za, zb, 0.004, grey_bricks[(r_i * 3 + ci + 2) % 6])
                    wall_brick_x(x1 - 0.018, x1, ya_b, yb_b, za, zb, 0.004, grey_bricks[(r_i * 5 + ci + 3) % 6])
                yy += 0.24
                ci += 1

    # Stepped grey-blue brick pier pedestal for Trestle #1 (lx in [3.74, 5.76], ly in [3.43, 5.28], Z=0..0.55)
    build_grey_brick_pedestal(3.68, 5.82, 3.42, 5.34, 0.0, 0.165)
    build_grey_brick_pedestal(3.80, 5.70, 3.47, 5.26, 0.165, 0.490)
    # Projecting 3D soldier/header grey-brick & concrete cap course on Trestle #1 pier (Z=0.490..0.552)
    box_xy(3.75, 5.75, 3.43, 5.30, 0.490, 0.550, conc_coping)
    xb_c = 3.76
    while xb_c < 5.72:
        bevel_tile(xb_c, min(5.74, xb_c + 0.112), 3.42, 3.60, 0.492, 0.554, 0.005, grey_bricks[int(xb_c * 10) % 6])
        xb_c += 0.12

    # Raised grey-blue brick loading dock: lx in [3.40, 15.60], ly in [4.25, 8.82], Z = 0.0 .. 0.72
    box_xy(3.42, 15.58, 4.27, 8.82, 0.0, 0.668, lime_mortar)
    n_dock_rows = 11
    dz_d = 0.665 / n_dock_rows
    for r_p in range(n_dock_rows):
        za = r_p * dz_d + 0.0035
        zb = (r_p + 1) * dz_d - 0.0035
        stag = 0.12 if (r_p % 2 == 1) else 0.0
        # South front wall along ly = 4.25 (east of pier lx = 5.70..15.60 & west stub lx = 3.40..3.80)
        xx = 5.70 - stag
        ci = 0
        while xx < 15.58:
            xa_b = max(5.70, xx + 0.0035)
            xb_b = min(15.59, xx + 0.24 - 0.0035)
            if xb_b - xa_b >= 0.035:
                wall_brick_y(xa_b, xb_b, 4.27, 4.245, za, zb, 0.004, grey_bricks[(r_p * 3 + ci) % 6])
            xx += 0.24
            ci += 1
        # East end wall along lx = 15.60 (ly = 4.25..8.82) & West end wall along lx = 3.40 (ly = 5.26..8.82)
        yy = 4.25 - stag * 0.5
        while yy < 8.80:
            ya_b = max(4.26, yy + 0.0035)
            yb_b = min(8.80, yy + 0.24 - 0.0035)
            if yb_b - ya_b >= 0.035:
                wall_brick_x(15.575, 15.60, ya_b, yb_b, za, zb, 0.004, grey_bricks[(r_p * 5 + ci) % 6])
                if ya_b >= 5.26:
                    wall_brick_x(3.425, 3.40, ya_b, yb_b, za, zb, 0.004, grey_bricks[(r_p * 3 + ci + 2) % 6])
            yy += 0.24
            ci += 1

    # Overhanging segmented bevel coping stones & full 3D bevel grey-brick deck on loading dock (Z = 0.72)
    xc_cp = 3.36
    cp_i = 0
    while xc_cp < 15.63:
        xn_cp = min(15.65, xc_cp + 0.62)
        bevel_tile(xc_cp + 0.003, xn_cp - 0.003, 4.19, 4.46, 0.666, 0.723, 0.008, conc_coping if cp_i % 3 != 1 else conc_coping_stain)
        xc_cp = xn_cp
        cp_i += 1
    yc_cp = 4.46
    while yc_cp < 8.80:
        yn_cp = min(8.82, yc_cp + 0.62)
        bevel_tile(15.36, 15.65, yc_cp + 0.003, yn_cp - 0.003, 0.666, 0.723, 0.008, conc_coping if cp_i % 2 == 0 else conc_coping_stain)
        bevel_tile(3.36, 3.62, yc_cp + 0.003, yn_cp - 0.003, 0.666, 0.723, 0.008, conc_coping)
        yc_cp = yn_cp
        cp_i += 1
    fill_bevel_pavers(3.63, 15.35, 4.47, 8.80, 0.26, 0.14, 0.668, 0.720, grey_bricks)

    # Upgraded Inclined Rusty Steel Channel Staircase (lx = 11.65 -> 5.75, ly in [4.68, 5.78], Z = 0.72 -> 2.95)
    st_x_bot, st_x_top = 11.65, 5.75
    st_z_bot, st_z_top = 0.72, 2.95
    st_y0, st_y1 = 4.68, 5.78
    for sy, fl_dir in ((st_y0, -1.0), (st_y1, 1.0)):
        # Rolled C-channel web + top & bottom flanges + bolted toe shoe
        w_verts = [
            (st_x_bot, sy - 0.012, st_z_bot),
            (st_x_bot - 0.52, sy - 0.012, st_z_bot),
            (st_x_top, sy - 0.012, st_z_top - 0.25),
            (st_x_top, sy - 0.012, st_z_top + 0.04),
            (st_x_bot, sy + 0.012, st_z_bot),
            (st_x_bot - 0.52, sy + 0.012, st_z_bot),
            (st_x_top, sy + 0.012, st_z_top - 0.25),
            (st_x_top, sy + 0.012, st_z_top + 0.04),
        ]
        c_f = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        root.mesh(w_verts, c_f, stair_red_steel)
        root.beam((st_x_bot, sy + fl_dir * 0.036, st_z_bot + 0.02), (st_x_top, sy + fl_dir * 0.036, st_z_top + 0.03), 0.075, 0.018, stair_red_steel)
        root.beam((st_x_bot - 0.50, sy + fl_dir * 0.036, st_z_bot + 0.01), (st_x_top, sy + fl_dir * 0.036, st_z_top - 0.24), 0.075, 0.018, rust_deep)
        bevel_tile(st_x_bot - 0.58, st_x_bot + 0.06, sy - 0.08, sy + 0.08, st_z_bot, st_z_bot + 0.022, 0.004, flange_dark)

    # 14 diamond-ribbed steel treads with front nosing + bolted angle cleats
    n_steps = 14
    for s_i in range(n_steps):
        t = (s_i + 0.5) / n_steps
        tx = st_x_bot + (st_x_top - st_x_bot) * t
        tz = st_z_bot + (st_z_top - st_z_bot) * t
        box_xy(tx - 0.20, tx + 0.20, st_y0 + 0.015, st_y1 - 0.015, tz - 0.030, tz, tread_iron)
        box_xy(tx + 0.175, tx + 0.205, st_y0 + 0.015, st_y1 - 0.015, tz - 0.052, tz + 0.003, stair_red_steel)
        for rb_x in (-0.12, -0.04, 0.04, 0.12):
            box_xy(tx + rb_x - 0.008, tx + rb_x + 0.008, st_y0 + 0.04, st_y1 - 0.04, tz, tz + 0.004, rust_ochre)
        for sy_c in (st_y0 + 0.025, st_y1 - 0.025):
            box_xy(tx - 0.14, tx + 0.14, sy_c - 0.012, sy_c + 0.012, tz - 0.048, tz - 0.030, flange_dark)
            for bx_c in (-0.09, 0.09):
                root.cylinder((tx + bx_c, sy_c - 0.02, tz - 0.038), (tx + bx_c, sy_c + 0.02, tz - 0.038), 0.009, bolt_steel, segments=6)

    # Top catwalk landing (lx in [3.85, 5.78], Z = 2.95) + support legs & gusset plates
    box_xy(3.85, 5.78, st_y0 - 0.03, st_y1 + 0.03, 2.86, 2.95, stair_red_steel)
    for gx_i in range(10):
        gx = 3.92 + gx_i * 0.185
        box_xy(gx - 0.012, gx + 0.012, st_y0 + 0.02, st_y1 - 0.02, 2.95, 2.956, rust_ochre)
    for lx_p in (3.96, 5.64):
        for ly_p in (st_y0 + 0.03, st_y1 - 0.03):
            box_xy(lx_p - 0.055, lx_p + 0.055, ly_p - 0.055, ly_p + 0.055, 0.72, 2.87, rust_oxide)
            box_xy(lx_p - 0.14, lx_p + 0.14, ly_p - 0.014, ly_p + 0.014, 2.68, 2.87, flange_dark)
    root.beam((3.96, st_y0 + 0.03, 1.45), (5.64, st_y0 + 0.03, 2.75), 0.045, 0.040, rust_deep)

    # 3-rail rusted tubular stair handrails
    for sy in (st_y0, st_y1):
        for p_k in range(6):
            pt = p_k / 5.0
            px = st_x_bot + (st_x_top - st_x_bot) * pt
            pz = st_z_bot + (st_z_top - st_z_bot) * pt
            root.cylinder((px, sy, pz), (px, sy, pz + 0.98), 0.020, rust_deep, segments=10)
            box_xy(px - 0.04, px + 0.04, sy - 0.03, sy + 0.03, pz - 0.01, pz + 0.02, flange_dark)
        for h_off in (0.33, 0.65, 0.98):
            r_rad = 0.023 if h_off > 0.9 else 0.015
            root.cylinder((st_x_bot, sy, st_z_bot + h_off), (st_x_top, sy, st_z_top + h_off), r_rad, stair_red_steel if h_off > 0.9 else rust_deep, segments=10)
            root.cylinder((st_x_top, sy, st_z_top + h_off), (3.85, sy, st_z_top + h_off), r_rad, stair_red_steel if h_off > 0.9 else rust_deep, segments=10)

    # West H-Beam Elevated Mezzanine Landing & Green Turf Courtyard Apron (lx in [-14.0, +3.85], step_14_r1!)
    # Columns placed at ly=3.95 (curb line) & ly=8.70 (factory wall) so parking bay ly=[4.2, 8.5] is 100% column-free!
    box_xy(-16.0, 3.38, 4.18, 8.80, -0.01, 0.148, plaza_pavers[2])
    box_xy(-14.5, 3.25, 4.28, 8.65, 0.148, 0.155, parking_turf)
    mz_x0, mz_x1 = -12.80, 3.85
    mz_y0, mz_y1 = 3.92, 8.76
    mz_z = 3.16
    # Connecting 1-step steel riser from stair landing (Z=2.95) up to West mezzanine (Z=3.16)
    box_xy(3.55, 3.88, st_y0, st_y1, 2.94, 3.16, tread_iron)
    # Heavy dark-rust H-beam columns at lx = -12.4, -4.4, +3.25 along ly=3.98 & ly=8.70
    for col_x in (-12.40, -4.40, 3.25):
        for col_y in (3.98, 8.70):
            bevel_tile(col_x - 0.22, col_x + 0.22, col_y - 0.22, col_y + 0.22, 0.148, 0.185, 0.008, flange_dark)
            box_xy(col_x - 0.13, col_x + 0.13, col_y - 0.12, col_y - 0.095, 0.185, mz_z - 0.04, rust_deep)
            box_xy(col_x - 0.13, col_x + 0.13, col_y + 0.095, col_y + 0.12, 0.185, mz_z - 0.04, rust_deep)
            box_xy(col_x - 0.022, col_x + 0.022, col_y - 0.095, col_y + 0.095, 0.185, mz_z - 0.04, stair_red_steel)
            # Knee gussets
            box_xy(col_x - 0.34, col_x + 0.34, col_y - 0.016, col_y + 0.016, mz_z - 0.42, mz_z - 0.20, flange_dark)
        # Transverse H-girder spanning ly = 3.92 .. 8.76
        box_xy(col_x - 0.11, col_x + 0.11, mz_y0, mz_y1, mz_z - 0.24, mz_z - 0.21, rust_deep)
        box_xy(col_x - 0.02, col_x + 0.02, mz_y0, mz_y1, mz_z - 0.21, mz_z - 0.05, stair_red_steel)
    # Perimeter C-channel fascia, underside I-joists, steel deck & 3-rail mezzanine guardrail
    box_xy(mz_x0, mz_x1, mz_y0, mz_y0 + 0.14, mz_z - 0.24, mz_z + 0.04, stair_red_steel)
    box_xy(mz_x1 - 0.14, mz_x1, mz_y0, mz_y1, mz_z - 0.24, mz_z + 0.04, stair_red_steel)
    box_xy(mz_x0, mz_x1, mz_y0 + 0.06, mz_y1, mz_z - 0.05, mz_z, tread_iron)
    jx_m = mz_x0 + 0.9
    while jx_m < mz_x1 - 0.4:
        box_xy(jx_m - 0.04, jx_m + 0.04, mz_y0 + 0.14, mz_y1, mz_z - 0.18, mz_z - 0.05, rust_deep)
        jx_m += 1.35
    # South & East mezzanine 3-rail handrail + perforated toe kickboard (step_14_r1 upper-left!)
    box_xy(mz_x0, mz_x1, mz_y0 + 0.02, mz_y0 + 0.05, mz_z + 0.04, mz_z + 0.22, stair_red_steel)
    px_m = mz_x0 + 0.15
    while px_m <= mz_x1 - 0.05:
        root.cylinder((px_m, mz_y0 + 0.04, mz_z + 0.04), (px_m, mz_y0 + 0.04, mz_z + 1.04), 0.020, rust_deep, segments=8)
        px_m += 1.38
    for hz in (0.38, 0.70, 1.04):
        root.cylinder((mz_x0, mz_y0 + 0.04, mz_z + hz), (mz_x1, mz_y0 + 0.04, mz_z + hz), 0.022 if hz > 0.95 else 0.015, rust_deep, segments=8)
        root.cylinder((mz_x1 - 0.04, st_y1, mz_z + hz), (mz_x1 - 0.04, mz_y1 - 0.10, mz_z + hz), 0.018, rust_deep, segments=8)

    # -------------------------------------------------------------------------
    # 5. C02-D HIGH-CRAFT OVERHEAD STEAM PIPELINE (Ø0.98m, Z=7.55, ly=4.05),
    #    WEST 90° MITERED ELBOW (lx=-12.5, step_14_r1!), EAST U-LOOP &
    #    6 BATTERED 4-LEG X-LATTICE TRESTLE TOWERS (+ NU.D POSTER ON TRESTLE #2)
    # -------------------------------------------------------------------------
    big_y = 4.05
    big_z = 7.55
    big_r = 0.49

    # Bolted ring flange coupling helper with N individual 6-sided 3D hex bolt heads!
    def add_bolted_flange(
        cx: float,
        cy: float,
        cz: float,
        ux: float,
        uy: float,
        uz: float,
        rad: float,
        n_bolts: int,
        segs: int = 24,
    ) -> None:
        # Orthonormal basis perpendicular to pipe axis u = (ux, uy, uz)
        if abs(uz) < 0.9:
            vx, vy, vz = -uy, ux, 0.0
        else:
            vx, vy, vz = 1.0, 0.0, 0.0
        vn = math.hypot(vx, math.hypot(vy, vz))
        vx, vy, vz = vx / vn, vy / vn, vz / vn
        wx = uy * vz - uz * vy
        wy = uz * vx - ux * vz
        wz = ux * vy - uy * vx

        fl_r = rad + (0.048 if rad > 0.35 else 0.036)
        bolt_r = rad + (0.030 if rad > 0.35 else 0.022)
        half_t = 0.032 if rad > 0.35 else 0.024
        # Twin mated steel flange discs with 4 mm gasket shadow gap
        for sgn in (-1.0, 1.0):
            pa = (cx + ux * (sgn * 0.003), cy + uy * (sgn * 0.003), cz + uz * (sgn * 0.003))
            pb = (cx + ux * (sgn * half_t), cy + uy * (sgn * half_t), cz + uz * (sgn * half_t))
            root.cylinder(pa, pb, fl_r, flange_dark, segments=segs)
        # Individual 6-sided 3D hex bolts & nuts piercing the flange ring
        b_rad = 0.014 if rad > 0.35 else 0.010
        b_len = half_t * 1.45
        for bi in range(n_bolts):
            ang = 2.0 * math.pi * bi / n_bolts
            ca, sa = math.cos(ang), math.sin(ang)
            bx = cx + (vx * ca + wx * sa) * bolt_r
            by = cy + (vy * ca + wy * sa) * bolt_r
            bz = cz + (vz * ca + wz * sa) * bolt_r
            root.cylinder(
                (bx - ux * b_len, by - uy * b_len, bz - uz * b_len),
                (bx + ux * b_len, by + uy * b_len, bz + uz * b_len),
                b_rad,
                bolt_steel,
                segments=6,
                smooth=False,
            )

    def build_jacketed_pipe_run(
        xa: float,
        ya: float,
        za: float,
        xb: float,
        yb: float,
        zb: float,
        rad: float,
        drum_len: float,
        palette: list[int],
        segs: int = 32,
        is_main: bool = False,
        flange_every: int = 7,
        n_bolts: int = 16,
    ) -> None:
        dx, dy, dz = xb - xa, yb - ya, zb - za
        total = math.sqrt(dx * dx + dy * dy + dz * dz)
        if total < 0.05:
            return
        ux, uy, uz = dx / total, dy / total, dz / total
        if abs(uz) < 0.9:
            vx, vy, vz = -uy, ux, 0.0
        else:
            vx, vy, vz = 1.0, 0.0, 0.0
        vn = math.hypot(vx, math.hypot(vy, vz))
        vx, vy, vz = vx / vn, vy / vn, vz / vn
        wx = uy * vz - uz * vy
        wy = uz * vx - ux * vz
        wz = ux * vy - uy * vx

        n_drums = max(1, int(round(total / drum_len)))
        dl = total / n_drums
        pipe_rng = Random(int(round((xa + 200.0) * 31 + za * 19 + rad * 100)))
        cur_tone = pipe_rng.randrange(len(palette))
        hold_left = pipe_rng.randint(1, 3)

        for i in range(n_drums):
            s0 = i * dl
            s1 = (i + 1) * dl
            p0 = (xa + ux * s0, ya + uy * s0, za + uz * s0)
            p1 = (xa + ux * s1, ya + uy * s1, za + uz * s1)
            if hold_left <= 0:
                cur_tone = (cur_tone + pipe_rng.choice((1, 2, len(palette) - 1))) % len(palette)
                hold_left = pipe_rng.randint(1, 3)
            hold_left -= 1
            r_eff = rad + (0.0035 if (not is_main and i % 3 == 1) else 0.0)
            root.cylinder(p0, p1, r_eff, palette[cur_tone], segments=segs)

            # Longitudinal sheet-metal lock-seam rib along each rolled insulation drum (6 mm proud)
            if abs(uz) < 0.3 and s1 - s0 > 0.35:
                ang_seam = (-0.55 if i % 2 == 0 else -0.85) * math.pi * 0.5
                cs, ss = math.cos(ang_seam), math.sin(ang_seam)
                ox = (vx * cs + wx * ss) * (r_eff + 0.003)
                oy = (vy * cs + wy * ss) * (r_eff + 0.003)
                oz = (vz * cs + wz * ss) * (r_eff + 0.003)
                root.beam(
                    (p0[0] + ox + ux * 0.03, p0[1] + oy + uy * 0.03, p0[2] + oz + uz * 0.03),
                    (p1[0] + ox - ux * 0.03, p1[1] + oy - uy * 0.03, p1[2] + oz - uz * 0.03),
                    0.016,
                    0.006,
                    pipe_seam_strap,
                )

            if i > 0:
                cx_j, cy_j, cz_j = p0
                if i % flange_every == 0:
                    add_bolted_flange(cx_j, cy_j, cz_j, ux, uy, uz, rad, n_bolts, segs=min(28, segs))
                else:
                    # 6 mm flush lapped circumferential lock-seam strap + bottom tension buckle clip
                    ps_a = (cx_j - ux * 0.018, cy_j - uy * 0.018, cz_j - uz * 0.018)
                    ps_b = (cx_j + ux * 0.018, cy_j + uy * 0.018, cz_j + uz * 0.018)
                    root.cylinder(ps_a, ps_b, r_eff + 0.006, pipe_seam_strap, segments=segs)
                    if is_main and abs(uz) < 0.2:
                        # Tension buckle ears & clamping screw on lower-south belly
                        bk_ang = -0.68 * math.pi
                        bx = cx_j + (vx * math.cos(bk_ang) + wx * math.sin(bk_ang)) * (r_eff + 0.012)
                        by = cy_j + (vy * math.cos(bk_ang) + wy * math.sin(bk_ang)) * (r_eff + 0.012)
                        bz = cz_j + (vz * math.cos(bk_ang) + wz * math.sin(bk_ang)) * (r_eff + 0.012)
                        root.box((bx, by, bz), (0.048, 0.022, 0.022), bolt_steel)
                    elif not is_main and pipe_rng.random() < 0.42:
                        bw = pipe_rng.uniform(0.12, 0.28)
                        pb_a = (xa + ux * max(0.0, s0 - bw * 0.4), ya + uy * max(0.0, s0 - bw * 0.4), za + uz * max(0.0, s0 - bw * 0.4))
                        pb_b = (xa + ux * min(total, s0 + bw * 0.6), ya + uy * min(total, s0 + bw * 0.6), za + uz * min(total, s0 + bw * 0.6))
                        root.cylinder(pb_a, pb_b, r_eff + 0.0025, rust_deep if pipe_rng.random() < 0.5 else mid_pipe_tones[2], segments=segs)

    # West 90° 5-gore lobster-back mitered elbow at lx = -12.5 turning North (+Y) into factory wall (step_14_r1!)
    elb_r = 1.65
    elb_cx, elb_cy = -12.5 + elb_r, big_y + elb_r  # (-10.85, 5.70)
    n_gores = 5
    prev_ep = (elb_cx, big_y, big_z)
    add_bolted_flange(elb_cx + 0.08, big_y, big_z, 1.0, 0.0, 0.0, big_r, 16, segs=28)
    for gi in range(1, n_gores + 1):
        th = 0.5 * math.pi * (gi / n_gores)
        cur_ep = (elb_cx - math.sin(th) * elb_r, elb_cy - math.cos(th) * elb_r, big_z)
        root.cylinder(prev_ep, cur_ep, big_r, pipe_jackets[gi % len(pipe_jackets)], segments=32)
        # Angled lapped gore seam ring
        g_dx, g_dy = cur_ep[0] - prev_ep[0], cur_ep[1] - prev_ep[1]
        gl = math.hypot(g_dx, g_dy)
        if gl > 1e-3:
            root.cylinder(
                (cur_ep[0] - g_dx / gl * 0.02, cur_ep[1] - g_dy / gl * 0.02, big_z),
                (cur_ep[0] + g_dx / gl * 0.02, cur_ep[1] + g_dy / gl * 0.02, big_z),
                big_r + 0.007,
                pipe_seam_strap,
                segments=32,
            )
        prev_ep = cur_ep
    # North branch leg from elbow tangent (-12.5, 5.70) into north brick factory wall (ly = 8.78) + wall sleeve flange
    build_jacketed_pipe_run(-12.5, elb_cy, big_z, -12.5, 8.76, big_z, big_r, 1.02, pipe_jackets, segs=32, is_main=True, flange_every=3, n_bolts=16)
    add_bolted_flange(-12.5, 8.72, big_z, 0.0, 1.0, 0.0, big_r + 0.04, 16, segs=28)
    # Companion galvanized upper tracer pipe turning 90° into factory wall right above main elbow (step_14_r1!)
    tr_z = big_z + big_r + 0.16
    root.cylinder((-10.85, big_y - 0.08, tr_z), (4.75, big_y - 0.08, tr_z), 0.085, galv_shiny, segments=16)
    prev_tp = (-10.85, big_y - 0.08, tr_z)
    for gi in range(1, 5):
        th = 0.5 * math.pi * (gi / 4.0)
        cur_tp = (-10.85 - math.sin(th) * 1.65, (big_y - 0.08 + 1.65) - math.cos(th) * 1.65, tr_z)
        root.cylinder(prev_tp, cur_tp, 0.085, galv_shiny, segments=16)
        prev_tp = cur_tp
    root.cylinder((-12.50, big_y + 1.57, tr_z), (-12.50, 8.78, tr_z), 0.085, galv_shiny, segments=16)

    # Main straight E-W steam pipeline: lx = -10.85 .. 84.0 (32-seg drums at 1.15 m pitch!)
    build_jacketed_pipe_run(-10.85, big_y, big_z, 84.0, big_y, big_z, big_r, 1.15, pipe_jackets, segs=32, is_main=True, flange_every=7, n_bolts=16)
    # East U-expansion loop (lx = 84.0 .. 92.0, stepping north to ly = +6.85) + post-loop run to lx = 118.0
    loop_y = 6.85
    build_jacketed_pipe_run(84.0, big_y - 0.12, big_z, 84.0, loop_y + 0.12, big_z, big_r * 0.96, 1.15, pipe_jackets, segs=26, is_main=True, flange_every=3, n_bolts=16)
    build_jacketed_pipe_run(83.88, loop_y, big_z, 92.12, loop_y, big_z, big_r, 1.15, pipe_jackets, segs=26, is_main=True, flange_every=4, n_bolts=16)
    build_jacketed_pipe_run(92.0, loop_y + 0.12, big_z, 92.0, big_y - 0.12, big_z, big_r * 0.96, 1.15, pipe_jackets, segs=26, is_main=True, flange_every=3, n_bolts=16)
    for ex, ey in ((84.0, big_y), (84.0, loop_y), (92.0, loop_y), (92.0, big_y)):
        root.cylinder((ex - 0.54, ey, big_z), (ex + 0.54, ey, big_z), big_r + 0.015, pipe_seam_strap, segments=24)
    build_jacketed_pipe_run(92.0, big_y, big_z, 118.0, big_y, big_z, big_r, 1.25, pipe_jackets, segs=26, is_main=True, flange_every=7, n_bolts=16)

    # 6 Heavy Battered 4-Leg Angle-Steel X-Braced Lattice Trestle Towers
    # Note Trestle #2 placed at lx = 28.30 so east leg (28.76) stays cleanly west of BAZAAR pavilion (29.10)!
    tower_stations = (-10.60, 4.75, 28.30, 52.50, 76.50, 102.00)
    rust_cycle = (rust_ochre, rust_oxide, rust_deep)
    for t_idx, tx in enumerate(tower_stations):
        is_t1 = t_idx == 1
        is_t2 = t_idx == 2
        ty = 4.20 if is_t1 else big_y
        if is_t1:
            z_base = 0.550  # rests on Trestle #1 3D stepped grey-blue brick pier
        elif t_idx == 0:
            build_grey_brick_pedestal(tx - 0.62, tx + 0.62, 3.45, 4.74, 0.0, 0.38)
            bevel_tile(tx - 0.66, tx + 0.66, 3.42, 4.78, 0.38, 0.44, 0.008, conc_coping)
            z_base = 0.440
        else:
            # Full 3D grey-blue brick pedestal strictly north of curb (ly >= 3.44)
            build_grey_brick_pedestal(tx - 0.60, tx + 0.60, 3.46, 4.72, 0.0, 0.38)
            bevel_tile(tx - 0.65, tx + 0.65, 3.43, 4.76, 0.38, 0.445, 0.008, conc_coping)
            z_base = 0.445

        z_cap = big_z - big_r - 0.035  # 7.025 m
        dx_lo = 0.46 if is_t2 else 0.52
        dy_lo = 0.52
        dx_hi = 0.38 if is_t2 else 0.42
        dy_hi = 0.46

        def leg_pos(sx: int, sy: int, frac: float) -> tuple[float, float, float]:
            hx = dx_lo + (dx_hi - dx_lo) * frac
            hy = dy_lo + (dy_hi - dy_lo) * frac
            return (tx + sx * hx, ty + sy * hy, z_base + (z_cap - z_base) * frac)

        n_panels = 6
        for sx in (-1, 1):
            for sy in (-1, 1):
                pb0 = leg_pos(sx, sy, 0.0)
                # 4-bolt steel anchor base shoe + vertical stiffener ribs
                bevel_tile(pb0[0] - 0.13, pb0[0] + 0.13, pb0[1] - 0.13, pb0[1] + 0.13, z_base, z_base + 0.026, 0.004, flange_dark)
                box_xy(pb0[0] - 0.11, pb0[0] + 0.11, pb0[1] - 0.012, pb0[1] + 0.012, z_base + 0.026, z_base + 0.13, rust_deep)
                box_xy(pb0[0] - 0.012, pb0[0] + 0.012, pb0[1] - 0.11, pb0[1] + 0.11, z_base + 0.026, z_base + 0.13, rust_deep)
                for abx in (-0.085, 0.085):
                    for aby in (-0.085, 0.085):
                        root.cylinder((pb0[0] + abx, pb0[1] + aby, z_base + 0.026), (pb0[0] + abx, pb0[1] + aby, z_base + 0.052), 0.012, bolt_steel, segments=6)

                # Battered L-angle steel corner leg (2 perpendicular flange blades!)
                for pk in range(n_panels):
                    pa = leg_pos(sx, sy, pk / n_panels)
                    pb = leg_pos(sx, sy, (pk + 1) / n_panels)
                    m_leg = rust_cycle[(pk + sx + sy + t_idx) % 3]
                    root.beam(
                        (pa[0] + sx * 0.048, pa[1], pa[2]),
                        (pb[0] + sx * 0.048, pb[1], pb[2]),
                        0.024,
                        0.135,
                        m_leg,
                    )
                    root.beam(
                        (pa[0], pa[1] + sy * 0.048, pa[2]),
                        (pb[0], pb[1] + sy * 0.048, pb[2]),
                        0.135,
                        0.024,
                        m_leg,
                    )
                    # Foreground Trestle #1 peeled grey-green primer & bright ochre rust patina (ART_01_facade!)
                    if is_t1 and pk < 5:
                        for sub_k, p_mat in enumerate((peeled_primer, rust_bright, peeled_primer)):
                            if (pk + sub_k + sx + sy) % 2 == 0:
                                qa = leg_pos(sx, sy, (pk + 0.08 + sub_k * 0.28) / n_panels)
                                qb = leg_pos(sx, sy, (pk + 0.29 + sub_k * 0.28) / n_panels)
                                root.beam(
                                    (qa[0] + sx * 0.054, qa[1] + sy * 0.054, qa[2]),
                                    (qb[0] + sx * 0.054, qb[1] + sy * 0.054, qb[2]),
                                    0.125,
                                    0.125,
                                    p_mat,
                                )

        # 6 tiers of horizontal angle battens, 4-face diagonal X-bracing & bolted nodal gusset plates!
        for pk in range(n_panels):
            f0, f1 = pk / n_panels, (pk + 1) / n_panels
            c00_a, c10_a, c11_a, c01_a = leg_pos(-1, -1, f0), leg_pos(1, -1, f0), leg_pos(1, 1, f0), leg_pos(-1, 1, f0)
            c00_b, c10_b, c11_b, c01_b = leg_pos(-1, -1, f1), leg_pos(1, -1, f1), leg_pos(1, 1, f1), leg_pos(-1, 1, f1)
            mb = rust_cycle[(pk + t_idx + 1) % 3]
            for qa, qb in ((c00_b, c10_b), (c10_b, c11_b), (c11_b, c01_b), (c01_b, c00_b)):
                root.beam(qa, qb, 0.064, 0.058, rust_deep)
            for a0, b0, a1, b1 in (
                (c00_a, c10_a, c00_b, c10_b),
                (c11_a, c01_a, c11_b, c01_b),
                (c10_a, c11_a, c10_b, c11_b),
                (c01_a, c00_a, c01_b, c00_b),
            ):
                root.beam(a0, b1, 0.048, 0.042, mb)
                root.beam(b0, a1, 0.048, 0.042, rust_oxide)
                # Center X-crossover gusset diamond + bolt head
                mx_p = (a0[0] + b1[0]) * 0.5
                my_p = (a0[1] + b1[1]) * 0.5
                mz_p = (a0[2] + b1[2]) * 0.5
                root.box((mx_p, my_p, mz_p), (0.11, 0.11, 0.11), flange_dark)
                if t_idx <= 3:
                    root.cylinder((mx_p - 0.062, my_p - 0.062, mz_p), (mx_p + 0.062, my_p + 0.062, mz_p), 0.011, bolt_steel, segments=6)

            # Corner nodal gusset plates + 3D hex bolts on Trestles #1..#3
            if t_idx <= 3:
                for cn in (c00_b, c10_b, c11_b, c01_b):
                    box_xy(cn[0] - 0.11, cn[0] + 0.11, cn[1] - 0.016, cn[1] + 0.016, cn[2] - 0.10, cn[2] + 0.08, flange_dark)
                    box_xy(cn[0] - 0.016, cn[0] + 0.016, cn[1] - 0.11, cn[1] + 0.11, cn[2] - 0.10, cn[2] + 0.08, flange_dark)
                    for bz_o in (-0.05, 0.03):
                        root.cylinder((cn[0] - 0.05, cn[1] - 0.025, cn[2] + bz_o), (cn[0] - 0.05, cn[1] + 0.025, cn[2] + bz_o), 0.009, bolt_steel, segments=6)

        # Crosshead I-beam cap girder + curved steel saddle cradle + twin U-strap tie-bands & bolted ears
        box_xy(tx - 0.52, tx + 0.52, big_y - 0.70, big_y + 0.70, z_cap - 0.11, z_cap - 0.085, flange_dark)
        box_xy(tx - 0.52, tx + 0.52, big_y - 0.70, big_y + 0.70, z_cap + 0.025, z_cap + 0.050, flange_dark)
        box_xy(tx - 0.36, tx + 0.36, big_y - 0.66, big_y + 0.66, z_cap - 0.085, z_cap + 0.025, rust_deep)
        # Saddle cheek webs + upper U-strap clamp bands with bolted tension ears
        for x_sad in (tx - 0.24, tx + 0.24):
            for ang_i in range(-5, 5):
                a_0 = math.radians(-90 + ang_i * 15)
                a_1 = math.radians(-90 + (ang_i + 1) * 15)
                y_s0, z_s0 = big_y + math.cos(a_0) * (big_r + 0.024), big_z + math.sin(a_0) * (big_r + 0.024)
                y_s1, z_s1 = big_y + math.cos(a_1) * (big_r + 0.024), big_z + math.sin(a_1) * (big_r + 0.024)
                root.beam((x_sad, y_s0, z_s0), (x_sad, y_s1, z_s1), 0.075, 0.042, flange_dark)
            # Upper U-strap tie band wrapping top half of main steam pipe
            for ang_u in range(-5, 5):
                u_0 = math.radians(90 + ang_u * 17)
                u_1 = math.radians(90 + (ang_u + 1) * 17)
                yu0, zu0 = big_y + math.cos(u_0) * (big_r + 0.016), big_z + math.sin(u_0) * (big_r + 0.016)
                yu1, zu1 = big_y + math.cos(u_1) * (big_r + 0.016), big_z + math.sin(u_1) * (big_r + 0.016)
                root.beam((x_sad, yu0, zu0), (x_sad, yu1, zu1), 0.048, 0.014, bolt_steel)
            for sy_ear in (-1, 1):
                ye = big_y + sy_ear * (big_r + 0.065)
                box_xy(x_sad - 0.045, x_sad + 0.045, ye - 0.035, ye + 0.035, big_z - 0.08, big_z - 0.04, flange_dark)
                root.cylinder((x_sad, ye, big_z - 0.12), (x_sad, ye, big_z + 0.02), 0.012, bolt_steel, segments=6)

        # Trestle #2 (lx = 28.30): Vertical NU.D fashion exhibition poster frame + upper CCTV camera (step_10_f1!)
        if is_t2:
            # Angled -63° (-0.35*pi) facing WSW toward both Main & Offset cameras!
            p_yaw = -0.35 * math.pi
            p_scope = root.child((tx - 0.44, ty - 0.42, 1.98), delta_yaw=p_yaw)
            p_scope.box((0.0, 0.025, 0.0), (0.86, 0.045, 1.84), flange_dark)
            p_scope.box((0.0, -0.004, 0.0), (0.80, 0.018, 1.78), poster_white)
            # Editorial fashion poster blocks (crimson lower-right band, dark portrait silhouette, 3D NU.D header)
            p_scope.box((0.18, -0.014, -0.36), (0.40, 0.008, 0.98), poster_red)
            p_scope.box((-0.18, -0.014, 0.04), (0.28, 0.008, 1.24), poster_ink)
            p_scope.box((-0.18, -0.018, 0.56), (0.14, 0.010, 0.18), poster_white)
            p_scope.box((0.16, -0.018, 0.42), (0.42, 0.010, 0.04), poster_red)
            p_scope.text_3d("NU.D", (-0.02, -0.020, 0.24), 0.18, poster_red, local_yaw=0.0, max_width=0.66, bold=True, depth=0.018)
            p_scope.text_3d("DESIGN", (0.04, -0.020, 0.04), 0.09, poster_white, local_yaw=0.0, max_width=0.62, bold=True, depth=0.014)
            # Clamp brackets tying poster frame back to Trestle #2 west-south leg
            for cz_b in (-0.72, 0.0, 0.72):
                p_scope.box((0.20, 0.14, cz_b), (0.52, 0.22, 0.045), flange_dark)
            # White CCTV security camera + sunshield on angled bracket near top of Trestle #2 (step_10_f1!)
            cam_s = root.child((tx - 0.36, ty - 0.48, 6.42), delta_yaw=-0.30 * math.pi)
            cam_s.beam((0.18, 0.22, 0.10), (0.0, 0.0, 0.0), 0.036, 0.036, silver_rack)
            cam_s.box((0.0, -0.06, 0.0), (0.15, 0.32, 0.13), cctv_white)
            cam_s.box((0.0, -0.08, 0.072), (0.17, 0.36, 0.022), cctv_white)
            cam_s.cylinder((0.0, -0.22, -0.01), (0.0, -0.25, -0.01), 0.045, poster_ink, segments=12)

    # -------------------------------------------------------------------------
    # 6. SIGNATURE SYSTEM B: MID-LEVEL 4-PIPE RACK (ly = +5.85), INVERTED-U
    #    EXPANSION LOOP OVER BAZAAR (lx=27.65..36.05, step_10_f1!), 12-BOLT
    #    FLANGES, GAUGES, 16-CHORD VALVES, H-PORTALS & PALE-GREY X-STANCHIONS
    # -------------------------------------------------------------------------
    mid_y = 5.85

    # Layer 1 (Top): Shiny galvanized steel tracer pipe Z = 4.82, r = 0.075 (steps up to Z = 5.76 over BAZAAR!)
    root.cylinder((4.50, 5.78, 4.82), (27.60, 5.78, 4.82), 0.075, galv_shiny, segments=18)
    root.cylinder((27.60, 5.78, 4.80), (27.60, 5.78, 5.76), 0.075, galv_shiny, segments=16)
    root.cylinder((27.55, 5.78, 5.76), (35.80, 5.78, 5.76), 0.075, galv_shiny, segments=18)
    root.cylinder((35.75, 5.78, 5.76), (35.75, 5.78, 4.80), 0.075, galv_shiny, segments=16)
    root.cylinder((35.75, 5.78, 4.82), (105.0, 5.78, 4.82), 0.075, galv_shiny, segments=18)
    for gx in (8.5, 14.8, 21.2, 27.45, 35.9, 42.5, 49.0, 56.0, 64.0, 73.2, 82.0, 94.0):
        gz = 5.76 if 27.6 < gx < 35.8 else 4.82
        add_bolted_flange(gx, 5.78, gz, 1.0, 0.0, 0.0, 0.075, 8, segs=16)

    # Layer 2 (Upper-Mid): Mottled-rust/sheet-metal steam pipe Z = 4.25, r = 0.24
    # Features the INVERTED-U RECTANGULAR EXPANSION LOOP over BAZAAR roof (lx = 27.65..35.75, Z = 4.25 -> 5.45 -> 4.25)
    # PLUS the cantilevered south-projecting rectangular U-loop (ly = 5.88 -> 4.38 -> 5.88 at Z = 5.45, step_10_f1!)
    build_jacketed_pipe_run(4.50, mid_y, 4.25, 27.65, mid_y, 4.25, 0.24, 1.15, mid_pipe_tones, segs=24, flange_every=5, n_bolts=12)
    # West riser of inverted-U loop (lx = 27.65, Z = 4.25 -> 5.45)
    build_jacketed_pipe_run(27.65, mid_y, 4.20, 27.65, mid_y, 5.48, 0.22, 0.64, mid_pipe_tones, segs=22, flange_every=2, n_bolts=12)
    # Overhead bridge across BAZAAR roof + south-projecting horizontal U-expansion loop (step_10_f1 upper-left!)
    build_jacketed_pipe_run(27.60, mid_y, 5.45, 30.25, mid_y, 5.45, 0.22, 0.90, mid_pipe_tones, segs=22, flange_every=3, n_bolts=12)
    build_jacketed_pipe_run(30.20, mid_y + 0.06, 5.45, 30.20, 4.38, 5.45, 0.18, 0.75, pipe_jackets, segs=22, flange_every=2, n_bolts=10)
    build_jacketed_pipe_run(30.14, 4.38, 5.45, 34.36, 4.38, 5.45, 0.18, 0.86, pipe_jackets, segs=22, flange_every=3, n_bolts=10)
    build_jacketed_pipe_run(34.30, 4.38, 5.45, 34.30, mid_y + 0.06, 5.45, 0.18, 0.75, pipe_jackets, segs=22, flange_every=2, n_bolts=10)
    build_jacketed_pipe_run(34.25, mid_y, 5.45, 35.80, mid_y, 5.45, 0.22, 0.78, mid_pipe_tones, segs=22, flange_every=3, n_bolts=12)
    # Hanger rods suspending the south-projecting U-loop from the giant Z=7.55 overhead main!
    for hx_u in (30.6, 33.9):
        root.cylinder((hx_u, 4.38, 5.45), (hx_u, 4.18, 7.10), 0.022, rust_deep, segments=8)
        root.cylinder((hx_u - 0.06, 4.38, 5.45), (hx_u + 0.06, 4.38, 5.45), 0.205, flange_dark, segments=18)
    # East drop leg of inverted-U loop (lx = 35.75 — centered inside landmark's [35.15, 36.35] gap!) + continuation
    build_jacketed_pipe_run(35.75, mid_y, 5.48, 35.75, mid_y, 4.20, 0.22, 0.64, mid_pipe_tones, segs=22, flange_every=2, n_bolts=12)
    build_jacketed_pipe_run(35.75, mid_y + 0.04, 4.25, 105.0, mid_y + 0.04, 4.25, 0.24, 1.20, mid_pipe_tones, segs=24, flange_every=5, n_bolts=12)

    # Layer 3 (Middle): Rusted condensate pipe Z = 3.45, r = 0.20 (100% clear of doorways & BAZAAR!)
    build_jacketed_pipe_run(4.50, mid_y + 0.05, 3.45, 14.95, mid_y + 0.05, 3.45, 0.20, 1.12, mid_pipe_tones, segs=22, flange_every=4, n_bolts=12)
    build_jacketed_pipe_run(14.95, mid_y + 0.03, 3.38, 14.95, mid_y + 0.03, 4.26, 0.17, 0.45, mid_pipe_tones, segs=18, flange_every=2, n_bolts=10)
    build_jacketed_pipe_run(35.75, mid_y + 0.05, 4.26, 35.75, mid_y + 0.05, 3.38, 0.17, 0.45, mid_pipe_tones, segs=18, flange_every=2, n_bolts=10)
    build_jacketed_pipe_run(35.75, mid_y + 0.06, 3.45, 104.0, mid_y + 0.06, 3.45, 0.20, 1.18, mid_pipe_tones, segs=22, flange_every=5, n_bolts=12)

    # Layer 4 (Lower): Heavy weathered grey/rust pipe Z = 2.55, r = 0.25 (ART_02_closeup bottom tier)
    # Kept at ly = 5.92 (clear north of BAZAAR east wing) and steps up to Z=3.94 over doorway lx=43.85!
    build_jacketed_pipe_run(35.75, mid_y + 0.07, 2.55, 41.10, mid_y + 0.07, 2.55, 0.25, 1.08, mid_pipe_tones[::-1], segs=24, flange_every=3, n_bolts=12)
    build_jacketed_pipe_run(41.10, mid_y + 0.04, 2.46, 41.10, mid_y + 0.04, 3.96, 0.21, 0.75, mid_pipe_tones, segs=20, flange_every=2, n_bolts=12)
    build_jacketed_pipe_run(41.05, mid_y + 0.04, 3.94, 46.45, mid_y + 0.04, 3.94, 0.21, 1.08, mid_pipe_tones, segs=20, flange_every=3, n_bolts=12)
    build_jacketed_pipe_run(46.40, mid_y + 0.04, 3.96, 46.40, mid_y + 0.04, 2.46, 0.21, 0.75, mid_pipe_tones, segs=20, flange_every=2, n_bolts=12)
    build_jacketed_pipe_run(46.40, mid_y - 0.02, 2.55, 88.00, mid_y - 0.02, 2.55, 0.26, 1.18, mid_pipe_tones[::-1], segs=24, flange_every=5, n_bolts=12)

    # Type 1 Supports: Dark Riveted H-Beam Portal Frames (staggered 100% clear of all doorways & BAZAAR [29.22..35.15] + [36.35..39.85]!)
    h_portal_xs = (8.50, 14.80, 27.45, 40.95, 53.50, 66.50, 80.00, 94.00)
    for hx in h_portal_xs:
        on_plat = hx < 15.5
        z0 = 0.720 if on_plat else 0.285
        if not on_plat:
            for fy in (5.20, 6.50):
                bevel_tile(hx - 0.22, hx + 0.22, fy - 0.22, fy + 0.22, 0.140, 0.285, 0.008, conc_coping)
        for fy in (5.20, 6.50):
            bevel_tile(hx - 0.15, hx + 0.15, fy - 0.14, fy + 0.14, z0, z0 + 0.024, 0.004, flange_dark)
            for abx in (-0.105, 0.105):
                for aby in (-0.10, 0.10):
                    root.cylinder((hx + abx, fy + aby, z0 + 0.024), (hx + abx, fy + aby, z0 + 0.046), 0.010, bolt_steel, segments=6)
            box_xy(hx - 0.095, hx + 0.095, fy - 0.088, fy - 0.064, z0 + 0.024, 5.08, rust_deep)
            box_xy(hx - 0.095, hx + 0.095, fy + 0.064, fy + 0.088, z0 + 0.024, 5.08, rust_deep)
            box_xy(hx - 0.018, hx + 0.018, fy - 0.064, fy + 0.064, z0 + 0.024, 5.08, rust_oxide)

        tiers = [(4.00, 0.24), (4.73, 0.08), (5.04, 0.0)]
        if hx < 15.1 or hx > 36.0:
            tiers.append((3.24, 0.20))
        if 36.0 < hx < 88.5 and not (41.0 < hx < 46.5):
            tiers.append((2.28, 0.26))
        for tz, p_rad in tiers:
            box_xy(hx - 0.085, hx + 0.085, 5.12, 6.58, tz - 0.065, tz + 0.015, rust_deep)
            # Bolted knee gusset brackets at front & rear columns
            for fy_g, s_dir in ((5.28, 1.0), (6.42, -1.0)):
                box_xy(hx - 0.014, hx + 0.014, fy_g, fy_g + s_dir * 0.18, tz - 0.20, tz - 0.06, flange_dark)
                root.cylinder((hx - 0.03, fy_g + s_dir * 0.07, tz - 0.12), (hx + 0.03, fy_g + s_dir * 0.07, tz - 0.12), 0.009, bolt_steel, segments=6)
            # U-bolt pipe saddle shoe atop cross-bearer
            if p_rad > 0.12:
                py_s = 5.74 if p_rad < 0.10 else mid_y
                box_xy(hx - 0.095, hx + 0.095, py_s - p_rad * 0.72, py_s + p_rad * 0.72, tz + 0.015, tz + 0.048, flange_dark)
                for ang_u in range(-3, 3):
                    a0 = math.radians(90 + ang_u * 26)
                    a1 = math.radians(90 + (ang_u + 1) * 26)
                    cz_p = tz + 0.015 + p_rad
                    root.beam(
                        (hx, py_s + math.cos(a0) * (p_rad + 0.012), cz_p + math.sin(a0) * (p_rad + 0.012)),
                        (hx, py_s + math.cos(a1) * (p_rad + 0.012), cz_p + math.sin(a1) * (p_rad + 0.012)),
                        0.022,
                        0.014,
                        bolt_steel,
                    )
        # Top outrigger tie-beam anchoring portal frame into factory pilaster wall (ly = 8.78)
        box_xy(hx - 0.068, hx + 0.068, 6.50, 8.78, 4.94, 5.06, rust_oxide)
        box_xy(hx - 0.16, hx + 0.16, 8.73, 8.78, 4.86, 5.14, flange_dark)

    # Type 2 Supports: Slender Pale-Grey 4-Angle X-Laced Lattice Sub-Stanchions (ART_02_closeup hero!)
    # Placed at lx = 11.80, 35.46 (inside [35.15, 36.35] gap, clear of 35.75 riser!), 40.25, 47.30, 60.00, 73.20
    truss_xs = (11.80, 35.46, 40.25, 47.30, 60.00, 73.20)
    for lx_t in truss_xs:
        on_plat = lx_t < 15.5
        z0 = 0.720 if on_plat else 0.305
        if not on_plat:
            bevel_tile(lx_t - 0.23, lx_t + 0.23, 4.95, 5.41, 0.140, 0.305, 0.008, conc_coping)
            bevel_tile(lx_t - 0.21, lx_t + 0.21, 6.30, 6.72, 0.140, 0.305, 0.008, conc_coping)

        fy_c = 5.18
        bevel_tile(lx_t - 0.16, lx_t + 0.16, fy_c - 0.16, fy_c + 0.16, z0, z0 + 0.020, 0.004, flange_dark)
        # 4 real L-angle steel legs (2 blades per corner!)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx_l, cy_l = lx_t + sx * 0.112, fy_c + sy * 0.112
                box_xy(cx_l - 0.018, cx_l + 0.018, cy_l - sy * 0.004, cy_l + sy * 0.008, z0 + 0.020, 4.96, pale_truss)
                box_xy(cx_l - sx * 0.004, cx_l + sx * 0.008, cy_l - 0.018, cy_l + 0.018, z0 + 0.020, 4.96, pale_truss)
        z_cur = z0 + 0.04
        while z_cur + 0.36 <= 4.92:
            zn = z_cur + 0.36
            for y_f in (fy_c - 0.112, fy_c + 0.112):
                root.beam((lx_t - 0.112, y_f, z_cur), (lx_t + 0.112, y_f, zn), 0.020, 0.013, pale_truss)
                root.beam((lx_t + 0.112, y_f, z_cur), (lx_t - 0.112, y_f, zn), 0.020, 0.013, pale_truss)
            for x_f in (lx_t - 0.112, lx_t + 0.112):
                root.beam((x_f, fy_c - 0.112, z_cur), (x_f, fy_c + 0.112, zn), 0.020, 0.013, pale_truss)
                root.beam((x_f, fy_c + 0.112, z_cur), (x_f, fy_c - 0.112, zn), 0.020, 0.013, pale_truss)
            box_xy(lx_t - 0.128, lx_t + 0.128, fy_c - 0.128, fy_c + 0.128, zn - 0.012, zn + 0.012, pale_truss)
            z_cur = zn
        # Pale-grey cantilevered top hood/junction bracket box (ART_02_closeup top-center!)
        box_xy(lx_t - 0.23, lx_t + 0.23, fy_c - 0.34, fy_c + 0.18, 4.62, 4.77, pale_truss)
        box_xy(lx_t - 0.25, lx_t + 0.25, fy_c - 0.37, fy_c + 0.20, 4.76, 4.795, flange_dark)

        # Rear dark steel X-laced partner column (ly = 6.50) + connecting cross-bearers
        ry_c = 6.50
        for sx in (-0.10, 0.10):
            for sy in (-0.10, 0.10):
                box_xy(lx_t + sx - 0.020, lx_t + sx + 0.020, ry_c + sy - 0.020, ry_c + sy + 0.020, z0, 4.98, dark_truss)
        z_cur = z0 + 0.05
        while z_cur + 0.42 <= 4.94:
            zn = z_cur + 0.42
            root.beam((lx_t - 0.10, ry_c - 0.10, z_cur), (lx_t + 0.10, ry_c - 0.10, zn), 0.022, 0.015, dark_truss)
            root.beam((lx_t + 0.10, ry_c - 0.10, z_cur), (lx_t - 0.10, ry_c - 0.10, zn), 0.022, 0.015, dark_truss)
            root.beam((lx_t - 0.10, ry_c - 0.10, z_cur), (lx_t - 0.10, ry_c + 0.10, zn), 0.022, 0.015, dark_truss)
            root.beam((lx_t - 0.10, ry_c + 0.10, z_cur), (lx_t - 0.10, ry_c - 0.10, zn), 0.022, 0.015, dark_truss)
            z_cur = zn
        for arm_z in (2.28, 3.24, 4.00, 4.73):
            if arm_z < 2.6 and lx_t < 36.0:
                continue
            box_xy(lx_t - 0.065, lx_t + 0.065, fy_c, ry_c + 0.10, arm_z - 0.055, arm_z + 0.015, dark_truss)

    # 16-Chord Spoked Red Gate-Valve Handwheels + Bolted Bonnets & White-Dial Pressure Gauges!
    def add_valve_wheel(vx: float, vy: float, vz: float) -> None:
        # Bolted tee branch + valve bonnet + rising stem yoke
        root.cylinder((vx, vy + 0.08, vz), (vx, vy - 0.30, vz), 0.062, cast_iron, segments=14)
        add_bolted_flange(vx, vy - 0.12, vz, 0.0, -1.0, 0.0, 0.062, 8, segs=14)
        for sx_y in (-0.045, 0.045):
            root.cylinder((vx + sx_y, vy - 0.28, vz), (vx + sx_y, vy - 0.43, vz), 0.012, flange_dark, segments=8)
        root.cylinder((vx, vy - 0.26, vz), (vx, vy - 0.46, vz), 0.020, galv_shiny, segments=10)
        root.cylinder((vx, vy - 0.44, vz), (vx, vy - 0.48, vz), 0.032, brass_nut, segments=8)
        # 16-chord red spoked handwheel facing -Y (street & Offset camera)
        n_rim = 16
        r_wh = 0.185
        for i in range(n_rim):
            a0 = 2.0 * math.pi * i / n_rim
            a1 = 2.0 * math.pi * (i + 1) / n_rim
            p0 = (vx + math.cos(a0) * r_wh, vy - 0.44, vz + math.sin(a0) * r_wh)
            p1 = (vx + math.cos(a1) * r_wh, vy - 0.44, vz + math.sin(a1) * r_wh)
            root.cylinder(p0, p1, 0.018, valve_red, segments=8)
        for sp_i in range(5):
            sp_a = 2.0 * math.pi * sp_i / 5.0
            root.cylinder(
                (vx, vy - 0.44, vz),
                (vx + math.cos(sp_a) * r_wh, vy - 0.44, vz + math.sin(sp_a) * r_wh),
                0.013,
                valve_red,
                segments=6,
            )

    def add_pressure_gauge(gx: float, gy: float, gz: float) -> None:
        # Pig-tail coiled siphon loop (压力表弯管) + brass cock + white dial face & black needle
        root.cylinder((gx, gy, gz), (gx, gy - 0.14, gz + 0.10), 0.011, galv_shiny, segments=8)
        n_coil = 10
        r_c = 0.048
        prev_c = (gx - r_c, gy - 0.16, gz + 0.16)
        for ci in range(1, n_coil + 1):
            ang = 2.0 * math.pi * ci / n_coil
            cur_c = (gx - math.cos(ang) * r_c, gy - 0.16 - 0.015 * (ci / n_coil), gz + 0.16 + math.sin(ang) * r_c)
            root.cylinder(prev_c, cur_c, 0.009, galv_shiny, segments=6)
            prev_c = cur_c
        root.cylinder((gx - r_c, gy - 0.175, gz + 0.16), (gx - r_c, gy - 0.175, gz + 0.28), 0.011, brass_nut, segments=8)
        # Dial housing facing -Y
        dx_g, dy_g, dz_g = gx - r_c, gy - 0.18, gz + 0.36
        root.cylinder((dx_g, dy_g + 0.025, dz_g), (dx_g, dy_g - 0.022, dz_g), 0.082, flange_dark, segments=18)
        root.cylinder((dx_g, dy_g - 0.018, dz_g), (dx_g, dy_g - 0.026, dz_g), 0.070, gauge_white, segments=18)
        root.beam((dx_g - 0.008, dy_g - 0.029, dz_g - 0.012), (dx_g + 0.042, dy_g - 0.029, dz_g + 0.036), 0.008, 0.005, poster_ink)
        root.beam((dx_g - 0.038, dy_g - 0.028, dz_g + 0.028), (dx_g - 0.015, dy_g - 0.028, dz_g + 0.048), 0.009, 0.004, valve_red)

    for vx, vz in ((10.6, 3.45), (13.6, 4.25), (25.8, 4.25), (40.55, 3.45), (49.6, 2.55), (62.8, 4.25)):
        add_valve_wheel(vx, mid_y - 0.16, vz)
    for gx, gz in ((12.4, 3.60), (22.6, 4.42), (26.6, 4.42), (48.2, 2.74), (58.4, 3.60)):
        add_pressure_gauge(gx, mid_y - 0.14, gz)
