"""Check R67 car glazing against every body instance and the sampled UE take."""
from collections import Counter
import json
import math
from pathlib import Path
import re
import sys

if __package__:
    from .a1_check_motion import SCENE, capture_samples, require
else:
    from a1_check_motion import SCENE, capture_samples, require


def _index(rows, field, name):
    data = {row[field]: row for row in rows}
    require(len(data) == len(rows), f"Duplicate {name} {field}")
    return data


def _samples(report, children):
    if report is None:
        return 0, 0., 0.
    raw = json.loads(Path(report).read_bytes())
    frames = raw.get("car_glazing")
    expected = set(map(str, capture_samples(raw)))
    require(isinstance(frames, dict) and frames.keys() == expected,
            "Missing or unexpected car glazing frames")
    cm = deg = 0.
    for frame, rows in frames.items():
        require(isinstance(rows, dict) and rows.keys() == children,
                f"Missing or unexpected car glazing actors at frame {frame}")
        for uid, pair in rows.items():
            # A bound on each sample also rejects NaN, infinity and negative errors.
            require(isinstance(pair, list) and len(pair) == 2
                    and all(type(x) in (int, float) for x in pair)
                    and 0 <= pair[0] < .08 and 0 <= pair[1] < .1,
                    f"Car glazing drift at frame {frame} on {uid}: {pair} [cm, deg]")
            cm, deg = max(cm, pair[0]), max(deg, pair[1])
    return len(frames), cm, deg


def _materials(materials, actor, mesh, glass):
    slots = mesh["materials"]
    overrides = actor.get("material_overrides") or {}
    uid = actor["id"]
    require(slots and len(set(slots)) == len(slots) and overrides.keys() <= set(slots),
            f"Empty, duplicate or unbound material slots on {uid}")
    # The default material is UE's fallback if a slot cannot be resolved.
    for key in set(slots) | set(overrides.values()) | {actor["material"]}:
        mat = materials.get(key)
        require(mat and bool(mat.get("translucent_glass")) == glass,
                f"Missing or wrong material pass on {uid}: {key}")
        opacity = mat.get("opacity", 1.)
        require((0 < opacity < 1.) if glass else opacity == 1., f"Invalid opacity on {uid}: {key}")


def check(scene, report=None):
    categories = ("roads", "waterways", "landmarks", "buildings", "props", "vegetation")
    actors = [a for cat in categories for a in scene.get(cat, [])]
    props = _index(actors, "id", "actor")
    meshes = _index(scene["custom_meshes"], "id", "mesh")
    links = _index(scene.get("r67_car_glass", []), "parent", "glazing")
    # Include all queue, southwest handoff and northbound instances of
    # these bodies. Parked variants, the shuttle and the scooters are separate.
    fleet = {props[c["id"]]["mesh_id"] for c in scene["r06_traffic"]}
    bodies = {m for m in fleet if re.fullmatch(r"R08_Car_.+_Drive\d+|R18_Delivery_(19|29)", m)}
    require(bodies and bodies <= meshes.keys(), "Missing R06 car or delivery van source")
    parents = {uid: a["mesh_id"] for uid, a in props.items() if a.get("mesh_id") in bodies}
    require(links.keys() == parents.keys(), f"Car window coverage: {sorted(links.keys() ^ parents.keys())}")
    children = {link["id"] for link in links.values()}
    panes = {m for m in meshes if m.startswith("R67_Glass_")}
    actual = {uid for uid, a in props.items() if a.get("mesh_id") in panes or uid.startswith("R67_Panes_")}
    require(len(links) == len(children) and actual == children, "Duplicate, missing or orphaned glass actor")
    require(panes == {"R67_Glass_" + m for m in bodies}, "Missing or orphaned glass mesh")
    require(bodies <= set(scene["nanite_meshes"]) and panes.isdisjoint(scene["nanite_meshes"]),
            "Only opaque vehicle bodies may use Nanite")
    require((bodies | panes) <= set(scene["r67_meshes"]), "Unregistered R67 car mesh")
    require((bodies | panes) <= set(scene["r09_import_normals"]), "Missing car mesh normals")

    models = scene["r67_carwindows"]["models"]
    require(models.keys() == bodies and scene["r67_carwindows"]["instances"] == len(links),
            "Unexpected split model inventory")
    for mid, count in Counter(parents.values()).items():
        model = models[mid]
        glass = "R67_Glass_" + mid
        slots = meshes[glass]["materials"]
        required = {"r08_auto_glass", "r14_side"}
        if mid.startswith("R08_Car_"):
            required.update(("r14_smoke", "r29_optical_cover", "r35_ruby"))
        require(required <= set(slots) and model["glass_slots"] == slots,
                f"Missing or changed glass or light cover slots for {mid}")
        require(model["glass_mesh"] == glass and model["instances"] == count
                and model["opaque_faces"] > 0 and model["glass_faces"] > 0
                and len({model["source_obj"], meshes[mid]["obj_path"], meshes[glass]["obj_path"]}) == 3,
                f"Invalid split mesh or instance count for {mid}")

    fields = ("position_en_m", "bearing_deg", "pitch_deg", "roll_deg", "size_m")
    for uid, mid in parents.items():
        parent, child = props[uid], props[links[uid]["id"]]
        require(child["id"] == "R67_Panes_" + uid and child["mesh_id"] == "R67_Glass_" + mid,
                f"Wrong glass pairing on {uid}")
        require(parent["kind"] == child["kind"] == "mesh" and child["cast_shadow"] is False,
                f"Invalid glass actor or shadow mode on {uid}")
        transform = [*parent["position_en_m"], *parent["size_m"],
                     parent["bearing_deg"], parent["pitch_deg"], parent["roll_deg"]]
        require(len(parent["position_en_m"]) == len(parent["size_m"]) == 3
                and all(math.isfinite(v) for v in transform) and min(parent["size_m"]) > 0
                and all(parent[k] == child[k] for k in fields),
                f"Car window transform mismatch on {uid}")
        _materials(scene["materials"], parent, meshes[mid], False)
        _materials(scene["materials"], child, meshes[child["mesh_id"]], True)

    samples, cm, deg = _samples(report, children)
    return dict(links=len(links), body_meshes=len(bodies), ue_samples=samples, max_cm=cm, max_deg=deg)


if __name__ == "__main__":
    print(json.dumps(check(json.loads(SCENE.read_bytes()), sys.argv[1] if len(sys.argv) > 1 else None), indent=2))
