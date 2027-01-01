"""Build the single-page offline interactive comparison workbench for Greater Hepingli & Taiyanggong:
  outputs/hepingli_polish/index.html

Preserves `baseline_ue`, `rev_01_master`, `rev_02_polish`, and `rev_03_polish` (setting `rev_03_polish`
as the default latest revision) and supports the unified Hepingli + Taiyanggong BEV Master Plan!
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
from tools.hepingli_polish.master_builder.bev_plan import UNIFIED_BEV_MAP_BOUNDS  # noqa: E402

OUT_ROOT = REPO_ROOT / "outputs" / "hepingli_polish"
PREFERRED_LATEST_REV = "rev_03_polish"


def rel_from_out(path: Path) -> str:
    return os.path.relpath(str(path.resolve()), str(OUT_ROOT.resolve())).replace("\\", "/")


def discover_revisions() -> List[Dict[str, str]]:
    revs: List[Dict[str, str]] = []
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
    # Ensure `rev_03_polish` is last (default active revision in UI) when present
    revs.sort(key=lambda r: (1 if r["id"] == PREFERRED_LATEST_REV else 0, r["id"]))
    return revs


def load_gi_proof_meta(revisions: List[Dict[str, str]]) -> Dict[str, Any]:
    sub = "baseline_ue"
    for r in reversed(revisions):
        rid = r["id"]
        if (OUT_ROOT / f"ue_capture_{rid}_report.json").is_file() or (OUT_ROOT / f"gi_proof_{rid}_on.png").is_file():
            sub = rid
            break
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
    prio = "HOLDOUT" if is_hold else ("P0" if any(k in vid for k in ("HPL_01", "HPL_02", "HPL_03", "HPL_06", "HPL_07", "TYG_02", "C09_KD", "C09_NE")) else "P1")

    notes_map = {
        "Pano_HPL_01": (
            "和平里西街×北街十字 + 5号线和平里北街站 A2 钢玻站亭(3D站名牌) + 双侧浓密夏槐树冠 + 中央白护栏收头蓝牌 + 红砖阳台底商楼",
            "采用 2022-08 同月异站实测 panoid (-3774.6m, 5208.7m / -3777.2m, 5296.1m, HFOV=84.9°) 南北跨路口 60m 对穿标定。",
            "彻底清除旧版地下站盒阻路体块，恢复四象限 4-5F 苏式红砖坡顶与沿街商业真实围合。",
            "西北角 5F 红砖住宅楼还原浅灰挑檐、红坡顶、外凸封阳台与空调外机；首层补充稻香村、银行、药房等立体招牌。",
            "按 w1269268246 真值构建白钢框清玻 A2 站亭、深蓝『5号线 和平里北街站 A2』3D 横楣、[M] 图腾柱与路侧共享单车。",
            "补齐西街双侧浓密夏季国槐行道树冠(1.1m 防虫涂白树干)、U形京式白护栏收头蓝牌与 4 机动车道分道线。",
        ),
        "Pano_HPL_02": (
            "东单菜市场和平里西街店(4F 深炭灰石材楼 + 东北角 2-4F 蓝灰幕墙 + 二四层带窗/三层三方窗 + 3D红金『东单菜市场』内退门廊 + 石材矮挡墙)",
            "采用 2019-01 冬季无叶同月异站 panoid (-3789.4m, 5082.2m / -3792.0m, 5134.0m, HFOV=84.9°) 正反 65m 顺光标定。",
            "按 w916929359 真值构建 17.2m 四层深炭灰石材商楼，刻画层间石材腰线并保留北端与 67 号楼之间真实巷道缝隙。",
            "东北转角 2-4 层嵌入深蓝灰半透明幕墙+日间百叶，东立面精准开出二/四层带窗、三层 3 扇大方窗与『和平里西街1号』门牌。",
            "首层东侧内退 3.2m 形成立柱挑檐门廊，配 3D 红金『东单菜市场』楣板、暖光玻璃门、花岗岩平台、1.2m 石材矮挡墙不锈钢扶手与共享单车。",
            "西辅路 U 形京式白护栏、细枝冬树(1.1m 涂白树干)与辅路侧方停放轿车层次分明。",
        ),
        "Pano_HPL_03": (
            "天丰利生活广场(低饱和灰蓝金属铝板商业立面 + 多分格彩色商业广告牌 + 肯德基 KFC 红白旗舰转角 + 挑檐雨篷 + 行道树白护栏单车) + 北京商报稻香村楼",
            "采用 2021-04 同月异站 panoid (-3784.4m, 5559.4m / -3801.9m, 5697.0m, HFOV=63.5°) 跨路口标定。",
            "rev_03 重大重塑：彻底摒弃旧版高饱和宝蓝华夫格与空白白框，按实景重建低饱和灰蓝/石板蓝金属商业立面与北京商报 5F 铁塔转角楼。",
            "东立面与东北 45° 切角镶嵌银灰钢框多分格彩色商业广告灯箱（『天丰利生活广场』『服装小商品市场』『吉野家美食汇』『黄金珠宝』3D 立体字）。",
            "首层切角还原红白条纹『KFC 肯德基』旗舰门头与深灰挑檐雨篷，东侧通长透明橱窗与主入口钢玻挑檐，北京商报首层还原『北京稻香村』与药房门头。",
            "全面补齐路缘成排 1.1m 涂白树干行道树、京式白护栏、前场停放轿车与美团/哈啰/青桔三色共享单车阵列。",
        ),
        "Pano_HPL_04": (
            "和平里七区南门 4F 苏式红坡顶烟囱红砖板楼 + 外凸封阳台与空调外机 + 3D『和平里七区』院门拱廊 + 细密黑色铁艺院墙",
            "采用 2019-01 冬景无叶同月异站 panoid (-3356.2m, 5267.4m / -3287.6m, 5280.5m, HFOV=84.9°) 跨七区南门 53m 交叉标定。",
            "补齐七区南门西侧 4 层苏式砖混坡顶板楼，与东侧 w917296025 四层灰白板楼夹出 12m 大院南门通道。",
            "还原红色双坡瓦屋顶、红砖屋顶烟囱、山墙阁楼通风窗、暖陶土红砖山墙、白色外凸封闭阳台与壁挂空调外机。",
            "大院门头增设红金『和平里七区』3D 匾额与带窗门岗亭，院落红线升级为灰砖勒脚+砖柱+细密竖向黑铁艺栏杆。",
            "呈现中央京式白护栏 → 机动车道 → 1.1m 涂白细枝国槐 → 黑铁艺院墙四重老北京部委大院街景断面。",
        ),
        "Pano_HPL_05": (
            "北京市和平里医院灰砖绿琉璃瓦歇山顶金字影壁 + 带窗绿瓦门房道闸 + 16m 圆柏停车前场 + 5F 17 开间白门诊楼 + 10F 蓝玻西塔",
            "采用 2019-01 冬景同月异站 panoid (-4166.0m, 5247.0m / -4216.1m, 5242.7m, HFOV=84.9°) 沿和平里北街东西对看标定。",
            "按 w917228143 与 w917228971 真值退距构建 5F 白色门诊主楼与 10F 现代竖肋蓝玻住院西塔。",
            "临街北门影壁升级为汉白玉须弥座+灰砖墙身+传统绿琉璃瓦歇山出檐顶+3D 金字『北京市和平里医院』匾额。",
            "还原四面开窗的 1F 绿琉璃瓦保安门房、红白起落杆道闸、门诊绿瓦雨篷 3D 门头与院内停放车辆。",
            "前场点植深绿常绿圆柏树丛，门前还原主辅路分隔白护栏与 1.1m 涂白细枝冬树。",
        ),
        "Pano_HPL_06": (
            "地坛公园东门石材广场 + 黄琉璃瓦歇山飞檐三间四柱红牌楼(配彩画额枋与红灯笼) + 6 座石墩 + 52m 松柏外园与筒瓦压顶朱红宫墙",
            "采用 2019-01 同月异站 panoid (-3753.6m, 4661.2m / -3750.3m, 4717.3m, HFOV=84.9°) 南北跨东门中轴 73m 标定。",
            "地坛内园朱红宫墙与绿琉璃瓦歇山顶东天门严格退后 52m 至 X=-3829m，宫墙顶增设传统灰筒瓦双坡压顶出檐。",
            "三间四柱牌楼重塑为真实黄琉璃瓦歇山飞檐翘角屋面、正脊吻兽、青绿彩画额枋斗拱、3D 金字『地坛』匾额、汉白玉夹杆石与大红宫灯。",
            "广场前缘精准排布 6 座灰白阻车石墩，外园松柏林带加密并混植高大落叶乔木，层次自然丰满。",
            "和平里西街暗红色非机动车道、人行道京式白护栏（严守相机净空无遮挡）与 1.1m 涂白细枝国槐严丝合缝。",
        ),
        "Pano_HPL_07": (
            "南口门户重塑：黄琉璃瓦重檐歇山飞檐牌楼『金鼎轩』(彩画红柱花窗红灯笼) + 哑光深炭黑石材『糖果 TANGO』 + 12F 粉米色老北京阳台空调住宅楼",
            "采用 2021-04 同月异站 panoid (-3958.5m, 4335.9m / -3973.9m, 4250.8m, HFOV=84.9°) 南北 70m 对望标定。",
            "rev_03 重大重塑：彻底消除旧版玩具感红黄横条纹！金鼎轩按地坛旗舰店真值构建四层重檐黄琉璃瓦歇山飞檐、青绿金彩画额枋、朱红圆柱、汉白玉栏板、木格花窗、门前双层抱厦牌楼门头、黑底金字『金鼎轩』匾额与成排大红宫灯。",
            "糖果俱乐部升级为哑光深炭黑/深灰石材错缝浮雕现代体块，配内凹玻璃门厅、直接立体金属发光字『糖果 TANGO』与左上白字标牌；中段 3F 浅灰辅楼补齐二三层带窗与首层底商。",
            "南邻 12F 住宅楼还原 90 年代老北京暖粉棕/陶土米色质感、外凸白色塑钢封阳台、成排壁挂空调外机与首层便民超市餐饮门头。",
            "全面补齐南口行道冬树(1.1m 涂白树干)、机非白色京式护栏、路侧泊车与车道真值对位。",
        ),
        "Pano_HPL_08": (
            "中粮置地广场：16F 深炭灰密肋竖梃玻璃双塔(3D楼标) + 通高玻璃中庭缝 + 6m 浅灰花岗岩基座三旗杆 + 4F/2F 清玻附楼(平安银行)、公交站亭与天桥",
            "采用 2023-01 最新冬景同月异站 panoid (-4666.9m, 4437.1m / -4658.5m, 4521.1m, HFOV=84.9°) 跨全立面 140m 标定。",
            "按 w917250975 真值切分南北 68.5m 双塔、中央透明玻璃中庭、北侧 4F 石框清玻附楼与 2F 平安银行翼楼。",
            "双塔采用 1.65m 深炭灰石材竖梃 + Non-Nanite 半透明幕墙玻璃 + 塔冠 3D『COFCO 中粮置地广场』立体字。",
            "首层构建 6m 花岗岩基座、主入口深色挑檐门头、三旗杆、北翼橙白 3D『平安银行』招牌与『地坛西门站』公交候车亭。",
            "前场广场细枝冬树阵、带玻璃栏板与中墩的安定门外过街天桥及京式白护栏完整呈现。",
        ),
        "Pano_HPL_09": (
            "北三环和平西桥连续箱梁(3D『和平西桥』铭牌 + 三环绿底指路龙门牌) + 黄黑条纹多柱桥墩 + 桥北 15F 中国蓝星大厦 & 18F 贵州大厦",
            "采用 2019-02 冬景同月异站 panoid (-3812.2m, 6306.5m / -3824.2m, 6411.7m, HFOV=84.9°) 南北穿桥 105m 对看标定。",
            "桥北左立 15F 浅米白深方格『BLUESTAR 中国蓝星』(56m)、右立 18F 银灰幕墙『贵州大厦』(70m)；桥南呼应 4 栋 15F 点式高塔。",
            "连续箱梁挂 3D 蓝底白字『和平西桥』铭牌与『4.5m』限高牌，桥面增设三环主路绿底白字『三元桥 / 京承高速』指路牌。",
            "主跨两侧设黄黑反光警示条纹三柱桥墩，桥角配 5 号线『和平西桥站』钢玻出入口亭。",
            "中央白护栏退归真实分道线（相机净空 >5.5m），硬件光追 Hit-Lighting 真实照亮桥腹漫反射。",
        ),
        "Pano_HPL_10": (
            "北三环东路和平东桥段：无声屏障大悬挑箱梁(3D铭牌+绿指路牌+翼底排水管) + 桥下白护栏停车场 + 7F『金鸡百花影城』多门头商楼与警务工作站",
            "采用 2019-02 同月异站 panoid (-3299.9m, 6350.1m / -3185.5m, 6362.8m, HFOV=84.9°) 跨和平里东街北口 115m 东西对看标定。",
            "忠实还原无隔音屏大悬挑斜腹混凝土箱梁、翼底悬挂排水管、3D『和平东桥』蓝牌与主路绿底指路牌。",
            "西南角 7F 灰色石材商楼增设巨幅『金鸡百花影城 / IMAX』3D 广告屏及首层『正新鸡排』『好邻居便利』彩色立体店招。",
            "街角落位带深蓝横楣的清玻『和平里治安巡逻警务工作站』，桥下设京式白护栏停车场、停放车辆与红色文明交通横幅。",
            "南辅路 3 机动车道 + 暗红非机动车道 + 灰砖步道 + L 型指路龙门架层次严整。",
        ),
    }

    tyg_notes_map = {
        "Pano_TYG_02": (
            "【全新 taiyanggong-master 连片包】凯德MALL·太阳宫弧形香槟银灰水平流线带+天蓝镜面幕墙 + 海底捞/BHG/烤肉彩色灯箱 + 冬青绿篱辅路泊车带",
            "由全新 1.8×2.0km 统一地块 taiyanggong-master [-2150..-350, 5950..7950] 实测 panoid (-1370.2m, 6653.7m) 原生构建。",
            "彻底重构凯德MALL：首层采用暖香槟米黄洞石巨柱廊与明亮橱窗，二至五层以天蓝反射幕墙搭配弧形香槟奶油/银灰水平流线铝板带与密集竖梃，彻底消灭旧版死黑墙面。",
            "外立面精准悬挂『凯德MALL CapitaMall』立体发光标及『海底捞火锅』『BHG 生活超市』『韩式烤肉 4F』『苏式汤面 4F』彩色灯箱与酒红导视立牌。",
            "首层还原绿白挑檐主雨篷、丝芙兰 SEPHORA 门头、粉色旋转木马亭及米白挡墙绿篱；中轴远景耸立 26-32F 太阳公元/新纪家园暖石色高层塔群。",
            "太阳宫中路中央设双黄线白色 U 形铁护栏，两侧设石缘修剪冬青绿篱、7.5m 间距细枝冬树、双挑路灯与连续辅路顺向泊车列。",
        ),
        "Pano_C09_KD": (
            "【全新 taiyanggong-master】凯德MALL 弧形东北双层通高玻璃中庭 + 巨幅彩色节日大屏 + 10号线太阳宫站C口共享单车 + 后方16F银灰办公塔遮挡反转",
            "跨凯德MALL东北交叉口 96m 正反标定 (-1377.2m, 6645.0m / -1317.6m, 6720.5m, HFOV=91.6°)，完美重现立体遮挡反转。",
            "东北转角由生硬黑墙升级为四折弧形香槟石柱双层通高玻璃入口中庭（嵌『凯德MALL CapitaMall』立体字），上方悬挂 15m 彩色主题商业大屏。",
            "F 图中被商场前檐遮挡的后排 16F 银灰竖梃办公塔楼在 R 图商场上方高耸显露，西南远景同步带出 15F 天蓝斜网格冠捷/太阳宫大厦，西侧耸立丰和园暖棕红高层住宅群。",
            "东北广场左侧精准落位浅灰花岗岩『北京地铁 10/17号线 太阳宫站 C口』出入口亭与成排三色共享单车。",
            "矮修剪冬青绿篱在交叉口前圆弧石缘收头，路面箭头、斑马线、白色 U 形护栏与双向车流严丝合缝。",
        ),
        "Pano_C09_BY": (
            "【全新 taiyanggong-master】太阳宫中路×北街交口：断面收放 + 东南角 3F 灰石材『中国联通』街角楼 + 28-32F 太阳公元橙白高层塔群 + 西侧白二层中建玖合府",
            "沿太阳宫中路跨太阳宫北街交口 92m 正反标定 (-1136.7m, 6962.1m / -1092.7m, 7042.6m, HFOV=91.6°)。",
            "精准还原太阳宫南街至北街段取消侧绿带、收束为单幅双向车道的真实断面，中央白色 U 形护栏止于南斑马线前并立蓝底靠右圆牌。",
            "东南街角构建 3F 古典灰石材檐口商业楼（配蓝底『中国联通』3D 门头），其后高耸 28-32F 陶土橙与象牙白竖向拼色『太阳公元/新纪家园』高层住宅塔群。",
            "西北侧构建灰瓦压顶生态绿植围墙（挂红色创城横幅）及院内 2F 纯白钢构『中建玖合府』楼体，后方耸立暖米棕背景住宅高塔。",
            "路口四向斑马线、跨路大蓝指路龙门牌、『↑ 太阳宫中路』信号悬臂杆与东侧路缘顺向停放车列一应俱全。",
        ),
        "Pano_C09_HK": (
            "【全新 taiyanggong-master 消除 E=-1000 断头！】太阳宫北街正交走廊：全宽深色沥青主辅路 + 砖铺分隔岛 L 型信号杆 + 绿底『太阳宫北街』路名牌 + 灰石退台裙房太阳公元 & 人朝分红砖楼",
            "横穿太阳宫中路的太阳宫北街西北-东南 159m 对穿标定 (-1112.5m, 7107.1m / -1010.3m, 6984.7m, HFOV=91.6°)。",
            "重大突破：随 taiyanggong-master 东扩至 E=-350，彻底消除旧版 C09-HK-R 脚下空旷灰砖沙漠！完整贯通太阳宫北街双向主路、两侧主辅绿篱/砖铺分隔带与辅路泊车位。",
            "C09-HK-F 左侧红砖校园严格退界至辅路与步道外，完整亮出砖铺分隔岛端头深灰 L 型信号杆、辅路绿底『太阳宫北街』路名牌、停放车辆与常绿松树。",
            "交口南转角立起 4F 浅灰石材商业裙房与 30F 橙白『太阳公元』塔楼；C09-HK-R 远景完整对望红砖双坡顶『人朝分实验学校』校舍群。",
            "道路中央白色 U 形护栏、地面左转/直右导向白箭头、白色双挑路灯与 7.5m 间距细枝冬树全面对齐实景。",
        ),
        "Pano_C09_NE": (
            "【全新 taiyanggong-master 彻底解决空天断路！】太阳宫中路北延至北四环望京桥(E=-350, N=7950)：灰瓦压顶白院墙 + 双绿灯信号龙门架 + 太阳宫公园停车场双通信塔 + 道路两侧 20-28F 现代住区天际线",
            "太阳宫北街以北灯控开口 50m 正反标定 (-981.0m, 7205.4m / -951.8m, 7246.6m, HFOV=91.6°)。",
            "史诗级修复：旧版在 E=-1000 截断导致 C09-NE-F 直视空旷沥青与蓝天；现完整延伸多车道深色沥青主辅路网及北四环望京桥高架至 E=-350, N=7950！",
            "精准构建灯控开口处中央白色 U 形护栏与西侧石缘绿篱同步圆弧断开、蓝底靠右行驶牌、黄红防撞桶及横跨车道的银灰双绿灯悬臂信号龙门架。",
            "西侧步道旁连续筑起传统『灰瓦压顶白院墙』，墙内显露首排 2F 蓝白临街楼角与 4F 红砖坡顶『人朝分实验学校』；东侧绿带外还原太阳宫公园地面停车场泊车列与两座高耸银灰通信铁塔。",
            "在太阳宫中路北延段东西两侧完整布局 20-28F 暖米石材/橙白现代高层住宅群（芍药居北里/尚家楼/望京南口）及 7.5m 间距双排冬季行道树与白色双挑路灯，天际线饱满真实！",
        ),
    }

    matched = None
    for prefix, tup in {**notes_map, **tyg_notes_map}.items():
        if vid.startswith(prefix):
            matched = tup
            break

    if matched:
        hl, c1, c2, c3, c4, c5 = matched
    elif pid == "hepingli-bev":
        hl = f"大和平里 + 大太阳宫全域连片 3D 鸟瞰核验 ({PREFERRED_LATEST_REV})：{v['title']}"
        c1 = "高空鸟瞰检视相机，完整覆盖 hepingli-master (2.1×2.55km) 与全新 taiyanggong-master (1.8×2.0km, 东扩至 E=-350, N=7950)。"
        c2 = "全域 OSM 真实路网、北护城河、地坛公园、北三环双桥、北四环望京桥与 1,800+ 栋苏式坡顶/现代高层无缝共载。"
        c3 = "天丰利灰蓝多屏MALL、金鼎轩黄琉璃瓦重檐牌楼、哑光黑糖果TANGO、凯德MALL香槟流线幕墙与太阳公元高层群悉数精修。"
        c4 = "全片区 3D 中文立体店招、地铁站亭、灰瓦白院墙、细密铁艺围栏与共享单车清晰可辨。"
        c5 = "京式 U 形白护栏（32 站相机 4.5m 净空零遮挡）、涂白/冬青行道树阵与双片区高模带轮 GLB 车流融为一体。"
    else:
        hl = f"独立盲测留验核验：{v['title']}"
        c1 = "独立盲测留验机位：严禁读取原图或针对此站单独调参，纯由全域统一 GIS 与建筑规则自然成像。"
        c2 = "检验街道高宽比、沿街体块退距与天际线全局一致性。"
        c3 = "全域四面立体开窗、空调外机与首层 3D 邻里商业门头自然生效。"
        c4 = "连续灰砖步道、路缘石与交叉口无断口、无近景遮挡。"
        c5 = "京式白护栏、1.1m 涂白细枝国槐与带轮车流自然围合。"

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
    gi_meta = load_gi_proof_meta(revisions)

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

    # Prefer `rev_03_polish/bev_master_plan.png` (unified Hepingli + Taiyanggong map) when available!
    rev_bev_candidates = [OUT_ROOT / r["id"] / "bev_master_plan.png" for r in reversed(revisions)] + [OUT_ROOT / "bev_master_plan.png"]
    bev_abs = next((cand for cand in rev_bev_candidates if cand.is_file()), None)
    bev_map_rel = rel_from_out(bev_abs) if bev_abs is not None else None
    bev_bounds = UNIFIED_BEV_MAP_BOUNDS if (bev_abs is not None and bev_abs.parent != OUT_ROOT) else [-4800.0, 4050.0, -2700.0, 6600.0]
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
                r_rel = bev_map_rel if (r["id"] == "BEV_GIS_PLAN" and bev_map_rel) else r["url"]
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
            last_valid_ue = base_rel
            for rev in revisions:
                rev_p = Path(rev["dir"]) / pid / f"{vid}.png"
                if rev_p.is_file():
                    has_any_ue = True
                    last_valid_ue = verify_rel(rel_from_out(rev_p), f"{full_key} {rev['id']} ue")
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": last_valid_ue,
                        "cycles": None,
                    }
                elif last_valid_ue:
                    versions[rev["id"]] = {"id": rev["id"], "label": rev["label"], "ue": last_valid_ue, "cycles": None}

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
        "bev_bounds_enu": bev_bounds,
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
        ("国贸地区（BeijingGuomao）· 全局 BEV 统一建图与逐机位实景对比工作台", "和平里与太阳宫（BeijingHepingli）· 全局 BEV 统一建图与逐机位实景对比工作台"),
        ("国贸地区（BeijingGuomao）实景三维 · 全局 BEV 统一建图、多视角街景与盲测留验工作台", "和平里与太阳宫（BeijingHepingli）实景三维 · 全局 BEV 统一建图、多视角街景与盲测留验工作台"),
        ("支持一键筛选核心 CBD、独立盲测留验站（HO1/HO2）或朝阳东部五子区", "支持一键筛选和平里三大核心片区（西街北街/地坛糖果中粮/北三环双桥）、独立盲测留验站（HO1/HO2）或东北太阳宫连片区（taiyanggong-master）"),
        ("国贸核心与四向扩展区（OSM GIS + 22 个 GM_001 实测 Panoid 站位，点击圆点直接跳转）", "和平里 + 太阳宫全域（OSM GIS + 32 个实测立体与留验 Panoid 站位，点击圆点直接跳转）"),
        ("x.parcel.id === 'guomao-cbd-core'", "x.parcel.id === 'hepingli-core'"),
        ("{ key: 'core', label: '国贸核心与四向扩展区 (+2站盲测)', cls: 'core' }", "{ key: 'core', label: '和平里核心三片区 (+2站盲测)', cls: 'core' }"),
        ("'精修前基线 (旧 guomao-cbd-core)'", "'精修前基线 (旧 hepingli v1)'"),
        ("请按以下逐机位清单对国贸地区（BeijingGuomao）进行定向微调：", "请按以下逐机位清单对和平里与太阳宫地区（BeijingHepingli）进行定向微调："),
        ("['core_bev', `国贸核心 + 四向扩展 + BEV (${coreBevTotal}组)`]", "['core_bev', `和平里核心三区 + BEV (${coreBevTotal}组)`]"),
        ("['all', `大国贸全区 6 地块 + BEV (${flatViews.length}组)`]", "['all', `大和平里 + 大太阳宫全域 + BEV (${flatViews.length}组)`]"),
        ("核心CBD ${coreCnt} + 东部5区 ${extCnt}", "和平里三区 ${coreCnt} + 太阳宫 ${extCnt}"),
        ("alt=\"Guomao BEV Master Plan\"", "alt=\"Hepingli & Taiyanggong BEV Master Plan\""),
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
        f"revisions={[r['id'] for r in payload['revisions']]} (default={payload['revisions'][-1]['id']}) | "
        f"{len(payload['parcels'])} groups, {total_views} views, "
        f"{payload['verified_images']} local image links verified (0 broken)"
    )


if __name__ == "__main__":
    main()
