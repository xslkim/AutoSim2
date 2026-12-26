"""Hongda Middle Road from a fixed point above the last southbound sedan."""

from math import cos, radians, sin
from ...ue_scripts.a1_intervals import position


def foredrive_rows(scene):
    """Use the live stop-and-go curve. The shot ends just before standstill."""
    key = "R12_Queue_05"
    car = next(c for c in scene["r06_traffic"] if c["id"] == key)
    body = next(a for a in scene["props"] if a["id"] == key)
    if car["axis"] != "HD" or car["sign"] != 1 or car["plan"]["cut"] <= 10.:
        raise ValueError("Expected the rear southbound sedan on Hongda")
    rows = []
    for i in range(240):
        e, n, yaw, _ = position(car, i/24., body["position_en_m"])
        angle = body["bearing_deg"] + yaw
        # Survey height reproduces the slight view down onto the gardens.
        # Camera aims a little left as it passes the two showroom signs.
        a = radians(angle)
        pan = min(1., max(0., (i/24.-.8)/2.8), max(0., (8.-i/24.)/3.8))
        heading = angle - 13.6 * pan**2 * (3.-2.*pan)
        rows.append([i, round(e+.31*sin(a), 6), round(n+.31*cos(a), 6),
                     2.32, round(heading, 6), -2.64])
    return rows
