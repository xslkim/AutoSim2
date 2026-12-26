"""Collect a complete cycle directly from UE -game, without editing the map.

The simulated frame interval is fixed. Use a1_game_bench for wall-clock times.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import a1_game_bench as bench


def encode(dst,first,n):
    out=dst/"A1-loop.mp4"
    # Never allow a stale capture in a partially filled range to pass as a take.
    seq=[dst/f"tick_{i:04d}.png" for i in range(first,first+n)]
    if not all(p.is_file() and p.stat().st_size>50000 for p in seq):
        raise ValueError("incomplete screenshot sequence")
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","24","-start_number",str(first),
                    "-i",str(dst/"tick_%04d.png"),"-frames:v",str(n),"-c:v","libx264",
                    "-threads","8","-pix_fmt","yuv420p","-crf","15","-preset","fast",
                    "-movflags","+faststart",str(out)],check=True)
    data=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
                "-show_entries","stream=width,height,duration,nb_frames,avg_frame_rate",
                "-of","json",str(out)]))["streams"][0]
    if (int(data["nb_frames"]),data["width"],data["height"])!=(n,1920,1080):
        raise ValueError(data)
    data.update(fixed_timestep=True,source="Unreal Editor -game, 24 Hz, sg.*Quality 2",
                sha256=hashlib.sha256(out.read_bytes()).hexdigest())
    bench.bj.save(dst/"clip.json",data)
    print(json.dumps(data))


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--name",default="full")
    ap.add_argument("--encode-only",action="store_true")
    ap.add_argument("--count",type=int,default=1152)
    args=ap.parse_args()
    first=120
    if not 1<=args.count<=1152 or not args.name.isalnum():
        raise ValueError("Use a new alphanumeric take name, with 1–1152 frames")
    ticks=tuple(range(first,first+args.count))
    folder=bench.bj.BATCH_ROOT/"perf"/args.name
    if not args.encode_only:
        with bench.bj.lock():
            if folder.exists():
                raise FileExistsError(folder)
            sha=bench.bj.digest(bench.bj.UMAP_FILE)
            bench.run(args.name,ticks[-1]+48,0,"",fixed_shots=ticks)
            if bench.bj.digest(bench.bj.UMAP_FILE)!=sha:
                raise RuntimeError("Map changed during capture")
            bench.bj.save(folder/"run.json",dict(map_sha256=sha,first=first,frames=args.count))
    run=bench.bj.read(folder/"run.json")
    if (run["first"],run["frames"])!=(first,args.count):
        raise ValueError("Wrong take length")
    encode(folder,first,args.count)


if __name__=="__main__":
    main()
