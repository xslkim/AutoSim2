"""Opaque parked bodies and fixed, shadowless pane meshes in the S11 lot."""

from copy import deepcopy
from pathlib import Path

from .a1_r67_carwindows import _glass_slots, _partition


def finish_dealerglass(scene, folder):
    if scene.get("r73_dealerglass") or not scene.get("r71_lotcars"):
        return
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    inventory = scene["r71_lotcars"]
    ordered = {v["id"] for v in inventory["cars"]}
    owned = set()
    changed = scene.setdefault("r73_meshes", [])
    models = {}
    for key in inventory["meshes"]:
        spec = specs[key]
        users = [v for v in scene["props"] if v.get("mesh_id") == key]
        if not users or key in scene["nanite_meshes"]:
            raise ValueError("Invalid R71 parked prototype "+key)
        slots = _glass_slots(spec, users, scene["materials"])
        child = "R73_Panes_"+key
        opaque, panes, record = _partition(root, spec, child, slots)
        for model in (opaque, panes):
            # The shared partitioner emits a conventional _r67 suffix.
            # Rename only the two newly written outputs in this stage.
            old = root/model["obj_path"]
            model["obj_path"] = "meshes/"+model["id"]+"_r73.obj"
            old.replace(root/model["obj_path"])
            changed.append(model["id"])
        spec.update(opaque)
        scene["custom_meshes"].append(panes)
        scene["nanite_meshes"].append(key)
        scene["r09_import_normals"].append(child)
        for owner in users:
            if owner["id"] not in ordered or owner["id"] in owned:
                raise ValueError("Unexpected use of showroom body "+owner["id"])
            owned.add(owner["id"])
            # Both actors are stationary in the same world frame. Keep this
            # out of the road fleet and the animated window capture path.
            glass = deepcopy(owner)
            overrides = owner["material_overrides"]
            trim = {k: overrides.pop(k) for k in slots if k in overrides}
            glass.update(id="R73_Glass_"+owner["id"], mesh_id=child, cast_shadow=False,
                         material=trim.get(slots[0], slots[0]), material_overrides=trim,
                         tags=["R73_Display_Glass"])
            scene["props"].append(glass)
        models[key] = dict(slots=slots, instances=len(users),
                           opaque=record["opaque_faces"], panes=record["glass_faces"])
    if owned != ordered:
        raise ValueError("Some parked cars are missing glazing")
    scene["r73_dealerglass"] = dict(models=models, parked=sorted(owned))
