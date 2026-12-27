"""Build the local BJ03 visual evidence viewer. No network, Git writes or camera edits."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
from html import escape as esc
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import parse_qs, urlsplit

from PIL import Image

import beijing_routes

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs/beijing_refs"
KIT = ROOT / "docs/parallel/bj03-capture"
DEFAULT = ROOT.parent / (ROOT.name + "-input") / "BJ03/_capture"
ROLES = {"F": "广角 F", "R": "广角 R", "K1": "衔接 K1", "K2": "衔接 K2", "D": "构造 D"}
NOTICE = "仅供内部目视核对。保留完整标识，不公开、不作贴图或训练输入。补拍没有实测相机坐标。"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    require(rows and all(None not in r and None not in r.values() for r in rows),
            f"清单空白或列数异常 {path}")
    return [{k: v.strip() for k, v in r.items()} for r in rows]


def verify_primary(folder):
    # Run only the versioned validator, never Python code from a capture directory.
    result = subprocess.run([sys.executable, "-B", KIT / "check.py", folder],
                            capture_output=True, text=True, encoding="utf-8",
                            env={**os.environ, "PYTHONUTF8": "1"})
    require(result.returncode == 0, (result.stderr or result.stdout)[-2000:])


def verify_pairs(rows, *, primary):
    """Publish complete F/R or K1/K2 sets only. Never pair across batches."""
    groups = defaultdict(dict)
    details = []
    for row in rows:
        name, suffix = row["shot"].rsplit("-", 1)
        if suffix == "D":
            require(primary, "补充批次应只登记 F/R")
            details.append(row)
            continue
        kind = "wide" if suffix in ("F", "R") else "link"
        require(kind == "wide" or primary, "补充批次应只登记 F/R")
        group = groups[name, kind]
        require(suffix in ROLES and suffix not in group, "机位编号异常 " + row["shot"])
        group[suffix] = row
    ready = []
    for (name, kind), pair in groups.items():
        roles = ("F", "R") if kind == "wide" else ("K1", "K2")
        if not primary and len(pair) == 1:
            continue
        require(set(pair) == set(roles), "缺少配对机位 " + name)
        a, b = (pair[key] for key in roles)
        require(all(a[k] == b[k] for k in ("job", "capture_date", "group"))
                and a["panoid"] != b["panoid"] and a["position"] != b["position"],
                "同对必须同街段、同月、同组、异点 " + name)
        ready.extend([a, b])
    return ready + details


def collect(folder, roster, known, hashes, *, primary):
    rows = load_rows(folder / "manifest.csv")
    if not primary:
        cards = load_rows(folder.parents[1] / "kit-002/shots.csv")
        keys = ("shot", "stage", "machine", "job")
        def orders(entries):
            return Counter(tuple(e[k] for k in keys) for e in entries)
        require(len({c["shot"] for c in cards}) == len(cards) and orders(rows) == orders(cards),
                "BD_002 清单与采集工单不一致")
        targets = {card["shot"]: card for card in cards}
        for r in rows:
            if r["shot"].endswith("-F"):
                card = targets[r["shot"]]
                roster[r["job"]]["targets"].append(dict(pair=card["pair"], area=card["area"],
                                                         verify=card["verify"]))
    by_point, by_id = {}, {}
    checked = []
    for r in rows:
        shot, job = r["shot"], r["job"]
        require(job in roster and shot.split("-")[0] == roster[job]["code"]
                and r["machine"] == roster[job]["machine"], "机位与街段不符 " + shot)
        if r["status"] != "ok":
            require(not primary and r["status"] in ("todo", "blocked", "missing", "view_only", "candidate"),
                    "机位未通过 " + shot)
            continue
        require(re.fullmatch(r"[ABC]\d\d(?:-[A-Z0-9]+)*-(F|R|K1|K2|D)", shot)
                and r["file"] in {shot + ext for ext in (".png", ".jpg", ".jpeg")}, "非法文件名 " + shot)
        path = folder / r["file"]
        require(path.is_file() and path.resolve() == path and not path.is_symlink(), "文件或路径异常 " + shot)
        require(all(r[k] for k in ("source", "usage", "locator", "direction", "evidence", "position",
                                   "group", "anchor1", "anchor2", "panoid"))
                and r["anchor1"] != r["anchor2"] and re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", r["capture_date"]),
                "缺少核对信息 " + shot)
        point, pid = r["position"].casefold(), r["panoid"]
        locator = urlsplit(r["locator"])
        params = parse_qs(locator.query) | parse_qs(locator.fragment)
        require(all(params.get(k, [pid]) == [pid] for k in ("panoid", "pid")), "定位编号不符 " + shot)
        require(pid not in known and pid.casefold() not in ("unknown", "未知", "待定")
                and by_point.setdefault(point, pid) == pid and by_id.setdefault(pid, point) == point
                and (primary or len(by_id) == len(checked) + 1), "站位重复或编号冲突 " + shot)
        with Image.open(path) as im:
            im.load()
            key = im.size, hashlib.sha256(im.convert("RGB").tobytes()).digest()
            require(key not in hashes, "像素重复 " + shot)
            hashes.add(key)
        checked.append(r)
    known.update(by_id)
    ready = verify_pairs(checked, primary=primary)
    for r in ready:
        entry = {k: r[k] for k in ("shot", "capture_date", "position", "group", "direction",
                                    "anchor1", "anchor2", "evidence")}
        entry.update(batch=folder.name, path=str(folder/r["file"]), role=ROLES[r["shot"].rsplit("-", 1)[1]])
        roster[r["job"]]["visual_only"].append(entry)
    return dict(batch=folder.name, statuses=dict(Counter(r["status"] for r in rows)),
                published=len(ready), positions=len({r["panoid"] for r in ready}))


def build(captures, notes):
    jobs = {}
    for machine, tickets in beijing_routes.load_routes().items():
        for t in tickets:
            job = t["id"]
            baseline = []
            for ref in t["reference_views"]:
                image = (ROOT / ref["file"]).resolve()
                require(image.is_relative_to(ROOT / "refs") and image.is_file(), "缺少原机位 " + ref["id"])
                baseline.append(dict(id=ref["id"], path=str(image), date=ref["capture_datetime"][:10],
                                     title=ref["location_zh"], closeup=ref["is_closeup"]))
            jobs[job] = dict(job=job, code=f"{machine}{t['seq']:02d}", machine=machine, topic=t["topic"],
                             guidance=notes.get(job, ""), usage=NOTICE, visual_only=[], baseline=baseline, targets=[])
    first = captures / "BD_001"
    verify_primary(first)
    known = set((KIT / "known-panos.txt").read_text("utf-8-sig").splitlines())
    library = json.loads((ROOT/"refs/BJ/baidu_streetview/manifest.json").read_bytes())
    for ref in library["images"]:
        params = parse_qs(urlsplit(ref["baidu_url"]).fragment)
        known.update(params.get("pid", []))
        known.add(ref["panoid"])
    hashes = set()
    batches = [collect(first, jobs, known, hashes, primary=True)]
    second = captures / "BD_002"
    if (second / "manifest.csv").is_file():
        batches.append(collect(second, jobs, known, hashes, primary=False))
    return jobs, batches


def photo(path, caption, body=""):
    url = esc(Path(path).as_uri())
    return (f'<article><a href="{url}" target="_blank" rel="noopener"><img src="{url}" alt="{esc(caption)}">'
            f'<strong>{esc(caption)} ↗</strong></a>{body}</article>')


def street(j):
    items = j["visual_only"]
    html = ['<a href="../index.html">← 街段总览</a>', f'<h1>{j["code"]}　{esc(j["topic"])}</h1>']
    if j["guidance"]:
        html.append(f'<aside>{esc(j["guidance"])}</aside>')
    for target in j["targets"]:
        prefix = target["pair"]
        state = "已接入" if any(item["shot"] == prefix+"-F" for item in items) else "待双点核实"
        html.append(f'<p><b>{esc(prefix)}　{esc(target["area"])} · {state}</b>　{esc(target["verify"])}</p>')
    html.append('<p>先在两图中找到相同的固定物，再看谁遮挡谁。F / R 是配对编号，方向以图下登记为准。点击图片查看原尺寸。</p>')
    sets = defaultdict(list)
    for item in items:
        suffix = item["shot"].rsplit("-", 1)[1]
        role = {"K1": "跨段衔接", "K2": "跨段衔接", "D": "局部构造"}.get(suffix, "双点广角")
        sets[item["batch"], item["shot"].rsplit("-", 1)[0], role, item["capture_date"], item["group"]].append(item)
    for (batch, name, role, date, group), photos in sets.items():
        html.append(f'<h2>{role}　{esc(date)} <small>{batch} / {esc(group)} / {esc(name)}</small></h2><section>')
        for item in photos:
            label = f'{item["shot"]}　{item["position"]} · {item["direction"]}'
            text = (f'<p>{esc(item["evidence"])}</p>'
                    f'<small>① {esc(item["anchor1"])}<br>② {esc(item["anchor2"])}</small>')
            html.append(photo(item["path"], label, text))
        html.append("</section>")
    if j["job"] in ("zgc", "zgc-n"):
        other = "zgc-n" if j["job"] == "zgc" else "zgc"
        html.append(f'<p><a href="../{other}/index.html">对读中关村一号桥另一段 K1 / K2 ↗</a></p>')
    html.append('<h2>原工单机位</h2><p>仅这些图片已登记到原复拍流程。不同年份或不同位置的画面分开看。</p><section>')
    for ref in j["baseline"]:
        kind = "局部" if ref["closeup"] else "广角"
        html.append(photo(ref["path"], f'{ref["id"]}　{ref["date"]}　{kind}', f'<p>{esc(ref["title"])}</p>'))
    return "".join(html) + "</section>"


def overview(jobs, batches):
    total = sum(len(j["baseline"]) for j in jobs.values())
    n = sum(b["published"] for b in batches)
    html = [f'<h1>北京街景参考　<small>{len(jobs)} 个街段 · {n} 张补拍 · {total} 张原工单图</small></h1>',
            '<p>按街段查看双点遮挡、衔接与构造。A / B / C 仅表示原工单分组。</p>',
            '<nav><a href="#A">A　海淀</a><a href="#B">B　北四环与亚奥</a><a href="#C">C　酒仙桥与望京</a></nav>']
    for b in batches:
        html.append(f'<p>{b["batch"]}　已接入 {b["published"]} 张 · {b["positions"]} 个站位'
                    f'　<small>{esc("　".join(f"{key} {value}" for key, value in b["statuses"].items()))}</small></p>')
    for machine in "ABC":
        html.append(f'<h2 id="{machine}">{machine} 组</h2><section class="grid">')
        for j in jobs.values():
            if j["machine"] != machine:
                continue
            items = j["visual_only"]
            months = sorted({item["capture_date"] for item in items})
            html.append(f'<a class="card" href="{j["job"]}/index.html">'
                        f'<img src="{esc(Path(items[0]["path"]).as_uri())}" alt="{j["code"]}" loading="lazy">'
                        f'<strong>{j["code"]}　{esc(j["topic"])}</strong>'
                        f'<small>{" / ".join(months)}　·　补拍 {len(items)}　原图 {len(j["baseline"])}</small></a>')
        html.append("</section>")
    return "".join(html)


def write(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    if not isinstance(data, str):
        data = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(data, "utf-8")
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path, default=DEFAULT, help="Private BJ03/_capture directory")
    parser.add_argument("--check", action="store_true", help="Validate without writing anything")
    args = parser.parse_args()
    notes = OUT/"notes.json"
    jobs, batches = build(args.captures.resolve(), json.loads(notes.read_bytes()) if notes.exists() else {})
    print(batches)
    if args.check:
        return
    template = (ROOT/"tools/beijing_assets/references.html").read_text("utf8").replace("__NOTICE__", NOTICE)
    for job, j in jobs.items():
        write(OUT/job/"index.json", j)
        write(OUT/job/"index.html", template.replace("__CONTENT__", street(j)))
    write(OUT/"index.json", dict(usage=NOTICE, batches=batches, jobs=jobs))
    write(OUT/"index.html", template.replace("__CONTENT__", overview(jobs, batches)))
    print(OUT/"index.html")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(str(exc))
