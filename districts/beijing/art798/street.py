"""798 Art Zone — 706 North 1st St & Enjoy Art Museum Forecourt (Wave-2 GTA / R72 1080p64 Craft).

Local coordinate frame (declared by lead):
  origin = (2894.0, 8257.0, 0.0), rotation_deg = 0.0 (+X East, +Y North, +Z Up)
  Safe local bounds: lx in [-168.0, +92.0], ly in [-70.0, +226.0]
  Roadway datum Z = 0.0; sidewalks Z = 0.15; brick forecourt plaza Z = 0.16.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal clamp margin inside lead's safe box [-168, +92] x [-70, +226]
_LX_MIN, _LX_MAX = -167.5, 91.5
_LY_MIN, _LY_MAX = -69.5, 224.0


def build_street(ir, root) -> None:
    rng = Random(798201)
    wear_rng = Random(798202)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"A798_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # -------------------------------------------------------------------------
    # 5-Layer Stratified Asphalt & Road Hardware Palette
    # -------------------------------------------------------------------------
    asphalt_base = mat("AsphaltBase", "#5a5956", rough=0.85, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#4c4c4a", rough=0.79, kind="asphalt")
    asphalt_trench = mat("AsphaltTrench", "#52514e", rough=0.81, kind="asphalt")
    asphalt_dust = mat("AsphaltGutterDust", "#6b6862", rough=0.89, kind="asphalt")
    asphalt_damp = mat("AsphaltDrainDamp", "#3e3d3b", rough=0.74, kind="asphalt")
    asphalt_polish = mat("AsphaltWheelPolish", "#444546", rough=0.63, kind="asphalt")
    asphalt_worn = mat("AsphaltWheelWorn", "#4c4d4e", rough=0.70, kind="asphalt")
    tar_seam = mat("BitumenCrackSeal", "#252524", rough=0.42)
    gutter_conc = mat("GutterConc", "#7b7872", rough=0.82)

    # -------------------------------------------------------------------------
    # 8-Tone Weathered 798 Clay Brick Forecourt & Stone Sidewalk Palette
    # -------------------------------------------------------------------------
    mortar_bed = mat("MortarBedDark", "#3b3531", rough=0.92)
    stone_mortar = mat("StoneMortar", "#464440", rough=0.90)
    brick_tones = [
        mat("PlazaBrick0", "#8b7368", rough=0.83),
        mat("PlazaBrick1", "#7e6c63", rough=0.85),
        mat("PlazaBrick2", "#947d71", rough=0.82),
        mat("PlazaBrick3", "#73655f", rough=0.87),
        mat("PlazaBrick4", "#86756c", rough=0.84),
        mat("PlazaBrick5", "#9b8679", rough=0.81),
        mat("PlazaBrick6", "#6c5f59", rough=0.88),
        mat("PlazaBrick7", "#8f7a6d", rough=0.83),
    ]
    brick_damp = mat("PlazaBrickDamp", "#594e48", rough=0.77)
    brick_header = mat("PlazaBrickHeader", "#6e6059", rough=0.84)
    old_grey_bricks = [
        mat("OldGreyBrick0", "#6d6a65", rough=0.85),
        mat("OldGreyBrick1", "#605d59", rough=0.87),
        mat("OldGreyBrick2", "#78746e", rough=0.84),
    ]
    step_red_bricks = [
        mat("StepRedBrick0", "#8c5845", rough=0.83),
        mat("StepRedBrick1", "#794b3b", rough=0.86),
        mat("StepRedBrick2", "#986450", rough=0.82),
        mat("StepRedBrick3", "#674337", rough=0.88),
        mat("StepRedBrick4", "#835240", rough=0.85),
    ]

    curb_stones = [
        mat("CurbGranite0", "#8c8881", rough=0.75),
        mat("CurbGranite1", "#817d76", rough=0.78),
        mat("CurbGranite2", "#959189", rough=0.74),
        mat("CurbGranite3", "#78746e", rough=0.80),
    ]
    sw_pavers = [
        mat("SidewalkPaver0", "#9a968f", rough=0.78),
        mat("SidewalkPaver1", "#908c85", rough=0.80),
        mat("SidewalkPaver2", "#a39f98", rough=0.77),
        mat("SidewalkPaver3", "#86827c", rough=0.82),
        mat("SidewalkPaver4", "#958f87", rough=0.79),
    ]
    lot_apron = mat("LotApron", "#726f6a", rough=0.86)
    tactile_yellow = mat("TactileYellow", "#d5a332", rough=0.61, kind="paint")
    tactile_yellow_alt = mat("TactileYellowAlt", "#c8962a", rough=0.64, kind="paint")
    paint_white = mat("PaintThermoWhite", "#dcd8cc", rough=0.62, kind="paint")
    paint_worn = mat("PaintThermoWorn", "#bebaaeff"[:7], rough=0.70, kind="paint")

    # Speed bump, 14-chord arched guardrail, manholes & storm drains
    rubber_black = mat("RubberBlack", "#1f1f1e", rough=0.83)
    rubber_yellow = mat("RubberYellow", "#e2ad28", rough=0.57, kind="paint")
    rubber_scuff = mat("RubberYellowScuff", "#b38a28", rough=0.72, kind="paint")
    rail_white = mat("ArchedRailWhite", "#e6e8ea", rough=0.31, metal=0.22, kind="paint")
    rail_collar = mat("ArchedRailCollar", "#cfd4d8", rough=0.36, metal=0.35, kind="metal")
    rail_shoe = mat("ArchedRailShoe", "#494c50", rough=0.52, metal=0.52, kind="metal")
    rail_reflect = mat("RailReflector", "#c93b2b", rough=0.32, metal=0.15, kind="paint")
    cast_iron = mat("CastIron", "#494441", rough=0.58, metal=0.54, kind="metal")
    cast_iron_rib = mat("CastIronRib", "#5b5550", rough=0.52, metal=0.60, kind="metal")
    drain_pit = mat("DrainPit", "#1b1c1d", rough=0.92)
    soil_dark = mat("HedgeSoil", "#3b332c", rough=0.92)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    # Fast 5-face 3D chamfered-crown paver/brick helper (45-deg top arris bevels catch raking 1080p64 sunlight!)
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

    # 3D chamfered granite curbstone helper (road-facing 45-deg top arris bevel + mortar joint gaps)
    def curb_stone_y(x_road: float, x_back: float, y0: float, y1: float, z_bot: float, z_top: float, m: int) -> None:
        # Road is on x_road side; x_back is inner sidewalk side
        cham = 0.026 if z_top > 0.08 else 0.008
        z_sh = z_top - cham
        if x_road > x_back:  # road on +X (e.g. plaza east curb [-3.36, -3.10])
            prof = ((x_back, z_bot), (x_road, z_bot), (x_road, z_sh), (x_road - cham, z_top), (x_back, z_top))
            faces = ((4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9))
        else:  # road on -X (e.g. alley east curb [4.30, 4.54])
            prof = ((x_road, z_bot), (x_back, z_bot), (x_back, z_top), (x_road + cham, z_top), (x_road, z_sh))
            faces = ((4, 3, 2, 1, 0), (5, 6, 7, 8, 9), (0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8), (4, 0, 5, 9))
        pts = [(px, y0, pz) for px, pz in prof] + [(px, y1, pz) for px, pz in prof]
        root.mesh(pts, faces, m)

    def curb_stone_x(x0: float, x1: float, y_road: float, y_back: float, z_bot: float, z_top: float, m: int) -> None:
        cham = 0.026 if z_top > 0.08 else 0.008
        z_sh = z_top - cham
        if y_road < y_back:  # road on -Y (north curb of E-W street, y_road=1.80, y_back=2.06)
            prof = ((y_road, z_bot), (y_back, z_bot), (y_back, z_top), (y_road + cham, z_top), (y_road, z_sh))
            faces = ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 0, 5, 6), (2, 1, 6, 7), (3, 2, 7, 8), (4, 3, 8, 9), (0, 4, 9, 5))
        else:  # road on +Y (south curb of E-W street, y_road=-12.00, y_back=-12.26)
            prof = ((y_back, z_bot), (y_road, z_bot), (y_road, z_sh), (y_road - cham, z_top), (y_back, z_top))
            faces = ((0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 0, 5, 6), (2, 1, 6, 7), (3, 2, 7, 8), (4, 3, 8, 9), (0, 4, 9, 5))
        pts = [(x0, py, pz) for py, pz in prof] + [(x1, py, pz) for py, pz in prof]
        root.mesh(pts, faces, m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS SUB-GRADE SKIRT & INDUSTRIAL LOT APRONS (closes all gaps)
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, mortar_bed)

    box_xy(-167.5, -4.0, 20.0, 223.5, -0.005, 0.142, lot_apron)
    box_xy(-167.5, -34.0, 5.2, 20.0, -0.005, 0.142, lot_apron)
    box_xy(-167.5, -140.0, 1.8, 5.2, -0.005, 0.142, lot_apron)
    box_xy(5.8, 91.5, 4.2, 223.5, -0.005, 0.142, lot_apron)
    box_xy(90.0, 91.5, 1.8, 4.2, -0.005, 0.142, lot_apron)
    box_xy(-167.5, 91.5, -69.5, -16.2, -0.005, 0.142, lot_apron)
    box_xy(-167.5, -140.0, -16.2, -12.0, -0.005, 0.142, lot_apron)
    box_xy(90.0, 91.5, -16.2, -12.0, -0.005, 0.142, lot_apron)

    # -------------------------------------------------------------------------
    # 2. 5-LAYER STRATIFIED ASPHALT PATINA AT Z = 0.0
    # -------------------------------------------------------------------------
    # Layer 1: Coarse aggregate asphalt base
    box_xy(-167.5, 91.5, -12.0, 1.80, -0.045, 0.0, asphalt_base)
    box_xy(-3.10, 4.30, 1.80, 223.5, -0.045, 0.0, asphalt_base)

    # Concrete gutter edge aprons + Layer 4 dusty curb windrow bands
    box_xy(-3.10, -2.83, 1.80, 215.0, 0.0, 0.0015, gutter_conc)
    box_xy(4.03, 4.30, 1.80, 215.0, 0.0, 0.0015, gutter_conc)
    box_xy(-140.0, -3.10, 1.52, 1.80, 0.0, 0.0015, gutter_conc)
    box_xy(4.30, 90.0, 1.52, 1.80, 0.0, 0.0015, gutter_conc)
    box_xy(-140.0, 90.0, -12.0, -11.72, 0.0, 0.0015, gutter_conc)

    box_xy(-2.95, -2.28, 2.0, 135.0, 0.0, 0.0009, asphalt_dust)
    box_xy(3.52, 4.16, 2.0, 135.0, 0.0, 0.0009, asphalt_dust)
    box_xy(-85.0, 65.0, 1.05, 1.62, 0.0, 0.0009, asphalt_dust)
    box_xy(-85.0, 65.0, -11.82, -11.15, 0.0, 0.0009, asphalt_dust)

    # Layer 2: Patched asphalt repair overlays & utility trench cuts with tar border seams
    trench_rects = (
        (-2.45, 0.65, 9.2, 10.65),
        (-0.85, 3.65, 22.4, 24.1),
        (-2.10, 1.40, 39.5, 42.8),
        (0.45, 3.70, 0.1, 1.45),
        (-8.6, -2.2, -3.8, -1.6),
        (2.4, 9.8, -4.6, -2.4),
    )
    for tx0, tx1, ty0, ty1 in trench_rects:
        box_xy(tx0, tx1, ty0, ty1, 0.0, 0.0013, asphalt_trench)
        root.beam((tx0, ty0, 0.0022), (tx1, ty0, 0.0022), 0.026, 0.0014, tar_seam)
        root.beam((tx1, ty0, 0.0022), (tx1, ty1, 0.0022), 0.026, 0.0014, tar_seam)
        root.beam((tx1, ty1, 0.0022), (tx0, ty1, 0.0022), 0.026, 0.0014, tar_seam)
        root.beam((tx0, ty1, 0.0022), (tx0, ty0, 0.0022), 0.026, 0.0014, tar_seam)

    for _ in range(36):
        py = rng.uniform(2.5, 195.0)
        px = rng.uniform(-2.45, 3.35)
        pw = rng.uniform(0.55, 1.95)
        pl = rng.uniform(1.3, 6.4)
        box_xy(max(-2.82, px - pw * 0.5), min(3.98, px + pw * 0.5), py - pl * 0.5, py + pl * 0.5, 0.0, 0.0012, asphalt_patch)
    for _ in range(38):
        px = rng.uniform(-118.0, 80.0)
        py = rng.uniform(-11.1, 1.15)
        pw = rng.uniform(1.6, 7.2)
        pl = rng.uniform(0.65, 2.35)
        box_xy(px - pw * 0.5, px + pw * 0.5, max(-11.65, py - pl * 0.5), min(1.48, py + pl * 0.5), 0.0, 0.0012, asphalt_patch)

    # Layer 3: Multi-segment curved glossy dual wheel-track polish ribbons (rough=0.63 & 0.70, zgc/street.py style!)
    for track_x in (-1.65, -0.15, 0.85, 2.42):
        for y_start, n_seg in ((-1.8, 22), (44.0, 22), (96.0, 20), (148.0, 18)):
            cx = track_x + wear_rng.uniform(-0.05, 0.05)
            verts = []
            for j in range(n_seg):
                taper = min(j, n_seg - 1 - j)
                hw = wear_rng.uniform(0.12, 0.23) if taper > 1 else (0.07 if taper == 1 else 0.02)
                cx = max(-2.72, min(3.92, cx + wear_rng.uniform(-0.032, 0.032)))
                cy = y_start + j * 2.15 + wear_rng.uniform(-0.28, 0.28)
                verts.extend(((cx - hw, cy, 0.0019), (cx + hw, cy, 0.0019)))
            faces = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_seg - 1)]
            mats = [wear_rng.choice((asphalt_polish, asphalt_polish, asphalt_worn)) for _ in range(n_seg - 1)]
            root.mesh(verts, faces, mats)

    # Turning wheel-track sweep from E-W foreground street curving smoothly into N-S narrow alley!
    for r_turn, x_piv, y_piv in ((5.8, 5.2, -3.4), (7.4, 5.2, -3.4), (6.2, -4.6, -3.6), (7.8, -4.6, -3.6)):
        verts = []
        n_arc_w = 15
        for j in range(n_arc_w):
            f = j / (n_arc_w - 1)
            if x_piv > 0:
                ang = math.pi * (0.5 + 0.48 * f)
            else:
                ang = math.pi * (0.5 - 0.48 * f)
            wx = x_piv + math.cos(ang) * r_turn + wear_rng.uniform(-0.02, 0.02)
            wy = y_piv + math.sin(ang) * r_turn + wear_rng.uniform(-0.02, 0.02)
            hw = 0.16 if 1 < j < n_arc_w - 2 else 0.04
            nx_t, ny_t = math.cos(ang), math.sin(ang)
            verts.extend(((wx - nx_t * hw, wy - ny_t * hw, 0.0020), (wx + nx_t * hw, wy + ny_t * hw, 0.0020)))
        faces = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_arc_w - 1)]
        if x_piv < 0:
            faces = [fc[::-1] for fc in faces]
        root.mesh(verts, faces, asphalt_polish)

    for track_y in (-9.8, -8.1, -6.2, -3.9, -2.1, -0.55):
        for x_start, n_seg in ((-98.0, 22), (-36.0, 24), (16.0, 22)):
            cy = track_y + wear_rng.uniform(-0.05, 0.05)
            verts = []
            for j in range(n_seg):
                taper = min(j, n_seg - 1 - j)
                hw = wear_rng.uniform(0.13, 0.24) if taper > 1 else 0.03
                cy = max(-11.45, min(1.35, cy + wear_rng.uniform(-0.03, 0.03)))
                cx = x_start + j * 2.45 + wear_rng.uniform(-0.32, 0.32)
                verts.extend(((cx, cy - hw, 0.0019), (cx, cy + hw, 0.0019)))
            faces = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_seg - 1)]
            mats = [wear_rng.choice((asphalt_polish, asphalt_polish, asphalt_worn)) for _ in range(n_seg - 1)]
            root.mesh(verts, faces, mats)

    # Layer 5: Meandering 3 mm proud glossy bitumen crack-seal snakes
    tar_paths = (
        (-2.35, 1.6, 0.05, 0.52, 24),
        (1.42, 4.2, -0.03, 0.58, 28),
        (-1.95, 13.2, 0.29, 0.03, 17),
        (0.25, 15.0, 0.04, 0.62, 26),
        (-0.75, 27.5, 0.03, 0.72, 25),
        (2.20, 33.0, -0.25, 0.04, 15),
        (3.40, -2.6, 0.48, 0.03, 20),
        (-8.80, -1.5, 0.52, 0.04, 22),
        (-1.60, -4.8, 0.46, -0.03, 20),
        (4.10, -0.8, 0.06, 0.42, 14),
    )
    for px, py, dx, dy, steps in tar_paths:
        for _ in range(steps):
            qx = max(-136.0, min(86.0, px + dx + wear_rng.uniform(-0.048, 0.048)))
            qy = max(-11.55, min(210.0, py + dy + wear_rng.uniform(-0.048, 0.048)))
            root.beam((px, py, 0.0026), (qx, qy, 0.0026), wear_rng.uniform(0.015, 0.033), 0.0022, tar_seam)
            px, py = qx, qy

    # Worn 4 mm proud thermoplastic road markings on E-W 706 North 1st St (N-S 798 alley unmarked per ART_03)
    for k in range(15):
        cx = -128.0 + k * 6.4
        if cx < -36.0:
            box_xy(cx, cx + 3.2, -5.18, -5.03, 0.0, 0.004, paint_white if k % 3 else paint_worn)
    for k in range(12):
        cx = 11.5 + k * 6.5
        if cx + 3.2 < 88.0:
            box_xy(cx, cx + 3.2, -5.18, -5.03, 0.0, 0.004, paint_white if k % 2 == 0 else paint_worn)
    box_xy(-35.2, -34.84, -11.4, -5.3, 0.0, 0.004, paint_white)
    for s_idx in range(9):
        sy = -11.0 + s_idx * 1.38
        box_xy(-32.8, -29.2, sy, sy + 0.58, 0.0, 0.004, paint_white if s_idx % 2 == 0 else paint_worn)
    for ax, dir_sign in ((-41.0, 1.0), (18.5, -1.0)):
        ay = -8.4 if dir_sign > 0 else -2.2
        box_xy(ax - 1.4, ax + 1.4, ay - 0.14, ay + 0.14, 0.0, 0.004, paint_worn)
        tip_x = ax + dir_sign * 2.35
        base_x = ax + dir_sign * 1.35
        pts = [(base_x, ay - 0.44, 0.0041), (tip_x, ay, 0.0041), (base_x, ay + 0.44, 0.0041)]
        if dir_sign < 0:
            pts.reverse()
        root.poly3d(pts, paint_worn)

    # -------------------------------------------------------------------------
    # 3. 32-SEGMENT CONCENTRIC WAFFLE-RIBBED CAST-IRON MANHOLE COVERS
    # -------------------------------------------------------------------------
    def add_detailed_manhole(cx: float, cy: float, z_base: float, radius: float = 0.38, on_asphalt: bool = True) -> None:
        if on_asphalt:
            root.cylinder((cx, cy, z_base), (cx, cy, z_base + 0.003), radius + 0.16, asphalt_damp, segments=32)
            root.cylinder((cx, cy, z_base + 0.001), (cx, cy, z_base + 0.006), radius + 0.065, gutter_conc, segments=32)
        # Outer cast-iron frame ring + dark recessed lid seat
        root.cylinder((cx, cy, z_base + 0.002), (cx, cy, z_base + 0.010), radius + 0.016, cast_iron, segments=32)
        root.cylinder((cx, cy, z_base + 0.004), (cx, cy, z_base + 0.0115), radius - 0.022, drain_pit, segments=32)
        # Main cast-iron cover disc
        z_lid = z_base + 0.0125
        root.cylinder((cx, cy, z_base + 0.006), (cx, cy, z_lid), radius - 0.034, cast_iron, segments=32)
        # 3 concentric raised cast-iron rings + central boss
        for r_ring, h_ring in ((radius - 0.065, 0.0035), (radius - 0.155, 0.0035), (radius - 0.245, 0.0035)):
            if r_ring > 0.06:
                n_rg = 28
                for k in range(n_rg):
                    a0 = 2.0 * math.pi * k / n_rg
                    a1 = 2.0 * math.pi * (k + 1) / n_rg
                    root.beam(
                        (cx + math.cos(a0) * r_ring, cy + math.sin(a0) * r_ring, z_lid + h_ring * 0.5),
                        (cx + math.cos(a1) * r_ring, cy + math.sin(a1) * r_ring, z_lid + h_ring * 0.5),
                        0.016,
                        h_ring,
                        cast_iron_rib,
                    )
        root.cylinder((cx, cy, z_lid), (cx, cy, z_lid + 0.004), 0.055, cast_iron_rib, segments=16)
        # Orthogonal waffle anti-slip ribs clipped cleanly inside lid radius
        r_lim = radius - 0.068
        for off in (-0.21, -0.14, -0.07, 0.0, 0.07, 0.14, 0.21):
            if abs(off) < r_lim - 0.03:
                half_span = math.sqrt(max(0.0, r_lim * r_lim - off * off))
                root.beam((cx - half_span, cy + off, z_lid + 0.002), (cx + half_span, cy + off, z_lid + 0.002), 0.013, 0.003, cast_iron_rib)
                root.beam((cx + off, cy - half_span, z_lid + 0.002), (cx + off, cy + half_span, z_lid + 0.002), 0.013, 0.003, cast_iron_rib)
        # Two dark recessed lifting keyholes
        for side_k in (-1.0, 1.0):
            root.box((cx + side_k * (radius - 0.095), cy, z_lid + 0.002), (0.045, 0.024, 0.004), drain_pit)

    for mx, my in ((2.15, -2.35), (-8.9, -5.4), (0.75, 16.8), (-0.85, 46.5), (1.35, 86.0)):
        add_detailed_manhole(mx, my, 0.0, 0.37, on_asphalt=True)

    # -------------------------------------------------------------------------
    # 4. MOLDED BOLTED BLACK-YELLOW RUBBER SPEED BUMP (ly=7.38, lx in [-2.75, +4.00])
    # -------------------------------------------------------------------------
    bump_y = 7.38
    bump_profile = (
        (-0.20, 0.0),
        (-0.175, 0.016),
        (-0.135, 0.036),
        (-0.085, 0.052),
        (-0.040, 0.060),
        (0.0, 0.063),
        (0.040, 0.060),
        (0.085, 0.052),
        (0.135, 0.036),
        (0.175, 0.016),
        (0.20, 0.0),
    )
    n_prof = len(bump_profile)
    seg_w = 0.25
    x_cursor = -2.60
    seg_idx = 0
    while x_cursor + seg_w <= 3.851:
        xa = x_cursor + 0.0035
        xb = x_cursor + seg_w - 0.0035
        xm = 0.5 * (xa + xb)
        pts = [(xa, bump_y + dy, dz) for dy, dz in bump_profile] + [
            (xb, bump_y + dy, dz) for dy, dz in bump_profile
        ]
        faces = [tuple(reversed(range(n_prof))), tuple(range(n_prof, 2 * n_prof))]
        for i in range(n_prof - 1):
            faces.append((i, i + 1, n_prof + i + 1, n_prof + i))
        faces.append((n_prof - 1, 0, n_prof, 2 * n_prof - 1))
        in_wheel_path = (0.35 <= xm <= 1.15) or (1.95 <= xm <= 2.85)
        if seg_idx % 2 == 1:
            bmat = rubber_scuff if in_wheel_path else rubber_yellow
        else:
            bmat = rubber_black
        root.mesh(pts, faces, bmat)
        # Molded anti-slip crown tread ribs + recessed steel washer & hex anchor bolt heads
        for rx_off in (-0.075, -0.025, 0.025, 0.075):
            root.beam((xm + rx_off, bump_y - 0.11, 0.059), (xm + rx_off, bump_y + 0.11, 0.059), 0.014, 0.005, bmat)
        for by_off in (-0.105, 0.105):
            root.cylinder((xm, bump_y + by_off, 0.044), (xm, bump_y + by_off, 0.052), 0.022, drain_pit, segments=10)
            root.cylinder((xm, bump_y + by_off, 0.046), (xm, bump_y + by_off, 0.054), 0.013, rail_collar, segments=6)
        x_cursor += seg_w
        seg_idx += 1

    for x_inner, x_tip in ((-2.60, -2.75), (3.85, 4.00)):
        pts_in = [(x_inner, bump_y + dy, dz) for dy, dz in bump_profile]
        pts_out = [(x_tip, bump_y + dy * 0.42, dz * 0.18) for dy, dz in bump_profile]
        pts = pts_in + pts_out
        faces = []
        for i in range(n_prof - 1):
            if x_tip > x_inner:
                faces.append((i, i + 1, n_prof + i + 1, n_prof + i))
            else:
                faces.append((i + 1, i, n_prof + i, n_prof + i + 1))
        faces.append(tuple(range(n_prof, 2 * n_prof)) if x_tip > x_inner else tuple(reversed(range(n_prof, 2 * n_prof))))
        root.mesh(pts, faces, rubber_black)

    # -------------------------------------------------------------------------
    # 5. FIRST-18M INDIVIDUAL 3D BEVEL-EDGED CLAY BRICK FORECOURT PLAZA (Z = 0.16)
    #    lx in [-34.0, -3.1], ly in [1.8, 20.0] — ~13,500 individual 3D bricks!
    # -------------------------------------------------------------------------
    # Continuous dark #3b3531 mortar bed substrate (5-7 mm recessed below Z=0.160 brick tops!)
    box_xy(-34.0, -3.10, 1.80, 20.00, -0.02, 0.1535, mortar_bed)

    # Individual 0.50 m chamfered granite curbstones along plaza East edge (lx in [-3.36, -3.10], ly in [1.80, 20.00])
    y_cur = 1.80
    c_idx = 0
    while y_cur < 19.99:
        y_next = min(20.00, y_cur + 0.50)
        cm = curb_stones[c_idx % len(curb_stones)]
        curb_stone_y(-3.10, -3.36, y_cur + 0.003, y_next - 0.003, -0.01, 0.163, cm)
        y_cur = y_next
        c_idx += 1

    # Individual 0.50 m chamfered granite curbstones along plaza South edge (lx in [-34.0, -3.36], ly in [1.80, 2.06])
    x_cur = -34.00
    while x_cur < -3.365:
        x_next = min(-3.36, x_cur + 0.50)
        cm = curb_stones[c_idx % len(curb_stones)]
        z_ct = 0.024 if (-31.61 <= x_cur and x_next <= -28.59) else 0.163
        curb_stone_x(x_cur + 0.003, x_next - 0.003, 1.80, 2.06, -0.01, z_ct, cm)
        x_cur = x_next
        c_idx += 1

    # Barrier-free flush curb ramp at lx in [-31.6, -28.6], ly in [2.06, 3.06] + 3D blistered tactile pad
    ramp_verts = [
        (-31.60, 2.06, 0.024), (-28.60, 2.06, 0.024), (-28.60, 3.06, 0.159), (-31.60, 3.06, 0.159),
        (-31.60, 2.06, 0.000), (-28.60, 2.06, 0.000), (-28.60, 3.06, 0.000), (-31.60, 3.06, 0.000),
    ]
    root.mesh(ramp_verts, [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)], curb_stones[0])

    # Soldier-course 3D bevel header bricks framing East & South plaza borders (directly under arched guardrail!)
    y_b = 2.07
    b_k = 0
    while y_b + 0.118 <= 19.98:
        bm = brick_header if b_k % 3 != 0 else brick_tones[b_k % 8]
        bevel_tile(-3.61, -3.37, y_b + 0.003, y_b + 0.117, 0.1535, 0.161 + rng.uniform(-0.001, 0.001), 0.007, bm)
        y_b += 0.122
        b_k += 1
    x_b = -33.95
    while x_b + 0.118 <= -3.62:
        if not (-31.62 <= x_b <= -28.58):
            bm = brick_header if b_k % 3 != 0 else brick_tones[b_k % 8]
            bevel_tile(x_b + 0.003, x_b + 0.117, 2.07, 2.31, 0.1535, 0.161 + rng.uniform(-0.001, 0.001), 0.007, bm)
        x_b += 0.122
        b_k += 1

    # Two detailed 32-seg concentric waffle-ribbed cast-iron plaza manholes + radial 3D header-brick collar rings!
    mh1 = (-5.60, 4.50, 0.39)
    mh2 = (-13.60, 11.40, 0.29)
    for mhx, mhy, mhr in (mh1, mh2):
        add_detailed_manhole(mhx, mhy, 0.1535, radius=mhr, on_asphalt=False)
        # Radial wedge-shaped header clay bricks framing circular iron rim (r_in = mhr + 0.022 .. r_out = mhr + 0.155)
        n_rad = 24 if mhr > 0.34 else 18
        r_in = mhr + 0.022
        r_out = mhr + 0.155
        for k in range(n_rad):
            a0 = 2.0 * math.pi * (k + 0.04) / n_rad
            a1 = 2.0 * math.pi * (k + 0.96) / n_rad
            am = 0.5 * (a0 + a1)
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            z_wt = 0.1605 + rng.uniform(-0.001, 0.001)
            pts_w = (
                (mhx + c0 * r_in, mhy + s0 * r_in, 0.1535),
                (mhx + c0 * r_out, mhy + s0 * r_out, 0.1535),
                (mhx + c1 * r_out, mhy + s1 * r_out, 0.1535),
                (mhx + c1 * r_in, mhy + s1 * r_in, 0.1535),
                (mhx + math.cos(a0 + 0.015) * (r_in + 0.008), mhy + math.sin(a0 + 0.015) * (r_in + 0.008), z_wt),
                (mhx + math.cos(a0 + 0.012) * (r_out - 0.008), mhy + math.sin(a0 + 0.012) * (r_out - 0.008), z_wt),
                (mhx + math.cos(a1 - 0.012) * (r_out - 0.008), mhy + math.sin(a1 - 0.012) * (r_out - 0.008), z_wt),
                (mhx + math.cos(a1 - 0.015) * (r_in + 0.008), mhy + math.sin(a1 - 0.015) * (r_in + 0.008), z_wt),
            )
            # Check winding CCW in XY: a0 -> a1 is CCW, so (r_in,a0)->(r_out,a0)->(r_out,a1)->(r_in,a1) is CCW!
            root.mesh(pts_w, _BEVEL_FACES, brick_damp if k % 3 == 0 else brick_header)

    # Individual 3D bevel-edged running-bond clay bricks across near/mid forecourt [-27.8, -3.62] x [2.32, 19.97]
    # Ultra-fine 0.142 x 0.256 m bricks in first-14m camera foreground [-17.0, -3.62], 0.195 x 0.34 m on [-27.8, -17.0]
    col_idx = 0
    x_p = -27.80
    while x_p < -3.625:
        near_zone = x_p >= -17.0
        dx = 0.144 if near_zone else 0.198
        x_end = min(-3.62, x_p + dx - 0.0055)
        is_transverse_band = (col_idx % 20 == 10)
        base_sy = 0.258 if near_zone else 0.345
        step_y = dx if is_transverse_band else base_sy
        stagger = 0.0 if is_transverse_band else (base_sy * 0.5 if col_idx % 2 == 1 else 0.0)
        if stagger > 0.01:
            bevel_tile(x_p, x_end, 2.32, 2.32 + stagger - 0.0055, 0.1535, 0.160, 0.0065, rng.choice(brick_tones))
        y_p = 2.32 + stagger
        while y_p < 19.965:
            y_end = min(19.97, y_p + step_y - 0.0055)
            if y_end - y_p > 0.035 and x_end - x_p > 0.035:
                xm = 0.5 * (x_p + x_end)
                ym = 0.5 * (y_p + y_end)
                d1 = math.hypot(xm - mh1[0], ym - mh1[1])
                d2 = math.hypot(xm - mh2[0], ym - mh2[1])
                if d1 > mh1[2] + 0.175 and d2 > mh2[2] + 0.175:
                    if d1 < mh1[2] + 0.46 or d2 < mh2[2] + 0.36:
                        bm = brick_damp if rng.random() < 0.65 else brick_tones[3]
                    elif is_transverse_band:
                        bm = brick_header if rng.random() < 0.7 else brick_tones[6]
                    else:
                        bm = brick_tones[(int((xm + 40.0) * 1.7 + ym * 2.3) + rng.randrange(5)) % 8]
                    settle = 0.0018 * math.sin(xm * 0.85) * math.cos(ym * 0.75) + rng.uniform(-0.0014, 0.0014)
                    bevel_tile(x_p, x_end, y_p, y_end, 0.1535, 0.160 + settle, 0.0065, bm)
            y_p += step_y
        x_p += dx
        col_idx += 1

    # Far-west plaza strip [-33.95, -27.81] x [2.32, 19.97] in 0.24 x 0.36 m 3D bevel bricks
    xw = -33.95
    w_col = 0
    while xw < -27.815:
        xwe = min(-27.81, xw + 0.24 - 0.006)
        yw = 2.32 + (0.18 if w_col % 2 == 1 else 0.0)
        while yw < 19.965:
            ywe = min(19.97, yw + 0.36 - 0.006)
            if not (-31.65 <= xwe and xw <= -28.55 and yw < 3.12):
                if ywe - yw > 0.04 and xwe - xw > 0.04:
                    bevel_tile(xw, xwe, yw, ywe, 0.1535, 0.160 + rng.uniform(-0.0012, 0.0012), 0.007, rng.choice(brick_tones))
            yw += 0.36
        xw += 0.24
        w_col += 1

    # NE Plaza corner weathered red-brown 3D brick step block (lx in [-3.15, -2.38], ly in [17.50, 19.60], Z=0..0.286)
    box_xy(-3.14, -2.40, 17.52, 19.58, 0.0, 0.268, mortar_bed)
    for c_row in range(4):
        z_a = c_row * 0.064 + 0.003
        z_b = (c_row + 1) * 0.064 - 0.003
        stag = 0.12 if c_row % 2 == 1 else 0.0
        yb = 17.50
        while yb < 19.59:
            step_b = 0.12 if (yb == 17.50 and stag > 0) else 0.24
            yb_end = min(19.60, yb + step_b - 0.006)
            if yb_end - yb > 0.03:
                bm = step_red_bricks[3] if c_row == 0 else rng.choice(step_red_bricks)
                box_xy(-2.46, -2.38, yb, yb_end, z_a, z_b, bm)
            yb += step_b
        xb = -3.15 + stag * 0.5
        while xb < -2.39:
            xb_end = min(-2.38, xb + 0.24 - 0.006)
            if xb_end - xb > 0.03:
                box_xy(xb, xb_end, 17.50, 17.59, z_a, z_b, rng.choice(step_red_bricks))
                box_xy(xb, xb_end, 19.51, 19.60, z_a, z_b, rng.choice(step_red_bricks))
            xb += 0.24
    yb = 17.50
    while yb < 19.59:
        yb_end = min(19.60, yb + 0.122 - 0.005)
        if yb_end - yb > 0.03:
            bevel_tile(-3.15, -2.77, yb, yb_end, 0.264, 0.281, 0.006, rng.choice(step_red_bricks))
            bevel_tile(-2.76, -2.38, yb, yb_end, 0.264, 0.281, 0.006, rng.choice(step_red_bricks))
        yb += 0.122
    box_xy(-2.98, -2.50, 18.35, 19.30, 0.278, 0.288, cast_iron)
    for hy_r in (18.50, 18.70, 18.90, 19.10):
        box_xy(-2.93, -2.55, hy_r - 0.012, hy_r + 0.012, 0.288, 0.292, cast_iron_rib)

    # Far-west plaza low rustic grey-brick planter wall
    box_xy(-33.80, -28.35, 15.85, 17.35, 0.16, 0.50, old_grey_bricks[0])
    box_xy(-33.86, -28.30, 15.80, 17.40, 0.50, 0.545, curb_stones[1])
    box_xy(-33.55, -28.60, 16.05, 17.15, 0.16, 0.46, soil_dark)

    # -------------------------------------------------------------------------
    # 6. SIGNATURE 14-CHORD SMOOTH TUBULAR ARCHED 798 GUARDRAIL (低矮拱栏)
    #    Bolted cast-iron base shoes, weld collars, 12-seg tubes & end reflectors
    # -------------------------------------------------------------------------
    arch_angles_14 = [math.pi * k / 14.0 for k in range(15)]
    arch_angles_8 = [math.pi * k / 8.0 for k in range(9)]

    def build_arched_guardrail_run(
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        z_ground: float,
        n_bays: int,
        include_start_post: bool = True,
        include_end_post: bool = True,
        hero: bool = True,
    ) -> None:
        dx_tot = x1 - x0
        dy_tot = y1 - y0
        run_len = math.hypot(dx_tot, dy_tot)
        if run_len < 0.3 or n_bays < 1:
            return
        ux, uy = dx_tot / run_len, dy_tot / run_len
        nx, ny = -uy, ux
        yaw = math.atan2(uy, ux)
        bay_len = run_len / n_bays

        z_rail_lo = z_ground + 0.068
        z_rail_mid = z_ground + 0.126
        z_arch_spring = z_ground + 0.395
        r_arch = 0.115

        for b in range(n_bays + 1):
            if (b == 0 and not include_start_post) or (b == n_bays and not include_end_post):
                continue
            px = x0 + ux * (b * bay_len)
            py = y0 + uy * (b * bay_len)
            # Flared cast-iron stabilizer base shoe + top collar plate + 4 hex anchor bolts
            root.box((px, py, z_ground + 0.016), (0.16, 0.27, 0.032), rail_shoe, local_yaw=yaw)
            root.box((px, py, z_ground + 0.042), (0.12, 0.19, 0.024), rail_shoe, local_yaw=yaw)
            root.box((px, py, z_ground + 0.060), (0.088, 0.095, 0.014), rail_collar, local_yaw=yaw)
            for bs_u in (-0.052, 0.052):
                for bs_n in (-0.095, 0.095):
                    bx_b = px + ux * bs_u + nx * bs_n
                    by_b = py + uy * bs_u + ny * bs_n
                    root.cylinder((bx_b, by_b, z_ground + 0.030), (bx_b, by_b, z_ground + 0.042), 0.010, rail_collar, segments=6)
            # Vertical satin-white square steel post + chamfered cap + retro-reflective end tab
            root.box((px, py, z_ground + 0.296), (0.056, 0.056, 0.462), rail_white, local_yaw=yaw)
            root.box((px, py, z_ground + 0.533), (0.068, 0.068, 0.014), rail_white, local_yaw=yaw)
            root.box((px, py, z_ground + 0.543), (0.048, 0.048, 0.008), rail_collar, local_yaw=yaw)
            if b in (0, n_bays):
                root.box((px, py, z_ground + 0.45), (0.060, 0.060, 0.042), rail_reflect, local_yaw=yaw)

        for b in range(n_bays):
            s_a = b * bay_len + 0.028
            s_b = (b + 1) * bay_len - 0.028
            if s_b - s_a < 0.20:
                continue
            ax, ay = x0 + ux * s_a, y0 + uy * s_a
            bx, by = x0 + ux * s_b, y0 + uy * s_b
            root.cylinder((ax, ay, z_rail_lo), (bx, by, z_rail_lo), 0.017, rail_white, segments=10)
            root.cylinder((ax, ay, z_rail_mid), (bx, by, z_rail_mid), 0.0135, rail_white, segments=10)
            # Post-to-rail weld sockets
            for se_s in (s_a + 0.008, s_b - 0.008):
                sx_c, sy_c = x0 + ux * se_s, y0 + uy * se_s
                root.cylinder((sx_c - ux * 0.01, sy_c - uy * 0.01, z_rail_lo), (sx_c + ux * 0.01, sy_c + uy * 0.01, z_rail_lo), 0.021, rail_collar, segments=8)

            span = s_b - s_a
            n_hoops = max(1, int(round(span / 0.305)))
            pitch = span / n_hoops
            t_segs = 10 if hero else 7
            a_list = arch_angles_14 if hero else arch_angles_8
            for h in range(n_hoops):
                sc = s_a + (h + 0.5) * pitch
                for leg_s in (sc - r_arch, sc + r_arch):
                    lx_a, ly_a = x0 + ux * leg_s, y0 + uy * leg_s
                    root.cylinder((lx_a, ly_a, z_rail_lo), (lx_a, ly_a, z_arch_spring), 0.0155, rail_white, segments=t_segs)
                    if hero:
                        root.cylinder((lx_a, ly_a, z_rail_lo - 0.004), (lx_a, ly_a, z_rail_lo + 0.014), 0.019, rail_collar, segments=8)
                prev_pt = None
                for ang in a_list:
                    s_pt = sc + math.cos(ang) * r_arch
                    z_pt = z_arch_spring + math.sin(ang) * r_arch
                    cur_pt = (x0 + ux * s_pt, y0 + uy * s_pt, z_pt)
                    if prev_pt is not None:
                        root.cylinder(prev_pt, cur_pt, 0.0155, rail_white, segments=t_segs)
                    prev_pt = cur_pt

    build_arched_guardrail_run(-3.22, 1.95, -3.22, 17.60, z_ground=0.160, n_bays=6, include_start_post=True, include_end_post=True, hero=True)
    build_arched_guardrail_run(-28.00, 1.95, -3.22, 1.95, z_ground=0.160, n_bays=9, include_start_post=True, include_end_post=False, hero=True)
    build_arched_guardrail_run(-27.80, -12.16, -5.20, -12.16, z_ground=0.150, n_bays=8, hero=False)
    build_arched_guardrail_run(6.50, -12.16, 32.50, -12.16, z_ground=0.150, n_bays=9, hero=False)

    # -------------------------------------------------------------------------
    # 7. INDIVIDUAL 3D BEVEL SIDEWALK PAVERS, CURBSTONES & HEDGE PLANTER BEDS
    # -------------------------------------------------------------------------
    # Helper to tile a sidewalk zone in individual 0.48 x 0.48 m 3D bevel-jointed granite pavers over dark mortar bed
    def pave_sidewalk_zone(x0: float, x1: float, y0: float, y1: float, mod_x: float = 0.56, mod_y: float = 0.56, skip_tactile_y: float | None = None) -> None:
        box_xy(x0, x1, y0, y1, -0.015, 0.1445, stone_mortar)
        xp = x0
        ri = 0
        while xp < x1 - 0.02:
            xpn = min(x1, xp + mod_x)
            yp = y0
            ci = 0
            while yp < y1 - 0.02:
                ypn = min(y1, yp + mod_y)
                ym_c = 0.5 * (yp + ypn)
                if skip_tactile_y is None or abs(ym_c - skip_tactile_y) > 0.205:
                    pm = sw_pavers[(ri * 3 + ci + rng.randrange(3)) % len(sw_pavers)]
                    bevel_tile(xp + 0.0035, xpn - 0.0035, yp + 0.0035, ypn - 0.0035, 0.1445, 0.150 + rng.uniform(-0.0009, 0.0009), 0.006, pm)
                yp = ypn
                ci += 1
            xp = xpn
            ri += 1

    # Alley West curb & apron (lx in [-4.02, -3.10], ly in [20.0, 215.0], Z=0.15; fine 3D pavers up to ly=96.0!)
    y_c = 20.0
    idx = 0
    while y_c < 95.99:
        yn = min(96.0, y_c + 0.50)
        curb_stone_y(-3.10, -3.34, y_c + 0.003, yn - 0.003, -0.01, 0.154, curb_stones[idx % 4])
        y_c = yn
        idx += 1
    pave_sidewalk_zone(-4.02, -3.345, 20.0, 96.0, mod_x=0.34, mod_y=0.48)
    while y_c < 214.99:
        yn = min(215.0, y_c + 1.50)
        box_xy(-3.34, -3.10, y_c + 0.005, yn - 0.005, -0.01, 0.154, curb_stones[idx % 4])
        box_xy(-4.02, -3.345, y_c + 0.006, yn - 0.006, -0.01, 0.150, sw_pavers[idx % 5])
        y_c = yn
        idx += 1

    # Alley East curb & sidewalk (lx in [+4.30, +5.82], ly in [1.80, 215.0], Z=0.15; fine 3D pavers up to ly=96.0!)
    y_c = 1.80
    while y_c < 95.99:
        yn = min(96.0, y_c + 0.50)
        curb_stone_y(4.30, 4.54, y_c + 0.003, yn - 0.003, -0.01, 0.154, curb_stones[idx % 4])
        y_c = yn
        idx += 1
    pave_sidewalk_zone(4.545, 5.82, 1.80, 96.0, mod_x=0.42, mod_y=0.48)
    while y_c < 214.99:
        yn = min(215.0, y_c + 1.50)
        box_xy(4.30, 4.54, y_c + 0.005, yn - 0.005, -0.01, 0.154, curb_stones[idx % 4])
        box_xy(4.545, 5.82, y_c + 0.006, yn - 0.006, -0.01, 0.150, sw_pavers[idx % 5])
        y_c = yn
        idx += 1

    # 3D Soldier-Brick Planter Bed Edging on East sidewalk for env_traffic.py organic boxwood hedges (lx in [4.51, 5.39], ly in [6.4, 34.1])
    for hy0, hy1 in ((6.40, 14.30), (16.10, 34.10)):
        yb_h = hy0
        hk = 0
        while yb_h + 0.115 <= hy1:
            bm_h = old_grey_bricks[hk % 3]
            bevel_tile(4.50, 4.60, yb_h + 0.003, yb_h + 0.115, 0.150, 0.204, 0.006, bm_h)
            bevel_tile(5.30, 5.40, yb_h + 0.003, yb_h + 0.115, 0.150, 0.204, 0.006, bm_h)
            yb_h += 0.120
            hk += 1
        for end_hy in (hy0, hy1 - 0.09):
            bevel_tile(4.50, 5.40, end_hy, end_hy + 0.09, 0.150, 0.204, 0.006, old_grey_bricks[0])
        box_xy(4.60, 5.30, hy0 + 0.09, hy1 - 0.09, 0.150, 0.180, soil_dark)

    # E-W North-East sidewalk (lx in [4.54, 90.0], ly in [1.80, 4.22], Z=0.15 — right next to Offset camera [5.6, -2.4]!)
    x_c = 4.54
    while x_c < 46.0:
        xn = min(46.0, x_c + 0.50)
        curb_stone_x(x_c + 0.003, xn - 0.003, 1.80, 2.06, -0.01, 0.154, curb_stones[idx % 4])
        x_c = xn
        idx += 1
    pave_sidewalk_zone(5.82, 46.0, 2.065, 4.22, mod_x=0.48, mod_y=0.43, skip_tactile_y=3.05)
    while x_c < 89.99:
        xn = min(90.0, x_c + 1.50)
        box_xy(x_c + 0.005, xn - 0.005, 1.80, 2.06, -0.01, 0.154, curb_stones[idx % 4])
        box_xy(x_c + 0.006, xn - 0.006, 2.065, 4.22, -0.01, 0.150, sw_pavers[idx % 5])
        x_c = xn
        idx += 1

    # E-W North-West sidewalk west of brick plaza (lx in [-140.0, -34.0], ly in [1.80, 5.22], Z=0.15)
    x_c = -140.0
    while x_c < -56.0:
        xn = min(-56.0, x_c + 1.50)
        box_xy(x_c + 0.005, xn - 0.005, 1.80, 2.06, -0.01, 0.154, curb_stones[idx % 4])
        box_xy(x_c + 0.006, xn - 0.006, 2.065, 5.22, -0.01, 0.150, sw_pavers[idx % 5])
        x_c = xn
        idx += 1
    while x_c < -34.01:
        xn = min(-34.0, x_c + 0.50)
        curb_stone_x(x_c + 0.003, xn - 0.003, 1.80, 2.06, -0.01, 0.154, curb_stones[idx % 4])
        x_c = xn
        idx += 1
    pave_sidewalk_zone(-56.0, -34.0, 2.065, 5.22, mod_x=0.48, mod_y=0.45, skip_tactile_y=3.20)

    # E-W South sidewalk (lx in [-140.0, +90.0], ly in [-16.2, -12.0], Z=0.15)
    for sx0, sx1 in ((-140.0, -52.0), (44.0, 90.0)):
        x_c = sx0
        while x_c < sx1 - 0.02:
            xn = min(sx1, x_c + 1.50)
            box_xy(x_c + 0.005, xn - 0.005, -12.26, -12.00, -0.01, 0.154, curb_stones[idx % 4])
            box_xy(x_c + 0.006, xn - 0.006, -16.22, -12.265, -0.01, 0.150, sw_pavers[idx % 5])
            x_c = xn
            idx += 1
    x_c = -52.0
    while x_c < 43.99:
        xn = min(44.0, x_c + 0.50)
        is_sramp = -32.61 <= x_c and xn <= -29.39
        curb_stone_x(x_c + 0.003, xn - 0.003, -12.00, -12.26, -0.01, 0.024 if is_sramp else 0.154, curb_stones[idx % 4])
        x_c = xn
        idx += 1
    pave_sidewalk_zone(-52.0, -32.62, -16.20, -12.265, mod_x=0.60, mod_y=0.60, skip_tactile_y=-13.55)
    pave_sidewalk_zone(-32.62, -29.38, -16.20, -13.20, mod_x=0.60, mod_y=0.60, skip_tactile_y=-13.55)
    pave_sidewalk_zone(-29.38, 44.0, -16.20, -12.265, mod_x=0.60, mod_y=0.60, skip_tactile_y=-13.55)

    s_ramp_verts = [
        (-32.60, -12.26, 0.024), (-29.40, -12.26, 0.024), (-29.40, -13.20, 0.150), (-32.60, -13.20, 0.150),
        (-32.60, -12.26, 0.000), (-29.40, -12.26, 0.000), (-29.40, -13.20, 0.000), (-32.60, -13.20, 0.000),
    ]
    root.mesh(s_ramp_verts, [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)], curb_stones[0])

    # -------------------------------------------------------------------------
    # 8. INDIVIDUAL 0.40 x 0.40 m 3D RIBBED & BLISTERED YELLOW TACTILE TILES (盲道砖)
    # -------------------------------------------------------------------------
    def build_3d_tactile_run_x(x_start: float, x_end: float, y_center: float, z_top: float, fine_lo: float, fine_hi: float, blister_xs: tuple[float, ...] = ()) -> None:
        # Solid continuous dark mortar & yellow sub-strip so zero broken gaps can ever appear!
        box_xy(x_start, x_end, y_center - 0.195, y_center + 0.195, z_top - 0.012, z_top - 0.004, tactile_yellow_alt)
        xt = x_start
        tk = 0
        while xt < x_end - 0.02:
            xtn = min(x_end, xt + 0.40)
            xm_t = 0.5 * (xt + xtn)
            tm = tactile_yellow if tk % 3 != 1 else tactile_yellow_alt
            if fine_lo <= xm_t <= fine_hi and (xtn - xt) > 0.18:
                bevel_tile(xt + 0.003, xtn - 0.003, y_center - 0.195, y_center + 0.195, z_top - 0.004, z_top, 0.005, tm)
                is_blister = any(abs(xm_t - bx_w) < 0.85 for bx_w in blister_xs)
                if is_blister:
                    # 3x3 raised warning blister domes at curb ramps & corners
                    for dx_b in (-0.11, 0.0, 0.11):
                        for dy_b in (-0.11, 0.0, 0.11):
                            bevel_tile(xm_t + dx_b - 0.026, xm_t + dx_b + 0.026, y_center + dy_b - 0.026, y_center + dy_b + 0.026, z_top, z_top + 0.0045, 0.008, tm)
                else:
                    # 4 raised directional guidance bars per 0.40 m tile
                    for ry in (-0.12, -0.04, 0.04, 0.12):
                        box_xy(xt + 0.028, xtn - 0.028, y_center + ry - 0.014, y_center + ry + 0.014, z_top, z_top + 0.0042, tm)
            else:
                box_xy(xt + 0.004, xtn - 0.004, y_center - 0.192, y_center + 0.192, z_top - 0.004, z_top + 0.002, tm)
            xt = xtn
            tk += 1

    build_3d_tactile_run_x(-139.0, -34.02, 3.20, 0.1535, fine_lo=-56.0, fine_hi=-34.0, blister_xs=(-34.4,))
    build_3d_tactile_run_x(5.84, 89.20, 3.05, 0.1535, fine_lo=5.8, fine_hi=46.0, blister_xs=(6.2,))
    build_3d_tactile_run_x(-139.0, 89.20, -13.55, 0.1535, fine_lo=-52.0, fine_hi=44.0, blister_xs=(-31.0, 0.6))
    # Plaza flush ramp tactile warning blister pad (-31.4..-28.8, 3.12..3.50)
    build_3d_tactile_run_x(-31.40, -28.80, 3.30, 0.163, fine_lo=-32.0, fine_hi=-28.0, blister_xs=(-30.1, -29.3, -30.9))

    # -------------------------------------------------------------------------
    # 9. 12-BAR RECESSED CAST-IRON STORM-DRAIN GRATES IN CONCRETE COLLARS
    # -------------------------------------------------------------------------
    def add_12bar_storm_drain(cx: float, cy: float, along_y: bool) -> None:
        if along_y:
            box_xy(cx - 0.24, cx + 0.24, cy - 0.50, cy + 0.50, 0.0, 0.0018, asphalt_damp)
            box_xy(cx - 0.20, cx + 0.20, cy - 0.43, cy + 0.43, 0.0, 0.0032, gutter_conc)
            box_xy(cx - 0.16, cx + 0.16, cy - 0.38, cy + 0.38, -0.04, 0.0035, drain_pit)
            box_xy(cx - 0.18, cx + 0.18, cy - 0.40, cy - 0.36, 0.0, 0.0095, cast_iron)
            box_xy(cx - 0.18, cx + 0.18, cy + 0.36, cy + 0.40, 0.0, 0.0095, cast_iron)
            box_xy(cx - 0.18, cx - 0.15, cy - 0.36, cy + 0.36, 0.0, 0.0095, cast_iron)
            box_xy(cx + 0.15, cx + 0.18, cy - 0.36, cy + 0.36, 0.0, 0.0095, cast_iron)
            box_xy(cx - 0.014, cx + 0.014, cy - 0.36, cy + 0.36, 0.003, 0.0085, cast_iron)
            for k in range(12):
                by = cy - 0.33 + k * 0.060
                box_xy(cx - 0.15, cx + 0.15, by - 0.012, by + 0.012, 0.004, 0.010, cast_iron_rib)
        else:
            box_xy(cx - 0.50, cx + 0.50, cy - 0.24, cy + 0.24, 0.0, 0.0018, asphalt_damp)
            box_xy(cx - 0.43, cx + 0.43, cy - 0.20, cy + 0.20, 0.0, 0.0032, gutter_conc)
            box_xy(cx - 0.38, cx + 0.38, cy - 0.16, cy + 0.16, -0.04, 0.0035, drain_pit)
            box_xy(cx - 0.40, cx - 0.36, cy - 0.18, cy + 0.18, 0.0, 0.0095, cast_iron)
            box_xy(cx + 0.36, cx + 0.40, cy - 0.18, cy + 0.18, 0.0, 0.0095, cast_iron)
            box_xy(cx - 0.36, cx + 0.36, cy - 0.18, cy - 0.15, 0.0, 0.0095, cast_iron)
            box_xy(cx - 0.36, cx + 0.36, cy + 0.15, cy + 0.18, 0.0, 0.0095, cast_iron)
            box_xy(cx - 0.36, cx + 0.36, cy - 0.014, cy + 0.014, 0.003, 0.0085, cast_iron)
            for k in range(12):
                bx = cx - 0.33 + k * 0.060
                box_xy(bx - 0.012, bx + 0.012, cy - 0.15, cy + 0.15, 0.004, 0.010, cast_iron_rib)

    for dy_pos in (11.5, 28.5, 52.0, 78.0, 110.0, 145.0, 182.0):
        add_12bar_storm_drain(-2.92, dy_pos, along_y=True)
    for dy_pos in (5.8, 22.5, 44.5, 70.0, 102.0, 138.0, 174.0):
        add_12bar_storm_drain(4.12, dy_pos, along_y=True)
    for dx_pos in (-96.0, -64.0, -40.0, -18.0, -7.5, 8.2, 28.0, 58.0):
        add_12bar_storm_drain(dx_pos, 1.62, along_y=False)
    for dx_pos in (-92.0, -60.0, -37.0, -15.0, 2.2, 22.0, 50.0, 78.0):
        add_12bar_storm_drain(dx_pos, -11.82, along_y=False)
