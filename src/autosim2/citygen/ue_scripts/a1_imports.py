"""Content-checked reuse of generated UE packages for the A1 level.

Both the generated source and the persisted package must still match. A
missing/changed asset always takes the normal import path. The cache contains
no textures, meshes or credentials. Editor access is serialized by the launcher.
"""
from hashlib import sha256
import json
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
PROJECT=ROOT/"ue/AutoSim2City"
CONTENT=PROJECT/"Content/CityGen/A1"
INDEX=PROJECT/"Saved/AutoSim2/A1-imports-v1.json"


def digest(path):
    with path.open("rb") as f:
        h=sha256()
        for block in iter(lambda: f.read(1024*1024), b""):
            h.update(block)
        return h.hexdigest()


def package_name(scene,mid):
    suffix="R06" if mid in scene.get("nanite_meshes", []) else ""
    for v in range(9,43):
        if mid in scene.get("r%02d_meshes"%v,[]):
            suffix="R%02d"%v
    return "SM_"+mid+("_"+suffix if suffix else "")


def sections(m, folder):
    """Generated OBJ groups in file order, including disjoint uses of the same slot."""
    blocks=(folder/m["obj_path"]).read_bytes().count(b"usemtl ")
    return max(len(m["materials"]), blocks)


def records(scene,folder):
    """Include import options, material order and all generated input bytes."""
    normals={m.get("normal_texture_id") for m in scene["materials"].values()}
    masks={m.get("roughness_texture_id") for m in scene["materials"].values()}
    normals.update(m.get("detail_normal_id") for m in scene["materials"].values())
    masks.update(m.get("detail_id") for m in scene["materials"].values())
    for group,key in (("custom_meshes","obj_path"),("textures","path")):
        for m in scene[group]:
            mid=m["id"]
            if group=="textures":
                ref="Textures/T_"+mid
                flags=(mid in masks, mid in normals)
            else:
                ref="Meshes/"+package_name(scene,mid)
                flags=(mid in scene["nanite_meshes"],mid in scene["r09_import_normals"])
                # Multi-LOD transfers depend on other mesh packages.
                if mid.startswith("A1_Cycle"):
                    continue
                if flags[0] and sections(m, folder)>64:
                    continue
            target=CONTENT/(ref+".uasset")
            if not target.is_file():
                continue
            spec=json.dumps([m,flags],sort_keys=True).encode()
            yield (ref,group,mid,[sha256(spec).hexdigest(),digest(folder/m[key]),digest(target)])


def remember(scene,folder):
    data={ref:hashes for ref,_,_,hashes in records(scene,folder)}
    INDEX.parent.mkdir(parents=True,exist_ok=True)
    tmp=INDEX.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,indent=1),encoding="utf8")
    tmp.replace(INDEX)
    return len(data)


def prepare(scene,folder,ue):
    if not INDEX.is_file() or os.getenv("AS2_REIMPORT_ALL")=="1":
        return
    try:
        data=json.loads(INDEX.read_text("utf8"))
    except (ValueError,OSError):
        return
    found={"custom_meshes":{},"textures":{}}
    for ref,group,mid,hashes in records(scene,folder):
        if data.get(ref)==hashes:
            path="/Game/CityGen/A1/"+ref
            if ue.EditorAssetLibrary.does_asset_exist(path):
                cached=ue.load_asset(path)
                if cached is not None:
                    found[group][mid]=cached
    ue.log("AS2_REUSE meshes=%d textures=%d"%(len(found["custom_meshes"]),len(found["textures"])))
    return found
