"""Trial extension of the footbridge refuge, in Rongjing chainage.

Only the north-east end moves. Preserve both lamp stations, the plinth,
utility cover and the R45 paving scale. The trial offset is not a survey.
"""

from collections import Counter
from math import cos, pi, sin
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r36_divider as d
from . import a1_r45_crosswear as flags
from .a1_r13_mall import _retain, _xy
from .a1_r65_islandlight import _FOOT

_SHIFT = 13.20
_START, _END, _R, _RADIUS, _KERB, _FIRST, _PITCH, _JOINTS = flags._RUNS[2]
_CUT = _FIRST + 47 * _PITCH  # A pre-existing expansion strip at 126.41 m.
_NOSE = _END + _SHIFT
_NEW_JOINTS = int(_SHIFT / _PITCH) + 1
_ISLAND = "R36_Divider"
_LINE = "r31_lane"
_WHITE = "road_marking_white"


def _course(mb, radius, low, high):
    """One open-bottom stone lift with matching top and side split edges."""
    left, length, width = flags._bounds(2)
    base, depth = (0.0, 0.177) if low < 0.02 else (0.192, 0.018)
    v0 = 1.0 - (base + 0.02) / 0.72
    v1 = v0 - depth / 0.72
    end_phase = _JOINTS + round(_SHIFT * _JOINTS / (_END - _START))
    cut_phase = _JOINTS * (_CUT - _START) / (_END - _START)

    def xyz(p, z):
        return (*_xy(p[0], p[1] + _R), z)

    def side(p, q):
        # Phase on the curved stones follows the R45 radius and pitch.
        u, v = p[2] / 12.0, q[2] / 12.0
        mb.add_quad(xyz(p, low), xyz(q, low), xyz(q, high), xyz(p, high),
                    flags._KERB, uvs=((u, v0), (v, v0), (v, v1), (u, v1)))

    def top(points, shift):
        # The second span begins in plain paving, after the last fixed lamp.
        # The old signal-foot ring remains centred under the relocated head.
        uv = tuple(((s - shift - left) / length, 1.0 - (2.5 + y / width) / 4.0)
                   for s, y, _ in points)
        emit = mb.add_quad if len(points) == 4 else mb.add_triangle
        emit(*(xyz(p, high) for p in points), flags._FLAGS, uvs=uv)

    for sign, x, phase, shift in ((-1, _START, 0.0, 0.0), (1, _NOSE, end_phase, _SHIFT)):
        # Eighteen ten-degree facets on each end of each lift.
        arc = []
        for i in range(19):
            theta = i * pi / 18.0
            arc.append((x + sign * radius * sin(theta), sign * radius * cos(theta),
                        phase + sign * min(i, 18 - i) * 2.0 / 9.0))
        for p, q in zip(arc, arc[1:]):
            side(p, q)
        for i in range(1, 18):
            top((arc[0], arc[i], arc[i + 1]), shift)
    for a, b, u, v, shift in ((_START, _CUT, 0.0, cut_phase, 0.0),
                              (_CUT, _NOSE, cut_phase, end_phase, _SHIFT)):
        pts = ((a, radius, u), (b, radius, v), (b, -radius, v), (a, -radius, u))
        side(pts[0], pts[1])
        side(pts[2], pts[3])
        top(pts, shift)


def _stone(mb):
    _course(mb, _RADIUS, 0.018, 0.162)
    _course(mb, _RADIUS - _KERB, 0.162, 0.178)
    # Eleven complete 1.17 m modules plus a 0.33 m cut stone. The
    # pre-existing downstream joints and signal base are translated intact.
    for j in range(_NEW_JOINTS):
        s = _CUT + _SHIFT - j * _PITCH
        d._box(mb, s, _R, 0.178, 0.012, 1.194, 0.002, d._DARK)


def _lines(mb):
    # Follow the prior railing up to the bridge. Continue the straight
    # tangent through the final rail panel and its short painted tail.
    knots = np.r_[[-107.3], np.linspace(16.1, 94.98, 27), np.linspace(103.02, 150.1, 16), [153.3]]
    edge = [(x, 11.76 if x >= 130.0 else d.curve.RAIL + d._fence(x)) for x in knots]
    d._stripe(mb, edge, 0.18, 2)
    nose, bend, tip = (x + _SHIFT for x in (132.0, 133.73, 139.98))
    d._stripe(mb, [(68.91, 7.55), (71.2, 7.295), (nose, 7.295), (bend, 7.55)], 0.133, 1)
    d._stripe(mb, [(69.22, 7.766), (71.2, 8.956), (92.64, 8.956)], 0.133, 1)
    d._stripe(mb, [(93.36, 8.956), (nose, 8.956), (bend, 8.837), (tip, 7.71)], 0.133, 1)


def _shell(text):
    """Discard the superseded courses and longitudinal paint, keeping R64 hatches."""
    head, *groups = text.split("\nusemtl ")
    keep = [head]
    for group in groups:
        key, *faces = group.splitlines()
        if key in (flags._FLAGS, flags._KERB, _WHITE):
            continue
        if key == _LINE:
            if len(faces) != 112:
                raise ValueError("Unexpected R64 approach hatching")
            group = "\n".join([key, *faces[-8:]])
        keep.append(group)
    return "\nusemtl ".join(keep)


def _move(mb, island):
    """Move the R65 assembly, its three active RJ lenses and the R64 fittings."""
    xyz = np.asarray(mb._verts)
    s, r = ((xyz[:, :2] - flags.RJ_ORIGIN) @ flags._AXES).T
    move = (abs(s - _FOOT[0]) < 0.55) & (abs(r - _FOOT[1]) < 0.35)
    counts = Counter()
    if island:
        move |= (s > _CUT + 0.05) & (s < 140.0) & (abs(r - _R) < 0.75)
    for slot, batch in mb._faces_by_mat.items():
        ix = np.asarray(batch)[:, :, 0] - 1
        if slot == _LINE:
            hatch = (s > 133.8) & (s < 139.0) & (r > 7.6) & (r < 8.7)
            if not hatch[ix].all():
                raise ValueError("Expected four transverse R64 chevrons")
        mask = move[ix]
        if np.any(mask.any(1) != mask.all(1)):
            raise ValueError(f"Partial R66 relocation in {slot}")
        counts[slot] = int(mask.all(1).sum())
    if island:
        # R65 housing, ten R64 posts, three expansion bars and four hatches.
        expected = 2346 + 10 * 396 + 3 * 10 + 4 * 2
        if counts[_LINE] != 8 or counts[d._DARK] != 30 or sum(counts.values()) != expected:
            raise ValueError(f"Unexpected R65 refuge fittings: {counts}")
    elif sum(counts.values()) != 168:
        raise ValueError(f"Unexpected R65 active lenses: {counts}")
    xyz[move, :2] += _SHIFT * flags._AXES[:, 0]
    mb._verts = xyz.tolist()
    return sum(counts.values())


def finish_islandreach(scene, folder):
    if scene.get("r66_islandreach") or not scene.get("r65_islandlight"):
        return
    root = Path(folder)
    specs = {spec["id"]: spec for spec in scene["custom_meshes"]}
    light = scene["r65_islandlight"]
    rows = scene["r64_refugerows"]
    if not np.allclose(light["foot_sr_m"], _FOOT) or len(rows["post_centres_sr_m"]) != 10:
        raise ValueError("Expected R65 repeater and both rows of five posts")
    moved = {}
    for mid in [_ISLAND, *(scene["r18_signals"][k] for k in light["repeaters"])]:
        spec = specs[mid]
        original = (root / spec["obj_path"]).read_text("utf8")
        mb = MeshBuilder(mid)
        island = mid == _ISLAND
        _retain(mb, _shell(original) if island else original, Counter())
        moved[mid] = _move(mb, island)
        if island:
            _stone(mb)
            _lines(mb)
        if set(mb.materials_used) != set(spec["materials"]):
            raise ValueError(f"Unrecognised R66 island material in {mid}")
        mb._faces_by_mat = {name: mb._faces_by_mat[name] for name in spec["materials"]}
        rel = f"meshes/R66_{mid}.obj"
        mb.export_obj(root / rel)
        spec.update(obj_path=rel, materials=mb.materials_used)
        scene.setdefault("r66_meshes", []).append(mid)
    rows["post_centres_sr_m"] = [[round(s + _SHIFT, 3), r] for s, r in rows["post_centres_sr_m"]]
    light["foot_sr_m"] = [round(light["foot_sr_m"][0] + _SHIFT, 3), _R]
    scene["r66_islandreach"] = dict(estimated=True, shift_s_m=_SHIFT, moved_faces=moved,
                                     nose_sr_m=[round(_NOSE, 3), _R], end_s_m=round(_NOSE + _RADIUS, 3),
                                     added_joints=_NEW_JOINTS, outer_edge_r_m=11.76, paint_end_s_m=153.3)
