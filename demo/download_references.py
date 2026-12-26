"""Fetch unmodified Wikimedia Commons previews with source and credit records."""

import csv
import io
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parents[1] / "outputs"
dest = OUT / "demo/references"
dest.mkdir(parents=True, exist_ok=True)
with (OUT / "street_reference_research/commons_candidates.csv").open(encoding="utf-8-sig") as f:
    header, *rows = csv.reader(f)
ids = [
    55870178,
    144986638,
    31690099,
    31690100,
    31690103,
    31690114,
    60631504,
    83226726,
    199608218,
    125656430,
    125656556,
    95589802,
    130812597,
    92237740,
    165715340,
    89654031,
    150173860,
    89654029,
    148681197,
    120912667,
    64037985,
    60631496,
    31690104,
    72168817,
    52740936,
    59843646,
    60613554,
]
byid = {int(r[1]): r for r in rows}
with (dest / "credits.csv").open("w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["本地文件", "街区", "标题", "作者", "拍摄日期", "授权标记", "授权链接", "来源页", "说明"])
    for num in ids:
        row = byid[num]
        assert row[12].startswith(("CC BY", "CC0")) and row[13].startswith(
            ("https://creativecommons.org/", "http://creativecommons.org/")
        )
        prefix = {"姑苏": "gs", "亦庄": "bj", "园区": "sip"}[row[0]]
        img = dest / f"{prefix}_{num}.jpg"
        if not img.exists():
            url = (
                "https://commons.wikimedia.org/wiki/Special:FilePath/"
                + urllib.parse.quote(row[2].replace(" ", "_"))
                + "?width=960"
            )
            for link in [url, row[15]]:
                try:
                    time.sleep(1.2)
                    req = urllib.request.Request(
                        link,
                        headers={"User-Agent": "AutoSim2-ReferenceScout/0.1 (desktop reference lookup)"},
                    )
                    with urllib.request.urlopen(req, timeout=18) as r:
                        data = r.read()
                    with Image.open(io.BytesIO(data)) as im:
                        im.verify()
                    img.write_bytes(data)
                    break
                except Exception as exc:
                    print(num, type(exc).__name__, getattr(exc, "code", ""), flush=True)
                    if getattr(exc, "code", 0) == 429:
                        time.sleep(60)
        if img.is_file():
            print(img.name, img.stat().st_size, flush=True)
            w.writerow([img.name, row[0], row[2], row[11], row[8], row[12], row[13], row[14], row[16]])
            f.flush()
