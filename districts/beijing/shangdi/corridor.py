"""Shangdi station front. Road Z=0, kerb tops .16 and walking surface .148 m."""
from math import pi, sin, cos
from random import Random

from beijing_assets import foliage, traffic


def _winter_scooter(scope, fleet, paint, quilt=None, case=None):
    """A padded leg apron held by the bars. The centre bows over the stem."""
    traffic.cycle(scope, fleet, paint, electric=True)
    if quilt is not None:
        points, faces = [], []
        rows = ((.344, .269, .201), (.406, .336, .223), (.558, .445, .234),
                (.727, .494, .267), (.894, .498, .311), (.993, .433, .339),
                (1.048, .340, .342), (.980, .243, .317), (.850, .150, .282),
                (.703, .052, .267), (.572, .023, .216))
        for j, (z, x, width) in enumerate(rows):
            for k in range(19):
                u = k/9 - 1
                seam = .013 * cos(k*pi/1.5)
                sag = (.04 if j < 6 else .096)*u*u
                pt = (x + .028 - .086*u*u - seam, u*width,
                      z - sag + .01*sin(5*u + j*.4) - (.01 if j > 6 else 0)*cos(k*pi/1.5))
                points.append(pt)
                a = len(points)-1
                if j and k:
                    faces.append((a-20, a-19, a, a-1))
                if k in (0, 18) and j:
                    scope.cylinder(points[a-19], pt, .007, fleet["ink"], 5)
                if j in (0, 5, len(rows)-1) and k:
                    scope.cylinder(points[a-1], pt, .005, fleet["ink"], 5)
        scope.mesh(points, faces, quilt, smooth=True)
        for d in (-1, 1):
            scope.cylinder((.329, d*.216, .99), (.174, d*.231, .938), .074, quilt, 10, .083)
            scope.cylinder((.174, d*.231, .938), (.152, d*.232, .93), .083, fleet["ink"], 10, .078)
    for d in (-1, 1):
        scope.cylinder((.344, d*.232, 1.), (.382, d*.299, 1.164), .011, fleet["liner"], 7)
        scope.cylinder((.386, d*.299, 1.164), (.363, d*.299, 1.16), .049, fleet["liner"], 10)
        scope.cylinder((.364, d*.299, 1.16), (.36, d*.299, 1.16), .041, fleet["alloy"], 10)
    if case is not None:
        trunk = scope.child((-.492, 0., .735), pi/2)
        traffic._shell(trunk, case, ((0.,.157,-.139,.142,.061),(.128,.191,-.165,.16,.062),
                                     (.183,.183,-.169,.162,.067),(.225,.134,-.123,.125,.068)))
        trunk.box((0.,.161,.129), (.272,.018,.043), fleet["tail"])
        trunk.box((0.,.174,.132), (.077,.014,.056), fleet["liner"])


def _coat(scope, fleet, coat, pants, index, stride, bag=None, long=False):
    # Reuse walker rig, retaining the cyan and lavender bags of the two nearby walkers.
    colours = dict(fleet, sand=bag) if bag is not None else fleet
    traffic.pedestrian(scope, colours, coat, pants, index, stride, winter=True)
    if long:
        scale = (.968, 1.04, .932, 1.011, .993, 1.058, .948)[index % 7]
        seam = []
        for z, w in ((.579,.215),(.600,.223),(.666,.207),(.701,.215),(.775,.195),
                     (.835,.204),(.918,.182),(.943,.171)):
            seam.append(tuple(v*scale for v in (z, w, -.145-(w-.17)*.83, .139+(w-.17)*.7, .096)))
        traffic._shell(scope.child((0.,0.,0.), pi/2), coat, seam)


def _tree(scope, rng, mats, scale, bands=True):
    # Match painted rings to the library trunk taper and its seeded lean.
    if bands:
        probe = Random()
        probe.setstate(rng.getstate())
        probe.uniform(2.63, 3.18)
        dx, dy = probe.uniform(-.06,.06), probe.uniform(-.05,.05)
        def point(h):
            f = (h-.23)/1.23
            return dx*f, dy*f, h*scale
        for i, h in enumerate((.51,.66,.81,.96)):
            r = (.205 - .037*(h-.23)/1.23)*scale
            scope.cylinder(point(h), point(h+.15), r,
                           mats["ring_yellow" if i%2 == 0 else "cabin_dark"], 9, r-.0044*scale)
    foliage.winter_street_tree(scope, rng, mats["bark"], mats["twig"], scale=scale,
                               fine_branches=scale >= 1.)


def _white_box_truck(scope, fleet, paint):
    """A high-deck light truck on the level apron north of the exit."""
    b = scope.child((0., 0., 0.), pi/2)
    traffic._wheels(b, fleet, (-1.99, 1.52), 1.02, .362, False)
    b.box((0., .02, .502), (1.48, 5.13, .32), fleet["liner"])
    b.box((0., .735, 1.787), (2.04, 3.94, 2.026), paint)
    for d in (-1, 1):
        b.box((d*1.022, .735, .823), (.036, 3.955, .095), fleet["alloy"])
        b.box((d*1.022, .735, 2.76), (.036, 3.955, .076), fleet["bright"])
        for i in range(8):
            b.box((d*1.022, -1.18+.54*i, 1.80), (.031, .032, 1.91), fleet["bright"])
        b.box((d*.661, -2.812, .881), (.343, .052, .136), fleet["lamp"])
        b.box((d*.71, 2.708, .855), (.247, .035, .109), fleet["tail"])
    traffic._shell(b, paint, ((.749,.902,-2.736,-1.309,.116),
                              (.904,.971,-2.807,-1.281,.136),
                              (1.253,.97,-2.794,-1.281,.122)))
    traffic._shell(b, fleet["windshield"], ((1.246,.945,-2.771,-1.296,.102),
                                              (2.034,.921,-2.55,-1.296,.115)))
    traffic._shell(b, paint, ((2.018,.953,-2.57,-1.272,.14),
                              (2.141,.881,-2.45,-1.282,.159)))
    for d in (-1, 1):
        b.beam((d*.923,-2.72,1.219), (d*.89,-2.51,2.051), .088, .087, paint)
    b.box((0., -2.797, 1.012), (.843, .046, .226), fleet["liner"])
    b.box((0., -2.673, .601), (1.98, .242, .25), fleet["alloy"])
    b.box((0., -2.802, .674), (.437, .032, .147), fleet["plate"])


def build_corridor(ir, root):
    rng = Random(80108)

    def mat(name, color, kind="plain", rough=.68, metal=0., emit=0.):
        return ir.mat("SD_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    fleet = traffic.palette(ir, "SD_T_")
    mats = {
        "bark": mat("Bark", "#50473b", "plain", .90),
        "twig": mat("Twig", "#655b4e", "plain", .86),
        "ring_yellow": mat("RingYellow", "#d9a226", "paint", .52, .04),
        "car_white": mat("CarWhite", "#e6e4de", "paint", .27, .14),
        "car_silver": mat("CarSilver", "#a8adb4", "paint", .25, .44),
        "car_black": mat("CarBlack", "#1c2026", "paint", .22, .32),
        "car_grey": mat("CarGrey", "#525861", "paint", .28, .34),
        "car_navy": mat("CarNavy", "#1f2e4a", "paint", .26, .30),
        "car_burgundy": mat("CarBurgundy", "#7d2533", "paint", .28, .24),
        "bike_yellow": mat("BikeYellow", "#dba220", "paint", .32, .16),
        "bike_cyan": mat("BikeCyan", "#269b91", "paint", .32, .16),
        "bike_blue": mat("BikeBlue", "#2564b3", "paint", .32, .16),
        "muff_white": mat("MuffWhite", "#dcdad4", "plain", .78),
        "muff_rose": mat("MuffRose", "#9e485c", "plain", .76),
        "muff_navy": mat("MuffNavy", "#293954", "plain", .78),
        "muff_grey": mat("MuffGrey", "#6c7076", "plain", .78),
        "coat_white": mat("CoatWhite", "#e5e3dd", "plain", .72),
        "coat_mustard": mat("CoatMustard", "#b88a28", "plain", .74),
        "coat_cream": mat("CoatCream", "#d8cfc0", "plain", .74),
        "bag_lilac": mat("BagLilac", "#b6a6c9", "plain", .70),
        "cabin_dark": mat("CabinDark", "#1f2328", "plain", .78),
    }

    # =========================================================================
    # 1. DENSE CURBSIDE NON-MOTORIZED SCOOTER, MOPED & BIKE HUB (`x in [+4.8, +7.6]`)
    # Signature: "非机动车沿站口路缘密集停放，远处斜拉桥塔高出树冠"
    # =========================================================================
    scooter_bodies = ("car_white", "car_black", "car_navy", "car_burgundy", "car_grey", "car_silver")
    muff_keys = ("muff_white", "muff_rose", "muff_navy", "muff_grey", "muff_white", None)
    box_keys = ("car_white", "car_black", None, "bike_yellow", "car_silver", "bike_blue", None)
    bike_colors = ("bike_yellow", "bike_cyan", "bike_blue", "car_grey")

    # A staggered row inside the 4.32..7.30 m parking strip. Leave room between
    # stalls for the three people on the roadway side of the station fence.
    for i in range(61):
        y = 6.29 + .934*i + rng.uniform(-.028, .028)
        if 8.55 < y < 10.1 or 16.35 < y < 20.74:
            continue
        x = 6.04 + rng.uniform(-.085, .085)
        pose = root.child((x, y, 0.), (.42 if i % 4 != 3 else pi+.42) + rng.uniform(-.068, .068))
        if i%5 == 3:
            traffic.cycle(pose, fleet, mats[bike_colors[i//5 % 4]], basket=i%2 == 0)
        else:
            shade, storage = rng.choice(muff_keys), rng.choice(box_keys)
            _winter_scooter(pose, fleet, mats[rng.choice(scooter_bodies)], mats.get(shade), mats.get(storage))

    # A rose quilt near the CCTV post, with the two sidewalk bikes parked
    # lengthwise between the yellow kerb and tactile paving.
    _winter_scooter(root.child((6.83, .27, 0.), -1.43), fleet, mats["car_black"],
                    mats["muff_rose"], mats["car_black"])
    traffic.cycle(root.child((8.05, 3.24, .148), -pi/2), fleet, mats["car_grey"], basket=False)
    _winter_scooter(root.child((8.13, 1.32, .148), -1.48), fleet, mats["car_white"], mats["muff_white"])
    traffic.cycle(root.child((5.18, -3.65, 0.), pi/2), fleet, mats["car_grey"],
                  electric=True, rider=mats["muff_navy"])

    _coat(root.child((5.05, 9.27, 0.), -1.08), fleet, mats["cabin_dark"], fleet["ink"], 2, .209)
    _coat(root.child((6.68, 3.80, 0.), -1.43), fleet, mats["coat_white"], fleet["denim"],
          5, .079, mats["bike_cyan"], True)
    _coat(root.child((8.03, 5.71, .148), 1.51), fleet, mats["coat_mustard"], fleet["ink"],
          13, .173, mats["bag_lilac"], True)
    walkers = (
        (5.51, 17.32, 0., "coat_cream", .51),
        (6.57, 18.23, 0., "cabin_dark", -2.4),
        (6.73, 19.53, 0., "muff_navy", 1.48),
        (7.98, 25.51, .148, "coat_white", 1.56),
        (8.08, 31.5, .148, "muff_rose", -1.53),
        (8.05, 42., .148, "coat_cream", -1.47),
        (7.96, 43.2, .148, "cabin_dark", -1.58),
        (-8.65, 14.5, .148, "cabin_dark", -1.6),
        (-8.56, 22., .148, "muff_navy", 1.58),
        (-8.6, 36., .148, "coat_mustard", -1.57),
    )
    for i, (x, y, z, colour, angle) in enumerate(walkers, 3):
        _coat(root.child((x, y, z), angle), fleet, mats[colour], fleet["ink"],
              i, .084 + .029*(i%4), long=i%3==1)

    _tree(root.child((9.63, 7.42, .148)), rng, mats, 1.24, False)
    for y in (28.5,39.,49.5,60.5,72.,84.,96.5,109.5,123.,138.,154.):
        _tree(root.child((9.18, y, .148)), rng, mats,
              1.04 if y < 45 else rng.uniform(.84, .92), y < 50)
    for k in range(18):
        _tree(root.child((-7.89, -24.+10.8*k, .148)), rng, mats, rng.uniform(.95,1.09))

    for y, paint in ((-3.5,"car_white"), (5.5,"car_white"), (14.5,"car_silver"), (23.8,"car_white")):
        traffic.car(root.child((-5.85, y, 0.), pi/2), fleet, mats[paint], tall=y>20)
    _white_box_truck(root.child((8.91, 67.5, .148), -pi/2), fleet, mats["car_white"])
    for x, y, paint in ((-1.9,148.,"car_white"), (1.95,166.,"car_silver"), (-1.85,186.,"car_white")):
        traffic.car(root.child((x, y, 0.), pi/2 if x>0 else -pi/2), fleet, mats[paint], tall=y==148.)
