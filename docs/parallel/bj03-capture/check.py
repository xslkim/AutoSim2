"""Offline capture queue and consistency checks. Never accesses a map provider or Git."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

KIT = Path(__file__).resolve().parent
KEYS = "shot stage machine job".split()
FIELDS = KEYS + "status file source locator usage capture_date group position panoid direction anchor1 anchor2 evidence note".split()
STAGES = ("P0", "P1", "P2", "P3", "P4")
NO_IMAGE = ("view_only", "missing", "blocked")
WITH_IMAGE = ("ok", "candidate")


def require(test, msg):
    if not test:
        raise ValueError(msg)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        data = list(csv.DictReader(f))
    require(all(None not in row and None not in row.values() for row in data), "CSV 列数异常")
    return [{k: v.strip() for k, v in row.items()} for row in data]


def init(batch, cards):
    require(not any((dir_/".git").exists() for dir_ in (batch, *batch.parents)), "批次须位于仓库外")
    batch.mkdir(parents=True, exist_ok=False)
    (batch/"candidates").mkdir()
    with (batch/"manifest.csv").open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for row in cards:
            w.writerow({**{k:row[k] for k in KEYS}, "status":"todo"})
    (batch/"report.md").write_bytes((KIT/"report-template.md").read_bytes())
    print("已新建", batch)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("batch", type=Path)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--init", action="store_true")
    mode.add_argument("--next", action="store_true")
    mode.add_argument("--through", choices=STAGES)
    args = ap.parse_args()
    batch = args.batch.resolve()
    cards = read_csv(KIT/"shots.csv")
    require(len(cards)==len({c["shot"] for c in cards})==66, "机位表应为 66 个唯一编号")
    if args.init:
        init(batch, cards)
        return
    manifest = read_csv(batch/"manifest.csv")
    require(len(manifest)==len(cards) and list(manifest[0])==FIELDS, "清单行数或字段与模板不符")
    rows = {r["shot"]:r for r in manifest}
    for c in cards:
        require(c["shot"] in rows and all(rows[c["shot"]][k]==c[k] for k in KEYS), "核对 "+c["shot"])
    if args.next:
        entry = next((c for c in cards if rows[c["shot"]]["status"]=="todo"), None)
        print(json.dumps(entry or {"done": True}, ensure_ascii=False, indent=2))
        return
    known = set((KIT/"known-panos.txt").read_text("utf8").splitlines())
    end = args.through or "P4"
    counts, pairs = Counter(), Counter()
    wide_points, positions, digests, used = set(), set(), set(), set()
    errors = []
    for c in cards:
        s = c["shot"]
        r = rows[s]
        if c["stage"] > end:
            continue
        status, file = r["status"], r["file"]
        counts[status] += 1
        try:
            if status in NO_IMAGE:
                require(not file and r["note"], "无图时 file 留空并填写原因")
                if status=="view_only":
                    require(r["source"] and r["locator"] and r["evidence"], "缺少来源、检索线索或观察")
                continue
            require(status in WITH_IMAGE, "尚未登记或状态非法")
            for col in ("source","usage","locator","capture_date","group","position","panoid",
                        "direction","anchor1","anchor2","evidence"):
                require(r[col], "缺少 "+col)
            require(r["note"] or status=="ok", "候选需说明局限")
            require(r["anchor1"]!=r["anchor2"], "需要两个不同固定物")
            point = r["position"].casefold()
            pano = r["panoid"]
            if status=="ok":
                require(point not in ("unknown","未知","待定"), "需明确站位编号")
                if s.endswith(("-F","-R","-K1","-K2")):
                    require(point not in positions, "广角或衔接位重复使用站位")
                    positions.add(point)
                    if pano.casefold() in ("unknown","未知"):
                        require(r["note"], "无全景编号时须记录可复核的移动和视差依据")
                    else:
                        require(pano not in known and pano not in wide_points, "新站位与旧库或本批全景重复")
                        wide_points.add(pano)
                    if s.endswith(("-F","-R")):
                        pairs[r["job"]] += 1
            if r["locator"].startswith(("https://","http://")):
                link = urlsplit(r["locator"])
                require(link.hostname in ("map.baidu.com","j.map.baidu.com") and not link.username,
                        "请使用公开地图定位链接或文字检索步骤")
                params = parse_qs(link.query) | parse_qs(link.fragment)
                require(not any(k.lower() in ("token","access_token","cookie","ak","session","auth")
                                for k in params), "请去掉凭据")
                for k in ("panoid","pid"):
                    if k in params:
                        require(params[k][0] == pano, "定位链接与填报全景编号不符")
            prefix = "" if status=="ok" else "candidates/"
            require(file in {prefix+s+ext for ext in (".png",".jpg",".jpeg")}, "文件名或目录不符")
            path = batch/file
            require(path.is_file() and path.resolve()==path and not path.is_symlink(), "缺文件或外部链接")
            from PIL import Image
            with Image.open(path) as im:
                require(im.format==("PNG" if file.endswith(".png") else "JPEG"), "格式不符")
                im.load()
                key = (im.size, hashlib.sha256(im.convert("RGB").tobytes()).digest())
                require(key not in digests, "与本批其他截图像素重复")
                digests.add(key)
                if im.width<1280 or im.height<720 or im.width<=im.height:
                    print(s, "请人工检查小尺寸或竖幅的可读性")
            used.add(file)
        except (ValueError, OSError, SyntaxError) as exc:
            errors.append(f"{s} {exc}")
    if end=="P4":
        for p in batch.rglob("*"):
            if p.is_file() and p.suffix.lower() in (".png",".jpg",".jpeg",".webp",".bmp",".mp4",".heic"):
                if p.relative_to(batch).as_posix() not in used:
                    errors.append("未登记媒体 "+p.name)
        report = batch/"report.md"
        if not report.is_file() or report.read_bytes()==(KIT/"report-template.md").read_bytes():
            errors.append("请完成 report.md")
    if errors:
        raise ValueError("\n".join(errors))
    n = sum(v==2 for v in pairs.values())
    print(f"截至 {end} 登记 {sum(counts.values())} 行，状态 {dict(counts)}，广角或衔接站位 {len(positions)}，成对广角街段 {n}/24")
    print("仅通过离线登记检查。需人工核对位置、内容、日期和来源用途。")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, ImportError) as err:
        sys.exit(str(err))
