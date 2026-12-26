"""UE 5.9 serial runner for CityGen assembly, level saving, reopening, and rendering."""

from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image

from autosim2.citygen.builder import OUTPUTS_DIR, REPO_ROOT, UE_PROJECT_PATH

UE_EDITOR_CMD = Path(
    os.environ.get(
        "UE_EDITOR_CMD",
        r"C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe",
    )
)
UE_SCRIPT_PATH = Path(__file__).resolve().parent / "ue_scripts" / "assemble_and_render.py"

LOOK_RESOLUTION: dict[str, tuple[int, int]] = {
    "gray": (1280, 720),
    "final": (1920, 1080),
    "rebuild": (1920, 1080),
}


def _check_image_not_blank(img_path: Path) -> dict[str, float]:
    img = Image.open(img_path).convert("RGB")
    arr = np.asarray(img, dtype=np.float32)
    return {
        "width": float(img.width),
        "height": float(img.height),
        "mean_luma": float(arr.mean()),
        "std_luma": float(arr.std()),
        "max_val": float(arr.max()),
    }


def run_ue_assemble_and_render(
    scene_json_path: Path,
    look: str = "gray",
    views: Sequence[str] = ("A",),
    supersample: int = 2,
    timeout_s: int = 420,
) -> dict:
    """Invoke UE 5.9 headless commandlet to assemble, save, reopen, and render a CityIR scene.

    Uses 2x supersampling in UE SceneCapture2D and Lanczos downsampling via Pillow for crisp
    anti-aliased 16:9 PNG outputs (`1280x720` for gray, `1920x1080` for final/rebuild).
    """
    if not UE_EDITOR_CMD.exists():
        raise FileNotFoundError(f"UnrealEditor-Cmd.exe not found at {UE_EDITOR_CMD}")
    if not UE_PROJECT_PATH.exists():
        raise FileNotFoundError(f"UE project not found at {UE_PROJECT_PATH}")

    scene_data = json.loads(scene_json_path.read_text(encoding="utf-8"))
    city_id = scene_data["city_id"]
    tile_id = scene_data["tile_id"]

    target_w, target_h = LOOK_RESOLUTION.get(look, (1280, 720))
    render_w = target_w * supersample
    render_h = target_h * supersample

    out_dir = OUTPUTS_DIR / "renders" / city_id / tile_id / look
    raw_dir = out_dir / "_raw"
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    logs_dir = OUTPUTS_DIR / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    log_path = logs_dir / f"ue_{city_id}_{tile_id}_{look}_{stamp}.log"

    job_spec_path = raw_dir / "ue_job.json"
    report_path = out_dir / "render_report.json"
    job = {
        "scene_json": str(scene_json_path.resolve()),
        "look": "final" if look == "rebuild" else look,
        "output_look": look,
        "views": list(views),
        "raw_output_dir": str(raw_dir.resolve()),
        "report_path": str(report_path.resolve()),
        "render_width": render_w,
        "render_height": render_h,
        "target_width": target_w,
        "target_height": target_h,
    }
    job_spec_path.write_text(json.dumps(job, indent=2), encoding="utf-8")

    # Pass job path via env var so UE -ExecutePythonScript needs no quoting hacks
    env = os.environ.copy()
    env["AUTOSIM2_CITYGEN_JOB"] = str(job_spec_path.resolve())

    cmd = [
        str(UE_EDITOR_CMD),
        str(UE_PROJECT_PATH),
        f"-ExecutePythonScript={UE_SCRIPT_PATH}",
        # This process uses Unreal Python and does not need the editor MCP listener.
        "-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False",
        "-DDC=InstalledNoZenLocalFallback",
        "-unattended",
        "-nop4",
        "-nosplash",
        "-stdout",
        "-FullStdOutLogOutput",
        # Optional DX12 queue isolation for large camera cuts. Leave the
        # default unchanged and record the choice alongside the images.
        *(["-DisableAsyncCompute"] if env.get("AS2_SERIAL_GPU") == "1" else []),
    ]

    t0 = time.monotonic()
    with log_path.open("w", encoding="utf-8", errors="replace") as log_f:
        proc = subprocess.run(
            cmd,
            cwd=str(REPO_ROOT),
            env=env,
            stdout=log_f,
            stderr=subprocess.STDOUT,
            timeout=timeout_s,
            check=False,
        )
    elapsed = time.monotonic() - t0

    if proc.returncode != 0:
        tail = log_path.read_text(encoding="utf-8", errors="replace")[-3000:]
        raise RuntimeError(
            f"UE 5.9 exited with code {proc.returncode} after {elapsed:.1f}s. "
            f"Log: {log_path}\n--- LOG TAIL ---\n{tail}"
        )

    if not report_path.exists():
        tail = log_path.read_text(encoding="utf-8", errors="replace")[-3000:]
        raise RuntimeError(
            f"UE 5.9 did not write render report {report_path}. Log: {log_path}\n--- LOG TAIL ---\n{tail}"
        )

    report = json.loads(report_path.read_text(encoding="utf-8"))
    if not report.get("ok"):
        raise RuntimeError(f"UE 5.9 render failed: {report.get('error')}. Log: {log_path}")

    # Downsample raw supersampled PNGs -> final crisp PNGs & inspect stats
    final_outputs: dict[str, dict] = {}
    for view_id in views:
        raw_png = raw_dir / f"{view_id}.png"
        if not raw_png.exists():
            raise FileNotFoundError(f"Expected raw render missing: {raw_png} (log: {log_path})")
        final_png = out_dir / f"{view_id}.png"
        img = Image.open(raw_png).convert("RGB")
        if img.size != (target_w, target_h):
            img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
        img.save(final_png, format="PNG")
        stats = _check_image_not_blank(final_png)
        if stats["mean_luma"] < 5.0 or stats["std_luma"] < 2.0:
            raise RuntimeError(
                f"Rendered image {final_png} appears blank/black: {stats}. Log: {log_path}"
            )
        final_outputs[view_id] = {
            "path": str(final_png),
            "stats": stats,
        }

    # Clean up raw temporary images (keep ue_job.json only in report)
    for raw_file in raw_dir.glob("*.png"):
        try:
            raw_file.unlink()
        except OSError:
            pass

    report["gpu_options"] = [flag for flag in cmd if flag == "-DisableAsyncCompute"]
    report["elapsed_s"] = round(elapsed, 2)
    report["log_path"] = str(log_path)
    report["final_outputs"] = final_outputs
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report
