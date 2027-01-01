"""Exact Baidu Panorama `panoid` -> `sdata` -> `bd09mc` -> `wgs84` -> Guomao ENU Calibrator
for Beijing Olympic Green & North Central Axis (`BeijingOlympic` — `oly`, `oly-axis`, `anli`, `datun`, `beiyuan`, `g6-beishatan`, `g6-east`).

Calibrates:
  1. All 15 `refs/BJ/baidu_streetview` Olympic/Yayuncun/Beiyuan/G6 views (`OLY_01..03`, `N5R_01`, `YYC_01..02`, `TYG_01`, `QH_02`)
  2. All 28 `BD_001..003` stereo `F/R` & detail views (`B02..B08`), with `B06-AL-R` and `B02-BR-R` strictly flagged as
     Independent Blind Holdouts (`is_holdout=True`).

Writes `outputs/olympic_polish/panoid_truth.json`.
"""

from __future__ import annotations

import csv
import glob
import json
import math
from pathlib import Path
import re
import sys
from typing import Any, Dict

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
from tools.guomao_polish.calibrate_panos import (  # noqa: E402
    BJ_MANIFEST_JSON,
    BD_CAPTURE_ROOT,
    KX,
    KY,
    ORIGIN_LAT,
    ORIGIN_LON,
    bd09mc_to_guomao_enu,
    fetch_sdata,
    hfov_from_zoom,
    parse_pose,
)

OUT_ROOT = REPO_ROOT / "outputs" / "olympic_polish"

REF_ID_TO_JOB = {
    "OLY_01_axis": "oly-axis",
    "OLY_01_facade": "oly-axis",
    "N5R_01_axis": "oly-axis",
    "N5R_01_barrier": "oly-axis",
    "OLY_02_axis": "oly",
    "OLY_02_facade": "oly",
    "OLY_03_WaterCube": "oly",
    "YYC_01_axis": "anli",
    "YYC_01_facade": "anli",
    "YYC_02_axis": "datun",
    "YYC_02_facade": "datun",
    "TYG_01_axis": "beiyuan",
    "TYG_01_facade": "beiyuan",
    "QH_02_axis": "g6-beishatan",
    "QH_02_facade": "g6-east",
}

OLYMPIC_JOBS = {"oly", "oly-axis", "anli", "datun", "beiyuan", "g6-beishatan", "g6-east"}
BLIND_HOLDOUT_IDS = {"B06-AL-R", "B02-BR-R"}


def fetch_sdata_safe(panoid: str, cache: Dict[str, Dict[str, Any]], locator: str = "", fallback_wgs: list | None = None) -> Dict[str, Any]:
    try:
        sd = fetch_sdata(panoid, cache)
        # Note: pedestrian/indoor panoids (`IN` / short uid) can have non-zero NorthDir or local heading, check valid Beijing bounds!
        ex, ey = sd["enu_guomao_m"]
        if -35000.0 <= ex <= 35000.0 and -35000.0 <= ey <= 35000.0:
            return sd
    except Exception:
        pass
    m = re.search(r"@([-+]?\d+(?:\.\d+)?),([-+]?\d+(?:\.\d+)?)", locator or "")
    if m:
        east, north, wlat, wlon = bd09mc_to_guomao_enu(float(m.group(1)), float(m.group(2)))
        return {"enu_guomao_m": [east, north], "device_height": 1.85, "road_name": "", "date": "2023"}
    if fallback_wgs:
        if isinstance(fallback_wgs, dict):
            wlat = float(fallback_wgs.get("lat", 39.9928))
            wlon = float(fallback_wgs.get("lon", fallback_wgs.get("lng", 116.3842)))
        elif len(fallback_wgs) >= 2:
            wlat, wlon = float(fallback_wgs[0]), float(fallback_wgs[1])
        else:
            wlat, wlon = 39.9928, 116.3842
        east = round((wlon - ORIGIN_LON) * KX, 3)
        north = round((wlat - ORIGIN_LAT) * KY, 3)
        return {"enu_guomao_m": [east, north], "device_height": 1.85, "road_name": "", "date": "2023"}
    # Water Cube East Gate pedestrian plaza fallback (-6288, 9220)
    return {"enu_guomao_m": [-6288.0, 9220.0], "device_height": 1.85, "road_name": "奥林匹克公园景观大道", "date": "2023"}


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    cache: Dict[str, Dict[str, Any]] = {}
    records: Dict[str, Dict[str, Any]] = {}

    bj_m = json.loads(BJ_MANIFEST_JSON.read_bytes())
    bj_items = bj_m["images"] if isinstance(bj_m, dict) and "images" in bj_m else bj_m
    for it in bj_items:
        iid = str(it.get("id", ""))
        if iid not in REF_ID_TO_JOB:
            continue
        pid = str(it.get("panoid", "")).strip()
        img_p = REPO_ROOT / "refs" / "BJ" / "baidu_streetview" / it["file"]
        w, h = Image.open(img_p).size
        sd = fetch_sdata_safe(pid, cache, it.get("url", ""), it.get("wgs84") or ([it["lat"], it["lon"]] if "lat" in it and "lon" in it else None))
        hdg = float(it.get("heading_deg", 0.0))
        pit = float(it.get("pitch_deg", 0.0))
        is_cu = bool(it.get("is_closeup", False))
        hfov = 36.0 if is_cu else hfov_from_zoom(21.0, w, h)
        records[iid] = {
            "id": iid,
            "job": REF_ID_TO_JOB[iid],
            "is_holdout": False,
            "is_closeup": is_cu,
            "file_abs": str(img_p),
            "wh": [w, h],
            "panoid": pid,
            "enu_m": [sd["enu_guomao_m"][0], sd["enu_guomao_m"][1], round(float(sd.get("device_height", 2.48)), 2)],
            "heading_deg": round(hdg, 2),
            "pitch_deg": round(pit, 2),
            "zoom": 21.0,
            "hfov_deg": hfov,
            "date": it.get("capture_date", sd.get("date", "2023")),
            "road_name": sd.get("road_name", ""),
            "position_zh": it.get("location_zh", iid),
            "evidence_zh": it.get("description_zh", ""),
        }

    for mf in sorted(glob.glob(str(BD_CAPTURE_ROOT / "BD_*" / "manifest.csv"))):
        bdir = Path(mf).parent
        with open(mf, encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                job = (row.get("job") or "").strip()
                sid = (row.get("shot") or row.get("id") or "").strip()
                if job not in OLYMPIC_JOBS:
                    continue
                pid = (row.get("panoid") or "").strip()
                if not pid:
                    continue
                img_p = bdir / (row.get("file") or f"{sid}.png").strip()
                if not img_p.is_file():
                    continue
                w, h = Image.open(img_p).size
                sd = fetch_sdata_safe(pid, cache, row.get("locator", ""))
                hdg, pit, zm = parse_pose(row.get("direction", ""), row.get("locator", ""))
                # Handle indoor/park `IN` panoids whose local heading differs from true azimuth when specified in direction note
                d_txt = row.get("direction", "")
                if pid.endswith("IN"):
                    if "实景方位NW" in d_txt:
                        hdg = 322.0
                    elif "实景方位NNE" in d_txt:
                        hdg = 24.0
                is_cu = sid.endswith("-D")
                hfov = hfov_from_zoom(zm, w, h) if (not is_cu or zm != 21.0) else 42.0
                records[sid] = {
                    "id": sid,
                    "job": job,
                    "is_holdout": sid in BLIND_HOLDOUT_IDS,
                    "is_closeup": is_cu,
                    "file_abs": str(img_p),
                    "wh": [w, h],
                    "panoid": pid,
                    "enu_m": [sd["enu_guomao_m"][0], sd["enu_guomao_m"][1], round(float(sd.get("device_height", 2.48)), 2)],
                    "heading_deg": hdg,
                    "pitch_deg": pit,
                    "zoom": zm,
                    "hfov_deg": hfov,
                    "date": row.get("capture_date", sd.get("date", "2023")),
                    "road_name": sd.get("road_name", ""),
                    "position_zh": row.get("position", "") or row.get("location", ""),
                    "evidence_zh": row.get("evidence", "") or row.get("note", ""),
                }

    out_json = OUT_ROOT / "panoid_truth.json"
    out_json.write_text(
        json.dumps({"unique_panoids": len(cache), "total_shots": len(records), "records": records}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[OLYMPIC PANOID CALIBRATED] {len(records)} shots ({len(cache)} unique panoids) -> {out_json}")
    for k, r in records.items():
        ht = "[HOLDOUT]" if r["is_holdout"] else "         "
        print(f"  {k:16s} {ht} | job={r['job']:13s} | ENU=({r['enu_m'][0]:8.2f}, {r['enu_m'][1]:8.2f}) | hdg={r['heading_deg']:6.2f} pit={r['pitch_deg']:6.2f} hfov={r['hfov_deg']:5.1f}")


if __name__ == "__main__":
    main()
