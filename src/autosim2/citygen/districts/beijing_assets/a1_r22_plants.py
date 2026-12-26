"""Rongjing station's southwest pocket gardens, in Rongjing s/r metres.

P04a, P06, S01 and S04 show tight groups of winter evergreens behind the
lift, an open forecourt, and young deciduous trees behind the stair. Planting
profiles and garden boundaries are scenic estimates. No image inputs.
"""
from __future__ import annotations

from math import cos, hypot, pi, sin, tau
from pathlib import Path
from random import Random
from typing import NamedTuple

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _point
from .a1_r09_environment import share_smooth_vertices
from .a1_r09_trees import _shift, _wood
from .a1_r10_winter import _terminal
from .a1_r17_evergreen import _fan, _scrub, _tussock
from .a1_r21_street_trees import _fan as _twigs, _leaf
from .roads_streetscape import RJ_BRG


_ID = "R22_PocketGardens"
_STONE = "r22_garden_stone"
_FACE = "r22_garden_face"
_PINE = "r22_juniper"
_MOSS = "r22_boxwood"
_NET = "r22_cloth"
_BIND = "r17_binding"
_LOAM = "r21_grit"
_SOIL_Z = .315


class _Bed(NamedTuple):
    s: float
    r: float
    length: float
    width: float
    turn: bool
    chamfer: float

    def point(self, x, y, z):
        # Right-handed turn in plan, leaving the local s/r/up basis unchanged.
        a, b = (-y, x) if self.turn else (x, y)
        return (*_point(self.s+a, self.r+b), z)


# Keep the lengthwise passage at s=116.6..123.3 clear, including the
# diagonal approach and the fronts of the two existing cycle ranks. The
# nearest parking rectangles end at r=52.25 and resume at r=60.7.
_BEDS = (
    _Bed(82.96, 23.54, 5.57, 1.92, False, .51),
    _Bed(92.38, 23.63, 7.61, 2.13, False, .66),
    _Bed(99.86, 24.04, 3.73, 2.02, False, .67),
    _Bed(106.56, 34.21, 6.66, 3.28, True, 1.13),
    _Bed(107.21, 44.37, 8.56, 3.15, True, .81),
    _Bed(114.16, 56.61, 5.8, 2.28, True, .74),
    _Bed(126.32, 65.84, 6.27, 1.71, True, .49),
    _Bed(126.12, 73.1, 3.67, 1.79, True, .61),
)


def _rim(mb, bed):
    """Individual battered kerbstones around a clipped, slightly crowned bed."""
    a, b, c = .5*bed.length, .5*bed.width, bed.chamfer
    def perimeter(inset):
        h, w, trim = a-inset, b-inset, c-.586*inset
        return [(-h+trim, w), (h-trim, w), (h, w-trim), (h, -w+trim),
                (h-trim, -w), (-h+trim, -w), (-h, -w+trim), (-h, w-trim)]
    outside = perimeter(0.)
    soil = perimeter(.118)
    pt = bed.point
    rings = [perimeter(k) for k in (.008, .0, .011, .138, .149, .149)]
    levels = (.129, .354, .366, .366, .355, .294)
    for i, end in enumerate(outside):
        x, y = outside[i-1]
        run = hypot(end[0]-x, end[1]-y)
        count = max(1, round(run/.894))
        def pos(ring, t, elev):
            u, v = ring[i-1]
            X, Y = ring[i]
            return pt(u+(X-u)*t, v+(Y-v)*t, elev)
        # Recessed continuous mortar below the narrow joints.
        m = perimeter(.048)
        mb.add_quad(pos(m, 0., .14), pos(m, 1., .14),
                    pos(m, 1., .341), pos(m, 0., .341), _FACE)
        for j in range(count):
            left, right = j/count+.003/run, (j+1)/count-.003/run
            for k, mat in enumerate((_FACE, _STONE, _STONE, _STONE, _FACE)):
                mb.add_quad(pos(rings[k], left, levels[k]), pos(rings[k], right, levels[k]),
                            pos(rings[k+1], right, levels[k+1]),
                            pos(rings[k+1], left, levels[k+1]), mat, uv_scale_m=1.11)
            for t, flip in ((left, False), (right, True)):
                mb.add_quad(pos(rings[0], t, levels[0]), pos(rings[3], t, .129),
                            pos(rings[3], t, levels[3]), pos(rings[1], t, .354),
                            _FACE, flip=flip)
        mb.add_triangle(pt(0., 0., _SOIL_Z+.018), pt(*soil[i-1], _SOIL_Z),
                        pt(*soil[i], _SOIL_Z), _LOAM, uv_scale_m=1.47)


def _juniper(mb, rng, root, h, radius, tilt):
    """Multi-leader arborvitae with overlapping, upturned scale sprays."""
    u = rng.uniform
    phase = u(0., tau)
    def stem(t):
        return _shift(root, phase+.13*sin(7.*t), tilt*t*t, h*t)
    wood = (.0, .105, .229, .376, .53, .69, .803, .914)
    _wood(mb, [stem(t) for t in wood], [.021*h*(1.-.91*t) for t in wood],
          9, rng.random(), True)
    # A small number of competing leaders give a scalloped silhouette. The
    # interior has its own shaded, overlapping sprays instead of a solid cone.
    for j in range(5):
        yaw = phase+j*2.4+u(-.23, .23)
        tip = u(.54, .84)
        offset = radius*u(.28, .55)
        start = stem(.13)
        bend = _shift(stem(.335), yaw, .64*offset, 0.)
        head = _shift(stem(tip), yaw, offset, 0.)
        _wood(mb, [start, bend, head], [.045, .034, .006], 6, rng.random())
        for k in range(7):
            _fan(mb, rng, head, yaw+2.4*k, u(.68, 1.51), .138*h,
                 u(.24, .39)*radius, rng.choice((1, 3, 5)))
    n = round(43+radius*17.)
    for j in range(n):
        t = (j+u(.06, .94))/n
        az = phase+j*2.3999+u(-.33, .33)
        level = .125+t*.762
        reach = radius*(.85+.145*sin(t*pi)-.655*t**3)*u(.83, 1.05)
        reach *= 1.+.071*sin(4.*az+phase)
        p = stem(level)
        q = _shift(p, az+.16*sin(10*t), reach*.417, .016*h)
        end = _shift(p, az, reach*.79, h*u(.04, .105))
        _wood(mb, [p, q, end], [.029*(1.-.6*t), .012, .003], 4, rng.random())
        for k in range(3):
            _fan(mb, rng, q, az+2.39*k, u(.51, 1.21), reach*.59+.131,
                 reach*.54+.12, rng.choice((0, 2, 4)))
        for sign in (-1, 1):
            side = az+sign*u(.4, .99)
            fork = _shift(end, side, reach*.116, u(-.026, .076))
            _terminal(mb, end, fork, .007)
            size = .16+reach*u(.223, .403)
            for k in range(4):
                pitch = u(-.12, .33)+k*.398
                _fan(mb, rng, fork, side+u(-.89, .94), pitch, size,
                     size*u(.73, 1.01), rng.choice((0, 3, 4)) if k == 0 else rng.randrange(6))
    for j in range(14):
        _fan(mb, rng, stem(.914), phase+j*2.4, u(.67, 1.54), h*u(.074, .121),
             .237*radius, rng.choice((1, 3, 5)))


def _young_tree(mb, rng, root, height, lean):
    """Slender trunks and high, ascending forks on the stair return."""
    u = rng.uniform
    az = u(0., tau)
    def stem(t):
        return _shift(root, az+.314*sin(t*7.), lean*t+.052*sin(12*t), t*height)
    axis = [0., .019, .063, 1.08/height, .206, .314, .421, .534, .65, .782, .926]
    old = len(mb._faces_by_mat.get("r09_bark", []))
    _wood(mb, [stem(t) for t in axis], [.115*v for v in
          (1.37, 1.12, 1., .988, .963, .855, .729, .583, .429, .276, .085)],
          10, rng.random(), True)
    bark = mb._faces_by_mat["r09_bark"]
    mb._faces_by_mat.setdefault("r21_chalk", []).extend(bark[old+40:old+120])
    del bark[old+40:old+120]
    for j in range(14):
        t = .273+j*.043
        p = stem(t)
        a = az+j*2.4+u(-.41, .41)
        dx = u(.72, 1.39)*(1.-.58*(j/13)**2)
        dz = (1.-t)*height*u(.33, .679)
        q = _shift(p, a+.13, dx*.422, dz*.236)
        split = _shift(p, a-.09, dx*.752, dz*.549)
        end = _shift(p, a, dx, dz)
        _wood(mb, [p, q, split, end], [.045*(1.-t), .018, .012, .004], 5, rng.random())
        for k, start in enumerate((q, split, end, end)):
            yaw = a+(-1)**k*u(.32, 1.59)
            tip = _shift(start, yaw, u(.13, .37), u(.26, .76))
            _terminal(mb, start, tip, .0077)
            _twigs(mb, rng, tip, yaw, u(.76, 1.54), u(.47, .941))
    _twigs(mb, rng, stem(.926), az, 1.48, height*.106)


def _thicket(mb, rng, p, height):
    """Uneven reddish stems, above and between low evergreen clumps."""
    u = rng.uniform
    for i in range(rng.randint(7, 11)):
        az = i*2.39+u(-.18, .18)
        rise = height*u(.54, 1.08)
        w = u(.14, .42)
        q = _shift(p, az, w*.41, rise*.34)
        tip = _shift(p, az+.14, w, rise*.78)
        _wood(mb, [p, q, tip], [.015, .009, .003], 3, rng.random())
        _twigs(mb, rng, tip, az, u(.65, 1.46), rise*.47)
        if i%3 == 1:
            for j in range(4):
                _leaf(mb, rng, tip, az+j*1.583, u(.049, .081), True)


def _carpet(mb, rng, bed, index):
    """Staggered winter boxwood, dry sedge and occasional russet thickets."""
    u = rng.uniform
    half = bed.length*.5
    reach = bed.width*.5
    phase = u(0., tau)
    edge = .42 if index in (6, 7) else .59
    def base(x, y):
        return bed.point(x, y, _SOIL_Z-.012)
    # Establish one or two loose sweeps of foliage per bed. The two narrow
    # planters on the ramp side are deliberately lower than the handrail.
    for row in (-1, 1):
        count = round(bed.length*u(1.63, 2.25))
        for j in range(count):
            x = (j/(count-1)-.5)*(bed.length-1.18)+u(-.077, .077)
            y = row*(reach-.534)*u(.49, 1.)
            shade = .92+.19*sin(1.45*x+phase)+.114*cos(.84*x+row)
            _scrub(mb, rng, base(x, y), edge*shade*u(.61, 1.32))
        for j in range(round(1.5*bed.length)):
            x = u(.69-half, half-.69)
            y = row*(reach-.382)
            for k in range(rng.randint(2, 4)):
                _tussock(mb, rng, base(x+u(-.121, .129), y+u(-.04, .091)), u(.14, .37))
    if index not in (6, 7):
        for j in range(max(1, round(bed.length/2.1))):
            x = u(.64-half, half-.64)
            _thicket(mb, rng, base(x, u(-.24, .24)), u(.68, 1.29))
    for j in range(round(2.8*bed.length)):
        x = u(.963-half, half-.963)
        y = rng.choice((-1, 1))*(reach-u(.21, .36))
        # Seat the leaves on the sloping triangular earth surface.
        f = max(abs(x)/(half-.118), abs(y)/(reach-.118))
        p = bed.point(x, y, _SOIL_Z+.018*(1.-f)+.002)
        _leaf(mb, rng, p, u(0., tau), u(.032, .072), False)


def _windbreak(mb, rng):
    """Stitched green winter cover on the existing S04 stair-side planter."""
    def face(x, t):
        # Match the original taper. Return at the red directory, leaving
        # both faces of the directory and the 16.65 m tactile strip clear.
        w = .24+.43*min(1., (x-82.8)/1.75)
        flap = .015+.017*sin(t*pi)+.007*sin(13.*x+t*2.38)
        top = .861+.016*sin(x*3.28)+.009*sin(x*8.12)
        return (*_point(x, 15.32-w-flap), .151+t*(top-.151))
    for a, b, n in ((82.8, 84.55, 1), (84.55, 95.957, 8)):
        for i in range(n):
            step = (b-a)/n
            left = a+i*step
            for j in range(8):
                x, X = left+j*step/8, left+(j+1)*step/8
                for k, (t, T) in enumerate(((0., .047), (.047, .53), (.53, .955), (.955, 1.))):
                    mb.add_quad(face(x, t), face(X, t), face(X, T), face(x, T),
                                _BIND if k in (0, 3) else _NET)
            s, r, z = face(left, 0.)
            mb.add_cylinder(s, r, z, .013, .012, .721, _BIND, segments=6)
    # The existing bed has open gaps over the two tapered ends. Provide
    # soil underneath its tufts and small, irregular additions at the rim.
    for x0, x1, w0, w1 in ((82.845, 84.49, .208, .603), (95.99, 97.139, .603, .423)):
        rings = [[(*_point(x, 15.32+dy), z) for dy, z in
                  ((w, .835), (-w, .835), (-w, .91), (w, .91))]
                 for x, w in ((x0, w0), (x1, w1))]
        mb.add_loft(rings, _LOAM, cap_start=True, cap_end=True)
    for k in range(62):
        x = rng.uniform(83.91, 95.47)
        _scrub(mb, rng, (*_point(x, 14.967+rng.uniform(-.04, .081)), .901),
               rng.uniform(.19, .39))


def _build():
    mb = MeshBuilder(_ID)
    # New groups complement the R17 evergreens at (105,24) and (102,27);
    # keep the passage behind the lift, and both entrances to the car row.
    conifers = (
        (99.83, 24.07, 4.86, 1.22, .091),
        (106.02, 32.45, 4.76, 1.298, .104),
        (107.12, 34.62, 6.33, 1.625, .133),
        (106.18, 36.32, 3.47, 1.07, .092),
        (107.43, 41.53, 3.11, 1.02, .12),
        (106.91, 45.05, 5.83, 1.63, .123),
        (107.42, 46.96, 3.86, 1.24, .086),
    )
    for i, (s, r, h, radius, lean) in enumerate(conifers):
        _juniper(mb, Random(22731+i), (*_point(s, r), .298), h, radius, lean)
    # Slightly duller, bluer sun-facing sprays than the low broadleaf hedge.
    mb._faces_by_mat[_PINE] = mb._faces_by_mat.pop("r17_winter_spray")
    for i, (s, r, h, lean) in enumerate(((82.55, 23.59, 8.91, .136),
                                        (91.69, 23.71, 9.46, .258))):
        _young_tree(mb, Random(22421+i), (*_point(s, r), .301), h, lean)
    for i, bed in enumerate(_BEDS):
        _rim(mb, bed)
        _carpet(mb, Random(220000+i), bed, i)
    _windbreak(mb, Random(22174))
    mb._faces_by_mat[_MOSS] = mb._faces_by_mat.pop("r17_winter_spray")
    share_smooth_vertices(mb)
    return mb


def finish_gardens(scene, folder):
    """Add a single static actor without editing the existing planting meshes."""
    if any(item["id"] == _ID for item in scene["custom_meshes"]):
        return
    mats = scene["materials"]
    if "r21_chalk" not in mats or "r17_winter_spray" not in mats:
        return
    mb = _build()
    for name, tint in ((_STONE, [2.15, 2.29, 2.45]), (_FACE, [1.41, 1.55, 1.51])):
        mats[name] = dict(mats["a1_plaza_band_granite_m2"], texture_tint_linear=tint,
                          roughness=.87, specular=.15)
    for name, tint in ((_PINE, [.92, .963, .984]), (_MOSS, [1.27, 1.139, .85])):
        mats[name] = dict(mats["r17_winter_spray"], texture_tint_linear=tint)
    mats[_NET] = dict(mats["r17_wind_screen"], base_color=[.13, .329, .309])
    missing = set(mb.materials_used)-mats.keys()
    if missing:
        raise ValueError(f"R22 planting materials missing {missing}")
    path = f"meshes/{_ID}.obj"
    mb.export_obj(Path(folder)/path)
    scene["custom_meshes"].append(dict(id=_ID, category="vegetation", source="generated",
                                       obj_path=path, materials=mb.materials_used))
    actor = next(p for p in scene["vegetation"] if p["mesh_id"] == "beijing_trees")
    scene["vegetation"].append(dict(actor, id=_ID, mesh_id=_ID, tags=[_ID]))
    for field in ("r22_meshes", "r09_import_normals"):
        ids = scene.setdefault(field, [])
        if _ID not in ids:
            ids.append(_ID)
