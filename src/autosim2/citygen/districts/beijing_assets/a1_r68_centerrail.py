"""Extend the centre barrier towards the western crossing, as seen in S09.

Distances, disc size and hardware are estimates in Rongjing road coordinates.
The road pass owns the paint and removal of the previous island.
"""

from collections import Counter
from hashlib import sha256
from math import atan2, cos, degrees, sin, tau
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r27_grove as obj
from . import a1_r31_rails as rail
from . import a1_r40_barriers as clips
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point

_KEY = "R68_CenterRail"
_START, _END, _R = 134.84, 153.08, -1.04
_WEST = np.linspace(101.76, _START, 12)
_EAST = np.linspace(_START, _END, 7)
_SIGN = _END - (_END - _START) / 18  # Directly above the sixth picket from the end.
_GHOSTS = "5704693d6ccab27e6298f7f393d298e399ee59916bdf2abf87376e94572ef9ca"


def _old_base(fields, sr, groups):
    """Match the R31 low end post exactly. Preserve the adjoining panel."""
    model = MeshBuilder("reference")
    rail._post(rail._part(model, _START, _R), _START, _R, rail._LOW, 11, True)
    verts = ["v %.3f %.3f %.3f" % tuple(np.array(p) * 100) for p in model._verts]
    s, r = sr.T
    # R40 inferred the side of a short post from its height. Check the eleven
    # false mounting locations have no post. Real side posts have ballast.
    feet = sr[groups[rail._BOOT][:, :, 0]].mean(1)
    for station in _WEST[1:]:
        if np.any((abs(feet[:, 0] - station) < 0.25) & (abs(feet[:, 1] + 10.42) < 0.3)):
            raise ValueError("A real cycle separator now occupies the R40 socket")
    near = (abs(s - _START) < 0.162) & (abs(r - _R) < 0.183)
    for key, faces in model._faces_by_mat.items():
        want = Counter(tuple(verts[v - 1] for v, _, _ in tri) for tri in faces)
        block = groups[key]
        take = np.zeros(len(block), dtype=bool)
        for i in np.flatnonzero(near[block[:, :, 0]].all(1)):
            tri = tuple(fields[0][v] for v in block[i, :, 0])
            if want[tri]:
                take[i] = True
                want[tri] -= 1
        if any(want.values()):
            raise ValueError("R31 central terminal changed")
        groups[key] = block[~take]
    return model.triangle_count


def _misplaced(fields, sr, groups):
    """Remove only the signed R40 extra sockets at r=-10.42."""
    digest = sha256()
    counts = np.zeros(12, dtype=int)
    for key, block in groups.items():
        xy = sr[block[:, :, 0]]
        s, r = xy.mean(1).T
        idx = np.clip(
            np.rint((s - _WEST[0]) / (_WEST[1] - _WEST[0])).astype(int), 1, 11
        )
        take = (abs(r + 10.42) < 0.2) & (abs(s - _WEST[idx]) < 0.16)
        counts += np.bincount(idx[take], minlength=12)
        digest.update(key.encode())
        digest.update(
            "\n".join(fields[0][i] for i in block[take, :, 0].ravel()).encode()
        )
        groups[key] = block[~take]
    if digest.hexdigest() != _GHOSTS or not np.all(counts[1:] == 216):
        raise ValueError("Unexpected R40 clip positions")
    return int(counts.sum())


def _sockets(mb):
    """Use the correct centre foot width on both high and low sections."""
    sockets = MeshBuilder("sockets")
    posts = [(float(x), _R) for x in (*_WEST, *_EAST[1:])]
    clips._clamps(sockets, posts)
    p = np.asarray(sockets._verts)
    s = (p[:, :2] - RJ_ORIGIN) @ rail._AXES[:, 0]
    # Lower only the western upper sleeves, including the incoming socket on
    # the replacement post. The west joint already has its crown and studs.
    p[(s < _START - 0.066) & (p[:, 2] > 0.9), 2] -= rail._HIGH - rail._LOW
    for key, faces in sockets._faces_by_mat.items():
        ids = np.asarray(faces)[:, :, 0] - 1
        keep = s[ids].mean(1) > _WEST[0] + 0.066
        for a, b, c in p[ids[keep]].tolist():
            mb.add_triangle(a, b, c, key)


def _nose(mb):
    p = rail._part(mb, _SIGN, _R)
    zinc, white = clips._METAL, "guardrail_white"
    # An end-cap mounting obscures the cycle warning in SharedPier. Bolt a
    # saddle to the final panel instead, over the web of an upright picket.
    p.box(0, 0, 0.961, 0.19, 0.079, 0.074, clips._JOINT)
    p.box(0, 0, 1.033, 0.182, 0.112, 0.015, clips._RIM)
    for offset in (-0.071, 0.071):
        p.link(zinc, (offset, -0.045, 0.996), (offset, 0.045, 0.996), 0.010, n=6)
    p.link(clips._SEAT, (0, 0, 1.047), (0, 0, 1.097), 0.055, 0.048, 16)
    p.link(zinc, (0, 0, 1.095), (0, 0, 2.62), 0.043, 0.039, 16)
    for level in (1.19, 2.22, 2.55):
        p.link(clips._RIM, (0, 0, level), (0, 0, level + 0.032), 0.047, n=16)
        if level > 2.0:
            p.box(0.049, 0, level, 0.027, 0.399, 0.032, zinc)
    p.link(zinc, (0.062, 0, 2.40), (0.081, 0, 2.40), 0.351, n=48)
    p.link(white, (0.080, 0, 2.40), (0.085, 0, 2.40), 0.344, n=48)
    p.link("sign_blue", (0.084, 0, 2.40), (0.089, 0, 2.40), 0.323, n=48)

    # The disc faces increasing s. Local positive y is the driver's right.
    def arrow(u, v):
        return p.p(0.090, (u + v) * 0.707107, 2.40 + (v - u) * 0.707107)

    a, b, tip = arrow(0.068, -0.04), arrow(0.068, 0.04), arrow(0.218, 0)
    mb.add_quad(arrow(-0.225, -0.04), a, b, arrow(-0.225, 0.04), white)
    mb.add_quad(arrow(-0.019, -0.127), arrow(0.036, -0.182), tip, a, white)
    mb.add_quad(b, tip, arrow(0.036, 0.182), arrow(-0.019, 0.127), white)
    mb.add_triangle(a, tip, b, white)

    # One flexible post beyond the terminal on the same centreline.
    # Use the existing rubber and reflective-film atlas.
    p = rail._part(mb, _END, _R)
    x = 0.27
    red, tape = "r51_post_rubber", "r51_strip_film"
    p.link(rail._FOOT, (x, 0, 0.018), (x, 0, 0.052), 0.095, 0.091, 16)
    for angle in (0, tau / 3, 2 * tau / 3):
        a, b = x + 0.077 * cos(angle), 0.077 * sin(angle)
        p.link(zinc, (a, b, 0.051), (a, b, 0.063), 0.009, n=6)
    for mat, lo, hi, radius, top in (
        (red, 0.051, 0.122, 0.068, 0.049),
        (red, 0.121, 0.72, 0.049, 0.042),
        (tape, 0.275, 0.339, 0.0498, 0.049),
        (tape, 0.425, 0.489, 0.048, 0.0472),
        (tape, 0.575, 0.639, 0.046, 0.0454),
        (red, 0.719, 0.739, 0.042, 0.036),
    ):
        p.link(mat, (x, 0, lo), (x, 0, hi), radius, top, 16)
    for key in (red, tape):
        for face in mb._faces_by_mat[key]:
            for i, j, _ in face:
                e, n, z = mb._verts[i - 1]
                u, v = (np.array([e, n]) - RJ_ORIGIN) @ rail._AXES
                mb._uvs[j - 1] = (
                    (6.5 + 2.9 * (u - _END - x)) / 12,
                    z / 0.81 + 0.25 * (v - _R),
                )


def finish_centerrail(scene, folder):
    if scene.get("r68_centerrail") or not scene.get("r66_straightrail"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _KEY in specs or any(c["id"] == "CenterEnd" for c in scene["cameras"]):
        raise ValueError("R68 centre rail or diagnostic camera already exists")
    removed = {}
    for mid, op in ((rail._NAME, _old_base), (clips._CLIPS, _misplaced)):
        spec = specs[mid]
        fields, sr, groups = obj._read(root / spec["obj_path"])
        removed[mid] = op(fields, sr, groups)
        rel = f"meshes/{mid}_r68_center.obj"
        obj._write(root / rel, mid, fields, groups)
        spec["obj_path"] = rel
        rail._register(scene, "r68_meshes", mid)
        del fields, sr, groups

    mb = MeshBuilder(_KEY)
    rail._post(rail._part(mb, _START, _R), _START, _R, rail._HIGH, 11, False)
    rail._run(mb, _START, _END, _R, 6, high=True, shared=True)
    _sockets(mb)
    _nose(mb)
    spec = dict(
        specs[rail._NAME],
        id=_KEY,
        materials=mb.materials_used,
        obj_path="meshes/raw.obj",
    )
    if set(mb.materials_used) - scene["materials"].keys():
        raise ValueError("Missing R68 rail materials")
    with TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp)
        mb.export_obj(stage / spec["obj_path"])
        clips._update_uv({}, stage, spec, set())
        rel = f"meshes/{_KEY}.obj"
        (stage / spec["obj_path"]).replace(root / rel)
        spec["obj_path"] = rel
    scene["custom_meshes"].append(spec)
    src = next(p for p in scene["props"] if p.get("mesh_id") == rail._NAME)
    scene["props"].append(
        dict(
            src,
            id=_KEY,
            mesh_id=_KEY,
            material=rail._NORMAL,
            material_overrides={},
            tags=["R68", "Rongjing"],
        )
    )
    for key in ("r68_meshes", "nanite_meshes", "r09_import_normals"):
        rail._register(scene, key, _KEY)
    ref = next(c for c in scene["cameras"] if c["id"] == "CrossGate")
    xy = _line_point(RJ_ORIGIN, RJ_BRG, 157.76, 1.02)
    scene["cameras"].append(
        dict(
            ref,
            id="CenterEnd",
            position_en_m=[*xy, 0.0],
            height_above_surface_m=1.69,
            bearing_deg=RJ_BRG + 180 + degrees(atan2(2.06, 7.8)),
            pitch_deg=-4.0,
            hfov_deg=67.0,
            focus_id=_KEY,
            description="From the crossing toward the central rail",
        )
    )
    scene["r68_centerrail"] = dict(
        estimated=True,
        r_m=_R,
        stations_m=_EAST.round(3).tolist(),
        relocated_clamp_sets=11,
        removed=removed,
        triangles=mb.triangle_count,
        terminal_disc_center_sr=[round(_SIGN + 0.089, 4), _R],
        delineator_sr=[153.35, _R],
    )
