"""Host runner for offscreen UE 5.9 Hardware Ray-Traced Hit-Lighting Lumen GI capture on BeijingOlympic.
Reuses `tools/shangdi_polish/ue_capture_shangdi.py` (automatically switching to fast transient OBJ
capture for `baseline_ue` when `Beijing_Olympic_Main.umap` is not yet built, and persistent `.umap` for `rev_*`).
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

REPO_ROOT = Path(__file__).resolve().parents[2]
UE_CMD = Path(r"C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe")
UPROJECT = REPO_ROOT / "ue" / "BeijingOlympic" / "BeijingOlympic.uproject"
UMAP = REPO_ROOT / "ue" / "BeijingOlympic" / "Content" / "CityGen" / "Maps" / "Beijing_Olympic_Main.umap"
SCRIPT = REPO_ROOT / "tools" / "shangdi_polish" / "ue_capture_shangdi.py"
CAMERAS_JSON = REPO_ROOT / "outputs" / "olympic_polish" / "cameras.json"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--subdir", default="baseline_ue")
    ap.add_argument("--parcels", default="")
    ap.add_argument("--views", default="")
    ap.add_argument("--force-transient", action="store_true")
    args = ap.parse_args()

    if not CAMERAS_JSON.is_file():
        raise FileNotFoundError(f"Missing {CAMERAS_JSON}; run prepare_cameras.py first")

    out_root = CAMERAS_JSON.parent
    log_path = out_root / f"ue_cmd_{args.subdir}.log"
    env = os.environ.copy()
    env["AS2_SD_CAMERAS_JSON"] = str(CAMERAS_JSON)
    env["AS2_SD_OUT_SUBDIR"] = args.subdir
    env["AS2_SD_PARCELS"] = args.parcels
    env["AS2_SD_VIEWS"] = args.views
    if args.force_transient or (args.subdir == "baseline_ue" and not UMAP.is_file()):
        env["AS2_FORCE_TRANSIENT_ALL"] = "1"

    cmd = [
        str(UE_CMD),
        str(UPROJECT),
        "/Engine/Maps/Entry",
        f"-ExecutePythonScript={SCRIPT}",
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
        f"-abslog={log_path}",
    ]
    t0 = time.monotonic()
    print(f"[UE 5.9 OLYMPIC CAPTURE] Launching offscreen HWRT Lumen GI capture -> subdir={args.subdir}", flush=True)
    proc = subprocess.run(cmd, env=env, cwd=str(REPO_ROOT))
    dt = time.monotonic() - t0
    print(f"[UE 5.9 OLYMPIC CAPTURE] Exited with code {proc.returncode} in {dt:.1f}s", flush=True)

    rep_p = out_root / f"ue_capture_{args.subdir}_report.json"
    if rep_p.is_file():
        rep = json.loads(rep_p.read_text(encoding="utf-8"))
        print(f"  Rendered {rep.get('total_rendered')} images | GI={rep.get('global_illumination')} | CVars={rep.get('cvars')}")

    gi_off = out_root / f"gi_proof_{args.subdir}_off.png"
    gi_on = out_root / f"gi_proof_{args.subdir}_on.png"
    if gi_off.is_file() and gi_on.is_file():
        a = np.asarray(Image.open(gi_off), dtype=np.float32)[..., :3]
        b = np.asarray(Image.open(gi_on), dtype=np.float32)[..., :3]
        print(f"  HWRT Lumen GI proof mean |ON - OFF| = {float(np.mean(np.abs(b - a))):.2f} sRGB levels")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
