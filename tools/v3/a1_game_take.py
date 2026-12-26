"""Capture the level's active player camera in a fixed-step Unreal -game run."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

import a1_game_bench as bench

FPS = 24


def capture(name, start, frames):
    if not re.fullmatch(r"[A-Za-z0-9_]+", name):
        raise ValueError(name)
    if not (0 <= start <= 2304 and 1 <= frames <= 1152):
        raise ValueError((start, frames))
    root = bench.bj.BATCH_ROOT / "perf" / name
    target = root / "A1-game.mp4"
    if target.exists():
        raise FileExistsError(target)
    version = bench.bj.digest(bench.bj.UMAP_FILE)
    with TemporaryDirectory(prefix="a1_game_") as folder:
        tmp = Path(folder)
        if shutil.disk_usage(tmp).free < (frames + start + 32) * 7_000_000:
            raise OSError("Not enough temporary space for game frames")
        bench.run(name, start + frames + 6, 0, "", sequence_dir=tmp)
        shots = sorted(tmp.glob("Play*.png"))
        if len(shots) < start + frames:
            raise RuntimeError(
                f"Expected {start + frames} game frames, found {len(shots)}. Inspect {root / 'game.log'}"
            )
        seq = shots[start : start + frames]
        ids = [int(re.search(r"(\d+)$", p.stem).group(1)) for p in seq]
        if ids != list(range(ids[0], ids[0] + frames)):
            raise ValueError("Gap in game screenshot numbering")
        movie = tmp / "preview.mp4"
        # Read screenshots as a sequential PNG stream. No post-processing,
        # interpolation or frame retiming after capture.
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "image2pipe",
            "-framerate",
            str(FPS),
            "-vcodec",
            "png",
            "-i",
            "pipe:0",
            "-an",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "fast",
            "-crf",
            "15",
            "-movflags",
            "+faststart",
            str(movie),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            for p in seq:
                with p.open("rb") as src:
                    shutil.copyfileobj(src, proc.stdin)
        if proc.returncode:
            raise RuntimeError("Game video encoding failed")
        info = json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-count_frames",
                    "-select_streams",
                    "v:0",
                    "-show_entries",
                    "stream=width,height,nb_read_frames,avg_frame_rate",
                    "-of",
                    "json",
                    str(movie),
                ]
            )
        )["streams"][0]
        if (
            info["width"],
            info["height"],
            int(info["nb_read_frames"]),
            info["avg_frame_rate"],
        ) != (1920, 1080, frames, "24/1"):
            raise ValueError(info)
        if bench.bj.digest(bench.bj.UMAP_FILE) != version:
            raise RuntimeError("Map changed during the fixed-step take")
        for i in sorted({0, frames // 3, 2 * frames // 3, frames - 1}):
            shutil.copyfile(seq[i], root / f"game_{i:04d}.png")
        staging = target.with_suffix(".tmp.mp4")
        shutil.copyfile(movie, staging)
        staging.replace(target)
        data = dict(
            map_sha256=version,
            video_sha256=bench.bj.digest(target),
            source="UE Editor -game, RenderOffscreen, fixed 24 Hz; not a frame-time sample",
            settings=bench.quality_settings(),
            skipped=start,
            screenshots=len(shots),
            stream=info,
        )
        bench.bj.save(root / "game_take.json", data)
        print(target, info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", default="gameplay")
    parser.add_argument("--start", type=int, default=72)
    parser.add_argument("--frames", type=int, default=360)
    args = parser.parse_args()
    with bench.bj.lock():
        capture(args.name, args.start, args.frames)
