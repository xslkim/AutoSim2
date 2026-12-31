"""Prepare Greater Wangjing camera catalog (`outputs/wangjing_polish/cameras.json`)
across all 8 Greater Wangjing districts + global BEV overview (`1920px` base width),
using exact Baidu Panorama `sdata` GPS/INS positions from `panoid_truth.json`.

Read-only with respect to `outputs/beijing_local/versions/*` and `districts/beijing/*`.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import struct
import sys
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = REPO_ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

OUT_ROOT = REPO_ROOT / "outputs" / "wangjing_polish"
PANOID_TRUTH_JSON = OUT_ROOT / "panoid_truth.json"
VERSIONS_ROOT = REPO_ROOT / "outputs" / "beijing_local" / "versions"
REFS_ROOT = REPO_ROOT / "refs"
PRIVATE_CAPTURE_ROOT = Path(r"E:\AutoSim2-input\BJ03\_capture")
BEV_CAPTURE_ROOT = Path(r"E:\AutoSim2-input\BJ03\wangjing_bev_capture")

WANGJING_ORIGIN_ENU = [1200.0, 9500.0, 0.0]
RENDER_BASE_WIDTH = 1920


def png_wh(path: Path) -> List[int]:
    with path.open("rb") as f:
        f.seek(16)
        w, h = struct.unpack(">II", f.read(8))
    return [int(w), int(h)]


def rel_from_out(path: Path) -> str:
    return os.path.relpath(str(path.resolve()), str(OUT_ROOT.resolve())).replace("\\", "/")


def target_from_heading_pitch(eye: List[float], heading_deg: float, pitch_deg: float, dist_m: float = 50.0) -> List[float]:
    h = math.radians(heading_deg)
    p = math.radians(pitch_deg)
    return [
        round(eye[0] + dist_m * math.sin(h), 4),
        round(eye[1] + dist_m * math.cos(h), 4),
        round(eye[2] + dist_m * math.tan(p), 4),
    ]


def heading_pitch_from_eye_target(eye: List[float], target: List[float]) -> Dict[str, float]:
    dx = target[0] - eye[0]
    dy = target[1] - eye[1]
    dz = target[2] - eye[2]
    heading = (math.degrees(math.atan2(dx, dy)) + 360.0) % 360.0
    pitch = math.degrees(math.atan2(dz, math.hypot(dx, dy)))
    return {"heading_deg": round(heading, 2), "pitch_deg": round(pitch, 2)}


def render_wh_from_frame(frame_wh: List[int], base_width: int = RENDER_BASE_WIDTH) -> List[int]:
    fw, fh = float(frame_wh[0]), float(frame_wh[1])
    h = int(round((base_width * fh / fw) / 2.0)) * 2
    return [int(base_width), max(480, h)]


def make_ref_entry(ref_id: str, label: str, path: Path, meta: str) -> Dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Reference image missing: {path}")
    return {
        "id": ref_id,
        "label": label,
        "rel_path": rel_from_out(path),
        "wh": png_wh(path),
        "meta": meta,
        "is_private": str(path.resolve()).lower().startswith(
            (str(PRIVATE_CAPTURE_ROOT.resolve()).lower(), str(BEV_CAPTURE_ROOT.resolve()).lower())
        ),
    }


PARCEL_SPECS: List[Dict[str, Any]] = [
    {
        "id": "wangjing-bev",
        "group": "bev",
        "name": "全局 BEV 鸟瞰总览",
        "road": "4.3×4.5 km 大望京 8 区全域统一规划",
        "version": "rev_03_master",
        "bounds_xy_m": [-500, 6900, 3800, 11400],
        "source_dir": "tools/wangjing_polish/master_builder",
        "origin_local": [1200.0, 9500.0, 0.0],
        "rotation_deg": 0.0,
        "virtual": True,
    },
    {
        "id": "wj-soho",
        "group": "core",
        "name": "望京 SOHO",
        "road": "阜通东大街",
        "version": "bj05-c-final",
        "bounds_xy_m": [1000, 9000, 2000, 10000],
        "source_dir": "tools/wangjing_polish/master_builder",
        "origin_local": [1788.0, 9372.6, 0.0],
        "rotation_deg": 22.37,
    },
    {
        "id": "wj-greenland",
        "group": "core",
        "name": "望京绿地中心",
        "road": "宏泰东街",
        "version": "bj05-c-final",
        "bounds_xy_m": [2000, 9000, 3000, 10000],
        "source_dir": "tools/wangjing_polish/master_builder",
        "origin_local": [2051.3, 9715.3, 0.0],
        "rotation_deg": -43.09,
    },
    {
        "id": "wj",
        "group": "core",
        "name": "望京西园四区 · 韩国城",
        "road": "望京街 / 阜通西大街",
        "version": "bj04-c-final",
        "bounds_xy_m": [0, 9000, 1000, 10000],
        "source_dir": "tools/wangjing_polish/master_builder",
        "origin_local": [908.5, 9661.8, 0.0],
        "rotation_deg": 50.57,
    },
    {
        "id": "wj-huacai",
        "group": "core",
        "name": "望京华彩中心",
        "road": "广顺北大街",
        "version": "bj04-c-final",
        "bounds_xy_m": [0, 10000, 1000, 11000],
        "source_dir": "tools/wangjing_polish/master_builder",
        "origin_local": [399.2, 10947.9, 0.0],
        "rotation_deg": -90.0,
    },
    {
        "id": "art798",
        "group": "ext",
        "name": "798 艺术区",
        "road": "706 北一街 / 798 路 / 酒仙桥北路",
        "version": "bj04-c-final",
        "bounds_xy_m": [2000, 8000, 3000, 9000],
        "source_dir": "tools/wangjing_polish/master_builder",
        "origin_local": [2894.0, 8257.0, 0.0],
        "rotation_deg": 0.0,
    },
    {
        "id": "art751",
        "group": "ext",
        "name": "751 D·Park 蒸汽管道",
        "road": "751 北路 / 751 中街",
        "version": "bj04-c-final",
        "bounds_xy_m": [3000, 8000, 4000, 9000],
        "source_dir": "tools/wangjing_polish/master_builder",
        "origin_local": [3145.0, 8278.0, 0.0],
        "rotation_deg": 0.0,
    },
    {
        "id": "jingmi",
        "group": "ext",
        "name": "京密路机场线高架",
        "road": "京密路（G101）",
        "version": "bj05-c-final",
        "bounds_xy_m": [0, 7000, 1000, 8000],
        "source_dir": "tools/wangjing_polish/master_builder",
        "origin_local": [859.2, 7035.6, 0.0],
        "rotation_deg": -40.23,
    },
    {
        "id": "syq-ikea",
        "group": "ext",
        "name": "四元桥 · 宜家家居",
        "road": "北四环东路辅路 / 四元西桥",
        "version": "bj05-c-final",
        "bounds_xy_m": [-500, 6900, 500, 8000],
        "source_dir": "tools/wangjing_polish/master_builder",
        "origin_local": [-135.0, 7191.0, 0.0],
        "rotation_deg": -42.0,
    },
]


def build_ref_library() -> Dict[str, Dict[str, Any]]:
    r02 = REFS_ROOT / "BJ" / "baidu_streetview" / "02_wangjing"
    r10 = REFS_ROOT / "BJ" / "baidu_streetview" / "10_798_siyuanqiao"
    cbd = REFS_ROOT / "BJ_CBD" / "streetview"
    bd1 = PRIVATE_CAPTURE_ROOT / "BD_001"
    bd2 = PRIVATE_CAPTURE_ROOT / "BD_002"
    bd3 = PRIVATE_CAPTURE_ROOT / "BD_003"
    bvc = BEV_CAPTURE_ROOT
    for cand in ("rev_03_master", "rev_02_polish", "rev_01_bev"):
        if (OUT_ROOT / cand / "bev_master_plan.png").is_file():
            rev_bev = OUT_ROOT / cand
            break
    else:
        rev_bev = OUT_ROOT / "rev_02_polish"

    items = [
        # BEV 2D/3D Master References
        ("BEV_Master_Plan", "2D 全局 BEV 建筑与高度总图", rev_bev / "bev_master_plan.png", "4.3×4.5km 大望京8区 · 2033+栋真实GIS建筑 · 1575段连续路网与立交"),
        ("BEV_2D_Xiyuan", "百度 2D 全局底图 · 望京核心区", bvc / "BEV_2D_01_Xiyuan4_Full.png", "百度地图 2D 底图 · 西园四区/华彩/阜通西大街路网"),
        ("BEV_3D_SOHO", "百度 3D 鸟瞰 · 望京SOHO与融科", bvc / "BEV_3D_05_WangjingSOHO_Rongke.png", "百度地图 3D 模式 · 望京SOHO三塔两亭与融科望京"),
        ("BEV_3D_Baoxing", "百度 3D 鸟瞰 · 宝星国际与新荟城", bvc / "BEV_3D_06_Baoxing_Xinhuicheng.png", "百度地图 3D 模式 · 阜通东大街东岸宝星国际补全"),
        ("BEV_3D_Greenland", "百度 3D 鸟瞰 · 绿地260m/阿里/金辉", bvc / "BEV_3D_07_WanheGongguan_Greenland_Alibaba.png", "百度地图 3D 模式 · 大望京CBD超高层群与远洋万和公馆"),
        ("BEV_3D_Poly", "百度 3D 鸟瞰 · 保利国际广场与浦项", bvc / "BEV_3D_08_PolyPlaza_POSCO.png", "百度地图 3D 模式 · 保利三塔椭圆斜网格与浦项双塔"),
        ("BEV_3D_XiyuanE", "百度 3D 鸟瞰 · 西园四区东与望京街", bvc / "BEV_3D_01_Xiyuan4_East.png", "百度地图 3D 模式 · 西园四区补全高层群与沿街2F底商"),
        ("BEV_3D_XiyuanW", "百度 3D 鸟瞰 · 西园四区西与韩国城", bvc / "BEV_3D_02_Xiyuan4_West_Koreatown.png", "百度地图 3D 模式 · 西园四区西侧与广顺北韩国城商业"),
        ("BEV_3D_Fangheng", "百度 3D 鸟瞰 · 方恒国际140m与悠乐汇", bvc / "BEV_3D_10_Fangheng_Youlehui.png", "百度地图 3D 模式 · 阜通东×阜荣街方恒国际与万科时代中心"),
        ("BEV_3D_Huacai", "百度 3D 鸟瞰 · 华彩万象汇与华彩公寓", bvc / "BEV_3D_03_Huacai_ShanghaiXinhangxian.png", "百度地图 3D 模式 · 望京万象汇/华彩公寓/利泽中街南/上海新航线/利泽西园"),
        ("BEV_3D_Donghuwan", "百度 3D 鸟瞰 · 东湖湾与北小河", bvc / "BEV_3D_04_Donghuwan_Full.png", "百度地图 3D 模式 · 东湖湾高层群与北小河滨水带"),
        ("BEV_3D_Daxiyang", "百度 3D 鸟瞰 · 大西洋新城沿湖楼群", bvc / "BEV_3D_09_DaxiyangXincheng.png", "百度地图 3D 模式 · 大西洋新城弧形板楼与中心湖"),
        # New Multi-Angle Streetview Captures (SV_01..SV_05)
        ("SV_01_SOHO_Back", "多视角补拍 SV_01 · 阜安西路东看SOHO背面", bvc / "SV_01_FuanWest_SOHO_Back.png", "百度街景补拍 · ENU(1368.4, 9441.9) · 航向 97.9° · 180°对侧背面验证"),
        ("SV_02_WJSt_NNW", "多视角补拍 SV_02 · 望京街×阜通西北看", bvc / "SV_02_WangjingSt_FutongWest_NNW.png", "百度街景补拍 · ENU(1175.4, 9409.8) · 航向 342.3° · 望京街南口峡谷"),
        ("SV_02b_WJSt_WNW", "多视角补拍 SV_02b · 望京街×阜通西西北看", bvc / "SV_02b_WangjingSt_FutongWest_WNW.png", "百度街景补拍 · ENU(1175.4, 9409.8) · 航向 295.1° · 西园四区东南界面"),
        ("SV_03_CBD_Pano", "多视角补拍 SV_03 · 阜通东×宏泰东看CBD全景", bvc / "SV_03_FutongEast_Hongtai_CBD.png", "百度街景补拍 · ENU(1917.6, 9806.5) · 航向 72.6° · 绿地A/B+260m主塔+阿里+金辉"),
        ("SV_04_Poly", "多视角补拍 SV_04 · 望京东路西看保利国际广场", bvc / "SV_04_WangjingEast_PolyPlaza.png", "百度街景补拍 · ENU(2626.0, 9379.0) · 航向 258.5° · 保利161m椭圆斜网格主塔"),
        ("SV_05_Huacai_S", "多视角补拍 SV_05 · 广顺北×利泽西街北看华彩公寓", bvc / "SV_05_Guangshun_LizeWest_Huacai.png", "百度街景补拍 · ENU(416.2, 10807.6) · 航向 12.4° · 华彩公寓6号楼南立面与万象汇"),
        # wj-soho
        ("WJ_01_facade", "主登记图 · 三塔仰视", r02 / "WJ_01_facade_WangjingSOHO.png", "2023-01-04 · ENU(1788.0, 9372.6) · 航向 275.5° · 仰角 +10.2°"),
        ("WJ_01_axis", "主登记图 · 阜通东大街轴向", r02 / "WJ_01_axis_FutongEastSt_CBD.png", "2023-01-04 · ENU(1788.0, 9372.6) · 航向 157.6° · 水平"),
        ("WJ_detail_01", "主登记特写 · 白色飘带条窗", r02 / "closeups" / "WJ_detail_01_WangjingSOHO_CurvedRibbons.png", "2023-01-04 · 航向 275.0° · 仰角 +14° · 36°特写"),
        ("SV30_soho", "CBD 风貌参照 · SV30", cbd / "sv_30_wangjing_soho_pebble_towers.png", "风貌索引 · 三塔流线远景"),
        ("C06-F", "BD_001 正看 (C06-F 精确panoid)", bd1 / "C06-F.png", "2023-01 · sdata ENU(1792.5, 9361.2) · 航向 304° · 仰角 16°"),
        ("C06-R", "BD_001 回看 (C06-R 精确panoid)", bd1 / "C06-R.png", "2023-01 · sdata ENU(1756.7, 9437.1) · 航向 250° · 仰角 16°"),
        ("C06-D", "BD_001 细节 (C06-D 精确panoid)", bd1 / "C06-D.png", "2023-01 · sdata ENU(1756.7, 9437.1) · 航向 264° · 仰角 7°"),
        # wj-greenland
        ("WJ_02_facade", "主登记图 · 斜交网格主塔", r02 / "WJ_02_facade_WangjingGreenlandCenter.png", "2022-12-31 · ENU(2051.3, 9715.3) · 航向 68.5° · 仰角 +24.2°"),
        ("WJ_02_axis", "主登记图 · 宏泰东街轴向", r02 / "WJ_02_axis_HongtaiEastSt_SkyscraperCanyon.png", "2022-12-31 · ENU(2051.3, 9715.3) · 航向 133.1° · 水平"),
        ("WJ_detail_02", "主登记特写 · 折面裙房围挡", r02 / "closeups" / "WJ_detail_02_GreenlandDiagrid_Hoarding.png", "2022-12-31 · 航向 68.5° · 仰角 +11.4° · 36°特写"),
        ("C07-F", "BD_001 正看 (C07-F 精确panoid)", bd1 / "C07-F.png", "2022-12 · sdata ENU(2073.0, 9691.1) · 航向 22° · 仰角 25°"),
        ("C07-R", "BD_001 回看 (C07-R 精确panoid)", bd1 / "C07-R.png", "2022-12 · sdata ENU(2031.3, 9733.9) · 航向 106° · 仰角 27°"),
        ("C07-D", "BD_001 细节 (C07-D 精确panoid)", bd1 / "C07-D.png", "2022-12 · sdata ENU(2031.3, 9733.9) · 航向 90° · 仰角 18°"),
        # wj
        ("WJ_04_facade", "主登记图 · 西园四区底商", r02 / "WJ_04_facade_WangjingXiyuan4_ResidentialRetail.png", "2023-01-04 · sdata ENU(880.3, 9685.8) · 航向 263.2° · 仰角 +16.7°"),
        ("WJ_04_axis", "主登记图 · 望京街轴向", r02 / "WJ_04_axis_WangjingSt_Koreatown.png", "2023-01-04 · ENU(908.5, 9661.8) · 航向 309.4° · 水平"),
        ("WJ_detail_03", "主登记特写 · 二层餐饮店招", r02 / "closeups" / "WJ_detail_03_Koreatown_2FShopSignboards.png", "2023-01-04 · sdata ENU(880.3, 9685.8) · 航向 258.6° · 仰角 +7.4° · 36°特写"),
        ("WJ_04_bikelane", "主登记图 · 阜通西大街慢行道", r02 / "WJ_04_bikelane_FutongWestSt_Guardrails.png", "2017-07-01 · ENU(964.9, 9313.5) · 航向 40.6°"),
        ("C05-F", "BD_001 正看 (C05-F 精确panoid)", bd1 / "C05-F.png", "2023-01 · sdata ENU(855.7, 9707.0) · 航向 175° · 仰角 12°"),
        ("C05-R", "BD_001 回看 (C05-R 精确panoid)", bd1 / "C05-R.png", "2023-01 · sdata ENU(899.1, 9669.8) · 航向 280° · 仰角 12°"),
        ("C05-FT-F", "BD_002 辅路西南看 (C05-FT-F)", bd2 / "C05-FT-F.png", "2017-07 · sdata ENU(979.9, 9330.6) · 航向 220.2°"),
        ("C05-FT-R", "BD_002 辅路东北看 (C05-FT-R)", bd2 / "C05-FT-R.png", "2017-07 · sdata ENU(958.4, 9306.0) · 航向 38.8°"),
        # wj-huacai
        ("WJ_03_facade", "主登记图 · 华彩中心正面", r02 / "WJ_03_facade_WangjingHuacaiCenter.png", "2023-01-04 · ENU(399.2, 10947.9) · 航向 90.5° · 仰角 +17.2°"),
        ("WJ_03_axis", "主登记图 · 广顺北大街交叉口", r02 / "WJ_03_axis_GuangshunNorthSt_Intersection.png", "2023-01-04 · ENU(413.8, 11080.2) · 航向 358.3°"),
        ("C08-F", "BD_001 正看 (C08-F 精确panoid)", bd1 / "C08-F.png", "2023-01 · sdata ENU(397.3, 11009.2) · 航向 124° · 仰角 14°"),
        ("C08-R", "BD_001 回看 (C08-R 精确panoid)", bd1 / "C08-R.png", "2023-01 · sdata ENU(401.6, 10881.9) · 航向 38° · 仰角 13°"),
        ("C08-D", "BD_001 细节 (C08-D 精确panoid)", bd1 / "C08-D.png", "2023-01 · sdata ENU(417.5, 10980.7) · 航向 98.0° · 仰角 5°"),
        ("C08-GB-F", "BD_003 路口北看 (C08-GB-F)", bd3 / "C08-GB-F.png", "2023-01 · sdata ENU(415.7, 11031.0) · 航向 5° · 仰角 2°"),
        ("C08-GB-R", "BD_003 路口南回看 (C08-GB-R)", bd3 / "C08-GB-R.png", "2023-01 · sdata ENU(393.4, 11142.3) · 航向 166° · 仰角 2°"),
        # art798
        ("ART_03_798Bauhaus", "主登记图 · 798包豪斯厂房", r10 / "ART_03_facade_798Bauhaus_ArchRoofFactory.png", "2016-01-13 · ENU(2893.9, 8257.1) · 航向 330.5°"),
        ("ART_04_798GallerySt", "主登记图 · UCCA画廊街", r10 / "ART_04_street_798UCCA_GalleryCafes.png", "2013-07-31 · ENU(2793.7, 8056.9) · 航向 271.6°"),
        ("ART_01_axis", "主登记图 · 酒仙桥北路外街", r10 / "ART_01_axis_JiuxianqiaoNorthRd_798Edge.png", "2019-02-21 · ENU(2658.8, 8461.6) · 航向 268.6°"),
        ("C01-F", "BD_001 706厂房正看 (C01-F)", bd1 / "C01-F.png", "2013-07 · 精确差分ENU(2870.2, 8250.3) · 航向 39.2°"),
        ("C01-R", "BD_001 706厂房回看 (C01-R)", bd1 / "C01-R.png", "2013-07 · 精确差分ENU(2906.4, 8251.0) · 航向 282.1°"),
        ("C01-UC-F", "BD_002 UCCA东看 (C01-UC-F)", bd2 / "C01-UC-F.png", "2013-07 · sdata ENU(2754.8, 8056.4) · 航向 103.5°"),
        ("C01-UC-R", "BD_002 UCCA西看 (C01-UC-R)", bd2 / "C01-UC-R.png", "2013-07 · sdata ENU(2787.5, 8056.9) · 航向 255.2°"),
        ("C01-JX-F", "BD_002 酒仙桥东南看 (C01-JX-F)", bd2 / "C01-JX-F.png", "2019-02 · sdata ENU(2626.6, 8460.3) · 航向 127.7°"),
        ("C01-JX-R", "BD_002 酒仙桥西南看 (C01-JX-R)", bd2 / "C01-JX-R.png", "2019-02 · sdata ENU(2667.5, 8461.5) · 航向 247.7°"),
        # art751
        ("ART_01_facade", "主登记图 · 751红砖管架", r10 / "ART_01_facade_751DPark_RedBrickSteamPipes.png", "2016-01-13 · ENU(3144.7, 8277.9) · 航向 91.4°"),
        ("ART_02_closeup", "主登记特写 · 蒸汽管桁架", r10 / "ART_02_closeup_IndustrialBrick_SteelTruss.png", "2017-07-01 · ENU(3119.4, 8216.5) · 航向 67.9° · 36°特写"),
        ("C02-F", "BD_001 751北路西看 (C02-F)", bd1 / "C02-F.png", "2016-01 · sdata ENU(3179.2, 8276.9) · 航向 278°"),
        ("C02-R", "BD_001 751北路东看 (C02-R)", bd1 / "C02-R.png", "2016-01 · sdata ENU(3134.9, 8277.8) · 航向 87°"),
        ("C02-D", "BD_001 格构支座特写 (C02-D)", bd1 / "C02-D.png", "2016-01 · sdata ENU(3156.8, 8277.4) · 航向 331° · 78°近景"),
        ("C02-ZJ-F", "BD_002 751中街东南看 (C02-ZJ-F)", bd2 / "C02-ZJ-F.png", "2016-01 · sdata ENU(3116.0, 8226.6) · 航向 116°"),
        ("C02-ZJ-R", "BD_002 751中街东北看 (C02-ZJ-R)", bd2 / "C02-ZJ-R.png", "2016-01 · sdata ENU(3116.0, 8218.5) · 航向 65°"),
        # jingmi
        ("SYQ_01_axis", "主登记图 · 京密路曲线高架", r10 / "SYQ_01_axis_JingmiRd_AirportExpressViaduct.png", "2023-01-03 · ENU(982.2, 7180.9) · 航向 40.2°"),
        ("SYQ_01_closeup", "主登记特写 · 箱梁T形盖梁", r10 / "SYQ_01_closeup_ViaductBoxGirder_PierStains.png", "2023-01-03 · ENU(982.2, 7180.9) · 航向 93.9° · 36°特写"),
        ("C03-F", "BD_001 西南回看 (C03-F)", bd1 / "C03-F.png", "2023-01 · sdata ENU(994.6, 7195.4) · 航向 222° · 俯角 -3°"),
        ("C03-R", "BD_001 东北对看 (C03-R)", bd1 / "C03-R.png", "2023-01 · sdata ENU(960.3, 7155.0) · 航向 34°"),
        ("C03-D", "BD_001 盖梁落水管细节 (C03-D)", bd1 / "C03-D.png", "2023-01 · sdata ENU(960.3, 7155.0) · 航向 65° · 34°特写"),
        # syq-ikea
        ("SYQ_01_facade", "主登记图 · 四元桥宜家", r10 / "SYQ_01_facade_SiyuanBridge_IKEAMegaBox.png", "2023-01-03 · ENU(-56.8, 7120.2) · 航向 67.0°"),
        ("C04-F", "BD_001 桥近侧东北看 (C04-F)", bd1 / "C04-F.png", "2023-01 · sdata ENU(-3.8, 7075.7) · 航向 56° · 仰角 4°"),
        ("C04-R", "BD_001 西北退移东看 (C04-R)", bd1 / "C04-R.png", "2023-01 · sdata ENU(-83.2, 7142.6) · 航向 82° · 仰角 4°"),
        ("C04-D", "BD_001 梯道箱梁细节 (C04-D)", bd1 / "C04-D.png", "2023-01 · sdata ENU(-3.8, 7075.7) · 航向 104° · 34°特写"),
    ]
    return {k: make_ref_entry(k, lbl, p, meta) for k, lbl, p, meta in items}


def _pano_view(
    vid: str,
    short: str,
    title: str,
    bd_info: Dict[str, Any],
    refs: List[str],
    source_files: List[str],
    *,
    eye_xy_override: List[float] | None = None,
    z_m: float = 2.48,
) -> Dict[str, Any]:
    ex, ey = eye_xy_override if eye_xy_override is not None else bd_info["sdata_enu_m"]
    eye = [round(float(ex), 3), round(float(ey), 3), round(float(z_m), 2)]
    hdg = float(bd_info["heading_deg"])
    pit = float(bd_info["pitch_deg"])
    hfov = float(bd_info["hfov_deg"])
    return {
        "id": vid,
        "short": short,
        "title": title,
        "kind": "registered",
        "eye": eye,
        "target": target_from_heading_pitch(eye, hdg, pit),
        "hfov": hfov,
        "frame_wh": bd_info["resolution_px"],
        "refs": refs,
        "est_basis": (
            f"百度全景 sdata 实测机位 panoid={bd_info['panoid']} -> "
            f"ENU({eye[0]:.2f}, {eye[1]:.2f}, {eye[2]:.2f}), heading={hdg}°, pitch={pit}°, zoom={bd_info['zoom']} (HFOV={hfov}°)"
        ),
        "source_files": source_files,
    }


def build_view_catalog(refs: Dict[str, Dict[str, Any]], pt: Dict[str, Any]) -> Dict[str, Any]:
    bd = pt["bd_supplements"]
    reg_pt = pt["registered"]

    # Differential anchor for 798 Sector A (authored around ART_03_798Bauhaus at [2893.9, 8257.1] vs sdata [2890.57, 8280.31])
    s798_reg = reg_pt["ART_03_798Bauhaus"]
    d798_x = s798_reg["manifest_enu_m"][0] - s798_reg["sdata_enu_m"][0]
    d798_y = s798_reg["manifest_enu_m"][1] - s798_reg["sdata_enu_m"][1]

    REG_META: Dict[str, Dict[str, Dict[str, Any]]] = {
        "wj-soho": {
            "Ref_WJ_01_facade": {
                "short": "三塔正面 (登记)",
                "title": "阜通东大街西望望京 SOHO 三塔全貌",
                "refs": ["WJ_01_facade", "SV30_soho", "C06-F", "C06-R"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
            "Ref_WJ_01_axis": {
                "short": "大道轴向 (登记)",
                "title": "阜通东大街东南向 CBD 道路断面",
                "refs": ["WJ_01_axis"],
                "source_files": ["tools/wangjing_polish/master_builder/fabric_and_roads.py", "tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            "Ref_WJ_detail_01": {
                "short": "飘带特写 (登记)",
                "title": "白色双曲铝板水平飘带与内退条窗 36° 特写",
                "refs": ["WJ_detail_01", "C06-D"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            "Main": {
                "short": "主视 16:9",
                "title": "模型默认主视角（16:9 宽画幅对照）",
                "refs": ["WJ_01_facade", "SV30_soho"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            "Offset": {
                "short": "侧移检视",
                "title": "西北横移 9.6m 模型侧视与遮挡反转检验",
                "refs": ["C06-R", "WJ_01_facade"],
                "model_only_note": "模型侧移检视机位；点击 C06-R 自动切换至精确 sdata 回看机位",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
        },
        "wj-greenland": {
            "Ref_WJ_02_facade": {
                "short": "绿地正面 (登记)",
                "title": "宏泰东街东北仰望望京绿地中心斜交网格主塔",
                "refs": ["WJ_02_facade", "C07-F", "C07-R"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
            "Ref_WJ_02_axis": {
                "short": "峡谷轴向 (登记)",
                "title": "宏泰东街东南向摩天楼峡谷断面（浦项双塔+玻璃三角楔形馆+保利中央公园）",
                "refs": ["WJ_02_axis"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
            "Ref_WJ_detail_02": {
                "short": "裙房围挡特写 (登记)",
                "title": "首层深退柱廊、2-4F悬挑通透玻璃盒子与墨绿压型钢板围挡 36° 特写",
                "refs": ["WJ_detail_02", "C07-D"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            "Main": {
                "short": "主视 16:9",
                "title": "模型默认主视角（16:9 全冠与分隔岛同框）",
                "refs": ["WJ_02_facade"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            "Offset": {
                "short": "侧移检视",
                "title": "东南侧移 8.8m 模型立体度与遮挡检验",
                "refs": ["C07-F", "WJ_02_facade"],
                "model_only_note": "模型侧移检视机位；点击 C07-F 自动切换至精确 sdata 正看机位",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
        },
        "wj": {
            "Ref_WJ_04_facade": {
                "short": "底商正面 (登记)",
                "title": "望京街仰望望京西园四区高层住宅与二层韩国城底商（sdata 校准站位）",
                "refs": ["WJ_04_facade", "C05-F", "C05-R"],
                "override_sdata_shot": "WJ_04_facade",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
            "Ref_WJ_04_axis": {
                "short": "望京街轴向 (登记)",
                "title": "望京街西北向社区商业街道与公交断面",
                "refs": ["WJ_04_axis"],
                "source_files": ["tools/wangjing_polish/master_builder/fabric_and_roads.py", "tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            "Ref_WJ_detail_03": {
                "short": "店招背架特写 (登记)",
                "title": "二层餐饮店招灯箱与指路牌钢桁架背面 36° 特写（sdata 校准站位）",
                "refs": ["WJ_detail_03"],
                "override_sdata_shot": "WJ_detail_03",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
            "Ref_WJ_04_bikelane": {
                "short": "阜通西慢行道 (登记)",
                "title": "阜通西大街辅路独立非机动车道与公交岛台",
                "refs": ["WJ_04_bikelane", "C05-FT-R", "C05-FT-F"],
                "source_files": ["tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
            "Main": {
                "short": "主视 16:9",
                "title": "模型默认主视角（16:9 住宅与底商退距）",
                "refs": ["WJ_04_facade"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            "Offset": {
                "short": "侧移轴向检视",
                "title": "东南侧移转入望京街轴向模型检视",
                "refs": ["WJ_04_axis", "C05-R"],
                "model_only_note": "模型斜向检视机位；点击 C05-R 自动切换至精确 sdata 回看机位",
                "source_files": ["tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
        },
        "wj-huacai": {
            "Ref_WJ_03_facade": {
                "short": "华彩正面 (登记)",
                "title": "广顺北大街东望望京华彩商业中心（方框客房窗+右侧弧形商业翼+吉祥兔+东湖湾）",
                "refs": ["WJ_03_facade", "C08-F", "C08-R", "C08-D"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
            "Main": {
                "short": "主视 16:9",
                "title": "模型默认主视角（16:9 宽塔收顶与双绿篱）",
                "refs": ["WJ_03_facade"],
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            "Offset": {
                "short": "侧移检视",
                "title": "南偏东侧移 8.8m 模型四重退距检验",
                "refs": ["C08-R", "WJ_03_facade"],
                "model_only_note": "模型侧移检视机位；点击 C08-R 自动切换至精确 sdata 南侧回看机位",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
        },
        "art798": {
            "Ref_ART_03_798Bauhaus": {
                "short": "包豪斯厂房 (登记)",
                "title": "706 北一街包豪斯折拱红砖厂房（悦美术馆）与镂空砖墙",
                "refs": ["ART_03_798Bauhaus", "C01-F", "C01-R"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/art798/landmark.py"],
            },
            "Ref_ART_04_798GallerySt": {
                "short": "UCCA 画廊街 (登记)",
                "title": "798 路 UCCA 尤伦斯红砖立面、4m 红字与毛石花池步行街",
                "refs": ["ART_04_798GallerySt", "C01-UC-R", "C01-UC-F"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/art798/landmark.py"],
            },
            "Ref_ART_01_axis": {
                "short": "酒仙桥北路 (登记)",
                "title": "酒仙桥北路 798 北侧假山钢架门与红砖外街断面",
                "refs": ["ART_01_axis", "C01-JX-R", "C01-JX-F"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/art798/street.py"],
            },
            "Main": {
                "short": "主视 16:9",
                "title": "798 包豪斯红砖厂房默认主视角",
                "refs": ["ART_03_798Bauhaus"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py"],
            },
            "Offset": {
                "short": "侧移检视",
                "title": "798 广场东侧斜向模型检视",
                "refs": ["C01-R", "ART_03_798Bauhaus"],
                "model_only_note": "模型侧移机位；点击 C01-R 自动切换至精确 sdata 回看机位",
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py"],
            },
        },
        "art751": {
            "Ref_ART_01_facade": {
                "short": "蒸汽管架正面 (登记)",
                "title": "751 北路 1950 年代红砖厂房、巨型保温蒸汽管道与 79 气罐双烟囱",
                "refs": ["ART_01_facade", "C02-R", "C02-F", "C02-D"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/art751/landmark.py"],
            },
            "Ref_ART_02_closeup": {
                "short": "中街管桁架特写 (登记)",
                "title": "751 中街红砖钢窗与四层锈蚀蒸汽管桁架 36° 特写",
                "refs": ["ART_02_closeup", "C02-ZJ-R", "C02-ZJ-F"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/art751/landmark.py"],
            },
            "Main": {
                "short": "主视 16:9",
                "title": "751 蒸汽管道街段默认主视角",
                "refs": ["ART_01_facade"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py"],
            },
            "Offset": {
                "short": "侧移检视",
                "title": "751 管架近侧斜向检视",
                "refs": ["C02-D", "ART_01_facade"],
                "model_only_note": "模型侧近视机位；点击 C02-D 自动切换至精确 sdata 特写机位",
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py"],
            },
        },
        "jingmi": {
            "Ref_SYQ_01_axis": {
                "short": "机场线高架轴向 (登记)",
                "title": "京密路（G101）首都机场线曲线双箱梁高架走廊与门架指路牌",
                "refs": ["SYQ_01_axis", "C03-R", "C03-F"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/jingmi/landmark.py"],
            },
            "Ref_SYQ_01_closeup": {
                "short": "箱梁盖梁特写 (登记)",
                "title": "梯形混凝土箱梁、T 形盖梁雨水渍与 PVC 落水管 36° 特写",
                "refs": ["SYQ_01_closeup", "C03-D"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/jingmi/landmark.py"],
            },
            "Main": {
                "short": "主视 16:9",
                "title": "京密路高架默认驾驶主视角",
                "refs": ["SYQ_01_axis"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py"],
            },
            "Offset": {
                "short": "侧移检视",
                "title": "京密路高架侧近视检视",
                "refs": ["C03-D", "SYQ_01_closeup"],
                "model_only_note": "模型侧近视机位；点击 C03-D 自动切换至精确 sdata 特写机位",
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py"],
            },
        },
        "syq-ikea": {
            "Ref_SYQ_01_facade": {
                "short": "四元桥宜家 (登记)",
                "title": "北四环东路辅路东望宜家家居（真实 OSM w996319871 蓝黄巨盒）与四元西桥匝道",
                "refs": ["SYQ_01_facade", "C04-F", "C04-R", "C04-D"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/syq-ikea/ikea_mall.py"],
            },
            "Check_Ikea": {
                "short": "西北辅路远眺",
                "title": "四元桥西北辅路同向 67° 远眺宜家蓝黄主立面与立交匝道",
                "refs": ["C04-R", "SYQ_01_facade"],
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/syq-ikea/ikea_mall.py"],
            },
            "Main": {
                "short": "主视 16:9",
                "title": "四元桥与宜家 16:9 宽幅主视角（校准至真实跨瓦宜家位置）",
                "refs": ["SYQ_01_facade"],
                "override_eye_target": ([-56.8, 7120.2, 2.48], 66.99, -0.5, 86.0),
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/syq-ikea/ikea_mall.py"],
            },
            "Offset": {
                "short": "侧移检视",
                "title": "四元桥东南近桥侧移模型检视",
                "refs": ["C04-F", "C04-D"],
                "override_eye_target": ([-22.0, 7091.0, 2.20], 61.0, 3.0, 82.0),
                "model_only_note": "东南侧移近桥检视机位；点击 C04-F 自动切换至精确 sdata 站位",
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py"],
            },
        },
    }

    EXTRA_VIEWS: Dict[str, List[Dict[str, Any]]] = {
        "wangjing-bev": [
            {
                "id": "BEV_00_MasterOverview",
                "short": "大望京全域鸟瞰 (4.3×4.5km)",
                "title": "大望京 8 区全域 4.3×4.5 km 统一 GIS 高空鸟瞰总览（北核心 + 南枢纽）",
                "kind": "registered",
                "eye": [1550.0, 6250.0, 2450.0],
                "target": [1550.0, 9350.0, 20.0],
                "hfov": 76.0,
                "frame_wh": [1280, 960],
                "refs": ["BEV_Master_Plan", "BEV_2D_Xiyuan"],
                "est_basis": "覆盖 E∈[-500..3800], N∈[6900..11400] 大望京全部 8 大片区高空总览",
                "source_files": ["tools/wangjing_polish/master_builder/bev_plan.py", "tools/wangjing_polish/master_builder/south_hub.py"],
            },
            {
                "id": "BEV_01_SOHO_CBD",
                "short": "望京SOHO与宝星 3D鸟瞰",
                "title": "望京 SOHO 三塔两亭（200m/127m/118m）、融科望京与宝星国际 3D 鸟瞰对照",
                "kind": "registered",
                "eye": [1680.0, 8980.0, 390.0],
                "target": [1615.0, 9485.0, 35.0],
                "hfov": 74.0,
                "frame_wh": [1280, 960],
                "refs": ["BEV_3D_SOHO", "BEV_3D_Baoxing", "BEV_Master_Plan"],
                "est_basis": "对齐百度地图 3D 模式俯视望京SOHO真实 GIS 鹅卵石三塔平面与东岸宝星国际楼群",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            {
                "id": "BEV_02_Greenland_Alibaba",
                "short": "大望京CBD 260m群 3D鸟瞰",
                "title": "望京绿地中心（260m）、阿里中心 A/B 座、金辉大厦（170m）与远洋万和公馆 3D 鸟瞰",
                "kind": "registered",
                "eye": [2100.0, 9340.0, 470.0],
                "target": [2165.0, 9910.0, 50.0],
                "hfov": 74.0,
                "frame_wh": [1280, 960],
                "refs": ["BEV_3D_Greenland", "BEV_Master_Plan"],
                "est_basis": "对齐百度地图 3D 模式俯视大望京 CBD 核心超高层簇群与悬挑通透玻璃裙房",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            {
                "id": "BEV_03_Poly_POSCO",
                "short": "保利广场与浦项 3D鸟瞰",
                "title": "保利国际广场椭圆斜网格三塔、浦项双塔、玻璃三角楔形馆与保利中央公园 3D 鸟瞰",
                "kind": "registered",
                "eye": [2460.0, 8980.0, 420.0],
                "target": [2420.0, 9560.0, 35.0],
                "hfov": 74.0,
                "frame_wh": [1280, 960],
                "refs": ["BEV_3D_Poly", "BEV_Master_Plan"],
                "est_basis": "对齐百度地图 3D 模式核对保利三塔、浦项银白圆角双塔与保利中央公园住宅群",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            {
                "id": "BEV_04_Xiyuan4_Koreatown",
                "short": "西园四区与方恒 3D鸟瞰",
                "title": "望京西园四区补全高层群、望京街 2F 韩国城底商带与方恒国际中心（140m）3D 鸟瞰",
                "kind": "registered",
                "eye": [845.0, 9060.0, 440.0],
                "target": [815.0, 9620.0, 25.0],
                "hfov": 74.0,
                "frame_wh": [1280, 960],
                "refs": ["BEV_3D_XiyuanE", "BEV_3D_XiyuanW", "BEV_3D_Fangheng"],
                "est_basis": "对齐百度地图 3D 模式核对西园四区高层住宅群、韩国城二层底商与南侧方恒国际",
                "source_files": ["tools/wangjing_polish/master_builder/bev_plan.py", "tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            {
                "id": "BEV_05_Huacai_Donghuwan",
                "short": "华彩与东湖湾 3D鸟瞰",
                "title": "望京华彩万象汇（含弧形商业双翼）、华彩国际公寓、东湖湾与北小河 3D 鸟瞰",
                "kind": "registered",
                "eye": [395.0, 10310.0, 460.0],
                "target": [405.0, 10940.0, 25.0],
                "hfov": 74.0,
                "frame_wh": [1280, 960],
                "refs": ["BEV_3D_Huacai", "BEV_3D_Donghuwan", "BEV_3D_Daxiyang"],
                "est_basis": "对齐百度地图 3D 模式核对广顺北大街北段东西两侧全部小区与华彩商业中心双弧翼",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            {
                "id": "BEV_06_798_751_ArtZone",
                "short": "798与751艺术区 3D鸟瞰",
                "title": "798 包豪斯锯齿厂房群、UCCA、751 巨型蒸汽管网、79 蓝色煤气罐与双烟囱 3D 鸟瞰",
                "kind": "registered",
                "eye": [2960.0, 7720.0, 420.0],
                "target": [2980.0, 8280.0, 20.0],
                "hfov": 74.0,
                "frame_wh": [1280, 960],
                "refs": ["BEV_Master_Plan", "ART_01_facade", "ART_03_798Bauhaus"],
                "est_basis": "俯视东南部酒仙桥 798 / 751 D·Park 工业遗产连片区整体空间布局",
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py"],
            },
            {
                "id": "BEV_07_Siyuanqiao_IKEA_Jingmi",
                "short": "四元桥宜家与京密高架 3D鸟瞰",
                "title": "四元桥互通立交匝道群、宜家家居（真实跨瓦 w996319871 89×172m 蓝黄巨盒）与京密路机场线高架 3D 鸟瞰",
                "kind": "registered",
                "eye": [380.0, 6680.0, 460.0],
                "target": [420.0, 7280.0, 20.0],
                "hfov": 76.0,
                "frame_wh": [1280, 960],
                "refs": ["BEV_Master_Plan", "SYQ_01_facade", "SYQ_01_axis"],
                "est_basis": "俯视西南部四元桥互通立交、真实坐标宜家商场与京密路首都机场线曲线高架衔接",
                "source_files": ["tools/wangjing_polish/master_builder/south_hub.py"],
            },
        ],
        "wj-soho": [
            _pano_view("Est_C06_F", "东南正看 (C06-F)", "阜通东大街东南站位朝西北回看三塔纵向叠合", bd["C06-F"], ["C06-F", "WJ_01_facade"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"]),
            _pano_view("Est_C06_R", "西北回看 (C06-R)", "阜通东大街西北站位朝西南回看圆角裙房与三塔间隙", bd["C06-R"], ["C06-R", "C06-D"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"]),
            _pano_view("Est_C06_D", "裙房细节 (C06-D)", "三层流线圆角裙房铝板竖向拼缝与错层悬挑飘带特写", bd["C06-D"], ["C06-D", "C06-R"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"]),
            {
                "id": "SV_01_FuanWest_Back",
                "short": "阜安西路看背面 (SV_01)",
                "title": "阜安西路向东跨街区 180° 对侧验证望京 SOHO T2/T3 背面天际线",
                "kind": "registered",
                "eye": [1368.4, 9441.9, 2.48],
                "target": target_from_heading_pitch([1368.4, 9441.9, 2.48], 97.91, 10.05),
                "hfov": 96.0,
                "frame_wh": [1024, 640],
                "refs": ["SV_01_SOHO_Back", "BEV_3D_SOHO"],
                "est_basis": "百度全景补拍实测 ENU (1368.4, 9441.9)，heading=97.91°、pitch=10.05°",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
        ],
        "wj-greenland": [
            _pano_view("Est_C07_F", "东南正看 (C07-F)", "宏泰东街东南站位朝北偏东看悬挑玻璃裙房、260m主塔与阿里中心", bd["C07-F"], ["C07-F", "WJ_02_facade"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"]),
            _pano_view("Est_C07_R", "西北回看 (C07-R)", "宏泰东街西北站位朝东偏南回看斜交主塔落地段与悬挑玻璃裙房", bd["C07-R"], ["C07-R", "C07-D"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"]),
            _pano_view("Est_C07_D", "折面中庭细节 (C07-D)", "悬挑通透玻璃裙房、外挑折面门斗与斜交网格主塔交接特写", bd["C07-D"], ["C07-D", "C07-R"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"]),
            {
                "id": "SV_03_FutongHongtai_CBD",
                "short": "路口看CBD全景 (SV_03)",
                "title": "阜通东大街 × 宏泰东街路口向东北远眺绿地 A/B 座、260m 主塔、阿里与金辉大厦群",
                "kind": "registered",
                "eye": [1917.6, 9806.5, 2.48],
                "target": target_from_heading_pitch([1917.6, 9806.5, 2.48], 72.62, 7.51),
                "hfov": 96.0,
                "frame_wh": [1024, 640],
                "refs": ["SV_03_CBD_Pano", "BEV_3D_Greenland"],
                "est_basis": "百度全景补拍实测 ENU (1917.6, 9806.5)，heading=72.62°、pitch=7.51°",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
            {
                "id": "SV_04_WangjingEast_Poly",
                "short": "望京东路看保利 (SV_04)",
                "title": "望京东路向西仰视保利国际广场 161m 椭圆形白色斜交网格主塔与副塔",
                "kind": "registered",
                "eye": [2626.0, 9379.0, 2.48],
                "target": target_from_heading_pitch([2626.0, 9379.0, 2.48], 258.50, 16.50),
                "hfov": 98.0,
                "frame_wh": [1024, 640],
                "refs": ["SV_04_Poly", "BEV_3D_Poly"],
                "est_basis": "百度全景补拍实测 ENU (2626.0, 9379.0)，heading=258.50°",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
        ],
        "wj": [
            _pano_view("Est_C05_F", "西北正看 (C05-F)", "望京街西北站位朝南偏东看蓝底双柱指路牌正面与2F餐饮底商", bd["C05-F"], ["C05-F", "WJ_04_facade"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"]),
            _pano_view("Est_C05_R", "东南回看 (C05-R)", "望京街东南站位朝西偏北回看公交站亭、底商灯箱与指路牌背架", bd["C05-R"], ["C05-R", "WJ_04_axis"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"]),
            _pano_view("Est_C05_FT_F", "阜通西西南看 (C05-FT-F)", "阜通西大街辅路向西南回看公交站棚与独立非机动车道", bd["C05-FT-F"], ["C05-FT-F", "WJ_04_bikelane"], ["tools/wangjing_polish/master_builder/fabric_and_roads.py"]),
            _pano_view("Pano_C05_FT_R", "阜通西东北看 (C05-FT-R)", "阜通西大街辅路向东北对看公交岛台与慢行道断面", bd["C05-FT-R"], ["C05-FT-R", "WJ_04_bikelane"], ["tools/wangjing_polish/master_builder/fabric_and_roads.py"]),
            {
                "id": "SV_02_FutongWangjing_NNW",
                "short": "望京街南口北看 (SV_02)",
                "title": "望京街 × 阜通西大街交叉口向北偏西纵览望京街与西园三区/四区高层界面",
                "kind": "registered",
                "eye": [1175.4, 9409.8, 2.48],
                "target": target_from_heading_pitch([1175.4, 9409.8, 2.48], 342.27, 3.97),
                "hfov": 96.0,
                "frame_wh": [1024, 640],
                "refs": ["SV_02_WJSt_NNW", "BEV_3D_XiyuanE"],
                "est_basis": "百度全景补拍实测 ENU (1175.4, 9409.8)，heading=342.27°、pitch=3.97°",
                "source_files": ["tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
            {
                "id": "SV_02b_FutongWangjing_WNW",
                "short": "望京街南口西看 (SV_02b)",
                "title": "望京街 × 阜通西大街路口向西偏北看望京西园四区东南转角与阜通西走廊",
                "kind": "registered",
                "eye": [1175.4, 9409.8, 2.48],
                "target": target_from_heading_pitch([1175.4, 9409.8, 2.48], 295.07, 4.00),
                "hfov": 96.0,
                "frame_wh": [1024, 640],
                "refs": ["SV_02b_WJSt_WNW", "BEV_3D_XiyuanE"],
                "est_basis": "百度全景补拍实测 ENU (1175.4, 9409.8)，heading=295.07°、pitch=4.0°",
                "source_files": ["tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
        ],
        "wj-huacai": [
            {
                "id": "Est_WJ_03_axis",
                "short": "广顺北大街路口 (WJ_03_axis)",
                "title": "广顺北大街 × 望京北路交叉口向正北轴向对比",
                "kind": "registered",
                "eye": [413.8, 11080.2, 2.50],
                "target": target_from_heading_pitch([413.8, 11080.2, 2.50], 358.31, 0.0),
                "hfov": 86.0,
                "frame_wh": [1015, 938],
                "refs": ["WJ_03_axis", "C08-GB-F", "C08-GB-R"],
                "est_basis": "manifest.json + sdata 实测 ENU (413.8, 11080.2)，航向 358.31°",
                "source_files": ["tools/wangjing_polish/master_builder/fabric_and_roads.py"],
            },
            _pano_view("Est_C08_F", "北侧东南看 (C08-F)", "广顺北大街北站位朝东南看华彩宽塔、北弧商业裙房与南侧棕褐楼群", bd["C08-F"], ["C08-F", "WJ_03_facade"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"], z_m=2.50),
            _pano_view("Est_C08_R", "南侧东北回看 (C08-R)", "广顺北大街南站位朝东北回看棕褐窄楼、南弧商业裙房与华彩宽塔反转", bd["C08-R"], ["C08-R", "WJ_03_facade"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"], z_m=2.50),
            _pano_view("Est_C08_D", "首层广告台阶 (C08-D)", "东半幅近侧无遮挡看二层黑底挑檐广告带、首层柱列、七级台阶与吉祥白兔", bd["C08-D"], ["C08-D", "WJ_03_facade"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"], z_m=2.48),
            _pano_view("Pano_C08_GB_F", "路口南侧北看 (C08-GB-F)", "望京北路交口南斑马线前朝北看北侧中央绿岛圆头与叶青大厦转角裙楼", bd["C08-GB-F"], ["C08-GB-F", "WJ_03_axis"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"], z_m=2.50),
            _pano_view("Est_C08_GB_R", "路口北侧南回看 (C08-GB-R)", "望京北路北侧南行车道朝南偏东回看十字路口与华彩中心宽塔远景", bd["C08-GB-R"], ["C08-GB-R", "WJ_03_axis"], ["tools/wangjing_polish/master_builder/landmarks_wangjing.py", "tools/wangjing_polish/master_builder/fabric_and_roads.py"], z_m=2.50),
            {
                "id": "SV_05_LizeGuangshun_North",
                "short": "利泽路口北看华彩 (SV_05)",
                "title": "广顺北大街 × 利泽西街路口向北看华彩国际公寓 6 号楼宽幅南立面与万象汇远景",
                "kind": "registered",
                "eye": [416.2, 10807.6, 2.48],
                "target": target_from_heading_pitch([416.2, 10807.6, 2.48], 12.44, 7.50),
                "hfov": 92.0,
                "frame_wh": [1024, 640],
                "refs": ["SV_05_Huacai_S", "BEV_3D_Huacai"],
                "est_basis": "百度全景补拍实测 ENU (416.2, 10807.6)，heading=12.44°",
                "source_files": ["tools/wangjing_polish/master_builder/landmarks_wangjing.py"],
            },
        ],
        "art798": [
            _pano_view(
                "Pano_C01_F",
                "706厂房正看 (C01-F)",
                "797路西站位朝东北看悦美术馆折拱弧顶红砖山墙、镂空砖墙与多级台阶大树",
                bd["C01-F"],
                ["C01-F", "ART_03_798Bauhaus"],
                ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/art798/landmark.py"],
                eye_xy_override=[bd["C01-F"]["sdata_enu_m"][0] + d798_x, bd["C01-F"]["sdata_enu_m"][1] + d798_y],
                z_m=2.45,
            ),
            _pano_view(
                "Pano_C01_R",
                "706厂房回看 (C01-R)",
                "797路东站位朝西偏北回看工业弯管门架、台阶大树与折拱厂房遮挡反转",
                bd["C01-R"],
                ["C01-R", "ART_03_798Bauhaus"],
                ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/art798/landmark.py"],
                eye_xy_override=[bd["C01-R"]["sdata_enu_m"][0] + d798_x, bd["C01-R"]["sdata_enu_m"][1] + d798_y],
                z_m=2.45,
            ),
            _pano_view("Pano_C01_UC_F", "UCCA东看 (C01-UC-F)", "798路西移站位朝东偏南回看UCCA巨型红字、内凹门框与北侧毛石花池矮墙", bd["C01-UC-F"], ["C01-UC-F", "ART_04_798GallerySt"], ["tools/wangjing_polish/master_builder/south_hub.py"], z_m=2.45),
            _pano_view("Pano_C01_UC_R", "UCCA西看 (C01-UC-R)", "798路东站位朝西偏南看UCCA艺术商店橱窗、红砖立面与红色恐龙雕塑远景", bd["C01-UC-R"], ["C01-UC-R", "ART_04_798GallerySt"], ["tools/wangjing_polish/master_builder/south_hub.py"], z_m=2.45),
            _pano_view("Pano_C01_JX_F", "酒仙桥东南看 (C01-JX-F)", "酒仙桥北路西站位朝东南看798北门异形假山钢架拱门与机非白栏收口", bd["C01-JX-F"], ["C01-JX-F", "ART_01_axis"], ["tools/wangjing_polish/master_builder/south_hub.py"], z_m=2.45),
            _pano_view("Pano_C01_JX_R", "酒仙桥西南看 (C01-JX-R)", "酒仙桥北路东站位朝西南回看798北门钢斜撑、红砖围墙与北侧慢行道", bd["C01-JX-R"], ["C01-JX-R", "ART_01_axis"], ["tools/wangjing_polish/master_builder/south_hub.py"], z_m=2.45),
        ],
        "art751": [
            _pano_view("Pano_C02_F", "751北路西看 (C02-F)", "751北路管架东站位朝西偏北回看镂空红砖附房、悬挑粗蒸汽管与双烟囱", bd["C02-F"], ["C02-F", "ART_01_facade"], ["tools/wangjing_polish/master_builder/south_hub.py"], z_m=2.45),
            _pano_view("Pano_C02_R", "751北路东看 (C02-R)", "751北路管架西站位朝东偏北对看架空蒸汽管、锈色格构支座与南侧四旗杆", bd["C02-R"], ["C02-R", "ART_01_facade"], ["tools/wangjing_polish/master_builder/south_hub.py"], z_m=2.45),
            _pano_view("Pano_C02_D", "格构支座特写 (C02-D)", "青砖抬高台基、左格构柱+右圆钢柱、环向包箍粗管与红砖钢窗近景", bd["C02-D"], ["C02-D", "ART_01_facade"], ["tools/wangjing_polish/master_builder/south_hub.py"], z_m=2.45),
            _pano_view("Pano_C02_ZJ_F", "751中街东南看 (C02-ZJ-F)", "751中街北站位朝东偏南看交叉钢格构支座、四层水平蒸汽管与风化红砖墙", bd["C02-ZJ-F"], ["C02-ZJ-F", "ART_02_closeup"], ["tools/wangjing_polish/master_builder/south_hub.py"], z_m=2.45),
            _pano_view("Pano_C02_ZJ_R", "751中街东北看 (C02-ZJ-R)", "751中街南站位朝东偏北看蒸汽管廊离墙草坪退距与竖向弯管膨胀节", bd["C02-ZJ-R"], ["C02-ZJ-R", "ART_02_closeup"], ["tools/wangjing_polish/master_builder/south_hub.py"], z_m=2.45),
        ],
        "jingmi": [
            _pano_view("Pano_C03_F", "京密路西南回看 (C03-F)", "京密路东北移站位朝西南回看机场线曲线箱梁、T形盖梁墩与施工围挡", bd["C03-F"], ["C03-F", "SYQ_01_axis"], ["tools/wangjing_polish/master_builder/south_hub.py"]),
            _pano_view("Pano_C03_R", "京密路东北对看 (C03-R)", "京密路西南站位朝东北顺光对看花家地南街口围挡与连续曲线高架桥跨", bd["C03-R"], ["C03-R", "SYQ_01_axis"], ["tools/wangjing_polish/master_builder/south_hub.py"]),
            _pano_view("Pano_C03_D", "盖梁落水管特写 (C03-D)", "顺光近拍矩形倒角墩侧灰色落水管、斜腹梯形盖梁与双箱梁支座层次", bd["C03-D"], ["C03-D", "SYQ_01_closeup"], ["tools/wangjing_polish/master_builder/south_hub.py"]),
        ],
        "syq-ikea": [
            _pano_view("Pano_C04_F", "近桥东北看 (C04-F)", "四元西桥近侧辅路朝东北看人行斜坡梯道与三圆柱墩横切遮挡宜家蓝黄近角", bd["C04-F"], ["C04-F", "SYQ_01_facade"], ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/syq-ikea/ikea_mall.py"]),
            _pano_view("Pano_C04_R", "西北退移东看 (C04-R)", "北四环东路辅路西北退移朝东偏北看宜家蓝黄大盒子完整敞露与四元西桥分离", bd["C04-R"], ["C04-R", "SYQ_01_facade"], ["tools/wangjing_polish/master_builder/south_hub.py", "districts/beijing/syq-ikea/ikea_mall.py"]),
            _pano_view("Pano_C04_D", "梯道箱梁特写 (C04-D)", "四元西桥人行斜坡梯道折梁、圆柱墩牛腿盖梁、PVC排水管与主箱梁错层特写", bd["C04-D"], ["C04-D", "C04-F"], ["tools/wangjing_polish/master_builder/south_hub.py"]),
        ],
    }

    parcels_out: List[Dict[str, Any]] = []
    for pspec in PARCEL_SPECS:
        pid = pspec["id"]
        if pspec.get("virtual"):
            ver_dir = OUT_ROOT / "rev_02_polish" / "wangjing-master"
            ordered = []
        else:
            ver_dir = VERSIONS_ROOT / pspec["version"] / pid
            views_raw = json.loads((ver_dir / "views.json").read_bytes())
            ordered = sorted(
                views_raw,
                key=lambda v: (
                    0 if v["id"].startswith("Ref_") else (1 if v["id"] == "Main" else (2 if v["id"] == "Offset" else 3)),
                    views_raw.index(v),
                ),
            )

        views_out: List[Dict[str, Any]] = []
        for v in ordered:
            vid = v["id"]
            rm = REG_META.get(pid, {}).get(vid, {})
            cycles_path = ver_dir / f"{vid}.png"
            ref_ids = list(rm.get("refs", []))
            if not ref_ids and v.get("reference") and v["reference"] in refs:
                ref_ids = [v["reference"]]

            if "frame_wh" in v:
                frame_wh = [int(v["frame_wh"][0]), int(v["frame_wh"][1])]
            elif cycles_path.is_file():
                frame_wh = png_wh(cycles_path)
            else:
                frame_wh = [1920, 1080]

            eye = [round(float(x), 4) for x in v["eye"]]
            target = [round(float(x), 4) for x in v["target"]]
            hfov = float(v["hfov"])

            # Apply exact panoid sdata override where manifest.json copied an adjacent station's @ coordinate
            sdata_key = rm.get("override_sdata_shot")
            if sdata_key and sdata_key in reg_pt:
                rinfo = reg_pt[sdata_key]
                eye = [round(rinfo["sdata_enu_m"][0], 3), round(rinfo["sdata_enu_m"][1], 3), round(float(v["eye"][2]), 2)]
                target = target_from_heading_pitch(eye, rinfo["heading_deg"], rinfo["pitch_deg"])
                hfov = float(rinfo["hfov_deg"])
            elif "override_eye_target" in rm:
                ov_eye, ov_hdg, ov_pit, ov_fov = rm["override_eye_target"]
                eye = [round(float(x), 3) for x in ov_eye]
                target = target_from_heading_pitch(eye, float(ov_hdg), float(ov_pit))
                hfov = float(ov_fov)

            rwh = render_wh_from_frame(frame_wh)
            hp = heading_pitch_from_eye_target(eye, target)
            ue_png = OUT_ROOT / "baseline_ue" / pid / f"{vid}.png"

            views_out.append(
                {
                    "id": vid,
                    "parcel": pid,
                    "short": rm.get("short", vid),
                    "title": rm.get("title", vid),
                    "kind": "registered" if vid.startswith("Ref_") else "model_check",
                    "closeup": bool(v.get("closeup", False)) or hfov <= 50.0,
                    "eye": eye,
                    "target": target,
                    "hfov": hfov,
                    "heading_deg": hp["heading_deg"],
                    "pitch_deg": hp["pitch_deg"],
                    "frame_wh": frame_wh,
                    "render_wh": rwh,
                    "refs": [refs[rk] for rk in ref_ids if rk in refs],
                    "cycles_rel": rel_from_out(cycles_path) if cycles_path.is_file() else None,
                    "ue_rel": rel_from_out(ue_png),
                    "ue_abs": str(ue_png),
                    "source_files": rm.get("source_files", [f"{pspec['source_dir']}/landmarks_wangjing.py"]),
                    "est_basis": rm.get("model_only_note")
                    or (
                        f"sdata 精确校准登记机位 ENU({eye[0]:.2f}, {eye[1]:.2f})"
                        if sdata_key
                        else ("登记机位（views.json + sdata 核验一致）" if vid.startswith("Ref_") else "模型检视机位")
                    ),
                }
            )

        for ev in EXTRA_VIEWS.get(pid, []):
            vid = ev["id"]
            rwh = render_wh_from_frame(ev["frame_wh"])
            hp = heading_pitch_from_eye_target(ev["eye"], ev["target"])
            ue_png = OUT_ROOT / "baseline_ue" / pid / f"{vid}.png"
            views_out.append(
                {
                    "id": vid,
                    "parcel": pid,
                    "short": ev["short"],
                    "title": ev["title"],
                    "kind": ev["kind"],
                    "closeup": float(ev["hfov"]) <= 50.0,
                    "eye": [round(float(x), 4) for x in ev["eye"]],
                    "target": [round(float(x), 4) for x in ev["target"]],
                    "hfov": float(ev["hfov"]),
                    "heading_deg": hp["heading_deg"],
                    "pitch_deg": hp["pitch_deg"],
                    "frame_wh": ev["frame_wh"],
                    "render_wh": rwh,
                    "refs": [refs[rk] for rk in ev["refs"] if rk in refs],
                    "cycles_rel": None,
                    "ue_rel": rel_from_out(ue_png),
                    "ue_abs": str(ue_png),
                    "source_files": ev["source_files"],
                    "est_basis": ev["est_basis"],
                }
            )

        # Build 1-to-1 primary reference -> exact view ID map so clicking a streetview button in UI
        # jumps to the matching camera station & heading (never leaving UE stuck on a different heading!).
        ref_to_view: Dict[str, str] = {}
        for vw in views_out:
            if vw["kind"] == "registered" and vw["refs"]:
                primary_rid = vw["refs"][0]["id"]
                ref_to_view.setdefault(primary_rid, vw["id"])

        parcels_out.append(
            {
                **pspec,
                "version_dir": str(ver_dir),
                "ref_to_view": ref_to_view,
                "views": views_out,
            }
        )

    return {
        "project": "BeijingWangjing",
        "ue_map": "/Game/CityGen/Maps/Beijing_Wangjing_Main",
        "uproject_path": str(REPO_ROOT / "ue" / "BeijingWangjing" / "BeijingWangjing.uproject"),
        "origin_enu_m": WANGJING_ORIGIN_ENU,
        "origin_wgs84": [39.9105, 116.4565],
        "render_base_width": RENDER_BASE_WIDTH,
        "parcels": parcels_out,
    }


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    if not PANOID_TRUTH_JSON.is_file():
        raise FileNotFoundError(f"Run calibrate_panos.py first: missing {PANOID_TRUTH_JSON}")
    pt = json.loads(PANOID_TRUTH_JSON.read_bytes())
    refs = build_ref_library()
    catalog = build_view_catalog(refs, pt)

    # Preserve existing ext_meshes in cameras.json if present (for historical baseline_ue fallback only)
    cam_file = OUT_ROOT / "cameras.json"
    if cam_file.is_file():
        try:
            old = json.loads(cam_file.read_bytes())
            if "ext_meshes" in old:
                catalog["ext_meshes"] = old["ext_meshes"]
        except Exception:
            pass

    cam_file.write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8")
    total_views = sum(len(p["views"]) for p in catalog["parcels"])
    bev_views = sum(len(p["views"]) for p in catalog["parcels"] if p["group"] == "bev")
    core_views = sum(len(p["views"]) for p in catalog["parcels"] if p["group"] == "core")
    ext_views = sum(len(p["views"]) for p in catalog["parcels"] if p["group"] == "ext")
    print(
        f"[OK] Wrote {cam_file} ({len(catalog['parcels'])} groups: "
        f"{bev_views} BEV + {core_views} north-core + {ext_views} south/east-hub = {total_views} exact views @ {RENDER_BASE_WIDTH}px)"
    )


if __name__ == "__main__":
    main()
