#!/usr/bin/env python3
r"""
AutoSim2 BL — 4K Raw Frame Stability Analyzer (Ticks 64, 96, 128) & Lanczos 1080p Downsampler.

Verifies:
  1. Presence and 3840x2160 resolution of frames 0064, 0096, 0128 for Views A, C, and shift.
  2. Exposure & temporal convergence across frames 64 -> 96 -> 128 (Lumen GI / Reflections / Fixed EV100).
  3. Retains `SEQ_<view>.0064.png`, `.0096.png`, `.0128.png` and `<view>_3840x2160.png` in `outputs/parallel/bl/raw/`,
     pruning intermediate scratch frames so `raw/` stays compact and auditable.
  4. Applies high-precision Lanczos (`Image.Resampling.LANCZOS`) supersample filtering from 3840x2160 -> 1920x1080
     to produce `outputs/parallel/bl/renders/{A,C,shift}.png`.
  5. Measures horizontal parallax delta between `A.png` and `shift.png`.
  6. Writes `outputs/parallel/bl/logs/frame_stability_report.json`.
"""

from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path
from typing import Any, Dict

import numpy as np
from PIL import Image


def analyze_image(arr: np.ndarray) -> Dict[str, float]:
    rgb = arr[..., :3].astype(np.float32)
    lum = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
    return {
        "mean_luma_0_255": round(float(np.mean(lum)), 4),
        "median_luma_0_255": round(float(np.median(lum)), 4),
        "p05_luma": round(float(np.percentile(lum, 5)), 4),
        "p95_luma": round(float(np.percentile(lum, 95)), 4),
        "highlight_clip_ratio_gt252": round(float(np.mean(lum > 252.0)), 6),
        "shadow_crush_ratio_lt3": round(float(np.mean(lum < 3.0)), 6),
    }


def frame_diff_metrics(a: np.ndarray, b: np.ndarray) -> Dict[str, float]:
    da = a[..., :3].astype(np.float32) - b[..., :3].astype(np.float32)
    mad = float(np.mean(np.abs(da)))
    rmse = float(np.sqrt(np.mean(da * da)))
    psnr = 99.0 if rmse < 1e-4 else float(20.0 * math.log10(255.0 / rmse))
    return {
        "mean_abs_diff_0_255": round(mad, 5),
        "rmse_0_255": round(rmse, 5),
        "psnr_db": round(psnr, 3),
    }


def process_renders(raw_dir: Path, renders_dir: Path, report_out: Path, prune_intermediate: bool = True) -> Dict[str, Any]:
    renders_dir.mkdir(parents=True, exist_ok=True)
    report_out.parent.mkdir(parents=True, exist_ok=True)

    views = ("A", "C", "shift")
    check_ticks = (64, 96, 128)
    keep_names = set()

    view_reports: Dict[str, Any] = {}
    final_1080p_arrays: Dict[str, np.ndarray] = {}

    for vid in views:
        seq_prefix = f"SEQ_{vid}"
        tick_arrays: Dict[int, np.ndarray] = {}
        tick_stats: Dict[str, Any] = {}

        for tick in check_ticks:
            fname = f"{seq_prefix}.{tick:04d}.png"
            fpath = raw_dir / fname
            if not fpath.exists():
                raise FileNotFoundError(f"Missing required diagnostic frame: {fpath}")
            keep_names.add(fname)
            im = Image.open(fpath)
            if im.size != (3840, 2160):
                raise ValueError(f"Expected 3840x2160 raw frame for {fname}, got {im.size}")
            arr = np.asarray(im.convert("RGB"))
            tick_arrays[tick] = arr
            tick_stats[str(tick)] = analyze_image(arr)

        # Copy stable frame 128 to canonical `<view>_3840x2160.png` and Lanczos downsample to 1920x1080
        src_128 = raw_dir / f"{seq_prefix}.0128.png"
        canon_4k_name = f"{vid}_3840x2160.png"
        canon_4k_path = raw_dir / canon_4k_name
        shutil.copy2(src_128, canon_4k_path)
        keep_names.add(canon_4k_name)

        im_4k = Image.open(canon_4k_path).convert("RGB")
        im_1080 = im_4k.resize((1920, 1080), resample=Image.Resampling.LANCZOS)
        out_1080_path = renders_dir / f"{vid}.png"
        im_1080.save(out_1080_path, format="PNG", optimize=False)
        final_1080p_arrays[vid] = np.asarray(im_1080)

        d_64_96 = frame_diff_metrics(tick_arrays[64], tick_arrays[96])
        d_96_128 = frame_diff_metrics(tick_arrays[96], tick_arrays[128])
        luma_drift = abs(tick_stats["128"]["mean_luma_0_255"] - tick_stats["64"]["mean_luma_0_255"])

        view_reports[vid] = {
            "raw_4k_path": str(canon_4k_path.relative_to(raw_dir.parents[3])).replace("\\", "/"),
            "final_1080p_path": str(out_1080_path.relative_to(raw_dir.parents[3])).replace("\\", "/"),
            "raw_resolution": [3840, 2160],
            "output_resolution": [1920, 1080],
            "supersample_filter": "Lanczos",
            "frame_stats": tick_stats,
            "convergence_64_to_96": d_64_96,
            "convergence_96_to_128": d_96_128,
            "luma_drift_64_to_128": round(luma_drift, 5),
            "exposure_stable": luma_drift < 1.5,
        }

    if prune_intermediate:
        for p in raw_dir.glob("SEQ_*.png"):
            if p.name not in keep_names:
                p.unlink(missing_ok=True)

    # Parallax comparison between A and shift (2.0m East translation)
    parallax_a_vs_shift = frame_diff_metrics(final_1080p_arrays["A"], final_1080p_arrays["shift"])

    summary = {
        "schema": "citygen.bl.frame_stability_report.v1",
        "frame_checks": list(check_ticks),
        "all_views_exposure_stable": all(v["exposure_stable"] for v in view_reports.values()),
        "parallax_A_vs_shift": parallax_a_vs_shift,
        "views": view_reports,
    }
    report_out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"[postprocess_renders] Wrote 1920x1080 Lanczos PNGs to {renders_dir} & report to {report_out}")
    for vid, vr in view_reports.items():
        print(
            f"  View {vid:5s}: luma(64/96/128)="
            f"{vr['frame_stats']['64']['mean_luma_0_255']:.2f}/"
            f"{vr['frame_stats']['96']['mean_luma_0_255']:.2f}/"
            f"{vr['frame_stats']['128']['mean_luma_0_255']:.2f} "
            f"PSNR(96->128)={vr['convergence_96_to_128']['psnr_db']:.2f}dB"
        )
    return summary


def main() -> int:
    repo_root = Path(__file__).resolve().parents[2]
    out_bl = repo_root / "outputs" / "parallel" / "bl"
    raw_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else (out_bl / "raw")
    renders_dir = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else (out_bl / "renders")
    report_path = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else (out_bl / "logs" / "frame_stability_report.json")
    process_renders(raw_dir, renders_dir, report_path, prune_intermediate=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
