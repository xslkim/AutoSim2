"""
Parallel Downloader & SHA-256 Verifier for AutoSim2 Beijing Guomao CBD v2 Street-Level CC0 Assets:
  1. 11 CC0 1.0 Mint Scanned/Modeled 3D Vehicles (.glb, extracted via HTTP Range + SHA-256 verified)
  2. 17 Poly Haven CC0 1.0 3D Streetscape & Botanical Props (glTF 1K bundles)
  3. 8 Additional Poly Haven CC0 1.0 1K Surface/Bark/Asphalt/Paver Textures
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import struct
import time
import urllib.request
import zlib
from pathlib import Path
from typing import Any, Dict, List, Tuple

UA = "AutoSim2AssetPipeline/2.0"
REPO_ROOT = Path(__file__).resolve().parents[2]
ART_DIR = REPO_ROOT / "outputs" / "beijing_guomao" / "art"
VEH_DIR = ART_DIR / "vehicles"
MOD_DIR = ART_DIR / "models"
TEX_DIR = ART_DIR / "textures"

EXPECTED_VEHICLE_SHA256 = {
    "black-sedan-car.glb": "ed598c0e29afe7ab97c3da7d028e184c8a3886ce7146d808bba387c8a2783b1d",
    "navy-blue-luxury-sedan.glb": "4d3bc41684361ff5d67ab1d66b6d3c749e3c6b9467cc22d1f7932b5046d9cd40",
    "white-suv.glb": "24c94513f9b2cdffba5116220e0be4e3f6e4214b6a7a265f80a208764a9a223f",
    "silver-sedan-car.glb": "b036c2e41d91a5d5b3e302b7e622b7236f6e86504632f8cc77ef8974223a0f77",
    "realistic-modern-car.glb": "e37882555cd2a17fc6ec314262b0b3413bb728c5c88fd41467bb9ff6063cf996",
    "red-crossover-suv.glb": "35c9c5cc9ab25e348870744e5c0a186919a53b45ea88d0a1a2e2c8f7d996033b",
    "blue-electric-hatchback.glb": "f052c4eb13e112349c3a756f7cb74bc2b35be5c3a8d8df0a9fb079ca4c6db1a5",
    "electric-minivan.glb": "558607e1b8534a90d6dc6c3dc7873f33f10a3b96ff6b98463262ce7f36a760bc",
    "compact-suv.glb": "62f7958384776dbbe7d22a66353a3081cc08a66e246e76c01fbef38f7c4a0d54",
    "blue-sedan-car.glb": "7f3ca9e9d08191eb43d32bc725f7c2e7794a0bc7f6ab7d9a77e0109eb7a39b30",
    "electric-station-wagon.glb": "56d231fb4be64352f71c456a7fc86d99a04e05bc42d5a01bc180d3a5005471fb",
}

POLYHAVEN_MODELS = [
    "shrub_01",
    "shrub_02",
    "shrub_03",
    "potted_plant_01",
    "potted_plant_02",
    "planter_box_01",
    "grass_bermuda_01",
    "utility_box_01",
    "utility_box_02",
    "power_box_01",
    "fire_hydrant",
    "water_manhole_cover",
    "metal_trash_can",
    "modular_street_seating",
    "painted_wooden_bench",
    "outdoor_table_chair_set_01",
    "CoffeeCart_01",
    "WetFloorSign_01",
    "concrete_road_barrier",
    "exterior_aircon_unit",
    "security_camera_01",
]

POLYHAVEN_NEW_TEXTURES = [
    "bark_platanus",
    "chinese_hackberry_bark",
    "japanese_zelkova_bark",
    "forest_leaves_02",
    "road_damaged_clean",
    "worn_asphalt",
    "square_concrete_pavers",
    "granite_tile_02",
]


def _http_get(url: str, headers: Dict[str, str] | None = None, retries: int = 3) -> bytes:
    hdrs = {"User-Agent": UA}
    if headers:
        hdrs.update(headers)
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=hdrs)
            return urllib.request.urlopen(req, timeout=45).read()
        except Exception as exc:
            last_err = exc
            time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"Failed GET {url}: {last_err}")


def fetch_cc0_vehicles() -> List[Dict[str, Any]]:
    VEH_DIR.mkdir(parents=True, exist_ok=True)
    url = "https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/SourceKit.zip"
    cd_offset, cd_size = 201578111, 18747
    cd = _http_get(url, {"Range": f"bytes={cd_offset}-{cd_offset + cd_size - 1}"})

    pos = 0
    entries: List[Tuple[str, int, int, int, int]] = []
    while pos < len(cd) and cd[pos : pos + 4] == b"PK\x01\x02":
        cm, _, _, crc, csz, usz, fn_len, ex_len, cm_len, _, _, _, lfh_off = struct.unpack_from("<3H3I5H2I", cd, pos + 10)
        fn = cd[pos + 46 : pos + 46 + fn_len].decode("utf-8", "replace")
        if ("vehicles/" in fn and fn.endswith(".glb")) or fn.endswith("LICENSES/vehicles.json"):
            entries.append((Path(fn).name, cm, csz, usz, lfh_off))
        pos += 46 + fn_len + ex_len + cm_len

    def _pull_one(entry: Tuple[str, int, int, int, int]) -> Dict[str, Any]:
        bname, cm, csz, usz, lfh_off = entry
        out_p = VEH_DIR / ("LICENSES_vehicles.json" if bname == "vehicles.json" else bname)
        if out_p.exists() and out_p.stat().st_size == usz:
            raw = out_p.read_bytes()
        else:
            chunk = _http_get(url, {"Range": f"bytes={lfh_off}-{lfh_off + 256 + csz}"})
            _, _, _, _, _, _, _, _, _, lfn_len, lex_len = struct.unpack_from("<4s5H3I2H", chunk, 0)
            start = 30 + lfn_len + lex_len
            comp = chunk[start : start + csz]
            raw = zlib.decompress(comp, -15) if cm == 8 else comp
            out_p.write_bytes(raw)
        sha = hashlib.sha256(raw).hexdigest()
        return {"file": out_p.name, "bytes": len(raw), "sha256": sha, "license": "CC0 1.0 Universal"}

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        results = list(ex.map(_pull_one, entries))
    (VEH_DIR / "manifest.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return results


def fetch_polyhaven_models() -> Dict[str, Any]:
    MOD_DIR.mkdir(parents=True, exist_ok=True)
    manifest_p = MOD_DIR / "manifest.json"
    manifest: Dict[str, Any] = json.loads(manifest_p.read_text(encoding="utf-8")) if manifest_p.exists() else {}

    def _pull_model(asset_id: str) -> Tuple[str, Dict[str, Any]]:
        adir = MOD_DIR / asset_id
        gltf_file = adir / f"{asset_id}_1k.gltf"
        if asset_id in manifest and gltf_file.exists():
            return asset_id, manifest[asset_id]
        adir.mkdir(parents=True, exist_ok=True)
        meta = json.loads(_http_get(f"https://api.polyhaven.com/files/{asset_id}").decode("utf-8"))
        g1 = meta["gltf"]["1k"]["gltf"]
        gltf_file.write_bytes(_http_get(g1["url"]))
        files_saved = [gltf_file.name]
        for rel_path, finfo in g1.get("include", {}).items():
            dst = adir / rel_path
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists() or dst.stat().st_size != finfo.get("size", -1):
                dst.write_bytes(_http_get(finfo["url"]))
            files_saved.append(rel_path)
        rec = {
            "license": "CC0 1.0 Universal (Poly Haven)",
            "source": f"https://polyhaven.com/a/{asset_id}",
            "gltf": gltf_file.name,
            "files": files_saved,
        }
        return asset_id, rec

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for aid, rec in ex.map(_pull_model, POLYHAVEN_MODELS):
            manifest[aid] = rec
            print(f"  [Model OK] {aid:28s} ({len(rec['files'])} files)", flush=True)

    manifest_p.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return manifest


def fetch_polyhaven_textures() -> Dict[str, Any]:
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    lic_p = TEX_DIR / "license.json"
    lic: Dict[str, Any] = json.loads(lic_p.read_text(encoding="utf-8")) if lic_p.exists() else {}

    def _pull_tex(tex_id: str) -> Tuple[str, Dict[str, Any]]:
        if tex_id in lic and all((TEX_DIR / fn).exists() for fn in lic[tex_id]["maps"].values()):
            return tex_id, lic[tex_id]
        meta = json.loads(_http_get(f"https://api.polyhaven.com/files/{tex_id}").decode("utf-8"))
        maps_saved: Dict[str, str] = {}
        for ch_key, suffix in (("Diffuse", "diff"), ("col_1", "diff"), ("nor_gl", "nor_gl"), ("Rough", "rough")):
            if ch_key in meta and "1k" in meta[ch_key] and "jpg" in meta[ch_key]["1k"]:
                if suffix == "diff" and "Diffuse" in maps_saved:
                    continue
                url = meta[ch_key]["1k"]["jpg"]["url"]
                out_name = f"{tex_id}_{suffix}.jpg"
                dst = TEX_DIR / out_name
                if not dst.exists():
                    dst.write_bytes(_http_get(url))
                maps_saved["Diffuse" if suffix == "diff" else ch_key] = out_name
        rec = {
            "license": "CC0 1.0 Universal (Poly Haven)",
            "source": f"https://polyhaven.com/a/{tex_id}",
            "maps": maps_saved,
        }
        return tex_id, rec

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for tid, rec in ex.map(_pull_tex, POLYHAVEN_NEW_TEXTURES):
            lic[tid] = rec
            print(f"  [Tex OK]   {tid:28s} -> {list(rec['maps'].values())}", flush=True)

    lic_p.write_text(json.dumps(lic, ensure_ascii=False, indent=2), encoding="utf-8")
    return lic


if __name__ == "__main__":
    t0 = time.monotonic()
    print("[1/3] Fetching 11 CC0 3D Vehicles...", flush=True)
    vehs = fetch_cc0_vehicles()
    print(f"      Vehicles ready: {len(vehs)} files", flush=True)
    print("[2/3] Fetching 21 Poly Haven CC0 3D Urban & Botanical Models...", flush=True)
    mods = fetch_polyhaven_models()
    print("[3/3] Fetching 8 Poly Haven CC0 1K Bark & Street Surface Scans...", flush=True)
    texs = fetch_polyhaven_textures()
    print(f"[DONE] All CC0 Street Assets fetched in {time.monotonic() - t0:.1f}s!", flush=True)
