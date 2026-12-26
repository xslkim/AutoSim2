"""Separate the moving fleet's translucent glazing from its Nanite bodies.

Each conventional glass mesh is shared by all users of the same shell.
Positions, UVs and normal records are copied verbatim from the current OBJ.
The pane actor starts at the owner's exact transform, including mesh scale.
"""

from collections import defaultdict
from copy import deepcopy
from itertools import compress
from math import atan2, cos, degrees, radians, sin
from pathlib import Path

import numpy as np

_CATEGORIES = ("roads", "landmarks", "buildings", "vegetation", "props")
_VANS = {"R18_Delivery_19", "R18_Delivery_29"}


def _write(root, spec, mid, records, sections):
    """Remap the three OBJ indices separately, keeping all split normals."""
    if not 0 < len(sections) <= 60:
        raise ValueError("Invalid vehicle section count for " + mid)
    lines = ["# AutoSim2 CityGen Mesh: " + mid, "o " + mid]
    for column, values in enumerate(records):
        used = np.zeros(len(values) + 1, dtype=bool)
        for faces in sections.values():
            indices = faces[:, :, column]
            if indices.min() < 1 or indices.max() > len(values):
                raise ValueError("Out of range OBJ index in " + mid)
            used[indices] = True
        lines.extend(compress(values, used[1:]))
        index = np.cumsum(used, dtype=np.int32)
        for faces in sections.values():
            faces[:, :, column] = index[faces[:, :, column]]
    for key, faces in sections.items():
        lines.append("usemtl " + key)
        lines.extend("f %d/%d/%d %d/%d/%d %d/%d/%d" % tuple(row)
                     for row in faces.reshape(-1, 9).tolist())
    rel = f"meshes/{mid}_r67.obj"
    (root / rel).write_text("\n".join(lines) + "\n", encoding="utf8", newline="\n")
    return dict(spec, id=mid, obj_path=rel, materials=list(sections))


def _partition(root, spec, glass_mid, glass_slots):
    text = (root / spec["obj_path"]).read_text("utf8")
    head, *groups = text.split("\nusemtl ")
    pos, rest = head.split("\nv ", 1)[1].split("\nvt ", 1)
    coords, normals = rest.split("\nvn ", 1)
    records = (("v " + pos).splitlines(), ("vt " + coords).splitlines(),
               ("vn " + normals).splitlines())
    names = [block.partition("\n")[0] for block in groups]
    if names != spec["materials"] or len(set(names)) != len(names):
        raise ValueError("Unexpected OBJ section order for " + spec["id"])
    opaque, panes = {}, {}
    for block in groups:
        key, _, body = block.partition("\n")
        count = body.count("f ")
        indices = np.fromstring(body.replace("f ", "").replace("/", " "), dtype=np.int32, sep=" ")
        if not count or indices.size != count * 9:
            raise ValueError("Expected triangular v/vt/vn faces for " + key)
        dest = panes if key in glass_slots else opaque
        dest[key] = indices.reshape(count, 3, 3)
    solid_count = sum(map(len, opaque.values()))
    pane_count = sum(map(len, panes.values()))
    if solid_count + pane_count != text.count("\nf "):
        raise ValueError("Incomplete vehicle partition for " + spec["id"])
    body = _write(root, spec, spec["id"], records, opaque)
    glass = _write(root, spec, glass_mid, records, panes)
    return body, glass, dict(glass_mesh=glass_mid, glass_slots=list(panes),
                             opaque_faces=solid_count, glass_faces=pane_count,
                             source_obj=spec["obj_path"])


def _camera(scene, owners):
    ref = next(c for c in scene["cameras"] if c["id"] == "SaloonSide")
    target = owners[ref["focus_id"]]
    # Front passenger quarter. The near headlamp, windscreen and driver's
    # silhouette share the original passenger-side comparison car.
    angle = radians(target["bearing_deg"])
    x, y = target["position_en_m"][:2]
    front, right = 3.91, 2.48
    east = x + front * sin(angle) + right * cos(angle)
    north = y + front * cos(angle) - right * sin(angle)
    look = degrees(atan2(0.11 - right, 0.95 - front))
    return dict(ref, id="CarWindow", position_en_m=[east, north, 0.0],
                height_above_surface_m=1.365, bearing_deg=(target["bearing_deg"] + look) % 360.0,
                pitch_deg=-6.4, hfov_deg=54.0,
                description="Silver saloon windscreen, side glazing and clear front lamp cover")


def _glass_slots(spec, owners, mats):
    """Every instance sharing this body must agree on section opacity."""
    slots = spec["materials"]
    glass = [k for k in slots if mats[k].get("translucent_glass")]
    if not glass or len(glass) == len(slots):
        raise ValueError("Expected a mixed shell for " + spec["id"])
    for actor in owners:
        overrides = actor.get("material_overrides") or {}
        effective = [k for k in slots if mats[overrides.get(k, k)].get("translucent_glass")]
        if effective != glass or mats[actor["material"]].get("translucent_glass"):
            raise ValueError("Incompatible vehicle section override on " + actor["id"])
    return glass


def finish_carwindows(scene, folder):
    if scene.get("r67_carwindows") or not scene.get("r66_islandreach"):
        return
    root = Path(folder)
    specs = {mesh["id"]: mesh for mesh in scene["custom_meshes"]}
    actors = {a["id"]: a for cat in _CATEGORIES for a in scene.get(cat, [])}
    fleet = {actors[v["id"]]["mesh_id"] for v in scene["r06_traffic"]}
    targets = {k for k in fleet if k in _VANS or (k.startswith("R08_Car_") and "Drive" in k)}
    if len(targets) != 9 or not _VANS.issubset(targets):
        raise ValueError("Expected seven driving shells and two delivery vehicles")
    if any(c["id"] == "CarWindow" for c in scene["cameras"]):
        raise ValueError("Duplicate CarWindow camera")
    camera = _camera(scene, actors)
    users = defaultdict(list)
    for cat in _CATEGORIES:
        for actor in scene.get(cat, []):
            if actor.get("mesh_id") in targets:
                users[actor["mesh_id"]].append((cat, actor))
    models, links = {}, []
    changed = scene.setdefault("r67_meshes", [])
    normals = scene.setdefault("r09_import_normals", [])
    nanite = scene.setdefault("nanite_meshes", [])
    for mid in sorted(targets):
        spec = specs[mid]
        pane_mid = "R67_Glass_" + mid
        if pane_mid in specs or pane_mid in nanite:
            raise ValueError("Duplicate or Nanite pane mesh " + pane_mid)
        slots = _glass_slots(spec, (a for _, a in users[mid]), scene["materials"])
        body, glass, report = _partition(root, spec, pane_mid, slots)
        spec.update(body)
        scene["custom_meshes"].append(glass)
        models[mid] = dict(report, instances=len(users[mid]))
        for key in (mid, pane_mid):
            if key not in normals:
                normals.append(key)
            if key not in changed:
                changed.append(key)
        if mid not in nanite:
            nanite.append(mid)
        for cat, owner in users[mid]:
            uid = "R67_Panes_" + owner["id"]
            if uid in actors:
                raise ValueError("Duplicate pane actor " + uid)
            overrides = owner.get("material_overrides") or {}
            pane_overrides = {k: v for k, v in overrides.items() if k in slots}
            child = deepcopy(owner)
            child.update(id=uid, mesh_id=pane_mid, cast_shadow=False, tags=["R67_CarGlass"],
                         material=pane_overrides.get(slots[0], slots[0]),
                         material_overrides=pane_overrides)
            if pane_overrides:
                owner["material_overrides"] = {k: v for k, v in overrides.items() if k not in slots}
            scene[cat].append(child)
            links.append(dict(id=uid, parent=owner["id"]))
    scene["r67_car_glass"] = links
    scene["r67_carwindows"] = dict(models=models, instances=len(links))
    scene["cameras"].append(camera)
