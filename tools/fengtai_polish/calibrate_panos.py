"""Exact Baidu Panorama `panoid` -> `sdata` -> `bd09mc` -> `wgs84` -> Guomao ENU Calibrator
for South & West Beijing (`BeijingFengtai` — Fengtai Science Park & ABP, Xingong Wanda, Nanyuan BRT South Axis, plus West Fushi BRT & Tiancun).

Calibrates:
  1. All 8 `refs/BJ/baidu_streetview/{16_nanyuan_southaxis,17_xihongmen_xingong,18_fengtai_abp_huaxiang,21_tiancun_fushilu}` views
  2. All 46 `BD_004..009` stereo `F/R` views (`F01..F06`, `H04`, `H05`), with `F03-ZD-R` (`fengke`) and `F01-TL-R` (`nanyuan-brt`)
     strictly flagged as Independent Blind Holdouts (`is_holdout=True`).

Writes `outputs/fengtai_polish/panoid_truth.json`.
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

OUT_ROOT = REPO_ROOT / "outputs" / "fengtai_polish"

REF_ID_TO_JOB = {
    "S16_axis": "nanyuan-brt",
    "S16_facade": "nanyuan-heyi",
    "S17_axis": "xingong",
    "S17_facade": "xingong",
    "S18_axis": "fengke",
    "S18_facade": "fengtai-abp",
    "W21_axis": "fushi-brt",
    "W21_facade": "tiancun",
}

FENGTAI_JOBS = {
    "fengke",
    "fengtai-abp",
    "xingong",
    "xingong-south",
    "nanyuan-brt",
    "nanyuan-north",
    "nanyuan-heyi",
    "fushi-brt",
    "tiancun",
}
BLIND_HOLDOUT_IDS = {"F03-ZD-R", "F01-TL-R"}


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
                if job not in FENGTAI_JOBS:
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
    print(f"[FENGTAI PANOID CALIBRATED] {len(records)} shots ({len(cache)} unique panoids) -> {out_json}")
    for k, r in records.items():
        ht = "[HOLDOUT]" if r["is_holdout"] else "         "
        print(f"  {k:13s} {ht} | job={r['job']:14s} | ENU=({r['enu_m'][0]:9.2f}, {r['enu_m'][1]:9.2f}) | hdg={r['heading_deg']:6.2f} pit={r['pitch_deg']:6.2f} hfov={r['hfov_deg']:5.1f}")


if __name__ == "__main__":
    main()
