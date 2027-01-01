"""Prepare Unified Greater Hepingli (`BeijingHepingli`) Camera Registry (`outputs/hepingli_polish/cameras.json`).

Covers:
  1. `hepingli-bev`: 6 3D Bird's-Eye View (BEV) planning & skyline audit cameras across Greater Hepingli & Taiyanggong.
  2. `hepingli-core`: 10 `HPL-01..05` stereo `F/R` streetviews + 1 Independent Blind Holdout `Holdout_HPL_HO1_S` = 11 views.
  3. `hepingli-ditan`: 6 `HPL-06..08` stereo `F/R` streetviews + 1 Independent Blind Holdout `Holdout_HPL_HO2_S` = 7 views.
  4. `hepingli-bridge`: 4 `HPL-09..10` stereo `F/R` streetviews = 4 views.
  5. `taiyanggong`: 6 panoid-calibrated views (`TYG_02_axis/facade`, `C09-KD-F/R`, `C09-BY-F`, `C09-HK-R`).
  6. `taiyanggong-north`: 4 panoid-calibrated views (`C09-BY-R`, `C09-HK-F`, `C09-NE-F/R`).
Total = 6 groups, 38 calibrated views.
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
from tools.ue_scene_manager.registry import OPTIMIZATION_PROFILES, PROJECT_SPECS, load_parcel_catalog

OUT_ROOT = REPO_ROOT / "outputs" / "hepingli_polish"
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
            "role": "holdout" if rec.get("is_holdout") else "primary",
            "url": rel_url(Path(rec["file_abs"])),
            "abs_path": rec["file_abs"],
            "wh": wh,
            "date": str(rec.get("date", "2022")),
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
                "date": str(srec.get("date", "2022")),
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
            {"label": "主体建筑与天际线 (2.4×)", "zoom": 2.4, "cx": 0.5, "cy": 0.34},
            {"label": "首层 15m 门头与院墙 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.56},
            {"label": "护栏/涂白树干/标线 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.72},
        ],
    }


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pt = json.loads(PANOID_JSON.read_text(encoding="utf-8"))["records"]
    cat = load_parcel_catalog()
    hpl_spec = PROJECT_SPECS["BeijingHepingli"]
    origin_enu = list(hpl_spec["origin_enu_m"])

    src_master = [
        "tools/hepingli_polish/master_builder/landmarks_hepingli.py",
        "tools/hepingli_polish/master_builder/streets_and_courtyards.py",
        "tools/hepingli_polish/master_builder/bev_plan.py",
    ]

    # 1. 6 3D BEV Overview Views
    bev_plan_png = OUT_ROOT / "bev_master_plan.png"
    bev_raw = [
        ("BEV_01_Full_Hepingli", "01 和平里全域三维总览 (2.2×2.55km 北二环糖果/地坛—和平里西街北街—北三环和平西桥东桥)", [-3020.0, 3980.0, 820.0], [-3850.0, 5350.0, 20.0], 74.0),
        ("BEV_02_Subway_Market_Tianfengli", "02 和平里西街核心走廊鸟瞰 (5号线和平里北街站十字·东单菜市场·青年沟路天丰利MALL·北京商报)", [-3380.0, 4920.0, 265.0], [-3820.0, 5420.0, 18.0], 72.0),
        ("BEV_03_Soviet_Courtyards_Hospital", "03 苏式红砖坡顶大院与和平里医院鸟瞰 (和平里一至七区坡屋顶红砖板楼群·和平里医院北门影壁)", [-3180.0, 4950.0, 240.0], [-3750.0, 5280.0, 16.0], 72.0),
        ("BEV_04_Ditan_Tango_COFCO", "04 地坛东门松柏外园·南口糖果大楼金鼎轩·中粮置地广场双塔鸟瞰", [-3480.0, 4080.0, 275.0], [-4180.0, 4520.0, 22.0], 74.0),
        ("BEV_05_North3rdRing_Bridges", "05 北三环和平西桥—和平东桥高架走廊与桥北蓝星/贵州大厦鸟瞰", [-3150.0, 5950.0, 260.0], [-3680.0, 6360.0, 24.0], 74.0),
        ("BEV_06_Taiyanggong_Extension", "06 东北接边太阳宫凯德MALL与太阳宫北街区鸟瞰 (taiyanggong + taiyanggong-north)", [-1820.0, 6280.0, 360.0], [-1180.0, 6920.0, 25.0], 74.0),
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
                        "label": "OSM GIS + HPL_001 Panoid 真值总图",
                        "role": "bev_map",
                        "url": rel_url(bev_plan_png),
                        "abs_path": str(bev_plan_png),
                        "wh": [1920, 1080],
                        "date": "GIS-2026",
                        "heading_deg": 0.0,
                        "pitch_deg": -90.0,
                        "note": "和平里 ENU 坐标系 OSM 真实建筑轮廓、主辅路网与 32 个实测百度街景 panoid 站位总图",
                    }
                ],
                "ref_to_view": {"BEV_GIS_PLAN": vid},
                "source_files": src_master,
                "focus_presets": [
                    {"label": "全景 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
                    {"label": "中心街区与地标 (2.3×)", "zoom": 2.3, "cx": 0.5, "cy": 0.45},
                    {"label": "道路与院落肌理 (2.5×)", "zoom": 2.5, "cx": 0.48, "cy": 0.64},
                ],
            }
        )

    # 2. `hepingli-core`: HPL-01..05 F/R + Holdout HPL-HO1-S (11 views)
    core_pairs = [
        ("01", "和平里西街×北街十字·5号线A2白色钢玻站亭、中央白护栏收头与红砖阳台楼 (北向)", "和平里北街十字北口回望A2站亭、注意交通安全蓝牌与西南角红檐底商楼 (南偏西向)"),
        ("02", "和平里西街西辅路·东单菜市场4层深炭灰石材商楼、二四层通长带窗与内退红门头 (西北向)", "东单菜市场北巷口顺光回望东北角2-4F蓝灰玻璃幕墙、三层三方窗与石材矮挡墙 (西南向)"),
        ("03", "青年沟路口·北京商报5层灰蓝转角楼(屋顶铁塔)与天丰利深靛蓝棋盘铝板MALL (西北向)", "天丰利东北角回望2-4F巨型白色网格LED屏、首层肯德基挑檐与前场停车场 (西南向)"),
        ("04", "和平里北街·和平里七区南门4层苏式红坡顶红砖板楼、灰石勒脚与黑铁艺院墙 (东北向)", "和平里七区南门东侧回望红砖山墙、4层灰白板楼与1.1m涂白国槐三重街缘 (西北向)"),
        ("05", "和平里北街·北京市和平里医院灰砖绿琉璃瓦影壁、门房道闸与5层17开间白门诊楼 (南偏西向)", "兴化路口东回望和平里医院绿瓦门房、16m前场停车场与主辅路绿化岛白护栏 (东南向)"),
    ]
    core_views = []
    for num, tf, tr in core_pairs:
        kf, kr = f"HPL-{num}-F", f"HPL-{num}-R"
        vf, vr = f"Pano_HPL_{num}_F", f"Pano_HPL_{num}_R"
        core_views.append(make_pano_view(vf, f"{kf} · {tf}", pt[kf], [(vr, f"同组反向 · {kr}", pt[kr])], src_master))
        core_views.append(make_pano_view(vr, f"{kr} · {tr}", pt[kr], [(vf, f"同组正向 · {kf}", pt[kf])], src_master))
    core_views.append(
        make_pano_view(
            "Holdout_HPL_HO1_S",
            "盲测留验站 HO1 · 和平里中街中段向东望和平里西街交口、和平汇石材裙房与14号院6层红砖底商板楼 (独立留验，禁调参)",
            pt["HPL-HO1-S"],
            [],
            src_master,
        )
    )

    # 3. `hepingli-ditan`: HPL-06..08 F/R + Holdout HPL-HO2-S (7 views)
    ditan_pairs = [
        ("06", "和平里西街地坛东门广场·三间四柱红牌楼、6座阻车石墩、50m松柏外园退界与暗红骑行道 (西北向)", "地坛东门北侧回望牌楼北柱础、1.1m涂白国槐、东侧多层高层住宅与中央绿带 (南偏西向)"),
        ("07", "和平里西街南口门户·4层黄琉璃瓦金鼎轩、哑光黑冲孔板糖果TANGO与10层紫黄住宅楼 (西南向)", "北护城河桥北口回望10层紫黄住宅、内退浅灰矮盒、黑色糖果大楼与南口3车道展宽 (北偏西向)"),
        ("08", "安定门外大街·中粮置地广场16层深炭灰密肋竖梃双塔、6m浅灰石材基座与树阵 (东偏北向)", "地坛西门天桥旁回望中粮4层斜切石框玻璃附楼(平安银行)、双塔楼标与公交站亭 (东南向)"),
    ]
    ditan_views = []
    for num, tf, tr in ditan_pairs:
        kf, kr = f"HPL-{num}-F", f"HPL-{num}-R"
        vf, vr = f"Pano_HPL_{num}_F", f"Pano_HPL_{num}_R"
        ditan_views.append(make_pano_view(vf, f"{kf} · {tf}", pt[kf], [(vr, f"同组反向 · {kr}", pt[kr])], src_master))
        ditan_views.append(make_pano_view(vr, f"{kr} · {tr}", pt[kr], [(vf, f"同组正向 · {kf}", pt[kf])], src_master))
    ditan_views.append(
        make_pano_view(
            "Holdout_HPL_HO2_S",
            "盲测留验站 HO2 · 和平里西街东辅路入口北望分道指路牌、地坛东门常态石墩广场与林荫天际线 (独立留验，禁调参)",
            pt["HPL-HO2-S"],
            [],
            src_master,
        )
    )

    # 4. `hepingli-bridge`: HPL-09..10 F/R (4 views)
    bridge_pairs = [
        ("09", "北三环和平西桥南进口·连续箱梁蓝底铭牌、黄黑条纹多柱桥墩与桥北蓝星/贵州大厦 (北向)", "樱花园西街和平西桥北口回望箱梁底腹、桥下彩绘围墙与桥南4栋点式塔楼天际线 (南向)"),
        ("10", "北三环南辅路和平东桥西·无声屏障悬挑翼缘箱梁、桥下白拱顶护栏停车场与暗红骑行道 (东向)", "和平里东街口东回望和平东桥悬挑箱梁排水管、西南角7层灰商楼警务亭与公交场站 (西向)"),
    ]
    bridge_views = []
    for num, tf, tr in bridge_pairs:
        kf, kr = f"HPL-{num}-F", f"HPL-{num}-R"
        vf, vr = f"Pano_HPL_{num}_F", f"Pano_HPL_{num}_R"
        bridge_views.append(make_pano_view(vf, f"{kf} · {tf}", pt[kf], [(vr, f"同组反向 · {kr}", pt[kr])], src_master))
        bridge_views.append(make_pano_view(vr, f"{kr} · {tr}", pt[kr], [(vf, f"同组正向 · {kf}", pt[kf])], src_master))

    # 5 & 6. Connected Northeast Sub-Districts (`taiyanggong` & `taiyanggong-north`)
    src_tyg = ["districts/beijing/taiyanggong/build.py"]
    tyg_views = [
        make_pano_view("Pano_TYG_02_facade", "TYG_02_facade · 太阳宫中路凯德MALL蓝色镜面玻璃商业综合体", pt["TYG_02_facade"], [("Pano_TYG_02_axis", "同站东北轴向 · TYG_02_axis", pt["TYG_02_axis"])], src_tyg),
        make_pano_view("Pano_TYG_02_axis", "TYG_02_axis · 太阳宫中路现代住区林荫景观大道断面", pt["TYG_02_axis"], [("Pano_TYG_02_facade", "同站正看凯德MALL · TYG_02_facade", pt["TYG_02_facade"])], src_tyg),
        make_pano_view("Pano_C09_KD_F", "C09-KD-F · 太阳宫凯德MALL西南侧东北仰视主立面与地铁口", pt["C09-KD-F"], [("Pano_C09_KD_R", "北移回望 · C09-KD-R", pt["C09-KD-R"])], src_tyg),
        make_pano_view("Pano_C09_KD_R", "C09-KD-R · 太阳宫凯德MALL东北侧向南回望弧形商业裙房", pt["C09-KD-R"], [("Pano_C09_KD_F", "南侧正看 · C09-KD-F", pt["C09-KD-F"])], src_tyg),
        make_pano_view("Pano_C09_BY_F", "C09-BY-F · 太阳宫中路北段向东北看十字路口与高层社区", pt["C09-BY-F"], [("Pano_C09_HK_R", "东侧回望 · C09-HK-R", pt["C09-HK-R"])], src_tyg),
        make_pano_view("Pano_C09_HK_R", "C09-HK-R · 太阳宫东段向西北回望商业街角与住宅塔群", pt["C09-HK-R"], [("Pano_C09_BY_F", "西侧北望 · C09-BY-F", pt["C09-BY-F"])], src_tyg),
    ]
    tygn_views = [
        make_pano_view("Pano_C09_BY_R", "C09-BY-R · 太阳宫北段向西南回望太阳宫中路街景走廊", pt["C09-BY-R"], [("Pano_C09_HK_F", "北侧东南望 · C09-HK-F", pt["C09-HK-F"])], src_tyg),
        make_pano_view("Pano_C09_HK_F", "C09-HK-F · 太阳宫北街路口东南向现代高层住区与护栏断面", pt["C09-HK-F"], [("Pano_C09_BY_R", "南侧西南望 · C09-BY-R", pt["C09-BY-R"])], src_tyg),
        make_pano_view("Pano_C09_NE_F", "C09-NE-F · 太阳宫北端东北向城市主干道与现代公建天际线", pt["C09-NE-F"], [("Pano_C09_NE_R", "同段回望 · C09-NE-R", pt["C09-NE-R"])], src_tyg),
        make_pano_view("Pano_C09_NE_R", "C09-NE-R · 太阳宫北端向西南回望主辅路绿化带与高层群", pt["C09-NE-R"], [("Pano_C09_NE_F", "同段东北望 · C09-NE-F", pt["C09-NE-F"])], src_tyg),
    ]

    # Export transient OBJ manifests for `taiyanggong` & `taiyanggong-north` (unloaded in pre-polish BeijingHepingli.yaml)
    ext_meshes: Dict[str, List[Dict[str, Any]]] = {}
    opt = OPTIMIZATION_PROFILES["quality"]
    cache_dir = OUT_ROOT / "_baseline_ext_obj_cache"
    for ext_job in ("taiyanggong", "taiyanggong-north"):
        ent = cat[ext_job]
        b = ent["bounds_xy_m"] or [-2000.0, 6000.0, -1000.0, 7000.0]
        loc_orig = [0.5 * (b[0] + b[2]), 0.5 * (b[1] + b[3]), 0.0]
        rows = []
        if ent["core_section"].is_file():
            rows.extend(export_section_optimized(ent["core_section"].parent, cache_dir, f"HPLBase_{ext_job}_Core", loc_orig, [], "core", opt))
        if ent["context_section"].is_file():
            rows.extend(export_section_optimized(ent["context_section"].parent, cache_dir, f"HPLBase_{ext_job}_Ctx", loc_orig, [], "context", opt))
        ext_meshes[ext_job] = rows

    parcels = [
        {
            "id": "hepingli-bev",
            "name": "3D 鸟瞰总览 (BEV)",
            "subtitle": "和平里全域 2.2×2.55km 统一规划与东北太阳宫接边核验",
            "group": "bev",
            "bounds_xy_m": [-4800.0, 4050.0, -2600.0, 6600.0],
            "views": bev_views,
        },
        {
            "id": "hepingli-core",
            "name": "和平里核心街区 (西街·北街)",
            "subtitle": "5号线和平里北街站A2口 · 东单菜市场深灰石材楼 · 天丰利深蓝铝板MALL · 苏式红砖坡顶七区 · 和平里医院 + 盲测HO1",
            "group": "core",
            "bounds_xy_m": [-4400.0, 4800.0, -3100.0, 5800.0],
            "views": core_views,
        },
        {
            "id": "hepingli-ditan",
            "name": "地坛东门 · 糖果南口 · 中粮置地",
            "subtitle": "地坛东门广场与50m松柏外园退界 · 金鼎轩/黑盒糖果TANGO/10F住宅三段门户 · 中粮置地16F双塔 + 盲测HO2",
            "group": "core",
            "bounds_xy_m": [-4800.0, 4100.0, -3400.0, 4850.0],
            "views": ditan_views,
        },
        {
            "id": "hepingli-bridge",
            "name": "北三环和平西桥 · 和平东桥",
            "subtitle": "和平西桥连续箱梁与黄黑多柱墩 · 蓝星/贵州大厦北天际线 · 和平东桥无声屏障箱梁与辅路暗红骑行道",
            "group": "core",
            "bounds_xy_m": [-4300.0, 5800.0, -2900.0, 6550.0],
            "views": bridge_views,
        },
        {
            "id": "taiyanggong",
            "name": "太阳宫 · 凯德MALL (东北接边)",
            "subtitle": "TYG_02 + C09 实测正反街景对标 [-2000..-1000, 6000..7000]",
            "group": "ext",
            "origin_local": [-1500.0, 6500.0, 0.0],
            "bounds_xy_m": [-2000.0, 6000.0, -1000.0, 7000.0],
            "views": tyg_views,
        },
        {
            "id": "taiyanggong-north",
            "name": "太阳宫北段走廊 (东北接边)",
            "subtitle": "C09 北段实测正反街景对标 [-2000..-1000, 7000..8000]",
            "group": "ext",
            "origin_local": [-1500.0, 7500.0, 0.0],
            "bounds_xy_m": [-2000.0, 7000.0, -1000.0, 8000.0],
            "views": tygn_views,
        },
    ]

    total_views = sum(len(p["views"]) for p in parcels)
    spec_out = {
        "project": "BeijingHepingli",
        "uproject": str(REPO_ROOT / "ue" / "BeijingHepingli" / "BeijingHepingli.uproject"),
        "ue_map": "/Game/CityGen/Maps/Beijing_Hepingli_Main",
        "origin_enu_m": origin_enu,
        "origin_wgs84": [39.9105, 116.4565],
        "total_parcels": len(parcels),
        "total_views": total_views,
        "parcels": parcels,
        "ext_meshes": ext_meshes,
    }
    out_p = OUT_ROOT / "cameras.json"
    out_p.write_text(json.dumps(spec_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[HEPINGLI CAMERAS READY] {len(parcels)} groups, {total_views} views -> {out_p}")
    for p in parcels:
        print(f"  - {p['id']:18s} ({p['group']:6s}): {len(p['views']):2d} views")


if __name__ == "__main__":
    main()
