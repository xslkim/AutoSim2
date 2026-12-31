"""Procedural DistrictIR builder for:
  1. `guomao-cbd-core` district parcel (Guomao Overpass + China Zun + CCTV + CWTC Phase 3 + Yintai + Jianwai SOHO)
  2. Multi-tier `BeijingPanorama` layers (2nd–6th Ring HD landmarks, citywide arterial ring network,
     and deduplicated inner/outer OSM urban massing with automatic hole-punching for mounted high-detail parcels).
"""

from __future__ import annotations

import hashlib
import json
import math
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

import shapely as s
from shapely.geometry import shape

REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (REPO_ROOT / "tools", REPO_ROOT / "tools" / "beijing_guomao"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ir_model import DistrictIR, triangulate_shapely_polygon  # noqa: E402
from graphic_textures import ensure_commercial_graphic_textures  # noqa: E402
import landmarks_hd  # noqa: E402
import beijing_ring_landmarks  # noqa: E402
import beijing_fifth_ring_districts  # noqa: E402
import beijing_sixth_ring_districts  # noqa: E402
from ue_scene_manager.registry import BOUNDARY_JSON, CUSTOM_PARCELS, OSM_SQLITE, PACKS_ROOT  # noqa: E402


def _paint_poly(batch: Any, geom: Any, z: float, mat: int, min_area: float = 1.0) -> None:
    for part in s.get_parts(geom):
        if part.geom_type == "Polygon" and part.area >= min_area:
            xy, faces, _ = triangulate_shapely_polygon(part)
            if len(faces):
                batch.mesh([(float(x), float(y), z) for x, y in xy], faces.tolist(), mat)
        elif part.geom_type in ("MultiPolygon", "GeometryCollection"):
            for sub in part.geoms:
                _paint_poly(batch, sub, z, mat, min_area=min_area)


def _num(tags: Dict[str, Any], key: str) -> float:
    v = tags.get(key)
    if v is None:
        return 0.0
    txt = str(v).strip().lower().replace("米", "").replace("m", "").strip()
    try:
        return float(txt)
    except ValueError:
        return 0.0


def build_guomao_cbd_core() -> Dict[str, Any]:
    """Build `guomao-cbd-core` parcel combining bespoke CBD landmarks + OSM avenues & overpass."""
    job_id = "guomao-cbd-core"
    bounds = CUSTOM_PARCELS[job_id]["bounds_xy_m"]
    dest = PACKS_ROOT / "districts" / job_id
    if (dest / "core" / "section.json").exists() and (dest / "context" / "section.json").exists():
        meta = json.loads((dest / "core" / "section.json").read_bytes())
        return {"job": job_id, "core_faces": meta.get("stats", {}).get("total_faces", 0), "cached": True}

    (dest / "core").mkdir(parents=True, exist_ok=True)
    (dest / "context").mkdir(parents=True, exist_ok=True)

    x0, y0, x1, y1 = bounds
    clip = s.box(x0, y0, x1, y1)
    ctx_clip = s.box(x0 - 450.0, y0 - 450.0, x1 + 450.0, y1 + 450.0).difference(clip)

    ir = DistrictIR(job_id)
    landmarks_hd.build_all_hd_landmarks(ir)
    def _as_poly(p: Any) -> s.Polygon:
        return p if isinstance(p, s.Polygon) else s.Polygon(p)

    excl = s.union_all([_as_poly(p).buffer(4.0) for p in ir.exclusion_polys if len(p) >= 3]) if ir.exclusion_polys else s.Polygon()

    m_ground = ir.mat("GM_ground", "#666a65", rough=0.88)
    m_road = ir.mat("GM_asphalt", "#4a4e54", kind="asphalt", rough=0.80)
    m_sidewalk = ir.mat("GM_sidewalk", "#9c9992", rough=0.78)
    m_bridge = ir.mat("GM_bridge_conc", "#979a9c", rough=0.76)
    m_line = ir.mat("GM_line_yellow", "#d5a230", rough=0.60)
    walls = [
        ir.mat("GM_wall_glass", "#506575", rough=0.28, metal=0.35),
        ir.mat("GM_wall_stone", "#bcb6ab", rough=0.58, metal=0.12),
        ir.mat("GM_wall_steel", "#6a737b", rough=0.36, metal=0.55),
    ]
    m_roof = ir.mat("GM_roof", "#72767a", rough=0.80)

    bg = ir.batch("gm_ground_and_roads")
    ba = ir.batch("gm_osm_infill")
    _paint_poly(bg, clip, -0.05, m_ground)

    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.geom, f.tags, f.osm
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (x0 - 460.0, x1 + 460.0, y0 - 460.0, y1 + 460.0),
        ).fetchall()

    surf_roads = []
    ctx_roads = []
    ctx_buildings = []
    for kind, sub, blob, ts, osm_id in rows:
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        tags = json.loads(ts)
        if kind == "road" and tags.get("tunnel") != "yes":
            hw = {"motorway": 13.0, "trunk": 12.0, "primary": 10.5, "secondary": 8.0, "tertiary": 6.5}.get(sub, 4.2)
            inter = g.intersection(clip)
            if not inter.is_empty:
                if tags.get("bridge") == "yes" or _num(tags, "layer") >= 1.0:
                    deck = inter.buffer(hw * 0.72, cap_style=2, join_style=2).intersection(clip)
                    for dp in s.get_parts(deck):
                        if dp.geom_type == "Polygon" and dp.area > 6.0:
                            bg.extrude_shapely(dp, 5.8, 7.0, m_bridge, top_mat=m_road)
                else:
                    surf_roads.append(inter.buffer(hw, cap_style=2, join_style=2))
            c_inter = g.intersection(ctx_clip)
            if not c_inter.is_empty and sub in ("motorway", "trunk", "primary", "secondary", "tertiary"):
                ctx_roads.append(c_inter.buffer(hw, cap_style=2))
        elif kind == "building":
            pt = g.representative_point()
            h = _num(tags, "height") or (_num(tags, "building:levels") * 3.5) or 28.0
            if clip.covers(pt):
                if not excl.is_empty and excl.intersects(g):
                    continue
                poly = g.intersection(clip).simplify(0.25)
                for part in s.get_parts(poly):
                    if part.geom_type == "Polygon" and part.area > 45.0:
                        ba.extrude_shapely(part, 0.0, min(h, 195.0), walls[int(osm_id[1:] or "0") % len(walls)], top_mat=m_roof)
            elif ctx_clip.covers(pt):
                ctx_buildings.append((g.intersection(ctx_clip).simplify(0.5), min(h, 180.0), osm_id))

    if surf_roads:
        road_u = s.union_all(surf_roads).intersection(clip)
        _paint_poly(bg, road_u.buffer(3.2).difference(road_u).intersection(clip), 0.10, m_sidewalk)
        _paint_poly(bg, road_u, 0.0, m_road)
        # Guomao cross axes center lines
        _paint_poly(bg, s.LineString([(0.0, y0), (0.0, y1)]).buffer(0.18), 0.015, m_line)
        _paint_poly(bg, s.LineString([(x0, 0.0), (x1, 0.0)]).buffer(0.18), 0.015, m_line)

    core_stats = ir.write_section(dest / "core")

    ctx_ir = DistrictIR(f"{job_id}_context")
    cw = [ctx_ir.mat(f"gm_ctx_{i}", c, rough=0.65) for i, c in enumerate(("#9aa2a8", "#b4afa5", "#7a8690"))]
    cr = ctx_ir.mat("gm_ctx_roof", "#6e7275", rough=0.82)
    crd = ctx_ir.mat("gm_ctx_road", "#4d5157", kind="asphalt", rough=0.84)
    cgr = ctx_ir.mat("gm_ctx_ground", "#646863", rough=0.90)
    cb = ctx_ir.batch("gm_ctx_batch")
    _paint_poly(cb, ctx_clip, -0.08, cgr)
    if ctx_roads:
        _paint_poly(cb, s.union_all(ctx_roads).intersection(ctx_clip), -0.02, crd)
    for poly, h, osm_id in ctx_buildings:
        for part in s.get_parts(poly):
            if part.geom_type == "Polygon" and part.area > 55.0:
                cb.extrude_shapely(part, 0.0, h, cw[int(osm_id[1:] or "0") % len(cw)], top_mat=cr)
    ctx_stats = ctx_ir.write_section(dest / "context")

    views = [
        {"id": "Main", "eye": [18.0, -420.0, 1.60], "target": [65.0, 320.0, 85.0], "hfov": 78.0},
        {"id": "Jianguo_West", "eye": [-520.0, -12.0, 1.60], "target": [260.0, 95.0, 75.0], "hfov": 76.0},
        {"id": "CBD_Aerial", "eye": [-880.0, -760.0, 265.0], "target": [180.0, 240.0, 110.0], "hfov": 76.0},
    ]
    (dest / "assignment.json").write_text(json.dumps({"id": job_id, "bounds_xy_m": bounds}, indent=2), encoding="utf-8")
    (dest / "views.json").write_text(json.dumps(views, indent=2), encoding="utf-8")
    print(f"[Guomao] Built {job_id}: core={core_stats['total_faces']:,} faces, ctx={ctx_stats['total_faces']:,} faces", flush=True)
    return {"job": job_id, "core_faces": core_stats["total_faces"], "context_faces": ctx_stats["total_faces"]}


def build_panorama_layers(exclude_bounds_list: Sequence[Sequence[float]] = ()) -> Dict[str, Any]:
    """Build multi-tier Beijing 2nd-6th Ring Panorama sections under outputs/ue_scene_packs/panorama/.

    Automatically carves out `exclude_bounds_list` (any mounted high-detail street parcels)
    plus landmark footprints so there is zero overlap/z-fighting!
    """
    pano_root = PACKS_ROOT / "panorama"
    pano_root.mkdir(parents=True, exist_ok=True)
    sig = hashlib.sha256(json.dumps(sorted(list(map(list, exclude_bounds_list)))).encode()).hexdigest()[:10]
    summary: Dict[str, Any] = {"signature": sig, "layers": {}}

    # --- Layer 1: 2nd-6th Ring Beijing Iconic Landmarks ---
    lm_dir = pano_root / "panorama-landmarks"
    if not (lm_dir / "section.json").exists():
        gfx = ensure_commercial_graphic_textures()
        ir_lm = DistrictIR("panorama_landmarks")
        landmarks_hd.build_all_hd_landmarks(ir_lm)
        beijing_ring_landmarks.build_beijing_ring_landmarks(ir_lm, gfx)
        beijing_fifth_ring_districts.build_beijing_fifth_ring_landmarks(ir_lm, gfx)
        beijing_sixth_ring_districts.build_beijing_sixth_ring_landmarks(ir_lm, gfx)
        lm_stats = ir_lm.write_section(lm_dir)
        excl_wkt = [(p if isinstance(p, s.Polygon) else s.Polygon(p)).wkt for p in ir_lm.exclusion_polys if (isinstance(p, s.Polygon) or len(p) >= 3)]
        (lm_dir / "exclusions.json").write_text(json.dumps(excl_wkt), encoding="utf-8")
        print(f"[Panorama] Built panorama-landmarks: {lm_stats['total_faces']:,} faces", flush=True)
    else:
        lm_stats = json.loads((lm_dir / "section.json").read_bytes()).get("stats", {})
    summary["layers"]["panorama-landmarks"] = str(lm_dir)

    excl_polys = []
    if (lm_dir / "exclusions.json").exists():
        excl_polys.extend(s.from_wkt(w) for w in json.loads((lm_dir / "exclusions.json").read_bytes()))
    for b in exclude_bounds_list:
        excl_polys.append(s.box(float(b[0]) - 6.0, float(b[1]) - 6.0, float(b[2]) + 6.0, float(b[3]) + 6.0))
    excl_union = s.union_all(excl_polys) if excl_polys else s.Polygon()
    if not excl_union.is_empty:
        s.prepare(excl_union)

    # --- Layer 2: Beijing 2nd-6th Ring Arterial Road Network, Parks & Base ---
    art_dir = pano_root / "panorama-arterials"
    if not (art_dir / "section.json").exists():
        ir_art = DistrictIR("panorama_arterials")
        m_land = ir_art.mat("PANO_land", "#5e635c", rough=0.92)
        m_park = ir_art.mat("PANO_park", "#495b42", rough=0.88)
        m_water = ir_art.mat("PANO_water", "#2e4859", rough=0.18, metal=0.12)
        m_hwy = ir_art.mat("PANO_ring_hwy", "#464a50", kind="asphalt", rough=0.82)
        m_ave = ir_art.mat("PANO_avenue", "#53575d", kind="asphalt", rough=0.84)
        b_base = ir_art.batch("pano_base_and_arterials")

        # 56 km x 56 km Beijing metropolitan basin ground plane
        city_box = s.box(-28000.0, -24000.0, 24000.0, 28000.0)
        _paint_poly(b_base, city_box, -0.35, m_land, min_area=100.0)

        # Major parks & imperial/olympic green belts + lakes/moats
        parks = [
            s.box(-5450, 7500, -3400, 11800),   # Olympic Forest Park
            s.box(-17200, 8800, -14500, 11500), # Summer Palace & Kunming Lake surround
            s.box(-5300, -4200, -3800, -2900),  # Temple of Heaven Park
            s.box(-4480, 4320, -3820, 4980),    # Ditan Park
            s.box(1200, 2200, 3400, 5200),      # Chaoyang Park
        ]
        waters = [
            s.box(-5650, -800, -4750, 1100).difference(s.box(-5520, -680, -4880, 980)),  # Forbidden City Moat
            s.box(-6300, -500, -5800, 1800),    # Beihai / Zhongnanhai Lakes
            s.box(-16800, 8900, -15100, 10400), # Kunming Lake
            s.LineString([(-5000, -1350), (6500, -1450), (16500, -2200)]).buffer(38.0),  # Tonghui River / Grand Canal
        ]
        _paint_poly(b_base, s.union_all(parks), -0.22, m_park, min_area=100.0)
        _paint_poly(b_base, s.union_all(waters), -0.18, m_water, min_area=100.0)

        with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
            r_rows = con.execute(
                """
                SELECT f.subtype, f.geom
                FROM spatial sp JOIN features f USING(id)
                WHERE f.kind='road' AND f.subtype IN ('motorway','trunk','primary')
                  AND sp.x1 >= -26000 AND sp.x0 <= 22000 AND sp.y1 >= -22000 AND sp.y0 <= 26000
                """
            ).fetchall()
        hwys, aves = [], []
        for sub, blob in r_rows:
            g = s.from_wkb(blob).simplify(4.0)
            if g.is_empty or g.length < 35.0:
                continue
            if sub in ("motorway", "trunk"):
                hwys.append(g.buffer(16.0, cap_style=2, join_style=2))
            else:
                aves.append(g.buffer(11.0, cap_style=2, join_style=2))
        if aves:
            _paint_poly(b_base, s.union_all(aves, grid_size=1.0).intersection(city_box), -0.12, m_ave, min_area=50.0)
        if hwys:
            _paint_poly(b_base, s.union_all(hwys, grid_size=1.0).intersection(city_box), -0.09, m_hwy, min_area=50.0)

        art_stats = ir_art.write_section(art_dir)
        print(f"[Panorama] Built panorama-arterials: {art_stats['total_faces']:,} faces", flush=True)
    summary["layers"]["panorama-arterials"] = str(art_dir)

    # --- Layer 3 & 4: Deduplicated Inner (2nd-4th Ring) & Outer (4th-6th Ring) OSM Urban Massing ---
    inner_dir = pano_root / f"panorama-inner-fabric-{sig}"
    outer_dir = pano_root / f"panorama-outer-fabric-{sig}"
    if not (inner_dir / "section.json").exists() or not (outer_dir / "section.json").exists():
        ir_in = DistrictIR("panorama_inner_fabric")
        ir_out = DistrictIR("panorama_outer_fabric")
        in_walls = [ir_in.mat(f"PANO_in_w{i}", c, rough=0.76) for i, c in enumerate(("#b4ada3", "#9ea6ac", "#a8988b", "#828e98", "#c2baae"))]
        in_roof = ir_in.mat("PANO_in_roof", "#727578", rough=0.84)
        out_walls = [ir_out.mat(f"PANO_out_w{i}", c, rough=0.80) for i, c in enumerate(("#aca69d", "#959da3", "#b8b0a4", "#848c92"))]
        out_roof = ir_out.mat("PANO_out_roof", "#75787a", rough=0.86)

        b_in = ir_in.batch("inner_ring_buildings")
        b_out = ir_out.batch("outer_ring_buildings")

        with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
            b_rows = con.execute(
                """
                SELECT f.subtype, f.tags, f.geom, f.osm
                FROM spatial sp JOIN features f USING(id)
                WHERE f.kind='building'
                  AND sp.x1 >= -23000 AND sp.x0 <= 19000 AND sp.y1 >= -19000 AND sp.y0 <= 23000
                """
            ).fetchall()

        in_cnt = 0
        out_cnt = 0
        for sub, ts, blob, osm_id in b_rows:
            g = s.from_wkb(blob)
            pt = g.representative_point()
            if not excl_union.is_empty and excl_union.covers(pt):
                continue
            # Distance from Beijing center (-3000, 1500) roughly separating inner 2nd-4th ring vs 4th-6th ring
            dist = math.hypot(pt.x - (-2500.0), pt.y - 1800.0)
            area = g.area
            tags = json.loads(ts)
            h = _num(tags, "height") or (_num(tags, "building:levels") * 3.25)
            if h <= 1.0:
                h = 26.0 if sub in ("commercial", "office", "hotel", "apartments") else (18.0 if area > 450.0 else 11.0)
            h = min(h, 240.0)
            idx = int(osm_id[1:] or "0")

            if dist <= 10800.0:
                # Inner rings: keep major buildings & representative fabric for crisp skyline without micro-shed bloat
                if area < 155.0 and h < 18.0:
                    continue
                poly = g.simplify(1.4)
                for part in s.get_parts(poly):
                    if part.geom_type == "Polygon" and part.area >= 110.0:
                        b_in.extrude_shapely(part, 0.0, h, in_walls[idx % len(in_walls)], top_mat=in_roof)
                        in_cnt += 1
            else:
                # Outer 4th-6th rings: keep medium/large buildings & towers for horizon continuity
                if area < 340.0 and h < 24.0:
                    continue
                poly = g.simplify(2.8)
                for part in s.get_parts(poly):
                    if part.geom_type == "Polygon" and part.area >= 240.0:
                        b_out.extrude_shapely(part, 0.0, h, out_walls[idx % len(out_walls)], top_mat=out_roof)
                        out_cnt += 1

        in_stats = ir_in.write_section(inner_dir)
        out_stats = ir_out.write_section(outer_dir)
        print(
            f"[Panorama] Built fabric (sig={sig}): inner={in_cnt:,} bldgs ({in_stats['total_faces']:,} faces), "
            f"outer={out_cnt:,} bldgs ({out_stats['total_faces']:,} faces)",
            flush=True,
        )

    summary["layers"]["panorama-inner-fabric"] = str(inner_dir)
    summary["layers"]["panorama-outer-fabric"] = str(outer_dir)
    return summary


if __name__ == "__main__":
    build_guomao_cbd_core()
    build_panorama_layers(exclude_bounds_list=[CUSTOM_PARCELS["guomao-cbd-core"]["bounds_xy_m"]])
