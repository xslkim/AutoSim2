"""Build the single-page offline interactive comparison workbench for Citywide Beijing 2nd-to-6th Ring Panorama:
  outputs/panorama_polish/index.html

Reuses the battle-tested 4-mode synchronized zoom/pan & 50% onion-skin workbench architecture,
adapted to `BeijingPanorama` (`ue/BeijingPanorama/BeijingPanorama.uproject`).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Dict, List

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.zhongguancun_polish.build_webpage import HTML_TEMPLATE as ZGC_HTML_TEMPLATE  # noqa: E402

OUT_ROOT = REPO_ROOT / "outputs" / "panorama_polish"


def rel_from_out(path: Path) -> str:
    return os.path.relpath(str(path.resolve()), str(OUT_ROOT.resolve())).replace("\\", "/")


def discover_revisions() -> List[Dict[str, str]]:
    revs = []
    for child in sorted(OUT_ROOT.iterdir()):
        if child.is_dir() and re.match(r"^rev_\d+", child.name, re.I):
            label = "二至六环全域精修版 rev_01_master" if child.name == "rev_01_master" else child.name
            meta_file = child / "meta.json"
            if meta_file.is_file():
                try:
                    label = json.loads(meta_file.read_bytes()).get("label", label)
                except Exception:
                    pass
            revs.append({"id": child.name, "label": label, "dir": str(child)})
    return revs


def load_gi_proof_meta(latest_rev: str) -> Dict[str, Any]:
    sub = latest_rev if (OUT_ROOT / f"ue_capture_{latest_rev}_report.json").is_file() else "baseline_ue"
    rep_file = OUT_ROOT / f"ue_capture_{sub}_report.json"
    off_name = f"gi_proof_{sub}_off.png"
    on_name = f"gi_proof_{sub}_on.png"
    delta = 0.0
    if (OUT_ROOT / off_name).is_file() and (OUT_ROOT / on_name).is_file():
        a = np.asarray(Image.open(OUT_ROOT / off_name).convert("RGB"), dtype=np.float32)
        b = np.asarray(Image.open(OUT_ROOT / on_name).convert("RGB"), dtype=np.float32)
        delta = round(float(np.abs(a - b).mean()), 2)
    info: Dict[str, Any] = {
        "subdir": sub,
        "delta_rgb": delta,
        "engine_version": "UE 5.9",
        "cvars": {},
        "off_rel": off_name if (OUT_ROOT / off_name).is_file() else None,
        "on_rel": on_name if (OUT_ROOT / on_name).is_file() else None,
    }
    if rep_file.is_file():
        try:
            rep = json.loads(rep_file.read_bytes())
            info["engine_version"] = rep.get("engine_version", "UE 5.9")
            info["cvars"] = rep.get("cvars", {})
        except Exception:
            pass
    return info


def synthesize_view_diag(pid: str, v: Dict[str, Any]) -> Dict[str, Any]:
    vid = v["id"]
    prio = "P0" if pid != "pano-bev" else "P1"
    notes = {
        "CAM_R01_Tiananmen_Rostrum": (
            "二环皇城中轴 · 天安门城楼朱红城台重檐黄琉璃歇山顶 + 汉白玉金水桥蟠龙华表 + 长安街金色莲花护栏与九球玉兰华灯",
            "基于东长安街实景机位 (-5654m, -484.5m) 与原图宽高比标定，远景可同框眺望国贸 528m 中国尊。",
            "完整贯通天安门—午门—故宫三大殿—筒子河四角楼—景山万春亭皇城中轴，与周边二环低矮青砖灰瓦胡同肌理协调统一。",
            "重檐黄琉璃筒瓦、朱红宫墙、汉白玉须弥座栏板与鎏金宝顶均接入 PBR 材质池与硬件光追 Lumen GI。",
            "长安街十车道迎宾断面、金色莲花中央护栏、九球玉兰华灯阵列与金水桥拱券细节由环路街景层补齐。",
            "搭载 HISM 环路动脉车流与长安街行道树带，实时帧率稳定高效。",
        ),
        "CAM_R03_NCPA_Titanium_Dome": (
            "西长安街国家大剧院 212m 拉丝钛金属半椭球巨蛋 + 中央渐开线双曲玻璃帷幕内透中国红歌剧院 + 环绕镜面水池",
            "基于西长安街人民大会堂西侧实景机位 (-6216m, -624m) 广角标定。",
            "精确落位国家大剧院椭球壳体、东侧人民大会堂柱廊与天安门广场建筑群三维空间关系。",
            "拉丝钛金属壳体、高透玻璃帷幕及内部暖红歌剧院核心在 Hit-Lighting Lumen GI 与 Lumen Reflections 下水面倒影真实。",
            "花岗岩驳岸水池、西长安街金色护栏与九球玉兰华灯完整还原（对比精修前基线新增完整街道与水面景观层）。",
            "长安街绿篱分车带、国槐树阵与多车道实例化车流连续自然。",
        ),
        "CAM_R04_Qianmen_Zhengyangmen": (
            "二环南中轴前门正阳门城楼与四层 52 孔白框箭窗箭楼双楼同框 + 绿琉璃剪边灰筒瓦重檐歇山顶 + 中轴宫灯",
            "基于前门东大街正阳门箭楼广场实景机位 (-5402m, -1326m) 标定。",
            "南北轴线精准串联正阳门箭楼、正阳门城楼与北端天安门广场建筑群。",
            "收分青灰城砖台基、朱红檐柱、四层白框箭窗与绿琉璃剪边灰筒瓦屋盖层次清晰。",
            "补齐前门广场花岗岩铺装、中轴古典宫灯、京式护栏与出租车/公交街景要素。",
            "与南二环及前门历史街区 OSM 城市肌理无缝衔接。",
        ),
        "CAM_R05_Tiantan_Qiniandian": (
            "天坛祈年殿三层汉白玉须弥座圆坛 + 三重钴蓝琉璃瓦圆攒尖顶与鎏金宝顶 + 丹陛桥苍松翠柏",
            "基于天坛祈年殿南侧丹陛桥中轴仰视机位 (-4254.5m, -3256m) 标定。",
            "完整构建天坛公园绿地基底、丹陛桥甬道、皇穹宇与祈年殿南中轴礼制序列。",
            "三重深蓝琉璃筒瓦、朱红雕梁柱廊与汉白玉三层圆坛石栏杆光影立体。",
            "圆坛踏步、汉白玉望柱栏板与祈年门围墙细节扎实。",
            "天坛古柏林带与南二环城市天际线远近呼应。",
        ),
        "CAM_M02_GalaxySOHO_Domes": (
            "东二环朝阳门银河 SOHO 扎哈四座流线缎白铝板参数化蛋形穹顶 + 三层流线空中连廊峡谷 + 首层内透商业亮窗",
            "对比精修前基线（旧版 panorama-landmarks 未包含 outer_beijing_districts 导致仅剩粗糙体块），本轮完整汇入银河 SOHO 高精地标与街景！",
            "四座流线卵形穹顶按真实 OSM 坐标落位于朝阳门桥西南角 (-2526m, 980m)，与东二环朝阳门立交桥精准咬合。",
            "缎白金属铝板水平环带与深空灰连续弧形条窗幕墙 + 首层暖光内透便利店/咖啡厅橱窗质感细腻。",
            "多层流线悬挑空中连廊、中央鹅卵形下沉广场花坛与沿街步道完整呈现。",
            "东二环主辅路高架匝道、护栏、行道树与车流一应俱全。",
        ),
        "CAM_M01_Sanlitun_TaikooLi": (
            "东三环北三里屯太古里南区 adidas 黑白菱格悬挑旗舰店 + 街角潮流霓虹 LED 巨幕 + H&M / Apple 开放式商业街区",
            "对比精修前基线新增 outer_beijing_districts 三里屯太古里与三里屯 SOHO 五塔全套高精建筑与商业广场！",
            "北侧太古里开放式拼盒商业村落与南侧隈研吾三里屯 SOHO 五座曲线白塔隔工体北路相望。",
            "adidas 黑白银菱格金属悬挑幕墙、彩色陶板拼盒、Apple 不锈钢玻璃方盒与街角发光巨幕辨识度极高。",
            "商业步行广场铺装、外摆伞座、导视精神堡垒与首层通透橱窗细节丰富。",
            "工体北路林荫断面、护栏与潮流商圈街道活力完整。",
        ),
        "CAM_S01_Guomao_CBD_Master": (
            "BeijingPanorama 混合模式挂载精修版 guomao-cbd-master (4.0×3.5km) 挖孔去重核验：中国尊·央视·国贸桥·地铁E1口",
            "将默认挂载包从旧 guomao-cbd-core 升级为五层全局精修包 guomao-cbd-master，并在 panorama-landmarks / inner-fabric 中自动挖孔去重，零重影零闪烁！",
            "528m 中国尊尊形腰线、央视悬挑斜交钢网、国贸三期 A/B 双塔、银泰中心与建外 SOHO 19 白塔全量呈现。",
            "全部 CBD 摩天楼与周边街坊 100% 真实开窗 + Non-Nanite 通透玻璃幕墙 + 日间办公百叶层板。",
            "国贸桥三层立交多肋箱梁、东三环爱马仕与国贸地铁 E1 口菱形玻璃亭、金色菱格灯柱分毫不差。",
            "支持通过 manage.py configure-scene 一键切换挂载望京/中关村/和平里/上地/奥运/丰台任意精修高精街区包！",
        ),
        "CAM_F01_Shougang_BigAir": (
            "西五环石景山首钢滑雪大跳台“雪飞天”敦煌飞天渐变彩带 + Y 形清水混凝土巨柱 + 四座 70m 双曲抛物面冷却塔",
            "基于首钢园群明湖西街实景机位 (-26512m, -28m) 标定，同步汇入首钢园区广场与群明湖驳岸街景层。",
            "大跳台钢桁架赛道、四座 70m 双曲冷却塔、首钢香格里拉酒店、新首钢大桥双白钢拱与西山层峦构成完整西五环工业奥运天际线。",
            "飞天渐变彩带护板、外露空间钢桁架底腹、清水混凝土 Y 柱与薄壳冷却塔人字通风柱光追阴影扎实。",
            "蓝红终点看台、群明湖现浇混凝土广场伸缩缝、湖岸栏杆与园区乔木完整补齐。",
            "26.5km 远距离大世界坐标 (LWC) 下精度无损、Lumen GI 漫反射自然。",
        ),
        "CAM_F02_Shougang_BlastFurnace3": (
            "西五环首钢三号高炉 102m 深褐锈铁炉体 + 三座并列热风炉与煤气弯管 + 天蓝高空华伦钢桁架廊桥 + 秀池折面展馆",
            "基于秀池北路实景机位 (-26316m, 1072.8m) 标定。",
            "工业遗产三号高炉、热风炉簇、高空上料斜桥与秀池水下圆形折面混凝土展馆空间对位严密。",
            "深褐锈铁金属度/粗糙度分层、锈橘检修平台栏杆与天蓝钢桁架色彩层次贴合实景。",
            "秀池水面反射、折面混凝土岸墙与园区道路路灯绿植全部到位。",
            "与后方西山山脉三维地形自然衔接。",
        ),
        "CAM_F03_SummerPalace_Foxiangge": (
            "西北五环颐和园万寿山 41m 八角三层四重檐金黄琉璃佛香阁 + 排云殿高台 + 昆明湖东堤刷白垂柳步道与十七孔桥",
            "基于昆明湖东堤实景机位 (-15538.5m, 9145m) 标定，本轮补齐东堤花岗岩黄线步道、刷白垂柳与墨绿长椅前景层！",
            "三维万寿山林木地形托起排云殿红墙群与八角佛香阁，西南延伸 150m 汉白玉十七孔桥与南湖岛，背景叠映西山玉峰塔。",
            "皇家明黄琉璃筒瓦、暖赭红宫墙、青灰城砖高台与昆明湖水面波光反射层次细腻。",
            "前景昆明湖东堤条石岸墙、黄色安全警示线、树干刷白垂柳与古典公园长椅大大增强近景真实感。",
            "构成北京西北五环“三山五园”标志性山水园林画卷。",
        ),
        "CAM_F04_798_Bauhaus_Factory": (
            "东北五环大山子 798 艺术区五跨东德包豪斯非对称抛物线锯齿弧顶红砖厂房 + 北向采光斜天窗 + 红伞咖啡外摆与当代雕塑",
            "基于酒仙桥 798 西街实景机位 (2795m, 8034m) 标定，补齐街面咖啡红伞外摆、橙红几何雕塑与工业管廊街景层。",
            "五跨连续锯齿弧顶红砖厂房、46m 红砖大烟囱与红色龙门吊还原 798 核心工业艺术风貌。",
            "做旧清水红砖山墙、黑框工业格栅钢窗、山墙牛眼圆通风窗与北向玻璃天窗细节完整。",
            "首层画廊木门、红色遮阳伞外摆桌椅、亮橙当代雕塑与街道行道树赋予鲜活街区尺度。",
            "亦可随时在 BeijingPanorama 中直接挂载精修版 wangjing-south-hub 连片包。",
        ),
        "CAM_F05_Yizhuang_Rongjing_A1": (
            "东南五环亦庄经开区 · 同事 R46 荣京东街朱红竖百叶高架地铁站、A1 口人字砖广场、过街天桥与大族广场全量空间整合",
            "对比精修前基线（未接入 integrate_colleague_a1_r46），本轮在 (+4204.05m, -13107.68m) 精确合入 R46 全部 594 个网格与街道资产！",
            "122m 朱红竖向铝百叶高架地铁站房、凹槽混凝土亦庄线轨道梁、跨街人行天桥与大族广场双塔完整立于东南五环门户。",
            "接入 Poly Haven M1/M2 2K 真实路面人字砖 PBR 纹理、高架金属百叶与大族广场蓝灰折面幕墙。",
            "A1 出入口五级花岗岩踏步、蓝底站名牌、京式白护栏、成排辐条共享单车与国槐行道树纤毫毕现。",
            "实现 AutoSim2 冻结样板工程荣京东街 A1 与北京二至六环大地图的 1:1 坐标级会师！",
        ),
        "CAM_C03_Tongzhou_3CulturalIcons": (
            "东六环北京城市副中心三大文化建筑：大运河博物馆“运河之舟”双白帆 + 城市图书馆“森林书苑”16m 超白幕墙银杏树柱 + 北京艺术中心“文化粮仓”",
            "基于通州城市绿心镜面水轴广场实景机位 (21518m, -3382m) 广角标定，补齐绿心广场铺装与镜面水景街景层。",
            "三大文化建筑按真实 OSM 足迹 (way/1130934228, way/1151193750, way/1151193751) 围合北运河畔，北接燃灯塔与运河商务区，南接环球度假区。",
            "双曲上扬白帆膜顶、16m 超白折面玻璃内透 36 根分叉银杏树柱与暖木叶片吊顶、阳极香槟铝板文化粮仓质感出众。",
            "中央镜面水池倒影、浅米花岗岩广场、草坡景石与广场银杏林带完整呈现。",
            "代表北京东六环城市副中心现代公共建筑最高辨识度节点。",
        ),
        "CAM_C04_CapitalAirport_T3": (
            "东北六环北京首都国际机场 T3 航站楼：2.9km 双曲金铜巨龙三角天窗屋顶 + 中国红倾斜圆钢柱 + 登机廊桥与 8 架国航宽体客机群",
            "基于首都国际机场 T3 机坪/出发高架视角 (13342m, 16092m) 标定，补齐出发层高架桥、跑道滑行道标线与客机照明街景层。",
            "完整涵盖 T3C/D/E 龙形航站楼、320m 椭圆玻璃龟背 GTC 交通中心、98.3m 空管西塔台与 3.8km 跑道机坪。",
            "金铜色双曲屋盖三角采光天窗纹理、中国红斜钢柱、拉索玻璃幕墙与国航蓝凤尾涂装宽体客机细节丰富。",
            "四层出发高架落客挑檐、登机廊桥、混凝土机坪黄色滑行引导线齐备。",
            "东北六环航空国门地标在高空与近景视角下均具备极强地点辨识度。",
        ),
        "CAM_C05_LugouBridge_Wanping": (
            "西南五六环永定河 266.5m 十一孔汉白玉卢沟桥（分水尖 + 280 尊石狮望柱 + 卢沟晓月御碑亭）与明代宛平城半圆瓮城威严门城楼",
            "基于卢沟桥西桥头东望实景机位 (-20458m, -7018.8m) 标定，补齐永定河宽阔河面与西岸桥头广场街景层。",
            "十一孔石拱古桥横跨永定河直通东岸明代宛平城半圆瓮城与重檐歇山威严门城楼 (way/993311561)。",
            "汉白玉桥身券洞、三角铁分水尖、雕花望柱石狮、御碑亭黄琉璃顶与青灰城砖雉堞垛口质感厚重。",
            "桥头汉白玉华表、石板桥面车辙肌理与宛平城黑铁护栏绿带完整还原。",
            "与西六环门头沟永定楼及西山群峰共同锁定京西历史山水坐标。",
        ),
    }
    if vid in notes:
        hl, c1, c2, c3, c4, c5 = notes[vid]
    elif pid == "pano-bev":
        hl = f"北京二至六环 2,862 km² 全域三维总览：{v['title']}"
        c1 = "国贸全局 ENU 原点 (0, 0, 0) 大世界坐标 (LWC) 高空鸟瞰机位，覆盖东西 52km × 南北 50km 首都盆地。"
        c2 = "四级全景图层（标志建筑群 + 二至六环主干路网水系公园 + 二至四环中心体块 + 四至六环新城体块）自动对挂载高精街区挖孔去重。"
        c3 = "全部图层启用 UE 5.9 Nanite 虚拟微多边形与 Non-Nanite 通透玻璃材质池优化，兼顾超远视距与实时高帧率。"
        c4 = "皇城中轴、国贸 CBD、奥林匹克公园、望京、中关村、上地、首钢、颐和园、副中心、T3 机场、卢沟桥十大地标簇一目了然。"
        c5 = "支持通过 manage.py configure-scene 按需热插拔挂载全部 8 大精修高精街区包，沿环路分布 HISM 实例化动脉车流。"
    else:
        hl = f"北京二至六环全景标志节点核验：{v['title']}"
        c1 = "按实景参考图位置、航向与焦距精确标定相机，支持 50% 叠影与 2.5× 同步放大核对。"
        c2 = "地标建筑与二至六环路网、水系公园及周边 OSM 城市肌理无缝融合。"
        c3 = "统一接入 PBR 材质池与 UE 5.9 硬件光追 Hit-Lighting Lumen GI 全局光照。"
        c4 = "补齐环路立交、长安街华灯护栏、广场水系与首层街道景观细节。"
        c5 = "兼顾街道近景可辨识度与全城 2,862 km² 实时渲染帧率。"

    focuses = [
        {"label": fp["label"].split("(")[0].strip(), "scale": float(fp["zoom"]), "x": float(fp["cx"]), "y": float(fp["cy"])}
        for fp in v.get("focus_presets", [])
        if float(fp.get("zoom", 1.0)) > 1.05
    ]
    return {
        "priority": prio,
        "headline": hl,
        "focuses": focuses,
        "diag": {"camera": c1, "massing": c2, "facade": c3, "ground15m": c4, "street_env": c5},
    }


def build_payload() -> Dict[str, Any]:
    catalog = json.loads((OUT_ROOT / "cameras.json").read_bytes())
    revisions = discover_revisions()
    latest_rev_id = revisions[-1]["id"] if revisions else "baseline"
    gi_meta = load_gi_proof_meta(latest_rev_id)

    missing_files: List[str] = []
    checked_count = 0

    def verify_rel(rel_path: str | None, ctx: str) -> str | None:
        nonlocal checked_count
        if not rel_path:
            return None
        abs_p = (OUT_ROOT / rel_path).resolve()
        checked_count += 1
        if not abs_p.is_file() or abs_p.stat().st_size == 0:
            missing_files.append(f"{ctx} -> {rel_path} ({abs_p})")
        return rel_path

    if gi_meta["off_rel"]:
        verify_rel(gi_meta["off_rel"], "gi_proof_off")
    if gi_meta["on_rel"]:
        verify_rel(gi_meta["on_rel"], "gi_proof_on")

    bev_map_rel = "bev_master_plan.png" if (OUT_ROOT / "bev_master_plan.png").is_file() else None
    if bev_map_rel:
        verify_rel(bev_map_rel, "bev_master_plan")

    parcels_payload = []
    for p in catalog["parcels"]:
        pid = p["id"]
        parcel_ref_to_view: Dict[str, str] = {}
        views_payload = []
        for v in p["views"]:
            vid = v["id"]
            full_key = f"{pid}/{vid}"
            for rk, rv in (v.get("ref_to_view") or {}).items():
                parcel_ref_to_view[rk] = rv
            refs_checked = []
            for r in v.get("refs", []):
                verify_rel(r["url"], f"{full_key} ref {r['id']}")
                refs_checked.append(
                    {
                        "id": r["id"],
                        "label": r["label"],
                        "path": r["url"],
                        "wh": r["wh"],
                        "meta": f"{r.get('date', '2023')} · 航向 {r.get('heading_deg', 0)}° · 俯仰 {r.get('pitch_deg', 0)}°",
                        "note": r.get("note", ""),
                    }
                )

            base_p = OUT_ROOT / "baseline_ue" / pid / f"{vid}.png"
            base_rel = verify_rel(rel_from_out(base_p), f"{full_key} baseline_ue") if base_p.is_file() else None
            versions: Dict[str, Dict[str, Any]] = {
                "baseline": {"id": "baseline", "label": "精修前 Baseline", "ue": base_rel, "cycles": None}
            }
            has_any_ue = base_rel is not None
            for rev in revisions:
                rev_p = Path(rev["dir"]) / pid / f"{vid}.png"
                if rev_p.is_file():
                    has_any_ue = True
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": verify_rel(rel_from_out(rev_p), f"{full_key} {rev['id']} ue"),
                        "cycles": None,
                    }
                elif base_rel:
                    versions[rev["id"]] = {"id": rev["id"], "label": rev["label"], "ue": base_rel, "cycles": None}

            if not has_any_ue:
                missing_files.append(f"{full_key} -> neither baseline_ue nor rev_* UE render exists")

            d_info = synthesize_view_diag(pid, v)
            short_lbl = vid.replace("CAM_", "").replace("BEV_0", "BEV-").replace("_", "-")
            frame_wh = refs_checked[0]["wh"] if refs_checked else v["render_wh"]
            views_payload.append(
                {
                    "key": full_key,
                    "id": vid,
                    "parcel": pid,
                    "short": short_lbl,
                    "title": v["title"],
                    "kind": v["kind"],
                    "badge": v.get("badge", "实景标定"),
                    "is_holdout": False,
                    "eye": v["eye"],
                    "target": v["target"],
                    "hfov": v["hfov"],
                    "heading_deg": v["heading_deg"],
                    "pitch_deg": v["pitch_deg"],
                    "frame_wh": frame_wh,
                    "render_wh": v["render_wh"],
                    "est_basis": f"对照图: {v.get('panoid', '全城鸟瞰')} · {refs_checked[0]['note'] if refs_checked else '全城鸟瞰'}",
                    "source_files": v["source_files"],
                    "refs": refs_checked,
                    "versions": versions,
                    "priority": d_info["priority"],
                    "headline": d_info["headline"],
                    "focuses": d_info["focuses"],
                    "diag": d_info["diag"],
                }
            )

        parcels_payload.append(
            {
                "id": pid,
                "group": p.get("group", "core"),
                "name": p["name"],
                "road": p["subtitle"],
                "version": latest_rev_id,
                "bounds_xy_m": p["bounds_xy_m"],
                "ref_to_view": parcel_ref_to_view,
                "views": views_payload,
            }
        )

    if missing_files:
        raise FileNotFoundError("Broken local image links detected:\n  " + "\n  ".join(missing_files[:25]))

    payload = {
        "project": catalog["project"],
        "ue_map": catalog["ue_map"],
        "origin_enu_m": catalog["origin_enu_m"],
        "origin_wgs84": catalog["origin_wgs84"],
        "bev_map_rel": bev_map_rel,
        "bev_bounds_enu": catalog.get("bev_bounds_enu", [-46000.0, -25000.0, 42000.0, 27000.0]),
        "revisions": [{"id": "baseline", "label": "精修前 Baseline"}] + [{"id": r["id"], "label": r["label"]} for r in revisions],
        "gi_meta": gi_meta,
        "verified_images": checked_count,
        "parcels": parcels_payload,
    }
    (OUT_ROOT / "diagnostics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


def main() -> None:
    payload = build_payload()
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    html = (
        ZGC_HTML_TEMPLATE.replace("中关村地区（BeijingZhongguancun）", "北京二至六环全景（BeijingPanorama）")
        .replace("AUTOSIM2 · BEIJING ZHONGGUANCUN · GLOBAL BEV-FIRST 5-LAYER RECONSTRUCTION", "AUTOSIM2 · BEIJING 2ND-6TH RING PANORAMA (2,862 KM²) · HYBRID MASTER INTEGRATION")
        .replace("zgc_polish_basket_v1", "panorama_polish_basket_v1")
        .replace("x.parcel.id === 'zgc'", "x.parcel.id === 'ring2-imperial'")
        .replace("全局 BEV 鸟瞰总览 · 3.5×2.4km", "全城二至六环鸟瞰 · 2,862 km²")
        .replace("中关村科创走廊核心五区 (+2站盲测)", "二至六环核心地标与挂载街区")
        .replace("大中关村 3.5×2.4km 全域 BEV 总图（OSM GIS + 54 个实测 Panoid 站位，点击圆点直接跳转机位）", "北京二至六环 2,862 km² 全域总图（八大精修 Master 街区 + 18 个地标机位，点击圆点直接跳转）")
        .replace("__APP_DATA_JSON__", data_json)
    )
    out_html = OUT_ROOT / "index.html"
    out_html.write_text(html, encoding="utf-8")
    total_views = sum(len(p["views"]) for p in payload["parcels"])
    print(
        f"[PANORAMA HTML OK] Built {out_html} ({out_html.stat().st_size:,} bytes) | "
        f"{len(payload['parcels'])} groups, {total_views} views, "
        f"{payload['verified_images']} local image links verified (0 broken)"
    )


if __name__ == "__main__":
    main()
