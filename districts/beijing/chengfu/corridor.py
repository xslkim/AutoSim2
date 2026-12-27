"""Spring foliage, shared bikes and traffic along the TusPark frontage."""
from math import pi
from random import Random

from beijing_assets import foliage, traffic


def build_corridor(ir, root):
    rng = Random(40409)

    def mat(name, color, kind="plain", rough=.68, metal=0., emit=0.):
        return ir.mat("CF_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    fleet = traffic.palette(ir, "CF_T_")
    mats = {
        "bark": mat("Bark", "#554d42", "plain", .90),
        "twig": mat("Twig", "#685e50", "plain", .86),
        # Tender April yellow-green Beijing spring leaf tones matching WDK_01_facade!
        "apr_a": mat("AprLeafA", "#688836", "leaf", .70),
        "apr_b": mat("AprLeafB", "#7fa044", "leaf", .69),
        "apr_c": mat("AprLeafC", "#93b052", "leaf", .71),
        "apr_d": mat("AprLeafD", "#52702a", "leaf", .73),
        "hedge_core": mat("HedgeCore", "#355a22", "leaf", .76),
        "hedge_mid": mat("HedgeMid", "#4a762c", "leaf", .73),
        "hedge_bright": mat("HedgeBright", "#669238", "leaf", .71),
        "bike_yellow": mat("BikeYellow", "#dca424", "paint", .35, .15),
        "bike_blue": mat("BikeBlue", "#2466ab", "paint", .35, .15),
        "bike_cyan": mat("BikeCyan", "#289294", "paint", .35, .15),
        "car_white": mat("CarWhite", "#e3e1da", "paint", .30, .14),
        "car_silver": mat("CarSilver", "#aeb3b9", "paint", .29, .38),
        "car_black": mat("CarBlack", "#272b31", "paint", .28, .28),
        "car_blue": mat("CarBlue", "#2e547e", "paint", .31, .24),
        "car_red": mat("CarRed", "#9e382e", "paint", .30, .20),
        "cabin_dark": mat("CabinDark", "#21252a", "plain", .78),
        "coat_cream": mat("CoatCream", "#dad4c6", "plain", .72),
        "coat_slate": mat("CoatSlate", "#425364", "plain", .74),
        "coat_coral": mat("CoatCoral", "#c8665a", "plain", .72),
    }
    april_leaves = (mats["apr_a"], mats["apr_b"], mats["apr_c"], mats["apr_d"])
    hedge_leaves = (mats["hedge_core"], mats["hedge_mid"], mats["hedge_bright"], mats["apr_b"])

    # Near hedge has a top fringe as well as two visible sides. Leave the
    # opposite hedge open at the foot of the entrance steps.
    for start, stop, y, width, h in ((-96.,136.,-.45,1.39,.69),
                                     (-64.,5.,14.55,.70,.54), (21.,136.,14.55,.70,.54)):
        root.box(((start+stop)/2, y, .15+h/2), (stop-start, width, h), mats["hedge_core"])
        left, right = max(start, -45.), min(stop, 75.)
        foliage.hedge_fringe(root.child((left, y, .15)), rng, mats["twig"], hedge_leaves,
                             right-left, width, h)
        if y < 0:
            foliage.hedge_fringe(root.child((35., y, .15), pi), rng, mats["twig"], hedge_leaves,
                                 60., width, h)

    # 3. Signature North Curb Row of 16 April Tender-Green Street Trees (y = +14.85, max y <= +19.5m!)
    north_tree_xs = (-62.0, -48.0, -34.0, -21.0, -14.5, -6.8,
                     5.4, 11.6, 17.8, 25.0, 32.8, 43.5, 56.0, 72.0, 90.0, 110.0)
    for tx in north_tree_xs:
        sc = rng.uniform(0.92, 1.08) if -18.0 <= tx <= 36.0 else rng.uniform(0.88, 1.12)
        foliage.summer_sophora(root.child((tx, 14.85, .153)), rng, mats["bark"], mats["twig"],
                        april_leaves, scale=sc, distant=not -22. < tx < 44.)

    # South curb street trees framing the Corridor view (leaving [-18, +26] clear behind Main & Offset)
    for tx in (-66.0, -48.0, -30.0, 30.0, 48.0, 68.0, 86.0, 108.0):
        foliage.summer_sophora(root.child((tx, -6.35, 0.15)), rng, mats["bark"], mats["twig"],
                        april_leaves, scale=rng.uniform(0.90, 1.08), distant=True)

    # 4. Parked E-Bikes & Shared Bicycles along North Bike/Sidewalk Zone (x in [+1.5, +17.5], WDK_01_facade!)
    bike_cols = (mats["bike_blue"], mats["bike_yellow"], mats["bike_cyan"], mats["cabin_dark"])
    # Keep both wheels inside the level 12.42..14.15 m strip. A commuter
    # approaches westbound beyond the last parked bicycle.
    for k in range(14):
        pose = root.child((.95 + k*1.34, 13.25, 0.), 1.12 + rng.uniform(-.09, .09))
        traffic.cycle(pose, fleet, bike_cols[k % 4], electric=k % 3 == 0, basket=k % 4 != 2)
    traffic.cycle(root.child((24.3, 13.25, 0.), pi), fleet, mats["bike_cyan"],
                  rider=mats["coat_slate"], summer=True)

    # 5. Grounded Pedestrians along North Sidewalk / TusPark Entrance Foot & South Sidewalk (Z = +0.15m)
    peds = (
        (-8.5, 16.4, 0.05, mats["coat_cream"], mats["cabin_dark"]),
        (6.8, 15.7, 1.45, mats["coat_slate"], mats["cabin_dark"]),
        (12.4, 15.6, 1.62, mats["coat_coral"], mats["cabin_dark"]),
        (13.3, 15.8, 1.50, fleet["cotton"], mats["coat_slate"]),
        (22.5, 16.5, 3.05, mats["cabin_dark"], mats["cabin_dark"]),
        (35.0, 16.3, -0.05, mats["coat_cream"], mats["coat_slate"]),
        (-24.0, -8.2, 0.0, mats["coat_slate"], mats["cabin_dark"]),
        (18.0, -8.5, pi, mats["coat_coral"], mats["cabin_dark"]),
    )
    for i, (px, py, pyaw, tmat, bmat) in enumerate(peds):
        traffic.pedestrian(root.child((px, py, .15), pyaw), fleet, tmat, bmat, i, .105 + .023*(i%4))

    # 6. East & West Background Vehicles (leaving foreground asphalt x in [-18, +38] open as in WDK_01_facade!)
    traffic.car(root.child((-28.5, 1.90, 0.0), 0.0), fleet, mats["car_white"])
    traffic.car(root.child((-44.0, 4.80, 0.0), 0.0), fleet, mats["car_silver"], tall=True)
    traffic.car(root.child((-30.0, 7.90, 0.0), pi), fleet, mats["car_black"])
    traffic.car(root.child((46.5, 1.90, 0.0), 0.0), fleet, mats["car_silver"])
    traffic.car(root.child((58.0, 7.90, 0.0), pi), fleet, mats["car_white"])
    traffic.car(root.child((74.0, 10.75, 0.0), pi), fleet, mats["car_blue"], tall=True)
    traffic.car(root.child((92.0, 4.80, 0.0), 0.0), fleet, mats["car_red"])
