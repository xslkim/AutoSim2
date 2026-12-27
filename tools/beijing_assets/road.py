"""Metric road surface details shared by the Beijing street packages."""
from math import cos, sin
from random import Random


def worn_tracks(scope, start, end, lanes, material, *, seed=1):
    """Paired, interrupted rubber-polish patches following the local X axis."""
    rng = Random(seed)
    for lane in lanes:
        x = start + rng.uniform(0., 4.)
        phase = rng.random() * 6.28
        while x < end - 2.:
            stop = min(end, x + rng.uniform(3.5, 15.))
            for side in (-1., 1.):
                if rng.random() < .16:
                    continue
                n = max(4, round((stop-x)/.95))
                width = rng.uniform(.085, .20)
                prev = None
                for i in range(n+1):
                    u = i / n
                    px = x + (stop-x)*u
                    y = lane + side*.735 + .09*cos(.25*px + phase) + .023*sin(.61*px)
                    w = width * min(1., 4*u+.035, 4*(1-u)+.035) * rng.uniform(.77, 1.14)
                    pair = (px, y-w, .0011), (px, y+w, .0011)
                    if prev:
                        scope.quad(prev[0], pair[0], pair[1], prev[1], material)
                    prev = pair
            x = stop + rng.uniform(.4, 5.2)
