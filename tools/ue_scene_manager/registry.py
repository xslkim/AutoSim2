"""Unified registry of Beijing street parcels, panorama layers, traffic presets,
optimization profiles, and standalone UE 5.9 project templates.

All coordinates use the project-wide Guomao ENU frame:
  origin_wgs84 = (39.9105 N, 116.4565 E), +X = East (m), +Y = North (m), +Z = Up (m).
Existing ue/AutoSim2City and outputs/beijing_local/versions/* remain strictly read-only.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
CATALOG_CSV = REPO_ROOT / "docs" / "parallel" / "BJ13-catalog.csv"
PACKS_ROOT = REPO_ROOT / "outputs" / "ue_scene_packs"
UE_ROOT = REPO_ROOT / "ue"
SHARED_DDC_PATH = UE_ROOT / "SharedDDC"
CONFIGS_DIR = REPO_ROOT / "configs" / "ue_projects"
OSM_SQLITE = REPO_ROOT / "outputs" / "beijing_city" / "source.sqlite"
BOUNDARY_JSON = REPO_ROOT / "outputs" / "beijing_city" / "boundary.json"
VEHICLES_DIR = REPO_ROOT / "outputs" / "beijing_sim" / "01" / "vehicles"

# Newly authored procedural street & district packages stored under outputs/ue_scene_packs/districts/
CUSTOM_PARCELS: Dict[str, Dict[str, Any]] = {
    "hepingli-core": {
        "job": "hepingli-core",
        "place": "和平里西街北街十字与天丰利东单菜市场",
        "version": "ue-pack-v1",
        "bounds_xy_m": [-4400.0, 4800.0, -3100.0, 5800.0],
        "district_group": "hepingli",
    },
    "hepingli-ditan": {
        "job": "hepingli-ditan",
        "place": "和平里南段与地坛东门红墙中粮置地",
        "version": "ue-pack-v1",
        "bounds_xy_m": [-4700.0, 4150.0, -3400.0, 4800.0],
        "district_group": "hepingli",
    },
    "hepingli-bridge": {
        "job": "hepingli-bridge",
        "place": "北三环和平西桥至和平东桥走廊",
        "version": "ue-pack-v1",
        "bounds_xy_m": [-4300.0, 5800.0, -2900.0, 6480.0],
        "district_group": "hepingli",
    },
    "hepingli-master": {
        "job": "hepingli-master",
        "place": "大和平里全域2.1x2.55km高精连片包（5号线A2口/东单菜市场深灰石材楼/天丰利商业MALL/苏式红砖坡顶七区/和平里医院/地坛东门50m松柏退界/金鼎轩糖果TANGO南口/中粮置地16F双塔/和平西桥东桥）",
        "version": "rev_03_polish",
        "bounds_xy_m": [-4800.0, 4050.0, -2700.0, 6600.0],
        "district_group": "hepingli",
    },
    "taiyanggong-master": {
        "job": "taiyanggong-master",
        "place": "太阳宫凯德MALL与太阳宫北街1.8x2.0km高精连片包（凯德MALL太阳宫弧形综合体/太阳公元与凤凰城高层住宅群/太阳宫北街红砖景墙与林荫道）",
        "version": "rev_03_polish",
        "bounds_xy_m": [-2150.0, 5950.0, -350.0, 7950.0],
        "district_group": "hepingli",
    },
    "guomao-cbd-core": {
        "job": "guomao-cbd-core",
        "place": "国贸桥大北窑核心地标群（中国尊/央视/国贸三期）",
        "version": "ue-pack-v1",
        "bounds_xy_m": [-950.0, -900.0, 1150.0, 1050.0],
        "district_group": "guomao",
    },
    "guomao-cbd-master": {
        "job": "guomao-cbd-master",
        "place": "大国贸全域4.0x3.5km高精连片包（中国尊裙摆/国贸桥三层立交/爱马仕E1口/央视/银泰镂空石塔/建外SOHO19塔/世贸天阶天幕/万达SKP/WFC京广/通惠河汉白玉栏杆）",
        "version": "rev_03_polish",
        "bounds_xy_m": [-1650.0, -1850.0, 2350.0, 1650.0],
        "district_group": "guomao",
    },
    "joy-pilot-master": {
        "job": "joy-pilot-master",
        "place": "朝阳北路青年路大悦城1.45x1.3km高精连片包（朝阳大悦城综合体/青年路两侧高层商住群与林荫分车带）",
        "version": "rev_03_polish",
        "bounds_xy_m": [4100.0, 750.0, 5550.0, 2050.0],
        "district_group": "guomao",
    },
    "jinchan-master": {
        "job": "jinchan-master",
        "place": "东四环外金蝉西路与富力又一城1.2x2.3km高精连片包（金蝉南北走廊/富力又一城25F+高层住宅群/化工路林荫街景）",
        "version": "rev_03_polish",
        "bounds_xy_m": [2750.0, -5850.0, 3950.0, -3550.0],
        "district_group": "guomao",
    },
    "wangjing-master": {
        "job": "wangjing-master",
        "place": "望京核心连片区全局统一BEV三维场景（望京SOHO/绿地中心260m/保利/阿里/金辉/华彩/西园四区）",
        "version": "rev_01_bev",
        "bounds_xy_m": [-100.0, 8900.0, 3100.0, 11400.0],
        "district_group": "wangjing",
    },
    "wangjing-north-core": {
        "job": "wangjing-north-core",
        "place": "大望京北核心四区全域精修包（望京SOHO/绿地中心260m/保利/阿里/金辉/浦项/华彩/西园四区韩国城）",
        "version": "rev_04_polish",
        "bounds_xy_m": [-500.0, 8850.0, 3800.0, 11400.0],
        "district_group": "wangjing",
    },
    "wangjing-south-hub": {
        "job": "wangjing-south-hub",
        "place": "大望京南东四区全域精修包（四元桥宜家家居w996319871/京密路机场线高架/798艺术区/751蒸汽管道煤气罐）",
        "version": "rev_04_polish",
        "bounds_xy_m": [-500.0, 6900.0, 3800.0, 8850.0],
        "district_group": "wangjing",
    },
    "zhongguancun-master": {
        "job": "zhongguancun-master",
        "place": "大中关村全域3.5x2.4km高精连片包（中关村大街天桥/鼎好DH3银蓝塔楼/海龙科贸/e世界/领展欧美汇/北四环一号桥/理想国际/知春路13号线黄钢梁站/清华科技园启迪四塔/五道口波浪高架站与华联优盛）",
        "version": "rev_02_polish",
        "bounds_xy_m": [-13350.0, 6850.0, -9850.0, 9250.0],
        "district_group": "zhongguancun",
    },
    "xueyuan-xueqing-master": {
        "job": "xueyuan-xueqing-master",
        "place": "学院路—清华东路—学清路1.1x2.3km高校科创连片包（北京林业大学学研大厦竖向遮阳板高塔与校园砖铁围墙/中国矿业大学/圣熙8号购物中心）",
        "version": "rev_02_polish",
        "bounds_xy_m": [-9850.0, 8950.0, -8750.0, 11250.0],
        "district_group": "zhongguancun",
    },
    "shangdi-master": {
        "job": "shangdi-master",
        "place": "上地—清河科创枢纽2.3x3.2km全域高精连片包（实创大厦/高立二千研发院落/上地十街辉煌国际四塔/清河高铁站飞翼金顶与西广场沥青落客车道/13号线上地站与G7京新高速斜拉桥）",
        "version": "rev_02_polish",
        "bounds_xy_m": [-14200.0, 12900.0, -11900.0, 16100.0],
        "district_group": "shangdi",
    },
    "olympic-master": {
        "job": "olympic-master",
        "place": "奥林匹克中心区与北中轴4.1x3.3km全域高精连片包（国家体育场鸟巢镂空鞍形钢箱梁与北辰路前景/水立方多尺度ETFE气枕/盘古大观白石柱廊五连塔/玲珑塔与国家会议中心/安立路中央BRT岛站/大屯路东换乘廊桥/北苑路5号线高架）",
        "version": "rev_02_polish",
        "bounds_xy_m": [-6980.0, 7900.0, -2850.0, 11150.0],
        "district_group": "olympic",
    },
    "g6-beishatan-master": {
        "job": "g6-beishatan-master",
        "place": "G6京藏高速与北沙滩桥1.77x1.9km高精连片包（北沙滩跨线立交桥/G6京藏高速主辅路护栏与蓝色门架路牌/MACA高层建筑群/中国农大东校区）",
        "version": "rev_02_polish",
        "bounds_xy_m": [-8750.0, 8950.0, -6980.0, 10850.0],
        "district_group": "olympic",
    },
    "fengtai-abp-master": {
        "job": "fengtai-abp-master",
        "place": "丰台科技园与总部基地2.35x1.5km高精连片包（丰科路诺德中心/汉威国际双侧摩天群/丰科万达广场/9号线丰台科技园站/丰台总部基地ABP独栋矩阵）",
        "version": "rev_02_polish",
        "bounds_xy_m": [-16100.0, -10350.0, -13750.0, -8850.0],
        "district_group": "fengtai",
    },
    "nanyuan-xingong-master": {
        "job": "nanyuan-xingong-master",
        "place": "新宫—南苑南中轴4.2x2.5km高精连片包（北京槐房万达广场白褐菱格立面与凹入中庭/地铁新宫站/南中轴南苑路BRT1蓝色封闭岛站与电车线网/和义东里与大红门商贸走廊）",
        "version": "rev_02_polish",
        "bounds_xy_m": [-8900.0, -11600.0, -4700.0, -9100.0],
        "district_group": "fengtai",
    },
    "fushi-tiancun-master": {
        "job": "fushi-tiancun-master",
        "place": "京西阜石路BRT4高架与田村京粮广场1.8x1.7km高精连片包（阜石路连续高架箱梁与BRT4走廊/田村路京粮广场商业立面与街景）",
        "version": "rev_02_polish",
        "bounds_xy_m": [-18850.0, 950.0, -17050.0, 2650.0],
        "district_group": "fengtai",
    },
}

# Multi-tier citywide Beijing Panorama layers stored under outputs/ue_scene_packs/panorama/
PANORAMA_LAYERS: Dict[str, Dict[str, Any]] = {
    "panorama-landmarks": {
        "id": "panorama-landmarks",
        "title": "北京二至六环标志建筑群（故宫/天坛/国贸/奥运/望京/首钢/颐和园/副中心/T3）",
        "max_draw_distance_m": 45000.0,
        "cast_shadow": True,
    },
    "panorama-arterials": {
        "id": "panorama-arterials",
        "title": "北京二环至六环主干路网、河湖水系与大型城市公园基底",
        "max_draw_distance_m": 55000.0,
        "cast_shadow": False,
    },
    "panorama-inner-fabric": {
        "id": "panorama-inner-fabric",
        "title": "二至四环中心城区 OSM 城市体块（含挂载高精街区自动挖孔去重）",
        "max_draw_distance_m": 22000.0,
        "cast_shadow": True,
    },
    "panorama-outer-fabric": {
        "id": "panorama-outer-fabric",
        "title": "四至六环外围城区与新城 OSM 远景天际线体块",
        "max_draw_distance_m": 38000.0,
        "cast_shadow": False,
    },
}

# Rendering optimization tiers for DefaultEngine.ini + Scalability + Mesh Culling
OPTIMIZATION_PROFILES: Dict[str, Dict[str, Any]] = {
    "performance": {
        "description": "高帧率实时仿真档（Software Lumen + TSR 75% + 精简阴影页池 + 激进远景裁剪，目标 90-140+ FPS）",
        "screen_percentage": 75,
        "hw_raytracing": False,
        "vsm_max_physical_pages": 4096,
        "vsm_lod_bias": 0.5,
        "nanite_max_pixels_per_edge": 1.25,
        "lumen_scene_view_distance": 18000.0,
        "lumen_temporal_frames": 8,
        "ssr_quality": 2,
        "texture_pool_mb": 3072,
        "detail_cull_m": 320.0,
        "traffic_cull_m": 420.0,
        "context_cull_m": 1800.0,
        "surround_cull_m": 4500.0,
        "foliage_lod_radius_m": 240.0,
        "generate_distance_fields_on_surround": False,
    },
    "balanced": {
        "description": "均衡画质与效率档（Software Lumen + Screen Traces + TSR 85% + Opaque/Glass Nanite 分离，目标 60-100+ FPS）",
        "screen_percentage": 85,
        "hw_raytracing": False,
        "vsm_max_physical_pages": 6144,
        "vsm_lod_bias": 0.0,
        "nanite_max_pixels_per_edge": 1.0,
        "lumen_scene_view_distance": 28000.0,
        "lumen_temporal_frames": 12,
        "ssr_quality": 3,
        "texture_pool_mb": 4096,
        "detail_cull_m": 500.0,
        "traffic_cull_m": 650.0,
        "context_cull_m": 2800.0,
        "surround_cull_m": 7000.0,
        "foliage_lod_radius_m": 380.0,
        "generate_distance_fields_on_surround": False,
    },
    "quality": {
        "description": "高画质视觉检视档（Hardware RayTracing Lumen + 100% 原生分辨率 + 8192 VSM 页池）",
        "screen_percentage": 100,
        "hw_raytracing": True,
        "vsm_max_physical_pages": 8192,
        "vsm_lod_bias": -0.25,
        "nanite_max_pixels_per_edge": 0.65,
        "lumen_scene_view_distance": 40000.0,
        "lumen_temporal_frames": 16,
        "ssr_quality": 4,
        "texture_pool_mb": 6144,
        "detail_cull_m": 850.0,
        "traffic_cull_m": 950.0,
        "context_cull_m": 4500.0,
        "surround_cull_m": 12000.0,
        "foliage_lod_radius_m": 550.0,
        "generate_distance_fields_on_surround": True,
    },
}

# Multi-modal traffic participant presets
TRAFFIC_PRESETS: Dict[str, Dict[str, Any]] = {
    "none": {
        "description": "无附加动态/实例交通参与者（仅保留道路静态基底，用于纯建筑/帧率基准测试）",
        "simulation_mode": "instanced",
        "counts": {
            "passenger_cars": 0,
            "taxis": 0,
            "buses": 0,
            "vans": 0,
            "cyclists": 0,
            "couriers": 0,
            "pedestrians": 0,
            "parked_cars": 0,
            "parked_two_wheelers": 0,
        },
        "nev_green_plate_ratio": 0.25,
        "dynamic_hero_radius_m": 0.0,
    },
    "light": {
        "description": "平峰稀疏交通（少量社会车辆、出租车与路侧行人）",
        "simulation_mode": "hybrid",
        "counts": {
            "passenger_cars": 18,
            "taxis": 5,
            "buses": 2,
            "vans": 2,
            "cyclists": 8,
            "couriers": 6,
            "pedestrians": 22,
            "parked_cars": 12,
            "parked_two_wheelers": 16,
        },
        "nev_green_plate_ratio": 0.25,
        "dynamic_hero_radius_m": 140.0,
    },
    "normal": {
        "description": "日常标准城市交通（机动车、京B双色出租、公交、单车、外卖骑手与行人均衡配置）",
        "simulation_mode": "hybrid",
        "counts": {
            "passenger_cars": 36,
            "taxis": 10,
            "buses": 4,
            "vans": 5,
            "cyclists": 16,
            "couriers": 12,
            "pedestrians": 44,
            "parked_cars": 24,
            "parked_two_wheelers": 32,
        },
        "nev_green_plate_ratio": 0.28,
        "dynamic_hero_radius_m": 160.0,
    },
    "busy": {
        "description": "早晚高峰繁忙交通（高密度主辅路车流、公交进站、密集非机动车道与过街行人）",
        "simulation_mode": "hybrid",
        "counts": {
            "passenger_cars": 64,
            "taxis": 18,
            "buses": 7,
            "vans": 9,
            "cyclists": 28,
            "couriers": 22,
            "pedestrians": 75,
            "parked_cars": 36,
            "parked_two_wheelers": 48,
        },
        "nev_green_plate_ratio": 0.30,
        "dynamic_hero_radius_m": 180.0,
    },
    "transit_hub": {
        "description": "老城生活区/公交地铁枢纽（高比例公交、出租、共享单车接驳与社区买菜/通勤行人，适合和平里/清河）",
        "simulation_mode": "hybrid",
        "counts": {
            "passenger_cars": 32,
            "taxis": 14,
            "buses": 8,
            "vans": 5,
            "cyclists": 26,
            "couriers": 20,
            "pedestrians": 68,
            "parked_cars": 26,
            "parked_two_wheelers": 54,
        },
        "nev_green_plate_ratio": 0.26,
        "dynamic_hero_radius_m": 160.0,
    },
    "tech_campus": {
        "description": "高校与科创园区交通（高比例新能源车、网约/出租、通勤单车、外卖配送与园区行人，适合中关村/望京/上地）",
        "simulation_mode": "hybrid",
        "counts": {
            "passenger_cars": 44,
            "taxis": 14,
            "buses": 5,
            "vans": 6,
            "cyclists": 30,
            "couriers": 26,
            "pedestrians": 62,
            "parked_cars": 30,
            "parked_two_wheelers": 52,
        },
        "nev_green_plate_ratio": 0.38,
        "dynamic_hero_radius_m": 170.0,
    },
    "panorama_highway": {
        "description": "全景环路动脉车流（全 HISM 硬件实例化，沿二至五环与主干道分布低开销远景车队）",
        "simulation_mode": "instanced",
        "counts": {
            "passenger_cars": 140,
            "taxis": 36,
            "buses": 18,
            "vans": 22,
            "cyclists": 0,
            "couriers": 0,
            "pedestrians": 0,
            "parked_cars": 30,
            "parked_two_wheelers": 0,
        },
        "nev_green_plate_ratio": 0.32,
        "dynamic_hero_radius_m": 0.0,
    },
}

# Six standalone UE 5.9 projects + two optional expansion presets
PROJECT_SPECS: Dict[str, Dict[str, Any]] = {
    "BeijingPanorama": {
        "project_name": "BeijingPanorama",
        "display_name": "1. 北京全景 UE 工程 (二至六环全域 + 多级地标 + 可选挂载高精街区)",
        "default_map": "Beijing_Panorama_Main",
        "mode": "hybrid",
        "origin_enu_m": [0.0, 0.0, 0.0],
        "default_parcels": ["guomao-cbd-master"],
        "available_parcels": [
            "guomao-cbd-master",
            "guomao-cbd-core",
            "wangjing-north-core",
            "wangjing-south-hub",
            "zhongguancun-master",
            "hepingli-master",
            "shangdi-master",
            "olympic-master",
            "fengtai-abp-master",
            "nanyuan-xingong-master",
            "wj-soho",
            "zgc",
            "hepingli-core",
            "oly-axis",
            "shangdi-ten",
            "fengke",
        ],
        "panorama_layers": [
            "panorama-landmarks",
            "panorama-arterials",
            "panorama-inner-fabric",
            "panorama-outer-fabric",
        ],
        "include_context": False,
        "include_surround": False,
        "traffic_preset": "panorama_highway",
        "optimization_profile": "balanced",
        "sun": {"azimuth_deg": 152.0, "elevation_deg": 28.0, "exposure_ev": 0.1, "fog_density": 0.0085},
        "cameras": [
            {
                "id": "Pano_CBD_WestOverview",
                "title": "国贸 CBD 向西俯瞰故宫中轴与全城环路",
                "eye": [1750.0, -1450.0, 460.0],
                "target": [-1800.0, 800.0, 45.0],
                "hfov": 74.0,
            },
            {
                "id": "Pano_NorthRings_BirdEye",
                "title": "北三环至北五环全景（中关村—奥运—和平里—望京走廊）",
                "eye": [-2800.0, 2200.0, 920.0],
                "target": [-3500.0, 8800.0, 30.0],
                "hfov": 78.0,
            },
            {
                "id": "Pano_ImperialAxis",
                "title": "二环皇城中轴（故宫—景山—天安门—国贸天际线）",
                "eye": [-5240.0, -2100.0, 260.0],
                "target": [-4600.0, 650.0, 28.0],
                "hfov": 72.0,
            },
        ],
    },
    "BeijingWangjing": {
        "project_name": "BeijingWangjing",
        "display_name": "2. 望京地区 UE 工程 (望京SOHO/绿地中心/华彩/西园四区 + 可切798/四元桥)",
        "default_map": "Beijing_Wangjing_Main",
        "mode": "district",
        "origin_enu_m": [1200.0, 9500.0, 0.0],
        "default_parcels": ["wj-soho", "wj-greenland", "wj", "wj-huacai"],
        "available_parcels": [
            "wangjing-north-core",
            "wangjing-south-hub",
            "wangjing-master",
            "wj-soho",
            "wj-greenland",
            "wj",
            "wj-huacai",
            "art798",
            "art751",
            "jingmi",
            "syq-ikea",
        ],
        "panorama_layers": [],
        "include_context": True,
        "include_surround": True,
        "surround_radius_m": 2200.0,
        "traffic_preset": "tech_campus",
        "optimization_profile": "balanced",
        "sun": {"azimuth_deg": 158.0, "elevation_deg": 31.0, "exposure_ev": 0.08, "fog_density": 0.015},
        "cameras": [
            {
                "id": "WJ_SOHO_Street",
                "title": "阜通东大街望京 SOHO 三塔驾驶主视角",
                "from_parcel": ("wj-soho", 0),
            },
            {
                "id": "WJ_Greenland_Corridor",
                "title": "宏泰东街望京绿地中心街景",
                "from_parcel": ("wj-greenland", 0),
            },
            {
                "id": "WJ_District_Aerial",
                "title": "望京商务区全景鸟瞰（望京SOHO—绿地中心—西园—华彩）",
                "eye": [780.0, 8750.0, 215.0],
                "target": [1550.0, 9650.0, 38.0],
                "hfov": 74.0,
            },
        ],
    },
    "BeijingZhongguancun": {
        "project_name": "BeijingZhongguancun",
        "display_name": "3. 中关村地区 UE 工程 (中关村大街/一号桥/知春路/五道口/成府路 + 可切万柳/学院路)",
        "default_map": "Beijing_Zhongguancun_Main",
        "mode": "district",
        "origin_enu_m": [-12000.0, 8000.0, 0.0],
        "default_parcels": ["zhongguancun-master", "wanliu", "xueyuan", "xueqing"],
        "available_parcels": [
            "zhongguancun-master",
            "zgc",
            "zgc-n",
            "zhichun",
            "chengfu",
            "wudaokou",
            "wanliu",
            "xueyuan",
            "xueqing",
        ],
        "panorama_layers": [],
        "include_context": True,
        "include_surround": True,
        "surround_radius_m": 2400.0,
        "traffic_preset": "tech_campus",
        "optimization_profile": "balanced",
        "sun": {"azimuth_deg": 154.0, "elevation_deg": 32.0, "exposure_ev": 0.06, "fog_density": 0.015},
        "cameras": [
            {
                "id": "ZGC_Danling_Footbridge",
                "title": "中关村大街天桥与丹棱街商业段主视角",
                "from_parcel": ("zgc", 0),
            },
            {
                "id": "ZGC_Wudaokou_Station",
                "title": "成府路五道口 13 号线高架站视角",
                "from_parcel": ("wudaokou", 0),
            },
            {
                "id": "ZGC_Corridor_Aerial",
                "title": "中关村—知春路—成府路科创走廊鸟瞰",
                "eye": [-13150.0, 6950.0, 210.0],
                "target": [-12100.0, 7950.0, 32.0],
                "hfov": 75.0,
            },
        ],
    },
    "BeijingHepingli": {
        "project_name": "BeijingHepingli",
        "display_name": "4. 和平里地区 UE 工程 (和平里西街北街/天丰利/东单菜市场/地坛东门/和平桥 + 可连太阳宫)",
        "default_map": "Beijing_Hepingli_Main",
        "mode": "district",
        "origin_enu_m": [-3800.0, 5250.0, 0.0],
        "default_parcels": ["hepingli-master", "taiyanggong", "taiyanggong-north"],
        "available_parcels": [
            "hepingli-master",
            "hepingli-core",
            "hepingli-ditan",
            "hepingli-bridge",
            "taiyanggong",
            "taiyanggong-north",
        ],
        "panorama_layers": [],
        "include_context": True,
        "include_surround": True,
        "surround_radius_m": 2000.0,
        "traffic_preset": "transit_hub",
        "optimization_profile": "balanced",
        "sun": {"azimuth_deg": 156.0, "elevation_deg": 30.0, "exposure_ev": 0.08, "fog_density": 0.015},
        "cameras": [
            {
                "id": "HPL_Subway_Crossroad",
                "title": "和平里西街与和平里北街路口（5号线和平里北街站与红砖院落）",
                "eye": [-3803.5, 5155.0, 1.65],
                "target": [-3801.0, 5285.0, 3.5],
                "hfov": 75.0,
            },
            {
                "id": "HPL_Ditan_EastGate",
                "title": "和平里西街地坛公园东门红墙牌楼与林荫道",
                "eye": [-3796.0, 4615.0, 1.65],
                "target": [-3822.0, 4685.0, 4.2],
                "hfov": 74.0,
            },
            {
                "id": "HPL_District_Aerial",
                "title": "和平里全片区鸟瞰（地坛公园—和平里街区—北三环和平西桥/东桥）",
                "eye": [-3420.0, 4520.0, 230.0],
                "target": [-3880.0, 5480.0, 24.0],
                "hfov": 76.0,
            },
        ],
    },
    "BeijingGuomao": {
        "project_name": "BeijingGuomao",
        "display_name": "5A. 国贸 CBD 泛商务区 UE 工程 (大国贸4.0x3.5km核心全群 + 广渠百子湾 + 朝阳大悦城 + 高碑店 + 金蝉南北)",
        "default_map": "Beijing_Guomao_Main",
        "mode": "district",
        "origin_enu_m": [200.0, 0.0, 0.0],
        "default_parcels": ["guomao-cbd-master", "guangqu", "joy-pilot", "gaobeidian", "jinchan", "jinchan-north"],
        "available_parcels": [
            "guomao-cbd-master",
            "guomao-cbd-core",
            "guangqu",
            "joy-pilot",
            "gaobeidian",
            "jinchan",
            "jinchan-north",
        ],
        "panorama_layers": [],
        "include_context": True,
        "include_surround": True,
        "surround_radius_m": 2500.0,
        "traffic_preset": "busy",
        "optimization_profile": "balanced",
        "sun": {"azimuth_deg": 148.0, "elevation_deg": 29.0, "exposure_ev": 0.05, "fog_density": 0.014},
        "cameras": [
            {
                "id": "GM_East3rdRing_Drive",
                "title": "东三环国贸桥向北仰视中国尊、国贸三期与央视大楼",
                "eye": [18.0, -420.0, 1.60],
                "target": [65.0, 320.0, 85.0],
                "hfov": 78.0,
            },
            {
                "id": "GM_Guangqu_Street",
                "title": "广渠快速与百子湾街景视角",
                "from_parcel": ("guangqu", 0),
            },
            {
                "id": "GM_CBD_Skyline",
                "title": "国贸 CBD 核心摩天楼群高空全景",
                "eye": [-880.0, -760.0, 265.0],
                "target": [180.0, 240.0, 110.0],
                "hfov": 76.0,
            },
        ],
    },
    "BeijingShangdi": {
        "project_name": "BeijingShangdi",
        "display_name": "5B. 上地—清河科创枢纽 UE 工程 (实创大厦/上地五街六街/十街辉煌国际/清河高铁站)",
        "default_map": "Beijing_Shangdi_Main",
        "mode": "district",
        "origin_enu_m": [-13500.0, 14500.0, 0.0],
        "default_parcels": ["shangdi-master"],
        "available_parcels": [
            "shangdi-master",
            "shangdi-info",
            "shangdi-five",
            "shangdi-ten",
            "shangdi-hub",
            "shangdi",
        ],
        "panorama_layers": [],
        "include_context": True,
        "include_surround": True,
        "surround_radius_m": 2200.0,
        "traffic_preset": "tech_campus",
        "optimization_profile": "balanced",
        "sun": {"azimuth_deg": 155.0, "elevation_deg": 31.0, "exposure_ev": 0.05, "fog_density": 0.015},
        "cameras": [
            {
                "id": "SD_Ten_Huihuang",
                "title": "上地十街与辉煌国际广场主视角",
                "from_parcel": ("shangdi-ten", 0),
            },
            {
                "id": "SD_Qinghe_Hub",
                "title": "清河高铁站西广场与创业路视角",
                "from_parcel": ("shangdi-hub", 0),
            },
            {
                "id": "SD_Corridor_Aerial",
                "title": "上地信息产业基地至清河站连续走廊鸟瞰",
                "eye": [-14150.0, 13450.0, 220.0],
                "target": [-13400.0, 14900.0, 28.0],
                "hfov": 75.0,
            },
        ],
    },
}

# Additional ready-to-activate district templates (can be initialized as standalone UE projects
# or loaded into any existing project via manage.py configure-scene!)
EXTRA_DISTRICT_TEMPLATES: Dict[str, Dict[str, Any]] = {
    "BeijingOlympic": {
        "project_name": "BeijingOlympic",
        "display_name": "扩展地区：奥林匹克中心区 (奥运中轴鸟巢玲珑塔/盘古大观水立方/安立路BRT/大屯路连廊)",
        "default_map": "Beijing_Olympic_Main",
        "mode": "district",
        "origin_enu_m": [-5500.0, 9500.0, 0.0],
        "default_parcels": ["olympic-master", "g6-beishatan", "g6-east"],
        "available_parcels": ["olympic-master", "oly", "oly-axis", "anli", "datun", "beiyuan", "g6-beishatan", "g6-east"],
        "panorama_layers": [],
        "include_context": True,
        "include_surround": True,
        "surround_radius_m": 2200.0,
        "traffic_preset": "normal",
        "optimization_profile": "balanced",
        "sun": {"azimuth_deg": 152.0, "elevation_deg": 32.0, "exposure_ev": 0.05, "fog_density": 0.014},
        "cameras": [
            {"id": "OLY_Axis_Main", "title": "国家体育场北路与奥运中轴", "from_parcel": ("oly-axis", 0)},
            {"id": "OLY_Pangu_WaterCube", "title": "北辰西路盘古大观与水立方", "from_parcel": ("oly", 0)},
        ],
    },
    "BeijingFengtai": {
        "project_name": "BeijingFengtai",
        "display_name": "扩展地区：丰台科技园与南苑走廊 (丰科路/总部基地/新宫万达/南苑路快速公交)",
        "default_map": "Beijing_Fengtai_Main",
        "mode": "district",
        "origin_enu_m": [-10500.0, -10500.0, 0.0],
        "default_parcels": ["fengtai-abp-master", "nanyuan-xingong-master", "fushi-brt", "tiancun"],
        "available_parcels": [
            "fengtai-abp-master",
            "nanyuan-xingong-master",
            "fengke",
            "fengtai-abp",
            "xingong",
            "xingong-south",
            "nanyuan-brt",
            "nanyuan-north",
            "nanyuan-heyi",
            "fushi-brt",
            "tiancun",
        ],
        "panorama_layers": [],
        "include_context": True,
        "include_surround": True,
        "surround_radius_m": 2400.0,
        "traffic_preset": "busy",
        "optimization_profile": "balanced",
        "sun": {"azimuth_deg": 160.0, "elevation_deg": 33.0, "exposure_ev": 0.06, "fog_density": 0.015},
        "cameras": [
            {"id": "FT_Fengke_Main", "title": "丰科路商务区主视角", "from_parcel": ("fengke", 0)},
            {"id": "FT_Nanyuan_BRT", "title": "南苑路快速公交岛站", "from_parcel": ("nanyuan-brt", 0)},
        ],
    },
}


def load_parcel_catalog() -> Dict[str, Dict[str, Any]]:
    """Return a unified dictionary of all 44 BJ13 street parcels + 4 custom district parcels."""
    catalog: Dict[str, Dict[str, Any]] = {}
    with CATALOG_CSV.open("r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            job = row["job"].strip()
            ver = row["version"].strip()
            base = (
                REPO_ROOT / "outputs" / "beijing_local" / job
                if ver == "local"
                else REPO_ROOT / "outputs" / "beijing_local" / "versions" / ver / job
            )
            assign_path = base / "assignment.json"
            bounds = (
                json.loads(assign_path.read_bytes()).get("bounds_xy_m")
                if assign_path.exists()
                else None
            )
            catalog[job] = {
                "job": job,
                "place": row["place"].strip(),
                "version": ver,
                "path": base,
                "core_section": base / "core" / "section.json",
                "context_section": base / "context" / "section.json",
                "views_json": base / "views.json",
                "bounds_xy_m": bounds,
                "custom": False,
            }

    for job, info in CUSTOM_PARCELS.items():
        base = PACKS_ROOT / "districts" / job
        catalog[job] = {
            **info,
            "path": base,
            "core_section": base / "core" / "section.json",
            "context_section": base / "context" / "section.json",
            "views_json": base / "views.json",
            "custom": True,
        }
    return catalog


def resolve_camera(cam_spec: Dict[str, Any], catalog: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Resolve either an explicit ENU camera or a parcel's registered camera index."""
    if "from_parcel" in cam_spec:
        job, idx = cam_spec["from_parcel"]
        entry = catalog[job]
        views_file = entry["views_json"]
        if views_file.exists():
            views = json.loads(views_file.read_bytes())
            v = views[min(idx, len(views) - 1)]
            return {
                "id": cam_spec["id"],
                "title": cam_spec.get("title", v.get("id", cam_spec["id"])),
                "eye": [float(x) for x in v["eye"]],
                "target": [float(x) for x in v["target"]],
                "hfov": float(v.get("hfov", 75.0)),
            }
    return {
        "id": cam_spec["id"],
        "title": cam_spec.get("title", cam_spec["id"]),
        "eye": [float(x) for x in cam_spec["eye"]],
        "target": [float(x) for x in cam_spec["target"]],
        "hfov": float(cam_spec.get("hfov", 75.0)),
    }
