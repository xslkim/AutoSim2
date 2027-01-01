"""Layer 1 of South & West Beijing (`BeijingFengtai`) 5-Layer Reconstruction:
Dual-Hub Unified BEV Master Plan (`fengtai-abp-master` + `nanyuan-xingong-master`,
Guomao ENU `origin_wgs84 = [39.9105, 116.4565]`).

1. Queries `outputs/beijing_city/source.sqlite` for:
   - `ABP_BOUNDS = [-16100.0, -10350.0, -13750.0, -8850.0]` (`2.35 x 1.50 km`, `fengke` + `fengtai-abp`)
   - `NY_XG_BOUNDS = [-8900.0, -11600.0, -4700.0, -9100.0]` (`4.20 x 2.50 km`, `xingong` + `xingong-south` + `nanyuan-brt` + `nanyuan-north` + `nanyuan-heyi`)
2. Strictly filters out all underground features (`location == "underground"`, `layer` starting with `"-"`,
   or `tunnel == "yes"`) so underground Metro Line 9 / Line 4 / Line 19 / Line 8 station boxes never extrude onto roads.
3. Classifies & assigns exact physical heights, floor counts, and architectural styles (`EXACT_OSM_SPECS`),
   skips `HERO_SKIP_OSM_IDS` handled 1:1 by `landmarks_fengtai.py`, and synthesizes missing streetview-verified
   headquarters, commercial, residential, and garment-trade footprints clipped cleanly against road carriageways.
4. Renders a split two-panel `outputs/fengtai_polish/bev_master_plan.png` (`1920x1080`: Left = `fengtai-abp-master`,
   Right = `nanyuan-xingong-master`) showing OSM roads, buildings, hero footprints, and calibrated panoid stations
   (red for blind holdouts `F03-ZD-R` and `F01-TL-R`).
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
OUT_ROOT = REPO_ROOT / "outputs" / "fengtai_polish"
REV_SUBDIR = "rev_01_master"
REV_DIR = OUT_ROOT / REV_SUBDIR

# Unified Hub 1: Fengtai Science Park & ABP Headquarters Matrix (2.35 x 1.50 km, Guomao ENU m)
ABP_BOUNDS = [-16100.0, -10350.0, -13750.0, -8850.0]

# Unified Hub 2: Huaifang Xingong Wanda & South Central Axis Nanyuan BRT1 Corridor (4.20 x 2.50 km, Guomao ENU m)
NY_XG_BOUNDS = [-8900.0, -11600.0, -4700.0, -9100.0]

ROAD_HALF_WIDTH = {
    "motorway": 14.0,
    "motorway_link": 5.8,
    "trunk": 13.0,
    "trunk_link": 5.2,
    "primary": 11.5,
    "primary_link": 5.0,
    "secondary": 9.2,
    "secondary_link": 4.6,
    "tertiary": 7.0,
    "tertiary_link": 4.2,
    "residential": 4.8,
    "living_street": 3.8,
    "unclassified": 5.0,
    "service": 3.4,
}

# Tier-1 Hero OSM IDs skipped from generic extrusion because `landmarks_fengtai.py` authors bespoke 1:1 3D architecture
HERO_SKIP_OSM_IDS = {
    # Hub 1 (`fengtai-abp-master`):
    # Fengtai Wanda Plaza (`丰科万达广场` mall podium + high-rise office tower)
    "w813742172", "w1243647051",
    # Jinfeng Energy Center (`金丰能源中心` vertical-fin towers + recessed sky-window corner block)
    "w1201832684", "w1201832683", "w1201832687",
    # China Railway Construction Group HQ (`中国中铁建工集团` North Gate headquarters)
    "w432044726",
    # Hanwei International Plaza Zones 2/3/4 & Nuode Center (`汉威国际广场 & 诺德中心`)
    "w1243647049", "w1243647048", "w1243647050", "w1243647021", "w1243647057", "w1002433111", "w1243647053",
    # ABP Headquarters Intersection Corner & Zone 9 Security Gatehouse
    "w365300137", "w365300141", "w365300128",
    # Oversized flat parcel placeholders or depot canopies that would block internal streets
    "r17091231", "w1243647020",
    # Hub 2 (`nanyuan-xingong-master`):
    # Beijing Huaifang Wanda Plaza (`北京槐房万达广场`)
    "w705955724",
    # Oversized 19-hectare single-polygon metro depot roof canopy (`189,196 m²`) — keep individual depot halls instead!
    "w1254184760",
    # Heyi 3F Neighborhood Supermarket Plaza (`世纪家家福 / 福源超市`, `S16_facade` & `F02-HY-F/R`)
    "w882311976",
    # Heyi Dongli Front-Row 6F Red-and-White Residential Slabs & Roadside Retail (`S16_axis` & `F01-BR-F/R`)
    "w482359304", "w482359311", "w482359320", "w482359333", "w482359270", "w482359290",
    # Dahongmen International E-Commerce Plaza (`国际电商大厦`, `F06-BF-F/R`)
    "w1025443574",
}

# Exact physical heights, floor counts & architectural styles for named & corridor OSM buildings
EXACT_OSM_SPECS: Dict[str, Dict[str, Any]] = {
    # --- Hub 1: Fengtai Science Park & ABP Matrix ---
    "w420148551": {"name": "中铁诺德写字楼A", "height_m": 48.0, "levels": 12, "tier": "corridor", "style": "office_stone_glass"},
    "w432044727": {"name": "中铁建工北配楼A", "height_m": 46.0, "levels": 11, "tier": "corridor", "style": "office_stone_glass"},
    "w455668571": {"name": "中铁建工北配楼B", "height_m": 46.0, "levels": 11, "tier": "corridor", "style": "office_stone_glass"},
    "w1201832685": {"name": "金丰能源中心东座A", "height_m": 42.0, "levels": 10, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1201832686": {"name": "金丰能源中心东座B", "height_m": 44.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1243647099": {"name": "丰科中心东塔", "height_m": 62.0, "levels": 15, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1243647092": {"name": "丰科万达东南科创大厦", "height_m": 58.0, "levels": 14, "tier": "corridor", "style": "cbd_glass_dark"},
    # Hanwei International Zone 2/3/4 Western Glass Cube Matrix
    "w1243647043": {"name": "汉威国际二区6号楼", "height_m": 44.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1243647044": {"name": "汉威国际二区7号楼", "height_m": 44.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_dark"},
    "w1243647045": {"name": "汉威国际二区8号楼", "height_m": 44.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1243647046": {"name": "汉威国际二区9号楼", "height_m": 46.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1243647047": {"name": "汉威国际二区2号楼", "height_m": 48.0, "levels": 12, "tier": "corridor", "style": "cbd_glass_dark"},
    "w1243647052": {"name": "汉威国际三区2号楼", "height_m": 48.0, "levels": 12, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1243647054": {"name": "汉威国际三区6号楼", "height_m": 44.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1243647055": {"name": "汉威国际三区7号楼", "height_m": 44.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_dark"},
    "w1243647056": {"name": "汉威国际三区8号楼", "height_m": 44.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1002433109": {"name": "汉威国际四区西A座", "height_m": 46.0, "levels": 11, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1002433110": {"name": "汉威国际四区西B座", "height_m": 48.0, "levels": 12, "tier": "corridor", "style": "cbd_glass_dark"},
    "w1002433112": {"name": "汉威国际四区南主楼", "height_m": 52.0, "levels": 13, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1002433118": {"name": "丰科南园科创1号楼", "height_m": 48.0, "levels": 12, "tier": "corridor", "style": "cbd_glass_silver"},
    "w1002433119": {"name": "丰科南园科创2号楼", "height_m": 48.0, "levels": 12, "tier": "corridor", "style": "cbd_glass_dark"},
    "w1002433120": {"name": "丰科南园科创3号楼", "height_m": 48.0, "levels": 12, "tier": "corridor", "style": "cbd_glass_silver"},
    # ABP Headquarters Zone 9 & Zone 5 Detached 6-8F Cubes
    "w365222471": {"name": "总部基地九区35号楼", "height_m": 26.5, "levels": 7, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300119": {"name": "总部基地九区34号楼", "height_m": 26.5, "levels": 7, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300122": {"name": "总部基地九区16号楼", "height_m": 26.5, "levels": 7, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300123": {"name": "总部基地九区15号楼", "height_m": 26.5, "levels": 7, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300126": {"name": "总部基地九区7号楼", "height_m": 24.0, "levels": 6, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300127": {"name": "总部基地九区6号楼", "height_m": 24.0, "levels": 6, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300130": {"name": "总部基地九区4号楼", "height_m": 24.0, "levels": 6, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300131": {"name": "总部基地九区3号楼", "height_m": 26.5, "levels": 7, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300132": {"name": "总部基地九区2号楼", "height_m": 24.0, "levels": 6, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300133": {"name": "总部基地九区1号楼", "height_m": 26.5, "levels": 7, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300134": {"name": "总部基地五区5号楼", "height_m": 27.5, "levels": 7, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300135": {"name": "总部基地五区1号楼", "height_m": 26.5, "levels": 7, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300139": {"name": "总部基地五区2号楼", "height_m": 24.5, "levels": 6, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300143": {"name": "总部基地五区11号楼", "height_m": 30.5, "levels": 8, "tier": "corridor", "style": "abp_stone_cube"},
    "w365300144": {"name": "总部基地五区12号楼", "height_m": 26.5, "levels": 7, "tier": "corridor", "style": "abp_stone_cube"},
    "w1029893018": {"name": "鑫嘉汇购物中心", "height_m": 24.0, "levels": 5, "tier": "corridor", "style": "mall_warm_stone"},
    # --- Hub 2: Huaifang Xingong & Nanyuan South Central Axis ---
    "w1125149113": {"name": "丰台大悦春风里", "height_m": 26.5, "levels": 5, "tier": "corridor", "style": "mall_warm_stone"},
    "w692579040": {"name": "宝苑国际购物中心", "height_m": 24.0, "levels": 5, "tier": "corridor", "style": "mall_warm_stone"},
    "w1378820151": {"name": "瑞荣大厦", "height_m": 44.0, "levels": 11, "tier": "corridor", "style": "office_stone_glass"},
    # Xingong West Residential High-Rises (OSM tagged lv=1 erroneously, verified 16-18F in `S17_axis` & `F05-NK-R`!)
    "w764588986": {"name": "新宫家园南高板楼", "height_m": 51.0, "levels": 17, "tier": "corridor", "style": "res_terracotta_highrise"},
    "w764588992": {"name": "绿光小筑1号高层住宅", "height_m": 54.0, "levels": 18, "tier": "corridor", "style": "res_terracotta_highrise"},
    "w764588993": {"name": "绿光小筑2号高层住宅", "height_m": 54.0, "levels": 18, "tier": "corridor", "style": "res_terracotta_highrise"},
    # Xingong North-of-Wanda High-Rise Residential (`建发·璟院` visible in `F05-XG-F` & `F05-DM-F` left skyline!)
    "w1467917210": {"name": "建发璟院南排东楼", "height_m": 51.0, "levels": 17, "tier": "corridor", "style": "res_terracotta_highrise"},
    "w1467917211": {"name": "建发璟院南排西楼", "height_m": 51.0, "levels": 17, "tier": "corridor", "style": "res_terracotta_highrise"},
    "w1467917212": {"name": "建发璟院中排东楼", "height_m": 54.0, "levels": 18, "tier": "corridor", "style": "res_terracotta_highrise"},
    "w1467917213": {"name": "建发璟院中排中楼", "height_m": 54.0, "levels": 18, "tier": "corridor", "style": "res_terracotta_highrise"},
    "w1467917222": {"name": "建发璟院中排西楼", "height_m": 54.0, "levels": 18, "tier": "corridor", "style": "res_terracotta_highrise"},
    "w1467917224": {"name": "建发璟院东侧高层", "height_m": 51.0, "levels": 17, "tier": "corridor", "style": "res_terracotta_highrise"},
    "w1467917225": {"name": "建发璟院东南配楼", "height_m": 42.0, "levels": 13, "tier": "corridor", "style": "soho_white_grid"},
    # Dahongmen / Jiujingzhuang Garment & E-Commerce Trade Plazas (`F06-JJ`, `F06-BF`)
    "w1025404985": {"name": "大红门京温福成服装商贸城", "height_m": 32.0, "levels": 7, "tier": "corridor", "style": "mall_warm_stone"},
    "w1025443576": {"name": "诚盛德国际电商商贸园", "height_m": 24.0, "levels": 5, "tier": "corridor", "style": "office_stone_glass"},
    "w865293350": {"name": "和义西里建材商贸城", "height_m": 11.5, "levels": 2, "tier": "corridor", "style": "mall_warm_stone"},
    "w865293351": {"name": "和义西里生鲜市场", "height_m": 9.8, "levels": 2, "tier": "corridor", "style": "mall_warm_stone"},
    # Metro Depot low-rise halls (capped realistically at 8.5-10.5m)
    "w1254184662": {"name": "新宫车辆段运用库", "height_m": 9.5, "levels": 2, "tier": "fabric", "style": "industrial_shed"},
    "w1254184663": {"name": "新宫车辆段联检库", "height_m": 9.5, "levels": 2, "tier": "fabric", "style": "industrial_shed"},
    "w1254184664": {"name": "新宫车辆段工程车库", "height_m": 8.5, "levels": 2, "tier": "fabric", "style": "industrial_shed"},
}


def rect_poly(cx: float, cy: float, w: float, d: float, angle_deg: float = 0.0) -> s.Polygon:
    b = s.box(cx - w * 0.5, cy - d * 0.5, cx + w * 0.5, cy + d * 0.5)
    return shp_rotate(b, angle_deg, origin=(cx, cy)) if abs(angle_deg) > 1e-4 else b


def is_underground_feature(tags: Dict[str, Any]) -> bool:
    """CRITICAL OSM FILTER: Never extrude underground metro stations or tunnels onto surface roads."""
    if tags.get("location") == "underground":
        return True
    if str(tags.get("layer", "")).strip().startswith("-"):
        return True
    if tags.get("tunnel") in ("yes", "building_passage", "culvert"):
        return True
    return False


def synthesize_missing_abp_buildings() -> List[Dict[str, Any]]:
    """Synthesize streetview-verified ABP detached HQ cubes & Fengke corridor towers missing from OSM."""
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

    # 1. ABP Western & Northern Detached 6-8F Corporate Headquarters Grid (Zones 3, 6, 7, 8, 16, 17, 18)
    #    Fills the real orthogonal ABP grid seen in `BEV_01`, `BEV_03`, `S18_facade`, `F04-AB`, `F04-MG`, `F04-QT`!
    abp_grid_specs = [
        # West of Guangchang S 2nd Rd (`总部基地七区 / 八区 / 三区外延`)
        ("syn_abp_z7_01", "总部基地七区1号楼", -15278.0, -9858.0, 24.0, 21.0, -26.0, 25.5, 7),
        ("syn_abp_z7_02", "总部基地七区2号楼", -15318.0, -9834.0, 24.0, 21.0, -26.0, 25.5, 7),
        ("syn_abp_z7_03", "总部基地七区3号楼", -15358.0, -9810.0, 24.0, 21.0, -26.0, 28.5, 8),
        ("syn_abp_z7_04", "总部基地七区5号楼", -15255.0, -9904.0, 25.0, 22.0, -26.0, 25.5, 7),
        ("syn_abp_z7_05", "总部基地七区6号楼", -15298.0, -9882.0, 25.0, 22.0, -26.0, 25.5, 7),
        ("syn_abp_z3_01", "总部基地三区6号楼", -15268.0, -9732.0, 24.0, 21.0, -28.0, 26.0, 7),
        ("syn_abp_z3_02", "总部基地三区7号楼", -15312.0, -9705.0, 24.0, 21.0, -28.0, 26.0, 7),
        ("syn_abp_z3_03", "总部基地三区8号楼", -15226.0, -9710.0, 23.0, 20.5, -28.0, 26.0, 7),
        ("syn_abp_z3_04", "总部基地三区9号楼", -15188.0, -9686.0, 23.0, 20.5, -28.0, 26.0, 7),
        ("syn_abp_z3_05", "总部基地三区10号楼", -15152.0, -9662.0, 24.0, 21.0, -28.0, 29.0, 8),
        # East of Guangchang S 2nd Rd (`总部基地五区北排 & 十七区 / 十八区` toward Fengke)
        ("syn_abp_z5_n1", "总部基地五区北1楼", -15092.0, -9696.0, 24.0, 21.0, -28.0, 26.5, 7),
        ("syn_abp_z5_n2", "总部基地五区北2楼", -15062.0, -9664.0, 24.0, 21.0, -28.0, 26.5, 7),
        ("syn_abp_z17_1", "总部基地十七区1号楼", -14885.0, -9825.0, 26.0, 22.0, -12.0, 27.0, 7),
        ("syn_abp_z17_2", "总部基地十七区2号楼", -14842.0, -9832.0, 26.0, 22.0, -12.0, 27.0, 7),
        ("syn_abp_z17_3", "总部基地十七区3号楼", -14798.0, -9838.0, 26.0, 22.0, -12.0, 29.5, 8),
        ("syn_abp_z17_4", "总部基地十七区5号楼", -14878.0, -9778.0, 25.0, 21.0, -12.0, 26.5, 7),
        ("syn_abp_z17_5", "总部基地十七区6号楼", -14834.0, -9784.0, 25.0, 21.0, -12.0, 26.5, 7),
        ("syn_abp_z18_1", "总部基地十八区1号楼", -14882.0, -9918.0, 26.0, 22.0, -8.0, 26.5, 7),
        ("syn_abp_z18_2", "总部基地十八区2号楼", -14835.0, -9922.0, 26.0, 22.0, -8.0, 26.5, 7),
        ("syn_abp_z18_3", "总部基地十八区3号楼", -14788.0, -9925.0, 26.0, 22.0, -8.0, 29.5, 8),
        ("syn_abp_z16_1", "总部基地十六区1号楼", -14720.0, -9842.0, 28.0, 23.0, 0.0, 31.0, 8),
        ("syn_abp_z16_2", "总部基地十六区2号楼", -14672.0, -9842.0, 28.0, 23.0, 0.0, 31.0, 8),
        ("syn_abp_z16_3", "总部基地十六区3号楼", -14624.0, -9842.0, 28.0, 23.0, 0.0, 31.0, 8),
        ("syn_abp_z16_4", "总部基地十六区5号楼", -14540.0, -9845.0, 28.0, 23.0, 0.0, 28.0, 7),
        ("syn_abp_z16_5", "总部基地十六区6号楼", -14488.0, -9845.0, 28.0, 23.0, 0.0, 28.0, 7),
    ]
    for sid, nm, cx, cy, w, d, ang, h, lv in abp_grid_specs:
        add(sid, nm, rect_poly(cx, cy, w, d, ang), h, lv, "abp_stone_cube")

    # 2. Northern ABP High-Rise Landmark Towers along Guangchang S 2nd Rd (`F04-QT-F/R` & `F04-MG-F` skyline!)
    add("syn_abp_north_rotunda", "总部基地北区弧冠大厦", rect_poly(-15035.0, -9568.0, 34.0, 28.0, -25.0), 64.0, 16, "cbd_glass_silver")
    add("syn_abp_east_dark_hq", "玛雅国际大厦", rect_poly(-14765.0, -9918.0, 36.0, 26.0, -8.0), 54.0, 13, "cbd_glass_dark")

    # 3. Fengke Rd North Horizon High-Rise Office Towers (`S18_axis` & `F03-ZD-F` vanishing point!)
    add("syn_fk_north_tw1", "诺德中心二期北塔A", rect_poly(-14188.0, -9085.0, 38.0, 28.0, 0.0), 74.0, 18, "cbd_glass_silver")
    add("syn_fk_north_tw2", "诺德中心二期北塔B", rect_poly(-14058.0, -9078.0, 38.0, 28.0, 0.0), 68.0, 17, "office_stone_glass")

    return synth


def synthesize_missing_nyxg_buildings() -> List[Dict[str, Any]]:
    """Synthesize streetview-verified Xingong East SOHO / residential & Nanyuan Heyi / Dahongmen buildings."""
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

    # 1. Xingong North-of-Huaifang-South-Rd Terracotta High-Rise Residential Row (`F05-XG-F` & `F05-DM-F` left skyline!)
    for idx, (cx, cy) in enumerate(((-8242.0, -10688.0), (-8192.0, -10688.0), (-8142.0, -10688.0), (-7882.0, -10690.0))):
        add(f"syn_xg_north_res_{idx}", f"建发璟院临街{idx+1}号楼", rect_poly(cx, cy, 38.0, 16.5, 1.0), 54.0, 18, "res_terracotta_highrise")

    # 2. Xingong East SOHO / Commercial Apartment Towers East of Renjiazhuang Rd (`F05-DM-F` background!)
    add("syn_xg_east_soho1", "新宫万达东SOHO公寓A座", rect_poly(-7862.0, -10775.0, 42.0, 22.0, 0.0), 56.0, 15, "soho_white_grid")
    add("syn_xg_east_soho2", "新宫万达东SOHO公寓B座", rect_poly(-7860.0, -10838.0, 42.0, 22.0, 0.0), 52.0, 14, "soho_white_grid")
    # Huaifang West Rd West-Side Commercial Office Tower (`F05-NK-R` upper-left glass cube!)
    add("syn_xg_west_glass_hq", "新宫西路科创玻璃写字楼", rect_poly(-8352.0, -10936.0, 28.0, 24.0, 7.0), 46.0, 11, "cbd_glass_silver")

    # 3. Nanyuan Heyi Dongli & Heyi Xili 1990s 6-Story Red-and-White Residential Slabs (`F01-JM-F/R`, `F02-HY-F/R`, `S16_axis`)
    heyi_slabs = [
        # Heyi Dongli Zone 4 North 15/16号楼 behind peach compound gate (`F01-JM-F/R` right courtyard!)
        ("syn_hy_jm_15", "和义东里四区15号楼", -5112.0, -10408.0, 54.0, 14.5, 18.8, 6),
        ("syn_hy_jm_16", "和义东里四区16号楼", -5110.0, -10438.0, 54.0, 14.5, 18.8, 6),
        ("syn_hy_jm_17", "和义东里四区17号楼", -5122.0, -10474.0, 48.0, 14.5, 18.8, 6),
        # Heyi Xili west of Nanyuan Rd (`F01-TL-F` & `S16_axis` west background!)
        ("syn_hy_xl_01", "和义西里北1号楼", -5264.0, -10398.0, 52.0, 15.0, 19.2, 6),
        ("syn_hy_xl_02", "和义西里北2号楼", -5266.0, -10436.0, 52.0, 15.0, 19.2, 6),
        ("syn_hy_xl_03", "和义西里中1号楼", -5262.0, -10552.0, 54.0, 15.0, 19.2, 6),
        ("syn_hy_xl_04", "和义西里中2号楼", -5260.0, -10592.0, 54.0, 15.0, 19.2, 6),
        ("syn_hy_xl_05", "和义西里南1号楼", -5248.0, -10855.0, 54.0, 15.0, 19.2, 6),
        ("syn_hy_xl_06", "和义西里南2号楼", -5245.0, -10945.0, 54.0, 15.0, 19.2, 6),
        # Heyi South East slabs (`F02-HY-F/R` south of supermarket)
        ("syn_hy_se_01", "和义东里南区1号楼", -5095.0, -11035.0, 56.0, 15.0, 19.0, 6),
        ("syn_hy_se_02", "和义东里南区2号楼", -5092.0, -11076.0, 56.0, 15.0, 19.0, 6),
        ("syn_hy_se_03", "和义东里南区3号楼", -5088.0, -11120.0, 56.0, 15.0, 19.0, 6),
    ]
    for sid, nm, cx, cy, w, d, h, lv in heyi_slabs:
        add(sid, nm, rect_poly(cx, cy, w, d, 0.0), h, lv, "res_heyi_red_white")

    # 4. Dahongmen / Jiujingzhuang Garment & E-Commerce Trade Plazas (`F06-JJ-F/R`, `F06-BF-F/R`)
    add("syn_dhm_trade_w1", "久敬庄西商贸物流大厦", rect_poly(-5315.0, -9775.0, 92.0, 38.0, -2.0), 24.5, 5, "mall_warm_stone")
    add("syn_dhm_trade_e1", "大红门福成服装商贸广场", rect_poly(-5118.0, -9695.0, 78.0, 36.0, -2.0), 28.0, 6, "office_stone_glass")
    add("syn_dhm_trade_n1", "京温国际服装城南座", rect_poly(-5135.0, -9335.0, 86.0, 40.0, 0.0), 34.0, 8, "mall_warm_stone")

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

    # Metro depot / railway maintenance sheds
    if sub in ("garages", "industrial", "warehouse", "roof") or any(k in nm for k in ("库", "变电", "泵房", "锅炉", "车库", "污水")):
        h = raw_h or (raw_lv * 4.5 if 1 <= raw_lv <= 3 else 9.2)
        return {"name": nm, "height_m": round(min(14.0, max(5.5, h)), 1), "levels": max(1, int(round(h / 4.5))), "tier": "fabric", "hero_kind": "", "style": "industrial_shed"}

    # ABP Detached Corporate Headquarters Cubes (`E in [-15600..-14450], N in [-10020..-9550]`, area `180..1250 m²`)
    if -15600.0 <= cx <= -14450.0 and -10020.0 <= cy <= -9550.0 and 160.0 <= area <= 1350.0 and sub != "apartments":
        lv = int(raw_lv) if raw_lv >= 4 else (6 + (int(osm_id[1:] or "0") % 3))
        h = raw_h if raw_h >= 15.0 else lv * 3.72
        return {"name": nm or "总部基地独栋办公楼", "height_m": round(float(h), 1), "levels": lv, "tier": "corridor", "hero_kind": "", "style": "abp_stone_cube"}

    # Heyi 1990s 6-Story Red-and-White Residential Slabs (`E in [-5950..-4800], N in [-11350..-10250]`)
    if -5950.0 <= cx <= -4800.0 and -11350.0 <= cy <= -10250.0 and sub in ("apartments", "residential", "yes") and 260.0 <= area <= 1950.0 and "市场" not in nm and "大厦" not in nm:
        lv = int(raw_lv) if raw_lv >= 4 else 6
        h = raw_h if raw_h >= 12.0 else lv * 3.05
        near_ny = -5420.0 <= cx <= -4980.0
        return {"name": nm or "和义社区六层板楼", "height_m": round(float(h), 1), "levels": lv, "tier": "corridor" if near_ny else "fabric", "hero_kind": "", "style": "res_heyi_red_white"}

    near_corridor = (
        (-14400.0 <= cx <= -13820.0 and -10050.0 <= cy <= -9050.0)   # Fengke Rd Skyscraper Corridor
        or (-15450.0 <= cx <= -14750.0 and -9960.0 <= cy <= -9620.0) # ABP Core Matrix
        or (-8500.0 <= cx <= -7820.0 and -11200.0 <= cy <= -10550.0) # Xingong Wanda & Huaifang West Rd
        or (-5580.0 <= cx <= -4950.0 and -11350.0 <= cy <= -9150.0)  # Nanyuan Rd BRT1 South Axis
    )

    if sub in ("retail", "mall") or any(k in nm for k in ("购物", "商场", "超市", "市场", "商贸", "春风里")):
        style = "mall_warm_stone"
        h = raw_h or (raw_lv * 4.6 if raw_lv >= 2 else (24.0 if area >= 2200.0 else 13.5))
    elif any(k in nm for k in ("大厦", "中心", "国际", "金融", "广场", "科技", "总部", "集团", "电商")) or (
        -14420.0 <= cx <= -13780.0 and area >= 900.0 and sub not in ("apartments", "residential")
    ):
        styles = ("cbd_glass_silver", "cbd_glass_dark", "office_stone_glass")
        style = styles[int(osm_id[1:] or "0") % len(styles)]
        if raw_h >= 8.0:
            h = raw_h
        elif raw_lv >= 3:
            h = raw_lv * 4.0
        elif -14380.0 <= cx <= -13820.0:
            h = rng.uniform(42.0, 68.0)
        else:
            h = rng.uniform(32.0, 54.0)
    else:
        palette_choices = ("res_warm_beige", "res_terracotta_highrise", "res_heyi_red_white")
        style = palette_choices[int(osm_id[1:] or "0") % len(palette_choices)]
        if raw_h >= 4.0:
            h = raw_h
        elif raw_lv >= 3:
            h = raw_lv * 3.05
        elif area < 160.0:
            h = rng.uniform(5.0, 8.5)
        elif area < 950.0 and cx < -7400.0:
            h = rng.uniform(36.0, 52.0)  # Modern Fengtai/Xingong high-rise residential apartments
        else:
            h = rng.uniform(18.5, 28.0)

    lv = max(1, int(round(h / (3.95 if "cbd" in style or "office" in style else 3.1))))
    tier = "corridor" if (h >= 36.0 or (near_corridor and area >= 260.0)) else "fabric"
    return {
        "name": nm,
        "height_m": round(float(h), 1),
        "levels": lv,
        "tier": tier,
        "hero_kind": "",
        "style": style,
    }


def _compile_single_hub(
    hub_key: str,
    bounds: Sequence[float],
    margin: float,
    synth_buildings: Sequence[Dict[str, Any]],
    bespoke_keepouts: s.Geometry,
    seed_tag: str,
) -> Dict[str, Any]:
    x0, y0, x1, y1 = [float(v) for v in bounds]
    rng = Random(seed_tag)
    clip_box = s.box(x0 - margin, y0 - margin, x1 + margin, y1 + margin)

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

    roads: List[Dict[str, Any]] = []
    road_buffers = []
    osm_buildings: List[Dict[str, Any]] = []
    osm_polys_for_clash = []
    skipped_underground = 0

    for kind, sub, osm_id, ts, blob in rows:
        tags = json.loads(ts)
        if is_underground_feature(tags):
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
            if poly.is_empty or poly.area < 22.0:
                continue
            if not bespoke_keepouts.is_empty and bespoke_keepouts.intersects(poly.centroid):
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
            osm_polys_for_clash.append(poly.buffer(0.9))

    road_keepout = s.union_all(road_buffers) if road_buffers else s.Polygon()
    existing_keepout = (s.union_all(osm_polys_for_clash) if osm_polys_for_clash else s.Polygon()).union(bespoke_keepouts)

    synth_kept: List[Dict[str, Any]] = []
    for sb in synth_buildings:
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
        existing_keepout = existing_keepout.union(best_poly.buffer(0.9))

    all_buildings = osm_buildings + synth_kept
    return {
        "hub": hub_key,
        "bounds_xy_m": [x0, y0, x1, y1],
        "clip_box": clip_box,
        "roads": roads,
        "buildings": all_buildings,
        "counts": {
            "roads": len(roads),
            "osm_buildings": len(osm_buildings),
            "synthesized_buildings": len(synth_kept),
            "total_plan_buildings": len(all_buildings),
            "skipped_underground": skipped_underground,
        },
    }


def render_split_bev_master_plan_png(
    out_png: Path,
    abp_plan: Dict[str, Any],
    nyxg_plan: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Render 1920x1080 Split Two-Panel BEV Master Plan (`Left = fengtai-abp-master`, `Right = nanyuan-xingong-master`)."""
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (15, 21, 28))
    dr = ImageDraw.Draw(img)

    try:
        font_hd = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16)
        font_sub = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 13)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 11)
    except Exception:
        font_hd = font_sub = font_sm = ImageFont.load_default()

    pt_file = OUT_ROOT / "panoid_truth.json"
    pano_recs = json.loads(pt_file.read_text(encoding="utf-8"))["records"] if pt_file.is_file() else {}

    panel_specs = [
        {
            "id": "fengtai-abp-master",
            "title": "LEFT PANEL · FENGTAI SCIENCE PARK & ABP HQ MATRIX (2.35×1.50 km)",
            "px_rect": (14, 82, 952, 1062),
            "world_box": (-16140.0, -10390.0, -13710.0, -8810.0),
            "plan": abp_plan,
            "parks": [
                (-15195, -9795, -15060, -9620),
                (-14550, -9580, -14360, -9380),
            ],
            "heroes": [
                ("丰科万达广场", [(-14084, -9862), (-13865, -9862), (-13865, -9633), (-14084, -9633)]),
                ("金丰能源中心", [(-14084, -9555), (-13992, -9555), (-13992, -9400), (-14084, -9400)]),
                ("中铁建工集团", [(-14055, -9270), (-13877, -9270), (-13877, -9189), (-14055, -9189)]),
                ("诺德·汉威双子群", [(-14270, -9960), (-14156, -9960), (-14156, -9265), (-14270, -9265)]),
                ("ABP 独栋总部矩阵", [(-15355, -9895), (-14950, -9895), (-14950, -9705), (-15355, -9705)]),
            ],
            "corridor_line": [(-14114, -10350), (-14122, -9608), (-14116, -8850)],
        },
        {
            "id": "nanyuan-xingong-master",
            "title": "RIGHT PANEL · HUAIFANG XINGONG WANDA & NANYUAN BRT1 SOUTH AXIS (4.20×2.50 km)",
            "px_rect": (968, 82, 1906, 1062),
            "world_box": (-8950.0, -11650.0, -4650.0, -9050.0),
            "plan": nyxg_plan,
            "parks": [
                (-6950, -10850, -6150, -10050),  # 槐房万亩森林湿地公园 / 南苑森林湿地绿芯
                (-5190, -9620, -4960, -9440),    # 久敬庄公园
            ],
            "heroes": [
                ("北京槐房万达广场", [(-8214, -10967), (-7940, -10967), (-7940, -10730), (-8214, -10730)]),
                ("新宫地铁枢纽广场", [(-8310, -11045), (-8235, -11045), (-8235, -10955), (-8310, -10955)]),
                ("南苑路BRT1走廊&电车网", [(-5225, -11220), (-5140, -11220), (-5185, -9350), (-5245, -9350)]),
                ("和义超市与六层红白住区", [(-5142, -10995), (-5042, -10995), (-5042, -10510), (-5142, -10510)]),
                ("国际电商/大红门商贸城", [(-5552, -9606), (-5302, -9606), (-5302, -9195), (-5552, -9195)]),
            ],
            "corridor_line": [(-5160, -11580), (-5175, -10585), (-5206, -9850), (-5242, -9120)],
        },
    ]

    viewport_mappings: List[Dict[str, Any]] = []

    for ps in panel_specs:
        px0, py0, px1, py1 = ps["px_rect"]
        pw, ph = px1 - px0, py1 - py0
        vx0, vy0, vx1, vy1 = ps["world_box"]
        dr.rectangle([(px0, py0), (px1, py1)], fill=(19, 27, 36), outline=(66, 98, 128), width=2)

        pad_in = 24.0
        sc = min((pw - 2 * pad_in) / (vx1 - vx0), (ph - 2 * pad_in) / (vy1 - vy0))
        ox = 0.5 * (px0 + px1) - 0.5 * (vx0 + vx1) * sc
        oy = 0.5 * (py0 + py1) + 0.5 * (vy0 + vy1) * sc

        def w2p(x: float, y: float) -> Tuple[float, float]:
            return (ox + x * sc, oy - y * sc)

        # Record exact ENU bounds corresponding to full image normalized UV for interactive HTML pins
        enu_at_px0 = (px0 - ox) / sc
        enu_at_px1 = (px1 - ox) / sc
        enu_at_py1 = (oy - py1) / sc
        enu_at_py0 = (oy - py0) / sc
        viewport_mappings.append(
            {
                "id": ps["id"],
                "u_range": [round(px0 / W, 5), round(px1 / W, 5)],
                "v_range": [round(py0 / H, 5), round(py1 / H, 5)],
                "enu_box": [round(enu_at_px0, 2), round(enu_at_py1, 2), round(enu_at_px1, 2), round(enu_at_py0, 2)],
            }
        )

        # 500m grid
        gx_start = int(math.ceil(vx0 / 500.0)) * 500
        for gx in range(gx_start, int(vx1) + 1, 500):
            ax, _ = w2p(gx, vy0)
            if px0 + 4 < ax < px1 - 36:
                dr.line([(ax, py0 + 28), (ax, py1 - 4)], fill=(29, 40, 52), width=1)
                dr.text((ax + 3, py1 - 18), f"E={gx}", fill=(88, 112, 136), font=font_sm)
        gy_start = int(math.ceil(vy0 / 500.0)) * 500
        for gy in range(gy_start, int(vy1) + 1, 500):
            _, ay = w2p(vx0, gy)
            if py0 + 32 < ay < py1 - 18:
                dr.line([(px0 + 4, ay), (px1 - 4, ay)], fill=(29, 40, 52), width=1)
                dr.text((px0 + 8, ay - 14), f"N={gy}", fill=(88, 112, 136), font=font_sm)

        # Parks
        for pk in ps["parks"]:
            a = w2p(pk[0], pk[3])
            b = w2p(pk[2], pk[1])
            dr.rectangle([a, b], fill=(26, 58, 42))

        # Roads
        for r in ps["plan"]["roads"]:
            w_px = max(1, int(round(r["half_width_m"] * 2.0 * sc)))
            col = (80, 94, 110) if r["subtype"] in ("motorway", "trunk", "primary", "secondary") else (49, 59, 71)
            for part in s.get_parts(r["geom"]):
                if part.geom_type == "LineString" and len(part.coords) >= 2:
                    pts = [(max(px0 + 2, min(px1 - 2, w2p(x, y)[0])), max(py0 + 28, min(py1 - 2, w2p(x, y)[1]))) for x, y in part.coords]
                    dr.line(pts, fill=col, width=w_px)

        # Highlight main BRT / Skyscraper axis line
        dr.line([w2p(x, y) for x, y in ps["corridor_line"]], fill=(46, 152, 224), width=3)

        # Buildings
        for b in ps["plan"]["buildings"]:
            col = (94, 136, 176) if b["tier"] == "corridor" else (60, 74, 90)
            outline = (122, 160, 196) if b["tier"] == "corridor" else (78, 94, 112)
            for part in s.get_parts(b["poly"]):
                if part.geom_type == "Polygon":
                    pts = [w2p(x, y) for x, y in list(part.exterior.coords)]
                    if len(pts) >= 3 and all(px0 <= p[0] <= px1 and py0 <= p[1] <= py1 for p in pts):
                        dr.polygon(pts, fill=col, outline=outline)

        # Tier-1 Hero Footprints
        for hname, hring in ps["heroes"]:
            pts = [w2p(x, y) for x, y in hring]
            dr.polygon(pts, fill=(224, 146, 48), outline=(255, 232, 164))
            cx_h = sum(p[0] for p in pts) / len(pts)
            cy_h = sum(p[1] for p in pts) / len(pts)
            dr.text((cx_h - 36, cy_h - 7), hname, fill=(255, 248, 220), font=font_sm)

        # Calibrated Panoid Stations
        arrow_m = 65.0 if ps["id"] == "fengtai-abp-master" else 110.0
        for sid, r in pano_recs.items():
            ex, ey = float(r["enu_m"][0]), float(r["enu_m"][1])
            if not (vx0 <= ex <= vx1 and vy0 <= ey <= vy1):
                continue
            px, py = w2p(ex, ey)
            hdg = math.radians(float(r["heading_deg"]))
            qx, qy = w2p(ex + arrow_m * math.sin(hdg), ey + arrow_m * math.cos(hdg))
            is_hold = bool(r.get("is_holdout"))
            c_dot = (255, 72, 96) if is_hold else (58, 238, 178)
            dr.line([(px, py), (qx, qy)], fill=c_dot, width=2)
            rad = 5 if is_hold else 4
            dr.ellipse((px - rad, py - rad, px + rad, py + rad), fill=c_dot, outline=(12, 16, 22))
            if is_hold or sid.endswith(("_axis", "_facade", "-F")):
                lbl = f"[HO] {sid}" if is_hold else sid
                dr.text((px + 6, py - 8), lbl, fill=c_dot, font=font_sm)

        # Panel header banner
        dr.rectangle([(px0, py0), (px1, py0 + 28)], fill=(25, 38, 52), outline=(66, 98, 128))
        dr.text((px0 + 10, py0 + 5), ps["title"], fill=(234, 244, 252), font=font_sub)

    # Top global title bar
    dr.rectangle([(14, 12), (1906, 70)], fill=(13, 19, 27), outline=(74, 110, 146))
    dr.text((26, 18), "BEIJING FENGTAI DUAL-HUB UNIFIED 5-LAYER BEV MASTER PLAN (OSM GIS + 54 CALIBRATED PANOIDS)", fill=(240, 246, 252), font=font_hd)
    dr.text(
        (26, 44),
        "Gold = Tier-1 Bespoke Landmarks & BRT1 Stations | Blue = Tier-2 Corridor | Green = Calibrated Panoids | Red = Blind Holdouts (F03-ZD-R & F01-TL-R) | Co-loaded West: fushi-brt & tiancun",
        fill=(168, 198, 224),
        font=font_sm,
    )

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return viewport_mappings


def compile_fengtai_master_plans(out_rev_dir: Path | None = None) -> Dict[str, Any]:
    rev_dir = out_rev_dir if out_rev_dir is not None else REV_DIR
    rev_dir.mkdir(parents=True, exist_ok=True)

    # Keepouts where `landmarks_fengtai.py` builds 1:1 bespoke architecture & courtyards
    abp_keepouts = s.union_all([
        s.box(-14092.0, -9866.0, -13862.0, -9624.0),  # Fengtai Wanda Plaza + Metro Line 9 Exits
        s.box(-14088.0, -9558.0, -13990.0, -9396.0),  # Jinfeng Energy Center
        s.box(-14066.0, -9272.0, -13875.0, -9186.0),  # China Railway Construction Group HQ
        s.box(-14275.0, -9962.0, -14152.0, -9242.0),  # Hanwei Zones 2/3/4 & Nuode Center front towers
        s.box(-15258.0, -9886.0, -15080.0, -9745.0),  # ABP Waihuan West Rd x Guangchang S 2nd Rd bespoke HQ cluster
        s.box(-15010.0, -9860.0, -14964.0, -9830.0),  # ABP Zone 9 North Gate + Building 8 (`F04-MG-F/R`)
    ])

    nyxg_keepouts = s.union_all([
        s.box(-8218.0, -10972.0, -7938.0, -10724.0),  # Beijing Huaifang Wanda Plaza (`w705955724`)
        s.box(-8286.0, -11005.0, -8235.0, -10955.0),  # Metro Xingong Station Exit B Plaza
        s.box(-5136.0, -10992.0, -5068.0, -10880.0),  # Heyi 3F Supermarket + North 6F Residential & Blue Corner Shop (`F02-HY`)
        s.box(-5148.0, -10640.0, -5036.0, -10510.0),  # Heyi Dongli BRT East Frontage Slabs (`S16_axis`, `F01-BR`)
        s.box(-5554.0, -9608.0, -5264.0, -9478.0),    # International E-Commerce Plaza (`国际电商大厦`, `F06-BF`)
    ])

    abp_plan = _compile_single_hub(
        "fengtai-abp-master",
        ABP_BOUNDS,
        margin=36.0,
        synth_buildings=synthesize_missing_abp_buildings(),
        bespoke_keepouts=abp_keepouts,
        seed_tag="Fengtai-ABP-Master-2026",
    )
    nyxg_plan = _compile_single_hub(
        "nanyuan-xingong-master",
        NY_XG_BOUNDS,
        margin=36.0,
        synth_buildings=synthesize_missing_nyxg_buildings(),
        bespoke_keepouts=nyxg_keepouts,
        seed_tag="Nanyuan-Xingong-Master-2026",
    )

    bev_panels = render_split_bev_master_plan_png(OUT_ROOT / "bev_master_plan.png", abp_plan, nyxg_plan)

    meta = {
        "packages": {
            "fengtai-abp-master": {
                "bounds_xy_m": ABP_BOUNDS,
                "counts": abp_plan["counts"],
            },
            "nanyuan-xingong-master": {
                "bounds_xy_m": NY_XG_BOUNDS,
                "counts": nyxg_plan["counts"],
            },
        },
        "bev_panels": bev_panels,
    }
    (rev_dir / "master_plan_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"meta": meta, "abp": abp_plan, "nyxg": nyxg_plan}


if __name__ == "__main__":
    res = compile_fengtai_master_plans()
    print("[FENGTAI BEV PLAN OK]", json.dumps(res["meta"], ensure_ascii=False))
