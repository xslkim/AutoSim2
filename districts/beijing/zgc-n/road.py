"""North 4th Ring West Rd (Zhongguancun No.1 Bridge Service Rd) corridor for BJ03 B01 zgc-n.

Authored in the unified local metric ENU frame `origin = (-12900.0, 8140.0, 0.0)`,
`rotation_deg = 0.0` (+X = East, +Y = North, +Z = Up, carriageway datum Z = 0.0 m).
All vertices stay strictly inside local `x in [-98.6, +280.2]` and `y in [-138.0, +125.0]`.
"""

from __future__ import annotations

import math
from random import Random


def _painted_line(root, x0: float, y0: float, x1: float, y1: float, width: float, z: float, mat: int) -> None:
    """Flat road-marking quad ribbon at elevation z."""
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


def _dashed_x(
    root,
    x_start: float,
    x_end: float,
    y: float,
    dash: float,
    gap: float,
    width: float,
    z: float,
    mat: int,
    skip_ranges: tuple[tuple[float, float], ...] = (),
) -> None:
    """East-West dashed lane marking line along constant y."""
    period = dash + gap
    x = x_start
    while x < x_end - 0.2:
        xa = x
        xb = min(x + dash, x_end)
        xm = 0.5 * (xa + xb)
        if not any(lo <= xm <= hi for lo, hi in skip_ranges):
            root.box((xm, y, z - 0.001), (xb - xa, width, 0.002), mat)
        x += period


def _pavement_arrow_eb(root, xc: float, yc: float, z: float, mat: int, right_branch: bool = False) -> None:
    """GB 5768 Eastbound (+X) elongated straight or straight+right pavement arrow."""
    # Main straight shaft (x from xc - 2.5 to xc + 0.7) & arrowhead (xc + 0.7 to xc + 2.5)
    root.quad((xc - 2.50, yc - 0.09, z), (xc + 0.75, yc - 0.09, z), (xc + 0.75, yc + 0.09, z), (xc - 2.50, yc + 0.09, z), mat)
    root.poly3d(((xc + 0.65, yc - 0.34, z), (xc + 2.55, yc, z), (xc + 0.65, yc + 0.34, z)), mat)
    if right_branch:
        # Right-turn (-Y) spur branching from mid-shaft
        root.quad(
            (xc - 0.95, yc - 0.08, z),
            (xc - 0.35, yc - 0.08, z),
            (xc + 0.32, yc - 0.62, z),
            (xc - 0.22, yc - 0.62, z),
            mat,
        )
        root.poly3d(
            (
                (xc - 0.42, yc - 0.58, z),
                (xc + 0.62, yc - 0.58, z),
                (xc + 0.22, yc - 1.16, z),
            ),
            mat,
        )


def _bike_stencil_eb(root, xc: float, yc: float, z: float, mat: int) -> None:
    """Baked white non-motorized lane bicycle pavement symbol + forward arrow (+X)."""
    for wx in (xc - 0.62, xc + 0.62):
        n = 12
        r_out, r_in = 0.38, 0.30
        for i in range(n):
            a0 = 2.0 * math.pi * i / n
            a1 = 2.0 * math.pi * (i + 1) / n
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            root.quad(
                (wx + r_in * c0, yc + r_in * s0, z),
                (wx + r_out * c0, yc + r_out * s0, z),
                (wx + r_out * c1, yc + r_out * s1, z),
                (wx + r_in * c1, yc + r_in * s1, z),
                mat,
            )
    # Frame tubes, handlebars & saddle
    rear = (xc - 0.62, yc)
    bb = (xc - 0.08, yc - 0.24)
    seat = (xc - 0.24, yc + 0.34)
    head = (xc + 0.42, yc + 0.32)
    front = (xc + 0.62, yc)
    for p0, p1 in ((rear, bb), (rear, seat), (bb, seat), (seat, head), (bb, head), (head, front)):
        _painted_line(root, p0[0], p0[1], p1[0], p1[1], 0.075, z, mat)
    _painted_line(root, seat[0] - 0.16, seat[1] + 0.05, seat[0] + 0.12, seat[1] + 0.05, 0.08, z, mat)
    _painted_line(root, head[0] - 0.08, head[1] + 0.18, head[0] + 0.14, head[1] + 0.14, 0.08, z, mat)
    # Forward directional mini-arrow ahead of bike
    _painted_line(root, xc + 1.35, yc, xc + 2.35, yc, 0.11, z, mat)
    root.poly3d(((xc + 2.28, yc - 0.24, z), (xc + 2.95, yc, z), (xc + 2.28, yc + 0.24, z)), mat)


def _w_beam_run(
    root,
    x0: float,
    x1: float,
    y_face: float,
    side_sign: float,
    z_centers: tuple[float, ...],
    post_step: float,
    z_ground: float,
    steel_mat: int,
    dark_mat: int,
    skip_ranges: tuple[tuple[float, float], ...] = (),
) -> None:
    """Corrugated W-beam galvanized guardrail run with posts and double-rib profile."""
    # Split continuous rail across any pier exclusion intervals
    cuts = [x0, x1]
    for lo, hi in skip_ranges:
        if x0 < lo < x1:
            cuts.append(lo)
        if x0 < hi < x1:
            cuts.append(hi)
    cuts = sorted(set(cuts))

    z_top = max(z_centers) + 0.13
    for xa, xb in zip(cuts[:-1], cuts[1:]):
        xm = 0.5 * (xa + xb)
        span = xb - xa
        if span < 0.45 or any(lo <= xm <= hi for lo, hi in skip_ranges):
            continue
        for zc in z_centers:
            # Upper/lower outer corrugation ribs + recessed center valley
            root.box((xm, y_face + side_sign * 0.022, zc + 0.068), (span, 0.042, 0.056), steel_mat)
            root.box((xm, y_face + side_sign * 0.022, zc - 0.068), (span, 0.042, 0.056), steel_mat)
            root.box((xm, y_face - side_sign * 0.004, zc), (span, 0.028, 0.095), dark_mat)
        # Vertical steel posts behind rail
        n_posts = max(1, int(round(span / post_step)))
        for idx in range(n_posts + 1):
            px = xa + span * (idx / n_posts)
            ph = z_top - z_ground
            root.box((px, y_face - side_sign * 0.065, z_ground + ph * 0.5), (0.095, 0.105, ph), steel_mat)
            for zc in z_centers:
                root.box((px, y_face - side_sign * 0.025, zc), (0.08, 0.05, 0.12), dark_mat)


def _municipal_white_fence(
    root,
    x0: float,
    x1: float,
    y_center: float,
    z_base: float,
    rail_mat: int,
    foot_mat: int,
    skip_ranges: tuple[tuple[float, float], ...] = (),
) -> None:
    """Beijing off-white/tan slotted separator guardrail on raised main-service island."""
    bay = 2.75
    n_bays = max(1, int(round((x1 - x0) / bay)))
    step = (x1 - x0) / n_bays
    for i in range(n_bays):
        xa = x0 + i * step
        xb = xa + step
        xm = 0.5 * (xa + xb)
        if any(lo <= xm <= hi for lo, hi in skip_ranges):
            continue
        root.box((xa, y_center, z_base + 0.03), (0.14, 0.22, 0.06), foot_mat)
        root.box((xa, y_center, z_base + 0.45), (0.075, 0.075, 0.84), rail_mat)
        root.box((xa, y_center, z_base + 0.89), (0.095, 0.095, 0.045), rail_mat)
        root.box((xm, y_center, z_base + 0.81), (step, 0.054, 0.052), rail_mat)
        root.box((xm, y_center, z_base + 0.16), (step, 0.048, 0.046), rail_mat)
        for p in range(1, 11):
            px = xa + step * (p / 11.0)
            root.box((px, y_center, z_base + 0.485), (0.024, 0.030, 0.61), rail_mat)
    if not any(lo <= x1 <= hi for lo, hi in skip_ranges):
        root.box((x1, y_center, z_base + 0.03), (0.14, 0.22, 0.06), foot_mat)
        root.box((x1, y_center, z_base + 0.45), (0.075, 0.075, 0.84), rail_mat)
        root.box((x1, y_center, z_base + 0.89), (0.095, 0.095, 0.045), rail_mat)


def _golden_bicycle_fence(
    root,
    x0: float,
    x1: float,
    y_center: float,
    z_base: float,
    gold_mat: int,
    bronze_mat: int,
) -> None:
    """Beijing golden-champagne slotted motor/bike separator guardrail (ZGC_01_facade signature)."""
    bay = 2.60
    n_bays = max(1, int(round((x1 - x0) / bay)))
    step = (x1 - x0) / n_bays
    for i in range(n_bays + 1):
        px = x0 + i * step
        # Transverse cast saddle base + bronze collar + golden square post + Beijing finial crown
        root.box((px, y_center, z_base + 0.026), (0.20, 0.34, 0.052), bronze_mat)
        root.box((px, y_center, z_base + 0.070), (0.12, 0.14, 0.042), gold_mat)
        root.box((px, y_center, z_base + 0.465), (0.084, 0.084, 0.79), gold_mat)
        root.box((px, y_center, z_base + 0.875), (0.112, 0.112, 0.036), gold_mat)
        root.box((px, y_center, z_base + 0.912), (0.074, 0.074, 0.042), gold_mat)
        if i == n_bays:
            break
        xm = px + 0.5 * step
        span = step - 0.07
        # Top rail, decorative Beijing frieze sub-rail, and bottom rail
        root.box((xm, y_center, z_base + 0.805), (span, 0.060, 0.054), gold_mat)
        root.box((xm, y_center, z_base + 0.695), (span, 0.046, 0.032), gold_mat)
        root.box((xm, y_center, z_base + 0.165), (span, 0.054, 0.048), gold_mat)
        # Fretwork blocks in upper frieze band + 12 vertical slotted golden pickets
        for f_idx in (0.22, 0.50, 0.78):
            root.box((px + step * f_idx, y_center, z_base + 0.750), (0.09, 0.042, 0.062), gold_mat)
        for k in range(1, 13):
            kx = px + step * (k / 13.0)
            root.box((kx, y_center, z_base + 0.430), (0.028, 0.036, 0.49), gold_mat)


def _reflective_end_bollard(
    root,
    x: float,
    y: float,
    z_base: float,
    red_mat: int,
    white_mat: int,
    yellow_mat: int,
    dark_mat: int,
) -> None:
    """Red-and-white reflective end warning bollard at golden guardrail terminals."""
    root.cylinder((x, y, z_base), (x, y, z_base + 0.035), 0.18, dark_mat, 14)
    bands = (
        (0.035, 0.21, red_mat),
        (0.21, 0.38, white_mat),
        (0.38, 0.55, red_mat),
        (0.55, 0.72, white_mat),
        (0.72, 0.88, red_mat),
        (0.88, 0.94, yellow_mat),
    )
    for za, zb, bm in bands:
        root.cylinder((x, y, z_base + za), (x, y, z_base + zb), 0.102, bm, 14)
    root.cylinder((x, y, z_base + 0.94), (x, y, z_base + 0.97), 0.086, dark_mat, 14)


def _double_arm_expressway_lamp(
    root,
    x: float,
    y: float,
    z_base: float,
    pole_mat: int,
    base_mat: int,
    lens_mat: int,
) -> None:
    """11.4 m tapered steel double-arm Beijing Ring-Road street lamp."""
    root.cylinder((x, y, z_base), (x, y, z_base + 0.12), 0.24, base_mat, 10)
    root.cylinder((x, y, z_base + 0.12), (x, y, z_base + 1.15), 0.185, base_mat, 10, r2=0.155)
    root.cylinder((x, y, z_base + 1.15), (x, y, 10.15), 0.152, pole_mat, 10, r2=0.082)
    root.cylinder((x, y, 10.15), (x, y, 10.42), 0.084, pole_mat, 8, r2=0.065)
    # Twin curved bracket arms reaching North (+Y main road) and South (-Y service road)
    for side in (-1.0, 1.0):
        p0 = (x, y + side * 0.05, 9.95)
        p1 = (x, y + side * 1.45, 10.82)
        p2 = (x, y + side * 2.85, 11.26)
        p3 = (x, y + side * 3.85, 11.40)
        root.beam(p0, p1, 0.085, 0.095, pole_mat)
        root.beam(p1, p2, 0.075, 0.082, pole_mat)
        root.beam(p2, p3, 0.065, 0.070, pole_mat)
        # Under-arm stiffening strut
        root.beam((x, y + side * 0.06, 9.25), p1, 0.048, 0.052, pole_mat)
        # Cobra-head luminaire housing & glowing lens underside
        lx, ly, lz = x, y + side * 4.18, 11.42
        root.box((lx, ly, lz + 0.03), (0.36, 0.86, 0.12), base_mat)
        root.box((lx, ly + side * 0.04, lz - 0.025), (0.28, 0.66, 0.028), lens_mat)


def _sign_border_west(
    root,
    x_face: float,
    yc: float,
    zc: float,
    width: float,
    height: float,
    inset: float,
    stroke: float,
    white_mat: int,
) -> None:
    """White rectangular border frame protruding slightly on a West-facing (-X) signboard."""
    xf = x_face - 0.008
    w_in = width - 2.0 * inset
    h_in = height - 2.0 * inset
    root.box((xf, yc, zc + 0.5 * (h_in - stroke)), (0.016, w_in, stroke), white_mat)
    root.box((xf, yc, zc - 0.5 * (h_in - stroke)), (0.016, w_in, stroke), white_mat)
    root.box((xf, yc + 0.5 * (w_in - stroke), zc), (0.016, stroke, h_in), white_mat)
    root.box((xf, yc - 0.5 * (w_in - stroke), zc), (0.016, stroke, h_in), white_mat)


def build_road(ir, root) -> None:
    """Build the ~380 m North 4th Ring West Rd main + service road corridor and overpass."""
    rng = Random(20260301)
    wear = Random(20260302)

    # --- Materials ---
    ground_base = ir.mat("ZGCN_R_GroundBase", "#5b5954", kind="concrete", rough=0.90)
    asphalt_main = ir.mat("ZGCN_R_AsphaltMain", "#3d4045", kind="asphalt", rough=0.82)
    asphalt_dark = ir.mat("ZGCN_R_AsphaltDark", "#34373c", kind="asphalt", rough=0.85)
    asphalt_light = ir.mat("ZGCN_R_AsphaltLight", "#474a50", kind="asphalt", rough=0.86)
    asphalt_polish = ir.mat("ZGCN_R_AsphaltPolish", "#373a3f", kind="asphalt", rough=0.69)
    asphalt_sanded = ir.mat("ZGCN_R_AsphaltSanded", "#4a4d53", kind="asphalt", rough=0.77)
    tar_seam = ir.mat("ZGCN_R_TarSeam", "#232529", kind="asphalt", rough=0.62)

    bike_red_band = ir.mat("ZGCN_R_BikeRedBand", "#6e3b36", kind="asphalt", rough=0.80)
    bike_red_lane = ir.mat("ZGCN_R_BikeRedLane", "#653a36", kind="asphalt", rough=0.83)

    paint_white = ir.mat("ZGCN_R_PaintWhite", "#dedad0", kind="paint", rough=0.45)
    paint_yellow = ir.mat("ZGCN_R_PaintYellow", "#d99a36", kind="paint", rough=0.45)

    kerb_a = ir.mat("ZGCN_R_GraniteKerbA", "#8f8d87", kind="stone", rough=0.68)
    kerb_b = ir.mat("ZGCN_R_GraniteKerbB", "#82807a", kind="stone", rough=0.72)
    pavers = (
        ir.mat("ZGCN_R_Paver0", "#9c9993", kind="stone", rough=0.75),
        ir.mat("ZGCN_R_Paver1", "#928f89", kind="stone", rough=0.78),
        ir.mat("ZGCN_R_Paver2", "#a39f98", kind="stone", rough=0.74),
    )
    tactile_yellow = ir.mat("ZGCN_R_TactileYellow", "#c49a3a", kind="stone", rough=0.65)
    apron_stone = ir.mat("ZGCN_R_ForecourtApron", "#8c8a84", kind="stone", rough=0.78)

    concrete_jersey = ir.mat("ZGCN_R_JerseyConcrete", "#8a8b87", kind="concrete", rough=0.80)
    concrete_plinth = ir.mat("ZGCN_R_PlinthConcrete", "#838581", kind="concrete", rough=0.78)
    concrete_bridge = ir.mat("ZGCN_R_BridgeConcrete", "#959793", kind="concrete", rough=0.75)
    concrete_soffit = ir.mat("ZGCN_R_BridgeSoffit", "#797b78", kind="concrete", rough=0.82)

    galv_steel = ir.mat("ZGCN_R_GalvSteel", "#959ca2", kind="metal", rough=0.42, metal=0.62)
    galv_dark = ir.mat("ZGCN_R_GalvDark", "#535a60", kind="metal", rough=0.48, metal=0.56)
    glare_green = ir.mat("ZGCN_R_GlareGreen", "#2d5a43", kind="paint", rough=0.48, metal=0.06)
    muni_white = ir.mat("ZGCN_R_MuniGuardrail", "#d5d1c6", kind="paint", rough=0.36, metal=0.22)

    gold_fence = ir.mat("ZGCN_R_GoldenFence", "#c7a15a", kind="metal", rough=0.34, metal=0.58)
    bronze_foot = ir.mat("ZGCN_R_BronzeFoot", "#886933", kind="metal", rough=0.42, metal=0.60)

    crash_yellow = ir.mat("ZGCN_R_CrashYellow", "#e8b228", kind="paint", rough=0.34, metal=0.08)
    crash_red = ir.mat("ZGCN_R_CrashRed", "#b83228", kind="paint", rough=0.34, metal=0.10)
    refl_white = ir.mat("ZGCN_R_ReflWhite", "#eceae3", kind="paint", rough=0.28, metal=0.08)

    sign_blue_exit = ir.mat("ZGCN_R_SignBlueExit", "#1e4d8c", kind="paint", rough=0.34, metal=0.12)
    sign_blue_gantry = ir.mat("ZGCN_R_SignBlueGantry", "#1c4c8e", kind="paint", rough=0.34, metal=0.12)
    sign_white = ir.mat("ZGCN_R_SignWhite", "#eeece6", kind="paint", rough=0.30, metal=0.06)
    sign_back = ir.mat("ZGCN_R_SignBack", "#7d848b", kind="metal", rough=0.44, metal=0.60)

    lamp_pole = ir.mat("ZGCN_R_LampPole", "#8d959c", kind="metal", rough=0.38, metal=0.64)
    lamp_base = ir.mat("ZGCN_R_LampBase", "#464d54", kind="metal", rough=0.46, metal=0.55)
    lamp_lens = ir.mat("ZGCN_R_LampLens", "#e6edf2", kind="glass", rough=0.16, emit=0.12)

    cast_iron = ir.mat("ZGCN_R_CastIron", "#36393d", kind="metal", rough=0.56, metal=0.65)
    drain_slot = ir.mat("ZGCN_R_DrainSlot", "#1a1c1f", kind="concrete", rough=0.92)
    signal_green = ir.mat("ZGCN_R_SigGreen", "#339c5e", kind="paint", rough=0.24, emit=0.55)
    signal_red = ir.mat("ZGCN_R_SigRed", "#c2342a", kind="paint", rough=0.24, emit=0.45)

    # =========================================================================
    # 1. CONTINUOUS GROUND SUB-BASE & SEGMENTED CARRIAGEWAY ASPHALT (Z = 0.0 m)
    # =========================================================================
    # Zero-gap sub-base slab across x in [-98.5, +280.0], y in [-138.0, +125.0], top at Z = -0.02 m
    x_edges = (-98.5, -50.0, 0.0, 50.0, 100.0, 150.0, 200.0, 240.0, 280.0)
    y_ground_edges = (-138.0, -55.0, 0.0, 55.0, 125.0)
    for xa, xb in zip(x_edges[:-1], x_edges[1:]):
        for ya, yb in zip(y_ground_edges[:-1], y_ground_edges[1:]):
            root.box((0.5 * (xa + xb), 0.5 * (ya + yb), -0.14), (xb - xa, yb - ya, 0.24), ground_base)

    # Main Expressway + Separator/Gore + South Service Road continuous Z = 0.0 m asphalt
    # Covers x in [-98.5, +280.0], y in [-14.5, +43.5] in ~27 m panels
    n_road_seg = 14
    dx_seg = (280.0 - (-98.5)) / n_road_seg
    for i in range(n_road_seg):
        xa = -98.5 + i * dx_seg
        xb = xa + dx_seg
        xm = 0.5 * (xa + xb)
        # South service road + gore belt (y in [-14.5, +10.5])
        root.box((xm, -2.0, -0.03), (dx_seg, 25.0, 0.06), asphalt_main)
        # Main expressway EB + WB (y in [+10.5, +43.5])
        root.box((xm, 27.0, -0.03), (dx_seg, 33.0, 0.06), asphalt_main)

    # South Side-Street T-Junction (Zhongguancun North 1st St): x in [-46.0, -24.0], y in [-138.0, -14.5]
    y_side_edges = (-138.0, -106.0, -75.0, -44.0, -14.5)
    for ya, yb in zip(y_side_edges[:-1], y_side_edges[1:]):
        root.box((-35.0, 0.5 * (ya + yb), -0.03), (22.0, yb - ya, 0.06), asphalt_main)
    # Corner turning-radius asphalt triangles at (-46, -14.5) and (-24, -14.5), Z = 0.0 m
    root.prism(((-48.6, -14.5), (-46.0, -17.1), (-46.0, -14.5)), -0.04, 0.0, asphalt_main)
    root.prism(((-24.0, -14.5), (-24.0, -17.1), (-21.4, -14.5)), -0.04, 0.0, asphalt_main)

    # Tonal asphalt repair overlays (#34373c & #474a50) & longitudinal paver cold-joints
    repair_patches = (
        (-74.0, -2.1, 14.5, 3.3, asphalt_dark),
        (-36.5, -3.8, 11.0, 3.4, asphalt_light),
        (-8.5, -0.5, 13.0, 3.5, asphalt_dark),
        (14.5, 3.3, 16.0, 3.2, asphalt_light),
        (37.0, -4.1, 15.5, 3.1, asphalt_dark),
        (68.0, -0.4, 19.0, 3.5, asphalt_light),
        (106.0, 3.4, 21.0, 3.4, asphalt_dark),
        (154.0, -2.0, 18.0, 4.2, asphalt_light),
        (-22.0, 15.8, 22.0, 3.5, asphalt_dark),
        (31.0, 12.3, 24.0, 3.5, asphalt_light),
        (82.0, 19.5, 26.0, 3.5, asphalt_dark),
        (54.0, 34.1, 25.0, 3.5, asphalt_light),
        (-39.5, -24.5, 5.2, 13.0, asphalt_dark),
        (-30.0, -42.0, 6.4, 16.0, asphalt_light),
    )
    for px, py, pl, pw, pmat in repair_patches:
        root.box((px, py, 0.0007), (pl, pw, 0.0014), pmat)

    for y_seam in (-6.4, -2.35, 1.55, 14.1, 17.7, 21.3, 32.3, 35.9):
        for seg_idx in range(16):
            sx = -88.0 + seg_idx * 22.5
            if rng.random() < 0.72:
                root.box((sx, y_seam + 0.14, 0.0009), (20.5, 0.032, 0.0014), asphalt_dark)

    # Irregular broken longitudinal wheel-path tire polish strips (craft.md)
    lane_centers = (-4.3, -0.4, 3.5, 12.3, 15.9, 19.5, 23.1, 30.5, 34.1, 37.7)
    for yc in lane_centers:
        for track_off in (-0.84, 0.84):
            for x0 in (-78.0, -24.0, 22.0, 74.0, 132.0):
                yy = yc + track_off + wear.uniform(-0.05, 0.05)
                verts = []
                n_pts = 13
                for j in range(n_pts):
                    hw = wear.uniform(0.08, 0.19) if 0 < j < n_pts - 1 else 0.02
                    yy += wear.uniform(-0.028, 0.028)
                    xx = x0 + j * 3.1 + wear.uniform(-0.42, 0.42)
                    verts.extend(((xx, yy - hw, 0.0019), (xx, yy + hw, 0.0019)))
                faces = [(k, k + 2, k + 3, k + 1) for k in range(0, 2 * (n_pts - 1), 2)]
                mats = [wear.choice((asphalt_polish, asphalt_polish, asphalt_sanded)) for _ in faces]
                root.mesh(verts, faces, mats)

    # Meandering bitumen tar-sealed cracks in foreground & midground
    crack_seeds = (
        (-22.0, -1.6, 0.52, 0.024, 34),
        (-5.0, -3.4, 0.48, -0.018, 28),
        (6.0, 2.2, 0.55, 0.020, 32),
        (11.0, -1.1, 0.03, -0.34, 11),
        (-54.0, -4.8, 0.46, 0.022, 26),
        (-39.0, -15.5, 0.04, -0.44, 24),
        (26.0, -2.8, 0.50, -0.022, 28),
    )
    for px, py, dx, dy, steps in crack_seeds:
        for _ in range(steps):
            qx = px + dx + wear.uniform(-0.05, 0.05)
            qy = py + dy + wear.uniform(-0.045, 0.045)
            root.beam((px, py, 0.0023), (qx, qy, 0.0023), wear.uniform(0.014, 0.030), 0.0012, tar_seam)
            px, py = qx, qy

    # =========================================================================
    # 2. MAIN EXPRESSWAY & CENTRAL MEDIAN (y in [+10.5, +43.5])
    # =========================================================================
    bridge_pier_gaps = ((210.1, 212.9), (233.1, 235.9))

    # Central Median (y = +26.8, x in [-98.0, +278.0]): New Jersey concrete barrier base
    n_med_seg = 30
    med_dx = (278.0 - (-98.0)) / n_med_seg
    for i in range(n_med_seg):
        xa = -98.0 + i * med_dx + 0.015
        xb = xa + med_dx - 0.030
        xm = 0.5 * (xa + xb)
        # Wide lower toe (0.90 m, Z = 0..0.14 m) + sloped upper Jersey wall (0.68 m, Z = 0.14..0.42 m)
        root.box((xm, 26.8, 0.07), (xb - xa, 0.90, 0.14), concrete_jersey)
        root.box((xm, 26.8, 0.28), (xb - xa, 0.68, 0.28), concrete_jersey)

    # Double corrugated W-beam steel guardrails (Z = 0.58 m & 0.82 m) on EB & WB faces of median
    _w_beam_run(
        root, -97.5, 277.5, 26.41, -1.0, (0.58, 0.82), 3.0, 0.40, galv_steel, galv_dark, bridge_pier_gaps
    )
    _w_beam_run(
        root, -97.5, 277.5, 27.19, 1.0, (0.58, 0.82), 3.0, 0.40, galv_steel, galv_dark, bridge_pier_gaps
    )

    # Anti-glare vertical green vanes (#2d5a43) every 2.0 m along y = 26.8
    vx = -96.0
    while vx <= 276.0:
        if not any(lo - 0.4 <= vx <= hi + 0.4 for lo, hi in bridge_pier_gaps):
            root.box((vx, 26.8, 0.92), (0.06, 0.09, 0.14), galv_dark)
            root.box((vx, 26.8, 1.16), (0.032, 0.21, 0.52), glare_green, local_yaw=0.34)
        vx += 2.0

    # 4 EB main lanes (y = 12.3, 15.9, 19.5, 23.1) & 4 WB main lanes (y = 30.5, 34.1, 37.7, 41.3)
    for y_div in (14.1, 17.7, 21.3, 32.3, 35.9, 39.5):
        _dashed_x(root, -97.0, 277.0, y_div, 3.8, 5.2, 0.15, 0.0044, paint_white)

    # Median yellow edge lines & north outer white edge line
    root.box((90.0, 25.75, 0.0034), (376.0, 0.16, 0.002), paint_yellow)
    root.box((90.0, 27.85, 0.0034), (376.0, 0.16, 0.002), paint_yellow)
    root.box((90.0, 43.22, 0.0034), (376.0, 0.18, 0.002), paint_white)
    # South EB main edge line (pauses across the exit diverge opening x in [-34.0, -24.0])
    root.box((-66.0, 10.65, 0.0034), (64.0, 0.18, 0.002), paint_white)
    root.box((150.0, 10.65, 0.0034), (256.0, 0.18, 0.002), paint_white)

    # North curb & sidewalk (y in [+43.5, +54.0], Z = +0.15 m)
    for i in range(n_road_seg):
        xa = -98.5 + i * dx_seg
        xm = xa + 0.5 * dx_seg
        root.box((xm, 48.88, 0.075), (dx_seg, 10.24, 0.15), pavers[i % 3])
    for k in range(188):
        kx = -97.5 + k * 2.0
        root.box((kx, 43.63, 0.076), (1.97, 0.26, 0.152), kerb_a if k % 2 == 0 else kerb_b)
    root.box((89.5, 48.6, 0.152), (375.0, 0.40, 0.004), tactile_yellow)

    # =========================================================================
    # 3. SIGNATURE 1 — MAIN-SERVICE SEPARATOR, GORE CHEVRON, CRASH BARREL & EXIT SIGN
    # =========================================================================
    # 3a. West separator island: x in [-98.0, -28.0], y in [+7.0, +10.0], Z = +0.15 m
    root.box((-63.4, 8.50, 0.075), (69.2, 2.52, 0.15), pavers[1])
    for k in range(35):
        kx = -97.0 + k * 2.0
        km = kerb_a if k % 2 == 0 else kerb_b
        root.box((kx, 9.88, 0.076), (1.97, 0.24, 0.152), km)
        root.box((kx, 7.12, 0.076), (1.97, 0.24, 0.152), km)
    # Rounded east nose of west island at x = -28.0
    root.cylinder((-28.8, 8.50, 0.0), (-28.8, 8.50, 0.152), 1.48, kerb_a, 16)
    _w_beam_run(root, -97.5, -29.2, 9.90, 1.0, (0.72,), 3.0, 0.15, galv_steel, galv_dark)
    _municipal_white_fence(root, -97.0, -29.5, 7.22, 0.15, muni_white, galv_dark)

    # 3b. Painted White Gore Chevron Zone (x = -26.0 to +21.5, y in [+6.6, +10.3], Z = 0.0054 m)
    z_gore = 0.0054

    def _gore_yn(xv: float) -> float:
        t = max(0.0, min(1.0, (xv - (-26.0)) / 47.5))
        return 8.52 + t * (10.26 - 8.52)

    def _gore_ys(xv: float) -> float:
        t = max(0.0, min(1.0, (xv - (-26.0)) / 47.5))
        return 8.18 + t * (6.64 - 8.18)

    # Outer solid white V-border strips + western apex cap + eastern closure arc
    _painted_line(root, -26.0, 8.52, 21.5, 10.26, 0.22, z_gore, paint_white)
    _painted_line(root, -26.0, 8.18, 21.5, 6.64, 0.22, z_gore, paint_white)
    root.poly3d(((-26.85, 8.35, z_gore), (-25.95, 8.10, z_gore), (-25.95, 8.60, z_gore)), paint_white)
    _painted_line(root, 21.45, 6.64, 21.45, 10.26, 0.20, z_gore, paint_white)

    # 9 crisp angled white V-chevron bars inside the gore triangle
    chevron_xs = (-21.0, -16.1, -11.2, -6.3, -1.4, 3.5, 8.4, 13.3, 17.9)
    bar_wx = 0.62
    for xa in chevron_xs:
        ym_a = 0.5 * (_gore_yn(xa) + _gore_ys(xa))
        half_span = 0.5 * (_gore_yn(xa) - _gore_ys(xa))
        sweep = min(2.35, max(0.55, half_span * 1.18))
        xw = min(21.15, xa + sweep)
        xb = xa + bar_wx
        xwb = min(21.25, xw + bar_wx)
        yn_o = _gore_yn(xw) - 0.13
        ys_o = _gore_ys(xw) + 0.13
        yn_i = _gore_yn(xwb) - 0.13
        ys_i = _gore_ys(xwb) + 0.13
        ym_b = 0.5 * (_gore_yn(xb) + _gore_ys(xb))
        # North wing (+Y) & South wing (-Y) meeting cleanly along y_mid
        root.quad((xa, ym_a, z_gore), (xb, ym_b, z_gore), (xwb, yn_i, z_gore), (xw, yn_o, z_gore), paint_white)
        root.quad((xa, ym_a, z_gore), (xw, ys_o, z_gore), (xwb, ys_i, z_gore), (xb, ym_b, z_gore), paint_white)

    # 3c. Gore Nose Bullnose Plinth & Yellow-and-Red Crash Cushion Barrel at (x = +22.4, y = +8.3)
    # Concrete bullnose plinth tying into the eastern separator island (x >= 23.0)
    root.cylinder((22.45, 8.42, 0.0), (22.45, 8.42, 0.152), 0.86, concrete_plinth, 20)
    root.box((23.10, 8.50, 0.076), (1.30, 3.16, 0.152), concrete_plinth)
    # Primary yellow-and-red reflective crash barrel (r = 0.48 m, H = 0.92 m above plinth)
    bx, by = 22.4, 8.3
    barrel_bands = (
        (0.15, 0.33, 0.475, crash_yellow),
        (0.33, 0.51, 0.485, crash_red),
        (0.51, 0.70, 0.485, crash_yellow),
        (0.70, 0.88, 0.480, crash_red),
        (0.88, 1.07, 0.470, crash_yellow),
    )
    for za, zb, brad, bmat in barrel_bands:
        root.cylinder((bx, by, za), (bx, by, zb), brad, bmat, 22)
    # Molded top lip + dark water-fill cap + reflective white front chevron accents
    root.cylinder((bx, by, 1.05), (bx, by, 1.085), 0.485, crash_yellow, 22)
    root.cylinder((bx, by, 1.085), (bx, by, 1.105), 0.17, galv_dark, 14)
    for side in (-1.0, 1.0):
        root.quad(
            (bx - 0.492, by, 0.60),
            (bx - 0.476, by + side * 0.17, 0.69),
            (bx - 0.476, by + side * 0.17, 0.63),
            (bx - 0.492, by, 0.54),
            refl_white,
        )
    # Secondary backup attenuator drum directly behind primary barrel
    for za, zb, bmat in ((0.15, 0.42, crash_yellow), (0.42, 0.69, crash_red), (0.69, 0.96, crash_yellow)):
        root.cylinder((23.42, 8.42, za), (23.42, 8.42, zb), 0.39, bmat, 18)

    # 3d. Blue Expressway Exit Signboard at (x = +27.5, y = +8.6) facing West (-X)
    sx, sy = 27.5, 8.6
    for py_post in (sy - 0.82, sy + 0.82):
        root.box((sx + 0.10, py_post, 0.175), (0.28, 0.28, 0.05), galv_dark)
        root.cylinder((sx + 0.10, py_post, 0.20), (sx + 0.10, py_post, 4.56), 0.092, galv_steel, 12)
    for z_brace in (2.68, 3.48, 4.28):
        root.box((sx + 0.03, sy, z_brace), (0.06, 2.52, 0.08), galv_dark)
    # Signboard backing & blue front panel (#1e4d8c)
    root.box((sx - 0.02, sy, 3.48), (0.05, 2.66, 2.16), sign_back)
    root.box((sx - 0.055, sy, 3.48), (0.026, 2.64, 2.14), sign_blue_exit)
    xf_exit = sx - 0.068
    _sign_border_west(root, xf_exit, sy, 3.48, 2.64, 2.14, 0.075, 0.052, sign_white)
    # Horizontal divider separating header "出口" from destination names
    root.box((xf_exit - 0.008, sy, 3.84), (0.016, 2.40, 0.038), sign_white)
    # Up-right (service-road exit: -Y and +Z on West-facing board) directional white arrow
    ax_f = xf_exit - 0.010
    root.quad((ax_f, sy - 0.56, 3.98), (ax_f, sy - 0.66, 3.98), (ax_f, sy - 0.96, 4.28), (ax_f, sy - 0.86, 4.28), sign_white)
    root.poly3d(((ax_f, sy - 1.03, 4.35), (ax_f, sy - 0.72, 4.33), (ax_f, sy - 1.01, 4.06)), sign_white)
    # 3D Chinese labels facing West (-X, local_yaw = -pi/2)
    root.text_3d("出口", (xf_exit + 0.002, sy + 0.34, 4.18), 0.36, sign_white, local_yaw=-math.pi / 2, max_width=1.18, depth=0.024)
    root.text_3d("中关村", (xf_exit + 0.002, sy, 3.44), 0.38, sign_white, local_yaw=-math.pi / 2, max_width=2.15, depth=0.024)
    root.text_3d("中关村大街", (xf_exit + 0.002, sy, 2.86), 0.30, sign_white, local_yaw=-math.pi / 2, max_width=2.28, depth=0.024)

    # 3e. Continuous Eastern Main-Service Separator (x = +23.0 to +278.0, y in [+6.8, +10.2])
    n_east_isl = 17
    e_dx = (278.0 - 23.0) / n_east_isl
    for i in range(n_east_isl):
        xa = 23.0 + i * e_dx
        xm = xa + 0.5 * e_dx
        root.box((xm, 8.50, 0.075), (e_dx, 2.92, 0.15), pavers[(i + 1) % 3])
    for k in range(127):
        kx = 24.0 + k * 2.0
        km = kerb_a if k % 2 == 0 else kerb_b
        root.box((kx, 10.08, 0.076), (1.97, 0.24, 0.152), km)
        root.box((kx, 6.92, 0.076), (1.97, 0.24, 0.152), km)

    _w_beam_run(
        root, 24.2, 277.0, 10.00, 1.0, (0.72,), 3.0, 0.15, galv_steel, galv_dark, bridge_pier_gaps
    )
    _municipal_white_fence(
        root, 24.2, 277.0, 7.10, 0.15, muni_white, galv_dark, bridge_pier_gaps
    )

    # Double-arm expressway street lamps (H = 11.4 m) every ~34 m along separator (shifted clear of bridge girder)
    for lx in (-62.0, -29.2, 32.0, 66.0, 100.0, 134.0, 168.0, 201.0, 245.5):
        _double_arm_expressway_lamp(root, lx, 8.50, 0.15, lamp_pole, lamp_base, lamp_lens)

    # =========================================================================
    # 4. SIGNATURE 2 — SERVICE ROAD LANES, GOLDEN FENCE & T-JUNCTION CROSSWALKS
    # =========================================================================
    # 3 EB motor lanes (y = +3.5, -0.4, -4.3): dashed dividers & solid approach guides
    t_junc_skip = ((-65.0, -22.5),)
    for y_div in (1.55, -2.35):
        _dashed_x(root, -97.0, 276.0, y_div, 3.6, 5.4, 0.15, 0.0044, paint_white, t_junc_skip)
        # Solid approach lane separator lines west of T-junction
        root.box((-56.5, y_div, 0.0034), (17.0, 0.15, 0.002), paint_white)

    # North edge line of service road (solid along islands, dashed guide through exit/merge)
    root.box((-63.0, 6.42, 0.0034), (70.0, 0.16, 0.002), paint_white)
    root.box((150.5, 6.42, 0.0034), (255.0, 0.16, 0.002), paint_white)
    _dashed_x(root, -26.5, 21.0, 6.38, 2.2, 2.2, 0.18, 0.0044, paint_white)

    # Directional straight / right-turn pavement arrows near x = -58 and x = +43.5 (clear of bus at +56)
    _pavement_arrow_eb(root, -58.0, 3.5, 0.0054, paint_white, right_branch=False)
    _pavement_arrow_eb(root, -58.0, -0.4, 0.0054, paint_white, right_branch=False)
    _pavement_arrow_eb(root, -58.0, -4.3, 0.0054, paint_white, right_branch=True)

    for ax in (43.2, 146.0):
        for ay in (3.5, -0.4, -4.3):
            _pavement_arrow_eb(root, ax, ay, 0.0054, paint_white, right_branch=False)

    # Golden-Bronze Beijing Slotted Motor/Bike Separator Fence along y = -6.8
    # Resting on 0.85 m dark-terracotta colored asphalt band (#6e3b36, Z = 0.0032 m)
    for x0_f, x1_f in ((-96.0, -48.0), (-22.0, 195.0)):
        xm_f = 0.5 * (x0_f + x1_f)
        span_f = x1_f - x0_f
        root.box((xm_f, -6.80, 0.0016), (span_f + 0.6, 0.85, 0.0032), bike_red_band)
        root.box((xm_f, -6.36, 0.0034), (span_f + 0.6, 0.12, 0.0020), paint_white)
        root.box((xm_f, -7.24, 0.0034), (span_f + 0.6, 0.12, 0.0020), paint_white)
        _golden_bicycle_fence(root, x0_f + 0.35, x1_f - 0.35, -6.80, 0.0032, gold_fence, bronze_foot)

    # Continue separator line east of +195.0 under Zhongguancun No.1 Bridge
    root.box((236.5, -6.80, 0.0016), (82.0, 0.85, 0.0032), bike_red_band)
    root.box((236.5, -6.36, 0.0034), (82.0, 0.12, 0.0020), paint_white)
    root.box((236.5, -7.24, 0.0034), (82.0, 0.12, 0.0020), paint_white)

    # Red-white reflective end bollards framing the T-junction golden fence gap
    for bx_end in (-48.0, -22.0, 195.0):
        _reflective_end_bollard(root, bx_end, -6.80, 0.0032, crash_red, refl_white, crash_yellow, galv_dark)

    # Non-motorized bike lane (y in [-14.5, -7.2]): reddish intersection priority strip & bike stencils
    root.box((-72.0, -10.80, 0.0013), (48.0, 6.96, 0.0026), bike_red_lane)
    root.box((-13.0, -10.80, 0.0013), (18.0, 6.96, 0.0026), bike_red_lane)
    root.box((-72.0, -14.28, 0.0034), (48.0, 0.14, 0.0020), paint_white)
    root.box((126.0, -14.28, 0.0034), (296.0, 0.14, 0.0020), paint_white)

    for bx_icon in (-80.0, -56.0, -13.0, 26.0, 74.0, 132.0):
        _bike_stencil_eb(root, bx_icon, -10.75, 0.0054, paint_white)

    # T-Junction Zebra Crosswalks (ZGC_01_facade signatures)
    # (a) East-West crosswalk across side-street mouth (x in [-44.8, -25.2], y in [-18.2, -14.8]): 11 stripes
    for idx in range(11):
        zx = -44.2 + idx * 1.84
        root.box((zx, -16.50, 0.0044), (0.45, 3.20, 0.0020), paint_white)
    # Side-street stop line & centerline markings
    root.box((-29.6, -19.6, 0.0034), (10.4, 0.36, 0.0020), paint_white)
    for sy_dash in range(-134, -22, 8):
        root.box((-35.0, float(sy_dash), 0.0034), (0.15, 4.0, 0.0020), paint_yellow)

    # (b) North-South crosswalk across south half of service road (x in [-33.5, -28.5], y in [-14.2, -6.9])
    for idx in range(8):
        zy = -13.85 + idx * 0.96
        root.box((-31.0, zy, 0.0044), (4.65, 0.45, 0.0020), paint_white)

    # Cast-iron manhole lids on service road & T-junction (grounded flush, clear of wheel paths)
    for mx, my in ((-64.0, -2.3), (-37.5, -11.5), (-34.8, -26.0), (-16.5, -2.3), (15.5, -2.4), (49.0, -4.4), (96.0, -0.4)):
        root.cylinder((mx, my, 0.001), (mx, my, 0.0035), 0.44, asphalt_dark, 18)
        root.cylinder((mx, my, 0.0035), (mx, my, 0.0065), 0.37, cast_iron, 18)
        root.cylinder((mx, my, 0.0065), (mx, my, 0.0080), 0.25, galv_dark, 14)

    # =========================================================================
    # 5. SOUTH SIDEWALK, STORM GULLIES, BLUE CANTILEVER GANTRY & NO.1 BRIDGE
    # =========================================================================
    # 5a. South tiled pedestrian promenade (Z = +0.15 m) & forecourt apron (y in [-34.0, -30.0])
    # West south promenade: x in [-98.5, -46.0], y in [-30.0, -14.5] (chamfered corner at (-46, -14.5))
    west_prom_poly = (
        (-98.5, -30.0),
        (-46.0, -30.0),
        (-46.0, -17.1),
        (-48.6, -14.5),
        (-98.5, -14.5),
    )
    root.prism(west_prom_poly, -0.02, 0.150, pavers[0])
    for i in range(17):
        px = -97.0 + i * 2.9
        root.box((px, -22.3, 0.1507), (2.82, 15.2, 0.0015), pavers[i % 3])
    root.box((-76.25, -32.0, 0.0735), (44.5, 4.0, 0.147), apron_stone)

    # East south promenade: x in [-24.0, +278.0], y in [-30.0, -14.5] (chamfered corner at (-24, -14.5))
    root.prism(((-24.0, -30.0), (-12.0, -30.0), (-12.0, -14.5), (-21.4, -14.5), (-24.0, -17.1)), -0.02, 0.150, pavers[1])
    n_east_prom = 58
    ep_dx = (278.0 - (-12.0)) / n_east_prom
    for i in range(n_east_prom):
        xa = -12.0 + i * ep_dx
        xm = xa + 0.5 * ep_dx
        root.box((xm, -22.25, 0.075), (ep_dx, 15.5, 0.150), pavers[i % 3])
        root.box((xm, -22.25, 0.1507), (ep_dx - 0.04, 15.3, 0.0015), pavers[(i + 1) % 3])
    root.box((131.0, -32.0, 0.0735), (294.0, 4.0, 0.147), apron_stone)

    # Side-street sidewalks: x in [-54.0, -46.0] and x in [-24.0, -16.0], y in [-138.0, -30.0], Z = +0.15 m
    for sx_mid in (-50.0, -20.0):
        for i in range(18):
            sy_mid = -135.0 + i * 6.0
            root.box((sx_mid, sy_mid, 0.075), (8.0, 6.0, 0.150), pavers[i % 3])

    # Segmented south granite curb blocks (Z = 0..+0.1525 m) & periodic cast-iron storm gullies (y = -14.3)
    def _curb_and_gullies(x_start: float, x_end: float) -> None:
        n_k = max(1, int(round((x_end - x_start) / 1.6)))
        step = (x_end - x_start) / n_k
        for idx in range(n_k):
            kx = x_start + (idx + 0.5) * step
            km = kerb_a if idx % 2 == 0 else kerb_b
            if idx % 11 == 4:
                # Recessed side-inlet curb lintel + road-level cast-iron storm drain grate at y = -14.3
                root.box((kx, -14.62, 0.125), (step - 0.02, 0.24, 0.055), km)
                root.box((kx, -14.66, 0.055), (step - 0.02, 0.14, 0.085), drain_slot)
                root.box((kx, -14.28, 0.002), (0.76, 0.40, 0.004), drain_slot)
                root.box((kx, -14.28, 0.005), (0.78, 0.42, 0.004), cast_iron)
                for g in range(9):
                    gx = kx - 0.32 + g * 0.08
                    root.box((gx, -14.28, 0.009), (0.032, 0.36, 0.006), galv_dark)
            else:
                root.box((kx, -14.62, 0.0762), (step - 0.02, 0.24, 0.1525), km)

    _curb_and_gullies(-98.2, -48.6)
    _curb_and_gullies(-21.4, 277.6)
    # Corner chamfer curbs & side-street curbs
    root.beam((-48.6, -14.60, 0.076), (-46.10, -17.1, 0.076), 0.24, 0.152, kerb_a)
    root.beam((-21.4, -14.60, 0.076), (-23.90, -17.1, 0.076), 0.24, 0.152, kerb_a)
    for sy_k in range(-137, -17, 2):
        km = kerb_a if sy_k % 4 == 0 else kerb_b
        root.box((-46.12, float(sy_k), 0.0762), (0.24, 1.96, 0.1525), km)
        root.box((-23.88, float(sy_k), 0.0762), (0.24, 1.96, 0.1525), km)

    # Tactile blind-path yellow-ochre tiles along y = -17.8 (and turning south along side-street)
    for tx0, tx1 in ((-98.0, -47.6), (-22.4, 276.0)):
        n_t = int((tx1 - tx0) / 1.2)
        for i in range(n_t):
            tx = tx0 + (i + 0.5) * 1.2
            root.box((tx, -17.80, 0.153), (1.15, 0.42, 0.0035), tactile_yellow)
    for sy_t in range(-136, -17, 2):
        root.box((-47.6, float(sy_t), 0.153), (0.42, 1.92, 0.0035), tactile_yellow)
        root.box((-22.4, float(sy_t), 0.153), (0.42, 1.92, 0.0035), tactile_yellow)

    # Grounded pedestrian crossing signal posts at T-junction corners
    for sg_x, sg_y in ((-48.9, -15.4), (-21.1, -15.4)):
        root.cylinder((sg_x, sg_y, 0.15), (sg_x, sg_y, 3.35), 0.075, lamp_base, 10)
        root.box((sg_x, sg_y, 2.75), (0.24, 0.26, 0.62), galv_dark)
        root.box((sg_x + (0.13 if sg_x < -35 else -0.13), sg_y, 2.90), (0.02, 0.16, 0.16), signal_red)
        root.box((sg_x + (0.13 if sg_x < -35 else -0.13), sg_y, 2.62), (0.02, 0.16, 0.16), signal_green)

    # 5b. Overhead Blue Traffic Direction Cantilever Gantry at (x = +88.0, y = -15.2)
    gx, gy = 88.0, -15.2
    # Heavy octagonal steel mast & anchor flange on south sidewalk (Z = +0.15 m)
    root.cylinder((gx, gy, 0.15), (gx, gy, 0.26), 0.42, lamp_base, 8, smooth=False)
    for g_ang in range(8):
        a = g_ang * (math.pi / 4.0)
        root.beam(
            (gx + 0.22 * math.cos(a), gy + 0.22 * math.sin(a), 0.48),
            (gx + 0.38 * math.cos(a), gy + 0.38 * math.sin(a), 0.22),
            0.035,
            0.16,
            lamp_base,
        )
    root.cylinder((gx, gy, 0.26), (gx, gy, 7.55), 0.255, galv_steel, 8, r2=0.205, smooth=False)
    root.cylinder((gx, gy, 7.55), (gx, gy, 7.66), 0.23, galv_dark, 8, smooth=False)

    # Twin-chord cantilever truss arm extending North to y = -1.0 around Z = 6.2 m
    y_arm_end = -1.0
    for z_chord in (5.76, 6.68):
        root.cylinder((gx, gy + 0.18, z_chord), (gx, y_arm_end, z_chord), 0.105, galv_steel, 10)
    n_truss = 9
    dy_truss = (y_arm_end - (gy + 0.3)) / n_truss
    for i in range(n_truss + 1):
        ya = gy + 0.3 + i * dy_truss
        root.beam((gx, ya, 5.76), (gx, ya, 6.68), 0.055, 0.055, galv_steel)
        if i < n_truss:
            yb = ya + dy_truss
            if i % 2 == 0:
                root.beam((gx, ya, 5.76), (gx, yb, 6.68), 0.048, 0.048, galv_dark)
            else:
                root.beam((gx, ya, 6.68), (gx, yb, 5.76), 0.048, 0.048, galv_dark)

    # Blue highway direction signboard (#1c4c8e) facing West (-X) with white border & 3D text
    by_c, bz_c = -5.60, 6.22
    bw, bh = 7.00, 2.46
    root.box((gx - 0.16, by_c, bz_c), (0.06, bw, bh), sign_back)
    root.box((gx - 0.20, by_c, bz_c), (0.03, bw - 0.02, bh - 0.02), sign_blue_gantry)
    xf_gan = gx - 0.215
    _sign_border_west(root, xf_gan, by_c, bz_c, bw - 0.02, bh - 0.02, 0.09, 0.062, sign_white)
    # Vertical panel divider between straight service-road panel (left/+Y) and right-turn panel (right/-Y)
    root.box((xf_gan - 0.008, -5.25, bz_c), (0.016, 0.048, bh - 0.34), sign_white)

    # Left panel (+Y side, centered at y = -3.68): straight arrow + "辅路" / "中关村大街"
    af = xf_gan - 0.010
    root.box((af, -3.68, 6.74), (0.014, 0.11, 0.44), sign_white)
    root.poly3d(((af, -3.90, 6.92), (af, -3.46, 6.92), (af, -3.68, 7.22)), sign_white)
    root.text_3d("辅路", (xf_gan + 0.002, -3.68, 6.02), 0.46, sign_white, local_yaw=-math.pi / 2, max_width=1.80, depth=0.026)
    root.text_3d("中关村大街", (xf_gan + 0.002, -3.68, 5.42), 0.30, sign_white, local_yaw=-math.pi / 2, max_width=2.55, depth=0.026)

    # Right panel (-Y side, centered at y = -7.15): right-turn arrow + "中关村一街" / "200m"
    root.box((af, -6.92, 6.72), (0.014, 0.11, 0.44), sign_white)
    root.box((af, -7.18, 6.94), (0.014, 0.54, 0.11), sign_white)
    root.poly3d(((af, -7.42, 7.14), (af, -7.42, 6.74), (af, -7.70, 6.94)), sign_white)
    root.text_3d("中关村一街", (xf_gan + 0.002, -7.15, 5.98), 0.42, sign_white, local_yaw=-math.pi / 2, max_width=3.15, depth=0.026)
    root.text_3d("200m", (xf_gan + 0.002, -7.15, 5.40), 0.28, sign_white, local_yaw=-math.pi / 2, max_width=1.40, depth=0.026)

    # 5c. Distant Zhongguancun No.1 Bridge Overpass at x in [+204.0, +242.0], y in [-26.0, +52.0]
    bx0, bx1 = 204.0, 242.0
    bxc = 0.5 * (bx0 + bx1)
    by0, by1 = -26.0, 52.0
    byc = 0.5 * (by0 + by1)
    b_span_y = by1 - by0

    # Cylindrical twin piers at y = -15.5, +8.5, +26.8, +44.5 (grounded clear of all driving lanes)
    for y_pier, p_rad in ((-15.6, 0.78), (8.5, 0.76), (26.8, 0.66), (44.6, 0.78)):
        for x_col in (211.5, 234.5):
            root.cylinder((x_col, y_pier, 0.0), (x_col, y_pier, 0.48), p_rad + 0.12, concrete_plinth, 18)
            root.cylinder((x_col, y_pier, 0.48), (x_col, y_pier, 4.60), p_rad, concrete_soffit, 18)
        # Transverse pier cap beam (Z = 4.55..5.35 m) with haunched ends + bearing pads
        root.prism(
            (
                (207.2, y_pier - 0.82),
                (238.8, y_pier - 0.82),
                (238.8, y_pier + 0.82),
                (207.2, y_pier + 0.82),
            ),
            4.60,
            5.35,
            concrete_soffit,
            cap_bottom=True,
        )
        for x_pad in (209.5, 216.0, 223.0, 230.0, 236.5):
            root.box((x_pad, y_pier, 5.33), (0.95, 0.95, 0.08), galv_dark)

    # North & south grounded abutment support walls on outer sidewalk edges (y = -25.6 & y = +51.6)
    for y_abut in (-25.5, 51.5):
        root.box((bxc, y_abut, 2.675), (34.4, 1.45, 5.35), concrete_soffit)

    # Box-girder soffit at Z = 5.35 m + cantilevered trapezoidal deck wings flaring to Z = 5.88 m
    root.box((bxc, byc, 5.615), (33.2, b_span_y, 0.53), concrete_soffit)
    # Sloped west & east cantilever soffit wings (x in [204.0, 206.4] and [239.6, 242.0])
    root.quad((206.4, by0, 5.35), (206.4, by1, 5.35), (204.0, by1, 5.86), (204.0, by0, 5.86), concrete_soffit)
    root.quad((239.6, by1, 5.35), (239.6, by0, 5.35), (242.0, by0, 5.86), (242.0, by1, 5.86), concrete_soffit)
    root.box((bxc, byc, 5.96), (38.0, b_span_y, 0.22), concrete_bridge)
    # Longitudinal box-girder underside rib lines for shaded soffit relief
    for x_rib in (210.5, 218.5, 227.5, 235.5):
        root.box((x_rib, byc, 5.335), (0.42, b_span_y - 0.6, 0.04), galv_dark)
    # Under-bridge soffit luminaire strips over service road & main lanes
    for x_lum in (214.0, 232.0):
        for y_lum in (-0.4, 15.9, 34.1):
            root.box((x_lum, y_lum, 5.32), (1.10, 0.34, 0.06), lamp_base)
            root.box((x_lum, y_lum, 5.285), (0.92, 0.24, 0.02), lamp_lens)

    # Fascia parapet walls (Z = 5.35..6.85 m) segmented with architectural reveal joints + cornice
    n_par = 19
    par_dy = b_span_y / n_par
    for x_fas, out_sign in ((bx0, -1.0), (bx1, 1.0)):
        # Continuous lower fascia band (Z = 5.82..6.00 m) & upper coping cornice (Z = 6.72..6.86 m)
        root.box((x_fas - out_sign * 0.24, byc, 5.91), (0.48, b_span_y, 0.18), concrete_bridge)
        root.box((x_fas - out_sign * 0.25, byc, 6.79), (0.54, b_span_y + 0.08, 0.14), kerb_a)
        for i in range(n_par):
            ym = by0 + (i + 0.5) * par_dy
            root.box((x_fas - out_sign * 0.22, ym, 6.36), (0.42, par_dy - 0.05, 0.72), concrete_bridge)

    # West fascia bridge nameplate "中关村一号桥" facing West (-X)
    root.box((bx0 - 0.03, 8.50, 6.36), (0.04, 4.40, 0.64), sign_blue_exit)
    _sign_border_west(root, bx0 - 0.05, 8.50, 6.36, 4.38, 0.62, 0.04, 0.03, sign_white)
    root.text_3d(
        "中关村一号桥",
        (bx0 - 0.048, 8.50, 6.36),
        0.34,
        sign_white,
        local_yaw=-math.pi / 2,
        max_width=3.95,
        depth=0.022,
    )

    # Silver metallic bridge railings (Z = 6.85..7.65 m) & upper bridge skyline lamp posts
    for x_rail in (bx0 + 0.20, bx1 - 0.20):
        root.box((x_rail, byc, 7.62), (0.08, b_span_y, 0.07), galv_steel)
        root.box((x_rail, byc, 7.24), (0.06, b_span_y, 0.05), galv_steel)
        n_rp = int(b_span_y / 2.6)
        for i in range(n_rp + 1):
            ry = by0 + b_span_y * (i / n_rp)
            root.box((x_rail, ry, 7.25), (0.085, 0.085, 0.80), galv_steel)
    for y_blamp in (-14.0, 12.0, 38.0):
        root.cylinder((bx0 + 0.45, y_blamp, 6.85), (bx0 + 0.45, y_blamp, 12.10), 0.10, lamp_pole, 8, r2=0.065)
        root.beam((bx0 + 0.45, y_blamp, 12.05), (bx0 + 1.85, y_blamp, 12.42), 0.06, 0.06, lamp_pole)
        root.box((bx0 + 2.00, y_blamp, 12.43), (0.55, 0.26, 0.09), lamp_base)


build = build_road
