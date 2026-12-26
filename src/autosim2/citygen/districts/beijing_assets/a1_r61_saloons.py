"""Refine the shared steel pressings on the seven local R22 sedan meshes.

Work in the original vehicle frame. Preserve window glass, driver, fascia,
arches, wheel rigs, lights, actors and all material overrides. Only original
source triangles identified by their material and oriented corners are cut.
"""
from collections import Counter
from math import atan2, ceil, cos, degrees, exp, pi, radians, sin
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r22_traffic as fleet
from .a1_r13_mall import _retain
from .a1_r27_coach import _append
from .a1_r57_cabtrim import _join

_PREFIX = "R08_Car_Sedan_R12_"
_MODELS = {"Drive0": 0, "Drive1": 1, "Drive2": 2, "Cab_Drive1": 1,
           "Park": 0, "Park_1": 1, "Park_2": 2}
_GAPS = (-1.189, -.191, .927)


def _parting(t, k):
    return t-.028*sin(pi*k)+(.261*max(0., k-.26) if t < -1 else 0.)


class _Stamping(fleet._Car):
    """Replay the source stamping without lamps, trim or wheel openings."""

    def wells(self, d):
        pass

    def doors(self, d):
        for t in _GAPS:
            line = []
            for k, _ in self.pattern:
                x = _parting(t, k)
                z = self.deck(x)*(1-k)+self.bottom(x)*k
                if z < self.wheel_cut(x)-.001:
                    break
                line.append((x, d*(self.skin(x, z)+.003), z))
            fleet.old._line(self.b, fleet.PIANO, line, .0048, 4)


def _rails(car, direction):
    """The path shared by the old R22 tubes and the R57 pressed cap."""
    xs = []
    for (x, _), (u, _) in zip(car.rise, car.rise[1:]):
        xs.append(x)
        if u-x > .193:
            xs.append((x+u)*.5)
    return [car.roof_point(x, direction) for x in xs+[car.front]]


def _source(family, joined):
    shell = MeshBuilder()
    _Stamping(shell, family).shell()
    roof = MeshBuilder()
    car = fleet._Car(roof, family)
    screen = fleet._GLAZING[family][2]
    for d in (-1, 1):
        path = _rails(car, d)
        for p, q in zip(path, path[1:]):
            front = p[0] >= screen
            mat = fleet.PAINT if front or family != 1 else fleet.PIANO
            car.b.link(mat, p, q, .026 if front else .019, n=8)
    if joined:
        roof._faces_by_mat.setdefault(fleet.PIANO, [])
        _join(roof, car)
    # Only the leading rail, beginning at the windshield header. Leave
    # the two weatherstrips underneath and the original roof rail intact.
    keys = Counter()
    for obj in (shell, roof):
        pos = [None]+[f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in obj._verts]
        for key, faces in obj._faces_by_mat.items():
            if key not in (fleet.PAINT, fleet.GREY, fleet.PIANO):
                continue
            for face in faces:
                if obj is roof and min(obj._verts[i-1][0] for i, _, _ in face) < screen-.036:
                    continue
                keys[(key, *(pos[i] for i, _, _ in face))] += 1
    return keys

def _liner(mb, car, d):
    """Connect the R14 arch return to the R22 liner, with no tyre overlap.

    The two source curves have 22 and 27 spans. Advance one existing
    perimeter vertex at a time, including the short straight legs.
    """
    for xc in (-fleet.AXLE, fleet.AXLE):
        def curve(n, radial, depth):
            points = []
            for j in range(n+1):
                t = pi*j/n
                x, z = xc-radial*cos(t), car.r+radial*sin(t)
                points.append((x, d*(car.skin(x, z)+depth), z))
            for index in (0, -1):
                x, y, _ = points[index]
                if n == 27:
                    y = d*(car.skin(x, .191)+depth)
                if index:
                    points.append((x, y, .191))
                else:
                    points.insert(0, (x, y, .191))
            return points

        a = curve(22, car.arch-.009, .003)
        b = curve(27, car.arch-.019, -.011)
        i = j = 0
        while i < len(a)-1 or j < len(b)-1:
            if j == len(b)-1 or (i < len(a)-1 and i*27 <= j*22):
                p, q, r = a[i], a[i+1], b[j]
                i += 1
            else:
                p, q, r = a[i], b[j+1], b[j]
                j += 1
            mb.add_triangle(p, q, r, fleet.BLACK, flip=d < 0)


def _columns(car):
    # Keep the exact wheel and fascia landmarks. Refine only the large
    # spacing across the door skins and the centre of the bonnet.
    knots = {-2.36, -2.353, -2.337, -2.307, -2.263, -2.205, -2.14, -2.05, -1.977,
             car.rear, -.86, -.714, -.57, -.41, -.24, -.09, .13, .345, .54, .72,
             .86, car.front, 1.942, 2.02, 2.11, 2.185, 2.252, 2.298, 2.328, 2.344, 2.35}
    for centre in (-fleet.AXLE, fleet.AXLE):
        knots.update((centre-car.arch-.009, centre+car.arch+.009))
        knots.update(centre-car.arch*cos(pi*i/22) for i in range(23))
    knots = sorted(knots)
    out = []
    for x, y in zip(knots, knots[1:]):
        out.append(x)
        n = ceil((y-x)/.105)
        out.extend(x+(y-x)*i/n for i in range(1, n))
    return out+[knots[-1]]


def _profile(car):
    # Cubic interpolation of the original die stations, clamped at turns.
    k, y = np.asarray(car.pattern).T
    step = np.diff(k)
    slope = np.diff(y)/step
    tangent = np.zeros_like(y)
    tangent[0], tangent[-1] = 1.46*slope[0], slope[-1]
    for i, (a, b) in enumerate(zip(slope, slope[1:]), 1):
        if a*b > 0:
            tangent[i] = 2*a*b/(a+b)
    mid = (k[1:]+k[:-1])*.5
    # Only sample offsets are needed. The wheel opening is still cut at
    # the original chord endpoints, never stretched vertically.
    dy = (tangent[:-1]-tangent[1:])*step/8.
    return sorted([(z, 0.) for z in k]+[(mid[i], dy[i]) for i in (0, 1, 2, 6, 8, 9, 10, 13)])


def _point(car, x, k, correction=0.):
    z = car.deck(x)*(1-k)+car.bottom(x)*k
    low = car.wheel_cut(x)
    if z <= low+.0001:
        return (x, car.skin(x, low), low)
    return (x, car.skin(x, z)-correction, z)


def _ease(t):
    t = max(0., min(1., t))
    return t*t*(3.-2.*t)


def _bonnet(car, x, u):
    # A wide low power dome, eased out at the windscreen and nose seam.
    # Both boundary curves coincide with the original deck and R22 glass.
    s = abs(u)
    t = (x-car.front)/(2.35-car.front)
    fade = _ease(t/.31)*_ease((1.-t)/.32)
    shoulder = .672-.089*t
    dome = .0115*exp(-((s-shoulder)/.172)**2)*(1.-s*s)*fade
    w = car.width(x)-.106
    # Fold both lips into the 5 mm rebate rather than floating a pipe.
    step = .0026 if .796 <= s <= .804 else .00032 if .787 <= s <= .813 else 0.
    sink = step*_ease(t/.025)*_ease((1.-t)/.025)
    return (x, w*u, car.deck(x)+.048*(1.-s*s)+dome-sink)


def _door(mb, car, profile, t, d):
    # Slim hemmed edges meeting the lacquer, and one continuous dark reveal.
    rows = []
    previous = k0 = 0.
    for k, dy in profile:
        x = _parting(t, k)
        gap = car.deck(x)*(1-k)+car.bottom(x)*k-car.wheel_cut(x)
        if gap < -.001:
            # Terminate the rear return under the flare rather than in
            # mid-panel when a sampling station lies below the arch.
            if t >= -1. or previous <= .01:
                break
            k = k0+(k-k0)*(previous-.004)/(previous-gap)
            x, dy = _parting(t, k), 0.
        previous, k0 = gap, k
        row = []
        for shift, offset in ((-.007, -.0016), (-.0043, .0023), (-.0026, .0013),
                              (.0026, .0013), (.0043, .0023), (.007, -.0016)):
            a, y, z = _point(car, x+shift, k, dy)
            row.append((a, d*(y+offset), z))
        rows.append(row)
        if gap < .009:
            break
    for a, b in zip(rows, rows[1:]):
        for i in range(5):
            mb.add_quad(a[i], a[i+1], b[i+1], b[i],
                        fleet.PIANO if i == 2 else fleet.PAINT, flip=d < 0)


def _pillar(mb, car, d):
    # Form a flattened painted strip and recessed black gutter over the
    # existing frit. Positive u points outboard, v forward and upwards.
    screen = fleet._GLAZING[car.family][2]
    path = np.asarray([p for p in _rails(car, d) if p[0] >= screen])
    section = ((.024, -.026), (.028, -.012), (.028, .005), (.023, .017),
               (.012, .022), (-.006, .024), (-.026, .021), (-.033, .017),
               (-.035, .012), (-.042, .011), (-.047, .006), (-.046, -.005),
               (-.009, -.019), (.002, -.039), (.016, -.041))
    rings = []
    for i, p in enumerate(path):
        tangent = path[min(i+1, len(path)-1)]-path[max(0, i-1)]
        tangent[1] = 0.
        tangent /= np.linalg.norm(tangent)
        normal = np.array([-tangent[2], 0., tangent[0]])
        out = np.array([0., d, 0.])
        if i == 0:
            p = p-.008*tangent
        width = .811 if i == 0 else 1.+.085*i/(len(path)-1)
        rings.append([tuple(p+out*u*width+normal*v) for u, v in section])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            mat = fleet.PAINT if i < 8 else fleet.PIANO
            mb.add_quad(a[i-1], a[i], b[i], b[i-1], mat, flip=d < 0)
    for row, flip in ((rings[0], d > 0), (rings[-1], d < 0)):
        centre = tuple(np.mean(row, axis=0))
        for i in range(len(row)):
            mb.add_triangle(centre, row[i-1], row[i], fleet.PIANO, flip=flip)


def _surface(family):
    mb = MeshBuilder()
    car = fleet._Car(mb, family)
    cols = _columns(car)
    profile = _profile(car)
    rings = []
    for x in cols:
        low = car.wheel_cut(x)
        skirt = [(x, .64, .174), (x, .654, low-.013), (x, car.skin(x, low)-.036, low-.011)]
        rings.append(skirt+[_point(car, x, k, dy) for k, dy in reversed(profile)])
    for d in (-1, 1):
        mb.add_loft([[(x, y*d, z) for x, y, z in row] for row in rings],
                    fleet.PAINT, closed_v=False, flip=d < 0)
        for t in _GAPS:
            _door(mb, car, profile, t, d)
        _pillar(mb, car, d)
        _liner(mb, car, d)

    # Preserve the shallow rear deck and rounded fascia silhouette.
    rear = [[car.cap(x, j/10.) for j in range(10, -11, -1)] for x in cols if x <= car.rear]
    mb.add_loft(rear, fleet.PAINT, closed_v=False)
    half = (.111, .218, .322, .411, .486, .548, .603, .653, .699, .737,
            .768, .788, .796, .804, .812, .839, .881, .93, .967, 1.)
    us = (*reversed(half), 0., *(-u for u in half))
    front = [[_bonnet(car, x, u) for u in us] for x in cols if x >= car.front]
    bonnet_start = len(mb._faces_by_mat[fleet.PAINT])
    for p, q in zip(front, front[1:]):
        for j in range(len(us)-1):
            mat = fleet.PIANO if abs(abs((us[j]+us[j+1])/2)-.8) < .0001 else fleet.PAINT
            mb.add_quad(p[j], p[j+1], q[j+1], q[j], mat)
    apron_start = len(mb._faces_by_mat[fleet.PAINT])
    for sign, side, top in ((-1, rings[0], rear[0]), (1, rings[-1], front[-1])):
        edge = side[3:]+top[1:-1]+[(x, -y, z) for x, y, z in reversed(side[3:])]
        z0 = car.h-.374
        end = [[(x+sign*dx, y*f, z0+(z-z0)*g) for x, y, z in edge]
               for dx, f, g in ((0., 1., 1.), (.005, .982, .962), (.007, .943, .914))]
        mb.add_loft(end, fleet.PAINT, cap_end=True, flip=sign < 0)
    # A continuous cowl extrusion follows the exact lower windshield arc.
    sill = [car.roof_point(car.front, j/12.) for j in range(12, -13, -1)]
    mb.add_loft([[(x+dx, y, z+dz) for dx, dz in
                  ((-.008, -.006), (.014, -.005), (.012, .006), (.002, .012), (-.009, .007))]
                 for x, y, z in sill], fleet.PIANO, cap_start=True, cap_end=True)
    fleet._smooth(mb)
    fleet.share_smooth_vertices(mb)
    fleet._paint_uv(mb)
    # Unroll each lip before projecting the clear coat. The stock atlas
    # sends both sides of the narrow return to the same v coordinate.
    paint = mb._faces_by_mat[fleet.PAINT]
    for tri in paint[bonnet_start:apron_start]:
        for vi, ti, _ in tri:
            x, y, _ = mb._verts[vi-1]
            u, _ = mb._uvs[ti-1]
            s = y/(car.width(x)-.106)
            v = car.deck(x)+.048*(1.-s*s)+.22*max(0., .81-abs(y))
            mb._uvs[ti-1] = (u, v*.5)
    # The two return faces use distinct YZ charts. Their old mirrored
    # projection collapsed across the centre of each lower apron.
    for tri in paint[apron_start:]:
        for vi, ti, _ in tri:
            x, y, z = mb._verts[vi-1]
            mb._uvs[ti-1] = (.5+(.432+.083*y)*(1. if x > 0. else -1.), z*.5)
    return mb


def _camera(scene):
    ref = next(c for c in scene["cameras"] if c["id"] == "StationCut")
    car = next(a for a in scene["props"] if a["id"] == "R39_North_00")
    angle = radians(car["bearing_deg"])
    x, y = car["position_en_m"][:2]
    a = 2.82*sin(angle)+4.58*cos(angle)
    b = 2.82*cos(angle)-4.58*sin(angle)
    scene["cameras"].append(dict(ref, id="SaloonSide", focus_id=car["id"],
        position_en_m=[x+a, y+b, 0.], height_above_surface_m=1.34,
        bearing_deg=degrees(atan2(-a, -b)) % 360., pitch_deg=-5.56, hfov_deg=58.4,
        description="Bonnet, screen pillars, door returns and front arch at the silver saloon"))


def finish_saloons(scene, folder):
    """Use the live occupied, taxi and parked variants. Keep all bindings."""
    if scene.get("r61_saloons") or not scene.get("r57_cabtrim"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if any(c["id"] == "SaloonSide" for c in scene["cameras"]):
        raise ValueError("Duplicate SaloonSide camera")
    pieces = [_surface(i) for i in range(3)]
    results = {}
    for suffix, family in _MODELS.items():
        mid = _PREFIX+suffix
        spec = specs[mid]
        drop = _source(family, "Drive" in suffix)
        count = sum(drop.values())
        source = (root/spec["obj_path"]).read_text("utf8")
        pos = source.split("\nv ", 1)[1].split("\nvt ", 1)[0]
        before = np.fromstring(pos.replace("\nv ", " "), sep=" ").reshape(-1, 3)*.01
        body = MeshBuilder(mid)
        _retain(body, source, drop)
        if any(drop.values()):
            raise ValueError("Unrecognised R22 stamping on "+mid)
        _append(body, pieces[family])
        pts = np.asarray(body._verts)
        if (set(body.materials_used) != set(spec["materials"])
                or not np.array_equal([before.min(0), before.max(0)],
                                      [pts.min(0), pts.max(0)])):
            raise ValueError("Material binding or bounds changed on "+mid)
        body._faces_by_mat = {k: body._faces_by_mat[k] for k in spec["materials"]}
        path = f"meshes/{mid}_r61_saloon.obj"
        body.export_obj(root/path)
        spec.update(obj_path=path)
        if mid not in scene.setdefault("r61_meshes", []):
            scene["r61_meshes"].append(mid)
        results[mid] = dict(family=family, removed=count, added=pieces[family].triangle_count)
    scene["r61_saloons"] = results
    _camera(scene)
