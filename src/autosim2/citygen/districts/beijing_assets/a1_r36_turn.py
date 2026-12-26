"""Continuous on-board take. Follow the curb-lane SUV past both bridges."""
from .a1_r28_approach import smooth
from .roads_streetscape import RJ_BRG, _line_point
from ...ue_scripts import a1_intervals as clock

START, END = 0, 504
FOLLOW = "R06_Traffic_21"


def turn_rows(scene):
    car = next(c for c in scene["r06_traffic"] if c["id"] == FOLLOW)
    body = next(p for p in scene["props"] if p["id"] == FOLLOW)
    assert car["plan"]["cut"] > END/24 and "r36_curve" in car
    rows = []
    for f in range(END):
        t = f / 24.
        e, n, steer, _ = clock.position(car, t, body["position_en_m"])
        x, y = _line_point((e, n), RJ_BRG + steer, .864, .18)
        # Leave the bridge island on the left. Start looking across the
        # bicycle bays after the lift and return to the junction in one pan.
        yaw = (RJ_BRG + .22*steer + 9.7*smooth(t, 2., 6.4)
               + 39.*smooth(t, 7.35, 12.) + 48.*smooth(t, 11.45, 17.1)
               - 48.*smooth(t, 17.0, 21.2))
        pitch = (-1.67 + 1.15*smooth(t, 3.4, 6.6) - 2.1*smooth(t, 8.1, 10.)
                 + 7.5*smooth(t, 10., 15.6) - 5.7*smooth(t, 16.4, 20.9))
        rows.append([f, round(x,6), round(y,6), 2.43, round(yaw,6), round(pitch,6)])
    return rows
