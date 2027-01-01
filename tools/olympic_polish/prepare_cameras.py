"""Prepare Unified Beijing Olympic Green & North Central Axis (`BeijingOlympic`) Camera Registry (`outputs/olympic_polish/cameras.json`).

Covers:
  1. `olympic-bev`: 6 3D Bird's-Eye View (BEV) planning & skyline audit cameras across `olympic-master`.
  2. Core 5 Unified Olympic & North Axis Sub-Districts (`oly-axis`, `oly`, `anli`, `datun`, `beiyuan`):
     - 31 Baidu `panoid`-calibrated registered + stereo `F/R` + detail views, including Blind Holdout `Holdout_B06_AL_R` (`anli`).
  3. Co-loaded Outer G6 Jingzang Corridor Sub-Districts (`g6-beishatan`, `g6-east`):
     - 12 Baidu `panoid`-calibrated registered + stereo `F/R` + detail views, including Blind Holdout `Holdout_B02_BR_R` (`g6-beishatan`).
Total = 8 groups, 49 calibrated views.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import sys
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.ue_scene_manager.mesh_exporter import export_section_optimized
from tools.ue_scene_manager.registry import EXTRA_DISTRICT_TEMPLATES, OPTIMIZATION_PROFILES, load_parcel_catalog

OUT_ROOT = REPO_ROOT / "outputs" / "olympic_polish"
HTML_DIR = OUT_ROOT
PANOID_JSON = OUT_ROOT / "panoid_truth.json"


def rel_url(abs_path: Path) -> str:
    return os.path.relpath(str(abs_path), str(HTML_DIR)).replace("\\", "/")


def target_from_pose(eye: List[float], heading_deg: float, pitch_deg: float, dist_m: float = 75.0) -> List[float]:
    az = math.radians(float(heading_deg))
    el = math.radians(float(pitch_deg))
    horiz = dist_m * math.cos(el)
    return [
        round(float(eye[0]) + horiz * math.sin(az), 3),
        round(float(eye[1]) + horiz * math.cos(az), 3),
        round(float(eye[2]) + dist_m * math.sin(el), 3),
    ]


def compute_render_wh(ref_wh: List[int], width_px: int = 1920) -> List[int]:
    aspect = float(ref_wh[0]) / max(1.0, float(ref_wh[1]))
    h = int(round(width_px / aspect / 2.0) * 2)
    return [width_px, max(720, min(1850, h))]


def make_pano_view(
    vid: str,
    title: str,
    rec: Dict[str, Any],
    sibling_recs: List[Tuple[str, str, Dict[str, Any]]],
    source_files: List[str],
    focus_presets: List[Dict[str, Any]] | None = None,
    width_px: int = 1920,
) -> Dict[str, Any]:
    eye = list(rec["enu_m"])
    tgt = target_from_pose(eye, rec["heading_deg"], rec["pitch_deg"])
    wh = list(rec["wh"])
    refs = [
        {
            "id": rec["id"],
            "label": f"主对照 · {rec['id']}",
            "role": "holdout" if rec.get("is_holdout") else ("detail" if rec.get("is_closeup") else "primary"),
            "url": rel_url(Path(rec["file_abs"])),
            "abs_path": rec["file_abs"],
            "wh": wh,
            "date": str(rec.get("date", "2023")),
            "heading_deg": rec["heading_deg"],
            "pitch_deg": rec["pitch_deg"],
            "note": f"{rec.get('position_zh', '')} · {rec.get('evidence_zh', '')}".strip(" ·"),
        }
    ]
    ref_to_view: Dict[str, str] = {rec["id"]: vid}
    for sib_vid, sib_label, srec in sibling_recs:
        refs.append(
            {
                "id": srec["id"],
                "label": sib_label,
                "role": "detail" if srec.get("is_closeup") else ("reverse" if srec["id"].endswith("-R") else "forward"),
                "url": rel_url(Path(srec["file_abs"])),
                "abs_path": srec["file_abs"],
                "wh": list(srec["wh"]),
                "date": str(srec.get("date", "2023")),
                "heading_deg": srec["heading_deg"],
                "pitch_deg": srec["pitch_deg"],
                "note": f"{srec.get('position_zh', '')} · {srec.get('evidence_zh', '')}".strip(" ·"),
            }
        )
        ref_to_view[srec["id"]] = sib_vid

    is_ho = bool(rec.get("is_holdout", False))
    is_cu = bool(rec.get("is_closeup", False))
    badge = "盲测留验" if is_ho else ("特写长焦" if is_cu else "实景标定")
    return {
        "id": vid,
        "title": title,
        "kind": "holdout" if is_ho else ("closeup" if is_cu else "calibrated_pano"),
        "is_holdout": is_ho,
        "badge": badge,
        "eye": eye,
        "target": tgt,
        "hfov": float(rec["hfov_deg"]),
        "heading_deg": float(rec["heading_deg"]),
        "pitch_deg": float(rec["pitch_deg"]),
        "panoid": rec["panoid"],
        "render_wh": compute_render_wh(wh, width_px=width_px),
        "baseline_wh": compute_render_wh(wh, width_px=1280),
        "refs": refs,
        "ref_to_view": ref_to_view,
        "source_files": source_files,
        "focus_presets": focus_presets
        or [
            {"label": "全图 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
            {"label": "场馆钢构与天际线 (2.4×)", "zoom": 2.4, "cx": 0.5, "cy": 0.36},
            {"label": "首层 15m 柱廊与站台 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.58},
            {"label": "广场步道与护栏标线 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.72},
        ],
    }


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pt = json.loads(PANOID_JSON.read_text(encoding="utf-8"))["records"]
    cat = load_parcel_catalog()
    oly_spec = EXTRA_DISTRICT_TEMPLATES["BeijingOlympic"]
    origin_enu = list(oly_spec["origin_enu_m"])

    src_master = [
        "tools/olympic_polish/master_builder/landmarks_olympic.py",
        "tools/olympic_polish/master_builder/avenues_and_transit.py",
        "tools/olympic_polish/master_builder/bev_plan.py",
    ]

    bev_plan_png = OUT_ROOT / "bev_master_plan.png"
    bev_raw = [
        ("BEV_01_Full_Olympic_Corridor", "01 奥林匹克中心区与北中轴全域三维总览 (4.1×3.3km 盘古大观—水立方—鸟巢—玲珑塔—安立路BRT—大屯北苑5号线)", [-6750.0, 8150.0, 1020.0], [-4850.0, 9650.0, 35.0], 74.0),
        ("BEV_02_BirdsNest_And_Linglong", "02 国家体育场鸟巢编织钢构碗体、奥林匹克公园景观大道与玲珑塔鸟瞰", [-5780.0, 8450.0, 290.0], [-5280.0, 9180.0, 35.0], 72.0),
        ("BEV_03_Pangu_And_WaterCube", "03 北辰西路盘古大观龙头白石柱廊五连塔与国家游泳中心水立方ETFE气泡幕墙鸟瞰", [-6820.0, 8580.0, 310.0], [-6260.0, 9020.0, 42.0], 72.0),
        ("BEV_04_Anli_BRT_Corridor", "04 安立路中央封闭蓝色快速公交BRT岛式站台与慧忠北里超高层峡谷鸟瞰", [-4980.0, 9880.0, 250.0], [-4680.0, 10260.0, 24.0], 72.0),
        ("BEV_05_Datun_Beiyuan_Line5", "05 大屯路东5号线/15号线高架换乘连廊与北苑路地铁5号线混凝土高架走廊鸟瞰", [-4220.0, 9450.0, 260.0], [-3860.0, 10080.0, 24.0], 74.0),
        ("BEV_06_G6_Beishatan_CoLoaded", "06 外围共载京藏高速G6北沙滩桥—清华东路西口走廊鸟瞰", [-8250.0, 9380.0, 320.0], [-7820.0, 9980.0, 24.0], 74.0),
    ]
    bev_views = []
    for vid, vtitle, eye, tgt, hfov in bev_raw:
        dx, dy, dz = tgt[0] - eye[0], tgt[1] - eye[1], tgt[2] - eye[2]
        bev_views.append(
            {
                "id": vid,
                "title": vtitle,
                "kind": "bev_overview",
                "is_holdout": False,
                "badge": "3D鸟瞰",
                "eye": eye,
                "target": tgt,
                "hfov": hfov,
                "heading_deg": round(math.degrees(math.atan2(dx, dy)) % 360.0, 1),
                "pitch_deg": round(math.degrees(math.atan2(dz, math.hypot(dx, dy))), 1),
                "render_wh": [1920, 1080],
                "baseline_wh": [1280, 720],
                "refs": [
                    {
                        "id": "BEV_GIS_PLAN",
                        "label": "OSM GIS + 43 Panoid 真值总图",
                        "role": "bev_map",
                        "url": rel_url(bev_plan_png),
                        "abs_path": str(bev_plan_png),
                        "wh": [1920, 1080],
                        "date": "GIS-2026",
                        "heading_deg": 0.0,
                        "pitch_deg": -90.0,
                        "note": "奥林匹克中心区 ENU 坐标系 OSM 真实场馆轮廓、路网高架与 43 个实测百度街景 panoid 站位总图",
                    }
                ],
                "ref_to_view": {"BEV_GIS_PLAN": vid},
                "source_files": src_master,
                "focus_presets": [
                    {"label": "全景 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
                    {"label": "奥运场馆核心簇 (2.3×)", "zoom": 2.3, "cx": 0.5, "cy": 0.45},
                    {"label": "BRT与地铁高架走廊 (2.5×)", "zoom": 2.5, "cx": 0.48, "cy": 0.64},
                ],
            }
        )

    # 1. `oly-axis` (8 views)
    oly_axis_views = [
        make_pano_view("Pano_OLY_01_axis", "OLY_01_axis · 国家体育场北路东南望奥林匹克公园景观大道、玲珑塔与鸟巢远景", pt["OLY_01_axis"], [("Pano_B05_R", "西移东南仰视 · B05-R", pt["B05-R"])], src_master),
        make_pano_view("Pano_OLY_01_facade", "OLY_01_facade · 北辰路东北远眺国家体育场鸟巢马鞍形银灰编织钢构与红内胆", pt["OLY_01_facade"], [("Pano_B05_NC_F", "北辰东路近景 · B05-NC-F", pt["B05-NC-F"])], src_master),
        make_pano_view("Pano_B05_F", "B05-F · 国家体育场北路中段向南仰拍国家会议中心挑檐、玲珑塔与奥运礼仪广场", pt["B05-F"], [("Pano_B05_R", "西侧东南斜拍 · B05-R", pt["B05-R"])], src_master),
        make_pano_view("Pano_B05_R", "B05-R · 国家体育场北路西段向东南仰拍玲珑塔三棱玻璃锥体与鸟巢北天际线", pt["B05-R"], [("Pano_B05_F", "东侧南向仰视 · B05-F", pt["B05-F"])], src_master),
        make_pano_view("Pano_B05_NC_F", "B05-NC-F · 北辰东路向西南平拍国家体育场鸟巢巨型编织钢桁架碗体与基座阶梯", pt["B05-NC-F"], [("Pano_B05_NC_R", "南侧北向回望 · B05-NC-R", pt["B05-NC-R"])], src_master),
        make_pano_view("Pano_B05_NC_R", "B05-NC-R · 北辰东路南段向北回拍鸟巢东立面、奥运火炬广场与玲珑塔同框", pt["B05-NC-R"], [("Pano_B05_NC_F", "北侧西南正看 · B05-NC-F", pt["B05-NC-F"])], src_master),
        make_pano_view("Pano_N5R_01_axis", "N5R_01_axis · 北五环东向快速路主辅路断面、中央防撞护栏与奥林匹克森林公园北缘", pt["N5R_01_axis"], [("Pano_N5R_01_barrier", "西段声屏障段 · N5R_01_barrier", pt["N5R_01_barrier"])], src_master),
        make_pano_view("Pano_N5R_01_barrier", "N5R_01_barrier · 北五环奥林西桥西段折顶隔音屏、高杆路灯与多车道标线", pt["N5R_01_barrier"], [("Pano_N5R_01_axis", "东段主路断面 · N5R_01_axis", pt["N5R_01_axis"])], src_master),
    ]

    # 2. `oly` (6 views — Pangu 7-Star Plaza & Water Cube)
    oly_views = [
        make_pano_view("Pano_OLY_02_axis", "OLY_02_axis · 北辰西路北向城市林荫大道、盘古大观东立面与国家会议中心走廊", pt["OLY_02_axis"], [("Pano_OLY_02_facade", "南侧仰拍盘古龙头 · OLY_02_facade", pt["OLY_02_facade"])], src_master),
        make_pano_view("Pano_OLY_02_facade", "OLY_02_facade · 北辰西路大仰角直视盘古大观192m白色花岗岩龙头主塔与中式飞檐冠顶", pt["OLY_02_facade"], [("Pano_B04_F", "北侧西南仰拍五连塔 · B04-F", pt["B04-F"])], src_master),
        make_pano_view("Pano_B04_F", "B04-F · 北辰西路北段向西南仰拍盘古大观龙头主塔至龙尾酒店五塔龙形序列与巨型白石柱廊", pt["B04-F"], [("Pano_B04_R", "南段西北回仰 · B04-R", pt["B04-R"])], src_master),
        make_pano_view("Pano_B04_R", "B04-R · 北辰西路南段向西北仰拍盘古大观首层66根花岗岩通高柱廊与主塔竖向石材肋幕墙", pt["B04-R"], [("Pano_B04_F", "北段西南斜仰 · B04-F", pt["B04-F"])], src_master),
        make_pano_view("Pano_OLY_03_WaterCube", "OLY_03_WaterCube · 奥林匹克公园景观大道东南望水立方蓝色ETFE气泡幕墙与鸟巢同框", pt["OLY_03_WaterCube"], [("Pano_B04_SL_R", "同广场西北看水立方 · B04-SL-R", pt["B04-SL-R"])], src_master),
        make_pano_view("Pano_B04_SL_R", "B04-SL-R · 景观大道向西北近景平拍国家游泳中心水立方方盒子多面体蓝色ETFE气枕幕墙", pt["B04-SL-R"], [("Pano_OLY_03_WaterCube", "同站东南望鸟巢 · OLY_03_WaterCube", pt["OLY_03_WaterCube"])], src_master),
    ]

    # 3. `anli` (7 views incl. Blind Holdout `Holdout_B06_AL_R`)
    anli_views = [
        make_pano_view("Pano_YYC_01_axis", "YYC_01_axis · 安立路北向快速公交BRT专用道、蓝色封闭岛式站台与亚运村高层峡谷", pt["YYC_01_axis"], [("Pano_YYC_01_facade", "同站西仰慧忠北里 · YYC_01_facade", pt["YYC_01_facade"])], src_master),
        make_pano_view("Pano_YYC_01_facade", "YYC_01_facade · 安立路西侧慧忠北里高层塔楼群、首层全聚德/商业裙房与天桥梯道", pt["YYC_01_facade"], [("Pano_YYC_01_axis", "同站北望安立路 · YYC_01_axis", pt["YYC_01_axis"])], src_master),
        make_pano_view("Pano_B06_F", "B06-F · 安立路慧忠北里站北端向南拍中央蓝色弧顶BRT岛式站房与跨街人行天桥", pt["B06-F"], [("Pano_B06_R", "站南端北向回拍 · B06-R", pt["B06-R"]), ("Ref_B06_D", "商业立面特写 · B06-D", pt["B06-D"])], src_master),
        make_pano_view("Pano_B06_R", "B06-R · 安立路BRT站南端向北回拍BRT专用黄红标线、岛式站门与两侧商住高塔", pt["B06-R"], [("Pano_B06_F", "北端南向正看 · B06-F", pt["B06-F"])], src_master),
        make_pano_view("Ref_B06_D", "B06-D · 安立路西侧高层公建竖格栅幕墙与二层商业店招中焦特写", pt["B06-D"], [("Pano_B06_R", "同站广角 · B06-R", pt["B06-R"])], src_master),
        make_pano_view("Pano_B06_AL_F", "B06-AL-F · 安立路东辅路向西南斜拍BRT站台东翼、过街天桥与路侧林荫", pt["B06-AL-F"], [("Holdout_B06_AL_R", "南移北望盲测 · B06-AL-R", pt["B06-AL-R"])], src_master),
        make_pano_view("Holdout_B06_AL_R", "盲测留验站 HO1 (B06-AL-R) · 安立路东半幅向正北纵览BRT中央走廊与天桥序列 (独立留验，禁调参)", pt["B06-AL-R"], [], src_master),
    ]

    # 4. `datun` (5 views — Datunlu East Metro Line 5/15 Elevated Station & Transfer Skybridge)
    datun_views = [
        make_pano_view("Pano_YYC_02_axis", "YYC_02_axis · 大屯路东向城市主干道、地铁5号线/15号线大屯路东站跨街换乘连廊与高架桥", pt["YYC_02_axis"], [("Pano_YYC_02_facade", "同站东北看金泉写字楼 · YYC_02_facade", pt["YYC_02_facade"])], src_master),
        make_pano_view("Pano_YYC_02_facade", "YYC_02_facade · 大屯路北侧金泉广场/商业写字楼玻璃幕墙与路口绿化带", pt["YYC_02_facade"], [("Pano_YYC_02_axis", "同站东望换乘桥 · YYC_02_axis", pt["YYC_02_axis"])], src_master),
        make_pano_view("Pano_B07_F", "B07-F · 大屯路东站东侧向西回拍5号线高架站房银灰弧形金属屋盖与双层跨街换乘廊桥", pt["B07-F"], [("Pano_B07_R", "桥西侧东北仰拍 · B07-R", pt["B07-R"]), ("Ref_B07_D", "换乘廊桥长焦 · B07-D", pt["B07-D"])], src_master),
        make_pano_view("Pano_B07_R", "B07-R · 大屯路东站西侧向东北拍地铁5号线跨大屯路混凝土箱梁、门式桥墩与北侧商业簇", pt["B07-R"], [("Pano_B07_F", "东侧西向回望 · B07-F", pt["B07-F"])], src_master),
        make_pano_view("Ref_B07_D", "B07-D · 大屯路东站封闭换乘天桥铝板条窗与高架站厅防风幕墙长焦特写", pt["B07-D"], [("Pano_B07_F", "同站广角 · B07-F", pt["B07-F"])], src_master),
    ]

    # 5. `beiyuan` (5 views — Beiyuan Rd Metro Line 5 Viaduct & Sunshine New City Towers)
    beiyuan_views = [
        make_pano_view("Pano_TYG_01_axis", "TYG_01_axis · 北苑路北向路中地铁5号线连续混凝土高架箱梁、Y形独柱墩与主辅路断面", pt["TYG_01_axis"], [("Pano_TYG_01_facade", "同站西北看阳光新干线 · TYG_01_facade", pt["TYG_01_facade"])], src_master),
        make_pano_view("Pano_TYG_01_facade", "TYG_01_facade · 北苑路西侧现代高层板式住宅飘窗阵列与首层二层连续商业裙房", pt["TYG_01_facade"], [("Pano_TYG_01_axis", "同站北望高架 · TYG_01_axis", pt["TYG_01_axis"])], src_master),
        make_pano_view("Pano_B08_F", "B08-F · 北苑路中段向南回拍路中5号线高架轨道声屏障、大跨箱梁与远景北四环门户", pt["B08-F"], [("Pano_B08_R", "南侧北向正看 · B08-R", pt["B08-R"]), ("Ref_B08_D", "住宅立面特写 · B08-D", pt["B08-D"])], src_master),
        make_pano_view("Pano_B08_R", "B08-R · 北苑路南点向西北拍5号线高架桥墩分幅车道、机非护栏与西侧高层住区", pt["B08-R"], [("Pano_B08_F", "北侧南向回望 · B08-F", pt["B08-F"])], src_master),
        make_pano_view("Ref_B08_D", "B08-D · 北苑路西侧高层住区凸窗分格与高架声屏障边缘中焦特写", pt["B08-D"], [("Pano_B08_R", "同站广角 · B08-R", pt["B08-R"])], src_master),
    ]

    # 6 & 7. Co-loaded G6 Jingzang Expressway Outer Parcels (`g6-beishatan`, `g6-east`)
    src_g6s = ["districts/beijing/g6-beishatan/build.py"]
    g6_south_views = [
        make_pano_view("Pano_QH_02_axis", "QH_02_axis · 京藏高速G6辅路西北向北沙滩桥引桥、隔音屏与东侧科研高塔", pt["QH_02_axis"], [("Pano_B02_R", "南段同轴北望 · B02-R", pt["B02-R"])], src_g6s),
        make_pano_view("Pano_B02_F", "B02-F · 京藏高速北沙滩南段向东南回拍G6高速主辅路护栏与健翔桥方向天际线", pt["B02-F"], [("Pano_B02_R", "南移西北正看 · B02-R", pt["B02-R"]), ("Ref_B02_D", "东侧院门长焦 · B02-D", pt["B02-D"])], src_g6s),
        make_pano_view("Pano_B02_R", "B02-R · 京藏高速北沙滩南端向西北平拍主辅路隔离带、过街天桥与北沙滩桥", pt["B02-R"], [("Pano_B02_F", "北侧东南回望 · B02-F", pt["B02-F"])], src_g6s),
        make_pano_view("Ref_B02_D", "B02-D · 京藏高速东辅路科研院所立面与路侧绿化长焦特写", pt["B02-D"], [("Pano_B02_F", "同站广角 · B02-F", pt["B02-F"])], src_g6s),
        make_pano_view("Pano_B02_BR_F", "B02-BR-F · 北沙滩桥南进口向西北拍跨线立交桥体、指路蓝牌与桥北高层簇", pt["B02-BR-F"], [("Holdout_B02_BR_R", "桥口东南盲测 · B02-BR-R", pt["B02-BR-R"])], src_g6s),
        make_pano_view("Holdout_B02_BR_R", "盲测留验站 HO2 (B02-BR-R) · 北沙滩桥下向东南回望京藏高速G6走廊断面 (独立留验，禁调参)", pt["B02-BR-R"], [], src_g6s),
    ]

    src_g6e = ["districts/beijing/g6-east/build.py"]
    g6_east_views = [
        make_pano_view("Pano_QH_02_facade", "QH_02_facade · 京藏高速北沙滩桥东北角农机院/写字楼立面与辅路断面", pt["QH_02_facade"], [("Ref_B03_D", "立面中焦 · B03-D", pt["B03-D"])], src_g6e),
        make_pano_view("Pano_B03_F", "B03-F · 北沙滩桥北侧向东南回拍跨线立交引道、指路门架与桥东写字楼", pt["B03-F"], [("Pano_B03_R", "桥南向北仰视 · B03-R", pt["B03-R"])], src_g6e),
        make_pano_view("Pano_B03_R", "B03-R · 北沙滩桥东辅路向北平拍清华东路东口门户高层与行道树带", pt["B03-R"], [("Pano_B03_F", "北侧东南回望 · B03-F", pt["B03-F"]), ("Ref_B03_D", "同站立面特写 · B03-D", pt["B03-D"])], src_g6e),
        make_pano_view("Ref_B03_D", "B03-D · 北沙滩桥东北侧现代办公楼幕墙与首层商业门头中焦特写", pt["B03-D"], [("Pano_B03_R", "同站广角 · B03-R", pt["B03-R"])], src_g6e),
        make_pano_view("Pano_B03_BT_F", "B03-BT-F · 北沙滩桥东侧向西北拍跨G6主线桥箱梁与桥西海淀天际线", pt["B03-BT-F"], [("Pano_B03_BT_R", "西移东南回望 · B03-BT-R", pt["B03-BT-R"])], src_g6e),
        make_pano_view("Pano_B03_BT_R", "B03-BT-R · 北沙滩桥中段向东南回拍G6高速东辅路连续办公建筑界面", pt["B03-BT-R"], [("Pano_B03_BT_F", "东侧西北正看 · B03-BT-F", pt["B03-BT-F"])], src_g6e),
    ]

    # Export all 7 pre-polish BJ13 parcels into `ext_meshes["__ALL__"]` relative to `origin_enu`
    # so `baseline_ue` captures all 49 views cleanly in transient `/Engine/Maps/Entry` without waiting for a pre-build!
    opt = OPTIMIZATION_PROFILES["quality"]
    cache_dir = OUT_ROOT / "_baseline_ext_obj_cache"
    all_rows: List[Dict[str, Any]] = []
    for job in ("oly-axis", "oly", "anli", "datun", "beiyuan", "g6-beishatan", "g6-east"):
        ent = cat[job]
        if ent["core_section"].is_file():
            all_rows.extend(export_section_optimized(ent["core_section"].parent, cache_dir, f"OLYBase_{job}_Core", origin_enu, [], "core", opt))
        if ent["context_section"].is_file():
            all_rows.extend(export_section_optimized(ent["context_section"].parent, cache_dir, f"OLYBase_{job}_Ctx", origin_enu, [], "context", opt))

    parcels = [
        {
            "id": "olympic-bev",
            "name": "3D 鸟瞰总览 (BEV)",
            "subtitle": "奥林匹克中心区(鸟巢/水立方/盘古/玲珑塔)—安立路BRT—大屯北苑5号线全域统一布局核验",
            "group": "bev",
            "bounds_xy_m": [-6980.0, 7900.0, -2850.0, 11150.0],
            "views": bev_views,
        },
        {
            "id": "oly-axis",
            "name": "奥运中轴 · 鸟巢与玲珑塔",
            "subtitle": "国家体育场鸟巢编织钢构碗体 · 玲珑塔三棱玻璃塔 · 国家会议中心 · 北五环门户",
            "group": "core",
            "bounds_xy_m": [-6000.0, 8400.0, -4700.0, 12350.0],
            "views": oly_axis_views,
        },
        {
            "id": "oly",
            "name": "北辰西路 · 盘古大观与水立方",
            "subtitle": "盘古大观192m龙头白石柱廊五连塔 · 国家游泳中心水立方蓝色ETFE气泡幕墙",
            "group": "core",
            "bounds_xy_m": [-6980.0, 8500.0, -6000.0, 9600.0],
            "views": oly_views,
        },
        {
            "id": "anli",
            "name": "安立路 · 快速公交BRT走廊",
            "subtitle": "安立路中央蓝色封闭BRT岛式站台 · 跨街天桥 · 慧忠北里高层塔楼与商业裙房 + 盲测HO1",
            "group": "core",
            "bounds_xy_m": [-5100.0, 9900.0, -4300.0, 10800.0],
            "views": anli_views,
        },
        {
            "id": "datun",
            "name": "大屯路东 · 5/15号线换乘廊桥",
            "subtitle": "地铁5号线/15号线大屯路东站弧顶高架站房 · 双层跨街换乘连廊 · 金泉写字楼群",
            "group": "core",
            "bounds_xy_m": [-4300.0, 9900.0, -3400.0, 10700.0],
            "views": datun_views,
        },
        {
            "id": "beiyuan",
            "name": "北苑路 · 地铁5号线高架段",
            "subtitle": "北苑路中央地铁5号线连续混凝土高架箱梁与声屏障 · 阳光新干线飘窗高层住区",
            "group": "core",
            "bounds_xy_m": [-4300.0, 9200.0, -3400.0, 9950.0],
            "views": beiyuan_views,
        },
        {
            "id": "g6-beishatan",
            "name": "京藏高速 · 北沙滩南段",
            "subtitle": "外围共载：京藏高速G6北沙滩桥南引道与科研走廊 [-8000..-7000, 9000..10000] + 盲测HO2",
            "group": "ext",
            "origin_local": [-7500.0, 9500.0, 0.0],
            "bounds_xy_m": [-8000.0, 9000.0, -7000.0, 10000.0],
            "views": g6_south_views,
        },
        {
            "id": "g6-east",
            "name": "京藏高速 · 北沙滩桥北段",
            "subtitle": "外围共载：北沙滩桥跨线立交与农机院东辅路 [-8000..-7000, 10000..11000]",
            "group": "ext",
            "origin_local": [-7500.0, 10500.0, 0.0],
            "bounds_xy_m": [-8000.0, 10000.0, -7000.0, 11000.0],
            "views": g6_east_views,
        },
    ]

    total_views = sum(len(p["views"]) for p in parcels)
    spec_out = {
        "project": "BeijingOlympic",
        "uproject": str(REPO_ROOT / "ue" / "BeijingOlympic" / "BeijingOlympic.uproject"),
        "ue_map": "/Game/CityGen/Maps/Beijing_Olympic_Main",
        "origin_enu_m": origin_enu,
        "origin_wgs84": [39.9105, 116.4565],
        "total_parcels": len(parcels),
        "total_views": total_views,
        "parcels": parcels,
        "ext_meshes": {"__ALL__": all_rows},
    }
    out_p = OUT_ROOT / "cameras.json"
    out_p.write_text(json.dumps(spec_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OLYMPIC CAMERAS READY] {len(parcels)} groups, {total_views} views ({len(all_rows)} baseline mesh chunks) -> {out_p}")
    for p in parcels:
        print(f"  - {p['id']:16s} ({p['group']:5s}): {len(p['views']):2d} views")


if __name__ == "__main__":
    main()
