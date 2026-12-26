"""Thirteen seconds on the plaza, turning toward the red entrance.

Continuous walk between the two established pedestrian flows, followed by
a gradual deceleration at the doors. Co-ordinates are in Rongjing metres.
"""

from math import atan2, cos, degrees, sin, tau

from .a1_r13_mall import _xy
from .roads_streetscape import RJ_BRG


def _blend(t, start, end):
    k = min(1., max(0., (t-start)/(end-start)))
    return k*k*(3.-2.*k)


def shopwalk_rows():
    s, r, dist = 56.45, 35.52, 0.
    rows = []
    for i in range(312):
        t = i/24.
        turn = _blend(t, 8.2, 12.4)
        if i:
            # Integrate body motion separately from the anticipatory head turn.
            mid = t-1./48.
            step = (1.324 - .834*_blend(mid, 11.35, 13.25))/24.
            direction = 1.397*_blend(mid, 8., 11.93)
            s += step*cos(direction)
            r += step*sin(direction)
            dist += step
        phase = tau*dist/1.387
        sway = .018*sin(phase)
        e, n = _xy(s-sway*turn, r+sway*(1.-turn))
        eye = 1.743+.013*sin(2.*phase-.8) + .002*sin(phase)
        # The walker looks up at the sign, then follows the inner service desk.
        target = 66.35 + 4.81*_blend(t, 1., 9.45)
        depth = 41.1 - 1.37*_blend(t, 1.4, 6.4) + 3.38*_blend(t, 7.7, 12.6)
        yaw = RJ_BRG + degrees(atan2(depth-r, target-s)) + .117*sin(phase-.4)
        pitch = (2.1 + 6.5*_blend(t, 1.4, 6.8) - 13.52*_blend(t, 7., 12.38)
                 + .092*sin(2.*phase))
        rows.append([i, round(e, 6), round(n, 6), round(eye, 6),
                     round(yaw, 6), round(pitch, 6)])
    return rows
