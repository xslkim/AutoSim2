"""Zhongguancun Avenue & Haidian Street deck, markings, guardrails and bus shelters."""
from math import cos, pi, sin
from random import Random

from beijing_assets.road import crack_seals, iron_cover, worn_tracks
from beijing_assets.traffic import cycle as shared_cycle, palette as traffic_palette


def _guardrail_run(root, x, y0, y1, post_mat, rail_mat, plinth_mat, step=2.4):
    """Municipal white-grey round-arched hairpin steel fence grounded at Z=0.15m."""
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
        root.box((x, yk, 1.085), (0.078, 0.078, 0.032), post_mat)
    for k in range(n):
        ya = y0 + k * dy
        yb = ya + dy
        ym = 0.5 * (ya + yb)
        root.box((x, ym, 0.27), (0.040, dy - 0.05, 0.036), rail_mat)
        root.box((x, ym, 0.86), (0.028, dy - 0.05, 0.024), rail_mat)
        loops = max(5, round((dy - 0.10) / 0.19))
        ly = (dy - 0.10) / loops
        r_a = 0.5 * (ly - 0.028)
        for i in range(loops):
            yc = ya + 0.05 + (i + 0.5) * ly
            for s in (-1, 1):
                root.box((x, yc + s * r_a, 0.60), (0.018, 0.018, 0.68), rail_mat)
            if -42.0 <= ym <= 28.0:
                segs = 5
                for si in range(segs):
                    a0 = pi * si / segs
                    a1 = pi * (si + 1) / segs
                    p0 = (x, yc - r_a * cos(a0), 0.94 + r_a * 1.15 * sin(a0))
                    p1 = (x, yc - r_a * cos(a1), 0.94 + r_a * 1.15 * sin(a1))
                    root.beam(p0, p1, 0.018, 0.018, rail_mat)
            else:
                root.box((x, yc, 1.02), (0.018, 2.0 * r_a + 0.014, 0.022), rail_mat)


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
    sign_white = mat("Paint", "#dcd8c8", .63)
    white = mat("WhiteLine", "#dcd8c8", .63)
    yellow = mat("AmberLine", "#e08d35", .58)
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
                glass=glass, white=sign_white, blue=blue)

    def box(x, y, z, l, w, h, m):
        root.box((x, y, z), (l, w, h), m)

    # Sub-datum base slab (top at Z = -0.171 m, safely below all Z=0.0 street decks)
    box(0, -319, -.401, 410, 722, .46, tar)
    box(-176, -18, -.401, 152, 180, .46, tar)
    # Zhongguancun Avenue carriageway (Z_top = 0.00 m, x in [-11.0, +20.0])
    box(4.5, -246, -.09, 31, 576, .18, tar)
    # Far horizon & East urban ground apron (Z_top = +0.15 m)
    box(15, -607, 0., 310, 146, .30, concrete)
    box(103, -246, 0., 134, 576, .30, concrete)
    # West urban ground aprons trimmed cleanly around:
    #   1) Haidian St & ZGC West Zone cross-road (y in [-88.0, -62.5], x in [-248.0, -78.0] and x in [-135.5, -117.5])
    #   2) ZGC Ave Haidian mouth (y in [-123.0, -101.0], x in [-78.0, -11.0])
    #   3) Independent Danleng St (x in [-248, -64], y in [-560, -420])
    box(-55.0, -28.9, 0., 46.0, 141.8, .30, concrete)     # x in [-78, -32], y in [-99.8, +42.0]
    box(-55.0, -259.5, 0., 46.0, 271.0, .30, concrete)    # x in [-78, -32], y in [-395.0, -124.0]
    box(-124.0, -241.5, 0., 92.0, 307.0, .30, concrete)   # x in [-170, -78], y in [-395.0, -88.0]
    box(-209.0, -106.0, 0., 78.0, 36.0, .30, concrete)    # x in [-248, -170], y in [-124.0, -88.0]
    box(-97.75, 3.75, 0., 39.5, 132.5, .30, concrete)     # NE corner of West Zone x in [-117.5, -78], y in [-62.5, +70.0]
    box(-191.75, 3.75, 0., 112.5, 132.5, .30, concrete)   # NW Dinghao DH3 plaza x in [-248, -135.5], y in [-62.5, +70.0]
    box(-47, -434.0, 0., 30, 78.0, .30, concrete)
    box(-47, -518.5, 0., 30, 31.0, .30, concrete)
    box(-21.5, -422.75, 0., 21, 100.5, .30, concrete)
    box(-21.5, -518.5, 0., 21, 31.0, .30, concrete)
    box(28, -453.25, 0., 16, 161.50, .30, concrete)
    # Danleng Street East T-junction asphalt mouth (x in [-76, -11], y in [-503, -473], Z_top = 0.00 m)
    box(-43.5, -488.0, -0.08, 65.0, 30.0, 0.16, tar)
    for k in range(10):
        box(-15.0, -497.5 + k * 2.1, 0.012, 4.0, 0.55, 0.005, white)

    # Haidian Street west T-junction asphalt mouth on ZGC Ave (y in [-123, -101], x in [-78, -11])
    box(-44.5, -112.0, -0.08, 67.0, 22.0, 0.16, tar)
    box(-44.5, -102.2, 0.005, 65.0, 2.2, 0.004, cross_red)
    box(-44.5, -121.8, 0.005, 65.0, 2.2, 0.004, cross_red)
    for k in range(8):
        box(-14.5, -119.0 + k * 2.0, 0.006, 4.2, 0.55, 0.004, white)

    # =========================================================================
    # HAIDIAN STREET & ZGC WEST ZONE INTERSECTION (`Ref_ZGC_02_facade` @ (-108.3, -75.1)!)
    # =========================================================================
    # East-West Haidian Street carriageway (`x in [-248, -78], y in [-88.0, -62.5], Z_top = 0.00 m`)
    box(-163.0, -75.25, -0.08, 170.0, 25.5, 0.16, tar)
    # North-South ZGC West Zone cross-street (`x in [-135.5, -117.5], y in [-105.0, +70.0], Z_top = 0.00 m`)
    box(-126.5, -17.5, -0.08, 18.0, 175.0, 0.16, tar)
    worn_tracks(root, -242.0, -80.0, (-81.2, -77.5, -72.8, -69.2), darker, seed=211)
    crack_seals(
        root,
        ((-118.0, -76.2, -106.0, -74.6), (-128.0, -71.5, -113.0, -69.8), (-112.0, -79.2, -101.0, -78.4)),
        edge,
        seed=212,
    )
    for mx_h, my_h in ((-114.2, -71.6), (-104.8, -77.8), (-126.5, -60.5)):
        iron_cover(root, mx_h, my_h, steel, black)

    # Signature dark oxide-red bike lane / intersection bands (`ZGC_02_facade` foreground!)
    box(-163.0, -64.3, 0.0028, 168.0, 3.1, 0.003, cross_red)
    box(-163.0, -86.2, 0.0028, 168.0, 3.1, 0.003, cross_red)
    box(-126.5, -75.25, 0.0025, 17.6, 23.0, 0.0025, cross_red)

    # Double yellow centerline, dashed lane lines & yellow-painted NE no-parking curbstone
    for ay_h in (-75.52, -74.98):
        box(-98.0, ay_h, 0.0035, 38.0, 0.12, 0.003, yellow)
        box(-192.0, ay_h, 0.0035, 96.0, 0.12, 0.003, yellow)
    for ly_h in (-80.8, -69.6):
        for k in range(8):
            box(-114.0 + k * 4.5, ly_h, 0.0035, 2.4, 0.13, 0.003, white)
        for k in range(18):
            box(-236.0 + k * 5.2, ly_h, 0.0035, 2.8, 0.13, 0.003, white)
    for wx_h in (-117.5, -135.5):
        box(wx_h, 4.0, 0.085, 0.22, 132.0, 0.17, concrete)
    box(-97.8, -62.42, 0.088, 39.4, 0.24, 0.175, yellow)
    box(-191.8, -62.42, 0.085, 112.4, 0.22, 0.17, concrete)

    # White zebra crosswalks across North cross-street mouth & West Haidian St mouth
    for k in range(8):
        box(-133.6 + k * 2.02, -59.2, 0.004, 0.55, 3.8, 0.003, white)
    for k in range(10):
        box(-139.6, -84.0 + k * 2.05, 0.004, 3.8, 0.55, 0.003, white)

    # Foreground-Right Traffic Light Pole with Glowing Red Lamp & Red Bike Icon (`ZGC_02_facade` 88% X!)
    sig_red = mat("SigRed", "#ff3b28", .26, emit=1.25)
    sig_green = mat("SigGreen", "#2ce878", .26, emit=0.95)
    tx_s, ty_s = -110.2, -62.1
    root.cylinder((tx_s, ty_s, 0.15), (tx_s, ty_s, 3.85), 0.068, steel, 12)
    box(tx_s + 0.04, ty_s - 0.06, 2.96, 0.28, 0.32, 1.18, black)
    for dz_s, sm_s in ((3.34, sig_red), (2.98, edge), (2.60, sig_red)):
        root.cylinder((tx_s + 0.06, ty_s - 0.21, dz_s), (tx_s + 0.08, ty_s - 0.25, dz_s), 0.105, sm_s, 14)

    # Light-grey electrical utility cabinet & stone bollard spheres (`ZGC_02_facade`!)
    box(-115.6, -61.0, 0.88, 0.84, 0.58, 1.46, tiles[0])
    box(-115.6, -61.0, 1.63, 0.90, 0.64, 0.06, steel)
    for bx_sp in (-148.5, -145.5, -142.5, -139.5, -136.8):
        root.cylinder((bx_sp, -61.9, 0.15), (bx_sp, -61.9, 0.48), 0.22, tiles[1], 12, r2=0.14)

    # Intersection Streetlights & Left Cantilevered Blue "海淀大街" Sign + Traffic Gantry (`ZGC_02_facade` left!)
    for sl_x, sl_y, arm_dx, arm_dy in ((-120.2, -49.5, -1.6, 0.0), (-136.2, -55.0, 1.5, -0.6), (-154.0, -61.2, 0.0, -1.8)):
        root.cylinder((sl_x, sl_y, 0.15), (sl_x, sl_y, 8.6), 0.105, steel, 10, r2=0.065)
        root.beam((sl_x, sl_y, 8.4), (sl_x + arm_dx, sl_y + arm_dy, 9.2), 0.08, 0.08, steel)
        box(sl_x + arm_dx, sl_y + arm_dy, 9.22, 0.52, 0.26, 0.09, black)

    gx_h, gy_h = -156.5, -61.5
    root.cylinder((gx_h, gy_h, 0.15), (gx_h, gy_h, 6.45), 0.15, steel, 12)
    root.beam((gx_h, gy_h, 6.15), (gx_h - 11.5, gy_h - 2.2, 6.15), 0.18, 0.18, steel)
    box(gx_h - 3.6, gy_h - 0.7, 6.45, 2.35, 0.12, 0.95, blue)
    for gx_l in (gx_h - 6.8, gx_h - 10.2):
        box(gx_l, gy_h - 1.5, 6.15, 0.36, 0.26, 0.88, black)
        root.cylinder((gx_l + 0.12, gy_h - 1.62, 5.92), (gx_l + 0.16, gy_h - 1.66, 5.92), 0.095, sig_green, 12)
    # Variable LED Traffic Guidance Board on left curb (`(-167.5, -61.2)`)
    root.cylinder((-167.5, -61.2, 0.15), (-167.5, -61.2, 5.15), 0.14, steel, 10)
    box(-167.5, -61.2, 3.85, 0.28, 4.40, 2.55, tiles[0])
    box(-167.32, -61.2, 3.88, 0.06, 4.05, 2.18, blue)
    for r_k in range(4):
        box(-167.28, -61.2, 4.55 - r_k * 0.42, 0.03, 3.55, 0.12, sig_green if r_k == 3 else amber_led)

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

    # Center-east steel round-arched hairpin median fence (x = +3.5, left of southbound lanes in ZGC_02_axis)
    for k in range(118):
        y = 39. - k * 2.8
        box(3.5, y, .052, .34, .28, .104, edge)
        box(3.5, y, .118, .22, .20, .032, steel)
        box(3.5, y, .585, .068, .068, .96, white_rail)
        box(3.5, y, 1.078, .082, .082, .028, steel)
        box(3.5, y - 1.4, .215, .044, 2.76, .038, white_rail)
        box(3.5, y - 1.4, .825, .030, 2.76, .026, white_rail)
        for i in range(1, 16):
            yi = y - i * .175
            box(3.5, yi, .56, .020, .020, .70, white_rail)
            if i % 2 == 1 and i < 15:
                yc_a = yi - .0875
                if -32.0 <= y <= 39.0:
                    for si in range(5):
                        a0 = pi * si / 5
                        a1 = pi * (si + 1) / 5
                        root.beam((3.5, yc_a - .078 * cos(a0), .91 + .095 * sin(a0)),
                                  (3.5, yc_a - .078 * cos(a1), .91 + .095 * sin(a1)),
                                  .020, .018, white_rail)
                else:
                    box(3.5, yc_a, 1.00, .020, .155, .024, white_rail)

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
    root.text_3d("公交实时到站", (-12.025, -28.8, 2.58), 0.09, sign_white,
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

    tp = traffic_palette(ir, "ZGC_SB_")
    bike_cols = [tp["blue"], tp["sun"], tp["red"], green_sign]
    bike_stations = [*(-2.6 - k * 0.86 for k in range(10)),
                     *(-67.5 - k * 0.88 for k in range(14))]
    for k, by in enumerate(bike_stations):
        if abs(by + 81.0) < 1.3:
            continue
        bx = -17.6 if by > -20.0 else -18.6
        shared_cycle(root.child((bx, by, 0.15), 0.0), tp, bike_cols[k % 4], electric=(k % 4 == 2))

    # Two northbound bus shelters on East sidewalk (clear of east stair and east tree pits)
    for y in (-37.5, -54.5):
        _bus_shelter(root, 23.15, y, facing_east=False, mats=mats)

    # Cast-iron manhole covers on carriageway
    for y in (-19, -71, -129, -184):
        iron_cover(root, 1.54, float(y), steel, black)
