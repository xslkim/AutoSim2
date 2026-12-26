"""
Scalable 1km x 1km Beijing City-Wide Tiled OpenStreetMap Fetcher & Stitcher (`fetch_beijing_tiles.py` v5.0).

Designed to scale across ALL Beijing Ring Roads (2nd Ring, 3rd Ring, 4th Ring & beyond) using a
deterministic 1,000m x 1,000m ENU Tile Grid anchored at `ORIGIN_WGS84 = (39.9105°N, 116.4565°E)`:
  - Tile `(tx, ty)` covers `X in [tx*1000, (tx+1)*1000] m`, `Y in [ty*1000, (ty+1)*1000] m`.
  - Queries Overpass API in resilient `4km x 4km` super-chunks (with 4-mirror failover, retry backoff,
    and automatic `2km x 2km` sub-split fallback on dense inner-city chunks), caches individual
    `1km x 1km` tile JSONs in `outputs/beijing_guomao/geo/tiles/`, and merges deduplicated
    nodes/ways/relations into `outputs/beijing_guomao/geo/beijing_tiled_osm.json`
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
from typing import Any, Dict, List, Set, Tuple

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
    "https://z.overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]


def enu_to_wgs84(x_m: float, y_m: float) -> Tuple[float, float]:
    return (ORIGIN_LAT + y_m / KY, ORIGIN_LON + x_m / KX)


def wgs84_to_enu(lat: float, lon: float) -> Tuple[float, float]:
    return ((lon - ORIGIN_LON) * KX, (lat - ORIGIN_LAT) * KY)


def fetch_overpass_bbox(s_lat: float, w_lon: float, n_lat: float, e_lon: float) -> Dict[str, Any]:
    bbox = f"{s_lat:.6f},{w_lon:.6f},{n_lat:.6f},{e_lon:.6f}"
    query = f"""
[out:json][timeout:120][maxsize:536870912];
(
  way["building"]({bbox});
  relation["building"]({bbox});
  way["highway"~"^(motorway|trunk|primary|secondary|tertiary|residential|unclassified)$"]({bbox});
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
    for attempt in range(2):
        for ep in OVERPASS_ENDPOINTS:
            try:
                req = urllib.request.Request(
                    ep,
                    data=data_bytes,
                    headers={
                        "User-Agent": "AutoSim2-BeijingCityBuilder/5.0 (procedural-urban-research)",
                        "Accept": "application/json",
                    },
                )
                with urllib.request.urlopen(req, timeout=125) as resp:
                    raw = resp.read().decode("utf-8")
                    parsed = json.loads(raw)
                    if "elements" in parsed:
                        return parsed
            except Exception as exc:
                last_err = exc
                print(f"  [WARN] {ep} attempt {attempt+1} failed ({exc}), trying next mirror...", flush=True)
                time.sleep(2.0 + attempt * 2.5)
    raise RuntimeError(f"All Overpass endpoints failed for bbox {bbox}: {last_err}")


def _cache_subtiles_from_ov(
    ov: Dict[str, Any],
    sub_tiles: List[Tuple[int, int]],
    nodes: Dict[str, List[float]],
    ways: Dict[int, Dict[str, Any]],
    relations: Dict[int, Dict[str, Any]],
) -> None:
    chunk_nodes: Dict[str, List[float]] = {}
    chunk_ways: Dict[int, Dict[str, Any]] = {}
    chunk_rels: List[Dict[str, Any]] = []
    for el in ov.get("elements", []):
        et = el.get("type")
        if et == "node":
            nid = str(el["id"])
            coord = [round(float(el["lon"]), 7), round(float(el["lat"]), 7)]
            chunk_nodes[nid] = coord
            nodes[nid] = coord
        elif et == "way":
            wid = int(el["id"])
            w_obj = {"id": wid, "nodes": el.get("nodes", []), "tags": el.get("tags", {})}
            chunk_ways[wid] = w_obj
            ways[wid] = w_obj
        elif et == "relation":
            rid = int(el["id"])
            r_obj = {"id": rid, "members": el.get("members", []), "tags": el.get("tags", {})}
            chunk_rels.append(r_obj)
            relations[rid] = r_obj

    print(f"  -> Received {len(chunk_nodes)} nodes, {len(chunk_ways)} ways, {len(chunk_rels)} relations", flush=True)

    # Precompute way anchor ENU coordinates once for fast O(N) tile bucketing
    way_xy: Dict[int, Tuple[float, float]] = {}
    for wid, w in chunk_ways.items():
        for n in w.get("nodes", []):
            pt = chunk_nodes.get(str(n)) or nodes.get(str(n))
            if pt is not None:
                way_xy[wid] = wgs84_to_enu(pt[1], pt[0])
                break

    for tx, ty in sub_tiles:
        tx0, tx1 = tx * 1000.0 - 70.0, (tx + 1) * 1000.0 + 70.0
        ty0, ty1 = ty * 1000.0 - 70.0, (ty + 1) * 1000.0 + 70.0
        t_way_ids: Set[int] = set()
        for wid, (ex, ey) in way_xy.items():
            if tx0 <= ex <= tx1 and ty0 <= ey <= ty1:
                t_way_ids.add(wid)

        t_rels = []
        for r in chunk_rels:
            m_wids = [int(m["ref"]) for m in r.get("members", []) if m.get("type") == "way" and int(m["ref"]) in chunk_ways]
            if any(mw in t_way_ids for mw in m_wids):
                t_rels.append(r)
                t_way_ids.update(m_wids)

        t_ways = [chunk_ways[wid] for wid in sorted(t_way_ids) if wid in chunk_ways]
        used_nids: Set[str] = set()
        for w in t_ways:
            used_nids.update(str(n) for n in w.get("nodes", []))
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
                    "relations": t_rels,
                },
                ensure_ascii=False,
                separators=(",", ":"),
            ),
            encoding="utf-8",
        )


def fetch_tile_group_resilient(
    sub_tiles: List[Tuple[int, int]],
    nodes: Dict[str, List[float]],
    ways: Dict[int, Dict[str, Any]],
    relations: Dict[int, Dict[str, Any]],
    label: str,
) -> None:
    x0 = min(t[0] for t in sub_tiles) * 1000.0 - 80.0
    x1 = (max(t[0] for t in sub_tiles) + 1) * 1000.0 + 80.0
    y0 = min(t[1] for t in sub_tiles) * 1000.0 - 80.0
    y1 = (max(t[1] for t in sub_tiles) + 1) * 1000.0 + 80.0
    s_lat, w_lon = enu_to_wgs84(x0, y0)
    n_lat, e_lon = enu_to_wgs84(x1, y1)
    print(f"[{label}] Querying Overpass X=[{x0:.0f},{x1:.0f}]m Y=[{y0:.0f},{y1:.0f}]m ({len(sub_tiles)} 1km² tiles)...", flush=True)
    try:
        ov = fetch_overpass_bbox(s_lat, w_lon, n_lat, e_lon)
        _cache_subtiles_from_ov(ov, sub_tiles, nodes, ways, relations)
    except Exception as exc:
        if len(sub_tiles) <= 1:
            raise
        mid = len(sub_tiles) // 2
        print(f"  [SPLIT] Super-chunk failed ({exc}); splitting {len(sub_tiles)} tiles into 2 sub-batches...", flush=True)
        time.sleep(2.0)
        fetch_tile_group_resilient(sub_tiles[:mid], nodes, ways, relations, f"{label}a")
        time.sleep(1.5)
        fetch_tile_group_resilient(sub_tiles[mid:], nodes, ways, relations, f"{label}b")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tx-min", type=int, default=-16)
    ap.add_argument("--tx-max", type=int, default=4)
    ap.add_argument("--ty-min", type=int, default=-9)
    ap.add_argument("--ty-max", type=int, default=9)
    ap.add_argument("--chunk-km", type=int, default=4)
    args = ap.parse_args()

    GEO_DIR.mkdir(parents=True, exist_ok=True)
    TILES_DIR.mkdir(parents=True, exist_ok=True)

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

    needed_tiles: List[Tuple[int, int]] = []
    cached_count = 0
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
                cached_count += 1
            else:
                needed_tiles.append((tx, ty))

    print(f"[Scan] Cached tiles: {cached_count} | Missing tiles to fetch: {len(needed_tiles)}", flush=True)

    if needed_tiles:
        ck = max(1, int(args.chunk_km))
        super_blocks: Dict[Tuple[int, int], List[Tuple[int, int]]] = {}
        for tx, ty in needed_tiles:
            sb_key = (math.floor((tx - args.tx_min) / ck), math.floor((ty - args.ty_min) / ck))
            super_blocks.setdefault(sb_key, []).append((tx, ty))

        total_sb = len(super_blocks)
        for idx_sb, (_sb_key, sub_tiles) in enumerate(sorted(super_blocks.items()), 1):
            fetch_tile_group_resilient(sub_tiles, nodes, ways, relations, f"Fetch {idx_sb}/{total_sb}")
            time.sleep(1.2)

    bldg_count = sum(1 for w in ways.values() if "building" in w.get("tags", {}))
    road_count = sum(1 for w in ways.values() if "highway" in w.get("tags", {}))
    merged_path = GEO_DIR / "beijing_tiled_osm.json"
    merged_path.write_text(
        json.dumps(
            {
                "schema": "autosim2.beijing.tiled_osm.v5",
                "origin": {"lat": ORIGIN_LAT, "lon": ORIGIN_LON},
                "tile_size_m": 1000.0,
                "active_tile_bounds": [args.tx_min, args.ty_min, args.tx_max, args.ty_max],
                "nodes": nodes,
                "ways": list(ways.values()),
                "relations": list(relations.values()),
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    manifest = {
        "schema": "autosim2.beijing.tile_manifest.v5",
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
        "total_highway_ways": road_count,
    }
    (GEO_DIR / "tile_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[DONE] Stitched {manifest['num_tiles']} 1km² Beijing tiles ({manifest['area_km2']} km²): {manifest}", flush=True)


if __name__ == "__main__":
    main()
