"""Optional content-addressed input to an A1 day job.

A separate CPU worker generates a complete scene in an isolated output folder.
Only a manifest produced by that worker can take this path. Normal CLI builds
have no ticket and run unchanged. Recheck all inputs and all referenced files.
"""
from pathlib import Path
import hashlib
import json
import os
import shutil
import yaml

ROOT=Path(__file__).resolve().parents[2]
TILE=Path("city_ir/beijing/yizhuang_ronghua_01")


def digest(f):
    h=hashlib.sha256()
    with f.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1<<20),b""):
            h.update(chunk)
    return h.hexdigest()


def code_digest(f,versions):
    data=versions.get(f.resolve()) if versions else None
    if data is None:
        data=f.read_text(encoding="utf8")
    return hashlib.sha256(data.replace("\r\n","\n").encode("utf8")).hexdigest()


def fingerprint(version,versions=None):
    src=ROOT/"src/autosim2/citygen"
    files=[ROOT/"tools/beijing.py",ROOT/"tools/v3/a1_prebuilt.py"]
    for p in src.rglob("*.py"):
        if p.name.startswith("a1_r") and p.name[4:6].isdigit() and int(p.name[4:6])>version:
            continue
        if p.name in ("a1_imports.py","assemble_and_render.py"):
            continue
        files.append(p)
    result={f.relative_to(ROOT).as_posix():code_digest(f,versions) for f in files}
    for top in ("assets/street","configs/cities"):
        for f in (ROOT/top).rglob("*"):
            if f.is_file() and f.suffix.lower() not in (".log",".pyc"):
                result[f.relative_to(ROOT).as_posix()]=digest(f)
    return result


def inputs(scene):
    paths=["resolved.yaml",str(TILE/"manifest.json"),str(TILE/"scene.json")]
    for group,key in (("textures","path"),("custom_meshes","obj_path")):
        for m in scene[group]:
            path=Path(m[key])
            if path.is_absolute() or ".." in path.parts or path.parts[0] not in ("textures","meshes"):
                raise ValueError(path)
            paths.append(str(TILE/path))
    return sorted(set(paths))


def seal(batch,sources,scene):
    folder=batch/"prepared"
    if str(scene["level_name"])!="Beijing_Rongjing_A1":
        raise ValueError("Non A1 data")
    ticket=dict(batch=batch.name,sources=sources,
                assets={key:digest(folder/key) for key in inputs(scene)})
    path=batch/"prepared.tmp"
    path.write_text(json.dumps(ticket,indent=2),"utf8")
    path.replace(batch/"prepared.json")


def restore(batch,out,cfg):
    path=batch/"prepared.json"
    if not path.is_file() or out!=ROOT/"outputs/a1/day":
        return
    folder=batch/"prepared"
    try:
        ticket=json.loads(path.read_bytes())
        if ticket["batch"]!=batch.name or yaml.safe_load((folder/"resolved.yaml").read_text("utf8"))!=cfg:
            print("Prepared A1 input ignored: options differ",flush=True)
            return
        current=fingerprint(int(batch.name[1:]))
        if ticket["sources"]!=current:
            print("Prepared A1 input ignored: source change",flush=True)
            return
        scene=json.loads((folder/TILE/"scene.json").read_bytes())
        keys=inputs(scene)
        if sorted(ticket["assets"])!=keys or any(digest(folder/k)!=ticket["assets"][k] for k in keys):
            print("Prepared A1 input ignored: file change",flush=True)
            return
        manifest=json.loads((folder/TILE/"manifest.json").read_bytes())
        manifest["config_path"]=str((out/"resolved.yaml").relative_to(ROOT))
    except (ValueError,OSError,KeyError,TypeError,yaml.YAMLError):
        return
    # The launcher holds the A1 mutex. Publish each file only after its copy
    # has been verified, then replace the scene descriptor last.
    copied=0
    manifest_key=str(TILE/"manifest.json")
    scene_key=str(TILE/"scene.json")
    for k in [k for k in keys if k not in (scene_key,manifest_key)]+[manifest_key,scene_key]:
        target=out/k
        if target.is_file() and digest(target)==ticket["assets"][k] and k!=manifest_key:
            continue
        target.parent.mkdir(exist_ok=True,parents=True)
        tmp=target.with_name(target.name+".preparing")
        if k==manifest_key:
            tmp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n","utf8")
        else:
            shutil.copyfile(folder/k,tmp)
            if digest(tmp)!=ticket["assets"][k]:
                raise IOError(f"A1 copy mismatch for {k}")
        os.replace(tmp,target)
        copied+=1
    print(f"Verified prebuilt {batch.name}, {len(keys)} files, {copied} copied",flush=True)
    return out/TILE/"scene.json",scene
