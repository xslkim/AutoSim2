"""Lime-washed tall winter street trees, twin-arm lamps & IT commuter traffic (`shangdi-ten`)."""

from __future__ import annotations

import math
from random import Random

from beijing_assets.foliage import winter_street_tree
from beijing_assets.traffic import car, cycle, palette as traffic_palette, pedestrian
from street import ORIGIN, P10_0, YAW10


def _avenue_lamp_10th(scope, pole_mat: int, emit_mat: int, s_pos: float, v_pos: float) -> None:
    """Tall silver-grey Shangdi 10th St dual-height avenue streetlight (`SD_02_axis` right & left!)."""
    p = scope.child((s_pos, v_pos, 0.15))
    p.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 10.2), 0.115, pole_mat, 10, r2=0.068)
    reach = 2.10 if v_pos < 0 else -2.10
    p.cylinder((0.0, 0.0, 9.65), (0.0, reach, 10.45), 0.045, pole_mat, 8, r2=0.032)
    p.box((0.0, reach, 10.48), (0.24, 0.52, 0.09), pole_mat)
    p.box((0.0, reach, 10.42), (0.18, 0.42, 0.02), emit_mat)
    # Lower bike-lane arm
    p.cylinder((0.0, 0.0, 6.45), (0.0, -0.55 * reach, 6.95), 0.035, pole_mat, 8, r2=0.026)
    p.box((0.0, -0.58 * reach, 6.96), (0.18, 0.36, 0.07), pole_mat)


def build_env(ir, root) -> None:
    ox, oy, _ = ORIGIN
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)

    bark = ir.mat("SD10_E_Bark", "#5e564c", rough=0.88)
    twig = ir.mat("SD10_E_Twig", "#706659", rough=0.84)
    lime = ir.mat("SD10_E_LimeWhite", "#e3e2da", rough=0.82)
    yellow_band = ir.mat("SD10_E_BandYellow", "#d6a428", kind="paint", rough=0.58)
    soil = ir.mat("SD10_E_Soil", "#423a30", rough=0.93)
    galv = ir.mat("SD10_E_Galv", "#aeb4bc", kind="metal", rough=0.35, metal=0.68)
    lamp_emit = ir.mat("SD10_E_LampEmit", "#f7efd8", rough=0.25, emit=0.75)

    # 1. Tall Upright Lime-Washed Winter Poplars / Ash Street Trees (`SD_02_axis` & `SD_02_facade`!)
    # North sidewalk row (`v = +12.1`, paused across crosswalk & parking throat `[53.0..60.0]` and `[64.0..75.5]`)
    north_s = [-72.0, -48.0, -24.0, 12.0, 26.0, 40.0, 51.8, 62.2, 78.5, 89.5, 101.0, 113.0, 125.0, 138.0, 152.0, 166.0, 198.0, 224.0, 252.0]
    for idx, st in enumerate(north_s):
        near = 38.0 <= st <= 115.0
        tsc = s10.child((st, 12.1, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.15, 1.15, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 1.00), (0.0, 0.0, 1.12), 0.19, yellow_band, 12)
        winter_street_tree(
            tsc,
            Random(63100 + idx),
            bark,
            twig,
            scale=1.14 if near else 1.02,
            fine_branches=near,
            trunk_sides=14 if near else 9,
            lime=lime,
        )

    # South sidewalk row (`v = -12.1`, prominent tall trees on right of `SD_02_axis`!)
    south_s = [-72.0, -48.0, -24.0, 14.0, 28.0, 42.0, 66.5, 77.5, 88.5, 100.0, 112.0, 134.0, 148.0, 164.0, 192.0, 220.0, 248.0]
    for idx, st in enumerate(south_s):
        near = 40.0 <= st <= 115.0
        tsc = s10.child((st, -12.1, 0.15))
        tsc.box((0.0, 0.0, 0.015), (1.15, 1.15, 0.03), soil)
        tsc.cylinder((0.0, 0.0, 1.00), (0.0, 0.0, 1.12), 0.19, yellow_band, 12)
        winter_street_tree(
            tsc,
            Random(63200 + idx),
            bark,
            twig,
            scale=1.16 if near else 1.02,
            fine_branches=near,
            trunk_sides=14 if near else 9,
            lime=lime,
        )

    # 2. Avenue Streetlamps & Crosswalk CCTV Mast (`SD_02_facade` left of parking gate `s = 62.8, v = 12.6`!)
    for sl in (-56.0, -10.0, 32.0, 74.5, 116.0, 158.0, 204.0):
        _avenue_lamp_10th(s10, galv, lamp_emit, sl, -11.6)
        _avenue_lamp_10th(s10, galv, lamp_emit, sl + 11.0, 11.6)

    cctv = s10.child((62.8, 12.5, 0.15))
    cctv.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 5.4), 0.085, galv, 10)
    cctv.box((0.0, -0.10, 3.2), (0.42, 0.12, 0.58), lime)


def build_traffic(ir, root) -> None:
    """Grounded SUVs at plaza exit, parked e-bikes at crosswalk, bike-lane courier & parking fleet (`SD_02_*`!)."""
    ox, oy, _ = ORIGIN
    s10 = root.child((P10_0[0] - ox, P10_0[1] - oy, 0.0), YAW10)
    tm = traffic_palette(ir, prefix="SD10_T_")

    # 1. Exact `SD_02_facade` & `SD_detail_03` Foreground Vehicles at Huihuang Plaza Parking Exit (`s = 66..74`):
    #    - Black Mercedes SUV (`charcoal_car`, `tall=True`) emerging SSE out of parking throat (`s = 66.8, v = 12.2`)!
    #    - Metallic-grey crossover (`slate`, `tall=True`) turning WSW onto westbound bike/motor edge (`s = 69.8, v = 7.4`)!
    car(s10.child((66.8, 12.4, 0.10), -math.pi * 0.42), tm, tm["charcoal_car"], tall=True)
    car(s10.child((69.8, 7.4, 0.0), -math.pi * 0.86), tm, tm["slate"], tall=True)

    # 2. Cluster of Parked E-Bikes & Winter IT Commuters at North End of Zebra Crosswalk (`s = 55..63, v = 10.6..13.5`, `SD_02_facade` left!)
    for es, ev, eyaw, ecol in (
        (56.2, 10.9, 0.25, "charcoal_car"),
        (57.8, 10.8, 0.15, "ink"),
        (59.5, 11.1, -0.35, "blue"),
        (61.4, 10.9, -0.85, "charcoal_car"),
        (76.2, 9.6, 0.10, "charcoal_car"),
    ):
        cycle(s10.child((es, ev, 0.15 if ev > 10.4 else 0.0), eyaw), tm, tm[ecol], electric=True, rider=None)

    pedestrian(s10.child((58.4, 12.8, 0.15), -0.4), tm, tm["ink"], tm["ink"], index=0, winter=True)
    pedestrian(s10.child((59.6, 12.6, 0.15), 2.4), tm, tm["ink"], tm["denim"], index=2, winter=True)
    pedestrian(s10.child((57.1, 13.1, 0.15), -1.1), tm, tm["clay"], tm["ink"], index=4, winter=True)

    # 3. Yellow-Jacket Delivery Rider on E-Bike in Eastbound Bike Lane (`s = 83.5, v = -8.2`, `SD_02_axis` center-right!)
    cycle(s10.child((83.5, -8.2, 0.0), 0.0), tm, tm["charcoal_car"], electric=True, rider=tm["sun"], summer=False)

    # 4. Forecourt Surface Parking Lot Sedans (`v = 20.5..26.5`, `SD_02_axis` left & `SD_02_facade` right!)
    for ps, pv, pyaw, pcol, ptall in (
        (79.6, 20.5, -math.pi * 0.5, "charcoal_car", True),
        (84.8, 20.5, -math.pi * 0.5, "red", False),
        (90.0, 20.5, -math.pi * 0.5, "charcoal_car", False),
        (95.2, 20.5, -math.pi * 0.5, "pearl", True),
        (105.6, 20.5, -math.pi * 0.5, "silver_warm", False),
        (116.0, 20.5, -math.pi * 0.5, "charcoal_car", True),
    ):
        car(s10.child((ps, pv, 0.135), pyaw), tm, tm[pcol], tall=ptall)

    # 5. Distant Shangdi 10th St Eastbound & Westbound Commuter Cars (`SD_02_axis` horizon!)
    car(s10.child((124.0, -1.8, 0.0), 0.0), tm, tm["pearl"], tall=False)
    car(s10.child((156.0, -5.2, 0.0), 0.0), tm, tm["charcoal_car"], tall=True)
    car(s10.child((138.0, 1.8, 0.0), math.pi), tm, tm["silver_warm"], tall=False)
    car(s10.child((172.0, 5.2, 0.0), math.pi), tm, tm["bone"], tall=True)
