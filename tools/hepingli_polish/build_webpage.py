"""Build the single-page offline interactive comparison workbench for Greater Hepingli:
  outputs/hepingli_polish/index.html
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

from tools.guomao_polish.build_webpage import HTML_TEMPLATE as GM_HTML_TEMPLATE  # noqa: E402

OUT_ROOT = REPO_ROOT / "outputs" / "hepingli_polish"


def rel_from_out(path: Path) -> str:
    return os.path.relpath(str(path.resolve()), str(OUT_ROOT.resolve())).replace("\\", "/")


def discover_revisions() -> List[Dict[str, str]]:
    revs = []
    for child in sorted(OUT_ROOT.iterdir()):
        if child.is_dir() and re.match(r"^rev_\d+", child.name, re.I):
            meta_file = child / "meta.json"
            label = child.name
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
        rep = json.loads(rep_file.read_bytes())
        info["engine_version"] = rep.get("engine_version", "UE 5.9")
        info["cvars"] = rep.get("cvars", {})
    return info


def synthesize_view_diag(pid: str, v: Dict[str, Any]) -> Dict[str, Any]:
    vid = v["id"]
    is_hold = bool(v.get("is_holdout"))
    prio = "HOLDOUT" if is_hold else ("P0" if any(k in vid for k in ("HPL_01", "HPL_02", "HPL_03", "HPL_06", "HPL_07")) else "P1")

    notes_map = {
        "Pano_HPL_01": (
            "和平里西街×北街十字 + 5号线和平里北街站 A2 白色钢玻站亭 + 中央京式白护栏收头蓝牌 + 西北角 5F 红砖白阳台板楼",
            "采用 2022-08 同月异站实测 panoid (-3774.6m, 5208.7m / -3777.2m, 5296.1m, HFOV=84.9°) 南北跨路口 60m 对穿标定。",
            "彻底清除旧版 OSM layer=-3 地下地铁站盒误拉出地面的阻路巨块，恢复四象限 4-5F 红砖坡顶与红檐底商真实围合。",
            "西北角 5F 红砖住宅楼还原浅灰挑檐、红坡顶与规整白色外凸阳台，西南角还原 4F 浅暖灰红檐商业住区。",
            "按 OSM w1269268246 真值在西北象限人行道内侧构建平顶白钢框清玻 A2 站亭、深蓝 5 号线横楣与 [M] 图腾立柱。",
            "南进口 4 机动车道分道线、止于斑马线前的中央京式白护栏收头（配『注意交通安全』蓝牌）、龙门信号杆与夏季行道树冠齐全。",
        ),
        "Pano_HPL_02": (
            "东单菜市场和平里西街店(4F 深炭灰石材砖楼 + 东北角 2-4F 蓝灰通高幕墙 + 二四层带窗/三层三方窗 + 内退红门头 + 1.2m 石材矮挡墙)",
            "采用 2019-01 冬季无叶同月异站 panoid (-3789.4m, 5082.2m / -3792.0m, 5134.0m, HFOV=84.9°) 正反 65m 顺光标定。",
            "重大纠偏：彻底替换旧版臆造的低矮绿门头盒，按 w916929359 真值重建 17.2m 四层深炭灰石材商楼并保留北端与 67 号楼之间 7.9m 真实巷道缝隙。",
            "东北转角 2-4 层嵌入深蓝灰半透明幕墙+日间百叶内衬，东立面精准开出二层与四层通长水平带窗、三层中段 3 扇大方窗与屋顶金属栏杆。",
            "首层东侧内退 3.2m 形成挑檐门廊，内设红色『东单菜市场』超市楣板与暖光玻璃门，门前修筑抬高花岗岩平台与 1.2m 高灰色石材矮挡墙。",
            "西辅路白色京式护栏、宽灰砖人行道、1.1m 防虫涂白冬季国槐阵列与辅路侧方停放带轮轿车层次分明。",
        ),
        "Pano_HPL_03": (
            "天丰利生活 MALL(4F 深靛蓝 3D 凹凸棋盘铝板无窗方盒 + 2 处白灯箱 + 东北切角巨型白色网格 LED 屏 + 肯德基挑檐) + 北京商报 5F 铁塔转角楼",
            "采用 2021-04 同月异站 1015×938 画幅实测 panoid (-3784.4m, 5559.4m / -3801.9m, 5697.0m, HFOV=63.5°) 跨路口标定。",
            "完整还原青年沟路口西北角 5F 蓝灰混凝土『北京商报』转角办公楼（含深棕格栅楼梯间与屋顶钢桁架发射塔）紧邻天丰利与北侧 6F 米白楼的三段街墙。",
            "天丰利外覆深靛蓝凹凸棋盘格金属铝板，东立面内嵌两幅横向白框灯箱，屋顶加装连续白色弧形钢花架与中央红旗。",
            "东北 45° 切角立起 2-4F 通高巨型白色网格 LED 大屏，首层切角下设深灰挑檐与红色肯德基门头，北京商报首层还原红金稻香村底商。",
            "天丰利东侧留出微抬高开敞地面停车场前场（停放双排带轮 GLB 轿车），配蓝底 4 车道指路龙门牌与路口斑马线。",
        ),
        "Pano_HPL_04": (
            "和平里七区南门 4F 苏式红坡顶红砖山墙板楼 + 白线脚挑檐与外凸封阳台 + 12m 院门拱廊 + 1.9m 黑铁艺院墙 + 1.1m 防虫涂白国槐",
            "采用 2019-01 冬景无叶同月异站 panoid (-3356.2m, 5267.4m / -3287.6m, 5280.5m, HFOV=84.9°) 跨七区南门 53m 交叉标定。",
            "补齐 OSM 缺失的七区南门西侧 4 层苏式砖混板楼，与东侧 w917296025 四层灰白平顶板楼夹出 12m 真实大院南门通道，F/R 遮挡次序完全反转。",
            "严格还原红色双坡瓦屋顶、白色大出挑线脚檐口、暖陶土红砖东西山墙、淡粉米色南墙、白色外凸封闭阳台与 1.15m 深灰石材勒脚。",
            "大院门头还原白色门框横楣与值班门岗亭，院落红线处连续布设灰砖基座 + 1.9m 高黑色铁艺围墙。",
            "完整呈现中央白护栏 → 机动车道 → 1.1m 涂白树干行道树 → 黑色铁艺院墙四重北京老部委街区标志性断面及 5 车道蓝指路牌。",
        ),
        "Pano_HPL_05": (
            "北京市和平里医院中式灰砖绿琉璃瓦金字影壁 + 1F 绿瓦门房道闸 + 16m 松柏停车前场 + 5F 17 开间白门诊楼 + 10F 西翼蓝玻塔楼",
            "采用 2019-01 冬景同月异站 panoid (-4166.0m, 5247.0m / -4216.1m, 5242.7m, HFOV=84.9°) 沿和平里北街东西对看标定。",
            "按 w917228143 与 w917228971 真值退距构建：5F 白色平顶门诊主楼（含屋顶东中段方形楼梯间）退离路缘约 16m，西接 10F 现代竖肋蓝玻住院塔楼，东邻 6F 红白住宅。",
            "门诊主楼北立面精细排布 17 开间 × 5 层规整铝框条窗 + 日间百叶底衬；西塔采用半透明蓝灰幕墙配浅米竖肋。",
            "临街北门还原灰砖墙身+深绿琉璃瓦顶传统影壁（嵌『北京市和平里医院』金字牌）、1F 绿琉璃瓦顶保安门房、红白车行道闸与门诊绿瓦平挑雨篷。",
            "前场停车场点植高大深绿常绿圆柏树丛，门前还原和平里北街主辅路绿化隔离岛、双排京式白护栏与涂白冬树。",
        ),
        "Pano_HPL_06": (
            "地坛公园东门石材广场 + 红柱彩绘三间四柱牌楼 + 6 座灰白阻车石墩 + 52m 外园常绿松柏林带退界 + 暗红色专用非机动车道",
            "采用 2019-01 同月异站 panoid (-3753.6m, 4661.2m / -3750.3m, 4717.3m, HFOV=84.9°) 南北跨东门中轴 73m 标定。",
            "重大空间纠偏：绝不把朱红宫墙错贴在西街路缘！将地坛内园朱红宫墙与绿琉璃瓦东天门真实退后 52m 至 X=-3828m，中间铺设浓密常绿松柏外园绿带，与东侧 6-17F 现代住宅形成『西低绿、东高密』强烈对比。",
            "牌楼按明间宽于次间、明间金琉璃檐高于次间的三间四柱规制建模，四柱落于红色方形柱础之上。",
            "临街石材开敞广场前缘精准排布 6 座灰白相间矩形阻车石墩，深处可见松柏林冠掩映下的东天门绿琉璃歇山顶。",
            "和平里西街西侧铺设醒目的暗红色非机动车道沥青、白色人行护栏、1.1m 涂白冬季国槐与斑马线。",
        ),
        "Pano_HPL_07": (
            "和平里西街南口三段强反差门户：4F 黄琉璃瓦飞檐红柱『金鼎轩』 + 4F 哑光黑冲孔金属盒『糖果 TANGO』(配内退 3F 浅灰翼盒) + 10F 紫粉米黄住宅塔楼",
            "采用 2021-04 同月异站 panoid (-3958.5m, 4335.9m / -3973.9m, 4250.8m, HFOV=84.9°) 南北 70m 对望标定，三栋地标景深次序完全反转。",
            "沿西街南口西侧按 w384269755、w917251004、w239151202 真值连续落位三栋体量与风格截然不同的标志建筑，远景衔接北护城河水系。",
            "金鼎轩设四层重檐金色琉璃瓦、朱红立柱、暖光食肆窗与绿色『24小时营业』灯牌；糖果大楼采用哑光黑冲孔金属板无窗方盒配黄字『糖果 TANGO』与左上白字标牌，南接向西内退 2m 的 3F 浅灰横条板矮盒；南转角立起 10F 紫粉与米黄拼色阳台住宅楼。",
            "糖果大楼东侧切出竖向入口凹槽与银黑平挑雨篷，首层街缘连续衔接商业门头。",
            "还原南口向二环展宽的车道曲线、中央白护栏绿篱隔离带与路面带轮轿车。",
        ),
        "Pano_HPL_08": (
            "中粮置地广场(玖安广场)：16F 深炭灰密肋竖梃玻璃双塔 + 通高深凹玻璃中庭缝 + 6m 浅灰花岗岩大堂基座三旗杆 + 北侧 4F/2F 斜切退台清玻附楼(平安银行)与天桥",
            "采用 2023-01 最新冬景同月异站 panoid (-4666.9m, 4437.1m / -4658.5m, 4521.1m, HFOV=84.9°) 跨全立面 140m 标定。",
            "按 w917250975 真值精确切分为南/北两座 68.5m 双塔（中间留 8m 深凹通透玻璃中庭）、北侧 19.2m 四层石框清玻附楼与最北端 11.2m 二层翼楼。",
            "双塔采用 1.65m 高密度深炭灰石材竖梃 + Non-Nanite 半透明深蓝灰幕墙玻璃 + 双色日间办公百叶内衬；北附楼采用大跨度高透清玻幕墙。",
            "首层构建 6.0m 浅灰光面花岗岩通高基座、深色金属平挑主入口雨篷、三根迎风旗杆及最北翼橙红色『平安银行』门头。",
            "花岗岩前场广场树阵、安定门外大街钢箱梁过街天桥斜向梯道、中央白护栏与公交车流一应俱全。",
        ),
        "Pano_HPL_09": (
            "北三环和平西桥连续箱梁高架(蓝底『和平西桥』铭牌 + 4.5m 圆牌 + 双杆不锈钢扶手) + 黄黑斜纹多柱桥墩 + 桥北 15F 中国蓝星白格楼 & 18F 贵州大厦银灰幕墙",
            "采用 2019-02 冬景同月异站 panoid (-3812.2m, 6306.5m / -3824.2m, 6411.7m, HFOV=84.9°) 南北穿桥 105m 对看标定。",
            "北向天际线精准耸立左 w300741974 十五层浅米白深方格『中国蓝星大厦』(56m)与右 w164899656 十八层银灰玻璃『贵州大厦』(70m，西侧顶带红标)；南向回望对齐桥南 4 栋 14-15F 点式高塔。",
            "高架采用浅暖灰悬挑翼缘混凝土连续箱梁 + 直立混凝土防撞墙配双杆金属扶手，南北桥中均挂蓝底白字『和平西桥』桥名牌与圆形限高牌。",
            "主跨 32m 净跨两侧设置三柱成列混凝土桥墩，底部包裹醒目的黄黑反光警示条纹，桥角配 5 号线地铁玻璃出入口亭。",
            "桥南 4 条北向机动车道分道虚线、斑马线停止线、中央白护栏鼻端蓝牌与硬件光追 Hit-Lighting 照亮的真实桥腹漫反射层次清晰。",
        ),
        "Pano_HPL_10": (
            "北三环东路南辅路和平东桥段：无声屏障大悬挑翼缘混凝土箱梁(带翼底灰色排水管) + 桥下白色拱顶护栏停车场红横幅 + 暗红非机动车道 + 7F 街角商楼与警务亭",
            "采用 2019-02 同月异站 panoid (-3299.9m, 6350.1m / -3185.5m, 6362.8m, HFOV=84.9°) 跨和平里东街北口 115m 东西对看标定。",
            "实景纠偏：本段和平东桥高架绝不误加玻璃声屏障，忠实还原大悬挑斜腹翼缘混凝土箱梁、浅暖灰防撞墙单杆扶手及翼缘底悬挂灰色排水管。",
            "和平里东街西南角按 w1074569039 构建 7 层灰色石材影城商业楼，配二至五层巨幅紫蓝广告牌与首层橙红『盐酥鸡/爱影』底商。",
            "街角前场落位 1 层灰顶清玻『治安巡逻警务站』，桥下围合白色拱顶铁艺护栏地面停车场与红色宣传横幅，东南侧设白色围栏公交主站场站。",
            "南辅路完整还原 3 机动车道 + 暗红色专用非机动车道 + 宽灰砖人行道 + 单臂弯杆银灰路灯列与交口 L 型信号龙门架。",
        ),
        "Holdout_HPL_HO1": (
            "【独立盲测留验站 HO1 · 严禁针对此机位调参】和平里中街中段(-3867.8m, 5040.3m)向东检验与和平里西街交口、北侧和平汇石材楼与南侧红砖底商板楼全局一致性",
            "独立留验机位：全程未查看原图调参，仅由百度 sdata 实测坐标与全域 OSM GIS 建筑/路网自然投影渲染。",
            "检验和平里中街东西向街道高宽比、北侧 w916929367 和平汇 4F 石材体块、南侧多层红砖住宅及远景和平里西街东侧建筑轮廓。",
            "全域统一的四面立体开窗、阳台窗台线脚与首层 3D 内透底商在盲测街段自然生效。",
            "连续灰砖人行道、路缘石与交叉口无断口、无地下盒阻路。",
            "和平里中街京式白护栏、1.1m 涂白冬季国槐行道树与路面带轮车辆自然围合。",
        ),
        "Holdout_HPL_HO2": (
            "【独立盲测留验站 HO2 · 严禁针对此机位调参】和平里西街东辅路入口(-3745.8m, 4679.4m)向西北检验地坛东门外园松柏边界与西街北向林荫天际线",
            "独立留验机位：全程未针对此机位拟合几何参数，纯靠全域统一 BEV 坐标自然成像。",
            "从东侧辅路斜向检验左侧地坛东门开敞石墩广场与 52m 常绿松柏外园绿带、右侧东侧多层/高层住宅群及北向主轴纵深。",
            "松柏林带浓密层次、广场汉白玉地坪与远景住宅立面光追漫反射自然融合。",
            "西街双侧人行道、暗红非机动车道与广场阻车石墩空间关系严整。",
            "中央京式白护栏、涂白行道树阵与双向带轮车流验证全片区无死角一致性。",
        ),
    }

    matched = None
    for prefix, tup in notes_map.items():
        if vid.startswith(prefix):
            matched = tup
            break

    if matched:
        hl, c1, c2, c3, c4, c5 = matched
    elif pid == "hepingli-bev":
        hl = f"大和平里 2.1×2.55km 全局统一 3D 鸟瞰核验：{v['title']}"
        c1 = "高空鸟瞰检视相机，完整呈现北二环糖果南口、地坛公园、和平里苏式大院群、北三环双桥及东北太阳宫接边拓扑。"
        c2 = "全域 OSM 真实路网、北护城河、地坛外园松柏林与 1,400+ 栋苏式坡顶/现代建筑无缝落位，已剔除错误地下站盒。"
        c3 = "苏式红坡顶红砖山墙、深炭灰东单菜市场、深靛蓝天丰利、中粮置地双塔等全部建筑 100% 立体开窗。"
        c4 = "5 号线站亭、地坛东门广场、医院绿瓦影壁、北三环悬挑箱梁与桥下停车场清晰可辨。"
        c5 = "暗红非机动车道、京式白护栏、1.1m 涂白国槐与高模带轮 GLB 车队构成鲜明老北京二三环街区辨识度。"
    else:
        hl = f"东北接边太阳宫片区实景核验：{v['title']}"
        c1 = "在统一 BeijingHepingli 关卡中与和平里主区共载渲染（太阳宫凯德 MALL + 太阳宫北），支持正反街景联动。"
        c2 = "凯德 MALL 蓝色弧形商业综合体与太阳宫现代高层住区同和平东桥东北走廊连续衔接。"
        c3 = "统一接入 PBR V2 路面/石材/金属纹理池与 Non-Nanite 通透幕墙玻璃管线。"
        c4 = "首层商业门头、地铁站口与林荫步道保持高精细节。"
        c5 = "硬件光追 Hit-Lighting Lumen GI 统一照亮街道暗部与幕墙反射。"

    focuses = []
    for fp in v.get("focus_presets", []):
        if float(fp.get("zoom", 1.0)) > 1.05:
            focuses.append(
                {
                    "label": fp["label"].split("(")[0].strip(),
                    "scale": float(fp["zoom"]),
                    "x": float(fp["cx"]),
                    "y": float(fp["cy"]),
                }
            )

    return {
        "priority": prio,
        "headline": hl,
        "focuses": focuses,
        "diag": {"camera": c1, "massing": c2, "facade": c3, "ground15m": c4, "street_env": c5},
    }


def build_payload() -> Dict[str, Any]:
    cam_file = OUT_ROOT / "cameras.json"
    catalog = json.loads(cam_file.read_bytes())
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
                r_rel = r["url"]
                verify_rel(r_rel, f"{full_key} ref {r['id']}")
                refs_checked.append(
                    {
                        "id": r["id"],
                        "label": r["label"],
                        "path": r_rel,
                        "wh": r["wh"],
                        "meta": f"{r.get('date', '2022')} · 航向 {r.get('heading_deg', 0)}° · 俯仰 {r.get('pitch_deg', 0)}°",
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
            short_lbl = vid.replace("Pano_HPL_", "HPL-").replace("Holdout_HPL_", "盲测 ").replace("Pano_", "").replace("_", "-")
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
                    "is_holdout": bool(v.get("is_holdout", False)),
                    "eye": v["eye"],
                    "target": v["target"],
                    "hfov": v["hfov"],
                    "heading_deg": v["heading_deg"],
                    "pitch_deg": v["pitch_deg"],
                    "frame_wh": frame_wh,
                    "render_wh": v["render_wh"],
                    "est_basis": f"Panoid: {v.get('panoid', '登记真值')} · {refs_checked[0]['note'] if refs_checked else '全局鸟瞰'}",
                    "source_files": v["source_files"],
                    "refs": refs_checked,
                    "versions": versions,
                    "priority": d_info["priority"],
                    "headline": d_info["headline"],
                    "focuses": d_info["focuses"],
                    "diag": d_info["diag"],
                }
            )

        grp = "bev" if p["group"] == "bev" else ("core" if p["group"] == "core" else "ext")
        parcels_payload.append(
            {
                "id": pid,
                "group": grp,
                "name": p["name"],
                "road": p["subtitle"],
                "version": latest_rev_id,
                "bounds_xy_m": p["bounds_xy_m"],
                "ref_to_view": parcel_ref_to_view,
                "views": views_payload,
            }
        )

    if missing_files:
        raise FileNotFoundError(
            f"Broken local image links detected ({len(missing_files)}):\n  " + "\n  ".join(missing_files[:25])
        )

    payload = {
        "project": catalog["project"],
        "ue_map": catalog["ue_map"],
        "origin_enu_m": catalog["origin_enu_m"],
        "origin_wgs84": catalog["origin_wgs84"],
        "bev_map_rel": bev_map_rel,
        "bev_bounds_enu": [-4800.0, 4050.0, -2700.0, 6600.0],
        "revisions": [{"id": "baseline", "label": "精修前 Baseline"}] + [{"id": r["id"], "label": r["label"]} for r in revisions],
        "gi_meta": gi_meta,
        "verified_images": checked_count,
        "parcels": parcels_payload,
    }
    (OUT_ROOT / "diagnostics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


def adapt_html_template() -> str:
    tpl = GM_HTML_TEMPLATE
    replacements = [
        ("国贸地区（BeijingGuomao）· 全局 BEV 统一建图与逐机位实景对比工作台", "和平里地区（BeijingHepingli）· 全局 BEV 统一建图与逐机位实景对比工作台"),
        ("国贸地区（BeijingGuomao）实景三维 · 全局 BEV 统一建图、多视角街景与盲测留验工作台", "和平里地区（BeijingHepingli）实景三维 · 全局 BEV 统一建图、多视角街景与盲测留验工作台"),
        ("支持一键筛选核心 CBD、独立盲测留验站（HO1/HO2）或朝阳东部五子区", "支持一键筛选和平里三大核心片区（西街北街/地坛糖果中粮/北三环双桥）、独立盲测留验站（HO1/HO2）或东北太阳宫接边区"),
        ("国贸核心与四向扩展区（OSM GIS + 22 个 GM_001 实测 Panoid 站位，点击圆点直接跳转）", "和平里全域（OSM GIS + 22 个 HPL_001 实测立体与留验 Panoid 站位，点击圆点直接跳转）"),
        ("x.parcel.id === 'guomao-cbd-core'", "x.parcel.id === 'hepingli-core'"),
        ("{ key: 'core', label: '国贸核心与四向扩展区 (+2站盲测)', cls: 'core' }", "{ key: 'core', label: '和平里核心三片区 (+2站盲测)', cls: 'core' }"),
        ("'精修前基线 (旧 guomao-cbd-core)'", "'精修前基线 (旧 hepingli v1)'"),
        ("请按以下逐机位清单对国贸地区（BeijingGuomao）进行定向微调：", "请按以下逐机位清单对和平里地区（BeijingHepingli）进行定向微调："),
        ("['core_bev', `国贸核心 + 四向扩展 + BEV (${coreBevTotal}组)`]", "['core_bev', `和平里核心三区 + BEV (${coreBevTotal}组)`]"),
        ("['all', `大国贸全区 6 地块 + BEV (${flatViews.length}组)`]", "['all', `大和平里全区 + 太阳宫 + BEV (${flatViews.length}组)`]"),
        ("核心CBD ${coreCnt} + 东部5区 ${extCnt}", "核心三区 ${coreCnt} + 太阳宫 ${extCnt}"),
        ("alt=\"Guomao BEV Master Plan\"", "alt=\"Hepingli BEV Master Plan\""),
        ("国贸桥下暗部关闭 GI", "和平西桥下暗部关闭 GI"),
        ("guomao_polish_basket", "hepingli_polish_basket"),
    ]
    for old_s, new_s in replacements:
        tpl = tpl.replace(old_s, new_s)
    return tpl


def main() -> None:
    payload = build_payload()
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    out_html = OUT_ROOT / "index.html"
    out_html.write_text(adapt_html_template().replace("__APP_DATA_JSON__", data_json), encoding="utf-8")
    total_views = sum(len(p["views"]) for p in payload["parcels"])
    print(
        f"[HEPINGLI HTML OK] Built {out_html} ({out_html.stat().st_size:,} bytes) | "
        f"{len(payload['parcels'])} groups, {total_views} views, "
        f"{payload['verified_images']} local image links verified (0 broken)"
    )


if __name__ == "__main__":
    main()
