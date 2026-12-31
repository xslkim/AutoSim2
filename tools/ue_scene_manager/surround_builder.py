"""Seamless OSM Surround / Gap-Fill Builder for Multi-District UE Projects.

Builds a lightweight DistrictIR `surround` section around any selected set of
Beijing street parcels, automatically subtracting all loaded parcel core/context
footprints so adjacent or non-adjacent street blocks connect without empty voids.
"""

from __future__ import annotations

import hashlib
import json
import math
from random import Random
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence

import numpy as np
import shapely as s

REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (REPO_ROOT / "tools", REPO_ROOT / "tools" / "beijing_guomao"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ir_model import DistrictIR, triangulate_shapely_polygon  # noqa: E402
from ue_scene_manager.registry import OSM_SQLITE, PACKS_ROOT  # noqa: E402

ROAD_WIDTHS = {
    "motorway": 15.0,
    "trunk": 14.0,
    "primary": 12.5,
    "secondary": 10.5,
    "tertiary": 8.5,
    "residential": 6.0,
    "unclassified": 6.5,
}


def _paint(batch: Any, geom: Any, z: float, mat: int) -> None:
    for part in s.get_parts(geom):
        if part.geom_type == "Polygon" and part.area > 1.0:
            xy, faces, _ = triangulate_shapely_polygon(part)
            if len(faces):
                batch.mesh([(float(x), float(y), z) for x, y in xy], faces.tolist(), mat)
        elif part.geom_type in ("MultiPolygon", "GeometryCollection"):
            for sub in part.geoms:
                _paint(batch, sub, z, mat)


def _num(tags: Dict[str, Any], key: str) -> float:
    val = tags.get(key)
    if val is None:
        return 0.0
    txt = str(val).strip().lower().replace("米", "").replace("m", "").strip()
    try:
        return float(txt)
    except ValueError:
        return 0.0


def _modeled_footprint(section_json_path: Path, cell_m: float = 40.0) -> Any:
    """Compute tight occupied 2D footprint of actual modeled geometry (rather than nominal 1km grid box)."""
    if not section_json_path.exists():
        return None
    sec_dir = section_json_path.parent
    meta = json.loads(section_json_path.read_bytes())
    cells = set()
    for b in meta.get("batches", []):
        npz_path = sec_dir / b["file"]
        if not npz_path.exists():
            continue
        with np.load(npz_path, allow_pickle=False) as npz:
            v = npz["verts"].reshape(-1, 3)
            if not len(v):
                continue
            gx = np.floor(v[:, 0] / cell_m).astype(np.int32)
            gy = np.floor(v[:, 1] / cell_m).astype(np.int32)
            for cx, cy in np.unique(np.column_stack((gx, gy)), axis=0):
                cells.add((int(cx), int(cy)))
    if not cells:
        return None
    boxes = [s.box(cx * cell_m, cy * cell_m, (cx + 1) * cell_m, (cy + 1) * cell_m) for cx, cy in cells]
    return s.union_all(boxes)


def build_district_surround(
    parcel_entries: Sequence[Dict[str, Any]],
    include_context: bool = True,
    radius_m: float = 2200.0,
) -> Path:
    """Build or reuse a content-addressed OSM surround section for `parcel_entries`."""
    footprints = []
    nominal_boxes = []
    key_items = []
    for entry in parcel_entries:
        b = entry.get("bounds_xy_m")
        if b:
            nominal_boxes.append(s.box(float(b[0]), float(b[1]), float(b[2]), float(b[3])))
            key_items.append((entry["job"], [round(float(x), 1) for x in b]))
        fp_core = _modeled_footprint(Path(entry["core_section"]), cell_m=36.0)
        if fp_core is not None:
            footprints.append(fp_core)
        if include_context and Path(entry["context_section"]).exists():
            fp_ctx = _modeled_footprint(Path(entry["context_section"]), cell_m=48.0)
            if fp_ctx is not None:
                footprints.append(fp_ctx)
    if not nominal_boxes and not footprints:
        raise ValueError("Cannot build surround without parcel bounds")

    sig_payload = json.dumps({"v": 2, "parcels": sorted(key_items), "ctx": include_context, "r": round(radius_m)})
    sig = hashlib.sha256(sig_payload.encode("utf-8")).hexdigest()[:12]
    dest = PACKS_ROOT / "surrounds" / f"surround_{sig}"
    if (dest / "section.json").exists():
        return dest

    dest.mkdir(parents=True, exist_ok=True)
    rng = Random("AS2-surround-" + sig)

    core_union = s.union_all(footprints) if footprints else s.union_all(nominal_boxes)
    own_area = core_union.buffer(8.0, join_style=2)
    outer_area = s.union_all(nominal_boxes or footprints).buffer(radius_m, quad_segs=24)
    field = outer_area.difference(own_area)
    s.prepare(field)

    x0, y0, x1, y1 = outer_area.bounds
    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.geom, f.tags, f.osm
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (x0, x1, y0, y1),
        ).fetchall()

    ir = DistrictIR(f"surround_{sig}")
    walls = [
        ir.mat(f"SR_wall_{i}", "#" + c, rough=0.78)
        for i, c in enumerate("bdb6ac cbc1af a3988c b2b8ba 929ca0 a6998f c6bcb0 99a1a6".split())
    ]
    roofs = [ir.mat(f"SR_roof_{i}", "#" + c, rough=0.84) for i, c in enumerate("7e8284 85827f 6f7678 918e8a".split())]
    m_ground = ir.mat("SR_ground", "#61685c", rough=0.90)
    m_road = ir.mat("SR_road", "#4f5358", kind="asphalt", rough=0.84)
    m_curb = ir.mat("SR_curb", "#9b9992", rough=0.82)

    batch = ir.batch("surround_backdrop")
    _paint(batch, field, -0.24, m_ground)

    road_strips = []
    bldg_count = 0
    for kind, sub, blob, ts, osm_id in rows:
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        tags = json.loads(ts)
        if kind == "road" and tags.get("tunnel") != "yes":
            if sub not in ROAD_WIDTHS:
                continue
            d = g.distance(core_union)
            w = ROAD_WIDTHS[sub]
            if d > 1300.0 and w < 9.5:
                continue
            inter = g.intersection(field)
            if not inter.is_empty:
                road_strips.append(inter.simplify(1.2).buffer(w * 0.5, cap_style=2, join_style=2))
        elif kind == "building":
            if g.area < 55.0:
                continue
            pt = g.representative_point()
            if not field.covers(pt):
                continue
            d = pt.distance(core_union)
            if d > 1500.0 and g.area < 210.0:
                continue
            if d > 900.0 and g.area < 110.0:
                continue
            poly = g.intersection(field).simplify(0.6 if d < 800.0 else 2.2)
            h = _num(tags, "height") or (_num(tags, "building:levels") * 3.25)
            if h <= 1.0:
                h = rng.uniform(18.0, 46.0) if sub in ("commercial", "office", "apartments", "hotel") else rng.uniform(10.0, 22.0)
            h = min(h, 185.0)
            idx = int(osm_id[1:] or "0")
            for part in s.get_parts(poly):
                if part.geom_type == "Polygon" and part.area >= 42.0 and bldg_count < 3600:
                    batch.extrude_shapely(part, -0.15, h, walls[idx % len(walls)], top_mat=roofs[idx % len(roofs)])
                    bldg_count += 1

    if road_strips:
        merged_roads = s.union_all(road_strips, grid_size=0.25).intersection(field)
        _paint(batch, merged_roads.buffer(2.4, join_style=2).difference(merged_roads).intersection(field), -0.14, m_curb)
        _paint(batch, merged_roads, -0.11, m_road)

    ir.stats.update(surround_only=True, buildings=bldg_count, radius_m=radius_m)
    ir.write_section(dest)
    return dest
