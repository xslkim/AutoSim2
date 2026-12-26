"""Keep the original geometry under the high-coverage bus stop and bridge lights.

Cluster the opaque trunks, supports and planters in UE, while retaining
two-sided alpha-tested branches in short spatially coherent shadow batches.
"""
from pathlib import Path

import numpy as np

from .a1_r27_grove import _read, _write


# Non-Nanite page overlap at the BusStop, MallFrame and BridgeTurn cuts.
_TREES = ("R43_CourtTree_", "R43_Windbreak_")
_WOOD = ("R32_Grove_1_02", "R32_Grove_1_04", "R32_Grove_1_06",
         "R32_Grove_2_06", "R43_Pickup", "R43_CourtLamp")
_DENSE = ("R27_Foliage_1_01", "R27_Foliage_1_02", "R27_Foliage_1_03",
          "R27_Foliage_0_06", "R27_Foliage_0_12", "R27_Foliage_0_18")


def _parts(points, groups):
    """Bisect on world-axis extent, without cutting or remeshing triangles."""
    triangles = np.concatenate(list(groups.values()))
    xyz = points[triangles[:, :, 0]]
    lo = xyz.min(axis=(0, 1))
    hi = xyz.max(axis=(0, 1))
    axis = (hi - lo).argmax()
    if (hi - lo)[axis] < 5.35 or len(xyz) <= 112:
        yield groups
        return
    # Bounds centres keep axis-aligned card pairs together.
    split = (lo[axis] + hi[axis]) * .5
    left, right = {}, {}
    for name, edges in groups.items():
        a = points[edges[:, :, 0], axis]
        choice = a.min(axis=1) + a.max(axis=1) < split * 2.
        if choice.any():
            left[name] = edges[choice]
        if not choice.all():
            right[name] = edges[~choice]
    if not left or not right:
        yield groups
        return
    yield from _parts(points, left)
    yield from _parts(points, right)


def finish_shadow(scene, folder):
    if scene.get("r44_shadow"):
        return
    root = Path(folder)
    mats = scene["materials"]
    subjects = {a["mesh_id"]: (group, a) for group in ("props", "vegetation")
                for a in scene[group] if a.get("mesh_id") == a["id"]}
    records = {}
    for source in list(scene["custom_meshes"]):
        mid = source["id"]
        if mid not in _WOOD + _DENSE and not mid.startswith(_TREES):
            continue
        if mid not in subjects:
            raise ValueError("Expected stationary planting or fixtures: " + mid)
        category, template = subjects[mid]
        if not template["cast_shadow"] or template.get("material_overrides"):
            raise ValueError(f"Unexpected actor flags on {mid}")
        if any(mats[k].get("translucent_glass") or mats[k].get("opacity", 1.) != 1.
               for k in source["materials"]):
            raise ValueError("Unsupported shadow material on " + mid)
        fields, _, faces = _read(root / source["obj_path"])
        points = np.array([line.split()[1:] for line in fields[0]], dtype=np.float64) * .01
        opaque = {key: a for key, a in faces.items() if not mats[key].get("masked")}
        leaves = {key: a for key, a in faces.items() if key not in opaque}
        cells = [opaque] if opaque else []
        if leaves:
            cells.extend(_parts(points, leaves))
        original = sum(map(len, faces.values()))
        if len(cells) == 1 and leaves:
            continue
        names, spans = [], []
        count = 0
        for i, cell in enumerate(cells):
            name = f"R44_{mid}_Leaf_{i:02d}" if i else mid
            names.append(name)
            tri = np.concatenate(list(cell.values()))
            size = np.ptp(points[tri[:, :, 0]], axis=(0, 1))
            if cell is opaque:
                if name not in scene["nanite_meshes"]:
                    scene["nanite_meshes"].append(name)
            else:
                spans.append(round(float(size.max()), 3))
            if len(cells) > 1:
                path = f"meshes/{name}_r44.obj"
                count += _write(root / path, name, fields, cell)
                if i == 0:
                    source.update(obj_path=path, materials=list(cell))
                else:
                    scene["custom_meshes"].append(dict(source, id=name, obj_path=path,
                                                       materials=list(cell)))
                    scene[category].append(dict(template, id=name, mesh_id=name,
                                                material=next(iter(cell))))
            else:
                count += len(tri)
            for tag in ("r44_meshes", "r09_import_normals"):
                group = scene.setdefault(tag, [])
                if name not in group:
                    group.append(name)
        if count != original:
            raise ValueError(f"Lost triangles for {mid}")
        records[mid] = dict(names=names, triangles=count, wood=bool(opaque),
                            largest_card_group_m=max(spans, default=0.))
    scene["r44_shadow"] = records
