"""Removable Wudaokou preview surround, local ENU metres.

This extends only the visible cut across Chengfu Road. The northern wing,
adjoining low streets and eastern skyline are inferred from WDK_01_axis,
not surveyed neighbour geometry or navigation data. No asset input files.
"""
from math import pi, sin
from random import Random

if __package__:
    from . import blocks, landmark, street
else:
    import blocks
    import landmark
    import street


_JOIN = landmark._Y_MAX
_END = 65.6
_KERB = 12.60


def _north_profile(y):
    """Join at the original section and slope. Broad north crest beyond valley."""
    keys = ((_JOIN, landmark._z_wave(_JOIN)), (16.7, 11.46), (42.1, 14.33), (_END, 11.54))
    for (a, h0), (b, h1) in zip(keys, keys[1:]):
        if y <= b:
            s = (y-a)/(b-a)
            return h0+(h1-h0)*s*s*(3.-2.*s)
    return keys[-1][1]


def _north_station(ir, r):
    m = landmark._palette(ir)
    landmark._build_wavy_roof_canopy(r, m, start=_JOIN, end=_END, ny=48,
                                     profile=_north_profile, continue_from_cut=True)

    # The original closure is left intact, like a movement joint. Recess
    # the cap of each new solid by 4 mm to avoid a second face on that cut.
    length = _END-_JOIN-.004
    def run(x, z, width, height, mat):
        r.box((x, _END-length*.5, z), (width, length, height), m[mat])

    run(103.5, 5.865, 17., 1.37, "alu_seam")
    run(103.5, 5.03, 16.9, .34, "soffit_dark")
    run(103.5, 6.52, 17.22, .12, "alu_light")
    run(103.5, 6.60, 17.2, .08, "conc_light")
    for x in (97.1, 109.9):
        run(x, 6.70, 3.4, .14, "conc_light")
        run(x, 10.70, .33, .094, "warm_led")
    for x in (98.95, 108.05):
        run(x, 7.45, .14, 1.39, "psd_white")
    for j in range(26):
        step = length/26.
        yc = _END-(j+.5)*step
        r.box((103.5, yc, 4.83), (16.62, .22, .14), m["soffit_dark"])
        for x in (94.97, 112.03):
            for z in (5.53, 6.165):
                r.box((x, yc, z), (.08, step-.04, .60), m["alu_light"])
    for j in range(19):
        a = _JOIN+j*length/19.+.004
        b = a+length/19.
        za, zb = _north_profile(a)+.247, _north_profile(b)+.247
        for x, west in ((95.05, True), (111.95, False)):
            pts = ((x, a+.046, 6.55), (x, b-.046, 6.55),
                   (x, b-.046, zb), (x, a+.046, za))
            r.quad(*(pts[::-1] if west else pts), m["clear_glass"])
            for z in (6.64, 8.65, 10.75):
                r.box((x, .5*(a+b), z), (.147, b-a-.007, .121), m["steel_dark"])
            r.beam((x, a+.025, za-.08), (x, b-.025, zb-.08), .16, .18, m["steel_dark"])
            width = .32 if j % 4 == 0 else .161
            r.box((x, b-width*.5, (zb+6.55)*.5), (.256, width, zb-6.55), m["steel_dark"])
        for x in (98.95, 108.05):
            r.box((x, a+.35, 7.57), (.2, .37, 1.61), m["alu_mid"])
    r.box((103.5, _END-.076, 9.17), (16.69, .108, 5.09), m["clear_glass"])

    # Closed station undercroft starts behind the first free-standing bent.
    for y in (14.01, 28.7, 42.6, 56.5, 64.15):
        r.box((103.5, y, 4.634), (16.44, 1.54, .5), m["conc_mid"])
        for x in (96.55, 110.45):
            r.box((x, y, 2.27), (1.9, 1.26, 4.25), m["conc_light"])
            r.box((x, y, .312), (2.11, 1.407, .325), m["conc_dark"])
            if y < 15.:
                for i in range(5):
                    r.box((x, y, .605+i*.254), (1.95, 1.32, .25),
                          m["haz_yellow" if i % 2 else "haz_black"])
    r.box((103.5, 40.9, 2.458), (13.4, 46., 4.616), m["conc_dark"])
    for j in range(15):
        y = 19.39+j*3.
        r.box((95.65, y, 2.305), (.073, 2.938, 4.247), m["clear_glass"])
        r.box((95.51, y-1.451, 2.45), (.291, .165, 4.60), m["alu_mid"])
    r.box((93.84, 26.31, 4.495), (6.23, 15.6, .531), m["alu_light"])
    r.box((91.22, 26.31, 4.205), (.94, 15.46, .082), m["steel_dark"])
    for y in (19.58, 24.18, 28.71, 33.19):
        r.box((91.61, y, 2.215), (.38, .393, 4.13), m["alu_mid"])


def _road_palette(ir):
    def material(name, color, kind="plain", rough=.75, metal=0., emit=0.):
        return ir.mat("WDK_S_"+name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    return dict(
        road=material("Asphalt", "#51545a", "asphalt", .85),
        polish=material("AsphaltWear", "#4c5056", "asphalt", .81),
        paint=material("WhiteLine", "#dedad0", "plain", .62),
        stone=material("CurbStone", "#8f908b", "plain", .76),
        paving=material("PaverGrey", "#9a9b96", "plain", .74),
        tactile=material("Tactile", "#c59c36", "plain", .68),
        iron=material("IronDark", "#2b3036", "metal", .44, .52),
        zinc=material("PoleGalv", "#b8c0c6", "metal", .36, .58),
        lamp=material("LampLens", "#ece6d6", "plain", .30, emit=.28),
        green=material("SigGreen", "#28b856", "plain", .28, emit=.65),
        red=material("SigRed", "#d92b26", "plain", .28, emit=.65),
        off=material("SigOff", "#25292e", "plain", .52),
        fence=material("WhiteFence", "#dce0e4", "paint", .33, .22),
    )


def _approach(r, m):
    from beijing_assets.road import worn_tracks

    # Stop exactly at the original asphalt by Chengfu Road. Continue towards
    # the far junction beyond the eastern end of the shipped corridor.
    def slab(a, b, c, d, z, mat):
        r.box(((a+b)*.5, (c+d)*.5, (z-.18)*.5), (b-a, d-c, z+.18), m[mat])

    slab(-86., 205., _JOIN, _KERB, 0., "road")
    slab(205., 402., -11.20, _KERB, 0., "road")
    slab(205., 402., -103., -11.20, .15, "paving")
    slab(-86., 402., 14.12, 85., .15, "paving")
    # Drop the kerb and pavement at the crosswalk instead of drawing
    # stripes across a vertical step. Keep a clear landing behind the ramp.
    for left, right in ((-86., 18.115), (25.185, 402.)):
        slab(left, right, _KERB, _KERB+.23, .16, "stone")
        slab(left, right, _KERB+.23, 14.12, .15, "paving")
        r.box(((left+right)*.5, 14.98, .152), (right-left, .37, .004), m["tactile"])
    a, b = 18.115, 25.185
    slab(a, b, _KERB, 14.12, -.009, "road")
    r.quad((a, _KERB, .0), (b, _KERB, .0), (b, 14.12, .15),
           (a, 14.12, .15), m["paving"])
    for i in range(13):
        r.box((a+.302+i*.536, 14.36, .152), (.518, .409, .004), m["tactile"])
    # Same pitch, width and outer edges as the first fifteen zebra bars.
    for i in range(15, 20):
        r.box((21.65, -10.2+i*1.16, .0045), (5.8, .52, .004), m["paint"])
    worn_tracks(r, -82., 198., (7.97, 10.95), m["polish"], seed=61)
    for k in range(55):
        x = -78.+k*8.6
        if x < 10. or x > 51.:
            r.box((x, 6.62, .003), (3.73, .12, .003), m["paint"])
            r.box((x, 9.69, .003), (3.73, .12, .003), m["paint"])
        if x > 207.:
            for y in (0., -3.14, -6.28):
                r.box((x, y, .003), (3.65, .115, .003), m["paint"])
    r.box((50.61, 9.41, .004), (.37, 5.57, .004), m["paint"])
    for x in (6., 31., 56., 84., 130., 166., 204., 246., 291.):
        street._curved_streetlight(r, x, 13.14, .15, -2.13, 9.67, m["zinc"], m["iron"], m["lamp"])

    # Northern signal mast is *on* the adjoining kerb. The outer heads are
    # separated from the lattice tower behind them in the primary view.
    x, y = 15.72, 13.02
    r.cylinder((x, y, .15), (x, y, .32), .233, m["iron"], 12)
    r.cylinder((x, y, .32), (x, y, 6.55), .146, m["zinc"], 12, r2=.103)
    for dz in (0., .231):
        for j in range(10):
            r.beam((x, y-.581*j, 5.48+dz+.73*sin(j*pi/16)),
                   (x, y-.581*(j+1), 5.48+dz+.73*sin((j+1)*pi/16)),
                   .08, .076, m["zinc"])
            r.beam((x, y-.581*j, 5.48+.73*sin(j*pi/16)),
                   (x, y-.581*(j+1), 5.711+.73*sin((j+1)*pi/16)),
                   .036, .036, m["zinc"])
    r.box((x-.09, 10.56, 5.671), (.053, 1.66, .534), m["zinc"])
    for yy, z in ((12.93, 3.897), (9.29, 6.04), (7.66, 6.12)):
        street._signal_head_3(r, x-.123, yy, z, m["iron"], m["red"],
                              m["off"], m["green"])


def _tower(r, p):
    """Four tapering legs with independent diagonals and a service ladder."""
    iron, light, band = p["res_grey"], p["alloy"], p["sign_burgundy"]
    tower = r.child((62.15, 38.48, .15), .133)
    def corner(i, k):
        span = 2.07-.104*i
        return ((1, 1, -1, -1)[k%4]*span, (1, -1, -1, 1)[k%4]*span, .285+i*3.24)
    for k in range(4):
        x, y, _ = corner(0, k)
        tower.box((x, y, .192), (.749, .749, .384), p["podium_grey"])
        for j in range(15):
            zmat = band if j//3 % 2 else light
            tower.beam(corner(j,k), corner(j+1,k), .112, .124, zmat)
            tower.beam(corner(j,k), corner(j,k+1), .078, .084, iron)
            tower.beam(corner(j,k), corner(j+1,k+1), .062, .058, zmat)
            tower.beam(corner(j,k+1), corner(j+1,k), .054, .052, iron)
    for x in (-.243, .243):
        tower.box((x, 0., 24.51), (.047, .043, 49.), iron)
    for j in range(94):
        tower.box((0., 0., .48+.519*j), (.488, .036, .035), light)
    for z in (16.51, 32.71, 48.91):
        tower.box((0., 0., z), (2.93, 2.91, .132), iron)
        for y in (-1.39, 1.39):
            tower.box((0., y, z+.58), (2.87, .037, .042), light)
            for x in (-1.365, 1.365):
                tower.box((x, y, z+.29), (.058, .048, .61), iron)


def _frontage(r, p, m):
    # Low frontage behind the stalls. The tower, not a row of copy-pasted
    # high-rises, breaks the skyline to the left of the station.
    for j, (x, y, w, d, count, material) in enumerate((
        (-25., 37., 43., 29., 4, "warm_sand"),
        (9.7, 35., 20., 21., 3, "res_offwhite"),
        (17., 68., 32., 29., 4, "res_grey"),
        (57., 66., 35., 25., 2, "warm_sand"),
        (141., 41., 36., 32., 4, "podium_lt"),
        (152., 72., 53., 21., 7, "res_grey"),
        (192., 37., 38., 29., 5, "warm_sand"),
        (246., 46., 44., 52., 7, "res_offwhite"),
        (291., 37., 28., 34., 5, "res_grey"),
        (235., -63., 38., 43., 13, "res_offwhite"),
        (259., -29., 38., 22., 6, "warm_sand"),
        (323., -36., 52., 28., 9, "podium_lt"),
        (340., 49., 42., 39., 9, "res_grey"),
        (381., -17., 28., 44., 6, "warm_sand"),
        (383., 32., 27., 42., 5, "res_offwhite"),
    )):
        blocks._midrise_box(r, p, x, y, w, d, count, material, "res_win", seed=704+j)
    # Shallow service frontage on the northern plaza. Signs are generic.
    row = r.child((45., 35.4, .0), -pi/2)
    row.box((0., 6.1, 2.46), (29., 6.60, 4.62), p["podium_grey"])
    for i, (name, key) in enumerate((("便利店", "sign_teal"), ("", "sign_burgundy"),
                                      ("快印", "uc_charcoal"), ("面馆", "sign_burgundy"),
                                      ("", "sign_teal"))):
        blocks._storefront_bay(row.child(((i-2)*5.8, 0., 0.)), p, 5.8, i, name, key)
    row.box((0., 4.12, 5.06), (29.7, 11.36, .238), p["podium_lt"])
    row.box((0., -1.59, 4.945), (29.68, .137, .185), p["alloy"])
    for side in (-14.47, 14.47):
        row.box((side, 1.43, 2.54), (.226, 2.98, 4.78), p["granite_dark"])

    # The low canopy in front of the north hall is set back from the crossing.
    r.box((73.2, 23.6, 4.47), (25.6, 7.57, .272), p["alloy"])
    r.box((73.2, 19.79, 4.38), (25.72, .169, .54), p["billboard_accent"])
    for k in range(6):
        tx = 61.01+k*4.88
        for y in (20.58, 26.87):
            r.box((tx, y, 2.25), (.205, .22, 4.2), p["cap_bright"])
            r.box((tx, y, .438), (.341, .34, .576), p["granite_dark"])
            r.beam((tx, y, 3.345), (tx+.64, y, 4.363), .124, .133, p["alloy"])
        if k % 2 and k < 5:
            r.box((tx+2.44, 20.71, 4.275), (3.55, .15, .133), p["cove_lamp"])
    # Rail and street maps. Interrupt the rail opposite
    # the pedestrian landing and keep the tactile route behind it free.
    for start, end in ((2., 5.4), (6.6, 13.), (26., 30.), (33., 50.), (58., 83.4), (84.6, 88.)):
        street._hairpin_median_fence(r.child((0., 0., .15)), start, end, 13.067,
                                      m["fence"], m["iron"], p["sign_gold"], 50.)
    for x, y in ((27.58, 16.19), (76.37, 17.61)):
        sign = r.child((x, y, .15), -pi/2)
        for side in (-.637, .637):
            sign.box((side, .0, 1.266), (.072, .124, 2.532), p["alloy"])
        sign.box((0., 0., 1.513), (1.215, .122, 1.921), p["sign_white"])
        sign.box((0., -.072, 2.327), (1.208, .042, .221), p["police_blue"])
        for j in range(7):
            sign.box((-.08 if j%2 else 0., -.067, .832+.169*j),
                     (.81 if j%2 else .99, .018, .047), p["blind_cool"])


def _winter(r, ir):
    from beijing_assets.foliage import winter_street_tree

    rng = Random(1351)
    bark = ir.mat("WDK_N_Bark", "#53483e", rough=.92)
    twig = ir.mat("WDK_N_Twig", "#66594d", rough=.79)
    soil = ir.mat("WDK_N_Earth", "#594a3c", rough=.96)
    for x, y, scale in (
        (-13., 17.2, .92), (5., 19.6, .76), (12.4, 17.51, .93),
        (23.49, 18.82, .81), (29.54, 22.74, 1.03), (35.5, 26.2, .93),
        (33.7, 18.05, .91), (40.1, 18.2, 1.02), (53.9, 16.98, .99),
        (56.8, 24.3, .95), (55.2, 32.1, 1.05), (46.7, 16.96, .89),
        (68.1, 16.84, .68), (79.6, 16.57, .73), (90., 16.3, .88),
        (120., 16.72, 1.19), (133., 17.1, 1.12), (146.1, 17., .94),
        (161.5, 16.87, 1.08), (184., 16.68, 1.25), (197., 16.23, 1.14),
        (39.1, 31.5, .94), (40.3, 41.16, 1.23), (42.7, 52.5, 1.24),
        (57., 44.6, 1.02), (78.1, 39.12, .91), (83., 51.2, 1.01),
        (217., -16.1, 1.05), (232., -15.5, 1.11), (261., -14.35, .94),
    ):
        r.box((x, y, .162), (1.31, 1.24, .024), soil)
        winter_street_tree(r.child((x, y, .155)), rng, bark, twig, scale=scale)


def _streetlife(r, ir):
    from beijing_assets import traffic

    p = traffic.palette(ir, "WDK_T_")
    # Stagger the walkers about the crossing axis. Keep its entrance free
    # of parked cycles, tree pits, signal posts and the rail terminals.
    for i, (x, y, yaw, coat) in enumerate((
        (18.97, 9.46, -1.48, "ink"), (19.81, 10.12, -1.38, "sand"),
        (21.32, 7.61, 1.23, "ink"), (22.55, 8.87, -1.81, "cotton"),
        (21.1, 11.57, -1.32, "denim"), (23.96, 10.77, 1.58, "clay"),
        (17.31, 13.28, .275, "cotton"), (26.14, 14.21, -1.86, "ink"),
        (20.93, 16.68, -.72, "denim"), (22.35, 16.07, -.32, "sage"),
        (30.61, 18.82, .65, "clay"), (48.52, 17.62, .32, "sand"),
        (68.1, 23.35, -1.67, "cotton"), (72.65, 21.74, 1.57, "ink"),
    )):
        z = .15 if y > _KERB else 0.
        traffic.pedestrian(r.child((x, y, z), yaw), p, p[coat],
                           p["ink" if i%3 else "denim"], index=i+23,
                           stride=.083+(i%4)*.046, winter=True)
    for i, x in enumerate((13.86, 14.88, 15.95, 25.56, 26.46, 29.36, 30.55, 31.64,
                           35.91, 37.21, 60.5, 61.46, 62.51, 64.84, 66.09)):
        traffic.cycle(r.child((x, 17.56+.24*sin(i*4.3), .15), 1.27+.19*sin(i*9.8)),
                      p, p[("sun", "blue", "charcoal_car", "pearl")[i%4]],
                      electric=i%3==2, basket=i%5!=0)
    for j, (x, y, color) in enumerate((
        (30.18, 10.96, "pearl"), (40.55, 10.89, "slate"),
        (45.17, 7.95, "silver_warm"), (68.61, 10.87, "bone"),
        (80.23, 8.01, "blue"), (129., 8.07, "charcoal_car"),
    )):
        traffic.car(r.child((x, y, 0.), pi), p, p[color], tall=j%4==0)


def build_context(ir, root):
    """Add only a removable surround. No writes to the primary mesh buffers."""
    p = blocks._palette(ir)
    s = _road_palette(ir)
    _north_station(ir, root)
    _approach(root, s)
    _tower(root, p)
    _frontage(root, p, s)
    _winter(root, ir)
    _streetlife(root, ir)
