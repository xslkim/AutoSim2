"""
Scalable 1km x 1km Beijing City-Wide Tiled OpenStreetMap Fetcher & Stitcher (`fetch_beijing_tiles.py` v4.0).

Designed to scale across ALL of Beijing using a deterministic 1,000m x 1,000m ENU Tile Grid
anchored at `ORIGIN_WGS84 = (39.9105°N, 116.4565°E)`:
  - Tile `(tx, ty)` covers `X in [tx*1000, (tx+1)*1000] m`, `Y in [ty*1000, (ty+1)*1000] m`.
  - Queries Overpass API in resilient 3km x 3km super-chunks (with automatic mirror failover),
    caches individual `1km x 1km` tile JSONs in `outputs/beijing_guomao/geo/tiles/`, and merges
    deduplicated nodes/ways/relations into `outputs/beijing_guomao/geo/beijing_tiled_osm.json`
    (preserving 100% of existing `guomao_osm.json` data as baseline).
"""

from __future__ import annotations

import argparse
import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "beijing_guomao"
GEO_DIR = OUT_ROOT / "geo"
TILES_DIR = GEO_DIR / "tiles"

ORIGIN_LAT = 39.9105
ORIGIN_LON = 116.4565
KX = 111319.49 * math.cos(math.radians(ORIGIN_LAT))
KY = 111035.0

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]


def enu_to_wgs84(x_m: float, y_m: float) -> Tuple[float, float]:
    return (ORIGIN_LAT + y_m / KY, ORIGIN_LON + x_m / KX)


def wgs84_to_enu(lat: float, lon: float) -> Tuple[float, float]:
    return ((lon - ORIGIN_LON) * KX, (lat - ORIGIN_LAT) * KY)


def fetch_overpass_bbox(s_lat: float, w_lon: float, n_lat: float, e_lon: float) -> Dict[str, Any]:
    bbox = f"{s_lat:.6f},{w_lon:.6f},{n_lat:.6f},{e_lon:.6f}"
    query = f"""
[out:json][timeout:90];
(
  way["building"]({bbox});
  relation["building"]({bbox});
  way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified|service)$"]({bbox});
  way["leisure"~"^(park|garden|pitch|stadium)$"]({bbox});
  way["landuse"~"^(grass|meadow|forest|recreation_ground|commercial|retail)$"]({bbox});
  way["natural"="water"]({bbox});
  relation["natural"="water"]({bbox});
  way["waterway"~"^(river|canal|riverbank)$"]({bbox});
);
out body;
>;
out skel qt;
""".strip()

    data_bytes = urllib.parse.urlencode({"data": query}).encode("utf-8")
    last_err = None
    for ep in OVERPASS_ENDPOINTS:
        try:
            req = urllib.request.Request(
                ep,
                data=data_bytes,
                headers={
                    "User-Agent": "AutoSim2-BeijingCityBuilder/4.0 (procedural-urban-research)",
                    "Accept": "application/json",
                },
            )
            with urllib.request.urlopen(req, timeout=95) as resp:
                raw = resp.read().decode("utf-8")
                parsed = json.loads(raw)
                if "elements" in parsed:
                    return parsed
        except Exception as exc:
            last_err = exc
            print(f"  [WARN] {ep} failed ({exc}), trying next mirror...", flush=True)
            time.sleep(1.5)
    raise RuntimeError(f"All Overpass endpoints failed for bbox {bbox}: {last_err}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tx-min", type=int, default=-3)
    ap.add_argument("--tx-max", type=int, default=2)
    ap.add_argument("--ty-min", type=int, default=-3)
    ap.add_argument("--ty-max", type=int, default=2)
    args = ap.parse_args()

    GEO_DIR.mkdir(parents=True, exist_ok=True)
    TILES_DIR.mkdir(parents=True, exist_ok=True)

    # Seed global store from existing `guomao_osm.json` so core ways/IDs stay 100% deterministic
    nodes: Dict[str, List[float]] = {}
    ways: Dict[int, Dict[str, Any]] = {}
    relations: Dict[int, Dict[str, Any]] = {}

    base_osm = GEO_DIR / "guomao_osm.json"
    if base_osm.exists():
        bdata = json.loads(base_osm.read_text(encoding="utf-8"))
        nodes.update(bdata.get("nodes", {}))
        for w in bdata.get("ways", []):
            ways[int(w["id"])] = w
        for r in bdata.get("relations", []):
            relations[int(r["id"])] = r
        print(f"[Init] Loaded baseline guomao_osm.json: {len(nodes)} nodes, {len(ways)} ways, {len(relations)} rels", flush=True)

    # Fetch missing 1km x 1km tiles grouped in 3km x 3km super-chunks for fast, polite Overpass queries
    needed_tiles: List[Tuple[int, int]] = []
    for tx in range(args.tx_min, args.tx_max + 1):
        for ty in range(args.ty_min, args.ty_max + 1):
            tp = TILES_DIR / f"tile_{tx:+03d}_{ty:+03d}.json"
            if tp.exists():
                tdata = json.loads(tp.read_text(encoding="utf-8"))
                nodes.update(tdata.get("nodes", {}))
                for w in tdata.get("ways", []):
                    ways[int(w["id"])] = w
                for r in tdata.get("relations", []):
                    relations[int(r["id"])] = r
            else:
                needed_tiles.append((tx, ty))

    if needed_tiles:
        # Group into 3x3 km super-blocks
        super_blocks: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}
        for tx, ty in needed_tiles:
            sb_key = (math.floor((tx - args.tx_min) / 3), math.floor((ty - args.ty_min) / 3))
            super_blocks.setdefault(sb_key, []).append((tx, ty))

        for idx_sb, (sb_key, sub_tiles) in enumerate(sorted(super_blocks.items()), 1):
            x0 = min(t[0] for t in sub_tiles) * 1000.0 - 80.0
            x1 = (max(t[0] for t in sub_tiles) + 1) * 1000.0 + 80.0
            y0 = min(t[1] for t in sub_tiles) * 1000.0 - 80.0
            y1 = (max(t[1] for t in sub_tiles) + 1) * 1000.0 + 80.0
            s_lat, w_lon = enu_to_wgs84(x0, y0)
            n_lat, e_lon = enu_to_wgs84(x1, y1)
            print(f"[Fetch {idx_sb}/{len(super_blocks)}] Querying Overpass super-chunk X=[{x0:.0f},{x1:.0f}]m Y=[{y0:.0f},{y1:.0f}]m ({len(sub_tiles)} 1km² tiles)...", flush=True)
            ov = fetch_overpass_bbox(s_lat, w_lon, n_lat, e_lon)

            chunk_nodes: Dict[str, List[float]] = {}
            chunk_ways: List[Dict[str, Any]] = []
            chunk_rels: List[Dict[str, Any]] = []
            for el in ov.get("elements", []):
                et = el.get("type")
                if et == "node":
                    nid = str(el["id"])
                    coord = [round(float(el["lon"]), 7), round(float(el["lat"]), 7)]
                    chunk_nodes[nid] = coord
                    nodes[nid] = coord
                elif et == "way":
                    w_obj = {"id": int(el["id"]), "nodes": el.get("nodes", []), "tags": el.get("tags", {})}
                    chunk_ways.append(w_obj)
                    ways[w_obj["id"]] = w_obj
                elif et == "relation":
                    r_obj = {"id": int(el["id"]), "members": el.get("members", []), "tags": el.get("tags", {})}
                    chunk_rels.append(r_obj)
                    relations[r_obj["id"]] = r_obj

            print(f"  -> Received {len(chunk_nodes)} nodes, {len(chunk_ways)} ways, {len(chunk_rels)} relations", flush=True)

            # Partition & cache per 1km x 1km tile JSON
            for tx, ty in sub_tiles:
                tx0, tx1 = tx * 1000.0 - 60.0, (tx + 1) * 1000.0 + 60.0
                ty0, ty1 = ty * 1000.0 - 60.0, (ty + 1) * 1000.0 + 60.0
                t_ways = []
                used_nids = set()
                for w in chunk_ways:
                    w_nids = [str(n) for n in w.get("nodes", [])]
                    pts = [chunk_nodes.get(n) or nodes.get(n) for n in w_nids]
                    pts = [p for p in pts if p is not None]
                    if not pts:
                        continue
                    ex, ey = wgs84_to_enu(pts[0][1], pts[0][0])
                    if tx0 <= ex <= tx1 and ty0 <= ey <= ty1:
                        t_ways.append(w)
                        used_nids.update(w_nids)
                t_nodes = {nid: (chunk_nodes.get(nid) or nodes[nid]) for nid in used_nids if (nid in chunk_nodes or nid in nodes)}
                tp = TILES_DIR / f"tile_{tx:+03d}_{ty:+03d}.json"
                tp.write_text(
                    json.dumps(
                        {
                            "tile_xy": [tx, ty],
                            "bounds_enu_m": [tx * 1000.0, ty * 1000.0, (tx + 1) * 1000.0, (ty + 1) * 1000.0],
                            "origin": {"lat": ORIGIN_LAT, "lon": ORIGIN_LON},
                            "nodes": t_nodes,
                            "ways": t_ways,
                            "relations": chunk_rels,
                        },
                        ensure_ascii=False,
                    ),
                    encoding="utf-8",
                )
            time.sleep(1.0)

    # Write unified stitched metropolitan dataset + tile index manifest
    bldg_count = sum(1 for w in ways.values() if "building" in w.get("tags", {}))
    merged_path = GEO_DIR / "beijing_tiled_osm.json"
    merged_path.write_text(
        json.dumps(
            {
                "schema": "autosim2.beijing.tiled_osm.v4",
                "origin": {"lat": ORIGIN_LAT, "lon": ORIGIN_LON},
                "tile_size_m": 1000.0,
                "active_tile_bounds": [args.tx_min, args.ty_min, args.tx_max, args.ty_max],
                "nodes": nodes,
                "ways": list(ways.values()),
                "relations": list(relations.values()),
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    manifest = {
        "schema": "autosim2.beijing.tile_manifest.v4",
        "origin_wgs84": {"lat": ORIGIN_LAT, "lon": ORIGIN_LON},
        "tile_size_m": 1000.0,
        "tx_range": [args.tx_min, args.tx_max],
        "ty_range": [args.ty_min, args.ty_max],
        "num_tiles": (args.tx_max - args.tx_min + 1) * (args.ty_max - args.ty_min + 1),
        "area_km2": (args.tx_max - args.tx_min + 1) * (args.ty_max - args.ty_min + 1),
        "total_nodes": len(nodes),
        "total_ways": len(ways),
        "total_relations": len(relations),
        "total_building_ways": bldg_count,
    }
    (GEO_DIR / "tile_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[DONE] Stitched {manifest['num_tiles']} 1km² Beijing tiles ({manifest['area_km2']} km²): {manifest}", flush=True)


if __name__ == "__main__":
    main()
