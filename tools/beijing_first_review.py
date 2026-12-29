"""Review the first local B/C renders against the registered photos, offline.

Run python -B tools/beijing_first_review.py after new versioned renders arrive.
The index deliberately has no "approved" state. Missing jobs are normal during
production. Exit 1 means at least one existing delivery needs technical review.
"""
import argparse
from collections import Counter
from html import escape
import json
import math
from pathlib import Path
import re
import sys
import zipfile

import beijing_quality as quality
from beijing_review_paths import review_root
from beijing_routes import load_routes
import beijing_view_checks


ROOT = quality.local.ROOT
OUT = quality.local.OUT
TAGS = {"B": "bj04-b", "C": "bj04-c-final"}
STATUS = {"pending": "已有图 · 待人工复核", "missing": "未产出", "error": "检查异常"}
CONFLICT = "B04 水立方方向冲突 · OLY_03_WaterCube 的登记方位 115° 存疑。保留原登记图，待核东 1 门与广场朝向。盘古补拍不能替代此处。"
READ = quality.local.read


def require(ok, message):
    if not ok:
        raise ValueError(message)


def count(n):
    return type(n) is int and n >= 0


def check_shops(report):
    windows = report["windows"]
    require(isinstance(windows, list) and count(report["total"]) and count(report["blocked"])
            and len(windows) == report["total"], "橱窗计数无效")
    for w in windows:
        require(w["tested"] == 9 and count(w["hits"]) and w["hits"] <= 9
                and w["blocked"] is (w["hits"] >= 6), "橱窗抽样记录无效")
    require(sum(w["blocked"] for w in windows) == report["blocked"], "橱窗阻挡数不一致")
    return report["total"], report["blocked"]


def no_ground_sample(cam):
    """Conservative lower edge test. An upward detail view need not see z=0 within 75 m."""
    if not (cam.get("reference") and cam.get("closeup") and cam["eye"][2]>0):
        return False
    w,h = cam["frame_wh"]
    pitch = math.atan2(cam["target"][2]-cam["eye"][2],math.dist(cam["target"][:2],cam["eye"][:2]))
    half = math.atan(math.tan(math.radians(cam["hfov"])*.5)*h/w)
    return pitch-half > -math.asin(min(1,cam["eye"][2]/75.))


def check_coverage(coverage, key, issues, cam=None, warnings=None):
    core, both = (coverage[layer][key] for layer in ("core", "combined"))
    for item in (core, both):
        require(count(item["tested"]) and count(item["misses"])
                and item["misses"] <= item["tested"], key + " 抽样计数无效")
    require(core["tested"] == both["tested"] and both["misses"] <= core["misses"],
            key + " 补景前后抽样记录异常")
    if not both["tested"] and cam and warnings is not None and no_ground_sample(cam):
        warnings.append(key + " 仰视特写，视野不含 75 m 内的零高程地面。地面抽样不适用，另看立面。")
    elif not both["tested"]:
        issues.append(key + " 无有效抽样")
    elif both["misses"]:
        issues.append(f'{key} 带补景 76 m 未命中 {both["misses"]}/{both["tested"]}')
    return core, both


def depth_replay(folder, combined):
    """Secondary observation only. Never reinterpret the original 76 m misses."""
    audit = folder / "depth_audit.json"
    if not audit.is_file():
        return None
    require(audit.stat().st_mtime_ns > (folder / "coverage.json").stat().st_mtime_ns,
            "深度复查时间早于或等于本次抽样")
    data = READ(audit)
    require(set(data) == set(combined), "深度复查机位不全")
    replay, elevations = {}, []
    for key, original in combined.items():
        probe = data[key]
        require(all(count(probe[k]) and probe[k] == original[k] for k in ("tested", "misses")),
                key + " 深度复查的原始计数不符")
        bins = probe["within_220m"]
        require(all(count(n) for n in bins.values()) and sum(bins.values()) == original["misses"],
                key + " 深度复查总数不符")
        hits = original["misses"] - bins.get("open", 0)
        points = probe["positions"]
        require(len(points) == hits and all(len(p) == 3 and all(map(math.isfinite, p)) for p in points),
                key + " 深度复查位置数不符")
        elevations.extend(p[2] for p in points)
        replay[key] = dict(hits=hits, open=bins.get("open", 0), within_220m=bins)
    return dict(hits=len(elevations), open=sum(v["open"] for v in replay.values()),
                z_range_m=[min(elevations), max(elevations)] if elevations else [], cameras=replay)


def check_camera(camera, ref, height):
    key = camera["id"]
    require(re.fullmatch(r"[A-Za-z0-9_-]+", key), "机位 ID 无效")
    eye, target = camera["eye"], camera["target"]
    require(len(eye) == len(target) == 3 and all(math.isfinite(n) for n in eye + target)
            and math.dist(eye, target) > 0 and 0 < camera["hfov"] < 180, key + " 机位参数无效")
    if not ref:
        require("reference" not in camera and not key.startswith("Ref_"), key + " 未登记的原图")
        return None
    # Compare to the project's independent inventory, not only to two copies
    # of the same camera embedded in views.json and render-all.json.
    yaw, tilt = map(math.radians, (ref["heading_deg"], ref["pitch_deg"]))
    x, y = ref["enu_from_guomao_v6_m"]
    expected = [x + 50*math.sin(yaw), y + 50*math.cos(yaw), height + 50*math.tan(tilt)]
    require(key == "Ref_" + ref["id"] and math.dist(eye, [x, y, height]) < 1e-6
            and math.dist(target, expected) < 1e-6 and camera["hfov"] == ref["est_hfov_deg"]
            and camera["closeup"] == ref["is_closeup"], key + " 登记方向或位置不符")
    source = (ROOT / ref["file"]).resolve()
    require(source.is_relative_to((ROOT / "refs").resolve()), key + " 原图路径越界")
    quality.verify_image(source, tuple(camera["frame_wh"]))
    return source


def inspect(folder, ticket, report):
    assignment = READ(folder / "assignment.json")
    for key in ("id", "machine", "seq", "cell", "reference_views"):
        require(assignment[key] == ticket[key], f"工单与登记不符 · {key}")
    views, shots = READ(folder / "views.json"), READ(folder / "render-all.json")
    require(views and [shot["camera"] for shot in shots] == views, "渲染机位与建模清单不符")
    keys = {v["id"] for v in views}
    require(len(keys) == len(views) and {"Main", "Offset"} <= keys, "缺少主视角、侧移或机位重名")
    refs = {r["id"]: r for r in ticket["reference_views"]}
    if ticket.get("wave") in ("bj08", "bj09", "bj10", "bj11", "bj12", "bj13") and ticket.get("new_cell"):
        require(not refs and views == ticket["diagnostics"], "新区仅允许已登记的诊断镜头")
    else:
        require(refs, "缺少原始登记机位")
    require({v.get("reference") for v in views if "reference" in v} == set(refs),
            "原图登记机位不完整")
    require({p.stem for p in folder.glob("*.png")} == keys, "机位与 PNG 不符，检查缺图或旧图")
    coverage = READ(folder / "coverage.json")
    require(all(set(coverage[k]) == keys for k in ("core", "combined")), "抽样清单与机位不符")
    report.update(beijing_view_checks.check(folder))
    issues = report["issues"]
    report["shops"], report["blocked"] = check_shops(READ(folder / "shop_checks.json"))
    if report["blocked"]:
        issues.append(f'橱窗阻挡 {report["blocked"]}/{report["shops"]}')
    report["seconds"] = READ(folder / "timing.json")["total"]
    require(math.isfinite(report["seconds"]) and report["seconds"] >= 0, "无效计时记录")
    rows = []
    for shot in shots:
        cam = shot["camera"]
        key = cam["id"]
        ref = refs.get(cam.get("reference"))
        source = check_camera(cam, ref, views[0]["eye"][2])
        width, samples = shot["width"], shot["samples"]
        require(count(width) and width and count(samples) and samples
                and shot["version"] and shot["device"], key + " 渲染参数缺失")
        if (width, samples) != (1920, 32):
            issues.append(f"{key} 非终图规格 · {width} 像素 / {samples} 采样")
        w, h = cam.get("frame_wh", [16, 9])
        pixels = (width, round(width*h/w))
        require(shot["height"] == pixels[1], key + " 图像宽高比改变")
        path = (folder / (key + ".png")).resolve()
        require(path.parent == folder.resolve(), "图片路径越界")
        quality.verify_image(path, pixels)
        core, both = check_coverage(coverage, key, issues, cam, report["warnings"])
        report["tested"] += both["tested"]
        report["missed"] += both["misses"]
        label = ref["id"] if ref else quality.LABELS.get(key, key)
        date = ref["capture_datetime"][:10] if ref else ""
        rows.append(dict(
            job=ticket["id"], title=report["code"] + " " + ticket["topic"], key=key,
            label=label, photo=bool(ref), closeup=cam.get("closeup", False),
            matched=bool(ref), supplement=report["supplement"],
            left=source.as_uri() if source else "", leftLabel=f"街景 · {label} · {date}" if ref else "",
            sourceName=source.name if source else "", heading_deg=ref["heading_deg"] if ref else None,
            pitch_deg=ref["pitch_deg"] if ref else None, date=date,
            src=path.as_uri(), pixels=pixels, samples=samples, device=shot["device"],
            version=shot["version"], hfov=cam["hfov"], height=round(cam["eye"][2], 2),
            core=core, combined=both))
    if report["missed"]:
        try:
            depth = depth_replay(folder, coverage["combined"])
            if depth:
                report["depth_audit"] = depth
                area = ("，均位于主路面下方" if ticket["id"] == "g6-beishatan"
                        and depth["hits"] and depth["z_range_m"][1] < 0 else "")
                report["warnings"].append(
                    f'原 76 m 未命中的射线延长至 220 m 后命中 {depth["hits"]}/{report["missed"]} 条'
                    f'{area}。保留原抽样异常。')
        except (OSError, ValueError, TypeError, KeyError, AttributeError, ArithmeticError) as exc:
            report["warnings"].append(f"未采用深度复查 · {exc}")
    # Prefer a registered wide view to a detail or demonstration camera.
    rows.sort(key=lambda row: (not row["photo"], row["closeup"]))
    return rows


def review(ticket, tag):
    job = ticket["id"]
    folder = review_root(ROOT, tag) / job
    supplement = ROOT / "outputs/beijing_refs" / job / "index.html"
    report = dict(job=job, code=f'{ticket["machine"]}{ticket["seq"]:02}', title=ticket["topic"],
                  tag=tag, status="missing", href="BJ04.html", views=0, photos=0,
                  tested=0, missed=0, shops=0, blocked=0, issues=[], warnings=[],
                  supplement=supplement.as_uri() if supplement.is_file() else "")
    if job == "oly":
        report["warnings"].append(CONFLICT)
    if not folder.exists() or (folder.is_dir() and not any(folder.iterdir())):
        return report, []
    try:
        require(folder.resolve().parent == folder.parent.resolve(), "版本目录越界")
        rows = inspect(folder, ticket, report)
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError,
            ArithmeticError, EOFError, SyntaxError, zipfile.BadZipFile) as exc:
        report["issues"].append(f"{type(exc).__name__} · {exc}")
        rows = []
    report["status"] = "error" if report["issues"] else "pending"
    if rows:
        report.update(views=len(rows), photos=sum(v["photo"] for v in rows),
                      href=f'BJ04.html#{job}-{rows[0]["key"]}')
    return report, rows


def collect(tags, routes=None):
    routes = routes or load_routes()
    jobs, rows = {}, []
    for machine in ("B", "C"):
        for ticket in routes[machine]:
            report, batch = review(ticket, tags[machine])
            jobs[report["job"]] = report
            rows.extend(batch)
    totals = Counter(job["status"] for job in jobs.values())
    return dict(schema=1, tags=tags, counts={k: totals[k] for k in STATUS}, jobs=jobs, rows=rows)


def overview(data):
    summary = "　·　".join(f"{STATUS[k]} {n}" for k, n in data["counts"].items())
    catalog = []
    for j in data["jobs"].values():
        title = escape(j["code"] + " " + j["title"])
        if j["views"]:
            title = f'<a href="{escape(j["href"])}">{title}</a>'
        if j["supplement"]:
            title += f' <a href="{escape(j["supplement"])}" target="_blank" rel="noopener">补拍 ↗</a>'
        text = "　".join([*j["warnings"], *j["issues"]])
        catalog.append(f'<li class="{j["status"]}">{title}　{STATUS[j["status"]]}'
                       f'　{j["views"]} 图 <small>{escape(text)}</small></li>')
    return f"""<header><h1>北京 B / C 组 · 首版看图</h1>
<small>Blender 静帧　·　未验收 UE　·　画质与地点辨识需人工复核</small></header>
<details class="catalog"><summary>{summary}　查看全部街段与异常</summary>
<ul>{''.join(catalog)}</ul></details>"""


STYLE = """
.catalog{padding:9px 14px;background:#192326;border-radius:8px;margin:12px 0}
summary{cursor:pointer;color:#b4dacc}.catalog ul{padding:0;list-style:none}
.catalog li{margin:10px 0}.catalog a{display:inline-block;font-size:13px;padding:3px 7px}
.catalog .missing{color:#91a1a4}.catalog .error,.catalog li small{color:#ffbd86}
#warning{border-left:4px solid #ffb466;background:#402f24;color:#ffe5bc;padding:8px 12px}
#registration{overflow-wrap:anywhere;color:#bdcdcd;font-size:14px}
#pair.single{display:block;max-width:1160px;margin:auto}
#refs .conflict{box-shadow:0 0 0 2px #ffae55}
"""


LAYOUT = """
function layout(){
 const v=rows[current], job=jobs[v.job], on=!!(sliding&&v.left);
 el('pair').classList.toggle('single',!v.left);
 el('pair').classList.toggle('overlay',on);
 el('slider').hidden=!on;
 el('toggle').hidden=!v.left;
 el('toggle').textContent=on?'并排对照':'滑动对照';
 el('hint').textContent=v.photo?
  (v.closeup?'近照 · 仅核对局部构造，视场为估算。':'街景在左，渲染在右。按登记角度和原图比例复拍，视场与机高均为估算。'):
  '展示机位 · 无独立街景原图，单看首版。';
 el('registration').textContent=v.photo?
  v.sourceName+'　登记方位 '+v.heading_deg+'°　俯仰 '+v.pitch_deg+'°':'';
 const warnings=[...job.warnings,...job.issues];
 el('warning').hidden=!warnings.length;
 el('warning').textContent=warnings.join('　·　');
 const shops=job.shops?'橱窗阻挡 '+job.blocked+' / '+job.shops:'无已登记橱窗抽样';
 el('detail').textContent='机高 '+v.height+' m　水平视场 '+v.hfov+'°　'+shops;
 for(const b of el('refs').querySelectorAll('button')){
  b.classList.toggle('conflict',b.textContent==='OLY_03_WaterCube');
 }
}
"""


def html(data):
    """Reuse the existing photo row, tabs, hash routing and comparison slider."""
    template = (ROOT / "tools/beijing_assets/review.html").read_text("utf8")
    page = template.replace("北京 · 街段对照", "北京 B / C 组 · 首版看图")
    page = page.replace("</style>", STYLE + "</style>")
    page = page[:page.index("<header>")] + overview(data) + page[page.index('<nav id="sites">'):]
    if not data["rows"]:
        return page.split('<nav id="sites">')[0] + "<p>当前还没有可对照的出图。</p></main></html>"
    page = page.replace("<b>同机位</b>", "<b>展示机位</b>")
    page = page.replace("向下抽样仅检查 75 米内有无几何遮挡", "对 75 米内指向零高程的射线检查 76 米内有无几何遮挡")
    page = page.replace('<div class="tools">', '<div id="warning" hidden></div>'
                        '<div id="registration"></div><div class="tools">')
    page = page.replace('<button id="street" hidden>查看实景</button>', "")
    page = page.replace("let current=0, sliding=false, street=false;", "let current=0, sliding=false;")
    page = page[:page.index("function layout(){")] + LAYOUT + page[page.index("el('toggle').onclick="):]
    page = page.replace("choose(Math.max(0,byHash()));",
                        "choose(byHash()>=0?byHash():Math.max(0,rows.findIndex(v=>v.photo)));")
    page = page.replace("const rows=__REVIEWS__,",
                        "const jobs=" + json.dumps(data["jobs"], ensure_ascii=False).replace("<", r"\u003c")
                        + ", rows=__REVIEWS__,")
    require(page.count("__REVIEWS__") == 1 and "const jobs=" in page, "对照页模板接口已变更")
    return page.replace("__REVIEWS__", json.dumps(data["rows"], ensure_ascii=False).replace("<", r"\u003c"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--b-tag", default=TAGS["B"])
    parser.add_argument("--c-tag", default=TAGS["C"])
    args = parser.parse_args()
    data = collect({"B": args.b_tag, "C": args.c_tag})
    page = html(data)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "BJ04.json").write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2), "utf8")
    (OUT / "BJ04.html").write_text(page, "utf8")
    for j in data["jobs"].values():
        print(j["code"], j["job"], STATUS[j["status"]], j["views"], "图", *j["issues"], *j["warnings"])
    print(OUT / "BJ04.html")
    return int(bool(data["counts"]["error"]))


if __name__ == "__main__":
    sys.exit(main())
