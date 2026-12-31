"""Host orchestrator: prepare cameras.json & run UE 5.9 HWRT Lumen GI capture for BeijingWangjing.

Usage (from E:\\AutoSim2):
  python -B tools/wangjing_polish/run_ue_capture.py
  python -B tools/wangjing_polish/run_ue_capture.py --subdir baseline_ue --parcels wj-soho,wj-greenland
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
OUT_ROOT = REPO_ROOT / "outputs" / "wangjing_polish"


def compute_gi_delta() -> float:
    f_off = OUT_ROOT / "gi_proof_off.png"
    f_on = OUT_ROOT / "gi_proof_on.png"
    if not (f_off.is_file() and f_on.is_file()):
        return 0.0
    a = np.asarray(Image.open(f_off).convert("RGB"), dtype=np.float32)
    b = np.asarray(Image.open(f_on).convert("RGB"), dtype=np.float32)
    return round(float(np.abs(a - b).mean()), 2)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--subdir", default="baseline_ue")
    ap.add_argument("--parcels", default="", help="Optional comma-separated parcel IDs")
    ap.add_argument("--skip-prepare", action="store_true")
    args = ap.parse_args()

    if not args.skip_prepare:
        print("[STEP 1] Preparing cameras.json & ext parcel OBJ caches...", flush=True)
        subprocess.run([sys.executable, "-B", str(HERE / "prepare_cameras.py")], cwd=REPO_ROOT, check=True)

    cam_json = OUT_ROOT / "cameras.json"
    spec = json.loads(cam_json.read_bytes())
    rep_file = OUT_ROOT / f"ue_capture_{args.subdir}_report.json"
    log_file = OUT_ROOT / f"ue_capture_{args.subdir}.log"
    for p in (rep_file, log_file):
        if p.exists():
            p.unlink()

    ue_cmd = Path(os.getenv("UE_EDITOR_CMD", r"C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"))
    if not ue_cmd.exists():
        raise FileNotFoundError(f"UnrealEditor-Cmd.exe not found at {ue_cmd}")

    script_py = HERE / "ue_capture_baseline.py"
    engine_log = OUT_ROOT / f"ue_engine_{args.subdir}.log"
    cmd = [
        str(ue_cmd),
        spec["uproject_path"],
        "/Engine/Maps/Entry",
        f"-ExecutePythonScript={script_py}",
        "-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False",
        "-ini:Engine:[/Script/Engine.RendererSettings]:r.RayTracing=True,[/Script/Engine.RendererSettings]:r.Lumen.HardwareRayTracing=True,[/Script/Engine.RendererSettings]:r.Lumen.HardwareRayTracing.LightingMode=2,[/Script/Engine.RendererSettings]:r.DynamicGlobalIlluminationMethod=1,[/Script/Engine.RendererSettings]:r.ReflectionMethod=1,[/Script/Engine.RendererSettings]:r.SkinCache.CompileShaders=True",
        "-DDC=InstalledNoZenLocalFallback",
        "-RenderOffscreen",
        "-unattended",
        "-NoSound",
        "-nop4",
        "-nosplash",
        "-NoVSync",
        "-d3d12",
        "-stdout",
        "-FullStdOutLogOutput",
        f"-abslog={engine_log}",
    ]
    env = os.environ.copy()
    env["AS2_WJ_CAMERAS_JSON"] = str(cam_json)
    env["AS2_WJ_OUT_SUBDIR"] = args.subdir
    env["AS2_WJ_PARCELS"] = args.parcels
    env["PYTHONUTF8"] = "1"

    print(f"[STEP 2] Launching UE 5.9 HWRT Lumen GI capture ({args.subdir})...", flush=True)
    t0 = time.monotonic()
    with (OUT_ROOT / f"ue_stdout_{args.subdir}.log").open("wb") as out_f:
        res = subprocess.run(
            cmd,
            cwd=REPO_ROOT,
            env=env,
            stdout=out_f,
            stderr=subprocess.STDOUT,
            timeout=1800,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )

    if res.returncode != 0 or not rep_file.is_file():
        tail = log_file.read_text("utf-8", errors="replace")[-2500:] if log_file.is_file() else "No progress log"
        raise RuntimeError(f"UE 5.9 capture failed (rc={res.returncode}):\n{tail}")

    rep = json.loads(rep_file.read_bytes())
    gi_delta = compute_gi_delta()
    rep["gi_on_vs_off_mae_rgb255"] = gi_delta
    rep["host_wall_time_s"] = round(time.monotonic() - t0, 2)
    rep_file.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")

    missing = [r["file"] for r in rep["renders"] if not Path(r["file"]).is_file()]
    print(
        f"[DONE] Rendered {rep['total_rendered']} images in {rep['host_wall_time_s']}s | "
        f"GI-ON vs GI-OFF ΔRGB={gi_delta} | Missing={len(missing)} | CVars={rep.get('cvars')}",
        flush=True,
    )
    if missing:
        raise RuntimeError(f"Missing rendered files: {missing}")


if __name__ == "__main__":
    main()
