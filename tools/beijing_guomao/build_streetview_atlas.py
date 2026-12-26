"""
Beijing 2nd–6th Ring (2,862 km²) Street-View & Open-Licensed Reference Dataset Indexer & Atlas Builder
(`tools/beijing_guomao/build_streetview_atlas.py`).

Strictly offline QA & cataloging tool:
1. Verifies image integrity, dimensions, byte sizes, and SHA-256 uniqueness across:
   - `refs/BJ_CBD/streetview/` (59 first-person Baidu Street-View reference captures across 2nd–6th Rings)
   - `refs/BJ_6TH_RING/` (15 Wikimedia Commons CC/PD 6th-Ring reference photos)
   - `refs/BJ/` (15 Wikimedia Commons & Mapillary CC-BY/CC-BY-SA Yizhuang Rongjingdongjie A1 reference photos)
2. Writes structured `manifest.json`, `manifest.csv` (UTF-8-SIG), and `README.md` in `refs/BJ_CBD/streetview/`.
3. Syncs local preview copies to `outputs/beijing_guomao/route_a/streetview_refs/` (gitignored) and builds
   the self-contained interactive HTML atlas `outputs/beijing_guomao/route_a/streetview_atlas.html`
   (served at `http://127.0.0.1:8765/streetview_atlas.html`).
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Tuple

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
SV_DIR = REPO_ROOT / "refs" / "BJ_CBD" / "streetview"
R6_DIR = REPO_ROOT / "refs" / "BJ_6TH_RING"
BJ_DIR = REPO_ROOT / "refs" / "BJ"
ROUTE_A_DIR = REPO_ROOT / "outputs" / "beijing_guomao" / "route_a"
ATLAS_REFS_DIR = ROUTE_A_DIR / "streetview_refs"
ATLAS_HTML = ROUTE_A_DIR / "streetview_atlas.html"


# Complete structured metadata for all 59 Baidu Street-View captures (`sv_01`..`sv_58` + `sv_32b`)
# ENU coordinates `(x_km, y_km)` are in unified Guomao Bridge ENU (`39.9105°N, 116.4565°E`).
STREETVIEW_METADATA: List[Dict[str, Any]] = [
    {
        "id": "SV01",
        "file": "sv_01_guomao_bridge_underpass_ew.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD核心",
        "district": "朝阳区",
        "title_zh": "国贸桥下建国门外大街东向通道",
        "road_location": "建国门外大街×东三环国贸桥下",
        "approx_enu_km": [0.00, 0.00],
        "panoid": "baidu_guomao_core_01",
        "capture_date": "2023",
        "heading_deg": 90.0,
        "modeling_tags": ["多肋箱梁桥腹", "倒角混凝土桥墩", "地面导向箭头", "桥下阴影照明"],
        "description_zh": "建国门外大街国贸桥下东向通道（多肋箱梁桥腹·圆柱/倒角桥墩·地面导向箭头）",
    },
    {
        "id": "SV02",
        "file": "sv_02_3rd_ring_under_guomao_south.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD核心",
        "district": "朝阳区",
        "title_zh": "东三环中路辅路国贸桥下南望",
        "road_location": "东三环中路辅路国贸桥南口",
        "approx_enu_km": [-0.04, -0.06],
        "panoid": "baidu_guomao_core_02",
        "capture_date": "2023",
        "heading_deg": 180.0,
        "modeling_tags": ["高架连续箱梁", "东三环指路蓝牌", "北京双色公交", "综合执法岗亭"],
        "description_zh": "东三环中路辅路国贸桥下南望（高架箱梁·东三环指路蓝牌·蓝白/红黑公交·国贸桥综合执法站岗亭）",
    },
    {
        "id": "SV03",
        "file": "sv_03_guomao_bridge_intersection_pier.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD核心",
        "district": "朝阳区",
        "title_zh": "国贸桥十字路口桥底梁格与排水管",
        "road_location": "国贸桥中心十字路口",
        "approx_enu_km": [0.02, -0.01],
        "panoid": "baidu_guomao_core_03",
        "capture_date": "2023",
        "heading_deg": 115.0,
        "modeling_tags": ["桥底纵横梁格", "贴墩白色PVC落水管", "京式白护栏", "主辅路车流"],
        "description_zh": "国贸桥十字路口核心（桥底纵横梁格·贴墩白色PVC排水落水管·京式白护栏·黑色清漆轿车与SUV车流）",
    },
    {
        "id": "SV04",
        "file": "sv_04_jianguo_ave_yintai_dabeiyao_bus.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD核心",
        "district": "朝阳区",
        "title_zh": "建国门外大街银泰中心与大北窑西公交站",
        "road_location": "建国门外大街南辅路银泰中心北侧",
        "approx_enu_km": [-0.24, -0.05],
        "panoid": "baidu_guomao_core_04",
        "capture_date": "2023",
        "heading_deg": 245.0,
        "modeling_tags": ["银泰石材裙房", "银色百叶店面", "长廊公交候车亭", "深棕单车围栏", "国槐行道树"],
        "description_zh": "建国门外大街辅路银泰中心北侧与大北窑西公交站（石材裙房·银色百叶店面·长廊候车亭·深棕单车围栏·国槐冬枝）",
    },
    {
        "id": "SV05",
        "file": "sv_05_guomao_subway_e1_cwtc_plaza.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD核心",
        "district": "朝阳区",
        "title_zh": "国贸地铁站E1口与国贸商城东广场",
        "road_location": "东三环中路西辅路国贸商城前广场",
        "approx_enu_km": [-0.08, 0.16],
        "panoid": "baidu_guomao_core_05",
        "capture_date": "2023",
        "heading_deg": 35.0,
        "modeling_tags": ["深蓝地铁出入口立柱", "菱形钢网玻璃亭", "金色菱格灯柱", "中国尊与央视天际线"],
        "description_zh": "东三环辅路国贸地铁站E1口与国贸商城东广场（圆弧顶深蓝地铁立柱·菱形钢网玻璃亭·4根金色菱格灯柱·黄黑方格斑马线·央视与中国尊背景）",
    },
    {
        "id": "SV06",
        "file": "sv_06_cwtc_tower_b_dropoff_canopy.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD核心",
        "district": "朝阳区",
        "title_zh": "国贸大厦B座首层大雨棚落客区",
        "road_location": "国贸三期B座东侧内部落客环岛",
        "approx_enu_km": [-0.15, 0.34],
        "panoid": "baidu_guomao_core_06",
        "capture_date": "2023",
        "heading_deg": 88.0,
        "modeling_tags": ["工字钢深挑玻璃雨棚", "花岗岩矮墙玻璃栏板", "造型油松与修剪绿篱"],
        "description_zh": "国贸大厦B座首层落客区（深挑出工字钢分格玻璃大雨棚·花岗岩矮墙配浅绿玻璃栏板·修剪绿篱与松树·东望央视）",
    },
    {
        "id": "SV07",
        "file": "sv_07_guanghua_rd_cctv_podium_guardrail.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD核心",
        "district": "朝阳区",
        "title_zh": "光华路仰视央视总部斜交钢网裙房",
        "road_location": "光华路中段东三环东侧",
        "approx_enu_km": [0.35, 0.42],
        "panoid": "baidu_guomao_core_07",
        "capture_date": "2023",
        "heading_deg": 20.0,
        "modeling_tags": ["央视斜交网格幕墙", "橙黄路缘双排京式白护栏", "北京金蓝出租车", "白蜡行道树池"],
        "description_zh": "光华路南侧直视央视总部斜腿裙房（橙黄路缘台双排京式白色护栏·北京金蓝双色出租车·黄黑警示树池与高大白蜡/杨树）",
    },
    {
        "id": "SV08",
        "file": "sv_08_jianwai_soho_commercial_street.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD核心",
        "district": "朝阳区",
        "title_zh": "建外SOHO东区首层纯白商业步行街",
        "road_location": "建外SOHO东区内部步行街",
        "approx_enu_km": [-0.32, -0.35],
        "panoid": "baidu_guomao_core_08",
        "capture_date": "2023",
        "heading_deg": 195.0,
        "modeling_tags": ["纯白方框柱廊", "通高玻璃商业橱窗", "拼色步道砖与线性排水沟", "浓密国槐树冠"],
        "description_zh": "建外SOHO东区首层人行商业街（纯白方框柱廊6 SOHO Villa·通高深色橱窗·拼色步道砖与玄武岩收边·铸铁线性排水沟·石材长凳与浓密国槐树冠）",
    },
    {
        "id": "SV09",
        "file": "sv_09_the_place_skyscreen_plaza.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD扩展区",
        "district": "朝阳区",
        "title_zh": "世贸天阶中央广场与250m巨型凌空天幕",
        "road_location": "光华路世贸天阶商业廊内广场",
        "approx_enu_km": [-1.22, 0.56],
        "panoid": "baidu_cbd_ext_09",
        "capture_date": "2023",
        "heading_deg": 270.0,
        "modeling_tags": ["250m凌空LED天幕", "双排钢构立柱", "暖米黄古典拱窗裙房", "X撑玻璃连廊"],
        "description_zh": "西北扩区·世贸天阶中央广场与250m巨型凌空LED天幕（双排圆柱钢构立柱·暖米黄古典拱窗石材商业裙房·X撑玻璃连廊·红灰三色花岗岩铺装·外摆大台阶）",
    },
    {
        "id": "SV10",
        "file": "sv_10_jintong_west_the_place_parkview.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD扩展区",
        "district": "朝阳区",
        "title_zh": "金桐西路世贸天阶与芳草地彩铺慢行街",
        "road_location": "金桐西路×光华路口",
        "approx_enu_km": [-1.12, 0.62],
        "panoid": "baidu_cbd_ext_10",
        "capture_date": "2023",
        "heading_deg": 0.0,
        "modeling_tags": ["金色中央隔离护栏", "暗红彩铺非机动车道", "修剪冬青绿篱带", "古典石材商业裙房"],
        "description_zh": "西北扩区·金桐西路世贸天阶与侨福芳草地街景（古典石材拱窗裙房·金色中央护栏·暗红彩铺自行车道·修剪冬青绿篱带·浓密行道树冠）",
    },
    {
        "id": "SV11",
        "file": "sv_11_wanda_plaza_cbd_forecourt.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD扩展区",
        "district": "朝阳区",
        "title_zh": "北京CBD万达广场南前场与巨幅灯箱",
        "road_location": "建国路北辅路CBD万达广场前",
        "approx_enu_km": [0.86, 0.08],
        "panoid": "baidu_cbd_ext_11",
        "capture_date": "2023",
        "heading_deg": 15.0,
        "modeling_tags": ["米黄石材竖向壁柱", "红色万达发光大字", "转角巨幅彩色广告灯箱", "球形修剪灌木坛"],
        "description_zh": "东扩区·北京CBD万达广场南广场与新世界百货（竖向米黄石材壁柱+深色幕墙·红色万达广场发光大字·转角蓝天彩色巨幅广告灯箱·球形修剪灌木花坛）",
    },
    {
        "id": "SV12",
        "file": "sv_12_jianguo_rd_east_wanda_corridor.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD扩展区",
        "district": "朝阳区",
        "title_zh": "建国路辅路大望桥西国槐林荫走廊",
        "road_location": "建国路辅路郎家园至大望桥西",
        "approx_enu_km": [1.05, -0.02],
        "panoid": "baidu_cbd_ext_12",
        "capture_date": "2023",
        "heading_deg": 90.0,
        "modeling_tags": ["发光广告公交站亭", "铁艺绿篱主辅隔离带", "跨街人行天桥", "合抱国槐林荫道"],
        "description_zh": "东扩区·建国路辅路大望桥西走廊（公交站彩色广告灯箱亭·铁艺绿篱主辅隔离带·过街天桥·浓密国槐林荫道）",
    },
    {
        "id": "SV13",
        "file": "sv_13_hujialou_jingguang_center_subway.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD扩展区",
        "district": "朝阳区",
        "title_zh": "东三环呼家楼桥与209m扇形京广中心",
        "road_location": "东三环北路呼家楼桥西北角",
        "approx_enu_km": [0.06, 1.32],
        "panoid": "baidu_cbd_ext_13",
        "capture_date": "2023",
        "heading_deg": 210.0,
        "modeling_tags": ["扇形弧面蓝玻京广中心", "呼家楼跨线桥匝道", "地铁6号线出入口玻璃亭", "居民楼空调外机"],
        "description_zh": "北扩区·东三环呼家楼桥与京广中心/地铁6号线D口（209m扇形弧面蓝玻京广中心与石材裙房·呼家楼高架匝道·呼家楼地铁亭与老式居民楼空调外机）",
    },
    {
        "id": "SV14",
        "file": "sv_14_wfc_crystal_lobby_canopy.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD扩展区",
        "district": "朝阳区",
        "title_zh": "环球金融中心WFC双水晶塔与三角雨棚",
        "road_location": "东三环中路辅路渣打大厦/WFC前",
        "approx_enu_km": [-0.14, 1.05],
        "panoid": "baidu_cbd_ext_14",
        "capture_date": "2023",
        "heading_deg": 280.0,
        "modeling_tags": ["超白斜切水晶幕墙", "白色斜交钢构三角门厅", "竖向发光海报灯箱阵列", "涂白悬铃木"],
        "description_zh": "北扩区·环球金融中心WFC双水晶塔与钻石斜挑玻璃雨棚（超白斜切水晶幕墙·白色斜交钢构挑出三角玻璃门厅·6座竖向发光海报灯箱·涂白法桐与修剪绿篱）",
    },
    {
        "id": "SV15",
        "file": "sv_15_tonghui_river_qingfeng_park_willows.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD扩展区",
        "district": "朝阳区",
        "title_zh": "通惠河庆丰公园雕花石栏与垂柳滨水带",
        "road_location": "通惠河南岸庆丰公园滨水步道",
        "approx_enu_km": [-0.35, -0.78],
        "panoid": "baidu_cbd_ext_15",
        "capture_date": "2023",
        "heading_deg": 25.0,
        "modeling_tags": ["汉白玉雕花驳岸石栏", "拱形景观人行桥", "临水垂柳冠层", "远景国贸天际线倒影"],
        "description_zh": "南扩区·通惠河庆丰公园滨水步道（碧绿河道·雕花石栏杆驳岸·拱形人行景观桥·南岸翠绿垂柳依依·球形黄杨与修剪绿篱·远眺国贸CBD天际线）",
    },
    {
        "id": "SV16",
        "file": "sv_16_tonghui_north_expressway.png",
        "ring_code": "ring3",
        "ring_zone": "三环·国贸CBD扩展区",
        "district": "朝阳区",
        "title_zh": "通惠河北路快速路与蓝色指路龙门架",
        "road_location": "通惠河北路快速路主路",
        "approx_enu_km": [-0.42, -0.68],
        "panoid": "baidu_cbd_ext_16",
        "capture_date": "2023",
        "heading_deg": 95.0,
        "modeling_tags": ["混凝土防撞墩绿植中分带", "红白辅路隔离栏", "大型蓝底指路龙门架", "双挑弯臂路灯"],
        "description_zh": "南扩区·通惠河北路快速路与滨河绿带（中央混凝土防撞墩灌木带·红白辅路护栏·大型蓝色指路龙门架·弯臂路灯与远景跨河立交）",
    },
    {
        "id": "SV17",
        "file": "sv_17_sanlitun_taikooli_south_village.png",
        "ring_code": "ring3",
        "ring_zone": "三环·三里屯商圈",
        "district": "朝阳区",
        "title_zh": "三里屯太古里南区入口广场与潮流旗舰店",
        "road_location": "三里屯路×工体北路太古里南区南口",
        "approx_enu_km": [-0.22, 2.55],
        "panoid": "baidu_cbd_outer_17",
        "capture_date": "2023",
        "heading_deg": 350.0,
        "modeling_tags": ["黑白菱格悬挑旗舰店", "橙灰拼盒开放式街区", "裸眼3D转角巨幕", "商业步行广场铺装"],
        "description_zh": "北翼外扩·三里屯太古里南区入口广场（S11 H&M 白格幕墙·S10 adidas 黑白菱格悬挑旗舰店·Apple 三里屯与橙灰彩色拼盒商业街）",
    },
    {
        "id": "SV18",
        "file": "sv_18_sanlitun_soho_gongti_north_rd.png",
        "ring_code": "ring3",
        "ring_zone": "三环·三里屯商圈",
        "district": "朝阳区",
        "title_zh": "工人体育场北路与三里屯SOHO曲线塔楼群",
        "road_location": "工人体育场北路三里屯SOHO北广场",
        "approx_enu_km": [-0.30, 2.42],
        "panoid": "baidu_cbd_outer_18",
        "capture_date": "2023",
        "heading_deg": 195.0,
        "modeling_tags": ["5栋流线横向白带曲线塔楼", "下沉商业广场裙房", "黑色导视精神堡垒"],
        "description_zh": "北翼外扩·工人体育场北路与三里屯 SOHO（隈研吾 5 栋流线白带曲线塔楼群·下沉广场商业裙房·通盈中心与黑色《三里屯 SOHO》立牌）",
    },
    {
        "id": "SV19",
        "file": "sv_19_parkview_green_dongdaqiao_pyramid.png",
        "ring_code": "ring3",
        "ring_zone": "二三环·芳草地商圈",
        "district": "朝阳区",
        "title_zh": "东大桥路侨福芳草地斜切玻璃金字塔",
        "road_location": "东大桥路侨福芳草地西侧",
        "approx_enu_km": [-1.42, 0.92],
        "panoid": "baidu_cbd_outer_19",
        "capture_date": "2023",
        "heading_deg": 80.0,
        "modeling_tags": ["88m斜交钢网ETFE玻璃金字塔罩", "罩内四子塔与空中吊桥", "东大桥路林荫辅路"],
        "description_zh": "西翼外扩·东大桥路侨福芳草地（88m 斜切白色斜交钢网玻璃金字塔环保罩·内置四子塔与空中吊桥·东大桥路行道树走廊）",
    },
    {
        "id": "SV20",
        "file": "sv_20_chaoyangmen_galaxy_soho_domes.png",
        "ring_code": "ring2",
        "ring_zone": "二环·朝阳门枢纽",
        "district": "东城区",
        "title_zh": "东二环朝阳门桥银河SOHO四穹顶与连廊峡谷",
        "road_location": "东二环朝阳门桥西南角",
        "approx_enu_km": [-2.52, 1.38],
        "panoid": "baidu_ring2_20",
        "capture_date": "2023",
        "heading_deg": 230.0,
        "modeling_tags": ["4座白色参数化铝板蛋形穹顶", "三层流线空中连廊", "首层内嵌商业亮窗"],
        "description_zh": "西翼外扩·东二环朝阳门桥银河 SOHO（扎哈 4 座流线白色铝板参数化蛋形穹顶·三层流线空中连廊峡谷·首层内嵌亮灯便利店与咖啡厅）",
    },
    {
        "id": "SV21",
        "file": "sv_21_dawanglu_beijing_skp_bronze_facade.png",
        "ring_code": "ring3",
        "ring_zone": "三四环·华贸大望路商圈",
        "district": "朝阳区",
        "title_zh": "西大望路北京SKP玫瑰古铜竖肋奢华立面",
        "road_location": "建国路×西大望路大望桥东南",
        "approx_enu_km": [1.85, -0.06],
        "panoid": "baidu_cbd_outer_21",
        "capture_date": "2023",
        "heading_deg": 145.0,
        "modeling_tags": ["玫瑰古铜穿孔铝板与竖肋", "重奢折角玻璃橱窗", "红色SKP屋顶发光字", "古铜中分护栏"],
        "description_zh": "东翼外扩·西大望路北京 SKP（玫瑰古铜穿孔铝板与竖向金属百叶肋奢华立面·折角重奢玻璃橱窗·红色 SKP 屋顶大字与古铜中分护栏）",
    },
    {
        "id": "SV22",
        "file": "sv_22_huamao_center_stepped_towers.png",
        "ring_code": "ring3",
        "ring_zone": "三四环·华贸大望路商圈",
        "district": "朝阳区",
        "title_zh": "建国路华贸中心三塔退台皇冠写字楼群",
        "road_location": "建国路大望桥东北角华贸中心",
        "approx_enu_km": [1.92, 0.14],
        "panoid": "baidu_cbd_outer_22",
        "capture_date": "2023",
        "heading_deg": 55.0,
        "modeling_tags": ["三栋退台斜切皇冠超高层", "石材与玻璃酒店裙房", "跨街二层玻璃连廊"],
        "description_zh": "东翼外扩·建国路大望桥华贸中心（1/2/3 号退台斜切皇冠超高层写字楼群·JW 万豪/丽思卡尔顿裙房与跨街连廊）",
    },
    {
        "id": "SV23",
        "file": "sv_23_jianguomen_citic_chocolate_changan_lamps.png",
        "ring_code": "ring2",
        "ring_zone": "二环·建国门长安街",
        "district": "朝阳区",
        "title_zh": "建国门外大街国际大厦与长安街玉兰华灯",
        "road_location": "建国门外大街建国门桥东",
        "approx_enu_km": [-1.85, -0.05],
        "panoid": "baidu_ring2_23",
        "capture_date": "2023",
        "heading_deg": 120.0,
        "modeling_tags": ["深棕八角华夫格巧克力大厦", "长安街九球金色玉兰华灯", "双向十车道迎宾断面"],
        "description_zh": "西翼长安街·建国门外大街国际大厦（深棕八角切角华夫格“巧克力大厦”·长安街九球金色玉兰华灯阵列与宽阔十车道）",
    },
    {
        "id": "SV24",
        "file": "sv_24_shuangjing_bridge_fuli_plaza.png",
        "ring_code": "ring3",
        "ring_zone": "三环·双井商圈",
        "district": "朝阳区",
        "title_zh": "东三环双井桥跨线立交与富力广场双子座",
        "road_location": "东三环南路双井桥南口",
        "approx_enu_km": [0.04, -1.78],
        "panoid": "baidu_cbd_outer_24",
        "capture_date": "2023",
        "heading_deg": 355.0,
        "modeling_tags": ["双井跨线高架桥", "富力广场弧角商业综合体", "乐成中心SPACE3", "北望中国尊轴线"],
        "description_zh": "南翼外扩·东三环双井桥与北京富力广场（双井跨线立交·富力广场 Viva 弧角商业综合体与富力双子座·东侧乐成中心 SPACE3 北望 528m 中国尊）",
    },
    {
        "id": "SV25",
        "file": "sv_25_changan_tiananmen_forbidden_city.png",
        "ring_code": "ring2",
        "ring_zone": "二环·皇城长安街中轴",
        "district": "东城区",
        "title_zh": "长安街天安门城楼、金水桥华表与金色护栏",
        "road_location": "东长安街×天安门前",
        "approx_enu_km": [-5.08, -0.34],
        "panoid": "baidu_ring2_25",
        "capture_date": "2023",
        "heading_deg": 45.0,
        "modeling_tags": ["朱红城台重檐黄琉璃歇山顶", "汉白玉金水桥与蟠龙华表", "长安街金色莲花护栏", "九球玉兰华灯"],
        "description_zh": "二环皇城中轴·长安街天安门城楼（朱红宫墙·重檐黄琉璃瓦歇山顶·汉白玉金水桥与华表·长安街金色护栏与九球玉兰华灯·远眺中国尊）",
    },
    {
        "id": "SV26",
        "file": "sv_26_ncpa_titanium_dome_changan.png",
        "ring_code": "ring2",
        "ring_zone": "二环·皇城长安街中轴",
        "district": "西城区",
        "title_zh": "西长安街国家大剧院拉丝钛金属巨蛋与水池",
        "road_location": "西长安街人民大会堂西侧",
        "approx_enu_km": [-5.76, -0.44],
        "panoid": "baidu_ring2_26",
        "capture_date": "2023",
        "heading_deg": 195.0,
        "modeling_tags": ["212m半椭球钛金属壳体", "双曲渐开玻璃帷幕", "内透中国红歌剧院", "花岗岩环绕水池"],
        "description_zh": "二环西长安街·国家大剧院（半椭球拉丝钛金属壳体·中央双曲玻璃幕墙内透中国红歌剧院·浅灰花岗岩水池岸与人民大会堂）",
    },
    {
        "id": "SV27",
        "file": "sv_27_qianmen_zhengyangmen_central_axis.png",
        "ring_code": "ring2",
        "ring_zone": "二环·南中轴前门",
        "district": "东城区",
        "title_zh": "前门正阳门城楼与四层白框箭窗箭楼",
        "road_location": "前门东大街×正阳门箭楼广场",
        "approx_enu_km": [-5.09, -1.28],
        "panoid": "baidu_ring2_27",
        "capture_date": "2023",
        "heading_deg": 330.0,
        "modeling_tags": ["收分青砖城台", "四层52孔白框箭窗", "灰筒瓦绿琉璃剪边歇山顶", "中轴古典宫灯"],
        "description_zh": "二环南中轴·前门正阳门城楼与箭楼（收分灰砖城台·箭楼四层白框箭窗·灰筒瓦绿琉璃剪边重檐歇山顶·中轴宫灯与北京出租车）",
    },
    {
        "id": "SV28",
        "file": "sv_28_west_3rd_ring_cctv_tower.png",
        "ring_code": "ring3",
        "ring_zone": "西三环·公主坟航天桥",
        "district": "海淀区",
        "title_zh": "西三环中路仰望405m中央广播电视塔",
        "road_location": "西三环中路玉渊潭西侧",
        "approx_enu_km": [-12.78, 0.85],
        "panoid": "baidu_ring3_28",
        "capture_date": "2023",
        "heading_deg": 285.0,
        "modeling_tags": ["405m双曲混凝土塔身", "蓝银金色宫灯观景楼", "红白钢构发射桅杆", "西三环快速路断面"],
        "description_zh": "西三环闭合节点·西三环中路仰望 405m 中央广播电视塔（双曲混凝土塔身·蓝银金色宫灯观景楼·红白发射桅杆·西三环主路护栏车流）",
    },
    {
        "id": "SV29",
        "file": "sv_29_olympic_park_birds_nest_water_cube.png",
        "ring_code": "ring4",
        "ring_zone": "北四环·奥林匹克中心区",
        "district": "朝阳区",
        "title_zh": "北四环国家体育场“鸟巢”编织钢桁架与庆典广场",
        "road_location": "北辰东路国家体育场东广场",
        "approx_enu_km": [-5.12, 9.15],
        "panoid": "baidu_ring4_29",
        "capture_date": "2023",
        "heading_deg": 265.0,
        "modeling_tags": ["马鞍形三维编织箱型钢桁架", "内透中国红混凝土看台碗", "花岗岩庆典广场与绿茵带"],
        "description_zh": "北四环奥林匹克公园·国家体育场“鸟巢”（马鞍形银灰三维编织箱型钢桁架·内透中国红看台碗·白护栏绿茵草坪与花岗岩广场）",
    },
    {
        "id": "SV30",
        "file": "sv_30_wangjing_soho_pebble_towers.png",
        "ring_code": "ring4",
        "ring_zone": "东北四五环·望京CBD",
        "district": "朝阳区",
        "title_zh": "望京阜通东大街望京SOHO三座鹅卵石流线塔楼",
        "road_location": "阜通东大街×望京街路口",
        "approx_enu_km": [2.05, 9.58],
        "panoid": "baidu_ring4_30",
        "capture_date": "2023",
        "heading_deg": 315.0,
        "modeling_tags": ["200m非对称流线白铝带山峰塔", "曲线玻璃商业裙房", "黄黑警示阻车桩与街角斑马线"],
        "description_zh": "东北四环望京·阜通东大街望京 SOHO（扎哈三座非对称流线白色铝带鹅卵石山峰塔楼·曲线商业裙房·黄色护柱与街角斑马线）",
    },
    {
        "id": "SV31",
        "file": "sv_31_shougang_blast_furnace_no3.png",
        "ring_code": "ring5",
        "ring_zone": "西五环·石景山首钢园",
        "district": "石景山区",
        "title_zh": "西五环首钢园三号高炉、热风炉与秀池展馆",
        "road_location": "首钢园秀池北路三号高炉西侧",
        "approx_enu_km": [-24.95, 0.22],
        "panoid": "baidu_ring5_31",
        "capture_date": "2023",
        "heading_deg": 95.0,
        "modeling_tags": ["102m深褐锈铁三号高炉", "三座并列热风炉与煤气环管", "天蓝斜拉上料钢桁架", "秀池折面混凝土岸墙"],
        "description_zh": "西五环石景山首钢园·三号高炉与秀池北路（深褐钢铁高炉与三座热风炉·粗壮煤气环管·浅天蓝高空钢桁架廊桥·秀池深灰折面混凝土水下展馆）",
    },
    {
        "id": "SV32",
        "file": "sv_32_shougang_big_air_cooling_towers.png",
        "ring_code": "ring5",
        "ring_zone": "西五环·石景山首钢园",
        "district": "石景山区",
        "title_zh": "首钢滑雪大跳台“雪飞天”与群明湖广场",
        "road_location": "首钢园群明湖西街大跳台终点区",
        "approx_enu_km": [-25.10, -0.58],
        "panoid": "baidu_ring5_32",
        "capture_date": "2023",
        "heading_deg": 325.0,
        "modeling_tags": ["Y形分叉混凝土支撑巨柱", "外露空间钢桁架底腹", "绿橙渐变飞天飘带护板", "蓝红终点看台"],
        "description_zh": "西五环首钢滑雪大跳台“雪飞天”（浅灰Y形分叉混凝土立柱·外露空间钢桁架底腹·翠绿渐变暖橙飞天飘带护板·蓝红看台与群明湖广场）",
    },
    {
        "id": "SV32B",
        "file": "sv_32b_shougang_cooling_towers_closeup.png",
        "ring_code": "ring5",
        "ring_zone": "西五环·石景山首钢园",
        "district": "石景山区",
        "title_zh": "首钢园四座70m双曲混凝土冷却塔与香格里拉幕墙",
        "road_location": "首钢园制氧创新中心/冷却塔群旁",
        "approx_enu_km": [-25.22, -0.45],
        "panoid": "baidu_ring5_32b",
        "capture_date": "2023",
        "heading_deg": 240.0,
        "modeling_tags": ["70m双曲抛物面混凝土冷却塔", "底部斜交人字通风柱", "工业架空管廊", "深蓝玻璃酒店改造立面"],
        "description_zh": "西五环首钢四座70m双曲抛物面混凝土巨型冷却塔、工业钢构管廊与首钢园香格里拉深蓝玻璃幕墙近景参考",
    },
    {
        "id": "SV33",
        "file": "sv_33_summer_palace_kunming_foxiangge.png",
        "ring_code": "ring5",
        "ring_zone": "西北五环·颐和园三山五园",
        "district": "海淀区",
        "title_zh": "西北五环颐和园昆明湖东堤远眺万寿山佛香阁",
        "road_location": "颐和园昆明湖东堤知春亭南侧",
        "approx_enu_km": [-15.85, 9.55],
        "panoid": "baidu_ring5_33",
        "capture_date": "2023",
        "heading_deg": 310.0,
        "modeling_tags": ["八角三层四重檐金黄琉璃佛香阁", "花岗岩高台排云殿群", "刷白垂柳湖岸花岗岩步道", "远景西山层峦"],
        "description_zh": "西北五环颐和园·昆明湖东堤远眺万寿山佛香阁与西山山脉（花岗岩湖岸黄线步道·刷白垂柳与墨绿长椅·万寿山八角三层金黄琉璃佛香阁·西山层峦背景）",
    },
    {
        "id": "SV34",
        "file": "sv_34_798_art_zone_bauhaus.png",
        "ring_code": "ring5",
        "ring_zone": "东北五环·798艺术区",
        "district": "朝阳区",
        "title_zh": "东北五环798艺术区包豪斯五跨锯齿弧顶红砖厂房",
        "road_location": "酒仙桥路798艺术区798西街",
        "approx_enu_km": [3.35, 8.20],
        "panoid": "baidu_ring5_34",
        "capture_date": "2023",
        "heading_deg": 85.0,
        "modeling_tags": ["五跨包豪斯抛物线锯齿弧顶", "北向采光斜天窗与圆通风窗", "清水红砖山墙与黑框钢窗", "红伞外摆与当代雕塑"],
        "description_zh": "东北五环大山子798艺术区·包豪斯锯齿形弧顶红砖厂房（五跨非对称抛物线弧顶红砖山墙·北向斜天窗·山墙圆窗·黑框工业钢窗·红伞咖啡外摆与橙红雕塑）",
    },
    {
        "id": "SV35",
        "file": "sv_35_tongzhou_3icons.png",
        "ring_code": "ring6",
        "ring_zone": "东六环·北京城市副中心",
        "district": "通州区",
        "title_zh": "副中心北京城市图书馆“森林书苑”银杏伞柱广场",
        "road_location": "通州绿心森林公园北侧上码头路/汇林路",
        "approx_enu_km": [21.62, -3.32],
        "panoid": "2500720012240101172453301OI",
        "capture_date": "2024-01",
        "heading_deg": 168.75,
        "modeling_tags": ["16m超高通透玻璃幕墙", "白色银杏树状分叉伞柱阵列", "流线金属飞檐暖光吊顶", "叠书纹理铜棕侧翼"],
        "description_zh": "东六环北京城市副中心三大文化建筑·北京城市图书馆“森林书苑”前广场（白色银杏伞柱阵列·16m通透幕墙与流线暖光挑檐·远眺北京艺术中心“运河粮仓”）",
    },
    {
        "id": "SV36",
        "file": "sv_36_tongzhou_canal_cbd.png",
        "ring_code": "ring6",
        "ring_zone": "东六环·北京城市副中心",
        "district": "通州区",
        "title_zh": "通州东关大桥跨北运河远眺运河商务区超高层群",
        "road_location": "通州通胡大街东关大桥主桥面",
        "approx_enu_km": [18.45, 0.42],
        "panoid": "0900220012230106154548865AD",
        "capture_date": "2023-01",
        "heading_deg": 318.49,
        "modeling_tags": ["北运河六车道跨河景观桥", "阶梯白条纹中央花箱", "石雕护栏与拉索塔柱", "北关五河交汇超高层双子塔群"],
        "description_zh": "东六环通州运河商务区·东关大桥跨北运河向西北眺望（宽阔六车道桥面·阶梯白条纹中分花箱·石雕栏杆·北运河冰水与五河交汇运河商务区200m+玻璃塔楼群）",
    },
    {
        "id": "SV37",
        "file": "sv_37_tongzhou_universal.png",
        "ring_code": "ring6",
        "ring_zone": "东南六环·北京环球度假区",
        "district": "通州区",
        "title_zh": "北京环球影城大酒店西班牙拱廊门户广场",
        "road_location": "通州环球大道北京环球影城入口广场",
        "approx_enu_km": [19.45, -6.38],
        "panoid": "2300220012221025151209223OI",
        "capture_date": "2022-10",
        "heading_deg": 103.51,
        "modeling_tags": ["陶红筒瓦西班牙复兴拱廊塔楼", "金色UNIVERSAL STUDIOS立体字", "修剪绿篱模纹花坛与棕榈景石"],
        "description_zh": "东南六环内侧·北京环球影城大酒店门户广场（米黄立面配陶红瓦顶西班牙拱廊与双侧钟楼·金色UNIVERSAL STUDIOS BEIJING大字·弧形模纹花坛）",
    },
    {
        "id": "SV38",
        "file": "sv_38_capital_airport_t3_departures.png",
        "ring_code": "ring6",
        "ring_zone": "东北六环·首都国际机场T3",
        "district": "顺义区",
        "title_zh": "首都国际机场T3-C出发层高架大挑檐与中国红钢柱",
        "road_location": "首都国际机场T3航站楼四层出发高架10号门",
        "approx_enu_km": [13.38, 16.02],
        "panoid": "0900220012230101143455728AS",
        "capture_date": "2023-01",
        "heading_deg": 277.64,
        "modeling_tags": ["金铜色流线大挑檐横向条板吊顶", "中国红倾斜圆钢柱", "银灰斜交幕墙门斗", "红砖落客安全岛与防撞栏"],
        "description_zh": "东北六环首都国际机场T3-C出发层高架落客区（福斯特金铜色流线横向条板大挑檐·中国红圆形钢柱·银灰幕墙10号门·红砖安全岛与双层防撞钢护栏）",
    },
    {
        "id": "SV39",
        "file": "sv_39_capital_airport_t3_approach.png",
        "ring_code": "ring6",
        "ring_zone": "东北六环·首都国际机场T3",
        "district": "顺义区",
        "title_zh": "首都机场T3进场高架全景：GTC玻璃穹顶、龙形金顶与塔台",
        "road_location": "首都机场二高速进T3航站楼南引桥高架",
        "approx_enu_km": [13.42, 15.48],
        "panoid": "09002200122104201158307537Q",
        "capture_date": "2021-04",
        "heading_deg": 352.23,
        "modeling_tags": ["三车道进场高架与银灰铝护栏", "320m椭圆GTC交通中心白色拱肋玻璃穹顶", "T3双曲龙鳞金铜巨顶", "98m机场西塔台"],
        "description_zh": "东北六环首都国际机场T3南侧进场高架（三车道高架银灰金属护栏·前景椭圆GTC白色拱肋玻璃穹顶·中景T3双曲金铜龙形屋盖·左侧高耸空管西塔台）",
    },
    {
        "id": "SV40",
        "file": "sv_40_changping_future_science_city.png",
        "ring_code": "ring6",
        "ring_zone": "北六环·昌平未来科学城",
        "district": "昌平区",
        "title_zh": "北六环昌平未来科学城南区央企科创总部街区",
        "road_location": "昌平未来科学城南区岭上路×英才南一街",
        "approx_enu_km": [-3.40, 22.85],
        "panoid": "09002200122305171505002675Q",
        "capture_date": "2023-05",
        "heading_deg": 186.22,
        "modeling_tags": ["浅灰石材网格框青蓝幕墙总部楼", "双黄线与京式白色U型机非护栏", "蓝底新城指路龙门牌", "疏朗退界绿化带"],
        "description_zh": "北六环昌平未来科学城南区岭上路科创走廊（浅灰石材竖框配青蓝低反幕墙央企研发总部群·双黄线与白色机非隔离护栏·英才南一街蓝底指路牌）",
    },
    {
        "id": "SV41",
        "file": "sv_41_haidian_xierqi_software_park.png",
        "ring_code": "ring5_6",
        "ring_zone": "西北五六环·中关村软件园后厂村",
        "district": "海淀区",
        "title_zh": "海淀西二旗中关村软件园南街（百度科技园与网易大厦）",
        "road_location": "海淀后厂村路北侧软件园南街",
        "approx_enu_km": [-14.25, 15.10],
        "panoid": "09002200011706121803220891M",
        "capture_date": "2017-06",
        "heading_deg": 75.22,
        "modeling_tags": ["深炭灰石材百度科技园方盒子群", "白色横向遮阳百叶互联网总部", "白色圆拱机非护栏", "互联网园区单车电摩潮"],
        "description_zh": "西北五六环海淀西二旗/后厂村·中关村软件园南街（左侧深炭灰石材百度科技园·右侧白色横向百叶幕墙互联网总部·白色圆拱机非护栏与密集共享单车流）",
    },
    {
        "id": "SV42",
        "file": "sv_42_lugou_bridge_wanping.png",
        "ring_code": "ring5_6",
        "ring_zone": "西南五六环·卢沟桥与宛平城",
        "district": "丰台区",
        "title_zh": "卢沟桥东岸明代宛平城威严门青砖瓮城与重檐城楼",
        "road_location": "丰台卢沟桥畔宛平城城北街西门外",
        "approx_enu_km": [-19.92, -6.78],
        "panoid": "09002200121707021732082939S",
        "capture_date": "2017-07",
        "heading_deg": 140.99,
        "modeling_tags": ["明代青灰城砖半圆瓮城墙", "锯齿雉堞垛口与吐水石槽", "朱红柱重檐歇山威严门城楼", "黑铁栏杆黄花护城绿带"],
        "description_zh": "西南五六环丰台卢沟桥畔·明代宛平城西门（威严门）与半圆瓮城（厚重青灰城砖墙体·锯齿垛口·朱红柱灰筒瓦重檐歇山城楼·黑铁护栏黄花绿带）",
    },
    {
        "id": "SV43",
        "file": "sv_43_mentougou_yongdinglou.png",
        "ring_code": "ring6",
        "ring_zone": "西六环·门头沟永定河西山门户",
        "district": "门头沟区",
        "title_zh": "西六环门头沟滨河路七层八角永定楼与西山山脉",
        "road_location": "门头沟石担路辅路/永定河滨河路西岸",
        "approx_enu_km": [-29.35, 1.45],
        "panoid": "09002200121901111655343538B",
        "capture_date": "2019-01",
        "heading_deg": 60.53,
        "modeling_tags": ["七层八角十字脊朱红灰瓦永定楼", "永定河汉白玉望柱石栏", "高耸灰褐色西山群峰天际线"],
        "description_zh": "西六环门头沟永定河畔·永定楼与北京西山山脉（汉白玉河岸石栏基座上七层八角重檐朱红灰瓦永定楼·背后连绵灰褐色门头沟西山群峰）",
    },
    {
        "id": "SV44",
        "file": "sv_44_daxing_huangcun_newtown.png",
        "ring_code": "ring5_6",
        "ring_zone": "南五六环·大兴黄村新城",
        "district": "大兴区",
        "title_zh": "南五六环大兴新城兴华大街商业综合体与毛白杨大道",
        "road_location": "大兴黄村兴华大街新辰天地购物中心路段",
        "approx_enu_km": [-10.95, -18.20],
        "panoid": "0900220012210417151132373HM",
        "capture_date": "2021-04",
        "heading_deg": 332.83,
        "modeling_tags": ["深褐竖格栅大型商业裙房", "新城高层写字楼与住宅天际线", "白色圆拱中央护栏", "刷白高大毛白杨行道树"],
        "description_zh": "南五六环大兴黄村新城·兴华大街主干道（左侧深褐竖向格栅新辰天地商业裙房与高层塔楼·白色圆拱护栏·树干刷白毛白杨林荫大道）",
    },
    {
        "id": "SV45",
        "file": "sv_45_yizhuang_south_6th_corridor.png",
        "ring_code": "ring5_6",
        "ring_zone": "东南五六环·亦庄南扩区至南六环走廊",
        "district": "亦庄经开区",
        "title_zh": "亦庄康定街×同济南路：朱红百叶高架地铁站与产业园",
        "road_location": "亦庄宏达南路/同济南路站×康定街路口",
        "approx_enu_km": [6.35, -15.40],
        "panoid": "09002200122301051238130255A",
        "capture_date": "2023-01",
        "heading_deg": 57.93,
        "modeling_tags": ["朱红竖向金属百叶高架地铁站体", "双柱混凝土轨道高架桥", "米黄石材科创厂房园区", "刷白冬树与路口共享单车"],
        "description_zh": "东南五六环亦庄经开区南扩走廊·同济南路高架地铁站×康定街（右侧朱红竖向百叶高架站房与混凝土轨道梁·左侧米黄石材产业园·刷白行道树）",
    },
    {
        "id": "SV46",
        "file": "sv_46_fangshan_liangxiang_univ.png",
        "ring_code": "ring6",
        "ring_zone": "西南六环·房山良乡高教园区",
        "district": "房山区",
        "title_zh": "西南六环房山良乡大学城高架地铁房山线与高校楼群",
        "road_location": "房山良乡学园北街×长虹东路路口",
        "approx_enu_km": [-24.10, -20.85],
        "panoid": "0900220012221230150432864AR",
        "capture_date": "2022-12",
        "heading_deg": 146.76,
        "modeling_tags": ["上跨路口混凝土双柱地铁高架桥", "砖红浅灰拼色高校与住宅塔楼", "双向八车道新城平直交叉口"],
        "description_zh": "西南六环房山良乡大学城·学园北街×长虹东路（横跨路口的地铁房山线混凝土高架桥与双柱门式墩·砖红与浅灰拼色大学城高层建筑群）",
    },
    {
        "id": "SV47",
        "file": "sv_47_tongzhou_grand_canal_museum_arts.png",
        "ring_code": "ring6",
        "ring_zone": "东六环·北京城市副中心",
        "district": "通州区",
        "title_zh": "北京大运河博物馆“运河之舟”白帆巨顶与共享大厅",
        "road_location": "通州绿心路北京大运河博物馆西门广场",
        "approx_enu_km": [21.75, -3.55],
        "panoid": "2502550012250122161327200OI",
        "capture_date": "2025-01",
        "heading_deg": 136.0,
        "modeling_tags": ["双曲上扬金属白帆屋盖与陶铜高窗", "斜向钢构桅杆撑柱", "超白蓝玻璃共享大厅", "米白横纹石材展馆基座与景石草坡"],
        "description_zh": "东六环北京城市副中心·北京大运河博物馆“运河之舟”日间正立面（上扬金属白帆巨檐与陶铜色梭形高窗·斜向钢桅杆柱·超白玻璃共享大厅与米白横纹石材主展馆）",
    },
    {
        "id": "SV48",
        "file": "sv_48_east_6th_ring_g4501_expressway.png",
        "ring_code": "ring6",
        "ring_zone": "六环G4501主路·东六环",
        "district": "通州区",
        "title_zh": "东六环G4501主路常屯桥互通出口断面与防眩护栏",
        "road_location": "东六环路G4501南向主路常屯桥（通燕高速S12出口12）",
        "approx_enu_km": [22.15, 2.30],
        "panoid": "09002200011605131614272649Z",
        "capture_date": "2016-05",
        "heading_deg": 172.99,
        "modeling_tags": ["双向四车道+应急车道高速断面", "W型波形钢护栏配墨绿防眩板", "白色V形匝道分流导流斑马线", "国家高速绿底指路门架与防护林"],
        "description_zh": "东六环G4501高速主路·常屯桥互通出口（双向四车道高速沥青断面·中央W型波形钢护栏配墨绿防眩板·V形分流导流线·绿底出口12通燕高速S12门架与垂柳林带）",
    },
    {
        "id": "SV49",
        "file": "sv_49_shunyi_new_exhibition_airport_line.png",
        "ring_code": "ring5_6",
        "ring_zone": "东北五六环·顺义新国展临空区",
        "district": "顺义区",
        "title_zh": "顺义新国展东南角京密路G101与地铁15号线高架走廊",
        "road_location": "顺义京密路G101×天北路路口",
        "approx_enu_km": [9.65, 19.35],
        "panoid": "09002200122104191549092327Q",
        "capture_date": "2021-04",
        "heading_deg": 335.0,
        "modeling_tags": ["宽幅京密路国门干道", "并行T形独柱墩混凝土高架地铁15号线", "长悬臂交通信号灯杆", "临空区开阔天际线"],
        "description_zh": "东北五六环顺义新国展片区·京密路G101×天北路（右侧并行T形混凝土独柱墩地铁15号线高架桥·宽阔国门干道斑马线与长悬臂信号灯杆）",
    },
    {
        "id": "SV50",
        "file": "sv_50_north_6th_ring_changping_baige_shahe.png",
        "ring_code": "ring6",
        "ring_zone": "六环G4501主路·北六环",
        "district": "昌平区",
        "title_zh": "北六环G4501高架主路百葛桥段声屏障与G6互通门架",
        "road_location": "北六环路G4501东向主路近百葛桥（京藏高速G6互通）",
        "approx_enu_km": [-14.80, 26.20],
        "panoid": "0900220012200218152836442HE",
        "capture_date": "2020-02",
        "heading_deg": 96.88,
        "modeling_tags": ["高架六环混凝土防撞护墙", "浅灰金属吸音折顶声屏障", "中分波形护栏绿防眩板", "绿底G6八达岭/北安河高速门架"],
        "description_zh": "北六环G4501高架主路·昌平百葛桥G6京藏互通段（右侧混凝土防撞墙上设浅灰金属吸音声屏障·中分波形钢护栏配绿色防眩板·前方绿底G6高速门架）",
    },
    {
        "id": "SV51",
        "file": "sv_51_tiantongyuan_litang_rd_metro5.png",
        "ring_code": "ring5_6",
        "ring_zone": "北五六环·回天地区天通苑",
        "district": "昌平区",
        "title_zh": "北五六环天通苑立汤路BRT走廊与地铁5号线高架站",
        "road_location": "昌平立汤路S213天通苑地铁站东侧南向主路",
        "approx_enu_km": [-3.65, 18.25],
        "panoid": "0900220012200307101821934HJ",
        "capture_date": "2020-03",
        "heading_deg": 212.93,
        "modeling_tags": ["浅灰铝板大玻璃幕墙地铁5号线高架站", "高密度板式高层居住区天际线", "中央BRT快速公交专用道与站亭", "连续沿街底商招牌带"],
        "description_zh": "北五六环回天超大型居住区·天通苑立汤路走廊（右侧浅灰铝板+玻璃幕墙地铁5号线高架站与连续底商·后方高密度高层住宅群·左侧BRT快速公交站台）",
    },
    {
        "id": "SV52",
        "file": "sv_52_xiangshan_fragrant_hills_west.png",
        "ring_code": "ring5_6",
        "ring_zone": "西北五六环·香山与国家植物园",
        "district": "海淀区",
        "title_zh": "香山路西郊线国家植物园有轨电车站与香山山脉",
        "road_location": "海淀香山路国家植物园站向西望香山主峰",
        "approx_enu_km": [-21.85, 9.85],
        "panoid": "09002200121902201104379887N",
        "capture_date": "2019-02",
        "heading_deg": 285.0,
        "modeling_tags": ["西山/香山鬼见愁连绵主峰天际线", "赭红钢木雨棚冰裂纹玻璃有轨电车站", "中式青砖灰瓦压顶园林院墙", "行道松柏与国槐混交林"],
        "description_zh": "西北五六环香山路·西郊线国家植物园站仰望香山主峰（正前方高耸陡峭香山山脊·右侧赭红钢木挑檐配冰裂纹玻璃西郊线站台·左侧青灰瓦顶传统院墙）",
    },
    {
        "id": "SV53",
        "file": "sv_53_west_6th_ring_junzhuang_mountain_cut.png",
        "ring_code": "ring6",
        "ring_zone": "六环G4501主路·西六环穿山段",
        "district": "门头沟区",
        "title_zh": "西六环G4501门头沟军庄桥跨永定河峡谷穿山互通高架",
        "road_location": "门头沟军庄桥西六环G4501跨永定河高架群",
        "approx_enu_km": [-29.60, 8.20],
        "panoid": "01002200001307160739391035P",
        "capture_date": "2013-07",
        "heading_deg": 324.89,
        "modeling_tags": ["陡峭翠绿太行西山山体切坡", "大曲率高墩混凝土箱梁互通匝道群", "永定河鹅卵石河床与跨河桥墩", "混凝土防撞护墙配单横钢管栏"],
        "description_zh": "西六环G4501穿山越水代表断面·门头沟军庄桥互通（陡峭翠绿西山群峰间大曲率高墩混凝土互通匝道飞跨永定河河谷·混凝土防撞墙配顶置横钢管栏）",
    },
    {
        "id": "SV54",
        "file": "sv_54_fengtai_science_park_hq_base.png",
        "ring_code": "ring5",
        "ring_zone": "西南四五环·丰台科技园总部基地",
        "district": "丰台区",
        "title_zh": "西南四五环丰台科技园总部基地与汉威国际广场群",
        "road_location": "丰台科技园中环西路×丰茂南路十字路口",
        "approx_enu_km": [-14.20, -10.15],
        "panoid": "09002200121706281644063452I",
        "capture_date": "2017-06",
        "heading_deg": 100.63,
        "modeling_tags": ["成片灰白石材配深色条窗独栋总部群", "超高层玻璃双子塔", "鲜绿立柱园区分区精神堡垒", "开阔平整产业园十字街口"],
        "description_zh": "西南四五环丰台科技园总部基地核心区·中环西路（规整阵列式灰白石材独栋企业总部与深蓝玻璃幕墙写字楼群·鲜绿色“3 汉威国际”巨型导视立牌）",
    },
    {
        "id": "SV55",
        "file": "sv_55_south_6th_ring_shuangheng_daxing.png",
        "ring_code": "ring6",
        "ring_zone": "六环G4501主路·南六环",
        "district": "大兴区",
        "title_zh": "南六环G4501双源桥（京开高速G45互通）平原高速断面",
        "road_location": "南六环路G4501东向主路大兴双源桥互通",
        "approx_enu_km": [-10.50, -24.10],
        "panoid": "01002200001309261548534515T",
        "capture_date": "2013-09",
        "heading_deg": 78.63,
        "modeling_tags": ["南城开阔平原高速路堤断面", "合流/分流白色虚实标线与高杆照明灯塔", "中分波形梁绿防眩板", "绿底G45固安方向指路牌与杨树林带"],
        "description_zh": "南六环G4501高速主路·大兴双源桥G45京开互通段（开阔南城平原高速断面·匝道合流标线·高耸枢纽高杆照明灯塔·绿底G45指路牌与浓密杨树防护林）",
    },
    {
        "id": "SV56",
        "file": "sv_56_yizhuang_r46_a1_to_footbridge_s01.png",
        "ring_code": "ring5",
        "ring_zone": "东南五环·亦庄荣京东街R46集成区",
        "district": "亦庄经开区",
        "title_zh": "亦庄荣京东街站A1—独立过街天桥—大族广场五要素同框全景",
        "road_location": "亦庄荣京东街（近宏达中路路口西南65m天桥电梯塔前）",
        "approx_enu_km": [4.23, -13.10],
        "panoid": "09002200122003171146048856G",
        "capture_date": "2020-03",
        "heading_deg": 109.57,
        "modeling_tags": ["砖红竖格栅荣京东街站与斜玻璃梯", "穿站混凝土轨道T墩", "独立过街天桥垂直电梯塔与顺路长梯", "黄色中央护栏断口与白拱栏", "大族广场玻璃裙房与双子塔"],
        "description_zh": "东南五环同事R46精细街区同机位实景验证·亦庄荣京东街（砖红荣京东街高架站+混凝土轨道墩+黄白护栏断口+独立人行天桥垂直电梯塔与顺路梯+大族广场玻璃裙房五要素同框）",
    },
    {
        "id": "SV57",
        "file": "sv_57_zhongguancun_ave_sci_tech_hub.png",
        "ring_code": "ring4",
        "ring_zone": "西北四环·中关村大街科创走廊",
        "district": "海淀区",
        "title_zh": "海淀中关村大街新中关钢构人行天桥与科创大厦群",
        "road_location": "中关村大街西辅路海淀黄庄至中关村桥段",
        "approx_enu_km": [-11.85, 7.65],
        "panoid": "0900220012200310120737559HG",
        "capture_date": "2020-03",
        "heading_deg": 344.93,
        "modeling_tags": ["大跨度银灰现代钢箱梁人行天桥", "主辅路墨绿种植槽冬青绿篱带", "折面与弧面青蓝玻璃科创综合体", "三脚木桩支撑悬铃木行道树"],
        "description_zh": "西北四环海淀中关村核心区·中关村大街辅路（主辅路修剪绿篱隔离带·现代银灰大跨度钢箱梁过街天桥·新中关/欧美汇弧面玻璃幕墙科创商业楼群）",
    },
    {
        "id": "SV58",
        "file": "sv_58_financial_street_fuxingmen.png",
        "ring_code": "ring2",
        "ring_zone": "西二环·北京金融街核心",
        "district": "西城区",
        "title_zh": "西二环金融大街央行米白石材巨柱廊与金融总部峡谷",
        "road_location": "西城区金融大街南段（近复兴门内大街）",
        "approx_enu_km": [-8.05, -0.25],
        "panoid": "09002200122104231407002687C",
        "capture_date": "2021-04",
        "heading_deg": 11.09,
        "modeling_tags": ["米白花岗岩通高巨柱廊金融总部", "粉褐花岗岩阶梯退台大厦与镇宅石狮", "暗红彩铺非机动车道与橙黄路缘", "严整冬青绿篱墙与国槐"],
        "description_zh": "西二环金融街核心·金融大街南段向北平视（右侧米白花岗岩巨柱廊总部·左侧粉褐石材退台大厦与石狮·国家电投大厦远景·暗红自行车道与严整绿篱）",
    },
]


COMMONS_6TH_METADATA: Dict[str, Tuple[str, str, List[float], str]] = {
    "bcia_t3_156984051.jpg": ("东北六环·首都国际机场T3", "顺义区", [13.40, 16.05], "首都国际机场 T3 航站楼夜间金铜色双曲屋顶吊顶与出发大厅实拍"),
    "bcia_t3_181389889.jpg": ("东北六环·首都国际机场T3", "顺义区", [13.45, 16.30], "首都机场 T3 航站楼捷运 APM 轨道站台与双曲天窗钢网结构（2026 实拍）"),
    "bcia_t3_62633945.jpg": ("东北六环·首都国际机场T3", "顺义区", [13.60, 16.20], "首都国际机场 T3 机坪宽体客机、登机廊桥与跑道滑行实拍"),
    "lugou_bridge_86766511.jpg": ("西南五六环·卢沟桥与宛平城", "丰台区", [-20.15, -6.80], "卢沟桥十一孔联拱石桥、汉白玉望柱石狮与桥头历史影像（Public Domain）"),
    "lugou_bridge_86766444.jpg": ("西南五六环·卢沟桥与宛平城", "丰台区", [-20.02, -6.78], "卢沟桥东桥头乾隆御笔“卢沟晓月”汉白玉碑亭历史影像（Public Domain）"),
    "universal_bj_109330715.jpg": ("东南六环·北京环球度假区", "通州区", [19.35, -6.45], "北京环球度假区环球大道林荫干道、公交接驳与主题园区外围实拍"),
    "universal_bj_109327952.jpg": ("东南六环·北京环球度假区", "通州区", [19.50, -6.42], "北京环球度假区环球大道交通标志、路灯与度假区天际线实拍"),
    "tongzhou_district_78893352.jpg": ("东六环·北京城市副中心", "通州区", [18.50, 0.80], "明嘉靖《广舆图》畿辅通州北运河漕运历史舆图（Public Domain）"),
    "tongzhou_district_78893407.jpg": ("东六环·北京城市副中心", "通州区", [18.55, 0.85], "明嘉靖《广舆图》通州与京畿水陆驿道历史文献（Public Domain）"),
    "tongzhou_district_88717005.jpg": ("东六环·北京城市副中心", "通州区", [18.60, 0.60], "1863 年北运河（白河）至通州水系航道实测海图（Public Domain）"),
    "tongzhou_bmc_105419510.jpg": ("东六环·北京城市副中心", "通州区", [18.48, 0.92], "1817 年通州北运河漕船锚地与燃灯塔历史铜版画（Public Domain）"),
    "tongzhou_bmc_88899573.jpg": ("东六环·北京城市副中心", "通州区", [19.80, -0.45], "通州大运河森林公园彩绘牌坊与滨水广场实拍（CC BY-SA 4.0）"),
    "tongzhou_bmc_116912115.jpg": ("东六环·北京城市副中心", "通州区", [21.75, -3.55], "北京大运河博物馆（首都博物馆东馆“运河之舟”）主体建设与钢构屋盖实拍"),
    "tongzhou_randeng_11077632.jpg": ("东六环·北京城市副中心", "通州区", [18.22, 1.32], "通州大运河西岸十三层八角密檐砖塔燃灯佛舍利塔仰视实拍"),
    "tongzhou_randeng_88899549.jpg": ("东六环·北京城市副中心", "通州区", [18.24, 1.30], "通州北运河源头燃灯塔与古建红墙琉璃瓦近景实拍（CC BY-SA 4.0）"),
}


def strip_html(raw: str) -> str:
    txt = re.sub(r"<style[^>]*>.*?</style>", "", raw or "", flags=re.DOTALL)
    txt = re.sub(r"<div[^>]*display:\s*none[^>]*>.*?</div>", "", txt, flags=re.DOTALL)
    txt = re.sub(r"<[^>]+>", "", txt)
    return " ".join(txt.split()).strip()


def inspect_image(path: Path) -> Tuple[int, int, int, str]:
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    with Image.open(path) as im:
        w, h = im.size
        im.verify()
    return w, h, len(raw), digest


def parse_bj_readme() -> List[Dict[str, Any]]:
    readme = (BJ_DIR / "README.md").read_text(encoding="utf-8")
    items: List[Dict[str, Any]] = []
    idx = 0
    for line in readme.splitlines():
        if not line.startswith("| ["):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 5:
            continue
        m_file = re.search(r"\[([^\]]+)\]", parts[0])
        m_title = re.search(r"\[([^\]]+)\]\(([^)]+)\)", parts[1])
        m_lic = re.search(r"\[([^\]]+)\]\(([^)]+)\)", parts[4])
        if not m_file:
            continue
        fname = m_file.group(1)
        fpath = BJ_DIR / fname
        if not fpath.is_file():
            continue
        idx += 1
        w, h, nbytes, digest = inspect_image(fpath)
        title_txt = m_title.group(1) if m_title else fname
        src_url = m_title.group(2) if m_title else ""
        author = strip_html(re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", parts[2]))
        cdate = parts[3]
        lic = m_lic.group(1) if m_lic else parts[4]
        is_mapillary = fname.startswith("yizhuang_")
        items.append({
            "id": f"BJ{idx:02d}",
            "dataset": "opensource_yizhuang",
            "source_badge": "Mapillary CC-BY-SA" if is_mapillary else "Wikimedia Commons",
            "file": fname,
            "atlas_rel": f"streetview_refs/bj/{fname}",
            "repo_rel": f"refs/BJ/{fname}",
            "ring_code": "ring5",
            "ring_zone": "东南五环·亦庄荣京东街R46集成区",
            "district": "亦庄经开区",
            "title_zh": f"亦庄荣京东街站A1与大族广场授权实拍 · {title_txt}",
            "road_location": "亦庄荣京东街×宏达中路（荣京东街站A1—大族广场）",
            "approx_enu_km": [4.20, -13.11],
            "panoid": src_url,
            "capture_date": cdate[:10],
            "heading_deg": None,
            "license": lic,
            "author": author,
            "modeling_tags": ["荣京东街站A1红格栅", "亦庄线高架箱梁与列车", "大族广场幕墙塔楼", "CC开源授权实拍"],
            "description_zh": f"{title_txt}（作者：{author}，许可：{lic}，拍摄：{cdate}）",
            "width": w,
            "height": h,
            "bytes": nbytes,
            "sha256": digest,
        })
    return items


def build_all() -> None:
    assert SV_DIR.is_dir(), f"Missing {SV_DIR}"
    on_disk_pngs = sorted(p.name for p in SV_DIR.glob("sv_*.png"))
    catalog_files = [item["file"] for item in STREETVIEW_METADATA]
    missing_meta = set(on_disk_pngs) - set(catalog_files)
    missing_disk = set(catalog_files) - set(on_disk_pngs)
    if missing_meta or missing_disk:
        raise RuntimeError(f"Mismatch between disk and metadata! missing_meta={missing_meta}, missing_disk={missing_disk}")

    ATLAS_REFS_DIR.mkdir(parents=True, exist_ok=True)
    (ATLAS_REFS_DIR / "sv").mkdir(parents=True, exist_ok=True)
    (ATLAS_REFS_DIR / "r6").mkdir(parents=True, exist_ok=True)
    (ATLAS_REFS_DIR / "bj").mkdir(parents=True, exist_ok=True)

    seen_hashes: Dict[str, str] = {}
    sv_records: List[Dict[str, Any]] = []

    for meta in STREETVIEW_METADATA:
        fpath = SV_DIR / meta["file"]
        w, h, nbytes, digest = inspect_image(fpath)
        if digest in seen_hashes:
            raise RuntimeError(f"Duplicate SHA-256 between {meta['file']} and {seen_hashes[digest]}")
        seen_hashes[digest] = meta["file"]
        dst = ATLAS_REFS_DIR / "sv" / meta["file"]
        if not dst.is_file() or dst.stat().st_size != nbytes:
            shutil.copy2(fpath, dst)

        rec = {
            "id": meta["id"],
            "file": meta["file"],
            "ring_code": meta["ring_code"],
            "ring_zone": meta["ring_zone"],
            "district": meta["district"],
            "title_zh": meta["title_zh"],
            "road_location": meta["road_location"],
            "approx_enu_km": meta["approx_enu_km"],
            "panoid": meta["panoid"],
            "capture_date": meta["capture_date"],
            "heading_deg": meta["heading_deg"],
            "source": "https://map.baidu.com (Baidu Street Panorama visual reference capture)",
            "usage_scope": "internal_visual_reference_only_no_texture_extraction",
            "modeling_tags": meta["modeling_tags"],
            "description_zh": meta["description_zh"],
            "width": w,
            "height": h,
            "bytes": nbytes,
            "sha256": digest,
        }
        sv_records.append(rec)

    # Write refs/BJ_CBD/streetview/manifest.json
    (SV_DIR / "manifest.json").write_text(
        json.dumps(sv_records, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Write refs/BJ_CBD/streetview/manifest.csv (UTF-8-SIG for Excel compatibility)
    csv_fields = [
        "id", "file", "ring_code", "ring_zone", "district", "road_location",
        "approx_enu_x_km", "approx_enu_y_km", "panoid", "capture_date", "heading_deg",
        "width", "height", "bytes", "sha256", "title_zh", "modeling_tags", "description_zh",
    ]
    with (SV_DIR / "manifest.csv").open("w", encoding="utf-8-sig", newline="") as cf:
        writer = csv.DictWriter(cf, fieldnames=csv_fields)
        writer.writeheader()
        for r in sv_records:
            writer.writerow({
                "id": r["id"],
                "file": r["file"],
                "ring_code": r["ring_code"],
                "ring_zone": r["ring_zone"],
                "district": r["district"],
                "road_location": r["road_location"],
                "approx_enu_x_km": r["approx_enu_km"][0],
                "approx_enu_y_km": r["approx_enu_km"][1],
                "panoid": r["panoid"],
                "capture_date": r["capture_date"],
                "heading_deg": r["heading_deg"],
                "width": r["width"],
                "height": r["height"],
                "bytes": r["bytes"],
                "sha256": r["sha256"],
                "title_zh": r["title_zh"],
                "modeling_tags": " / ".join(r["modeling_tags"]),
                "description_zh": r["description_zh"],
            })

    # Write comprehensive refs/BJ_CBD/streetview/README.md
    by_ring: Dict[str, List[Dict[str, Any]]] = {}
    for r in sv_records:
        by_ring.setdefault(r["ring_code"], []).append(r)

    ring_titles = [
        ("ring2", "一、二环路 · 皇城中轴与金融街/朝阳门/建国门（6 站）"),
        ("ring3", "二、三环路 · 国贸 CBD 核心区、四大扩展区与三里屯/芳草地/SKP/双井/西三环（21 站）"),
        ("ring4", "三、四环路 · 奥林匹克公园鸟巢、望京 SOHO 与中关村大街科创走廊（3 站）"),
        ("ring5", "四、五环路 · 石景山首钢园、颐和园、798 艺术区、丰台总部基地与亦庄荣京东街 R46 集成区（7 站 + `refs/BJ/` 15 张实拍）"),
        ("ring5_6", "五、五环至六环新城科创与山水走廊 · 西二旗后厂村、卢沟桥宛平城、大兴黄村、亦庄南区、顺义国展、天通苑、香山（7 站）"),
        ("ring6", "六、六环路（G4501 全长 187.6 km 东南西北主路断面）与副中心三大文化建筑、环球影城、首都机场 T3、未来科学城、良乡大学城、门头沟永定楼（15 站 + `refs/BJ_6TH_RING/` 15 张开源实景）"),
    ]
    md_lines = [
        "# 北京二环 → 六环（G4501）`2,862 km²` 全市域第一视角街景参考数据集（共 59 站全景街景 + 30 张开源授权实景）",
        "",
        "本目录归档了覆盖北京 **二环、三环、四环、五环、五六环新城科创走廊及六环路（G4501 高速主路与四大门户枢纽）** 共 **59 张** 高清第一视角地面街景参考截图（全部通过完整性与 SHA-256 唯一性校验，详见同目录 [`manifest.json`](manifest.json) 与 [`manifest.csv`](manifest.csv)），协同仓库内 [`refs/BJ_6TH_RING/`](../../BJ_6TH_RING/README.md)（15 张六环开源授权实景）与 [`refs/BJ/`](../../BJ/README.md)（15 张东南五环亦庄荣京东街站 A1 开源授权实拍），构成总计 **89 张** 全北京 `53 km × 54 km`（`2,862 km²`，横跨 13 个行政区/经开区）地面人眼尺度视觉参考基准库。",
        "",
        "> **合规说明**：本目录街景截图仅作城市空间布局、道路断面、护栏街具与建筑形态的目视建模参考，生成器绝不从街景截图中裁剪或提取贴图纹理，亦不用于模型训练。",
        "",
        "## 环线覆盖统计",
        "",
        "| 环线分区 | 街景站点数 | 开源实景数 | 覆盖行政区与重点片区 |",
        "| :--- | :---: | :---: | :--- |",
        f"| **二环皇城·金融街** | {len(by_ring.get('ring2', []))} | — | 东城区、西城区、朝阳区（天安门、国家大剧院、前门正阳门、金融街、朝阳门银河SOHO、建国门） |",
        f"| **三环国贸CBD商圈** | {len(by_ring.get('ring3', []))} | — | 朝阳区、海淀区（国贸桥、中国尊、央视、银泰、建外SOHO、世贸天阶、WFC、通惠河、三里屯、芳草地、SKP/华贸、双井、中央电视塔） |",
        f"| **四环奥园·望京·中关村** | {len(by_ring.get('ring4', []))} | — | 朝阳区、海淀区（奥林匹克公园鸟巢、望京SOHO、中关村大街天桥科创群） |",
        f"| **五环重点产业与山水片区** | {len(by_ring.get('ring5', []))} | 15 (`refs/BJ/`) | 石景山区、海淀区、朝阳区、丰台区、亦庄经开区（首钢三号高炉/大跳台/冷却塔、颐和园佛香阁、798包豪斯、丰台科技园总部基地、亦庄荣京东街R46全要素同框） |",
        f"| **五六环新城科创与历史走廊** | {len(by_ring.get('ring5_6', []))} | 2 (`refs/BJ_6TH_RING/`) | 海淀区、丰台区、大兴区、亦庄经开区、顺义区、昌平区（西二旗后厂村软件园、卢沟桥宛平城、大兴黄村新城、亦庄同济南路、顺义新国展15号线、天通苑立汤路5号线、香山西郊线） |",
        f"| **六环 G4501 主路与门户新城** | {len(by_ring.get('ring6', []))} | 13 (`refs/BJ_6TH_RING/`) | 通州区、顺义区、昌平区、门头沟区、房山区、大兴区（东/南/西/北六环 G4501 高速标准断面与穿山互通、副中心三大文化建筑、运河商务区、环球影城、首都机场T3全流程、昌平未来科学城、房山良乡大学城、门头沟永定楼） |",
        f"| **合计** | **59** | **30** | **13 个行政区 / 经开区，`2,862 km²`（`53 km × 54 km`）全环线覆盖** |",
        "",
    ]

    for rcode, heading in ring_titles:
        md_lines.append(f"## {heading}")
        md_lines.append("")
        md_lines.append("| 编号 | 文件 | 行政区 | 道路 / 机位位置 | 采集期 / 航向 | 核心建模参照要素 |")
        md_lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")
        for r in by_ring.get(rcode, []):
            hdg = f"{r['heading_deg']:.1f}°" if isinstance(r["heading_deg"], (int, float)) else "—"
            tags = " · ".join(r["modeling_tags"])
            md_lines.append(
                f"| `{r['id']}` | [{r['file']}]({r['file']}) (`{r['width']}×{r['height']}`) | {r['district']} | {r['road_location']} | `{r['capture_date']}` / `{hdg}` | {tags} |"
            )
        md_lines.append("")

    md_lines.append("## 七、四环—五环 360° 全环线走廊 22 大片区专项图库联动（共 96 张带 WGS-84 / `Tile_(tx,ty)` 坐标与朝向元数据）")
    md_lines.append("")
    md_lines.append("- 详见 [`../../BJ/baidu_streetview/README.md`](../../BJ/baidu_streetview/README.md) 与 [`../../BJ/baidu_streetview/manifest.json`](../../BJ/baidu_streetview/manifest.json)（覆盖北10区 + 东4区 + 南4区 + 西4区共 22 个城市风貌区、48 块独立 `1 km × 1 km` 国贸原点瓦片，含 83 张道路断面/立面广角与 13 张高倍变焦构件/PBR风化/古建斗拱特写，详见 [`../../../docs/beijing_4th_5th_ring_streetview_plan.md`](../../../docs/beijing_4th_5th_ring_streetview_plan.md)）。")
    md_lines.append("")

    (SV_DIR / "README.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    # Also load 15 Commons 6th-Ring photos + 15 Yizhuang BJ photos for the unified 89-image interactive HTML Atlas
    atlas_items: List[Dict[str, Any]] = []
    for r in sv_records:
        atlas_items.append({
            **r,
            "dataset": "baidu_streetview",
            "source_badge": "百度全景街景",
            "atlas_rel": f"streetview_refs/sv/{r['file']}",
            "repo_rel": f"refs/BJ_CBD/streetview/{r['file']}",
            "license": "内部目视参考（不提取贴图）",
            "author": "Baidu Street Panorama",
        })

    r6_manifest = json.loads((R6_DIR / "manifest.json").read_text(encoding="utf-8"))
    for idx, item in enumerate(r6_manifest, start=1):
        fname = item["file"]
        fpath = R6_DIR / fname
        if not fpath.is_file():
            continue
        w, h, nbytes, digest = inspect_image(fpath)
        dst = ATLAS_REFS_DIR / "r6" / fname
        if not dst.is_file() or dst.stat().st_size != nbytes:
            shutil.copy2(fpath, dst)
        rzone, dist, enu_km, desc_zh = COMMONS_6TH_METADATA.get(
            fname, ("东六环·北京城市副中心", "通州区", [19.0, -1.0], item["title"])
        )
        rcode = "ring5_6" if fname.startswith("lugou_") else "ring6"
        atlas_items.append({
            "id": f"R6_{idx:02d}",
            "dataset": "opensource_6th_ring",
            "source_badge": f"Wikimedia · {item.get('license', 'CC')}",
            "file": fname,
            "atlas_rel": f"streetview_refs/r6/{fname}",
            "repo_rel": f"refs/BJ_6TH_RING/{fname}",
            "ring_code": rcode,
            "ring_zone": rzone,
            "district": dist,
            "title_zh": desc_zh,
            "road_location": rzone.split("·")[-1],
            "approx_enu_km": enu_km,
            "panoid": item.get("description_url", ""),
            "capture_date": strip_html(str(item.get("captured_date", "")))[:10],
            "heading_deg": None,
            "license": item.get("license", "CC"),
            "author": strip_html(item.get("artist_html", "Wikimedia Commons")),
            "modeling_tags": [rzone.split("·")[-1], item.get("license", "CC"), "开源授权实景参考"],
            "description_zh": f"{desc_zh}（来源：{item.get('title', '')}，作者：{strip_html(item.get('artist_html', ''))}，许可：{item.get('license', '')}）",
            "width": w,
            "height": h,
            "bytes": nbytes,
            "sha256": digest,
        })

    bj_items = parse_bj_readme()
    for item in bj_items:
        src_p = BJ_DIR / item["file"]
        dst_p = ATLAS_REFS_DIR / "bj" / item["file"]
        if not dst_p.is_file() or dst_p.stat().st_size != item["bytes"]:
            shutil.copy2(src_p, dst_p)
        atlas_items.append(item)

    colleague_sv_manifest = BJ_DIR / "baidu_streetview" / "manifest.json"
    if colleague_sv_manifest.is_file():
        (ATLAS_REFS_DIR / "b45").mkdir(parents=True, exist_ok=True)
        c_data = json.loads(colleague_sv_manifest.read_text(encoding="utf-8"))
        for item in c_data.get("images", []):
            rel_f = item["file"]
            src_p = BJ_DIR / "baidu_streetview" / rel_f
            if not src_p.is_file():
                continue
            w, h, nbytes, digest = inspect_image(src_p)
            flat_name = rel_f.replace("/", "__")
            dst_p = ATLAS_REFS_DIR / "b45" / flat_name
            if not dst_p.is_file() or dst_p.stat().st_size != nbytes:
                shutil.copy2(src_p, dst_p)
            enu_m = item.get("enu_from_guomao_v6_m", [0.0, 0.0])
            enu_km = [round(enu_m[0] / 1000.0, 2), round(enu_m[1] / 1000.0, 2)]
            sec = item.get("district", "4th_5th_ring")
            atlas_items.append({
                "id": item["id"],
                "dataset": "baidu_streetview",
                "source_badge": "百度街景·四五环走廊" + ("特写" if item.get("is_closeup") else ""),
                "file": Path(rel_f).name,
                "atlas_rel": f"streetview_refs/b45/{flat_name}",
                "repo_rel": f"refs/BJ/baidu_streetview/{rel_f}",
                "ring_code": "ring4" if "4thRing" in rel_f else "ring5",
                "ring_zone": f"四五环走廊·{sec}",
                "district": sec,
                "title_zh": item.get("location_zh", item["id"]),
                "road_location": item.get("location_zh", sec),
                "approx_enu_km": enu_km,
                "panoid": item.get("panoid", ""),
                "capture_date": str(item.get("capture_datetime", ""))[:10],
                "heading_deg": item.get("heading_deg"),
                "license": "内部目视参考（不提取贴图）",
                "author": "Baidu Street Panorama",
                "modeling_tags": item.get("tags", []) + [item.get("compass_dir", "")],
                "description_zh": f"{item.get('location_zh', '')}（片区：{sec}，瓦片：{item.get('tile_1km_guomao_v6')}，朝向：{item.get('compass_dir', '')}，季节：{item.get('season', '')}）",
                "width": w,
                "height": h,
                "bytes": nbytes,
                "sha256": digest,
            })

    # Generate interactive HTML Street-View Reference Atlas
    html = generate_atlas_html(atlas_items)
    ATLAS_HTML.write_text(html, encoding="utf-8")
    print(
        f"[StreetView Atlas] Indexed {len(sv_records)} Baidu Street-View PNGs + "
        f"{len(atlas_items) - len(sv_records)} open-licensed photos = {len(atlas_items)} total references.\n"
        f"  -> {SV_DIR / 'manifest.json'}\n"
        f"  -> {SV_DIR / 'manifest.csv'}\n"
        f"  -> {SV_DIR / 'README.md'}\n"
        f"  -> {ATLAS_HTML}"
    )


def generate_atlas_html(items: List[Dict[str, Any]]) -> str:
    data_json = json.dumps(items, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AutoSim2 北京二环至六环 (2,862 km²) 全城街景与实景参考图集 (89 站)</title>
<style>
  :root {{
    --bg: #0b0f17;
    --panel: #131a26;
    --panel-2: #192233;
    --border: #26334d;
    --text: #e8eef9;
    --muted: #93a4c3;
    --accent: #38bdf8;
    --r2: #f59e0b;
    --r3: #38bdf8;
    --r4: #a78bfa;
    --r5: #34d399;
    --r56: #fb7185;
    --r6: #f97316;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
  }}
  header {{
    padding: 20px 28px;
    background: linear-gradient(135deg, #0f172a 0%, #172554 100%);
    border-bottom: 1px solid var(--border);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }}
  header h1 {{
    margin: 0;
    font-size: 21px;
    font-weight: 700;
    letter-spacing: 0.3px;
  }}
  header .sub {{
    color: var(--muted);
    font-size: 13px;
    margin-top: 4px;
  }}
  .stat-row {{
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
  }}
  .stat-pill {{
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 10px;
    padding: 8px 14px;
    text-align: center;
  }}
  .stat-pill .num {{ font-size: 18px; font-weight: 700; color: var(--accent); }}
  .stat-pill .lbl {{ font-size: 11px; color: var(--muted); }}
  .top-layout {{
    display: grid;
    grid-template-columns: 370px 1fr;
    gap: 18px;
    padding: 18px 24px 8px;
  }}
  @media (max-width: 1024px) {{
    .top-layout {{ grid-template-columns: 1fr; }}
  }}
  .radar-card {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px;
  }}
  .radar-title {{
    font-size: 13px;
    font-weight: 600;
    color: var(--muted);
    margin-bottom: 8px;
    display: flex;
    justify-content: space-between;
  }}
  #radarSvg {{
    width: 100%;
    height: 315px;
    background: #080c14;
    border-radius: 8px;
    border: 1px solid #1e293b;
    display: block;
  }}
  .controls-card {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 18px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 12px;
  }}
  .filter-group {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .filter-label {{ font-size: 12px; color: var(--muted); min-width: 68px; font-weight: 600; }}
  .chip {{
    background: var(--panel-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 12px;
    cursor: pointer;
    transition: all 0.15s;
  }}
  .chip:hover {{ border-color: var(--accent); }}
  .chip.active {{
    background: var(--accent);
    color: #06121e;
    border-color: var(--accent);
    font-weight: 700;
  }}
  .search-bar {{
    display: flex;
    gap: 10px;
    align-items: center;
    flex-wrap: wrap;
  }}
  .search-bar input {{
    flex: 1;
    min-width: 220px;
    background: #090d16;
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 9px 13px;
    font-size: 13px;
  }}
  .search-bar select {{
    background: #090d16;
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 9px 12px;
    font-size: 13px;
  }}
  .nav-link {{
    color: var(--accent);
    text-decoration: none;
    font-size: 13px;
    padding: 8px 13px;
    border: 1px solid rgba(56,189,248,0.4);
    border-radius: 8px;
    background: rgba(56,189,248,0.08);
  }}
  .nav-link:hover {{ background: rgba(56,189,248,0.18); }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(330px, 1fr));
    gap: 16px;
    padding: 12px 24px 36px;
  }}
  .card {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    transition: transform 0.14s, border-color 0.14s;
    cursor: pointer;
  }}
  .card:hover {{
    transform: translateY(-2px);
    border-color: var(--accent);
  }}
  .thumb-wrap {{
    position: relative;
    width: 100%;
    aspect-ratio: 16 / 10;
    background: #05080f;
    overflow: hidden;
  }}
  .thumb-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}
  .badge-top {{
    position: absolute;
    top: 8px;
    left: 8px;
    right: 8px;
    display: flex;
    justify-content: space-between;
    gap: 6px;
    pointer-events: none;
  }}
  .pill {{
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
    background: rgba(9, 13, 22, 0.84);
    backdrop-filter: blur(4px);
    border: 1px solid rgba(255,255,255,0.15);
  }}
  .card-body {{
    padding: 12px 14px 14px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    flex: 1;
  }}
  .card-title {{
    font-size: 14px;
    font-weight: 700;
    color: #f8fafc;
  }}
  .card-loc {{
    font-size: 12px;
    color: var(--accent);
  }}
  .card-desc {{
    font-size: 12px;
    color: var(--muted);
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }}
  .tag-list {{
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-top: auto;
    padding-top: 6px;
  }}
  .tag {{
    font-size: 11px;
    padding: 2px 7px;
    border-radius: 5px;
    background: var(--panel-2);
    color: #cbd5e1;
    border: 1px solid #2b3954;
  }}
  .meta-foot {{
    font-size: 11px;
    color: #7c8ea8;
    border-top: 1px solid #1e293b;
    padding-top: 6px;
    margin-top: 4px;
    display: flex;
    justify-content: space-between;
  }}
  /* Lightbox */
  .modal {{
    position: fixed;
    inset: 0;
    background: rgba(3, 7, 15, 0.92);
    display: none;
    align-items: center;
    justify-content: center;
    z-index: 1000;
    padding: 20px;
  }}
  .modal.open {{ display: flex; }}
  .modal-box {{
    max-width: 1360px;
    width: 100%;
    max-height: 94vh;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
    display: grid;
    grid-template-columns: 1fr 360px;
  }}
  @media (max-width: 980px) {{
    .modal-box {{ grid-template-columns: 1fr; overflow-y: auto; }}
  }}
  .modal-img-wrap {{
    background: #04070d;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 460px;
    max-height: 88vh;
    position: relative;
  }}
  .modal-img-wrap img {{
    max-width: 100%;
    max-height: 88vh;
    object-fit: contain;
  }}
  .modal-nav {{
    position: absolute;
    top: 50%;
    transform: translateY(-50%);
    background: rgba(15, 23, 42, 0.85);
    color: #fff;
    border: 1px solid var(--border);
    width: 40px;
    height: 40px;
    border-radius: 50%;
    font-size: 18px;
    cursor: pointer;
  }}
  .modal-nav.prev {{ left: 12px; }}
  .modal-nav.next {{ right: 12px; }}
  .modal-info {{
    padding: 18px;
    overflow-y: auto;
    border-left: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .kv {{ font-size: 12px; color: var(--muted); }}
  .kv strong {{ color: var(--text); }}
  .close-btn {{
    align-self: flex-end;
    background: var(--panel-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 5px 12px;
    cursor: pointer;
  }}
</style>
</head>
<body>
<header>
  <div>
    <h1>北京二环 → 六环（G4501）全城街景与开源实景参考图集</h1>
    <div class="sub">统一国贸桥 ENU 原点 (39.9105°N, 116.4565°E) · 覆盖 53 km × 54 km (2,862 km²) · 全部通过离线图像尺寸与 SHA-256 唯一性核验</div>
  </div>
  <div class="stat-row">
    <div class="stat-pill"><div class="num" id="statTotal">185</div><div class="lbl">总实景参考图</div></div>
    <div class="stat-pill"><div class="num" id="statSv">155</div><div class="lbl">百度第一视角街景</div></div>
    <div class="stat-pill"><div class="num" id="statOs">30</div><div class="lbl">CC/PD 开源授权实拍</div></div>
    <div class="stat-pill"><div class="num">22+13</div><div class="lbl">片区与行政区全覆盖</div></div>
    <div class="stat-pill"><div class="num">二→六环</div><div class="lbl">G4501 全环闭合</div></div>
  </div>
</header>

<section class="top-layout">
  <div class="radar-card">
    <div class="radar-title">
      <span>北京二至六环 (53×54 km) 采集点空间分布图</span>
      <span id="hoverHint" style="color:#38bdf8;">点击圆点查看实景</span>
    </div>
    <svg id="radarSvg" viewBox="-33 -30 59 60"></svg>
  </div>

  <div class="controls-card">
    <div class="search-bar">
      <input id="searchInput" type="text" placeholder="搜索道路、地标、片区、panoid 或建模特征（如：天桥、护栏、大运河博物馆、首都机场T3、G4501、荣京东街）..." />
      <select id="districtSelect">
        <option value="all">全部行政区 / 经开区 (13)</option>
      </select>
      <a class="nav-link" href="./viewer_360.html">打开 20 站 360° 渲染漫游 ↗</a>
    </div>

    <div class="filter-group" id="ringChips">
      <span class="filter-label">环线筛选：</span>
      <button class="chip active" data-ring="all">全部</button>
      <button class="chip" data-ring="ring2">二环皇城·金融街</button>
      <button class="chip" data-ring="ring3">三环国贸CBD商圈</button>
      <button class="chip" data-ring="ring4">四环奥园·望京·中关村</button>
      <button class="chip" data-ring="ring5">五环首钢·颐和园·798·亦庄</button>
      <button class="chip" data-ring="ring5_6">五六环新城科创走廊</button>
      <button class="chip" data-ring="ring6">六环 G4501 高速与四大门户</button>
    </div>

    <div class="filter-group" id="sourceChips">
      <span class="filter-label">图源筛选：</span>
      <button class="chip active" data-src="all">全部图源 (89)</button>
      <button class="chip" data-src="baidu_streetview">百度全景街景 (59)</button>
      <button class="chip" data-src="opensource">Wikimedia / Mapillary 开源实拍 (30)</button>
      <span id="countSummary" style="margin-left:auto;font-size:12px;color:#93a4c3;"></span>
    </div>
  </div>
</section>

<main class="grid" id="cardGrid"></main>

<div class="modal" id="lightbox">
  <div class="modal-box">
    <div class="modal-img-wrap">
      <button class="modal-nav prev" id="prevBtn" title="上一张 (←)">‹</button>
      <img id="modalImg" src="" alt="" />
      <button class="modal-nav next" id="nextBtn" title="下一张 (→)">›</button>
    </div>
    <div class="modal-info">
      <button class="close-btn" id="closeBtn">关闭 (Esc)</button>
      <div id="modalBadges" style="display:flex;gap:6px;flex-wrap:wrap;"></div>
      <h3 id="modalTitle" style="margin:2px 0;font-size:16px;"></h3>
      <div id="modalLoc" style="color:#38bdf8;font-size:13px;"></div>
      <p id="modalDesc" style="font-size:13px;color:#cbd5e1;margin:4px 0;"></p>
      <div id="modalTags" class="tag-list" style="margin-top:0;"></div>
      <hr style="border:none;border-top:1px solid #26334d;width:100%;margin:4px 0;" />
      <div class="kv"><strong>仓库路径：</strong><code id="modalPath" style="word-break:break-all;color:#93c5fd;"></code></div>
      <div class="kv"><strong>ENU 坐标 (距国贸桥)：</strong><span id="modalEnu"></span></div>
      <div class="kv"><strong>拍摄日期 / 航向：</strong><span id="modalDateHdg"></span></div>
      <div class="kv"><strong>图源标识 / Panoid：</strong><code id="modalPanoid" style="word-break:break-all;"></code></div>
      <div class="kv"><strong>分辨率 / 大小：</strong><span id="modalSize"></span></div>
      <div class="kv"><strong>许可与用途：</strong><span id="modalLic"></span></div>
      <div class="kv"><strong>SHA-256：</strong><code id="modalSha" style="font-size:10px;word-break:break-all;"></code></div>
    </div>
  </div>
</div>

<script>
const ITEMS = {data_json};
const RING_COLORS = {{
  ring2: "#f59e0b",
  ring3: "#38bdf8",
  ring4: "#a78bfa",
  ring5: "#34d399",
  ring5_6: "#fb7185",
  ring6: "#f97316"
}};

let activeRing = "all";
let activeSrc = "all";
let activeDistrict = "all";
let query = "";
let filtered = [...ITEMS];
let currentIdx = 0;

// Populate district dropdown
const districts = Array.from(new Set(ITEMS.map(i => i.district))).sort();
const distSel = document.getElementById("districtSelect");
districts.forEach(d => {{
  const cnt = ITEMS.filter(i => i.district === d).length;
  const opt = document.createElement("option");
  opt.value = d;
  opt.textContent = `${{d}} (${{cnt}})`;
  distSel.appendChild(opt);
}});

// Populate counts on ring buttons
document.querySelectorAll("#ringChips .chip").forEach(btn => {{
  const r = btn.dataset.ring;
  const cnt = r === "all" ? ITEMS.length : ITEMS.filter(i => i.ring_code === r).length;
  btn.textContent = `${{btn.textContent}} (${{cnt}})`;
  btn.addEventListener("click", () => {{
    document.querySelectorAll("#ringChips .chip").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activeRing = r;
    const svTotal = ITEMS.filter(i => i.dataset === "baidu_streetview").length;
    const osTotal = ITEMS.length - svTotal;
    document.getElementById("statTotal").textContent = ITEMS.length;
    document.getElementById("statSv").textContent = svTotal;
    document.getElementById("statOs").textContent = osTotal;
    document.querySelector('[data-src="all"]').textContent = `全部图源 (${{ITEMS.length}})`;
    document.querySelector('[data-src="baidu_streetview"]').textContent = `百度全景街景 (${{svTotal}})`;
    document.querySelector('[data-src="opensource"]').textContent = `Wikimedia / Mapillary 开源实拍 (${{osTotal}})`;
    applyFilter();
  }});
}});

document.querySelectorAll("#sourceChips .chip").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll("#sourceChips .chip").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activeSrc = btn.dataset.src;
    const svTotal = ITEMS.filter(i => i.dataset === "baidu_streetview").length;
    const osTotal = ITEMS.length - svTotal;
    document.getElementById("statTotal").textContent = ITEMS.length;
    document.getElementById("statSv").textContent = svTotal;
    document.getElementById("statOs").textContent = osTotal;
    document.querySelector('[data-src="all"]').textContent = `全部图源 (${{ITEMS.length}})`;
    document.querySelector('[data-src="baidu_streetview"]').textContent = `百度全景街景 (${{svTotal}})`;
    document.querySelector('[data-src="opensource"]').textContent = `Wikimedia / Mapillary 开源实拍 (${{osTotal}})`;
    applyFilter();
  }});
}});

distSel.addEventListener("change", () => {{
  activeDistrict = distSel.value;
  applyFilter();
}});

document.getElementById("searchInput").addEventListener("input", e => {{
  query = e.target.value.trim().toLowerCase();
  applyFilter();
}});

function drawRadar() {{
  const svg = document.getElementById("radarSvg");
  // Approximate Beijing 2nd..6th Ring boxes/loops centered around Forbidden City (-5.1, +0.3) in Guomao ENU km
  // Note SVG Y goes down, so svgY = -enu_y_km
  const rings = [
    {{ rx: 3.3, ry: 3.8, cx: -5.1, cy: -0.3, color: "#f59e0b", label: "二环" }},
    {{ rx: 5.5, ry: 6.2, cx: -5.1, cy: -0.5, color: "#38bdf8", label: "三环" }},
    {{ rx: 8.6, ry: 9.2, cx: -5.0, cy: -1.0, color: "#a78bfa", label: "四环" }},
    {{ rx: 14.5, ry: 15.2, cx: -5.2, cy: -1.2, color: "#34d399", label: "五环" }},
    {{ rx: 25.8, ry: 25.5, cx: -3.8, cy: -1.0, color: "#f97316", label: "六环 G4501" }},
  ];
  let html = `
    <line x1="-32" y1="0" x2="25" y2="0" stroke="#1e293b" stroke-width="0.25" stroke-dasharray="0.8 0.8"/>
    <line x1="-5.1" y1="-29" x2="-5.1" y2="29" stroke="#1e293b" stroke-width="0.25" stroke-dasharray="0.8 0.8"/>
  `;
  rings.forEach(r => {{
    html += `<rect x="${{r.cx - r.rx}}" y="${{r.cy - r.ry}}" width="${{r.rx*2}}" height="${{r.ry*2}}" rx="${{r.rx*0.34}}" fill="none" stroke="${{r.color}}" stroke-opacity="0.38" stroke-width="0.32"/>`;
    html += `<text x="${{r.cx + r.rx - 4.2}}" y="${{r.cy - r.ry + 1.9}}" fill="${{r.color}}" fill-opacity="0.78" font-size="1.65">${{r.label}}</text>`;
  }});
  filtered.forEach((item, idx) => {{
    const x = item.approx_enu_km[0];
    const y = -item.approx_enu_km[1];
    const c = RING_COLORS[item.ring_code] || "#38bdf8";
    const rad = item.dataset === "baidu_streetview" ? 0.82 : 0.62;
    html += `<circle cx="${{x}}" cy="${{y}}" r="${{rad}}" fill="${{c}}" stroke="#05080f" stroke-width="0.22" style="cursor:pointer" data-idx="${{idx}}">
      <title>${{item.id}} · ${{item.title_zh}} (${{item.district}})</title>
    </circle>`;
  }});
  svg.innerHTML = html;
  svg.querySelectorAll("circle").forEach(el => {{
    el.addEventListener("click", () => openModal(Number(el.dataset.idx)));
  }});
}}

function applyFilter() {{
  filtered = ITEMS.filter(item => {{
    if (activeRing !== "all" && item.ring_code !== activeRing) return false;
    if (activeSrc === "baidu_streetview" && item.dataset !== "baidu_streetview") return false;
    if (activeSrc === "opensource" && item.dataset === "baidu_streetview") return false;
    if (activeDistrict !== "all" && item.district !== activeDistrict) return false;
    if (query) {{
      const hay = [
        item.id, item.file, item.title_zh, item.road_location, item.district,
        item.ring_zone, item.panoid, item.description_zh, ...(item.modeling_tags || [])
      ].join(" ").toLowerCase();
      if (!hay.includes(query)) return false;
    }}
    return true;
  }});
  document.getElementById("countSummary").textContent = `当前显示 ${{filtered.length}} / ${{ITEMS.length}} 张参考图`;
  renderGrid();
  drawRadar();
}}

function renderGrid() {{
  const grid = document.getElementById("cardGrid");
  grid.innerHTML = filtered.map((item, idx) => {{
    const c = RING_COLORS[item.ring_code] || "#38bdf8";
    const tags = (item.modeling_tags || []).slice(0, 4).map(t => `<span class="tag">${{t}}</span>`).join("");
    const kb = Math.round(item.bytes / 1024);
    return `
      <article class="card" data-idx="${{idx}}">
        <div class="thumb-wrap">
          <img loading="lazy" src="./${{item.atlas_rel}}" alt="${{item.title_zh}}" />
          <div class="badge-top">
            <span class="pill" style="color:${{c}};border-color:${{c}}55;">${{item.id}} · ${{item.district}}</span>
            <span class="pill">${{item.source_badge}}</span>
          </div>
        </div>
        <div class="card-body">
          <div class="card-title">${{item.title_zh}}</div>
          <div class="card-loc">${{item.ring_zone}} · ${{item.road_location}}</div>
          <div class="card-desc">${{item.description_zh}}</div>
          <div class="tag-list">${{tags}}</div>
          <div class="meta-foot">
            <span>${{item.width}}×${{item.height}} (${{kb}} KB)</span>
            <span>ENU (${{item.approx_enu_km[0].toFixed(1)}}, ${{item.approx_enu_km[1].toFixed(1)}}) km · ${{item.capture_date}}</span>
          </div>
        </div>
      </article>
    `;
  }}).join("");
  grid.querySelectorAll(".card").forEach(card => {{
    card.addEventListener("click", () => openModal(Number(card.dataset.idx)));
  }});
}}

function openModal(idx) {{
  if (!filtered.length) return;
  currentIdx = (idx + filtered.length) % filtered.length;
  const item = filtered[currentIdx];
  const c = RING_COLORS[item.ring_code] || "#38bdf8";
  document.getElementById("modalImg").src = `./${{item.atlas_rel}}`;
  document.getElementById("modalBadges").innerHTML = `
    <span class="pill" style="color:${{c}};border-color:${{c}}66;">${{item.id}} · ${{item.ring_zone}}</span>
    <span class="pill">${{item.district}}</span>
    <span class="pill">${{item.source_badge}}</span>
  `;
  document.getElementById("modalTitle").textContent = item.title_zh;
  document.getElementById("modalLoc").textContent = item.road_location;
  document.getElementById("modalDesc").textContent = item.description_zh;
  document.getElementById("modalTags").innerHTML = (item.modeling_tags || []).map(t => `<span class="tag">${{t}}</span>`).join("");
  document.getElementById("modalPath").textContent = item.repo_rel;
  document.getElementById("modalEnu").textContent = `X = ${{item.approx_enu_km[0].toFixed(2)}} km, Y = ${{item.approx_enu_km[1].toFixed(2)}} km`;
  const hdg = typeof item.heading_deg === "number" ? ` / 航向 ${{item.heading_deg.toFixed(1)}}°` : "";
  document.getElementById("modalDateHdg").textContent = `${{item.capture_date}}${{hdg}}`;
  document.getElementById("modalPanoid").textContent = item.panoid || "—";
  document.getElementById("modalSize").textContent = `${{item.width}} × ${{item.height}} px (${{(item.bytes / 1024).toFixed(1)}} KB)`;
  document.getElementById("modalLic").textContent = `${{item.license}} · 作者：${{item.author}}`;
  document.getElementById("modalSha").textContent = item.sha256;
  document.getElementById("lightbox").classList.add("open");
}}

document.getElementById("closeBtn").addEventListener("click", () => document.getElementById("lightbox").classList.remove("open"));
document.getElementById("prevBtn").addEventListener("click", () => openModal(currentIdx - 1));
document.getElementById("nextBtn").addEventListener("click", () => openModal(currentIdx + 1));
document.getElementById("lightbox").addEventListener("click", e => {{
  if (e.target.id === "lightbox") document.getElementById("lightbox").classList.remove("open");
}});
window.addEventListener("keydown", e => {{
  if (!document.getElementById("lightbox").classList.contains("open")) return;
  if (e.key === "Escape") document.getElementById("lightbox").classList.remove("open");
  if (e.key === "ArrowLeft") openModal(currentIdx - 1);
  if (e.key === "ArrowRight") openModal(currentIdx + 1);
}});

applyFilter();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    build_all()
