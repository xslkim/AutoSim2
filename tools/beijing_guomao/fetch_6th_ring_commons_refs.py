"""
Fetch unmodified, open-licensed (CC0 / CC BY / CC BY-SA) Wikimedia Commons reference photographs
for Beijing 6th-Ring Landmark Hubs (`refs/BJ_6TH_RING/`), strictly following the colleague SOP
in `docs/street_image_sources.md` and `demo/download_references.py` with full license & source attribution.
"""

from __future__ import annotations

import io
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "refs" / "BJ_6TH_RING"

CATEGORIES = [
    ("bcia_t3", "Category:Beijing_Capital_International_Airport_Terminal_3", 3),
    ("lugou_bridge", "Category:Lugou_Bridge", 2),
    ("universal_bj", "Category:Universal_Beijing_Resort", 2),
    ("tongzhou_canal", "Category:Grand_Canal_(China)_in_Beijing", 3),
    ("tongzhou_district", "Category:Tongzhou_District,_Beijing", 3),
    ("ring6_g4501", "Category:China_National_Highway_G4501", 2),
]

SEARCH_QUERIES = [
    ("tongzhou_bmc", "Tongzhou Grand Canal Beijing", 3),
    ("tongzhou_randeng", "Randeng Pagoda Tongzhou", 2),
    ("changping_wenyu", "Changping Beijing bridge river", 2),
]


def _fetch_pages(params: dict) -> list[dict]:
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(
        {
            "action": "query",
            "prop": "imageinfo",
            "iiprop": "url|extmetadata|size|mime",
            "iiurlwidth": "1280",
            "format": "json",
            **params,
        }
    )
    req = urllib.request.Request(
        api,
        headers={"User-Agent": "AutoSim2-ReferenceScout/0.2 (clean-room open-license urban reference)"},
    )
    try:
        data = json.loads(urllib.request.urlopen(req, timeout=25).read().decode("utf-8"))
    except Exception as exc:
        print(f"[WARN] Query {params} failed: {exc}", flush=True)
        return []
    return list((data.get("query", {}).get("pages") or {}).values())


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    credits = []
    seen = set()

    tasks = []
    for prefix, cat, limit_n in CATEGORIES:
        tasks.append((prefix, cat, limit_n, {"generator": "categorymembers", "gcmtitle": cat, "gcmtype": "file", "gcmlimit": "20"}))
    for prefix, qstr, limit_n in SEARCH_QUERIES:
        tasks.append((prefix, f"search:{qstr}", limit_n, {"generator": "search", "gsrsearch": qstr, "gsrnamespace": "6", "gsrlimit": "18"}))

    for prefix, label, limit_n, qparams in tasks:
        pages = _fetch_pages(qparams)
        saved_for_cat = 0
        for pg in pages:
            if saved_for_cat >= limit_n:
                break
            title = str(pg.get("title", ""))
            if title in seen:
                continue
            ii = (pg.get("imageinfo") or [{}])[0]
            if ii.get("mime") not in ("image/jpeg", "image/png"):
                continue
            meta = ii.get("extmetadata") or {}
            lic = str((meta.get("LicenseShortName") or {}).get("value", ""))
            lic_url = str((meta.get("LicenseUrl") or {}).get("value", ""))
            artist = str((meta.get("Artist") or {}).get("value", ""))
            date_val = str((meta.get("DateTimeOriginal") or {}).get("value", ""))
            if not (lic.startswith("CC BY") or lic.startswith("CC0") or "Public domain" in lic):
                continue
            ext = ".jpg" if ii["mime"] == "image/jpeg" else ".png"
            pid = pg["pageid"]
            fname = f"{prefix}_{pid}{ext}"
            fpath = OUT_DIR / fname
            if fpath.is_file():
                seen.add(title)
                saved_for_cat += 1
                credits.append(
                    {
                        "file": fname,
                        "pageid": pid,
                        "title": title,
                        "source_query": label,
                        "artist_html": artist,
                        "captured_date": date_val,
                        "license": lic,
                        "license_url": lic_url,
                        "description_url": ii.get("descriptionurl", ""),
                        "width": ii.get("thumbwidth") or ii.get("width"),
                        "height": ii.get("thumbheight") or ii.get("height"),
                    }
                )
                print(f"[Cached] {fname} ({lic}) - {title}", flush=True)
                continue

            turl = ii.get("thumburl") or ii.get("url")
            if not turl:
                continue
            try:
                time.sleep(1.0)
                r2 = urllib.request.Request(
                    turl,
                    headers={"User-Agent": "AutoSim2-ReferenceScout/0.2 (clean-room open-license urban reference)"},
                )
                raw = urllib.request.urlopen(r2, timeout=25).read()
                with Image.open(io.BytesIO(raw)) as im:
                    im.verify()
                fpath.write_bytes(raw)
                seen.add(title)
                saved_for_cat += 1
                credits.append(
                    {
                        "file": fname,
                        "pageid": pid,
                        "title": title,
                        "source_query": label,
                        "artist_html": artist,
                        "captured_date": date_val,
                        "license": lic,
                        "license_url": lic_url,
                        "description_url": ii.get("descriptionurl", ""),
                        "width": ii.get("thumbwidth") or ii.get("width"),
                        "height": ii.get("thumbheight") or ii.get("height"),
                    }
                )
                print(f"[Saved] {fname} ({lic}) - {title}", flush=True)
            except Exception as exc:
                print(f"[Skip] {title}: {exc}", flush=True)

    (OUT_DIR / "manifest.json").write_text(json.dumps(credits, ensure_ascii=False, indent=2), encoding="utf-8")
    readme_lines = [
        "# 北京六环核心节点 Wikimedia Commons 开放授权实拍参考库（`refs/BJ_6TH_RING/`）",
        "",
        "严格遵循同事在 `docs/street_image_sources.md` 与 `demo/download_references.py` 建立的开放许可实拍采集规范，归档以下含完整作者、许可协议（CC0 / CC BY / CC BY-SA）与来源页的六环核心门户参考照片：",
        "",
    ]
    for rec in credits:
        readme_lines.append(f"- `{rec['file']}`：{rec['title']}（许可：`{rec['license']}`，来源：{rec['description_url']}）")
    (OUT_DIR / "README.md").write_text("\n".join(readme_lines) + "\n", encoding="utf-8")
    print(f"[DONE] Saved {len(credits)} licensed 6th-Ring reference photos to {OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()
