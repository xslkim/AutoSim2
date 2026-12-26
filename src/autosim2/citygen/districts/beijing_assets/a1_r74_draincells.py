"""Give each pair of Hongda inlets its own shadow-caster bounds."""

from math import cos, radians, sin
from pathlib import Path

import numpy as np

from .a1_r10_hongda import ORIGIN
from .a1_r27_grove import _read, _write
from .a1_r59_canopy import _axes
from .a1_r72_gutter import _ID, _INLETS
from .roads_streetscape import HD_BRG


def finish_draincells(scene, folder):
    if scene.get("r74_draincells") or not scene.get("r72_gutter"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    spec = specs[_ID]
    (actor,) = [a for a in scene["props"] if a["mesh_id"] == _ID]
    # The first pair is the one being inspected by the original Inlet view.
    names = [_ID, "R74_HongdaDrain_Mid", "R74_HongdaDrain_South"]
    if any(n in specs for n in names[1:]) or not actor["cast_shadow"]:
        raise ValueError("Unexpected Hongda inlet actor")
    fields, _, groups = _read(root / spec["obj_path"])
    if list(groups) != spec["materials"] or sum(map(len, groups.values())) != 1944:
        raise ValueError("Changed R72 drainage geometry")
    xyz = np.array([s[2:].split() for s in fields[0]], float) * 0.01
    az = radians(HD_BRG)
    t = (xyz[:, :2] - ORIGIN) @ [sin(az), cos(az)]
    distance = abs(t[:, None] - np.asarray(_INLETS))
    owner = distance.argmin(axis=1)
    cells = [{} for _ in names]
    for slot, tri in groups.items():
        ids = tri[:, :, 0]
        pair = owner[ids]
        if np.any(pair != pair[:, :1]) or np.max(distance[ids, pair]) > 0.96:
            raise ValueError("Face outside its inlet pair")
        for i, cell in enumerate(cells):
            cell[slot] = tri[pair[:, 0] == i]

    _, sun = _axes(scene["lighting"])

    def span(groups):
        return np.ptp(xyz[np.concatenate(list(groups.values()))[:, :, 0]], axis=(0, 1))

    spans = np.asarray([span(cell) for cell in cells])
    if spans.max() > 1.7 or any(sum(map(len, cell.values())) != 648 for cell in cells):
        raise ValueError("Incomplete or overlong inlet pair")
    for i, (uid, cell) in enumerate(zip(names, cells)):
        # Compact the independent OBJ indices only. Preserve material order,
        # winding and every position, UV and normal string on each corner.
        rel = f"meshes/R74_InletPair_{i}.obj"
        _write(root / rel, uid, fields, cell)
        if not i:
            spec["obj_path"] = rel
        else:
            scene["custom_meshes"].append(dict(spec, id=uid, obj_path=rel))
            scene["props"].append(dict(actor, id=uid, mesh_id=uid))
            for key in ("r09_import_normals", "nanite_meshes"):
                if _ID in scene.get(key, ()):
                    scene[key].append(uid)
    scene.setdefault("r74_meshes", []).extend(names)
    scene["r74_draincells"] = dict(
        names=names,
        triangles=1944,
        per_pair=648,
        max_span_m=spans.max(axis=0).round(4).tolist(),
        original_projected_m2=round(float(np.prod(span(groups) @ sun + 0.25)), 3),
        pair_projected_m2=np.prod(spans @ sun + 0.25, axis=1).round(3).tolist(),
    )
