"""Xueyuan Rd (Sector 1, WDK_02_axis/facade) & Qinghua East Rd (Sector 2, WDK_02_bonus) streets.

Disjoint two-sector layout inside tile [-10000, 9000, -9000, 10000] relative to
origin = (-9389.3, 9417.2, 0.0):
  - Sector 1 (Xueyuan Rd CUMT East Gate): child scope at (0, 0, 0), yaw +11.98 deg.
  - Sector 2 (Qinghua East Rd BJFU Xueyan Center): child scope at (-440.3, +461.5, 0), yaw +1.51 deg.
"""
from math import pi, radians

from beijing_assets.road import crack_seals, iron_cover, worn_tracks


def _curved_streetlight(scope, x, y, z0, arm_dx, arm_dy, height, pole_mat, dark_mat, lens_mat):
    """Curved galvanized boulevard streetlight with directional overhang (arm_dx, arm_dy)."""
    scope.cylinder((x, y, z0), (x, y, z0 + 0.12), 0.16, dark_mat, 10)
    hs = height - 2.05
    scope.cylinder((x, y, z0 + 0.12), (x, y, hs), 0.11, pole_mat, 10, r2=0.068)
    pts = (
        (x, y, hs - 0.05),
        (x + arm_dx * 0.16, y + arm_dy * 0.16, hs + 0.65),
        (x + arm_dx * 0.46, y + arm_dy * 0.46, hs + 1.28),
        (x + arm_dx * 0.80, y + arm_dy * 0.80, hs + 1.74),
        (x + arm_dx * 1.05, y + arm_dy * 1.05, height),
    )
    rads = (0.068, 0.058, 0.048, 0.040, 0.034)
    for i in range(len(pts) - 1):
        scope.cylinder(pts[i], pts[i + 1], rads[i], pole_mat, 8, r2=rads[i + 1])
    lx, ly, lz = x + arm_dx * 1.15, y + arm_dy * 1.15, height + 0.02
    scope.box((lx, ly, lz), (0.48 if abs(arm_dx) > abs(arm_dy) else 0.24,
                             0.24 if abs(arm_dx) > abs(arm_dy) else 0.48, 0.10), dark_mat)
    scope.box((lx, ly, lz - 0.042), (0.38 if abs(arm_dx) > abs(arm_dy) else 0.18,
                                     0.18 if abs(arm_dx) > abs(arm_dy) else 0.38, 0.02), lens_mat)


def _bus_shelter_island(xy, x, y, mats):
    """Glass-and-steel main/service divider bus shelter ahead on Xueyuan Rd (WDK_02_axis center!)."""
    sh = xy.child((x, y, 0.15))
    sh.box((0.0, 0.0, 2.92), (1.85, 6.40, 0.12), mats["iron_dark"])
    for dy in (-2.85, 0.0, 2.85):
        sh.cylinder((-0.65, dy, 0.0), (-0.65, dy, 2.88), 0.065, mats["pole_galv"], 8)
    for dy in (-1.42, 1.42):
        sh.box((-0.65, dy, 1.48), (0.035, 2.72, 2.24), mats["shelter_glass"])
    sh.box((-0.55, -2.15, 1.48), (0.18, 1.25, 2.08), mats["iron_dark"])
    sh.box((-0.44, -2.15, 1.56), (0.02, 1.08, 1.66), mats["white_line"])


def build_street(ir, root):
    def mat(name, color, kind="plain", rough=.76, metal=0., emit=0.):
        return ir.mat("XY_S_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    asphalt = mat("Asphalt", "#474b52", "asphalt", .84)
    asphalt_wet = mat("AsphaltWet", "#3e4249", "asphalt", .71)
    asphalt_wear = mat("AsphaltWear", "#4b4f56", "asphalt", .80)
    base_earth = mat("BaseEarth", "#3b3e42", "plain", .88)
    urban_collar = mat("UrbanCollar", "#8a8c88", "plain", .78)
    curb_granite = mat("CurbGranite", "#8d8e89", "plain", .76)
    paver_grey = mat("PaverGrey", "#989994", "plain", .74)
    paver_warm = mat("PaverWarm", "#a29f97", "plain", .74)
    tactile = mat("Tactile", "#c49b36", "plain", .68)
    winter_turf = mat("WinterTurf", "#7d7258", "plain", .88)
    park_turf = mat("ParkTurf", "#6a6c52", "plain", .86)
    white_line = mat("WhiteLine", "#dcd8cc", "plain", .62)
    amber_line = mat("AmberLine", "#d79838", "plain", .60)
    # Segmented dark teal-green winter salt-shield canvas panels along Xueyuan Rd divider!
    salt_canvas = mat("SaltCanvas", "#285249", "plain", .78)
    median_green = mat("MedianGreen", "#2e5438", "leaf", .76)
    pole_galv = mat("PoleGalv", "#b6bec4", "metal", .36, .58)
    iron_dark = mat("IronDark", "#2d3238", "metal", .44, .52)
    steel_grate = mat("SteelGrate", "#5b6168", "metal", .46, .58)
    bollard_stone = mat("BollardStone", "#b5ae9e", "plain", .72)
    shelter_glass = mat("ShelterGlass", "#7a98a0", "glass", .13)
    lamp_lens = mat("LampLens", "#ece6d6", "plain", .30, emit=.28)

    mats = dict(iron_dark=iron_dark, pole_galv=pole_galv,
                shelter_glass=shelter_glass, white_line=white_line)

    # Sub-datum base slab & ground collar safely inside tile bounds [-610.7..+389.3, -417.2..+582.8]
    # Covers both Sector 1 (-115..+95, -95..+195) and Sector 2 (-520..-285, +395..+530) with zero cliffs!
    root.box((-210.0, 215.0, -0.32), (630.0, 635.0, 0.28), base_earth)
    root.box((-210.0, 215.0, -0.11), (630.0, 635.0, 0.14), urban_collar)

    # =========================================================================
    # 1. SECTOR 1 — XUEYUAN ROAD UNIVERSITY BOULEVARD (WDK_02_axis & facade)
    # =========================================================================
    xy = root.child((0.0, 0.0, 0.0), radians(11.98))

    # West Auxiliary Road asphalt (x_xy in [-5.3, +3.2], y_xy in [-72.0, +178.0], Z_top = 0.00m)
    xy.box((-1.05, 53.0, -0.08), (8.5, 250.0, 0.16), asphalt)
    # Interrupted tire-polish wear tracks & irregular winter crack sealant along +Y_xy
    worn_tracks(xy.child((0.0, 0.0, 0.0), pi * 0.5), -62.0, 168.0, (1.15, -1.10), asphalt_wet, seed=601)
    crack_seals(
        xy,
        ((-1.6, -8.5, -1.1, 14.0), (0.8, -3.0, 1.2, 22.5), (-3.2, -1.2, 1.6, -0.4)),
        asphalt_wet,
        seed=602,
    )
    iron_cover(xy, 1.35, 7.6, steel_grate, iron_dark)

    # Twin rectangular cast-iron storm drain grates on auxiliary asphalt (WDK_02_facade bottom!)
    for dy_g in (-0.46, 0.46):
        gx, gy = -2.45, -1.85 + dy_g
        xy.box((gx, gy, 0.004), (0.44, 0.78, 0.010), iron_dark)
        for gi in range(10):
            xy.box((gx, gy - 0.31 + gi * 0.068, 0.010), (0.38, 0.026, 0.006), steel_grate)

    # Zebra crosswalk stripes across CUMT East Gate mouth (x_xy in [-5.15, -3.25], y_xy in [-13.6, +4.4])
    for k in range(16):
        yk = -13.2 + k * 1.15
        xy.box((-4.20, yk, 0.004), (1.85, 0.50, 0.004), white_line)

    # West Campus Sidewalk & Plot Pads (interrupted at CUMT gate mouth y_xy in [-15.2, +11.4])
    xy.box((-6.75, -43.6, 0.0), (3.1, 56.8, 0.30), paver_grey)
    xy.box((-6.75, 95.2, 0.0), (3.1, 166.8, 0.30), paver_grey)
    xy.box((-5.30, -43.6, 0.08), (0.22, 56.8, 0.16), curb_granite)
    xy.box((-5.30, 95.2, 0.08), (0.22, 166.8, 0.16), curb_granite)
    xy.box((-6.65, 95.2, 0.154), (0.34, 164.0, 0.005), tactile)
    # West campus building plot ground pads outside landmark.py [-34..-5.2, -18.2..+11.4]
    xy.box((-42.0, -45.5, 0.0), (68.0, 53.5, 0.30), paver_warm)
    xy.box((-42.0, 95.5, 0.0), (68.0, 164.0, 0.30), paver_warm)
    xy.box((-56.5, -4.4, 0.0), (44.0, 32.0, 0.30), paver_warm)

    # Short cylindrical stone/yellow-top bollards flanking CUMT gate driveway curbs!
    for by in (6.4, 7.9, 9.4, 11.4, 13.4, 15.4):
        xy.cylinder((-5.05, by, 0.02), (-5.05, by, 0.56), 0.11, bollard_stone, 12)
    for by in (-14.8, -13.1, -11.4):
        xy.cylinder((-5.05, by, 0.02), (-5.05, by, 0.50), 0.09, amber_line, 10)

    # Concrete utility power poles on west campus edge (WDK_02_facade far-left!)
    for py_u in (-16.8, 26.5, 64.0):
        xy.cylinder((-7.65, py_u, 0.15), (-7.65, py_u, 10.8), 0.16, curb_granite, 10, r2=0.11)
        for cz in (9.4, 10.3):
            xy.box((-7.65, py_u, cz), (1.55, 0.08, 0.08), iron_dark)

    # Main-Auxiliary Landscaped Divider Island (x_xy in [+3.20, +6.20], Z_top = +0.15m)
    xy.box((4.70, 53.0, 0.07), (2.76, 250.0, 0.14), winter_turf)
    xy.box((3.28, 53.0, 0.08), (0.20, 250.0, 0.16), curb_granite)
    xy.box((6.12, 53.0, 0.08), (0.20, 250.0, 0.16), curb_granite)

    # Segmented dark teal-green winter salt-shield canvas barrier panels along x_xy = +3.44!
    for k in range(52):
        yc = -28.0 + k * 2.95
        if 34.0 < yc < 43.5:
            continue
        # Fabric sags between the steel uprights; keep the two end heights tied
        # to the rail rather than extruding an uninterrupted green slab.
        dip = (.053, .085, .11, .067)[k % 4]
        for dz in (-.019,.019):
            verts=[]
            for a in range(7):
                t = a/6.
                sag = 4*t*(1.-t)
                for z in (.16,.69-dip*sag):
                    verts.append((3.44+dz+.055*sag, yc-1.27+t*2.54,z))
            faces = [(i,i+1,i+3,i+2) for i in range(0,12,2)]
            xy.mesh(verts, faces if dz < 0 else [f[::-1] for f in faces], salt_canvas)

        xy.box((3.44, yc, 0.71), (0.055, 2.60, 0.03), iron_dark)
        for sy_p in (-1.27, 1.27):
            xy.box((3.44, yc + sy_p, 0.43), (0.055, 0.04, 0.56), iron_dark)

    # Divider bus shelter ahead at (+4.65, +38.8)
    _bus_shelter_island(xy, 4.65, 38.8, mats)

    # 6-Lane Xueyuan Road Main Carriageway (x_xy in [+6.20, +28.60], Z_top = 0.00m)
    xy.box((17.40, 53.0, -0.08), (22.40, 250.0, 0.16), asphalt)
    worn_tracks(
        xy.child((0.0, 0.0, 0.0), pi * 0.5),
        -66.0,
        172.0,
        (-8.0, -11.6, -15.2, -19.6, -23.2, -26.8),
        asphalt_wear,
        seed=603,
    )
    for lx_dash in (9.8, 13.4, 21.4, 25.0):
        for k in range(28):
            xy.box((lx_dash, -66.0 + k * 8.6, 0.003), (0.13, 3.8, 0.003), white_line)
    for lx_edge in (6.46, 16.85, 17.95, 28.34):
        xy.box((lx_edge, 53.0, 0.003), (0.11, 246.0, 0.003), white_line)

    # Central median curb & green winter windbreak screen at x_xy = +17.40 (WDK_02_axis right!)
    xy.box((17.40, 53.0, 0.08), (0.72, 246.0, 0.16), curb_granite)
    xy.box((17.40, 53.0, 0.64), (0.42, 244.0, 0.96), median_green)

    # East Sidewalk & University Campus Plot Pad (x_xy in [+28.60, +64.0], Z_top = +0.15m)
    xy.box((31.05, 53.0, 0.0), (4.90, 250.0, 0.30), paver_grey)
    xy.box((28.72, 53.0, 0.08), (0.24, 250.0, 0.16), curb_granite)
    xy.box((48.8, 53.0, 0.0), (30.6, 250.0, 0.30), paver_warm)

    # Streetlights along Xueyuan Rd divider & east curb
    for ly_s in (-10.0, 23.0, 56.0, 89.0, 122.0):
        _curved_streetlight(xy, 5.85, ly_s, 0.15, 1.85, 0.0, 10.2, pole_galv, iron_dark, lamp_lens)
        _curved_streetlight(xy, 29.0, ly_s + 14.0, 0.15, -1.85, 0.0, 10.2, pole_galv, iron_dark, lamp_lens)

    # =========================================================================
    # 2. SECTOR 2 — QINGHUA EAST ROAD & BJFU SEGMENT (WDK_02_bonus)
    # =========================================================================
    qh = root.child((-440.3, 461.5, 0.0), radians(1.51))

    # Full carriageway + outer bike-lane asphalt deck (u_qh in [-70, +150], v_qh in [-13.0, +13.0])
    qh.box((40.0, 0.0, -0.08), (220.0, 26.0, 0.16), asphalt)
    worn_tracks(qh, -64.0, 146.0, (-4.8, -1.6, 1.6, 4.8), asphalt_wear, seed=605)
    crack_seals(
        qh,
        ((4.0, -1.9, 28.0, -2.2), (8.5, 1.7, 34.0, 1.35), (12.0, -3.6, 13.5, 0.8)),
        asphalt_wet,
        seed=606,
    )
    iron_cover(qh, 10.5, -4.15, steel_grate, iron_dark)

    # Lane markings: dashed white center/lane lines & yellow-amber outer curb stripes
    for lv_dash in (-3.25, 0.0, 3.25):
        for k in range(25):
            qh.box((-64.0 + k * 8.6, lv_dash, 0.003), (3.8, 0.13, 0.003), white_line)
    for av_edge in (-6.34, 6.34):
        qh.box((40.0, av_edge, 0.0035), (216.0, 0.13, 0.0035), amber_line)
    for wv_bike in (-9.65, -12.75, 9.65, 12.75):
        qh.box((40.0, wv_bike, 0.003), (216.0, 0.11, 0.003), white_line)

    # Symmetrical North & South Planted Divider Verges (v_qh in [+-6.60, +-9.40], Z_top = +0.15m)
    for sv in (-1.0, 1.0):
        qh.box((40.0, sv * 8.00, 0.07), (218.0, 2.56, 0.14), winter_turf)
        qh.box((40.0, sv * 6.70, 0.08), (218.0, 0.20, 0.16), curb_granite)
        qh.box((40.0, sv * 9.30, 0.08), (218.0, 0.20, 0.16), curb_granite)

    # North Campus Sidewalk & BJFU Plot Pad (v_qh in [+13.0, +54.0], Z_top = +0.15m)
    qh.box((40.0, 15.8, 0.0), (220.0, 5.6, 0.30), paver_grey)
    qh.box((40.0, 13.12, 0.08), (220.0, 0.24, 0.16), curb_granite)
    qh.box((40.0, 15.2, 0.154), (216.0, 0.36, 0.005), tactile)
    qh.box((40.0, 36.3, 0.0), (220.0, 35.4, 0.30), paver_warm)

    # South Sidewalk, Poplar Park Greenway & Residential Plot Pad (v_qh in [-54.0, -13.0], Z_top = +0.15m)
    qh.box((40.0, -14.8, 0.0), (220.0, 3.6, 0.30), paver_grey)
    qh.box((40.0, -13.12, 0.08), (220.0, 0.24, 0.16), curb_granite)
    qh.box((40.0, -18.6, 0.07), (220.0, 4.0, 0.14), park_turf)
    qh.box((40.0, -37.3, 0.0), (220.0, 33.4, 0.30), paver_warm)

    # Curved boulevard streetlights along Qinghua East Rd divider verges
    for lu_q in (-18.0, 16.0, 50.0, 84.0, 118.0):
        _curved_streetlight(qh, lu_q, 7.15, 0.15, 0.0, -1.75, 9.6, pole_galv, iron_dark, lamp_lens)
        _curved_streetlight(qh, lu_q + 2.0, -7.15, 0.15, 0.0, 1.75, 9.6, pole_galv, iron_dark, lamp_lens)
