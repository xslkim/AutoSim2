"""Bagou Rd (WL_01 summer) & Wanliu Middle Rd (WL_02 winter) trees, bikes, cars & pedestrians.

Strictly complies with tile north bound y_local <= +59.5m (< +67.1m tile edge 7000.0)
and owns ONLY corridor.py. Uses organic folded pentagonal leaf sprays (zero cube foliage)
and open wire-spoked bicycle wheels.
"""
from math import pi, radians
from random import Random

from beijing_assets import traffic
from beijing_assets.foliage import (
    summer_sophora as _summer_sophora,
    winter_street_tree as _winter_street_tree,
    evergreen_cypress as _evergreen_cypress,
)


def build_corridor(ir, root):
    rng = Random(30616)

    def mat(name, color, kind="plain", rough=.66, metal=0., emit=0.):
        return ir.mat("WL_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    fleet = traffic.palette(ir, "WL_T_")
    mats = {
        "bark": mat("Bark", "#52483d", "plain", .90),
        "twig": mat("Twig", "#645a4d", "plain", .86),
        "sum_a": mat("SumLeafA", "#2a4e26", "leaf", .70),
        "sum_b": mat("SumLeafB", "#3c6830", "leaf", .69),
        "sum_c": mat("SumLeafC", "#4e7c38", "leaf", .71),
        "sum_d": mat("SumLeafD", "#608c42", "leaf", .72),
        "pine_a": mat("PineA", "#1c3422", "leaf", .74),
        "pine_b": mat("PineB", "#26442c", "leaf", .73),
        "pine_c": mat("PineC", "#162a1b", "leaf", .76),
        "bike_yellow": mat("BikeYellow", "#dfb024", "paint", .34, .15),
        "bike_blue": mat("BikeBlue", "#2268b0", "paint", .35, .15),
        "bike_red": mat("BikeRed", "#b8322b", "paint", .35, .15),
        "car_white": mat("CarWhite", "#e3e1da", "paint", .30, .14),
        "car_silver": mat("CarSilver", "#afb4ba", "paint", .29, .38),
        "car_black": mat("CarBlack", "#262a30", "paint", .28, .28),
        "car_red": mat("CarRed", "#a4382e", "paint", .30, .20),
        "car_blue": mat("CarBlue", "#345982", "paint", .31, .24),
        "cabin_dark": mat("CabinDark", "#21252a", "plain", .78),
        "shirt_coral": mat("ShirtCoral", "#cf7268", "plain", .72),
        "cream_coat": mat("CreamCoat", "#ddd8cc", "plain", .72),
        "shirt_teal": mat("ShirtTeal", "#3c7c86", "plain", .72),
    }
    summer_leaves = (mats["sum_a"], mats["sum_b"], mats["sum_c"], mats["sum_d"])
    pine_leaves = (mats["pine_a"], mats["pine_b"], mats["pine_c"])

    # =========================================================================
    # 1. ZONE 1 — BAGOU ROAD & BHG MALL PLAZA (WL_01 summer)
    # =========================================================================
    wl1 = root.child((0.0, 0.0, 0.0), radians(-2.43))

    # Top-left overhanging summer sophora tree at (u=+1.8, v=+8.6) + north curb tree row!
    _summer_sophora(wl1.child((1.8, 8.6, 0.15)), rng, mats["bark"], mats["twig"],
                    summer_leaves, scale=1.18, overhang_se=True)
    for idx, tu in enumerate((21.5, 29.8, 38.5, 48.0, 59.5, 74.0, 90.0, 108.0, 126.0)):
        _summer_sophora(wl1.child((tu, 7.9, 0.15)), rng, mats["bark"], mats["twig"],
                        summer_leaves, scale=rng.uniform(0.90, 1.12))
    # Distant south-curb, east-plaza & far-east intersection trees closing Bagou Rd horizon!
    for tu, tv, tsc in ((52.5, -18.5, 1.08), (58.5, -24.5, 1.15), (64.5, -31.0, 1.05),
                        (44.5, -33.0, 1.02), (62.0, -8.5, 0.96), (78.0, -8.5, 1.04),
                        (96.0, -8.5, 1.02), (114.0, -8.4, 1.06), (132.0, -8.2, 1.10),
                        (148.0, -8.45, 1.18), (150.0, 8.2, 1.16)):
        _summer_sophora(wl1.child((tu, tv, 0.16)), rng, mats["bark"], mats["twig"],
                        summer_leaves, scale=tsc)

    # Rack of parked bicycles, yellow shared bikes & e-bikes racked inside the white arched bike fence!
    bike_palette = (mats["cabin_dark"], mats["bike_yellow"], mats["bike_blue"],
                    fleet["alloy"], mats["bike_red"])
    for k in range(48):
        bu = -28.0 + k * 1.18
        if abs(bu - 5.5) < 1.3 or abs(bu - 31.5) < 1.3:
            continue
        bv = -8.65 + rng.uniform(-.26, .19)
        byaw = pi * .5 + rng.uniform(-.28, .28)
        electric = k % 6 == 1
        frame = mats["bike_red" if k % 12 == 1 else "cabin_dark"] if electric else bike_palette[k % 5]
        traffic.cycle(wl1.child((bu, bv, .15), byaw), fleet, frame,
                      electric=electric, basket=k % 3 != 0)

    # Leave the gutter and planter clear of tire contact patches.
    traffic.cycle(wl1.child((19.3, -6.55, 0.), .12), fleet, mats["bike_yellow"])
    for k in range(6):
        traffic.cycle(wl1.child((22.2 + k * 1.15, 9.95, .15), 1.35), fleet, mats["bike_blue"])

    # Coral shirt and sun hat on the southern cycle lane.
    cyc = wl1.child((-9.2, -5.65, 0.0), .08)
    traffic.cycle(cyc, fleet, mats["bike_yellow"], rider=mats["shirt_coral"], summer=True)

    # Bagou Rd traffic & bus-depot foreground black sedan (WL_01_axis left!)
    traffic.car(wl1.child((13.4, 9.08, 0.15), 0.14), fleet, mats["car_black"])
    traffic.car(wl1.child((31.5, -1.75, 0.0), 0.0), fleet, mats["car_white"])
    traffic.car(wl1.child((43.5, 1.85, 0.0), pi), fleet, mats["car_silver"])
    traffic.car(wl1.child((68.0, -1.80, 0.0), 0.0), fleet, mats["car_black"])

    # Parked surface-lot cars on far east edge of BHG Mall plaza (WL_01_facade far left & WL_01_axis right!)
    for idx, (px, py) in enumerate(((35.0, -39.5), (38.2, -39.5), (41.4, -39.5),
                                    (44.6, -39.5), (47.8, -39.5), (51.0, -31.5))):
        cmat = (mats["car_white"], mats["car_red"], mats["car_silver"],
                mats["car_black"], mats["car_blue"], mats["car_white"])[idx]
        traffic.car(root.child((px, py, 0.16), pi * 0.5), fleet, cmat, tall=(idx % 2 == 1))

    # Summer pedestrians on the plaza and near the new entrance line.
    plaza_peds = (
        (16.5, -24.0, -0.35, fleet["cotton"], mats["cabin_dark"]),
        (2.5, -36.5, 1.65, mats["cabin_dark"], mats["cabin_dark"]),
        (-11.2, -34.0, -1.45, mats["shirt_coral"], mats["cabin_dark"]),
        (-12.1, -34.4, -1.50, fleet["cotton"], fleet["denim"]),
        (-21.5, -42.0, 1.55, mats["shirt_teal"], mats["cabin_dark"]),
        (-34.0, -41.5, 0.25, fleet["cotton"], mats["cabin_dark"]),
        (-36.2, -42.2, 0.10, mats["cabin_dark"], mats["cabin_dark"]),
        (-43.5, -39.8, -1.20, mats["cream_coat"], mats["cabin_dark"]),
        (14.5, -16.4, 3.05, fleet["cotton"], mats["cabin_dark"]),
        (25.0, -28.0, 2.20, mats["shirt_teal"], mats["cream_coat"]),
        (9.8, -56.7, 1.1, mats["shirt_teal"], fleet["denim"]),
        (10.5, -57.0, 1.2, fleet["cotton"], mats["cabin_dark"]),
        (-31.4, -63.4, -1.5, mats["cabin_dark"], fleet["denim"]),
        (-33.1, -62.7, 1.5, mats["shirt_coral"], mats["cabin_dark"]),
        (-47.8, -57., .45, fleet["cotton"], fleet["denim"]),
    )
    for index, (px, py, pyaw, tmat, bmat) in enumerate(plaza_peds):
        traffic.pedestrian(root.child((px, py, .16), pyaw), fleet, tmat, bmat, index, .09 + .017 * (index % 4))

    # =========================================================================
    # 2. ZONE 2 — WANLIU MIDDLE ROAD (WL_02 winter)
    # =========================================================================
    wl2 = root.child((111.7, -358.5, 0.0), radians(-7.43))

    # Dense dark-green evergreen pine/cypress windbreak trees along East community edge (WL_02_facade!)
    for cy_y in (-20.0, -14.5, -9.0, -3.5, 2.0, 6.8, 25.5, 31.5, 37.5, 43.5, 50.0, 57.0, 64.0):
        _evergreen_cypress(wl2.child((16.1 + rng.uniform(-0.4, 0.5), cy_y, 0.15)),
                           rng, mats["bark"], pine_leaves,
                           height=rng.uniform(7.4, 10.6), radius=rng.uniform(1.45, 1.95))

    # Bare winter deciduous street trees along West (-11.3) & East (+12.4) sidewalks (WL_02_axis!)
    for wy in (21.5, 34.0, 48.0, 63.0, 79.0, 96.0, 114.0):
        _winter_street_tree(wl2.child((-11.35, wy, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(0.92, 1.15))
    for ey in (-3.0, 23.5, 38.5, 53.5, 69.5, 86.0, 104.0, 122.0):
        _winter_street_tree(wl2.child((12.45, ey, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(0.92, 1.15))

    # Dark scooter parked near the festive red spheres (+12.0, +8.3, WL_02_facade center!)
    traffic.cycle(wl2.child((12.12, 8.2, .15), -1.35), fleet, mats["cabin_dark"], electric=True)

    # Winter pedestrian in cream puffer jacket walking by East community gatehouse (WL_02_axis right!)
    traffic.pedestrian(wl2.child((12.65, 15.8, .15), -1.55), fleet, mats["cream_coat"],
                       mats["cream_coat"], 5, .114, winter=True)

    # Distant northbound & southbound winter traffic on Wanliu Middle Rd
    traffic.car(wl2.child((4.6, 74.0, 0.0), pi * 0.5), fleet, mats["car_white"])
    traffic.car(wl2.child((-2.2, 98.0, 0.0), -pi * 0.5), fleet, mats["car_black"])
    traffic.car(wl2.child((4.7, 118.0, 0.0), pi * 0.5), fleet, mats["car_silver"])
