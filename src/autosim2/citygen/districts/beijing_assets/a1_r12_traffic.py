"""R12 vehicle layout in local road metres. No UE or clock dependencies."""
from __future__ import annotations

from .a1_r08_cars import AXLE, TRACK
from .a1_r10_hongda import ORIGIN
from .roads_streetscape import HD_BRG, _line_point


LOOP_SECONDS = 48.


def _lane(lo, distance):
    return lo, lo+distance, distance/LOOP_SECONDS


# Signed RJ offset -> (minimum s, maximum s, unsigned metres/second).
# The endpoints are staggered to keep both directions feeding the junction.
# Lengths lie between integer circumferences for the two tyre sizes. Round
# *turns per lap*, not wheel pitch per frame, for less than .19% correction.
LANES = {
     3.28: _lane(-109., 317.58),
     6.13: _lane(-30., 302.23),
     8.98: _lane(-33., 285.82),
    -3.28: _lane(-14., 317.58),
    -6.13: _lane(-111., 302.23),
    -8.98: _lane(-55., 285.82),
}


# Compatible with a1_r06_life.TRAFFIC. Indices 00–14 retain the models used
# by the parked-vehicle builders. The silver SUV at 06 anchors the Axle shot.
# There are no wraps during the 21 s camera takes, including the axial views.
TRAFFIC = (
    (-102.6, 3.28, "black", 0), (-80.3, 3.28, "silver", 1),
    (176.2, -6.13, "white", 1), (225.5, -3.28, "blue", 0),
    (19.3, 3.28, "black", 0), (84., -6.13, "white", 0),
    (106., 8.98, "silver", 1), (132.1, 6.13, "white", 0),
    (61.7, 3.28, "black", 1), (32.1, 8.98, "blue", 0),
    (32.7, -6.13, "silver", 0), (132.8, -3.28, "blue", 1),
    (127., -8.98, "silver", 0), (150., -3.28, "white", 0),
    (102.4, 6.13, "silver", 1),
    (-44.7, 3.28, "black", 0), (-14.6, 3.28, "white", 1),
    (-22., 6.13, "white", 0), (12.4, 6.13, "silver", 0),
    (39.2, 6.13, "black", 1), (60.7, 6.13, "silver", 0),
    (-26.4, 8.98, "black", 1), (11.5, 8.98, "white", 0),
    (47.3, 8.98, "silver", 1), (84.7, 8.98, "black", 0),
    (199.6, -3.28, "black", 0), (261.4, -3.28, "silver", 0),
    (294.7, -3.28, "white", 1),
    (61.7, -6.13, "white", 1), (118.9, -6.13, "black", 0),
    (147., -6.13, "silver", 0),
    (78., -8.98, "silver", 0), (102.8, -8.98, "white", 0),
    (149.3, -8.98, "black", 1), (191.3, -8.98, "white", 0),
    (217.9, -8.98, "blue", 1),
    (-63.6, 3.28, "white", 0), (277.5, -3.28, "black", 1),
)


def _wrap(s, r):
    lo, hi, speed = LANES[r]
    exit_s, enter_s = (hi, lo) if r > 0. else (lo, hi)
    return abs(exit_s-s)/speed, exit_s, enter_s


# One (time in seconds, outgoing s, incoming s) per actor, in TRAFFIC order.
# Interpolate up to the exit; the exit-to-entry jump must be a stepped key.
WRAPS = tuple(_wrap(s, r) for s, r, _, _ in TRAFFIC)


# Hongda t, right offset, source vehicle index. The positive-offset lanes
# face the red signal. Keep all six cars behind the stop bar at t=-19.6.
NORTH_QUEUE = (
    (-23.69, 1.88, 0), (-30.61, 1.74, 2), (-38.42, 1.96, 10),
    (-25.13, 5.43, 7), (-33.47, 5.65, 1), (-40.58, 5.51, 3),
)


def add_queue(scene):
    """Call after the traffic body and wheel assets have been registered."""
    props = scene["props"]
    props[:] = [p for p in props if not p["id"].startswith("R12_Queue_")]
    sources = {p["id"]: p for p in props}
    for index, (t, offset, model) in enumerate(NORTH_QUEUE):
        anchor = _line_point(ORIGIN, HD_BRG, t, offset)
        parent = sources[f"R06_Traffic_{model:02d}"]
        key = f"R12_Queue_{index:02d}"
        props.append(dict(parent, id=key, position_en_m=[*anchor, .015],
                          bearing_deg=HD_BRG, tags=["R12_Queue"]))
        for end, x in (("F", AXLE), ("B", -AXLE)):
            for side, y in (("L", -TRACK), ("R", TRACK)):
                wheel = sources[f"R08_Wheel_{model:02d}_{end}{side}"]
                radius = wheel["position_en_m"][2]-parent["position_en_m"][2]
                axle = _line_point(anchor, HD_BRG, x, y)
                props.append(dict(wheel, id=key+"_"+end+side, bearing_deg=HD_BRG,
                                  position_en_m=[*axle, .015+radius], tags=["R12_Queue"]))
