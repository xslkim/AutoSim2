"""Replant selected street pits with mature, pollarded winter trees.

All anchors are the R10/R11 pit centres. The profiles and pruning are visual
estimates. No extra ground space is needed for these crowns or planting beds.
"""
from __future__ import annotations

from math import cos, pi, radians, sin, tau
from pathlib import Path
from random import Random
from typing import NamedTuple

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _point
from .a1_r09_environment import share_smooth_vertices
from .a1_r09_trees import _shift, _wood
from .a1_r10_hongda import HD_BRG, street_edge
from .a1_r10_winter import _terminal
from .a1_r17_evergreen import _scrub, _tussock
from .roads_streetscape import (
    INT_HONGDA_S, RJ_BRG, RJ_ORIGIN, _line_point, _signed_right_offset,
    _stable_seed, bearing_right_en,
)


_ID = "R21_Avenue"
_BARK = "r09_bark"
_LIME = "r21_chalk"
_LEAF = ("r21_husk", "r21_copper", "r21_sienna")


class _Pit(NamedTuple):
    xy: tuple[float, float]
    bearing: float
    height: float
    width: float  # total crown spread
    lean: float   # along sidewalk, signed
    habit: str    # spreading, upright or pruned


def _pits():
    # The two shelter trees lean apart to keep the nameboard visible. Leave
    # a narrower opening beside the north lift and the overhead guide signs.
    for s, r, h, span, lean, habit in (
        (34., 16.25, 8.95, 5.8, -.44, "upright"),
        (48., 16.25, 9.05, 5.6, .42, "spreading"),
        (62., 16.25, 8.45, 5.95, -.38, "pruned"),
        (74., 16.25, 9.8, 5.35, .28, "upright"),
        (52., -16.25, 8.2, 6.7, -.67, "spreading"),
        (66., -16.25, 8.1, 5.3, .42, "pruned"),
        (80., -16.25, 10.5, 5.4, -.31, "upright"),
        (108., -16.25, 9.1, 5.4, .38, "upright"),
        (122., -16.25, 10.5, 6.75, -.51, "spreading"),
        (134., -16.25, 8.95, 6.15, .53, "pruned"),
        (190., -16.25, 9.48, 5.51, .58, "upright"),
        (190., 16.25, 8.17, 6.35, .33, "spreading"),
    ):
        yield _Pit(_point(s, r), RJ_BRG, h, span, lean, habit)
    for t, side, h, span, lean, habit in (
        (-84., 1, 9.4, 7.3, -.66, "spreading"),
        (-70., 1, 9.55, 6.7, -.43, "pruned"),
        (-56., 1, 10.4, 6.1, .54, "upright"),
        (-42., 1, 8.88, 7.3, .47, "spreading"),
        (-28., 1, 8., 5.8, -.56, "pruned"),
        (-64.5, -1, 7.68, 5.7, -.51, "pruned"),
        (-39., -1, 9.25, 6.7, .36, "spreading"),
        (-28., -1, 8.3, 6.1, -.61, "spreading"),
        (28., -1, 10.9, 6.15, .48, "upright"),
        (28., 1, 7.28, 5.95, .19, "pruned"),
        (42., 1, 8.86, 6.3, -.61, "spreading"),
        (73., 1, 8.31, 5.68, -.33, "pruned"),
        (88., 1, 8.7, 6.32, .24, "pruned"),
        (97.5, 1, 9.6, 7.54, -.35, "spreading"),
        (112., 1, 10.8, 6.2, .41, "upright"),
    ):
        xy = street_edge(t, side, 1.42 if side > 0 else 1.39)
        yield _Pit(xy, HD_BRG, h, span, lean, habit)


def _retain(source, dest, pits):
    """Cut only whole selected tree runs in the R17 material-grouped OBJ.

    share_smooth_vertices keeps an independent vertex range per material, in
    face order. The jump from a crown tip to the next buried flare locates a
    new trunk. Match by position, never by fixed vertex numbers. Preserve all
    other indices as well as the R17 portal adjustment and evergreen cuts.
    """
    raw = source.read()
    end = raw.index(b"\nvt ")
    xyz = np.fromstring(raw[raw.index(b"\nv ")+3:end].replace(b"\nv ", b" "),
                        sep=" ").reshape(-1, 3)
    xyz *= .01
    groups = {}
    for item in raw[raw.index(b"\nusemtl "):].split(b"\nusemtl ")[1:]:
        name, faces = item.split(b"\n", 1)
        groups[name.decode()] = faces
    def first(group):
        return int(groups[group].split(b"/", 1)[0][2:])-1
    lo, hi = first(_BARK), first("r10_lime")
    z = xyz[lo:hi, 2]
    starts = np.r_[lo, lo+1+np.flatnonzero((z[1:] < .23) & (z[:-1] > 1.73))]
    chosen = {}
    for pit in pits:
        near = np.flatnonzero(np.linalg.norm(xyz[starts, :2]-pit.xy, axis=1) < .42)
        if len(near) != 1 or near[0] in chosen:
            raise ValueError(f"Expected one winter trunk at {pit.xy}")
        chosen[near[0]] = pit.xy
    bark = groups[_BARK]
    cursor = 0
    kept = []
    removed = 0
    for i in sorted(chosen):
        a, b = starts[i:i+2]
        if np.max(np.linalg.norm(xyz[a:b, :2]-chosen[i], axis=1)) > 5.6:
            raise ValueError("Mixed tree runs in the street vegetation")
        begin = bark.index(b"\nf %d/" % (a+1), max(0, cursor-1))+1
        finish = bark.index(b"\nf %d/" % (b+1), begin)+1
        kept.append(bark[cursor:begin])
        removed += bark.count(b"\n", begin, finish)
        cursor = finish
    groups[_BARK] = b"".join(kept+[bark[cursor:]])
    # The separate lime bands and fruit are only centimetres from their
    # trunks and branch tips respectively. The neighbouring pits are >9 m away.
    for mat, radius in (("r10_lime", .55), ("dark_wood", 4.0)):
        lines = groups[mat].splitlines()
        xy = xyz[[int(line[2:line.index(b"/")])-1 for line in lines], :2]
        drop = np.zeros(len(xy), dtype=bool)
        for pit in pits:
            drop |= np.sum((xy-pit.xy)**2, axis=1) < radius**2
        removed += int(drop.sum())
        groups[mat] = b"\n".join(row for row, omit in zip(lines, drop) if not omit)
    dest.write(raw[:raw.index(b"\nusemtl ")])
    for name, faces in groups.items():
        if faces:
            dest.write(b"\nusemtl "+name.encode()+b"\n")
            dest.write(faces)
    return removed, [name for name, faces in groups.items() if faces]


def _leaf(mb, rng, p, a, size, hanging):
    """A folded dry leaflet; curl both rims around an offset midrib."""
    mat = rng.choice(_LEAF)
    w = size*rng.uniform(.16, .32)
    pitch = rng.uniform(-1.33, -.36) if hanging else rng.uniform(.02, .145)
    side = a+pi/2
    q = _shift(p, a, size*cos(pitch), size*sin(pitch))
    mid = _shift(p, a, size*cos(pitch)*.48, size*(sin(pitch)*.48+.036))
    for sign in (-1, 1):
        rim = _shift(mid, side, w*sign, w*rng.uniform(.16, .55))
        mb.add_triangle(p, mid, rim, mat)
        mb.add_triangle(rim, mid, q, mat)


def _fan(mb, rng, p, a, pitch, length):
    """Fine branchlets beyond the solid wood. Crease and twist the R15 map."""
    u = rng.uniform
    roll, bend = u(-1.29, 1.29), u(-.14, .17)
    w, flip = u(.32, .51)*length, rng.choice((-1, 1))
    def sample(t, j):
        x = (t-.003)*length
        r = roll+t*.42
        offset = j*w
        dz = offset*sin(r)+bend*length*t*t-.28*abs(offset)
        point = _shift(p, a, x*cos(pitch)-dz*sin(pitch), x*sin(pitch)+dz*cos(pitch))
        return _shift(point, a+pi/2, offset*cos(r), 0.)
    for j in (-1, 0):
        for a0, a1 in ((0., .49), (.49, 1.)):
            grid = ((a0, j), (a0, j+1), (a1, j+1), (a1, j))
            mb.add_quad(*(sample(t, d) for t, d in grid), "r15_bare",
                        uvs=tuple((.5+.5*d*flip, t) for t, d in grid))


def _twig(mb, rng, start, a, pitch, span, pendant, litter):
    u = rng.uniform
    rise, reach = span*sin(pitch), span*cos(pitch)
    mid = _shift(start, a+u(-.31, .32), reach*.49, rise*.43)
    tip = _shift(start, a, reach, rise)
    _wood(mb, [start, mid, tip], [.014, .009, .0043], 3, rng.random())
    b = a+u(-.21, .24)
    tilt = pitch+u(-.23, .29)
    _fan(mb, rng, tip, b, tilt, u(.53, 1.02))
    for sign in (-1, 1):
        fork = mid if sign < 0 else tip
        bearing = a+sign*u(.54, 1.39)
        length = u(.16, .44)
        angle = u(.41, 1.43) if not pendant else u(-.82, .3)
        end = _shift(fork, bearing, length*cos(angle), length*sin(angle))
        _terminal(mb, fork, end, .0068)
        if rng.random() < .42:
            _fan(mb, rng, end, bearing, angle, u(.39, .76))
        if litter and rng.random() < .35:
            # A few winter seed clusters, concentrated on sheltered tips.
            bud = _shift(fork, bearing, .04, -.112)
            _terminal(mb, fork, bud, .003)
            for k in range(3):
                _leaf(mb, rng, bud, a+2.4*k, u(.055, .107), True)


def _crown(mb, rng, pit, base, az, tier, size):
    u = rng.uniform
    flat = pit.habit == "spreading"
    pollard = pit.habit == "pruned"
    if pit.habit == "upright":
        elevation = .64+.31*tier
    else:
        elevation = (.413 if flat else .48)+.49*tier
    dz = max(.86, (pit.height-base[2])*elevation-u(.96, 1.38))
    reach = (.35*pit.width)*(1.-.79*tier**3)*u(.79, 1.08)
    twist, sag = u(-.44, .41), u(-.24, .31)
    nodes = [base]
    for j in range(1, 7):
        t = j/6
        a = az+(1.-t)*twist+.09*sin(9*t+az)
        nodes.append(_shift(base, a, reach*t**.88, dz*t-sag*sin(pi*t)))
    _wood(mb, nodes, [size*v for v in (1., .91, .74, .57, .42, .28, .115)],
          8 if tier < .68 else 6, rng.random(), tier < .68)
    for j, p in enumerate(nodes[2:]):
        low = j < 3 and tier < .54 and flat
        a = az+(-1)**j*u(.36, 1.26)
        span = u(.63, 1.16) if low else u(.26, .76)
        rise = u(-.09, .43) if low else u(.45, 1.15)
        if pollard:
            span *= .82
            rise *= 1.07
        bend = u(-.5, .5)
        elbow = _shift(p, a+bend, span*.44, rise*.38)
        fork = _shift(p, a-bend*.35, span*.79, rise*.67)
        end = _shift(p, a, span, rise)
        radius = max(.018, size*(.44-.044*j))
        _wood(mb, [p, elbow, fork, end],
              [radius, radius*.78, radius*.55, .007], 5, rng.random())
        shoots = (elbow, fork, end, end) if tier > .6 or pollard else (fork, end, elbow)
        for k, q in enumerate(shoots):
            pendant = low and k < 2 and p[2] > 4.35
            pitch = u(-.58, .09) if pendant else u(.28 if low else .61, 1.48)
            _twig(mb, rng, q, a+(-1)**k*u(.22, 1.54), pitch, u(.25, .63),
                  pendant, flat or tier < .38)


def _stem(mb, rng, pit):
    u = rng.uniform
    root = (*pit.xy, .16)
    az = radians(90.-pit.bearing)+u(-.27, .21)
    size = u(.139, .18)
    fork = u(2.8, 3.25)
    wash = u(.85, 1.12)
    # S10 shows a slight crook low down, followed by a marked bend above
    # pedestrian height. Keep an upright column by the kerb and tactile path.
    bend = pit.lean
    axis = [_shift(root, az, off, z) for z, off in (
        (-.052, 0.), (.064, .003), (.31, bend*.034), (wash, bend*.067),
        (1.48, -.04*bend), (1.96, .119*bend), (fork, bend))]
    # The station flank's crooked tree starts its lean above the nearby
    # stair camera. The first two metres bend the other way, out of frame.
    if pit.xy == street_edge(97.5, 1., 1.42):
        axis[4] = _shift(root, az, .088, 1.48)
        axis[5] = _shift(root, az, .178, 2.27)
        axis[6] = _shift(root, az, bend, 3.46)
    start = len(mb._faces_by_mat.get(_BARK, ()))
    sides = 14
    _wood(mb, axis, [v*size for v in (1.57, 1.33, 1.07, 1., 1.02, .986, 1.084)],
          sides, rng.random(), True)
    rings = mb._faces_by_mat[_BARK]
    band = sides*4
    # Reassign existing triangles for the whitewash so that the bare wood and
    # the painted band remain joined, with no doubled trunk or floating planes.
    mb._faces_by_mat.setdefault(_LIME, []).extend(rings[start+band:start+3*band])
    del rings[start+band:start+3*band]
    for i in range(6):
        a = az+i*2.4
        _wood(mb, [_shift(root, a, .051, .254), _shift(root, a, size, .085),
                   _shift(root, a, u(.27, .51), .002)], [.083, .054, .009],
              6, rng.random())
    for j in range(2):
        a = az+(pi if bend > 0 else 0.)+j*1.54
        branch = axis[5+j]
        stub = _shift(branch, a, size+.056, .096)
        _wood(mb, [branch, _shift(branch, a, size, .051), stub,
                   _shift(stub, a, .008, .009)], [.071, .065, .049, .003], 7, rng.random())
    n = 6 if pit.habit == "upright" else rng.choice((7, 8))
    nodes = [axis[-1]]
    for j in range(1, n):
        t = j/(n-1)
        lateral = _shift(axis[-1], az+pi*.5, .17*sin(j*1.13), t*(pit.height-fork)*.36)
        nodes.append(_shift(lateral, az, bend*t*.65, 0.))
    _wood(mb, nodes, [size*(.95-.72*j/(n-1)) for j in range(n)], 11, rng.random(), True)
    phase = u(0., tau)
    for j, node in enumerate(nodes):
        tier = j/(n-1)
        _crown(mb, rng, pit, node, phase+2.39996*j+u(-.34, .34), tier,
               size*(.62-.36*tier)*u(.85, 1.09))


def _clearance(mb, start, pit):
    """Keep a raised crown over the street and let it spread along the walk."""
    xyz = np.asarray(mb._verts[start:])
    direction = np.array(bearing_right_en(pit.bearing))
    xy = xyz[:, :2]-pit.xy
    # Local, continuous shaping keeps all duplicated seams joined. Pendant
    # shoots can hang down along the footway but not over a passing bus.
    d = xy @ direction
    z = xyz[:, 2]
    origin = RJ_ORIGIN if pit.bearing == RJ_BRG else _point(INT_HONGDA_S, 0.)
    sign = np.sign(_signed_right_offset(pit.xy, origin, pit.bearing))
    f = np.clip((-sign*d-.38)/.68, 0., 1.)
    z += (3.-2.*f)*f*f*np.maximum(0., 5.08-z)*.92*np.clip((z-2.)/.66, 0., 1.)
    # Narrow the rear arc subtly so branches clear glazing behind the trees.
    over = np.maximum(0., sign*d-.93)
    xyz[:, :2] -= (sign*(over-2.31*np.tanh(over/2.31)))[:, None]*direction
    # Whitewash was applied by hand. Break the dead-straight boundary but
    # share the same irregular dividing ring between the two trunk materials.
    theta = np.arctan2(xy[:, 1], xy[:, 0])
    z += np.clip(1.-abs(z-1.13)/.4, 0., 1.)*(.021*np.sin(6*theta)+.012*np.cos(3*theta))
    mb._verts[start:] = list(map(tuple, xyz.tolist()))


def _floor(mb, rng, pit):
    """Root flare, stone chips and a little wind-trapped leaf litter."""
    u = rng.uniform
    def p(x, y, z):
        return (*_line_point(pit.xy, pit.bearing, x, y), z)
    # Keep the original flush kerb and soil. Scatter small, embedded pebbles.
    for i in range(rng.randrange(16, 34)):
        x, y = u(-.571, .571), u(-.571, .571)
        if x*x+y*y < .061:
            continue
        a, r = u(0, tau), u(.011, .032)
        point = p(x, y, .1664)
        cap = _shift(point, a, .23*r, u(.21, .52)*r)
        ring = [_shift(point, a+k*pi/2, r*u(.62, 1.23), 0.) for k in range(4)]
        for j in range(4):
            mb.add_triangle(ring[j-1], ring[j], cap, "r21_grit")
    for i in range(rng.randrange(2, 5)):
        # A prevailing wind catches leaves in one or two corners of the pit.
        x, y = u(-.41, .41), u(.32, .48)*rng.choice((-1, 1))
        for j in range(rng.randint(4, 11)):
            start = p(x+u(-.08, .08), y+u(-.046, .046), u(.1672, .169))
            _leaf(mb, rng, start, u(0., tau), u(.046, .08), False)
    for i in range(rng.randint(0, 9)):
        # Scattered dry leaves outside the lip stay on the hardscape,
        # in the 0.16 m paving course, never in the carriageway or cycle lane.
        x, y = rng.choice((-1, 1))*u(.79, 1.3), u(-.51, .34)
        _leaf(mb, rng, p(x, y, .1617), u(0., tau), u(.042, .081), False)


def _underplanting(mb):
    """Low, discontinuous clumps contained by the existing R06 bed rims."""
    rng = Random(213315)
    u = rng.uniform
    # R17's taller hedges end farther west. Stay out of the lift and entries
    # and keep the foreground behind the pedestrian walk clear at eye height.
    for s, r, length, width in ((113.9, 71.6, 9.7, 2.08),
                                (114.05, 89.6, 9.4, 2.12),
                                (114.8, 110., 12., 2.3)):
        for j in range(round(length*1.4)):
            y = r+u(-.5, .5)*(length-1.3)
            x = s+u(-.24, .24)
            _scrub(mb, rng, (*_point(x, y), .355), u(.41, .84))
        for j in range(round(length*2.2)):
            edge = rng.choice((-1, 1))
            y = r+u(-.5, .5)*(length-.84)
            for k in range(rng.randrange(2, 5)):
                x = s+edge*(width*.5-u(.26, .48))
                _tussock(mb, rng, (*_point(x, y+u(-.13, .13)), .355), u(.15, .46))


def _build(pits):
    mb = MeshBuilder(_ID)
    for pit in pits:
        rng = Random(_stable_seed(f"r21:{pit.xy}"))
        start = len(mb._verts)
        _stem(mb, rng, pit)
        _clearance(mb, start, pit)
        _floor(mb, rng, pit)
    _underplanting(mb)
    share_smooth_vertices(mb)
    return mb


def finish_street_trees(scene, folder):
    """Run after R20 in the winter variant, preserving every other tree."""
    mats = scene["materials"]
    if mats.get("r15_bare", {}).get("texture_id") != "r15_twigs":
        return
    refs = {m["id"]: m for m in scene["custom_meshes"]}
    if _ID in refs:
        return
    folder = Path(folder)
    trees = refs["beijing_trees"]
    pits = list(_pits())
    retained = "meshes/R21_RetainedTrees.obj"
    with (folder/trees["obj_path"]).open("rb") as src, (folder/retained).open("wb") as dst:
        count, materials = _retain(src, dst, pits)
    mats[_LIME] = dict(mats["r10_lime"], texture_tint_linear=[.72, .73, .75])
    mats["r21_grit"] = dict(mats["r10_soil"], texture_tint_linear=[.61, .58, .53])
    for key, colour in zip(_LEAF, ([.49, .36, .20], [.58, .435, .27], [.39, .30, .219])):
        mats[key] = dict(mats["r17_old_stem"], base_color=colour, two_sided=True)
    mb = _build(pits)
    missing = set(mb.materials_used)-mats.keys()
    if missing:
        raise ValueError(f"Missing R21 tree materials {missing}")
    name = f"meshes/{_ID}.obj"
    mb.export_obj(folder/name)
    trees.update(obj_path=retained, materials=materials)
    scene["custom_meshes"].append(dict(id=_ID, category="vegetation", source="generated",
                                      obj_path=name, materials=mb.materials_used))
    base = next(a for a in scene["vegetation"] if a.get("mesh_id") == trees["id"])
    scene["vegetation"].append(dict(base, id=_ID, mesh_id=_ID, tags=[_ID]))
    for field in ("r21_meshes", "r09_import_normals"):
        ids = scene.setdefault(field, [])
        for key in (trees["id"], _ID):
            if key not in ids:
                ids.append(key)
    scene["r21_trees"] = dict(replaced_pits=len(pits), removed_triangles=count,
                              added_triangles=mb.triangle_count, visual_estimate=True)
