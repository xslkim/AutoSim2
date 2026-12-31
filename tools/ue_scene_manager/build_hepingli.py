"""Procedural DistrictIR builder for Beijing Hepingli District (和平里地区).

Anchored strictly to real OpenStreetMap building footprints & road geometries in
`outputs/beijing_city/source.sqlite` (Guomao ENU frame):
  1. `hepingli-core`   [-4400, 4800, -3100, 5800]:
     和平里西街 × 和平里北街 / 和平里中街 / 兴化路 / 青年沟路 / 和平里东街核心片区。
     包含地铁 5 号线和平里北街站出入口、天丰利生活 MALL、东单菜市场（和平里西街店）、
     和平里医院、地坛北里与和平里一至七区苏式红砖坡顶/浅灰板楼大院、3D 首层橱窗底商、
     京式白色护栏及国槐防虫涂白行道树林荫道。
  2. `hepingli-ditan`  [-4700, 4150, -3400, 4800]:
     和平里西街南段、地坛公园东门红墙琉璃瓦牌楼与古柏林、中粮置地大厦、糖果大楼及北二环安定门东大街。
  3. `hepingli-bridge` [-4300, 5800, -2900, 6480]:
     北三环东路（和平西桥—和平东桥）跨线立交箱梁、桥墩、主辅路隔离带与青年沟北段街区。
"""

from __future__ import annotations

import json
import math
from random import Random
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import shapely as s

REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (REPO_ROOT / "tools", REPO_ROOT / "tools" / "beijing_guomao"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from ir_model import DistrictIR, triangulate_shapely_polygon  # noqa: E402
from beijing_assets import foliage, road, storefront  # noqa: E402
from ue_scene_manager.registry import CUSTOM_PARCELS, OSM_SQLITE, PACKS_ROOT  # noqa: E402

ROAD_HALF_WIDTH = {
    "motorway": 13.0,
    "trunk": 12.0,
    "trunk_link": 5.5,
    "primary": 10.5,
    "primary_link": 5.0,
    "secondary": 8.5,
    "tertiary": 7.0,
    "residential": 4.5,
    "living_street": 3.6,
    "unclassified": 4.8,
    "service": 3.0,
}


def _query_osm(bounds: List[float], margin: float = 80.0) -> List[Tuple[str, str, Any, Dict[str, Any], str]]:
    x0, y0, x1, y1 = bounds
    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.geom, f.tags, f.osm
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (x0 - margin, x1 + margin, y0 - margin, y1 + margin),
        ).fetchall()
    out = []
    for kind, sub, blob, tags_str, osm_id in rows:
        geom = s.from_wkb(blob)
        if not geom.is_valid:
            geom = s.make_valid(geom)
        out.append((kind, sub, geom, json.loads(tags_str), osm_id))
    return out


def _parse_float(val: Any) -> float:
    if val is None:
        return 0.0
    txt = str(val).strip().lower().replace("米", "").replace("m", "").strip()
    try:
        return float(txt)
    except ValueError:
        return 0.0


def _create_palette(ir: DistrictIR) -> Dict[str, int]:
    m: Dict[str, int] = {}
    m["ground"] = ir.mat("HPL_ground", "#585c56", rough=0.88)
    m["park_grass"] = ir.mat("HPL_park_grass", "#435839", rough=0.86)
    m["asphalt"] = ir.mat("HPL_asphalt", "#35393f", kind="asphalt", rough=0.82)
    m["asphalt_wear"] = ir.mat("HPL_asphalt_wear", "#434850", kind="asphalt", rough=0.68)
    m["tar_seal"] = ir.mat("HPL_tar_seal", "#1f2125", rough=0.45)
    m["sidewalk"] = ir.mat("HPL_sidewalk", "#8b8881", rough=0.80)
    m["curb"] = ir.mat("HPL_curb", "#a8a59d", rough=0.72)
    m["bike_lane"] = ir.mat("HPL_bike_red", "#7a3b36", rough=0.78)
    m["line_white"] = ir.mat("HPL_line_white", "#dedcd5", rough=0.62)
    m["line_yellow"] = ir.mat("HPL_line_yellow", "#d6a12e", rough=0.62)
    m["tactile_yellow"] = ir.mat("HPL_tactile", "#c49a38", rough=0.70)
    m["barrier_white"] = ir.mat("HPL_barrier_white", "#e5e6e8", rough=0.38, metal=0.22)
    m["iron_dark"] = ir.mat("HPL_iron_dark", "#32363b", rough=0.52, metal=0.68)
    m["iron_inset"] = ir.mat("HPL_iron_inset", "#232629", rough=0.68, metal=0.45)

    # Classic Hepingli 1950s-1980s ministry red-brick & warm plaster residential tones
    m["brick_red_a"] = ir.mat("HPL_brick_red_a", "#8c4336", rough=0.82)
    m["brick_red_b"] = ir.mat("HPL_brick_red_b", "#7a3b30", rough=0.84)
    m["plaster_cream"] = ir.mat("HPL_plaster_cream", "#b5aa98", rough=0.78)
    m["plaster_grey"] = ir.mat("HPL_plaster_grey", "#92908a", rough=0.80)
    m["plaster_warm"] = ir.mat("HPL_plaster_warm", "#ab9782", rough=0.79)
    m["plinth_stone"] = ir.mat("HPL_plinth_stone", "#63625e", rough=0.75)
    m["roof_tile_grey"] = ir.mat("HPL_roof_grey", "#595d62", rough=0.76)
    m["roof_tile_red"] = ir.mat("HPL_roof_red", "#77443b", rough=0.74)
    m["roof_flat"] = ir.mat("HPL_roof_flat", "#7c7e80", rough=0.83)

    # Commercial, hospital, mall, market & office curtain walls
    m["mall_panel"] = ir.mat("HPL_mall_panel", "#d7cec0", rough=0.54, metal=0.12)
    m["mall_accent"] = ir.mat("HPL_mall_accent", "#b04336", rough=0.46, metal=0.18)
    m["market_green"] = ir.mat("HPL_market_green", "#2f6649", rough=0.48, metal=0.10)
    m["hospital_white"] = ir.mat("HPL_hospital_white", "#dcded9", rough=0.62)
    m["hospital_cross"] = ir.mat("HPL_hospital_cross", "#c6332c", rough=0.45, emit=0.55)
    m["office_stone"] = ir.mat("HPL_office_stone", "#b8b4aa", rough=0.50, metal=0.15)
    m["office_metal"] = ir.mat("HPL_office_metal", "#4c545c", rough=0.35, metal=0.72)
    m["window_dark"] = ir.mat("HPL_window_dark", "#31424e", kind="glass", rough=0.12, metal=0.15)
    m["shop_glass"] = ir.mat("HPL_shop_glass_detail_clear", "#394d59", kind="glass", rough=0.09, metal=0.08)
    m["shop_light"] = ir.mat("HPL_shop_light", "#fff1d6", rough=0.30, emit=1.45)
    m["shop_shelf"] = ir.mat("HPL_shop_shelf", "#8b6d4f", rough=0.65)
    m["sign_blue"] = ir.mat("HPL_sign_blue", "#1e4b85", rough=0.38, emit=0.65)
    m["sign_warm"] = ir.mat("HPL_sign_warm", "#e8a838", rough=0.35, emit=0.80)

    # Ditan Park imperial crimson wall & glazed tiles
    m["ditan_wall"] = ir.mat("HPL_ditan_red_wall", "#8e2d28", rough=0.76)
    m["ditan_gold_tile"] = ir.mat("HPL_ditan_tile", "#b88728", rough=0.38, metal=0.16)
    m["ditan_green_tile"] = ir.mat("HPL_ditan_green_tile", "#2e6b4e", rough=0.36, metal=0.14)
    m["ditan_marble"] = ir.mat("HPL_ditan_marble", "#dedad0", rough=0.64)

    # Overpass & municipal concrete/steel
    m["bridge_conc"] = ir.mat("HPL_bridge_conc", "#9b9d9a", rough=0.78)
    m["bridge_steel"] = ir.mat("HPL_bridge_steel", "#586570", rough=0.44, metal=0.62)

    # Botanical trees (Sophora japonica / 国槐 & Ditan cypress)
    m["bark"] = ir.mat("HPL_tree_bark", "#4c433b", rough=0.88)
    m["lime"] = ir.mat("HPL_tree_lime", "#e3e1da", rough=0.84)
    m["twig"] = ir.mat("HPL_tree_twig", "#564c42", rough=0.84)
    m["leaf0"] = ir.mat("HPL_leaf0", "#455c37", rough=0.72)
    m["leaf1"] = ir.mat("HPL_leaf1", "#546b41", rough=0.70)
    m["leaf2"] = ir.mat("HPL_leaf2", "#677a48", rough=0.68)
    m["pine0"] = ir.mat("HPL_pine0", "#2d4230", rough=0.76)
    m["pine1"] = ir.mat("HPL_pine1", "#38503a", rough=0.74)
    return m


def _paint_polygon(batch: Any, poly: Any, z: float, mat: int) -> None:
    for part in s.get_parts(poly):
        if part.geom_type == "Polygon" and part.area > 0.15:
            xy, faces, _ = triangulate_shapely_polygon(part)
            if len(faces):
                batch.mesh([(float(x), float(y), z) for x, y in xy], faces.tolist(), mat)
        elif part.geom_type in ("MultiPolygon", "GeometryCollection"):
            for sub in part.geoms:
                _paint_polygon(batch, sub, z, mat)


def _add_pitched_roof(batch: Any, poly: s.Polygon, z_eave: float, ridge_rise: float, roof_mat: int, gable_mat: int) -> None:
    rect = poly.minimum_rotated_rectangle
    coords = list(rect.exterior.coords)[:4]
    if len(coords) < 4:
        return
    d01 = math.hypot(coords[1][0] - coords[0][0], coords[1][1] - coords[0][1])
    d12 = math.hypot(coords[2][0] - coords[1][0], coords[2][1] - coords[1][1])
    if d01 < d12:
        coords = [coords[1], coords[2], coords[3], coords[0]]
        d01, d12 = d12, d01
    if d01 < 6.0 or d12 < 5.0 or d12 > 24.0:
        return
    p0, p1, p2, p3 = coords
    r0 = ((p0[0] + p3[0]) * 0.5, (p0[1] + p3[1]) * 0.5, z_eave + ridge_rise)
    r1 = ((p1[0] + p2[0]) * 0.5, (p1[1] + p2[1]) * 0.5, z_eave + ridge_rise)
    v = [
        (p0[0], p0[1], z_eave),
        (p1[0], p1[1], z_eave),
        (p2[0], p2[1], z_eave),
        (p3[0], p3[1], z_eave),
        r0,
        r1,
    ]
    batch.mesh(v, [(0, 1, 5, 4), (2, 3, 4, 5)], roof_mat)
    batch.mesh(v, [(3, 0, 4), (1, 2, 5)], gable_mat)


def _add_window_bands_on_polygon(
    batch: Any,
    poly: s.Polygon,
    z_start: float,
    z_end: float,
    floor_h: float,
    glass_mat: int,
    sill_mat: int,
    bay_w: float = 3.4,
) -> None:
    poly = s.geometry.polygon.orient(poly, sign=1.0)
    ring = list(poly.exterior.coords)
    for (x0, y0), (x1, y1) in zip(ring[:-1], ring[1:]):
        seg_len = math.hypot(x1 - x0, y1 - y0)
        if seg_len < 5.2:
            continue
        dx, dy = (x1 - x0) / seg_len, (y1 - y0) / seg_len
        nx, ny = dy, -dx  # outward normal for CCW exterior
        n_bays = max(1, int(seg_len // bay_w))
        pitch = seg_len / n_bays
        z = z_start
        while z + floor_h * 0.72 <= z_end - 0.35:
            win_z0 = z + 0.85
            win_z1 = min(z_end - 0.35, z + floor_h - 0.45)
            if win_z1 - win_z0 > 0.65:
                for k in range(n_bays):
                    u0 = (k + 0.22) * pitch
                    u1 = (k + 0.78) * pitch
                    ax, ay = x0 + dx * u0 + nx * 0.045, y0 + dy * u0 + ny * 0.045
                    bx, by = x0 + dx * u1 + nx * 0.045, y0 + dy * u1 + ny * 0.045
                    batch.quad((ax, ay, win_z0), (bx, by, win_z0), (bx, by, win_z1), (ax, ay, win_z1), glass_mat)
                    batch.quad(
                        (ax, ay, win_z0 - 0.08),
                        (bx, by, win_z0 - 0.08),
                        (bx + nx * 0.06, by + ny * 0.06, win_z0),
                        (ax + nx * 0.06, ay + ny * 0.06, win_z0),
                        sill_mat,
                    )
            z += floor_h


def _add_subway_portal(scope: Any, m: Dict[str, int], label_seed: int = 1) -> None:
    """Beijing Subway Line 5 steel-and-glass covered entrance pavilion + [D] totem."""
    scope.box((0.0, 0.0, 0.14), (4.6, 8.8, 0.28), m["plinth_stone"])
    # Side walls & glass frames
    for sx in (-2.05, 2.05):
        scope.box((sx, -0.4, 1.65), (0.14, 7.6, 2.75), m["office_metal"])
        scope.box((sx * 0.98, -0.4, 1.62), (0.04, 7.1, 2.15), m["shop_glass"])
    scope.box((0.0, -4.15, 1.65), (4.2, 0.16, 2.75), m["office_metal"])
    # Cantilevered sloped canopy roof
    scope.box((0.0, 0.15, 3.12), (5.0, 9.4, 0.22), m["office_metal"])
    # Illuminated station header sign band
    scope.box((0.0, 4.72, 2.86), (4.4, 0.22, 0.56), m["sign_blue"])
    scope.box((0.0, 4.85, 2.86), (2.9, 0.06, 0.30), m["shop_light"])
    # Deep-blue Beijing Subway totem pillar beside entrance
    scope.box((3.25, 4.3, 2.15), (0.62, 0.32, 4.30), m["sign_blue"])
    scope.box((3.25, 4.3, 3.85), (0.50, 0.38, 0.52), m["shop_light"])


def _add_ditan_east_gate(scope: Any, m: Dict[str, int]) -> None:
    """Ditan Park (Temple of Earth) iconic 3-bay East Gate Pailou & crimson wall."""
    # Four red pillars
    xs = [-7.8, -2.8, 2.8, 7.8]
    for idx, px in enumerate(xs):
        h = 8.4 if idx in (1, 2) else 7.1
        scope.box((px, 0.0, 0.45), (0.95, 0.95, 0.90), m["ditan_marble"])
        scope.cylinder((px, 0.0, 0.90), (px, 0.0, h), 0.34, m["ditan_wall"], 16)
    # Crossbeams & green/gold glazed tile roofs across 3 bays
    scope.box((0.0, 0.0, 6.45), (5.9, 0.55, 0.85), m["ditan_green_tile"])
    scope.box((0.0, 0.0, 7.55), (7.0, 1.85, 0.62), m["ditan_gold_tile"])
    for side in (-1.0, 1.0):
        scope.box((side * 5.3, 0.0, 5.45), (5.2, 0.48, 0.72), m["ditan_green_tile"])
        scope.box((side * 5.3, 0.0, 6.35), (6.0, 1.60, 0.54), m["ditan_gold_tile"])
    # Crimson park boundary walls extending north & south along Hepingli West St
    for side in (-1.0, 1.0):
        scope.box((side * 56.0, 0.0, 1.75), (94.0, 0.62, 3.30), m["ditan_wall"])
        scope.box((side * 56.0, 0.0, 3.58), (94.6, 0.98, 0.42), m["ditan_gold_tile"])


def _add_beijing_barrier_run(scope: Any, x0: float, y0: float, x1: float, y1: float, mat_white: int, mat_base: int) -> None:
    length = math.hypot(x1 - x0, y1 - y0)
    if length < 4.0:
        return
    yaw = math.atan2(y1 - y0, x1 - x0)
    seg = scope.child((x0, y0, 0.0), yaw)
    seg.box((length * 0.5, 0.0, 0.46), (length, 0.06, 0.74), mat_white)
    seg.box((length * 0.5, 0.0, 0.88), (length, 0.09, 0.08), mat_white)
    n_posts = max(2, int(length // 3.0) + 1)
    for i in range(n_posts):
        px = min(length, i * (length / max(1, n_posts - 1)))
        seg.box((px, 0.0, 0.06), (0.36, 0.42, 0.12), mat_base)
        seg.box((px, 0.0, 0.48), (0.10, 0.12, 0.86), mat_white)


def _plant_sophora_tree(scope: Any, rng: Random, m: Dict[str, int], scale: float = 1.0) -> None:
    """Beijing street Sophora japonica (国槐) with winter limewash trunk & summer canopy."""
    foliage.winter_street_tree(scope, rng, m["bark"], m["twig"], scale=scale, trunk_sides=8, lime=m["lime"])
    leaves = (m["leaf0"], m["leaf1"], m["leaf2"])
    sprigs = foliage._Sprigs(rng, m["twig"], leaves)
    for k in range(7):
        ang = k * (2.0 * math.pi / 7.0) + rng.uniform(-0.25, 0.25)
        rad = rng.uniform(1.1, 2.0) * scale
        cz = rng.uniform(3.8, 5.8) * scale
        sprigs.plume((rad * math.cos(ang), rad * math.sin(ang), cz), 1.05 * scale, ang, 7, n=5, up=0.25, floor=3.1)
    sprigs.flush(scope)


def _build_parcel(job_id: str, bounds: List[float], views: List[Dict[str, Any]], variant: str) -> Dict[str, Any]:
    dest = PACKS_ROOT / "districts" / job_id
    (dest / "core").mkdir(parents=True, exist_ok=True)
    (dest / "context").mkdir(parents=True, exist_ok=True)

    rng = Random(20261231 + hash(job_id) % 10000)
    x0, y0, x1, y1 = bounds
    clip = s.box(x0, y0, x1, y1)
    ctx_clip = s.box(x0 - 380.0, y0 - 380.0, x1 + 380.0, y1 + 380.0).difference(clip)

    features = _query_osm([x0 - 400.0, y0 - 400.0, x1 + 400.0, y1 + 400.0], margin=20.0)

    ir = DistrictIR(job_id)
    m = _create_palette(ir)
    b_ground = ir.batch(f"{job_id}_ground_and_roads")
    b_arch = ir.batch(f"{job_id}_buildings")
    b_street = ir.batch(f"{job_id}_streetscape")
    b_trees = ir.batch(f"{job_id}_foliage")

    # Base urban ground block
    _paint_polygon(b_ground, clip, -0.04, m["ground"])

    road_geoms = []
    bridge_roads = []
    major_axes = []
    buildings = []

    for kind, sub, geom, tags, osm_id in features:
        if kind == "road":
            if tags.get("tunnel") == "yes":
                continue
            inter = geom.intersection(clip)
            if inter.is_empty:
                continue
            hw = ROAD_HALF_WIDTH.get(sub, 4.5)
            if not tags.get("oneway") and sub in ("primary", "secondary", "tertiary"):
                hw *= 1.32
            is_bridge = tags.get("bridge") == "yes" or _parse_float(tags.get("layer")) >= 1.0
            if is_bridge:
                bridge_roads.append((inter, hw, sub, tags))
            else:
                road_geoms.append((inter, hw, sub, tags))
                if sub in ("trunk", "primary", "secondary", "tertiary"):
                    major_axes.append((inter, hw, sub, tags))
        elif kind == "building":
            pt = geom.representative_point()
            if clip.covers(pt):
                buildings.append((geom.intersection(clip), sub, tags, osm_id))

    # 1. Surface roads, sidewalks, bike lanes & road markings
    if road_geoms:
        carriage = s.union_all([g.buffer(hw, cap_style=2, join_style=2) for g, hw, _, _ in road_geoms]).intersection(clip)
        sidewalk_zone = carriage.buffer(3.6, join_style=2).difference(carriage).intersection(clip)
        curb_lip = carriage.buffer(0.26, join_style=2).difference(carriage).intersection(clip)
        _paint_polygon(b_ground, sidewalk_zone, 0.11, m["sidewalk"])
        _paint_polygon(b_ground, curb_lip, 0.12, m["curb"])
        _paint_polygon(b_ground, carriage, 0.0, m["asphalt"])

    tree_candidates: List[Tuple[float, float]] = []
    for geom, hw, sub, tags in major_axes:
        for part in s.get_parts(geom):
            if part.geom_type != "LineString" or part.length < 18.0:
                continue
            # Center yellow/white divider or Beijing white guardrail
            coords = list(part.coords)
            if sub in ("primary", "trunk", "secondary") and part.length > 35.0:
                strip = part.buffer(0.14, cap_style=2)
                _paint_polygon(b_ground, strip.intersection(clip), 0.014, m["line_yellow"])
                for (ax, ay), (bx, by) in zip(coords[:-1], coords[1:]):
                    if math.hypot(bx - ax, by - ay) > 12.0:
                        _add_beijing_barrier_run(b_street, ax, ay, bx, by, m["barrier_white"], m["iron_dark"])
            # Curbside dashed lane markings & manhole covers & street tree spacing
            n_samples = int(part.length // 13.5)
            for idx in range(1, n_samples):
                d = idx * 13.5
                p0 = part.interpolate(d - 0.5)
                p1 = part.interpolate(min(part.length, d + 0.5))
                ang = math.atan2(p1.y - p0.y, p1.x - p0.x)
                nx, ny = -math.sin(ang), math.cos(ang)
                if idx % 3 == 0:
                    road.iron_cover(b_street, p0.x + nx * (hw * 0.55), p0.y + ny * (hw * 0.55), m["iron_dark"], m["iron_inset"])
                for side in (-1.0, 1.0):
                    tx = p0.x + side * nx * (hw + 1.55)
                    ty = p0.y + side * ny * (hw + 1.55)
                    if x0 + 8.0 < tx < x1 - 8.0 and y0 + 8.0 < ty < y1 - 8.0:
                        tree_candidates.append((tx, ty))

    # 2. Elevated bridges (North 3rd Ring Heping West/East Overpass)
    for geom, hw, sub, tags in bridge_roads:
        for part in s.get_parts(geom):
            if part.geom_type != "LineString" or part.length < 10.0:
                continue
            deck_poly = part.buffer(hw + 0.8, cap_style=2, join_style=2).intersection(clip)
            for dp in s.get_parts(deck_poly):
                if dp.geom_type == "Polygon" and dp.area > 4.0:
                    b_street.extrude_shapely(dp, 5.4, 6.65, m["bridge_conc"], top_mat=m["asphalt"])
            parapet = deck_poly.boundary.buffer(0.28).intersection(clip)
            for pp in s.get_parts(parapet):
                if pp.geom_type == "Polygon" and pp.area > 0.5:
                    b_street.extrude_shapely(pp, 6.65, 7.65, m["bridge_conc"], top_mat=m["barrier_white"])
            # Concrete box-girder piers every 28 m
            n_piers = max(1, int(part.length // 28.0))
            for k in range(n_piers + 1):
                pt = part.interpolate(min(part.length, k * 28.0))
                if clip.covers(pt):
                    for side in (-1.0, 1.0):
                        b_street.cylinder(
                            (pt.x + side * (hw * 0.48), pt.y, 0.0),
                            (pt.x + side * (hw * 0.48), pt.y, 5.42),
                            0.72,
                            m["bridge_conc"],
                            16,
                        )

    # 3. Buildings with Hepingli architectural typology
    shop_tones = [m["mall_accent"], m["market_green"], m["sign_warm"], m["sign_blue"], m["plaster_warm"]]
    shop_idx = 0
    occupied_union = []
    for geom, sub, tags, osm_id in buildings:
        for part in s.get_parts(geom):
            if part.geom_type != "Polygon" or part.area < 28.0:
                continue
            occupied_union.append(part)
            nm = (tags.get("name:zh") or tags.get("name") or "").strip()
            raw_h = _parse_float(tags.get("height"))
            levels = _parse_float(tags.get("building:levels"))
            if 2.5 <= raw_h <= 220.0:
                h = raw_h
            elif 1.0 <= levels <= 65.0:
                h = levels * 3.15
            elif "商场" in nm or "MALL" in nm.upper() or sub == "retail":
                h = 16.5
            elif "大厦" in nm or "中心" in nm or sub in ("office", "commercial", "hotel"):
                h = rng.uniform(34.0, 58.0)
            elif "医院" in nm:
                h = 22.0
            else:
                # Classic Hepingli 4-6 floor brick/slab residential blocks
                h = rng.choice([13.2, 16.2, 19.2, 19.2, 24.5])

            # Choose authentic Hepingli facade material
            if "天丰利" in nm:
                wall_mat, roof_mat = m["mall_panel"], m["roof_flat"]
                h = max(h, 21.0)
            elif "东单菜市场" in nm:
                wall_mat, roof_mat = m["plaster_cream"], m["market_green"]
                h = max(h, 11.5)
            elif "医院" in nm:
                wall_mat, roof_mat = m["hospital_white"], m["roof_flat"]
            elif "大厦" in nm or h >= 30.0:
                wall_mat, roof_mat = rng.choice([m["office_stone"], m["office_metal"]]), m["roof_flat"]
            elif h <= 20.0 and int(osm_id[1:] or "0") % 5 in (0, 1, 2):
                wall_mat = rng.choice([m["brick_red_a"], m["brick_red_b"], m["plaster_warm"]])
                roof_mat = rng.choice([m["roof_tile_grey"], m["roof_tile_red"]])
            else:
                wall_mat, roof_mat = rng.choice([m["plaster_cream"], m["plaster_grey"]]), m["roof_flat"]

            # Stone plinth + main body + parapet/roof
            b_arch.extrude_shapely(part, 0.0, min(1.25, h * 0.25), m["plinth_stone"], top_mat=wall_mat)
            b_arch.extrude_shapely(part, min(1.25, h * 0.25), h, wall_mat, top_mat=roof_mat)

            if h <= 20.0 and roof_mat in (m["roof_tile_grey"], m["roof_tile_red"]) and part.area < 1450.0:
                _add_pitched_roof(b_arch, part, h, 2.25, roof_mat, wall_mat)

            _add_window_bands_on_polygon(
                b_arch,
                part,
                z_start=3.6 if ("MALL" in nm.upper() or "菜市场" in nm or sub == "retail") else 1.2,
                z_end=h,
                floor_h=3.2 if h < 28.0 else 3.8,
                glass_mat=m["window_dark"],
                sill_mat=m["plinth_stone"],
            )

            # Landmark signage & ground-floor 3D storefronts along Hepingli West St
            c = part.centroid
            if "天丰利" in nm or "东单菜市场" in nm or (sub == "retail" and abs(c.x - (-3815.0)) < 110.0):
                accent = m["market_green"] if "东单菜市场" in nm else m["mall_accent"]
                b_street.extrude_shapely(part.buffer(0.18, join_style=2), 3.6, 4.75, accent, top_mat=accent)
                if shop_idx < 14:
                    bay = b_street.child((c.x + 6.0, c.y, 0.15), -math.pi * 0.5)
                    storefront.display(bay, 4.2, shop_idx, m["office_metal"], m["shop_light"], m["shop_shelf"], shop_tones)
                    shop_idx += 1
            if "医院" in nm and "门诊" in nm:
                b_street.box((c.x, c.y - 8.0, h + 1.6), (1.8, 0.4, 1.8), m["hospital_cross"])

    # 4. Variant-specific iconic Hepingli landmarks
    if variant == "core":
        # Subway Line 5 Hepingli Beijie Station Portals at (-3796, 5240) crossroads
        for px, py, yaw in (
            (-3776.5, 5266.0, 0.0),
            (-3822.0, 5212.0, math.pi),
            (-3776.0, 5205.0, math.pi),
        ):
            _add_subway_portal(b_street.child((px, py, 0.10), yaw), m)
    elif variant == "ditan":
        # Ditan Park green lawn & East Gate imperial red wall + Pailou along Hepingli West St
        ditan_park = s.box(-4460.0, 4340.0, -3818.0, 4795.0).intersection(clip)
        _paint_polygon(b_ground, ditan_park, 0.04, m["park_grass"])
        _add_ditan_east_gate(b_street.child((-3816.5, 4680.0, 0.10), math.pi * 0.5), m)
        # Ancient cypress grove inside Ditan Park
        for cy_i in range(42):
            cx = rng.uniform(-4320.0, -3832.0)
            cy = rng.uniform(4380.0, 4775.0)
            if clip.covers(s.Point(cx, cy)):
                foliage.evergreen_cypress(
                    b_trees.child((cx, cy, 0.05), rng.uniform(0.0, 6.28)),
                    rng,
                    m["bark"],
                    (m["pine0"], m["pine1"]),
                    height=rng.uniform(7.2, 10.6),
                    radius=rng.uniform(1.35, 1.95),
                )

    # 5. Deduplicated Sophora japonica street trees avoiding building footprints
    occ_tree = s.STRtree(occupied_union) if occupied_union else None
    placed_xy: List[Tuple[float, float]] = []
    for tx, ty in tree_candidates:
        if len(placed_xy) >= 135:
            break
        if any((tx - ox) ** 2 + (ty - oy) ** 2 < 8.8**2 for ox, oy in placed_xy):
            continue
        pt = s.Point(tx, ty)
        if occ_tree is not None and len(occ_tree.query(pt.buffer(2.2), predicate="intersects")) > 0:
            continue
        placed_xy.append((tx, ty))
        _plant_sophora_tree(
            b_trees.child((tx, ty, 0.10), rng.uniform(0.0, 6.28)),
            rng,
            m,
            scale=rng.uniform(0.86, 1.12),
        )

    core_stats = ir.write_section(dest / "core")

    # 6. Build lightweight neighboring OSM context section (380 m collar)
    ctx_ir = DistrictIR(f"{job_id}_context")
    cw = [ctx_ir.mat(f"ctx_w{i}", col, rough=0.80) for i, col in enumerate(("#b7aea2", "#a59e95", "#9c6255", "#949aa0"))]
    cr = ctx_ir.mat("ctx_roof", "#74777a", rough=0.84)
    croad = ctx_ir.mat("ctx_road", "#50545a", kind="asphalt", rough=0.84)
    cground = ctx_ir.mat("ctx_ground", "#666a63", rough=0.90)
    cb = ctx_ir.batch(f"{job_id}_ctx_mass")
    _paint_polygon(cb, ctx_clip, -0.08, cground)
    ctx_roads = []
    for kind, sub, geom, tags, osm_id in features:
        if kind == "building":
            pt = geom.representative_point()
            if ctx_clip.covers(pt):
                inter = geom.intersection(ctx_clip)
                h = _parse_float(tags.get("height")) or (_parse_float(tags.get("building:levels")) * 3.15) or 16.5
                for part in s.get_parts(inter):
                    if part.geom_type == "Polygon" and part.area > 35.0:
                        cb.extrude_shapely(part, 0.0, min(h, 95.0), cw[int(osm_id[1:] or "0") % len(cw)], top_mat=cr)
        elif kind == "road" and tags.get("tunnel") != "yes":
            inter = geom.intersection(ctx_clip)
            if not inter.is_empty and sub in ("trunk", "primary", "secondary", "tertiary"):
                ctx_roads.append(inter.buffer(ROAD_HALF_WIDTH.get(sub, 6.0), cap_style=2))
    if ctx_roads:
        _paint_polygon(cb, s.union_all(ctx_roads).intersection(ctx_clip), -0.02, croad)
    ctx_stats = ctx_ir.write_section(dest / "context")

    (dest / "assignment.json").write_text(
        json.dumps({"id": job_id, "bounds_xy_m": bounds, "source": "© OpenStreetMap contributors, ODbL"}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (dest / "views.json").write_text(json.dumps(views, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"job": job_id, "core_faces": core_stats["total_faces"], "context_faces": ctx_stats["total_faces"]}


def build_all_hepingli() -> List[Dict[str, Any]]:
    specs = [
        (
            "hepingli-core",
            CUSTOM_PARCELS["hepingli-core"]["bounds_xy_m"],
            [
                {"id": "Main", "eye": [-3803.5, 5155.0, 1.65], "target": [-3801.0, 5285.0, 3.5], "hfov": 75.0},
                {"id": "Market_Front", "eye": [-3798.0, 5045.0, 1.65], "target": [-3830.0, 5110.0, 3.5], "hfov": 72.0},
                {"id": "Tianfengli_North", "eye": [-3803.0, 5535.0, 1.65], "target": [-3855.0, 5640.0, 6.0], "hfov": 74.0},
            ],
            "core",
        ),
        (
            "hepingli-ditan",
            CUSTOM_PARCELS["hepingli-ditan"]["bounds_xy_m"],
            [
                {"id": "Main", "eye": [-3788.0, 4595.0, 1.55], "target": [-3828.0, 4685.0, 4.0], "hfov": 74.0},
                {"id": "Ditan_South", "eye": [-3790.0, 4390.0, 1.55], "target": [-3815.0, 4550.0, 3.5], "hfov": 74.0},
            ],
            "ditan",
        ),
        (
            "hepingli-bridge",
            CUSTOM_PARCELS["hepingli-bridge"]["bounds_xy_m"],
            [
                {"id": "Main", "eye": [-3795.0, 6190.0, 1.60], "target": [-3795.0, 6365.0, 5.8], "hfov": 76.0},
                {"id": "Ring3_East", "eye": [-3620.0, 6355.0, 7.80], "target": [-3210.0, 6378.0, 7.5], "hfov": 76.0},
            ],
            "bridge",
        ),
    ]
    results = []
    for job_id, b, v, var in specs:
        res = _build_parcel(job_id, b, v, var)
        print(f"[Hepingli] Built {job_id}: core={res['core_faces']:,} faces, context={res['context_faces']:,} faces", flush=True)
        results.append(res)
    return results


if __name__ == "__main__":
    build_all_hepingli()
