"""Offline verification of the A1 R05 UE handoff. Never launches UE or reads private photos."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "outputs/a1/r05"
TILE = Path("outputs/a1/day/city_ir/beijing/yizhuang_ronghua_01")
MAP = Path("ue/AutoSim2City/Content/CityGen/A1/Maps/Beijing_Rongjing_A1.umap")
# Once superseded, use the frozen R05 packages rather than the current map.
NEXT = ROOT / "outputs/a1/r06"
R05_ROOT = NEXT / "backup" if (NEXT / "backup" / MAP).is_file() else ROOT
sys.path.insert(0, str(ROOT / "tools"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_text("utf8"))


def poses(cam):
    return {**{"roll_deg": 0.0}, **cam}


def regression(rebuild):
    result = {}
    checks = D / "_checks"
    if rebuild:
        import beijing as bj
        checks = bj.BATCH_ROOT / "_checks/r05_regression"
        with bj.lock():
            for name in ("r04", "r05"):
                bj.build("build", street_r05=name == "r05", street_r06=False, out_override=checks / name)
    for name, base in [("r04", D / "backup"), ("r05", R05_ROOT)]:
        prev = base / TILE
        dest = checks / name / "city_ir" / "beijing" / TILE.name
        files = [Path(m["obj_path"]).name for m in load(prev / "scene.json")["custom_meshes"]]
        check(len(set(files)) == 10, name + " meshes")
        result[name] = {f: sha(dest / "meshes" / f) == sha(prev / "meshes" / f) for f in files}
        check(all(result[name].values()), name + " mesh regression")
    return result


def main(rebuild):
    after = load(D / "after/camera.json")
    replay = load(D / "replay/camera.json")
    groups = {"../r04/after": 12, "before": 6, "after": 18, "replay": 7, "street": 0}
    pairs, diffs = [], {}
    for folder, n in groups.items():
        old = folder in ("before", "../r04/after")
        base = D / "backup" if old else R05_ROOT
        cam = load(D / folder / "camera.json")
        check(cam["map_sha256"] == sha(base / MAP), folder + " map")
        check(cam["scene_sha256"] == sha(base / TILE / "scene.json"), folder + " scene")
        check(cam["lighting"] == after["lighting"], folder + " lighting")
        check(len(cam["images"]) == n, folder + " image count")
        if n:
            check(cam["supersample"] == 2, folder + " supersampling")
        for key, expected in cam["images"].items():
            check(poses(cam["cameras"][key]) == poses(after["cameras"][key]), key + " camera")
            file = D / folder / (key + ".png")
            check(sha(file) == expected, str(file))
            with Image.open(file) as im:
                size = (960, 720) if key in ("fit64", "right2m") else (1920, 1080)
                check(im.size == size, key + " dimensions")
                im.verify()
            if old:
                pairs.append(key)
    check(sorted(pairs) == sorted(after["images"]), "coverage")
    for key in replay["images"]:
        with Image.open(D / "replay" / (key + ".png")) as a, Image.open(D / "after" / (key + ".png")) as b:
            delta = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
            diffs[key] = round(sum(ImageStat.Stat(delta).mean) / 3, 4)
    reports = {}
    for f in ("before/replay_report", "after/render_report", "after/calibration_render_report",
              "replay/replay_report", "street/walk_15_report_0000_0503_ss1"):
        r = load(D / (f + ".json"))
        log = Path(r["log_path"]).read_text("utf8", errors="ignore")
        check(r["ok"] and r["reloaded_ok"] and not r["duplicate_actor_labels"], f)
        check(r["manual_control"] == "Keep_Manual_A1", f + " manual marker")
        check("PCD3D_SM6" in log and ": Error:" not in log, f + " log")
        reports[f] = dict(lod0=r["total_scene_triangles_lod0"], actors=r["spawned_scene_actors"],
                          materials=r["total_defined_materials"], vsm_overflows=log.count("Non-Nanite Marking Job Queue overflow"),
                          manual_control=r["manual_control"], reload=True, duplicate_labels=[])
    mp4 = D / "street/A1-street.mp4"
    meta = load(D / "street/frames/frames_camera.json")
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                                     "-show_entries", "stream=codec_name,width,height,avg_frame_rate,duration,nb_read_frames",
                                     "-of", "json", str(mp4)])
    v = json.loads(probe)["streams"][0]
    check(sha(mp4) == meta["video_sha256"], "mp4 digest")
    check((int(v["nb_read_frames"]), v["width"], v["height"], v["avg_frame_rate"], float(v["duration"])) ==
          (504, 1280, 720, "24/1", 21.0), "video properties")
    route = load(D / "street/walk_15_route_0000_0503.json")
    check(sha(D / "street_route.json") == meta["route_sha256"], "route digest")
    check(len(route) == 504 and route == load(D / "street_route.json"), "poses exported by UE")
    distances = [math.dist(a[1:3], b[1:3]) for a, b in zip(route, route[1:])]
    check(max(abs(d - 1.5 / 24) for d in distances) < 0.000002, "path speed")
    for key, rec in meta["saved_key_frames"].items():
        check(sha(D / "street/frames" / (key + ".png")) == rec["sha256"], key + " frame")
    result = dict(status="verified_outputs_only", map_sha256=after["map_sha256"], scene_sha256=after["scene_sha256"],
                  comparison_cameras=pairs, fixed_lighting=True, replay_mean_abs_rgb_8bit=diffs, reports=reports,
                  video=v, video_sha256=sha(mp4), distance_m=round(sum(distances), 4),
                  mesh_regression=regression(rebuild), pending=["real_time_frame_cost", "P07", "P08", "recognition_test", "S01-S12"])
    ((NEXT / "recheck_r05.json") if R05_ROOT != ROOT else (D / "verification_r05.json")).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", "utf8")
    print("Verified", len(pairs), "fixed camera pairs,", len(diffs), "replays and", len(route), "video frames")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rebuild", action="store_true", help="Refresh both isolated CPU mesh sets before comparing")
    main(parser.parse_args().rebuild)
