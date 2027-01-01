"""Layer 1 of Beijing Olympic Green & North Central Axis (`BeijingOlympic`) 5-Layer Reconstruction:
Unified `4.13 x 3.25 km` Olympic Green, Anli BRT & Datun/Beiyuan Line 5 BEV Master Plan
(`E in [-6980..-2850], N in [7900..11150]` + North 5th Ring Corridor Strip
`E in [-7850..-4450], N in [12020..12480]`, Guomao ENU `origin_wgs84 = [39.9105, 116.4565]`).

1. Queries `outputs/beijing_city/source.sqlite` across `clip_box` while maintaining strictly ZERO
   geometric overlap (`E >= -6980.0 > -7000.0` in `N in [7900..11150]`) with co-loaded peripheral
   parcels `g6-beishatan` (`[-8000..-7000, 9000..10000]`) and `g6-east` (`[-8000..-7000, 10000..11000]`).
2. Strictly filters out all underground OSM features (`location == "underground"`, `layer < 0`,
   `tunnel == "yes"`) so underground metro boxes (Line 15 Datunludong / Anlilu / Line 8) never
   extrude onto roadways.
3. Assigns exact physical heights, floor counts, and architectural styles (`EXACT_OSM_SPECS`),
   skips `HERO_SKIP_OSM_IDS` handled 1:1 by `landmarks_olympic.py`, synthesizes streetview-verified
   skyline/corridor infill buildings, and renders `outputs/olympic_polish/bev_master_plan.png` (`1920x1080`).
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
from shapely.geometry import Point

REPO_ROOT = Path(__file__).resolve().parents[3]
OSM_SQLITE = REPO_ROOT / "outputs" / "beijing_city" / "source.sqlite"
OUT_ROOT = REPO_ROOT / "outputs" / "olympic_polish"
REV_SUBDIR = "rev_02_polish"
REV_DIR = OUT_ROOT / REV_SUBDIR

# Primary Unified 4.13 x 3.25 km Olympic & North Axis Bounds (strictly E >= -6980.0 for zero G6 overlap!)
MASTER_BOUNDS = [-6980.0, 7900.0, -2850.0, 11150.0]
# North 5th Ring Highway Corridor Strip covering `N5R_01_barrier` (-7532, 12211) & `N5R_01_axis` (-4789, 12266)
N5R_CORRIDOR_BOUNDS = [-7850.0, 12020.0, -4450.0, 12480.0]
# Unified Co-Loaded G6 Jingzang Expressway & Beishatan Overpass Master Parcel (`1.77 x 1.90 km`)
G6_MASTER_BOUNDS = [-8750.0, 8950.0, -6980.0, 10850.0]

ROAD_HALF_WIDTH = {
    "motorway": 15.5,
    "motorway_link": 6.0,
    "trunk": 14.0,
    "trunk_link": 5.8,
    "primary": 13.0,
    "primary_link": 5.5,
    "secondary": 10.0,
    "secondary_link": 5.0,
    "tertiary": 7.6,
    "tertiary_link": 4.5,
    "residential": 5.0,
    "living_street": 3.8,
    "unclassified": 5.2,
    "service": 3.6,
}

# Tier-1 Hero OSM IDs skipped from generic extrusion because `landmarks_olympic.py` authors bespoke 1:1 3D models
HERO_SKIP_OSM_IDS = {
    # 1. National Stadium Bird's Nest, Olympic Museum & East Ring Plaza / BICC / Wuzhou Hotel (`OLY_01_facade`, `B05-NC-F/R`)
    "r563404", "w1127819777", "w25478207", "w78061348",
    # 2. National Aquatics Center Water Cube, Digital Beijing & National Indoor Stadium (`OLY_03_WaterCube`, `B04-SL-R`, `OLY_02_axis`)
    "w29201257", "w207890264", "w55883993",
    # 3. Pangu 7-Star Plaza 5-Tower Dragon Complex & 66-Column White Granite Colonnade (`OLY_02_axis/facade`, `B04-F/R`)
    "w207443748",
    # 4. Linglong Tower, National Convention Center, Chinese Archaeological Museum & 246.8m Olympic Tower (`OLY_01_axis`, `B05-F/R`)
    "w161460527", "w610100864", "w55884004", "w1456985397", "w610079824", "w962658730",
    # 5. Anli Rd Huizhong Beili Podium/Towers, Anli Garden & Park Plaza / Marco Polo Complex (`YYC_01_axis/facade`, `B06-F/R/D/AL-F`)
    "w159696011", "w281473660", "w1461636569", "w1461636570", "w1461636571", "w1461636572",
    "w274469181", "w262338192", "w1027279344",
    # 6. Datunludong Line 5/15 Elevated Station, Transfer Skybridge, Sinopec & QM Commercial Box (`YYC_02_axis/facade`, `B07-F/R/D`)
    "w121231323", "w330888079", "w1071157758", "w169620648", "w262339163",
    # 7. Beiyuan Rd Sunshine Express Bay-Window High-Rises & Brick Clinic/Gym Corner Pavilion (`TYG_01_axis/facade`, `B08-F/R/D`)
    "w1349900650", "w1349900649", "w1350848849", "w1349900651", "w1349900652",
}

# Exact physical heights, floor counts & architectural styles for named Olympic, Yayuncun, Datun & Beiyuan buildings
EXACT_OSM_SPECS: Dict[str, Dict[str, Any]] = {
    "w182109582": {"name": "北辰世纪中心A座", "height_m": 68.0, "levels": 17, "tier": "corridor", "style": "cbd_glass_silver"},
    "w182108254": {"name": "北辰世纪中心B座", "height_m": 64.0, "levels": 16, "tier": "corridor", "style": "cbd_glass_silver"},
    "w282493329": {"name": "北辰洲际酒店", "height_m": 65.0, "levels": 16, "tier": "corridor", "style": "cbd_glass_dark"},
    "w1456985396": {"name": "北辰洲际配楼", "height_m": 42.0, "levels": 10, "tier": "corridor", "style": "office_stone_glass"},
    "w237533976": {"name": "北辰汇宾大厦", "height_m": 74.0, "levels": 20, "tier": "corridor", "style": "office_stone_glass"},
    "w247178876": {"name": "北辰汇园酒店公寓", "height_m": 56.0, "levels": 16, "tier": "corridor", "style": "res_warm_beige"},
    "w250714889": {"name": "北辰时代大厦", "height_m": 78.0, "levels": 19, "tier": "corridor", "style": "cbd_glass_silver"},
    "w25478426": {"name": "北辰·新空间", "height_m": 62.0, "levels": 15, "tier": "corridor", "style": "cbd_glass_dark"},
    "w1488541412": {"name": "中航国际大厦", "height_m": 58.0, "levels": 14, "tier": "corridor", "style": "cbd_glass_silver"},
    "w734346954": {"name": "中国工艺美术馆", "height_m": 46.0, "levels": 8, "tier": "corridor", "style": "mall_warm_stone"},
    "w955695642": {"name": "中国科学技术馆", "height_m": 44.0, "levels": 8, "tier": "corridor", "style": "office_stone_glass"},
    "w1025533078": {"name": "北辰荟购物中心", "height_m": 26.0, "levels": 5, "tier": "corridor", "style": "mall_warm_stone"},
    "w1021568754": {"name": "太阳飘亮购物中心", "height_m": 28.0, "levels": 5, "tier": "corridor", "style": "mall_warm_stone"},
    "w262337678": {"name": "金泉时代广场", "height_m": 88.0, "levels": 22, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1222464274": {"name": "金泉广场商业中心", "height_m": 26.0, "levels": 5, "tier": "corridor", "style": "mall_warm_stone"},
    "w807665344": {"name": "DT51百货商场", "height_m": 32.0, "levels": 7, "tier": "corridor", "style": "mall_warm_stone"},
    "w440760768": {"name": "金利大厦", "height_m": 62.0, "levels": 15, "tier": "corridor", "style": "office_stone_glass"},
    "w175186699": {"name": "外国专家大厦", "height_m": 58.0, "levels": 15, "tier": "corridor", "style": "cbd_glass_dark"},
    "w238538639": {"name": "亚奥阳光大厦", "height_m": 44.0, "levels": 12, "tier": "corridor", "style": "office_stone_glass"},
    "w1461634053": {"name": "西奥中心", "height_m": 64.0, "levels": 16, "tier": "corridor", "style": "cbd_glass_silver"},
    "w25478214": {"name": "国奥体育馆", "height_m": 26.0, "levels": 4, "tier": "corridor", "style": "cbd_glass_silver"},
    "w441945413": {"name": "国家网球中心钻石球场", "height_m": 34.0, "levels": 6, "tier": "corridor", "style": "cbd_glass_silver"},
    "r17670564": {"name": "布拉德球场", "height_m": 16.0, "levels": 3, "tier": "corridor", "style": "office_stone_glass"},
    "w269758966": {"name": "奥林匹克森林公园会议中心", "height_m": 18.0, "levels": 4, "tier": "corridor", "style": "office_stone_glass"},
    "w274469180": {"name": "洛克时代中心", "height_m": 76.0, "levels": 20, "tier": "corridor", "style": "cbd_glass_dark"},
    "w279963330": {"name": "安立路东亚运村高层A", "height_m": 80.0, "levels": 25, "tier": "corridor", "style": "res_terracotta_pink"},
    "w279963319": {"name": "安立路东亚运村高层B", "height_m": 78.0, "levels": 25, "tier": "corridor", "style": "res_warm_beige"},
    "w279963331": {"name": "安立路东亚运村高层C", "height_m": 82.0, "levels": 26, "tier": "corridor", "style": "res_terracotta_pink"},
    "w279963317": {"name": "安立路东亚运村高层D", "height_m": 76.0, "levels": 24, "tier": "corridor", "style": "res_warm_beige"},
}


def is_underground_osm(tags: Dict[str, Any]) -> bool:
    """Strictly reject underground metro stations, basement malls, and road tunnels."""
    if tags.get("location") == "underground" or tags.get("tunnel") == "yes":
        return True
    layer_str = str(tags.get("layer", "")).strip()
    if layer_str.startswith("-"):
        return True
    return False


def rect_poly(cx: float, cy: float, w: float, d: float, angle_deg: float = 0.0) -> s.Polygon:
    b = s.box(cx - w * 0.5, cy - d * 0.5, cx + w * 0.5, cy + d * 0.5)
    return shp_rotate(b, angle_deg, origin=(cx, cy)) if abs(angle_deg) > 1e-4 else b


def synthesize_missing_olympic_buildings() -> List[Dict[str, Any]]:
    """Synthesize streetview-verified skyline & corridor commercial/residential masses missing from OSM."""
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

    # 1. North 5th Ring Yangshan Bridge NE High-Rise Apartment Skyline (`N5R_01_axis` upper-left horizon!)
    n5r_towers = [
        ("syn_n5r_apt1", "北苑家园望春园1号楼", -4725.0, 12362.0, 42.0, 18.0, 82.0, 26, "res_warm_beige"),
        ("syn_n5r_apt2", "北苑家园望春园2号楼", -4672.0, 12374.0, 38.0, 18.0, 86.0, 27, "res_warm_beige"),
        ("syn_n5r_apt3", "北苑家园望春园3号楼", -4618.0, 12358.0, 40.0, 18.0, 78.0, 25, "res_terracotta_pink"),
        ("syn_n5r_apt4", "北苑家园望春园4号楼", -4562.0, 12368.0, 42.0, 18.0, 80.0, 25, "res_warm_beige"),
        ("syn_n5r_apt5", "北苑家园望春园5号楼", -4505.0, 12352.0, 38.0, 18.0, 74.0, 23, "office_stone_glass"),
    ]
    for sid, nm, cx, cy, w, d, h, lv, st in n5r_towers:
        add(sid, nm, rect_poly(cx, cy, w, d, -2.0), h, lv, st)

    # 2. Anli Rd Continuous 18-28F Asian Games Village (`亚运村/阳光广场/飘亮购物中心/洛克时代`) Canyon!
    add("syn_anli_yg_mall", "飘亮购物中心商业裙房", rect_poly(-4752.0, 10346.0, 56.0, 96.0, 0.5), 21.5, 4, "mall_warm_stone")
    add("syn_anli_yg_tw1", "阳光广场A座", rect_poly(-4744.0, 10324.0, 34.0, 28.0, 0.5), 80.0, 25, "res_warm_beige")
    add("syn_anli_yg_tw2", "阳光广场B座", rect_poly(-4742.0, 10378.0, 36.0, 30.0, 0.5), 84.0, 26, "res_warm_beige")
    for idx, ny in enumerate((10428.0, 10474.0, 10522.0, 10572.0, 10624.0, 10676.0)):
        add(f"syn_anli_w_res_{idx}", f"慧忠北里北段高层{idx+1}", rect_poly(-4744.0, ny, 34.0, 28.0, 1.0), 80.0 - idx * 2.2, 25 - (idx // 2), "res_warm_beige")
        add(f"syn_anli_e_res_{idx}", f"安立路东侧亚运村高层{idx+1}", rect_poly(-4626.0, ny - 24.0, 36.0, 28.0, 1.0), 82.0 - idx * 2.0, 26 - (idx // 2), "res_terracotta_pink" if idx % 2 == 0 else "res_warm_beige")
    # SW Anli Rd x Datun Rd Stepped Dark-Glass Office High-Rises (`B06-F` & `B06-AL-F` center-right skyline!)
    add("syn_anli_sw_locke_n", "兰华国际大厦A座", rect_poly(-4746.0, 10046.0, 42.0, 36.0, 0.0), 82.0, 21, "cbd_glass_dark")
    add("syn_anli_sw_locke_s", "洛克时代中心北塔", rect_poly(-4748.0, 9982.0, 44.0, 38.0, 0.0), 76.0, 20, "cbd_glass_dark")
    add("syn_anli_se_off_s", "天创世缘南塔", rect_poly(-4628.0, 10025.0, 44.0, 38.0, 0.0), 72.0, 19, "cbd_glass_dark")

    # 3. Datun Rd East Post-Viaduct Office & High-Rise Vista (`YYC_02_axis` & `B07-R` under-viaduct skyline!)
    add("syn_datun_ne_off", "大屯路东口现代写字楼", rect_poly(-3778.0, 10164.0, 48.0, 32.0, 0.0), 22.5, 5, "office_stone_glass")
    add("syn_datun_far_tw", "大屯东远景高层住宅", rect_poly(-3675.0, 10134.0, 26.0, 26.0, 0.0), 58.0, 18, "res_warm_beige")
    add("syn_datun_se_grid", "大屯路东南角灰框写字楼", rect_poly(-3806.0, 10064.0, 42.0, 24.0, 0.0), 22.0, 5, "cbd_glass_dark")
    add("syn_datun_se_htl", "大屯路东南角商务酒店", rect_poly(-3804.0, 10028.0, 36.0, 28.0, 0.0), 46.0, 12, "office_stone_glass")

    # 4. Beiyuan Rd Sunshine Express Northern E-W 20F Horizon Tower (`TYG_01_axis` & `B08-R` north horizon!)
    add("syn_by_north_b4", "阳光新干线北端20层板楼", rect_poly(-3918.0, 9954.0, 34.0, 26.0, 0.0), 64.5, 20, "res_warm_beige")

    # 5. ENE Bird's Nest Backdrop Corporate Towers (`OLY_01_facade` right-hand horizon!)
    add("syn_bn_ene_tw1", "亚运村北辰东高层A", rect_poly(-5328.0, 9125.0, 44.0, 32.0, 0.0), 78.0, 20, "cbd_glass_silver")
    add("syn_bn_ene_tw2", "亚运村北辰东高层B", rect_poly(-5272.0, 9085.0, 42.0, 30.0, 0.0), 66.0, 17, "office_stone_glass")
    add("syn_bn_ene_tw3", "亚运村北辰东高层C", rect_poly(-5218.0, 9042.0, 46.0, 28.0, 0.0), 58.0, 15, "res_warm_beige")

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

    near_corridor = (
        (-6620.0 <= cx <= -4720.0 and 8420.0 <= cy <= 10400.0)  # Olympic Core, Beichen West/East & North 4th Ring
        or (-4920.0 <= cx <= -4480.0 and 9600.0 <= cy <= 11100.0)  # Anli Rd BRT Corridor
        or (-4250.0 <= cx <= -3550.0 and 9100.0 <= cy <= 10650.0)  # Datun Rd & Beiyuan Rd Line 5 Corridor
        or (cy >= 12000.0)  # North 5th Ring Strip
    )

    if sub in ("university", "school", "kindergarten", "college") or any(
        k in nm for k in ("大学", "学院", "学校", "小学", "中学", "教学", "研究所", "研究院", "天文台", "博物馆")
    ):
        style = "school_cream" if (int(osm_id[1:] or "0") % 3 != 0) else "office_stone_glass"
        h = raw_h if raw_h >= 5.0 else (raw_lv * 3.9 if raw_lv >= 2 else (24.0 if area > 1300.0 else 18.0))
    elif sub in ("retail", "mall", "commercial") and area >= 1600.0 and raw_lv in (0.0, 2.0, 3.0, 4.0, 5.0, 6.0) and "大厦" not in nm:
        style = "mall_warm_stone"
        h = raw_h if raw_h >= 6.0 else (raw_lv * 4.6 if raw_lv >= 2 else 24.0)
    elif sub == "stadium" or "体育" in nm or "球场" in nm:
        style = "cbd_glass_silver"
        h = raw_h if raw_h >= 8.0 else 26.0
    elif any(k in nm for k in ("大厦", "中心", "国际", "金融", "广场", "SOHO", "科技", "酒店", "宾馆", "银行", "写字楼")) or (
        near_corridor and area >= 900.0 and sub not in ("apartments", "residential", "dormitory", "bungalow", "house")
    ):
        styles = ("cbd_glass_silver", "cbd_glass_dark", "office_stone_glass")
        style = styles[int(osm_id[1:] or "0") % len(styles)]
        if raw_h >= 6.0:
            h = raw_h
        elif raw_lv >= 3:
            h = raw_lv * 4.0
        elif near_corridor and area >= 1800.0:
            h = rng.uniform(54.0, 86.0)
        elif near_corridor:
            h = rng.uniform(36.0, 62.0)
        else:
            h = rng.uniform(30.0, 52.0)
    else:
        palette_choices = ("res_warm_beige", "res_terracotta_pink", "res_donghuwan_brown")
        style = palette_choices[int(osm_id[1:] or "0") % len(palette_choices)]
        if raw_h >= 4.0:
            h = raw_h
        elif raw_lv >= 2:
            h = raw_lv * 3.08
        elif sub in ("bungalow", "house", "detached") or area < 150.0:
            h = rng.uniform(5.5, 9.5)
        elif area < 680.0:
            h = rng.uniform(18.5, 24.0)
        else:
            h = rng.uniform(38.0, 68.0)  # Yayuncun / Beiyuan high-rise residential slabs!

    lv = max(1, int(round(h / (3.95 if "cbd" in style or "office" in style else 3.1))))
    tier = "corridor" if (h >= 38.0 or (near_corridor and area >= 420.0)) else "fabric"
    return {
        "name": nm,
        "height_m": round(float(h), 1),
        "levels": lv,
        "tier": tier,
        "hero_kind": "",
        "style": style,
    }


def compute_bev_viewport_transform(W: int = 1920, H: int = 1080) -> Tuple[float, float, float, List[float]]:
    vx0, vy0, vx1, vy1 = -8820.0, 7820.0, -2780.0, 12560.0
    pad_px = 40.0
    sc = min((W - 2 * pad_px) / (vx1 - vx0), (H - 2 * pad_px) / (vy1 - vy0))
    ox = 0.5 * W - 0.5 * (vx0 + vx1) * sc
    oy = 0.5 * H + 0.5 * (vy0 + vy1) * sc
    # Exact full-image ENU corners for interactive HTML map pin overlay:
    x_left = (0.0 - ox) / sc
    x_right = (W - ox) / sc
    y_top = (oy - 0.0) / sc
    y_bot = (oy - H) / sc
    return sc, ox, oy, [round(x_left, 2), round(y_bot, 2), round(x_right, 2), round(y_top, 2)]


def render_bev_master_plan_png(
    out_png: Path,
    roads: Sequence[Dict[str, Any]],
    buildings: Sequence[Dict[str, Any]],
    hero_footprints: Sequence[Tuple[str, List[Tuple[float, float]]]],
) -> List[float]:
    """Render 1920x1080 2D GIS + 43 Panoid BEV Master Map for visual audit & HTML workbench."""
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (15, 22, 30))
    dr = ImageDraw.Draw(img)

    try:
        font_hd = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    except Exception:
        font_hd = font_sm = ImageFont.load_default()

    sc, ox, oy, img_bounds_enu = compute_bev_viewport_transform(W, H)
    vx0, vy0, vx1, vy1 = img_bounds_enu

    def w2p(x: float, y: float) -> Tuple[float, float]:
        return (ox + x * sc, oy - y * sc)

    # 1km / 500m coordinate grid
    for gx in range(-8500, -2500, 500):
        dr.line([w2p(gx, vy0), w2p(gx, vy1)], fill=(28, 39, 50), width=1)
        if gx % 1000 == 0:
            dr.text((w2p(gx, vy0)[0] + 4, H - 24), f"E={gx}m", fill=(90, 114, 138), font=font_sm)
    for gy in range(8000, 12600, 500):
        dr.line([w2p(vx0, gy), w2p(vx1, gy)], fill=(28, 39, 50), width=1)
        dr.text((12, w2p(vx0, gy)[1] - 16), f"N={gy}m", fill=(90, 114, 138), font=font_sm)

    # Olympic Forest Park, Central Axis Green Belt, CAU Campus & Dragon-Shaped Water System (`龙形水系`)
    for pk_box in (
        (-6900, 10550, -5050, 12460),  # Olympic Forest Park South & N5R Green Belt
        (-6220, 8620, -5340, 10550),   # Olympic Central Green & Venue Parkland
        (-3845, 9350, -3650, 9980),    # Beiyuan East Park Belt
        (-8740, 9450, -8280, 10550),   # China Agricultural University East Campus Green
    ):
        a = w2p(pk_box[0], pk_box[3])
        b = w2p(pk_box[2], pk_box[1])
        dr.rectangle([a, b], fill=(24, 56, 42))

    # Dragon-Shaped Water System (`龙形水系`) ribbon east of Bird's Nest & Central Axis
    for wb in (
        (-5510, 9160, -5390, 9545),
        (-5530, 9600, -5405, 10005),
        (-5580, 10060, -5415, 10680),
    ):
        dr.rectangle([w2p(wb[0], wb[3]), w2p(wb[2], wb[1])], fill=(26, 78, 108))

    # Unified G6 Beishatan Master Parcel boundary outline (`[-8750..-6980, 8950..10850]`)
    dr.rectangle([w2p(-8750, 10850), w2p(-6980, 8950)], outline=(82, 168, 214), width=2)
    dr.text(w2p(-8715, 10790), "g6-beishatan-master (1.77x1.90km)", fill=(128, 198, 236), font=font_sm)
    dr.text(w2p(-8715, 10685), "G6 Jingzang / Beishatan Bridge / MACALLINE / CAU", fill=(116, 172, 206), font=font_sm)

    # Master Bounds & N5R Corridor outlines
    dr.rectangle([w2p(-6980, 11150), w2p(-2850, 7900)], outline=(64, 152, 128), width=2)
    dr.rectangle([w2p(-7850, 12480), w2p(-4450, 12020)], outline=(64, 152, 128), width=2)

    # Roads
    for r in roads:
        w_px = max(1, int(round(r["half_width_m"] * 2.0 * sc)))
        col = (80, 94, 110) if r["subtype"] in ("motorway", "trunk", "primary", "secondary") else (48, 57, 69)
        for part in s.get_parts(r["geom"]):
            if part.geom_type == "LineString" and len(part.coords) >= 2:
                dr.line([w2p(x, y) for x, y in part.coords], fill=col, width=w_px)

    # Metro Line 5 Viaduct amber-cyan trace, Anli BRT slate-blue trace & G6 Jingzang Expressway green trace
    l5_pts = [w2p(x, y) for x, y in [(-3864, 7900), (-3863.7, 9850), (-3842.5, 10050), (-3842.5, 11150)]]
    dr.line(l5_pts, fill=(238, 182, 48), width=4)
    brt_pts = [w2p(x, y) for x, y in [(-4696, 8520), (-4686, 10220), (-4660, 11150)]]
    dr.line(brt_pts, fill=(56, 168, 236), width=3)
    g6_pts = [w2p(x, y) for x, y in [(-7332, 8950), (-7708.5, 9594.2), (-7958.3, 10021.4), (-8442, 10850)]]
    dr.line(g6_pts, fill=(64, 212, 146), width=4)

    # Urban & Corridor buildings
    for b in buildings:
        col = (214, 174, 86) if b["tier"] == "hero" else ((92, 134, 176) if b["tier"] == "corridor" else (60, 75, 92))
        outline = (245, 212, 128) if b["tier"] == "hero" else (114, 150, 186)
        for part in s.get_parts(b["poly"]):
            if part.geom_type == "Polygon":
                pts = [w2p(x, y) for x, y in list(part.exterior.coords)]
                if len(pts) >= 3:
                    dr.polygon(pts, fill=col, outline=outline)

    # Highlighted Tier-1 Hero Landmark Footprints
    for hname, hring in hero_footprints:
        pts = [w2p(x, y) for x, y in hring]
        if len(pts) >= 3:
            dr.polygon(pts, fill=(228, 146, 48), outline=(255, 234, 168))
        cx_h = sum(p[0] for p in pts) / len(pts)
        cy_h = sum(p[1] for p in pts) / len(pts)
        dr.text((cx_h - 34, cy_h - 8), hname, fill=(255, 248, 220), font=font_sm)

    # Overlay calibrated panoid stations from `panoid_truth.json` (red for Blind Holdouts!)
    pt_file = OUT_ROOT / "panoid_truth.json"
    if pt_file.is_file():
        recs = json.loads(pt_file.read_text(encoding="utf-8"))["records"]
        for sid, r in recs.items():
            ex, ey = float(r["enu_m"][0]), float(r["enu_m"][1])
            if not (vx0 <= ex <= vx1 and vy0 <= ey <= vy1):
                continue
            px, py = w2p(ex, ey)
            hdg = math.radians(float(r["heading_deg"]))
            qx, qy = w2p(ex + 115.0 * math.sin(hdg), ey + 115.0 * math.cos(hdg))
            c_dot = (255, 74, 104) if r.get("is_holdout") else (58, 238, 180)
            dr.line([(px, py), (qx, qy)], fill=c_dot, width=2)
            dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=c_dot, outline=(12, 16, 22))
            if r.get("is_holdout") or sid.endswith(("_axis", "WaterCube", "barrier", "-F")):
                dr.text((px + 6, py - 9), sid, fill=c_dot, font=font_sm)

    dr.rectangle([(18, 14), (1040, 76)], fill=(14, 20, 28), outline=(72, 110, 148))
    dr.text((30, 21), "BEIJING OLYMPIC GREEN & NORTH CENTRAL AXIS UNIFIED BEV MASTER PLAN (OSM GIS + 43 PANOIDS)", fill=(238, 245, 252), font=font_hd)
    dr.text((30, 47), "Gold = Tier-1 Landmarks (Bird's Nest / Water Cube / Pangu / Linglong / BRT / Line 5) | Green = Panoids | Red = Blind Holdouts (B06-AL-R / B02-BR-R)", fill=(168, 198, 222), font=font_sm)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return img_bounds_enu


def compile_olympic_master_plan(out_rev_dir: Path | None = None) -> Dict[str, Any]:
    rev_dir = out_rev_dir if out_rev_dir is not None else REV_DIR
    rev_dir.mkdir(parents=True, exist_ok=True)
    rng = Random("BeijingOlympic-BEV-Master-2026")

    # Exact union of primary 4.13x3.25km Olympic block (inset to E >= -6979.2 so +0.25m spandrel buffers stay >= -6980.0!) + N5R strip
    main_box = s.box(-6979.2, MASTER_BOUNDS[1] + 0.5, MASTER_BOUNDS[2] - 0.5, MASTER_BOUNDS[3] - 0.5)
    n5r_box = s.box(N5R_CORRIDOR_BOUNDS[0] + 0.5, N5R_CORRIDOR_BOUNDS[1] + 0.5, N5R_CORRIDOR_BOUNDS[2] - 0.5, N5R_CORRIDOR_BOUNDS[3] - 0.5)
    clip_box = s.union_all([main_box, n5r_box])
    q_bounds = clip_box.bounds  # (-7850, 7900, -2850, 12480)

    # Load all ground camera eyes to enforce universal 9m camera safety clearance
    cam_keepouts = []
    cam_file = OUT_ROOT / "cameras.json"
    if cam_file.is_file():
        cspec = json.loads(cam_file.read_text(encoding="utf-8"))
        for parcel in cspec.get("parcels", []):
            for v in parcel.get("views", []):
                eye = v.get("eye", [0, 0, 100])
                if float(eye[2]) < 25.0:
                    cam_keepouts.append(Point(float(eye[0]), float(eye[1])).buffer(9.5))

    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.osm, f.tags, f.geom
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (q_bounds[0], q_bounds[2], q_bounds[1], q_bounds[3]),
        ).fetchall()

    bespoke_keepouts = s.union_all(
        [
            s.box(-5830.0, 8705.0, -5490.0, 9162.0),   # Bird's Nest & SW Ice-Crack Forecourt (preserving N<=8705 Beichen/Stadium South Rd!)
            s.box(-4965.0, 8530.0, -4840.0, 8685.0),   # B05-NC East Ring Plaza & Gate H/GH Facade
            s.box(-6402.0, 8872.0, -6158.0, 9066.0),   # Water Cube 177x177m ETFE Box & East Gate Plaza
            s.box(-6542.0, 8575.0, -6460.0, 9104.0),   # Pangu 7-Star Plaza 5 Towers & Colonnade
            s.box(-6416.0, 9196.0, -6334.0, 9346.0),   # Digital Beijing 4 Stone Monoliths
            s.box(-6270.0, 9260.0, -6120.0, 9524.0),   # National Indoor Stadium
            s.box(-6292.0, 9572.0, -6080.0, 9990.0),   # China National Convention Center
            s.box(-6042.0, 8620.0, -5822.0, 9548.0),   # Olympic Central Axis Promenade & Linglong Tower
            s.box(-5568.0, 9604.0, -5354.0, 9740.0),   # Chinese Academy of History / Archaeological Museum
            s.box(-5892.0, 10632.0, -5828.0, 10696.0), # 246.8m Beijing Olympic Tower
            s.box(-4790.0, 10090.0, -4590.0, 10396.0), # Anli Rd BRT Corridor & Huizhong Beili / Park Plaza
            s.box(-3985.0, 10085.0, -3738.0, 10285.0), # Datunludong Station, Transfer Skybridge, Sinopec & QM
            s.box(-3968.0, 9655.0, -3842.0, 9982.0),   # Beiyuan Rd Line 5 Viaduct & Sunshine Express Frontage
            *cam_keepouts,
        ]
    )

    roads: List[Dict[str, Any]] = []
    road_buffers = []
    osm_buildings: List[Dict[str, Any]] = []
    osm_polys_for_clash = []
    skipped_underground = 0

    for kind, sub, osm_id, ts, blob in rows:
        tags = json.loads(ts)
        if is_underground_osm(tags):
            skipped_underground += 1
            continue
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        if kind == "road":
            hw = ROAD_HALF_WIDTH.get(sub, 4.5)
            inter = g.intersection(clip_box)
            if inter.is_empty:
                continue
            is_bridge = tags.get("bridge") == "yes" or str(tags.get("layer", "0")).strip() in ("1", "2", "3")
            roads.append(
                {
                    "osm": osm_id,
                    "subtype": sub,
                    "name": tags.get("name") or tags.get("name:zh") or "",
                    "half_width_m": hw,
                    "bridge": is_bridge,
                    "geom": inter,
                }
            )
            if not is_bridge:
                road_buffers.append(inter.buffer(hw + 1.0, cap_style=2, join_style=2))
        elif kind == "building":
            if osm_id in HERO_SKIP_OSM_IDS:
                continue
            poly = g.intersection(clip_box)
            if poly.is_empty or poly.area < 24.0:
                continue
            if bespoke_keepouts.intersects(poly.centroid) or bespoke_keepouts.intersects(poly.buffer(-2.0)):
                poly = poly.difference(bespoke_keepouts)
                if poly.is_empty or poly.area < 32.0:
                    continue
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
    for sb in synthesize_missing_olympic_buildings():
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
        ("国家体育场·鸟巢", [(-5805, 8819), (-5502, 8819), (-5502, 9150), (-5805, 9150)]),
        ("国家游泳中心·水立方", [(-6395, 8881), (-6218, 8881), (-6218, 9058), (-6395, 9058)]),
        ("盘古大观五连塔", [(-6534, 8581), (-6465, 8581), (-6465, 9098), (-6534, 9098)]),
        ("数字北京", [(-6411, 9202), (-6339, 9202), (-6339, 9340), (-6411, 9340)]),
        ("国家体育馆", [(-6265, 9266), (-6125, 9266), (-6125, 9518), (-6265, 9518)]),
        ("玲珑塔", [(-5900, 9462), (-5840, 9462), (-5840, 9518), (-5900, 9518)]),
        ("国家会议中心", [(-6285, 9578), (-6115, 9578), (-6115, 9984), (-6285, 9984)]),
        ("中国历史研究院", [(-5564, 9608), (-5358, 9608), (-5358, 9735), (-5564, 9735)]),
        ("奥林匹克塔", [(-5886, 10639), (-5834, 10639), (-5834, 10691), (-5886, 10691)]),
        ("安立路BRT与慧忠北里", [(-4780, 10110), (-4595, 10110), (-4595, 10390), (-4780, 10390)]),
        ("大屯路东5/15号线换乘站", [(-3925, 10100), (-3742, 10100), (-3742, 10280), (-3925, 10280)]),
        ("北苑路5号线高架与阳光新干线", [(-3955, 9665), (-3852, 9665), (-3852, 9965), (-3955, 9965)]),
        ("北五环林萃声屏障与仰山桥", [(-7580, 12255), (-4680, 12255), (-4680, 12325), (-7580, 12325)]),
        ("北沙滩桥与G6京藏高速", [(-7985, 9920), (-7910, 9920), (-7910, 10040), (-7985, 10040)]),
        ("红星美凯龙MACALLINE", [(-7918, 10002), (-7816, 10002), (-7816, 10162), (-7918, 10162)]),
        ("亚奥国际酒店", [(-7832, 9868), (-7772, 9868), (-7772, 9932), (-7832, 9932)]),
        ("中国农大东校区", [(-8680, 9980), (-8460, 9980), (-8460, 10460), (-8680, 10460)]),
    ]
    # Query G6 Master roads & buildings solely for full-corridor 2D GIS map rendering (kept separate from olympic-master 3D!)
    g6_map_roads: List[Dict[str, Any]] = []
    g6_map_bldgs: List[Dict[str, Any]] = []
    g6_box = s.box(*G6_MASTER_BOUNDS)
    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con_g6:
        g6_rows = con_g6.execute(
            """
            SELECT f.kind, f.subtype, f.tags, f.geom
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            """,
            (G6_MASTER_BOUNDS[0], G6_MASTER_BOUNDS[2], G6_MASTER_BOUNDS[1], G6_MASTER_BOUNDS[3]),
        ).fetchall()
    for gk, gsub, gts, gblob in g6_rows:
        gtags = json.loads(gts)
        if is_underground_osm(gtags):
            continue
        gg = s.from_wkb(gblob)
        if not gg.is_valid:
            gg = s.make_valid(gg)
        gi = gg.intersection(g6_box)
        if gi.is_empty:
            continue
        if gk == "road":
            g6_map_roads.append({"subtype": gsub, "half_width_m": ROAD_HALF_WIDTH.get(gsub, 4.5), "geom": gi})
        elif gk == "building" and gi.area >= 24.0:
            g6_map_bldgs.append({"tier": "corridor" if gi.area >= 450.0 else "fabric", "poly": gi})

    bev_img_bounds = render_bev_master_plan_png(
        rev_dir / "bev_master_plan.png",
        roads + g6_map_roads,
        all_buildings + g6_map_bldgs,
        hero_boxes,
    )

    meta = {
        "bounds_xy_m": MASTER_BOUNDS,
        "n5r_corridor_bounds_xy_m": N5R_CORRIDOR_BOUNDS,
        "bev_image_bounds_enu": bev_img_bounds,
        "counts": {
            "roads": len(roads),
            "osm_buildings": len(osm_buildings),
            "synthesized_buildings": len(synth_kept),
            "total_plan_buildings": len(all_buildings),
            "skipped_underground_features": skipped_underground,
            "hero_complexes": len(hero_boxes),
        },
    }
    (rev_dir / "master_plan_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"meta": meta, "roads": roads, "buildings": all_buildings, "clip_box": clip_box}


if __name__ == "__main__":
    res = compile_olympic_master_plan()
    print("[OLYMPIC BEV PLAN OK]", json.dumps(res["meta"], ensure_ascii=False))
