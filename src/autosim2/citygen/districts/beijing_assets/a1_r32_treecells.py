"""Tighten the shadow-caster bounds without dropping any tree geometry."""
from collections import defaultdict
from pathlib import Path
import numpy as np
from .a1_r27_grove import _read, _write


def finish_treecells(scene, folder):
    if scene.get("r32_treecells"):
        return
    base = Path(folder)
    records = {}
    for i, uid in enumerate(("R28_YardTrees", "R29_WinterShoots", "R32_TreeBases")):
        mesh = next(m for m in scene["custom_meshes"] if m["id"] == uid)
        actor = next(a for a in scene["vegetation"] if a["mesh_id"] == uid)
        fields, grid, faces = _read(base / mesh["obj_path"])
        buckets = defaultdict(dict)
        for key, tris in faces.items():
            center = grid[tris[:, :, 0]].mean(axis=1)
            index = np.floor(center / 12.).astype(np.int32)
            for tile in np.unique(index, axis=0):
                buckets[tuple(tile)][key] = tris[(index == tile).all(axis=1)]
        largest = 0.
        count = 0
        for j, (_, group) in enumerate(sorted(buckets.items())):
            name = f"R32_Grove_{i}_{j:02d}" if j else uid
            path = "meshes/"+name+"_r32.obj"
            count += _write(base / path, name, fields, group)
            indices = np.concatenate(list(group.values()))[:, :, 0].ravel()
            largest = max(largest, float(np.ptp(grid[indices], axis=0).max()))
            if j:
                scene["custom_meshes"].append(dict(mesh, id=name, obj_path=path,
                                                   materials=list(group)))
                scene["vegetation"].append(dict(actor, id=name, mesh_id=name))
            else:
                mesh.update(obj_path=path, materials=list(group))
            for tag in ("r32_meshes", "r09_import_normals"):
                if name not in scene.setdefault(tag, []):
                    scene[tag].append(name)
        if count != sum(map(len, faces.values())) or largest > 21.:
            raise ValueError(f"Tree partition invariant failed {uid} {count} {largest}")
        records[uid] = dict(count=len(buckets), triangles=count, largest_m=largest)
    scene["r32_treecells"] = records
