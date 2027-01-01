"""Exact Baidu Panorama `panoid` -> `sdata` -> `bd09mc` -> `wgs84` -> Guomao ENU Calibrator
for Greater Shangdi -- Qinghe High-Speed Rail Tech Hub (`BeijingShangdi`).

Calibrates:
  1. All 11 `refs/BJ/baidu_streetview/03_shangdi` registered & closeup views (`SD_01..04`, `SD_detail_01..03`)
  2. All 33 `BD_001..010` stereo `F/R` & detail views across `shangdi-info`, `shangdi-five`, `shangdi-ten`, `shangdi-hub`, `shangdi`,
     with `H01-SJ-R` and `H06-SN-R` strictly flagged as Independent Blind Holdouts (`is_holdout=True`).

Writes `outputs/shangdi_polish/panoid_truth.json`.
"""

from __future__ import annotations

import csv
import glob
import json
from pathlib import Path
import sys
from typing import Any, Dict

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

OUT_ROOT = REPO_ROOT / "outputs" / "shangdi_polish"

REF_ID_TO_JOB = {
    "SD_01_axis": "shangdi-info",
    "SD_01_facade": "shangdi-info",
    "SD_02_axis": "shangdi-ten",
    "SD_02_facade": "shangdi-ten",
    "SD_detail_03": "shangdi-ten",
    "SD_03_axis": "shangdi-five",
    "SD_03_facade": "shangdi-five",
    "SD_detail_02": "shangdi-five",
    "SD_04_axis": "shangdi",
    "SD_04_facade": "shangdi",
    "SD_detail_01": "shangdi",
}

SHANGDI_JOBS = {"shangdi-info", "shangdi-five", "shangdi-ten", "shangdi-hub", "shangdi"}
BLIND_HOLDOUT_IDS = {"H01-SJ-R", "H06-SN-R"}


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
        sd = fetch_sdata(pid, cache)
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
            "enu_m": [sd["enu_guomao_m"][0], sd["enu_guomao_m"][1], round(sd["device_height"], 2)],
            "heading_deg": round(hdg, 2),
            "pitch_deg": round(pit, 2),
            "zoom": 21.0,
            "hfov_deg": hfov,
            "date": it.get("capture_date", sd["date"]),
            "road_name": sd["road_name"],
            "position_zh": it.get("location_zh", iid),
            "evidence_zh": it.get("description_zh", ""),
        }

    for mf in sorted(glob.glob(str(BD_CAPTURE_ROOT / "BD_*" / "manifest.csv"))):
        bdir = Path(mf).parent
        with open(mf, encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                job = (row.get("job") or "").strip()
                sid = (row.get("shot") or row.get("id") or "").strip()
                if job not in SHANGDI_JOBS:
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
                    "enu_m": [sd["enu_guomao_m"][0], sd["enu_guomao_m"][1], round(sd["device_height"], 2)],
                    "heading_deg": hdg,
                    "pitch_deg": pit,
                    "zoom": zm,
                    "hfov_deg": hfov,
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
    print(f"[SHANGDI PANOID CALIBRATED] {len(records)} shots ({len(cache)} unique panoids) -> {out_json}")
    for k, r in records.items():
        ht = "[HOLDOUT]" if r["is_holdout"] else "         "
        print(f"  {k:13s} {ht} | job={r['job']:13s} | ENU=({r['enu_m'][0]:9.2f}, {r['enu_m'][1]:8.2f}) | hdg={r['heading_deg']:6.2f} pit={r['pitch_deg']:6.2f} hfov={r['hfov_deg']:5.1f}")


if __name__ == "__main__":
    main()
