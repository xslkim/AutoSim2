"""Read-only offline checks for BD_003 through BD_010. No uploads or viewer updates."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import parse_qsl, urlsplit

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "refs/BJ/baidu_streetview"
TEMPLATE = ROOT / "docs/parallel/bj04-capture/manifest.csv"
NEXT_TEMPLATE = ROOT / "docs/parallel/bj06-capture/manifest.csv"
BJ08_TEMPLATE = ROOT / "docs/parallel/bj08-capture/manifest.csv"
TEMPLATES = {"BD_003":TEMPLATE, "BD_004":NEXT_TEMPLATE, "BD_005":BJ08_TEMPLATE,
             "BD_006":ROOT / "docs/parallel/bj09-capture/manifest.csv",
             "BD_007":ROOT / "docs/parallel/bj10-capture/manifest.csv",
             **{f"BD_{n:03}":ROOT / f"docs/parallel/bj11-capture/BD_{n:03}.csv" for n in (8,9,10)}}
FIELDS = ("shot stage machine job status file source locator usage capture_date group "
          "position panoid direction anchor1 anchor2 evidence note").split()
UNKNOWN = {"", "unknown", "未知", "待定", "n/a", "todo"}


def need(value, message):
    if not value:
        raise ValueError(message)


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        need(reader.fieldnames == FIELDS, "CSV 表头不符")
        rows = list(reader)
    need(rows and all(None not in r and None not in r.values() for r in rows), "CSV 缺行或列数异常")
    return [{k: v.strip() for k, v in row.items()} for row in rows]


def ids(url, shot=None):
    if not url.lower().startswith(("http:", "https:")):
        return set()
    link = urlsplit(url)
    params = parse_qsl(link.query, keep_blank_values=True) + parse_qsl(link.fragment, keep_blank_values=True)
    if shot:
        need(link.hostname in {"map.baidu.com", "j.map.baidu.com"} and link.username is None
             and not any(k.lower() in {"token","access_token","ak","auth","cookie","session"} for k,v in params),
             shot + " 请使用无凭据的公开地图链接或文字检索步骤")
    return {v for k,v in params if k.lower() in {"panoid", "pid"}}


def fingerprint(path, shot=""):
    need(path.is_file() and path.resolve() == path and not path.is_symlink(), shot + " 缺图或外部链接")
    with Image.open(path) as im:
        if shot:
            need(im.format == "PNG", shot + " 要求 PNG 原图")
            im.verify()
    with Image.open(path) as im:
        return im.size, hashlib.sha256(im.convert("RGB").tobytes()).digest()


def legacy(parent, pixels, *, current="BD_003"):
    known = set()
    for row in json.loads((LIB / "manifest.json").read_bytes())["images"]:
        known.add(row["panoid"])
        known.update(ids(row["baidu_url"]))
        if pixels:
            pixels.discard(fingerprint(LIB / row["file"]))
    batches = ["BD_001", "BD_002"]
    for name in TEMPLATES:
        if name == current:
            break
        batches.append(name)
    for name in batches:
        folder = parent / name
        previous = table(folder / "manifest.csv")
        if name in TEMPLATES:
            expected = table(TEMPLATES[name])
            need([r["shot"] for r in previous] == [r["shot"] for r in expected]
                 and not any(r["status"] == "todo" for r in previous), f"先完成 {name} 核对")
        for r in previous:
            known.add(r["panoid"])
            known.update(ids(r["locator"]))
            if pixels and r["file"]:
                path = folder / r["file"]
                need(path.resolve().is_relative_to(folder), "旧批次图像路径越界")
                pixels.discard(fingerprint(path))
    return known


def check(batch, partial=False):
    batch = batch.resolve()
    plan_path = TEMPLATES.get(batch.name, TEMPLATE)
    rows, plan = table(batch / "manifest.csv"), table(plan_path)
    need(len(rows) == len(plan) == 16, "要求 16 行机位")
    counts = Counter()
    files, points, panos, pixels = set(), set(), set(), set()
    for r, target in zip(rows, plan):
        shot = target["shot"]
        need(all(r[k] == target[k] for k in FIELDS[:4]), shot + " 编号、分组、工单或顺序不符")
        status = r["status"]
        counts[status] += 1
        if status == "todo":
            need(partial and not r["file"], shot + " 待办只允许在 --partial 中留空文件")
            continue
        if status in ("missing", "blocked", "view_only"):
            need(not r["file"] and r["note"], shot + " 无图须说明原因并留空 file")
            if status == "view_only":
                need(r["source"] and r["locator"] and r["evidence"], shot + " 缺少观察信息")
                ids(r["locator"], shot)
            continue
        need(status in ("ok", "candidate"), shot + " 状态不符")
        ok = status == "ok"
        name = ("" if ok else "candidates/") + shot + ".png"
        need(r["file"] == name, shot + " 文件名或目录不符")
        need(all(r[k] and (not ok or r[k].casefold() not in UNKNOWN) for k in FIELDS[6:-1]),
             shot + " 缺少核对信息")
        need(ok or r["note"], shot + " 候选须注明局限")
        need(re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", r["capture_date"]) or
             (not ok and r["capture_date"] == "unknown"), shot + " 年月不符")
        need(not ok or r["anchor1"] != r["anchor2"], shot + " 要求两个固定物")
        pid, point = r["panoid"], r["position"].casefold()
        need(ids(r["locator"], shot) <= {pid}, shot + " 定位与全景编号冲突")
        if pid.casefold() not in UNKNOWN:
            need(pid not in panos and not re.search(r"\s", pid), shot + " 全景编号重复或非法")
            panos.add(pid)
        if point not in UNKNOWN:
            need(point not in points, shot + " 站位重复")
            points.add(point)
        key = fingerprint(batch / name, shot)
        need(key not in pixels, shot + " 本批像素重复")
        pixels.add(key)
        files.add(name)
    actual = {p.relative_to(batch).as_posix() for p in batch.rglob("*")
              if p.is_file() and p.suffix.lower() in {".png",".jpeg",".jpg",".webp",".bmp",".gif",".heic",".mp4"}}
    need(actual == files, "批次存在未登记媒体或文件名大小写不符")
    pairs = {}
    for a,b in zip(rows[::2], rows[1::2]):
        pair = a["shot"][:-2]
        if a["status"] == b["status"] == "ok":
            need(all(a[k] == b[k] for k in ("capture_date","group","anchor1","anchor2")),
                 pair + " 同对须同月、同组、两个固定物同名同序")
            pairs[pair] = "待目视复核"
        else:
            pairs[pair] = a["status"] + "/" + b["status"]
    known = legacy(batch.parent, pixels, current=batch.name if batch.name in TEMPLATES else "BD_003")
    for r in rows:
        if r["file"] and r["panoid"].casefold() not in UNKNOWN:
            need(r["panoid"] not in known, r["shot"] + " 与旧库或旧批次全景重复")
    need(len(pixels) == len(files), "与旧库或旧批次像素重复")
    return dict(rows=len(rows), statuses=dict(counts), images=len(files),
                ready=sum(v == "待目视复核" for v in pairs.values()), pairs=pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=Path)
    parser.add_argument("--partial", action="store_true", help="允许未处理的 todo 行")
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.batch, args.partial), ensure_ascii=False))
    except (ValueError, KeyError, OSError, SyntaxError, csv.Error) as error:
        sys.exit(str(error))
