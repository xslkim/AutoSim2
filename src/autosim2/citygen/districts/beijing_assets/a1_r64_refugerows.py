"""Tapered bollard rows on the outer refuge and a second two-way road view.

The original centre island remains unchanged. This alternative capture position
uses the direction of traffic towards the junction and the footbridge support
on the smaller refuge as additional constraints. Dimensions are estimates.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r36_divider as divider
from . import a1_r51_refugepaint as fittings
from .a1_r13_mall import _retain, _xy

_EYE = (139.389, 3.141, 2.36)
_VIEWS = (
    ("RefugeGate", _EYE, 121.75, 0.18, 76., "A1 from above the approaching traffic"),
    ("RefugeWest", _EYE, 215.646, -5.036, 77.893, "Oncoming cars beside the footbridge refuge"),
    ("PanelNose", (140.52, 4.57, 1.68), 207., -10.8, 72., "Tapered rows and worn approach hatching"),
)
_ROWS = tuple((round(133. + 1.28 * j, 3), round(7.571 if side == 0 else 8.622 - .189 * j, 3))
              for side in range(2) for j in range(5))


def refuge_rows():
    """Nine seconds on a static road camera. Both ends have a short hold."""
    x, y = _xy(*_EYE[:2])
    rows = []
    for i in range(216):
        t = min(1., max(0., (i - 19.) / 173.))
        a = t**3 * (10. + t * (-15. + 6. * t))
        angles = [round(_VIEWS[0][k] * (1. - a) + _VIEWS[1][k] * a, 6) for k in (2, 3)]
        rows.append([i, round(x, 6), round(y, 6), _EYE[2], *angles])
    return rows


def _remove_posts():
    """Identify only the original four posts by ordered OBJ triangles."""
    old = MeshBuilder("old")
    for s, r in ((133.42, 7.835), (134.77, 8.37), (136.34, 7.824), (137.54, 7.965)):
        divider._drum(old, s, r, .018, .138, .112, .044, divider._GRAPHITE)
        divider._drum(old, s, r, .062, .094, .066, .113, "r19_rubber_red")
        divider._drum(old, s, r, .175, .055, .047, .576, "r19_rubber_red")
        for h in (.264, .504, .652):
            divider._drum(old, s, r, h, .057, .056, .063, divider._CHALK)
    verts = [None] + [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in old._verts]
    return Counter((key, *(verts[i] for i, _, _ in tri))
                   for key, faces in old._faces_by_mat.items() for tri in faces)


def _install(mb, src):
    """Re-use the individually bent rubber, reflective jackets and steel bolts."""
    xyz = np.asarray(src._verts)
    sr = (xyz[:, :2] - fittings.RJ_ORIGIN) @ fittings._FRAME
    centers = np.array([(s, r) for r in (-1.382, 1.382) for s in 145.65 + np.arange(6)*1.493])
    block = np.argmin(np.linalg.norm(sr[:, None, :] - centers, axis=2), axis=1)
    inside = (np.linalg.norm(sr - centers[block], axis=1) < .156) & (xyz[:, 2] < .75)
    selected = [*range(5), *range(6, 11)]
    offset = {i: np.array(_xy(*dest)) - _xy(*centers[i]) for i, dest in zip(selected, _ROWS)}
    remap = [{}, {}, {}]
    counts = Counter()

    def moved(v, uv, normal):
        if v not in remap[0]:
            xy = xyz[v-1, :2] + offset[block[v-1]]
            mb._verts.append((*xy, xyz[v-1, 2]))
            remap[0][v] = len(mb._verts)
        if uv not in remap[1]:
            mb._uvs.append(src._uvs[uv-1])
            remap[1][uv] = len(mb._uvs)
        if normal not in remap[2]:
            mb._normals.append(src._normals[normal-1])
            remap[2][normal] = len(mb._normals)
        return remap[0][v], remap[1][uv], remap[2][normal]

    for key in (fittings._FLEX, fittings._FILM, fittings.INOX):
        faces = src._faces_by_mat[key]
        ix = np.asarray(faces)[:, :, 0] - 1
        keep = inside[ix]
        if np.any(keep.any(1) != keep.all(1)):
            raise ValueError("Partial refuge fitting")
        dest = mb._faces_by_mat.setdefault(key, [])
        for j in np.flatnonzero(keep.all(1)):
            which = block[ix[j, 0]]
            if which not in offset:
                continue
            if np.any(block[ix[j]] != which):
                raise ValueError("Joined independent refuge fittings")
            counts[which] += 1
            dest.append(tuple(moved(*corner) for corner in faces[j]))
    if counts != Counter({i: 396 for i in selected}):
        raise ValueError(f"Unexpected post geometry {counts}")


def _hatching(mb):
    faces = mb._faces_by_mat["road_marking_white"]
    xyz = np.array(mb._verts)
    sr = (xyz[:, :2] - fittings.RJ_ORIGIN) @ fittings._FRAME
    ix = np.asarray(faces)[:, :, 0] - 1
    hatch = ((abs(xyz[:, 2] - .0216) < 1.e-5) & (sr[:, 0] > 133.8) &
             (sr[:, 0] < 139.) & (sr[:, 1] > 7.6) & (sr[:, 1] < 8.7))
    mask = hatch[ix].all(1)
    if mask.sum() != 8:
        raise ValueError("Missing approach chevrons")
    mb._faces_by_mat["road_marking_white"] = [f for f, h in zip(faces, mask) if not h]
    for j in np.flatnonzero(mask):
        tri = []
        for v, uv, n in faces[j]:
            x, y = mb._uvs[uv-1]
            mb._uvs.append((.216*(j//2) + x*.42, .037*(j//2) + y*2.98))
            tri.append((v, len(mb._uvs), n))
        mb._faces_by_mat["r31_lane"].append(tuple(tri))


def finish_refugerows(scene, folder):
    if scene.get("r64_refugerows") or not scene.get("r63_crosspan"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    spec = specs["R36_Divider"]
    mb = MeshBuilder(spec["id"])
    drop = _remove_posts()
    removed = sum(drop.values())
    _retain(mb, (root / spec["obj_path"]).read_text("utf8"), drop)
    if any(drop.values()) or removed != 1152:
        raise ValueError("Unrecognised original divider posts")
    src = MeshBuilder("R19_Frontage")
    _retain(src, (root / specs["R19_Frontage"]["obj_path"]).read_text("utf8"), Counter())
    _install(mb, src)
    _hatching(mb)
    path = "meshes/R64_R36_Divider.obj"
    mb.export_obj(root / path)
    spec.update(obj_path=path, materials=mb.materials_used)
    scene.setdefault("r64_meshes", []).append(spec["id"])
    ref = next(c for c in scene["cameras"] if c["id"] == "SharedPier")
    for name, pos, angle, pitch, hfov, desc in _VIEWS:
        scene["cameras"].append(dict(ref, id=name, position_en_m=[*_xy(*pos[:2]), 0.],
                                      height_above_surface_m=pos[2], bearing_deg=angle,
                                      pitch_deg=pitch, hfov_deg=hfov, description=desc))
    scene["r64_refugerows"] = dict(estimated=True, post_centres_sr_m=list(_ROWS),
                                   removed_faces=removed, installed_faces=3960, hatches=4,
                                   eye_sr_m=list(_EYE), frames=216, sweep_hfov_deg=72.)
