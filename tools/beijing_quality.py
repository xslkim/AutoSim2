"""Compare a versioned local preview against a frozen BJ03 delivery, offline."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

from PIL import Image

import beijing_local as local
from beijing_review_paths import review_root
import beijing_view_checks

PREFERRED = ("Ref_ZGC_03_axis", "Ref_ZGC_03_facade", "Facade", "Gate", "Main")
LABELS = {**local.LABELS, "Facade": "沿街立面", "Gate": "校门", "QinghuaEast": "清华东路", "Danleng": "丹棱街"}
TITLE = {**local.JOBS, "zhichun": "知春路", "zgc": "中关村", "xueyuan": "学院路", "xueqing": "学清路"}


def verify_image(path, size):
    with Image.open(path) as image:
        if image.size != size:
            raise ValueError(f"Image dimensions changed: {path}")
        image.verify()


def check_version(folder, baseline, draft=False):
    """Validate camera, image and sampling consistency, then shop and lane geometry."""
    job = folder.name
    read = local.read
    frozen = read(baseline/job/"views.json")
    current = read(folder/"views.json")
    if not frozen or frozen != current:
        raise ValueError(f"{job}: baseline camera changed")
    ticket = read(folder/"assignment.json")
    if ticket["id"] != job:
        raise ValueError(f"{job}: wrong assignment")
    refs = {r["id"]: r for r in ticket["reference_views"]}
    shots = read(folder/"render-all.json")
    before = read(baseline/job/"render-all.json")
    for batch in (shots, before):
        if [r["camera"] for r in batch] != frozen:
            raise ValueError(f"{job}: stale render or missing frame")
    coverage = read(folder/"coverage.json")
    windows = read(folder/"shop_checks.json")
    checks = beijing_view_checks.check(folder)
    issues = checks["issues"]
    if windows["blocked"]:
        issues.append(f'{job} 橱窗遮挡 {windows["blocked"]}/{windows["total"]}')
    page = []
    supplement = local.OUT.parent/"beijing_refs"/job/"index.html"
    for item, original in zip(shots, before):
        v = item["camera"]
        key = v["id"]
        if not re.fullmatch("[A-Za-z0-9_-]+", key):
            raise ValueError("Invalid camera ID")
        ref = refs.get(v.get("reference"))
        study = ""
        if ref:
            path = (local.ROOT/ref["file"]).resolve()
            if not path.is_relative_to(local.ROOT/"refs") or not path.is_file():
                raise ValueError(f"Missing reference: {key}")
            study = path.as_uri()
        current_path, previous = folder/(key+".png"), baseline/job/(key+".png")
        w, h = v.get("frame_wh", (16, 9))
        for p, record in ((current_path, item), (previous, original)):
            verify_image(p, (record["width"], round(h*record["width"]/w)))
        if not draft and any(item[k] != original[k] for k in ("samples", "width", "version", "device")):
            issues.append(key+" 渲染条件改变")
        result = coverage["combined"][key]
        if result["misses"] or not result["tested"]:
            issues.append(key+" 几何抽样异常")
        page.append(dict(job=job, title=TITLE.get(job, ticket["topic"]), key=key,
                         label=ref["id"] if ref else LABELS.get(key, key), photo=False, source=study,
                         sourceLabel=(ref["id"]+" · "+ref["capture_datetime"][:10]) if ref else "",
                         supplement=supplement.as_uri() if supplement.is_file() else "",
                         left=previous.as_uri(), src=current_path.as_uri(), leftLabel="返修前 · 同一机位",
                         pixels=[item["width"], round(item["width"]*h/w)], samples=item["samples"],
                         hfov=v["hfov"], height=round(v["eye"][2], 2), core=coverage["core"][key],
                         combined=result, closeup=v.get("closeup", False), matched="frame_wh" in v))
    page.sort(key=lambda v: PREFERRED.index(v["key"]) if v["key"] in PREFERRED else len(PREFERRED))
    checks.update(views=len(page), shops=windows["total"], blocked=windows["blocked"],
                  tested=sum(v["combined"]["tested"] for v in page),
                  missed=sum(v["combined"]["misses"] for v in page),
                  seconds=read(folder/"timing.json")["total"])
    return checks, page


def verify_archive(baseline):
    manifest = baseline/"sha256.json"
    if not manifest.is_file():
        return
    for filename, digest in local.read(manifest).items():
        src = (baseline/filename).resolve()
        if not src.is_relative_to(baseline.resolve()) or hashlib.sha256(src.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Frozen copy changed: {filename}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job", action="append", required=True)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--against", type=Path, default=local.OUT)
    parser.add_argument("--render", action="store_true", help="Build and render to outputs/beijing_local/versions/TAG")
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    dest = review_root(local.ROOT, args.tag)
    base = args.against.resolve()
    if dest.resolve() == base:
        parser.error("Choose a new revision")
    verify_archive(base)
    reports, rows = {}, []
    for job in dict.fromkeys(args.job):
        if not re.fullmatch("[a-z0-9-]+", job) or not (base/job/"views.json").is_file():
            parser.error("Missing original delivery for "+job)
        if args.render:
            local.run(job, local.BLENDER, *((960, 8) if args.draft else (1920, 32)), review_set=args.tag)
        checks, batch = check_version(dest/job, base, args.draft)
        reports[job] = checks
        rows.extend(batch)
        print(job, "views", checks["views"], "blocked", checks["blocked"], "/", checks["shops"],
              "misses", checks["missed"], "/", checks["tested"], "issues", checks["issues"])
    (dest/"quality.json").write_text(json.dumps(reports, ensure_ascii=False, indent=2), "utf8")
    template = (local.ROOT/"tools/beijing_assets/review.html").read_text("utf8")
    data = json.dumps(rows, ensure_ascii=False).replace("<", r"\u003c")
    (dest/"index.html").write_text(template.replace("__REVIEWS__", data), "utf8")
    print(dest/"index.html")
    return int(any(r["issues"] for r in reports.values()))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(str(exc))
