"""Layer 1 of Greater Shangdi — Qinghe HSR Tech Hub (`BeijingShangdi`) 5-Layer Reconstruction:
Unified `2.3 x 3.2 km` Shangdi Tech Park & Qinghe Rail Hub BEV Master Plan
(`E in [-14200..-11900], N in [12900..16100]`, Guomao ENU `origin_wgs84 = [39.9105, 116.4565]`).

1. Queries `outputs/beijing_city/source.sqlite` across `MASTER_BOUNDS` (+50m margin), unifying all 5
   Shangdi sub-districts (`shangdi-info`, `shangdi-five`, `shangdi-ten`, `shangdi-hub`, `shangdi`)
   into one seamless continuous urban domain with zero 1km tile seams.
2. Strictly filters out all underground features (`location == 'underground'`, `layer` starting with `'-'`,
   or `tunnel == 'yes'`) so underground metro boxes and underpass tunnels never extrude onto roadways.
3. Classifies & assigns calibrated physical heights, floor counts, and architectural styles (`EXACT_OSM_SPECS`)
   to named tech headquarters, R&D campuses, shopping centers, and residential slabs, while skipping
   `HERO_SKIP_OSM_IDS` handled as 1:1 bespoke architecture in `landmarks_shangdi.py`.
4. Synthesizes streetview-verified campus/commercial masses missing from OSM, clipped cleanly against
   OSM + surveyed road carriageways (`difference`).
5. Exports `outputs/shangdi_polish/rev_01_master/master_plan_meta.json` and renders
   `outputs/shangdi_polish/bev_master_plan.png` (`1920x1080`) with OSM roads, railways/G7 viaduct,
   buildings, hero footprints, and all 44 calibrated panoid markers (red for blind holdouts
   `H01-SJ-R` & `H06-SN-R`).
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
OUT_ROOT = REPO_ROOT / "outputs" / "shangdi_polish"
REV_SUBDIR = "rev_02_polish"
REV_DIR = OUT_ROOT / REV_SUBDIR

# Unified 2.3 x 3.2 km Greater Shangdi Master Bounds (Guomao ENU meters)
MASTER_BOUNDS = [-14200.0, 12900.0, -11900.0, 16100.0]

# Exact BEV PNG (1920x1080) viewport geometry — shared with `build_webpage.py` (`bev_bounds_enu`)
BEV_W = 1920
BEV_H = 1080
BEV_VY0 = 12820.0
BEV_VY1 = 16180.0
BEV_PAD_PX = 44.0
BEV_SCALE = (BEV_H - 2.0 * BEV_PAD_PX) / (BEV_VY1 - BEV_VY0)  # 992 / 3360 = 0.29523809523809524 px/m
BEV_CENTER_X = -13280.0
BEV_CENTER_Y = 0.5 * (BEV_VY0 + BEV_VY1)  # 14500.0
BEV_OX = 0.5 * BEV_W - BEV_CENTER_X * BEV_SCALE
BEV_OY = 0.5 * BEV_H + BEV_CENTER_Y * BEV_SCALE
BEV_BOUNDS_ENU = [
    round(-BEV_OX / BEV_SCALE, 2),
    round((BEV_OY - BEV_H) / BEV_SCALE, 2),
    round((BEV_W - BEV_OX) / BEV_SCALE, 2),
    round(BEV_OY / BEV_SCALE, 2),
]

ROAD_HALF_WIDTH = {
    "motorway": 13.5,
    "motorway_link": 5.6,
    "trunk": 13.0,
    "trunk_link": 5.4,
    "primary": 12.0,
    "primary_link": 5.0,
    "secondary": 9.2,
    "secondary_link": 4.6,
    "tertiary": 7.0,
    "tertiary_link": 4.2,
    "residential": 5.2,
    "living_street": 3.8,
    "unclassified": 5.0,
    "service": 3.5,
}

# Bespoke Tier-1 Hero OSM IDs skipped from generic extrusion because `landmarks_shangdi.py` builds 1:1 3D architecture
HERO_SKIP_OSM_IDS = {
    # Node 1: Information Rd South, Shichuang Mansion (`实创大厦`), Jinrong Kemao (`金融科贸大厦`), Chuangye Mansion (`创业大厦`)
    "w283044146", "w915791974", "w915791972", "w915791973", "w915293671", "w283044073",
    # Node 2: Shangdi 5th/4th/6th St, Gaoli 2000 (`高立二千`), Haohai (`昊海大厦`), Hongyuan Shouzhu (`弘源首著`), Advantech (`研华科技`), Zizhu (`自主创新西楼`)
    "w915293660", "w915293659", "w910718286", "w910718287", "w910718288", "w911133300",
    # Node 3: Shangdi 10th St Huihuang International Plaza (`辉煌国际广场` 1-5号楼 & 西翼) & Shuma Tech Plaza (`数码科技广场`)
    "w690228444", "w690228445", "w690228446", "w284596729", "w284596775", "w479198511", "w366766942",
    # Node 4: Beijing Qinghe HSR Station (`清河站`), North Qinghe Transit Hub (`清河交通枢纽`), West Square throat overlap
    "w684153440", "w817111080", "w283048442",
    # Node 5: Metro Line 13 Shangdi Station (`上地站`), Exit A & Police Kiosk
    "w72655983", "w462838713", "w534696730", "w1176866331",
}

# Exact heights, floor counts & architectural styles for named Shangdi-Qinghe tech headquarters & complexes
EXACT_OSM_SPECS: Dict[str, Dict[str, Any]] = {
    # Named Shangdi Tech Park Headquarters & R&D Towers
    "r3599636": {"name": "百度大厦", "height_m": 34.5, "levels": 8, "tier": "corridor", "style": "cbd_glass_silver"},
    "w27209718": {"name": "国际软件大厦", "height_m": 32.0, "levels": 8, "tier": "corridor", "style": "cbd_glass_silver"},
    "w27083829": {"name": "汉王大厦", "height_m": 30.0, "levels": 7, "tier": "corridor", "style": "office_stone_glass"},
    "w244645438": {"name": "东软大厦", "height_m": 22.0, "levels": 5, "tier": "corridor", "style": "cbd_glass_dark"},
    "r3850533": {"name": "华夏大厦", "height_m": 24.0, "levels": 6, "tier": "corridor", "style": "office_stone_glass"},
    "w25659822": {"name": "得实大厦", "height_m": 23.5, "levels": 6, "tier": "corridor", "style": "office_stone_glass"},
    "w25659857": {"name": "盈创动力园区A座", "height_m": 42.0, "levels": 10, "tier": "corridor", "style": "cbd_glass_silver"},
    "w26569011": {"name": "盈创动力园区B座", "height_m": 36.0, "levels": 9, "tier": "corridor", "style": "office_stone_glass"},
    "w795041771": {"name": "华为大厦", "height_m": 24.5, "levels": 6, "tier": "corridor", "style": "cbd_glass_dark"},
    "w747182860": {"name": "联创大厦", "height_m": 36.0, "levels": 9, "tier": "corridor", "style": "cbd_glass_silver"},
    "w795042750": {"name": "汇众大厦", "height_m": 39.5, "levels": 10, "tier": "corridor", "style": "office_stone_glass"},
    "w795044626": {"name": "如家酒店", "height_m": 22.5, "levels": 6, "tier": "corridor", "style": "mall_warm_stone"},
    "w795048321": {"name": "四方大厦", "height_m": 32.0, "levels": 8, "tier": "corridor", "style": "office_stone_glass"},
    "w795048404": {"name": "时代集团", "height_m": 30.0, "levels": 7, "tier": "corridor", "style": "cbd_glass_silver"},
    "w478997658": {"name": "金隅嘉华大厦B座", "height_m": 35.0, "levels": 9, "tier": "corridor", "style": "office_stone_glass"},
    "w478997660": {"name": "金隅嘉华大厦A座", "height_m": 35.0, "levels": 9, "tier": "corridor", "style": "office_stone_glass"},
    "w283044145": {"name": "竞技世界大厦", "height_m": 34.0, "levels": 8, "tier": "corridor", "style": "cbd_glass_dark"},
    "w911133302": {"name": "自主创新大厦", "height_m": 33.5, "levels": 8, "tier": "corridor", "style": "office_stone_glass"},
    "w910718289": {"name": "许继集团有限公司", "height_m": 32.0, "levels": 8, "tier": "corridor", "style": "cbd_glass_silver"},
    "w751784306": {"name": "东方电子科技大厦", "height_m": 34.0, "levels": 8, "tier": "corridor", "style": "cbd_glass_silver"},
    "w751785059": {"name": "上地国际创业园C栋", "height_m": 28.5, "levels": 7, "tier": "corridor", "style": "office_stone_glass"},
    "w952578371": {"name": "中国银行银行卡中心", "height_m": 26.0, "levels": 6, "tier": "corridor", "style": "office_stone_glass"},
    "w910663959": {"name": "上地十街东科技塔1", "height_m": 58.0, "levels": 15, "tier": "corridor", "style": "cbd_glass_dark"},
    "w910663960": {"name": "上地十街东科技塔2", "height_m": 58.0, "levels": 15, "tier": "corridor", "style": "cbd_glass_silver"},
    "w910663961": {"name": "上地九街北科技塔1", "height_m": 56.0, "levels": 14, "tier": "corridor", "style": "cbd_glass_silver"},
    "w910663962": {"name": "上地九街北科技塔2", "height_m": 56.0, "levels": 14, "tier": "corridor", "style": "cbd_glass_dark"},
    # Zhongguancun Software Park Phase I East Edge & Xi'erqi / Qinghe Hub Towers
    "w729485075": {"name": "孵化器一号楼", "height_m": 23.0, "levels": 5, "tier": "corridor", "style": "cbd_glass_silver"},
    "w729461368": {"name": "孵化器二号楼", "height_m": 23.0, "levels": 5, "tier": "corridor", "style": "cbd_glass_silver"},
    "w729483738": {"name": "软件园三号楼", "height_m": 24.0, "levels": 6, "tier": "corridor", "style": "office_stone_glass"},
    "w93689234": {"name": "西二旗地铁站", "height_m": 18.5, "levels": 3, "tier": "corridor", "style": "soho_white_grid"},
    "w853252398": {"name": "金泰富地大厦主楼", "height_m": 76.0, "levels": 20, "tier": "corridor", "style": "cbd_glass_dark"},
    "w853252399": {"name": "金泰富地大厦裙楼", "height_m": 24.5, "levels": 6, "tier": "corridor", "style": "office_stone_glass"},
    "w853252368": {"name": "悦MOMA", "height_m": 38.0, "levels": 10, "tier": "corridor", "style": "soho_white_grid"},
    "w853252435": {"name": "领秀新硅谷商务塔A", "height_m": 74.0, "levels": 20, "tier": "corridor", "style": "cbd_glass_silver"},
    "w853252437": {"name": "领秀新硅谷商务塔B", "height_m": 74.0, "levels": 20, "tier": "corridor", "style": "cbd_glass_dark"},
    # South Shangdi (BHG Mall, Kemao, Hongda, Silicon Valley Bright City & Holiday Inn)
    "w538461870": {"name": "北京华联上地购物中心", "height_m": 24.5, "levels": 5, "tier": "corridor", "style": "mall_warm_stone"},
    "w422894178": {"name": "宏达大厦", "height_m": 38.0, "levels": 9, "tier": "corridor", "style": "office_stone_glass"},
    "w26812227": {"name": "科贸大厦", "height_m": 42.0, "levels": 10, "tier": "corridor", "style": "cbd_glass_silver"},
    "w715782497": {"name": "硅谷亮城11号楼", "height_m": 34.0, "levels": 8, "tier": "corridor", "style": "cbd_glass_silver"},
    "w430898068": {"name": "硅谷亮城10号楼", "height_m": 32.0, "levels": 8, "tier": "corridor", "style": "office_stone_glass"},
    "w404960668": {"name": "硅谷亮城9号楼", "height_m": 32.0, "levels": 8, "tier": "corridor", "style": "office_stone_glass"},
    "w659220912": {"name": "智选假日酒店", "height_m": 34.0, "levels": 9, "tier": "corridor", "style": "office_stone_glass"},
    "w283046422": {"name": "颐泉汇2号楼", "height_m": 30.0, "levels": 7, "tier": "corridor", "style": "mall_warm_stone"},
}


def is_underground_feature(tags: Dict[str, Any]) -> bool:
    """Mandatory filter preventing underground metro boxes & road tunnels from extruding onto surface streets."""
    if str(tags.get("location", "")).strip().lower() == "underground":
        return True
    if str(tags.get("layer", "")).strip().startswith("-"):
        return True
    if str(tags.get("tunnel", "")).strip().lower() in ("yes", "building_passage", "culvert"):
        return True
    return False


def rect_poly(cx: float, cy: float, w: float, d: float, angle_deg: float = 0.0) -> s.Polygon:
    b = s.box(cx - w * 0.5, cy - d * 0.5, cx + w * 0.5, cy + d * 0.5)
    return shp_rotate(b, angle_deg, origin=(cx, cy)) if abs(angle_deg) > 1e-4 else b


def synthesize_missing_shangdi_buildings() -> List[Dict[str, Any]]:
    """Synthesize streetview-verified campus/office buildings missing from OSM across Shangdi-Qinghe."""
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

    # 1. Information Rd South & Shangdi 3rd St Urban Perimeter (`H01-SJ-F`, `SD_01_axis` west/south streetwalls)
    add("syn_sd3_sw_annex", "信息路西侧连廊配楼", rect_poly(-13068.5, 13868.5, 49.0, 17.5, -10.0), 21.0, 5, "office_stone_glass")
    add("syn_sd3_sw_campus", "上地三街西南研发楼", rect_poly(-13060.0, 13754.0, 66.0, 24.5, -17.0), 23.0, 6, "office_stone_glass")
    add("syn_sd3_w_horizon", "上地三街西段办公楼", rect_poly(-13139.0, 13732.0, 68.0, 24.5, -17.0), 25.0, 6, "cbd_glass_silver")

    # 2. North Qinghe Transit Hub Distant NE Glass-and-Fin Tower & North Shangdi East Rd Streetwall (`H06-SN-F` upper-right!)
    add("syn_qh_ne_glass_tower", "清河枢纽东北玻璃写字楼", rect_poly(-12748.0, 14598.0, 36.0, 27.0, 25.0), 44.5, 12, "cbd_glass_silver")
    add("syn_sde_north_blk1", "上地东路北段西侧研发楼1", rect_poly(-12972.0, 14599.0, 32.0, 54.0, 24.5), 27.5, 8, "office_stone_glass")
    add("syn_sde_north_blk2", "上地东路北段西侧研发楼2", rect_poly(-12928.0, 14663.0, 52.0, 48.0, 24.5), 31.5, 9, "soho_white_grid")
    add("syn_sde_north_blk3", "上地东路北段东侧科技楼", rect_poly(-12861.0, 14671.0, 56.0, 46.0, 24.5), 29.0, 8, "cbd_glass_silver")

    # 3. Shangdi East Rd South-East Corridor Infill (`H06-ZY-R` distant horizon)
    add("syn_sde_se_blk1", "上地东路南段公建1", rect_poly(-12662.0, 14123.0, 48.0, 30.0, 25.0), 29.5, 8, "office_stone_glass")
    add("syn_sde_se_blk2", "上地东路南段公建2", rect_poly(-12631.0, 14068.0, 52.0, 38.0, 25.0), 35.0, 9, "cbd_glass_silver")

    # 4. Shangdi 5th-7th St & Chuangye Rd Tech Courtyard Infill
    add("syn_sd5_east_tech", "创业路五街东南研发楼", rect_poly(-12966.0, 14378.0, 46.0, 26.0, 24.5), 26.0, 7, "office_stone_glass")
    add("syn_sd6_east_tech", "创业路六街东侧科技楼", rect_poly(-13108.0, 14695.0, 54.0, 28.0, 24.5), 30.0, 8, "cbd_glass_silver")
    add("syn_sd10_west_tech", "上地十街西口科技大厦", rect_poly(-13935.0, 15548.0, 48.0, 28.0, 17.1), 36.0, 9, "cbd_glass_dark")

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

    # Note: in OSM some `height` tags are mistakenly floor counts (e.g. `height=7` on `创业大厦`); guard `raw_h`:
    if 0.0 < raw_h <= 11.0 and raw_lv == 0.0 and area >= 450.0:
        raw_lv = raw_h
        raw_h = 0.0

    near_corridor = (
        (-13950.0 <= cx <= -12720.0 and 13680.0 <= cy <= 15780.0)  # Info Rd / Shangdi 3rd-10th St / Chuangye Rd / Qinghe West
        or (-12420.0 <= cx <= -12020.0 and 13220.0 <= cy <= 13920.0)  # Shangdi East 2nd Rd & Metro Line 13 Shangdi Station
    )

    if sub in ("university", "school", "kindergarten", "college") or any(
        k in nm for k in ("学校", "小学", "中学", "附中", "实验", "幼儿园", "学院", "训练基地")
    ):
        style = "school_cream" if (int("".join(c for c in osm_id if c.isdigit()) or "0") % 3 != 0) else "office_stone_glass"
        h = raw_h or (raw_lv * 3.8 if raw_lv >= 2 else (22.0 if area > 1100.0 else 16.5))
    elif sub in ("retail", "mall") or any(k in nm for k in ("购物", "商业", "商场", "超市", "华联")):
        style = "mall_warm_stone"
        h = raw_h or (raw_lv * 4.5 if raw_lv >= 2 else 23.0)
    elif any(
        k in nm for k in ("大厦", "中心", "国际", "金融", "广场", "SOHO", "科技", "数码", "软件", "孵化器", "创业", "企业", "集团", "酒店")
    ) or (
        near_corridor and area >= 520.0 and sub not in ("apartments", "residential", "house", "dormitory")
        and not any(k in nm for k in ("佳园", "家园", "铭科苑", "苑", "公寓", "小区", "区"))
    ):
        num_seed = int("".join(c for c in osm_id if c.isdigit()) or "0")
        styles = ("cbd_glass_silver", "office_stone_glass", "cbd_glass_dark", "soho_white_grid")
        style = styles[num_seed % len(styles)]
        if raw_h >= 8.0:
            h = raw_h
        elif raw_lv >= 2:
            h = raw_lv * 3.85
        elif area >= 2200.0:
            h = rng.uniform(28.0, 44.0)  # Typical 7-11F Shangdi tech campus headquarters
        else:
            h = rng.uniform(21.0, 34.0)  # Typical 5-9F Shangdi R&D courtyard building
    else:
        num_seed = int("".join(c for c in osm_id if c.isdigit()) or "0")
        palette_choices = ("res_warm_beige", "res_terracotta_pink", "res_donghuwan_brown")
        style = palette_choices[num_seed % len(palette_choices)]
        if raw_h >= 5.0:
            h = raw_h
        elif raw_lv >= 2:
            h = raw_lv * 3.08
        elif area < 160.0:
            h = rng.uniform(5.5, 9.0)
        elif area < 750.0:
            h = rng.uniform(18.5, 24.5)  # 6-8F Beijing residential slab
        else:
            h = rng.uniform(28.0, 46.0)  # 9-15F Shangdi Jiayuan / Yimei Jiayuan residential slab

    lv = max(1, int(round(h / (3.85 if ("cbd" in style or "office" in style or "soho" in style) else 3.1))))
    tier = "corridor" if (h >= 30.0 or (near_corridor and area >= 340.0)) else "fabric"
    return {
        "name": nm,
        "height_m": round(float(h), 1),
        "levels": lv,
        "tier": tier,
        "hero_kind": "",
        "style": style,
    }


def w2p_bev(x: float, y: float) -> Tuple[float, float]:
    return (BEV_OX + x * BEV_SCALE, BEV_OY - y * BEV_SCALE)


def render_bev_master_plan_png(
    out_png: Path,
    roads: Sequence[Dict[str, Any]],
    railways: Sequence[Any],
    buildings: Sequence[Dict[str, Any]],
    hero_footprints: Sequence[Tuple[str, List[Tuple[float, float]]]],
) -> None:
    """Render 1920x1080 2D GIS + 44 Panoid BEV Master Map for visual audit & HTML workbench."""
    W, H = BEV_W, BEV_H
    img = Image.new("RGB", (W, H), (15, 21, 28))
    dr = ImageDraw.Draw(img)

    try:
        font_hd = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16)
        font_md = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 13)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    except Exception:
        font_hd = font_md = font_sm = ImageFont.load_default()

    vx0, vy0, vx1, vy1 = BEV_BOUNDS_ENU

    # 500m ENU coordinate grid
    for gx in range(-16000, -9500, 500):
        px_g, _ = w2p_bev(float(gx), vy0)
        if 0 <= px_g <= W:
            dr.line([(px_g, 0), (px_g, H)], fill=(26, 36, 46), width=1)
            if gx >= -14500:
                dr.text((px_g + 4, H - 22), f"E={gx}m", fill=(86, 108, 130), font=font_sm)
    for gy in range(13000, 16500, 500):
        _, py_g = w2p_bev(vx0, float(gy))
        if 0 <= py_g <= H:
            dr.line([(0, py_g), (W, py_g)], fill=(26, 36, 46), width=1)
            dr.text((W - 84, py_g - 16), f"N={gy}m", fill=(86, 108, 130), font=font_sm)

    # Master bounds dashed-outline frame (`[-14200, 12900, -11900, 16100]`)
    mb_tl = w2p_bev(MASTER_BOUNDS[0], MASTER_BOUNDS[3])
    mb_br = w2p_bev(MASTER_BOUNDS[2], MASTER_BOUNDS[1])
    dr.rectangle([mb_tl, mb_br], fill=(19, 27, 36), outline=(56, 86, 114), width=2)

    # Campus green parks & median garden zones (Info Rd South V-Splay Park, Software Park East Green, Shangdi Central Green)
    for pk_box in (
        (-12970.0, 13420.0, -12915.0, 13812.0),
        (-14200.0, 15250.0, -13980.0, 15680.0),
        (-13720.0, 14340.0, -13560.0, 14510.0),
        (-12855.0, 14220.0, -12745.0, 14390.0),
    ):
        a = w2p_bev(pk_box[0], pk_box[3])
        b = w2p_bev(pk_box[2], pk_box[1])
        dr.rectangle([a, b], fill=(26, 56, 42))

    # Surface OSM roads
    for r in roads:
        if r.get("bridge"):
            continue
        w_px = max(1, int(round(r["half_width_m"] * 2.0 * BEV_SCALE)))
        col = (76, 89, 105) if r["subtype"] in ("motorway", "trunk", "primary", "secondary") else (48, 57, 70)
        for part in s.get_parts(r["geom"]):
            if part.geom_type == "LineString" and len(part.coords) >= 2:
                dr.line([w2p_bev(x, y) for x, y in part.coords], fill=col, width=w_px)

    # Elevated G7 Jingxin Expressway & Viaduct Ramps
    for r in roads:
        if not r.get("bridge"):
            continue
        w_px = max(2, int(round(r["half_width_m"] * 1.7 * BEV_SCALE)))
        col = (128, 152, 180) if r["subtype"] == "motorway" else (100, 120, 144)
        for part in s.get_parts(r["geom"]):
            if part.geom_type == "LineString" and len(part.coords) >= 2:
                dr.line([w2p_bev(x, y) for x, y in part.coords], fill=col, width=w_px)

    # Beijing-Zhangjiakou HSR (`京张高铁`) & Metro Line 13 (`地铁13号线`) Rail Corridor Traces
    for rgeom in railways:
        for part in s.get_parts(rgeom):
            if part.geom_type == "LineString" and len(part.coords) >= 2:
                dr.line([w2p_bev(x, y) for x, y in part.coords], fill=(224, 168, 44), width=2)
    l13_trace = [
        (-12025.0, 12900.0), (-12158.0, 13450.0), (-12415.0, 13960.0),
        (-12645.0, 14385.0), (-12985.0, 15020.0), (-13345.0, 15680.0), (-13555.0, 16100.0),
    ]
    dr.line([w2p_bev(x, y) for x, y in l13_trace], fill=(236, 180, 48), width=3)

    # Urban & Corridor buildings
    for b in buildings:
        col = (214, 174, 86) if b["tier"] == "hero" else ((92, 132, 172) if b["tier"] == "corridor" else (60, 74, 90))
        outline = (245, 212, 128) if b["tier"] == "hero" else (118, 152, 186)
        for part in s.get_parts(b["poly"]):
            if part.geom_type == "Polygon":
                pts = [w2p_bev(x, y) for x, y in list(part.exterior.coords)]
                if len(pts) >= 3:
                    dr.polygon(pts, fill=col, outline=outline)

    # Highlighted Tier-1 Hero Landmark Footprints
    for hname, hring in hero_footprints:
        pts = [w2p_bev(x, y) for x, y in hring]
        if len(pts) >= 3:
            dr.polygon(pts, fill=(228, 146, 48), outline=(255, 232, 168))
        cx_h = sum(p[0] for p in pts) / len(pts)
        cy_h = sum(p[1] for p in pts) / len(pts)
        dr.text((cx_h - 36, cy_h - 8), hname, fill=(255, 248, 220), font=font_sm)

    # Overlay all 44 calibrated panoid shots from `panoid_truth.json`
    pt_file = OUT_ROOT / "panoid_truth.json"
    pano_total = 0
    holdout_ids: List[str] = []
    if pt_file.is_file():
        recs = json.loads(pt_file.read_text(encoding="utf-8"))["records"]
        pano_total = len(recs)
        for sid, r in recs.items():
            ex, ey = float(r["enu_m"][0]), float(r["enu_m"][1])
            px, py = w2p_bev(ex, ey)
            hdg = math.radians(float(r["heading_deg"]))
            qx, qy = w2p_bev(ex + 82.0 * math.sin(hdg), ey + 82.0 * math.cos(hdg))
            is_hold = bool(r.get("is_holdout"))
            if is_hold:
                holdout_ids.append(sid)
            c_dot = (255, 84, 112) if is_hold else (62, 238, 180)
            dr.line([(px, py), (qx, qy)], fill=c_dot, width=2)
            rad_d = 5 if is_hold else 4
            dr.ellipse((px - rad_d, py - rad_d, px + rad_d, py + rad_d), fill=c_dot, outline=(12, 16, 22))
            if is_hold or sid.endswith(("_axis", "-F")):
                dr.text((px + 7, py - 9), sid, fill=c_dot, font=font_sm)

    # Left Title & 5-Node Architecture Legend Sidebar (sits cleanly in `px in [20..525]`, west of `E = -14200`)
    dr.rectangle([(20, 18), (528, 342)], fill=(13, 19, 27), outline=(72, 108, 144), width=1)
    dr.text((34, 28), "GREATER SHANGDI — QINGHE HSR TECH HUB", fill=(238, 246, 252), font=font_hd)
    dr.text((34, 52), "2.3 x 3.2 km Unified 5-Layer BEV Master Plan (Guomao ENU)", fill=(154, 192, 222), font=font_md)
    legend_lines = [
        f"Master Bounds : E in [-14200, -11900] m | N in [12900, 16100] m",
        f"Calibrated Shots: {pano_total} Baidu Panoid Views (Zero 1km Tile Seams)",
        f"Blind Holdouts  : {', '.join(holdout_ids) or 'H01-SJ-R, H06-SN-R'} (Red Markers)",
        "",
        "5 Tier-1 Bespoke Hero Nodes (Gold):",
        "  1. Node 1 (shangdi-info): 信息路南 · 实创大厦弧角塔楼 & 三街/四街门户",
        "  2. Node 2 (shangdi-five): 上地五街/四街/六街 · 高立二千院落 & 创业路街角",
        "  3. Node 3 (shangdi-ten) : 上地十街 · 辉煌国际广场阶梯塔群 & 九街丁字口",
        "  4. Node 4 (shangdi-hub) : 清河高铁站飞翼金顶 · G7高架门洞 & 清河交通枢纽",
        "  5. Node 5 (shangdi)     : 13号线上地站A口黑钢拱棚 · 双层车棚 & G7斜拉桥",
        "",
        "Color Key: Gold=Tier-1 Landmarks | Blue=Tier-2 Tech Towers | Amber=HSR/L13",
    ]
    for idx_l, ltxt in enumerate(legend_lines):
        col_l = (255, 118, 138) if "Blind Holdouts" in ltxt else ((245, 212, 128) if "Tier-1" in ltxt else (184, 204, 222))
        dr.text((34, 82 + idx_l * 20), ltxt, fill=col_l, font=font_sm)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def _rotated_box(origin_xy: Tuple[float, float], rot_deg: float, x0: float, y0: float, x1: float, y1: float) -> s.Polygon:
    ox, oy = origin_xy
    rad = math.radians(rot_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = []
    for lx, ly in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        pts.append((ox + lx * ca - ly * sa, oy + lx * sa + ly * ca))
    return s.Polygon(pts)


def compile_shangdi_master_plan(out_rev_dir: Path | None = None) -> Dict[str, Any]:
    rev_dir = out_rev_dir if out_rev_dir is not None else REV_DIR
    rev_dir.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = MASTER_BOUNDS
    margin = 50.0
    rng = Random("Shangdi-Qinghe-BEV-Master-2026")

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
    railways: List[Any] = []
    road_buffers = []
    osm_buildings: List[Dict[str, Any]] = []
    osm_polys_for_clash = []
    skipped_underground = 0

    # Bespoke hero keepout zones where generic OSM / synthesized blocks must never collide with 1:1 hero architecture
    bespoke_keepouts = s.union_all([
        # Node 1: Shichuang Mansion, West Pavilion, NW 3rd St Portal, NE 3rd St ZGC Chuangye, SE 3rd St Xinxi Mansion
        s.box(-13040.0, 13998.0, -12904.0, 14066.5),
        s.box(-13065.0, 13825.0, -13025.0, 13856.0),
        s.box(-12958.0, 13842.0, -12902.0, 13883.0),
        s.box(-12952.0, 13754.0, -12894.0, 13813.0),
        # Node 2: Shangdi 4th St Inno Mansion & South Tech Complex, 5th St NE Rotunda & South Red-Brick R&D
        s.box(-13074.0, 14030.0, -12945.0, 14170.0),
        s.box(-13192.0, 14344.0, -13146.0, 14386.0),
        s.box(-13114.0, 14308.0, -13018.0, 14364.0),
        # Node 3: Huihuang International U-Podium & Towers, 9th St South `融科融智` & NE `京蒙高科`
        s.box(-13870.0, 15608.0, -13646.0, 15752.0),
        s.box(-13556.0, 15278.0, -13433.0, 15336.0),
        s.box(-13490.0, 15370.0, -13423.0, 15433.0),
        # Node 4: Qinghe HSR Station, West Square (east of Shangdi East Rd), G7 Portal & North Qinghe Transit Hub
        s.box(-12895.0, 14192.0, -12428.0, 14602.0),
        # Node 5: Shangdi East 2nd Rd Metro Line 13 Shangdi Station, Shangdi Jiayuan East Frontage & G7 Cable-Stayed Pylon
        s.Polygon([
            (-12232.0, 13362.0), (-12132.0, 13395.0), (-12168.0, 13530.0),
            (-12296.0, 13536.0), (-12322.0, 13495.0), (-12255.0, 13410.0),
        ]),
        s.box(-12335.0, 13700.0, -12265.0, 13835.0),
    ])

    # Surveyed road + bike-lane + sidewalk buffers across all hero street corridors & 44 street camera eyes
    sde2_curve = s.LineString([
        (-12153.0, 13328.0), (-12178.0, 13387.0), (-12195.0, 13415.6),
        (-12202.2, 13426.1), (-12214.0, 13443.5), (-12231.0, 13465.0),
        (-12263.0, 13503.0), (-12296.0, 13542.0), (-12373.0, 13631.0), (-12540.0, 13820.0),
    ])
    surveyed_corridors = [
        (s.LineString([(-13001.0, 13885.0), (-13055.1, 14000.0), (-13196.2, 14314.8), (-13315.7, 14585.9), (-13521.2, 15040.7)]), 12.8),
        (s.LineString([(-12979.0, 13828.0), (-13035.7, 14000.0), (-13179.4, 14322.1), (-13301.5, 14592.7), (-13506.7, 15047.4)]), 12.8),
        (s.LineString([(-12974.7, 13815.1), (-12958.4, 13763.9), (-12944.5, 13705.0), (-12918.3, 13607.5), (-12879.2, 13457.5), (-12765.3, 13025.0)]), 10.8),
        (s.LineString([(-12960.0, 13820.1), (-12942.3, 13768.0), (-12900.8, 13610.4), (-12880.3, 13531.8), (-12748.3, 13027.8)]), 10.8),
        (s.LineString([(-13028.8, 14702.1), (-12911.1, 14464.0), (-12860.1, 14374.4), (-12814.8, 14289.7), (-12765.3, 14205.8), (-12636.0, 13988.5)]), 11.8),
        (s.LineString([(-12621.0, 13988.5), (-12739.1, 14184.3), (-12753.7, 14206.4), (-12836.8, 14346.5), (-12892.9, 14450.3), (-13008.0, 14678.0)]), 11.8),
        (s.LineString([(-14022.0, 15548.9), (-13866.4, 15596.4), (-13688.5, 15651.3), (-13493.1, 15708.5)]), 17.6),
        (s.LineString([(-13937.2, 15221.6), (-13605.0, 15322.5), (-13495.0, 15356.0), (-13360.0, 15398.0), (-13100.0, 15527.0)]), 14.8),
        (s.LineString([(-13660.0, 14979.4), (-13521.2, 15040.7), (-13371.1, 15108.6), (-13256.4, 15160.3)]), 11.4),
        (s.LineString([(-13704.0, 14723.1), (-13435.3, 14843.5), (-13282.6, 14908.3), (-13152.4, 14947.9)]), 13.4),
        (s.LineString([(-13590.8, 14462.1), (-13456.6, 14524.7), (-13308.0, 14589.5), (-13165.2, 14654.6), (-13024.6, 14714.1)]), 12.2),
        (s.LineString([(-13467.0, 14191.6), (-13187.8, 14318.4), (-13045.2, 14383.1), (-12901.2, 14447.1)]), 12.4),
        (s.LineString([(-13368.4, 13952.5), (-13220.9, 13995.3), (-13065.8, 14046.2), (-12920.0, 14107.9), (-12753.3, 14186.0)]), 10.2),
        (s.LineString([(-13293.0, 13722.4), (-13030.5, 13804.2), (-12972.0, 13822.0), (-12776.0, 13881.0)]), 15.2),
        (s.LineString([(-13282.6, 14908.3), (-13045.2, 14383.1), (-12920.0, 14107.9), (-12848.0, 13965.0)]), 10.4),
        (s.LineString([(-13630.0, 15669.0), (-13555.0, 15505.0), (-13497.0, 15357.0)]), 11.2),
        (sde2_curve, 13.6),
    ]
    for c_ln, c_buf in surveyed_corridors:
        road_buffers.append(c_ln.buffer(c_buf, cap_style=2, join_style=2))
    cam_file = OUT_ROOT / "cameras.json"
    if cam_file.is_file():
        cam_spec = json.loads(cam_file.read_text(encoding="utf-8"))
        for pcl in cam_spec.get("parcels", []):
            if pcl.get("group") == "bev":
                continue
            for vw in pcl.get("views", []):
                ex_c, ey_c = float(vw["eye"][0]), float(vw["eye"][1])
                road_buffers.append(s.Point(ex_c, ey_c).buffer(8.5))

    for kind, sub, osm_id, ts, blob in rows:
        tags = json.loads(ts)
        if is_underground_feature(tags):
            skipped_underground += 1
            continue
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)

        if kind == "road":
            # Prevent unattested straight vehicle road south of Shangdi 9th St T-junction (`H03-JJ` Rongke Rongzhi closed fence!)
            if osm_id == "w691135604":
                g = g.difference(s.box(-13620.0, 15000.0, -13440.0, 15350.0))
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
                    "oneway": tags.get("oneway") == "yes",
                    "geom": inter,
                }
            )
            if not is_bridge:
                road_buffers.append(inter.buffer(hw + 3.8, cap_style=2, join_style=2))
        elif kind in ("railway", "rail"):
            inter = g.intersection(clip_box)
            if not inter.is_empty:
                railways.append(inter)
        elif kind == "building":
            if osm_id in HERO_SKIP_OSM_IDS:
                continue
            if sub in ("carport", "ruins", "hut"):
                continue
            poly = g.intersection(clip_box)
            if poly.is_empty or poly.area < 24.0:
                continue
            if bespoke_keepouts.intersects(poly.centroid) or poly.intersection(bespoke_keepouts).area > 0.35 * poly.area:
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
            osm_polys_for_clash.append(poly.buffer(0.8))

    road_keepout = s.union_all(road_buffers) if road_buffers else s.Polygon()

    # Clip ALL OSM building footprints against road + bike-lane + sidewalk buffers so zero walls intrude onto streets
    clipped_osm_buildings: List[Dict[str, Any]] = []
    clipped_osm_polys = []
    for ob in osm_buildings:
        cpoly = ob["poly"].difference(road_keepout).difference(bespoke_keepouts)
        if cpoly.is_empty or cpoly.area < 28.0:
            continue
        parts = [pt for pt in s.get_parts(cpoly) if pt.geom_type == "Polygon" and pt.area >= 28.0]
        if not parts:
            continue
        ob_clean = dict(ob)
        ob_clean["poly"] = s.MultiPolygon(parts) if len(parts) > 1 else parts[0]
        clipped_osm_buildings.append(ob_clean)
        clipped_osm_polys.append(ob_clean["poly"].buffer(0.8))

    osm_buildings = clipped_osm_buildings
    existing_keepout = (s.union_all(clipped_osm_polys) if clipped_osm_polys else s.Polygon()).union(bespoke_keepouts)

    synth_kept: List[Dict[str, Any]] = []
    for sb in synthesize_missing_shangdi_buildings():
        cleaned = sb["poly"].intersection(clip_box).difference(road_keepout).difference(existing_keepout)
        if cleaned.is_empty or cleaned.area < 45.0:
            continue
        parts = [pt for pt in s.get_parts(cleaned) if pt.geom_type == "Polygon" and pt.area >= 45.0]
        if not parts:
            continue
        best_poly = max(parts, key=lambda g: g.area)
        sb_out = dict(sb)
        sb_out["poly"] = best_poly
        sb_out["osm"] = None
        sb_out["subtype"] = "synthesized"
        synth_kept.append(sb_out)
        existing_keepout = existing_keepout.union(best_poly.buffer(0.8))

    all_buildings = osm_buildings + synth_kept

    hero_boxes = [
        ("实创大厦 & 金融科贸", [(-13095, 13880), (-12906, 13880), (-12906, 14075), (-13095, 14075)]),
        ("三街门户·信息/创业大厦", [(-13060, 13758), (-12890, 13758), (-12890, 13938), (-13060, 13938)]),
        ("高立二千 & 五街院落", [(-13192, 14315), (-13025, 14315), (-13025, 14426), (-13192, 14426)]),
        ("四街创新大厦/科技综合楼", [(-13068, 14038), (-12958, 14038), (-12958, 14162), (-13068, 14162)]),
        ("六街弘源首著/研华/自主创新", [(-13450, 14530), (-13220, 14530), (-13220, 14682), (-13450, 14682)]),
        ("辉煌国际广场阶梯塔群", [(-13870, 15615), (-13650, 15615), (-13650, 15750), (-13870, 15750)]),
        ("九街丁字口·数码科技/融科", [(-13665, 15285), (-13426, 15285), (-13426, 15560), (-13665, 15560)]),
        ("清河高铁站飞翼金顶 & 西广场", [(-12805, 14212), (-12535, 14212), (-12535, 14465), (-12805, 14465)]),
        ("清河交通枢纽 & 直梯通道", [(-12905, 14455), (-12764, 14455), (-12764, 14596), (-12905, 14596)]),
        ("13号线上地站 & 双层车棚", [(-12198, 13405), (-12138, 13405), (-12138, 13522), (-12198, 13522)]),
        ("G7京新高速独塔斜拉桥", [(-12328, 13720), (-12272, 13720), (-12272, 13816), (-12328, 13816)]),
    ]
    render_bev_master_plan_png(rev_dir / "bev_master_plan.png", roads, railways, all_buildings, hero_boxes)

    meta = {
        "bounds_xy_m": MASTER_BOUNDS,
        "bev_bounds_enu": BEV_BOUNDS_ENU,
        "counts": {
            "skipped_underground": skipped_underground,
            "roads": len(roads),
            "railways": len(railways),
            "osm_buildings": len(osm_buildings),
            "synthesized_buildings": len(synth_kept),
            "total_plan_buildings": len(all_buildings),
            "hero_complexes": len(hero_boxes),
        },
    }
    (rev_dir / "master_plan_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"meta": meta, "roads": roads, "railways": railways, "buildings": all_buildings, "clip_box": clip_box}


if __name__ == "__main__":
    res = compile_shangdi_master_plan()
    print("[SHANGDI BEV PLAN OK]", json.dumps(res["meta"], ensure_ascii=False))
