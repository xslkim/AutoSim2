"""Prepare Unified Greater Guomao (`BeijingGuomao`) Camera Registry (`outputs/guomao_polish/cameras.json`).

Covers:
  1. `guomao-bev`: 8 3D Bird's-Eye View (BEV) planning & skyline audit cameras across Greater Guomao.
  2. `guomao-cbd-core`:
     - All 20 `GM_001` stereo streetviews (`Pano_GM_01_F/R` .. `Pano_GM_10_F/R`) calibrated from exact Baidu `sdata` GPS/INS
     - 8 Four-Direction Expanded & Core CBD streetviews (`Ref_SV03`, `Ref_SV05`, `Ref_SV08`, `Ref_SV09`, `Ref_SV11`, `Ref_SV13`, `Ref_SV14`, `Ref_SV15`)
     - 2 Independent Blind Holdout Validation Views (`Holdout_GM_HO1_S`, `Holdout_GM_HO2_S`, strictly never used to tune geometry!)
  3. All 5 East Chaoyang `BeijingGuomao` Sub-Districts (`guangqu`, `joy-pilot`, `gaobeidian`, `jinchan`, `jinchan-north`)
     with registered `Ref_E11..14` & `Pano_C10/C13/C14` views + `ref_to_view` lockstep mapping.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import sys
from typing import Any, Dict, List, Tuple

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.ue_scene_manager.mesh_exporter import export_section_optimized
from tools.ue_scene_manager.registry import OPTIMIZATION_PROFILES, PROJECT_SPECS, load_parcel_catalog

OUT_ROOT = REPO_ROOT / "outputs" / "guomao_polish"
HTML_DIR = OUT_ROOT
PANOID_JSON = OUT_ROOT / "panoid_truth.json"
CBD_SV_DIR = REPO_ROOT / "refs" / "BJ_CBD" / "streetview"
BJ_SV_DIR = REPO_ROOT / "refs" / "BJ" / "baidu_streetview"


def rel_url(abs_path: Path) -> str:
    rel = os.path.relpath(str(abs_path), str(HTML_DIR))
    return rel.replace("\\", "/")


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
    return [width_px, max(720, min(1800, h))]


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
            "role": "holdout" if rec.get("is_holdout") else "primary",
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
                "role": "reverse" if srec["id"].endswith("-R") else "forward",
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

    return {
        "id": vid,
        "title": title,
        "kind": "holdout" if rec.get("is_holdout") else "calibrated_pano",
        "is_holdout": bool(rec.get("is_holdout", False)),
        "badge": "盲测留验" if rec.get("is_holdout") else "实景标定",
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
            {"label": "天际线与冠部 (2.4×)", "zoom": 2.4, "cx": 0.5, "cy": 0.24},
            {"label": "首层 15m 街景 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.58},
            {"label": "道路护栏与标线 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.72},
        ],
    }


def make_sv_view(
    vid: str,
    title: str,
    sv_id: str,
    sv_file: str,
    eye: List[float],
    target: List[float],
    hfov: float,
    note: str,
    source_files: List[str],
    focus_presets: List[Dict[str, Any]] | None = None,
) -> Dict[str, Any]:
    img_p = CBD_SV_DIR / sv_file
    w, h = Image.open(img_p).size
    dx, dy, dz = target[0] - eye[0], target[1] - eye[1], target[2] - eye[2]
    hdg = round(math.degrees(math.atan2(dx, dy)) % 360.0, 1)
    pit = round(math.degrees(math.atan2(dz, math.hypot(dx, dy))), 1)
    return {
        "id": vid,
        "title": title,
        "kind": "registered",
        "is_holdout": False,
        "badge": "四向街景",
        "eye": [round(float(x), 3) for x in eye],
        "target": [round(float(x), 3) for x in target],
        "hfov": float(hfov),
        "heading_deg": hdg,
        "pitch_deg": pit,
        "render_wh": compute_render_wh([w, h], width_px=1920),
        "baseline_wh": compute_render_wh([w, h], width_px=1280),
        "refs": [
            {
                "id": sv_id,
                "label": f"登记街景 · {sv_id}",
                "role": "primary",
                "url": rel_url(img_p),
                "abs_path": str(img_p),
                "wh": [w, h],
                "date": "2023",
                "heading_deg": hdg,
                "pitch_deg": pit,
                "note": note,
            }
        ],
        "ref_to_view": {sv_id: vid},
        "source_files": source_files,
        "focus_presets": focus_presets
        or [
            {"label": "全图 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
            {"label": "核心建筑立面 (2.4×)", "zoom": 2.4, "cx": 0.5, "cy": 0.34},
            {"label": "首层商业与市政 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.62},
        ],
    }


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pt = json.loads(PANOID_JSON.read_text(encoding="utf-8"))["records"]
    cat = load_parcel_catalog()
    gm_spec = PROJECT_SPECS["BeijingGuomao"]
    origin_enu = list(gm_spec["origin_enu_m"])

    src_core = [
        "tools/guomao_polish/master_builder/landmarks_guomao.py",
        "tools/guomao_polish/master_builder/bridges_and_streetscapes.py",
        "tools/guomao_polish/master_builder/bev_plan.py",
    ]

    # ------------------------------------------------------------------
    # 1. `guomao-bev`: 8 3D BEV Overview & Planning Verification Views
    # ------------------------------------------------------------------
    bev_plan_png = OUT_ROOT / "bev_master_plan.png"
    bev_views_raw = [
        ("BEV_01_Full_Greater_Guomao", "01 大国贸全域三维总览 (4.0×3.5km 核心CBD+通惠河+世贸天阶+万达SKP)", [-1450.0, -1750.0, 1180.0], [180.0, -40.0, 60.0], 74.0),
        ("BEV_02_CBD_Core_And_Overpass", "02 国贸桥三层立交与核心四大超高层簇鸟瞰 (中国尊/央视/国贸三期/银泰)", [-760.0, -820.0, 385.0], [135.0, 65.0, 115.0], 74.0),
        ("BEV_03_ChinaZun_CCTV_CPCenter", "03 光华路新CBD核心区鸟瞰 (中国尊528m外扩裙摆/央视大裤衩/正大双塔/中央公园)", [780.0, -520.0, 360.0], [260.0, 155.0, 115.0], 74.0),
        ("BEV_04_CWTC_Yintai_JianwaiSOHO", "04 国贸商城·银泰中心三塔与建外SOHO东西区18栋白塔群鸟瞰", [-890.0, -980.0, 330.0], [-360.0, -420.0, 55.0], 74.0),
        ("BEV_05_ThePlace_WFC_Jingguang", "05 西北与北向扩展区鸟瞰 (世贸天阶220m天幕/嘉里中心/WFC水晶双塔/京广209m)", [-1180.0, 150.0, 320.0], [-380.0, 680.0, 55.0], 74.0),
        ("BEV_06_Wanda_SKP_TonghuiRiver", "06 东向与南向扩展区鸟瞰 (大北窑东天桥/北京电视台/万达金地/北京SKP/通惠河庆丰公园)", [1580.0, -1120.0, 360.0], [680.0, -480.0, 45.0], 74.0),
        ("BEV_07_JoyCity_Guangqu_Gaobeidian", "07 朝阳东部走廊鸟瞰 (广渠快速百子湾今日美术馆·高碑店古街·朝阳大悦城)", [2920.0, -3020.0, 460.0], [3760.0, -2220.0, 25.0], 74.0),
        ("BEV_08_Jinchan_Fatou_Corridor", "08 东南金蝉西路与垡头欢乐谷走廊鸟瞰 (jinchan + jinchan-north)", [2520.0, -5580.0, 540.0], [3240.0, -4820.0, 25.0], 74.0),
    ]
    bev_views = []
    for vid, vtitle, eye, tgt, hfov in bev_views_raw:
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
                        "label": "OSM GIS + Panoid 全局真值总图",
                        "role": "bev_map",
                        "url": rel_url(bev_plan_png),
                        "abs_path": str(bev_plan_png),
                        "wh": [1920, 1080],
                        "date": "GIS-2026",
                        "heading_deg": 0.0,
                        "pitch_deg": -90.0,
                        "note": "国贸 ENU 坐标系 OSM 真实建筑轮廓、主辅路网与 62 个实测百度街景 panoid 站位总图",
                    }
                ],
                "ref_to_view": {"BEV_GIS_PLAN": vid},
                "source_files": src_core,
                "focus_presets": [
                    {"label": "全景 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
                    {"label": "中心地标簇 (2.3×)", "zoom": 2.3, "cx": 0.5, "cy": 0.45},
                    {"label": "路网与立交节点 (2.5×)", "zoom": 2.5, "cx": 0.48, "cy": 0.64},
                ],
            }
        )

    # ------------------------------------------------------------------
    # 2. `guomao-cbd-core`: 20 GM_001 Stereo Views + 8 SV Four-Direction Views + 2 Blind Holdouts = 30 Views
    # ------------------------------------------------------------------
    gm_pairs = [
        ("01", "国贸商城东立面爱马仕双层幕墙与国贸地铁E1菱形玻璃亭 (东三环西辅路北向)", "国贸商城爱马仕回望国贸地铁E1口与东三环高架箱梁 (南偏西向)"),
        ("02", "建国门外大街国贸桥西进口多肋箱梁、折弯PVC落水管与桥名蓝牌 (东向)", "国贸桥十字中心回望桥底纵横梁格、黄黑防撞墩与执勤岗亭 (西向)"),
        ("03", "东三环西辅路嘉里中心双塔、竖纹混凝土挡土墙与主辅路出口 (北向)", "东三环西辅路光华桥南回望嘉里中心、双井桥龙门指路牌与上桥匝道 (南向)"),
        ("04", "光华路西段仰视央视总部大裤衩非均匀斜交钢网、石材台基与1号院门牌 (东北向)", "光华路中段回望央视东南斜腿、悬挑底圆窗与东三环财富中心天际线 (西北向)"),
        ("05", "光华路中国尊(中信大厦528m)34m外扩双曲编织裙摆与1号门抛物线拱门 (东南向)", "光华路中国尊东北角回望东侧2号门双曲裙摆拱门与北前场树阵 (南向)"),
        ("06", "光华路东段正大中心238m双塔、4层白色竖百叶裙房与综合智慧灯杆 (东南向)", "光华路金和东路口回望中国尊裙摆与央视大裤衩东西对景峡谷 (西向)"),
        ("07", "建国路北望CBD中央公园绿围挡、地铁G口与中国尊/中服圆塔/中国人寿全景 (北偏东向)", "建国路大北窑东回望中央公园天际线簇 (中服大厦/国贸三期/央视/阳光/中国尊) (北偏西向)"),
        ("08", "建国门外大街南辅路北京银泰中心三塔、石材镂空方格灯柱塔与YINTAI.COM红字 (西南向)", "大北窑西公交站回望银泰中心HUAWEI弧顶西裙房、镂空石塔与国贸桥 (东南向)"),
        ("09", "景恒街×恒惠路建外SOHO西区12号楼3层玻璃百叶底商与白窄框塔群 (东向)", "景恒街东口回望建外SOHO西区白塔矩阵、华彬中心玫瑰玻璃与电子警察杆 (西南向)"),
        ("10", "建国路主路大北窑东单跨钢箱梁人行天桥、斜向梯道与北京电视台239m (东向)", "建国路大北窑东天桥东侧回望天桥钢梁、中服圆塔、银泰红灯笼与国贸群塔 (西向)"),
    ]
    cbd_views: List[Dict[str, Any]] = []
    for num, title_f, title_r in gm_pairs:
        kf, kr = f"GM-{num}-F", f"GM-{num}-R"
        vf, vr = f"Pano_GM_{num}_F", f"Pano_GM_{num}_R"
        rf, rr = pt[kf], pt[kr]
        cbd_views.append(make_pano_view(vf, f"GM-{num}-F · {title_f}", rf, [(vr, f"同组反向 · {kr}", rr)], src_core))
        cbd_views.append(make_pano_view(vr, f"GM-{num}-R · {title_r}", rr, [(vf, f"同组正向 · {kf}", rf)], src_core))

    # 10 Four-Direction Expanded & Core CBD Registered Streetviews (`SV03..SV21`)
    sv_specs = [
        ("Ref_SV03_Bridge_Pier", "SV03 · 国贸桥十字桥腹多肋T梁、贴墩PVC排水管与京式白护栏", "SV03", "sv_03_guomao_bridge_intersection_pier.png", [-41.5, -424.0, 1.85], [-108.0, -342.0, 11.5], 82.0, "国贸桥十字路口核心（桥底纵横梁格·贴墩白色PVC落水管·京式白护栏）"),
        ("Ref_SV05_Subway_E1", "SV05 · 东三环国贸地铁E1口深蓝圆顶图腾柱、金色菱格方尖碑与央视中国尊", "SV05", "sv_05_guomao_subway_e1_cwtc_plaza.png", [-153.8, -304.0, 1.95], [58.0, 38.0, 86.0], 84.0, "国贸商城东广场与地铁E1口（圆弧深蓝地铁立柱·菱格玻璃亭·4座金色灯柱）"),
        ("Ref_SV08_SOHO_Arcade", "SV08 · 建外SOHO东区Villa 6白色方格商业内街、绿坪岗亭与2号楼白塔", "SV08", "sv_08_jianwai_soho_commercial_street.png", [-315.5, -671.8, 1.80], [-242.0, -686.0, 24.0], 82.0, "建外SOHO东区商业步行内街（Villa 6纯白窄框方格立面·绿坪Enquiry玻璃亭·东区2号楼）"),
        ("Ref_SV09_ThePlace_SkyScreen", "SV09 · 西北扩展区·世贸天阶220m极光LED巨型天幕与欧式罗马拱窗商街", "SV09", "sv_09_the_place_skyscreen_plaza.png", [-986.0, 514.2, 1.80], [-845.0, 518.5, 16.5], 86.0, "世贸天阶 The Place（220m×28m高空LED天幕·双排银灰钢柱·欧式古典砂岩罗马拱窗）"),
        ("Ref_SV11_Wanda_Jianguo", "SV11 · 东向扩展区·建国路CBD万达广场竖向莱姆石裙房、蓝天巨幕与金地双塔", "SV11", "sv_11_wanda_plaza_cbd_forecourt.png", [634.0, -345.2, 1.80], [765.0, -304.0, 22.0], 84.0, "北京CBD万达广场与新世界百货（米白竖向莱姆石百叶·转角巨幕·金地中心双塔）"),
        ("Ref_SV13_Jingguang_Hujialou", "SV13 · 北向扩展区·209m京广中心深宝蓝扇形弧面塔、呼家楼桥与红砖居民楼", "SV13", "sv_13_hujialou_jingguang_center_subway.png", [-66.5, 772.0, 2.20], [-156.0, 915.0, 66.0], 84.0, "京广中心209m弧面蓝玻塔、呼家楼高架桥与地铁呼家楼D口7层红赭居民楼"),
        ("Ref_SV14_WFC_Crystal", "SV14 · 北向扩展区·环球金融中心WFC双水晶塔与白色斜交三角玻璃悬挑雨棚", "SV14", "sv_14_wfc_crystal_lobby_canopy.png", [-312.0, 704.0, 1.80], [-256.0, 762.0, 28.0], 84.0, "环球金融中心WFC（双128m切角水晶塔·白色斜交钢构三角玻璃雨棚）"),
        ("Ref_SV15_Tonghui_River", "SV15 · 南向扩展区·通惠河34m下沉翡翠河道、汉白玉石雕护栏与庆丰公园垂柳", "SV15", "sv_15_tonghui_river_qingfeng_park_willows.png", [72.0, -892.8, 1.85], [195.0, -842.0, 14.5], 84.0, "通惠河与庆丰公园滨水带（下沉翡翠河面·连续石雕栏板·滨河垂柳与远处CBD天际线）"),
        ("Ref_SV19_Parkview_Green", "SV19 · 西北芳草地·侨福芳草地88m斜交钢网玻璃金字塔与东大桥走廊", "SV19", "sv_19_parkview_green_dongdaqiao_pyramid.png", [-1053.0, 772.0, 2.25], [-1074.0, 892.0, 18.0], 84.0, "侨福芳草地 Parkview Green（白色斜交钢构环保玻璃金字塔罩与东大桥路北向走廊）"),
        ("Ref_SV21_Beijing_SKP", "SV21 · 东向大望桥·北京SKP玫瑰古铜竖肋重奢百货与华贸中心三塔", "SV21", "sv_21_dawanglu_beijing_skp_bronze_facade.png", [1274.5, -338.0, 1.75], [1435.0, -245.0, 34.0], 84.0, "大望桥北京SKP与华贸中心（玫瑰古铜格栅立面·重奢橱窗·华贸三座斜切冠塔楼）"),
    ]
    for v_args in sv_specs:
        cbd_views.append(make_sv_view(*v_args, source_files=src_core))

    # 2 Independent Blind Holdout Views (`GM-HO1-S`, `GM-HO2-S` — NEVER used for parameter tuning!)
    cbd_views.append(
        make_pano_view(
            "Holdout_GM_HO1_S",
            "盲测留验站 HO1 · 光华路东北景园街向西南回望中国尊、正大双塔与央视远景 (独立留验，禁调参)",
            pt["GM-HO1-S"],
            [],
            src_core,
        )
    )
    cbd_views.append(
        make_pano_view(
            "Holdout_GM_HO2_S",
            "盲测留验站 HO2 · 东三环双花园庆丰公园南侧向北远眺东三环跨河桥与国贸群塔南立面 (独立留验，禁调参)",
            pt["GM-HO2-S"],
            [],
            src_core,
        )
    )

    # ------------------------------------------------------------------
    # 3. Outer 5 `BeijingGuomao` Sub-Districts (`guangqu`, `joy-pilot`, `gaobeidian`, `jinchan`, `jinchan-north`)
    # ------------------------------------------------------------------
    def make_registered_parcel_view(job: str, v_raw: Dict[str, Any], ref_id: str, note: str) -> Dict[str, Any]:
        img_p = Path(pt[ref_id]["file_abs"])
        w, h = Image.open(img_p).size
        eye = [round(float(x), 3) for x in v_raw["eye"]]
        tgt = [round(float(x), 3) for x in v_raw["target"]]
        dx, dy, dz = tgt[0] - eye[0], tgt[1] - eye[1], tgt[2] - eye[2]
        hdg = round(math.degrees(math.atan2(dx, dy)) % 360.0, 1)
        pit = round(math.degrees(math.atan2(dz, math.hypot(dx, dy))), 1)
        return {
            "id": v_raw["id"],
            "title": f"{v_raw['id']} · {note}",
            "kind": "registered",
            "is_holdout": False,
            "badge": "登记机位",
            "eye": eye,
            "target": tgt,
            "hfov": float(v_raw.get("hfov", 86.0)),
            "heading_deg": hdg,
            "pitch_deg": pit,
            "render_wh": compute_render_wh([w, h], width_px=1920),
            "baseline_wh": compute_render_wh([w, h], width_px=1280),
            "refs": [
                {
                    "id": ref_id,
                    "label": f"登记街景 · {ref_id}",
                    "role": "primary",
                    "url": rel_url(img_p),
                    "abs_path": str(img_p),
                    "wh": [w, h],
                    "date": "2023",
                    "heading_deg": hdg,
                    "pitch_deg": pit,
                    "note": note,
                }
            ],
            "ref_to_view": {ref_id: v_raw["id"]},
            "source_files": [f"districts/beijing/{job}/build.py"],
            "focus_presets": [
                {"label": "全图 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
                {"label": "主体建筑与高架 (2.4×)", "zoom": 2.4, "cx": 0.5, "cy": 0.36},
                {"label": "首层街道与护栏 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.66},
            ],
        }

    # guangqu (4 views)
    gq_vj = {v["id"]: v for v in json.loads(cat["guangqu"]["views_json"].read_bytes())}
    guangqu_views = [
        make_registered_parcel_view("guangqu", gq_vj["Ref_E13_axis"], "E13_axis", "广渠快速路高架箱梁走廊与桥下辅路"),
        make_registered_parcel_view("guangqu", gq_vj["Ref_E13_facade"], "E13_facade", "百子湾苹果社区与今日美术馆现代艺术立面"),
        make_registered_parcel_view("guangqu", gq_vj["Main"], "E13_axis", "广渠路主视角驾驶走廊"),
        make_registered_parcel_view("guangqu", gq_vj["Baiziwan_Offset"], "E13_facade", "百子湾街侧移复核视角"),
    ]

    # joy-pilot (6 panoid-calibrated views: E11_facade, E11_axis, C10-DY-F/R, C10-QN-F, C10-DM-F)
    src_joy = ["districts/beijing/joy-pilot/build.py"]
    joy_views = [
        make_pano_view("Pano_E11_facade", "E11_facade · 朝阳北路×青年路朝阳大悦城玻璃幕墙巨型商业综合体", pt["E11_facade"], [("Pano_E11_axis", "同站东望 · E11_axis", pt["E11_axis"])], src_joy),
        make_pano_view("Pano_E11_axis", "E11_axis · 朝阳北路东向林荫主干道与6号线青年路站走廊", pt["E11_axis"], [("Pano_E11_facade", "同站北望 · E11_facade", pt["E11_facade"])], src_joy),
        make_pano_view("Pano_C10_DY_F", "C10-DY-F · 朝阳大悦城西南远端向东北仰视大悦城主立面", pt["C10-DY-F"], [("Pano_C10_DY_R", "对向回望 · C10-DY-R", pt["C10-DY-R"])], src_joy),
        make_pano_view("Pano_C10_DY_R", "C10-DY-R · 朝阳大悦城东南侧向西北回望商业裙房与路口", pt["C10-DY-R"], [("Pano_C10_DY_F", "对向正看 · C10-DY-F", pt["C10-DY-F"])], src_joy),
        make_pano_view("Pano_C10_QN_F", "C10-QN-F · 青年路路口近景正看朝阳大悦城西南转角入口", pt["C10-QN-F"], [("Pano_C10_DM_F", "东移正门 · C10-DM-F", pt["C10-DM-F"])], src_joy),
        make_pano_view("Pano_C10_DM_F", "C10-DM-F · 朝阳北路大悦城南侧正门广场与地铁出入口", pt["C10-DM-F"], [("Pano_C10_QN_F", "西移转角 · C10-QN-F", pt["C10-QN-F"])], src_joy),
    ]

    # gaobeidian (4 views)
    gb_vj = {v["id"]: v for v in json.loads(cat["gaobeidian"]["views_json"].read_bytes())}
    gaobeidian_views = [
        make_registered_parcel_view("gaobeidian", gb_vj["Ref_E12_axis"], "E12_axis", "高碑店通惠河古运河跨河桥与滨水绿廊"),
        make_registered_parcel_view("gaobeidian", gb_vj["Ref_E12_facade"], "E12_facade", "高碑店古典家具街中式彩绘牌楼与灰砖仿古商业"),
        make_registered_parcel_view("gaobeidian", gb_vj["Main"], "E12_axis", "高碑店北路主线驾驶视角"),
        make_registered_parcel_view("gaobeidian", gb_vj["Archway_Offset"], "E12_facade", "高碑店仿古牌楼侧移复核视角"),
    ]

    # jinchan (6 panoid-calibrated views)
    src_jc = ["districts/beijing/jinchan/build.py"]
    jinchan_views = [
        make_pano_view("Pano_E14_axis", "E14_axis · 金蝉西路北向欢乐谷林荫大道与垡头街区走廊", pt["E14_axis"], [("Pano_E14_facade", "邻站西望 · E14_facade", pt["E14_facade"])], src_jc),
        make_pano_view("Pano_E14_facade", "E14_facade · 金蝉西路西侧北京欢乐谷主题商业与社区门廊", pt["E14_facade"], [("Pano_E14_axis", "邻站北望 · E14_axis", pt["E14_axis"])], src_jc),
        make_pano_view("Pano_C13_JN_F", "C13-JN-F · 金蝉西路中段南向社区底商与行道树走廊", pt["C13-JN-F"], [("Pano_C13_JN_R", "同段回望 · C13-JN-R", pt["C13-JN-R"])], src_jc),
        make_pano_view("Pano_C13_JN_R", "C13-JN-R · 金蝉西路南段向北回望十字路口与高层住宅", pt["C13-JN-R"], [("Pano_C13_JN_F", "同段南望 · C13-JN-F", pt["C13-JN-F"])], src_jc),
        make_pano_view("Pano_C13_ZK_F", "C13-ZK-F · 金蝉西路南口北向主路断面与非机动车道护栏", pt["C13-ZK-F"], [("Pano_C13_CK_F", "东支路西望 · C13-CK-F", pt["C13-CK-F"])], src_jc),
        make_pano_view("Pano_C13_CK_F", "C13-CK-F · 紫南家园支路西望金蝉西路交叉口", pt["C13-CK-F"], [("Pano_C13_ZK_F", "主路北望 · C13-ZK-F", pt["C13-ZK-F"])], src_jc),
    ]

    # jinchan-north (6 panoid-calibrated views)
    src_jcn = ["districts/beijing/jinchan-north/build.py"]
    jinchan_north_views = [
        make_pano_view("Pano_C14_JB_F", "C14-JB-F · 金蝉西路北段北向高层住宅底商与机非隔离护栏", pt["C14-JB-F"], [("Pano_C14_JB_R", "同段南望 · C14-JB-R", pt["C14-JB-R"])], src_jcn),
        make_pano_view("Pano_C14_JB_R", "C14-JB-R · 金蝉西路北段向南回望欢乐谷北街区", pt["C14-JB-R"], [("Pano_C14_JB_F", "同段北望 · C14-JB-F", pt["C14-JB-F"])], src_jcn),
        make_pano_view("Pano_C14_HF_F", "C14-HF-F · 金蝉北段华瀚福园东侧北向林荫道", pt["C14-HF-F"], [("Pano_C14_FL_F", "北移正看 · C14-FL-F", pt["C14-FL-F"])], src_jcn),
        make_pano_view("Pano_C14_FL_F", "C14-FL-F · 金蝉西路富力又一城商业段北向街景", pt["C14-FL-F"], [("Pano_C14_DT_F", "地铁口段 · C14-DT-F", pt["C14-DT-F"])], src_jcn),
        make_pano_view("Pano_C14_DT_F", "C14-DT-F · 7号线百子湾/化工路南延段地铁站口与路口", pt["C14-DT-F"], [("Pano_C14_BD_F", "北端回望 · C14-BD-F", pt["C14-BD-F"])], src_jcn),
        make_pano_view("Pano_C14_BD_F", "C14-BD-F · 金蝉北端百子湾东段南向轴线街景", pt["C14-BD-F"], [("Pano_C14_DT_F", "地铁口段 · C14-DT-F", pt["C14-DT-F"])], src_jcn),
    ]

    # Export transient OBJ manifests for the 3 outer parcels not active in pre-polish BeijingGuomao.yaml (for baseline_ue only)
    ext_meshes: Dict[str, List[Dict[str, Any]]] = {}
    opt = OPTIMIZATION_PROFILES["quality"]
    cache_dir = OUT_ROOT / "_baseline_ext_obj_cache"
    for ext_job in ("gaobeidian", "jinchan", "jinchan-north"):
        ent = cat[ext_job]
        b = ent["bounds_xy_m"] or [3000.0, -5000.0, 4000.0, -4000.0]
        loc_orig = [0.5 * (b[0] + b[2]), 0.5 * (b[1] + b[3]), 0.0]
        rows = []
        if ent["core_section"].is_file():
            rows.extend(export_section_optimized(ent["core_section"].parent, cache_dir, f"GMBase_{ext_job}_Core", loc_orig, [], "core", opt))
        if ent["context_section"].is_file():
            rows.extend(export_section_optimized(ent["context_section"].parent, cache_dir, f"GMBase_{ext_job}_Ctx", loc_orig, [], "context", opt))
        ext_meshes[ext_job] = rows

    parcels = [
        {
            "id": "guomao-bev",
            "name": "3D 鸟瞰总览 (BEV)",
            "subtitle": "大国贸全域 4.0×3.5km 核心CBD与东部走廊统一布局核验",
            "group": "bev",
            "bounds_xy_m": [-1650.0, -1850.0, 2350.0, 1650.0],
            "views": bev_views,
        },
        {
            "id": "guomao-cbd-core",
            "name": "国贸 CBD 核心与四向扩展区",
            "subtitle": "中国尊528m · 国贸桥三层立交 · 国贸三期/爱马仕E1口 · 央视 · 银泰 · 建外SOHO · 世贸天阶 · 万达 · WFC · 通惠河 + 2站独立盲测",
            "group": "core",
            "bounds_xy_m": [-1650.0, -1850.0, 2350.0, 1650.0],
            "views": cbd_views,
        },
        {
            "id": "joy-pilot",
            "name": "朝阳北路 · 朝阳大悦城",
            "subtitle": "E11 + C10 多站实测正反街景对标 [4000..5000, 1000..2000]",
            "group": "core_active",
            "bounds_xy_m": [4000.0, 1000.0, 5000.0, 2000.0],
            "views": joy_views,
        },
        {
            "id": "guangqu",
            "name": "广渠快速 · 百子湾今日美术馆",
            "subtitle": "E13 广渠高架走廊与苹果社区艺术街区 [3000..4000, -3000..-2000]",
            "group": "core_active",
            "bounds_xy_m": [3000.0, -3000.0, 4000.0, -2000.0],
            "views": guangqu_views,
        },
        {
            "id": "gaobeidian",
            "name": "高碑店 · 通惠河与古典家具街",
            "subtitle": "E12 通惠河古桥与中式彩绘牌楼商业街 [5000..6000, -2000..-1000]",
            "group": "ext",
            "origin_local": [5500.0, -1500.0, 0.0],
            "bounds_xy_m": [5000.0, -2000.0, 6000.0, -1000.0],
            "views": gaobeidian_views,
        },
        {
            "id": "jinchan",
            "name": "金蝉西路 · 欢乐谷南段",
            "subtitle": "E14 + C13 多站实测街景对标 [3000..4000, -6000..-5000]",
            "group": "ext",
            "origin_local": [3500.0, -5500.0, 0.0],
            "bounds_xy_m": [3000.0, -6000.0, 4000.0, -5000.0],
            "views": jinchan_views,
        },
        {
            "id": "jinchan-north",
            "name": "金蝉西路北段 · 富力又一城",
            "subtitle": "C14 多站实测街景对标 [3000..4000, -5000..-4000]",
            "group": "ext",
            "origin_local": [3500.0, -4500.0, 0.0],
            "bounds_xy_m": [3000.0, -5000.0, 4000.0, -4000.0],
            "views": jinchan_north_views,
        },
    ]

    total_views = sum(len(p["views"]) for p in parcels)
    spec_out = {
        "project": "BeijingGuomao",
        "uproject": str(REPO_ROOT / "ue" / "BeijingGuomao" / "BeijingGuomao.uproject"),
        "ue_map": "/Game/CityGen/Maps/Beijing_Guomao_Main",
        "origin_enu_m": origin_enu,
        "origin_wgs84": [39.9105, 116.4565],
        "total_parcels": len(parcels),
        "total_views": total_views,
        "parcels": parcels,
        "ext_meshes": ext_meshes,
    }
    out_p = OUT_ROOT / "cameras.json"
    out_p.write_text(json.dumps(spec_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[GUOMAO CAMERAS READY] {len(parcels)} groups, {total_views} views -> {out_p}")
    for p in parcels:
        print(f"  - {p['id']:18s} ({p['group']:11s}): {len(p['views']):2d} views")


if __name__ == "__main__":
    main()
