"""Prepare Unified Greater Zhongguancun (`BeijingZhongguancun`) Camera Registry (`outputs/zhongguancun_polish/cameras.json`).

Covers:
  1. `zgc-bev`: 6 3D Bird's-Eye View (BEV) planning & skyline audit cameras across Greater Zhongguancun.
  2. Core 5 Unified Tech & University Corridor Parcels (`zgc`, `zgc-n`, `zhichun`, `chengfu`, `wudaokou`):
     - 32 Baidu `panoid`-calibrated registered + stereo `F/R` + detail views, including 2 Independent Blind Holdouts:
       `Holdout_A01_K2` (`zgc`) and `Holdout_A05_WD_R` (`wudaokou`), strictly never used for landmark tuning!
  3. Co-loaded Outer 3 Sub-Districts (`wanliu`, `xueyuan`, `xueqing`):
     - 19 Baidu `panoid`-calibrated registered + stereo `F/R` views.
Total = 9 groups, 57 calibrated views.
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

OUT_ROOT = REPO_ROOT / "outputs" / "zhongguancun_polish"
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
            {"label": "塔楼幕墙与桥梁 (2.4×)", "zoom": 2.4, "cx": 0.5, "cy": 0.34},
            {"label": "首层 15m 商业与门头 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.58},
            {"label": "道路护栏与标线 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.72},
        ],
    }


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    pt = json.loads(PANOID_JSON.read_text(encoding="utf-8"))["records"]
    cat = load_parcel_catalog()
    zgc_spec = PROJECT_SPECS["BeijingZhongguancun"]
    origin_enu = list(zgc_spec["origin_enu_m"])

    src_master = [
        "tools/zhongguancun_polish/master_builder/landmarks_zgc.py",
        "tools/zhongguancun_polish/master_builder/viaducts_and_streets.py",
        "tools/zhongguancun_polish/master_builder/bev_plan.py",
    ]

    # 1. 6 3D BEV Overview Views
    bev_plan_png = OUT_ROOT / "bev_master_plan.png"
    bev_raw = [
        ("BEV_01_Full_Zhongguancun", "01 大中关村科创走廊全域三维总览 (3.6×2.5km 中关村大街—北四环一号桥—知春路—清华科技园—五道口)", [-13350.0, 6650.0, 1080.0], [-11550.0, 8150.0, 35.0], 74.0),
        ("BEV_02_ZGC_Ave_And_Danleng", "02 中关村大街核心段与丹棱街峡谷鸟瞰 (钢箱梁大天桥·鼎好DH3·e世界弧幕·领展购物广场·中钢大厦)", [-12920.0, 7180.0, 290.0], [-12520.0, 7720.0, 28.0], 72.0),
        ("BEV_03_North4thRing_Bridge1", "03 北四环中关村一号桥与理想国际大厦·海龙科贸门户鸟瞰", [-13150.0, 7820.0, 260.0], [-12620.0, 8160.0, 24.0], 72.0),
        ("BEV_04_Zhichun_Line13_Viaduct", "04 知春路走廊与地铁13号线黄色钢箱梁跨线桥·大运村鸟瞰", [-10950.0, 6820.0, 260.0], [-10560.0, 7220.0, 22.0], 72.0),
        ("BEV_05_TusPark_And_Wudaokou", "05 成府路清华科技园启迪四塔簇与五道口13号线高架城铁站·华联购物中心鸟瞰", [-11480.0, 8580.0, 280.0], [-10920.0, 8990.0, 28.0], 74.0),
        ("BEV_06_Wanliu_Xueyuan_Xueqing", "06 外围共载三片区鸟瞰 (万柳华联巴沟枢纽·学院路矿大林大·学清路圣熙8号)", [-9980.0, 9020.0, 380.0], [-9420.0, 9850.0, 24.0], 74.0),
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
                        "note": "中关村 ENU 坐标系 OSM 真实建筑轮廓、主辅路网与 54 个实测百度街景 panoid 站位总图",
                    }
                ],
                "ref_to_view": {"BEV_GIS_PLAN": vid},
                "source_files": src_master,
                "focus_presets": [
                    {"label": "全景 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
                    {"label": "中心科创建筑簇 (2.3×)", "zoom": 2.3, "cx": 0.5, "cy": 0.45},
                    {"label": "跨线桥与路网节点 (2.5×)", "zoom": 2.5, "cx": 0.48, "cy": 0.64},
                ],
            }
        )

    # 2. `zgc` (11 views incl. Blind Holdout `Holdout_A01_K2`)
    zgc_views = [
        make_pano_view("Pano_ZGC_02_axis", "ZGC_02_axis · 中关村大街南向环形钢箱梁人行天桥、海龙科贸与新中关天际线", pt["ZGC_02_axis"], [("Ref_ZGC_detail_01", "同站天桥长焦 · ZGC_detail_01", pt["ZGC_detail_01"])], src_master),
        make_pano_view("Pano_ZGC_02_facade", "ZGC_02_facade · 鼎好电子大厦DH3流线玻璃幕墙与海淀大街路口", pt["ZGC_02_facade"], [("Pano_A01_R", "北侧南望 · A01-R", pt["A01-R"])], src_master),
        make_pano_view("Pano_ZGC_03_axis", "ZGC_03_axis · 丹棱街东向商务峡谷、领展购物广场与新中关连廊", pt["ZGC_03_axis"], [("Pano_ZGC_03_facade", "同站北看领展 · ZGC_03_facade", pt["ZGC_03_facade"])], src_master),
        make_pano_view("Pano_ZGC_03_facade", "ZGC_03_facade · 丹棱街领展购物广场·中关村彩色折板玻璃商业裙房", pt["ZGC_03_facade"], [("Pano_ZGC_03_axis", "同站东望峡谷 · ZGC_03_axis", pt["ZGC_03_axis"])], src_master),
        make_pano_view("Pano_A01_F", "A01-F · 中关村大街海淀大街口南侧向北拍钢箱梁天桥、海龙大厦与一号桥门户", pt["A01-F"], [("Pano_A01_R", "过天桥北侧回望 · A01-R", pt["A01-R"])], src_master),
        make_pano_view("Pano_A01_R", "A01-R · 中关村大街天桥北侧向南回拍环形钢箱梁天桥、中关村e世界与中钢大厦", pt["A01-R"], [("Pano_A01_F", "天桥南侧北望 · A01-F", pt["A01-F"])], src_master),
        make_pano_view("Pano_A01_K1", "A01-K1 · 中关村大街北段近四环向北拍中关村一号桥跨线桥与北四环门户", pt["A01-K1"], [("Holdout_A01_K2", "反向南望盲测 · A01-K2", pt["A01-K2"])], src_master),
        make_pano_view("Pano_A01_DL_F", "A01-DL-F · 丹棱街东段向西北斜拍领展购物广场与互联网金融中心弧形幕墙", pt["A01-DL-F"], [("Pano_A01_DL_R", "丹棱街西端回望 · A01-DL-R", pt["A01-DL-R"])], src_master),
        make_pano_view("Pano_A01_DL_R", "A01-DL-R · 丹棱街西段向东北回拍领展商业入口、人行护栏与新中关大厦", pt["A01-DL-R"], [("Pano_A01_DL_F", "丹棱街东段西望 · A01-DL-F", pt["A01-DL-F"])], src_master),
        make_pano_view("Ref_ZGC_detail_01", "ZGC_detail_01 · 中关村大街钢箱梁天桥桥墩与玻璃栏板长焦特写", pt["ZGC_detail_01"], [("Pano_ZGC_02_axis", "同站广角 · ZGC_02_axis", pt["ZGC_02_axis"])], src_master),
        make_pano_view("Holdout_A01_K2", "盲测留验站 HO1 (A01-K2) · 中关村一号桥南进口向正南纵览中关村大街全走廊天际线 (独立留验，禁调参)", pt["A01-K2"], [], src_master),
    ]

    # 3. `zgc-n` (6 views)
    zgcn_views = [
        make_pano_view("Pano_ZGC_01_axis", "ZGC_01_axis · 北四环西路东向主辅路断面、中关村一号桥与理想国际大厦走廊", pt["ZGC_01_axis"], [("Pano_B01_K1", "西侧同轴东望 · B01-K1", pt["B01-K1"])], src_master),
        make_pano_view("Pano_ZGC_01_facade", "ZGC_01_facade · 北四环理想国际大厦深蓝灰横向条窗幕墙与首层银行旗舰店", pt["ZGC_01_facade"], [("Pano_B01_K2", "东端西南回望 · B01-K2", pt["B01-K2"])], src_master),
        make_pano_view("Pano_B01_F", "B01-F · 北四环西段向西平拍四环主辅路隔音屏、过街天桥与海淀桥天际线", pt["B01-F"], [("Pano_B01_R", "西端东向回望 · B01-R", pt["B01-R"])], src_master),
        make_pano_view("Pano_B01_R", "B01-R · 北四环海淀桥东侧向东南回拍中关村北四环科创写字楼群", pt["B01-R"], [("Pano_B01_F", "东侧西向正看 · B01-F", pt["B01-F"])], src_master),
        make_pano_view("Pano_B01_K1", "B01-K1 · 北四环中段东望理想国际大厦、四环过街天桥与中关村一号桥引桥", pt["B01-K1"], [("Pano_B01_K2", "一号桥口回望 · B01-K2", pt["B01-K2"])], src_master),
        make_pano_view("Pano_B01_K2", "B01-K2 · 北四环中关村一号桥西口向西南斜拍硅谷亮城/海龙北翼与辅路车流", pt["B01-K2"], [("Pano_B01_K1", "西段东向正看 · B01-K1", pt["B01-K1"])], src_master),
    ]

    # 4. `zhichun` (8 views)
    zhichun_views = [
        make_pano_view("Pano_ZGC_04_axis", "ZGC_04_axis · 知春路东向地铁13号线黄色钢箱梁高架跨线桥与知春路站门户", pt["ZGC_04_axis"], [("Ref_ZGC_detail_02", "黄钢梁长焦 · ZGC_detail_02", pt["ZGC_detail_02"])], src_master),
        make_pano_view("Pano_ZGC_04_facade", "ZGC_04_facade · 知春路南侧多层住宅外挂空调机位与首层连续烟火底商", pt["ZGC_04_facade"], [("Ref_ZGC_detail_03", "外墙肌理长焦 · ZGC_detail_03", pt["ZGC_detail_03"])], src_master),
        make_pano_view("Pano_A02_F", "A02-F · 知春路13号线跨线桥东侧向正西回拍黄色钢箱梁、混凝土门式墩与桥西高层", pt["A02-F"], [("Pano_A02_R", "跨线桥西侧东望 · A02-R", pt["A02-R"])], src_master),
        make_pano_view("Pano_A02_R", "A02-R · 知春路13号线跨线桥西侧向正东平拍黄钢箱梁跨路净空与大运村双塔", pt["A02-R"], [("Pano_A02_F", "跨线桥东侧西望 · A02-F", pt["A02-F"])], src_master),
        make_pano_view("Pano_A02_QZ_F", "A02-QZ-F · 知春路中段向南拍6层暖砖居民楼首层餐饮便利底商与机非白护栏", pt["A02-QZ-F"], [("Pano_A02_QZ_R", "西移东南回望 · A02-QZ-R", pt["A02-QZ-R"])], src_master),
        make_pano_view("Pano_A02_QZ_R", "A02-QZ-R · 知春路中段向东南斜拍连续底商招牌带、非机动车道与远景13号线高架", pt["A02-QZ-R"], [("Pano_A02_QZ_F", "东侧正南直视 · A02-QZ-F", pt["A02-QZ-F"])], src_master),
        make_pano_view("Ref_ZGC_detail_02", "ZGC_detail_02 · 知春路地铁13号线黄色钢箱梁腹板与声屏障长焦特写", pt["ZGC_detail_02"], [("Pano_ZGC_04_axis", "同站广角 · ZGC_04_axis", pt["ZGC_04_axis"])], src_master),
        make_pano_view("Ref_ZGC_detail_03", "ZGC_detail_03 · 知春路老旧多层住宅窗框、空调外机与首层门头长焦特写", pt["ZGC_detail_03"], [("Pano_ZGC_04_facade", "同站广角 · ZGC_04_facade", pt["ZGC_04_facade"])], src_master),
    ]

    # 5. `chengfu` (4 views)
    chengfu_views = [
        make_pano_view("Pano_WDK_01_facade", "WDK_01_facade · 成府路清华科技园启迪科技大厦超高层双子/四塔玻璃幕墙簇", pt["WDK_01_facade"], [("Pano_A04_R", "西侧东北仰视 · A04-R", pt["A04-R"])], src_master),
        make_pano_view("Pano_A04_F", "A04-F · 成府路清华科技园南门东侧向西北仰拍启迪科技大厦主塔、连廊与金属挑檐", pt["A04-F"], [("Pano_A04_R", "西移东北回望 · A04-R", pt["A04-R"]), ("Ref_A04_D", "同站入口特写 · A04-D", pt["A04-D"])], src_master),
        make_pano_view("Pano_A04_R", "A04-R · 成府路中关村东路口东侧向东北仰拍清华科技园四塔天际线与首层商业广场", pt["A04-R"], [("Pano_A04_F", "东侧西北回望 · A04-F", pt["A04-F"])], src_master),
        make_pano_view("Ref_A04_D", "A04-D · 清华科技园启迪科技大厦裙房玻璃幕墙与园区入口长焦特写", pt["A04-D"], [("Pano_A04_F", "同站广角 · A04-F", pt["A04-F"])], src_master),
    ]

    # 6. `wudaokou` (6 views incl. Blind Holdout `Holdout_A05_WD_R`)
    wudaokou_views = [
        make_pano_view("Pano_WDK_01_axis", "WDK_01_axis · 成府路五道口13号线高架城铁站跨街桥、蓝底桥牌与北侧华联购物中心", pt["WDK_01_axis"], [("Pano_A05_F", "近桥东望 · A05-F", pt["A05-F"])], src_master),
        make_pano_view("Pano_A05_F", "A05-F · 成府路五道口站西近景向东拍13号线城铁跨线桥箱梁、桥下斑马线与站厅雨篷", pt["A05-F"], [("Pano_A05_R", "西退100m同轴 · A05-R", pt["A05-R"]), ("Ref_A05_D", "同站桥身长焦 · A05-D", pt["A05-D"])], src_master),
        make_pano_view("Pano_A05_R", "A05-R · 成府路西段远景东望五道口华联U-Center商业立面、城铁桥与林荫非机动车道", pt["A05-R"], [("Pano_A05_F", "近桥东望 · A05-F", pt["A05-F"])], src_master),
        make_pano_view("Pano_A05_WD_F", "A05-WD-F · 成府路五道口城铁桥东侧向西回拍13号线高架站房弧形顶棚与桥下商业街角", pt["A05-WD-F"], [("Holdout_A05_WD_R", "东退盲测站 · A05-WD-R", pt["A05-WD-R"])], src_master),
        make_pano_view("Ref_A05_D", "A05-D · 五道口13号线城铁跨街桥箱梁、限高牌与站台弧顶长焦特写", pt["A05-D"], [("Pano_A05_F", "同站广角 · A05-F", pt["A05-F"])], src_master),
        make_pano_view("Holdout_A05_WD_R", "盲测留验站 HO2 (A05-WD-R) · 成府路东口向西远眺五道口13号线城铁站桥与启迪四塔天际线 (独立留验，禁调参)", pt["A05-WD-R"], [], src_master),
    ]

    # 7, 8, 9. Co-loaded Outer 3 Sub-Districts (`wanliu`, `xueyuan`, `xueqing`)
    src_wl = ["districts/beijing/wanliu/build.py"]
    wanliu_views = [
        make_pano_view("Pano_WL_01_facade", "WL_01_facade · 巴沟路北京华联万柳购物中心BHG暖米石材与巨幅灯箱商业立面", pt["WL_01_facade"], [("Pano_WL_01_axis", "同站东望枢纽 · WL_01_axis", pt["WL_01_axis"])], src_wl),
        make_pano_view("Pano_WL_01_axis", "WL_01_axis · 巴沟路东向10号线/西郊线巴沟换乘枢纽与林荫大道", pt["WL_01_axis"], [("Pano_WL_01_facade", "同站南看华联 · WL_01_facade", pt["WL_01_facade"])], src_wl),
        make_pano_view("Pano_A03_F", "A03-F · 巴沟路华联万柳东北侧向西南斜拍商场主入口与退台商业体块", pt["A03-F"], [("Pano_A03_R", "西移东南回望 · A03-R", pt["A03-R"])], src_wl),
        make_pano_view("Pano_A03_R", "A03-R · 巴沟路华联万柳西北侧向东南回拍商场北全立面与非机动车道护栏", pt["A03-R"], [("Pano_A03_F", "东侧西南斜视 · A03-F", pt["A03-F"])], src_wl),
        make_pano_view("Pano_WL_02_axis", "WL_02_axis · 万柳中路北向高品质居住景观大道与中央绿化隔离带", pt["WL_02_axis"], [("Pano_WL_02_facade", "同站东北看万泉新新 · WL_02_facade", pt["WL_02_facade"])], src_wl),
        make_pano_view("Pano_WL_02_facade", "WL_02_facade · 万柳中路万泉新新家园欧式石材围墙与板式住宅群", pt["WL_02_facade"], [("Pano_WL_02_axis", "同站北望主轴 · WL_02_axis", pt["WL_02_axis"])], src_wl),
        make_pano_view("Pano_A03_WL_F", "A03-WL-F · 万柳中路中段向东南拍社区院门、行道树阵与高层住区", pt["A03-WL-F"], [("Pano_A03_WL_R", "南移东北回望 · A03-WL-R", pt["A03-WL-R"])], src_wl),
        make_pano_view("Pano_A03_WL_R", "A03-WL-R · 万柳中路南段向东北回拍连续住区立面与辅路断面", pt["A03-WL-R"], [("Pano_A03_WL_F", "北侧东南斜视 · A03-WL-F", pt["A03-WL-F"])], src_wl),
    ]

    src_xy = ["districts/beijing/xueyuan/build.py"]
    xueyuan_views = [
        make_pano_view("Pano_WDK_02_axis", "WDK_02_axis · 学院路北向高校林荫大道、过街天桥与主辅路绿带断面", pt["WDK_02_axis"], [("Pano_WDK_02_facade", "同站西看矿大 · WDK_02_facade", pt["WDK_02_facade"])], src_xy),
        make_pano_view("Pano_WDK_02_facade", "WDK_02_facade · 学院路中国矿业大学(北京)东门校门广场与教学主楼", pt["WDK_02_facade"], [("Pano_WDK_02_axis", "同站北望主路 · WDK_02_axis", pt["WDK_02_axis"])], src_xy),
        make_pano_view("Pano_A06_F", "A06-F · 学院路矿大东门北侧向西南回拍校门礼仪广场与辅路栏杆", pt["A06-F"], [("Pano_A06_R", "南侧西北仰视 · A06-R", pt["A06-R"])], src_xy),
        make_pano_view("Pano_A06_R", "A06-R · 学院路矿大东门南侧向西北拍矿大东门与过街天桥梯道", pt["A06-R"], [("Pano_A06_F", "北侧西南回望 · A06-F", pt["A06-F"])], src_xy),
        make_pano_view("Pano_WDK_02_bonus", "WDK_02_bonus · 清华东路东向北京林业大学南门段与高校街道风貌", pt["WDK_02_bonus"], [("Pano_A06_QH_F", "东侧西北看林大 · A06-QH-F", pt["A06-QH-F"])], src_xy),
        make_pano_view("Pano_A06_QH_F", "A06-QH-F · 清华东路林大南门东侧向西北仰拍北京林业大学主楼与校门", pt["A06-QH-F"], [("Pano_A06_QH_R", "西侧东北回望 · A06-QH-R", pt["A06-QH-R"])], src_xy),
        make_pano_view("Pano_A06_QH_R", "A06-QH-R · 清华东路林大南门西侧向东北回拍林大教学科研楼与街角", pt["A06-QH-R"], [("Pano_A06_QH_F", "东侧西北仰视 · A06-QH-F", pt["A06-QH-F"])], src_xy),
    ]

    src_xq = ["districts/beijing/xueqing/build.py"]
    xueqing_views = [
        make_pano_view("Pano_QH_01_axis", "QH_01_axis · 学清路北向城市主干道、过街天桥与圣熙8号商业走廊", pt["QH_01_axis"], [("Pano_QH_01_facade", "南段圣熙8号 · QH_01_facade", pt["QH_01_facade"])], src_xq),
        make_pano_view("Pano_QH_01_facade", "QH_01_facade · 学清路圣熙8号购物中心商业裙房与街角广场", pt["QH_01_facade"], [("Pano_A07_F", "东侧西北正看 · A07-F", pt["A07-F"])], src_xq),
        make_pano_view("Pano_A07_F", "A07-F · 学清路圣熙8号东南侧向西北拍商场彩色商业立面与辅路停车带", pt["A07-F"], [("Pano_A07_R", "西移东北回望 · A07-R", pt["A07-R"])], src_xq),
        make_pano_view("Pano_A07_R", "A07-R · 学清路西侧向东北回拍主干道断面与东侧写字楼群", pt["A07-R"], [("Pano_A07_F", "东侧西北斜视 · A07-F", pt["A07-F"])], src_xq),
    ]

    # Export transient OBJ manifests for `wanliu`, `xueyuan`, `xueqing` (unloaded in pre-polish BeijingZhongguancun.yaml)
    ext_meshes: Dict[str, List[Dict[str, Any]]] = {}
    opt = OPTIMIZATION_PROFILES["quality"]
    cache_dir = OUT_ROOT / "_baseline_ext_obj_cache"
    for ext_job in ("wanliu", "xueyuan", "xueqing"):
        ent = cat[ext_job]
        b = ent["bounds_xy_m"] or [-10000.0, 9000.0, -9000.0, 10000.0]
        loc_orig = [0.5 * (b[0] + b[2]), 0.5 * (b[1] + b[3]), 0.0]
        rows = []
        if ent["core_section"].is_file():
            rows.extend(export_section_optimized(ent["core_section"].parent, cache_dir, f"ZGCBase_{ext_job}_Core", loc_orig, [], "core", opt))
        if ent["context_section"].is_file():
            rows.extend(export_section_optimized(ent["context_section"].parent, cache_dir, f"ZGCBase_{ext_job}_Ctx", loc_orig, [], "context", opt))
        ext_meshes[ext_job] = rows

    parcels = [
        {
            "id": "zgc-bev",
            "name": "3D 鸟瞰总览 (BEV)",
            "subtitle": "大中关村科创高校走廊 3.6×2.5km 统一布局与外围三区共载核验",
            "group": "bev",
            "bounds_xy_m": [-13350.0, 6850.0, -9750.0, 9350.0],
            "views": bev_views,
        },
        {
            "id": "zgc",
            "name": "中关村大街 · 丹棱街核心",
            "subtitle": "环形钢箱梁天桥 · 鼎好DH3 · e世界/互联网金融中心弧幕 · 领展购物广场 · 新中关 + 盲测HO1",
            "group": "core",
            "bounds_xy_m": [-13000.0, 7000.0, -12000.0, 8050.0],
            "views": zgc_views,
        },
        {
            "id": "zgc-n",
            "name": "北四环 · 中关村一号桥",
            "subtitle": "中关村一号桥跨线立交 · 理想国际大厦 · 海龙科贸北门户 · 北四环主辅路与过街天桥",
            "group": "core",
            "bounds_xy_m": [-13100.0, 8000.0, -12000.0, 9000.0],
            "views": zgcn_views,
        },
        {
            "id": "zhichun",
            "name": "知春路 · 13号线黄钢梁高架",
            "subtitle": "地铁13号线知春路黄色钢箱梁跨线桥 · 大运村双塔 · 多层住宅空调外机与首层烟火底商",
            "group": "core",
            "bounds_xy_m": [-11100.0, 6950.0, -10000.0, 8000.0],
            "views": zhichun_views,
        },
        {
            "id": "chengfu",
            "name": "成府路 · 清华科技园启迪簇",
            "subtitle": "清华科技园启迪科技大厦超高层玻璃四塔簇 · 空中连廊 · 成府路科创门户",
            "group": "core",
            "bounds_xy_m": [-12000.0, 8000.0, -11000.0, 9150.0],
            "views": chengfu_views,
        },
        {
            "id": "wudaokou",
            "name": "五道口 · 13号线城铁高架站",
            "subtitle": "五道口13号线高架城铁站弧顶站房与跨街桥 · 华联五道口购物中心U-Center + 盲测HO2",
            "group": "core",
            "bounds_xy_m": [-11000.0, 8000.0, -10000.0, 9200.0],
            "views": wudaokou_views,
        },
        {
            "id": "wanliu",
            "name": "万柳 · 华联BHG与巴沟枢纽",
            "subtitle": "巴沟10号线/西郊线枢纽 · 华联万柳购物中心 · 万泉新新家园 [-15000..-14000, 6000..7000]",
            "group": "ext",
            "origin_local": [-14500.0, 6500.0, 0.0],
            "bounds_xy_m": [-15000.0, 6000.0, -14000.0, 7000.0],
            "views": wanliu_views,
        },
        {
            "id": "xueyuan",
            "name": "学院路 · 矿大与北林高校段",
            "subtitle": "中国矿业大学东门 · 清华东路北京林业大学 · 学院路林荫大道 [-10000..-9000, 9000..10000]",
            "group": "ext",
            "origin_local": [-9500.0, 9500.0, 0.0],
            "bounds_xy_m": [-10000.0, 9000.0, -9000.0, 10000.0],
            "views": xueyuan_views,
        },
        {
            "id": "xueqing",
            "name": "学清路 · 圣熙8号商圈",
            "subtitle": "学清路城市主干道与圣熙8号购物中心 [-10000..-9000, 10000..11000]",
            "group": "ext",
            "origin_local": [-9500.0, 10500.0, 0.0],
            "bounds_xy_m": [-10000.0, 10000.0, -9000.0, 11000.0],
            "views": xueqing_views,
        },
    ]

    total_views = sum(len(p["views"]) for p in parcels)
    spec_out = {
        "project": "BeijingZhongguancun",
        "uproject": str(REPO_ROOT / "ue" / "BeijingZhongguancun" / "BeijingZhongguancun.uproject"),
        "ue_map": "/Game/CityGen/Maps/Beijing_Zhongguancun_Main",
        "origin_enu_m": origin_enu,
        "origin_wgs84": [39.9105, 116.4565],
        "total_parcels": len(parcels),
        "total_views": total_views,
        "parcels": parcels,
        "ext_meshes": ext_meshes,
    }
    out_p = OUT_ROOT / "cameras.json"
    out_p.write_text(json.dumps(spec_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[ZHONGGUANCUN CAMERAS READY] {len(parcels)} groups, {total_views} views -> {out_p}")
    for p in parcels:
        print(f"  - {p['id']:18s} ({p['group']:6s}): {len(p['views']):2d} views")


if __name__ == "__main__":
    main()
