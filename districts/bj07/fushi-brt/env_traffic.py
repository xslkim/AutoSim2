"""Winter street trees on both north & opposite south sidewalks, signal gantry & grounded traffic (`fushi-brt`, BJ07)."""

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
    cos_eb = math.cos(math.radians(24.53))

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

    # 1. North Winter Deciduous Trees & Conifers behind Overpass Ramp (`W21_axis` left!)
    for idx, wx_t in enumerate((-18135.0, -18112.0, -18088.0, -18065.0, -18042.0)):
        wy_t = y_interp(WB_GROUND_PTS, wx_t) + 8.5 / cos_wb
        near = -18075.0 <= wx_t <= -18035.0
        winter_street_tree(
            root.child((wx_t - ox, wy_t - oy, 0.15)),
            Random(64100 + idx),
            bark,
            twig,
            scale=1.04 if near else 0.94,
            fine_branches=near,
            trunk_sides=12 if near else 9,
        )

    for idx, (px, py) in enumerate(((-18068.0, 1670.5), (-18058.0, 1667.5), (-18036.0, 1662.0))):
        evergreen_cypress(root.child((px - ox, py - oy, 0.15)), Random(64200 + idx), bark, pine_mats, height=7.6, radius=1.6)

    # 1b. Opposite-Side (South) Red-Brick Sidewalk Winter Tree Row framing the new South Podiums (`W21_axis` right!)
    for idx, wx_st in enumerate((-18155.0, -18130.0, -18105.0, -18080.0, -18056.0, -18036.0)):
        wy_st = y_interp(EB_GROUND_PTS, wx_st) - 10.2 / cos_eb
        winter_street_tree(
            root.child((wx_st - ox, wy_st - oy, 0.15)),
            Random(64300 + idx),
            bark,
            twig,
            scale=0.98,
            fine_branches=(-18085.0 <= wx_st <= -18035.0),
            trunk_sides=10,
        )

    # 2. Signal Gantry Pole on North Curb east of the `-18024.5` side-street mouth (`X = -18015.5`, clear of throat!)
    _signal_gantry(root, galv, dark, red_sig, -18015.5, y_interp(WB_GROUND_PTS, -18015.5) + 1.8 / cos_wb, math.radians(-24.66))


def build_traffic(ir, root) -> None:
    """Grounded (`Z = 0.000 m`) westbound stream, blue city bus at `-18024.5` mouth, eastbound cars & cyclists."""
    ox, oy, _ = ORIGIN
    cos_wb = math.cos(math.radians(24.66))
    cos_eb = math.cos(math.radians(24.53))
    tm = traffic_palette(ir, prefix="FSB_T_")

    wb_yaw = math.radians(155.34)
    eb_yaw = math.radians(-24.53)

    # 1. Oncoming Westbound Stream on `Z = 0.00 m` Auxiliary Asphalt (clear of `X = -18025.5..-18019.5` crosswalk!)
    wb_fleet = (
        (-18049.5, -8.95, "pearl", False, None),          # White Honda Fit!
        (-18052.2, -12.65, "charcoal_car", False, None),  # Black right-foreground sedan!
        (-18037.5, -9.05, "blue", False, tm["sun"]),      # Beijing two-tone taxi!
        (-18032.0, -12.55, "charcoal_car", True, None),
        (-18015.0, -8.95, "pearl", True, None),           # Queued cleanly behind stop line `X = -18018.8`!
        (-18014.2, -12.60, "slate", False, None),
        (-18007.5, -5.55, "charcoal_car", True, None),
    )
    for wx_c, v_off, col_k, is_tall, taxi_g in wb_fleet:
        wy_c = y_interp(WB_GROUND_PTS, wx_c) + v_off / cos_wb
        car(root.child((wx_c - ox, wy_c - oy, 0.0), wb_yaw), tm, tm[col_k], tall=is_tall, taxi_gold=taxi_g)

    # 2. Blue-and-White City Bus emerging cleanly from the `-18024.5` North Side-Street Mouth (`Z = 0.00 m`)!
    bus(root.child((-18024.2 - ox, 1663.2 - oy, 0.0), math.radians(-20.0)), tm, tm["blue"], tm["bone"], tm["blue"], length=10.8)

    # 3. Eastbound Cars on South Ground Carriageway (`Z = 0.00 m`, clear of transverse crosswalk!)
    for wx_e, v_e, col_e in ((-18036.0, -1.8, "silver_warm"), (-18054.0, 1.6, "pearl"), (-18011.0, -1.6, "charcoal_car")):
        wy_e = y_interp(EB_GROUND_PTS, wx_e) + v_e / cos_eb
        car(root.child((wx_e - ox, wy_e - oy, 0.0), eb_yaw), tm, tm[col_e], tall=False)

    # 4. Bike-Lane E-Bike Rider & Sidewalk Pedestrians
    cycle(root.child((-18034.0 - ox, y_interp(WB_GROUND_PTS, -18034.0) - 1.6 / cos_wb - oy, 0.0), wb_yaw),
          tm, tm["charcoal_car"], electric=True, rider=tm["ink"], summer=False)
    pedestrian(root.child((-18040.0 - ox, y_interp(WB_GROUND_PTS, -18040.0) + 2.4 / cos_wb - oy, 0.15), wb_yaw),
               tm, tm["clay"], tm["denim"], index=1, winter=True)
    pedestrian(root.child((-18046.0 - ox, y_interp(EB_GROUND_PTS, -18046.0) - 9.0 / cos_eb - oy, 0.15), eb_yaw),
               tm, tm["ink"], tm["denim"], index=3, winter=True)
