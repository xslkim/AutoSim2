"""Hongda Middle Road side return. S10 and P02a constrain opposite ends.

Only the short glazed bay changes span. The inclined gallery retains its
original 44 steps, upper landing and two breaks in grade. All dimensions
and inspection camera parameters are estimates, in the R10 station frame.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from . import a1_r41_galleria as gallery
from .a1_r10_side import GLASS, SATIN, _Elevation
from .a1_r13_mall import _retain
from .a1_r15_station import (
    DARK, FRAME, FWD, NICKEL, PANES, RIGHT, SHELL, ST_BRG, ST_CENTER, _gallery,
)

_BODY = gallery._BODY
_ARGS = (*ST_CENTER, ST_BRG, FWD, RIGHT)
_OLD = (-49.96, -43.458, 7.593, 4.727, 7, 5)
# The short bay ends at the red screen split. This uncovers both vertical
# lights between the landing and the box. Keep the head close to its old level.
_NEW = (-50.28, -46.245, 7.855, 4.465, 4, 3)
_PANE = "r47_hongda_vision"


class _ProjectingBay(_Elevation):
    """Seat horizontal members inside the 90 mm end posts, behind the glass."""

    def band(self, points, inner, outer, offset, h, mat):
        # The original extrusion caps all met the glass on one plane.
        # Recess the edge beads, slab and mechanical trays by their section.
        inset = .006 if inner < 10.8 else .011 if inner < 11. else .016
        if inner > 13.4:
            inset = .021 if outer < 13.63 else .026
        if outer > 13.67:
            inset = .031
        if inner > 11.4 and outer < 13.4:
            inset = .036 if offset < 1.22 else .04
        trimmed = [(x+inset if x == _NEW[0] else x-inset if x == _NEW[1] else x, z)
                   for x, z in points]
        super().band(trimmed, inner, outer, offset, h, mat)


def _bay(meshes, dims, vision):
    """Rebuild each layer together. Maintain the thickness of pressure plates."""
    start, stop, z, h, count, skirts = dims
    path = [(start, z), (stop, z)]
    shell, glass = meshes[SHELL], meshes[PANES]
    facade = _Elevation if dims == _OLD else _ProjectingBay
    f = facade(shell, *_ARGS)
    f.hanging([(*path[0], count), (*path[1], 0)], h)
    _gallery(f, path, h)
    # R24's rolled edges and rail, without the opaque inserts retired in R41.
    f.box(start-.026, stop+.026, 13.492, 13.705, z-.04, z+.023, NICKEL, True)
    f.box(start-.014, stop+.013, 13.546, 13.713, z+h-.034, z+h+.051, FRAME, True)
    f.box(start+.09, stop-.083, 13.173, 13.244, z+.79, z+.853, NICKEL, True)
    for face in shell._faces_by_mat.pop(GLASS):
        points = [shell._verts[i-1] for i, _, _ in face]
        uv = tuple(shell._uvs[t-1] for _, t, _ in face)
        dz = sum(p[2] for p in points)/3.-z
        if dz < 1.368:
            key = gallery._TOE
        elif dz > h-1.28:
            key = gallery._CAP
        else:
            u = (np.array(points)[:, :2]-ST_CENTER) @ FWD
            key = gallery._END if np.ptp(u) < 1.e-4 else vision
        glass.add_triangle(*points, key, uvs=uv)

    inside = _Elevation(meshes[_BODY], *_ARGS)
    gallery._fit(inside, path, h, (count,))
    a, b = start+.09, stop-.09
    for j in range(skirts):
        x, y = a+(b-a)*j/skirts, a+(b-a)*(j+1)/skirts
        inside.box(x+.014, y-.014, 13.034, 13.049, z+.267, z+.836,
                   gallery._FASCIA if j in (0, skirts-1) else gallery._INSET, True)
        inside.box(x+.046, y-.046, 13.049, 13.054, z+.772, z+.791, DARK, True)


def _without_bay(root, specs):
    """Match all three exact, ordered OBJ signatures on the current paths."""
    refs = {key: MeshBuilder(key) for key in (SHELL, PANES, _BODY)}
    _bay(refs, _OLD, gallery._CLEAR)
    meshes = {}
    for key, ref in refs.items():
        lines = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in ref._verts]
        remove = Counter((mat, *(lines[i-1] for i, _, _ in tri))
                         for mat, group in ref._faces_by_mat.items() for tri in group)
        mb = meshes[key] = MeshBuilder(key)
        for mat in specs[key]["materials"]:
            mb._faces_by_mat[mat] = []
        _retain(mb, (root/specs[key]["obj_path"]).read_text(encoding="utf8"), remove)
        if any(remove.values()):
            raise ValueError(f"Unmatched Hongda bay on {key}: {sum(remove.values())} triangles")
    return meshes


def _doors(f):
    """Metal returns and head on the recessed service door. Both handles remain."""
    x = -38.64
    f.box(x-1.023, x+1.023, 10.671, 10.782, 3.086, 3.957, FRAME, True)
    for side in (-1, 1):
        a, b = sorted((x+.009*side, x+1.013*side))
        f.box(a, b, 10.779, 10.795, 3.119, 3.938, NICKEL)
        a, b = sorted((x+.673*side, x+1.018*side))
        f.box(a, b, 10.584, 10.742, .843, 3.087, FRAME)
        f.box(a+.008, b-.008, 10.741, 10.763, .867, 3.076, SATIN)
        u = x+.674*side
        f.box(u-.018, u+.018, 10.597, 10.779, .854, 3.081, NICKEL)
    f.box(x-.675, x+.675, 10.694, 10.79, 3.046, 3.092, NICKEL, True)
    # Drain lip and gasket at the opening beneath the separate red hood.
    f.box(-53.385, -51.234, 10.693, 10.831, 3.909, 3.946, FRAME, True)
    f.box(-53.353, -51.263, 10.829, 10.846, 3.924, 3.949, NICKEL)
    for left, right, edge in ((-40.98, -36.34, 12.25), (-51.322, -48.57, 12.43)):
        # Side slabs terminate at the original stairs. Remain inboard of
        # the ramp at the second door, retaining the old clear approach.
        ends = (left, right) if left > -45. else (right,)
        for u in ends:
            side = -1. if u == left else 1.
            a, b = sorted((u-.006*side, u+.056*side))
            f.box(a, b, 10.927, edge+.003, .171, .772, "a1_step_riser_worn_m2")
            rings = [[f.p(t, d, z) for t, z in
                      ((a, .171), (b, .171), (b, top), (a, top))]
                     for d, top in ((edge+.003, .772), (edge+1.372, .298))]
            f.mesh.add_loft(rings, "a1_step_riser_worn_m2", cap_end=True, uv_scale_m=1.4, flip=True)
        # Narrow matte inlay aligns with the ends of the four treads.
        for i in range(4):
            z = .765-(i+1)*.12
            d = edge+i*.346+.346
            f.box(left+.095, right-.095, d-.003, d+.003, z-.058, z-.047,
                  "a1_step_joint_mortar")


def _glass(scene, panes):
    # Keep the raking windows clear enough to read the treads. Only the
    # level, sky-facing vision panels share this more reflective treatment.
    mats = scene["materials"]
    mats[_PANE] = dict(mats[gallery._CLEAR], base_color=[.633, .755, .816],
                       opacity=.295, specular=.692, roughness=.094, metallic=.234)
    keep, level = [], []
    for tri in panes._faces_by_mat[gallery._CLEAR]:
        pts = np.array([panes._verts[v-1] for v, _, _ in tri])
        u = (pts[:, :2]-ST_CENTER) @ FWD
        (level if u.max() < -26.109 else keep).append(tri)
    if len(level) != 26:
        raise ValueError("Cannot isolate the original 13 Hongda landing windows")
    panes._faces_by_mat[gallery._CLEAR] = keep
    panes._faces_by_mat[_PANE] = level


def _write(root, spec, mesh):
    path = f"meshes/{mesh.name}_r47_flank.obj"
    mesh.export_obj(root/path)
    if mesh.name == SHELL:
        # Preserve R45's sub-millimetre fin chart after OBJ compaction.
        target = root/path
        start, tail = target.read_text(encoding="utf8").split("\nvt ", 1)
        normals = tail.split("\nvn ", 1)[1]
        chart = "".join(f"\nvt {u:.8f} {v:.8f}" for u, v in mesh._uvs)
        target.write_text(start+chart+"\nvn "+normals, encoding="utf8", newline="\n")
    spec.update(obj_path=path, materials=mesh.materials_used)


def finish_flank(scene, folder):
    """Adjust the three aligned meshes, without changing actor positions."""
    if scene.get("r47_flank"):
        return
    if any(c["id"] == "FlankFront" for c in scene["cameras"]):
        raise ValueError("Duplicate FlankFront camera")
    from .a1_r42_sidewalk import _xy
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    meshes = _without_bay(root, specs)
    _glass(scene, meshes[PANES])
    _bay(meshes, _NEW, _PANE)
    _doors(_Elevation(meshes[SHELL], *_ARGS))
    names = scene.setdefault("r47_meshes", [])
    for name, mesh in meshes.items():
        if len(mesh.materials_used) > 64 or set(mesh.materials_used)-scene["materials"].keys():
            raise ValueError("Invalid R47 station slots for "+name)
        _write(root, specs[name], mesh)
        if name not in names:
            names.append(name)

    # Fit the building from the service steps, windows and both ends of
    # the upper landing; tilt up for widescreen inspection of both roofs.
    ref = next(c for c in scene["cameras"] if c["id"] == "SideWalk")
    scene["cameras"].append(dict(ref, id="FlankFront",
        position_en_m=[*_xy(83.795, -5.0384), 0.], height_above_surface_m=3.325,
        bearing_deg=256.556, pitch_deg=1.6, hfov_deg=92.485, focus_id=SHELL,
        description="Hongda service doors, projecting bay and glazed landing"))
    scene["r47_flank"] = dict(short_bay_m=list(_NEW[:4]), divisions=_NEW[4],
                              retained_treads=44, vision_triangles=len(
                                  meshes[PANES]._faces_by_mat[_PANE]), measured=False)
