"""Layer 1 of Greater Hepingli & Taiyanggong (`BeijingHepingli`, `rev_03_polish`) 5-Layer Reconstruction:
Unified Greater Hepingli (`[-4800..-2700, 4050..6600]`) + Unified Greater Taiyanggong (`[-2150..-350, 5950..7950]`)
BEV GIS Plan & `outputs/hepingli_polish/rev_03_polish/bev_master_plan.png` (`1920x1080`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
import sqlite3
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont
import shapely as s

REPO_ROOT = Path(__file__).resolve().parents[3]
OSM_SQLITE = REPO_ROOT / "outputs" / "beijing_city" / "source.sqlite"
OUT_ROOT = REPO_ROOT / "outputs" / "hepingli_polish"
REV_SUBDIR = "rev_03_polish"
REV_DIR = OUT_ROOT / REV_SUBDIR

MASTER_BOUNDS = [-4800.0, 4050.0, -2700.0, 6600.0]
TAIYANGGONG_BOUNDS = [-2150.0, 5950.0, -350.0, 7950.0]
# Full unified BEV map bounds covering BOTH Hepingli and Taiyanggong with linear pixel-to-ENU mapping
UNIFIED_BEV_MAP_BOUNDS = [-4900.0, 3980.0, -260.0, 8040.0]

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
    # HPL-07 Jindingxuan, Tango (糖果大楼), 12F Pinkish-Tan Residential Block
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
    # HPL-02 & Corridor Context (from OSM standard heights only — never fitted to holdouts!)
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
            lv = rng.choice([4, 5, 5, 6, 6])
            h = lv * 3.15
    if lv <= 0:
        lv = max(1, int(round(h / 3.2)))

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
    tyg_data: Dict[str, Any] | None = None,
) -> None:
    """Render linear full-bleed `1920x1080` BEV GIS Master Plan matching `UNIFIED_BEV_MAP_BOUNDS`."""
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (16, 22, 29))
    dr = ImageDraw.Draw(img)
    try:
        f_title = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 15)
        f_sm = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    except Exception:
        f_title = f_sm = ImageFont.load_default()
    x0, y0, x1, y1 = UNIFIED_BEV_MAP_BOUNDS

    def w2p(wx: float, wy: float) -> Tuple[float, float]:
        u = (wx - x0) / (x1 - x0) * W
        v = (1.0 - (wy - y0) / (y1 - y0)) * H
        return u, v

    # Subtle 500m ENU coordinate grid
    for gx in range(-4500, 0, 500):
        p_a, p_b = w2p(float(gx), y0), w2p(float(gx), y1)
        dr.line([p_a, p_b], fill=(24, 32, 42), width=1)
    for gy in range(4000, 8001, 500):
        p_a, p_b = w2p(x0, float(gy)), w2p(x1, float(gy))
        dr.line([p_a, p_b], fill=(24, 32, 42), width=1)

    # District parcel boundary outlines (`hepingli-master` & `taiyanggong-master`)
    for bnds, col_b, lbl_b in (
        (MASTER_BOUNDS, (68, 134, 188), "hepingli-master [-4800..-2700, 4050..6600]"),
        (TAIYANGGONG_BOUNDS, (74, 178, 152), "taiyanggong-master [-2150..-350, 5950..7950]"),
    ):
        pa = w2p(bnds[0], bnds[3])
        pb = w2p(bnds[2], bnds[1])
        dr.rectangle([pa, pb], outline=col_b, width=2)
        dr.text((pa[0] + 8, pa[1] + 6), lbl_b, fill=col_b, font=f_sm)

    # Include Ditan Park & North Moat Canal explicitly on the 2D GIS map
    ditan_poly = s.box(-4350.0, 4410.0, -3767.5, 4995.0)
    moat_poly = s.box(-4780.0, 4196.0, -2720.0, 4222.0)
    all_parks = [ditan_poly] + list(parks) + (tyg_data.get("parks", []) if tyg_data else [])
    all_roads = list(roads) + (tyg_data.get("roads", []) if tyg_data else [])
    all_bldgs = list(buildings) + (tyg_data.get("buildings", []) if tyg_data else [])
    all_heroes = list(hero_boxes) + (tyg_data.get("hero_boxes", []) if tyg_data else [])

    for pk in all_parks:
        for part in s.get_parts(pk):
            if part.geom_type == "Polygon":
                pts = [w2p(px, py) for px, py in part.exterior.coords]
                if len(pts) >= 3:
                    dr.polygon(pts, fill=(26, 58, 38), outline=(44, 88, 58))
    dr.polygon([w2p(px, py) for px, py in moat_poly.exterior.coords], fill=(28, 72, 82), outline=(46, 102, 116))

    sc_approx = min(W / (x1 - x0), H / (y1 - y0))
    for r in all_roads:
        g = r["geom"]
        for part in s.get_parts(g):
            if part.geom_type == "LineString":
                pts = [w2p(px, py) for px, py in part.coords]
                if len(pts) >= 2:
                    w_px = max(1, int(round(r["half_w"] * 2.0 * sc_approx)))
                    col = (88, 100, 116) if r.get("bridge") else (56, 66, 78)
                    dr.line(pts, fill=col, width=w_px)

    for b in all_bldgs:
        pts = [w2p(px, py) for px, py in b["poly"].exterior.coords]
        if len(pts) < 3:
            continue
        if b.get("pitched"):
            fc, oc = (148, 78, 66), (196, 114, 96)
        elif b["height_m"] >= 50.0:
            fc, oc = (86, 146, 198), (144, 202, 246)
        elif b["height_m"] >= 32.0:
            fc, oc = (68, 116, 162), (114, 168, 214)
        else:
            fc, oc = (72, 86, 102), (104, 122, 142)
        dr.polygon(pts, fill=fc, outline=oc)

    for hname, box_pts in all_heroes:
        pts = [w2p(px, py) for px, py in box_pts]
        dr.polygon(pts, fill=(230, 154, 54), outline=(255, 234, 168))
        cx_h = sum(p[0] for p in pts) / len(pts)
        cy_h = sum(p[1] for p in pts) / len(pts)
        dr.text((cx_h - 24, cy_h - 7), hname, fill=(255, 248, 220), font=f_sm)

    pt_file = OUT_ROOT / "panoid_truth.json"
    if pt_file.is_file():
        recs = json.loads(pt_file.read_text(encoding="utf-8"))["records"]
        for sid, r in recs.items():
            ex, ey = r["enu_m"][0], r["enu_m"][1]
            px, py = w2p(ex, ey)
            hdg = math.radians(r["heading_deg"])
            qx, qy = w2p(ex + 65.0 * math.sin(hdg), ey + 65.0 * math.cos(hdg))
            c_dot = (255, 92, 92) if r.get("is_holdout") else (64, 236, 178)
            dr.line([(px, py), (qx, qy)], fill=c_dot, width=2)
            dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=c_dot, outline=(12, 16, 22))
            if sid.endswith("-F") or r.get("is_holdout") or sid.startswith("TYG"):
                dr.text((px + 6, py - 8), sid.replace("-F", ""), fill=c_dot, font=f_sm)

    dr.rectangle([(16, 16), (960, 76)], fill=(14, 19, 27), outline=(72, 108, 144))
    dr.text(
        (28, 23),
        "大和平里 + 大太阳宫全域统一 BEV 总图 (rev_03_polish | OSM GIS + 32 实测立体与盲测 Panoid 站位)",
        fill=(235, 242, 250),
        font=f_title,
    )
    dr.text(
        (28, 47),
        "金色 = 精修地标建筑群 | 红棕 = 苏式坡顶大院 | 蓝色 = 20-32F 现代高层 | 青绿 = 实景标定站 | 红色 = 独立盲测留验站",
        fill=(168, 194, 218),
        font=f_sm,
    )
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def compile_hepingli_master_plan(out_rev_dir: Path | None = None, tyg_data: Dict[str, Any] | None = None) -> Dict[str, Any]:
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
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (x0 - margin, x1 + margin, y0 - margin, y1 + margin),
        ).fetchall()

    clip_box = s.box(x0 - margin, y0 - margin, x1 + margin, y1 + margin)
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
                if not (x0 - 40.0 <= c.x <= x1 + 40.0 and y0 - 40.0 <= c.y <= y1 + 40.0):
                    continue
                h_m, lv, style, pitched = _infer_height_and_style(osm_id, tags, pt.area, c.x, c.y, rng)
                in_corridor = (
                    abs(c.x - (-3785.0)) < 220.0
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
        ("Line5 Exit A2", [(-3847, 5274), (-3798, 5274), (-3798, 5285), (-3847, 5285)]),
        ("Dongdan Market", [(-3836, 5057), (-3812, 5057), (-3812, 5126), (-3836, 5126)]),
        ("Tianfengli Mall", [(-3908, 5581), (-3828, 5581), (-3828, 5676), (-3908, 5676)]),
        ("Zone7 Soviet Gate", [(-3392, 5291), (-3305, 5291), (-3305, 5318), (-3392, 5318)]),
        ("HPL Hospital", [(-4299, 5180), (-4170, 5180), (-4170, 5231), (-4299, 5231)]),
        ("Ditan East Gate", [(-3845, 4655), (-3768, 4655), (-3768, 4715), (-3845, 4715)]),
        ("Jindingxuan/TANGO", [(-4042, 4248), (-3984, 4248), (-3984, 4357), (-4042, 4357)]),
        ("COFCO Landmark", [(-4628, 4410), (-4554, 4410), (-4554, 4549), (-4628, 4549)]),
        ("HepingXiQiao", [(-3920, 6340), (-3760, 6340), (-3760, 6498), (-3920, 6498)]),
        ("HepingDongQiao", [(-3349, 6289), (-3155, 6289), (-3155, 6392), (-3349, 6392)]),
    ]
    render_bev_master_plan_png(rev_dir / "bev_master_plan.png", roads, parks, all_buildings, hero_boxes, tyg_data=tyg_data)

    meta = {
        "bounds_xy_m": MASTER_BOUNDS,
        "taiyanggong_bounds_xy_m": TAIYANGGONG_BOUNDS,
        "unified_bev_map_bounds": UNIFIED_BEV_MAP_BOUNDS,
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
    return {
        "meta": meta,
        "roads": roads,
        "parks": parks,
        "waterways": waterways,
        "buildings": all_buildings,
        "hero_boxes": hero_boxes,
    }
