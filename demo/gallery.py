"""Write a static, offline UE review page with per-file attribution."""

import csv
import html
import json
import shutil
from pathlib import Path

out = Path(__file__).resolve().parents[1] / "outputs/demo"
ref = out / "references"
renders = out / "renders/suzhou/gusu_pingjiang_01/final"
for k in ["A", "C"]:
    shutil.copyfile(out.parent / f"quality_review/gs_{k}_original.png", out / f"before_{k}.png")


def link(url, text):
    esc = html.escape
    return f'<a target="_blank" rel="noopener" href="{esc(url)}">{esc(text)}</a>'


def card(file, origin, author, credit, tag, info):
    return f'<article data-origin="{origin}"><a href="references/{html.escape(file)}" target="_blank"><img src="references/{html.escape(file)}" alt="{html.escape(info)}" loading="lazy"></a><div>{html.escape(info)}</div><small>{author} · {credit} · {tag}</small></article>'


cards = []
with (ref / "credits.csv").open(encoding="utf-8-sig") as f:
    for filename, city, title, by, date, lic, terms, page, desc in list(csv.reader(f))[1:]:
        cards.append(card(filename, city, html.escape(by), link(page, "Commons"), link(terms, lic), title))
for item in json.loads((ref / "mapillary_samples.json").read_text("utf-8")):
    city = "亦庄" if item["file"].startswith("yizhuang") else "园区"
    desc = f"{city} · {item['date']} · 距 {item['camera']} 约 {item['distance_m']} m · 朝向差 {item['angle_delta']}°"
    cards.append(
        card(
            item["file"],
            city,
            link(item["credit"], item["creator"]),
            link(item["source"], "Mapillary"),
            link(item["terms"], "CC BY-SA"),
            desc,
        )
    )
assert len(cards) == len(list(ref.glob("*.jpg")))
template = Path(__file__).with_name("gallery.html").read_text("utf-8")
(out / "index.html").write_text(template.replace("<!--REFS-->", "\n".join(cards)), encoding="utf-8")
