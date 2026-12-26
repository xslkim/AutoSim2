"""798 Art Zone — 706 North 1st St & Enjoy Art Museum brick forecourt street section.

Local coordinate frame (declared by lead):
  origin = (2894.0, 8257.0, 0.0), rotation_deg = 0.0 (+X East, +Y North, +Z Up)
  Safe local bounds: lx in [-175.0, +96.0], ly in [-75.0, +230.0]
  Roadway datum Z = 0.0; sidewalks Z = 0.15; brick forecourt plaza Z = 0.16.
"""

from __future__ import annotations

import math
from random import Random

# Strict internal clamp margin inside lead's safe box [-175, +96] x [-75, +230]
_LX_MIN, _LX_MAX = -168.0, 92.0
_LY_MIN, _LY_MAX = -70.0, 222.0


def build_street(ir, root) -> None:
    rng = Random(79801)
    wear_rng = Random(79802)

    def mat(name: str, color: str, rough: float = 0.80, metal: float = 0.0, kind: str = "plain") -> int:
        return ir.mat(f"A798_S_{name}", color, kind=kind, rough=rough, metal=metal)

    # Roadway & asphalt materials (dry winter 798 alley & park street palette)
    asphalt = mat("AsphaltBase", "#5b5a57", rough=0.84, kind="asphalt")
    asphalt_patch = mat("AsphaltPatch", "#4e4e4c", rough=0.80, kind="asphalt")
    asphalt_dust = mat("AsphaltDust", "#686560", rough=0.88, kind="asphalt")
    asphalt_wear = mat("AsphaltWear", "#474746", rough=0.73, kind="asphalt")
    tar_seam = mat("TarSeam", "#2c2b2a", rough=0.56)
    gutter_conc = mat("GutterConc", "#7b7872", rough=0.83)

    # Brick forecourt plaza materials (weathered red-grey clay pavers + dark mortar bed)
    mortar_bed = mat("MortarBed", "#47413d", rough=0.91)
    brick_tones = [
        mat("PlazaBrick0", "#8b7368", rough=0.84),
        mat("PlazaBrick1", "#7e6c63", rough=0.86),
        mat("PlazaBrick2", "#937c70", rough=0.83),
        mat("PlazaBrick3", "#746660", rough=0.87),
        mat("PlazaBrick4", "#86756c", rough=0.85),
        mat("PlazaBrick5", "#998478", rough=0.82),
    ]
    brick_header = mat("PlazaBrickHeader", "#6f615a", rough=0.85)
    old_grey_brick = mat("OldGreyBrick", "#6c6964", rough=0.86)
    step_red_bricks = [
        mat("StepRedBrick0", "#8c5845", rough=0.84),
        mat("StepRedBrick1", "#7a4c3c", rough=0.86),
        mat("StepRedBrick2", "#986450", rough=0.83),
        mat("StepRedBrick3", "#684438", rough=0.88),
    ]

    # Curbs, sidewalks, tactile paving & markings
    curb_granite = mat("CurbGranite", "#87837c", rough=0.76)
    curb_granite_alt = mat("CurbGraniteAlt", "#7c7872", rough=0.78)
    sw_tiles = [
        mat("SidewalkTile0", "#97938d", rough=0.80),
        mat("SidewalkTile1", "#8d8983", rough=0.82),
        mat("SidewalkTile2", "#a09c95", rough=0.79),
    ]
    lot_apron = mat("LotApron", "#73706b", rough=0.86)
    tactile_yellow = mat("TactileYellow", "#d4a132", rough=0.63, kind="paint")
    paint_white = mat("PaintWhite", "#dad6ca", rough=0.66, kind="paint")
    paint_yellow = mat("PaintYellow", "#cfa034", rough=0.64, kind="paint")

    # Speed bump, arched guardrail, manholes & storm drains
    rubber_black = mat("RubberBlack", "#20201f", rough=0.84)
    rubber_yellow = mat("RubberYellow", "#e2ad28", rough=0.58, kind="paint")
    rail_white = mat("ArchedRailWhite", "#e4e6e8", rough=0.35, metal=0.18, kind="paint")
    rail_shoe = mat("ArchedRailShoe", "#525558", rough=0.54, metal=0.46, kind="metal")
    cast_iron = mat("CastIron", "#4a4542", rough=0.60, metal=0.52, kind="metal")
    cast_iron_rib = mat("CastIronRib", "#59534e", rough=0.55, metal=0.56, kind="metal")
    drain_pit = mat("DrainPit", "#1f2021", rough=0.90)
    soil_dark = mat("HedgeSoil", "#3d352e", rough=0.92)

    def box_xy(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, m: int) -> None:
        xa = max(_LX_MIN, min(x0, x1))
        xb = min(_LX_MAX, max(x0, x1))
        ya = max(_LY_MIN, min(y0, y1))
        yb = min(_LY_MAX, max(y0, y1))
        if xb - xa < 1e-4 or yb - ya < 1e-4 or abs(z1 - z0) < 1e-5:
            return
        root.box(((xa + xb) * 0.5, (ya + yb) * 0.5, (z0 + z1) * 0.5), (xb - xa, yb - ya, abs(z1 - z0)), m)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS SUB-GRADE SKIRT & INDUSTRIAL LOT APRONS (closes all gaps)
    # -------------------------------------------------------------------------
    box_xy(_LX_MIN, _LX_MAX, _LY_MIN, _LY_MAX, -0.35, -0.006, mortar_bed)

    # Industrial lot sub-plinths (Z = 0.142 m, safely below Z=0.15/0.16 floors)
    box_xy(-168.0, -4.0, 20.0, 222.0, -0.005, 0.142, lot_apron)
    box_xy(-168.0, -34.0, 5.2, 20.0, -0.005, 0.142, lot_apron)
    box_xy(-168.0, -140.0, 1.8, 5.2, -0.005, 0.142, lot_apron)
    box_xy(5.8, 92.0, 4.2, 222.0, -0.005, 0.142, lot_apron)
    box_xy(90.0, 92.0, 1.8, 4.2, -0.005, 0.142, lot_apron)
    box_xy(-168.0, 92.0, -70.0, -16.2, -0.005, 0.142, lot_apron)
    box_xy(-168.0, -140.0, -16.2, -12.0, -0.005, 0.142, lot_apron)
    box_xy(90.0, 92.0, -16.2, -12.0, -0.005, 0.142, lot_apron)

    # -------------------------------------------------------------------------
    # 2. ROADWAYS AT DATUM Z = 0.0 (706 North 1st St E-W + Narrow N-S Alley)
    # -------------------------------------------------------------------------
    # E-W 706 North 1st St foreground road: ly in [-12.0, +1.8]
    box_xy(-168.0, 92.0, -12.0, 1.8, -0.045, 0.0, asphalt)
    # N-S narrow gallery alley: lx in [-3.1, +4.3], ly in [+1.8, +222.0] (net width 7.4 m)
    box_xy(-3.1, 4.3, 1.8, 222.0, -0.045, 0.0, asphalt)

    # Concrete gutter edge strips hugging curbs (Z = 0.0012)
    box_xy(-3.10, -2.84, 1.8, 215.0, 0.0, 0.0014, gutter_conc)
    box_xy(4.04, 4.30, 1.8, 215.0, 0.0, 0.0014, gutter_conc)
    box_xy(-140.0, -3.10, 1.52, 1.80, 0.0, 0.0014, gutter_conc)
    box_xy(4.30, 90.0, 1.52, 1.80, 0.0, 0.0014, gutter_conc)
    box_xy(-140.0, 90.0, -12.0, -11.72, 0.0, 0.0014, gutter_conc)

    # Subtle dusty shoulder & non-uniform asphalt resurfacing patches
    box_xy(-3.00, -2.35, 2.0, 120.0, 0.0, 0.0009, asphalt_dust)
    box_xy(3.55, 4.18, 2.0, 120.0, 0.0, 0.0009, asphalt_dust)
    for _ in range(28):
        py = rng.uniform(3.0, 185.0)
        px = rng.uniform(-2.5, 3.2)
        pw = rng.uniform(0.55, 1.85)
        pl = rng.uniform(1.4, 6.2)
        box_xy(px - pw * 0.5, min(3.95, px + pw * 0.5), py - pl * 0.5, py + pl * 0.5, 0.0, 0.0012, asphalt_patch)
    for _ in range(32):
        px = rng.uniform(-115.0, 78.0)
        py = rng.uniform(-11.0, 1.1)
        pw = rng.uniform(1.5, 6.8)
        pl = rng.uniform(0.65, 2.3)
        box_xy(px - pw * 0.5, px + pw * 0.5, max(-11.6, py - pl * 0.5), min(1.45, py + pl * 0.5), 0.0, 0.0012, asphalt_patch)

    # Wheel-track wear ribbons along N-S narrow alley (organic wander, broken intervals)
    for track_x in (-1.35, 0.25, 0.95, 2.55):
        for y_start, n_seg in ((2.4, 16), (56.0, 18), (118.0, 16)):
            cx = track_x + wear_rng.uniform(-0.06, 0.06)
            verts = []
            for j in range(n_seg):
                hw = wear_rng.uniform(0.11, 0.21) if 0 < j < n_seg - 1 else 0.03
                cx = max(-2.75, min(3.95, cx + wear_rng.uniform(-0.035, 0.035)))
                cy = y_start + j * 2.8 + wear_rng.uniform(-0.35, 0.35)
                verts.extend(((cx - hw, cy, 0.0019), (cx + hw, cy, 0.0019)))
            faces = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n_seg - 1)]
            mats = [asphalt_wear if k % 4 != 2 else asphalt_patch for k in range(n_seg - 1)]
            root.mesh(verts, faces, mats)

    # Wheel-track wear ribbons along E-W 706 North 1st St
    for track_y in (-9.6, -7.8, -3.9, -2.1):
        for x_start, n_seg in ((-95.0, 18), (-28.0, 16), (26.0, 15)):
            cy = track_y + wear_rng.uniform(-0.06, 0.06)
            verts = []
            for j in range(n_seg):
                hw = wear_rng.uniform(0.13, 0.24) if 0 < j < n_seg - 1 else 0.03
                cy = max(-11.4, min(1.3, cy + wear_rng.uniform(-0.035, 0.035)))
                cx = x_start + j * 3.1 + wear_rng.uniform(-0.4, 0.4)
                verts.extend(((cx, cy - hw, 0.0019), (cx, cy + hw, 0.0019)))
            faces = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_seg - 1)]
            root.mesh(verts, faces, asphalt_wear)

    # Non-uniform tar repair seams (thermal crack sealant in foreground & alley)
    tar_paths = (
        (-2.2, 2.2, 0.04, 0.65, 19),
        (1.35, 7.5, -0.03, 0.72, 24),
        (-1.8, 13.4, 0.34, 0.03, 14),
        (-0.6, 26.0, 0.03, 0.85, 22),
        (2.1, 32.5, -0.28, 0.04, 13),
        (-8.4, -1.6, 0.55, 0.04, 18),
        (-14.0, -5.8, 0.05, 0.44, 14),
        (3.2, -3.5, 0.62, -0.03, 16),
    )
    for px, py, dx, dy, steps in tar_paths:
        for _ in range(steps):
            qx = max(-135.0, min(85.0, px + dx + wear_rng.uniform(-0.05, 0.05)))
            qy = max(-11.5, min(210.0, py + dy + wear_rng.uniform(-0.05, 0.05)))
            root.beam((px, py, 0.0025), (qx, qy, 0.0025), wear_rng.uniform(0.016, 0.034), 0.0016, tar_seam)
            px, py = qx, qy

    # Roadway markings on E-W 706 North 1st St (kept subtle & worn; narrow N-S alley is unmarked per ART_03)
    for k in range(14):
        cx = -126.0 + k * 6.5
        if cx < -36.0:
            box_xy(cx, cx + 3.2, -5.18, -5.04, 0.0, 0.003, paint_white)
    for k in range(11):
        cx = 14.0 + k * 6.8
        if cx + 3.2 < 88.0:
            box_xy(cx, cx + 3.2, -5.18, -5.04, 0.0, 0.003, paint_white)
    # West pedestrian zebra crosswalk & stop bar connecting plaza ramp (-31.6..-28.6) to south sidewalk
    box_xy(-35.2, -34.85, -11.4, -5.3, 0.0, 0.0032, paint_white)
    for s_idx in range(9):
        sy = -11.0 + s_idx * 1.38
        box_xy(-32.8, -29.2, sy, sy + 0.58, 0.0, 0.0032, paint_white)
    # Directional straight/turn arrow on E-W approach (west & east of junction)
    for ax, dir_sign in ((-41.0, 1.0), (19.5, -1.0)):
        ay = -8.4 if dir_sign > 0 else -2.2
        box_xy(ax - 1.4, ax + 1.4, ay - 0.14, ay + 0.14, 0.0, 0.0032, paint_white)
        tip_x = ax + dir_sign * 2.35
        base_x = ax + dir_sign * 1.35
        pts = [(base_x, ay - 0.44, 0.0033), (tip_x, ay, 0.0033), (base_x, ay + 0.44, 0.0033)]
        if dir_sign < 0:
            pts.reverse()
        root.poly3d(pts, paint_white)

    # Roadway cast-iron manhole covers
    def add_manhole(cx: float, cy: float, z_base: float, radius: float = 0.38) -> None:
        root.cylinder((cx, cy, z_base), (cx, cy, z_base + 0.006), radius + 0.055, mortar_bed, segments=24)
        root.cylinder((cx, cy, z_base + 0.002), (cx, cy, z_base + 0.009), radius + 0.015, cast_iron, segments=24)
        root.cylinder((cx, cy, z_base + 0.004), (cx, cy, z_base + 0.011), radius - 0.025, drain_pit, segments=24)
        root.cylinder((cx, cy, z_base + 0.006), (cx, cy, z_base + 0.013), radius - 0.042, cast_iron_rib, segments=24)
        for ang in (0.0, math.pi * 0.25, math.pi * 0.5, math.pi * 0.75):
            dx = math.cos(ang) * (radius - 0.07)
            dy = math.sin(ang) * (radius - 0.07)
            root.beam(
                (cx - dx, cy - dy, z_base + 0.014),
                (cx + dx, cy + dy, z_base + 0.014),
                0.026,
                0.004,
                cast_iron,
            )

    for mx, my in ((1.45, -2.8), (-9.2, -5.6), (0.75, 16.8), (-0.85, 46.5), (1.35, 86.0)):
        add_manhole(mx, my, 0.0, 0.37)

    # -------------------------------------------------------------------------
    # 3. FOREGROUND BLACK-YELLOW RUBBER SPEED BUMP (ly=7.38, lx in [-2.75, +4.00])
    # -------------------------------------------------------------------------
    bump_y = 7.38
    bump_profile = (
        (-0.20, 0.0),
        (-0.16, 0.027),
        (-0.085, 0.054),
        (0.0, 0.062),
        (0.085, 0.054),
        (0.16, 0.027),
        (0.20, 0.0),
    )
    n_prof = len(bump_profile)
    seg_w = 0.25
    x_cursor = -2.60
    seg_idx = 0
    while x_cursor + seg_w <= 3.851:
        xa = x_cursor + 0.003
        xb = x_cursor + seg_w - 0.003
        pts = [(xa, bump_y + dy, dz) for dy, dz in bump_profile] + [
            (xb, bump_y + dy, dz) for dy, dz in bump_profile
        ]
        faces = [
            tuple(reversed(range(n_prof))),
            tuple(range(n_prof, 2 * n_prof)),
        ]
        for i in range(n_prof - 1):
            faces.append((i, i + 1, n_prof + i + 1, n_prof + i))
        faces.append((n_prof - 1, 0, n_prof, 2 * n_prof - 1))
        bmat = rubber_yellow if seg_idx % 2 == 1 else rubber_black
        root.mesh(pts, faces, bmat)
        # Recessed anchor bolt discs
        xm = 0.5 * (xa + xb)
        for by_off in (-0.095, 0.095):
            root.cylinder((xm, bump_y + by_off, 0.048), (xm, bump_y + by_off, 0.055), 0.017, cast_iron, segments=8)
        x_cursor += seg_w
        seg_idx += 1

    # Tapered black rubber end caps at lx in [-2.75, -2.60] and [+3.85, +4.00]
    for x_inner, x_tip in ((-2.60, -2.75), (3.85, 4.00)):
        pts_in = [(x_inner, bump_y + dy, dz) for dy, dz in bump_profile]
        pts_out = [(x_tip, bump_y + dy * 0.45, dz * 0.22) for dy, dz in bump_profile]
        pts = pts_in + pts_out
        faces = []
        for i in range(n_prof - 1):
            if x_tip > x_inner:
                faces.append((i, i + 1, n_prof + i + 1, n_prof + i))
            else:
                faces.append((i + 1, i, n_prof + i, n_prof + i + 1))
        if x_tip > x_inner:
            faces.append(tuple(range(n_prof, 2 * n_prof)))
        else:
            faces.append(tuple(reversed(range(n_prof, 2 * n_prof))))
        root.mesh(pts, faces, rubber_black)

    # -------------------------------------------------------------------------
    # 4. SIGNATURE BRICK-PAVED GALLERY FORECOURT PLAZA (Z = 0.16 m)
    #    lx in [-34.0, -3.1], ly in [1.8, 20.0]
    # -------------------------------------------------------------------------
    # Dark mortar bed substrate under plaza bricks
    box_xy(-34.0, -3.10, 1.80, 20.00, -0.02, 0.153, mortar_bed)

    # Chamfered granite curb blocks along plaza East edge (lx in [-3.36, -3.10], ly in [1.80, 20.00])
    y_cur = 1.80
    c_idx = 0
    while y_cur < 19.99:
        y_next = min(20.00, y_cur + 0.60)
        cm = curb_granite if c_idx % 2 == 0 else curb_granite_alt
        box_xy(-3.36, -3.10, y_cur + 0.005, y_next - 0.005, -0.01, 0.148, cm)
        box_xy(-3.36, -3.125, y_cur + 0.005, y_next - 0.005, 0.148, 0.163, cm)
        y_cur = y_next
        c_idx += 1

    # Chamfered granite curb blocks along plaza South edge (lx in [-34.0, -3.36], ly in [1.80, 2.06])
    # Includes shared-elevation flush barrier-free ramp at lx in [-31.6, -28.6]
    x_cur = -34.00
    while x_cur < -3.365:
        x_next = min(-3.36, x_cur + 0.60)
        cm = curb_granite if c_idx % 2 == 0 else curb_granite_alt
        if -31.61 <= x_cur and x_next <= -28.59:
            # Flush lowered curb lip at ramp toe (Z = 0.02 m)
            box_xy(x_cur + 0.005, x_next - 0.005, 1.80, 2.06, -0.01, 0.022, cm)
        else:
            box_xy(x_cur + 0.005, x_next - 0.005, 1.80, 2.06, -0.01, 0.148, cm)
            box_xy(x_cur + 0.005, x_next - 0.005, 1.825, 2.06, 0.148, 0.163, cm)
        x_cur = x_next
        c_idx += 1

    # Sloped brick-paved flush curb ramp at lx in [-31.6, -28.6], ly in [2.06, 3.06]
    ramp_verts = [
        (-31.60, 2.06, 0.022),
        (-28.60, 2.06, 0.022),
        (-28.60, 3.06, 0.160),
        (-31.60, 3.06, 0.160),
        (-31.60, 2.06, 0.000),
        (-28.60, 2.06, 0.000),
        (-28.60, 3.06, 0.000),
        (-31.60, 3.06, 0.000),
    ]
    root.mesh(
        ramp_verts,
        [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (7, 4, 0, 3)],
        curb_granite,
    )
    box_xy(-31.45, -28.75, 3.08, 3.38, 0.153, 0.163, tactile_yellow)

    # Soldier-course brick border inside East & South plaza curbs (directly under arched guardrail)
    y_b = 2.08
    while y_b + 0.12 <= 19.98:
        box_xy(-3.62, -3.37, y_b + 0.004, y_b + 0.116, 0.153, 0.161, brick_header if int(y_b * 8) % 3 else brick_tones[1])
        y_b += 0.125
    x_b = -33.95
    while x_b + 0.12 <= -3.63:
        if not (-31.62 <= x_b <= -28.58):
            box_xy(x_b + 0.004, x_b + 0.116, 2.07, 2.32, 0.153, 0.161, brick_header if int(abs(x_b) * 8) % 3 else brick_tones[3])
        x_b += 0.125

    # Foreground plaza round cast-iron manhole at (lx=-5.6, ly=4.5) + secondary service cover (-13.6, 11.4)
    plaza_manhole = (-5.60, 4.50)
    add_manhole(plaza_manhole[0], plaza_manhole[1], 0.154, radius=0.39)
    add_manhole(-13.60, 11.40, 0.154, radius=0.28)

    # 3D running-bond clay brick courses across the forecourt plaza (Z = 0.153 .. 0.160)
    # Fine brick resolution in camera foreground [-22.0, -3.64] x [2.34, 19.98], coarser modular courses west of -22.0
    row_idx = 0
    y_p = 2.34
    while y_p < 19.97:
        dy = 0.24 if y_p < 16.5 else 0.30
        y_end = min(19.98, y_p + dy - 0.009)
        is_header_band = (row_idx % 14 == 7)
        # Foreground East/Center plaza zone [-23.0, -3.64]
        step_x = 0.24 if is_header_band else 0.48
        stagger = 0.0 if is_header_band else (0.24 if row_idx % 2 == 1 else 0.0)
        x_p = -23.0 + stagger
        if stagger > 0.01:
            box_xy(-23.0, -23.0 + stagger - 0.009, y_p, y_end, 0.153, 0.160, rng.choice(brick_tones))
        while x_p < -3.645:
            x_end = min(-3.64, x_p + step_x - 0.009)
            xm = 0.5 * (x_p + x_end)
            ym = 0.5 * (y_p + y_end)
            # Leave clean circular cutout around plaza manholes
            d1 = math.hypot(xm - plaza_manhole[0], ym - plaza_manhole[1])
            d2 = math.hypot(xm - (-13.60), ym - 11.40)
            if d1 > 0.46 and d2 > 0.35 and x_end - x_p > 0.04:
                b_mat = brick_header if is_header_band else rng.choice(brick_tones)
                z_top = 0.160 + rng.uniform(-0.0012, 0.0012)
                box_xy(x_p, x_end, y_p, y_end, 0.153, z_top, b_mat)
            x_p += step_x

        # West plaza zone [-33.95, -23.02]
        w_step = 0.68
        w_stag = 0.34 if row_idx % 2 == 1 else 0.0
        xw = -33.95 + w_stag
        while xw < -23.02:
            xw_end = min(-23.01, xw + w_step - 0.010)
            if not (-31.65 <= xw_end and xw <= -28.55 and y_p < 3.42):
                if xw_end - xw > 0.05:
                    box_xy(xw, xw_end, y_p, y_end, 0.153, 0.160, rng.choice(brick_tones))
            xw += w_step

        y_p += dy
        row_idx += 1

    # NE Plaza corner weathered red-brown brick step block (lx in [-3.15, -2.38], ly in [17.5, 19.6], Z=0.0..0.28)
    box_xy(-3.14, -2.40, 17.52, 19.58, 0.0, 0.272, mortar_bed)
    for c_row in range(4):
        z_a = c_row * 0.064 + 0.004
        z_b = (c_row + 1) * 0.064 - 0.004
        stag = 0.12 if c_row % 2 == 1 else 0.0
        # East face brick courses along lx = -2.38
        yb = 17.50
        while yb < 19.59:
            yb_end = min(19.60, yb + (0.12 if (yb == 17.50 and stag > 0) else 0.24) - 0.008)
            if yb_end - yb > 0.03:
                bm = step_red_bricks[3] if c_row == 0 else rng.choice(step_red_bricks)
                box_xy(-2.46, -2.38, yb, yb_end, z_a, z_b, bm)
            yb += 0.12 if (yb == 17.50 and stag > 0) else 0.24
        # South & North return brick courses along ly = 17.50 and ly = 19.60
        xb = -3.15 + stag * 0.5
        while xb < -2.39:
            xb_end = min(-2.38, xb + 0.24 - 0.008)
            if xb_end - xb > 0.03:
                box_xy(xb, xb_end, 17.50, 17.59, z_a, z_b, rng.choice(step_red_bricks))
                box_xy(xb, xb_end, 19.51, 19.60, z_a, z_b, rng.choice(step_red_bricks))
            xb += 0.24
    # Weathered red-brown brick header cap course (Z = 0.258 .. 0.280) + dark iron utility hatch lid
    yb = 17.50
    while yb < 19.59:
        yb_end = min(19.60, yb + 0.125 - 0.007)
        if yb_end - yb > 0.03:
            box_xy(-3.15, -2.76, yb, yb_end, 0.258, 0.280, rng.choice(step_red_bricks))
            box_xy(-2.75, -2.38, yb, yb_end, 0.258, 0.280, rng.choice(step_red_bricks))
        yb += 0.125
    box_xy(-2.98, -2.50, 18.35, 19.30, 0.274, 0.286, cast_iron)
    box_xy(-2.94, -2.54, 18.40, 19.25, 0.284, 0.290, drain_pit)

    # Far-west plaza low rustic grey-brick planter wall (west of monolith lx=-27.8, south of annex ly=17.5)
    box_xy(-33.80, -28.35, 15.85, 17.35, 0.16, 0.50, old_grey_brick)
    box_xy(-33.86, -28.30, 15.80, 17.40, 0.50, 0.545, curb_granite_alt)
    box_xy(-33.55, -28.60, 16.05, 17.15, 0.16, 0.46, soil_dark)

    # -------------------------------------------------------------------------
    # 5. SIGNATURE LOW WHITE/SILVER ARCHED METAL GUARDRAIL (低矮拱栏)
    #    Z = 0.16 .. 0.68, repeating curved U-hoops on dark base shoes
    # -------------------------------------------------------------------------
    def build_arched_guardrail_run(
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        z_ground: float,
        n_bays: int,
        include_start_post: bool = True,
        include_end_post: bool = True,
    ) -> None:
        dx_tot = x1 - x0
        dy_tot = y1 - y0
        run_len = math.hypot(dx_tot, dy_tot)
        if run_len < 0.3 or n_bays < 1:
            return
        ux, uy = dx_tot / run_len, dy_tot / run_len
        nx, ny = -uy, ux  # perpendicular normal for wide stabilizer base shoe
        bay_len = run_len / n_bays

        z_rail_lo = z_ground + 0.068
        z_rail_mid = z_ground + 0.125
        z_arch_spring = z_ground + 0.395
        r_arch = 0.115  # hoop half-width = 0.115 m -> hoop width 0.23 m, top Z = z_ground + 0.510 + tube_r = ~0.685

        for b in range(n_bays + 1):
            if (b == 0 and not include_start_post) or (b == n_bays and not include_end_post):
                continue
            px = x0 + ux * (b * bay_len)
            py = y0 + uy * (b * bay_len)
            # Heavy rectangular base stabilizer block resting solidly on curb/plaza
            yaw = math.atan2(uy, ux)
            root.box((px, py, z_ground + 0.028), (0.15, 0.26, 0.056), rail_shoe, local_yaw=yaw)
            root.box((px, py, z_ground + 0.062), (0.095, 0.11, 0.014), rail_shoe, local_yaw=yaw)
            # Vertical white square steel post + cap
            root.box((px, py, z_ground + 0.295), (0.056, 0.056, 0.46), rail_white, local_yaw=yaw)
            root.box((px, py, z_ground + 0.532), (0.066, 0.066, 0.018), rail_white, local_yaw=yaw)

        # Bays: double bottom tie rails + repeating inverted-U tubular hoops
        arch_angles = [math.pi * k / 6.0 for k in range(7)]  # 0 .. pi (7 points, 6 smooth arch chords)
        for b in range(n_bays):
            s_a = b * bay_len + 0.030
            s_b = (b + 1) * bay_len - 0.030
            if s_b - s_a < 0.20:
                continue
            ax, ay = x0 + ux * s_a, y0 + uy * s_a
            bx, by = x0 + ux * s_b, y0 + uy * s_b
            root.cylinder((ax, ay, z_rail_lo), (bx, by, z_rail_lo), 0.017, rail_white, segments=8)
            root.cylinder((ax, ay, z_rail_mid), (bx, by, z_rail_mid), 0.013, rail_white, segments=8)

            span = s_b - s_a
            n_hoops = max(1, int(round(span / 0.305)))
            pitch = span / n_hoops
            for h in range(n_hoops):
                sc = s_a + (h + 0.5) * pitch
                s_left = sc - r_arch
                s_right = sc + r_arch
                lx_a, ly_a = x0 + ux * s_left, y0 + uy * s_left
                rx_a, ry_a = x0 + ux * s_right, y0 + uy * s_right
                # Two vertical legs rising from lower rail to arch springline
                root.cylinder((lx_a, ly_a, z_rail_lo), (lx_a, ly_a, z_arch_spring), 0.0155, rail_white, segments=8)
                root.cylinder((rx_a, ry_a, z_rail_lo), (rx_a, ry_a, z_arch_spring), 0.0155, rail_white, segments=8)
                # Semicircular U-arch top from right leg (angle 0) over crown (pi/2) to left leg (pi)
                prev_pt = None
                for ang in arch_angles:
                    s_pt = sc + math.cos(ang) * r_arch
                    z_pt = z_arch_spring + math.sin(ang) * r_arch
                    cur_pt = (x0 + ux * s_pt, y0 + uy * s_pt, z_pt)
                    if prev_pt is not None:
                        root.cylinder(prev_pt, cur_pt, 0.0155, rail_white, segments=8)
                    prev_pt = cur_pt

    # East plaza curb guardrail: lx = -3.22, ly in [1.95, 17.60]
    build_arched_guardrail_run(-3.22, 1.95, -3.22, 17.60, z_ground=0.160, n_bays=6, include_start_post=True, include_end_post=True)
    # South plaza curb guardrail turning west: ly = 1.95, lx in [-28.00, -3.22]
    build_arched_guardrail_run(-28.00, 1.95, -3.22, 1.95, z_ground=0.160, n_bays=9, include_start_post=True, include_end_post=False)

    # Matching 798 low arched guardrails along south E-W sidewalk curb (ly = -12.16), leaving crossing gap opposite alley
    build_arched_guardrail_run(-27.80, -12.16, -5.20, -12.16, z_ground=0.150, n_bays=8)
    build_arched_guardrail_run(6.50, -12.16, 32.50, -12.16, z_ground=0.150, n_bays=9)

    # -------------------------------------------------------------------------
    # 6. NARROW ALLEY CURBS, SIDEWALKS, HEDGE PLANTER BED & E-W SIDEWALKS
    # -------------------------------------------------------------------------
    # Alley West curb & apron in front of Enjoy Art Museum east wall: lx in [-4.0, -3.1], ly in [20.0, 215.0], Z=0.15
    y_c = 20.0
    idx = 0
    while y_c < 214.99:
        yn = min(215.0, y_c + 1.0)
        cm = curb_granite if idx % 2 == 0 else curb_granite_alt
        box_xy(-3.32, -3.10, y_c + 0.005, yn - 0.005, -0.01, 0.153, cm)
        box_xy(-4.02, -3.325, y_c + 0.006, yn - 0.006, -0.01, 0.150, sw_tiles[idx % 3])
        y_c = yn
        idx += 1

    # Alley East curb & sidewalk: lx in [+4.3, +5.8], ly in [1.8, 215.0], Z=0.15
    y_c = 1.80
    while y_c < 214.99:
        yn = min(215.0, y_c + 1.2)
        cm = curb_granite if idx % 2 == 0 else curb_granite_alt
        box_xy(4.30, 4.52, y_c + 0.005, yn - 0.005, -0.01, 0.153, cm)
        box_xy(4.525, 5.82, y_c + 0.006, yn - 0.006, -0.01, 0.150, sw_tiles[idx % 3])
        y_c = yn
        idx += 1

    # Low brick planter bed edging on East sidewalk for env_traffic.py boxwood hedges (lx in [4.55, 5.35], ly in [6.5, 34.0])
    for hy0, hy1 in ((6.40, 14.30), (16.10, 34.10)):
        box_xy(4.51, 5.39, hy0, hy0 + 0.08, 0.150, 0.198, old_grey_brick)
        box_xy(4.51, 5.39, hy1 - 0.08, hy1, 0.150, 0.198, old_grey_brick)
        box_xy(4.51, 4.58, hy0 + 0.08, hy1 - 0.08, 0.150, 0.198, old_grey_brick)
        box_xy(5.32, 5.39, hy0 + 0.08, hy1 - 0.08, 0.150, 0.198, old_grey_brick)
        box_xy(4.58, 5.32, hy0 + 0.08, hy1 - 0.08, 0.150, 0.172, soil_dark)
    # Soil pad across the middle gap as well (flush at Z=0.158) so continuous or split hedge stays grounded
    box_xy(4.56, 5.34, 14.30, 16.10, 0.150, 0.158, sw_tiles[1])

    # E-W North-East sidewalk (lx in [4.3, 90.0], ly in [1.8, 4.2], Z=0.15)
    x_c = 5.82
    while x_c < 89.99:
        xn = min(90.0, x_c + 1.5)
        cm = curb_granite if idx % 2 == 0 else curb_granite_alt
        box_xy(x_c + 0.005, xn - 0.005, 1.80, 2.04, -0.01, 0.153, cm)
        box_xy(x_c + 0.006, xn - 0.006, 2.045, 4.22, -0.01, 0.150, sw_tiles[idx % 3])
        x_c = xn
        idx += 1
    # Corner curb filler at (4.3..5.82, 1.8..2.04)
    box_xy(4.52, 5.82, 1.80, 2.04, -0.01, 0.153, curb_granite)

    # E-W North-West sidewalk west of brick plaza (lx in [-140.0, -34.0], ly in [1.8, 5.2], Z=0.15)
    x_c = -140.0
    while x_c < -34.01:
        xn = min(-34.0, x_c + 1.5)
        cm = curb_granite if idx % 2 == 0 else curb_granite_alt
        box_xy(x_c + 0.005, xn - 0.005, 1.80, 2.04, -0.01, 0.153, cm)
        box_xy(x_c + 0.006, xn - 0.006, 2.045, 5.22, -0.01, 0.150, sw_tiles[idx % 3])
        x_c = xn
        idx += 1

    # E-W South sidewalk (lx in [-140.0, +90.0], ly in [-16.2, -12.0], Z=0.15)
    # With shared-elevation flush curb ramp at lx in [-32.6, -29.4] opposite the north plaza ramp
    x_c = -140.0
    while x_c < 89.99:
        xn = min(90.0, x_c + 1.5)
        cm = curb_granite if idx % 2 == 0 else curb_granite_alt
        if -32.61 <= x_c and xn <= -29.39:
            box_xy(x_c + 0.005, xn - 0.005, -12.24, -12.00, -0.01, 0.022, cm)
            box_xy(x_c + 0.006, xn - 0.006, -16.22, -13.20, -0.01, 0.150, sw_tiles[idx % 3])
        else:
            box_xy(x_c + 0.005, xn - 0.005, -12.24, -12.00, -0.01, 0.153, cm)
            box_xy(x_c + 0.006, xn - 0.006, -16.22, -12.245, -0.01, 0.150, sw_tiles[idx % 3])
        x_c = xn
        idx += 1

    # South curb ramp wedge at lx in [-32.6, -29.4], ly in [-13.20, -12.24]
    s_ramp_verts = [
        (-32.60, -12.24, 0.022),
        (-29.40, -12.24, 0.022),
        (-29.40, -13.20, 0.150),
        (-32.60, -13.20, 0.150),
        (-32.60, -12.24, 0.000),
        (-29.40, -12.24, 0.000),
        (-29.40, -13.20, 0.000),
        (-32.60, -13.20, 0.000),
    ]
    root.mesh(
        s_ramp_verts,
        [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (3, 0, 4, 7)],
        curb_granite,
    )

    # -------------------------------------------------------------------------
    # 7. CONTINUOUS YELLOW TACTILE PAVING (盲道 — unbroken strips + raised ribs)
    # -------------------------------------------------------------------------
    def build_tactile_strip_x(x_start: float, x_end: float, y_center: float, z_top: float) -> None:
        # Continuous solid base strip so no floating or broken gaps can ever occur
        box_xy(x_start, x_end, y_center - 0.19, y_center + 0.19, z_top - 0.012, z_top, tactile_yellow)
        # Raised directional guidance ribs every 0.09 m across Y
        for ry in (-0.11, -0.036, 0.036, 0.11):
            box_xy(x_start + 0.04, x_end - 0.04, y_center + ry - 0.014, y_center + ry + 0.014, z_top, z_top + 0.004, tactile_yellow)

    build_tactile_strip_x(-139.0, -34.02, 3.20, 0.154)
    build_tactile_strip_x(5.40, 89.20, 3.05, 0.154)
    build_tactile_strip_x(-139.0, 89.20, -13.55, 0.154)

    # -------------------------------------------------------------------------
    # 8. CURB-EDGE STORM DRAIN INLETS (收水口 — grouped locally, clean slots)
    # -------------------------------------------------------------------------
    def add_storm_drain(cx: float, cy: float, along_y: bool) -> None:
        if along_y:
            box_xy(cx - 0.16, cx + 0.16, cy - 0.36, cy + 0.36, -0.03, 0.004, drain_pit)
            box_xy(cx - 0.18, cx + 0.18, cy - 0.38, cy - 0.34, 0.0, 0.009, cast_iron)
            box_xy(cx - 0.18, cx + 0.18, cy + 0.34, cy + 0.38, 0.0, 0.009, cast_iron)
            for k in range(9):
                by = cy - 0.28 + k * 0.07
                box_xy(cx - 0.15, cx + 0.15, by - 0.013, by + 0.013, 0.004, 0.010, cast_iron_rib)
        else:
            box_xy(cx - 0.36, cx + 0.36, cy - 0.16, cy + 0.16, -0.03, 0.004, drain_pit)
            box_xy(cx - 0.38, cx - 0.34, cy - 0.18, cy + 0.18, 0.0, 0.009, cast_iron)
            box_xy(cx + 0.34, cx + 0.38, cy - 0.18, cy + 0.18, 0.0, 0.009, cast_iron)
            for k in range(9):
                bx = cx - 0.28 + k * 0.07
                box_xy(bx - 0.013, bx + 0.013, cy - 0.15, cy + 0.15, 0.004, 0.010, cast_iron_rib)

    # N-S narrow alley storm drains hugging west (-2.93) & east (+4.13) curbs
    for dy_pos in (11.5, 31.0, 54.0, 80.0, 110.0, 145.0, 182.0):
        add_storm_drain(-2.93, dy_pos, along_y=True)
    for dy_pos in (9.2, 27.5, 49.5, 74.0, 104.0, 138.0, 174.0):
        add_storm_drain(4.13, dy_pos, along_y=True)

    # E-W 706 North 1st St storm drains hugging north (+1.63) & south (-11.83) curbs
    for dx_pos in (-96.0, -64.0, -40.0, -18.0, -7.5, 11.5, 34.0, 62.0):
        add_storm_drain(dx_pos, 1.63, along_y=False)
    for dx_pos in (-92.0, -60.0, -37.0, -15.0, 2.0, 24.0, 54.0, 80.0):
        add_storm_drain(dx_pos, -11.83, along_y=False)
