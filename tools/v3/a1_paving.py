"""Create the local photo review and measure A1 paving contrast. Read-only on UE results."""
import argparse
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from statistics import median

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs/v3/r04"
REFS = ROOT / "refs/BJ"
R03 = ROOT / "outputs/a1/r03/after"
PHOTO = [(226,605,249,622), (275,605,318,622), (247,680,281,698), (314,680,356,698)]
UE = [(199,605,228,622), (275,605,318,622), (221,680,261,698), (314,680,356,698)]
GROUPS = {
    "正面与站房": {"125656430": "P01 · 唯一确认的 A1 近景", "92237742": "P06 · 转角及塔楼，入口待核",
                "92237741": "P06 · 路口和高架", "92237740": "站房另一视角，端头待核"},
    "背景建筑": {"130855485": "商业楼与塔楼", "95589802": "楼群轮廓"},
    "车道视角": {"736555320350263": "A · 桥前道路", "819131905625607": "A · 连续车道画面",
                "320326829434033": "B · 路口信号灯", "810544159873960": "B · 连续车道画面",
                "146246704060065": "C · 桥底和车道", "291024392508264": "C · 连续车道画面"},
    "不用于入口对位": {"125656556": "B1 · 另一处入口", "165715340": "站台内部", "130812597": "列车外观"},
}


def measure(path, boxes):
    with Image.open(path) as img:
        if img.size != (960,720) or img.mode not in ("RGB", "RGBA"):
            raise ValueError("Use the original 960 x 720 RGB(A) image")
        values = []
        for x1,y1,x2,y2 in boxes:
            gray = [0.299*r + 0.587*g + 0.114*b
                    for x in range(x1,x2) for y in range(y1,y2)
                    for r,g,b,*_ in [img.getpixel((x,y))]]
            values.append(round(median(gray), 2))
    return dict(file=path.relative_to(ROOT).as_posix(), sha256=sha256(path.read_bytes()).hexdigest(),
                rects_xyxy_exclusive=boxes, gray_medians=values,
                strip_minus_brick=[round(values[i]-values[i+1],2) for i in (0,2)])


def gallery():
    records = {}
    for line in (REFS / "README.md").read_text(encoding="utf8").splitlines():
        if not line.startswith("| ["):
            continue
        name, page, author, date, license_info = [c.strip() for c in line.strip("|").split("|")]
        def parse(field):
            return re.fullmatch(r"\[(.*?)\]\((.*?)\)", field).groups()
        filename = parse(name)[1]
        url = parse(page)[1]
        license_name, license_url = parse(license_info)
        if author.startswith("["):
            user, profile = parse(author)
            author = f'<a href="{escape(profile)}">{escape(user)}</a>'
        else:
            author = escape(author)
        if not (REFS / filename).is_file():
            raise FileNotFoundError(filename)
        target = "../../../refs/BJ/" + escape(filename)
        idx = Path(filename).stem.split("_")[-1]
        records[idx] = (f'<a href="{target}"><img loading="lazy" src="{target}" alt="{escape(filename)}"></a>'
                        f'<small>{author} · {escape(date[:10])} · <a href="{escape(url)}">来源</a> · '
                        f'<a href="{escape(license_url)}">{escape(license_name)}</a></small>')
    if set(records) != {idx for group in GROUPS.values() for idx in group}:
        raise ValueError("Photo inventory changed. Review the contact sheet labels.")
    sections = []
    for i,(title,group) in enumerate(GROUPS.items()):
        cards = "".join(f'<article><b>{label}</b>{records[idx]}</article>' for idx,label in group.items())
        sections.append(f'<details {"open" if i == 0 else ""}><summary>{title} · {len(group)}</summary>'
                        f'<section class="gallery">{cards}</section></details>')
    return "".join(sections)


def panel(title, item, target):
    svg = []
    for i,(x1,y1,x2,y2) in enumerate(item["rects_xyxy_exclusive"]):
        color = "#ffb546" if i%2 == 0 else "#40f1de"
        svg.append(f'<rect x="{x1}" y="{y1}" width="{x2-x1}" height="{y2-y1}" stroke="{color}"/>')
    diffs = item["strip_minus_brick"]
    return (f'<article><div class="title"><b>{escape(title)}</b><span>①　{diffs[0]:.1f}　　 ②　{diffs[1]:.1f}</span></div>'
            f'<a class="figure" href="{escape(target)}"><img alt="{escape(title)}" src="../../../{escape(item["file"])}">'
            f'<svg viewBox="0 0 960 720" aria-hidden="true">{"".join(svg)}</svg></a></article>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, help="R04 archive folder with fit64.png and camera.json")
    args = parser.parse_args()
    base = json.loads((R03 / "camera.json").read_text(encoding="utf8"))
    test = args.candidate.resolve() if args.candidate else R03
    if not test.is_relative_to(ROOT / "outputs/a1"):
        parser.error("Choose a capture in outputs/a1")
    meta = json.loads((test / "camera.json").read_text(encoding="utf8"))
    if (meta["cameras"]["fit64"] != base["cameras"]["fit64"] or meta["lighting"] != base["lighting"]
            or meta["supersample"] != base["supersample"]):
        parser.error("Camera, lighting or supersample mismatch")
    a = measure(REFS / "bj_125656430.jpg", PHOTO)
    b = measure(test / "fit64.png", UE)
    if b["sha256"] != meta["images"]["fit64"]:
        parser.error("Image digest differs from the camera report")
    page, output = ("candidate.html", "candidate.json") if args.candidate else ("index.html", "paving.json")
    html = Path(__file__).with_name("a1_evidence.html").read_text(encoding="utf8")
    body = panel("实拍 · Air7538  /  2022", a, "../evidence/commons/bj_125656430.jpg")
    body += panel("UE · " + test.relative_to(ROOT/"outputs/a1").as_posix(), b, "../../../" + b["file"])
    html = html.replace("@@PAIR@@", body).replace("@@GALLERY@@", gallery()).replace("@@JSON@@", output)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / output).write_text(json.dumps(dict(real=a, ue=b), indent=2) + "\n", encoding="utf8")
    (OUT / page).write_text(html, encoding="utf8")
    print(OUT / page, a["strip_minus_brick"], b["strip_minus_brick"])


if __name__ == "__main__":
    main()
