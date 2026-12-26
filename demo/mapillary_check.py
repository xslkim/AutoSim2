"""Query only public image metadata. No credentials in stored URLs or results."""

import csv
import getpass
import json
import math
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
DIR = OUT / "demo/references"
DIR.mkdir(exist_ok=True, parents=True)


class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kw):
        return None


def query(token, bbox):
    args = dict(
        bbox=",".join(f"{x:.6f}" for x in bbox), fields="id,geometry,compass_angle,captured_at", limit=500
    )
    url = "https://graph.mapillary.com/images?" + urllib.parse.urlencode(args)
    req = urllib.request.Request(url, headers={"Authorization": "OAuth " + token})
    try:
        with urllib.request.build_opener(Direct).open(req, timeout=22) as f:
            response = json.load(f)
        return dict(status=200, images=response["data"], more="next" in response.get("paging", {}))
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read()).get("error", {})
        except Exception:
            msg = {}
        return dict(
            status=e.code,
            code=msg.get("code"),
            message=str(msg.get("message", "")).replace(token, "[redacted]")[:100],
        )
    except Exception as e:
        return dict(status=type(e).__name__)


def main():
    key = getpass.getpass("Mapillary access token: ").strip()
    results = {}
    with (OUT / "street_reference_research/camera_queries.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))[1:]
    for name in ["gusu_pingjiang_01", "yizhuang_ronghua_01", "sip_xinggang_01", "control_paris"]:
        pts = [(float(row[4]), float(row[3])) for row in rows if row[1] == name] or [(2.3522, 48.8566)]
        dx = 0.003 / math.cos(math.radians(pts[0][1]))
        bbox = [
            min(p[0] for p in pts) - dx,
            min(p[1] for p in pts) - 0.003,
            max(p[0] for p in pts) + dx,
            max(p[1] for p in pts) + 0.003,
        ]
        d = query(key, bbox)
        if d["status"] != 200:
            print(name, d, flush=True)
            break
        print(name, d["status"], len(d["images"]), d["more"], flush=True)
        if name == "control_paris":
            d = {"status": 200, "count": len(d["images"])}
        results[name] = dict(bbox=bbox, **d)
    if results:
        (DIR / "mapillary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
