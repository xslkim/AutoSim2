"""Chengfu Rd & Heqing Rd T-intersection, median fence termination, crosswalks & traffic signals.

EXTREME NEAR-BOUNDARY NORTH CLIP COMPLIANCE (origin = (-10769.6, 8993.2, 0.0)):
  - North tile boundary Y_enu = 9000.0 is at y_local = +6.80m!
  - EVERY vertex in street.py is strictly bounded inside x in [-86.5, +205.5], y in [-103.5, +6.55].
"""
from math import cos, pi, sin, tau


def _hairpin_median_fence(root, x0, x1, y, rail_mat, plinth_mat, reflector_mat, detailed_max_x=45.0):
    """Beijing white round-arched steel hairpin median barrier terminating cleanly on cast plinths."""
    span = x1 - x0
    if span < 0.8:
        return
    step = 2.90
    n = max(1, round(span / step))
    dx = span / n
    for k in range(n + 1):
        xk = x0 + k * dx
        root.box((xk, y, 0.044), (0.28, 0.34, 0.088), plinth_mat)
        root.box((xk, y, 0.46), (0.074, 0.074, 0.84), rail_mat)
        if k == 0 or k == n or k % 3 == 0:
            root.box((xk, y, 0.58), (0.080, 0.080, 0.22), reflector_mat)
    for k in range(n):
        xa = x0 + k * dx
        xb = xa + dx
        xm = 0.5 * (xa + xb)
        root.box((xm, y, 0.155), (dx - 0.06, 0.048, 0.042), rail_mat)
        loops = max(5, round((dx - 0.12) / 0.29))
        lx = (dx - 0.12) / loops
        r_loop = 0.5 * (lx - 0.058)
        for i in range(loops):
            xc = xa + 0.06 + (i + 0.5) * lx
            for s in (-1, 1):
                root.box((xc + s * r_loop, y, 0.44), (0.028, 0.030, 0.56), rail_mat)
            if xm <= detailed_max_x:
                segs = 6
                for si in range(segs):
                    a0 = pi * si / segs
                    a1 = pi * (si + 1) / segs
                    p0 = (xc - r_loop * cos(a0), y, 0.71 + r_loop * 1.08 * sin(a0))
                    p1 = (xc - r_loop * cos(a1), y, 0.71 + r_loop * 1.08 * sin(a1))
                    root.beam(p0, p1, 0.030, 0.028, rail_mat)
            else:
                root.box((xc, y, 0.81), (2.0 * r_loop + 0.02, 0.030, 0.028), rail_mat)


def _no_uturn_sign(root, x, y, post_mat, board_mat, border_mat, red_mat, black_mat):
    """Rectangular white/red-circle 'No U-Turn (禁止掉头)' sign capping median nose at (+11.65, +3.25)."""
    root.cylinder((x, y, 0.0), (x, y, 0.05), 0.14, black_mat, 10)
    root.cylinder((x, y, 0.05), (x, y, 2.58), 0.042, post_mat, 10)
    # White rectangular backing plate (0.64m wide x 0.94m tall, Z = 1.66..2.60m, facing -X West!)
    zc = 2.13
    root.box((x - 0.035, y, zc), (0.026, 0.64, 0.94), board_mat)
    root.box((x - 0.046, y, zc), (0.008, 0.60, 0.90), border_mat)
    root.box((x - 0.049, y, zc), (0.008, 0.56, 0.86), board_mat)
    # Upper prohibitory red ring (center Z = 2.26m, radius = 0.22m) + diagonal red slash
    zr = 2.26
    r_out = 0.205
    segs = 16
    for i in range(segs):
        a0 = i * tau / segs
        a1 = (i + 1) * tau / segs
        p0 = (x - 0.056, y + r_out * cos(a0), zr + r_out * sin(a0))
        p1 = (x - 0.056, y + r_out * cos(a1), zr + r_out * sin(a1))
        root.beam(p0, p1, 0.012, 0.044, red_mat)
    # Black U-turn arrow inside circle
    root.box((x - 0.055, y - 0.07, zr - 0.02), (0.010, 0.036, 0.18), black_mat)
    root.box((x - 0.055, y + 0.07, zr - 0.01), (0.010, 0.036, 0.16), black_mat)
    root.beam((x - 0.055, y - 0.07, zr + 0.07), (x - 0.055, y, zr + 0.11), 0.010, 0.034, black_mat)
    root.beam((x - 0.055, y, zr + 0.11), (x - 0.055, y + 0.07, zr + 0.07), 0.010, 0.034, black_mat)
    root.poly3d(((x - 0.056, y + 0.01, zr - 0.07),
                 (x - 0.056, y + 0.13, zr - 0.07),
                 (x - 0.056, y + 0.07, zr - 0.15)), black_mat)
    # Red prohibitory diagonal slash over U-turn arrow
    root.beam((x - 0.058, y + 0.145, zr + 0.145),
              (x - 0.058, y - 0.145, zr - 0.145), 0.012, 0.040, red_mat)
    # Lower time-restriction sub-plate ("06:00-23:00")
    root.box((x - 0.055, y, 1.83), (0.008, 0.48, 0.15), border_mat)
    root.box((x - 0.058, y, 1.83), (0.006, 0.45, 0.12), board_mat)
    root.text_3d("06:00-23:00", (x - 0.060, y, 1.83), 0.068, black_mat,
                 local_yaw=-pi * 0.5, max_width=0.41, depth=0.008)


def _road_arrow(root, x, y, kind, paint_mat):
    """Painted white pavement directional arrows (straight, left_straight, right)."""
    z = 0.004
    if kind in ("straight", "left_straight"):
        root.box((x - 0.35, y, z), (2.50, 0.28, 0.004), paint_mat)
        root.poly3d(((x + 0.85, y - 0.52, z), (x + 0.85, y + 0.52, z), (x + 1.95, y, z)), paint_mat)
    if kind == "left_straight":
        root.beam((x - 0.15, y + 0.10, z), (x + 0.55, y + 0.72, z), 0.24, 0.004, paint_mat)
        root.poly3d(((x + 0.38, y + 0.96, z), (x + 0.76, y + 0.48, z), (x + 0.95, y + 1.06, z)), paint_mat)
    if kind == "right":
        root.box((x - 0.55, y, z), (2.00, 0.28, 0.004), paint_mat)
        root.beam((x + 0.35, y, z), (x + 1.05, y - 0.68, z), 0.26, 0.004, paint_mat)
        root.poly3d(((x + 0.85, y - 0.95, z), (x + 1.26, y - 0.45, z), (x + 1.48, y - 1.05, z)), paint_mat)


def _signal_head_3(root, x, y, z, dark_mat, red_emit, amber_mat, green_mat, active="green"):
    """Vertical 3-aspect traffic signal housing facing -X (West)."""
    root.box((x, y, z), (0.24, 0.36, 0.96), dark_mat)
    for idx, (dz, col) in enumerate(((0.28, red_emit if active == "red" else amber_mat),
                                     (0.0, amber_mat),
                                     (-0.28, green_mat if active == "green" else amber_mat))):
        root.cylinder((x - 0.12, y, z + dz), (x - 0.145, y, z + dz), 0.105, col, 12)
        root.box((x - 0.16, y, z + dz + 0.10), (0.10, 0.23, 0.02), dark_mat)


def _curved_streetlight(root, x, y, z0, arm_dy, height, pole_mat, dark_mat, lens_mat):
    """Curved galvanized streetlight pole; arm_dy controls overhang direction & north clip safety."""
    root.cylinder((x, y, z0), (x, y, z0 + 0.12), 0.17, dark_mat, 10)
    h_straight = height - 2.15
    root.cylinder((x, y, z0 + 0.12), (x, y, h_straight), 0.118, pole_mat, 12, r2=0.072)
    pts = (
        (x, y, h_straight - 0.05),
        (x, y + arm_dy * 0.14, h_straight + 0.68),
        (x, y + arm_dy * 0.42, h_straight + 1.32),
        (x, y + arm_dy * 0.76, h_straight + 1.78),
        (x, y + arm_dy * 1.04, height),
    )
    rads = (0.072, 0.062, 0.052, 0.044, 0.036)
    for i in range(len(pts) - 1):
        root.cylinder(pts[i], pts[i + 1], rads[i], pole_mat, 10, r2=rads[i + 1])
    lx, ly, lz = x, y + arm_dy * 1.14, height + 0.03
    root.box((lx, ly, lz), (0.28, 0.58, 0.10), dark_mat)
    root.box((lx, ly, lz - 0.045), (0.22, 0.46, 0.02), lens_mat)


def build_street(ir, root):
    def mat(name, color, kind="plain", rough=.75, metal=0., emit=0.):
        return ir.mat("WDK_S_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    asphalt = mat("Asphalt", "#51545a", "asphalt", .85)
    asphalt_wear = mat("AsphaltWear", "#4c5056", "asphalt", .81)
    asphalt_dark = mat("AsphaltDark", "#3c4046", "asphalt", .83)
    white_line = mat("WhiteLine", "#dedad0", "plain", .62)
    faded_arrow = mat("FadedArrow", "#b0aea6", "plain", .74)
    amber_line = mat("AmberLine", "#d99836", "plain", .58)
    curb_stone = mat("CurbStone", "#8f908b", "plain", .76)
    paver_grey = mat("PaverGrey", "#9a9b96", "plain", .74)
    paver_plaza = mat("PaverPlaza", "#a4a39d", "plain", .73)
    tactile = mat("Tactile", "#c59c36", "plain", .68)
    white_fence = mat("WhiteFence", "#dce0e4", "paint", .33, .22)
    plinth_dark = mat("PlinthDark", "#3b3f45", "metal", .52, .35)
    pole_galv = mat("PoleGalv", "#b8c0c6", "metal", .36, .58)
    iron_dark = mat("IronDark", "#2b3036", "metal", .44, .52)
    sign_red = mat("SignRed", "#c42b28", "paint", .36, .10)
    sign_blue = mat("SignBlue", "#1c56a4", "paint", .36, .12)
    sig_red = mat("SigRed", "#d92b26", "plain", .28, emit=.65)
    sig_green = mat("SigGreen", "#28b856", "plain", .28, emit=.65)
    sig_off = mat("SigOff", "#25292e", "plain", .52)
    lamp_lens = mat("LampLens", "#ece6d6", "plain", .30, emit=.28)

    # Sub-datum base slab strictly inside x in [-86.5, +205.5], y in [-103.5, +6.55] (<= +6.60m!)
    root.box((59.5, -48.475, -0.32), (292.0, 110.05, 0.28), asphalt_dark)

    # 1. Chengfu Road Asphalt Deck (x in [-86.0, +205.0], y in [-11.20, +6.55], Z_top = 0.00m)
    root.box((59.5, -2.325, -0.09), (291.0, 17.75, 0.18), asphalt)
    # Heqing Road South Branch Asphalt Deck (x in [+13.6, +48.8], y in [-86.0, -11.20], Z_top = 0.00m)
    root.box((31.2, -48.6, -0.09), (35.2, 74.8, 0.18), asphalt)

    # Subtle weathered longitudinal tire-track polish ribbons along Chengfu Rd lanes
    for ly in (4.90, 1.55, -1.58, -4.72, -7.85):
        for dy in (-0.72, 0.72):
            if ly + dy + 0.18 <= 6.52:
                root.box((59.5, ly + dy, 0.0018), (284.0, 0.34, 0.002), asphalt_wear)

    # 2. South Sidewalks & Urban Plot Ground Pads (Z_top = +0.15m, strictly y <= -11.20m)
    # West-South block pad & sidewalk (x in [-86.0, +13.6], y in [-103.0, -11.20])
    root.box((-36.2, -57.1, 0.0), (99.6, 91.8, 0.30), paver_grey)
    root.box((-36.2, -11.32, 0.08), (99.6, 0.24, 0.16), curb_stone)
    root.box((-36.2, -13.10, 0.154), (96.0, 0.38, 0.005), tactile)
    # East-South U-CENTER & Station plaza sidewalk & plot pad (x in [+48.8, +205.0], y in [-103.0, -11.20])
    root.box((126.9, -57.1, 0.0), (156.2, 91.8, 0.30), paver_plaza)
    root.box((126.9, -11.32, 0.08), (156.2, 0.24, 0.16), curb_stone)
    root.box((126.9, -13.10, 0.154), (152.0, 0.38, 0.005), tactile)
    # Heqing Rd West & East curbs (y in [-86.0, -12.5])
    root.box((13.48, -49.2, 0.08), (0.24, 73.6, 0.16), curb_stone)
    root.box((48.92, -49.2, 0.08), (0.24, 73.6, 0.16), curb_stone)
    # Curb wheelchair/bike transition ramp markings on SW & SE intersection corners
    root.box((13.6, -11.8, 0.08), (3.2, 1.2, 0.15), paver_plaza)
    root.box((48.8, -11.8, 0.08), (3.2, 1.2, 0.15), paver_plaza)

    # 3. Signature White Round-Arched Median Guardrail Termination & "No U-Turn" Sign!
    # West approach median (x in [-82.0, +11.4], y = +3.25) flanked by double yellow & white lines
    for ay in (2.99, 3.51):
        root.box((-35.3, ay, 0.0035), (93.6, 0.11, 0.0035), amber_line)
        root.box((124.0, ay, 0.0035), (144.0, 0.11, 0.0035), amber_line)
    for wy in (2.83, 3.67):
        root.box((-35.3, wy, 0.003), (93.6, 0.10, 0.003), white_line)
        root.box((124.0, wy, 0.003), (144.0, 0.10, 0.003), white_line)

    _hairpin_median_fence(root, -82.0, 11.4, 3.25, white_fence, plinth_dark, amber_line)
    _no_uturn_sign(root, 11.68, 3.25, white_fence, white_line, iron_dark, sign_red, iron_dark)
    # Post-intersection eastern white median barrier resuming at x in [+52.0, +196.0], y = +3.25
    _hairpin_median_fence(root, 52.0, 196.0, 3.25, white_fence, plinth_dark, amber_line, detailed_max_x=78.0)

    # 4. Lane Dividers, Stop Line, Pavement Directional Arrows & Zebra Crosswalks!
    # Approach solid lane lines (x in [-16.0, +12.2]) & dashed lane lines (x < -16 and x > +52)
    for ly in (0.02, -3.14, -6.28, -9.35):
        if ly > -9.0:
            root.box((-1.9, ly, 0.003), (28.2, 0.12, 0.003), white_line)
            for k in range(8):
                root.box((-80.0 + k * 8.2, ly, 0.003), (3.6, 0.12, 0.003), white_line)
            for k in range(16):
                root.box((54.0 + k * 8.6, ly, 0.003), (3.8, 0.12, 0.003), white_line)
        else:
            root.box((-35.0, ly, 0.003), (95.0, 0.12, 0.003), white_line)
            root.box((125.0, ly, 0.003), (148.0, 0.12, 0.003), white_line)

    # Transverse eastbound stop line at x = +12.35 (y in [-10.8, +2.82])
    root.box((12.35, -3.99, 0.004), (0.42, 13.62, 0.004), white_line)

    # Foreground weathered white directional lane arrows at x = +8.8 (matching WDK_01_axis!)
    _road_arrow(root, 8.8, 1.50, "left_straight", faded_arrow)
    _road_arrow(root, 8.8, -1.58, "straight", faded_arrow)
    _road_arrow(root, 8.8, -4.72, "straight", faded_arrow)
    _road_arrow(root, 8.8, -7.85, "right", faded_arrow)
    # Subtle tar crack sealant threads on foreground intersection approach
    for px, py, qx, qy in ((3.2, -0.4, 11.8, -0.6), (4.5, -3.8, 13.5, -3.5), (6.0, 1.1, 6.4, -5.2)):
        root.beam((px, py, 0.0025), (qx, qy, 0.0025), 0.022, 0.0015, asphalt_dark)

    # Main Chengfu Rd wide zebra crosswalk at x in [+18.5, +24.8] (y in [-10.6, +6.20] <= +6.55!)
    for k in range(15):
        yc = -10.2 + k * 1.16
        if yc + 0.28 <= 6.45:
            root.box((21.65, yc, 0.0045), (5.8, 0.52, 0.004), white_line)
    # White pedestrian refuge bollards just west of north crosswalk (x = +16.2, y in [3.9, 6.0])
    for by in (3.95, 4.95, 5.95):
        root.cylinder((16.2, by, 0.0), (16.2, by, 0.82), 0.055, white_fence, 10)
        root.cylinder((16.2, by, 0.66), (16.2, by, 0.74), 0.057, sign_red, 10)

    # Heqing Rd south branch zebra crosswalk (x in [+24.5, +46.5], y = -12.2) & center lines
    for k in range(16):
        xc = 25.2 + k * 1.38
        root.box((xc, -12.2, 0.0045), (0.54, 3.6, 0.004), white_line)
    for dx_hq in (-0.22, 0.22):
        root.box((31.2 + dx_hq, -50.5, 0.0035), (0.11, 69.0, 0.0035), amber_line)
    for lx_hq in (22.5, 39.8):
        for k in range(8):
            root.box((lx_hq, -18.0 - k * 8.2, 0.003), (0.12, 3.6, 0.003), white_line)

    # 5. Traffic Signal Gantries (WDK_01_axis upper-left & center-right!)
    # (A) Left/North Cantilevered Signal Mast at (x = +13.8, y = +6.20, max y <= +6.42m < +6.60m!)
    root.cylinder((13.8, 6.20, 0.0), (13.8, 6.20, 0.10), 0.21, iron_dark, 10)
    root.cylinder((13.8, 6.20, 0.10), (13.8, 6.20, 6.25), 0.145, pole_galv, 10, r2=0.115)
    # Auxiliary lower 3-lamp signal head on left mast shaft (Z = 4.05m)
    _signal_head_3(root, 13.65, 6.08, 4.05, iron_dark, sig_red, sig_off, sig_green, active="green")
    # Twin-chord cantilevered truss arm projecting SOUTHWARD (y from +6.20 to +0.55, Z = 5.65..6.02m)
    for az in (5.66, 6.00):
        root.cylinder((13.8, 6.20, az), (13.8, 0.55, az), 0.055, pole_galv, 10)
    for k in range(6):
        ya = 5.8 - k * 0.92
        root.beam((13.8, ya, 5.68), (13.8, ya - 0.46, 5.98), 0.028, 0.028, pole_galv)
        root.beam((13.8, ya - 0.46, 5.98), (13.8, ya - 0.92, 5.68), 0.028, 0.028, pole_galv)
    # White backplate panel & two 3-lamp signal heads hanging over eastbound lanes!
    root.box((13.72, 4.15, 5.45), (0.03, 1.85, 0.52), white_fence)
    _signal_head_3(root, 13.68, 2.15, 5.82, iron_dark, sig_red, sig_off, sig_green, active="green")
    _signal_head_3(root, 13.68, 0.82, 5.82, iron_dark, sig_red, sig_off, sig_green, active="green")

    # (B) Right/SE Corner Traffic Signal Mast & Blue "荷清路" Street Plaque at (x = +46.8, y = -12.4)
    root.cylinder((46.8, -12.4, 0.15), (46.8, -12.4, 5.95), 0.135, iron_dark, 10, r2=0.105)
    root.cylinder((46.8, -12.4, 5.65), (46.8, -7.2, 5.65), 0.058, iron_dark, 10)
    _signal_head_3(root, 46.68, -12.25, 4.10, iron_dark, sig_red, sig_off, sig_green, active="red")
    _signal_head_3(root, 46.68, -9.80, 5.65, iron_dark, sig_red, sig_off, sig_green, active="green")
    _signal_head_3(root, 46.68, -7.55, 5.65, iron_dark, sig_red, sig_off, sig_green, active="green")
    # Blue "荷清路" street-name sign plate facing -X (West, local_yaw = -pi * 0.5!)
    root.box((46.68, -8.70, 5.55), (0.04, 1.24, 0.44), white_fence)
    root.box((46.65, -8.70, 5.55), (0.02, 1.18, 0.38), sign_blue)
    root.text_3d("荷清路", (46.64, -8.70, 5.55), 0.20, white_line,
                 local_yaw=-pi * 0.5, max_width=1.02, depth=0.015)

    # 6. Curved Galvanized Streetlights (prominent right foreground (+16.6, -11.4) + avenue pairs!)
    _curved_streetlight(root, 16.6, -11.45, 0.15, 2.25, 10.55, pole_galv, iron_dark, lamp_lens)
    for sx_e in (-22.0, 58.0, 84.0, 128.0, 164.0):
        _curved_streetlight(root, sx_e, -11.50, 0.15, 2.10, 9.85, pole_galv, iron_dark, lamp_lens)
    for nx_e in (60.0, 86.0, 130.0, 166.0):
        # North poles sit at y = +6.30 (<= +6.47m) and curve SOUTHWARD (arm_dy = -1.95) inside tile!
        _curved_streetlight(root, nx_e, 6.30, 0.0, -1.95, 9.85, pole_galv, iron_dark, lamp_lens)
