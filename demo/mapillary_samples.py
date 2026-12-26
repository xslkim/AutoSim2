"""Small, attributed set for checking camera direction and scene appearance."""

import csv
import datetime
import getpass
import io
import json
import math
import urllib.request
from urllib.parse import quote, urlparse

from mapillary_check import DIR, OUT, Direct, query
from PIL import Image


def rank(img, lat, lon, h):
    a, b = img["geometry"]["coordinates"]
    d = math.hypot((a - lon) * 111320 * math.cos(math.radians(lat)), (b - lat) * 110900)
    angle = img.get("compass_angle")
    delta = abs((angle - h + 180) % 360 - 180) if angle is not None else 180
    return d + delta * 0.65, round(d, 1), round(delta, 1)


def main():
    tok = getpass.getpass("Mapillary access token: ").strip()
    data = json.loads((DIR / "mapillary.json").read_text())
    wide = query(tok, [120.6200, 31.3030, 120.641, 31.328])
    if wide.get("status") == 200:
        print("Gusu extended", len(wide["images"]), flush=True)
        (DIR / "gusu_extended.json").write_text(json.dumps(wide, indent=2))
        data["gusu_pingjiang_01"] = wide
    with (OUT / "street_reference_research/camera_queries.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))[1:]
    seen = set()
    out = []
    for row in rows:
        tile, cam = row[1:3]
        items = data[tile]["images"]
        lat, lon, heading = map(float, row[3:6])

        def rating(p):
            return rank(p, lat, lon, heading)

        got = 0
        for p in sorted(items, key=rating):
            if p["id"] in seen:
                continue
            _, dist, ang = rating(p)
            if dist > 450:
                continue
            seen.add(p["id"])
            req = urllib.request.Request(
                "https://graph.mapillary.com/" + p["id"] + "?fields=id,creator,thumb_1024_url,is_pano",
                headers={"Authorization": "OAuth " + tok},
            )
            try:
                with urllib.request.build_opener(Direct).open(req, timeout=15) as f:
                    desc = json.load(f)
                src = desc["thumb_1024_url"]
                if urlparse(src).scheme != "https":
                    raise ValueError()
                name = tile.split("_")[0] + "_" + cam + "_" + p["id"] + ".jpg"
                creator = desc["creator"]["username"]
                with urllib.request.urlopen(src, timeout=15) as f:
                    raw = f.read()
                with Image.open(io.BytesIO(raw)) as im:
                    im.verify()
                (DIR / name).write_bytes(raw)
                out.append(
                    dict(
                        file=name,
                        creator=creator,
                        credit="https://www.mapillary.com/app/user/" + quote(creator),
                        source="https://www.mapillary.com/app/?pKey=" + p["id"],
                        license="CC BY-SA",
                        terms="https://help.mapillary.com/hc/en-us/articles/115001770409-CC-BY-SA-license-for-open-data",
                        camera=cam,
                        distance_m=dist,
                        angle_delta=ang,
                        is_pano=desc.get("is_pano"),
                        date=datetime.date.fromtimestamp(p["captured_at"] / 1000).isoformat(),
                    )
                )
                (DIR / "mapillary_samples.json").write_text(json.dumps(out, indent=2))
                print(name, dist, ang, desc.get("is_pano"), flush=True)
            except Exception as e:
                print(type(e).__name__, getattr(e, "code", ""), flush=True)
                break
            got += 1
            if got == 2:
                break


if __name__ == "__main__":
    main()
