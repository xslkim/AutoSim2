"""Cast-in-place haunch under the Rongjing road crossing.

The silhouette is an estimate from S09, P01 and S02. Retain R24's exact
bearing seats, pipe sockets and movement joints. All distances are metres
in the fixed Yizhuang rail frame, independent of the R20 station offset.
"""
from __future__ import annotations

from collections import Counter
from math import ceil
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r15_rail as rail
from . import a1_r24_girder as girder
from .a1_r13_mall import _retain
from .a1_r17_portal import _local

_LEFT, _RIGHT = -148.5, -96.
_LENGTH = _RIGHT-_LEFT
_SEAT = 1.62
_RISE = .945
_CORNICE = "r32_cast_edge"


def _ease(x):
    t = min(1., max(0., x))
    return t*t*(3.-2.*t)


def _curve(u):
    """Parabolic clear span with short C1 lead-ins at the fixed seats."""
    s = min(u-_LEFT, _RIGHT-u)-_SEAT
    if s <= 0.:
        return 0.
    if s < 1.65:
        t = s/1.65
        s *= t*(2.-t)
    q = s/(_LENGTH-2.*_SEAT)
    return 4.*q*(1.-q)


def _profile(u):
    """Half-section from the bottom arris to the outer shoulder of the wing.

    A short transverse diaphragm thickens the wing root just beyond the
    collectors. Its chamfer is part of the section, with no intersecting box.
    """
    run = min(u-_LEFT, _RIGHT-u)
    arc = _curve(u)
    head = _ease((run-1.65)/.28)*_ease((2.89-run)/.39)
    # Cast joints line up with the twelve R24 formwork panels. Recess only
    # the exposed concrete, never the rubber seat, track slab or fascia.
    pitch = _LENGTH/12.
    groove = .009*_ease((.043-abs(run-round(run/pitch)*pitch))/.029) if run>3. else 0.
    z = 6.4+_RISE*arc+groove
    foot = 2.22+.308*arc+.124*head
    return ((foot, z), (foot+.10, z+.018), (foot+.201, z+.085),
            (foot+.260, z+.186-.055*arc),
            (2.925+.058*arc+.207*head-groove, 7.397+.146*arc-.36*head),
            (3.033+.054*arc+.322*head, 7.467+.118*arc-.294*head),
            (3.141+.047*arc+.805*head, 7.492+.106*arc-.122*head+groove),
            (4.908, 7.637), (4.998, 7.695), (4.998, 7.90))


def _sections():
    # Keep the first 1.62 m level under both pipe runs. The original expansion
    # joint occupies the last 35 mm to either side of each support axis.
    start = [.035, _SEAT, 1.65, 1.745, 1.83, 1.93, 2.25, 2.50, 2.665,
             2.79, 2.89, 3.27]
    stops = {_LEFT+d for d in start} | {_RIGHT-d for d in start}
    for i in range(1, 12):
        for d in (-.043, -.014, .014, .043):
            stops.add(_LEFT+i*_LENGTH/12.+d)
    cuts = sorted(stops)
    values = [cuts[0]]
    for a, b in zip(cuts, cuts[1:]):
        n = ceil((b-a)/.782)
        values.extend(a+(b-a)*i/n for i in range(1, n+1))
    return values


def _box_girder(mb):
    pt = rail._pt
    grid = _sections()
    for a, b in zip(grid, grid[1:]):
        x, y = _profile(a), _profile(b)
        s, t = (a-_LEFT)/_LENGTH, (b-_LEFT)/_LENGTH
        # Carry the concrete sheets from one support to the other, preserving
        # a flat transverse soffit beneath the curved longitudinal profile.
        mb.add_quad(pt(a, -x[0][0], x[0][1]), pt(b, -y[0][0], y[0][1]),
                    pt(b, *y[0]), pt(a, *x[0]), girder.SOFFIT,
                    uvs=((s,.012), (t,.012), (t,.988), (s,.988)))
        for sign in (-1., 1.):
            for j in range(len(x)-1):
                wing = j == 6

                def uv(f, profile, index):
                    width, z = profile[index]
                    if wing:
                        return f, .5+sign*(width-3.044)/4.44
                    floor = profile[0][1]
                    return f, .02+.96*(z-floor)/(7.90-floor)

                mb.add_quad(pt(a, sign*x[j][0], x[j][1]), pt(b, sign*y[j][0], y[j][1]),
                            pt(b, sign*y[j+1][0], y[j+1][1]),
                            pt(a, sign*x[j+1][0], x[j+1][1]),
                            girder.SOFFIT if wing else girder.WEB, flip=sign<0.,
                            uvs=(uv(s,x,j), uv(t,y,j), uv(t,y,j+1), uv(s,x,j+1)))
    return len(grid)


def _cut_old(mb, local):
    """Only the 19 longitudinal intervals between the two existing joints."""
    for name, expected in ((girder.WEB, 608), (girder.SOFFIT, 114)):
        faces = mb._faces_by_mat[name]
        p = local[np.asarray(faces)[:, :, 0]-1]
        mask = ((p[:, :, 0] >= _LEFT+.0349) & (p[:, :, 0] <= _RIGHT-.0349)
                & (p[:, :, 2] >= 6.399) & (p[:, :, 2] <= 7.901)).all(axis=1)
        if mask.sum() != expected:
            raise ValueError(f"R32 unexpected crossing topology for {name}")
        mb._faces_by_mat[name] = [f for f, hit in zip(faces, mask) if not hit]


def _clip(polygon, bound, side):
    """Intersect one planar fascia triangle with a longitudinal half-space."""
    out = []
    for a, b in zip(polygon, polygon[1:]+polygon[:1]):
        ia, ib = (a[0]-bound)*side, (b[0]-bound)*side
        if ia >= 0.:
            out.append(a)
        if ia*ib < 0.:
            out.append(a+(b-a)*ia/(ia-ib))
    return out


def _edge(mb, local):
    """Shade the lowest reveal as the exposed concrete edge of this span.

    Cuts terminate directly under the R24 expansion covers. Keep the folded
    geometry and its UVs, including the original high acoustic panel course.
    """
    old = mb._faces_by_mat[girder.PARAPET]
    mb._faces_by_mat[girder.PARAPET] = keep = []
    for face in old:
        ix = [v-1 for v, _, _ in face]
        p = local[ix]
        if (p[:, 0].min() >= _RIGHT or p[:, 0].max() <= _LEFT or
                p[:, 2].max() > 8.113 or abs(p[:, 1]).min() < 4.98):
            keep.append(face)
            continue
        if p[:, 0].min() >= _LEFT and p[:, 0].max() <= _RIGHT:
            mb._faces_by_mat.setdefault(_CORNICE, []).append(face)
            continue
        bound = _LEFT if p[:, 0].min() < _LEFT else _RIGHT
        poly = [np.array([p[i, 0], *mb._verts[v-1], *mb._uvs[t-1]])
                for i, (v, t, _) in enumerate(face)]
        for side in (-1, 1):
            piece = _clip(poly, bound, side)
            slot = _CORNICE if (bound==_LEFT)==(side>0) else girder.PARAPET
            for i in range(1, len(piece)-1):
                tri = [piece[0], piece[i], piece[i+1]]
                mb.add_triangle(*(tuple(v[1:4]) for v in tri), slot,
                                uvs=tuple(tuple(v[4:]) for v in tri))


def finish_haunch(scene, folder):
    """Call after R31. Neither railway alignment nor the R24 pipe actor moves."""
    if scene.get("r32_haunch"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == girder.BRIDGE)
    mb = MeshBuilder(girder.BRIDGE)
    _retain(mb, (root/spec["obj_path"]).read_text(encoding="utf8"), Counter())
    local = _local(mb)
    _cut_old(mb, local)
    _edge(mb, local)
    count = _box_girder(mb)
    scene["materials"][_CORNICE] = dict(scene["materials"][girder.PARAPET],
                                        texture_tint_linear=[.614, .632, .647])
    missing = set(mb.materials_used)-scene["materials"].keys()
    if missing or len(mb.materials_used)>60:
        raise ValueError(f"R32 girder material mismatch {missing}")
    rel = "meshes/yizhuang_viaduct_r32.obj"
    mb.export_obj(root/rel)
    spec.update(obj_path=rel, materials=mb.materials_used)
    ids = scene.setdefault("r32_meshes", [])
    if girder.BRIDGE not in ids:
        ids.append(girder.BRIDGE)
    scene["r32_haunch"] = dict(supports_u_m=[_LEFT, _RIGHT], rise_m=_RISE,
                               sections=count, measured=False)
