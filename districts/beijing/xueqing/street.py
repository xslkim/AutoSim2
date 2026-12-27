"""Xueqing Road (A07) & Shibanfang South Road multi-lane arterials, arch fences, verges & shelters.

Implements the two street-level structural signatures of A07 `xueqing`:
  1. Xueqing Rd North-South Arterial (`QH_01_axis`, x in [-21.5, +22.0], y in [-88.0, +235.0]):
     - 6-lane weathered asphalt carriageway (x in [-13.6, +6.6], Z=0.00m) with tire-track sheen,
       foreground cast-iron manhole cover at (+4.6, +5.4), painted northbound left-turn arrow at
       (-1.85, +14.8), dashed lane lines, and double amber median stripes.
     - Left continuous white round-arched steel hairpin median guardrail (x = -3.60, Z=0..1.08m)
       on bevelled grey cast base blocks (open at the Shibanfang South Rd junction mouth).
     - Right bevelled-granite-curbed green turf & tree divider verge (x in [+6.6, +9.4], Z=+0.15m),
       east bike lane (x in [+9.4, +13.2], Z=0.00m), east granite sidewalk (x in [+13.2, +22.0],
       Z=+0.15m) with dual-compartment metal trash bin at (+13.55, +13.9) and 3 multi-bay dark-brown
       glass-and-blue-lightbox bus shelters at x = +14.15, y in (+20.5, +31.5, +42.5).
  2. Shibanfang South Rd East-West Corridor (`QH_01_facade`, x in [+6.6, +198.0], y in [-57.5, -38.4]):
     - 4-lane asphalt carriageway (y in [-55.0, -39.8], Z=0.00m) with continuous white round-arched
       steel hairpin median guardrail along y = -47.60 across the foreground of `Facade` camera,
       north granite curb apron (y in [-39.8, -38.42]), and tall Y-forked twin-arm galvanized
       streetlights framing Shengxi 8 Shopping Mall.
"""
from math import cos, pi, sin
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks


def _hairpin_arch_fence_y(root, x, y0, y1, rail_mat, plinth_mat, reflector_mat, detail_range=(-14.0, 68.0)):
    """Continuous Beijing white round-arched hairpin steel median guardrail running along Y."""
    span = y1 - y0
    step = 2.95
    n = max(1, round(span / step))
    dy = span / n
    for k in range(n + 1):
        yk = y0 + k * dy
        # Bevelled cast grey base block straddling double yellow stripe on Z=0.00m
        root.box((x, yk, 0.035), (0.38, 0.27, 0.070), plinth_mat)
        root.box((x, yk, 0.078), (0.28, 0.22, 0.028), plinth_mat)
        # Square white steel post + cap
        root.box((x, yk, 0.56), (0.074, 0.074, 0.96), rail_mat)
        root.box((x, yk, 1.055), (0.090, 0.090, 0.028), rail_mat)
        if k % 2 == 0:
            root.box((x, yk, 0.86), (0.078, 0.078, 0.12), reflector_mat)

    d_lo, d_hi = detail_range
    for k in range(n):
        ya = y0 + k * dy
        yb = ya + dy
        ym = 0.5 * (ya + yb)
        # Lower horizontal rail (Z=0.15m) & upper tie bar below arch springline (Z=0.79m)
        root.box((x, ym, 0.15), (0.038, dy - 0.06, 0.036), rail_mat)
        root.box((x, ym, 0.79), (0.028, dy - 0.06, 0.024), rail_mat)
        loops = max(6, round((dy - 0.10) / 0.19))
        ly = (dy - 0.10) / loops
        r_a = 0.5 * (ly - 0.030)
        for i in range(loops):
            yc = ya + 0.05 + (i + 0.5) * ly
            for s in (-1, 1):
                root.box((x, yc + s * r_a, 0.535), (0.020, 0.018, 0.75), rail_mat)
            if d_lo <= ym <= d_hi:
                segs = 6
                for si in range(segs):
                    a0 = pi * si / segs
                    a1 = pi * (si + 1) / segs
                    p0 = (x, yc - r_a * cos(a0), 0.91 + r_a * 1.18 * sin(a0))
                    p1 = (x, yc - r_a * cos(a1), 0.91 + r_a * 1.18 * sin(a1))
                    root.beam(p0, p1, 0.020, 0.018, rail_mat)
            else:
                root.box((x, yc, 0.99), (0.020, 2.0 * r_a + 0.014, 0.024), rail_mat)


def _hairpin_arch_fence_x(root, x0, x1, y, rail_mat, plinth_mat, reflector_mat, detail_range=(78.0, 138.0)):
    """Continuous Beijing white round-arched hairpin steel median guardrail running along X."""
    span = x1 - x0
    step = 3.05
    n = max(1, round(span / step))
    dx = span / n
    for k in range(n + 1):
        xk = x0 + k * dx
        root.box((xk, y, 0.035), (0.28, 0.38, 0.070), plinth_mat)
        root.box((xk, y, 0.078), (0.22, 0.28, 0.028), plinth_mat)
        root.box((xk, y, 0.55), (0.074, 0.074, 0.94), rail_mat)
        root.box((xk, y, 1.035), (0.090, 0.090, 0.028), rail_mat)
        if k % 2 == 1:
            root.box((xk, y, 0.84), (0.078, 0.078, 0.12), reflector_mat)

    d_lo, d_hi = detail_range
    for k in range(n):
        xa = x0 + k * dx
        xb = xa + dx
        xm = 0.5 * (xa + xb)
        root.box((xm, y, 0.15), (dx - 0.06, 0.038, 0.036), rail_mat)
        root.box((xm, y, 0.78), (dx - 0.06, 0.028, 0.024), rail_mat)
        loops = max(6, round((dx - 0.10) / 0.19))
        lx = (dx - 0.10) / loops
        r_a = 0.5 * (lx - 0.030)
        for i in range(loops):
            xc = xa + 0.05 + (i + 0.5) * lx
            for s in (-1, 1):
                root.box((xc + s * r_a, y, 0.525), (0.018, 0.020, 0.73), rail_mat)
            if d_lo <= xm <= d_hi:
                segs = 7
                for si in range(segs):
                    a0 = pi * si / segs
                    a1 = pi * (si + 1) / segs
                    p0 = (xc - r_a * cos(a0), y, 0.89 + r_a * 1.22 * sin(a0))
                    p1 = (xc - r_a * cos(a1), y, 0.89 + r_a * 1.22 * sin(a1))
                    root.beam(p0, p1, 0.020, 0.018, rail_mat)
            else:
                root.box((xc, y, 0.98), (2.0 * r_a + 0.014, 0.020, 0.024), rail_mat)


def _curved_streetlight_x(root, x, y, arm_dir_x, pole_mat, head_mat, lens_mat, twin_aux=False):
    """Galvanized curved streetlight arching along +-X (single arm on west, Y-twin arm on east divider)."""
    root.cylinder((x, y, 0.15), (x, y, 0.28), 0.18, head_mat, 10)
    root.cylinder((x, y, 0.28), (x, y, 7.65), 0.118, pole_mat, 12, r2=0.072)
    pts = (
        (x, y, 7.60),
        (x + arm_dir_x * 0.30, y, 8.38),
        (x + arm_dir_x * 0.86, y, 9.06),
        (x + arm_dir_x * 1.62, y, 9.56),
        (x + arm_dir_x * 2.48, y, 9.84),
    )
    rads = (0.070, 0.060, 0.050, 0.042, 0.034)
    for i in range(len(pts) - 1):
        root.cylinder(pts[i], pts[i + 1], rads[i], pole_mat, 10, r2=rads[i + 1])
    lx, ly, lz = x + arm_dir_x * 2.72, y, 9.88
    root.box((lx, ly, lz), (0.58, 0.26, 0.10), head_mat)
    root.box((lx, ly, lz - 0.046), (0.46, 0.20, 0.02), lens_mat)

    if twin_aux:
        d2 = -arm_dir_x
        apts = (
            (x, y, 6.95),
            (x + d2 * 0.24, y, 7.55),
            (x + d2 * 0.68, y, 8.08),
            (x + d2 * 1.24, y, 8.46),
            (x + d2 * 1.76, y, 8.66),
        )
        arads = (0.058, 0.050, 0.042, 0.036, 0.030)
        for i in range(len(apts) - 1):
            root.cylinder(apts[i], apts[i + 1], arads[i], pole_mat, 9, r2=arads[i + 1])
        ax, ay, az = x + d2 * 1.96, y, 8.70
        root.box((ax, ay, az), (0.48, 0.22, 0.09), head_mat)
        root.box((ax, ay, az - 0.042), (0.38, 0.17, 0.02), lens_mat)


def _y_fork_twin_streetlight_ew(root, x, y, pole_mat, head_mat, lens_mat):
    """Tall symmetrical Y-forked twin-arm galvanized streetlight on Shibanfang South Rd (`QH_01_facade`!)."""
    root.cylinder((x, y, 0.16), (x, y, 0.30), 0.19, head_mat, 10)
    root.cylinder((x, y, 0.30), (x, y, 8.15), 0.125, pole_mat, 12, r2=0.076)
    for sx in (-1.0, 1.0):
        pts = (
            (x, y, 8.08),
            (x + sx * 0.32, y - 0.06, 8.95),
            (x + sx * 0.92, y - 0.14, 9.75),
            (x + sx * 1.72, y - 0.22, 10.38),
            (x + sx * 2.55, y - 0.28, 10.78),
        )
        rads = (0.068, 0.058, 0.048, 0.040, 0.032)
        for i in range(len(pts) - 1):
            root.cylinder(pts[i], pts[i + 1], rads[i], pole_mat, 10, r2=rads[i + 1])
        lx, ly, lz = x + sx * 2.82, y - 0.30, 10.88
        root.beam((x + sx * 2.55, y - 0.28, 10.78), (lx + sx * 0.20, ly, lz + 0.12), 0.22, 0.09, head_mat)
        root.box((lx, ly, lz - 0.03), (0.44, 0.18, 0.02), lens_mat)


def _bus_shelter(root, x, y, frame_mat, roof_mat, glass_mat, ad_blue, ad_green, route_warm, bench_mat):
    """Beijing dark-brown/charcoal flat-canopy bus shelter with sky-blue & green ad lightboxes."""
    z0 = 0.15
    L = 7.60
    # 4 vertical steel columns & flat cantilevered fascia canopy
    for sy in (-3.45, -1.15, 1.15, 3.45):
        root.box((x + 0.42, y + sy, z0 + 1.35), (0.11, 0.11, 2.70), frame_mat)
    root.box((x - 0.04, y, z0 + 2.75), (1.76, L + 0.50, 0.11), roof_mat)
    root.box((x - 0.04, y, z0 + 2.82), (1.84, L + 0.58, 0.04), frame_mat)

    # Transverse south-end sky-blue/green landscape poster lightbox (prominent in QH_01_axis right!)
    sy_end = y - 3.52
    root.box((x - 0.08, sy_end, z0 + 1.32), (1.28, 0.16, 2.08), frame_mat)
    root.box((x - 0.08, sy_end - 0.085, z0 + 1.66), (1.12, 0.015, 1.06), ad_blue)
    root.box((x - 0.08, sy_end - 0.085, z0 + 0.84), (1.12, 0.015, 0.58), ad_green)
    root.box((x - 0.08, sy_end + 0.085, z0 + 1.66), (1.12, 0.015, 1.06), ad_blue)
    root.box((x - 0.08, sy_end + 0.085, z0 + 0.84), (1.12, 0.015, 0.58), ad_green)

    # Back-wall ad lightboxes, route timetable panel & tempered glass bay
    root.box((x + 0.44, y - 1.95, z0 + 1.38), (0.14, 2.06, 1.76), frame_mat)
    root.box((x + 0.365, y - 1.95, z0 + 1.66), (0.015, 1.92, 0.98), ad_blue)
    root.box((x + 0.365, y - 1.95, z0 + 0.92), (0.015, 1.92, 0.50), ad_green)

    root.box((x + 0.44, y + 0.15, z0 + 1.42), (0.10, 1.88, 1.68), frame_mat)
    root.box((x + 0.382, y + 0.15, z0 + 1.46), (0.015, 1.74, 1.44), route_warm)

    root.box((x + 0.44, y + 2.30, z0 + 1.40), (0.035, 2.10, 1.86), glass_mat)

    # Stainless waiting bench
    root.box((x + 0.12, y + 0.20, z0 + 0.46), (0.38, 2.80, 0.05), bench_mat)
    for by in (-0.95, 0.20, 1.35):
        root.box((x + 0.14, y + by, z0 + 0.23), (0.08, 0.08, 0.44), frame_mat)


def _painted_left_turn_arrow(root, x, y, mat):
    """Crisp white painted northbound left-turn road arrow (`↰`, QH_01_axis foreground left lane!)."""
    z = 0.0035
    # Vertical stem
    root.box((x + 0.24, y - 0.55, z), (0.20, 2.40, 0.003), mat)
    # Angled curve into left-pointing head
    root.beam((x + 0.24, y + 0.58, z), (x - 0.22, y + 1.28, z), 0.20, 0.003, mat)
    verts = (
        (x - 0.72, y + 1.34, z),
        (x - 0.10, y + 1.86, z),
        (x - 0.16, y + 0.88, z),
    )
    root.mesh(verts, ((0, 1, 2),), mat, smooth=False)


def _painted_straight_arrow(root, x, y, mat):
    z = 0.0035
    root.box((x, y - 0.60, z), (0.18, 2.40, 0.003), mat)
    verts = (
        (x, y + 1.95, z),
        (x - 0.34, y + 0.60, z),
        (x + 0.34, y + 0.60, z),
    )
    root.mesh(verts, ((0, 1, 2),), mat, smooth=False)


def build_street(ir, root):
    def mat(name, color, kind="plain", rough=.76, metal=0., emit=0.):
        return ir.mat("XQ_S_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    asphalt = mat("Asphalt", "#454950", "asphalt", .84)
    asphalt_wear = mat("AsphaltWear", "#4c5058", "asphalt", .78)
    asphalt_patch = mat("AsphaltPatch", "#3c4047", "asphalt", .86)
    asphalt_base = mat("AsphaltBase", "#34383e", "asphalt", .88)
    crack = mat("Crack", "#272a2f", "plain", .85)
    white_line = mat("WhiteLine", "#dcd8cc", "plain", .62)
    faded_arrow = mat("FadedArrow", "#c8c4b8", "plain", .68)
    amber_line = mat("AmberLine", "#d89432", "plain", .58)
    curb_granite = mat("CurbGranite", "#9c9d97", "plain", .74)
    curb_joint = mat("CurbJoint", "#6c6e6a", "plain", .78)
    paver_east = mat("PaverEast", "#94958f", "plain", .74)
    paver_lot = mat("PaverLot", "#8d8e88", "plain", .76)
    tactile = mat("Tactile", "#c49c38", "plain", .68)
    turf_main = mat("TurfMain", "#62753a", "leaf", .84)
    turf_light = mat("TurfLight", "#878652", "leaf", .86)
    turf_deep = mat("TurfDeep", "#4f6430", "leaf", .86)
    soil = mat("Soil", "#473d31", "plain", .92)
    white_fence = mat("WhiteFence", "#dee3e7", "paint", .32, .22)
    plinth_grey = mat("PlinthGrey", "#83878c", "metal", .54, .24)
    pole_silver = mat("PoleSilver", "#c7ced4", "paint", .34, .38)
    iron_dark = mat("IronDark", "#2d3238", "metal", .44, .52)
    steel_grate = mat("SteelGrate", "#5b6168", "metal", .46, .58)
    shelter_frame = mat("ShelterFrame", "#36312d", "metal", .42, .45)
    shelter_roof = mat("ShelterRoof", "#433c36", "metal", .46, .36)
    shelter_glass = mat("ShelterGlass", "#283942", "glass", .09, .08)
    ad_blue = mat("AdBlue", "#2c73b8", "paint", .34, .06, emit=.22)
    ad_green = mat("AdGreen", "#3f7d3a", "paint", .36, .06, emit=.14)
    route_warm = mat("RouteWarm", "#b56a38", "paint", .40, .05, emit=.14)
    stainless = mat("Stainless", "#b7bdc2", "metal", .32, .72)
    bin_olive = mat("BinOlive", "#474a42", "metal", .46, .38)
    sign_green = mat("SignGreen", "#1f6844", "paint", .38, .10)
    lamp_lens = mat("LampLens", "#ece6d6", "plain", .30, emit=.26)

    # =========================================================================
    # 0. SUB-DATUM STRUCTURAL SLAB & GROUND COLLAR (ZERO HORIZON CLIFFS!)
    # Strictly inside allowed local bounds x in [-593.6..+406.4], y in [-702.7..+297.3]
    # =========================================================================
    root.box((5.0, 72.0, -0.22), (460.0, 444.0, 0.34), asphalt_base)

    # Lot ground pads at Z_top = +0.145m (strictly outside Shengxi 8 plot [22..172, -38.4..88.0]!)
    root.box((-58.0, 101.0, -0.0025), (73.0, 378.0, 0.295), paver_lot)    # West blocks pad x in [-94.5, -21.5]
    root.box((62.0, 189.0, -0.0025), (80.0, 201.0, 0.295), paver_lot)     # North-east blocks pad y in [88.5, 289.5]
    root.box((192.0, 2.0, -0.0025), (39.0, 81.0, 0.295), paver_lot)       # Far-east classical annex pad x >= 172.5
    root.box((114.0, -78.5, -0.0025), (184.0, 42.0, 0.295), paver_lot)    # South of Shibanfang Rd pad y <= -57.5

    # =========================================================================
    # 1. XUEQING ROAD NORTH-SOUTH ARTERIAL (x in [-21.5, +22.0], y in [-88.0, +290.0])
    # =========================================================================
    # Continuous asphalt deck covering west bike lane, 6 motor lanes, and east bike lane (x in [-18.6, +13.2])
    root.box((-2.70, 101.0, -0.08), (31.80, 378.0, 0.16), asphalt)

    # Interrupted rubber-polish wear tracks, irregular crack seals & cast manhole covers!
    worn_tracks(
        root.child((0.0, 0.0, 0.0), pi * 0.5),
        -82.0,
        280.0,
        (11.90, 8.55, 5.25, 1.95, -1.38, -4.75),
        asphalt_wear,
        seed=701,
    )
    root.box((2.35, 9.2, 0.0010), (2.40, 5.60, 0.0015), asphalt_patch)
    crack_seals(
        root,
        ((0.4, 2.8, 3.9, 4.3), (-2.5, 6.4, 0.6, 7.6), (2.7, 10.8, 3.2, 19.4)),
        crack,
        seed=702,
    )

    # Foreground Cast-Iron Manhole Cover at (+4.60, +5.40) (QH_01_axis bottom-right!) + corridor covers
    for mx, my in ((4.60, 5.40), (4.55, 29.5), (-8.45, 17.5), (10.8, 15.0)):
        iron_cover(root, mx, my, steel_grate, iron_dark)

    # Road Markings on Xueqing Rd (north segment y in [-38.5, +288.0], south segment y in [-86.0, -56.5])
    for y_lo, y_hi in ((-38.5, 288.0), (-86.0, -56.5)):
        yc = 0.5 * (y_lo + y_hi)
        yspan = y_hi - y_lo
        for ax in (-3.86, -3.34):
            root.box((ax, yc, 0.0032), (0.12, yspan, 0.0032), amber_line)
        for wx in (-18.38, -16.02, -13.38, 6.38, 9.62, 12.98):
            root.box((wx, yc, 0.003), (0.11, yspan, 0.003), white_line)
        n_dash = int(yspan // 8.5)
        for dx_lane in (-10.25, -6.92, -0.35, 3.10):
            for k in range(n_dash):
                yd = y_lo + 3.0 + k * 8.5
                root.box((dx_lane, yd, 0.003), (0.13, 3.80, 0.003), white_line)

    # Painted weathered white northbound left-turn arrow at (-1.85, +14.8) (QH_01_axis!) + repeat arrows
    _painted_left_turn_arrow(root, -1.85, 14.8, faded_arrow)
    _painted_left_turn_arrow(root, -1.85, 48.0, faded_arrow)
    _painted_straight_arrow(root, 1.38, 48.0, faded_arrow)

    # Signature 1A: Left Continuous White Round-Arched Steel Hairpin Median Guardrail (x = -3.60)
    _hairpin_arch_fence_y(root, -3.60, -40.0, 282.0, white_fence, plinth_grey, amber_line,
                          detail_range=(-14.0, 70.0))
    _hairpin_arch_fence_y(root, -3.60, -85.0, -56.0, white_fence, plinth_grey, amber_line,
                          detail_range=(-100.0, -90.0))

    # Signature 1B: Right Planted Turf & Tree Divider Verge (x in [+6.60, +9.40], Z_top = +0.15m)
    for y_lo, y_hi in ((-38.0, 286.0), (-86.0, -57.2)):
        yc = 0.5 * (y_lo + y_hi)
        yspan = y_hi - y_lo
        root.box((8.00, yc, 0.075), (2.46, yspan, 0.15), turf_main)
        for cx_curb in (6.69, 9.31):
            root.box((cx_curb, yc, 0.08), (0.18, yspan, 0.16), curb_granite)

    # Individual bevelled granite curbstone joints & natural patchy early-spring grass verge (zero thick hex pucks!)
    turf_rng = Random(707)
    g_verts, g_faces, g_mats = [], [], []
    turf_palette = (turf_main, turf_light, turf_deep)
    for k in range(92):
        yj = -14.0 + k * 1.0
        root.box((6.69, yj, 0.082), (0.19, 0.022, 0.162), curb_joint)
        root.box((9.31, yj, 0.082), (0.19, 0.022, 0.162), curb_joint)
        # Vary turf by rooted blades, not bright quadrilateral patches.
        if k < 68:
            for _ in range(76 if k < 42 else 28):
                bx_g = 8.00 + turf_rng.uniform(-1.06, 1.06)
                by_g = yj + turf_rng.uniform(0.02, 0.98)
                ang_g = turf_rng.uniform(0.0, 2.0 * pi)
                dx_g, dy_g = 0.013 * cos(ang_g), 0.013 * sin(ang_g)
                lean_g = turf_rng.uniform(0.02, 0.05)
                hg_g = turf_rng.uniform(0.035, 0.070)
                idx0 = len(g_verts)
                g_verts.extend((
                    (bx_g - dy_g, by_g + dx_g, 0.150),
                    (bx_g + dy_g, by_g - dx_g, 0.150),
                    (bx_g + lean_g * cos(ang_g), by_g + lean_g * sin(ang_g), 0.150 + hg_g),
                ))
                g_faces.append((idx0, idx0 + 1, idx0 + 2))
                g_mats.append(turf_palette[turf_rng.randrange(3)])
    if g_faces:
        root.mesh(g_verts, g_faces, g_mats, smooth=False)

    # Soil collars around right divider tree pits (x = +8.00, spaced 8.6m from y = -31.6 to +174.8)
    for k in range(25):
        ty = -31.6 + k * 8.6
        root.cylinder((8.00, ty, .14), (8.00, ty, .156), .52, soil, 15)

    # Storm-drain grates along right divider curb & east sidewalk curb
    for k in range(14):
        gy = -28.0 + k * 16.0
        for gx in (6.40, 12.96):
            root.box((gx, gy, 0.004), (0.34, 0.68, 0.008), iron_dark)
            for gi in range(8):
                root.box((gx, gy - 0.24 + gi * 0.068, 0.009), (0.30, 0.024, 0.005), steel_grate)

    # West Divider Tree Verge (x in [-15.80, -13.60], Z_top = +0.15m) & West Granite Sidewalk ([-21.50, -18.60])
    root.box((-14.70, 100.0, 0.075), (1.88, 372.0, 0.15), turf_deep)
    for cx_w in (-15.71, -13.69):
        root.box((cx_w, 100.0, 0.08), (0.18, 372.0, 0.16), curb_granite)
    root.box((-20.05, 101.0, 0.0), (2.90, 378.0, 0.30), paver_east)
    root.box((-18.69, 101.0, 0.08), (0.18, 378.0, 0.16), curb_granite)
    root.box((-19.75, 101.0, 0.154), (0.36, 370.0, 0.005), tactile)

    # East Paved Granite Sidewalk (x in [+13.20, +21.96], Z_top = +0.15m) — stops at x = +21.96 (< +22.0!)
    for y_lo, y_hi in ((-38.42, 289.0), (-88.0, -57.2)):
        yc = 0.5 * (y_lo + y_hi)
        yspan = y_hi - y_lo
        root.box((17.58, yc, 0.0), (8.76, yspan, 0.30), paver_east)
        root.box((13.29, yc, 0.08), (0.18, yspan, 0.16), curb_granite)
        root.box((16.50, yc, 0.154), (0.36, yspan - 2.0, 0.005), tactile)

    # Tree-pit granite collars along east sidewalk mall setback (x = +18.8)
    for k in range(21):
        ty = -26.0 + k * 10.5
        root.box((18.80, ty, 0.148), (1.18, 1.18, 0.014), soil)
        for sx in (-0.63, 0.63):
            root.box((18.80 + sx, ty, 0.158), (0.08, 1.30, 0.024), curb_granite)

    # Dual-Compartment Metal Trash Bin at (+13.55, +13.9) (QH_01_axis foreground right!)
    bx_t, by_t = 13.55, 13.90
    root.box((bx_t, by_t, 0.19), (0.44, 0.96, 0.08), plinth_grey)
    for sy in (-0.23, 0.23):
        root.box((bx_t, by_t + sy, 0.58), (0.38, 0.40, 0.70), bin_olive)
        root.box((bx_t - 0.195, by_t + sy, 0.72), (0.015, 0.28, 0.18), stainless)
    root.box((bx_t, by_t, 1.03), (0.46, 1.02, 0.06), shelter_frame)

    # Bus-stop route totem flag post (`站牌`) at (+13.48, +16.9) + 3 Multi-Bay Bus Shelters!
    root.cylinder((13.48, 16.90, 0.15), (13.48, 16.90, 2.75), 0.048, shelter_frame, 8)
    root.box((13.48, 16.90, 2.15), (0.10, 0.54, 1.08), white_fence)
    root.box((13.48, 16.90, 2.54), (0.11, 0.56, 0.26), route_warm)
    for sy_bus in (21.2, 32.2, 43.2):
        _bus_shelter(root, 14.18, sy_bus, shelter_frame, shelter_roof, shelter_glass,
                     ad_blue, ad_green, route_warm, stainless)

    # Xueqing Rd Galvanized Streetlights: West single-arm (x=-14.0) & East Y-twin-arm (x=+8.95)
    for ly in (-48.0, -14.0, 22.0, 54.0, 86.0, 118.0, 150.0, 182.0, 212.0):
        _curved_streetlight_x(root, -14.0, ly, 1.0, pole_silver, iron_dark, lamp_lens, twin_aux=False)
    for ly in (-20.0, 14.0, 46.0, 78.0, 110.0, 142.0, 174.0, 206.0):
        _curved_streetlight_x(root, 8.95, ly, -1.0, pole_silver, iron_dark, lamp_lens, twin_aux=True)

    # Distant directional green municipal sign gantry ahead on Xueqing Rd (y = +146.0, QH_01_axis horizon!)
    root.cylinder((9.0, 146.0, 0.15), (9.0, 146.0, 6.65), 0.14, pole_silver, 10)
    root.box((3.2, 146.0, 6.25), (11.8, 0.22, 0.22), pole_silver)
    root.box((1.2, 145.86, 6.25), (5.20, 0.08, 2.25), sign_green)
    root.box((1.2, 145.81, 6.25), (4.96, 0.02, 2.02), white_fence)
    root.box((1.2, 145.79, 6.25), (4.78, 0.02, 1.84), sign_green)

    # =========================================================================
    # 2. SHIBANFANG SOUTH ROAD EAST-WEST CORRIDOR (x in [+6.6, +198.0], y in [-57.5, -38.42])
    # =========================================================================
    root.box((102.3, -47.40, -0.08), (191.4, 15.20, 0.16), asphalt)

    # Interrupted tire-polish wear ribbons, crack seals & cast covers along Shibanfang South Rd
    worn_tracks(root, 20.0, 192.0, (-53.10, -49.50, -45.50, -41.80), asphalt_wear, seed=705)
    crack_seals(
        root,
        ((100.5, -49.8, 109.2, -49.0), (107.4, -50.3, 114.8, -48.5), (96.0, -45.2, 105.0, -44.8)),
        crack,
        seed=706,
    )
    for mx, my in ((99.6, -50.0), (114.2, -49.4)):
        iron_cover(root, mx, my, steel_grate, iron_dark)

    # Shibanfang South Rd Lane Markings: double amber median stripes, dashed lane lines & curb edge lines
    for ay_ew in (-47.86, -47.34):
        root.box((105.5, ay_ew, 0.0032), (168.0, 0.12, 0.0032), amber_line)
    for wy_ew in (-54.76, -40.04):
        root.box((106.0, wy_ew, 0.003), (182.0, 0.11, 0.003), white_line)
    for dy_ew in (-51.35, -43.65):
        for k in range(21):
            root.box((22.0 + k * 8.4, dy_ew, 0.003), (3.70, 0.13, 0.003), white_line)

    # Junction Zebra Crosswalk across Shibanfang South Rd mouth (x in [14.2, 18.4], y in [-54.4, -40.4])
    for kz in range(13):
        root.box((16.3, -53.8 + kz * 1.10, 0.0035), (3.60, 0.48, 0.003), white_line)

    # Signature 2A: Foreground Continuous White Round-Arched Steel Hairpin Median Guardrail (y = -47.60)
    # Aligned with step = 3.05m from x0 = 21.85 so posts at 101.15, 104.20, 107.25, 110.30 match QH_01_facade!
    _hairpin_arch_fence_x(root, 21.85, 189.60, -47.60, white_fence, plinth_grey, amber_line,
                          detail_range=(82.0, 134.0))

    # North Sidewalk Curb Apron (y in [-39.80, -38.42], Z_top = +0.16m — stays south of landmark y=-38.40!)
    root.box((110.0, -39.11, 0.0), (176.0, 1.38, 0.32), paver_east)
    root.box((96.5, -38.31, .075), (147., .23, .164), curb_granite)
    root.box((110.0, -39.71, 0.085), (176.0, 0.18, 0.17), curb_granite)
    for k in range(44):
        xj = 86.0 + k * 1.0
        root.box((xj, -39.71, 0.087), (0.022, 0.19, 0.172), curb_joint)

    # South Sidewalk (y in [-57.50, -55.00], Z_top = +0.15m)
    root.box((106.0, -56.25, 0.0), (186.0, 2.50, 0.30), paver_east)
    root.box((106.0, -55.09, 0.08), (186.0, 0.18, 0.16), curb_granite)

    # Signature 2B: Tall Y-Forked Twin-Arm Galvanized Streetlights along North Curb (y = -39.15)
    # Hero pair at x = 88.8 and x = 124.2 match the exact left & right Y-forked poles in wide QH_01_facade!
    for lx_ew in (53.4, 88.8, 124.2, 159.6, 186.0):
        _y_fork_twin_streetlight_ew(root, lx_ew, -39.15, pole_silver, iron_dark, lamp_lens)
