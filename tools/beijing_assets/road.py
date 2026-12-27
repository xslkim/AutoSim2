"""Metric road surface details shared by the Beijing street packages."""
from math import cos, hypot, sin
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


def crack_seals(scope, runs, material, *, seed):
    """Irregular joined ribbons for asphalt seams. Keep paint above the sealant."""
    rng = Random(seed)
    for x, y, x1, y1 in runs:
        dx, dy = x1-x, y1-y
        length = hypot(dx, dy)
        if length < .06:
            continue
        nx, ny = -dy/length, dx/length
        prev = None
        count = max(3, round(length/.19))
        drift = 0.
        for i in range(count+1):
            drift = .75*drift + rng.uniform(-.033, .033)
            px, py = x+i*dx/count+nx*drift, y+i*dy/count+ny*drift
            r = rng.uniform(.007, .016) if 0 < i < count else .002
            pair = (px-nx*r, py-ny*r, .0024), (px+nx*r, py+ny*r, .0024)
            if prev:
                scope.quad(prev[0], pair[0], pair[1], prev[1], material)
            prev = pair


def iron_cover(scope, x, y, iron, inset):
    """Cast manhole cover with a double rim, diagonal tread and lifting sockets."""
    b = scope.child((x, y, 0), .72)
    b.cylinder((0, 0, .001), (0, 0, .006), .398, iron, 32)
    b.cylinder((0, 0, .006), (0, 0, .009), .371, inset, 32)
    b.cylinder((0, 0, .009), (0, 0, .011), .343, iron, 32)
    for i in range(-6, 7):
        for j in range(-6, 7):
            u, v = i*.05, j*.05
            if .105 < hypot(u, v) < .32:
                b.box((u, v, .012), (.031, .010, .002), inset, .785 if (i+j)%2 else -.785)
    b.cylinder((0, 0, .011), (0, 0, .014), .09, inset, 20)
    for k in (-1, 1):
        b.box((k*.254, 0, .014), (.033, .077, .003), iron)
