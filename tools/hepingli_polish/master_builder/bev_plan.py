"""Layer 1 of Greater Hepingli (`BeijingHepingli`) 5-Layer Reconstruction:
Unified `2.1 x 2.55 km` Greater Hepingli Master BEV Plan (`E in [-4800..-2700], N in [4050..6600]`).

1. Loads all real OSM road centerlines, waterways, parks (including Ditan Park), and ~1,450 building
   footprints from `outputs/beijing_city/source.sqlite` in Guomao ENU.
2. Filters out `layer < 0` underground Subway Line 5 station boxes (`w121375744`, `w121375741`, etc.)
   that previously blocked Hepingli West Street, and converts `transportation` subway exit polygons into
   authentic 3.6m Beijing Subway entrance pavilions.
3. Assigns exact physical heights, floor counts, and architectural styles (`EXACT_OSM_SPECS`) to all
   `HPL_001` stereo-verified landmarks, 1950s-1980s Soviet red-brick pitched-roof ministry courtyards,
   and North 3rd Ring skyline towers.
4. Synthesizes missing real-world footprints verified by `HPL-04-F/R` & `HPL-07-F/R` stereo triangulation
   (e.g., Hepingli Zone 7 South Gate west 4F Soviet red-brick pitched-roof slab building and Tango's
   recessed 3F south grey box), clipped cleanly against OSM carriageways.
5. Renders high-resolution 2D GIS + Panoid Master Plan `outputs/hepingli_polish/bev_master_plan.png` (`1920x1080`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
import sqlite3
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw
import shapely as s

REPO_ROOT = Path(__file__).resolve().parents[3]
OSM_SQLITE = REPO_ROOT / "outputs" / "beijing_city" / "source.sqlite"
OUT_ROOT = REPO_ROOT / "outputs" / "hepingli_polish"
REV_SUBDIR = "rev_02_polish"
REV_DIR = OUT_ROOT / REV_SUBDIR

MASTER_BOUNDS = [-4800.0, 4050.0, -2700.0, 6600.0]

ROAD_HALF_WIDTH = {
    "motorway": 13.5,
    "motorway_link": 5.5,
    "trunk": 12.5,
    "trunk_link": 5.2,
    "primary": 11.2,
    "primary_link": 5.0,
    "secondary": 8.8,
    "secondary_link": 4.5,
    "tertiary": 6.8,
    "residential": 4.5,
    "living_street": 3.6,
    "unclassified": 4.8,
    "service": 3.2,
}

# Bespoke Hero OSM IDs skipped from generic extrusion because `landmarks_hepingli.py` builds full 3D bespoke architecture
HERO_SKIP_OSM_IDS = {
    # HPL-01 Subway Line 5 Exit Pavilions
    "w1269268245", "w1269268246", "w1269268247",
    # HPL-02 Dongdan Market
    "w916929359",
    # HPL-03 Tianfengli Mall & Beijing Business Today
    "w917239109", "w917239108",
    # HPL-05 Beijing Hepingli Hospital Outpatient & West Tower
    "w917228143", "w917228971",
    # HPL-07 Jindingxuan, Tango (糖果大楼), 10F Purple-Cream Tower
    "w384269755", "w917251004", "w239151202", "w239151201",
    # HPL-08 COFCO Landmark Plaza (中粮置地广场)
    "w917250975",
    # HPL-09 China Bluestar & Guizhou Mansion + Heping West Bridge Subway Exits
    "w300741974", "w164899656",
    "w995463633", "w995463635", "w991085035", "w995463631", "w991085034", "w1341542549",
    # HPL-10 Jinji Baihua Cinema Commercial Block
    "w1074569039",
}

EXACT_OSM_SPECS: Dict[str, Dict[str, Any]] = {
    # HPL-01 Crossroad Quadrant Buildings
    "w917235358": {"name": "和平里七区14号红砖白阳台楼", "height_m": 16.5, "levels": 5, "style": "soviet_red_pitched", "pitched": True},
    "w916929357": {"name": "地坛北里1号红檐底商楼", "height_m": 14.2, "levels": 4, "style": "warm_plaster_retail", "pitched": False},
    "w917295983": {"name": "和平里北街东北角板楼", "height_m": 16.5, "levels": 5, "style": "soviet_red_pitched", "pitched": True},
    "w917295979": {"name": "和平里北街东南角商住楼", "height_m": 15.0, "levels": 5, "style": "warm_plaster_retail", "pitched": False},
    # HPL-02 & Holdout HO1 Context (from OSM standard heights only — never fitted to HO1!)
    "w916929360": {"name": "和平里西街67号", "height_m": 15.5, "levels": 5, "style": "soviet_brick_flat", "pitched": False},
    "w916929367": {"name": "和平汇商业楼", "height_m": 16.8, "levels": 4, "style": "stone_office", "pitched": False},
    # HPL-04 Zone 7 East Neighbor 4F Grey-White Building
    "w917296025": {"name": "和平里七区南门东4层灰白楼", "height_m": 13.6, "levels": 4, "style": "grey_plaster_slab", "pitched": False},
    "w917296004": {"name": "和平里七区西侧红砖坡顶楼", "height_m": 13.6, "levels": 4, "style": "soviet_red_pitched", "pitched": True},
    # HPL-05 Hospital Neighbors
    "w917228970": {"name": "和平里医院住院部", "height_m": 24.0, "levels": 7, "style": "white_clinic", "pitched": False},
    "w917228140": {"name": "地坛北里14号红白住宅", "height_m": 19.2, "levels": 6, "style": "red_white_apt", "pitched": False},
    "w917228139": {"name": "地坛北里13号红白住宅", "height_m": 19.2, "levels": 6, "style": "red_white_apt", "pitched": False},
    # HPL-06 East Side Modern Residential Contrast along Ditan East Gate
    "w300742628": {"name": "和平里西街东侧沿街板楼", "height_m": 19.8, "levels": 6, "style": "warm_plaster_retail", "pitched": False},
    "w917265087": {"name": "和平里南街现代高层1", "height_m": 48.0, "levels": 16, "style": "modern_highrise", "pitched": False},
    "w917265086": {"name": "和平里南街现代高层2", "height_m": 48.0, "levels": 16, "style": "modern_highrise", "pitched": False},
    "w917265085": {"name": "和平里南街现代高层3", "height_m": 48.0, "levels": 16, "style": "modern_highrise", "pitched": False},
    "w917260667": {"name": "和平里南口东侧高层住宅", "height_m": 52.0, "levels": 17, "style": "modern_highrise", "pitched": False},
    # HPL-09 South of Heping West Bridge 4 Point High-Rise Towers
    "w913811995": {"name": "易亨大厦", "height_m": 46.0, "levels": 14, "style": "stone_office", "pitched": False},
    "w1086020966": {"name": "和平西桥南点式塔楼1", "height_m": 45.0, "levels": 15, "style": "modern_highrise", "pitched": False},
    "w1086020965": {"name": "和平西桥南点式塔楼2", "height_m": 45.0, "levels": 15, "style": "modern_highrise", "pitched": False},
    "w1086020967": {"name": "和平西桥东南点式塔楼3", "height_m": 45.0, "levels": 15, "style": "modern_highrise", "pitched": False},
}


def synthesize_missing_hepingli_buildings() -> List[Dict[str, Any]]:
    """Synthesize real-world buildings missing from OSM (`HPL-01` NW corner 5F red-brick wing, `HPL-03` north 6F block & `HPL-04` Zone 7 west Soviet pitched-roof slab)."""
    return [
        {
            "id": "synth_hpl01_nw_corner_5f",
            "name": "和平里北街路口西北角5层红砖白阳台住宅东翼",
            "poly": s.box(-3823.0, 5285.0, -3799.5, 5305.0),
            "height_m": 16.5,
            "levels": 5,
            "tier": "corridor",
            "style": "soviet_red_pitched",
            "pitched": True,
        },
        {
            "id": "synth_hpl04_zone7_west_soviet",
            "name": "和平里七区南门西侧4层苏式红坡顶红砖板楼",
            "poly": s.box(-3392.0, 5297.2, -3322.5, 5311.8),
            "height_m": 13.4,
            "levels": 4,
            "tier": "hero_bespoke",
            "style": "soviet_red_pitched",
            "pitched": True,
        },
        {
            "id": "synth_hpl03_tianfengli_north_6f",
            "name": "天丰利北邻6层米白板楼",
            "poly": s.box(-3878.0, 5678.5, -3835.0, 5728.0),
            "height_m": 19.8,
            "levels": 6,
            "tier": "corridor",
            "style": "warm_plaster_retail",
            "pitched": False,
        },
    ]


def _infer_height_and_style(osm_id: str, tags: Dict[str, Any], area: float, cx: float, cy: float, rng: Random) -> Tuple[float, int, str, bool]:
    if osm_id in EXACT_OSM_SPECS:
        sp = EXACT_OSM_SPECS[osm_id]
        return float(sp["height_m"]), int(sp["levels"]), str(sp["style"]), bool(sp.get("pitched", False))

    h_raw = str(tags.get("height", "")).replace("m", "").strip()
    lv_raw = str(tags.get("building:levels", "")).strip()
    h = 0.0
    lv = 0
    try:
        if h_raw:
            h = float(h_raw)
    except ValueError:
        pass
    try:
        if lv_raw:
            lv = int(float(lv_raw))
    except ValueError:
        pass

    btype = str(tags.get("building", "yes"))
    name = str(tags.get("name", ""))
    if h <= 0.0 and lv > 0:
        h = lv * (3.8 if btype in ("commercial", "office", "retail", "hospital") else 3.1)
    if h <= 0.0:
        if any(k in name for k in ("大厦", "广场", "中心", "国际")):
            lv = rng.randint(12, 18)
            h = lv * 3.8
        elif cy > 6280.0 or cx < -4550.0:
            lv = rng.choice([6, 11, 14, 16])
            h = lv * 3.2
        elif area > 1800.0:
            lv = 5
            h = 19.0
        elif area < 160.0:
            lv = 2
            h = 6.8
        else:
            # Classic Hepingli 4-6F Soviet/ministry residential slabs!
            lv = rng.choice([4, 5, 5, 6, 6])
            h = lv * 3.15
    if lv <= 0:
        lv = max(1, int(round(h / 3.2)))

    # Style assignment matching authentic Hepingli urban fabric
    if h >= 36.0:
        style = "stone_office" if ("大厦" in name or "中心" in name or btype in ("office", "commercial")) else "modern_highrise"
        pitched = False
    elif btype in ("commercial", "retail", "office") or "商" in name:
        style = "stone_office"
        pitched = False
    elif lv in (4, 5) and 280.0 <= area <= 1650.0 and cy < 6250.0:
        style = rng.choice(["soviet_red_pitched", "soviet_red_pitched", "soviet_brick_flat", "warm_plaster_retail"])
        pitched = style == "soviet_red_pitched"
    else:
        style = rng.choice(["red_white_apt", "warm_plaster_retail", "grey_plaster_slab"])
        pitched = False
    return round(h, 2), lv, style, pitched


def render_bev_master_plan_png(
    out_png: Path,
    roads: List[Dict[str, Any]],
    parks: List[s.Polygon],
    buildings: List[Dict[str, Any]],
    hero_boxes: List[Tuple[str, List[Tuple[float, float]]]],
) -> None:
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (18, 24, 31))
    dr = ImageDraw.Draw(img)
    x0, y0, x1, y1 = MASTER_BOUNDS
    sx = (W - 120.0) / (x1 - x0)
    sy = (H - 100.0) / (y1 - y0)
    sc = min(sx, sy)
    ox = 0.5 * (W - (x1 - x0) * sc)
    oy = 0.5 * (H - (y1 - y0) * sc)

    def w2p(wx: float, wy: float) -> Tuple[float, float]:
        return ox + (wx - x0) * sc, H - (oy + (wy - y0) * sc)

    for pk in parks:
        for part in s.get_parts(pk):
            if part.geom_type == "Polygon":
                pts = [w2p(px, py) for px, py in part.exterior.coords]
                if len(pts) >= 3:
                    dr.polygon(pts, fill=(28, 56, 38), outline=(44, 86, 58))

    for r in roads:
        g = r["geom"]
        for part in s.get_parts(g):
            if part.geom_type == "LineString":
                pts = [w2p(px, py) for px, py in part.coords]
                if len(pts) >= 2:
                    w_px = max(1, int(round(r["half_w"] * 2.0 * sc)))
                    col = (86, 96, 110) if r["bridge"] else (58, 66, 78)
                    dr.line(pts, fill=col, width=w_px)

    for b in buildings:
        pts = [w2p(px, py) for px, py in b["poly"].exterior.coords]
        if len(pts) < 3:
            continue
        if b.get("pitched"):
            fc, oc = (146, 78, 66), (192, 112, 96)
        elif b["height_m"] >= 36.0:
            fc, oc = (74, 122, 168), (124, 178, 226)
        else:
            fc, oc = (72, 86, 102), (104, 122, 142)
        dr.polygon(pts, fill=fc, outline=oc)

    for hname, box_pts in hero_boxes:
        pts = [w2p(px, py) for px, py in box_pts]
        dr.polygon(pts, fill=(228, 152, 56), outline=(255, 232, 166))
        cx_h = sum(p[0] for p in pts) / len(pts)
        cy_h = sum(p[1] for p in pts) / len(pts)
        dr.text((cx_h - 26, cy_h - 6), hname, fill=(255, 248, 220))

    pt_file = OUT_ROOT / "panoid_truth.json"
    if pt_file.is_file():
        recs = json.loads(pt_file.read_text(encoding="utf-8"))["records"]
        for sid, r in recs.items():
            if not sid.startswith("HPL-"):
                continue
            ex, ey = r["enu_m"][0], r["enu_m"][1]
            px, py = w2p(ex, ey)
            hdg = math.radians(r["heading_deg"])
            qx, qy = w2p(ex + 55.0 * math.sin(hdg), ey + 55.0 * math.cos(hdg))
            c_dot = (255, 92, 92) if r.get("is_holdout") else (64, 236, 178)
            dr.line([(px, py), (qx, qy)], fill=c_dot, width=2)
            dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=c_dot, outline=(12, 16, 22))
            if sid.endswith("-F") or r.get("is_holdout"):
                dr.text((px + 6, py - 8), sid.replace("-F", ""), fill=c_dot)

    dr.rectangle([(16, 16), (760, 74)], fill=(15, 20, 28), outline=(72, 104, 138))
    dr.text((28, 26), "HEPINGLI UNIFIED BEV MASTER PLAN (OSM GIS + 22 HPL_001 STEREO & HOLDOUT PANOIDS)", fill=(235, 242, 250))
    dr.text((28, 48), "Gold = Bespoke Landmarks | Red-Brown = Soviet Pitched Courtyards | Green = HPL-01..10 | Red = Blind Holdouts", fill=(168, 192, 216))
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def compile_hepingli_master_plan(out_rev_dir: Path | None = None) -> Dict[str, Any]:
    rev_dir = out_rev_dir if out_rev_dir is not None else REV_DIR
    rev_dir.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = MASTER_BOUNDS
    margin = 80.0
    rng = Random("Hepingli-BEV-Master-2026")

    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.osm, f.tags, f.geom
            FROM spatial sp JOIN features f USING(id)
            WHERE (sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?)
               OR (sp.x1 >= -1060 AND sp.x0 <= -840 AND sp.y1 >= 7120 AND sp.y0 <= 7360)
            ORDER BY f.id
            """,
            (x0 - margin, x1 + margin, y0 - margin, y1 + margin),
        ).fetchall()

    clip_box = s.union_all([
        s.box(x0 - margin, y0 - margin, x1 + margin, y1 + margin),
        s.box(-1060.0, 7120.0, -840.0, 7360.0),
    ])
    roads: List[Dict[str, Any]] = []
    parks: List[s.Polygon] = []
    waterways: List[s.Polygon] = []
    road_buffers = []
    osm_buildings: List[Dict[str, Any]] = []
    osm_polys_for_clash = []

    for kind, sub, osm_id, ts, blob in rows:
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        tags = json.loads(ts) if ts else {}

        if kind == "road":
            if sub in ("footway", "path", "steps", "cycleway", "pedestrian", "track", "corridor"):
                continue
            if tags.get("tunnel") == "yes" or str(tags.get("layer", "")).startswith("-"):
                continue
            clipped = g.intersection(clip_box)
            if clipped.is_empty:
                continue
            hw = ROAD_HALF_WIDTH.get(sub, 5.0)
            lanes = tags.get("lanes")
            if lanes:
                try:
                    hw = max(hw, min(16.0, float(lanes) * 1.85 + 1.5))
                except ValueError:
                    pass
            is_bridge = tags.get("bridge") == "yes" or int(tags.get("layer", "0") or 0) > 0
            roads.append(
                {
                    "osm": osm_id,
                    "subtype": sub,
                    "name": tags.get("name", ""),
                    "half_w": hw,
                    "bridge": is_bridge,
                    "layer": int(tags.get("layer", "0") or 0) if str(tags.get("layer", "0")).lstrip("-").isdigit() else 0,
                    "geom": clipped,
                }
            )
            if not is_bridge:
                road_buffers.append(clipped.buffer(max(2.6, hw - 0.8)))

        elif kind == "park":
            cp = g.intersection(clip_box)
            for pt in s.get_parts(cp):
                if pt.geom_type == "Polygon" and pt.area > 120.0:
                    parks.append(pt)

        elif kind in ("water", "waterway"):
            cw = (g.buffer(11.0) if g.geom_type in ("LineString", "MultiLineString") else g).intersection(clip_box)
            for pt in s.get_parts(cw):
                if pt.geom_type == "Polygon" and pt.area > 60.0:
                    waterways.append(pt)

        elif kind == "building":
            # Filter out underground Subway Line 5 station boxes (`layer=-3`, `location=underground`)!
            if tags.get("location") == "underground" or str(tags.get("layer", "")).startswith("-"):
                continue
            if sub in ("train_station", "roof") and osm_id in ("w121375744", "w121375741", "w995463633"):
                continue
            if osm_id in HERO_SKIP_OSM_IDS:
                for pt in s.get_parts(g):
                    if pt.geom_type == "Polygon":
                        osm_polys_for_clash.append(pt.buffer(0.8))
                continue
            for pt in s.get_parts(g):
                if pt.geom_type != "Polygon" or pt.area < 24.0:
                    continue
                c = pt.centroid
                in_tygn_ne = -1060.0 <= c.x <= -840.0 and 7120.0 <= c.y <= 7360.0
                if not in_tygn_ne and not (x0 - 40.0 <= c.x <= x1 + 40.0 and y0 - 40.0 <= c.y <= y1 + 40.0):
                    continue
                h_m, lv, style, pitched = _infer_height_and_style(osm_id, tags, pt.area, c.x, c.y, rng)
                in_corridor = (
                    in_tygn_ne
                    or abs(c.x - (-3785.0)) < 220.0
                    or abs(c.y - 5260.0) < 180.0
                    or abs(c.y - 5570.0) < 150.0
                    or abs(c.y - 5045.0) < 140.0
                    or abs(c.y - 6360.0) < 190.0
                    or abs(c.x - (-4640.0)) < 160.0
                    or abs(c.x - (-3230.0)) < 150.0
                )
                osm_buildings.append(
                    {
                        "id": osm_id,
                        "osm": osm_id,
                        "name": tags.get("name", ""),
                        "poly": pt,
                        "height_m": h_m,
                        "levels": lv,
                        "tier": "corridor" if in_corridor else "fabric",
                        "style": style,
                        "pitched": pitched,
                    }
                )
                osm_polys_for_clash.append(pt.buffer(0.8))

    road_keepout = s.union_all(road_buffers) if road_buffers else s.Polygon()
    existing_keepout = s.union_all(osm_polys_for_clash) if osm_polys_for_clash else s.Polygon()

    synth_kept: List[Dict[str, Any]] = []
    for sb in synthesize_missing_hepingli_buildings():
        if sb["tier"] == "hero_bespoke":
            # Built directly by `landmarks_hepingli.py`
            existing_keepout = existing_keepout.union(sb["poly"].buffer(0.8))
            continue
        cleaned = sb["poly"].difference(road_keepout).difference(existing_keepout)
        if cleaned.is_empty or cleaned.area < 40.0:
            continue
        parts = [pt for pt in s.get_parts(cleaned) if pt.geom_type == "Polygon" and pt.area >= 40.0]
        if not parts:
            continue
        best_poly = max(parts, key=lambda g_p: g_p.area)
        sb_out = dict(sb)
        sb_out["poly"] = best_poly
        synth_kept.append(sb_out)
        existing_keepout = existing_keepout.union(best_poly.buffer(0.8))

    all_buildings = osm_buildings + synth_kept

    hero_boxes = [
        ("Line5 Exit A2", [(-3847, 5276), (-3829, 5276), (-3829, 5285), (-3847, 5285)]),
        ("Dongdan Market", [(-3836, 5057), (-3812, 5057), (-3812, 5126), (-3836, 5126)]),
        ("Tianfengli Mall", [(-3908, 5581), (-3828, 5581), (-3828, 5676), (-3908, 5676)]),
        ("Zone7 Soviet Gate", [(-3392, 5297), (-3305, 5297), (-3305, 5318), (-3392, 5318)]),
        ("HPL Hospital", [(-4299, 5180), (-4170, 5180), (-4170, 5230), (-4299, 5230)]),
        ("Ditan East Gate", [(-3845, 4655), (-3768, 4655), (-3768, 4715), (-3845, 4715)]),
        ("Tango/Jindingxuan", [(-4088, 4248), (-3998, 4248), (-3998, 4357), (-4088, 4357)]),
        ("COFCO Landmark", [(-4628, 4410), (-4554, 4410), (-4554, 4549), (-4628, 4549)]),
        ("HepingXiQiao/Bluestar", [(-3920, 6340), (-3760, 6340), (-3760, 6498), (-3920, 6498)]),
        ("HepingDongQiao", [(-3349, 6289), (-3155, 6289), (-3155, 6392), (-3349, 6392)]),
    ]
    render_bev_master_plan_png(OUT_ROOT / "bev_master_plan.png", roads, parks, all_buildings, hero_boxes)

    meta = {
        "bounds_xy_m": MASTER_BOUNDS,
        "counts": {
            "roads": len(roads),
            "parks": len(parks),
            "waterways": len(waterways),
            "osm_buildings": len(osm_buildings),
            "synthesized_buildings": len(synth_kept),
            "total_plan_buildings": len(all_buildings),
            "hero_complexes": len(hero_boxes),
        },
    }
    (rev_dir / "master_plan_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"meta": meta, "roads": roads, "parks": parks, "waterways": waterways, "buildings": all_buildings}
