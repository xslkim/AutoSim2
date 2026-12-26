"""Index local A1 video and photo references without changing originals or publishing them."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import subprocess

DEFAULT = Path("E:/AutoSim2-input/A1")
VIDEO = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm", ".mts"}
PHOTO = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sample(video, dest):
    # The 2 Hz proxy is for selection. Use source PTS for measurements.
    dest.mkdir(parents=True, exist_ok=True)
    pattern = dest / "%06d.jpg"
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(video),
           "-map", "0:v:0", "-an", "-sn", "-vf",
           "fps=2,scale=1280:1280:force_original_aspect_ratio=decrease:force_divisible_by=2",
           "-q:v", "2", "-start_number", "0", str(pattern)]
    subprocess.run(cmd, check=True)
    count = len(list(dest.glob("*.jpg")))
    if not count:
        raise ValueError("No preview frames produced")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT)
    args = parser.parse_args()
    root = args.input.resolve()
    if not root.is_dir():
        parser.error(f"Missing intake directory {root}")
    out = root.parent / (root.name + "-review")
    out.mkdir(parents=True, exist_ok=True)
    errors = 0
    for role, src in (("training", root), ("holdout", root / "holdout")):
        rows = []
        for p in sorted(src.glob("*")):
            ext = p.suffix.lower()
            if p.is_symlink() or not p.is_file() or ext not in PHOTO | VIDEO:
                continue
            key = digest(p)
            row = [p.name, key, role, "photo", "", 0, "original_only"]
            if ext in VIDEO:
                row[3] = "video"
                dest = out / role / key
                marker = dest / "complete.txt"
                try:
                    if not shutil.which("ffmpeg"):
                        raise FileNotFoundError("ffmpeg")
                    count = len(list(dest.glob("*.jpg")))
                    if not (count and marker.exists() and marker.read_text().strip() == str(count)):
                        count = sample(p, dest)
                        marker.write_text(str(count))
                    row[4:] = [str(dest), count, "preview_only"]
                except (OSError, subprocess.CalledProcessError, ValueError) as exc:
                    print(p.name, type(exc).__name__)
                    errors += 1
                    row[6] = "failed"
            rows.append(row)
        target = out / (role + ".csv")
        temp = target.with_suffix(".tmp")
        with temp.open("w", encoding="utf-8-sig", newline="") as stream:
            w = csv.writer(stream)
            w.writerow(["source", "sha256", "role", "type", "preview_dir", "frames_at_2hz", "status"])
            w.writerows(rows)
        os.replace(temp, target)
        print(role, len(rows), "files,", sum(r[5] for r in rows), "preview frames")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
