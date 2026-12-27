"""Beichen West Rd ceremonial boulevard & Water Cube East Gate Plaza for BJ03 B04 oly.

Unified local metric ENU frame: `origin = (-6450.0, 8880.0, 0.0)`, `rotation_deg = 0.0`
(+X = East, +Y = North, +Z = Up, Beichen West Rd carriageway datum Z = 0.0 m).
HARD NORTH TILE BOUNDARY: world `Y <= 9000.0` corresponds to local `y <= +120.0 m`.
Every single vertex in this module is strictly bounded within `x in [-134.0, +342.0]`
and `y in [-158.0, +118.2]`.
"""

from __future__ import annotations

import math
from random import Random


def _dashed_y(
    root,
    x: float,
    y_start: float,
    y_end: float,
    dash: float,
    gap: float,
    width: float,
    z: float,
    mat: int,
) -> None:
    """North-South dashed white lane line along constant x."""
    period = dash + gap
    y = y_start
    while y < y_end - 0.3:
        ya = y
        yb = min(y + dash, y_end)
        root.box((x, 0.5 * (ya + yb), z - 0.001), (width, yb - ya, 0.002), mat)
        y += period


def _painted_band(root, x0: float, y0: float, x1: float, y1: float, width: float, z: float, mat: int) -> None:
    """Flat inlaid stone or paint ribbon quad at elevation z."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    if length < 1e-4:
        return
    nx, ny = -dy / length * (width * 0.5), dx / length * (width * 0.5)
    root.quad(
        (x0 - nx, y0 - ny, z),
        (x1 - nx, y1 - ny, z),
        (x1 + nx, y1 + ny, z),
        (x0 + nx, y0 + ny, z),
        mat,
    )


def _bike_stencil_ns(root, xc: float, yc: float, z: float, mat: int, dir_sign: float = -1.0) -> None:
    """Baked white non-motorized bicycle pavement symbol oriented along +/-Y."""
    for wy in (yc - 0.58, yc + 0.58):
        n = 12
        r_out, r_in = 0.36, 0.28
        for i in range(n):
            a0 = 2.0 * math.pi * i / n
            a1 = 2.0 * math.pi * (i + 1) / n
            root.quad(
                (xc + r_in * math.cos(a0), wy + r_in * math.sin(a0), z),
                (xc + r_out * math.cos(a0), wy + r_out * math.sin(a0), z),
                (xc + r_out * math.cos(a1), wy + r_out * math.sin(a1), z),
                (xc + r_in * math.cos(a1), wy + r_in * math.sin(a1), z),
                mat,
            )
    _painted_band(root, xc, yc - 0.58, xc + 0.20, yc, 0.07, z, mat)
    _painted_band(root, xc, yc - 0.58, xc - 0.28, yc - 0.16, 0.07, z, mat)
    _painted_band(root, xc + 0.20, yc, xc - 0.28, yc + 0.34, 0.07, z, mat)
    _painted_band(root, xc - 0.28, yc - 0.16, xc - 0.28, yc + 0.34, 0.07, z, mat)
    _painted_band(root, xc - 0.32, yc + 0.36, xc, yc + 0.58, 0.07, z, mat)
    ay0 = yc + dir_sign * 1.25
    ay1 = yc + dir_sign * 2.20
    _painted_band(root, xc, ay0, xc, ay1, 0.11, z, mat)
    root.poly3d(
        (
            (xc - 0.24, ay1, z),
            (xc + 0.24, ay1, z),
            (xc, ay1 + dir_sign * 0.62, z),
        ),
        mat,
    )


def _olympic_6_lantern_lamp(root, x: float, y: float, z_base: float, mats: dict[str, int]) -> None:
    """Signature Beijing Olympic silver-grey ceremonial street lamp with 2x3 glowing red lanterns."""
    # Stepped octagonal base pedestal & twin-spar silver mast (Z = z_base..10.2 m)
    root.cylinder((x, y, z_base), (x, y, z_base + 0.14), 0.26, mats["lamp_dark"], 8, smooth=False)
    root.cylinder((x, y, z_base + 0.14), (x, y, z_base + 0.98), 0.20, mats["lamp_dark"], 8, r2=0.16, smooth=False)
    root.cylinder((x, y, z_base + 0.98), (x, y, 10.10), 0.145, mats["lamp_silver"], 12, r2=0.080)
    # Architectural side fins along mast
    for s in (-1.0, 1.0):
        root.box((x + s * 0.11, y, 5.20), (0.032, 0.045, 8.20), mats["lamp_silver"])

    # Twin upswept LED luminaire arms across X (Z = 9.75..10.62 m, zero Y overhang past pole!)
    for side in (-1.0, 1.0):
        p0 = (x + side * 0.05, y, 9.75)
        p1 = (x + side * 0.95, y, 10.32)
        p2 = (x + side * 1.92, y, 10.60)
        root.beam(p0, p1, 0.072, 0.082, mats["lamp_silver"])
        root.beam(p1, p2, 0.060, 0.068, mats["lamp_silver"])
        root.beam((x + side * 0.06, y, 9.15), p1, 0.040, 0.044, mats["lamp_silver"])
        root.box((x + side * 2.10, y, 10.62), (0.68, 0.30, 0.10), mats["lamp_dark"])
        root.box((x + side * 2.12, y, 10.56), (0.52, 0.22, 0.024), mats["lamp_lens"])

    # Mid-height 2-column x 3-row traditional Chinese red lantern rack (Z = 2.90..4.32 m)
    # Diagonal 38-deg bracket orientation makes all 6 lanterns separate cleanly in both Main & Offset views!
    ux, uy = 0.615, 0.788
    span_r = 0.48
    for z_row in (2.98, 3.58, 4.18):
        root.beam(
            (x - ux * (span_r + 0.08), y - uy * (span_r + 0.08), z_row + 0.19),
            (x + ux * (span_r + 0.08), y + uy * (span_r + 0.08), z_row + 0.19),
            0.036,
            0.040,
            mats["lantern_gold"],
        )
        for side in (-1.0, 1.0):
            lx = x + side * ux * span_r
            ly = y + side * uy * span_r
            # Oblate glowing red lantern globe (3 stacked tapered rings, r_max = 0.235 m)
            root.cylinder((lx, ly, z_row - 0.15), (lx, ly, z_row - 0.05), 0.155, mats["lantern_red"], 14, r2=0.235)
            root.cylinder((lx, ly, z_row - 0.05), (lx, ly, z_row + 0.07), 0.235, mats["lantern_red"], 14, r2=0.235)
            root.cylinder((lx, ly, z_row + 0.07), (lx, ly, z_row + 0.16), 0.235, mats["lantern_red"], 14, r2=0.150)
            # Golden imperial top/bottom caps & hanging red-gold tassel
            root.cylinder((lx, ly, z_row + 0.16), (lx, ly, z_row + 0.20), 0.115, mats["lantern_gold"], 12)
            root.cylinder((lx, ly, z_row - 0.19), (lx, ly, z_row - 0.15), 0.115, mats["lantern_gold"], 12)
            root.cylinder((lx, ly, z_row - 0.29), (lx, ly, z_row - 0.19), 0.034, mats["lantern_gold"], 8)
    # Vertical scroll frame bars tying the 3 lantern tiers together
    for side in (-1.0, 1.0):
        fx = x + side * ux * (span_r + 0.07)
        fy = y + side * uy * (span_r + 0.07)
        root.cylinder((fx, fy, 2.94), (fx, fy, 4.38), 0.018, mats["lantern_gold"], 8)


def _plaza_gullwing_lamp(root, x: float, y: float, z_base: float, mats: dict[str, int]) -> None:
    """Signature Olympic Park 4-wing upward-sweeping high-mast plaza lamp (Z = 0.15..8.85 m)."""
    root.cylinder((x, y, z_base), (x, y, z_base + 0.16), 0.28, mats["plaza_dark"], 12)
    root.cylinder((x, y, z_base + 0.16), (x, y, 7.65), 0.175, mats["lamp_dark"], 12, r2=0.105)
    root.cylinder((x, y, 7.65), (x, y, 8.35), 0.125, mats["lamp_silver"], 10, r2=0.090)
    # 4 upward-sweeping gull-wing reflector fins at 45/135/225/315 deg
    for k in range(4):
        ang = (k + 0.5) * 0.5 * math.pi
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = (x + 0.10 * ca, y + 0.10 * sa, 7.55)
        p1 = (x + 0.72 * ca, y + 0.72 * sa, 8.15)
        p2 = (x + 1.32 * ca, y + 1.32 * sa, 8.82)
        root.beam(p0, p1, 0.08, 0.06, mats["lamp_dark"])
        root.beam(p1, p2, 0.34, 0.04, mats["wing_white"])
        root.beam((x + 0.10 * ca, y + 0.10 * sa, 7.95), p1, 0.045, 0.045, mats["lamp_silver"])
        root.box((x + 0.45 * ca, y + 0.45 * sa, 7.88), (0.20, 0.20, 0.12), mats["lamp_lens"])


def _stainless_queue_rail(root, x0: float, y0: float, x1: float, y1: float, z_base: float, mat_ss: int) -> None:
    """Low stainless-steel crowd queue barrier segment (H = 1.02 m)."""
    length = math.hypot(x1 - x0, y1 - y0)
    if length < 0.2:
        return
    n_posts = max(1, int(round(length / 1.8)))
    for i in range(n_posts + 1):
        t = i / n_posts
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        root.cylinder((px, py, z_base), (px, py, z_base + 1.02), 0.032, mat_ss, 10)
    root.beam((x0, y0, z_base + 0.98), (x1, y1, z_base + 0.98), 0.046, 0.046, mat_ss)
    root.beam((x0, y0, z_base + 0.18), (x1, y1, z_base + 0.18), 0.038, 0.038, mat_ss)
    n_pickets = max(2, int(round(length / 0.22)))
    for k in range(1, n_pickets):
        if k % int(max(2, round(n_pickets / n_posts))) == 0:
            continue
        t = k / n_pickets
        kx, ky = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        root.cylinder((kx, ky, z_base + 0.18), (kx, ky, z_base + 0.98), 0.014, mat_ss, 6)


def build_road(ir, root) -> None:
    """Build Beichen West Rd ceremonial boulevard and Water Cube East Gate granite plaza."""
    rng = Random(20260601)
    wear = Random(20260602)

    # --- Materials ---
    sub_ground = ir.mat("OLY_R_SubDatum", "#5a5853", kind="concrete", rough=0.90)
    asphalt_main = ir.mat("OLY_R_AsphaltMain", "#43474d", kind="asphalt", rough=0.81)
    asphalt_dark = ir.mat("OLY_R_AsphaltDark", "#393d43", kind="asphalt", rough=0.84)
    asphalt_light = ir.mat("OLY_R_AsphaltLight", "#4f535a", kind="asphalt", rough=0.85)
    asphalt_polish = ir.mat("OLY_R_AsphaltPolish", "#3c4046", kind="asphalt", rough=0.68)
    asphalt_sanded = ir.mat("OLY_R_AsphaltSanded", "#4d5158", kind="asphalt", rough=0.76)
    tar_seam = ir.mat("OLY_R_TarSeam", "#23262a", kind="asphalt", rough=0.62)
    bike_red = ir.mat("OLY_R_BikeTerracotta", "#6c3834", kind="asphalt", rough=0.80)

    paint_white = ir.mat("OLY_R_PaintWhite", "#e1ded4", kind="paint", rough=0.45)
    paint_yellow = ir.mat("OLY_R_PaintYellow", "#dca035", kind="paint", rough=0.44)

    kerb_a = ir.mat("OLY_R_GraniteKerbA", "#95938d", kind="stone", rough=0.68)
    kerb_b = ir.mat("OLY_R_GraniteKerbB", "#86847e", kind="stone", rough=0.72)
    pangu_flagstone = ir.mat("OLY_R_PanguWalk", "#a6a6a2", kind="stone", rough=0.72)
    bollard_stone = ir.mat("OLY_R_BollardStone", "#8f8e89", kind="stone", rough=0.66)
    tactile_yellow = ir.mat("OLY_R_TactileYellow", "#c49a3a", kind="stone", rough=0.65)

    plaza_tones = (
        ir.mat("OLY_R_Plaza0", "#9d9b96", kind="stone", rough=0.74),
        ir.mat("OLY_R_Plaza1", "#92908b", kind="stone", rough=0.76),
        ir.mat("OLY_R_Plaza2", "#a8a6a0", kind="stone", rough=0.72),
    )
    plaza_inlay = ir.mat("OLY_R_PlazaInlay", "#bab7af", kind="stone", rough=0.68)
    plaza_dark = ir.mat("OLY_R_PlazaTrim", "#75736e", kind="stone", rough=0.70)

    iron_black = ir.mat("OLY_R_MedianIron", "#24282d", kind="metal", rough=0.42, metal=0.62)
    winter_hedge = ir.mat("OLY_R_MedianHedge", "#4b4336", kind="leaf", rough=0.84)
    median_soil = ir.mat("OLY_R_MedianSoil", "#463e33", kind="concrete", rough=0.94)

    lamp_silver = ir.mat("OLY_R_LampSilver", "#b2b8be", kind="metal", rough=0.34, metal=0.68)
    lamp_dark = ir.mat("OLY_R_LampDark", "#353a41", kind="metal", rough=0.42, metal=0.58)
    lamp_lens = ir.mat("OLY_R_LampLens", "#ebf1f5", kind="glass", rough=0.14, emit=0.18)
    lantern_red = ir.mat("OLY_R_LanternRed", "#c82323", kind="paint", rough=0.34, emit=0.35)
    lantern_gold = ir.mat("OLY_R_LanternGold", "#e2b646", kind="metal", rough=0.30, metal=0.68)
    wing_white = ir.mat("OLY_R_WingWhite", "#e8ecee", kind="paint", rough=0.28, metal=0.18)

    stainless = ir.mat("OLY_R_Stainless", "#c4cacf", kind="metal", rough=0.26, metal=0.78)
    bin_green = ir.mat("OLY_R_BinGreen", "#2a6948", kind="paint", rough=0.36, metal=0.20)
    bin_blue = ir.mat("OLY_R_BinBlue", "#255e9c", kind="paint", rough=0.36, metal=0.20)

    sign_blue = ir.mat("OLY_R_SignBlue", "#1f5294", kind="paint", rough=0.34, metal=0.12)
    sign_white = ir.mat("OLY_R_SignWhite", "#efede7", kind="paint", rough=0.30, metal=0.06)

    kiosk_blue = ir.mat("OLY_R_KioskBlue", "#2674b8", kind="paint", rough=0.32, metal=0.16)
    kiosk_white = ir.mat("OLY_R_KioskWhite", "#eeede8", kind="paint", rough=0.30, metal=0.10)
    kiosk_glass = ir.mat("OLY_R_KioskGlass", "#253844", kind="glass", rough=0.09, metal=0.12)
    cast_iron = ir.mat("OLY_R_CastIron", "#36393d", kind="metal", rough=0.56, metal=0.65)

    mats = {
        "lamp_silver": lamp_silver,
        "lamp_dark": lamp_dark,
        "lamp_lens": lamp_lens,
        "lantern_red": lantern_red,
        "lantern_gold": lantern_gold,
        "plaza_dark": plaza_dark,
        "wing_white": wing_white,
    }

    # =========================================================================
    # 1. CONTINUOUS GROUND SUB-BASE DATUM (x in [-134, +342], y in [-158, +118.2], top Z = -0.02 m)
    # =========================================================================
    gx_edges = (-134.0, -40.0, 45.0, 140.0, 235.0, 342.0)
    gy_edges = (-158.0, -90.0, -20.0, 50.0, 118.2)
    for xa, xb in zip(gx_edges[:-1], gx_edges[1:]):
        for ya, yb in zip(gy_edges[:-1], gy_edges[1:]):
            root.box((0.5 * (xa + xb), 0.5 * (ya + yb), -0.14), (xb - xa, yb - ya, 0.24), sub_ground)

    # =========================================================================
    # 2. ZONE A — BEICHEN WEST RD CEREMONIAL BOULEVARD (y in [-156.0, +118.0])
    # =========================================================================
    y0_rd, y1_rd = -156.0, 118.0
    rd_len = y1_rd - y0_rd
    rd_ym = 0.5 * (y0_rd + y1_rd)
    n_rd_seg = 12
    dy_rd = rd_len / n_rd_seg

    # Segmented carriageway asphalt across x in [-17.5, +24.5], y in [-156.0, +118.0], top Z = 0.0 m
    for i in range(n_rd_seg):
        ym = y0_rd + (i + 0.5) * dy_rd
        root.box((-6.65, ym, -0.03), (21.70, dy_rd, 0.06), asphalt_main)
        root.box((17.15, ym, -0.03), (14.70, dy_rd, 0.06), asphalt_main)

    # Dark-terracotta/reddish non-motorized bicycle carpet (#6c3834, x in [-16.8, -12.4], Z = 0.0028 m)
    root.box((-14.60, rd_ym, 0.0014), (4.40, rd_len - 0.4, 0.0028), bike_red)
    root.box((-16.84, rd_ym, 0.0034), (0.14, rd_len - 0.4, 0.0020), paint_white)
    root.box((-12.36, rd_ym, 0.0034), (0.14, rd_len - 0.4, 0.0020), paint_white)
    root.box((-11.88, rd_ym, 0.0034), (0.16, rd_len - 0.4, 0.0020), paint_white)
    for by_st in (-108.0, -56.0, -28.0, 14.0, 56.0, 98.0):
        _bike_stencil_ns(root, -14.60, by_st, 0.0052, paint_white, dir_sign=-1.0)

    # Side-driveway zebra crosswalk across west bike lane at y in [-24.0, -17.0]
    for z_idx in range(7):
        zx = -17.0 + z_idx * 0.78
        root.box((zx, -20.5, 0.0044), (0.42, 6.80, 0.0020), paint_white)

    # Tonal asphalt repair overlays, longitudinal joints, tire polish ribbons & tar cracks
    for px, py, pw, pl, pmat in (
        (-6.1, -72.0, 3.4, 20.0, asphalt_dark),
        (-2.1, -24.0, 3.5, 18.0, asphalt_light),
        (1.7, 16.0, 3.3, 21.0, asphalt_dark),
        (-9.6, 44.0, 3.4, 22.0, asphalt_light),
        (-2.1, 78.0, 3.5, 19.0, asphalt_dark),
        (13.5, -42.0, 3.4, 22.0, asphalt_light),
        (17.2, 18.0, 3.4, 24.0, asphalt_dark),
    ):
        root.box((px, py, 0.0007), (pw, pl, 0.0014), pmat)

    for xc in (-9.6, -5.9, -2.1, 1.7, 13.5, 17.2, 20.9):
        for dx_t in (-0.84, 0.84):
            for y_s in (-118.0, -58.0, -4.0, 52.0):
                xx = xc + dx_t + wear.uniform(-0.05, 0.05)
                verts = []
                n_pts = 12
                for j in range(n_pts):
                    hw = wear.uniform(0.08, 0.19) if 0 < j < n_pts - 1 else 0.02
                    xx += wear.uniform(-0.025, 0.025)
                    yy = y_s + j * 3.4 + wear.uniform(-0.4, 0.4)
                    verts.extend(((xx - hw, yy, 0.0018), (xx + hw, yy, 0.0018)))
                faces = [(k, k + 2, k + 3, k + 1) for k in range(0, 2 * (n_pts - 1), 2)]
                rmats = [wear.choice((asphalt_polish, asphalt_polish, asphalt_sanded)) for _ in faces]
                root.mesh(verts, faces, rmats)

    for px, py, dx, dy, steps in (
        (-4.2, -42.0, 0.022, 0.54, 30),
        (-1.1, -18.0, -0.020, 0.50, 28),
        (-7.8, -8.0, 0.024, 0.48, 26),
        (1.4, -30.0, -0.34, 0.02, 11),
    ):
        for _ in range(steps):
            qx = px + dx + wear.uniform(-0.04, 0.04)
            qy = py + dy + wear.uniform(-0.045, 0.045)
            root.beam((px, py, 0.0022), (qx, qy, 0.0022), wear.uniform(0.014, 0.028), 0.0012, tar_seam)
            px, py = qx, qy

    # West Main Carriageway (x in [-11.5, +4.2], 4 lanes) & East Main Carriageway (x in [+9.8, +24.5], 4 lanes)
    for x_div in (-7.85, -4.05, -0.25, 11.75, 15.35, 19.05):
        _dashed_y(root, x_div, -154.0, 115.0, 4.0, 6.0, 0.15, 0.0044, paint_white)
    for x_edge in (-11.35, 3.88, 10.12, 22.75, 24.18):
        root.box((x_edge, rd_ym, 0.0034), (0.16, rd_len - 1.0, 0.0020), paint_white)

    # Central Median (x in [+4.2, +9.8], y in [-154.0, +117.8]): granite curb, ornamental iron fence & winter hedges
    med_y0, med_y1 = -154.0, 117.8
    med_len = med_y1 - med_y0
    med_ym = 0.5 * (med_y0 + med_y1)
    root.box((7.00, med_ym, 0.08), (5.20, med_len, 0.16), median_soil)
    for k in range(136):
        ky = med_y0 + (k + 0.5) * (med_len / 136.0)
        km = kerb_a if k % 2 == 0 else kerb_b
        root.box((4.32, ky, 0.082), (0.24, 1.96, 0.164), km)
        root.box((9.68, ky, 0.082), (0.24, 1.96, 0.164), km)
    # Winter brownish-olive pruned boxwood hedge rows (#4b4336) flanking center wrought-iron fence
    root.box((5.45, med_ym, 0.46), (1.65, med_len - 1.2, 0.60), winter_hedge)
    root.box((8.55, med_ym, 0.46), (1.65, med_len - 1.2, 0.60), winter_hedge)
    # Black ornamental iron picket fence along x = +7.00 (Z = 0.16..1.15 m)
    root.box((7.00, med_ym, 1.09), (0.055, med_len - 0.8, 0.048), iron_black)
    root.box((7.00, med_ym, 0.28), (0.050, med_len - 0.8, 0.044), iron_black)
    n_mf = int(round((med_len - 1.0) / 2.6))
    for i in range(n_mf + 1):
        fy = med_y0 + 0.5 + (med_len - 1.0) * (i / n_mf)
        root.box((7.00, fy, 0.67), (0.09, 0.09, 1.02), iron_black)
        root.box((7.00, fy, 1.21), (0.12, 0.12, 0.07), lantern_gold)
        if i < n_mf:
            step_f = (med_len - 1.0) / n_mf
            for p_i in range(1, 12):
                py_i = fy + step_f * (p_i / 12.0)
                root.box((7.00, py_i, 0.69), (0.026, 0.026, 0.84), iron_black)

    # Pangu West Sidewalk & Forecourt Promenade (x in [-42.0, -17.5], Z = +0.15 m)
    # Includes sloped driveway cuts at y in [-24.5, -16.8] and y in [+20.5, +30.5] (grounds black sedan @ (-19.5,23,0.06)!)
    west_walk_spans = ((-156.0, -24.5), (-16.8, 20.5), (30.5, 118.0))
    for ya_w, yb_w in west_walk_spans:
        ym_w = 0.5 * (ya_w + yb_w)
        sl_w = yb_w - ya_w
        root.box((-21.0, ym_w, 0.075), (7.0, sl_w, 0.150), pangu_flagstone)
        n_k = max(1, int(round(sl_w / 1.8)))
        st_k = sl_w / n_k
        for idx_k in range(n_k):
            ky = ya_w + (idx_k + 0.5) * st_k
            root.box((-17.62, ky, 0.076), (0.24, st_k - 0.02, 0.152), kerb_a if idx_k % 2 == 0 else kerb_b)
            if idx_k % 8 == 3:
                root.box((-17.28, ky, 0.004), (0.34, 0.68, 0.006), cast_iron)
    # Continuous Pangu inner forecourt apron (x in [-134.0, -23.0], y in [-156.0, +118.0], Z = +0.15 m)
    for xa_p, xb_p in ((-134.0, -78.5), (-78.5, -23.0)):
        for i in range(6):
            ym_p = y0_rd + (i + 0.5) * (rd_len / 6.0)
            root.box((0.5 * (xa_p + xb_p), ym_p, 0.075), (xb_p - xa_p, rd_len / 6.0, 0.150), pangu_flagstone)

    # Sloped driveway ramps at y in [-24.5, -16.8] and y in [+20.5, +30.5] (x: -17.5 @ Z=0 -> -23.0 @ Z=0.15)
    for ya_r, yb_r in ((-24.5, -16.8), (20.5, 30.5)):
        root.quad((-17.5, ya_r, 0.002), (-17.5, yb_r, 0.002), (-23.0, yb_r, 0.150), (-23.0, ya_r, 0.150), kerb_a)

    # Tactile blind-path strip & grey stone bollards (H = 0.65 m every 4.5 m at x = -21.2, skipping driveways)
    for ya_w, yb_w in west_walk_spans:
        root.box((-20.1, 0.5 * (ya_w + yb_w), 0.1525), (0.38, yb_w - ya_w - 0.6, 0.003), tactile_yellow)
        by_cur = ya_w + 1.5
        while by_cur <= yb_w - 1.5:
            root.cylinder((-21.2, by_cur, 0.15), (-21.2, by_cur, 0.76), 0.145, bollard_stone, 12)
            root.cylinder((-21.2, by_cur, 0.76), (-21.2, by_cur, 0.81), 0.125, kerb_a, 12, r2=0.08)
            by_cur += 4.5

    # Twin-bin stainless-steel recycling trash receptacles on Pangu sidewalk (foreground of OLY_02_facade!)
    for rx, ry in ((-18.1, -8.2), (-18.1, 7.5)):
        root.box((rx, ry, 0.18), (0.44, 0.98, 0.06), lamp_dark)
        root.box((rx, ry - 0.23, 0.58), (0.38, 0.42, 0.74), stainless)
        root.box((rx, ry + 0.23, 0.58), (0.38, 0.42, 0.74), stainless)
        root.box((rx + 0.195, ry - 0.23, 0.55), (0.015, 0.30, 0.42), bin_blue)
        root.box((rx + 0.195, ry + 0.23, 0.55), (0.015, 0.30, 0.42), bin_green)
        root.box((rx, ry, 1.01), (0.46, 1.04, 0.06), lamp_dark)

    # Signature Olympic 6-Red-Lantern Ceremonial Street Lamps along West & East curbs
    # Foreground hero lamp placed at (-17.75, -9.5) on west curb (lower-left of Main, clear of trees & bike lane!)
    west_lamp_ys = (-132.0, -104.0, -76.0, -48.0, -9.5, 15.5, 36.5, 69.5, 92.0, 113.5)
    east_lamp_ys = (-132.0, -104.0, -76.0, -48.0, -20.0, 8.0, 36.0, 64.0, 92.0, 113.5)
    for ly in west_lamp_ys:
        _olympic_6_lantern_lamp(root, -17.75, ly, 0.15, mats)
    for ly in east_lamp_ys:
        _olympic_6_lantern_lamp(root, 25.20, ly, 0.15, mats)

    # East Sidewalk & Olympic Park Belt (x in [+24.5, +110.0], y in [-154.0, +118.0], Z = +0.15 m)
    for k in range(136):
        ky = -154.0 + (k + 0.5) * (272.0 / 136.0)
        root.box((24.62, ky, 0.076), (0.24, 1.96, 0.152), kerb_a if k % 2 == 0 else kerb_b)
    for xa_e, xb_e in ((24.5, 67.0), (67.0, 110.0)):
        for i in range(6):
            ym_e = -154.0 + (i + 0.5) * (272.0 / 6.0)
            root.box((0.5 * (xa_e + xb_e), ym_e, 0.075), (xb_e - xa_e, 272.0 / 6.0, 0.150), plaza_tones[i % 3])
    root.box((28.2, -18.0, 0.1525), (0.38, 270.0, 0.003), tactile_yellow)

    # Overhead Silver Multi-Panel Traffic Sign Gantry at y = +86.0 spanning x in [-12.2, +25.0] (Z = 6.2 m)
    gy_gan = 86.0
    for gx_col in (-12.1, 7.0, 24.9):
        z_b = 0.15 if gx_col != -12.1 else 0.0
        root.box((gx_col, gy_gan, z_b + 0.08), (0.48, 0.48, 0.16), lamp_dark)
        root.cylinder((gx_col, gy_gan, z_b + 0.16), (gx_col, gy_gan, 7.05), 0.19, lamp_silver, 10)
    for z_ch in (5.82, 6.64):
        root.cylinder((-12.1, gy_gan, z_ch), (24.9, gy_gan, z_ch), 0.095, lamp_silver, 10)
    for tx_g in range(-11, 25, 2):
        root.beam((float(tx_g), gy_gan, 5.82), (float(tx_g), gy_gan, 6.64), 0.05, 0.05, lamp_silver)
        if tx_g < 23:
            root.beam((float(tx_g), gy_gan, 5.82), (float(tx_g + 2), gy_gan, 6.64), 0.04, 0.04, lamp_silver)

    # Blue highway direction panels (#1f5294) on gantry facing -Y (visible ahead in Offset OLY_02_axis!)
    for sx_p, sw_p, label_top, label_bot in (
        (-3.6, 6.4, "北四环中路  盘古大观", "奥林匹克公园"),
        (16.8, 5.8, "国家体育场  水立方", "北辰西路  直行"),
    ):
        root.box((sx_p, gy_gan - 0.14, 6.24), (sw_p, 0.05, 2.08), lamp_silver)
        root.box((sx_p, gy_gan - 0.175, 6.24), (sw_p - 0.04, 0.025, 2.04), sign_blue)
        yf_g = gy_gan - 0.195
        root.box((sx_p, yf_g, 7.18), (sw_p - 0.20, 0.014, 0.05), sign_white)
        root.box((sx_p, yf_g, 5.30), (sw_p - 0.20, 0.014, 0.05), sign_white)
        root.box((sx_p - 0.5 * sw_p + 0.11, yf_g, 6.24), (0.05, 0.014, 1.92), sign_white)
        root.box((sx_p + 0.5 * sw_p - 0.11, yf_g, 6.24), (0.05, 0.014, 1.92), sign_white)
        root.text_3d(label_top, (sx_p, yf_g + 0.004, 6.62), 0.34, sign_white, local_yaw=0.0, max_width=sw_p - 0.5, depth=0.022)
        root.text_3d(label_bot, (sx_p, yf_g + 0.004, 5.84), 0.32, sign_white, local_yaw=0.0, max_width=sw_p - 0.5, depth=0.022)

    # =========================================================================
    # 3. ZONE B — WATER CUBE EAST GATE CEREMONIAL GRANITE PLAZA (OLY_03_WaterCube)
    # =========================================================================
    # Perimeter plinth apron under Water Cube footprint (x in [+110.0, +230.0], top Z = +0.145 m)
    for xa_m, xb_m in ((110.0, 170.0), (170.0, 230.0)):
        for ya_m, yb_m in ((-115.0, 0.0), (0.0, 117.5)):
            root.box((0.5 * (xa_m + xb_m), 0.5 * (ya_m + yb_m), 0.0725), (xb_m - xa_m, yb_m - ya_m, 0.145), plaza_tones[1])

    # Main Water Cube East Plaza (x in [+230.0, +340.0], y in [-115.0, +117.5], top Z = +0.150 m)
    px_cuts = (230.0, 257.5, 285.0, 312.5, 340.0)
    py_cuts = (-115.0, -57.0, 1.0, 59.0, 117.5)
    for i, (xa, xb) in enumerate(zip(px_cuts[:-1], px_cuts[1:])):
        for j, (ya, yb) in enumerate(zip(py_cuts[:-1], py_cuts[1:])):
            root.box((0.5 * (xa + xb), 0.5 * (ya + yb), 0.075), (xb - xa, yb - ya, 0.150), plaza_tones[(i + j) % 3])

    # Fine 3.6 m multi-tone ceremonial granite flagstone bands across camera foreground/midground
    for ix in range(18):
        fx = 233.8 + ix * 3.6
        for iy in range(26):
            fy = -44.0 + iy * 3.6
            tmat = plaza_tones[(ix * 3 + iy) % 3]
            root.box((fx, fy, 0.1508), (3.54, 3.54, 0.0016), tmat)

    # Sweeping diagonal light-stone ceremonial inlaid bands (#bab7af) across East Gate Plaza
    for x0_b, y0_b, x1_b, y1_b, bw_b in (
        (296.0, -34.0, 236.0, -8.0, 1.15),
        (298.0, -14.0, 236.0, 4.0, 1.25),
        (296.0, 10.0, 236.0, 18.0, 1.15),
        (244.0, -42.0, 288.0, 56.0, 1.10),
        (262.0, -44.0, 304.0, 48.0, 1.05),
    ):
        _painted_band(root, x0_b, y0_b, x1_b, y1_b, bw_b, 0.1528, plaza_inlay)

    # Semi-circular light-granite entrance apron at Water Cube East 1 Gate (center=(234.5, 1.0), r=13.5 m)
    cx_ap, cy_ap = 234.5, 1.0
    n_arc = 20
    apron_pts_outer = [(cx_ap, cy_ap - 14.1)]
    apron_pts_inner = [(cx_ap, cy_ap - 13.5)]
    for k in range(n_arc + 1):
        ang = -0.5 * math.pi + math.pi * (k / n_arc)
        apron_pts_outer.append((cx_ap + 14.1 * math.cos(ang), cy_ap + 14.1 * math.sin(ang)))
        apron_pts_inner.append((cx_ap + 13.5 * math.cos(ang), cy_ap + 13.5 * math.sin(ang)))
    apron_pts_outer.append((cx_ap, cy_ap + 14.1))
    apron_pts_inner.append((cx_ap, cy_ap + 13.5))
    root.prism(apron_pts_outer, 0.150, 0.1535, plaza_dark)
    root.prism(apron_pts_inner, 0.1535, 0.1560, plaza_inlay)

    # Low stainless-steel crowd queue barriers (H = 1.02 m) in front of East 1 Gate (x in [234.5, 238.5], y in [-9, +11])
    for y_q0, y_q1 in ((-9.0, -1.6), (3.6, 11.0)):
        _stainless_queue_rail(root, 238.4, y_q0, 238.4, y_q1, 0.156, stainless)
        _stainless_queue_rail(root, 236.2, y_q0 + 0.6, 236.2, y_q1 - 0.6, 0.156, stainless)
        _stainless_queue_rail(root, 234.6, y_q0, 238.4, y_q0, 0.156, stainless)
        _stainless_queue_rail(root, 234.6, y_q1, 238.4, y_q1, 0.156, stainless)

    # 5 Signature Olympic Multi-Wing Plaza High-Mast Lamps (to the right of Water Cube in OLY_03_WaterCube)
    for px_l, py_l in ((248.0, 24.0), (248.0, 42.0), (248.0, 60.0), (266.0, 28.0), (266.0, 52.0)):
        _plaza_gullwing_lamp(root, px_l, py_l, 0.15, mats)

    # Small Blue-and-White Visitor Service Kiosk at (x = +256.0, y = +46.0, Z = 0.15..3.10 m)
    kx, ky = 256.0, 46.0
    root.box((kx, ky, 0.21), (3.40, 2.70, 0.12), plaza_dark)
    root.box((kx, ky, 0.72), (3.00, 2.30, 0.90), kiosk_blue)
    root.box((kx, ky, 1.12), (3.04, 2.34, 0.10), kiosk_white)
    root.box((kx, ky, 1.82), (2.92, 2.22, 1.32), kiosk_glass)
    for dx_k in (-1.45, 0.0, 1.45):
        for dy_k in (-1.10, 1.10):
            root.box((kx + dx_k, ky + dy_k, 1.82), (0.10, 0.10, 1.34), kiosk_white)
    # Overhanging white roof fascia & sky-blue Olympic crown frieze facing the plaza
    root.box((kx, ky, 2.62), (3.48, 2.78, 0.24), kiosk_white)
    root.box((kx, ky, 2.88), (3.18, 2.48, 0.30), kiosk_blue)
    root.box((kx, ky, 3.06), (3.26, 2.56, 0.08), kiosk_white)
    root.text_3d("游客服务", (kx, ky - 1.25, 2.88), 0.20, sign_white, local_yaw=0.0, max_width=2.4, depth=0.02)
    root.text_3d("游客服务", (kx + 1.60, ky, 2.88), 0.20, sign_white, local_yaw=0.5 * math.pi, max_width=2.0, depth=0.02)


build = build_road
