"""Extract Beijing's 16 OSM planning districts in the project's local ENU metres.

Offline only. Run with python -B tools/beijing_boundary.py [--pbf PATH].
The sibling lib/ directory of the PBF may contain a local installation of osmium.
No polygon repair, ring completion, gap filling or coordinate rounding is applied.
"""

from __future__ import annotations

import argparse
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import sys

from shapely.geometry import LineString, MultiPolygon, Polygon, mapping, shape
from shapely.ops import polygonize_full, unary_union


ROOT = Path(__file__).resolve().parents[1]
PBF = ROOT.parent / "AutoSim2-input/BeijingBase/beijing-261226.osm.pbf"
OUTPUT = ROOT / "outputs/beijing_city/boundary.json"
CITY_ID = 912940
NOTICE = "基于 OpenStreetMap 数据划分的建模工作范围，非官方行政边界。缺失的边界线未补绘，闭环和面积一致不能证明原始数据完整。"
ORIGIN = tuple(json.loads((ROOT / "configs/beijing_dispatch.json").read_bytes())["origin_wgs84"])


def enu(lon, lat):
    """Same WGS84-to-XY equation and operation order as beijing_dispatch.tile."""
    lat0, lon0 = ORIGIN
    return ((lon - lon0) * 111319.49 * math.cos(math.radians(lat0)),
            (lat - lat0) * 111035.0)


def read_pbf(path):
    lib = path.parent / "lib"
    if lib.is_dir() and str(lib) not in sys.path:
        sys.path.append(str(lib))
    import osmium

    # Pass one: copy member IDs, never hold live pyosmium proxy objects.
    relations = {}
    for rel in osmium.FileProcessor(str(path), osmium.osm.RELATION):
        if rel.id != CITY_ID and rel.tags.get("boundary") != "administrative":
            continue
        members = [(m.type, m.role, m.ref) for m in rel.members]
        relations[rel.id] = {
            "name": rel.tags.get("name:zh") or rel.tags.get("name"),
            "subarea": [i for t, role, i in members if (t, role) == ("r", "subarea")],
            "outer": [i for t, role, i in members if (t, role) == ("w", "outer")],
            "inner": [i for t, role, i in members if (t, role) == ("w", "inner")],
            "unsupported": [(t, role, i) for t, role, i in members
                            if (t == "w") != (role in {"outer", "inner"})],
        }
    if CITY_ID not in relations:
        raise ValueError(f"Missing Beijing relation {CITY_ID}")
    ids = relations[CITY_ID]["subarea"]
    if len(ids) != 16 or len(set(ids)) != 16 or not set(ids) <= relations.keys():
        raise ValueError(f"Expected all 16 unique administrative subareas, found {ids}")
    selected = {i: relations[i] for i in [CITY_ID, *ids]}
    names = [r["name"] for r in selected.values()]
    if not all(names) or len(set(names)) != len(names):
        raise ValueError(f"Missing or ambiguous names {names}")
    for i, rel in selected.items():
        if rel["unsupported"]:
            raise ValueError(f"Unsupported boundary members of {i}: {rel['unsupported']}")

    # Pass two: the location index consumes all nodes. Only target ways
    # reach Python, so no unrelated PBF features enter the output.
    wanted = {w for rel in selected.values() for w in rel["outer"] + rel["inner"]}
    reader = (osmium.FileProcessor(str(path), osmium.osm.NODE | osmium.osm.WAY)
              .with_locations()
              .with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
              .with_filter(osmium.filter.IdFilter(wanted)))
    ways = {}
    for way in reader:
        ways[way.id] = LineString([enu(n.lon, n.lat) for n in way.nodes])
    return selected, ways


def boundary(rel, ways):
    """Polygonize role groups separately, then assign each hole to one shell."""
    rings = {}
    details = {}
    for role in ("outer", "inner"):
        ids = rel[role]
        missing = sorted(set(ids).difference(ways))
        lines = [ways[w] for w in ids if w in ways]
        faces, cuts, dangles, invalid = polygonize_full(lines)
        stats = details[role] = {
            "way_count": len(ids),
            "missing_way_ids": missing,
            "ring_count": len(faces.geoms),
            "cuts": len(cuts.geoms),
            "dangles": len(dangles.geoms),
            "invalid": len(invalid.geoms),
        }
        if any(stats[k] for k in ("cuts", "dangles", "invalid")) or (role == "inner" and missing):
            raise ValueError(f"Incomplete {role} ring in {rel['name']}: {stats}")
        # Polygonizing nested rings may produce a surface with holes and
        # a separate surface for each hole. Retain each exterior once.
        rings[role] = [Polygon(p.exterior) for p in faces.geoms]
    if not rings["outer"]:
        raise ValueError(f"No closed outer ring for {rel['name']}")

    shells = sorted(rings["outer"], key=lambda p: p.area)
    holes = [[] for _ in shells]
    for hole in rings["inner"]:
        owner = next((j for j, shell in enumerate(shells) if shell.contains(hole)), None)
        if owner is None:
            raise ValueError(f"Uncontained inner ring for {rel['name']}")
        holes[owner].append(hole.exterior)
    polygons = [Polygon(p.exterior, holes[j]) for j, p in enumerate(shells)]
    result = polygons[0] if len(polygons) == 1 else MultiPolygon(polygons)
    if result.is_empty or not result.is_valid or result.area <= 0:
        raise ValueError(f"Invalid shell or overlapping components for {rel['name']}")
    details.update(area_m2=result.area, parts=len(polygons),
                   holes=sum(len(p.interiors) for p in polygons))
    return result, details


def compare(city, districts):
    """Do not infer the city from its districts. Measure both independently."""
    overlaps = {}
    for a, b in combinations(sorted(districts), 2):
        area = districts[a].intersection(districts[b]).area
        if area > 0:
            overlaps[f"{a}/{b}"] = area
    merged = unary_union(list(districts.values()))
    return {
        "district_count": len(districts),
        "district_pairs_checked": math.comb(len(districts), 2),
        "overlaps_m2": overlaps,
        "pairwise_overlap_m2": sum(overlaps.values(), 0.0),
        "city_area_m2": city.area,
        "district_union_area_m2": merged.area,
        "uncovered_city_m2": city.difference(merged).area,
        "outside_city_m2": merged.difference(city).area,
        "symmetric_difference_m2": city.symmetric_difference(merged).area,
    }


def build(path=PBF):
    path = Path(path)
    data, ways = read_pbf(path)
    geography, records = {}, {}
    missing = set()
    for rid, rel in data.items():
        geometry, stats = boundary(rel, ways)
        geography[rid] = geometry
        records[rel["name"]] = dict(relation_id=rid, **stats)
        for role in ("outer", "inner"):
            missing.update(stats[role]["missing_way_ids"])
    city = geography[CITY_ID]
    districts = {data[rid]["name"]: geography[rid] for rid in data[CITY_ID]["subarea"]}
    audit = compare(city, districts)
    with path.open("rb") as f:
        digest = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    audit.update(
        scope=NOTICE,
        attribution="© OpenStreetMap contributors · ODbL · https://www.openstreetmap.org/copyright",
        source_pbf=path.name,
        source_sha256=digest.hexdigest(),
        projection={"xy": "project local east,north metres (not WGS84 GeoJSON)",
                    "origin_lat_lon": ORIGIN, "east_m_per_degree": 111319.49 * math.cos(math.radians(ORIGIN[0])),
                    "north_m_per_degree": 111035.0},
        city_relation_id=CITY_ID,
        relations=records,
        missing_way_ids=sorted(missing),
        incomplete_source=bool(missing),
    )
    return {"districts": {name: mapping(g) for name, g in districts.items()},
            "city": mapping(city), "audit": audit}


def verify(packet):
    districts = {name: shape(g) for name, g in packet["districts"].items()}
    city = shape(packet["city"])
    if len(districts) != 16 or any(g.is_empty or not g.is_valid or g.geom_type not in
                                   ("Polygon", "MultiPolygon") for g in [city, *districts.values()]):
        raise ValueError("Invalid exported city or district geometry")
    checks = compare(city, districts)
    if checks["pairwise_overlap_m2"] or checks["symmetric_difference_m2"]:
        raise ValueError(f"Districts do not partition the available OSM city surface: {checks}")
    for key, value in checks.items():
        if value != packet["audit"][key]:
            raise ValueError(f"Audit mismatch for {key}")
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pbf", type=Path, default=PBF)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.output.resolve() == args.pbf.resolve():
        parser.error("Output would overwrite the input PBF")
    payload = json.dumps(build(args.pbf), ensure_ascii=False, allow_nan=False,
                         separators=(",", ":")).encode("utf-8")
    packet = json.loads(payload)
    checks = verify(packet)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(payload)
    print(args.output)
    print(json.dumps(dict(checks, missing_way_ids=packet["audit"]["missing_way_ids"])))
    print(NOTICE)


if __name__ == "__main__":
    main()
