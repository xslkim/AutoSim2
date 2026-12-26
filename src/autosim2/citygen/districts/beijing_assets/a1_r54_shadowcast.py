"""Keep vehicle glazing separate from opaque Nanite bodywork at A1.

Spatial batches bound the winter hedge and larger groups of tree cards.
Triangles, material assignments and transforms are conserved. No billboard
approximations or disabled tree shadows.
"""

from pathlib import Path
import numpy as np

from .a1_r27_grove import _read, _write

_HEDGE = "R27_Foliage_0_02"
_POCKET = "R27_Foliage_0_18"
_VAN = "R52_ServiceCart"
_CLEANER = "R19_Cleaner"


def _buckets(grid, groups, count):
    """Divide along the widest plan axis. Keep paired leaves in the same cell."""
    all_faces = np.concatenate(list(groups.values()))
    corners = grid[all_faces[:, :, 0]]
    axis = np.ptp(corners, axis=(0, 1)).argmax()
    floor, ceiling = corners[..., axis].min(), corners[..., axis].max()
    which = {}
    for name, faces in groups.items():
        a = grid[faces[:, :, 0], axis]
        centres = 0.5 * (a.min(axis=1) + a.max(axis=1))
        which[name] = np.clip(
            ((centres - floor) * count / (ceiling - floor)).astype(int), 0, count - 1
        )
    for n in range(count):
        batch = {
            key: value[which[key] == n]
            for key, value in groups.items()
            if (which[key] == n).any()
        }
        if batch:
            yield batch


def finish_shadowcast(scene, folder):
    if scene.get("r54_shadowcast") or not scene.get("r52_servicecart"):
        return
    root = Path(folder)
    mats = scene["materials"]
    by_id = {spec["id"]: spec for spec in scene["custom_meshes"]}
    selected = [_VAN, _CLEANER, _HEDGE, _POCKET]
    selected.extend(key for key in by_id if key.startswith("R44_" + _POCKET + "_Leaf_"))
    records = {}
    for mid in selected:
        category = "props" if mid in (_VAN, _CLEANER) else "vegetation"
        (actor,) = [a for a in scene[category] if a.get("mesh_id") == mid]
        spec = by_id[mid]
        if not actor["cast_shadow"] or mid not in scene["r09_import_normals"]:
            raise ValueError("Unexpected stationary actor flags: " + mid)
        fields, grid, groups = _read(root / spec["obj_path"])
        panes = {
            key: tri
            for key, tri in groups.items()
            if mats[key].get("translucent_glass")
        }
        faces = sum(map(len, groups.values()))
        if mid in (_VAN, _CLEANER):
            if set(panes) != ({"r14_side", "r08_auto_glass"} if mid == _VAN else set()):
                raise ValueError("Unexpected vehicle glazing")
            body = {key: tri for key, tri in groups.items() if key not in panes}
            if any(mats[key].get("masked") for key in body):
                raise ValueError("Unexpected vehicle masking")
            if mid not in scene["nanite_meshes"]:
                scene["nanite_meshes"].append(mid)
            cells = [body, panes] if panes else [body]
        else:
            if actor["material_overrides"] or any(
                not mats[key].get("masked") for key in groups
            ):
                raise ValueError("Unexpected vegetation override")
            if faces < 80:
                continue
            cells = list(_buckets(grid, groups, 5 if mid == _HEDGE else 2))
        names = []
        total = 0
        for index, cell in enumerate(cells):
            name = mid if index == 0 else f"R54_{mid}_{index:02d}"
            names.append(name)
            if len(cells) > 1:
                path = f"meshes/{name}_r54_static.obj"
                total += _write(root / path, name, fields, cell)
                if not index:
                    spec.update(obj_path=path, materials=list(cell))
                else:
                    scene["custom_meshes"].append(
                        dict(spec, id=name, obj_path=path, materials=list(cell))
                    )
                    scene[category].append(
                        dict(
                            actor,
                            id=name,
                            mesh_id=name,
                            material=next(iter(cell)),
                            material_overrides={},
                            cast_shadow=cell is not panes,
                        )
                    )
                    scene["r09_import_normals"].append(name)
            else:
                total += sum(map(len, cell.values()))
            scene.setdefault("r54_meshes", []).append(name)
        if faces != total:
            raise ValueError(f"Geometry mismatch for {mid}")
        records[mid] = dict(triangles=total, names=names)
    scene["r54_shadowcast"] = records
