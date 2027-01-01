"""Prepare Unified Greater Shangdi -- Qinghe Hub (`BeijingShangdi`) Camera Registry (`outputs/shangdi_polish/cameras.json`).

Covers:
  1. `shangdi-bev`: 6 3D Bird's-Eye View (BEV) planning & skyline audit cameras across `shangdi-master` (2.3 x 3.2 km).
  2. Core 5 Unified Tech & High-Speed Rail Hub Sub-Districts (`shangdi-info`, `shangdi-five`, `shangdi-ten`, `shangdi-hub`, `shangdi`):
     - 44 Baidu `panoid`-calibrated registered + stereo `F/R` + detail views, including 2 Independent Blind Holdouts:
       `Holdout_H01_SJ_R` (`shangdi-info`) and `Holdout_H06_SN_R` (`shangdi-hub`), strictly never used for landmark tuning!
Total = 6 groups, 50 calibrated views.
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

from tools.ue_scene_manager.registry import PROJECT_SPECS

OUT_ROOT = REPO_ROOT / "outputs" / "shangdi_polish"
HTML_DIR = OUT_ROOT
PANOID_JSON = OUT_ROOT / "panoid_truth.json"


def rel_url(abs_path: Path) -> str:
    return os.path.relpath(str(abs_path), str(HTML_DIR)).replace("\\", "/")


def target_from_pose(eye: List[float], heading_deg: float, pitch_deg: float, dist_m: float = 65.0) -> List[float]:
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
            {"label": "塔楼幕墙与桥站檐口 (2.4×)", "zoom": 2.4, "cx": 0.5, "cy": 0.36},
            {"label": "首层 15m 园区门头与站厅 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.58},
            {"label": "道路护栏与标线树阵 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.72},
        ],
    }


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pt = json.loads(PANOID_JSON.read_text(encoding="utf-8"))["records"]
    sd_spec = PROJECT_SPECS["BeijingShangdi"]
    origin_enu = list(sd_spec["origin_enu_m"])

    src_master = [
        "tools/shangdi_polish/master_builder/landmarks_shangdi.py",
        "tools/shangdi_polish/master_builder/hub_and_streets.py",
        "tools/shangdi_polish/master_builder/bev_plan.py",
    ]

    bev_plan_png = OUT_ROOT / "bev_master_plan.png"
    bev_raw = [
        ("BEV_01_Full_Shangdi_Qinghe", "01 上地信息产业基地—清河高铁枢纽全域三维总览 (2.3×3.2km 信息路—五街—十街辉煌国际—清河站—G7斜拉桥)", [-14180.0, 13020.0, 960.0], [-12920.0, 14680.0, 32.0], 74.0),
        ("BEV_02_InfoRoad_Shichuang", "02 信息路与上地三街/四街科创门户鸟瞰 (实创大厦·中关村软件园门户·创业路林荫走廊)", [-13380.0, 13620.0, 250.0], [-13020.0, 13990.0, 24.0], 72.0),
        ("BEV_03_Shangdi5th_Gaoli2000", "03 上地五街/六街高立二千研发院落与创业路科创街区鸟瞰", [-13460.0, 14120.0, 240.0], [-13120.0, 14390.0, 22.0], 72.0),
        ("BEV_04_Shangdi10th_Huihuang", "04 上地十街辉煌国际广场四塔商务簇与京包铁路/13号线北门户鸟瞰", [-14080.0, 15320.0, 270.0], [-13720.0, 15660.0, 28.0], 72.0),
        ("BEV_05_Qinghe_HSR_Hub", "05 清河高铁站曲面飞翼金顶与西广场交通枢纽·G7京新高速鸟瞰", [-13150.0, 14050.0, 260.0], [-12680.0, 14360.0, 24.0], 74.0),
        ("BEV_06_Shangdi_Line13_G7Bridge", "06 上地东路地铁13号线上地站黑框拱棚与G7京新高速白色独塔斜拉桥鸟瞰", [-12520.0, 13180.0, 240.0], [-12120.0, 13520.0, 24.0], 72.0),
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
                        "label": "OSM GIS + 44 Panoid 真值总图",
                        "role": "bev_map",
                        "url": rel_url(bev_plan_png),
                        "abs_path": str(bev_plan_png),
                        "wh": [1920, 1080],
                        "date": "GIS-2026",
                        "heading_deg": 0.0,
                        "pitch_deg": -90.0,
                        "note": "上地—清河 ENU 坐标系 OSM 真实建筑轮廓、铁路高架与 44 个实测百度街景 panoid 站位总图",
                    }
                ],
                "ref_to_view": {"BEV_GIS_PLAN": vid},
                "source_files": src_master,
                "focus_presets": [
                    {"label": "全景 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
                    {"label": "核心建筑与站房簇 (2.3×)", "zoom": 2.3, "cx": 0.5, "cy": 0.45},
                    {"label": "跨线桥与广场路网 (2.5×)", "zoom": 2.5, "cx": 0.48, "cy": 0.64},
                ],
            }
        )

    # 1. `shangdi-info` (8 views incl. Blind Holdout `Holdout_H01_SJ_R`)
    info_views = [
        make_pano_view("Pano_SD_01_axis", "SD_01_axis · 信息路北向科创主轴、实创大厦与林荫机非分隔断面", pt["SD_01_axis"], [("Pano_SD_01_facade", "同站东仰实创大厦 · SD_01_facade", pt["SD_01_facade"])], src_master),
        make_pano_view("Pano_SD_01_facade", "SD_01_facade · 信息路实创大厦深灰铝板竖肋玻璃幕墙与园区出入口", pt["SD_01_facade"], [("Pano_SD_01_axis", "同站北望信息路 · SD_01_axis", pt["SD_01_axis"])], src_master),
        make_pano_view("Pano_N01_SC_F", "N01-SC-F · 信息路实创大厦南侧向北仰拍主楼冠部标识、裙房雨篷与行道树", pt["N01-SC-F"], [("Pano_N01_SC_R", "北移回拍东立面 · N01-SC-R", pt["N01-SC-R"])], src_master),
        make_pano_view("Pano_N01_SC_R", "N01-SC-R · 信息路上地三街口向东南回拍实创大厦北翼与街角绿地", pt["N01-SC-R"], [("Pano_N01_SC_F", "南侧北仰主立面 · N01-SC-F", pt["N01-SC-F"])], src_master),
        make_pano_view("Pano_N01_SJ_F", "N01-SJ-F · 信息路上地三街路口南侧向北平拍十字路口信号灯与中段研发楼群", pt["N01-SJ-F"], [("Pano_N01_SJ_R", "过路口东南回望 · N01-SJ-R", pt["N01-SJ-R"])], src_master),
        make_pano_view("Pano_N01_SJ_R", "N01-SJ-R · 信息路上地四街南侧向东南回拍三街路口研发园区与信息路断面", pt["N01-SJ-R"], [("Pano_N01_SJ_F", "南侧北望三街口 · N01-SJ-F", pt["N01-SJ-F"])], src_master),
        make_pano_view("Pano_H01_SJ_F", "H01-SJ-F · 信息路南段向南纵览上地南口科创写字楼走廊与机非白护栏", pt["H01-SJ-F"], [("Holdout_H01_SJ_R", "南端北望盲测 · H01-SJ-R", pt["H01-SJ-R"])], src_master),
        make_pano_view("Holdout_H01_SJ_R", "盲测留验站 HO1 (H01-SJ-R) · 信息路南门户向正北远眺实创大厦与信息路科创走廊 (独立留验，禁调参)", pt["H01-SJ-R"], [], src_master),
    ]

    # 2. `shangdi-five` (13 views)
    five_views = [
        make_pano_view("Pano_SD_03_axis", "SD_03_axis · 上地五街东向林荫研发街区、高立二千院落与远景清河站方向", pt["SD_03_axis"], [("Pano_SD_03_facade", "同站北看高立二千 · SD_03_facade", pt["SD_03_facade"]), ("Ref_SD_detail_02", "院门长焦特写 · SD_detail_02", pt["SD_detail_02"])], src_master),
        make_pano_view("Pano_SD_03_facade", "SD_03_facade · 上地五街高立二千科技园暖米砖石多层研发楼与通透铁艺围栏", pt["SD_03_facade"], [("Pano_SD_03_axis", "同站东望五街 · SD_03_axis", pt["SD_03_axis"])], src_master),
        make_pano_view("Ref_SD_detail_02", "SD_detail_02 · 上地五街研发园区出入口岗亭、道闸与绿篱基座长焦特写", pt["SD_detail_02"], [("Pano_SD_03_axis", "同站广角 · SD_03_axis", pt["SD_03_axis"])], src_master),
        make_pano_view("Pano_N02_WJ_F", "N02-WJ-F · 信息路五街口西南侧向东北拍上地五街路口企业总部楼与斑马线", pt["N02-WJ-F"], [("Pano_N02_WJ_R", "北侧东南回望 · N02-WJ-R", pt["N02-WJ-R"])], src_master),
        make_pano_view("Pano_N02_WJ_R", "N02-WJ-R · 信息路五街口北侧向东南回拍五街西口研发办公楼与行道树", pt["N02-WJ-R"], [("Pano_N02_WJ_F", "南侧东北正看 · N02-WJ-F", pt["N02-WJ-F"])], src_master),
        make_pano_view("Pano_N02_GL_F", "N02-GL-F · 上地五街中段向东北斜拍高立二千多层退台研发楼与院内松柏", pt["N02-GL-F"], [("Pano_N02_GL_R", "东侧西向回望 · N02-GL-R", pt["N02-GL-R"])], src_master),
        make_pano_view("Pano_N02_GL_R", "N02-GL-R · 上地五街东段向正西回拍五街林荫隧道、路侧泊车与信息路远景", pt["N02-GL-R"], [("Pano_N02_GL_F", "西侧东北正看 · N02-GL-F", pt["N02-GL-F"])], src_master),
        make_pano_view("Pano_H02_CX_F", "H02-CX-F · 上地四街东段向东北拍创业路交叉口科创大厦与首层底商", pt["H02-CX-F"], [("Pano_H02_CX_R", "东移西北回望 · H02-CX-R", pt["H02-CX-R"])], src_master),
        make_pano_view("Pano_H02_CX_R", "H02-CX-R · 创业路四街口向西北回拍多层研发园区界面与机非白护栏", pt["H02-CX-R"], [("Pano_H02_CX_F", "西侧东北正看 · H02-CX-F", pt["H02-CX-F"])], src_master),
        make_pano_view("Pano_H02_TC_F", "H02-TC-F · 上地四街向东远眺清河高铁枢纽高架引桥与创业路街角", pt["H02-TC-F"], [("Pano_H02_TC_R", "路口西南回望 · H02-TC-R", pt["H02-TC-R"])], src_master),
        make_pano_view("Pano_H02_TC_R", "H02-TC-R · 创业路四街口向西南回拍软件研发院落围墙与国槐林荫", pt["H02-TC-R"], [("Pano_H02_TC_F", "西侧东向正看 · H02-TC-F", pt["H02-TC-F"])], src_master),
        make_pano_view("Pano_H02_LJ_F", "H02-LJ-F · 信息路上地六街/七街段向西北拍现代玻璃研发综合体", pt["H02-LJ-F"], [("Pano_H02_LJ_R", "北移东南回望 · H02-LJ-R", pt["H02-LJ-R"])], src_master),
        make_pano_view("Pano_H02_LJ_R", "H02-LJ-R · 信息路北段向东南回拍六街路口科技园区与主干道车流", pt["H02-LJ-R"], [("Pano_H02_LJ_F", "南侧西北正看 · H02-LJ-F", pt["H02-LJ-F"])], src_master),
    ]

    # 3. `shangdi-ten` (7 views)
    ten_views = [
        make_pano_view("Pano_SD_02_axis", "SD_02_axis · 上地十街东向宽幅商务主干道、辉煌国际广场与百度/联想北门户", pt["SD_02_axis"], [("Pano_SD_02_facade", "同站北仰辉煌国际 · SD_02_facade", pt["SD_02_facade"]), ("Ref_SD_detail_03", "辉煌裙房长焦 · SD_detail_03", pt["SD_detail_03"])], src_master),
        make_pano_view("Pano_SD_02_facade", "SD_02_facade · 上地十街辉煌国际广场现代深灰石材铝板+蓝灰玻璃双子/四塔立面", pt["SD_02_facade"], [("Pano_SD_02_axis", "同站东望十街 · SD_02_axis", pt["SD_02_axis"])], src_master),
        make_pano_view("Ref_SD_detail_03", "SD_detail_03 · 辉煌国际广场首层二层挑高商业餐饮连廊与写字楼大堂长焦特写", pt["SD_detail_03"], [("Pano_SD_02_facade", "同站广角 · SD_02_facade", pt["SD_02_facade"])], src_master),
        make_pano_view("Pano_H03_SJ_F", "H03-SJ-F · 上地十街西口向东北仰拍辉煌国际广场四塔阵列与街角商业广场", pt["H03-SJ-F"], [("Pano_H03_SJ_R", "东移西北回望 · H03-SJ-R", pt["H03-SJ-R"])], src_master),
        make_pano_view("Pano_H03_SJ_R", "H03-SJ-R · 上地十街中段向西北回拍辉煌国际广场南立面连续商业底商与绿带", pt["H03-SJ-R"], [("Pano_H03_SJ_F", "西侧东北仰视 · H03-SJ-F", pt["H03-SJ-F"])], src_master),
        make_pano_view("Pano_H03_JJ_F", "H03-JJ-F · 信息路上地九街口向南纵览上地北段IT总部园区走廊", pt["H03-JJ-F"], [("Pano_H03_JJ_R", "南侧北向回望 · H03-JJ-R", pt["H03-JJ-R"])], src_master),
        make_pano_view("Pano_H03_JJ_R", "H03-JJ-R · 信息路上地九街南侧向北回拍十街门户天际线与悬臂信号杆", pt["H03-JJ-R"], [("Pano_H03_JJ_F", "北侧南向正看 · H03-JJ-F", pt["H03-JJ-F"])], src_master),
    ]

    # 4. `shangdi-hub` (10 views incl. Blind Holdout `Holdout_H06_SN_R`)
    hub_views = [
        make_pano_view("Pano_H06_QH_F", "H06-QH-F · 清河站西广场南侧向东北平拍清河高铁站飞翼大曲面金棕色檐顶与长柱廊", pt["H06-QH-F"], [("Pano_H06_QH_R", "北侧东南回望 · H06-QH-R", pt["H06-QH-R"])], src_master),
        make_pano_view("Pano_H06_QH_R", "H06-QH-R · 清河站西广场北侧向东南回拍高铁站巨型流线屋盖、玻璃幕墙与落客平台", pt["H06-QH-R"], [("Pano_H06_QH_F", "南侧东北正看 · H06-QH-F", pt["H06-QH-F"])], src_master),
        make_pano_view("Pano_H06_GJ_F", "H06-GJ-F · 清河站交通枢纽公交场站向东北仰拍站房飞翼挑檐与引桥匝道", pt["H06-GJ-F"], [("Pano_H06_GJ_R", "北侧东向平视 · H06-GJ-R", pt["H06-GJ-R"])], src_master),
        make_pano_view("Pano_H06_GJ_R", "H06-GJ-R · 清河站西广场中轴向正东直视『清河站』主站名徽标与八柱通高玻璃大厅", pt["H06-GJ-R"], [("Pano_H06_GJ_F", "南侧东北斜视 · H06-GJ-F", pt["H06-GJ-F"])], src_master),
        make_pano_view("Pano_H06_ZY_F", "H06-ZY-F · 上地东路清河站南端向北仰拍高铁进站高架联络桥与站房南翼", pt["H06-ZY-F"], [("Pano_H06_ZY_R", "同口东南看桥下 · H06-ZY-R", pt["H06-ZY-R"])], src_master),
        make_pano_view("Pano_H06_ZY_R", "H06-ZY-R · 清河站南下穿通道西口向东南拍高铁与13号线并行跨线桥群", pt["H06-ZY-R"], [("Pano_H06_ZY_F", "南侧北仰高架 · H06-ZY-F", pt["H06-ZY-F"])], src_master),
        make_pano_view("Pano_H06_CY_F", "H06-CY-F · 创业路中段向北远眺清河站枢纽引桥与两侧科创写字楼", pt["H06-CY-F"], [("Pano_H06_CY_R", "路口西向回看 · H06-CY-R", pt["H06-CY-R"])], src_master),
        make_pano_view("Pano_H06_CY_R", "H06-CY-R · 上地东路四街口向正西回拍上地四街研发园区纵深走廊", pt["H06-CY-R"], [("Pano_H06_CY_F", "西侧北望创业路 · H06-CY-F", pt["H06-CY-F"])], src_master),
        make_pano_view("Pano_H06_SN_F", "H06-SN-F · 上地东路北段向东北拍清河高铁站北翼屋盖与枢纽北落客匝道", pt["H06-SN-F"], [("Holdout_H06_SN_R", "北侧东南盲测 · H06-SN-R", pt["H06-SN-R"])], src_master),
        make_pano_view("Holdout_H06_SN_R", "盲测留验站 HO2 (H06-SN-R) · 清河枢纽西北口向东南回望清河高铁站全画幅飞翼屋盖 (独立留验，禁调参)", pt["H06-SN-R"], [], src_master),
    ]

    # 5. `shangdi` (6 views — Metro Line 13 Shangdi Station & G7 Cable-Stayed Bridge)
    sd_east_views = [
        make_pano_view("Pano_SD_04_axis", "SD_04_axis · 上地东路北向城市道路、地铁13号线上地站与远景G7斜拉桥索塔", pt["SD_04_axis"], [("Pano_SD_04_facade", "同站东北看上地站 · SD_04_facade", pt["SD_04_facade"]), ("Ref_SD_detail_01", "站房拱顶长焦 · SD_detail_01", pt["SD_detail_01"])], src_master),
        make_pano_view("Pano_SD_04_facade", "SD_04_facade · 地铁13号线上地站标志性深灰/黑色钢构弧顶玻璃站房与站前护栏", pt["SD_04_facade"], [("Pano_SD_04_axis", "同站北望主路 · SD_04_axis", pt["SD_04_axis"])], src_master),
        make_pano_view("Ref_SD_detail_01", "SD_detail_01 · 13号线上地站弧形钢桁架雨棚、蓝底站牌与进出站台阶长焦特写", pt["SD_detail_01"], [("Pano_SD_04_facade", "同站广角 · SD_04_facade", pt["SD_04_facade"])], src_master),
        make_pano_view("Pano_A08_F", "A08-F · 上地站北侧向东南回拍13号线上地站弧顶站房、G7京新高速高架与斜拉索", pt["A08-F"], [("Pano_A08_R", "站南侧北仰 · A08-R", pt["A08-R"]), ("Ref_A08_D", "同站斜拉桥长焦 · A08-D", pt["A08-D"])], src_master),
        make_pano_view("Pano_A08_R", "A08-R · 上地站南侧向北仰拍上地站站房全景与后方G7京新高速白色H形独塔斜拉桥", pt["A08-R"], [("Pano_A08_F", "北侧东南回望 · A08-F", pt["A08-F"])], src_master),
        make_pano_view("Ref_A08_D", "A08-D · G7京新高速跨清河/铁路白色独塔双索面斜拉桥主塔与拉索扇面长焦特写", pt["A08-D"], [("Pano_A08_F", "同站广角 · A08-F", pt["A08-F"])], src_master),
    ]

    parcels = [
        {
            "id": "shangdi-bev",
            "name": "3D 鸟瞰总览 (BEV)",
            "subtitle": "上地信息产业基地—清河高铁站—13号线上地站 2.3×3.2km 全域统一三维布局核验",
            "group": "bev",
            "bounds_xy_m": [-14200.0, 12900.0, -11900.0, 16100.0],
            "views": bev_views,
        },
        {
            "id": "shangdi-info",
            "name": "信息路南 · 实创大厦",
            "subtitle": "实创大厦主塔与裙房 · 上地三街/四街路口 · 信息路科创南门户 + 盲测HO1 (H01-SJ-R)",
            "group": "core",
            "bounds_xy_m": [-14000.0, 13000.0, -12900.0, 14100.0],
            "views": info_views,
        },
        {
            "id": "shangdi-five",
            "name": "上地五街 · 高立二千研发园",
            "subtitle": "上地五街/四街/六街多层研发院落 · 高立二千科技园 · 创业路交叉口林荫街区",
            "group": "core",
            "bounds_xy_m": [-14000.0, 14050.0, -12900.0, 15000.0],
            "views": five_views,
        },
        {
            "id": "shangdi-ten",
            "name": "上地十街 · 辉煌国际广场",
            "subtitle": "辉煌国际广场四塔商务综合体 · 上地十街宽幅主干道 · 上地九街北门户",
            "group": "core",
            "bounds_xy_m": [-14150.0, 15000.0, -13000.0, 16050.0],
            "views": ten_views,
        },
        {
            "id": "shangdi-hub",
            "name": "清河高铁站 · 西广场枢纽",
            "subtitle": "京张高铁清河站飞翼金棕曲顶与八柱玻璃大厅 · 公交枢纽 · 高架落客匝道 + 盲测HO2 (H06-SN-R)",
            "group": "core",
            "bounds_xy_m": [-13000.0, 14050.0, -12000.0, 15000.0],
            "views": hub_views,
        },
        {
            "id": "shangdi",
            "name": "13号线上地站 · G7斜拉桥",
            "subtitle": "地铁13号线上地站深灰钢构弧顶站房 · G7京新高速白色独塔斜拉桥 · 上地东路",
            "group": "core",
            "bounds_xy_m": [-13000.0, 13000.0, -11900.0, 14050.0],
            "views": sd_east_views,
        },
    ]

    total_views = sum(len(p["views"]) for p in parcels)
    spec_out = {
        "project": "BeijingShangdi",
        "uproject": str(REPO_ROOT / "ue" / "BeijingShangdi" / "BeijingShangdi.uproject"),
        "ue_map": "/Game/CityGen/Maps/Beijing_Shangdi_Main",
        "origin_enu_m": origin_enu,
        "origin_wgs84": [39.9105, 116.4565],
        "total_parcels": len(parcels),
        "total_views": total_views,
        "parcels": parcels,
        "ext_meshes": {},
    }
    out_p = OUT_ROOT / "cameras.json"
    out_p.write_text(json.dumps(spec_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[SHANGDI CAMERAS READY] {len(parcels)} groups, {total_views} views -> {out_p}")
    for p in parcels:
        print(f"  - {p['id']:16s} ({p['group']:5s}): {len(p['views']):2d} views")


if __name__ == "__main__":
    main()
