"""Split the R27 shuttle's two transparent sections from its opaque shadow caster.

The pane mesh uses the exact same local origin as the bus. The editor attaches
one pane actor to each owner after Sequencer has made moving actors movable.
"""
from collections import Counter
from copy import deepcopy
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r14_bus import BODY


PANES = "R37_BusGlass"
SLOTS = frozenset(("r20_transit_side", "r20_transit_screen"))


def _partition(spec, folder):
    # Preserve the authored v/vt/vn tuples, winding and section order. Compact
    # the two index sets separately so the importer sees no stray vertices.
    source = (folder / spec["obj_path"]).read_text(encoding="utf8")
    header, *groups = source.split("\nusemtl ")
    names = [block.partition("\n")[0] for block in groups]
    if names != spec["materials"] or not SLOTS.issubset(names):
        raise ValueError("Unexpected shuttle OBJ sections")
    count = source.count("\nf ")
    result = []
    for mid in (BODY, PANES):
        mesh = MeshBuilder(mid)
        blocks = [g for name, g in zip(names, groups) if (name in SLOTS) == (mid == PANES)]
        _retain(mesh, "\nusemtl ".join([header, *blocks]), Counter())
        if not mesh.triangle_count or len(mesh.materials_used) > 60:
            raise ValueError("Invalid shuttle partition " + mid)
        count -= mesh.triangle_count
        path = f"meshes/{mid}_r37.obj"
        mesh.export_obj(folder / path)
        result.append(dict(spec, id=mid, obj_path=path, materials=mesh.materials_used))
    if count:
        raise ValueError("Shuttle triangle count changed during partition")
    return result


def finish_busglass(scene, folder):
    """Run after the last bus geometry pass and before serializing the scene."""
    if scene.get("r37_busglass"):
        return
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    props = {a["id"]: a for a in scene["props"]}
    owners = [a for a in props.values() if a.get("mesh_id") == BODY]
    if PANES in specs or not any(a["id"] == scene["r14_bus"]["id"] for a in owners):
        raise ValueError("Missing or ambiguous R14 shuttle")
    source = specs[BODY]
    links, children = [], []
    for owner in owners:
        overrides = owner.get("material_overrides") or {}
        glass = {m for m in source["materials"]
                 if scene["materials"][overrides.get(m, m)].get("translucent_glass")}
        if glass != SLOTS:
            raise ValueError("Unexpected shuttle glass materials")
        child = deepcopy(owner)
        uid = f"R37_Panes_{owner['id']}"
        if uid in props:
            raise ValueError("Duplicate shuttle pane actor " + uid)
        child.update(id=uid, mesh_id=PANES, tags=["R37_BusGlass"],
                     material=overrides.get("r20_transit_side", "r20_transit_side"),
                     material_overrides={k: v for k, v in overrides.items() if k in SLOTS})
        children.append(child)
        links.append(dict(id=uid, parent=owner["id"]))

    body, glazing = _partition(source, Path(folder))
    source.update(body)
    scene["custom_meshes"].append(glazing)
    scene["props"].extend(children)
    scene["r37_busglass"] = links
    scene.setdefault("r37_meshes", []).extend([BODY, PANES])
    if BODY in scene.get("r09_import_normals", []):
        scene["r09_import_normals"].append(PANES)
