"""Keep the A1 wing shadows on their respective sides of the portal.

Split on existing seams. Clip space bounds shrink without deleting faces,
changing Nanite mode or decimating the narrow metal folds.
"""
from pathlib import Path

import numpy as np

from .a1_r27_grove import _read, _write
from .a1_r31_rails import _AXES
from .a1_r55_louvres import _SCREEN, _TRAY


def finish_wings(scene, folder):
    if scene.get("r56_wings") or not scene.get("r55_louvres"):
        return
    root = Path(folder)
    source = next(k for k in scene["custom_meshes"] if k["id"] == _SCREEN)
    actor = next(k for k in scene["props"] if k["id"] == _SCREEN)
    if actor["material_overrides"] or actor["bearing_deg"] != 90.:
        raise ValueError("A1 screen actor has unexpected overrides or rotation")
    data, grid, groups = _read(root/source["obj_path"])
    grid += np.asarray(actor["position_en_m"][:2]) @ _AXES
    z = np.asarray([float(line.split()[-1]) for line in data[0]])*.01
    batches = [{} for _ in range(6)]
    for mat, faces in groups.items():
        s = grid[faces[:, :, 0], 0]
        heights = z[faces[:, :, 0]]
        wing = s > 147.
        if (wing.min(axis=1) != wing.max(axis=1)).any():
            raise ValueError("Metal sheet crosses the portal")
        # The two deep liners stay continuous behind each upper window group.
        if mat == _TRAY:
            lane = 2
        else:
            if np.any((heights.min(1) < 6.2675) & (heights.max(1) > 6.2675)):
                raise ValueError("Missing horizontal joint at window head")
            lane = (heights.mean(1) > 6.2675).astype(int)
        group = wing[:, 0].astype(int)*3+lane
        for n, batch in enumerate(batches):
            subset = faces[group == n]
            if len(subset):
                batch[mat] = subset
    counts = {}
    for i, batch in enumerate(batches):
        if not batch:
            raise ValueError("Empty A1 wing cluster")
        uid = f"R56_Wing_{i}" if i else _SCREEN
        rel = f"meshes/R56_Screen_{i}.obj"
        counts[uid] = _write(root/rel, uid, data, batch)
        if i:
            scene["custom_meshes"].append(dict(source, id=uid, materials=list(batch), obj_path=rel))
            scene["props"].append(dict(actor, id=uid, mesh_id=uid, material=next(iter(batch))))
            scene["r09_import_normals"].append(uid)
        else:
            source.update(obj_path=rel, materials=list(batch))
            actor["material"] = next(iter(batch))
        scene.setdefault("r56_meshes", []).append(uid)
    if sum(counts.values()) != scene["r55_louvres"]["screen_triangles"]:
        raise ValueError("Lost screen faces")
    scene["r56_wings"] = counts
