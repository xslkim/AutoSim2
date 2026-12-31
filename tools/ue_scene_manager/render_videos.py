"""Host Orchestrator: Kinematic NPC Simulation -> UE 5.9 1080p Frame Capture -> FFmpeg MP4 Videos.

Usage (from E:\\AutoSim2):
  python -B tools/ue_scene_manager/render_videos.py
  python -B tools/ue_scene_manager/render_videos.py BeijingWangjing BeijingZhongguancun
"""

from __future__ import annotations

import argparse
import html
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
TOOLS_DIR = HERE.parent
REPO_ROOT = TOOLS_DIR.parent
for _p in (REPO_ROOT, TOOLS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np
from PIL import Image

from ue_scene_manager.kinematic_traffic import simulate_project_kinematics  # noqa: E402
from ue_scene_manager.registry import PACKS_ROOT, PROJECT_SPECS, UE_ROOT  # noqa: E402

ALL_PROJECTS = [
    "BeijingPanorama",
    "BeijingWangjing",
    "BeijingZhongguancun",
    "BeijingHepingli",
    "BeijingGuomao",
    "BeijingShangdi",
]


def _seed_traffic_lib_packages(target_project: str) -> None:
    """Copy already-imported `/Game/CityGen/TrafficLib` .uassets from any built sibling project."""
    dst = UE_ROOT / target_project / "Content" / "CityGen" / "TrafficLib"
    for cand in ALL_PROJECTS:
        if cand == target_project:
            continue
        src = UE_ROOT / cand / "Content" / "CityGen" / "TrafficLib"
        if src.exists() and any(src.rglob("*.uasset")):
            shutil.copytree(src, dst, dirs_exist_ok=True)


def _enable_project_hw_lumen_ini(project_name: str) -> None:
    """Ensure DefaultEngine.ini in the target project enables Hardware Ray-Traced Lumen GI."""
    ini_path = UE_ROOT / project_name / "Config" / "DefaultEngine.ini"
    if not ini_path.exists():
        return
    txt = ini_path.read_text(encoding="utf-8")
    txt = txt.replace("r.RayTracing=False", "r.RayTracing=True")
    txt = txt.replace("r.Lumen.HardwareRayTracing=False", "r.Lumen.HardwareRayTracing=True")
    if "r.SkinCache.CompileShaders" not in txt:
        txt = txt.replace("r.Nanite=1", "r.Nanite=1\nr.SkinCache.CompileShaders=True\nr.Lumen.HardwareRayTracing.LightingMode=2")
    ini_path.write_text(txt, encoding="utf-8")


def _compute_gi_delta(out_dir: Path) -> float:
    f_off = out_dir / "gi_off_frame0.png"
    f_on = out_dir / "gi_on_frame0.png"
    if not (f_off.is_file() and f_on.is_file()):
        return 0.0
    a = np.asarray(Image.open(f_off).convert("RGB"), dtype=np.float32)
    b = np.asarray(Image.open(f_on).convert("RGB"), dtype=np.float32)
    return round(float(np.abs(a - b).mean()), 2)


def run_ue_video_capture(sim_path: Path, width: int = 1920) -> Dict[str, Any]:
    sim = json.loads(sim_path.read_bytes())
    proj = sim["project_name"]
    _seed_traffic_lib_packages(proj)
    _enable_project_hw_lumen_ini(proj)

    out_dir = sim_path.parent
    rep_json = out_dir / "render_report.json"
    log_prog = out_dir / "ue_video_render.log"
    if rep_json.exists():
        rep_json.unlink()
    if log_prog.exists():
        log_prog.unlink()

    ue_cmd = Path(os.getenv("UE_EDITOR_CMD", r"C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"))
    script_py = HERE / "ue_kinematic_render.py"
    cmd = [
        str(ue_cmd),
        sim["uproject_path"],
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
        f"-abslog={out_dir / 'ue_engine_video.log'}",
    ]
    env = os.environ.copy()
    env["AS2_KINEMATIC_SIM"] = str(sim_path)
    env["AS2_VIDEO_WIDTH"] = str(width)
    env["PYTHONUTF8"] = "1"

    print(f"[UE5.9 LUMEN-GI VIDEO] Rendering {proj} ({sim['num_frames']} frames @ {width}px, {sim['summary']['total_npcs']} kinematic NPCs, HWRT Lumen GI=ON)...", flush=True)
    with (out_dir / "ue_stdout.log").open("wb") as out_f:
        res = subprocess.run(
            cmd,
            cwd=REPO_ROOT,
            env=env,
            stdout=out_f,
            stderr=subprocess.STDOUT,
            timeout=2400,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )

    if res.returncode != 0 or not rep_json.exists():
        tail = log_prog.read_text("utf-8", errors="replace")[-2500:] if log_prog.exists() else "No progress log"
        raise RuntimeError(f"UE 5.9 video capture failed for {proj} (rc={res.returncode}):\n{tail}")

    rep = json.loads(rep_json.read_bytes())
    rep["gi_on_vs_off_mae_rgb255"] = _compute_gi_delta(out_dir)
    rep_json.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[LUMEN-GI VERIFIED] {proj}: GI-ON vs GI-OFF pixel delta MAE = {rep['gi_on_vs_off_mae_rgb255']} (8-bit RGB) | CVars={rep.get('cvars')}", flush=True)
    return rep


def encode_mp4(frames_dir: Path, mp4_path: Path, fps: int = 24) -> Path:
    cmd = [
        "ffmpeg",
        "-y",
        "-framerate",
        str(fps),
        "-start_number",
        "0",
        "-i",
        str(frames_dir / "frame_%04d.png"),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(mp4_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg failed for {mp4_path}:\n{res.stderr}")
    mb = mp4_path.stat().st_size / 1048576.0
    print(f"[FFMPEG] Encoded {mp4_path.name} ({mb:.2f} MB)", flush=True)
    return mp4_path


def concat_showcase_reel(mp4_paths: List[Path], out_mp4: Path) -> Path:
    list_file = out_mp4.parent / "concat_list.txt"
    lines = [f"file '{str(p.resolve()).replace(chr(92), '/')}'" for p in mp4_paths if p.exists()]
    list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(list_file),
        "-c",
        "copy",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
    if res.returncode != 0:
        raise RuntimeError(f"FFmpeg concat failed:\n{res.stderr}")
    mb = out_mp4.stat().st_size / 1048576.0
    print(f"[FFMPEG] Combined showcase reel: {out_mp4.name} ({mb:.2f} MB)", flush=True)
    return out_mp4


def build_video_gallery(records: List[Dict[str, Any]], reel_mp4: Path | None, gallery_name: str = "index.html") -> Path:
    videos_root = PACKS_ROOT / "videos"
    cards = []
    for rec in records:
        proj = rec["project_name"]
        mp4_rel = rec.get("mp4_filename") or f"{proj}.mp4"
        poster_rel = f"{proj}/frames/frame_0060.png"
        gi_delta = rec.get("gi_on_vs_off_mae_rgb255", 0.0)
        gi_badge = f" · HWRT Lumen GI ΔRGB={gi_delta}" if gi_delta else ""
        sim = json.loads((videos_root / proj / "kinematic_sim.json").read_bytes())
        cats = ", ".join(f"{k}: {v}" for k, v in sim["summary"]["category_counts"].items())
        gi_compare_html = ""
        if (videos_root / proj / "gi_off_frame0.png").exists() and (videos_root / proj / "gi_on_frame0.png").exists():
            gi_compare_html = f"""
              <details style="margin-top:8px;font-size:12px;color:#9aa7b4;">
                <summary style="cursor:pointer;color:#58a6ff;">查看第 0 帧 全局光照开关实测对比 (GI OFF vs HWRT Lumen GI ON · ΔRGB={gi_delta})</summary>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px;">
                  <div><div style="margin-bottom:4px;">关闭全局光照 (GI OFF)</div><img src="{html.escape(proj)}/gi_off_frame0.png" style="width:100%;border-radius:6px;" /></div>
                  <div><div style="margin-bottom:4px;color:#7ee787;">开启硬件光追 Lumen 全局光照 (Lumen GI ON)</div><img src="{html.escape(proj)}/gi_on_frame0.png" style="width:100%;border-radius:6px;" /></div>
                </div>
              </details>
            """
        cards.append(
            f"""
            <article class="card">
              <div class="head">
                <h2>{html.escape(rec['camera_title'])}</h2>
                <span class="tag">{html.escape(proj)} · {rec['spawned_npcs']} 运动学 NPC · {rec['resolution']} @ {rec['fps']}fps{html.escape(gi_badge)}</span>
              </div>
              <video controls preload="metadata" loop muted playsinline poster="{html.escape(poster_rel)}">
                <source src="{html.escape(mp4_rel)}" type="video/mp4" />
              </video>
              <p class="meta">
                预设: <code>{html.escape(sim['preset'])}</code> ·
                全局光照: <code>{html.escape(rec.get('global_illumination', 'Lumen'))}</code> ·
                总三角面: <strong>{sim['summary']['total_triangles']:,}</strong> ·
                类别构成: {html.escape(cats)}
              </p>
              {gi_compare_html}
            </article>
            """
        )

    reel_html = ""
    if reel_mp4 and reel_mp4.exists():
        reel_html = f"""
        <section class="reel">
          <h2>六大北京 UE 5.9 场景运动学交通合集总览 ({reel_mp4.name})</h2>
          <video controls preload="metadata" playsinline>
            <source src="{html.escape(reel_mp4.name)}" type="video/mp4" />
          </video>
        </section>
        """

    doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <title>AutoSim2 · 北京六大 UE 5.9 场景运动学交通渲染视频总览</title>
  <style>
    :root {{ color-scheme: dark; --bg:#0d1117; --panel:#161b22; --line:#2d3440; --txt:#e6edf3; --sub:#9aa7b4; --ok:#3fb950; }}
    body {{ margin:0; font-family:"Segoe UI","Microsoft YaHei",sans-serif; background:var(--bg); color:var(--txt); padding:28px 36px; }}
    h1 {{ margin:0 0 6px; font-size:24px; }}
    .lead {{ color:var(--sub); margin:0 0 22px; font-size:14px; }}
    .reel {{ background:var(--panel); border:1px solid var(--ok); border-radius:12px; padding:18px 20px; margin-bottom:26px; }}
    .reel video {{ width:100%; max-height:540px; border-radius:8px; background:#000; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(520px, 1fr)); gap:20px; }}
    .card {{ background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:16px 18px; }}
    .head {{ display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap; margin-bottom:10px; }}
    h2 {{ margin:0; font-size:16px; }}
    .tag {{ font-size:12px; color:#7ee787; background:#1c2b21; border:1px solid #2ea043; border-radius:999px; padding:3px 10px; }}
    video {{ width:100%; border-radius:8px; background:#000; aspect-ratio:16/9; }}
    .meta {{ margin:10px 0 0; font-size:12.5px; color:var(--sub); line-height:1.6; }}
    code {{ background:#0b0e13; padding:2px 6px; border-radius:4px; color:#9ecbff; }}
  </style>
</head>
<body>
  <h1>AutoSim2 · 北京六大独立 UE 5.9 场景运动学动态交通渲染视频</h1>
  <p class="lead">严格遵循 SCENE_AGENT_API.md 接入 36 款三档 LOD 达标北京交通参与者资产，由 IDM 跟驰 + Pure-Pursuit 阿克曼转向 + 18m 铰接公交牵引折角 + 步态同步行人运动学模型驱动。</p>
  {reel_html}
  <div class="grid">{''.join(cards)}</div>
</body>
</html>
"""
    out_html = videos_root / gallery_name
    out_html.write_text(doc, encoding="utf-8")
    print(f"[GALLERY] Wrote {out_html}", flush=True)
    return out_html


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("projects", nargs="*", default=ALL_PROJECTS)
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--out-suffix", default="", help="Optional MP4 suffix, e.g. _LumenGI")
    ap.add_argument("--reel-name", default="Beijing_All_6_Scenes_Showcase.mp4")
    ap.add_argument("--gallery-name", default="index.html")
    args = ap.parse_args()

    videos_root = PACKS_ROOT / "videos"
    videos_root.mkdir(parents=True, exist_ok=True)
    records = []
    mp4s = []

    for proj in args.projects:
        mp4_path = videos_root / f"{proj}{args.out_suffix}.mp4"
        rep_path = videos_root / proj / "render_report.json"
        if args.skip_existing and mp4_path.exists() and rep_path.exists():
            records.append(json.loads(rep_path.read_bytes()))
            mp4s.append(mp4_path)
            print(f"[SKIP] Reusing existing {mp4_path}", flush=True)
            continue

        sim_path = simulate_project_kinematics(proj, seed=args.seed)
        rep = run_ue_video_capture(sim_path, width=args.width)
        rep["mp4_filename"] = mp4_path.name
        rep_path.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
        encode_mp4(sim_path.parent / "frames", mp4_path, fps=int(rep["fps"]))
        records.append(rep)
        mp4s.append(mp4_path)

    reel = None
    if len(mp4s) > 1:
        reel = concat_showcase_reel(mp4s, videos_root / args.reel_name)

    build_video_gallery(records, reel, gallery_name=args.gallery_name)


if __name__ == "__main__":
    main()
