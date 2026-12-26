"""R36. Station-side lane around the separate bridge island.

Pure Python for both the editor interpreter and the CPU scene checks. Chainage
is still R18 chainage so no car changes its stop-line time or its reset frame.
Only the rightmost positive-s motor lane uses this bend. Positive lateral is
to the right of the vehicle (positive UE yaw, clockwise from true north).
"""

import math


# The first and last intervals are eased shoulders. The full-width reach
# spans both the bridge pier and the long island beneath the street lamps.
# Both handoffs to R27 take place below s=38. The original parked, queued
# and free-flow start stations are all on straight tangents.
START, FULL, RETURN, END = 43.0, 67.0, 133.5, 150.0
LANE = 8.98
SHIFT = 1.22
RAIL = 10.42
RAIL_SHIFT = 1.34
PIER = 8.12


def _limits(car):
    # Earlier levels bend back before the stop line. Only the six cars
    # in the extended island scene carry a different pair of chainages.
    return car.get("r66_return", (RETURN, END)) if car else (RETURN, END)


def _profile(s, car=None):
    """Lateral offset, heading in radians and residual rolling distance."""
    begin, end = _limits(car)
    if s <= START or s >= end:
        return 0.0, 0.0, 0.0
    if FULL <= s <= begin:
        return SHIFT, 0.0, 0.0
    length = FULL - START if s < FULL else begin - end
    q = (s - (START if s < FULL else end)) / length
    blend = q**3 * (10.0 + q * (-15.0 + 6.0 * q))
    tangent = 30.0 * SHIFT / length * (q * (1.0 - q)) ** 2
    # Integral of half the squared slope. The small mean correction over
    # each shoulder keeps the original wheel phase exactly at both ends,
    # including the invisible pass-off to the southwest continuation.
    integral = 900.0 * q**5 * (0.2 + q * (-2.0 / 3.0 + q * (6.0 / 7.0 + q * (-0.5 + q / 9.0))))
    roll = 0.5 * SHIFT**2 / length * (integral - q * (10.0 / 7.0))
    return SHIFT * blend, math.atan(tangent), roll


def offset(s, car=None):
    return _profile(s, car)[0]


def ticks(car, last, elapsed):
    """Sample bends, their end tangents and the stop's acceleration ramps
    exactly at 24 fps. Keep R18's constant key immediately before teleport."""
    begin, end = _limits(car)
    speed = car["plan"]["speed"]
    clock = [elapsed(car, frame / 24.0) for frame in range(last + 1)]
    for frame, value in enumerate(clock):
        station = car["start_s"] + speed * value
        if (
            START - 0.5 < station < FULL + 0.5
            or begin - 0.5 < station < end + 0.5
            or (0 < frame < last and abs(clock[frame - 1] + clock[frame + 1] - 2.0 * value) > 1.0e-9)
        ):
            yield frame


def pose(car, step, initial, pivot, is_wheel):
    """Return ENU metres, relative yaw and the pitch clock in seconds.

    IR positions are already correct at t=0. Restore the linear origin before
    adding the current lateral shift. A wheel turns about the body centre and
    rolls slightly faster on the outside of a bend than on the inside.
    """
    ve, vn = car["velocity_en_mps"]
    speed = math.hypot(ve, vn)
    shift, angle, roll = _profile(car["start_s"] + speed * step, car)
    e0, n0 = car["r36_curve"]
    e = initial[0] + step * ve - e0 + shift * vn / speed
    n = initial[1] + step * vn - n0 - shift * ve / speed
    if is_wheel:
        x, y = initial[0] - pivot[0], initial[1] - pivot[1]
        c, s = math.cos(angle) - 1.0, math.sin(angle)
        e += c * x + s * y
        n += c * y - s * x
        lateral = (x * vn - y * ve) / speed
        step += (roll - angle * lateral) / speed
    return e, n, math.degrees(angle), step
