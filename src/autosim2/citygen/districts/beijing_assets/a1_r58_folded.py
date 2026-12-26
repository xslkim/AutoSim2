"""Reinstate the R55 tapered section on the R57 window screens.

The flattened R57 head aliases during the side-tracking shot, particularly
on the upper south return. Read elevations and centres from the generated
mesh, then use the original section builder. No external OBJ dependency.
"""
from pathlib import Path

import numpy as np

from ...mesh_builder import MeshBuilder
from .a1_r17_portal import _check
from .a1_r41_galleria import _station_obj, _triangles
from .a1_r55_louvres import _blade, _FOLD, _HEEL


def finish_folded(scene, folder):
    if scene.get("r58_folded") or not scene.get("r57_antiglare"):
        return
    root = Path(folder)
    count = 0
    ids = scene["r57_antiglare"]["triangles"]
    for m in scene["custom_meshes"]:
        key = m["id"]
        if key not in ids:
            continue
        assert m["materials"] == [_FOLD, _HEEL]
        _, groups, xyz = _station_obj(root, m)
        _, faces = _triangles(groups[_FOLD], xyz.round(4))
        # For a tapered head, both cheeks share a tip. For a pressed
        # head, the two opposite corners are 14 mm either side of centre.
        ends = faces[:, :, 0].min(1)
        points = faces[np.arange(len(faces)), faces[:, :, 0].argmin(1), 1]
        flat = ends == -60.822
        assert np.all(flat | (ends == -60.844))
        low = faces[:, :, 2].min(1)
        high = faces[:, :, 2].max(1)
        points[flat] = .5*(faces[flat, :, 1].min(1)+faces[flat, :, 1].max(1))
        spans, hits = np.unique(np.column_stack((points,low,high)).round(4), axis=0, return_counts=True)
        assert np.all((hits==2) | (hits==4))
        mb = MeshBuilder(key)
        for d, lo, hi in spans:
            _blade(mb, d, lo, hi, int(np.searchsorted([4.295, 6.2675, 9.2275], lo)))
        _check(mb)
        assert mb.materials_used == m["materials"]
        assert mb.triangle_count == scene["r56_wings"][key]
        count += int(flat.sum())//2
        rel = f"meshes/{key}_r58_fold.obj"
        mb.export_obj(root/rel)
        m.update(obj_path=rel)
        scene.setdefault("r58_meshes", []).append(key)
    assert count == scene["r57_antiglare"]["caps"]
    scene["r58_folded"] = dict(tapered=count, profile="r55")
