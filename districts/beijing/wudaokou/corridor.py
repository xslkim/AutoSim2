"""Wudaokou (A05) 5 signature foreground vehicles, crosswalk crowd, e-bikes & winter street trees.

EXTREME NEAR-BOUNDARY NORTH CLIP COMPLIANCE (origin = (-10769.6, 8993.2, 0.0)):
  - North tile edge Y_enu = 9000.0 is at y_local = +6.80m!
  - Every vertex in corridor.py stays strictly at y_local <= +6.30m (< +6.60m!).
"""
from math import pi
from random import Random

from beijing_assets import traffic
from beijing_assets.foliage import winter_street_tree


def build_corridor(ir, root):
    rng = Random(50103)

    def mat(name, color, kind="plain", rough=.66, metal=0., emit=0.):
        return ir.mat("WDK_C_" + name, color, kind=kind, rough=rough, metal=metal, emit=emit)

    fleet = traffic.palette(ir, "WDK_T_")
    mats = {
        "bark": mat("Bark", "#554c41", "plain", .90),
        "twig": mat("Twig", "#675d50", "plain", .86),
        "champagne": mat("Champagne", "#c4beb0", "paint", .27, .38),
        "pearl_silver": mat("PearlSilver", "#d6d9dd", "paint", .26, .32),
        "jet_black": mat("JetBlack", "#1e2126", "paint", .22, .32),
        "mpv_slate": mat("MpvSlate", "#3b5066", "paint", .28, .28),
        "car_red": mat("CarRed", "#9e2d28", "paint", .28, .22),
        "car_white": mat("CarWhite", "#e4e2dc", "paint", .29, .14),
        "taxi_gold": mat("TaxiGold", "#d6941c", "paint", .30, .20),
        "taxi_navy": mat("TaxiNavy", "#263650", "paint", .30, .24),
        "taxi_green": mat("TaxiGreen", "#1f4d3b", "paint", .30, .22),
        "cabin_dark": mat("CabinDark", "#21252a", "plain", .78),
        "bike_yellow": mat("BikeYellow", "#dca422", "paint", .34, .15),
        "bike_green": mat("BikeGreen", "#288a68", "paint", .35, .15),
        "bike_blue": mat("BikeBlue", "#2468ad", "paint", .35, .15),
        "coat_cream": mat("CoatCream", "#ded9cd", "plain", .72),
        "coat_yellow": mat("CoatYellow", "#cfa028", "plain", .72),
        "coat_slate": mat("CoatSlate", "#425263", "plain", .74),
    }

    # =========================================================================
    # 1. FIVE SIGNATURE FOREGROUND VEHICLES MATCHING WDK_01_axis COMPOSITION!
    # =========================================================================
    # (1) Left foreground westbound champagne-silver sedan across white median fence
    #     x = +5.3 exposes its side doors, rear wheel & C-pillar just like WDK_01_axis far-left!
    traffic.car(root.child((5.3, 5.13, 0.0), pi), fleet, mats["champagne"])
    # (2) Stop short of the approach line at x=12.14, with a clear view of the crossing.
    traffic.car(root.child((9.18, 1.50, 0.0), 0.0), fleet, mats["taxi_navy"], taxi_gold=mats["taxi_gold"])
    # (3-4) The outgoing pair have already cleared the far end of the zebra markings.
    traffic.car(root.child((32.4, -1.58, 0.0), 0.0), fleet, mats["mpv_slate"], tall=True)
    traffic.car(root.child((28.7, -4.72, 0.0), 0.0), fleet, mats["pearl_silver"])
    # (5) Right-foreground glossy jet-black executive sedan turning SE (-0.82 rad) toward Heqing Rd,
    #     revealing its sleek left profile, chrome window trim, 2 alloy wheels & 3/4 rear tail lights!
    traffic.car(root.child((15.0, -6.75, 0.0), -0.82), fleet, mats["jet_black"])

    # =========================================================================
    # 2. MIDGROUND INTERSECTION & UNDERPASS TRAFFIC
    # =========================================================================
    traffic.car(root.child((39.5, -1.52, 0.0), 0.0), fleet, mats["taxi_green"], taxi_gold=mats["taxi_gold"])
    traffic.car(root.child((46.8, 1.45, 0.0), 0.0), fleet, mats["taxi_navy"], taxi_gold=mats["taxi_gold"])
    # Crimson-red sedan turning SE across east side of intersection (WDK_01_axis right-center!)
    traffic.car(root.child((52.5, -5.60, 0.0), -0.44), fleet, mats["car_red"])
    # Queued traffic approaching & passing under Wudaokou Metro Bridge (strictly y <= +6.0m)
    traffic.car(root.child((57.5, 1.48, 0.0), 0.0), fleet, mats["car_white"])
    traffic.car(root.child((67.0, -1.58, 0.0), 0.0), fleet, mats["jet_black"], tall=True)
    traffic.car(root.child((78.5, 1.45, 0.0), 0.0), fleet, mats["pearl_silver"])
    traffic.car(root.child((92.0, -1.55, 0.0), 0.0), fleet, mats["car_white"])
    traffic.car(root.child((64.0, 4.85, 0.0), pi), fleet, mats["car_white"])
    traffic.car(root.child((118.0, -1.55, 0.0), 0.0), fleet, mats["champagne"])

    # =========================================================================
    # 3. CROSSWALK PEDESTRIANS, CYCLISTS & SIDEWALK E-BIKES (STRICTLY y <= +6.15m!)
    # =========================================================================
    # Busy north-half zebra crosswalk walkers & yellow-bike cyclist (WDK_01_axis left midground!)
    crosswalk_crowd = (
        (19.0, 3.85, -1.55, mats["coat_cream"], mats["cabin_dark"], 0.12),
        (20.1, 4.45, -1.50, mats["cabin_dark"], mats["cabin_dark"], 0.10),
        (20.9, 5.15, 1.55, mats["coat_cream"], mats["coat_slate"], 0.11),
        (21.8, 4.20, -1.60, mats["cabin_dark"], mats["cabin_dark"], 0.12),
        (22.6, 5.55, -1.52, mats["coat_slate"], mats["cabin_dark"], 0.10),
        (23.5, 4.85, 1.58, mats["coat_cream"], mats["cabin_dark"], 0.12),
        (24.3, 5.85, -1.48, mats["cabin_dark"], mats["coat_slate"], 0.09),
    )
    for index, (px, py, pyaw, cmat, tmat, st) in enumerate(crosswalk_crowd):
        traffic.pedestrian(root.child((px, py, 0.0), pyaw), fleet, cmat, tmat, index, st, winter=True)

    # Leave the first walker space to pass the cyclist's handlebar.
    cyc = root.child((18.03, 3.65, 0.0), -1.35)
    traffic.cycle(cyc, fleet, mats["bike_yellow"], rider=mats["coat_yellow"])

    # Two scooters taking different paths across the intersection.
    traffic.cycle(root.child((37.5, -5.80, 0.0), -0.95), fleet, mats["cabin_dark"],
                  electric=True, rider=mats["cabin_dark"])
    traffic.cycle(root.child((18.2, -10.35, 0.0), 0.12), fleet, mats["bike_green"],
                  electric=True, rider=mats["coat_yellow"])

    # The first walker stands on the rounded apron; the others use the east walk.
    pedestrians = (
        (14.35, -11.82, .155, .15, mats["cabin_dark"]),
        (49.8, -14.8, .15, 1.55, mats["cabin_dark"]),
        (54., -13.8, .15, .05, mats["coat_slate"]),
        (66.5, -13.6, .15, pi, mats["coat_cream"]),
    )
    for index, (px, py, z, yaw, coat) in enumerate(pedestrians, len(crosswalk_crowd)):
        traffic.pedestrian(root.child((px, py, z), yaw), fleet, coat, mats["cabin_dark"],
                           index, .08, winter=True)

    # Stand parked wheels clear of both the kerb and tree bases.
    for k in range(7):
        traffic.cycle(root.child((3.5 + k * 1.35, -12.36, .15), 1.45), fleet,
                      mats["cabin_dark" if k % 2 == 0 else "bike_blue"], electric=True)
    for k in range(10):
        electric = k % 3 != 0
        traffic.cycle(root.child((50.5 + k * 1.45, -12.36, .15), 1.48), fleet,
                      mats["cabin_dark" if electric else "bike_yellow"], electric=electric)

    # =========================================================================
    # 4. BARE WINTER STREET TREES (JAN 2023) ALONG U-CENTER, HEQING RD & SW CURBS
    # =========================================================================
    for tx in (51.5, 58.0, 64.5, 71.5, 78.5, 85.0):
        winter_street_tree(root.child((tx, -13.6, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(1.18, 1.38))
    for hy in (-21.0, -30.5, -41.0):
        winter_street_tree(root.child((50.2, hy, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(1.15, 1.32))
    for tx in (-42.0, -26.0, -12.0, 125.0, 142.0, 160.0):
        winter_street_tree(root.child((tx, -12.2, 0.15)), rng, mats["bark"], mats["twig"],
                            scale=rng.uniform(0.95, 1.12))
