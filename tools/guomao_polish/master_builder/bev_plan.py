"""Layer 1 of Greater Guomao (`BeijingGuomao`) 5-Layer Reconstruction:
Unified `4.0 x 3.5 km` Greater Guomao CBD Master BEV Plan (`E in [-1650..2350], N in [-1850..1650]`).

1. Loads all real OSM road centerlines, waterways, parks, and ~1,850 building footprints from
   `outputs/beijing_city/source.sqlite` in Guomao ENU (`origin_wgs84 = [39.9105, 116.4565]`).
2. Assigns exact physical heights, floor counts, and architectural styles (`EXACT_OSM_SPECS`)
   to all core & four-direction CBD landmarks — fixing OSM `building:levels=1` data bugs on
   BRTV (`239m`), Taikang (`216m`), Zhongfu cylindrical tower (`118m`), Reignwood copper-rose
   arch (`88m`), all 18 Jianwai SOHO East/West white towers, Kerry Centre twins (`132m`),
   Guanghualu 6F brick-red apartments + China Resources 16F white block, SKP & Huamao 3 towers!
3. Synthesizes missing real-world infill footprints verified across `GM-01..10` & `SV01..21`
   (such as China World Mall South-East Hermès & stone podium wing, BRTV 239m tower massing,
   and Guanghua Rd north frontage blocks), clipped cleanly against OSM carriageways.
4. Exports `outputs/guomao_polish/rev_01_master/master_plan.json` and renders high-resolution
   2D GIS + Panoid Master Plan `outputs/guomao_polish/bev_master_plan.png` (`1920x1080`).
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
OUT_ROOT = REPO_ROOT / "outputs" / "guomao_polish"
REV_SUBDIR = "rev_03_polish"
REV_DIR = OUT_ROOT / REV_SUBDIR

# Unified 4.0 x 3.5 km Greater Guomao Master Bounds (covers Core CBD + The Place + Parkview Green +
# Jingguang/WFC + Wanda/Gemdale + Beijing SKP/Huamao + Tonghui River/Qingfeng Park + Shuangjing North)
MASTER_BOUNDS = [-1650.0, -1850.0, 2350.0, 1650.0]

ROAD_HALF_WIDTH = {
    "motorway": 14.0,
    "motorway_link": 5.8,
    "trunk": 13.0,
    "trunk_link": 5.5,
    "primary": 12.0,
    "primary_link": 5.2,
    "secondary": 9.2,
    "secondary_link": 4.6,
    "tertiary": 7.0,
    "residential": 4.8,
    "living_street": 3.8,
    "unclassified": 5.2,
    "service": 3.4,
}

# Bespoke Hero OSM IDs skipped from generic Tier-2/3 extrusion because `landmarks_guomao.py` builds full 3D bespoke architecture
HERO_SKIP_OSM_IDS = {
    # 1. China Zun (528m)
    "w599547918",
    # 2. CCTV (234m) & TVCC (159m)
    "r7820447", "w547523486", "w547523487", "w548126516", "w548126517", "w116944495",
    # 3. CWTC 3A (330m), 3B (296m), Phase 1/2 (155m), China World Mall & Hotel & Subway E1
    "w116944490", "w916885302", "w33459526", "w233523270", "w481646089", "w481646090",
    "w660651176", "w660651174", "w660651177", "w156061546", "w33459419",
    "w233523272", "w479407952", "w1147437713", "w1147437717", "w1147437714", "w1147872449", "w1147872448",
    # 4. Beijing Yintai Centre (250m + 2x186m)
    "w916885301", "w226280808", "w226280809", "w226280805", "w226280804",
    # 5. Core CBD Skyscraper Ring (Samsung 260m, Sunshine 228m, CP Twins 2x238m, Taikang 216m, China Life 190m, Zhongfu 118m, Kerry Twins 132m, FFC 265m, SK 133m)
    "w764434414", "w764434416", "w599547915", "w662019986", "w764434360", "w764434361",
    "w233497497", "w241504700", "w241504665", "w156297782", "w338085198", "w33459296",
    # 6. BRTV (北京广播电视台 239m)
    "w220881238", "w764434383",
    # 7. Four-Direction Expanded Landmarks: The Place, Wanda/Gemdale, Jingguang 209m, WFC Twins, Parkview Green, Beijing SKP & Huamao
    "w233513050", "w116944494", "w233513051", "w233513052", "w233513053", "w233513054",
    "w295949274", "w764431903", "w295949273",
    "w156297781", "w156297789",
    "w156297801",
    "w289331432", "w289331433", "w289331434", "w289331435", "w289331436",
    "w764453125", "w764453126", "w1259094560", "w1259094561",
}

# Exact physical heights & architectural styles for Jianwai SOHO (all 18 towers + villas!) and major named corridor buildings
EXACT_OSM_SPECS: Dict[str, Dict[str, Any]] = {
    # Jianwai SOHO West Zone (`建外SOHO西区 10..18号楼`, exact real footprints!)
    "w337129536": {"name": "建外SOHO西区10号楼", "height_m": 88.0, "levels": 26, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w337129537": {"name": "建外SOHO西区11号楼", "height_m": 94.0, "levels": 28, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w337129538": {"name": "建外SOHO西区12号楼", "height_m": 98.0, "levels": 29, "tier": "hero", "hero_kind": "jianwai_soho_bldg12", "style": "soho_white_grid"},
    "w337129535": {"name": "建外SOHO西区13号楼", "height_m": 92.0, "levels": 27, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w337129534": {"name": "建外SOHO西区14号楼", "height_m": 98.0, "levels": 29, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w337129539": {"name": "建外SOHO西区15号楼", "height_m": 82.0, "levels": 24, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w337129540": {"name": "建外SOHO西区16号楼", "height_m": 86.0, "levels": 25, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w481646128": {"name": "建外SOHO西区17号楼", "height_m": 56.0, "levels": 16, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w481646129": {"name": "建外SOHO西区18号楼", "height_m": 54.0, "levels": 15, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    # Jianwai SOHO East Zone (`建外SOHO东区 1..9号楼 + A/B座 + Villa 5/6/8/9`)
    "w233513057": {"name": "建外SOHO东区1号楼", "height_m": 98.0, "levels": 30, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w233513060": {"name": "建外SOHO东区2号楼", "height_m": 100.0, "levels": 31, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w233513056": {"name": "建外SOHO东区3号楼", "height_m": 96.0, "levels": 29, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w233513064": {"name": "建外SOHO东区4号楼", "height_m": 98.0, "levels": 30, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w233513059": {"name": "建外SOHO东区5号楼", "height_m": 102.0, "levels": 31, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w233513058": {"name": "建外SOHO东区6号楼", "height_m": 96.0, "levels": 29, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w233513061": {"name": "建外SOHO东区7号楼", "height_m": 98.0, "levels": 30, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w1016685335": {"name": "建外SOHO东区8号楼", "height_m": 100.0, "levels": 31, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w233513055": {"name": "建外SOHO东区9号楼", "height_m": 96.0, "levels": 29, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w233513063": {"name": "建外SOHO东区A座", "height_m": 102.0, "levels": 31, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w233513065": {"name": "建外SOHO东区B座", "height_m": 102.0, "levels": 31, "tier": "hero", "hero_kind": "jianwai_soho_tower", "style": "soho_white_grid"},
    "w337895238": {"name": "建外SOHO Villa 5", "height_m": 16.5, "levels": 4, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "w337895239": {"name": "建外SOHO Villa 6", "height_m": 16.5, "levels": 4, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "w337895240": {"name": "建外SOHO Villa 8", "height_m": 16.5, "levels": 4, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "w337895241": {"name": "建外SOHO Villa 9", "height_m": 16.5, "levels": 4, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "r13613470": {"name": "建外SOHO东区9号裙房", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "r13613471": {"name": "建外SOHO东区6号裙房", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "r13613472": {"name": "建外SOHO东区3号裙房", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "r13613473": {"name": "建外SOHO东区7号裙房", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "r13613474": {"name": "建外SOHO东区4号裙房", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "r13613475": {"name": "建外SOHO东区1号裙房", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "r13612805": {"name": "建外SOHO东区8号裙房", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "w1016752900": {"name": "建外SOHO底商6", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "w1016752901": {"name": "建外SOHO底商3", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    "w1016752906": {"name": "建外SOHO底商4", "height_m": 12.2, "levels": 3, "tier": "hero", "hero_kind": "jianwai_soho_podium", "style": "soho_white_grid"},
    # Reignwood Center (`华彬中心` copper-rose glass twin arch visible in GM-09-R!)
    "w337129533": {"name": "华彬中心", "height_m": 92.0, "levels": 23, "tier": "hero", "hero_kind": "reignwood_rose", "style": "cbd_rose_glass"},
    # Key surrounding CBD named towers (fixing missing OSM height tags!)
    "w1197842040": {"name": "北京海关大楼", "height_m": 96.0, "levels": 22, "tier": "corridor", "style": "cbd_glass_dark"},
    "w233137384": {"name": "大北窑南侧红粉商厦", "height_m": 46.0, "levels": 12, "tier": "corridor", "style": "res_terracotta_pink"},
    "w33459437": {"name": "招商局大厦", "height_m": 134.0, "levels": 33, "tier": "corridor", "style": "cbd_glass_silver"},
    "w233134832": {"name": "京汇大厦", "height_m": 112.0, "levels": 28, "tier": "corridor", "style": "cbd_glass_dark"},
    "w233091757": {"name": "梵悦108", "height_m": 138.0, "levels": 36, "tier": "corridor", "style": "cbd_glass_dark"},
    "w233136982": {"name": "中国惠普大厦", "height_m": 84.0, "levels": 20, "tier": "corridor", "style": "office_stone_glass"},
    "w233136984": {"name": "横琴人寿大厦", "height_m": 88.0, "levels": 21, "tier": "corridor", "style": "cbd_glass_silver"},
    "w233134830": {"name": "中航工业大厦", "height_m": 106.0, "levels": 25, "tier": "corridor", "style": "cbd_glass_silver"},
    "w233134827": {"name": "艾维克大厦", "height_m": 86.0, "levels": 21, "tier": "corridor", "style": "cbd_glass_dark"},
    "w371402277": {"name": "北京国际财源中心", "height_m": 108.0, "levels": 25, "tier": "corridor", "style": "cbd_glass_silver"},
    "w33459349": {"name": "大家保险大厦", "height_m": 82.0, "levels": 19, "tier": "corridor", "style": "office_stone_glass"},
    "w1206154920": {"name": "建外西配楼A", "height_m": 78.0, "levels": 19, "tier": "corridor", "style": "office_stone_glass"},
    "w1206154921": {"name": "建外西配楼B", "height_m": 82.0, "levels": 20, "tier": "corridor", "style": "office_stone_glass"},
    "w481646127": {"name": "建外SOHO西侧商业裙楼", "height_m": 22.0, "levels": 5, "tier": "corridor", "style": "mall_warm_stone"},
    "w156298332": {"name": "富尔大厦", "height_m": 112.0, "levels": 27, "tier": "corridor", "style": "cbd_glass_silver"},
    "w338147228": {"name": "北京财富中心写字楼A座", "height_m": 148.0, "levels": 36, "tier": "corridor", "style": "cbd_glass_silver"},
    "w116939989": {"name": "北京财富中心翼楼", "height_m": 124.0, "levels": 30, "tier": "corridor", "style": "cbd_glass_silver"},
    "w116939990": {"name": "财富中心御金台公寓", "height_m": 136.0, "levels": 34, "tier": "corridor", "style": "office_stone_glass"},
    "w338084085": {"name": "北京千禧大酒店", "height_m": 106.0, "levels": 26, "tier": "corridor", "style": "cbd_glass_silver"},
    "w156297794": {"name": "财富购物中心", "height_m": 24.0, "levels": 4, "tier": "corridor", "style": "mall_warm_stone"},
    "w233513049": {"name": "光华路SOHO", "height_m": 60.0, "levels": 15, "tier": "corridor", "style": "soho_white_grid"},
    "w343683104": {"name": "SOHO尚都南塔", "height_m": 104.0, "levels": 26, "tier": "corridor", "style": "cbd_glass_silver"},
    "w343683105": {"name": "SOHO尚都北塔", "height_m": 108.0, "levels": 27, "tier": "corridor", "style": "cbd_glass_silver"},
    "w156061543": {"name": "朝外SOHO", "height_m": 96.0, "levels": 24, "tier": "corridor", "style": "soho_white_grid"},
    "w156061555": {"name": "万通中心", "height_m": 116.0, "levels": 28, "tier": "corridor", "style": "cbd_glass_dark"},
    "w116944489": {"name": "汉威大厦", "height_m": 108.0, "levels": 26, "tier": "corridor", "style": "office_stone_glass"},
    "w233513045": {"name": "世纪财富中心", "height_m": 98.0, "levels": 23, "tier": "corridor", "style": "cbd_glass_silver"},
    "w295949271": {"name": "东方梅地亚中心", "height_m": 94.0, "levels": 22, "tier": "corridor", "style": "cbd_glass_dark"},
    "w786151472": {"name": "人民日报社新媒体大厦", "height_m": 180.0, "levels": 38, "tier": "corridor", "style": "cbd_glass_silver"},
    "w238923623": {"name": "世茂大厦", "height_m": 96.0, "levels": 23, "tier": "corridor", "style": "cbd_glass_dark"},
    "w345716071": {"name": "央视梅地亚服务楼", "height_m": 32.0, "levels": 7, "tier": "corridor", "style": "office_stone_glass"},
    "w764431885": {"name": "北京铜牛国际大厦", "height_m": 82.0, "levels": 19, "tier": "corridor", "style": "cbd_glass_silver"},
}


def rect_poly(cx: float, cy: float, w: float, d: float, angle_deg: float = 0.0) -> s.Polygon:
    b = s.box(cx - w * 0.5, cy - d * 0.5, cx + w * 0.5, cy + d * 0.5)
    return shp_rotate(b, angle_deg, origin=(cx, cy)) if abs(angle_deg) > 1e-4 else b


def synthesize_missing_guomao_buildings() -> List[Dict[str, Any]]:
    """Synthesize real-world Guomao corridor buildings missing from OSM (`GM-06-F` north frontage, etc.)."""
    synth: List[Dict[str, Any]] = []

    def add(sid: str, name: str, poly: s.Polygon, h: float, lv: int, style: str, tier: str = "corridor", hero_kind: str = "") -> None:
        synth.append(
            {
                "id": sid,
                "name": name,
                "poly": poly,
                "height_m": float(h),
                "levels": int(lv),
                "style": style,
                "tier": tier,
                "hero_kind": hero_kind,
                "synthetic": True,
            }
        )

    # 1. North side of Guanghua Rd opposite China Zun & CP Center (`GM-06-F` left foreground/midground!):
    #    - 6-story terracotta-red Beijing residential walk-up (`光华路小区临街红砖居民楼 + 首层八合里牛肉店`, X=[368..438], Y=[210..226])
    #    - 16-story white horizontal-band `华润大厦 (China Resources Building)` behind it at X=[325..412], Y=[246..284]
    add("syn_gh_res_red1", "光华路北侧临街6层红墙居民楼", rect_poly(404.0, 219.0, 68.0, 15.0, 1.5), 19.5, 6, "res_terracotta_pink")
    add("syn_gh_res_red2", "光华路北侧东段6层居民楼", rect_poly(482.0, 222.0, 62.0, 15.0, 1.5), 19.5, 6, "res_terracotta_pink")
    add("syn_gh_cr_building", "华润大厦(光华路)", rect_poly(362.0, 266.0, 78.0, 34.0, 1.5), 68.0, 16, "office_stone_glass")

    # 2. Twin high-rise residential towers seen north of Guanghua Rd in `GM-04-F` right-center (`光华里/光华北巷高层塔楼`)
    add("syn_gh_north_apt1", "光华东里高层住宅1号楼", rect_poly(266.0, 332.0, 28.0, 24.0, 0.0), 66.0, 21, "res_warm_beige")
    add("syn_gh_north_apt2", "光华东里高层住宅2号楼", rect_poly(312.0, 336.0, 28.0, 24.0, 0.0), 68.0, 22, "res_warm_beige")

    # 3. Tonghui River South Bank (`SV15` upper-right midground: `珍嘉大厦` 17F grey-stone office tower + 5F podium!)
    add("syn_th_zhenjia_tower", "珍嘉大厦主楼", rect_poly(226.0, -892.0, 42.0, 28.0, -18.0), 64.0, 17, "office_stone_glass")
    add("syn_th_zhenjia_podium", "珍嘉大厦南裙楼", rect_poly(202.0, -882.0, 34.0, 22.0, -18.0), 21.5, 5, "cbd_glass_dark")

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

    # Fix known OSM `building:levels=1` data-entry bugs on Guanghualu Community 6-story walkups (`X=[400..660], Y=[230..450]`)
    if 395.0 <= cx <= 665.0 and 225.0 <= cy <= 455.0 and raw_lv <= 1.5 and raw_h == 0.0 and area >= 180.0:
        return {
            "name": nm or "光华路社区住宅楼",
            "height_m": 18.8,
            "levels": 6,
            "tier": "corridor",
            "hero_kind": "",
            "style": "res_warm_beige" if (int(osm_id[1:] or "0") % 2 == 0) else "res_terracotta_pink",
        }
    # Fix untagged 6-story walkups south of Jianguo Rd (`w233137371..381` in `[265..390, -615..-480]`)
    if 265.0 <= cx <= 390.0 and -615.0 <= cy <= -480.0 and raw_h == 0.0 and raw_lv <= 5:
        return {
            "name": nm or "建国里居住楼",
            "height_m": 19.2,
            "levels": 6,
            "tier": "corridor",
            "hero_kind": "",
            "style": "res_terracotta_pink",
        }

    in_cbd_core = -1250.0 <= cx <= 1750.0 and -950.0 <= cy <= 1150.0

    if sub in ("school", "kindergarten", "university") or any(k in nm for k in ("学校", "中学", "小学", "幼儿园", "教学楼", "图书馆")):
        style = "school_cream"
        h = raw_h or (raw_lv * 3.8 if raw_lv >= 2 else 18.5)
    elif sub in ("retail", "mall") or any(k in nm for k in ("商场", "购物", "百货", "商业")):
        style = "mall_warm_stone"
        h = raw_h or (raw_lv * 4.8 if raw_lv >= 2 else 23.0)
    elif any(k in nm for k in ("大厦", "中心", "国际", "金融", "广场", "饭店", "酒店", "银行", "SOHO", "总部")) or (
        in_cbd_core and area >= 700.0 and sub not in ("apartments", "residential", "dormitory")
    ):
        styles = ("cbd_glass_silver", "cbd_glass_dark", "office_stone_glass")
        style = styles[int(osm_id[1:] or "0") % len(styles)]
        if raw_h >= 6.0:
            h = raw_h
        elif raw_lv >= 3:
            h = raw_lv * 4.0
        elif in_cbd_core and area >= 1200.0:
            h = rng.uniform(76.0, 118.0)
        elif in_cbd_core:
            h = rng.uniform(44.0, 78.0)
        else:
            h = rng.uniform(36.0, 68.0)
    else:
        palette_choices = ("res_warm_beige", "res_terracotta_pink", "res_donghuwan_brown")
        style = palette_choices[int(osm_id[1:] or "0") % len(palette_choices)]
        if raw_h >= 4.0:
            h = raw_h
        elif raw_lv >= 2:
            h = raw_lv * 3.05
        elif area < 160.0:
            h = rng.uniform(6.0, 10.5)
        elif area < 550.0:
            h = rng.uniform(18.0, 24.0)
        else:
            h = rng.uniform(38.0, 74.0)

    lv = max(1, int(round(h / (3.95 if "cbd" in style or "office" in style else 3.1))))
    tier = "corridor" if (h >= 42.0 or (in_cbd_core and area >= 400.0)) else "fabric"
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
    """Render high-resolution 1920x1080 2D GIS + Panoid BEV Master Map for visual verification & HTML workbench."""
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (17, 22, 29))
    dr = ImageDraw.Draw(img)

    # Focus BEV map on core + expanded 3.4 x 2.6 km CBD window [-1350..1850, -1350..1250] at crisp aspect-locked scale
    vx0, vy0, vx1, vy1 = -1350.0, -1300.0, 1850.0, 1200.0
    pad_px = 48.0
    sc = min((W - 2 * pad_px) / (vx1 - vx0), (H - 2 * pad_px) / (vy1 - vy0))
    ox = 0.5 * W - 0.5 * (vx0 + vx1) * sc
    oy = 0.5 * H + 0.5 * (vy0 + vy1) * sc

    def w2p(x: float, y: float) -> Tuple[float, float]:
        return (ox + x * sc, oy - y * sc)

    # Grid lines every 500 m
    for gx in range(-1500, 2001, 500):
        p0, p1 = w2p(gx, vy0), w2p(gx, vy1)
        dr.line([p0, p1], fill=(30, 39, 50), width=1)
    for gy in range(-1500, 1501, 500):
        p0, p1 = w2p(vx0, gy), w2p(vx1, gy)
        dr.line([p0, p1], fill=(30, 39, 50), width=1)

    # Tonghui River emerald band
    river_pts = [w2p(x, y) for x, y in [(-1400, -980), (-950, -945), (0, -878), (274, -853), (603, -818), (1050, -772), (1900, -700)]]
    dr.line(river_pts, fill=(28, 108, 118), width=max(4, int(36.0 * sc)))

    # CBD Central Park & Qingfeng Park green zones
    for pk_box in ((145, -326, 355, -26), (-220, -940, 680, -815)):
        a = w2p(pk_box[0], pk_box[3])
        b = w2p(pk_box[2], pk_box[1])
        dr.rectangle([a, b], fill=(32, 68, 46))

    # Roads
    for r in roads:
        w_px = max(1, int(round(r["half_width_m"] * 2.0 * sc)))
        col = (74, 84, 98) if r["subtype"] in ("motorway", "trunk", "primary") else (48, 56, 68)
        for part in s.get_parts(r["geom"]):
            if part.geom_type == "LineString" and len(part.coords) >= 2:
                dr.line([w2p(x, y) for x, y in part.coords], fill=col, width=w_px)

    # Urban & Corridor buildings
    for b in buildings:
        col = (214, 174, 86) if b["tier"] == "hero" else ((96, 134, 172) if b["tier"] == "corridor" else (64, 78, 94))
        outline = (245, 212, 128) if b["tier"] == "hero" else (118, 152, 186)
        for part in s.get_parts(b["poly"]):
            if part.geom_type == "Polygon":
                pts = [w2p(x, y) for x, y in list(part.exterior.coords)]
                if len(pts) >= 3:
                    dr.polygon(pts, fill=col, outline=outline)

    # Bespoke Hero Landmark Footprints highlighted in warm gold/cyan
    for hname, hring in hero_footprints:
        pts = [w2p(x, y) for x, y in hring]
        if len(pts) >= 3:
            dr.polygon(pts, fill=(228, 152, 56), outline=(255, 232, 166))
        cx_h = sum(p[0] for p in pts) / len(pts)
        cy_h = sum(p[1] for p in pts) / len(pts)
        dr.text((cx_h - 24, cy_h - 6), hname, fill=(255, 248, 220))

    # Overlay calibrated GM-01..10 & GM-HO1..2 panoid stations
    pt_file = OUT_ROOT / "panoid_truth.json"
    if pt_file.is_file():
        recs = json.loads(pt_file.read_text(encoding="utf-8"))["records"]
        for sid, r in recs.items():
            if not sid.startswith("GM-"):
                continue
            ex, ey = r["enu_m"][0], r["enu_m"][1]
            px, py = w2p(ex, ey)
            hdg = math.radians(r["heading_deg"])
            qx, qy = w2p(ex + 62.0 * math.sin(hdg), ey + 62.0 * math.cos(hdg))
            c_dot = (255, 92, 92) if r.get("is_holdout") else (64, 236, 178)
            dr.line([(px, py), (qx, qy)], fill=c_dot, width=2)
            dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=c_dot, outline=(12, 16, 22))
            if sid.endswith("-F") or r.get("is_holdout"):
                dr.text((px + 6, py - 8), sid.replace("-F", ""), fill=c_dot)

    dr.rectangle([(16, 16), (810, 78)], fill=(15, 20, 28), outline=(72, 104, 138))
    dr.text((28, 26), "GUOMAO CBD & EAST CHAOYANG UNIFIED BEV MASTER PLAN (REV_03_POLISH)", fill=(235, 242, 250))
    dr.text((28, 48), "Gold = Tier-1 Bespoke Landmarks | Blue = Tier-2 Fenestrated Corridor | Green = GM-01..10 | Red = Blind Holdouts HO1/HO2", fill=(168, 192, 216))

    # Top-right overview inset showing co-loaded East Chaoyang custom master parcels (`joy-pilot-master`, `jinchan-master`, `guangqu`, `gaobeidian`)
    ix0, iy0, ix1, iy1 = W - 384, 16, W - 16, 284
    dr.rectangle([(ix0, iy0), (ix1, iy1)], fill=(14, 19, 26), outline=(78, 112, 146))
    dr.text((ix0 + 12, iy0 + 8), "CO-LOADED EAST CHAOYANG PARCELS (ENU km)", fill=(224, 236, 248))
    ex_min, ey_min, ex_max, ey_max = -1900.0, -6100.0, 6200.0, 2300.0
    isc = min((ix1 - ix0 - 28) / (ex_max - ex_min), (iy1 - iy0 - 40) / (ey_max - ey_min))
    iox = ix0 + 14 - ex_min * isc
    ioy = iy1 - 12 + ey_min * isc

    def e2p(ex: float, ey: float) -> Tuple[float, float]:
        return (iox + ex * isc, ioy - ey * isc)

    parcel_boxes = [
        ("guomao-cbd-master", MASTER_BOUNDS, (228, 152, 56)),
        ("joy-pilot-master", [4100.0, 750.0, 5550.0, 2050.0], (72, 212, 168)),
        ("jinchan-master", [2750.0, -5850.0, 3950.0, -3550.0], (86, 178, 245)),
        ("guangqu", [3000.0, -3000.0, 4000.0, -2000.0], (156, 168, 186)),
        ("gaobeidian", [5000.0, -2000.0, 6000.0, -1000.0], (156, 168, 186)),
    ]
    for pname, bnd, pcol in parcel_boxes:
        pa = e2p(bnd[0], bnd[3])
        pb = e2p(bnd[2], bnd[1])
        dr.rectangle([pa, pb], outline=pcol, width=2)
        dr.text((pa[0] + 4, pa[1] + 3), pname, fill=pcol)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def compile_guomao_master_plan(out_rev_dir: Path | None = None) -> Dict[str, Any]:
    rev_dir = out_rev_dir if out_rev_dir is not None else REV_DIR
    rev_dir.mkdir(parents=True, exist_ok=True)
    x0, y0, x1, y1 = MASTER_BOUNDS
    margin = 85.0
    rng = Random("Guomao-BEV-Master-2026")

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
    road_buffers = []
    osm_buildings: List[Dict[str, Any]] = []
    osm_polys_for_clash = []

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
                road_buffers.append(inter.buffer(hw + 1.2, cap_style=2, join_style=2))
        elif kind == "building":
            if osm_id in HERO_SKIP_OSM_IDS:
                continue
            poly = g.intersection(clip_box)
            if poly.is_empty or poly.area < 24.0:
                continue
            # Clear legacy demolished OSM footprints inside CBD Central Park green/underground-space zone (`GM-07-F/R` unobstructed skyline!)
            c_pt = poly.centroid
            if 74.0 <= c_pt.x <= 388.0 and -346.0 <= c_pt.y <= -20.0:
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
            osm_polys_for_clash.append(poly.buffer(1.2))

    road_keepout = s.union_all(road_buffers) if road_buffers else s.Polygon()
    existing_keepout = s.union_all(osm_polys_for_clash) if osm_polys_for_clash else s.Polygon()

    synth_kept: List[Dict[str, Any]] = []
    for sb in synthesize_missing_guomao_buildings():
        cleaned = sb["poly"].difference(road_keepout).difference(existing_keepout)
        if cleaned.is_empty or cleaned.area < 55.0:
            continue
        parts = [pt for pt in s.get_parts(cleaned) if pt.geom_type == "Polygon" and pt.area >= 55.0]
        if not parts:
            continue
        best_poly = max(parts, key=lambda g: g.area)
        sb_out = dict(sb)
        sb_out["poly"] = best_poly
        sb_out["osm"] = None
        sb_out["subtype"] = "synthesized"
        synth_kept.append(sb_out)
        existing_keepout = existing_keepout.union(best_poly.buffer(1.2))

    all_buildings = osm_buildings + synth_kept

    hero_boxes = [
        ("China Zun 528m", [(278, 72), (360, 72), (360, 152), (278, 152)]),
        ("CCTV 234m", [(46, 284), (204, 284), (204, 450), (46, 450)]),
        ("CWTC 3A/3B & Mall", [(-395, -345), (-135, -345), (-135, 148), (-395, 148)]),
        ("Yintai 250m", [(-402, -560), (-188, -560), (-188, -445), (-402, -445)]),
        ("CP Twins 238m", [(428, 12), (492, 12), (492, 156), (428, 156)]),
        ("Samsung/Sunshine", [(132, 8), (204, 8), (204, 156), (132, 156)]),
        ("Zhongfu 118m", [(18, -322), (72, -322), (72, -248), (18, -248)]),
        ("BRTV 239m", [(432, -618), (522, -618), (522, -528), (432, -528)]),
        ("The Place", [(-1008, 455), (-784, 455), (-784, 578), (-1008, 578)]),
        ("Wanda/Gemdale", [(638, -312), (1095, -312), (1095, -242), (638, -242)]),
        ("WFC & Jingguang", [(-348, 726), (-145, 726), (-145, 962), (-348, 962)]),
        ("Beijing SKP/Huamao", [(1348, -308), (1688, -308), (1688, -98), (1348, -98)]),
    ]
    render_bev_master_plan_png(rev_dir / "bev_master_plan.png", roads, all_buildings, hero_boxes)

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
    return {"meta": meta, "roads": roads, "buildings": all_buildings}
