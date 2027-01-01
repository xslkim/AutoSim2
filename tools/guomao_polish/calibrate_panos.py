"""Exact Baidu Panorama `panoid` -> `sdata` -> `bd09mc` -> `wgs84` -> Guomao ENU Calibrator
for the Entire Greater Guomao Region (`BeijingGuomao` — Core CBD + 5 East Chaoyang Sub-Districts).

Calibrates:
  1. All 22 `GM_001` stereo & blind-holdout streetviews (`GM-01-F/R` .. `GM-10-F/R`, `GM-HO1-S`, `GM-HO2-S`)
  2. All 8 `refs/BJ/baidu_streetview` East Chaoyang registered streetviews (`E11`, `E12`, `E13`, `E14`)
  3. All `BD_004..010` (`C10-*`, `C13-*`, `C14-*`) stereo streetviews for `joy-pilot`, `jinchan`, `jinchan-north`

Writes `outputs/guomao_polish/panoid_truth.json`.
"""

from __future__ import annotations

import csv
import glob
import json
import math
from pathlib import Path
import re
from typing import Any, Dict, List, Tuple
import urllib.request

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "guomao_polish"
GM_CAPTURE_DIR = Path(r"E:\AutoSim2-input\BJ_CAPTURE\GM_001")
BD_CAPTURE_ROOT = Path(r"E:\AutoSim2-input\BJ03\_capture")
BJ_MANIFEST_JSON = REPO_ROOT / "refs" / "BJ" / "baidu_streetview" / "manifest.json"
CBD_MANIFEST_JSON = REPO_ROOT / "refs" / "BJ_CBD" / "streetview" / "manifest.json"

ORIGIN_LAT = 39.9105
ORIGIN_LON = 116.4565
KX = 111319.49 * math.cos(math.radians(ORIGIN_LAT))
KY = 111035.0

MCBAND = [12890594.86, 8362377.87, 5591021.0, 3481989.83, 1678043.12, 0.0]
MC2LL = [
    [1.410526172116255e-8, 0.00000898305509648872, -1.9939833816331, 200.9824383106796, -187.2403703815547, 91.6087516669843, -23.38765649603339, 2.57121317296198, -0.03801003308653, 17337981.2],
    [-7.435856389565537e-9, 0.000008983055097726239, -0.78625201886289, 96.32687599759846, -1.85204757529826, -59.36935905485877, 47.40033549296737, -16.50741931063887, 2.28786674699375, 10260144.86],
    [-3.030883460898826e-8, 0.00000898305509983578, 0.30071316287616, 59.74293618442277, 7.357984074871, -25.38371002664745, 13.45380521110908, -3.29883767235584, 0.32710905363475, 6856817.37],
    [-1.981981304930552e-8, 0.000008983055099779535, 0.03278182852591, 40.31678527705744, 0.65659298677277, -4.44255534477492, 0.85341911805263, 0.12923347998204, -0.04625736007561, 4482777.06],
    [3.09191371068437e-9, 0.000008983055096812155, 0.00006995724062, 23.10934304144901, -0.00023663490511, -0.6321817810242, -0.00663494467273, 0.03430082397953, -0.00466043876332, 2555164.4],
    [2.890871144776878e-9, 0.000008983055095805407, -3.068298e-8, 7.47137025468032, -0.00000353937994, -0.02145144861037, -0.00001234426596, 0.00010322952773, -0.00000323890364, 826088.5],
]
X_PI = math.pi * 3000.0 / 180.0
A_WGS = 6378245.0
EE = 0.00669342162296594323


def bd09mc_to_bd09ll(x: float, y: float) -> Tuple[float, float]:
    ax, ay = abs(x), abs(y)
    c = MC2LL[-1]
    for i, b in enumerate(MCBAND):
        if ay >= b:
            c = MC2LL[i]
            break
    lon = c[0] + c[1] * ax
    t = ay / c[9]
    lat = c[2] + c[3] * t + c[4] * t**2 + c[5] * t**3 + c[6] * t**4 + c[7] * t**5 + c[8] * t**6
    return (lat if y >= 0 else -lat), (lon if x >= 0 else -lon)


def bd09ll_to_gcj02(bd_lat: float, bd_lon: float) -> Tuple[float, float]:
    x = bd_lon - 0.0065
    y = bd_lat - 0.006
    z = math.hypot(x, y) - 0.00002 * math.sin(y * X_PI)
    theta = math.atan2(y, x) - 0.000003 * math.cos(x * X_PI)
    return z * math.sin(theta), z * math.cos(theta)


def _dlat(x: float, y: float) -> float:
    ret = -100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 0.1 * x * y + 0.2 * math.sqrt(abs(x))
    ret += (20.0 * math.sin(6.0 * x * math.pi) + 20.0 * math.sin(2.0 * x * math.pi)) * 2.0 / 3.0
    ret += (20.0 * math.sin(y * math.pi) + 40.0 * math.sin(y / 3.0 * math.pi)) * 2.0 / 3.0
    ret += (160.0 * math.sin(y / 12.0 * math.pi) + 320.0 * math.sin(y * math.pi / 30.0)) * 2.0 / 3.0
    return ret


def _dlon(x: float, y: float) -> float:
    ret = 300.0 + x + 2.0 * y + 0.1 * x * x + 0.1 * x * y + 0.1 * math.sqrt(abs(x))
    ret += (20.0 * math.sin(6.0 * x * math.pi) + 20.0 * math.sin(2.0 * x * math.pi)) * 2.0 / 3.0
    ret += (20.0 * math.sin(x * math.pi) + 40.0 * math.sin(x / 3.0 * math.pi)) * 2.0 / 3.0
    ret += (150.0 * math.sin(x / 12.0 * math.pi) + 300.0 * math.sin(x / 30.0 * math.pi)) * 2.0 / 3.0
    return ret


def wgs_to_gcj(lat: float, lon: float) -> Tuple[float, float]:
    dlat = _dlat(lon - 105.0, lat - 35.0)
    dlon = _dlon(lon - 105.0, lat - 35.0)
    radlat = math.radians(lat)
    magic = 1.0 - EE * math.sin(radlat) ** 2
    sm = math.sqrt(magic)
    dlat = (dlat * 180.0) / ((A_WGS * (1.0 - EE)) / (magic * sm) * math.pi)
    dlon = (dlon * 180.0) / (A_WGS / sm * math.cos(radlat) * math.pi)
    return lat + dlat, lon + dlon


def gcj02_to_wgs84(glat: float, glon: float) -> Tuple[float, float]:
    lat, lon = glat, glon
    for _ in range(5):
        p_lat, p_lon = wgs_to_gcj(lat, lon)
        lat += glat - p_lat
        lon += glon - p_lon
    return lat, lon


def bd09mc_to_guomao_enu(mc_x: float, mc_y: float) -> Tuple[float, float, float, float]:
    blat, blon = bd09mc_to_bd09ll(mc_x, mc_y)
    glat, glon = bd09ll_to_gcj02(blat, blon)
    wlat, wlon = gcj02_to_wgs84(glat, glon)
    east = (wlon - ORIGIN_LON) * KX + 1.8215
    north = (wlat - ORIGIN_LAT) * KY + 1.8471
    return round(east, 3), round(north, 3), round(wlat, 7), round(wlon, 7)


def fetch_sdata(panoid: str, cache: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    if panoid in cache:
        return cache[panoid]
    url = f"https://mapsv0.bdimg.com/?qt=sdata&sid={panoid}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        raw = json.loads(resp.read().decode("utf-8", errors="replace"))
    content = raw.get("content")
    c0 = content[0] if isinstance(content, list) and content else (content if isinstance(content, dict) else None)
    if not c0:
        raise RuntimeError(f"Unexpected sdata payload for panoid={panoid}: {str(raw)[:200]}")
    mc_x = float(c0["X"]) / 100.0
    mc_y = float(c0["Y"]) / 100.0
    east, north, wlat, wlon = bd09mc_to_guomao_enu(mc_x, mc_y)
    info = {
        "panoid": panoid,
        "road_name": c0.get("RoadName", ""),
        "date": c0.get("Date", "") or c0.get("TimeLine", ""),
        "bd09mc_x": round(mc_x, 3),
        "bd09mc_y": round(mc_y, 3),
        "z_raw": float(c0.get("Z", 0.0)),
        "move_dir": float(c0.get("MoveDir", 0.0)),
        "north_dir": float(c0.get("NorthDir", 0.0)),
        "device_height": float(c0.get("DeviceHeight", 2.5) or 2.5),
        "wgs84": [wlat, wlon],
        "enu_guomao_m": [east, north],
    }
    cache[panoid] = info
    return info


def parse_pose(d_str: str, locator: str) -> Tuple[float, float, float]:
    def _find(pat: str, text: str, default: float | None) -> float | None:
        m = re.search(pat, text or "")
        return float(m.group(1)) if m else default

    hdg = _find(r"heading\s*=\s*([-+]?\d+(?:\.\d+)?)", d_str, None)
    if hdg is None:
        hdg = _find(r"heading=([-+]?\d+(?:\.\d+)?)", locator, None)
    if hdg is None:
        hdg = _find(r"([-+]?\d+(?:\.\d+)?)\s*°", d_str, 0.0)
    pit = _find(r"pitch\s*=\s*([-+]?\d+(?:\.\d+)?)", d_str, _find(r"pitch=([-+]?\d+(?:\.\d+)?)", locator, 0.0))
    zm = _find(r"zoom\s*=\s*(\d+(?:\.\d+)?)", d_str, _find(r"[&#]l=(\d+(?:\.\d+)?)", locator, 13.0))
    return round(float(hdg or 0.0) % 360.0, 2), round(float(pit or 0.0), 2), float(zm or 13.0)


def hfov_from_zoom(zoom: float, w: int, h: int) -> float:
    aspect = w / max(1.0, float(h))
    if zoom >= 19.0:
        # Pixel-verified Baidu WebGL default l=21 streetview VFOV = 59.5 deg -> 85.0 deg on 16:10, 63.6 deg on 1015x938
        vfov_rad = math.radians(59.5)
        return round(math.degrees(2.0 * math.atan(aspect * math.tan(0.5 * vfov_rad))), 1)
    # Pixel-verified Baidu WebGL wide l=12..18 VFOV table (zoom=13 -> VFOV=65.5 deg -> 91.6 deg on 16:10, 70.1 deg on 1015x938)
    vfov_table = {12: 75.0, 13: 65.5, 14: 52.0, 15: 40.0, 16: 30.0, 17: 22.5, 18: 17.0}
    z_clamped = max(12.0, min(18.0, float(zoom)))
    z0 = int(math.floor(z_clamped))
    z1 = min(18, z0 + 1)
    f = z_clamped - z0
    vfov_deg = vfov_table[z0] * (1.0 - f) + vfov_table[z1] * f
    return round(math.degrees(2.0 * math.atan(aspect * math.tan(0.5 * math.radians(vfov_deg)))), 1)


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    cache: Dict[str, Dict[str, Any]] = {}
    records: Dict[str, Dict[str, Any]] = {}

    # 1. GM_001 (22 shots: 10 F/R stereo pairs + 2 blind holdout shots)
    with (GM_CAPTURE_DIR / "manifest.csv").open("r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            sid = row["shot"].strip()
            pid = row["panoid"].strip()
            img_p = GM_CAPTURE_DIR / row["file"].strip()
            w, h = Image.open(img_p).size
            sd = fetch_sdata(pid, cache)
            hdg, pit, zm = parse_pose(row.get("direction", ""), row.get("locator", ""))
            records[sid] = {
                "id": sid,
                "job": "guomao-cbd-core",
                "is_holdout": sid.startswith("GM-HO"),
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
                "evidence_zh": row.get("evidence", ""),
            }

    # 2. East Chaoyang Registered E11 / E12 / E13 / E14
    bj_m = json.loads(BJ_MANIFEST_JSON.read_bytes())
    bj_items = bj_m["images"] if isinstance(bj_m, dict) and "images" in bj_m else bj_m
    e_to_job = {"E11": "joy-pilot", "E12": "gaobeidian", "E13": "guangqu", "E14": "jinchan"}
    for it in bj_items:
        iid = str(it.get("id", ""))
        prefix = iid[:3]
        if prefix not in e_to_job:
            continue
        pid = str(it.get("panoid", "")).strip()
        img_p = REPO_ROOT / "refs" / "BJ" / "baidu_streetview" / it["file"]
        w, h = Image.open(img_p).size
        sd = fetch_sdata(pid, cache)
        hdg = float(it.get("heading_deg", 0.0))
        pit = float(it.get("pitch_deg", 0.0))
        records[iid] = {
            "id": iid,
            "job": e_to_job[prefix],
            "is_holdout": False,
            "file_abs": str(img_p),
            "wh": [w, h],
            "panoid": pid,
            "enu_m": [sd["enu_guomao_m"][0], sd["enu_guomao_m"][1], 2.48],
            "heading_deg": round(hdg, 2),
            "pitch_deg": round(pit, 2),
            "zoom": 21.0,
            "hfov_deg": 86.0,
            "date": it.get("capture_date", sd["date"]),
            "road_name": sd["road_name"],
            "position_zh": it.get("location_zh", iid),
            "evidence_zh": it.get("description_zh", ""),
        }

    # 3. BD_004..010 Outer Guomao Stereo Shots (C10 -> joy-pilot, C13 -> jinchan, C14 -> jinchan-north)
    c_to_job = {"C10": "joy-pilot", "C13": "jinchan", "C14": "jinchan-north"}
    for mf in sorted(glob.glob(str(BD_CAPTURE_ROOT / "BD_*" / "manifest.csv"))):
        bdir = Path(mf).parent
        with open(mf, encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                sid = (row.get("shot") or row.get("id") or "").strip()
                if sid[:3] not in c_to_job:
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
                records[sid] = {
                    "id": sid,
                    "job": c_to_job[sid[:3]],
                    "is_holdout": False,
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
                    "position_zh": row.get("position", "") or row.get("location", ""),
                    "evidence_zh": row.get("evidence", "") or row.get("note", ""),
                }

    out_json = OUT_ROOT / "panoid_truth.json"
    out_json.write_text(
        json.dumps({"unique_panoids": len(cache), "total_shots": len(records), "records": records}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[GUOMAO PANOID CALIBRATED] {len(records)} shots ({len(cache)} unique panoids) -> {out_json}")
    for k, r in records.items():
        if r["job"] == "guomao-cbd-core":
            print(f"  {k:9s} | ENU=({r['enu_m'][0]:8.2f}, {r['enu_m'][1]:8.2f}) | hdg={r['heading_deg']:6.2f} pit={r['pitch_deg']:6.2f} hfov={r['hfov_deg']:5.1f} | {r['position_zh']}")


if __name__ == "__main__":
    main()
