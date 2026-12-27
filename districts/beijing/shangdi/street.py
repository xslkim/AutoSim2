"""Shangdi East 2nd Road (A08) carriageway, bike-hub comb markings, yellow curb, hedges & poles.

Shared rotated coordinate contract:
  origin = (-12205.6, 13423.0, 0.0), rotation_deg = 16.42
  +Y = heading 343.58 deg NNW up Shangdi East 2nd Rd, +X = ENE right toward Exit A.
  Tile bounds [-13000, 13000, -12000, 14000] verified across all 4 rotated corners (>60m margin).
"""
from math import cos, pi, sin, tau
from random import Random
from beijing_assets.road import crack_seals, iron_cover, worn_tracks


def _curved_streetlight_x(root, x, y, arm_dir_x, pole_mat, head_mat, lens_mat,
                          solar_kit=False, sign_plate_mat=None):
    """Galvanized curved single-arm streetlight along Shangdi East 2nd Rd (`SD_04_axis` & `SD_04_facade`)."""
    root.cylinder((x, y, .0 if x < 0 else .14), (x, y, 0.28), 0.17, head_mat, 10)
    root.cylinder((x, y, 0.28), (x, y, 7.35), 0.112, pole_mat, 12, r2=0.068)
    pts = (
        (x, y, 7.30),
        (x + arm_dir_x * 0.28, y, 8.05),
        (x + arm_dir_x * 0.80, y, 8.68),
        (x + arm_dir_x * 1.50, y, 9.12),
        (x + arm_dir_x * 2.28, y, 9.38),
    )
    rads = (0.066, 0.056, 0.048, 0.040, 0.032)
    for i in range(len(pts) - 1):
        root.cylinder(pts[i], pts[i + 1], rads[i], pole_mat, 10, r2=rads[i + 1])
    lx, ly, lz = x + arm_dir_x * 2.50, y, 9.42
    root.box((lx, ly, lz), (0.54, 0.24, 0.09), head_mat)
    root.box((lx, ly, lz - 0.042), (0.42, 0.18, 0.02), lens_mat)

    if sign_plate_mat is not None:
        root.box((x + arm_dir_x * 0.09, y, 2.58), (0.04, 0.28, 0.44), sign_plate_mat)

    if solar_kit:
        # Tilted photovoltaic solar panel & controller box on hero pole (+7.55, +4.2) in SD_04_facade!
        root.box((x - 0.14, y - 0.02, 3.22), (0.22, 0.26, 0.34), pole_mat)
        root.cylinder((x, y, 3.52), (x - 0.24, y - 0.08, 3.68), 0.032, head_mat, 8)
        root.beam((x - 0.38, y - 0.14, 3.54), (x - 0.06, y + 0.06, 3.84), 0.46, 0.035, head_mat)


def _cctv_dome_pole(root, x, y, white_mat, dark_mat):
    """White/silver surveillance pole with utility box & suspended white CCTV dome (`SD_04_facade` right!)."""
    root.cylinder((x, y, 0.14), (x, y, 0.26), 0.15, dark_mat, 10)
    root.cylinder((x, y, 0.26), (x, y, 5.15), 0.092, white_mat, 12, r2=0.066)
    # Mid-shaft white equipment box
    root.box((x + 0.06, y - 0.04, 3.25), (0.22, 0.34, 0.56), white_mat)
    # Top bracket arm & white spherical CCTV dome camera
    root.beam((x, y, 5.05), (x + 0.22, y - 0.42, 5.32), 0.055, 0.055, white_mat)
    cx, cy = x + 0.24, y - 0.46
    root.cylinder((cx, cy, 5.08), (cx, cy, 5.26), 0.125, white_mat, 14)
    root.cylinder((cx, cy, 4.98), (cx, cy, 5.08), 0.115, dark_mat, 14, r2=0.075)


def _warning_triangle_sign(root, x, y, pole_mat, yellow_mat, dark_mat):
    """Yellow triangular pedestrian warning sign right beside hero solar pole (`SD_04_facade` center!)."""
    root.cylinder((x, y, 0.15), (x, y, 2.55), 0.032, pole_mat, 8)
    # Triangular sign board facing south-west toward oncoming northbound drivers & Facade camera
    nx, ny = -0.82, -0.57
    tx, ty = 0.57, -0.82
    z_c = 2.42
    r = 0.34
    verts = (
        (x + nx * 0.02, y + ny * 0.02, z_c + r * 1.10),
        (x + nx * 0.02 - tx * r, y + ny * 0.02 - ty * r, z_c - r * 0.65),
        (x + nx * 0.02 + tx * r, y + ny * 0.02 + ty * r, z_c - r * 0.65),
    )
    root.mesh(verts, ((0, 1, 2),), yellow_mat, smooth=False)
    iv = (
        (x + nx * 0.026, y + ny * 0.026, z_c + r * 0.86),
        (x + nx * 0.026 - tx * r * 0.78, y + ny * 0.026 - ty * r * 0.78, z_c - r * 0.52),
        (x + nx * 0.026 + tx * r * 0.78, y + ny * 0.026 + ty * r * 0.78, z_c - r * 0.52),
    )
    root.mesh(iv, ((0, 1, 2),), dark_mat, smooth=False)
    iv2 = (
        (x + nx * 0.030, y + ny * 0.030, z_c + r * 0.74),
        (x + nx * 0.030 - tx * r * 0.66, y + ny * 0.030 - ty * r * 0.66, z_c - r * 0.45),
        (x + nx * 0.030 + tx * r * 0.66, y + ny * 0.030 + ty * r * 0.66, z_c - r * 0.45),
    )
    root.mesh(iv2, ((0, 1, 2),), yellow_mat, smooth=False)
    # Figure and zebra markings on the street-facing side of the warning sign.
    def point(u, h, depth=.035):
        return (x+nx*depth+tx*u, y+ny*depth+ty*u, z_c+h)
    root.cylinder(point(-.027, .086), point(-.027, .086, .043), .028, dark_mat, 10)
    for a, b in (((-.021,.049),(.009,-.028)), ((-.011,.02),(-.077,-.014)),
                 ((-.011,.02),(.055,.01)), ((.009,-.028),(-.063,-.105)),
                 ((.009,-.028),(.085,-.10))):
        root.beam(point(*a), point(*b), .022, .006, dark_mat)
    for k in range(-2, 3):
        root.beam(point(k*.065-.022,-.126), point(k*.065+.022,-.126), .014, .005, dark_mat)


def _painted_bike_lane_marking(root, x, y, mat):
    """Painted white bicycle pavement icon + northbound directional arrow (`SD_04_facade` bottom-right!)."""
    z = 0.0035
    # Northbound (+Y) directional arrow slightly north-west of bike icon
    ax, ay = x - 0.14, y + 1.08
    root.box((ax, ay - 0.36, z), (0.11, 0.96, 0.003), mat)
    av = ((ax, ay + 0.46, z), (ax - 0.22, ay + 0.04, z), (ax + 0.22, ay + 0.04, z))
    root.mesh(av, ((0, 1, 2),), mat, smooth=False)

    # White bicycle pavement stencil (two ring wheels + frame + handlebar) oriented along +Y
    rw = 0.28
    for wy in (y - 0.44, y + 0.44):
        segs = 12
        for i in range(segs):
            a0 = i * tau / segs
            a1 = (i + 1) * tau / segs
            root.beam((x + rw * cos(a0), wy + rw * sin(a0), z),
                      (x + rw * cos(a1), wy + rw * sin(a1), z),
                      0.055, 0.003, mat)
    # Frame tubes (X = height axis on pavement, -X toward roadway center = top of bike stencil!)
    root.beam((x, y - 0.44, z), (x - 0.36, y - 0.06, z), 0.055, 0.003, mat)
    root.beam((x - 0.36, y - 0.06, z), (x - 0.34, y + 0.34, z), 0.055, 0.003, mat)
    root.beam((x, y - 0.04, z), (x - 0.34, y + 0.34, z), 0.055, 0.003, mat)
    root.beam((x, y + 0.44, z), (x - 0.46, y + 0.36, z), 0.055, 0.003, mat)
    root.box((x - 0.48, y + 0.32, z), (0.06, 0.24, 0.003), mat)
    root.box((x - 0.42, y - 0.08, z), (0.06, 0.22, 0.003), mat)


def build_street(ir, root):
    def mat(name, color, kind="plain", rough=.76, metal=0., emit=0.):
        return ir.mat("SD_S_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    asphalt = mat("Asphalt", "#40444c", "asphalt", .83)
    asphalt_wear = mat("AsphaltWear", "#484c55", "asphalt", .77)
    asphalt_patch = mat("AsphaltPatch", "#373b42", "asphalt", .86)
    asphalt_base = mat("AsphaltBase", "#31353b", "asphalt", .88)
    crack = mat("Crack", "#25282d", "plain", .85)
    white_line = mat("WhiteLine", "#dcd9cf", "plain", .62)
    amber_line = mat("AmberLine", "#d69834", "plain", .58)
    yellow_curb = mat("YellowCurb", "#dba024", "paint", .52, .04)
    yellow_joint = mat("YellowJoint", "#a67616", "plain", .68)
    curb_granite = mat("CurbGranite", "#969791", "plain", .74)
    curb_joint = mat("CurbJoint", "#6b6d69", "plain", .78)
    brick_light = mat("BrickLight", "#9c9a93", "plain", .74)
    brick_band = mat("BrickBand", "#82817b", "plain", .76)
    lot_pad = mat("LotPad", "#8b8c86", "plain", .78)
    tactile = mat("Tactile", "#c49c36", "plain", .68)
    hedge_wrap = mat("HedgeWrap", "#1e3d2b", "plain", .84)
    hedge_strap = mat("HedgeStrap", "#335e43", "plain", .78)
    hedge_top = mat("HedgeTop", "#4b4638", "plain", .90)
    pole_silver = mat("PoleSilver", "#c7ced5", "paint", .33, .38)
    pole_white = mat("PoleWhite", "#e0e3e6", "paint", .30, .20)
    iron_dark = mat("IronDark", "#2b3036", "metal", .44, .52)
    steel_grate = mat("SteelGrate", "#5a6068", "metal", .46, .58)
    bollard_stone = mat("BollardStone", "#aba9a1", "plain", .70)
    lamp_lens = mat("LampLens", "#ece6d6", "plain", .30, emit=.26)

    # =========================================================================
    # 0. ROTATED-SAFE SUB-DATUM STRUCTURAL SLAB & LOT PADS (>60m INSIDE BOUNDS!)
    # x in [-160.0, +115.0], y in [-120.0, +275.0]
    # =========================================================================
    root.box((-22.5, 77.5, -0.22), (275.0, 395.0, 0.34), asphalt_base)

    # West & East lot ground pads (Z_top = +0.142m < 0.150m so zero Z-fighting with landmark/blocks!)
    root.box((-44.0, 88.0, -0.004), (61.0, 330.0, 0.292), lot_pad)
    root.box((43.0, 90.0, -0.005), (65.6, 334.0, 0.290), lot_pad)

    # =========================================================================
    # 1. SHANGDI EAST 2ND ROAD ASPHALT CARRIAGEWAY (x in [-7.30, +7.30], y in [-75..+252])
    # =========================================================================
    root.box((0.0, 88.5, -0.08), (14.60, 327.0, 0.16), asphalt)

    # Longitudinal wheel-track polish ribbons along southbound (-2.05) & northbound (+2.10) lanes
    worn_tracks(root.child((0, 0, 0), pi/2), -72., 248., (2.05, -2.10), asphalt_wear, seed=804)

    # Subtle foreground asphalt patches & tar crack-sealant threads
    for x, y, size in ((-1.45, 9.5, .72), (2.30, 18., 1.1)):
        patch = root.child((x, y, .00085), .04)
        patch.poly3d([(a*size, b*size, 0.) for a, b in (
            (-.83,-1.3), (.92,-1.24), (.88,1.5), (.56,1.65), (-.95,1.47))], asphalt_patch)
    crack_seals(root, ((-.8, 3.5, 2.2, 4.3), (1.2, 8.4, 3.5, 9.1),
                       (4.6, 1.2, 6.8, 1.9)), crack, seed=805)

    # Signature Continuous Single Solid Amber-Yellow Centerline (`SD_04_axis`!)
    root.box((0.16, 88.0, 0.0032), (0.15, 320.0, 0.0032), amber_line)

    # Solid White Motor-Lane Outer Edge Lines (`x = -3.96` left & `x = +4.05` right)
    for wx in (-3.96, 4.05):
        root.box((wx, 88.0, 0.003), (0.14, 320.0, 0.003), white_line)

    # =========================================================================
    # 2. EAST BIKE & SCOOTER HUB COMB MARKINGS, BIKE STENCIL & MANHOLE
    # =========================================================================
    # Outer white guide border of the non-motorized parking zone (x = +4.32, y in [+5.2, +63.5])
    root.box((4.32, 34.35, 0.003), (0.11, 58.30, 0.003), white_line)
    # 38 Diagonal White Comb-Herringbone Parking Stall Stripes (`SD_04_axis`, `SD_04_facade`, `SD_detail_01`!)
    for k in range(38):
        ys = 5.4 + k * 1.50
        root.beam((4.34, ys, 0.0032), (7.18, ys + 1.45, 0.0032), 0.125, 0.003, white_line)

    # Foreground White Bicycle Pavement Icon + Arrow & Round Cast-Iron Manhole (`SD_04_facade` bottom-right!)
    _painted_bike_lane_marking(root, 5.82, 0.85, white_line)
    for mx, my in ((4.85, .32), (5.10, -1.60), (5.20, 26.5), (-2.15, 19.0)):
        iron_cover(root, mx, my, iron_dark, steel_grate)

    # Twin cast-iron gutter storm-drain grates right against the yellow curb (`SD_04_facade` right!)
    for gy in (-0.15, 0.60, -18.0, 22.0, 44.0, 68.0):
        root.box((7.10, gy, 0.004), (0.34, 0.64, 0.008), iron_dark)
        for gi in range(7):
            root.box((7.10, gy - 0.21 + gi * 0.07, 0.009), (0.30, 0.024, 0.005), steel_grate)

    # =========================================================================
    # 3. EAST SIDEWALK & SIGNATURE GOLDEN-YELLOW PAINTED CURB (`SD_04_facade`!)
    # =========================================================================
    # Sidewalk brick deck (x in [+7.30, +10.20], Z_top = +0.148m to avoid Z-fighting with landmark 0.15m!)
    root.box((8.75, 88.5, -0.001), (2.90, 327.0, 0.298), brick_light)
    for kb in range(48):
        yb = -44.0 + kb * 4.2
        root.box((8.75, yb, 0.149), (2.70, 0.24, 0.003), brick_band)

    # Prominent Golden-Yellow Painted Curbstone (`x = +7.39, y in [-46.0, +7.8]`, `SD_04_facade` foreground!)
    root.box((7.39, -19.1, 0.08), (0.18, 53.8, 0.16), yellow_curb)
    for k in range(53):
        yj = -45.0 + k * 1.0
        root.box((7.39, yj, 0.082), (0.19, 0.022, 0.162), yellow_joint)

    # Grey granite curbstone north of Exit A (`y in [+7.8, +252.0]`) & far south (`y in [-75.0, -46.0]`)
    root.box((7.39, 129.9, 0.074), (0.18, 244.2, 0.148), curb_granite)
    root.box((7.39, -60.5, 0.08), (0.18, 29.0, 0.16), curb_granite)

    # Yellow tactile blind path south & north of Exit A plaza mouth
    root.box((8.85, -18.8, 0.150), (0.34, 52.0, 0.005), tactile)
    root.box((8.55, 110.0, 0.150), (0.34, 158.0, 0.005), tactile)

    # Carved grey granite spherical bollards flanking Exit A north walk (`SD_detail_01` left!)
    for by_bol in (24.6, 26.5):
        root.cylinder((7.56, by_bol, 0.15), (7.56, by_bol, 0.30), 0.18, curb_granite, 12)
        root.cylinder((7.56, by_bol, 0.30), (7.56, by_bol, 0.46), 0.23, bollard_stone, 14)
        root.cylinder((7.56, by_bol, 0.46), (7.56, by_bol, 0.60), 0.23, bollard_stone, 14, r2=0.11)

    # =========================================================================
    # 4. WEST CURB DARK-GREEN WINTER HEDGE BOXES & WEST SIDEWALK (`SD_04_axis` left!)
    # =========================================================================
    # Canvas-wrapped winter shrubs with short twig tips. Reserve a gap at
    # each lamp and keep the wrap entirely between the lane and parked cars.
    west_lamps = (-28., 7.2, 42., 78., 114., 150., 186.)
    rng = Random(813)
    for a, b in zip((-48.,)+west_lamps[:-1], west_lamps):
        start, stop = a+.53, min(164., b-.53)
        while start < stop-.85:
            length = min(stop-start, rng.uniform(2.9, 4.25))
            height = rng.uniform(.66, .79)
            base = root.child((-4.38, start+length/2, 0.))
            base.box((0., 0., height/2), (.595, length, height), hedge_wrap)
            base.box((0., 0., height), (.52, length-.08, .022), hedge_top)
            for y in (-length*.46, 0., length*.46):
                base.box((0., y, height*.52), (.616, .028, height), hedge_strap)
            for side in (-1, 1):
                base.box((side*.302, 0., height-.036), (.02, length, .041), hedge_strap)
            if -17 < start < 65:
                for k in range(round(length*9)):
                    x, y = rng.uniform(-.14,.14), rng.uniform(-.46,.46)*length
                    base.beam((x,y,height), (x+rng.uniform(-.08,.08),y+.08,
                              height+rng.uniform(.05,.21)), .013, .014, hedge_top)
            start += length+rng.choice((.16, .24, .69))

    # West granite sidewalk (x in [-13.50, -7.30], Z_top = +0.148m)
    root.box((-10.40, 88.5, -0.001), (6.20, 327.0, 0.298), brick_light)
    root.box((-7.39, 88.5, 0.08), (0.18, 327.0, 0.16), curb_granite)
    root.box((-9.45, 88.5, 0.150), (0.34, 320.0, 0.005), tactile)

    # =========================================================================
    # 5. GALVANIZED STREETLIGHTS, HERO SOLAR/WARNING POLE & WHITE CCTV DOME POLE
    # =========================================================================
    for wy_lamp in west_lamps:
        _curved_streetlight_x(root, -4.42, wy_lamp, 1.0, pole_silver, iron_dark, lamp_lens,
                              sign_plate_mat=pole_white if wy_lamp in (7.2, 42.0) else None)

    for ey_lamp in (-36.0, 4.2, 46.0, 88.0, 130.0, 172.0):
        _curved_streetlight_x(root, 7.55, ey_lamp, -1.0, pole_silver, iron_dark, lamp_lens,
                              solar_kit=(ey_lamp == 4.2))

    # Yellow triangular pedestrian warning sign right beside hero solar pole (+7.55, +3.58) (`SD_04_facade`!)
    _warning_triangle_sign(root, 7.55, 3.58, pole_silver, yellow_curb, iron_dark)

    # Hero white CCTV dome surveillance pole at (+7.45, +0.45) (`SD_04_facade` right-center!)
    _cctv_dome_pole(root, 7.45, 0.45, pole_white, iron_dark)
    _cctv_dome_pole(root, 7.48, 34.5, pole_white, iron_dark)
