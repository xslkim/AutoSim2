"""Prepare Unified South & West Beijing (`BeijingFengtai`) Camera Registry (`outputs/fengtai_polish/cameras.json`).

Covers:
  1. `fengtai-bev`: 6 3D Bird's-Eye View (BEV) planning & skyline audit cameras across `fengtai-abp-master` & `nanyuan-xingong-master`.
  2. Core South Beijing Master Corridors (`fengke`, `fengtai-abp`, `xingong`, `nanyuan-brt`, `nanyuan-north`, `nanyuan-heyi`):
     - 44 Baidu `panoid`-calibrated registered + stereo `F/R` views, including 2 Independent Blind Holdouts:
       `Holdout_F03_ZD_R` (`fengke`) and `Holdout_F01_TL_R` (`nanyuan-brt`), strictly never used for landmark tuning!
  3. Co-loaded West Beijing Sub-Districts (`fushi-brt`, `tiancun`):
     - 10 Baidu `panoid`-calibrated registered + stereo `F/R` views.
Total = 9 groups, 60 calibrated views.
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

OUT_ROOT = REPO_ROOT / "outputs" / "fengtai_polish"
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
            {"label": "总部幕墙与万达格栅 (2.4×)", "zoom": 2.4, "cx": 0.5, "cy": 0.36},
            {"label": "首层 15m 商业与BRT岛站 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.58},
            {"label": "道路电车线与护栏标线 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.72},
        ],
    }


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pt = json.loads(PANOID_JSON.read_text(encoding="utf-8"))["records"]
    cat = load_parcel_catalog()
    ft_spec = EXTRA_DISTRICT_TEMPLATES["BeijingFengtai"]
    origin_enu = list(ft_spec["origin_enu_m"])

    src_master = [
        "tools/fengtai_polish/master_builder/landmarks_fengtai.py",
        "tools/fengtai_polish/master_builder/brt_and_streets.py",
        "tools/fengtai_polish/master_builder/bev_plan.py",
    ]

    bev_plan_png = OUT_ROOT / "bev_master_plan.png"
    bev_raw = [
        ("BEV_01_Fengtai_ABP_Overview", "01 丰台科技园与总部基地全域三维总览 (2.35×1.5km 丰科路诺德/汉威双子群—丰科万达—总部基地独栋矩阵)", [-15650.0, -10320.0, 680.0], [-14480.0, -9520.0, 28.0], 74.0),
        ("BEV_02_Fengke_Twin_Towers", "02 丰科路超高层玻璃幕墙走廊鸟瞰 (诺德中心·汉威国际广场·丰台科技园地铁口·丰科万达广场)", [-14450.0, -9960.0, 260.0], [-14110.0, -9520.0, 32.0], 72.0),
        ("BEV_03_ABP_Headquarters_Grid", "03 丰台总部基地 (ABP) 规整6-9层企业独栋总部矩阵与中心绿轴广场鸟瞰", [-15420.0, -10050.0, 230.0], [-15080.0, -9780.0, 20.0], 72.0),
        ("BEV_04_Xingong_Wanda_Hub", "04 槐房西路新宫站门户与北京槐房万达广场银灰陶板棱面商业巨舰鸟瞰", [-8580.0, -11150.0, 270.0], [-8160.0, -10720.0, 24.0], 72.0),
        ("BEV_05_Nanyuan_BRT_SouthAxis", "05 南中轴南苑路快速公交BRT1封闭蓝色岛式站廊、无轨电车架空线网与和义/大红门走廊鸟瞰", [-5520.0, -10980.0, 320.0], [-5160.0, -10250.0, 22.0], 74.0),
        ("BEV_06_West_Fushi_Tiancun", "06 京西共载双片区鸟瞰 (阜石路BRT4高架快速公交走廊与田村山南路西段住区)", [-18380.0, 1320.0, 290.0], [-17920.0, 1720.0, 24.0], 74.0),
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
                        "label": "OSM GIS + 54 Panoid 真值总图",
                        "role": "bev_map",
                        "url": rel_url(bev_plan_png),
                        "abs_path": str(bev_plan_png),
                        "wh": [1920, 1080],
                        "date": "GIS-2026",
                        "heading_deg": 0.0,
                        "pitch_deg": -90.0,
                        "note": "丰台科技园—新宫—南苑南中轴—阜石路 ENU 坐标系 OSM 真实轮廓与 54 个实测百度街景 panoid 站位总图",
                    }
                ],
                "ref_to_view": {"BEV_GIS_PLAN": vid},
                "source_files": src_master,
                "focus_presets": [
                    {"label": "全景 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
                    {"label": "总部与商业综合体 (2.3×)", "zoom": 2.3, "cx": 0.5, "cy": 0.45},
                    {"label": "BRT岛站与南中轴路网 (2.5×)", "zoom": 2.5, "cx": 0.48, "cy": 0.64},
                ],
            }
        )

    # 1. `fengke` (9 views incl. Blind Holdout `Holdout_F03_ZD_R`)
    fengke_views = [
        make_pano_view("Pano_S18_axis", "S18_axis · 丰科路北向现代摩天总部峡谷、诺德中心/汉威国际双侧玻璃幕墙塔群", pt["S18_axis"], [("Pano_F03_FK_R", "北移南向回望 · F03-FK-R", pt["F03-FK-R"])], src_master),
        make_pano_view("Pano_F03_FK_F", "F03-FK-F · 丰科路南段向正北平拍丰科万达广场、诺德中心写字楼与中央绿带护栏", pt["F03-FK-F"], [("Pano_F03_FK_R", "中段向南回拍 · F03-FK-R", pt["F03-FK-R"])], src_master),
        make_pano_view("Pano_F03_FK_R", "F03-FK-R · 丰科路中段向正南回拍汉威国际广场四区银蓝玻璃方塔与十字路口", pt["F03-FK-R"], [("Pano_F03_FK_F", "南段北向正看 · F03-FK-F", pt["F03-FK-F"])], src_master),
        make_pano_view("Pano_F03_WH_F", "F03-WH-F · 丰科路五圈路口向北仰拍丰台科技园地铁站门户双塔与商业裙房", pt["F03-WH-F"], [("Pano_F03_WH_R", "同口西北斜视 · F03-WH-R", pt["F03-WH-R"])], src_master),
        make_pano_view("Pano_F03_WH_R", "F03-WH-R · 丰科路五圈路口向西北斜拍丰科万达广场流线银灰金属幕墙与主入口", pt["F03-WH-R"], [("Pano_F03_WH_F", "同口偏北纵览 · F03-WH-F", pt["F03-WH-F"])], src_master),
        make_pano_view("Pano_F03_YZ_F", "F03-YZ-F · 丰科路南口向南俯平拍五圈路十字斑马线、汉威国际南区与林荫辅路", pt["F03-YZ-F"], [("Pano_F03_YZ_R", "路口西北仰视 · F03-YZ-R", pt["F03-YZ-R"])], src_master),
        make_pano_view("Pano_F03_YZ_R", "F03-YZ-R · 丰科路五圈路南侧向西北仰拍万达广场巨幅商业LED屏与写字楼冠顶", pt["F03-YZ-R"], [("Pano_F03_YZ_F", "北侧南向平视 · F03-YZ-F", pt["F03-YZ-F"])], src_master),
        make_pano_view("Pano_F03_ZD_F", "F03-ZD-F · 丰科路北段向北仰拍中铁大厦/总部高塔玻璃竖梃幕墙与天际线", pt["F03-ZD-F"], [("Holdout_F03_ZD_R", "北端南望盲测 · F03-ZD-R", pt["F03-ZD-R"])], src_master),
        make_pano_view("Holdout_F03_ZD_R", "盲测留验站 HO1 (F03-ZD-R) · 丰科路北门户向南回望丰台科技园全走廊双侧摩天群 (独立留验，禁调参)", pt["F03-ZD-R"], [], src_master),
    ]

    # 2. `fengtai-abp` (7 views)
    abp_views = [
        make_pano_view("Pano_S18_facade", "S18_facade · 丰台总部基地 (ABP) 规整干挂石材+深灰玻璃独栋企业总部矩阵街景", pt["S18_facade"], [("Pano_F04_AB_R", "近点西北斜拍 · F04-AB-R", pt["F04-AB-R"])], src_master),
        make_pano_view("Pano_F04_AB_F", "F04-AB-F · 总部基地西区向西北拍7-9层现代石材玻璃独栋总部楼群与园区内街", pt["F04-AB-F"], [("Pano_F04_AB_R", "东移同向核验 · F04-AB-R", pt["F04-AB-R"])], src_master),
        make_pano_view("Pano_F04_AB_R", "F04-AB-R · 总部基地中街向西北斜拍双拼企业总部挑檐门头、绿篱基座与路侧停车", pt["F04-AB-R"], [("Pano_F04_AB_F", "西侧西北正看 · F04-AB-F", pt["F04-AB-F"])], src_master),
        make_pano_view("Pano_F04_MG_F", "F04-MG-F · 总部基地东区玛钢路向东南拍对称式总部办公方楼、企业徽标与草坪广场", pt["F04-MG-F"], [("Pano_F04_MG_R", "东移西南回望 · F04-MG-R", pt["F04-MG-R"])], src_master),
        make_pano_view("Pano_F04_MG_R", "F04-MG-R · 总部基地东区向西南回拍连续独栋总部序列与园区林荫步道", pt["F04-MG-R"], [("Pano_F04_MG_F", "西侧东南斜视 · F04-MG-F", pt["F04-MG-F"])], src_master),
        make_pano_view("Pano_F04_QT_F", "F04-QT-F · 总部基地北区向东平拍总部广场中央景观轴、喷泉绿地与东侧高塔", pt["F04-QT-F"], [("Pano_F04_QT_R", "北移东南回望 · F04-QT-R", pt["F04-QT-R"])], src_master),
        make_pano_view("Pano_F04_QT_R", "F04-QT-R · 总部基地北街向东南拍红褐/米白石材总部楼组团与十字街角", pt["F04-QT-R"], [("Pano_F04_QT_F", "南侧东向平视 · F04-QT-F", pt["F04-QT-F"])], src_master),
    ]

    # 3. `xingong` (10 views — Huaifang West Rd & Xingong Wanda Plaza)
    xingong_views = [
        make_pano_view("Pano_S17_axis", "S17_axis · 槐房西路北向宽幅城市主干道、地铁新宫站门户与槐房万达远景", pt["S17_axis"], [("Pano_F05_XL_F", "南侧东北看路口 · F05-XL-F", pt["F05-XL-F"])], src_master),
        make_pano_view("Pano_S17_facade", "S17_facade · 新宫大街南望北京槐房万达广场标志性银灰+暖金菱形折板商业巨舰主立面", pt["S17_facade"], [("Pano_F05_XG_F", "西侧东南斜看 · F05-XG-F", pt["F05-XG-F"])], src_master),
        make_pano_view("Pano_F05_XG_F", "F05-XG-F · 新宫大街西侧向东南拍槐房万达广场1号门弧角巨幕LED、万达标识与前广场", pt["F05-XG-F"], [("Pano_F05_XG_R", "东移西南回望 · F05-XG-R", pt["F05-XG-R"])], src_master),
        make_pano_view("Pano_F05_XG_R", "F05-XG-R · 新宫大街中段向西南回拍槐房万达广场连续商业裙房、金街门头与机非白护栏", pt["F05-XG-R"], [("Pano_F05_XG_F", "西侧东南正看 · F05-XG-F", pt["F05-XG-F"])], src_master),
        make_pano_view("Pano_F05_DM_F", "F05-DM-F · 新宫大街东段向东南拍万达东翼百货立面、SOHO公寓塔楼与行道树", pt["F05-DM-F"], [("Pano_F05_DM_R", "东端西南回望 · F05-DM-R", pt["F05-DM-R"])], src_master),
        make_pano_view("Pano_F05_DM_R", "F05-DM-R · 新宫大街东口向西南回拍槐房万达东立面全貌与路口斑马线", pt["F05-DM-R"], [("Pano_F05_DM_F", "西侧东南正看 · F05-DM-F", pt["F05-DM-F"])], src_master),
        make_pano_view("Pano_F05_XL_F", "F05-XL-F · 槐房西路中段向东北拍新宫地铁换乘口、街角公园绿地与高层住宅群", pt["F05-XL-F"], [("Pano_F05_XL_R", "西侧东向平拍 · F05-XL-R", pt["F05-XL-R"])], src_master),
        make_pano_view("Pano_F05_XL_R", "F05-XL-R · 槐房西路西辅路向东南拍路口信号门架、社区商业与远景万达裙房", pt["F05-XL-R"], [("Pano_F05_XL_F", "东侧东北正看 · F05-XL-F", pt["F05-XL-F"])], src_master),
        make_pano_view("Pano_F05_NK_F", "F05-NK-F · 槐房西路南段向东南拍新宫南区现代高层板楼与路侧绿化隔离带", pt["F05-NK-F"], [("Pano_F05_NK_R", "南移北向回望 · F05-NK-R", pt["F05-NK-R"])], src_master),
        make_pano_view("Pano_F05_NK_R", "F05-NK-R · 槐房西路南口向东北回拍槐房西路主轴、公交港湾与新宫商业天际线", pt["F05-NK-R"], [("Pano_F05_NK_F", "北侧东南正看 · F05-NK-F", pt["F05-NK-F"])], src_master),
    ]

    # 4. `nanyuan-brt` (9 views incl. Blind Holdout `Holdout_F01_TL_R`)
    ny_brt_views = [
        make_pano_view("Pano_S16_axis", "S16_axis · 南中轴南苑路北向BRT1快速公交中央专用道、蓝色封闭岛站与双源无轨电车线网", pt["S16_axis"], [("Pano_F01_BR_R", "北侧南向回望 · F01-BR-R", pt["F01-BR-R"])], src_master),
        make_pano_view("Pano_F01_BR_F", "F01-BR-F · 南苑路和义北站南侧向北拍中央蓝色弧顶BRT岛式站房、过街天桥与红黄专用道", pt["F01-BR-F"], [("Pano_F01_BR_R", "过站向南回拍 · F01-BR-R", pt["F01-BR-R"])], src_master),
        make_pano_view("Pano_F01_BR_R", "F01-BR-R · 南苑路BRT站北侧向南回拍蓝色封闭站台屏蔽门、天桥落梯与两侧街区", pt["F01-BR-R"], [("Pano_F01_BR_F", "南侧北向正看 · F01-BR-F", pt["F01-BR-F"])], src_master),
        make_pano_view("Pano_F01_JM_F", "F01-JM-F · 南苑路久敬庄段向东北拍沿街多层商业办公楼、首层汽配餐饮底商与辅路", pt["F01-JM-F"], [("Pano_F01_JM_R", "北移东南回望 · F01-JM-R", pt["F01-JM-R"])], src_master),
        make_pano_view("Pano_F01_JM_R", "F01-JM-R · 南苑路久敬庄北点向东南回拍东侧连续多层商业界面与国槐林荫带", pt["F01-JM-R"], [("Pano_F01_JM_F", "南侧东北正看 · F01-JM-F", pt["F01-JM-F"])], src_master),
        make_pano_view("Pano_F01_BK_F", "F01-BK-F · 南苑路大红门南桥南侧向东北拍南中轴宽幅路面、跨线天桥与商贸城建筑群", pt["F01-BK-F"], [("Pano_F01_BK_R", "北侧南向回望 · F01-BK-R", pt["F01-BK-R"])], src_master),
        make_pano_view("Pano_F01_BK_R", "F01-BK-R · 南苑路北段向南回拍南中轴笔直BRT走廊、悬臂电车线杆与双侧绿带", pt["F01-BK-R"], [("Pano_F01_BK_F", "南侧东北正看 · F01-BK-F", pt["F01-BK-F"])], src_master),
        make_pano_view("Pano_F01_TL_F", "F01-TL-F · 南苑路跨凉水河/铁路天桥上向东南俯瞰南中轴多车道车流与BRT走廊", pt["F01-TL-F"], [("Holdout_F01_TL_R", "桥面东北盲测 · F01-TL-R", pt["F01-TL-R"])], src_master),
        make_pano_view("Holdout_F01_TL_R", "盲测留验站 HO2 (F01-TL-R) · 南苑路中段向东北俯眺南中轴林荫走廊与商贸楼群 (独立留验，禁调参)", pt["F01-TL-R"], [], src_master),
    ]

    # 5. `nanyuan-north` (6 views — Dahongmen / Muxiyuan North Central Axis Commercial Corridor)
    ny_north_views = [
        make_pano_view("Pano_F06_JJ_F", "F06-JJ-F · 南苑路大红门段向北平拍福成/京温服装商贸大厦石材玻璃幕墙与人行天桥", pt["F06-JJ-F"], [("Pano_F06_JJ_R", "北侧南向回望 · F06-JJ-R", pt["F06-JJ-R"])], src_master),
        make_pano_view("Pano_F06_JJ_R", "F06-JJ-R · 南苑路大红门桥南向南回拍商贸综合体连续立面、BRT站廊与主辅路车流", pt["F06-JJ-R"], [("Pano_F06_JJ_F", "南侧北向正看 · F06-JJ-F", pt["F06-JJ-F"])], src_master),
        make_pano_view("Pano_F06_DK_F", "F06-DK-F · 大红门路口东侧向西拍南苑路十字路口、西侧商业大厦与过街斑马线", pt["F06-DK-F"], [("Pano_F06_DK_R", "西侧东向对看 · F06-DK-R", pt["F06-DK-R"])], src_master),
        make_pano_view("Pano_F06_DK_R", "F06-DK-R · 大红门路口西侧向东拍东侧商贸中心裙房门头与路口信号灯杆", pt["F06-DK-R"], [("Pano_F06_DK_F", "东侧西向对看 · F06-DK-F", pt["F06-DK-F"])], src_master),
        make_pano_view("Pano_F06_BF_F", "F06-BF-F · 南苑路木樨园南段向北远眺南三环木樨园桥引道、BRT北门户与高层公建", pt["F06-BF-F"], [("Pano_F06_BF_R", "北端南向回望 · F06-BF-R", pt["F06-BF-R"])], src_master),
        make_pano_view("Pano_F06_BF_R", "F06-BF-R · 南苑路北口向南回拍南中轴大红门商务商贸走廊与中央BRT专用道", pt["F06-BF-R"], [("Pano_F06_BF_F", "南侧北向正看 · F06-BF-F", pt["F06-BF-F"])], src_master),
    ]

    # 6. `nanyuan-heyi` (3 views — Heyi Residential & Street-Level Retail Frontage)
    ny_heyi_views = [
        make_pano_view("Pano_S16_facade", "S16_facade · 南苑路和义东里6层红白相间板式住宅楼与首层连续便民餐饮超市底商", pt["S16_facade"], [("Pano_F02_HY_F", "南侧东北斜视 · F02-HY-F", pt["F02-HY-F"])], src_master),
        make_pano_view("Pano_F02_HY_F", "F02-HY-F · 南苑路和义段南侧向东北拍和义社区临街商业门头带、机非护栏与国槐", pt["F02-HY-F"], [("Pano_F02_HY_R", "北移东南回拍 · F02-HY-R", pt["F02-HY-R"])], src_master),
        make_pano_view("Pano_F02_HY_R", "F02-HY-R · 南苑路和义北点向东南回拍和义东里多层住宅外挂阳台空调与底商招牌", pt["F02-HY-R"], [("Pano_F02_HY_F", "南侧东北正看 · F02-HY-F", pt["F02-HY-F"])], src_master),
    ]

    # 7 & 8. Co-loaded West Beijing Sub-Districts (`fushi-brt`, `tiancun`)
    src_fs = ["districts/beijing/fushi-brt/build.py"]
    fushi_views = [
        make_pano_view("Pano_W21_axis", "W21_axis · 阜石路东向高架快速路+BRT4高架公交专用桥墩与桥下主辅路走廊", pt["W21_axis"], [("Pano_H04_PT_F", "西侧同轴仰拍 · H04-PT-F", pt["H04-PT-F"])], src_fs),
        make_pano_view("Pano_H04_PT_F", "H04-PT-F · 阜石路杨庄东段向东北仰拍阜石路高架箱梁、高架BRT站包与两侧高层", pt["H04-PT-F"], [("Pano_H04_PT_R", "东移西北回望 · H04-PT-R", pt["H04-PT-R"])], src_fs),
        make_pano_view("Pano_H04_PT_R", "H04-PT-R · 阜石路高架下向西北回拍双柱门式高架墩、桥下调头车道与北侧商住楼", pt["H04-PT-R"], [("Pano_H04_PT_F", "西侧东北正看 · H04-PT-F", pt["H04-PT-F"])], src_fs),
        make_pano_view("Pano_H04_PD_F", "H04-PD-F · 阜石路北辅路向北平拍高架匝道落地段与沿街商业裙房", pt["H04-PD-F"], [("Pano_H04_PD_R", "西侧东北斜视 · H04-PD-R", pt["H04-PD-R"])], src_fs),
        make_pano_view("Pano_H04_PD_R", "H04-PD-R · 阜石路西点向东北拍高架桥腹净空、防撞墩与辅路非机动车道", pt["H04-PD-R"], [("Pano_H04_PD_F", "东侧北向平视 · H04-PD-F", pt["H04-PD-F"])], src_fs),
        make_pano_view("Pano_H04_ND_F", "H04-ND-F · 阜石路南辅路向东南拍高架南侧现代商办楼与辅路公交港湾", pt["H04-ND-F"], [("Pano_H04_ND_R", "东移西南回望 · H04-ND-R", pt["H04-ND-R"])], src_fs),
        make_pano_view("Pano_H04_ND_R", "H04-ND-R · 阜石路南侧向西回拍高架连续箱梁剪影与京西城市走廊", pt["H04-ND-R"], [("Pano_H04_ND_F", "西侧东南正看 · H04-ND-F", pt["H04-ND-F"])], src_fs),
    ]

    src_tc = ["districts/beijing/tiancun/build.py"]
    tiancun_views = [
        make_pano_view("Pano_W21_facade", "W21_facade · 田村路北侧多层/高层居住社区院墙、首层便民底商与林荫慢行道", pt["W21_facade"], [("Pano_H05_YS_F", "南段玉泉西街 · H05-YS-F", pt["H05-YS-F"])], src_tc),
        make_pano_view("Pano_H05_YS_F", "H05-YS-F · 阜石路田村南街口向东南拍西黄村/田村居住组团与街角商业", pt["H05-YS-F"], [("Pano_H05_YS_R", "东移西北回望 · H05-YS-R", pt["H05-YS-R"])], src_tc),
        make_pano_view("Pano_H05_YS_R", "H05-YS-R · 田村南段向西北回拍阜石路南翼高层住宅群与路侧护栏", pt["H05-YS-R"], [("Pano_H05_YS_F", "西侧东南正看 · H05-YS-F", pt["H05-YS-F"])], src_tc),
    ]

    opt = OPTIMIZATION_PROFILES["quality"]
    cache_dir = OUT_ROOT / "_baseline_ext_obj_cache"
    all_rows: List[Dict[str, Any]] = []
    for job in ("fengke", "fengtai-abp", "xingong", "xingong-south", "nanyuan-brt", "nanyuan-north", "nanyuan-heyi", "fushi-brt", "tiancun"):
        ent = cat[job]
        if ent["core_section"].is_file():
            all_rows.extend(export_section_optimized(ent["core_section"].parent, cache_dir, f"FTBase_{job}_Core", origin_enu, [], "core", opt))
        if ent["context_section"].is_file():
            all_rows.extend(export_section_optimized(ent["context_section"].parent, cache_dir, f"FTBase_{job}_Ctx", origin_enu, [], "context", opt))

    parcels = [
        {
            "id": "fengtai-bev",
            "name": "3D 鸟瞰总览 (BEV)",
            "subtitle": "丰台科技园/总部基地—新宫万达—南苑南中轴BRT—京西阜石路全域布局核验",
            "group": "bev",
            "bounds_xy_m": [-16100.0, -11600.0, -4700.0, -8850.0],
            "views": bev_views,
        },
        {
            "id": "fengke",
            "name": "丰科路 · 诺德汉威与万达",
            "subtitle": "丰科路摩天双子塔群(诺德中心/汉威国际) · 丰科万达广场 · 丰台科技园地铁口 + 盲测HO1",
            "group": "core",
            "bounds_xy_m": [-14600.0, -10100.0, -13750.0, -8850.0],
            "views": fengke_views,
        },
        {
            "id": "fengtai-abp",
            "name": "丰台总部基地 (ABP)",
            "subtitle": "丰台总部基地6-9层干挂石材+玻璃企业独栋总部方阵 · 中心景观绿轴广场",
            "group": "core",
            "bounds_xy_m": [-16100.0, -10350.0, -14600.0, -9100.0],
            "views": abp_views,
        },
        {
            "id": "xingong",
            "name": "新宫 · 槐房万达广场枢纽",
            "subtitle": "北京槐房万达广场银灰暖金折板商业综合体 · 地铁新宫站门户 · 槐房西路走廊",
            "group": "core",
            "bounds_xy_m": [-8900.0, -11600.0, -7600.0, -10200.0],
            "views": xingong_views,
        },
        {
            "id": "nanyuan-brt",
            "name": "南苑路 · 南中轴BRT1快速公交",
            "subtitle": "南中轴南苑路中央蓝色封闭BRT1岛式站房 · 无轨电车架空线网 · 过街天桥 + 盲测HO2",
            "group": "core",
            "bounds_xy_m": [-5700.0, -10800.0, -4700.0, -9950.0],
            "views": ny_brt_views,
        },
        {
            "id": "nanyuan-north",
            "name": "大红门 · 木樨园南中轴商贸段",
            "subtitle": "大红门—木樨园服装商贸大厦簇 · 南苑路北段BRT走廊与十字门户",
            "group": "core",
            "bounds_xy_m": [-5700.0, -9950.0, -4700.0, -9100.0],
            "views": ny_north_views,
        },
        {
            "id": "nanyuan-heyi",
            "name": "和义 · 南中轴社区烟火底商",
            "subtitle": "和义东里6层红白板式住宅楼 · 首层连续便民餐饮超市底商与国槐辅路",
            "group": "core",
            "bounds_xy_m": [-5700.0, -11400.0, -4700.0, -10800.0],
            "views": ny_heyi_views,
        },
        {
            "id": "fushi-brt",
            "name": "京西共载 · 阜石路高架BRT4",
            "subtitle": "外围共载：阜石路高架快速路+BRT4高架快速公交桥走廊 [-18500..-17500, 1000..2000]",
            "group": "ext",
            "origin_local": [-18000.0, 1500.0, 0.0],
            "bounds_xy_m": [-18500.0, 1000.0, -17500.0, 2000.0],
            "views": fushi_views,
        },
        {
            "id": "tiancun",
            "name": "京西共载 · 田村路居住街区",
            "subtitle": "外围共载：田村路与阜石路南翼居住社区与便民底商 [-18500..-17500, 1500..2500]",
            "group": "ext",
            "origin_local": [-18000.0, 2000.0, 0.0],
            "bounds_xy_m": [-18500.0, 1500.0, -17500.0, 2500.0],
            "views": tiancun_views,
        },
    ]

    total_views = sum(len(p["views"]) for p in parcels)
    spec_out = {
        "project": "BeijingFengtai",
        "uproject": str(REPO_ROOT / "ue" / "BeijingFengtai" / "BeijingFengtai.uproject"),
        "ue_map": "/Game/CityGen/Maps/Beijing_Fengtai_Main",
        "origin_enu_m": origin_enu,
        "origin_wgs84": [39.9105, 116.4565],
        "total_parcels": len(parcels),
        "total_views": total_views,
        "parcels": parcels,
        "ext_meshes": {"__ALL__": all_rows},
    }
    out_p = OUT_ROOT / "cameras.json"
    out_p.write_text(json.dumps(spec_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[FENGTAI CAMERAS READY] {len(parcels)} groups, {total_views} views ({len(all_rows)} baseline mesh chunks) -> {out_p}")
    for p in parcels:
        print(f"  - {p['id']:16s} ({p['group']:5s}): {len(p['views']):2d} views")


if __name__ == "__main__":
    main()
