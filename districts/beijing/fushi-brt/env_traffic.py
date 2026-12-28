"""Winter street trees, traffic signal gantry, oncoming westbound cars & blue city bus (`fushi-brt`)."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.traffic import bus, car, cycle, palette as traffic_palette, pedestrian
from street import EB_GROUND_PTS, ORIGIN, WB_GROUND_PTS, y_interp


def _signal_gantry(root, galv: int, dark: int, red_emit: int, wx: float, wy: float, yaw: float) -> None:
    ox, oy, _ = ORIGIN
    sc = root.child((wx - ox, wy - oy, 0.15), yaw)
    sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.4), 0.13, galv, 10)
    sc.beam((0.0, 0.0, 6.1), (0.0, -8.2, 6.1), 0.15, 0.15, galv)
    for y_sig in (-3.2, -6.8):
        sc.box((-0.10, y_sig, 6.1), (0.16, 0.36, 0.92), dark)
        sc.cylinder((-0.19, y_sig, 6.36), (-0.22, y_sig, 6.36), 0.10, red_emit, 10)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    cos_wb = math.cos(math.radians(24.66))

    bark = ir.mat("FSB_E_Bark", "#5b5248", rough=0.88)
    twig = ir.mat("FSB_E_Twig", "#6e6457", rough=0.84)
    pine_mats = (
        ir.mat("FSB_E_Pine0", "#223324", kind="leaf", rough=0.82),
        ir.mat("FSB_E_Pine1", "#2e4330", kind="leaf", rough=0.79),
        ir.mat("FSB_E_Pine2", "#3b543c", kind="leaf", rough=0.76),
    )
    galv = ir.mat("FSB_E_Galv", "#aeb4bc", kind="metal", rough=0.35, metal=0.68)
    dark = ir.mat("FSB_E_Dark", "#25292e", rough=0.48)
    red_sig = ir.mat("FSB_E_RedSig", "#e62c22", rough=0.25, emit=1.1)

    # 1. Winter Deciduous Trees & Evergreen Conifers behind North Overpass Ramp (`W21_axis` left!)
    for idx, wx_t in enumerate((-18135.0, -18112.0, -18088.0, -18065.0, -18042.0, -18024.0)):
        wy_t = y_interp(WB_GROUND_PTS, wx_t) + 8.5 / cos_wb
        near = -18075.0 <= wx_t <= -18020.0
        winter_street_tree(
            root.child((wx_t - ox, wy_t - oy, 0.15)),
            Random(64100 + idx),
            bark,
            twig,
            scale=1.04 if near else 0.94,
            fine_branches=near,
            trunk_sides=12 if near else 9,
        )

    for idx, (px, py) in enumerate(((-18068.0, 1670.5), (-18058.0, 1667.5), (-18032.0, 1660.0))):
        evergreen_cypress(root.child((px - ox, py - oy, 0.15)), Random(64200 + idx), bark, pine_mats, height=7.6, radius=1.6)

    # 2. Signal Gantry Pole at North Intersection Mouth (`X = -18019.0`, `W21_axis` center-left!)
    _signal_gantry(root, galv, dark, red_sig, -18019.0, y_interp(WB_GROUND_PTS, -18019.0) + 1.8 / cos_wb, math.radians(-24.66))


def build_traffic(ir, root) -> None:
    """Place oncoming westbound vehicles (`W21_axis` white Honda Fit & black sedan!), blue city bus & cyclists."""
    ox, oy, _ = ORIGIN
    cos_wb = math.cos(math.radians(24.66))
    cos_eb = math.cos(math.radians(24.53))
    tm = traffic_palette(ir, prefix="FSB_T_")

    # Westbound heading 294.66 deg CW from North -> math yaw = 90 - 294.66 = -204.66 deg = +155.34 deg!
    wb_yaw = math.radians(155.34)
    eb_yaw = math.radians(-24.53)

    # 1. Signature Oncoming Westbound Stream in `W21_axis` (`(-18063.0, 1650.6)` looking 103.04 deg ESE!):
    #    - White hatchback (`pearl`, `tall=False`) in middle westbound lane at `X = -18049.5` (~15 m ahead!)
    #    - Black sedan (`charcoal_car`, `tall=False`) in inner westbound lane at `X = -18052.2` (right foreground!)
    #    - Taxi & dark SUVs queued behind along westbound lanes (`X = -18036..-18008`)!
    wb_fleet = (
        (-18049.5, -8.95, "pearl", False, None),          # White Honda Fit!
        (-18052.2, -12.65, "charcoal_car", False, None),  # Black right-foreground sedan!
        (-18037.5, -9.05, "blue", False, tm["sun"]),      # Beijing two-tone taxi behind white car!
        (-18031.0, -12.55, "charcoal_car", True, None),
        (-18022.5, -8.95, "pearl", True, None),
        (-18015.0, -12.60, "slate", False, None),
        (-18008.0, -5.55, "charcoal_car", True, None),
    )
    for wx_c, v_off, col_k, is_tall, taxi_g in wb_fleet:
        wy_c = y_interp(WB_GROUND_PTS, wx_c) + v_off / cos_wb
        car(root.child((wx_c - ox, wy_c - oy, 0.0), wb_yaw), tm, tm[col_k], tall=is_tall, taxi_gold=taxi_g)

    # 2. Blue-and-White City Bus emerging at the North Side-Street Mouth (`X = -18024, Y = 1666`, `W21_axis` mid-left!)
    bus(root.child((-18023.5 - ox, 1664.5 - oy, 0.0), math.radians(-16.0)), tm, tm["blue"], tm["bone"], tm["blue"], length=10.8)

    # 3. Eastbound Cars on South Ground Carriageway (`W21_axis` visible across under-bridge median on far right!)
    for wx_e, v_e, col_e in ((-18024.0, -1.8, "silver_warm"), (-18048.0, 1.6, "pearl")):
        wy_e = y_interp(EB_GROUND_PTS, wx_e) + v_e / cos_eb
        car(root.child((wx_e - ox, wy_e - oy, 0.0), eb_yaw), tm, tm[col_e], tall=False)

    # 4. Bike-Lane E-Bike Rider & Sidewalk Pedestrians (`W21_axis` mid-left!)
    cycle(root.child((-18028.0 - ox, y_interp(WB_GROUND_PTS, -18028.0) - 1.6 / cos_wb - oy, 0.0), wb_yaw),
          tm, tm["charcoal_car"], electric=True, rider=tm["ink"], summer=False)
    pedestrian(root.child((-18040.0 - ox, y_interp(WB_GROUND_PTS, -18040.0) + 2.4 / cos_wb - oy, 0.15), wb_yaw),
               tm, tm["clay"], tm["denim"], index=1, winter=True)
