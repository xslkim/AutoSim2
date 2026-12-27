"""Static avenue vehicles, 18m articulated bus, and sidewalk pedestrians for ZGC.

All coordinates are metres in the Zhongguancun Avenue local ENU frame:
  +X = East (left in south-facing Main view), -X = West (right in Main view),
  -Y = South (into distance), Z = 0.00 m carriageway, Z = +0.15 m sidewalk.
All local vehicle scopes face -Y (yaw=0.0 southbound, yaw=pi northbound).
"""

from math import pi

from beijing_assets.traffic import (
    _articulated_bus, _bus, _passenger, _saloon, cycle as shared_cycle, palette as _palette,
)


# 12m Beijing city buses: (x, y, yaw, lower_mat, waist_mat, crown_mat, length, led_digits)
# Northbound (yaw=pi, left side of Main) + Southbound (yaw=0.0, center/right of Main)
_BUSES = (
    # Northbound 12m buses (complementing 18m articulated bus at (+12.20, -34.5, pi))
    (15.65, -18.50, pi, "maroon", "bone", "maroon", 11.72, (109, 63, 111)),
    (15.55, -55.00, pi, "maroon", "bone", "maroon", 11.68, (79, 125, 91)),
    (12.15, -76.50, pi, "navy_bus", "sun", "bone", 11.82, (102, 111, 125)),
    # Southbound side-by-side yellow & blue/bone buses driving away in ZGC_02_axis
    (-1.75, -46.00, 0.0, "navy_bus", "sun", "bone", 11.76, (79, 91, 63)),
    (-5.25, -49.50, 0.0, "navy_bus", "sun", "sun", 11.64, (79, 109, 91)),
    # Southbound bus serving south end of west bus hub
    (-8.65, -68.50, 0.0, "navy_bus", "silver_warm", "bone", 11.78, (91, 63, 109)),
)

    # Passenger cars & crossovers: (x, y, yaw, paint_key, is_tall_suv)
_CARS = (
    # Northbound cars (left of median fence x=+3.5 in Main view)
    (6.40, -24.80, pi, "pearl", False),
    (8.75, -49.50, pi, "champagne", False),
    (5.35, -66.00, pi, "slate", True),
    (8.80, -94.00, pi, "bone", True),
    (12.25, -118.00, pi, "silver_warm", False),
    # Southbound mid/far cars (right of median fence x=+3.5 in Main view)
    (1.70, -71.00, 0.0, "pearl", False),
    (-1.75, -84.00, 0.0, "charcoal_car", True),
    (-5.25, -99.00, 0.0, "champagne", False),
    (-1.80, -128.00, 0.0, "bone", True),
    (1.75, -146.00, 0.0, "slate", False),
    # Haidian St & Dinghao DH3 intersection (`Ref_ZGC_02_facade`: local scope faces -Y!)
    # Eastbound oncoming cobalt-blue sedan on left of ZGC_02_facade (`yaw = +pi/2` faces +X East!)
    (-130.60, -69.20, pi * 0.5, "blue", False),
    # Parked dark & silver sedans along cross-street east curb (`ZGC_02_facade` center-right!)
    (-119.30, -52.20, -0.35, "charcoal_car", False),
    (-119.10, -45.40, 0.0, "silver_warm", False),
    (-186.00, -72.80, pi * 0.5, "pearl", True),
)

# Grounded sidewalk pedestrians & commuters at Z = +0.15 m:
# (x, y, yaw, scale, coat_key, has_umbrella)
_PEDESTRIANS = (
    # 4 pedestrians near west bridge piers (x in [-15.8, -11.9], y in [-11.0, +1.5])
    (-13.10, -4.80, 0.18, 0.96, "sky_shirt", True),
    (-15.30, 0.95, -0.10, 0.99, "olive", False),
    (-12.35, -9.60, 2.98, 1.01, "cotton", False),
    (-14.55, -7.20, 0.32, 0.95, "ink", False),
    # 10 commuters along west bus station (x in [-14.2, -12.0], y in [-59.0, -29.5])
    (-12.45, -30.20, 1.50, 0.98, "cotton", False),
    (-13.15, -33.40, 1.62, 0.94, "sage", False),
    (-12.30, -36.10, 0.38, 1.02, "sand", False),
    (-12.65, -39.10, 1.56, 0.99, "ink", False),
    (-13.25, -43.60, 1.40, 0.96, "clay", False),
    (-13.85, -46.85, 1.68, 1.01, "sky_shirt", False),
    (-12.35, -47.60, 1.52, 0.97, "cotton", False),
    (-13.10, -50.80, 1.18, 0.95, "blue", False),
    (-12.50, -55.40, 1.58, 1.03, "sage", False),
    (-13.20, -58.30, 1.88, 0.98, "sand", False),
    # 2 pedestrians on east sidewalk (x in [+20.9, +22.8], y in [-35.0, -22.0])
    (21.25, -24.40, -0.14, 1.00, "cotton", False),
    (21.60, -32.80, 2.88, 0.96, "clay", False),
)


def build_traffic(ir, root):
    """Append grounded static Beijing buses, articulated bus, cars, and commuters."""
    palette = _palette(ir)
    # Signature northbound 18m yellow & warm-silver articulated Beijing city bus
    _articulated_bus(root.child((12.20, -34.50, 0.0), pi), palette, (79, 109, 91))
    for x, y, angle, lower, waist, crown, length, display in _BUSES:
        _bus(
            root.child((x, y, 0.0), angle),
            palette,
            palette[lower],
            palette[waist],
            palette[crown],
            length,
            display,
        )
    for x, y, angle, paint, tall in _CARS:
        _saloon(root.child((x, y, 0.0), angle), palette, palette[paint], tall)
    for i, (x, y, angle, scale, coat, umb) in enumerate(_PEDESTRIANS):
        _passenger(root.child((x, y, 0.15), angle), palette, i, scale, palette[coat], umbrella=umb)

    # Pedestrian ascending upper west bridge stair (`ZGC_02_axis` upper-right!)
    _passenger(root.child((-16.50, 4.95, 5.02), pi), palette, 21, 0.99, palette["cotton"], umbrella=False)

    # Haidian St & Dinghao DH3 intersection winter pedestrians, delivery e-bikes & red courier cab
    for j, (hx, hy, hz, hyaw, ck) in enumerate((
        (-121.8, -59.4, 0.00, 1.45, "ink"),
        (-123.2, -58.8, 0.00, 1.55, "charcoal_car"),
        (-136.2, -62.5, 0.00, -0.25, "ink"),
        (-138.8, -61.8, 0.00, -1.40, "clay"),
        (-145.6, -60.6, 0.15, 1.60, "cotton"),
        (-133.2, -57.2, 0.15, 3.05, "ink"),
    )):
        _passenger(root.child((hx, hy, hz), hyaw), palette, 30 + j, 0.98, palette[ck], umbrella=False)

    # Rider on Haidian St west bike lane & parked e-bikes beside NE corner cabinet (`ZGC_02_facade`!)
    shared_cycle(root.child((-146.5, -67.2, 0.0), 0.0), palette, palette["charcoal_car"],
                 electric=True, rider=palette["sun"], summer=False)
    for mx, my, myaw, mp in (
        (-114.6, -61.2, -pi * 0.45, "pearl"),
        (-113.4, -60.8, -pi * 0.55, "charcoal_car"),
        (-114.2, -55.8, pi * 0.15, "ink"),
        (-115.0, -53.8, pi * 0.20, "blue"),
    ):
        shared_cycle(root.child((mx, my, 0.15), myaw), palette, palette[mp], electric=True)

    # Enclosed crimson-red 3-wheel courier cab parked at NE sidewalk edge (`ZGC_02_facade` bottom-right!)
    cab = root.child((-107.6, -60.8, 0.15), pi * 0.96)
    cab.box((0.0, 0.0, 0.44), (2.18, 1.04, 0.42), palette["maroon"])
    cab.box((-0.14, 0.0, 0.94), (1.54, 0.96, 0.58), palette["windshield"])
    cab.box((-0.12, 0.0, 1.26), (1.68, 1.02, 0.07), palette["maroon"])
    cab.box((-0.28, 0.0, 1.44), (0.86, 0.76, 0.30), palette["sand"])
    cab.cylinder((0.84, -0.05, 0.22), (0.84, 0.05, 0.22), 0.22, palette["rubber"], 14)
    for sv in (-0.46, 0.46):
        cab.cylinder((-0.74, sv - 0.05, 0.22), (-0.74, sv + 0.05, 0.22), 0.22, palette["rubber"], 14)
