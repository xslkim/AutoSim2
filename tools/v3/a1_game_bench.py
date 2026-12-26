"""Measure the running A1 map with Unreal's native frame profiler in -game mode."""
import argparse
import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import beijing as bj

def gpu_options():
    """Allow per-process DX12 serial compute for diagnostic replay. Keep VSM and Lumen."""
    return ["-DisableAsyncCompute"] if os.getenv("AS2_SERIAL_GPU") == "1" else []


def quality_settings():
    return ",".join("sg."+k+("Quality 3" if k=="AntiAliasing" else "Quality 2") for k in [
        "ViewDistance","AntiAliasing","Shadow","GlobalIllumination","Reflection","PostProcess",
        "Texture","Effects","Foliage","Shading"]) + ",r.Lumen.TranslucencyReflections.FrontLayer.Allow 1,r.Shadow.Virtual.NonNanite.Batch 0,r.Shadow.Virtual.NonNanite.IncludeInCoarsePages 0,"


def preview():
    exe = bj.UE_EDITOR_CMD.with_name("UnrealEditor.exe")
    if not exe.exists():
        exe = bj.UE_EDITOR_CMD
    args=[str(exe),str(bj.UE_PROJECT_PATH),bj.FINAL,"-game",*gpu_options(),"-nosplash","-NoSound",
          "-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False",
          "-DDC=InstalledNoZenLocalFallback","-windowed","-ResX=1600","-ResY=900","-NoLiveCoding",
          "-ExecCmds="+quality_settings()+"r.ScreenPercentage 100,t.MaxFPS 60"]
    subprocess.run(args, cwd=ROOT,check=True)


def run(name, count, warm, extra, fixed_shots=None, *, sequence_dir=None):
    folder=(bj.BATCH_ROOT/'perf'/name).resolve()
    if not folder.is_relative_to(bj.BATCH_ROOT/'perf'):
        raise ValueError(name)
    folder.mkdir(parents=True,exist_ok=True)
    project=bj.UE_PROJECT_PATH
    saved=project.parent/'Saved'
    def grab_files():
        return {p:p.stat().st_mtime_ns for p in list((saved/'Profiling/CSV').glob('*.csv'))+list((saved/'Screenshots').glob('*/*.png'))}
    before=grab_files()
    quality = quality_settings()
    args=[str(bj.UE_EDITOR_CMD),str(project),bj.FINAL,"-game",*gpu_options(),"-unattended","-nosplash","-NoSound",
          "-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False",
          "-DDC=InstalledNoZenLocalFallback","-RenderOffscreen","-windowed","-ResX=1920","-ResY=1080","-ForceRes","-NoVSync","-NoLiveCoding",
          "-csvCompression=0","-ExitAfterCsvProfiling","-stdout","-FullStdOutLogOutput",
          *(["-csvExecCmds="+str(warm//2)+":Shot,"+str(warm+count//2)+":Shot"] if name=="startup" else []),
          f"-ExecCmds=t.MaxFPS 0,{quality}r.ScreenPercentage 100,{extra}CSVProfile FRAMES={count+warm}"]
    (folder/'launch.json').write_text(json.dumps({'gpu_options':gpu_options()}),encoding='utf8')
    if fixed_shots:
        args.extend(("-UseFixedTimeStep","-FPS=24","-csvExecCmds="+",".join(str(n)+":Shot" for n in fixed_shots)))
    if sequence_dir is not None:
        if fixed_shots or warm or name == "startup" or not sequence_dir.is_dir():
            raise ValueError("Use a dedicated folder for fixed-step game frames")
        prefix = (sequence_dir.resolve() / "Play.png").as_posix()
        if any(c.isspace() or c in ',;"' for c in prefix) or any(sequence_dir.iterdir()):
            raise ValueError("Invalid or non-empty capture directory")
        # UE's CSV profiler accepts a repeating command at every display
        # frame. Keep this in a separate process from the uncapped benchmark.
        args.extend(("-UseFixedTimeStep", "-FPS=24"))
        args = subprocess.list2cmdline(args) + f' -csvExecCmds="r1:Shot filename={prefix}"'
    with (folder/"game.log").open("w",encoding="utf-8") as f, (folder/"gpu.csv").open("w") as gpu:
        sampler=subprocess.Popen(["nvidia-smi","--query-gpu=timestamp,name,utilization.gpu,memory.used,power.draw",
             "--format=csv,nounits","-lms","500"],stdout=gpu,stderr=subprocess.DEVNULL)
        try:
            timeout = max(240, 90 + len(fixed_shots or ()))
            subprocess.run(args,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=timeout,check=True)
        finally:
            sampler.terminate()
            sampler.wait(timeout=10)
    if sequence_dir is not None:
        return
    csv_file=None
    captures=0
    for p,t in sorted(grab_files().items(),key=lambda x:x[1]):
        if before.get(p)==t: continue
        if p.suffix.lower()=='.csv':
            csv_file=folder/'game.csv'
            shutil.copyfile(p,csv_file)
        elif p.suffix.lower()=='.png':
            shot=(f"tick_{fixed_shots[captures]:04d}.png" if fixed_shots else
                  ("frame.png" if captures==0 else "frame_late.png"))
            shutil.copyfile(p,folder/shot)
            captures+=1
    if fixed_shots:
        if captures!=len(fixed_shots):
            raise RuntimeError(f"Captured {captures} of {len(fixed_shots)} expected screenshots")
        return
    if not csv_file:
        raise RuntimeError("Missing frame log")
    summarize(folder, count, warm, extra)


def read_frames(stream):
    """Resolve counters by name and stop at UE's footer, not a column count."""
    rows = csv.reader(stream)
    head = next(rows)
    if "FrameTime" not in head:
        raise ValueError("Missing FrameTime column")
    names = [key for key in ("FrameTime", "GPUTime", "GameThreadTime",
                              "RenderThreadTime", "RHIThreadTime") if key in head]
    columns = [head.index(key) for key in names]
    data = []
    for row in rows:
        if not row:
            continue
        # UE can append counters during a take, then repeat the header
        # and write [HasHeaderRowAtEnd],1,... as its last record. That 1
        # must never become an extra 1 ms frame when FrameTime is second.
        if row[0] == "[HasHeaderRowAtEnd]":
            break
        if row[0] == head[0] and "FrameTime" in row:
            columns = [row.index(key) for key in names]
            continue
        try:
            data.append([float(row[col]) for col in columns])
        except (ValueError, IndexError) as exc:
            raise ValueError(f"Malformed UE frame at line {rows.line_num}") from exc
    samples = np.asarray(data, dtype=float).reshape(-1, len(names))
    if not np.isfinite(samples).all():
        raise ValueError("Invalid UE frame sample")
    return {key: samples[:, i] for i, key in enumerate(names)}


def summarize(folder, count, warm, extra):
    csv_file = folder / "game.csv"
    with csv_file.open('r',encoding='utf-8-sig') as f:
        samples=read_frames(f)
    ms=samples['FrameTime'][warm:]
    if not count-2<=len(ms)<=count or min(ms)<=0: raise ValueError((len(ms),count))
    stats=dict(map_sha256=bj.digest(bj.UMAP_FILE),configuration="UE Editor -game, -RenderOffscreen, 1920x1080",
               frames=len(ms),warmup=warm,seconds=round(sum(ms)/1000,3),fps=round(1000/ms.mean(),2),
               median_ms=round(np.median(ms),3),p95_ms=round(np.percentile(ms,95),3),p99_ms=round(np.percentile(ms,99),3),
               over_33_3ms=int(sum(ms>33.333)),over_50ms=int(sum(ms>50)),extra=extra)
    launch = folder / "launch.json"
    if launch.exists():
        stats.update(json.loads(launch.read_bytes()))
    for k in ['GPUTime','GameThreadTime','RenderThreadTime','RHIThreadTime']:
        if k in samples:
            stats[k]=round(np.median(samples[k][warm:]),3)
    stats["max_ms"]=round(float(max(ms)),3)
    with (folder/"gpu.csv").open("r") as gpu:
        samples=list(csv.reader(gpu))[1:]
        if samples:
            stats["adapter"]=samples[-1][1].strip()
            stats["adapter_max_used_MB"]=max(int(r[3]) for r in samples if len(r)>=4)
    print(json.dumps(stats))
    bj.save(folder/"perf.json",stats)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("name",nargs="?",help="Profile folder name")
    p.add_argument("--play",action="store_true",help="Open the live camera and traffic in a window")
    p.add_argument("--frames",type=int,default=900)
    p.add_argument("--warm",type=int,default=180)
    p.add_argument("--extra",default="")
    a=p.parse_args()
    with bj.lock():
        if a.play:
            preview()
        elif a.name:
            run(a.name,a.frames,a.warm,a.extra)
        else:
            p.error("Supply a run name or --play")
