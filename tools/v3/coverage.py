"""Triage the local Mapillary metadata against delivered CityIR cameras, without network or tokens."""
import csv
import json
import math
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "outputs/demo/references"
OUT = ROOT / "outputs/v3"
SAMPLES = {"bj": "beijing/yizhuang_ronghua_01", "gs": "suzhou/gusu_pingjiang_01",
           "sip": "suzhou/sip_xinggang_01"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def rank(c, origin, frames):
    east, north, _ = c["position_en_m"]
    scale = 111319.488 * math.cos(math.radians(origin["lat"]))
    for frame in frames:
        lon, lat = frame["geometry"]["coordinates"]
        d = math.hypot((lon - origin["lon"]) * scale - east, (lat - origin["lat"]) * 111132.954 - north)
        a = frame.get("compass_angle")
        error = None if a is None else abs((a - c["bearing_deg"] + 180) % 360 - 180)
        # A panorama needs its own crop and view, never infer a match from compass alone.
        if frame.get("is_pano"):
            error = None
        yield d, error, frame


def within(row, dist, angle):
    d, a, _ = row
    return d <= dist and a is not None and a <= angle


def link(frame):
    return "https://www.mapillary.com/app/?pKey=" + str(frame["id"])


def track_checks(scene, frames):
    """Check the six downloaded BJ frames without overriding their recorded headings.

    Legacy cache lacks sequence IDs. Time neighbours are only a diagnostic proxy.
    """
    cams = {c["id"]: c for c in scene["cameras"]}
    origin = scene["origin_wgs84"]
    scale = 111319.488 * math.cos(math.radians(origin["lat"]))
    ordered = sorted(frames, key=lambda f: f["captured_at"])
    by_id = {f["id"]: i for i, f in enumerate(ordered)}
    for path in sorted((ROOT / "refs/BJ").glob("yizhuang_*_*.jpg")):
        _, view, image_id = path.stem.split("_")
        if image_id not in by_id or view not in cams:
            continue
        i = by_id[image_id]
        if i == 0 or i == len(ordered) - 1:
            continue
        prev, f, nxt = ordered[i-1:i+2]
        dt = (nxt["captured_at"] - prev["captured_at"]) / 1000
        lon, lat = prev["geometry"]["coordinates"]
        lon2, lat2 = nxt["geometry"]["coordinates"]
        de, dn = (lon2-lon)*scale, (lat2-lat)*111132.954
        dist = math.hypot(de, dn)
        if not (0 < dt <= 4 and 5 <= dist <= 70):
            continue
        bearing = math.degrees(math.atan2(de, dn)) % 360
        yield dict(photo=path.name, previous_id="id_" + prev["id"], next_id="id_" + nxt["id"],
                   dt_s=dt, span_m=round(dist, 1), movement_deg=round(bearing, 1),
                   raw_compass_deg=round(f["compass_angle"], 1), camera_deg=cams[view]["bearing_deg"],
                   source=link(f), note="temporal neighbours only, no sequence ID; motion is not camera orientation")


def camera_rows(lane, scene, source):
    frames = list({str(f["id"]): f for f in source["images"]}.values())
    years = {datetime.fromtimestamp(f["captured_at"] / 1000, timezone.utc).year for f in frames}
    for camera in scene["cameras"]:
        rows = sorted(rank(camera, scene["origin_wgs84"], frames), key=lambda r: r[0])
        close = [r for r in rows if within(r, 25, 20)]
        loose = [r for r in rows if within(r, 50, 30)]
        nearest = rows[0] if rows else None
        yield dict(lane=lane, role={"bj":"pilot", "gs":"paused", "sip":"rejected"}[lane],
                   view=camera["id"], records=len(frames), years="/".join(map(str, sorted(years))),
                   more=source.get("more"), nearest_m=round(nearest[0], 2) if nearest else "",
                   nearest_heading_error_deg=round(nearest[1], 2) if nearest and nearest[1] is not None else "",
                   nearest_link=link(nearest[2]) if nearest else "",
                   strict_25m_20deg=len(close), loose_50m_30deg=len(loose),
                   loose_links=" ".join(link(r[2]) for r in loose),
                   review="manual_review" if close else "no_strict_candidate")


def main():
    data = read(CACHE / "mapillary.json")
    report, checks = [], []
    snapshots = read(ROOT / "outputs/baseline/cameras.json")
    for lane in SAMPLES:
        scene = snapshots[lane]
        source = read(CACHE / "gusu_extended.json") if lane == "gs" else data[scene["tile_id"]]
        if source.get("status") != 200:
            raise ValueError(f"{lane}: cache is not a successful response")
        if lane == "bj":
            checks = list(track_checks(scene, source["images"]))
        rows = list(camera_rows(lane, scene, source))
        report.extend(rows)
        print(lane, len(source["images"]), "cached rows. Strict / loose by camera:",
              [(r["view"], r["strict_25m_20deg"], r["loose_50m_30deg"]) for r in rows])
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in (("coverage.csv", report), ("bearing_checks.csv", checks)):
        with (OUT / name).open("w", encoding="utf-8-sig", newline="") as f:
            if rows:
                writer = csv.DictWriter(f, fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
        print(name, len(rows), "diagnostic rows")


if __name__ == "__main__":
    main()
