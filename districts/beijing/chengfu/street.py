"""Chengfu Road (A04) multi-lane street cross-section, green divider curb, white arch fence & lamps.

Near-boundary tile compliance (origin = (-11293.0, 8965.1, 0.0)):
  - North tile edge Y_enu = 9000.0 is at y_local = +34.90m!
  - Every vertex in street.py stays strictly inside x in [-100.5, +140.5], y in [-47.0, +34.55].
"""
from math import cos, pi, sin


def _white_arched_median_fence(root, x0, x1, y, rail_mat, plinth_mat, reflector_mat, detailed_range=(-28.0, 56.0)):
    """Signature Chengfu Rd continuous white round-arched steel picket median guardrail (Z=0..1.10m)."""
    span = x1 - x0
    step = 2.85
    n = max(1, round(span / step))
    dx = span / n
    for k in range(n + 1):
        xk = x0 + k * dx
        # Light-grey cast trapezoid/rectangular base block on Z=0.00m asphalt
        root.box((xk, y, 0.044), (0.28, 0.34, 0.088), plinth_mat)
        root.box((xk, y, 0.56), (0.072, 0.072, 0.98), rail_mat)
        root.box((xk, y, 1.07), (0.088, 0.088, 0.032), rail_mat)
        if k % 2 == 0:
            root.box((xk, y, 0.68), (0.078, 0.078, 0.18), reflector_mat)

    d_lo, d_hi = detailed_range
    for k in range(n):
        xa = x0 + k * dx
        xb = xa + dx
        xm = 0.5 * (xa + xb)
        # Lower double bar & upper arch-shoulder tie rail
        for hz, th in ((0.16, 0.036), (0.26, 0.024), (0.87, 0.034)):
            root.box((xm, y, hz), (dx - 0.06, 0.040, th), rail_mat)
        loops = max(6, round((dx - 0.10) / 0.185))
        lx = (dx - 0.10) / loops
        r_a = 0.5 * (lx - 0.032)
        for i in range(loops):
            xc = xa + 0.05 + (i + 0.5) * lx
            for s in (-1, 1):
                root.box((xc + s * r_a, y, 0.515), (0.018, 0.020, 0.71), rail_mat)
            if d_lo <= xm <= d_hi:
                # 5-segment sculpted round semi-circular arch top (Z = 0.87..1.05m)
                segs = 5
                for si in range(segs):
                    a0 = pi * si / segs
                    a1 = pi * (si + 1) / segs
                    p0 = (xc - r_a * cos(a0), y, 0.87 + r_a * 1.15 * sin(a0))
                    p1 = (xc - r_a * cos(a1), y, 0.87 + r_a * 1.15 * sin(a1))
                    root.beam(p0, p1, 0.020, 0.018, rail_mat)
            else:
                root.box((xc, y, 1.02), (2.0 * r_a + 0.015, 0.020, 0.022), rail_mat)


def _gooseneck_streetlight(root, x, y, arm_dir_y, pole_mat, head_mat, lens_mat):
    """Tall curved gooseneck galvanized-silver streetlight matching WDK_01_facade!"""
    root.cylinder((x, y, 0.15), (x, y, 0.25), 0.18, head_mat, 10)
    root.cylinder((x, y, 0.25), (x, y, 7.65), 0.115, pole_mat, 12, r2=0.072)
    pts = (
        (x, y, 7.60),
        (x, y + arm_dir_y * 0.28, 8.35),
        (x, y + arm_dir_y * 0.82, 9.02),
        (x, y + arm_dir_y * 1.56, 9.48),
        (x, y + arm_dir_y * 2.38, 9.72),
    )
    rads = (0.070, 0.060, 0.050, 0.042, 0.035)
    for i in range(len(pts) - 1):
        root.cylinder(pts[i], pts[i + 1], rads[i], pole_mat, 10, r2=rads[i + 1])
    lx, ly, lz = x, y + arm_dir_y * 2.62, 9.76
    root.box((lx, ly, lz), (0.26, 0.58, 0.10), head_mat)
    root.box((lx, ly, lz - 0.045), (0.20, 0.46, 0.02), lens_mat)


def build_street(ir, root):
    def mat(name, color, kind="plain", rough=.75, metal=0., emit=0.):
        return ir.mat("CF_S_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    asphalt = mat("Asphalt", "#464a50", "asphalt", .84)
    asphalt_wear = mat("AsphaltWear", "#4a4e55", "asphalt", .79)
    asphalt_dark = mat("AsphaltDark", "#3b3f45", "asphalt", .82)
    crack = mat("Crack", "#282b30", "plain", .84)
    white_line = mat("WhiteLine", "#dcd8cc", "plain", .62)
    amber_line = mat("AmberLine", "#d89234", "plain", .58)
    curb_granite = mat("CurbGranite", "#969792", "plain", .75)
    curb_joint = mat("CurbJoint", "#6e706c", "plain", .78)
    paver_north = mat("PaverNorth", "#8f918d", "plain", .74)
    paver_south = mat("PaverSouth", "#989690", "plain", .75)
    tactile = mat("Tactile", "#c49b36", "plain", .68)
    soil = mat("Soil", "#463d31", "plain", .92)
    white_fence = mat("WhiteFence", "#dadfe3", "paint", .33, .22)
    plinth_grey = mat("PlinthGrey", "#888c90", "metal", .52, .25)
    pole_silver = mat("PoleSilver", "#c8cfd4", "paint", .34, .38)
    iron_dark = mat("IronDark", "#2e3339", "metal", .44, .52)
    steel_grate = mat("SteelGrate", "#5c6268", "metal", .46, .58)
    sign_blue = mat("SignBlue", "#1e559c", "paint", .38, .12)
    lamp_lens = mat("LampLens", "#ece6d6", "plain", .30, emit=.28)

    # Sub-datum base slab strictly inside x in [-100.5, +140.5], y in [-47.0, +34.55] (<= +34.65m!)
    root.box((20.0, -6.225, -0.32), (241.0, 81.55, 0.28), asphalt_dark)

    # 1. South urban ground pad (y in [-46.5, -11.8], Z_top = +0.15m) & South granite sidewalk ([-11.8, -5.8])
    root.box((20.0, -29.15, 0.0), (240.0, 34.70, 0.30), paver_south)
    root.box((20.0, -8.80, 0.0), (240.0, 6.00, 0.30), paver_north)
    root.box((20.0, -5.92, 0.08), (240.0, 0.24, 0.16), curb_granite)
    root.box((20.0, -8.85, 0.154), (236.0, 0.38, 0.005), tactile)

    # 2. Full Chengfu Rd asphalt carriageway deck (y in [-5.80, +14.15], Z_top = 0.00m)
    root.box((20.0, 4.175, -0.09), (240.0, 19.95, 0.18), asphalt)

    # Subtle tire-track wear ribbons along main eastbound & westbound motor lanes
    for ly in (-3.6, 1.90, 4.80, 7.90, 10.75):
        for dy in (-0.72, 0.72):
            root.box((20.0, ly + dy, 0.0018), (236.0, 0.34, 0.002), asphalt_wear)

    # Foreground tar crack sealant threads (subtle street realism on foreground asphalt)
    for px, py, qx, qy in ((-5.5, 2.2, 6.8, 2.45), (3.2, 4.6, 14.5, 4.35), (-1.2, 1.1, -0.8, 4.8)):
        root.beam((px, py, 0.0025), (qx, qy, 0.0025), 0.020, 0.0015, crack)

    # 3. Foreground South Green Divider Island (y in [-1.35, +0.45], Z_top = +0.15m)
    root.box((20.0, -0.45, 0.07), (234.0, 1.52, 0.14), soil)
    for cy_edge in (-1.28, 0.38):
        root.box((20.0, cy_edge, 0.08), (234.0, 0.16, 0.16), curb_granite)
    # Individual beveled granite curbstone joints in foreground x in [-26, +46]
    for k in range(72):
        xj = -26.0 + k * 1.0
        root.box((xj, 0.385, 0.082), (0.022, 0.17, 0.162), curb_joint)

    # 4. Lane Markings: white edge lines, white dashed lane dividers & double amber/white median stripes
    for wy_solid in (-5.54, -1.58, 0.68, 5.94, 6.82, 11.92, 12.64, 13.92):
        root.box((20.0, wy_solid, 0.003), (234.0, 0.11, 0.003), white_line)
    for ay_med in (6.10, 6.66):
        root.box((20.0, ay_med, 0.0035), (234.0, 0.12, 0.0035), amber_line)
    for dy_dash in (3.35, 9.35):
        for k in range(27):
            root.box((-92.0 + k * 8.6, dy_dash, 0.003), (3.8, 0.13, 0.003), white_line)

    # 5. Cast-iron circular manhole covers (prominent in left-center foreground of WDK_01_facade!)
    for mx, my in ((-6.8, 3.25), (1.8, 3.25), (16.4, 3.35), (-22.5, 3.10)):
        root.cylinder((mx, my, 0.002), (mx, my, 0.006), 0.41, iron_dark, 24)
        root.cylinder((mx, my, 0.006), (mx, my, 0.010), 0.36, steel_grate, 24)
        root.cylinder((mx, my, 0.010), (mx, my, 0.012), 0.18, iron_dark, 18)

    # 6. Signature Continuous White Round-Arched Steel Picket Median Guardrail (y = +6.38)
    _white_arched_median_fence(root, -96.0, 136.0, 6.38, white_fence, plinth_grey, amber_line)

    # 7. Low North Bike-Lane Divider Curb (y in [+12.15, +12.42], Z_top = +0.14m)
    root.box((20.0, 12.28, 0.07), (232.0, 0.26, 0.14), curb_granite)

    # 8. North Granite Sidewalk (y in [+14.15, +17.80], Z_top = +0.15m) & North Podium Pad ([+17.80, +34.55])
    # STRICT NORTH BOUND CHECK: 17.80 + 16.75 = +34.55m <= +34.65m (< +34.90m tile boundary)!
    root.box((20.0, 15.975, 0.0), (240.0, 3.65, 0.30), paver_north)
    root.box((20.0, 26.175, 0.0), (240.0, 16.75, 0.30), paver_south)
    root.box((20.0, 14.27, 0.08), (240.0, 0.24, 0.16), curb_granite)
    root.box((20.0, 16.25, 0.154), (236.0, 0.38, 0.005), tactile)

    # Storm drain grates along north & south curbs
    for k in range(14):
        gx = -78.0 + k * 15.0
        for gy in (13.95, -5.60):
            root.box((gx, gy, 0.004), (0.68, 0.34, 0.008), iron_dark)
            for gi in range(9):
                root.box((gx - 0.26 + gi * 0.065, gy, 0.009), (0.024, 0.30, 0.005), steel_grate)

    # Recessed north curb tree pit stone collars along y = +14.85
    tree_xs = (-62.0, -48.0, -34.0, -21.0, -14.5, -6.8, 5.4, 11.6, 17.8, 25.0, 32.8, 43.5, 56.0, 72.0, 90.0, 110.0)
    for tx in tree_xs:
        root.box((tx, 14.85, 0.146), (1.26, 1.16, 0.014), soil)
        for sx in (-0.66, 0.66):
            root.box((tx + sx, 14.85, 0.158), (0.08, 1.28, 0.024), curb_granite)

    # 9. Signature Tall Curved Gooseneck Galvanized-Silver Streetlights (WDK_01_facade!)
    for lx in (-54.0, -24.0, 3.8, 34.5, 65.0, 96.0, 126.0):
        _gooseneck_streetlight(root, lx, 14.38, -1.0, pole_silver, iron_dark, lamp_lens)
    for lx in (-40.0, -8.0, 24.5, 56.0, 88.0, 120.0):
        _gooseneck_streetlight(root, lx, -6.05, 1.0, pole_silver, iron_dark, lamp_lens)

    # North-curb municipal traffic/parking sign post at x = +0.4, y = +14.42 (WDK_01_facade center-left!)
    root.cylinder((0.4, 14.42, 0.15), (0.4, 14.42, 3.35), 0.045, pole_silver, 8)
    root.box((0.4, 14.38, 2.95), (0.48, 0.03, 0.64), sign_blue)
    root.box((0.4, 14.36, 2.25), (0.36, 0.03, 0.42), white_fence)
