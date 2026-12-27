"""Single-checkout review of Beijing street packages. No Git writes or network calls."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from time import monotonic
from PIL import Image
from beijing_review_paths import review_root

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/beijing_local"
BLENDER = Path("C:/Program Files/Blender Foundation/Blender 4.2/blender.exe")
SAMPLES = OUT/"samples"/"b3f3589"
JOBS = {"shangdi": "上地", "chengfu": "成府路", "wudaokou": "五道口", "wanliu": "万柳"}
LABELS = {"Main": "街道主视角", "Offset": "侧移复查", "Mall": "购物中心",
          "WanliuAve": "万柳中路", "Corridor": "沿路视角", "Facade": "站口侧面"}


def read(path):
    return json.loads(path.read_bytes())


def run(job, blender, width, samples, *, review_set=""):
    t = monotonic()
    folder = review_root(ROOT, review_set) / job
    if folder.resolve().parent != review_root(ROOT, review_set).resolve():
        raise ValueError("Unexpected local job folder")
    flags = ["--local-review"] + (["--review-set", review_set] if review_set else [])
    folder.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, "-B", ROOT/"districts/beijing"/job/"build.py",
                    *flags], cwd=ROOT, check=True)
    build = monotonic()-t
    log = folder/"blender.log"
    with log.open("wb") as stream:
        result = subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1",
                                 "--python", ROOT/"tools/beijing_pack_preview.py", "--", job,
                                 *flags, "--width", str(width), "--samples", str(samples)],
                                stdout=stream, stderr=subprocess.STDOUT, cwd=ROOT)
    if result.returncode:
        raise SystemExit(log.read_text("utf8", errors="replace")[-1600:])
    seconds = round(monotonic()-t, 1)
    (folder/"timing.json").write_text(json.dumps(dict(build=round(build, 1), total=seconds)))
    print(f"{job} {seconds}s including assembly, coverage and Blender", flush=True)


def panel(job, *, snapshot=False):
    folder = (SAMPLES if snapshot else OUT)/job
    sample_hashes = read(SAMPLES/"sha256.json") if snapshot else {}
    old = ROOT/"outputs/beijing_jobs"/job
    ticket = read(folder/"assignment.json")
    shots = read(folder/"views.json")
    renders = read(folder/"render-all.json")
    if [v["camera"] for v in renders] != shots:
        raise ValueError("Render manifest does not match the build")
    coverage = read(folder/"coverage.json")
    refs = {v["id"]: v for v in ticket["reference_views"]}
    previous = {v["id"]: v for v in read(old/"views.json")} if (old/"views.json").is_file() else {}
    hashes = read(ROOT/ticket["code_dir"]/"handoff.json").get("preview_file_sha256", {})
    supplement = ROOT/"outputs/beijing_refs"/job/"index.html"
    rows = []
    for shot, rendered in zip(shots, renders):
        key = shot["id"]
        fn = key+".png"
        baseline = old/fn
        photo = refs.get(shot.get("reference"))
        new = folder/fn
        if not new.is_file():
            raise FileNotFoundError(new)
        if snapshot and hashlib.sha256(new.read_bytes()).hexdigest() != sample_hashes[job+"/"+fn]:
            raise ValueError(f"Saved sample changed: {new}")
        w, h = shot.get("frame_wh", (16, 9))
        pixels = (rendered["width"], round(rendered["width"]*h/w))
        with Image.open(new) as im:
            if im.size != pixels:
                raise ValueError(f"Wrong frame size: {new}")
            im.verify()
        if photo:
            left = ROOT / photo["file"]
            if not left.resolve().is_relative_to((ROOT/"refs").resolve()):
                raise ValueError("Invalid reference")
            label = photo["location_zh"]
            left_label = photo["id"] + " · " + photo["capture_datetime"][:10]
        else:
            left = baseline
            label = LABELS.get(key, key)
            left_label = "原交付"
            if previous.get(key) != shot:
                left = None
            elif fn in hashes and left.is_file() and hashlib.sha256(left.read_bytes()).hexdigest() != hashes[fn]:
                left = None
        rows.append(dict(job=job, title=JOBS[job], label=label, key=key, photo=bool(photo),
                         supplement=supplement.as_uri() if supplement.is_file() else "",
                         snapshot=snapshot, closeup=shot.get("closeup", False),
                         matched="frame_wh" in shot, pixels=pixels,
                         left=left.as_uri() if left and left.is_file() else "",
                         leftLabel=left_label, src=new.relative_to(OUT).as_posix(),
                         width=rendered["width"], samples=rendered["samples"],
                         core=coverage["core"][key], combined=coverage["combined"][key],
                         hfov=shot["hfov"], height=round(shot["eye"][2], 2)))
    return rows


def review(jobs, *, snapshots=()):
    rows = [row for job in jobs for row in panel(job, snapshot=job in snapshots)]
    if not rows:
        raise ValueError("Empty review")
    template = (ROOT/"tools/beijing_assets/review.html").read_text("utf8")
    data = json.dumps(rows, ensure_ascii=False).replace("<", r"\u003c")
    (OUT/"index.html").write_text(template.replace("__REVIEWS__", data), "utf8")
    print(OUT / "index.html")
    flagged = []
    for row in rows:
        result = row["combined"]
        print(row["job"], row["key"], row["core"]["misses"], "->", result["misses"], "/", result["tested"])
        if result["misses"] or not result["tested"] or not row["left"]:
            flagged.append(row["job"]+"/"+row["key"])
    if flagged:
        raise SystemExit("Inspect uncovered rays or missing comparison: "+", ".join(flagged))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--job", choices=JOBS, action="append", help="Repeat to run specific streets")
    ap.add_argument("--blender", default=shutil.which("blender") or str(BLENDER))
    ap.add_argument("--draft", action="store_true", help="960px, 8 samples, replaces only local review images")
    ap.add_argument("--report-only", action="store_true")
    args = ap.parse_args()
    jobs = list(dict.fromkeys(args.job or JOBS))
    # Default to the locked sample images when present on the review PC.
    # An explicit --job can always render fresh previews, never over the sample.
    snapshots = set() if args.job else {
        j for j in ("wudaokou", "wanliu") if (SAMPLES/j/"render-all.json").is_file()
    }
    if not args.report_only:
        for job in jobs:
            if job not in snapshots:
                run(job, args.blender, *((960, 8) if args.draft else (1920, 32)))
    review(jobs, snapshots=snapshots)


if __name__ == "__main__":
    main()
