"""Detach the R14/R23 stationary heads in their exact, baked first poses.

All angular limits are deltas, in degrees. Positive azimuth is clockwise
from north and positive Unreal pitch raises the chin. The existing lean,
hand poses, device contacts and head tilt are already in the R28 vertices.
"""
from math import cos, radians, sin
from pathlib import Path

import numpy as np


# Keep the whitelisted actor names independent of all walking/vehicle rigs.
# Order the shelter trio first. Lowest pitch is limited by scarf clearance.
_LIMITS = {
    "Bench":       ((-13, 13), (-3, 10)),
    "Wait_14":     ((-10, 10), (-2, 8)),
    "Wait_15":     ((-17, 17), (-6, 6)),
    "Cafe":        ((-10, 10), (-2, 7)),
    "Server":      ((-8, 15), (-4, 6)),
    "Counter":     ((-8, 15), (-4, 6)),
    "Shopper":     ((-10, 10), (-2, 8)),
    "Takeaway":    ((-13, 13), (-5, 6)),
    "Exit":        ((-15, 15), (-5, 6)),
    "Reader":      ((-8, 8), (-1, 6)),
    "Wait_01":     ((-8, 8), (-1, 6)),
    "Wait_08":     ((-10, 10), (-2, 8)),
    "Wait_13":     ((-13, 13), (-3, 9)),
}

# A cup, a jacket and an apron can use the same materials as a hat or a
# face covering on a different actor. The phone and the bag stay in hand.
_WORN = {
    "Wait_01": {"r18_mask", "r18_elastic"},
    "Wait_15": {"r18_night", "r18_oat"},
    "Reader": {"r18_mask", "r18_elastic", "r18_oat"},
    "Exit": {"r18_rust", "r18_oat"},
}


def _pivot(role):
    # Same neck centre as R14 _append(...,look_down=True), transformed by
    # R23's seated torso pitch or the standing counter lean. Round the pivot
    # to the OBJ writer's .001 cm grid so the translation is lossless.
    stand = .078 + .865*cos(radians(12.))
    hip, pitch = {
        "Bench": (.574, -12.), "Cafe": (.608, -3.),
        "Counter": (.934, -2.), "Server": (.934, -7.),
        "Takeaway": (.934, -2.),
    }.get(role, (stand, 0.))
    a = radians(pitch)
    return [round(-.535*sin(a), 5), 0., round(hip+.535*cos(a), 5)]


def _read(path):
    header, *groups = path.read_text(encoding="utf8").split("\nusemtl ")
    records = [[], [], []]
    types = {"v": 0, "vt": 1, "vn": 2}
    for row in header.splitlines():
        kind = row.partition(" ")[0]
        if kind in types:
            records[types[kind]].append(row)
    slots = {}
    for group in groups:
        name, _, rows = group.partition("\n")
        refs = np.fromstring(rows.replace("f ", " ").replace("/", " "),
                             dtype=np.int32, sep=" ")
        if not len(refs) or len(refs)%9 or name in slots:
            raise ValueError(f"Invalid R28 OBJ group {name} in {path}")
        slots[name] = refs.reshape(-1,3)-1
    return records, slots


def _write(root, source, mid, records, slots, origin=None):
    """Keep triangle order and per-corner UV and normal values unchanged."""
    indices = np.concatenate(list(slots.values()))
    remapped = np.empty_like(indices)
    rel = f"meshes/{mid}.obj"
    with (root/rel).open("w", encoding="utf8", newline="\n") as out:
        out.write(f"# AutoSim2 R30 stationary commuter\no {mid}\n")
        for k, table in enumerate(records):
            ids, inv = np.unique(indices[:,k], return_inverse=True)
            remapped[:,k] = inv.ravel()+1
            if k == 0 and origin is not None:
                ox, oy, oz = (x*100. for x in origin)
                for j in ids:
                    x, y, z = map(float, table[j].split()[1:])
                    out.write(f"v {x-ox:.3f} {y-oy:.3f} {z-oz:.3f}\n")
            else:
                out.writelines(table[j]+"\n" for j in ids)
        offset = 0
        pattern = "f %d/%d/%d %d/%d/%d %d/%d/%d\n"
        for material, faces in slots.items():
            out.write(f"usemtl {material}\n")
            data = remapped[offset:offset+len(faces)].reshape(-1,9)
            out.writelines(pattern % tuple(row) for row in data.tolist())
            offset += len(faces)
    return dict(source, id=mid, obj_path=rel, materials=list(slots))


def _actor_parts(root, actor, source, role):
    if actor.get("roll_deg") or actor.get("pitch_deg") or len(set(actor["size_m"])) != 1:
        raise ValueError(f"Expected an upright uniformly scaled R28 actor: {actor['id']}")
    table, slots = _read(root/source["obj_path"])
    worn = _WORN.get(role, set())
    head = {k: v for k,v in slots.items() if k.startswith(
            ("r14_face_", "r14_eyes_", "r14_hair_", "r14_root_", "r14_lock_"))
            or k == "r14_acetate" or k in worn}
    body = {k: v for k,v in slots.items() if k not in head}
    overrides = actor.get("material_overrides", {})
    if not worn <= head.keys() or not overrides.keys() <= slots.keys():
        raise ValueError(f"Missing clothing slots on {actor['id']}")
    if not any(k.startswith("r14_face_") for k in head) or not body:
        raise ValueError(f"Incomplete stationary figure: {actor['id']}")
    origin = _pivot(role)
    torso_spec = _write(root, source, f"R30_{role}_body", table, body)
    head_spec = _write(root, source, f"R30_{role}_head", table, head, origin)
    scale = actor["size_m"][0]
    e, n, z = actor["position_en_m"]
    bearing = actor["bearing_deg"]
    az = radians(bearing)
    x, y, h = (v*scale for v in origin)
    at = [e+x*sin(az)-y*cos(az), n+x*cos(az)+y*sin(az), z+h]
    head_id = actor["id"]+"_head"
    moving = dict(actor, id=head_id, mesh_id=head_spec["id"], position_en_m=at,
                  tags=["R30_Head"], material_overrides={k:v for k,v in overrides.items() if k in head})
    actor.update(mesh_id=torso_spec["id"],
                 material_overrides={k:v for k,v in overrides.items() if k in body})
    yaw, pitch = _LIMITS[role]
    record = dict(id=actor["id"], body_id=actor["id"], head_id=head_id, role=role,
                  pivot_en_m=list(at), pivot_local_m=origin, scale=scale, bearing_deg=bearing,
                  pitch_deg=0., roll_deg=0., yaw_range_deg=list(yaw), pitch_range_deg=list(pitch))
    return torso_spec, head_spec, moving, record


def finish_waiters(scene, folder):
    """Register world-space head pivots without authoring any motion curves."""
    if "r30_waiters" in scene:
        return
    root = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    records = []
    for role in _LIMITS:
        aid = ("R14_" if role.startswith("Wait_") else "R23_Visitor_")+role
        actor = actors[aid]
        source = specs[actor["mesh_id"]]
        body, head, moving, record = _actor_parts(root,actor,source,role)
        scene["props"].append(moving)
        scene["custom_meshes"].extend((body,head))
        for name in ("r30_meshes","r09_import_normals"):
            entries = scene.setdefault(name,[])
            for mesh in (body,head):
                if mesh["id"] not in entries:
                    entries.append(mesh["id"])
        records.append(record)
    scene["r30_waiters"] = records
