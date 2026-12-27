"""Datun Rd boulevard, early-terminating U-arch median & Metro Line 5 viaduct for BJ03 B07 datun.

Unified local metric ENU frame: `origin = (-3920.0, 10102.0, 0.0)`, `rotation_deg = 0.0`
(+X = East, +Y = North, +Z = Up).
  - Roadway asphalt datum (Datun Rd & Beiyuan West Rd): Z = 0.00 m
  - Sidewalks, auxiliary divider island & corner plazas: Z = +0.15 m
  - Metro Line 5 elevated box-girder viaduct soffit: Z = +8.35 m (deck Z = +10.35 m)
HARD TILE [-4, 10] BOUNDS: world [-4000, 10000, -3000, 11000] -> local x in [-80, +920],
y in [-102, +898]. Every vertex here stays strictly inside `x in [-78.0, +265.0]` and
`y in [-99.5, +212.0]`.
"""

from __future__ import annotations

import math
from random import Random
from beijing_assets.road import worn_tracks, iron_cover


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
) -> None:
    """East-West dashed lane marking along constant y."""
    period = dash + gap
    x = x_start
    while x < x_end - 0.3:
        xa = x
        xb = min(x + dash, x_end)
        root.box((0.5 * (xa + xb), y, z - 0.001), (xb - xa, width, 0.002), mat)
        x += period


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
    """North-South dashed lane marking along constant x."""
    period = dash + gap
    y = y_start
    while y < y_end - 0.3:
        ya = y
        yb = min(y + dash, y_end)
        root.box((x, 0.5 * (ya + yb), z - 0.001), (width, yb - ya, 0.002), mat)
        y += period


def _pavement_arrow_ew(root, xc: float, yc: float, z: float, mat: int, dir_sign: float = 1.0) -> None:
    """Eastbound (+1) or Westbound (-1) straight pavement arrow."""
    x_tail = xc - dir_sign * 2.40
    x_neck = xc + dir_sign * 0.70
    x_tip = xc + dir_sign * 2.45
    xa, xb = min(x_tail, x_neck), max(x_tail, x_neck)
    root.quad((xa, yc - 0.09, z), (xb, yc - 0.09, z), (xb, yc + 0.09, z), (xa, yc + 0.09, z), mat)
    if dir_sign > 0:
        root.poly3d(((x_neck - 0.08, yc - 0.34, z), (x_tip, yc, z), (x_neck - 0.08, yc + 0.34, z)), mat)
    else:
        root.poly3d(((x_neck + 0.08, yc + 0.34, z), (x_tip, yc, z), (x_neck + 0.08, yc - 0.34, z)), mat)


def _round_u_arch_median_x(
    root,
    x0: float,
    x1: float,
    y_c: float,
    z_base: float,
    white_mat: int,
    foot_mat: int,
    yellow_mat: int,
) -> None:
    """Signature Beijing white round-top U-arch steel median guardrail along X (Z = 0..1.08 m)."""
    bay = 2.75
    n_bays = max(1, int(round((x1 - x0) / bay)))
    step = (x1 - x0) / n_bays
    for i in range(n_bays + 1):
        px = x0 + i * step
        # Dark trapezoidal cast base saddle + white post with yellow reflective collar
        root.box((px, y_c, z_base + 0.032), (0.24, 0.38, 0.064), foot_mat)
        root.box((px, y_c, z_base + 0.55), (0.078, 0.078, 1.00), white_mat)
        root.box((px, y_c, z_base + 0.86), (0.084, 0.084, 0.07), yellow_mat)
        root.box((px, y_c, z_base + 1.07), (0.096, 0.096, 0.042), white_mat)
        if i == n_bays:
            break
        xm = px + 0.5 * step
        root.box((xm, y_c, z_base + 0.92), (step, 0.052, 0.046), white_mat)
        root.box((xm, y_c, z_base + 0.17), (step, 0.048, 0.044), white_mat)
        # 9 vertical white round-top U-arch loops per bay
        n_loops = 9
        pitch = (step - 0.18) / n_loops
        for k in range(n_loops):
            xa = px + 0.12 + k * pitch
            xb = xa + pitch * 0.66
            xc = 0.5 * (xa + xb)
            root.box((xa, y_c, z_base + 0.57), (0.024, 0.028, 0.78), white_mat)
            root.box((xb, y_c, z_base + 0.57), (0.024, 0.028, 0.78), white_mat)
            root.beam((xa, y_c, z_base + 0.96), (xc - 0.025, y_c, z_base + 1.04), 0.024, 0.028, white_mat)
            root.beam((xc - 0.025, y_c, z_base + 1.04), (xc + 0.025, y_c, z_base + 1.04), 0.024, 0.028, white_mat)
            root.beam((xc + 0.025, y_c, z_base + 1.04), (xb, y_c, z_base + 0.96), 0.024, 0.028, white_mat)


def _viaduct_box_girder_seg(
    root,
    xc: float,
    ya: float,
    yb: float,
    web_mat: int,
    soffit_mat: int,
    fascia_mat: int,
) -> None:
    """Extruded trapezoidal concrete box-girder deck segment along Y.

    Cross-section centered at xc = +77.5:
      - Bottom soffit: width 6.2 m (x in [74.4, 80.6]) at Z = +8.35 m
      - Sloped webs flaring to width 8.4 m (x in [73.3, 81.7]) at Z = +9.82 m
      - Cantilevered upper deck wings flaring to width 9.4 m (x in [72.8, 82.2]) at Z = +9.95..+10.35 m
    """
    ym = 0.5 * (ya + yb)
    span = yb - ya
    # Shaded flat soffit underside slab + upper structural deck slab
    root.box((xc, ym, 8.41), (6.20, span, 0.12), soffit_mat)
    root.box((xc, ym, 10.15), (9.40, span, 0.40), fascia_mat)
    # Sloped trapezoidal concrete webs & underside cantilever soffit wings
    for side in (-1.0, 1.0):
        x_bot = xc + side * 3.10
        x_mid = xc + side * 4.20
        x_top = xc + side * 4.70
        if side < 0:
            root.quad((x_bot, ya, 8.35), (x_bot, yb, 8.35), (x_mid, yb, 9.84), (x_mid, ya, 9.84), web_mat)
            root.quad((x_mid, ya, 9.84), (x_mid, yb, 9.84), (x_top, yb, 9.96), (x_top, ya, 9.96), soffit_mat)
        else:
            root.quad((x_bot, yb, 8.35), (x_bot, ya, 8.35), (x_mid, ya, 9.84), (x_mid, yb, 9.84), web_mat)
            root.quad((x_mid, yb, 9.84), (x_mid, ya, 9.84), (x_top, ya, 9.96), (x_top, yb, 9.96), soffit_mat)


def _viaduct_t_pier(
    root,
    xc: float,
    yc: float,
    z_base: float,
    pier_mat: int,
    soffit_mat: int,
    dark_mat: int,
    white_mat: int | None = None,
    stripe_mat: int | None = None,
) -> None:
    """Flared concrete Metro Line 5 T-hammerhead pier (Z = z_base..+8.35 m) + PVC downspout."""
    # Chamfered pier plinth & main rectangular shaft (1.85 m E-W x 2.15 m N-S, Z = z_base..5.80 m)
    root.box((xc, yc, z_base + 0.18), (2.05, 2.35, 0.36), soffit_mat)
    h_shaft = 5.80 - (z_base + 0.36)
    root.box((xc, yc, z_base + 0.36 + 0.5 * h_shaft), (1.85, 2.15, h_shaft), pier_mat)

    # Roadside hazard warning bands (Z = +0.24..+1.80 m) on roadside piers
    if white_mat is not None and stripe_mat is not None:
        for b_idx in range(6):
            zb = 0.28 + b_idx * 0.25
            bmat = white_mat if b_idx % 2 == 0 else stripe_mat
            root.box((xc, yc, zb + 0.11), (1.89, 2.19, 0.22), bmat)

    # Flared T-hammerhead cap beam (Z = +5.80..+8.24 m, flaring from 1.85 m to 5.90 m E-W)
    prof = (
        (xc - 0.925, 5.80),
        (xc + 0.925, 5.80),
        (xc + 2.950, 7.55),
        (xc + 2.950, 8.24),
        (xc - 2.950, 8.24),
        (xc - 2.950, 7.55),
    )
    ya_c, yb_c = yc - 0.98, yc + 0.98
    n = len(prof)
    verts = [(px, ya_c, pz) for px, pz in prof] + [(px, yb_c, pz) for px, pz in prof]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    root.mesh(verts, faces, pier_mat)

    # Elastomeric bearing pads under box-girder soffit (Z = +8.24..+8.35 m)
    for dx_b in (-1.95, 0.0, 1.95):
        root.box((xc + dx_b, yc, 8.295), (0.82, 0.88, 0.11), dark_mat)

    # Vertical grey PVC rainwater drainage downspout hugging pier & hammerhead
    root.cylinder((xc - 0.98, yc + 0.72, z_base + 0.10), (xc - 0.98, yc + 0.72, 5.82), 0.065, soffit_mat, 8)
    root.cylinder((xc - 0.98, yc + 0.72, 5.82), (xc - 2.85, yc + 0.72, 7.60), 0.065, soffit_mat, 8)
    root.cylinder((xc - 2.85, yc + 0.72, 7.60), (xc - 2.85, yc + 0.72, 8.38), 0.065, soffit_mat, 8)


def _curved_streetlight_ew(
    root,
    x: float,
    y: float,
    z_base: float,
    arm_dy: float,
    pole_mat: int,
    dark_mat: int,
    lens_mat: int,
) -> None:
    """10.6 m curved silver municipal streetlight along Datun Rd."""
    root.cylinder((x, y, z_base), (x, y, z_base + 0.14), 0.24, dark_mat, 10)
    root.cylinder((x, y, z_base + 0.14), (x, y, z_base + 1.05), 0.18, dark_mat, 10, r2=0.15)
    root.cylinder((x, y, z_base + 1.05), (x, y, 9.95), 0.145, pole_mat, 10, r2=0.080)
    p0 = (x, y + arm_dy * 0.04, 9.75)
    p1 = (x, y + arm_dy * 0.52, 10.35)
    p2 = (x, y + arm_dy, 10.60)
    root.beam(p0, p1, 0.072, 0.078, pole_mat)
    root.beam(p1, p2, 0.060, 0.065, pole_mat)
    s = 1.0 if arm_dy >= 0 else -1.0
    root.box((x, y + arm_dy + s * 0.18, 10.62), (0.28, 0.64, 0.10), dark_mat)
    root.box((x, y + arm_dy + s * 0.20, 10.56), (0.20, 0.48, 0.024), lens_mat)


def build_road(ir, root) -> None:
    """Build Datun Rd boulevard, early-ending U-arch median, and Metro Line 5 viaduct."""
    wear = Random(20260902)

    # --- Materials ---
    sub_base = ir.mat("DT_R_SubBase", "#585752", kind="concrete", rough=0.90)
    asphalt_main = ir.mat("DT_R_AsphaltMain", "#43474d", kind="asphalt", rough=0.82)
    asphalt_dark = ir.mat("DT_R_AsphaltDark", "#404348", kind="asphalt", rough=0.85)
    asphalt_light = ir.mat("DT_R_AsphaltLight", "#484b50", kind="asphalt", rough=0.85)
    asphalt_polish = ir.mat("DT_R_AsphaltPolish", "#3c4046", kind="asphalt", rough=0.68)
    asphalt_sanded = ir.mat("DT_R_AsphaltSanded", "#4d5158", kind="asphalt", rough=0.76)
    tar_seam = ir.mat("DT_R_TarSeam", "#23262a", kind="asphalt", rough=0.62)

    paint_white = ir.mat("DT_R_PaintWhite", "#e6e3da", kind="paint", rough=0.45)
    paint_yellow = ir.mat("DT_R_PaintYellow", "#dfa032", kind="paint", rough=0.44)

    kerb_a = ir.mat("DT_R_GraniteKerbA", "#95948e", kind="stone", rough=0.68)
    kerb_b = ir.mat("DT_R_GraniteKerbB", "#85847e", kind="stone", rough=0.72)
    walk_tiles = (
        ir.mat("DT_R_Walk0", "#a4a39d", kind="stone", rough=0.73),
        ir.mat("DT_R_Walk1", "#989791", kind="stone", rough=0.76),
        ir.mat("DT_R_Walk2", "#adaca6", kind="stone", rough=0.72),
    )
    tactile_yellow = ir.mat("DT_R_TactileYellow", "#c59b39", kind="stone", rough=0.65)

    fence_white = ir.mat("DT_R_FenceWhite", "#d4d3ce", kind="paint", rough=0.30, metal=0.18)
    hazard_grey = ir.mat("DT_R_HazardGrey", "#54585e", kind="paint", rough=0.46)
    pole_silver = ir.mat("DT_R_PoleSilver", "#acb3ba", kind="metal", rough=0.35, metal=0.66)
    metal_dark = ir.mat("DT_R_MetalDark", "#2c3138", kind="metal", rough=0.42, metal=0.58)
    lamp_lens = ir.mat("DT_R_LampLens", "#ebf1f5", kind="glass", rough=0.14, emit=0.16)

    # Metro Line 5 Viaduct Concrete & Acoustic Railing Materials
    viaduct_fascia = ir.mat("DT_R_ViaductFascia", "#b7b5ae", kind="concrete", rough=0.74)
    viaduct_web = ir.mat("DT_R_ViaductWeb", "#9f9d96", kind="concrete", rough=0.78)
    viaduct_soffit = ir.mat("DT_R_ViaductSoffit", "#84837d", kind="concrete", rough=0.83)
    viaduct_rail = ir.mat("DT_R_ViaductRail", "#9ea5ac", kind="metal", rough=0.38, metal=0.62)
    acoustic_glass = ir.mat("DT_R_AcousticGlass", "#6b828e", kind="glass", rough=0.16, metal=0.10)
    catenary_wire = ir.mat("DT_R_CatenaryWire", "#25282d", kind="metal", rough=0.50, metal=0.52)

    sign_blue = ir.mat("DT_R_SignBlue", "#1d5399", kind="paint", rough=0.34, metal=0.10)
    sign_white = ir.mat("DT_R_SignWhite", "#f1efe9", kind="paint", rough=0.28, metal=0.06)
    sig_red = ir.mat("DT_R_SigRed", "#dd2b22", kind="paint", rough=0.22, emit=0.75)
    sig_amber = ir.mat("DT_R_SigAmber", "#d8921e", kind="paint", rough=0.26, emit=0.25)
    sig_green = ir.mat("DT_R_SigGreen", "#2ca65a", kind="paint", rough=0.22, emit=0.68)
    bin_green = ir.mat("DT_R_BinGreen", "#2c6a49", kind="paint", rough=0.38, metal=0.18)
    cast_iron = ir.mat("DT_R_CastIron", "#36393d", kind="metal", rough=0.56, metal=0.65)

    # =========================================================================
    # 0. CONTINUOUS SUB-BASE & E-W / N-S ASPHALT CARRIAGEWAYS (Z = 0.00 m)
    # =========================================================================
    # Ground sub-base across x in [-78.0, +265.0], y in [-99.5, +212.0], top Z = -0.03 m
    gx_cuts = (-78.0, 8.0, 94.0, 180.0, 265.0)
    gy_cuts = (-99.5, -22.0, 56.0, 134.0, 212.0)
    for xa, xb in zip(gx_cuts[:-1], gx_cuts[1:]):
        for ya, yb in zip(gy_cuts[:-1], gy_cuts[1:]):
            root.box((0.5 * (xa + xb), 0.5 * (ya + yb), -0.125), (xb - xa, yb - ya, 0.19), sub_base)

    # E-W Datun Rd carriageway: x in [-78.0, +265.0], y in [-15.2, +20.45], top Z = 0.00 m
    n_ew = 12
    dx_ew = (265.0 - (-78.0)) / n_ew
    for i in range(n_ew):
        xm = -78.0 + (i + 0.5) * dx_ew
        root.box((xm, 2.625, -0.03), (dx_ew, 35.65, 0.06), asphalt_main)

    # N-S Intersecting Beiyuan West Rd: x in [+68.0, +115.0], y in [-99.5, +210.0], top Z = 0.00 m
    for ya_ns, yb_ns in ((-99.5, -57.0), (-57.0, -15.2), (20.45, 84.0), (84.0, 147.0), (147.0, 210.0)):
        root.box((91.50, 0.5 * (ya_ns + yb_ns), -0.03), (47.00, yb_ns - ya_ns, 0.06), asphalt_main)

    # Tonal asphalt repair patches, longitudinal wheel-rut polish & foreground manhole covers
    for px, py, pl, pw, pmat in (
        (-28.0, -3.8, 22.0, 3.3, asphalt_dark),
        (14.0, -0.3, 21.0, 3.2, asphalt_light),
        (36.0, -7.4, 24.0, 3.3, asphalt_dark),
        (52.0, 5.2, 20.0, 3.4, asphalt_light),
        (18.0, 11.2, 22.0, 3.2, asphalt_dark),
        (138.0, -3.8, 26.0, 3.4, asphalt_dark),
    ):
        root.box((px, py, 0.0007), (pl, pw, 0.0014), pmat)

    worn_tracks(root.child((0.,0.,.0007)),-65.,246.,
                (-10.9,-7.4,-3.8,-.3,3.6,7.3,11.2),asphalt_polish,seed=307)

    for px, py, dx, dy, steps in (
        (2.0, -1.8, 0.50, 0.018, 28),
        (6.0, 5.4, 0.48, -0.020, 26),
        (-4.0, 8.2, 0.52, 0.022, 24),
        (15.0, -3.4, 0.02, -0.32, 10),
    ):
        for _ in range(steps):
            qx = px + dx + wear.uniform(-0.04, 0.04)
            qy = py + dy + wear.uniform(-0.04, 0.04)
            root.beam((px, py, 0.0022), (qx, qy, 0.0022), wear.uniform(0.014, 0.028), 0.0012, tar_seam)
            px, py = qx, qy

    # Foreground manhole at (x = +4.2, y = +3.2) (YYC_02_axis & YYC_02_facade!) + corridor manholes
    for mx, my in ((4.2, 3.2), (19.5, -2.1), (38.0, 6.4), (55.0, -5.6), (-12.0, -3.8)):
        iron_cover(root,mx,my,cast_iron,metal_dark)

    # =========================================================================
    # 1. DATUN RD LANES, SIGNATURE 1A EARLY-ENDING U-ARCH MEDIAN & NORTH ISLAND
    # =========================================================================
    # Eastbound 4 motor lanes + bike lane (y in [-15.2, +1.5]): lines at y = -2.0, -5.6, -9.2, -12.6
    for y_eb in (-2.0, -5.6, -9.2):
        _dashed_x(root, -76.0, 48.0, y_eb, 4.0, 6.0, 0.15, 0.0044, paint_white)
        # Solid white approach lane guide lines before stop line
        root.box((59.0, y_eb, 0.0034), (19.6, 0.15, 0.0020), paint_white)
        _dashed_x(root, 117.0, 262.0, y_eb, 4.0, 6.0, 0.15, 0.0044, paint_white)
    # Solid motor/bike separator line at y = -12.6 & south gutter line at y = -14.95
    for xm_s, xl_s in ((-4.3, 147.0), (190.0, 146.0)):
        root.box((xm_s, -12.60, 0.0034), (xl_s, 0.16, 0.0020), paint_white)
        root.box((xm_s, -14.95, 0.0034), (xl_s, 0.15, 0.0020), paint_white)

    for ax_eb in (16.0, 42.0, 136.0):
        for ay_eb in (-0.3, -3.8, -7.4):
            _pavement_arrow_ew(root, ax_eb, ay_eb, 0.0052, paint_white, dir_sign=1.0)

    # White stop line & N-S zebra crosswalks flanking the viaduct intersection (x ~ +71.2 & x ~ +113.5)
    root.box((69.3, -6.6, 0.0034), (0.38, 16.4, 0.0020), paint_white)
    for x_xw in (71.4, 113.5):
        for zy_i in range(-14, 19, 2):
            root.box((x_xw, float(zy_i), 0.0044), (3.40, 0.52, 0.0020), paint_white)
    # E-W zebra crosswalks across Beiyuan West Rd north & south mouths
    for y_xw_ns in (-18.0, 22.8):
        for zx_i in range(70, 114, 2):
            if 75 <= zx_i <= 80 or (y_xw_ns>0 and 90<=zx_i<=92):
                continue
            root.box((float(zx_i), y_xw_ns, 0.0044), (0.52, 3.40, 0.0020), paint_white)

    # N-S Beiyuan West Rd lane markings & under-viaduct pier protection median (x = +77.5)
    for x_ns_d in (85.0, 91.5, 98.0, 104.5):
        _dashed_y(root, x_ns_d, -97.0, -21.0, 4.0, 6.0, 0.15, 0.0044, paint_white)
        _dashed_y(root, x_ns_d, 26.0, 207.0, 4.0, 6.0, 0.15, 0.0044, paint_white)
    # Two curbside landing islands beneath the north return. End the
    # crossing approach before the passenger access, not through its feet.
    for x0,x1 in ((116.5,126.8),(143.,149.)):
        root.box(((x0+x1)*.5,17.65,.082),(x1-x0,5.41,.164),kerb_a)
    for x in (118.,124.,144.):
        for y in (15.46,19.67):
            root.cylinder((x,y,.16),(x,y,.89),.075,hazard_grey,9)
            root.cylinder((x,y,.69),(x,y,.82),.08,paint_yellow,9)
    for x in range(127,143,3):
        root.box((x,17.68,.002),(.104,5.08,.004),paint_white)
    root.box((134.5,15.19,.002),(15.2,.10,.004),paint_white)
    root.box((77.5, -57.2, 0.08), (2.40, 82.0, 0.16), kerb_b)
    root.box((77.5, 112.5, 0.08), (2.40, 191.0, 0.16), kerb_b)

    # SIGNATURE 1A — Central White Round-Top U-Arch Median Guardrail (y = +1.55, x in [-76.5, +25.0])
    root.box((-25.25, 1.40, 0.0034), (102.5, 0.13, 0.0020), paint_yellow)
    root.box((-25.25, 1.70, 0.0034), (102.5, 0.13, 0.0020), paint_yellow)
    # Dashed yellow center guide east of x = +26.0 across the wide intersection approach
    _dashed_x(root, 27.5, 67.0, 1.55, 3.0, 4.0, 0.15, 0.0044, paint_yellow)
    root.box((190.0, 1.55, 0.0034), (146.0, 0.18, 0.0020), paint_yellow)

    _round_u_arch_median_x(root, -76.5, 25.0, 1.55, 0.00, fence_white, metal_dark, paint_yellow)

    # Tall white terminal post at x = +25.05 carrying blue-and-white warning sign "注意 / 交通安全" facing West (-X)
    tx_s, ty_s = 25.05, 1.55
    root.box((tx_s, ty_s, 0.035), (0.28, 0.38, 0.07), metal_dark)
    root.cylinder((tx_s, ty_s, 0.07), (tx_s, ty_s, 2.16), 0.052, fence_white, 10)
    root.box((tx_s - 0.03, ty_s, 1.78), (0.04, 0.56, 0.68), sign_white)
    root.box((tx_s - 0.055, ty_s, 1.78), (0.02, 0.52, 0.64), sign_blue)
    root.text_3d("注意", (tx_s - 0.063, ty_s, 1.94), 0.15, sign_white, local_yaw=-0.5 * math.pi, max_width=0.44, depth=0.016)
    root.text_3d("交通安全", (tx_s - 0.063, ty_s, 1.65), 0.11, sign_white, local_yaw=-0.5 * math.pi, max_width=0.46, depth=0.016)

    # Westbound Main Lanes (y in [+1.7, +13.8])
    for y_wb in (5.6, 9.5):
        _dashed_x(root, -76.0, 67.0, y_wb, 4.0, 6.0, 0.15, 0.0044, paint_white)
        _dashed_x(root, 117.0, 262.0, y_wb, 4.0, 6.0, 0.15, 0.0044, paint_white)

    # Raised North Auxiliary Median Island (y in [+13.8, +15.0], x in [-76.5, +11.5], Z = +0.15 m)
    root.box((-32.8, 14.40, 0.075), (87.4, 1.20, 0.150), walk_tiles[1])
    for kx_i in range(44):
        kx = -75.5 + kx_i * 1.98
        km = kerb_a if kx_i % 2 == 0 else kerb_b
        root.box((kx, 13.91, 0.076), (1.94, 0.22, 0.152), km)
        root.box((kx, 14.89, 0.076), (1.94, 0.22, 0.152), km)
    # Bullnose east tip at x = +11.5, y = +14.4 + white gore chevron markings east of it (YYC_02_facade left!)
    root.cylinder((11.10, 14.40, 0.00), (11.10, 14.40, 0.152), 0.60, kerb_a, 16)
    for c_i in range(5):
        cx_g = 12.6 + c_i * 1.75
        hw_g = max(0.18, 0.55 - c_i * 0.08)
        root.quad((cx_g, 14.40, 0.005), (cx_g + 0.42, 14.40, 0.005), (cx_g - 0.35, 14.40 + hw_g, 0.005), (cx_g - 0.77, 14.40 + hw_g, 0.005), paint_white)
        root.quad((cx_g, 14.40, 0.005), (cx_g - 0.77, 14.40 - hw_g, 0.005), (cx_g - 0.35, 14.40 - hw_g, 0.005), (cx_g + 0.42, 14.40, 0.005), paint_white)

    # Foreground Silver L-Frame Cantilever Traffic-Signal & Tilted "大屯路" Street-Name Pole on North Island
    # Placed at (-2.4, +14.4) on the island so it frames cleanly inside top-left of Offset (YYC_02_facade)!
    lx_p, ly_p = -2.4, 14.40
    root.cylinder((lx_p, ly_p, 0.15), (lx_p, ly_p, 0.28), 0.28, metal_dark, 8, smooth=False)
    root.cylinder((lx_p, ly_p, 0.28), (lx_p, ly_p, 6.62), 0.175, pole_silver, 8, r2=0.14, smooth=False)
    root.cylinder((lx_p, ly_p, 6.18), (lx_p, 7.60, 6.18), 0.11, pole_silver, 8, smooth=False)
    root.beam((lx_p, ly_p - 0.12, 5.48), (lx_p, 11.4, 6.18), 0.07, 0.07, pole_silver)
    # Vertical 3-aspect traffic signal head + tilted blue road-name sign "大屯路" facing SE toward Offset
    sig_sc = root.child((lx_p, 9.20, 6.18), 0.32)
    sig_sc.box((0.0, -0.14, -0.05), (0.38, 0.24, 1.16), metal_dark)
    for dz_l, lmat in ((0.34,metal_dark),(0.,metal_dark),(-.34,sig_green)):
        sig_sc.cylinder((0.0, -0.27, dz_l - 0.05), (0.0, -0.24, dz_l - 0.05), 0.125, lmat, 14)
    sign_sc = root.child((lx_p, 11.85, 6.12), 0.34)
    sign_sc.box((0.0, -0.10, 0.0), (2.25, 0.05, 0.72), sign_blue)
    sign_sc.box((0.0, -0.13, 0.32), (2.15, 0.02, 0.036), sign_white)
    sign_sc.box((0.0, -0.13, -0.32), (2.15, 0.02, 0.036), sign_white)
    sign_sc.text_3d("大屯路", (0.0, -0.124, 0.06), 0.28, sign_white, local_yaw=0.0, max_width=1.65, depth=0.02)
    sign_sc.text_3d("西        东", (0.0, -0.124, -0.20), 0.13, sign_white, local_yaw=0.0, max_width=1.85, depth=0.016)

    # =========================================================================
    # 2. SIDEWALKS, CORNER PLAZAS & STREET FURNITURE (Z = +0.15 m)
    # =========================================================================
    # North sidewalk & NW station forecourt apron (y in [+20.45, +33.5], x in [-78..+68] & [+115..+265], Z = +0.15 m)
    root.box((-5.0, 27.00, 0.075), (146.0, 13.10, 0.150), walk_tiles[0])
    root.box((190.0, 24.50, 0.075), (150.0, 8.10, 0.150), walk_tiles[1])
    for x0_k, x1_k in ((-77.5, 67.5), (115.5, 264.5)):
        nk = int((x1_k - x0_k) / 2.0)
        for i in range(nk):
            kx = x0_k + (i + 0.5) * 2.0
            root.box((kx, 20.57, 0.076), (1.96, 0.24, 0.152), kerb_a if i % 2 == 0 else kerb_b)

    # South sidewalk & SE corner park plaza (y in [-45.0, -15.2], x in [-78..+68] & [+115..+265], Z = +0.15 m)
    for ix, (xa_s, xb_s) in enumerate(((-78.0, -5.0), (-5.0, 68.0), (115.0, 190.0), (190.0, 265.0))):
        root.box((0.5 * (xa_s + xb_s), -30.10, 0.075), (xb_s - xa_s, 29.80, 0.150), walk_tiles[ix % 3])
    for x0_k, x1_k in ((-77.5, 67.5), (115.5, 264.5)):
        nk = int((x1_k - x0_k) / 2.0)
        for i in range(nk):
            kx = x0_k + (i + 0.5) * 2.0
            root.box((kx, -15.32, 0.076), (1.96, 0.24, 0.152), kerb_a if i % 2 == 0 else kerb_b)
            if i % 9 == 4:
                root.box((kx, -14.98, 0.004), (0.68, 0.34, 0.006), cast_iron)
    root.box((-5.0, -18.6, 0.1525), (144.0, 0.38, 0.003), tactile_yellow)
    root.box((215.0, -18.6, .1525),(98.,.38,.003),tactile_yellow)
    for x in range(13,18,2):
        root.box((x,20.96,.51),(.14,.15,.72),pole_silver)
        root.box((x,20.96,.76),(.155,.164,.12),paint_yellow)

    # Trash bin at (60.5, -16.2), pedestrian signal at (58.5, -15.8), & curved silver streetlights
    root.box((60.5, -16.2, 0.56), (0.86, 0.38, 0.82), pole_silver)
    root.box((60.5, -16.0, 0.55), (0.76, 0.02, 0.52), bin_green)
    root.box((60.5, -16.2, 0.99), (0.94, 0.44, 0.06), metal_dark)

    root.cylinder((58.5, -15.8, 0.15), (58.5, -15.8, 3.42), 0.085, metal_dark, 8, smooth=False)
    root.box((58.35, -15.8, 2.86), (0.24, 0.30, 0.68), metal_dark)
    root.box((58.22, -15.8, 3.02), (0.02, 0.20, 0.20), sig_red)
    root.box((58.22, -15.8, 2.70), (0.02, 0.20, 0.20), metal_dark)

    for sl_x in (-42.,-12.,17.83,37.0,185.,224.):
        _curved_streetlight_ew(root, sl_x, 20.75, 0.15, -2.45, pole_silver, metal_dark, lamp_lens)
    for sl_xs in (-36.0, 0.5, 34.0, 63.0, 130.0, 170.0):
        _curved_streetlight_ew(root, sl_xs, -15.80, 0.15, 2.45, pole_silver, metal_dark, lamp_lens)

    # =========================================================================
    # 3. METRO LINE 5 N-S ELEVATED CONCRETE BOX-GIRDER VIADUCT (x = +77.5, y in [-99.5, +212.0])
    # =========================================================================
    vx_c = 77.50
    pier_ys = (-77.0, -46.0, -15.2, 16.2, 48.0, 80.0, 112.0, 144.0, 176.0, 206.0)
    girder_knots = (-99.5, *pier_ys, 212.0)

    # Continuous trapezoidal box-girder spans with recessed dark expansion joints at piers
    for ya_g, yb_g in zip(girder_knots[:-1], girder_knots[1:]):
        _viaduct_box_girder_seg(root, vx_c, ya_g + 0.04, yb_g - 0.04, viaduct_web, viaduct_soffit, viaduct_fascia)
        root.box((vx_c, ya_g, 10.14), (9.32, 0.08, 0.36), viaduct_soffit)

    # Flared concrete T-piers (clean 31.4 m unobstructed roadway span between y = -15.2 & y = +16.2!)
    for py_v in pier_ys:
        is_roadside = abs(py_v - (-15.2)) < 0.5 or abs(py_v - 16.2) < 0.5
        _viaduct_t_pier(
            root,
            vx_c,
            py_v,
            0.00,
            viaduct_web,
            viaduct_soffit,
            metal_dark,
            white_mat=fence_white if is_roadside else None,
            stripe_mat=hazard_grey if is_roadside else None,
        )

    # Upper viaduct 1.35 m silver-grey steel picket & translucent acoustic-panel railings (Z = +10.35..+11.70 m)
    vy0, vy1 = -99.5, 212.0
    v_len = vy1 - vy0
    v_ym = 0.5 * (vy0 + vy1)
    for x_edge in (72.88, 82.12):
        # Continuous top/mid/bottom silver rails & translucent lower acoustic wind-screen strip
        # Double top rail and fine safety fence, visible against the sky.
        for h in (11.27,11.51):
            root.box((x_edge, v_ym, h),(.045,v_len,.037),viaduct_rail)
        root.box((x_edge, 0., 12.49),(.045,104.,.037),viaduct_rail)
        root.box((x_edge, v_ym, 11.67), (0.075, v_len, 0.06), viaduct_rail)
        root.box((x_edge, v_ym, 10.98), (0.060, v_len, 0.05), viaduct_rail)
        root.box((x_edge, v_ym, 10.42), (0.060, v_len, 0.05), viaduct_rail)
        root.box((x_edge, v_ym, 10.70), (0.025, v_len - 0.2, 0.50), acoustic_glass)

        # Stanchion posts every 2.5 m + rhythmic vertical steel pickets every 0.42 m above Z = 10.98 m
        n_vp = int(round(v_len / 2.5))
        step_vp = v_len / n_vp
        for i in range(n_vp + 1):
            ry = vy0 + i * step_vp
            root.box((x_edge, ry, 11.025), (0.10, 0.10, 1.35), viaduct_rail)
            if abs(ry)<53.0:
                root.box((x_edge,ry,12.07),(.047,.047,.85),viaduct_rail)
            if i < n_vp:
                for p_k in range(1, 6):
                    py_k = ry + step_vp * (p_k / 6.0)
                    root.box((x_edge, py_k, 11.32), (0.032, 0.032, 0.66), viaduct_rail)

    # Slender grey metro catenary masts every ~31 m (Z = +10.35..+15.05 m) & overhead contact wires
    for py_c in pier_ys:
        root.box((vx_c, py_c, 12.70), (0.18, 0.20, 4.70), viaduct_rail)
        root.beam((vx_c - 2.75, py_c, 14.48), (vx_c + 2.75, py_c, 14.48), 0.07, 0.08, viaduct_rail)
        root.beam((vx_c, py_c, 13.75), (vx_c - 1.95, py_c, 14.48), 0.045, 0.045, viaduct_rail)
        root.beam((vx_c, py_c, 13.75), (vx_c + 1.95, py_c, 14.48), 0.045, 0.045, viaduct_rail)
        for wx_m in (vx_c - 2.15, vx_c + 2.15):
            root.cylinder((wx_m, py_c, 14.15), (wx_m, py_c, 14.48), 0.035, metal_dark, 8)

    for wx_m in (vx_c - 2.15, vx_c + 2.15):
        root.beam((wx_m, vy0 + 0.5, 14.15), (wx_m, vy1 - 0.5, 14.15), 0.022, 0.022, catenary_wire)
        root.beam((wx_m, vy0 + 0.5, 14.72), (wx_m, vy1 - 0.5, 14.72), 0.018, 0.018, catenary_wire)


build = build_road
