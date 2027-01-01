"""Exact Baidu Panorama `panoid` -> `sdata` -> `bd09mc` -> `wgs84` -> Guomao ENU Calibrator
for the Entire Greater Hepingli Region (`BeijingHepingli` — Core + Ditan + Bridge + Taiyanggong).

Calibrates:
  1. All 22 `HPL_001` stereo & blind-holdout streetviews (`HPL-01-F/R` .. `HPL-10-F/R`, `HPL-HO1-S`, `HPL-HO2-S`)
  2. Registered `TYG_02_axis` / `TYG_02_facade` (`refs/BJ/baidu_streetview/09_taiyanggong_beiyuan`)
  3. All `BD_004..010` `C09-*` stereo streetviews for `taiyanggong` / `taiyanggong-north`

Writes `outputs/hepingli_polish/panoid_truth.json`.
"""

from __future__ import annotations

import csv
import glob
import json
import math
from pathlib import Path
from typing import Any, Dict
import sys

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
from tools.guomao_polish.calibrate_panos import (  # noqa: E402
    BJ_MANIFEST_JSON,
    BD_CAPTURE_ROOT,
    fetch_sdata,
    hfov_from_zoom,
    parse_pose,
)

OUT_ROOT = REPO_ROOT / "outputs" / "hepingli_polish"
HPL_CAPTURE_DIR = Path(r"E:\AutoSim2-input\BJ_CAPTURE\HPL_001")


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    cache: Dict[str, Dict[str, Any]] = {}
    records: Dict[str, Dict[str, Any]] = {}

    # 1. HPL_001 (22 shots: 10 F/R stereo pairs + 2 blind holdout shots)
    with (HPL_CAPTURE_DIR / "manifest.csv").open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            sid = row["shot"].strip()
            pid = row["panoid"].strip()
            job = row["job"].strip()
            img_p = HPL_CAPTURE_DIR / row["file"].strip()
            w, h = Image.open(img_p).size
            sd = fetch_sdata(pid, cache)
            hdg, pit, zm = parse_pose(row.get("direction", ""), row.get("locator", ""))
            records[sid] = {
                "id": sid,
                "job": job,
                "is_holdout": sid.startswith("HPL-HO"),
                "file_abs": str(img_p),
                "wh": [w, h],
                "panoid": pid,
                "enu_m": [sd["enu_guomao_m"][0], sd["enu_guomao_m"][1], round(sd["device_height"], 2)],
                "heading_deg": hdg,
                "pitch_deg": pit,
                "zoom": zm,
                "hfov_deg": hfov_from_zoom(zm, w, h),
                "date": row.get("capture_date", sd["date"]),
                "road_name": sd["road_name"],
                "position_zh": row.get("position", ""),
                "anchor1": row.get("anchor1", ""),
                "anchor2": row.get("anchor2", ""),
                "evidence_zh": row.get("evidence", ""),
            }

    # 2. Registered TYG_02 views
    bj_m = json.loads(BJ_MANIFEST_JSON.read_bytes())
    bj_items = bj_m["images"] if isinstance(bj_m, dict) and "images" in bj_m else bj_m
    for it in bj_items:
        iid = str(it.get("id", ""))
        if not iid.startswith("TYG_02"):
            continue
        pid = str(it.get("panoid", "")).strip()
        img_p = REPO_ROOT / "refs" / "BJ" / "baidu_streetview" / it["file"]
        w, h = Image.open(img_p).size
        sd = fetch_sdata(pid, cache)
        hdg = float(it.get("heading_deg", 0.0))
        pit = float(it.get("pitch_deg", 0.0))
        records[iid] = {
            "id": iid,
            "job": "taiyanggong",
            "is_holdout": False,
            "file_abs": str(img_p),
            "wh": [w, h],
            "panoid": pid,
            "enu_m": [sd["enu_guomao_m"][0], sd["enu_guomao_m"][1], round(sd["device_height"], 2)],
            "heading_deg": round(hdg, 2),
            "pitch_deg": round(pit, 2),
            "zoom": 21.0,
            "hfov_deg": hfov_from_zoom(21.0, w, h),
            "date": it.get("capture_date", sd["date"]),
            "road_name": sd["road_name"],
            "position_zh": it.get("location_zh", iid),
            "evidence_zh": it.get("description_zh", ""),
        }

    # 3. BD_004..010 C09-* stereo shots for taiyanggong / taiyanggong-north
    for mf in sorted(glob.glob(str(BD_CAPTURE_ROOT / "BD_*" / "manifest.csv"))):
        bdir = Path(mf).parent
        with open(mf, encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                sid = (row.get("shot") or row.get("id") or "").strip()
                if not sid.startswith("C09"):
                    continue
                pid = (row.get("panoid") or "").strip()
                if not pid:
                    continue
                img_p = bdir / (row.get("file") or f"{sid}.png").strip()
                if not img_p.is_file():
                    continue
                w, h = Image.open(img_p).size
                sd = fetch_sdata(pid, cache)
                hdg, pit, zm = parse_pose(row.get("direction", ""), row.get("locator", ""))
                ex, ey = sd["enu_guomao_m"]
                job_assigned = "taiyanggong-north" if ey >= 7000.0 else "taiyanggong"
                records[sid] = {
                    "id": sid,
                    "job": job_assigned,
                    "is_holdout": False,
                    "file_abs": str(img_p),
                    "wh": [w, h],
                    "panoid": pid,
                    "enu_m": [ex, ey, round(sd["device_height"], 2)],
                    "heading_deg": hdg,
                    "pitch_deg": pit,
                    "zoom": zm,
                    "hfov_deg": hfov_from_zoom(zm, w, h),
                    "date": row.get("capture_date", sd["date"]),
                    "road_name": sd["road_name"],
                    "position_zh": row.get("position", "") or row.get("location", ""),
                    "evidence_zh": row.get("evidence", "") or row.get("note", ""),
                }

    out_json = OUT_ROOT / "panoid_truth.json"
    out_json.write_text(
        json.dumps({"unique_panoids": len(cache), "total_shots": len(records), "records": records}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[HEPINGLI PANOID CALIBRATED] {len(records)} shots ({len(cache)} unique panoids) -> {out_json}")
    for k, r in records.items():
        print(f"  {k:12s} | job={r['job']:17s} | ENU=({r['enu_m'][0]:8.2f}, {r['enu_m'][1]:8.2f}) | hdg={r['heading_deg']:6.2f} pit={r['pitch_deg']:6.2f} hfov={r['hfov_deg']:5.1f} | {r['position_zh'][:34]}")


if __name__ == "__main__":
    main()
