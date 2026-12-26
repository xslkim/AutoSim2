"""Verify versioned A1 mesh registrations, opaque materials and glazing links.

Compare two generated scene.json files before an Unreal import. This also
detects a same-path rewrite when the two assets are not the same file.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re


def _index(items, what):
    result = {entry["id"]: entry for entry in items}
    if len(result) != len(items):
        raise ValueError(f"Duplicate {what} identifier")
    return result


def _bytes(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").digest()


def _asset(folder, relative):
    p = (folder / relative).resolve(strict=True)
    if not p.is_relative_to(folder) or not p.is_file():
        raise ValueError(f"Expected a local model asset: {relative}")
    return p


def check(old_path, new_path, batch):
    if not re.fullmatch("r[0-9]+", batch):
        raise ValueError("Specify the current batch, such as r60")
    old_path, new_path = old_path.resolve(), new_path.resolve()
    old, new = (json.loads(path.read_bytes()) for path in (old_path, new_path))
    if old["level_name"] != new["level_name"] or new["level_name"] != "Beijing_Rongjing_A1":
        raise ValueError("Both scenes must be from the A1 map")
    meshes = _index(new["custom_meshes"], "mesh")
    prior = _index(old["custom_meshes"], "prior mesh")
    textures = _index(new["textures"], "texture")
    declared = new[batch+"_meshes"]
    if len(declared)!=len(set(declared)) or set(declared)-meshes.keys():
        raise ValueError(f"Invalid mesh list in {batch}")
    flags = ("nanite_meshes", "r09_import_normals")
    changed = set()
    for name, m in meshes.items():
        dest = _asset(new_path.parent, m["obj_path"])
        if any(key not in new["materials"] for key in m["materials"]):
            raise ValueError(f"Unknown slot on {name}")
        if m != prior.get(name) or any((name in old[k]) != (name in new[k]) for k in flags):
            changed.add(name)
            continue
        source = _asset(old_path.parent, prior[name]["obj_path"])
        if not dest.samefile(source) and _bytes(dest) != _bytes(source):
            changed.add(name)
    if changed-set(declared):
        raise ValueError(f"Unregistered mesh changes in {batch}: {sorted(changed-set(declared))}")
    for key, mat in new["materials"].items():
        if mat.get("translucent_glass"):
            continue
        if mat.get("normal_texture_id") or mat.get("roughness_texture_id"):
            for channel in ("texture_id", "normal_texture_id", "roughness_texture_id"):
                if channel=="roughness_texture_id" and not mat.get(channel):
                    continue
                if mat.get(channel) not in textures:
                    raise ValueError(f"{key} missing {channel} for the opaque material path")
    props = _index(new["props"], "prop")
    links = new.get("r60_train_glass", [])
    if new.get("r60_carriages") and len(links)!=1:
        raise ValueError("Train needs a single glazing child")
    for link in links:
        parent, child = props[link["parent"]], props[link["id"]]
        fields = ("position_en_m", "bearing_deg", "pitch_deg", "roll_deg", "size_m")
        if parent["id"]!=new["r17_metro"]["id"] or any(parent[k]!=child[k] for k in fields):
            raise ValueError("Metro glazing does not share its parent's transform")
        glass = child["mesh_id"]
        if glass in new["nanite_meshes"] or child["cast_shadow"] or not all(
            new["materials"][slot].get("translucent_glass") for slot in meshes[glass]["materials"]
        ):
            raise ValueError("Unexpected metro glass material, shadow or Nanite mode")
    return dict(batch=batch, changed=len(changed), registered=len(declared),
                meshes=len(meshes), textures=len(textures), metro_links=len(links))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch")
    parser.add_argument("previous", type=Path)
    parser.add_argument("current", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.previous, args.current, args.batch)))
