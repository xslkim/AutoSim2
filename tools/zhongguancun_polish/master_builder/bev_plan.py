"""Layer 1 of Greater Zhongguancun (`BeijingZhongguancun`) 5-Layer Reconstruction:
Unified `3.5 x 2.4 km` Zhongguancun Tech & University Corridor BEV Master Plan
(`E in [-13350..-9850], N in [6850..9250]`, Guomao ENU `origin_wgs84 = [39.9105, 116.4565]`).

1. Extracts all real OSM road centerlines, campus lakes/parks, and ~1,750 building footprints from
   `outputs/beijing_city/source.sqlite` while maintaining zero geometric overlap with co-loaded
   peripheral parcels (`wanliu`, `xueyuan`, `xueqing`).
2. Assigns exact physical heights, floor counts, and architectural styles (`EXACT_OSM_SPECS`)
   to named tech towers, university halls, commercial complexes, and North 4th Ring red-roofed
   6-story residential slabs (`red_hipped_6f`).
3. Synthesizes real streetview-verified infill footprints missing from OSM (Danleng St East
   stepped residential slabs & T-junction 14F tower, Wudaokou SW China Mobile 14F retail-residential
   corner, Zhichun East twin glass towers), clipped cleanly against OSM carriageways (`difference`).
4. Exports `outputs/zhongguancun_polish/rev_01_master/master_plan_meta.json` and renders
   `outputs/zhongguancun_polish/bev_master_plan.png` (`1920x1080`).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
import sqlite3
from typing import Any, Dict, List, Sequence, Tuple

from PIL import Image, ImageDraw, ImageFont
import shapely as s
from shapely.affinity import rotate as shp_rotate

REPO_ROOT = Path(__file__).resolve().parents[3]
OSM_SQLITE = REPO_ROOT / "outputs" / "beijing_city" / "source.sqlite"
OUT_ROOT = REPO_ROOT / "outputs" / "zhongguancun_polish"
REV_SUBDIR = "rev_02_polish"
REV_DIR = OUT_ROOT / REV_SUBDIR

# Unified 3.5 x 2.4 km Zhongguancun Master Bounds + Co-Loaded Xueyuan-Xueqing Bounds (Guomao ENU meters)
MASTER_BOUNDS = [-13350.0, 6850.0, -9850.0, 9250.0]
XUEYUAN_XUEQING_BOUNDS = [-9850.0, 8950.0, -8750.0, 11250.0]

ROAD_HALF_WIDTH = {
    "motorway": 14.0,
    "motorway_link": 5.8,
    "trunk": 13.5,
    "trunk_link": 5.5,
    "primary": 12.5,
    "primary_link": 5.2,
    "secondary": 9.6,
    "secondary_link": 4.8,
    "tertiary": 7.2,
    "tertiary_link": 4.4,
    "residential": 5.0,
    "living_street": 3.8,
    "unclassified": 5.2,
    "service": 3.5,
}

# Bespoke Tier-1 Hero OSM IDs skipped from generic extrusion because `landmarks_zgc.py` builds 1:1 3D architecture
HERO_SKIP_OSM_IDS = {
    # Node A1: Zhongguancun Ave & Haidian Ave (Dinghao DH3, Hailong, Kemao, e-World, Sinosteel, Dream Lab NE corner)
    "w160352114", "w121778760", "w121778761", "r3227116", "w638618719", "w270313336",
    # Node A2: Danleng St (Link Plaza / ECMall, Xinzhongguan Shopping Center, Beijing Internet Finance Center)
    "w476896160", "w1192602446", "w532520098",
    # Node B: North 4th Ring West Rd & Zhongguancun Bridge No. 1 (Ideal International Plaza, Huihuang Era + Drum, Founder, Pagoda Tower)
    "w239268547", "w239268555", "w239268563", "w978626940",
    # Node C: Zhichun Rd Line 13 Viaduct Station & Aging Peeling-Tile / AC Residential Frontage
    "w72592100", "w122350030", "w141481488", "w1066691717",
    # Node D: Chengfu Rd TusPark Qidi 4 Glass Skyscraper Cluster (Towers A, B, C, D) + VIA/Innovation & Sohu Towers
    "w84729855", "w207890265", "w207890263", "w207890269", "w105276039", "w33457774",
    # Node E: Chengfu Rd Wudaokou Line 13 Station, Police Kiosk, Telecom Mast, NW Retail, BHG Mall & Food Court
    "w72591068", "w953235185", "w953235184", "w1149696623",
    "w33457828", "w868296025", "w239265520", "w1004693607",
}

# Exact heights, floor counts & architectural styles for named Zhongguancun corridor buildings
EXACT_OSM_SPECS: Dict[str, Dict[str, Any]] = {
    # Zhongguancun West Zone & Avenue Named Towers
    "w239268546": {"name": "中关村SOHO", "height_m": 56.0, "levels": 14, "tier": "corridor", "style": "soho_white_grid"},
    "w239268556": {"name": "中国电科大厦", "height_m": 74.0, "levels": 18, "tier": "corridor", "style": "cbd_glass_dark"},
    "w239268564": {"name": "鸿诚拓展大厦", "height_m": 64.0, "levels": 16, "tier": "corridor", "style": "cbd_glass_silver"},
    "w239269118": {"name": "5°LAB中心场", "height_m": 28.0, "levels": 6, "tier": "corridor", "style": "mall_warm_stone"},
    "w270313334": {"name": "四通大厦", "height_m": 46.0, "levels": 11, "tier": "corridor", "style": "office_stone_glass"},
    "w295765064": {"name": "新东方北楼大厦", "height_m": 76.0, "levels": 19, "tier": "corridor", "style": "cbd_glass_silver"},
    "w532520097": {"name": "新东方南楼", "height_m": 68.0, "levels": 17, "tier": "corridor", "style": "office_stone_glass"},
    "w189800450": {"name": "微软亚太研发集团总部1号楼", "height_m": 72.0, "levels": 17, "tier": "corridor", "style": "cbd_glass_dark"},
    "w189800452": {"name": "微软亚太研发集团总部2号楼", "height_m": 68.0, "levels": 16, "tier": "corridor", "style": "cbd_glass_dark"},
    "w263050277": {"name": "丹棱SOHO", "height_m": 58.0, "levels": 14, "tier": "corridor", "style": "soho_white_grid"},
    "w263050276": {"name": "新海大厦", "height_m": 64.0, "levels": 16, "tier": "corridor", "style": "office_stone_glass"},
    "w1303030973": {"name": "中关村公馆", "height_m": 86.0, "levels": 24, "tier": "corridor", "style": "office_stone_glass"},
    "w1217847691": {"name": "鄂尔多斯写字楼", "height_m": 54.0, "levels": 13, "tier": "corridor", "style": "office_stone_glass"},
    "w202633277": {"name": "中科大厦A座", "height_m": 52.0, "levels": 13, "tier": "corridor", "style": "office_stone_glass"},
    "w202633278": {"name": "中科大厦B座", "height_m": 46.0, "levels": 11, "tier": "corridor", "style": "office_stone_glass"},
    "w240825554": {"name": "北京大学王克桢楼", "height_m": 78.0, "levels": 19, "tier": "corridor", "style": "cbd_glass_silver"},
    # North 4th Ring North-Bank 6-Story Cream Apartments with Bright Red Hipped Roofs (`ZGC_01_axis`, `A01-K1`, `B01-K1`!)
    "w344715064": {"name": "北四环北岸红顶6层住宅1", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    "w344715133": {"name": "北四环北岸红顶6层住宅2", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    "w344715065": {"name": "北四环北岸红顶6层住宅3", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    "w344715083": {"name": "北四环北岸红顶6层住宅4", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    "w1433682843": {"name": "北四环北岸红顶6层住宅5", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    "w344715080": {"name": "北四环北岸红顶6层住宅6", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    "w344715060": {"name": "北四环北岸二排红顶住宅1", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    "w344715114": {"name": "北四环北岸二排红顶住宅2", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    "w344715117": {"name": "北四环北岸二排红顶住宅3", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    "w344715168": {"name": "北四环北岸二排红顶住宅4", "height_m": 19.2, "levels": 6, "tier": "corridor", "style": "red_hipped_6f"},
    # Zhichun Rd, CAS & Dayuncun Corridor Towers
    "w194581068": {"name": "希格玛大厦", "height_m": 58.0, "levels": 14, "tier": "corridor", "style": "cbd_glass_silver"},
    "w142240552": {"name": "领航科技大厦", "height_m": 54.0, "levels": 13, "tier": "corridor", "style": "office_stone_glass"},
    "w142242141": {"name": "博创大厦", "height_m": 44.0, "levels": 11, "tier": "corridor", "style": "office_stone_glass"},
    "w1066691713": {"name": "知春路16号院南黄墙楼", "height_m": 25.5, "levels": 8, "tier": "corridor", "style": "res_warm_beige"},
    "w447888756": {"name": "知春路南侧11层住宅东楼", "height_m": 34.0, "levels": 11, "tier": "corridor", "style": "res_warm_beige"},
    "w193059291": {"name": "厦门商务会馆", "height_m": 26.0, "levels": 7, "tier": "corridor", "style": "office_stone_glass"},
    "w582736779": {"name": "融科资讯中心B座", "height_m": 78.0, "levels": 19, "tier": "corridor", "style": "cbd_glass_silver"},
    "r10952564": {"name": "智能化大厦", "height_m": 70.0, "levels": 17, "tier": "corridor", "style": "cbd_glass_dark"},
    "w421202278": {"name": "银谷大厦", "height_m": 88.0, "levels": 22, "tier": "corridor", "style": "cbd_glass_silver"},
    # Chengfu Rd, TusPark & Wudaokou Named Towers
    "w33457774": {"name": "搜狐网络大厦", "height_m": 76.0, "levels": 18, "tier": "corridor", "style": "cbd_glass_dark"},
    "w105276039": {"name": "威盛大厦", "height_m": 58.0, "levels": 14, "tier": "corridor", "style": "office_stone_glass"},
    "w162966746": {"name": "文津国际酒店", "height_m": 68.0, "levels": 18, "tier": "corridor", "style": "res_terracotta_pink"},
    "w84733862": {"name": "清华科技园科建大厦", "height_m": 62.0, "levels": 15, "tier": "corridor", "style": "cbd_glass_silver"},
    "w158134860": {"name": "清华科技园立业大厦", "height_m": 64.0, "levels": 15, "tier": "corridor", "style": "cbd_glass_silver"},
    "w916931917": {"name": "智源大厦", "height_m": 46.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_dark"},
    "w339161809": {"name": "东源大厦", "height_m": 38.0, "levels": 9, "tier": "corridor", "style": "office_stone_glass"},
    "w1004693608": {"name": "五道口东商业广场", "height_m": 28.0, "levels": 6, "tier": "corridor", "style": "mall_warm_stone"},
    "w658100022": {"name": "大唐电信总部", "height_m": 52.0, "levels": 13, "tier": "corridor", "style": "cbd_glass_silver"},
}


def rect_poly(cx: float, cy: float, w: float, d: float, angle_deg: float = 0.0) -> s.Polygon:
    b = s.box(cx - w * 0.5, cy - d * 0.5, cx + w * 0.5, cy + d * 0.5)
    return shp_rotate(b, angle_deg, origin=(cx, cy)) if abs(angle_deg) > 1e-4 else b


def synthesize_missing_zgc_buildings() -> List[Dict[str, Any]]:
    """Synthesize streetview-verified commercial/residential masses missing from OSM."""
    synth: List[Dict[str, Any]] = []

    def add(sid: str, name: str, poly: s.Polygon, h: float, lv: int, style: str, tier: str = "corridor") -> None:
        synth.append(
            {
                "id": sid,
                "name": name,
                "poly": poly,
                "height_m": float(h),
                "levels": int(lv),
                "style": style,
                "tier": tier,
                "hero_kind": "",
                "synthetic": True,
            }
        )

    # 1. Danleng St North-East Stepped 6-8F Cream-Yellow Residential Slabs (`ZGC_03_axis` & `A01-DL-R` left-center skyline!)
    for idx, (cx, cy, lv) in enumerate(((-12548.0, 7472.0, 6), (-12533.0, 7476.0, 7), (-12518.0, 7480.0, 8))):
        add(f"syn_dl_step_res_{idx}", f"海淀黄庄北里{idx+1}号楼", rect_poly(cx, cy, 14.2, 13.0, 3.8), lv * 3.05, lv, "res_warm_beige")

    # 2. Danleng St x Zhongguancun Ave East T-Junction 14F Cream & Brown Residential Tower (`ZGC_03_axis` vanishing point!)
    add("syn_dl_east_tower", "黄庄路口东14层塔楼", rect_poly(-12428.0, 7446.0, 22.0, 24.0, 2.0), 46.0, 14, "res_warm_beige")

    # 3. Zhongguancun Ave West Side between Haidian N. 1st St & Bridge No. 1 (`A01-K1` & `B01-K2` urban edge infill)
    add("syn_zgc_ne_retail", "中关村大街东侧商业配楼", rect_poly(-12418.0, 7872.0, 32.0, 26.0, 2.0), 38.0, 10, "office_stone_glass")

    # 4. Zhichun Rd East Underpass South High-Rise Twin Glass Towers (`A02-F` upper-left skyline!)
    add("syn_zc_east_tw1", "知春路东口南双子写字楼A", rect_poly(-10424.0, 7112.0, 32.0, 26.0, 0.0), 68.0, 17, "cbd_glass_silver")
    add("syn_zc_east_tw2", "知春路东口南双子写字楼B", rect_poly(-10386.0, 7114.0, 30.0, 26.0, 0.0), 62.0, 15, "cbd_glass_silver")
    # Dayuncun Twin High-Rise Towers north-east of Zhichunlu Station (`BEV_04` & `A02-R` distant skyline!)
    add("syn_dayuncun_tw1", "大运村国际公寓南塔", rect_poly(-10415.0, 7315.0, 34.0, 28.0, 0.0), 82.0, 22, "cbd_glass_silver")
    add("syn_dayuncun_tw2", "大运村国际公寓北塔", rect_poly(-10370.0, 7322.0, 34.0, 28.0, 0.0), 86.0, 23, "cbd_glass_dark")

    # 5. Wudaokou SW Frontage 14F Pink-Terracotta Residential & China Mobile 5G Retail Podium (`A05-R` right foreground!)
    add("syn_wdk_sw_apt1", "华清嘉园临街14层商住楼东栋", rect_poly(-10766.0, 8968.5, 42.0, 18.0, 1.4), 45.0, 14, "res_terracotta_pink")
    add("syn_wdk_sw_apt2", "华清嘉园临街14层商住楼西栋", rect_poly(-10820.0, 8966.5, 44.0, 18.0, 1.4), 45.0, 14, "res_terracotta_pink")
    # Wudaokou SE post-bridge frontage (`WDK_01_axis` far-right 13F twin pale residential towers!)
    add("syn_wdk_se_res1", "东升园高层住宅1号楼", rect_poly(-10635.0, 8916.0, 22.0, 22.0, 0.0), 44.0, 14, "res_warm_beige")
    add("syn_wdk_se_res2", "东升园高层住宅2号楼", rect_poly(-10606.0, 8964.0, 36.0, 20.0, 1.4), 22.0, 5, "mall_warm_stone")

    return synth


def infer_osm_building_spec(osm_id: str, sub: str, tags: Dict[str, Any], poly: s.Polygon, rng: Random) -> Dict[str, Any]:
    if osm_id in EXACT_OSM_SPECS:
        spec = dict(EXACT_OSM_SPECS[osm_id])
        spec.setdefault("tier", "corridor")
        spec.setdefault("hero_kind", "")
        return spec

    nm = (tags.get("name") or tags.get("name:zh") or "").strip()
    cx, cy = poly.centroid.x, poly.centroid.y
    area = poly.area

    def _f(v: Any) -> float:
        if v is None:
            return 0.0
        txt = "".join(ch for ch in str(v) if (ch.isdigit() or ch == "."))
        try:
            return float(txt) if txt else 0.0
        except ValueError:
            return 0.0

    raw_h = _f(tags.get("height"))
    raw_lv = _f(tags.get("building:levels"))

    # North 4th Ring north-bank 6F red-hipped-roof residential slabs (`E in [-13100..-12520], N in [8198..8285]`)
    if -13100.0 <= cx <= -12530.0 and 8196.0 <= cy <= 8285.0 and area >= 220.0 and area <= 1400.0 and "大厦" not in nm:
        return {
            "name": nm or "北四环北侧红顶住宅楼",
            "height_m": 19.2,
            "levels": 6,
            "tier": "corridor",
            "hero_kind": "",
            "style": "red_hipped_6f",
        }

    # Check proximity to main tech/commercial corridors
    near_corridor = (
        (-13080.0 <= cx <= -12300.0 and 7250.0 <= cy <= 8290.0)   # ZGC Ave / Danleng / West Zone / N 4th Ring
        or (7040.0 <= cy <= 7360.0)                               # Zhichun Rd Corridor
        or (-11600.0 <= cx <= -10450.0 and 8840.0 <= cy <= 9220.0) # Chengfu Rd / TusPark / Wudaokou
    )

    if sub in ("university", "school", "kindergarten", "college") or any(
        k in nm for k in ("大学", "学院", "教学", "理科", "文史", "图书馆", "实验", "附中", "附小", "幼儿园", "研究所", "研究院")
    ):
        style = "school_cream" if (int(osm_id[1:] or "0") % 3 != 0) else "office_stone_glass"
        h = raw_h or (raw_lv * 3.9 if raw_lv >= 2 else (24.0 if area > 1200.0 else 17.5))
    elif sub in ("retail", "mall", "commercial") and area >= 1500.0 and raw_lv in (0.0, 2.0, 3.0, 4.0, 5.0, 6.0) and "大厦" not in nm:
        style = "mall_warm_stone"
        h = raw_h or (raw_lv * 4.6 if raw_lv >= 2 else 23.5)
    elif any(k in nm for k in ("大厦", "中心", "国际", "金融", "广场", "SOHO", "科技", "数码", "软件", "总部", "酒店", "宾馆", "银行")) or (
        near_corridor and area >= 850.0 and sub not in ("apartments", "residential", "dormitory", "bungalow")
    ):
        styles = ("cbd_glass_silver", "cbd_glass_dark", "office_stone_glass")
        style = styles[int(osm_id[1:] or "0") % len(styles)]
        if raw_h >= 6.0:
            h = raw_h
        elif raw_lv >= 3:
            h = raw_lv * 4.0
        elif near_corridor and area >= 1600.0:
            h = rng.uniform(56.0, 88.0)
        elif near_corridor:
            h = rng.uniform(38.0, 64.0)
        else:
            h = rng.uniform(32.0, 56.0)
    else:
        palette_choices = ("res_warm_beige", "res_terracotta_pink", "res_donghuwan_brown")
        style = palette_choices[int(osm_id[1:] or "0") % len(palette_choices)]
        if raw_h >= 4.0:
            h = raw_h
        elif raw_lv >= 2:
            h = raw_lv * 3.08
        elif sub == "bungalow" or area < 150.0:
            h = rng.uniform(5.5, 9.5)
        elif area < 650.0:
            h = rng.uniform(18.0, 22.5)  # typical 6-story Beijing walkup in Haidian/CAS communities!
        else:
            h = rng.uniform(32.0, 56.0)

    lv = max(1, int(round(h / (3.95 if "cbd" in style or "office" in style else 3.1))))
    tier = "corridor" if (h >= 36.0 or (near_corridor and area >= 360.0)) else "fabric"
    return {
        "name": nm,
        "height_m": round(float(h), 1),
        "levels": lv,
        "tier": tier,
        "hero_kind": "",
        "style": style,
    }


def render_bev_master_plan_png(
    out_png: Path,
    roads: Sequence[Dict[str, Any]],
    buildings: Sequence[Dict[str, Any]],
    hero_footprints: Sequence[Tuple[str, List[Tuple[float, float]]]],
) -> None:
    """Render 1920x1080 2D GIS + 54 Panoid BEV Master Map for visual audit & HTML workbench."""
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (16, 22, 29))
    dr = ImageDraw.Draw(img)

    try:
        font_hd = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    except Exception:
        font_hd = font_sm = ImageFont.load_default()

    vx0, vy0, vx1, vy1 = -13450.0, 6800.0, -8700.0, 11300.0
    pad_px = 46.0
    sc = min((W - 2 * pad_px) / (vx1 - vx0), (H - 2 * pad_px) / (vy1 - vy0))
    ox = 0.5 * W - 0.5 * (vx0 + vx1) * sc
    oy = 0.5 * H + 0.5 * (vy0 + vy1) * sc

    def w2p(x: float, y: float) -> Tuple[float, float]:
        return (ox + x * sc, oy - y * sc)

    # 500m coordinate grid
    for gx in range(-13500, -9500, 500):
        dr.line([w2p(gx, vy0), w2p(gx, vy1)], fill=(29, 39, 50), width=1)
        dr.text((w2p(gx, vy0)[0] + 4, H - 24), f"E={gx}m", fill=(86, 108, 130), font=font_sm)
    for gy in range(7000, 9500, 500):
        dr.line([w2p(vx0, gy), w2p(vx1, gy)], fill=(29, 39, 50), width=1)
        dr.text((12, w2p(vx0, gy)[1] - 16), f"N={gy}m", fill=(86, 108, 130), font=font_sm)

    # Campus green parks (PKU South Campus, Zhongguancun West Central Green, CAS Green Mall, TusPark Plaza, BJFU & CUMTB Campuses)
    for pk_box in (
        (-13100, 8420, -12550, 9260),
        (-12930, 7590, -12720, 7830),
        (-11950, 7520, -11450, 7950),
        (-11310, 8995, -11200, 9145),
        (-9845, 9910, -9420, 10580),
        (-9680, 9320, -9415, 9845),
    ):
        a = w2p(pk_box[0], pk_box[3])
        b = w2p(pk_box[2], pk_box[1])
        dr.rectangle([a, b], fill=(28, 60, 44))

    # Roads
    for r in roads:
        w_px = max(1, int(round(r["half_width_m"] * 2.0 * sc)))
        col = (78, 90, 106) if r["subtype"] in ("motorway", "trunk", "primary", "secondary") else (48, 56, 68)
        for part in s.get_parts(r["geom"]):
            if part.geom_type == "LineString" and len(part.coords) >= 2:
                dr.line([w2p(x, y) for x, y in part.coords], fill=col, width=w_px)

    # Line 13 Metro Viaduct golden-amber corridor trace
    l13_pts = [w2p(x, y) for x, y in [(-10465, 6850), (-10482, 7165), (-10530, 7650), (-10605, 8350), (-10661, 9001), (-10680, 9300)]]
    dr.line(l13_pts, fill=(230, 174, 42), width=4)

    # Urban & Corridor buildings
    for b in buildings:
        col = (214, 174, 86) if b["tier"] == "hero" else ((94, 134, 174) if b["tier"] == "corridor" else (62, 76, 92))
        outline = (245, 212, 128) if b["tier"] == "hero" else (118, 152, 186)
        for part in s.get_parts(b["poly"]):
            if part.geom_type == "Polygon":
                pts = [w2p(x, y) for x, y in list(part.exterior.coords)]
                if len(pts) >= 3:
                    dr.polygon(pts, fill=col, outline=outline)

    # Highlighted Tier-1 Hero Landmark Footprints
    for hname, hring in hero_footprints:
        pts = [w2p(x, y) for x, y in hring]
        if len(pts) >= 3:
            dr.polygon(pts, fill=(228, 148, 52), outline=(255, 232, 166))
        cx_h = sum(p[0] for p in pts) / len(pts)
        cy_h = sum(p[1] for p in pts) / len(pts)
        dr.text((cx_h - 32, cy_h - 8), hname, fill=(255, 248, 220), font=font_sm)

    # Overlay calibrated panoid stations from `panoid_truth.json`
    pt_file = OUT_ROOT / "panoid_truth.json"
    if pt_file.is_file():
        recs = json.loads(pt_file.read_text(encoding="utf-8"))["records"]
        for sid, r in recs.items():
            ex, ey = float(r["enu_m"][0]), float(r["enu_m"][1])
            if not (vx0 <= ex <= vx1 and vy0 <= ey <= vy1):
                continue
            px, py = w2p(ex, ey)
            hdg = math.radians(float(r["heading_deg"]))
            qx, qy = w2p(ex + 78.0 * math.sin(hdg), ey + 78.0 * math.cos(hdg))
            c_dot = (255, 84, 112) if r.get("is_holdout") else (62, 238, 180)
            dr.line([(px, py), (qx, qy)], fill=c_dot, width=2)
            dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=c_dot, outline=(12, 16, 22))
            if r.get("is_holdout") or sid.endswith(("_axis", "-F")):
                dr.text((px + 6, py - 9), sid, fill=c_dot, font=font_sm)

    dr.rectangle([(18, 14), (1040, 74)], fill=(14, 20, 28), outline=(72, 108, 144))
    dr.text((30, 22), "ZHONGGUANCUN + XUEYUAN-XUEQING UNIFIED BEV MASTER PLAN (rev_02_polish · OSM GIS + 54 CALIBRATED PANOIDS)", fill=(238, 245, 252), font=font_hd)
    dr.text((30, 47), "Gold = Tier-1 Bespoke Landmarks (鼎好主塔/理想国际/启迪四塔/五道口站/林大学研大厦/矿大东门/圣熙8号) | Green = Calibrated Panoids | Red = Blind Holdouts", fill=(168, 196, 220), font=font_sm)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def compile_zgc_master_plan(
    out_rev_dir: Path | None = None,
    extra_plan: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    rev_dir = out_rev_dir if out_rev_dir is not None else REV_DIR
    rev_dir.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = MASTER_BOUNDS
    margin = 54.0
    rng = Random("Zhongguancun-BEV-Master-2026")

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

    # Explicitly exclude co-loaded `xueyuan-xueqing-master` bounds `[-9850, 8950, -8750, 11250]` for 100% zero-overlap co-loading
    clip_box = s.box(x0 - margin, y0 - margin, x1 + margin, y1 + margin).difference(
        s.box(-9850.0, 8950.0, -8700.0, 11300.0)
    )
    roads: List[Dict[str, Any]] = []
    road_buffers = []
    osm_buildings: List[Dict[str, Any]] = []
    osm_polys_for_clash = []

    # Bespoke hero keepout zones where synthesized/legacy footprints should not collide with bespoke landmarks
    bespoke_keepouts = s.union_all([
        s.box(-10718.0, 8912.0, -10675.0, 8984.0),  # U-CENTER (`优盛大厦`) missing in OSM, built in landmarks_zgc.py
        s.box(-10676.0, 8932.0, -10646.0, 9076.0),  # Wudaokou Line 13 Station
        s.box(-10496.0, 7108.0, -10444.0, 7260.0),  # Zhichunlu Line 13 Station & Parallel Rail Bridge
        s.box(-11442.0, 8992.0, -11195.0, 9075.0),  # TusPark Front Towers, Plinth, VIA/Innovation & Sohu Towers
        s.box(-12738.0, 7876.0, -12695.0, 7936.0),  # Haidian Ave West 5°LAB Commercial Wing (`ZGC_02_facade` left)
        s.box(-13108.0, 8045.0, -13072.0, 8095.0),  # Ideal Plaza West 11F Office Neighbor (`ZGC_01_facade` right)
    ])

    for kind, sub, osm_id, ts, blob in rows:
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        tags = json.loads(ts)
        if kind == "road" and tags.get("tunnel") != "yes":
            hw = ROAD_HALF_WIDTH.get(sub, 4.5)
            inter = g.intersection(clip_box)
            if inter.is_empty:
                continue
            roads.append(
                {
                    "osm": osm_id,
                    "subtype": sub,
                    "name": tags.get("name") or tags.get("name:zh") or "",
                    "half_width_m": hw,
                    "bridge": tags.get("bridge") == "yes",
                    "geom": inter,
                }
            )
            if tags.get("bridge") != "yes":
                road_buffers.append(inter.buffer(hw + 1.0, cap_style=2, join_style=2))
        elif kind == "building":
            if osm_id in HERO_SKIP_OSM_IDS:
                continue
            poly = g.intersection(clip_box)
            if poly.is_empty or poly.area < 24.0:
                continue
            if bespoke_keepouts.intersects(poly.centroid):
                continue
            # Skip oversized low-rise placeholder `w1433566295` across Chengfu Rd opposite TusPark if blocking road
            spec = infer_osm_building_spec(osm_id, sub, tags, poly, rng)
            osm_buildings.append(
                {
                    "id": osm_id,
                    "osm": osm_id,
                    "subtype": sub,
                    "poly": poly,
                    "synthetic": False,
                    **spec,
                }
            )
            osm_polys_for_clash.append(poly.buffer(1.0))

    road_keepout = s.union_all(road_buffers) if road_buffers else s.Polygon()
    existing_keepout = (s.union_all(osm_polys_for_clash) if osm_polys_for_clash else s.Polygon()).union(bespoke_keepouts)

    synth_kept: List[Dict[str, Any]] = []
    for sb in synthesize_missing_zgc_buildings():
        cleaned = sb["poly"].intersection(clip_box).difference(road_keepout).difference(existing_keepout)
        if cleaned.is_empty or cleaned.area < 48.0:
            continue
        parts = [pt for pt in s.get_parts(cleaned) if pt.geom_type == "Polygon" and pt.area >= 48.0]
        if not parts:
            continue
        best_poly = max(parts, key=lambda g: g.area)
        sb_out = dict(sb)
        sb_out["poly"] = best_poly
        sb_out["osm"] = None
        sb_out["subtype"] = "synthesized"
        synth_kept.append(sb_out)
        existing_keepout = existing_keepout.union(best_poly.buffer(1.0))

    all_buildings = osm_buildings + synth_kept

    hero_boxes = [
        ("天桥 & 海龙/科贸", [(-12602, 7895), (-12330, 7895), (-12330, 8014), (-12602, 8014)]),
        ("鼎好大厦20F主塔 & DH3弧裙", [(-12689, 7881), (-12611, 7881), (-12611, 8120), (-12689, 8120)]),
        ("中关村e世界 & 中钢", [(-12798, 7692), (-12521, 7692), (-12521, 7835), (-12798, 7835)]),
        ("领展欧美汇 & 新中关", [(-12748, 7350), (-12493, 7350), (-12493, 7572), (-12748, 7572)]),
        ("理想国际横条幕墙 & 辉煌", [(-13063, 8047), (-12824, 8047), (-12824, 8112), (-13063, 8112)]),
        ("中关村一号桥四向天桥", [(-12540, 8140), (-12464, 8140), (-12464, 8212), (-12540, 8212)]),
        ("13号线知春路黄钢梁站", [(-10496, 7110), (-10445, 7110), (-10445, 7258), (-10496, 7258)]),
        ("知春路剥落白瓷老楼群", [(-10860, 7094), (-10701, 7094), (-10701, 7144), (-10860, 7144)]),
        ("清华科技园启迪四塔 & 创新搜狐", [(-11438, 8995), (-11200, 8995), (-11200, 9140), (-11438, 9140)]),
        ("五道口波浪高架站 & 华联/优盛", [(-10718, 8832), (-10502, 8832), (-10502, 9088), (-10718, 9088)]),
    ]
    map_roads = list(roads) + (list(extra_plan.get("roads", [])) if extra_plan else [])
    map_bldgs = list(all_buildings) + (list(extra_plan.get("buildings", [])) if extra_plan else [])
    map_heroes = list(hero_boxes) + (list(extra_plan.get("hero_boxes", [])) if extra_plan else [])
    render_bev_master_plan_png(rev_dir / "bev_master_plan.png", map_roads, map_bldgs, map_heroes)

    meta = {
        "bounds_xy_m": MASTER_BOUNDS,
        "counts": {
            "roads": len(roads),
            "osm_buildings": len(osm_buildings),
            "synthesized_buildings": len(synth_kept),
            "total_plan_buildings": len(all_buildings),
            "hero_complexes": len(hero_boxes),
        },
    }
    (rev_dir / "master_plan_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"meta": meta, "roads": roads, "buildings": all_buildings, "clip_box": clip_box}


if __name__ == "__main__":
    res = compile_zgc_master_plan()
    print("[ZGC BEV PLAN OK]", json.dumps(res["meta"], ensure_ascii=False))
