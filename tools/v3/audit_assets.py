"""Read-only historical OBJ audit. Run with python tools/v3/audit_assets.py."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TILES = {
    "bj": "beijing/yizhuang_ronghua_01",
    "gs": "suzhou/gusu_pingjiang_01",
    "sip": "suzhou/sip_xinggang_01",
}
CHANNELS = {"base_color": "texture_id", "normal": "normal_texture_id",
            "roughness": "roughness_texture_id"}


def read_obj(path):
    triangles, used, active = 0, set(), ""
    with path.open(encoding="utf-8-sig") as stream:
        for line in stream:
            line = line.lstrip()
            if line.startswith(("usemtl ", "usemtl\t")):
                active = line[6:].partition("#")[0].strip()
            elif line.startswith(("f ", "f\t")):
                n = len(line.partition("#")[0].split()) - 1
                if n >= 3:
                    triangles += n - 2
                    used.add(active or "<no usemtl>")
    return triangles, used


def audit(path):
    scene = json.loads(path.read_text(encoding="utf-8-sig"))
    specs = scene["materials"]
    textures = {t["id"]: path.parent / t["path"] for t in scene["textures"]}
    objects = {m["obj_path"] for m in scene["custom_meshes"]}
    used, groups = set(), {}
    for obj in sorted(objects):
        count, ids = read_obj(path.parent / obj)
        groups[obj] = {"triangles": count, "usemtl_on_faces": sorted(ids)}
        used.update(ids)

    bound = used & specs.keys()
    channels = {}
    for channel, key in CHANNELS.items():
        refs = {m: specs[m][key] for m in bound if specs[m].get(key)}
        valid = {t for t in refs.values() if t in textures and textures[t].is_file()}
        channels[channel] = {
            "materials_with_file": sum(t in valid for t in refs.values()),
            "unique_files": len({textures[t] for t in valid}),
            "missing_texture_ids": sorted(set(refs.values()) - valid),
        }
    return {
        "status": "ok",
        "obj_count": len(groups),
        "triangles": sum(g["triangles"] for g in groups.values()),
        "bound_materials": len(bound),
        "unknown_materials": sorted(used - specs.keys()),
        "channels": channels,
        "groups": dict(sorted(groups.items(), key=lambda x: -x[1]["triangles"])),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work-root", type=Path, help="Optional path to historical worktrees for a full re-audit")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/v3/assets.json")
    args = parser.parse_args()
    report = {
        "scope": "Historical OBJ diagnostics only. SIP is rejected and excluded from production.",
        "method": "Only scene.custom_meshes, usemtl on faces and matching scene materials. "
                  "Channels count existing referenced files, without verifying UE shader bindings, "
                  "visibility or screen coverage. Polygons count as n-2 triangles.",
        "samples": {},
    }
    for lane, tile in TILES.items():
        if args.work_root is not None:
            scene = args.work_root / lane / "outputs/parallel" / lane / "city_ir" / tile / "scene.json"
        elif lane == "bj":
            scene = ROOT / "outputs/baseline/bj/city_ir" / tile / "scene.json"
        else:
            # Keep paused/rejected assets outside the active UE project.
            source = ROOT / "outputs/baseline/historical_assets.json"
            previous = json.loads(source.read_text(encoding="utf-8"))["samples"][lane]
            report["samples"][lane] = dict(previous, status="archived_snapshot")
            print(f"{lane}: archived audit only (not re-imported)")
            continue
        row = report["samples"][lane] = {"scene": scene.as_posix()}
        try:
            row.update(audit(scene))
        except (OSError, ValueError, KeyError) as error:
            row.update(status="skipped", reason=str(error))
            print(f"{lane}: skipped: {error}")
            continue
        maps = "/".join(str(c["materials_with_file"]) for c in row["channels"].values())
        print(f"{lane}: {row['obj_count']} OBJ, {row['triangles']:,} tris, "
              f"{row['bound_materials']} materials, base/normal/roughness {maps}")
        for channel, counts in row["channels"].items():
            if counts["missing_texture_ids"]:
                print(f"  {channel}: skipped missing textures {counts['missing_texture_ids']}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
