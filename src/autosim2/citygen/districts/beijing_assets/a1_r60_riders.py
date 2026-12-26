"""Original street-distance winter silhouettes for the six Yizhuang cars.

All vertices are local to the moving train. A common opaque palette keeps
the whole load in nine sections, without character actors or extra lights.
"""
from math import atan2, cos, pi, radians, sin, tau
from random import Random

import numpy as np

_INK, _NAVY, _SAGE, _RUST, _CAMEL, _TEAL, _LIGHT, _TAN, _LINEN = (
    "r60_rider_"+s for s in ("ink", "navy", "sage", "wine", "camel", "teal",
                              "warm", "tan", "linen"))
_COLORS = {
    _INK: (.026, .022, .023), _NAVY: (.043, .064, .105),
    _SAGE: (.129, .158, .121), _RUST: (.278, .068, .063),
    _CAMEL: (.446, .281, .165), _TEAL: (.052, .158, .183),
    _LIGHT: (.604, .353, .238), _TAN: (.418, .221, .144),
    _LINEN: (.64, .621, .54),
}


def _shell(mb, frame, mat, rings, base=True):
    """Join sections wound CCW looking back at the first ring."""
    pts = [[frame(*p) for p in row] for row in rings]
    n = len(pts[0])
    for lo, hi in zip(pts, pts[1:]):
        for i in range(n):
            mb.add_quad(lo[i-1], lo[i], hi[i], hi[i-1], mat)
    for i in range(1, n-1):
        if base:
            mb.add_triangle(pts[0][0], pts[0][i+1], pts[0][i], mat)
        mb.add_triangle(pts[-1][0], pts[-1][i], pts[-1][i+1], mat)


def _shape(mb, frame, mat, levels, n=8):
    angles = [i*tau/n for i in range(n)]
    _shell(mb, frame, mat, [[(x+rx*cos(t), y+ry*sin(t), z) for t in angles]
                             for x, y, z, rx, ry in levels])


def _bent(mb, frame, mat, path, n=6):
    """Sleeve or trouser leg swept around a bent elbow or knee."""
    p = np.asarray([a[:3] for a in path])
    unit = np.diff(p, axis=0)
    unit /= np.linalg.norm(unit, axis=1)[:, None]
    ref = np.array([0., 1., 0.])
    rings = []
    for j, (x, radius) in enumerate(zip(p, (a[3] for a in path))):
        d = unit[max(j-1, 0)]+unit[min(j, len(unit)-1)]
        d /= np.linalg.norm(d)
        ref = ref-d*(ref@d)
        ref /= np.linalg.norm(ref)
        up = np.cross(d, ref)
        rings.append([x+radius*(ref*cos(tau*i/n)+up*sin(tau*i/n)) for i in range(n)])
    _shell(mb, frame, mat, rings)


def _head(mb, body, pivot, yaw, pitch, skin, style, accent):
    ca, sa, cp, sp = cos(yaw), sin(yaw), cos(pitch), sin(pitch)

    def face(x, y, z):
        f = x*cp+z*sp
        return body(pivot[0]+ca*f-sa*y, pivot[1]+sa*f+ca*y, pivot[2]+cp*z-sp*x)

    _shape(mb, face, skin, ((.039, 0., .008, .039, .042),
        (.008, 0., .054, .083, .071), (0., 0., .126, .093, .081),
        (-.004, 0., .178, .083, .075), (-.011, 0., .202, .061, .059)), 10)
    # Sloping nape and temple. The fringe moves up towards the forehead.
    n = 10
    crown = []
    for layer, (x, rx, ry, z) in enumerate(((-.019, .112, .087, .094),
            (-.012, .106, .093, .153), (-.016, .089, .083, .202),
            (-.022, .047, .043, .231))):
        ring = []
        for i in range(n):
            a = i*tau/n
            fringe = (.059*cos(a)+.005*sin(2*a)) if not layer else .026*cos(a) if layer == 1 else 0.
            ring.append((x+rx*cos(a), ry*sin(a), z+fringe))
        crown.append(ring)
    _shell(mb, face, _INK, crown, base=False)
    if style in (1, 2):
        # Short ponytail or bun.
        low = -.063 if style == 1 else .112
        _shape(mb, face, _INK, ((-.127, .012, low, .026, .024),
            (-.116, .009, .132 if style == 1 else .164, .048, .052),
            (-.117, 0., .165 if style == 1 else .204, .024, .026)), 6)
    elif style == 3:
        _shape(mb, face, accent, ((-.008, 0., .145, .118, .099),
            (-.009, 0., .176, .119, .1), (-.018, .005, .226, .09, .081),
            (-.03, .011, .249, .042, .038)), 9)
    elif style == 4:
        _shape(mb, face, _INK, ((-.061, .003, -.024, .072, .093),
            (-.045, .002, .099, .085, .094), (-.029, 0., .176, .078, .084)), 8)
    # Small projecting nose and dark brows, no emissive eyes.
    for hand in (-1, 1):
        mb.add_triangle(face(.087, 0., .068), face(.085, hand*.020, .076),
                        face(.109, 0., .079), skin, flip=hand > 0)
        mb.add_triangle(face(.109, 0., .079), face(.085, hand*.020, .076),
                        face(.092, 0., .118), skin, flip=hand < 0)
        mb.add_triangle(face(.092, hand*.012, .112), face(.078, hand*.048, .116),
                        face(.086, hand*.031, .106), _INK, flip=hand > 0)
    if style == 5:
        for hand in (-1, 1):
            mb.add_quad(face(.086, 0., .014), face(.049, hand*.064, .032),
                        face(.047, hand*.075, .087), face(.114, 0., .097), _LINEN,
                        flip=hand < 0)


def _rider(mb, rng, x, y, yaw, pole, index):
    """Positive X is forward on each passenger, positive Y their left."""
    c, s = cos(yaw), sin(yaw)

    def body(u, v, z):
        return (x+c*u-s*v, y+s*u+c*v, z)

    def loft(mat, levels, n=8):
        _shape(mb, body, mat, levels, n)

    seated = pole is None
    scale = rng.uniform(.916, 1.033)
    hip = 1.524 if seated else 1.008+.887*scale
    shoulder = hip+(.526 if seated else .54)*scale
    width = rng.uniform(.168, .201)*scale
    lean = rng.uniform(.006, .108) if seated else rng.uniform(-.043, .021)
    tilt = rng.uniform(-.031, .031)
    coat = rng.choice((_NAVY, _RUST, _TEAL, _INK, _CAMEL, _NAVY, _SAGE, _LINEN))
    accent = rng.choice([col for col in (_SAGE, _INK, _LINEN, _CAMEL, _RUST) if col != coat])
    skin = rng.choice((_LIGHT, _TAN, _LIGHT))
    pants = _NAVY if coat == _INK or index % 3 == 1 else _INK
    phone = index % 5 in (0, 3)
    bottom = 1.438 if seated else hip-rng.uniform(.096, .213)
    hem = width*.91 if seated else max(width, .207)
    loft(coat, ((.016, 0., bottom, .129 if seated else .163, hem),
        (.013, 0., bottom+.059, .153, hem+.005),
        (.47*lean, 0., hip+.215, .128, width*.89),
        (lean, tilt, shoulder-.099, .143, width*1.05),
        (lean, tilt, shoulder-.013, .107, width),
        (lean+.005, tilt, shoulder+.031, .067, .088)), 10)
    collar = accent if index % 3 else coat
    loft(collar, ((lean, tilt, shoulder-.047, .135, .139),
        (lean+.009, tilt, shoulder+.014, .138, .127),
        (lean+.018, tilt, shoulder+.068, .093, .087)), 8)
    look = rng.uniform(-.68, .64) if not phone else rng.uniform(-.2, .21)
    _head(mb, body, (lean+.039, tilt, shoulder+.031), look,
          radians(rng.uniform(16., 30.) if phone else rng.uniform(-6., 12.)),
          skin, rng.randrange(7), accent)

    grip = None
    if pole:
        dx, dy = pole[0]-x, pole[1]-y
        grip = (c*dx+s*dy, c*dy-s*dx, shoulder+rng.uniform(-.042, .104))
    raised = (1 if grip[1] > 0 else -1) if grip else (-1 if index % 2 else 1)
    for hand in (-1, 1):
        # Seat pan z=1.437. Keep the foot beneath the seated knee.
        foot = (.377+rng.uniform(-.074, .059)) if seated else hand*rng.uniform(-.165, .153)
        side = hand*rng.uniform(.092, .143)
        knee = .392 if seated else foot*.48+.031
        kz = 1.503 if seated else 1.008+.458*scale
        _bent(mb, body, pants, ((.015, hand*.082, hip+.012, .087),
            (knee, side, kz, .074), (foot, side, 1.073, .057)))
        loft(_INK, ((foot+.054, side, 1.009, .131, .062),
                    (foot+.067, side, 1.062, .128, .061),
                    (foot+.012, side, 1.108, .076, .056)), 6)
        sx, sy = lean, tilt+hand*width
        elbow = (sx+.041, sy+hand*.043, shoulder-.271)
        if grip is not None and hand == raised:
            elbow = (sx+.17+.049*sin(index), sy+hand*.068, shoulder-.188+.04*cos(index))
            wrist = (grip[0]-.048, grip[1]-.017*hand, grip[2]-.038)
            palm = (grip[0]-.011, grip[1]-.009*hand, grip[2])
        elif phone and hand != raised:
            elbow = (sx+.115, sy+hand*.021, shoulder-.231)
            wrist = (sx+.315, hand*.093, shoulder-.118)
            palm = (wrist[0]+.032, hand*.065, wrist[2]+.035)
            mb.add_box(*body(palm[0]+.019, palm[1], palm[2]-.033), .016, .077, .142,
                       _INK, bearing_deg=90.-yaw*180/pi, bottom=True)
        elif seated:
            reach = .268+.026*sin(1.7*index)
            spread = .049+.045*cos(index*.78)
            wrist = (reach, hand*(spread+.055), hip+.126)
            palm = (reach+.039, hand*spread, hip+.108)
        else:
            wrist = (sx+.109, hand*.207, shoulder-.478)
            palm = (sx+.12, hand*.2, shoulder-.519)
        _bent(mb, body, coat, ((sx, sy*.86, shoulder-.021, .061),
            (sx+.015, sy, shoulder-.088, .081), (*elbow, .069), (*wrist, .047)))
        u, v, z = palm
        loft(skin if index % 4 else _INK, ((u, v, z-.055, .022, .024),
              (u, v, z, .048, .039), (u, v, z+.052, .026, .023)), 6)


def _seating():
    """Place groups between the existing end partitions. Leave doors free."""
    rng = Random(60658)
    for car in range(6):
        centre = 18.6*(car-2.5)
        for j, window in enumerate((-4.29, 0., 4.29)):
            bay = 3*car+j
            base = centre+window
            side = rng.choice((-1, 1))
            post = rng.choice((-1, 1))
            kind = (bay*3+2*car) % 5
            if kind != 2:
                pole = (base+post*1.175, side*.72)
                x = base+post*rng.uniform(.755, .813)
                y = side*rng.uniform(.377, .46)
                yaw = atan2(pole[1]-y, pole[0]-x)-side*post*rng.uniform(.48, .62)
                yield x, y, yaw, pole
            if kind in (1, 2):
                yield base-post*.53, side*.992, -side*pi/2, None
            seats = (rng.choice((-.478, .021, .495)),) if kind in (1, 3) else (
                rng.uniform(-.582, -.42), rng.uniform(.399, .57))
            for dx in seats:
                yield base+dx, -side*.992, side*pi/2, None


def add_riders(mb, mats):
    """Append the complete load once, in local metres, returning headcount."""
    before = mb.triangle_count
    for key, rgb in _COLORS.items():
        mats[key] = dict(mats["portal_metal_dark"], base_color=list(rgb), metallic=.012,
                         roughness=.686, specular=.316, texture_id=None, normal_texture_id=None,
                         roughness_texture_id=None, emissive_color=[0., 0., 0.],
                         emissive_strength=0., opacity=1., translucent_glass=False)
    rng = Random(608157)
    count = 0
    for x, y, yaw, pole in _seating():
        _rider(mb, rng, x, y, yaw, pole, count)
        count += 1
    if not 35 <= count <= 55 or mb.triangle_count-before >= 45_000:
        raise ValueError("Metro rider load outside the street LOD budget")
    return count
