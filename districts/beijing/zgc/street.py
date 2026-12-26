"""Zhongguancun Avenue street deck, lane markings, guardrails and bus hub shelters."""
from math import pi
from random import Random


def _guardrail_run(root, x, y0, y1, post_mat, rail_mat, plinth_mat, step=2.4):
    """Municipal white-grey arched-picket pedestrian/bus-bay fence grounded at Z=0.15m."""
    if y1 < y0:
        y0, y1 = y1, y0
    span = y1 - y0
    if span < 0.8:
        return
    n = max(1, round(span / step))
    dy = span / n
    for k in range(n + 1):
        yk = y0 + k * dy
        root.box((x, yk, 0.185), (0.18, 0.22, 0.07), plinth_mat)
        root.box((x, yk, 0.62), (0.062, 0.062, 0.90), post_mat)
        root.box((x, yk, 1.085), (0.076, 0.076, 0.032), post_mat)
    for k in range(n):
        ya = y0 + k * dy
        yb = ya + dy
        ym = 0.5 * (ya + yb)
        for z in (0.27, 0.98):
            root.box((x, ym, z), (0.044, dy - 0.05, 0.042), rail_mat)
        bars = max(4, int(dy / 0.165))
        for i in range(1, bars):
            yi = ya + dy * i / bars
            root.box((x, yi, 0.625), (0.020, 0.020, 0.68), rail_mat)


def _bus_shelter(root, x, y, facing_east, mats):
    """Upgraded Beijing bus hub shelter with route lightbox, bench and warm LED soffit."""
    s = 1.0 if facing_east else -1.0
    yaw = 0.0 if facing_east else pi
    sh = root.child((x, y, 0.15), yaw)
    # Cantilevered dark-teal canopy + brushed fascia + red accent band + warm soffit strip
    sh.box((0.55, 0.0, 3.28), (3.40, 7.10, 0.14), mats["roof"])
    sh.box((2.24, 0.0, 3.26), (0.08, 7.12, 0.19), mats["steel"])
    sh.box((2.285, 0.0, 3.27), (0.025, 6.92, 0.068), mats["red"])
    sh.box((0.75, 0.0, 3.195), (2.40, 6.40, 0.024), mats["led"])
    # Back structural columns and cantilevered roof arms
    for dy in (-3.28, 0.0, 3.28):
        sh.box((-0.82, dy, 1.62), (0.14, 0.14, 3.24), mats["black"])
        sh.box((-0.82, dy, 0.04), (0.24, 0.24, 0.08), mats["steel"])
        sh.box((0.62, dy, 3.14), (3.10, 0.11, 0.13), mats["black"])
    # Tempered glass back windscreens with etched safety bands
    for dy in (-1.64, 1.64):
        sh.box((-0.82, dy, 1.56), (0.036, 3.10, 2.38), mats["glass"])
        for z in (1.05, 1.55):
            sh.box((-0.795, dy, z), (0.012, 3.06, 0.055), mats["white"])
    # Illuminated route map & commercial lightbox cassette on south end
    sh.box((-0.62, -2.18, 1.56), (0.22, 1.74, 2.24), mats["black"])
    sh.box((-0.495, -2.18, 1.84), (0.03, 1.58, 1.52), mats["blue"])
    sh.box((-0.495, -2.18, 0.80), (0.03, 1.58, 0.46), mats["white"])
    for k in range(5):
        sh.box((-0.472, -2.18, 2.36 - k * 0.22), (0.016, 1.36 - (k % 2) * 0.22, 0.065), mats["white"])
    # Stainless commuter bench with slatted seat
    for sl in (-0.18, -0.06, 0.06, 0.18):
        sh.box((-0.18 + sl, 1.05, 0.46), (0.09, 3.56, 0.042), mats["steel"])
    for dy in (-1.35, 0.0, 1.35):
        sh.box((-0.18, 1.05 + dy, 0.23), (0.42, 0.085, 0.44), mats["black"])
    # Station name header plate facing carriageway (flush-mounted on dark backing plate)
    sh.box((2.294, 1.65, 3.27), (0.024, 2.26, 0.175), mats["black"])
    sh.text_3d("中关村南站", (2.306, 1.65, 3.27), 0.125, mats["white"],
               local_yaw=pi * 0.5, max_width=2.05, depth=0.016)


def build_street(ir, root):
    rng = Random(711)

    def mat(name, base, rough=.76, metal=0., kind="plain", emit=0.):
        return ir.mat("ZGC_S_" + name, base, kind, rough, metal, emit=emit)

    tar = mat("Asphalt", "#46494e", .85, kind="asphalt")
    darker = mat("Overlay", "#3d4146", .81, kind="asphalt")
    edge = mat("Joint", "#25282c", .82)
    white = mat("Paint", "#dcd8c8", .63)
    yellow = mat("BusLine", "#e08d35", .58)
    blind = mat("Tactile", "#c99b2e", .68)
    cross_red = mat("BikeRed", "#7b3934", .80, kind="asphalt")
    tiles = [mat("Tile" + str(i), tone, .74) for i, tone in enumerate(("#a39f99", "#9c9b97", "#8f8e8b"))]
    concrete = mat("Kerb", "#8a8a86", .78)
    steel = mat("Brushed", "#969ea2", .41, .58, kind="metal")
    white_rail = mat("GuardRail", "#cfd4d7", .36, .28, kind="paint")
    black = mat("Lamp", "#364146", .38, .55, kind="metal")
    roof = mat("Roof", "#3e555b", .34, .58, kind="metal")
    glass = mat("BusGlass", "#76989b", .14, kind="glass")
    red = mat("Signal", "#9c3628", .38, kind="paint")
    blue = mat("Stop", "#1f5573", .36, kind="paint")
    green_sign = mat("SignGreen", "#1d5d47", .40, kind="paint")
    led = mat("SoffitLED", "#f7ead0", .35, emit=0.55)
    amber_led = mat("AmberLED", "#f39c2b", .32, emit=0.85)

    mats = dict(roof=roof, steel=steel, red=red, led=led, black=black,
                glass=glass, white=white, blue=blue)

    def box(x, y, z, l, w, h, m):
        root.box((x, y, z), (l, w, h), m)

    # Sub-datum base slab (top at Z = -0.171 m, safely below all Z=0.0 street decks)
    box(0, -319, -.401, 410, 722, .46, tar)
    # Zhongguancun Avenue carriageway (Z_top = 0.00 m, x in [-11.0, +20.0])
    box(4.5, -246, -.09, 31, 576, .18, tar)
    # Far horizon & East urban ground apron (Z_top = +0.15 m)
    box(15, -607, 0., 310, 146, .30, concrete)
    box(103, -246, 0., 134, 576, .30, concrete)
    # West urban ground apron trimmed north of y=-395 outside x<-62 so independent
    # Danleng Street (x in [-248, -64], y in [-560, -420]) sits cleanly at Z=0.00 m,
    # with an open Z=0.00 m asphalt mouth at y in [-503, -473] connecting Danleng St to ZGC Ave!
    box(-101, -176.5, 0., 138, 437, .30, concrete)
    box(-47, -434.0, 0., 30, 78.0, .30, concrete)
    box(-47, -518.5, 0., 30, 31.0, .30, concrete)
    box(-21.5, -422.75, 0., 21, 100.5, .30, concrete)
    box(-21.5, -518.5, 0., 21, 31.0, .30, concrete)
    box(28, -453.25, 0., 16, 161.50, .30, concrete)
    # Danleng Street East T-junction asphalt mouth (x in [-76, -11], y in [-503, -473], Z_top = 0.00 m)
    box(-43.5, -488.0, -0.08, 65.0, 30.0, 0.16, tar)
    for k in range(10):
        box(-15.0, -497.5 + k * 2.1, 0.012, 4.0, 0.55, 0.005, white)

    # Haidian Street west T-junction asphalt mouth (y in [-123, -101], x in [-140, -11])
    box(-75.5, -112.0, -0.07, 129.0, 22.0, 0.16, tar)
    box(-75.5, -102.2, 0.013, 126.0, 2.2, 0.006, cross_red)
    box(-75.5, -121.8, 0.013, 126.0, 2.2, 0.006, cross_red)
    for k in range(8):
        box(-14.5, -119.0 + k * 2.0, 0.016, 4.2, 0.55, 0.005, white)

    # Longitudinal asphalt paving joints & repair patches
    for x in (-10.6, -7.0, -3.5, 0.0, 3.5, 7.0, 10.5, 14.0, 17.5):
        for j in range(21):
            y = 35 - j * 18
            box(x + .34, y, .0007, .02, 17.97, .001, darker)
            if rng.random() < .41:
                box(x + 1.54, y, .001, rng.uniform(.41, 2.44), rng.uniform(1., 7.42), .001, darker)

    # Wheel-track polish ribbons (subtle weathered sheen without harsh contrast stripes)
    wear = Random(44)
    polish = mat("Polish", "#44474c", .75, kind="asphalt")
    worn = mat("Sanded", "#4a4d52", .81, kind="asphalt")
    for lane in (-8.8, -5.25, -1.75, 1.75, 5.25, 8.75, 12.25, 15.75):
        for delta in (-.89, .89):
            for start in (29, -17, -68, -124):
                x = lane + delta + wear.uniform(-.06, .06)
                verts = []
                for j in range(14):
                    w = wear.uniform(.075, .182) if 0 < j < 13 else .015
                    x += wear.uniform(-.03, .03)
                    y = start - 3 * j + wear.uniform(-.48, .48)
                    verts.extend(((x - w, y, .0019), (x + w, y, .0019)))
                root.mesh(verts, [(k, k + 2, k + 3, k + 1) for k in range(0, 26, 2)],
                          [wear.choice((polish, polish, worn))] * 13)

    # Tar crack sealant threads in foreground asphalt
    for px, py, dx, dy, n in ((-6.66, 17, .025, -.48, 49), (-7, 8, .33, .013, 11),
                              (-.38, 14, -.023, -.4, 26), (-3.6, 6, .32, .02, 11),
                              (-9.6, 4, .23, .02, 7), (1., -15, -.32, -.03, 15)):
        for j in range(n):
            qx = px + dx + wear.uniform(-.042, .042)
            qy = py + dy + wear.uniform(-.045, .045)
            root.beam((px, py, .0025), (qx, qy, .0025), wear.uniform(.01, .029), .001, edge)
            px, py = qx, qy

    # Standard white lane dashes (southbound -3.5, 0.0; northbound 7.0, 10.5, 14.0)
    for x in (-3.5, 0., 7., 10.5, 14.):
        for j in range(44):
            box(x, 39 - 9 * j, .003, .148, 4.04, .004, white)

    # Signature Beijing wide orange-amber dashed bus-only lane markings (ZGC_02_axis right-center!)
    for x in (-7.05, 16.55):
        for j in range(46):
            box(x, 39 - 8.5 * j, .0035, .215, 4.35, .0045, yellow)

    # Continuous edge & median guide lines
    for x, col in ((-10.68, yellow), (3.18, yellow), (3.82, yellow), (19.65, white)):
        box(x, -165, .004, .12, 410, .004, col)

    # Granite curbstones, paved sidewalks, tactile blind paths, storm gullies & streetlamps
    for x, side, w in ((-11., -1, 21.), (20., 1, 16.)):
        for y0, y1 in (((-99.5, 42.5), (-372.5, -124.5)) if side < 0 else (((-372.5, 42.5),))):
            ym = 0.5 * (y0 + y1)
            yspan = y1 - y0
            box(x + side * w / 2, ym, .065, w, yspan, .13, concrete)
            steps = int(yspan // 3)
            for k in range(steps):
                y = y1 - 1.5 - k * 3.0
                box(x + side * .105, y, .074, .204, 2.986, .152, rng.choice(tiles))
                box(x + side * (w + .21) / 2, y, .14, w - .21, 2.985, .02, rng.choice(tiles))
                if k % 9 == 0:
                    box(x - side * .20, y, .004, .33, .74, .008, black)
                    for j in range(12):
                        box(x - side * .20, y - .315 + j * .057, .01, .32, .023, .009, steel)
            # Continuous yellow grooved tactile blind path along sidewalk center
            blind_x = x + side * 5.85
            box(blind_x, ym, .153, .42, yspan - 1.0, .006, blind)

        for y in (23, -42, -100, -162, -222, -282):
            foot = x + side * 1.09
            root.cylinder((foot, y, .15), (foot, y, 9.9), .135, steel, 12, .066)
            root.cylinder((foot, y, .16), (foot, y, 1.25), .194, black, 12, .151)
            root.beam((foot, y, 9.4), (foot - side * 3.9, y, 10.9), .111, .13, steel)
            box(foot - side * 4., y, 10.92, 1.04, .39, .119, black)
            box(foot - side * 4., y, 10.854, .92, .34, .026, led)

    # Center-east steel hairpin picket median fence (x = +3.5, left of southbound lanes in ZGC_02_axis)
    for k in range(118):
        y = 39. - k * 2.8
        box(3.5, y, .052, .34, .28, .104, edge)
        box(3.5, y, .118, .22, .20, .032, steel)
        box(3.5, y, .585, .068, .068, .96, white_rail)
        box(3.5, y, 1.078, .082, .082, .028, steel)
        for z in (.215, .985):
            box(3.5, y - 1.4, z, .050, 2.76, .044, white_rail)
        for i in range(1, 16):
            yi = y - i * .175
            box(3.5, yi, .60, .022, .020, .76, white_rail)
            if i % 2 == 1 and i < 15:
                box(3.5, yi - .0875, 1.035, .022, .155, .024, white_rail)

    # West curbside pedestrian/bus-station guardrail (x = -11.32):
    # Starts at y = -7.8 just south of the bridge pier & pink-umbrella walker (leaving the pier base
    # at y=0 and foreground walker open as in ZGC_02_axis!), with four 2.2m boarding gates.
    for ya, yb in ((-28.5, -7.8), (-37.8, -30.7), (-46.3, -40.0),
                   (-54.8, -48.5), (-98.0, -57.0)):
        _guardrail_run(root, -11.32, ya, yb, white_rail, white_rail, concrete, step=2.35)

    # East curbside northbound bus-bay guardrail (x = +20.32, clear of east stair y in [-16, -2])
    for ya, yb in ((4.0, 22.0), (-33.0, -18.5), (-49.5, -35.4), (-92.0, -51.8)):
        _guardrail_run(root, 20.32, ya, yb, white_rail, white_rail, concrete, step=2.45)

    # Upgraded 4-bay West Zhongguancun South Bus Hub (y in -34..-59.5)
    for y in (-34.0, -42.5, -51.0, -59.5):
        _bus_shelter(root, -13.65, y, facing_east=True, mats=mats)

    # Electronic bus-arrival display totem & multi-route flag post at north head of station
    box(-12.15, -28.8, 0.24, 0.44, 0.88, 0.18, concrete)
    box(-12.15, -28.8, 1.62, 0.18, 0.78, 2.58, black)
    box(-12.04, -28.8, 2.58, 0.03, 0.68, 0.34, green_sign)
    root.text_3d("公交实时到站", (-12.025, -28.8, 2.58), 0.09, white,
                 local_yaw=pi * 0.5, max_width=0.60, depth=0.012)
    for r_i in range(5):
        box(-12.04, -28.8, 2.15 - r_i * 0.21, 0.025, 0.64, 0.13, edge)
        box(-12.022, -28.86, 2.15 - r_i * 0.21, 0.012, 0.44, 0.055, amber_led)

    # Dual-compartment municipal waste bins & neat parked commuter bikes behind tree line
    for y in (-30.2, -46.8, -63.5):
        box(-14.6, y, 0.60, 0.38, 0.84, 0.90, black)
        box(-14.58, y - 0.20, 0.64, 0.39, 0.34, 0.62, blue)
        box(-14.58, y + 0.20, 0.64, 0.39, 0.34, 0.62, green_sign)
        box(-14.6, y, 1.08, 0.44, 0.92, 0.05, steel)

    bike_rng = Random(203)
    bike_cols = [blue, yellow, red, green_sign]
    bike_stations = [*( -2.6 - k * 0.82 for k in range(10) ),
                     *( -67.5 - k * 0.85 for k in range(14) )]
    for k, by in enumerate(bike_stations):
        if abs(by + 81.0) < 1.3:
            continue
        bc = bike_cols[k % 4]
        bx = -17.6 if by > -20.0 else -18.6
        for wx in (-0.48, 0.48):
            root.cylinder((bx + wx, by - 0.025, 0.46), (bx + wx, by + 0.025, 0.46),
                          0.31, edge, 14, caps=True)
            root.cylinder((bx + wx, by - 0.03, 0.46), (bx + wx, by + 0.03, 0.46),
                          0.23, steel, 12, caps=True)
        root.beam((bx - 0.48, by, 0.46), (bx - 0.05, by, 0.84), 0.035, 0.04, bc)
        root.beam((bx - 0.05, by, 0.84), (bx + 0.42, by, 0.50), 0.035, 0.04, bc)
        root.beam((bx + 0.36, by, 0.48), (bx + 0.44, by, 1.05), 0.03, 0.03, steel)
        box(bx + 0.44, by, 1.06, 0.06, 0.46, 0.03, black)
        box(bx - 0.12, by + bike_rng.uniform(-0.02, 0.02), 0.91, 0.22, 0.13, 0.05, black)

    # Two northbound bus shelters on East sidewalk (clear of east stair and east tree pits)
    for y in (-37.5, -54.5):
        _bus_shelter(root, 23.15, y, facing_east=False, mats=mats)

    # Cast-iron manhole covers on carriageway
    for y in (-19, -71, -129, -184):
        for r, m, z in ((.41, black, .002), (.365, darker, .005), (.226, black, .007)):
            root.cylinder((1.54, y, z), (1.54, y, z + .003), r, m, 28)
