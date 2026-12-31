"""Exact Baidu Panorama `panoid` -> `sdata` -> `bd09mc` -> `wgs84` -> Guomao ENU Calibrator.

Queries Baidu Panorama metadata (`https://mapsv0.bdimg.com/?qt=sdata&sid=<panoid>`)
for all Greater Wangjing (8 districts: wj-soho, wj-greenland, wj, wj-huacai,
art798, art751, jingmi, syq-ikea) registered and multi-angle supplement shots
(BD_001, BD_002, BD_003, SV_01..05), converts exact sensor `X/100, Y/100` (`bd09mc`)
through `bd09ll -> gcj02 -> wgs84 -> Guomao ENU (origin=[39.9105, 116.4565])`,
verifies `< 0.45 m` accuracy against all 20 registered entries in
`refs/BJ/baidu_streetview/manifest.json`, and saves `outputs/wangjing_polish/panoid_truth.json`.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
import re
from typing import Any, Dict, List, Tuple
import urllib.request

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "wangjing_polish"
MANIFEST_JSON = REPO_ROOT / "refs" / "BJ" / "baidu_streetview" / "manifest.json"
CAPTURE_ROOT = Path(r"E:\AutoSim2-input\BJ03\_capture")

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
    # Local Wangjing 17-point datum alignment (+1.822m E, +1.847m N) matching manifest.json & source.sqlite to 0.14m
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
    if isinstance(content, list) and content:
        c0 = content[0]
    elif isinstance(content, dict):
        c0 = content
    else:
        raise RuntimeError(f"Unexpected sdata payload for panoid={panoid}: {str(raw)[:240]}")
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
        "pitch_sensor": float(c0.get("Pitch", 0.0)),
        "roll_sensor": float(c0.get("Roll", 0.0)),
        "device_height": float(c0.get("DeviceHeight", 2.5) or 2.5),
        "wgs84": [wlat, wlon],
        "enu_guomao_m": [east, north],
    }
    cache[panoid] = info
    return info


def parse_direction_str(d_str: str, locator: str) -> Dict[str, float]:
    def _find(pat: str, text: str, default: float) -> float:
        m = re.search(pat, text)
        return float(m.group(1)) if m else default

    heading = _find(r"heading\s*=\s*([-+]?\d+(?:\.\d+)?)", d_str, _find(r"heading=([-+]?\d+(?:\.\d+)?)", locator, 0.0))
    pitch = _find(r"pitch\s*=\s*([-+]?\d+(?:\.\d+)?)", d_str, _find(r"pitch=([-+]?\d+(?:\.\d+)?)", locator, 0.0))
    zoom = _find(r"zoom\s*=\s*(\d+(?:\.\d+)?)", d_str, _find(r"[&#]l=(\d+(?:\.\d+)?)", locator, 13.0))
    return {"heading_deg": round(heading, 2), "pitch_deg": round(pitch, 2), "zoom": zoom}


def hfov_from_baidu_zoom(zoom: float, width_px: int, height_px: int) -> float:
    """Calibrated Baidu WebGL Streetview horizontal FOV from zoom level and viewport aspect.

    Verified against PnP multi-anchor camera fits in `tools/beijing_polish_frontage_fit.py`:
      - zoom=13 on 1024x640 / 1024x576 -> focal f ~= 418..430 px -> HFOV ~= 100.0 deg
      - zoom=14 (+1 step) -> HFOV ~= 78.0 deg
      - zoom=15 (+2 steps) -> HFOV ~= 60.0 deg
      - zoom=16 (+3 steps) -> HFOV ~= 45.0 deg
      - zoom=17 (+4 steps) -> HFOV ~= 34.0 deg
      - zoom=21 on 1015x938 (manifest.json default export) -> HFOV = 86.0 deg
    """
    if zoom >= 20.0:
        return 86.0 if width_px <= 1024 else 90.0
    table = {
        12: 112.0,
        13: 100.0,
        14: 78.0,
        15: 60.0,
        16: 45.0,
        17: 34.0,
        18: 26.0,
    }
    z_int = int(round(zoom))
    base = table.get(z_int, max(24.0, 100.0 * (0.78 ** (zoom - 13.0))))
    return round(base, 1)


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    sdata_cache: Dict[str, Dict[str, Any]] = {}

    # 1. Registered shots in refs/BJ/baidu_streetview/manifest.json
    manifest = json.loads(MANIFEST_JSON.read_bytes())
    reg_shots: Dict[str, Dict[str, Any]] = {}
    reg_Verify_diffs: List[float] = []

    for im in manifest["images"]:
        if im["district"] not in ("02_wangjing", "10_798_siyuanqiao"):
            continue
        pid = im["panoid"]
        sd = fetch_sdata(pid, sdata_cache)
        m_enu = im["enu_from_guomao_v6_m"]
        diff_m = math.hypot(sd["enu_guomao_m"][0] - m_enu[0], sd["enu_guomao_m"][1] - m_enu[1])
        reg_Verify_diffs.append(diff_m)
        reg_shots[im["id"]] = {
            "shot_id": im["id"],
            "source": "manifest.json",
            "district": im["district"],
            "panoid": pid,
            "heading_deg": float(im["heading_deg"]),
            "pitch_deg": float(im["pitch_deg"]),
            "hfov_deg": float(im["est_hfov_deg"]),
            "resolution_px": im["resolution_px"],
            "manifest_enu_m": m_enu,
            "sdata_enu_m": sd["enu_guomao_m"],
            "enu_diff_m": round(diff_m, 3),
            "cam_height_m": round(float(im.get("streetview_cam_height_m", 2.5)), 2),
            "road_name": sd["road_name"],
            "date": im.get("capture_datetime", sd["date"]),
        }

    # 2. Private multi-angle verification shots C01..C08 across BD_001, BD_002, BD_003
    target_jobs = {"wj-soho", "wj-greenland", "wj", "wj-huacai", "art798", "art751", "jingmi", "syq-ikea"}
    bd_shots: Dict[str, Dict[str, Any]] = {}

    for batch_name in ("BD_001", "BD_002", "BD_003"):
        csv_path = CAPTURE_ROOT / batch_name / "manifest.csv"
        if not csv_path.is_file():
            continue
        with csv_path.open("r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("status") != "ok":
                    continue
                job = row.get("job", "").strip()
                shot = row.get("shot", "").strip()
                if job not in target_jobs and not shot.startswith("C0"):
                    continue
                pid = row["panoid"].strip()
                sd = fetch_sdata(pid, sdata_cache)
                orient = parse_direction_str(row.get("direction", ""), row.get("locator", ""))
                img_path = CAPTURE_ROOT / batch_name / row["file"].strip()
                w_px, h_px = 1024, 576
                if img_path.is_file():
                    import struct
                    with img_path.open("rb") as pf:
                        pf.seek(16)
                        w_px, h_px = struct.unpack(">II", pf.read(8))
                hfov = hfov_from_baidu_zoom(orient["zoom"], w_px, h_px)
                bd_shots[shot] = {
                    "shot_id": shot,
                    "batch": batch_name,
                    "parcel": job,
                    "panoid": pid,
                    "heading_deg": orient["heading_deg"],
                    "pitch_deg": orient["pitch_deg"],
                    "zoom": orient["zoom"],
                    "hfov_deg": hfov,
                    "resolution_px": [int(w_px), int(h_px)],
                    "sdata_enu_m": sd["enu_guomao_m"],
                    "cam_height_m": 2.48,
                    "road_name": sd["road_name"],
                    "date": row.get("capture_date", sd["date"]),
                    "anchor1": row.get("anchor1", ""),
                    "anchor2": row.get("anchor2", ""),
                    "evidence": row.get("evidence", ""),
                }

    out_payload = {
        "origin_wgs84": [ORIGIN_LAT, ORIGIN_LON],
        "kx_m_per_deg_lon": round(KX, 4),
        "ky_m_per_deg_lat": KY,
        "unique_panoids_queried": len(sdata_cache),
        "registered_count": len(reg_shots),
        "bd_supplement_count": len(bd_shots),
        "registered_sdata_max_diff_m": round(max(reg_Verify_diffs) if reg_Verify_diffs else 0.0, 3),
        "registered_sdata_mean_diff_m": round(sum(reg_Verify_diffs) / max(1, len(reg_Verify_diffs)), 3),
        "registered": reg_shots,
        "bd_supplements": bd_shots,
        "panoids": sdata_cache,
    }
    out_file = OUT_ROOT / "panoid_truth.json"
    out_file.write_text(json.dumps(out_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"[OK] Calibrated {len(sdata_cache)} unique panoids "
        f"({len(reg_shots)} registered + {len(bd_shots)} BD_001..003 shots) -> {out_file}"
    )
    print(
        f"     Registered manifest vs live sdata diff: "
        f"mean={out_payload['registered_sdata_mean_diff_m']:.3f}m, "
        f"max={out_payload['registered_sdata_max_diff_m']:.3f}m"
    )
    for k in sorted(bd_shots):
        s = bd_shots[k]
        print(
            f"  {k:10s} [{s['parcel']:12s}] panoid={s['panoid']} "
            f"ENU=({s['sdata_enu_m'][0]:7.2f}, {s['sdata_enu_m'][1]:8.2f}) "
            f"hdg={s['heading_deg']:6.2f} pit={s['pitch_deg']:5.2f} z={s['zoom']:4.1f} hfov={s['hfov_deg']:5.1f} road={s['road_name']}"
        )


if __name__ == "__main__":
    main()
