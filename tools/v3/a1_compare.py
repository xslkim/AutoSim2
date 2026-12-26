"""Replay the saved A1 map at the actual calibration aspect. No bake, import or save."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from datetime import datetime

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import beijing as bj

VIEWS = ("fit64", "right2m")
BEFORE = ROOT / "outputs/v3/r02/before"
AFTER = bj.OUTPUT / "r02/after"
MAP = ROOT / "ue/AutoSim2City/Content/CityGen/A1/Maps/Beijing_Rongjing_A1.umap"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(phase):
    bj.run("check")
    baseline = phase == "before"
    dest = BEFORE if baseline else AFTER
    if baseline and (dest / "camera.json").exists():
        raise RuntimeError("R01 baseline already locked")
    with bj.lock():
        ir = bj.OUTPUT / "day/city_ir" / bj.TILE / "scene.json"
        scene = bj.read(ir)
        cams = {c["id"]: c for c in scene["cameras"] if c["id"] in VIEWS}
        if (scene["level_name"] != bj.LEVEL or set(cams) != set(VIEWS) or
                any(abs(c["aspect_ratio"] - 4/3) > 1e-6 for c in cams.values())):
            raise ValueError("Check A1 day IR and 4:3 camera definitions")
        if not baseline and cams != bj.read(BEFORE / "camera.json")["cameras"]:
            raise ValueError("Calibration cameras changed since baseline")
        start_hash = digest(MAP)
        job = dest.parent / "captures" / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        runner = bj.ue_runner
        runner.OUTPUTS_DIR = job
        runner.UE_SCRIPT_PATH = ROOT / "tools/ue_beijing.py"
        runner.LOOK_RESOLUTION["final"] = (960, 720)
        os.environ.update(AS2_LANE="A1", AS2_REPLAY="1", AS2_MAP=bj.FINAL)
        report = runner.run_ue_assemble_and_render(ir, "final", list(VIEWS), 2, 1200)
        if report["ue_map_path"] != bj.FINAL or not report["reloaded_ok"] or digest(MAP) != start_hash:
            raise RuntimeError("Replay failed or map changed during capture")
        if 'shaderplatform="PCD3D_SM6"' not in Path(report["log_path"]).read_text("utf8", errors="ignore"):
            raise RuntimeError("Expected SM6")
        dest.mkdir(parents=True, exist_ok=True)
        frames = {k: Path(report["final_outputs"][k]["path"]) for k in VIEWS}
        for path in frames.values():
            with Image.open(path) as image:
                if image.size != (960, 720):
                    raise ValueError("Wrong frame dimensions")
        if baseline:
            for k in ("A1", "C-near", "C", "A-near", "A", "B"):
                frames[k] = bj.OUTPUT / "day" / (k + ".png")
        for k, path in frames.items():
            shutil.copy2(path, dest / (k + ".png"))
        meta = dict(cameras=cams, map_sha256=start_hash, scene_sha256=digest(ir),
                    images={k: digest(path) for k, path in frames.items()},
                    replay_job=job.relative_to(ROOT).as_posix(), supersample=2)
        bj.save(job / "camera.json", meta)
        bj.save(dest / "camera.json", meta)
        print("Replay OK", dest, report["elapsed_s"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["before", "after"])
    capture(parser.parse_args().phase)
