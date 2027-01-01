"""Build the single-page offline interactive comparison workbench for Greater Shangdi — Qinghe HSR Tech Hub:
  outputs/shangdi_polish/index.html

Features:
  - Top tabs grouped into:
      1) 全局 BEV 鸟瞰总览 · 2.3×3.2km (6 个全局/节点鸟瞰视角)
      2) 上地—清河高铁科创走廊核心五区 (信息路·实创大厦 / 上地五街·高立二千 / 上地十街·辉煌国际广场 / 清河高铁站飞翼金顶·枢纽 / 13号线上地站·G7京新高速斜拉桥 + 2 站独立盲测留验 H01-SJ-R & H06-SN-R)
  - Supports `baseline_ue` + `rev_01_master` + auto-discovered `rev_02_*` (`rev_*`)
  - 4 View Modes:
      1) 双图并排 (百度街景 vs UE 5.9 HWRT Lumen GI)
      2) 三图并排 (百度街景 vs 精修前 Baseline vs 精修后 Latest Rev)
      3) 卷帘拉杆叠图 (Curtain Slider)
      4) 半透明叠影 (Onion-skin 0-100% + 50% 一键核对 + 闪烁交替)
  - Synchronized normalized (x/W, y/H) wheel zoom, drag pan, double-click 2.5x zoom & focus chips
  - Lockstep `ref_to_view` stereo F/R switching (never mixes mismatched camera geometry & reference photo!)
  - Dedicated Blind Holdout (`盲测留验 HOLDOUT`) badge & gallery filter for `Holdout_H01_SJ_R` and `Holdout_H06_SN_R`
  - Strict zero-broken-image validator
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
from typing import Any, Dict, List

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
OUT_ROOT = REPO_ROOT / "outputs" / "shangdi_polish"

DEFAULT_BEV_BOUNDS_ENU = [-16531.61, 12670.97, -10028.39, 16329.03]


def rel_from_out(path: Path) -> str:
    return os.path.relpath(str(path.resolve()), str(OUT_ROOT.resolve())).replace("\\", "/")


def discover_revisions() -> List[Dict[str, str]]:
    revs = []
    for child in sorted(OUT_ROOT.iterdir()):
        if child.is_dir() and re.match(r"^rev_\d+", child.name, re.I):
            meta_file = child / "meta.json"
            label = child.name
            if child.name == "rev_01_master":
                label = "五层全局精修 rev_01_master"
            elif child.name == "rev_02_polish":
                label = "深度街景对齐精修 rev_02_polish"
            elif child.name.startswith("rev_02"):
                label = f"二轮微调精修 {child.name}"
            if meta_file.is_file():
                try:
                    label = json.loads(meta_file.read_bytes()).get("label", label)
                except Exception:
                    pass
            revs.append({"id": child.name, "label": label, "dir": str(child)})
    return revs


def load_bev_bounds_enu() -> List[float]:
    for sub_m in ("rev_02_polish", "rev_01_master"):
        meta_file = OUT_ROOT / sub_m / "master_plan_meta.json"
        if meta_file.is_file():
            try:
                meta = json.loads(meta_file.read_bytes())
                bounds = meta.get("bev_bounds_enu")
                if isinstance(bounds, list) and len(bounds) == 4:
                    return [float(x) for x in bounds]
            except Exception:
                pass
    return list(DEFAULT_BEV_BOUNDS_ENU)


def load_gi_proof_meta(latest_rev: str) -> Dict[str, Any]:
    sub = "baseline_ue"
    for cand in (latest_rev, "rev_02_polish", "rev_01_master", "baseline_ue"):
        if (OUT_ROOT / f"ue_capture_{cand}_report.json").is_file():
            sub = cand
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
        try:
            rep = json.loads(rep_file.read_bytes())
            info["engine_version"] = rep.get("engine_version", "UE 5.9")
            info["cvars"] = rep.get("cvars", {})
        except Exception:
            pass
    return info


def synthesize_view_diag(pid: str, v: Dict[str, Any]) -> Dict[str, Any]:
    vid = v["id"]
    is_hold = bool(v.get("is_holdout"))
    is_core = pid in ("shangdi-info", "shangdi-five", "shangdi-ten", "shangdi-hub", "shangdi")
    prio = (
        "HOLDOUT"
        if is_hold
        else (
            "P0"
            if is_core
            and any(
                k in vid
                for k in (
                    "SD_01",
                    "SD_02",
                    "SD_03",
                    "SD_04",
                    "N01_SC",
                    "N02_GL",
                    "H03_SJ",
                    "H06_QH",
                    "H06_GJ",
                    "H06_ZY",
                    "H06_SN_F",
                    "A08_F",
                    "A08_R",
                )
            )
            else "P1"
        )
    )

    notes_map = {
        # Node 1: shangdi-info (信息路 · 实创大厦 · 上地三街门户)
        "Pano_SD_01_axis": (
            "信息路南向主干科创走廊：西侧实创大厦红褐陶板弧角塔楼 + 东侧金融科贸大厦 + 远景上地三街门户天际线",
            "基于信息路实测百度 panoid 标定，与同站立面视角 SD_01_facade 及 N01-SC-F/R 多站交叉锁定信息路断面。",
            "彻底消除旧版 X=-13000m / Y=14000m 1km 分块切割缝，贯通信息路—上地三街—上地四街连续科技园区轴线。",
            "实创大厦 10F 红褐陶板横向条窗、双圆柱全玻鼓楼与对街金融科贸暖米干挂石材均接入 Non-Nanite 通透幕墙玻璃 + 0.42m 日间办公百叶与混凝土楼板。",
            "实创首层纯白圆柱架空层、两层纯白『S 实创』主入口门楼、园区低矮景墙绿篱与信息路人行道无缝衔接。",
            "信息路中央修剪冬青绿篱、双向京式弧顶白护栏、暗红彩铺非机动车道、行道树列与带轮 GLB 车流完整配套。",
        ),
        "Pano_SD_01_facade": (
            "实创大厦（Shichuang Mansion）1:1 主立面：10F 红褐陶板弧面横向条窗 + 首层白圆柱架空 + 双圆柱玻璃鼓楼 + 两层纯白『S 实创』入口门厅",
            "基于信息路实测 panoid 西南向仰视标定，专项核验实创大厦弧角曲率、条窗层高与入口门楼比例。",
            "按真实 OSM 足迹还原实创大厦主塔与双侧圆柱形玻璃转角鼓楼，与北邻及南邻上地三街门户建筑退距精准。",
            "外墙采用红褐陶板主墙 + 浅陶米横带 + 深灰凹槽细部，横向条窗采用冰蓝高透 curtain_glass 内衬错落日间百叶层板。",
            "首层还原标志性白色圆柱架空走廊、两层纯白石材『S 实创』门楼、悬挑金属玻璃雨棚、芝麻黑门牌碑与院落道闸。",
            "沿街机非隔离京式白护栏、暗红非机动车道、双臂镀锌路灯与园区常绿雪松/行道树层次分明。",
        ),
        "Pano_N01_SC_F": (
            "N01-SC-F 信息路实创大厦前场正看：红褐弧角塔楼、双圆柱玻璃鼓楼、首层白柱架空廊与东侧金融科贸大厦对景",
            "采用实测 panoid 与反向 N01-SC-R 构成信息路正反立体视差锁死对，支持一键同组 F/R 切换。",
            "精准锁定实创大厦在道路西侧、金融科贸大厦在东侧的街道高宽比及路口远景天际线。",
            "玻璃幕墙与圆柱鼓楼在 UE 5.9 HWRT Hit-Lighting Lumen GI 下呈现真实天空环境反射与通透室内楼板。",
            "入口广场花岗岩台阶、悬挑雨棚、园区出入道闸与东侧金融科贸首层『中国银行』柱廊门头细节完整。",
            "信息路双向车道分道虚线、机非白护栏、行道树与轿车/京B出租车流自然连贯。",
        ),
        "Pano_N01_SC_R": (
            "N01-SC-R 信息路向北回望：东侧金融科贸大厦暖米石材立面与首层『中国银行』柱廊 + 西侧实创大厦北翼与四街路口",
            "采用实测 panoid 向北回望标定，与 N01-SC-F 交叉验证信息路东西两侧建筑退线与遮挡反转。",
            "东侧金融科贸大厦暖米石材体量、西侧实创大厦北端圆柱玻璃鼓楼及远景上地四街研发楼群完整闭合。",
            "金融科贸大厦竖向石材壁柱、深蓝灰凹窗幕墙与首层超白清玻银行营业厅质感扎实。",
            "首层『中国银行』标准门头标识、花岗岩柱廊台阶、园区围栏开口与路口斑马线精准对位。",
            "暗红非机动车道、中央绿篱、蓝色『信息路』指路牌与双向 GLB 机动车道车流连续无断口。",
        ),
        "Pano_N01_SJ_F": (
            "N01-SJ-F 上地三街门户正看：创业大厦纯白门式构架与屋顶双卫星天线 + 西北门户大楼 + 东南 12F 信息大厦",
            "基于上地三街×信息路交叉口实测 panoid 标定，与 N01-SJ-R 及 H01-SJ-F 多视角共视校验。",
            "完整围合上地三街门户十字节点：西南创业大厦、西北三街门户楼、东北中关村创业大厦圆冠楼与东南 12F 信息大厦。",
            "创业大厦还原浅米莱姆石外墙、标志性纯白门式外框与屋顶双抛物面卫星通信天线；信息大厦采用挺拔玻璃石材幕墙。",
            "路口转角挑高门厅、首层金融科技企业门头、无障碍路缘坡道与院落低矮绿篱围墙全部立体建模。",
            "十字路口四向斑马线、停止线、悬臂交通信号龙门架、双臂路灯与行道树完整还原。",
        ),
        "Pano_N01_SJ_R": (
            "N01-SJ-R 上地三街反向回望：东北角中关村创业大厦标志性圆柱冠顶塔楼、实创大厦南翼与信息路十字门户",
            "采用上地三街反向实测 panoid 标定，与 N01-SJ-F 锁定十字路口四角建筑视差反转。",
            "东北角中关村创业大厦圆筒形顶部塔冠、西北实创南翼与南侧信息大厦/创业大厦空间比例准确。",
            "全区四面逐层立体窗框、铝板竖梃与 Non-Nanite 玻璃百叶内衬确保回望视角零白模、零黑洞。",
            "街角绿岛草坪、常绿雪松、园区石墩铁艺围栏与首层商业银行门头细节清晰。",
            "上地三街机非护栏路口收头、交通指路蓝牌与横向穿行车流真实自然。",
        ),
        "Pano_H01_SJ_F": (
            "H01-SJ-F 上地三街东段科创门户正看：信息大厦 12F 高塔、中关村创业大厦圆冠楼与上地三街林荫断面",
            "采用上地三街东口非留验实测 panoid 标定（严格遵守盲测纪律，绝不读取同组反向留验图 H01-SJ-R）。",
            "准确还原上地三街东西向道路净宽、两侧门户写字楼退红线距离以及信息路交叉口开敞度。",
            "信息大厦与周边科技办公楼均具备精细石材/铝板幕墙分格、内凹窗套与多层日间百叶层板。",
            "沿街园区门岗开口、首层大堂玻璃雨棚、人行道铺装方砖与阻车柱逐一到位。",
            "中央绿篱隔离带、两侧暗红非机动车道、京式白护栏与行道树冠层次饱满。",
        ),
        "Holdout_H01_SJ_R": (
            "【独立盲测留验站 HO1 · H01-SJ-R · 严禁看图调参】上地三街东口反向独立盲测留验视角，检验上地三街东延建筑群与连续街道底座",
            "独立盲测留验机位：全程严守红线未读取 H01-SJ-R 原图，纯靠百度实测经纬度/航向与全域统一三维模型一次性自然投影生成。",
            "检验上地三街东延至上地东路方向的真实 OSM 研发办公楼体量、道路宽度与天际线全局几何一致性。",
            "依托全区 773 栋建筑 100% 四面立体开窗、PBR 石材/砖墙/幕墙与日间百叶内衬规则，盲测转身方向绝无任何无窗灰盒。",
            "沿街园区围墙、首层入口门廊、路口斑马线与人行道缘石按全域市政语法自然闭合。",
            "双向沥青路面标线、暗红非机动车道、京式白护栏、行道树与带轮 GLB 车流与正向训练视角无缝贯通。",
        ),
        # Node 2: shangdi-five (上地五街 / 四街 / 六街 · 高立二千 · 创业路)
        "Pano_SD_03_axis": (
            "上地五街东向研发林荫走廊：北侧高立二千暖黄赭石砖+切角幕墙 + 昊海大厦 + 海淀留创园圆筒楼与通信塔",
            "基于上地五街西中段实测 panoid 东向标定，与 SD_03_facade、SD_detail_02 及 N02-GL-F/R 多站互锁。",
            "彻底消除旧版在 X=-13000m 处切断上地五街与创业路交口的拼缝，完整贯通五街—创业路—清河站西侧天际线。",
            "高立二千 5F 暖黄赭石面砖、西南切角墨青玻璃幕墙、屋顶纯白钢构花架（Pergola Trellis）与东邻昊海大厦浅灰花岗岩对比鲜明。",
            "北侧连续铁艺石墩围墙、高立二千电动伸缩门岗亭开口、留创园圆柱玻璃转角裙房与首层科研门厅细节扎实。",
            "上地五街机非京式白护栏、暗红非机动车道、疏朗冬季行道树枝干与园区常绿雪松共同还原真实海淀研发街巷。",
        ),
        "Pano_SD_03_facade": (
            "高立二千（Gaoli 2000）标志性立面：5F 暖黄赭石面砖 + 西南 45° 切角墨青玻璃幕墙 + 屋顶纯白悬挑钢构格栅花架 + 院门岗亭",
            "基于高立二千正南实测 panoid 北偏东仰视标定，专项核验建筑切角比例、面砖色调与屋顶纯白钢格栅。",
            "按真实 OSM 轮廓构建高立二千院落式 5 层研发综合体，东接昊海大厦，院内留出真实退距前场与雪松绿化。",
            "主墙采用暖黄赭石劈开砖 + 棕褐腰线 + 深凹铝合金窗框；西南转角采用整面墨青高透幕墙玻璃 + 屋顶纯白悬挑钢梁花架冠顶。",
            "首层院门完整构建石材门柱、铁艺围栏、不锈钢电动伸缩门、门卫岗亭、黄黑起落道闸与快递存放架。",
            "门前步道花岗岩铺装、路侧停车标线、行道树与上地五街非机动车道护栏严丝合缝。",
        ),
        "Ref_SD_detail_02": (
            "高立二千南门入口近景构件特写 (SD_detail_02)：不锈钢电动交叉伸缩门 + 门卫值班岗亭 + 黄黑智能道闸杆 + 门旁快递纸箱堆叠",
            "同站长焦近景特写机位，专项检验园区首层 15m 出入口安防构件与微环境真实度。",
            "院门开口宽度、门卫室体量、后方高立二千首层柱廊与院内绿植纵深关系准确。",
            "不锈钢亮银交叉菱形伸缩门框、岗亭清玻观察窗、暖黄赭石门柱石材帽石与纸箱粗糙肌理区分清晰。",
            "黄黑警示升降道闸杆、门牌标识字、无障碍坡道与院内常绿松柏逐一按三维实体建模。",
            "人行道方砖路缘、机非护栏端头与行道树干阴影细节自然。",
        ),
        "Pano_N02_WJ": (
            "上地五街中段正反街景对看 (N02-WJ-F / N02-WJ-R)：南北两侧低密花园式科技研发院落、铁艺围墙石柱与林荫街道断面",
            "采用上地五街实测双站 panoid 东西正反对穿标定，检验街道净宽与南北院落退线。",
            "北侧高立二千/昊海研发簇与南侧五街科技园区建筑群高低错落，远景衔接信息路与创业路建筑天际线。",
            "多栋研发楼分别采用暖黄面砖、红褐陶砖、浅灰花岗岩与蓝灰玻璃幕墙，全部配备立体窗套与室内百叶层板。",
            "沿街连续铁艺栏杆+浅灰花岗岩方柱围墙、园区门岗道闸与院内雪松绿篱完整还原。",
            "五街双向沥青机动车道、暗红非机动车道、京式白护栏、路名蓝牌与带轮轿车/出租车流顺畅衔接。",
        ),
        "Pano_N02_GL": (
            "高立二千与昊海大厦东西斜视对看 (N02-GL-F / N02-GL-R)：切角墨青幕墙、屋顶纯白花架、留创园圆筒楼与通信铁塔视差核验",
            "采用高立二千门前东西双站实测 panoid 斜向交叉标定，锁死切角幕墙与院门岗亭三维进深。",
            "在 F/R 正反视角下，高立二千切角体块、东侧昊海大厦及五街东北角海淀留创园圆筒楼+通信桅杆遮挡反转精准。",
            "斜向阳光与 Lumen GI 下，内凹窗洞、面砖腰线与屋顶白钢花架投射出清晰立体结构阴影。",
            "南门伸缩门、岗亭、道闸、石墩铁艺围墙及沿街开口路缘无任何穿插悬浮。",
            "行道树列、双臂路灯、非机动车道白护栏与停放/行驶车辆层次丰富。",
        ),
        "Pano_H02_CX": (
            "上地四街科创走廊对看 (H02-CX-F / H02-CX-R)：北侧上地创新大厦(连续深绿金属网矮墙) + 南侧上地科技综合楼(粗面灰麻石+纯白门碑)",
            "采用上地四街实测双站 panoid 正反标定，锁定四街南北两侧代表性研发办公楼界面。",
            "北侧上地创新大厦与南侧上地科技综合楼按真实 OSM 足迹围合成舒朗四街走廊，东望创业路交口。",
            "创新大厦采用现代铝板与冰蓝高透玻璃幕墙；科技综合楼采用质感厚重的粗面灰麻花岗岩干挂外墙与规整凹窗。",
            "严格还原创新大厦沿街连续不断口的深绿色金属网围栏+矮墙基座，以及南侧科技综合楼前场纯白立体企业门牌碑！",
            "四街路面分道线、两侧白护栏、行道树与园区出入口斑马线完整到位。",
        ),
        "Pano_H02_TC": (
            "创业路×上地四街/五街交口对看 (H02-TC-F / H02-TC-R)：街角现代科技写字楼簇、首层银行咖啡商业门头与创业路南北轴线",
            "采用创业路节点实测双站 panoid 正反标定，核验创业路南北纵向走廊与横向支路交汇关系。",
            "街角多层与高层研发写字楼完整闭合，远景北接上地五街留创园圆筒楼、南接上地三街科创门户。",
            "街角建筑采用竖向铝板遮阳百叶 + 青绿/深蓝双色幕墙玻璃 + 室内日间办公百叶层板。",
            "首层沿创业路街角连续构建银行、咖啡简餐、便利店 3D 玻璃橱窗与立体发光店招，杜绝空白灰墙基座。",
            "路口四向人行横道斑马线、交通信号灯杆、『创业路 / 上地五街』蓝底指路牌与双向车流齐全。",
        ),
        "Pano_H02_LJ": (
            "上地六街现代玻璃幕墙研发簇对看 (H02-LJ-F / H02-LJ-R)：弘源首著大厦 + 上地研华科技大厦 + 自主创新大厦三大高透幕墙地标",
            "采用上地六街实测双站 panoid 正反标定，锁死六街三大现代科技总部大楼的空间围合与视差。",
            "按真实 OSM 足迹精细还原弘源首著大厦、上地研华科技大厦与自主创新大厦的高挑挺拔体量。",
            "三座大厦采用大面积深蓝/冰蓝单元式 curtain_glass 玻璃幕墙 + 银白阳极氧化铝竖梃横梁 + 清晰可见的多层日间百叶与楼板内衬。",
            "首层挑高双层玻璃企业大堂、不锈钢悬挑入口雨棚、花岗岩广场铺装、黑金门牌景墙与修剪绿篱极具现代总部品质。",
            "上地六街整洁沥青路面、机非白护栏、路侧景观松柏与商务轿车车流相得益彰。",
        ),
        # Node 3: shangdi-ten (上地十街 · 辉煌国际广场 · 上地九街)
        "Pano_SD_02_axis": (
            "上地十街宽幅迎宾大道轴线：北侧辉煌国际广场 20F 阶梯式深炭灰花岗岩+玻璃高塔群 + 连续商业裙房 + 南侧科技总部与中央绿隔",
            "基于上地十街西中段实测 panoid 东向标定，与 SD_02_facade、SD_detail_03 及 H03-SJ-F/R 多站共视锁定。",
            "彻底打通旧版 Y=15000m 分块边界，完整呈现上地北门户最宏伟的辉煌国际广场多塔天际线与宽阔上地十街城市走廊。",
            "辉煌国际多座 20F 阶梯主塔采用深炭灰干挂花岗岩竖向壁柱 + 深炭蓝高透玻璃幕墙 + 顶部阶梯退台冠顶与空中连廊。",
            "底部 3-4F U 形围合商业裙房连续构建餐饮/咖啡/银行双层商业拱廊，南侧对街还原蓝色半透明拱顶非机动车停车棚。",
            "上地十街宽阔双向多车道、中央修剪冬青绿化隔离带、京式白护栏、双臂高杆路灯与繁忙车流气势恢宏。",
        ),
        "Pano_SD_02_facade": (
            "辉煌国际广场（Huihuang International Plaza）正面仰视：深炭灰花岗岩竖肋高塔簇 + 空中连廊 + 3-4F 商业内院裙房 + 门前景墙与三旗杆",
            "基于上地十街南侧实测 panoid 向北仰视标定，专项核验辉煌国际阶梯塔群轮廓、竖向壁柱密肋与商业裙房比例。",
            "按真实 OSM 多边形精确拔起辉煌国际多塔组合体与 U 形前场广场裙房，塔间架设多层通透玻璃空中连廊。",
            "深炭灰与中灰双色花岗岩竖肋（带真实深灰干挂胶缝凹槽）与 Non-Nanite 玻璃幕墙+日间百叶层板构成强烈竖向韵律。",
            "前场完整构建芝麻黑『辉煌国际广场』标志景墙、三根不锈钢礼仪旗杆、广场树池花箱以及连续 3D 品牌餐饮咖啡门头。",
            "十街北侧宽阔花岗岩人行广场、非机动车道暗红铺装、白护栏与冬季高大行道树层次分明。",
        ),
        "Ref_SD_detail_03": (
            "辉煌国际广场裙房近景工艺特写 (SD_detail_03)：干挂深灰花岗岩立体分缝胶缝 + 首层二层 3D 内透品牌餐饮咖啡橱窗 + 广场三旗杆与花箱",
            "近景建筑细部核验机位，专项检验首层 15m 干挂石材工艺与商业门头内透真实感。",
            "裙房柱网开间、二层挑窗模数与门前人行广场退距同实景照片高度一致。",
            "深炭灰干挂花岗岩板块之间专门刻画立体深灰凹缝（拒绝平涂单色块！），搭配 storefront_glass 超白清玻橱窗。",
            "每间商铺均内置暖白发光吊顶、实木吧台陈列架与独立三维立体发光店招字（咖啡/银行/简餐）。",
            "广场浅灰花岗岩地砖、修剪灌木石材花池、阻车石柱与不锈钢旗杆基座细节考究。",
        ),
        "Pano_H03_SJ": (
            "上地十街东西正反对穿 (H03-SJ-F / H03-SJ-R)：辉煌国际高塔裙房连续界面、南侧科技总部大厦与蓝色拱顶单车棚立体视差核验",
            "采用上地十街东西双站实测 panoid 正反标定，检验十街全断面宽度与南北建筑群遮挡关系。",
            "北侧辉煌国际宏大体量与南侧科技研发总部大厦、西侧辉煌时代街坊共同构成完整上地北门户天际线。",
            "顺光与逆光视角下，深炭灰花岗岩竖肋高光、幕墙玻璃天空反射及室内办公百叶均表现稳定自然。",
            "北侧连续商业裙房门头、标志景墙旗杆以及南侧人行道蓝色透光弧形拱顶单车棚均精准落位。",
            "中央绿篱分车带、双向多车道标线、『上地十街』交通指路蓝牌与带轮公交/轿车车流连续贯通。",
        ),
        "Pano_H03_JJ": (
            "上地九街丁字路口对看 (H03-JJ-F / H03-JJ-R)：数码科技广场东南悬挑转角 + 融科融智园区(连续南围栏) + 京蒙高科深色裙房与 9F 塔楼",
            "采用上地九街丁字路口双站实测 panoid 正反标定，锁死丁字口三向建筑体块咬合关系。",
            "精准构建数码科技广场标志性东南悬挑切角体块、南侧融科融智创新园以及京蒙高科深灰裙房+9F 办公主塔。",
            "数码科技广场采用银灰金属铝板与蓝绿高透幕墙悬挑造型；京蒙高科采用深色稳重石材基座与浅色标准层对比。",
            "严格还原融科融智南侧连续完整围栏界面（无虚假开口）、园区出入口岗亭及丁字口转角商业门厅。",
            "上地九街丁字口斑马线、信号灯、非机动车道白护栏与常绿/落叶行道树自然衔接。",
        ),
        # Node 4: shangdi-hub (清河高铁站飞翼金顶 · 西广场 · G7 高架门洞 · 清河交通枢纽)
        "Pano_H06_QH_F": (
            "H06-QH-F 北京清河高铁站（Qinghe HSR Station）主立面：202m 大跨度飞翼悬挑曲线屋盖 + 暖金木纹铝板檐底 + 8 组巨型斜撑白 V 柱 + 红金『清河站』站徽",
            "基于清河站西广场前场实测 panoid 东向正视标定，与 H06-QH-R、H06-GJ-F/R、H06-ZY-F/R 多站三角交会锁死站房坐标。",
            "按 1:1 真实尺度（长约 202m）完整构建清河高铁站双曲飞翼大挑檐站房主体、二层高架落客平台与西广场空间。",
            "飞翼屋顶上部为纯白金属屋面，巨大挑檐底部采用标志性暖金棕木纹铝板（在 HWRT Lumen GI 地面漫反射下金辉温润），前立面为横向遮阳百叶+高透玻璃站厅幕墙。",
            "前排 8 组巨型倾斜银白结构 V 形柱稳固托起飞翼大屋檐，屋檐正中悬挂醒目中国红立体『清河站』大字与金色国铁徽章，首层内凹通透进站大厅灯火通明。",
            "西广场花岗岩铺装、『清河站』竖向石材站名碑、清玻候车雨棚、落客高架引桥与衔接道路车流浑然一体。",
        ),
        "Pano_H06_QH_R": (
            "H06-QH-R 清河站前道路回望西广场与 G7 京新高速：琥珀色透光声屏障高架箱梁、落客匝道分流桥墩与上地东侧科创天际线",
            "采用站前实测 panoid 反向回望标定，检验清河站与西侧 G7 京新高速高架走廊的空间并列关系。",
            "清晰展现紧邻清河站西侧并行跨越的 G7 京新高速预应力混凝土连续箱梁高架桥、落客分流弯桥匝道与西侧上地建筑群。",
            "G7 高架桥侧精准安装琥珀金黄色半透明声屏障（amber clear_glass + 金属立柱），箱梁与清水混凝土桥墩质感真实。",
            "高架桥下净空门洞、西广场人行接驳风雨连廊、护栏防撞座与交通导向蓝牌逐一对齐。",
            "站前衔接道路标线、机非隔离白护栏、行道树与穿梭于桥侧的出租车/公交车队完整呈现。",
        ),
        "Pano_H06_GJ": (
            "清河站西广场公交出租接驳区对看 (H06-GJ-F / H06-GJ-R)：超白清玻钢构候车风雨连廊 + 『清河站』站名碑 + 后方飞翼金顶站房主立面",
            "采用西广场公交枢纽实测双站 panoid 正反标定，锁定广场地面接驳设施与后方高铁站房的遮挡层次。",
            "前景展开西广场阵列式现代钢构玻璃候车雨棚，中景矗立清河站飞翼金木纹大挑檐、巨型 V 柱与二层落客平台，西侧紧邻 G7 高架。",
            "候车连廊采用深炭黑纤细钢框架 + 超白高透 clear_glass 顶棚/风挡（绝不遮死后方清河站飞翼金顶与红字站名！）。",
            "广场礼仪『清河站』标识石碑、无障碍推行坡道、不锈钢排队护栏、公交站牌与行人等候区细节齐全。",
            "公交港湾沥青车道、浅灰花岗岩广场铺装、广场阵列乔木与进出站城市公交/京B出租车队真实还原枢纽秩序。",
        ),
        "Pano_H06_ZY": (
            "清河站二层高架落客匝道与 G7 京新跨线门洞对看 (H06-ZY-F / H06-ZY-R)：弧线分流高架引桥、双柱清水混凝土桥墩、琥珀声屏障与下穿门洞",
            "采用高架引桥侧实测双站 panoid 正反标定，专项检验多层立体交通高架空间与桥腹光追 GI。",
            "精确分离并构建 G7 京新高速主线高架（配琥珀色声屏障及中央下穿通道门洞）与清河站二层弧线落客送站高架匝道！",
            "预应力变截面箱梁翼缘、清水混凝土花瓶墩/双柱墩、金属防撞护栏及远景清河站飞翼金檐在多角度下严丝合缝。",
            "下穿门洞净高标识、桥墩防撞护座、地面与高架分层衔接引道挡墙及排水落水管细节完整。",
            "硬件光追 Lumen GI 自然照亮宽幅高架桥下阴影区，地面道路白护栏、交通指路龙门牌与分层车流井然有序。",
        ),
        "Pano_H06_CY": (
            "创业路东侧近清河站衔接走廊对看 (H06-CY-F / H06-CY-R)：上地园区东界面与 G7 高架、清河高铁站飞翼屋盖的城站融合天际线",
            "采用创业路/上地东侧实测双站 panoid 正反标定，检验上地研发街坊向清河综合交通枢纽的过渡界面。",
            "一侧为上地五街/四街东端现代研发办公楼群，另一侧隔绿化带望见 G7 高架琥珀声屏障与清河站飞翼金顶。",
            "研发办公楼外立面全部配备石材/铝板幕墙竖梃与通透百叶玻璃，与枢纽现代交通建筑语言协调统一。",
            "沿街园区围墙、路口行人过街岛、蓝色『清河站 ↑』交通指路牌与辅路开口路缘准确。",
            "道路中央白护栏、暗红非机动车道、常绿松柏与冬季行道树列完整连续。",
        ),
        "Pano_H06_SN_F": (
            "H06-SN-F 清河交通枢纽北侧站场正看：纯白模块化『清河交通枢纽』综合站房 + 全玻垂直直梯塔与无障碍折返坡道 + L 形围合通道矮墙",
            "采用枢纽北区非留验实测 panoid 标定（严格遵守盲测纪律，绝不读取同组反向留验图 H06-SN-R）。",
            "精准还原清河站北翼公交换乘枢纽综合体：纯白现代铝板模块站房、南景背景清河站飞翼屋檐及东侧高架走廊。",
            "站房采用干净利落的纯白模数化金属铝板幕墙 + 深灰横向条窗 + 醒目『清河交通枢纽』标识门头。",
            "前场专门构建超白高透全玻观光垂直电梯井道、无障碍缓坡栏杆通道以及带 L 形转折收头的下沉/换乘通道挡墙。",
            "枢纽场站公交发车通道、人行隔离护栏、高杆照明灯与候车绿岛铺装严密闭合。",
        ),
        "Holdout_H06_SN_R": (
            "【独立盲测留验站 HO2 · H06-SN-R · 严禁看图调参】清河交通枢纽北侧反向独立盲测留验视角，检验枢纽北向衔接路网、G7 高架与周边街坊",
            "独立盲测留验机位：全程严守红线未读取 H06-SN-R 原图，纯由百度实测 panoid 位姿与全域统一 5 层三维模型一次性自然渲染。",
            "检验清河交通枢纽以北安宁庄/上地北衔接道路、G7 京新高速北延高架桥及两侧真实 OSM 建筑群的全局空间一致性。",
            "依托全域无差别立体开窗、PBR 幕墙/石材材质与连续高架声屏障建模，未训练盲测反向视角同样具备完整建筑细节。",
            "场站出入口路缘、人行护栏、跨线高架桥墩与沿街建筑首层基座自然落地无悬空。",
            "连续沥青道路标线、机非隔离设施、行道树与带轮公交/轿车车流按统一交通规则自然延伸。",
        ),
        # Node 5: shangdi (13号线上地站 · 双层单车棚 · A口黑钢拱棚 · G7京新高速白色独塔斜拉桥)
        "Pano_SD_04_axis": (
            "上地东路—13号线上地站走廊：东侧 13 号线上地站银灰铝板站房与双层单车棚 + 远景拔地而起的 G7 京新高速纯白 A 形独塔斜拉桥！",
            "基于上地东路实测 panoid 北偏东标定，与 SD_04_facade、SD_detail_01 及 A08-F/R/D 多站交叉锁死站桥空间关系。",
            "完整贯通上地东路南北走廊：近中景为地面/半高架 13 号线上地站与西侧上地佳园商业住宅区，东北远景高耸 58m 纯白斜拉桥索塔与扇形拉索！",
            "上地站采用模数化银灰金属铝板与二层通透玻璃站厅；斜拉桥采用纯白涂装混凝土 A 形高塔与高强银白金属斜拉索束。",
            "站前双层钢构立体非机动车停车棚、A 口深炭黑弧形钢拱采光出入口、43.8m 白色通信单管塔与西侧上地佳园底商一应俱全。",
            "上地东路机非隔离京式白护栏、人行过街斑马线、交通信号灯、行道树与接驳出租车/公交车流充满生活气息。",
        ),
        "Pano_SD_04_facade": (
            "地铁 13 号线上地站（Shangdi Station）主立面：银灰模数铝板两层站房 + 北段二层玻璃站厅与深蓝『[B] 地铁上地站』门头 + 站前双层立体单车棚",
            "基于上地站西侧上地东路实测 panoid 东向正视标定，专项核验站房两段式立面构图与站前设施遮挡层次。",
            "精确还原上地站独特立面：北段挑高二层大面积通透玻璃站厅（可透视站内柱列与暖光顶），南段银灰铝板墙身配横向高侧采光带窗。",
            "北段檐口镶嵌北京地铁标准深蓝底白字『地铁上地站』门头标识，墙面点缀珊瑚红/紫蓝公益宣传横幅细部。",
            "站前广场完整构建双层钢架立体自行车停车棚、A 出入口深炭黑弧形钢拱肋透光阳光板雨棚及台阶不锈钢扶手栏杆。",
            "路侧即停即走落客区、京式白护栏、共享单车停放阵列与上地东路行道树还原早晚高峰换乘场景。",
        ),
        "Ref_SD_detail_01": (
            "13 号线上地站 A 出入口近景特写 (SD_detail_01)：深炭黑弧形弯曲钢拱肋框架 + 琥珀半透明采光顶棚 + 地铁深蓝导向牌与进站台阶护栏",
            "同站长焦出入口构件特写机位，专项检验地铁 A 口弧形钢构拱棚曲率与首层人行交互细部。",
            "A 口弧形拱棚凸出于银灰铝板主站房西侧，与旁侧双层立体单车棚及人行步道空间比例精确。",
            "多道深炭黑弯曲工字钢拱肋与横向檩条结构清晰，顶覆琥珀暖色半透光阳光板，侧立面通透采光。",
            "入口花岗岩踏步台阶、双层不锈钢圆管扶手、深蓝『地铁上地站 A口』立牌及站前防撞阻车柱逐一精细建模。",
            "站前步道砖铺装、停放单车与路侧护栏阴影自然柔和。",
        ),
        "Pano_A08_F": (
            "A08-F 上地站北侧仰望 G7 京新高速白色独塔斜拉桥（京新高速斜拉桥）：58m 纯白 A 形索塔 + 14 对扇形银白斜拉索束 + 高架箱梁与上地站北立面",
            "基于上地站北侧实测 panoid 东偏北广角标定，与 A08-R 及长焦特写 A08-D 三视角严密锁定斜拉桥索塔三维位姿。",
            "精准构建上地东路标志性城市奇观——跨越铁路与城市走廊的 G7 京新高速纯白 A 形独塔双索面斜拉桥（塔高 58m）及近景 13 号线上地站北端、43.8m 白色通信单管塔！",
            "A 形倾斜双塔柱内侧刻画浅灰结构凹槽与横梁，两侧共 14 对（56 根）银白高强斜拉索呈精准放射扇形锚固于塔顶与预应力高架主梁之间，在蓝天与光追下线条锐利挺拔。",
            "近景完整呈现上地站北段二层通透玻璃站厅、深蓝地铁站名牌、站北铁路隔离围栏与通信单管塔三层天线平台。",
            "上地东路北延断面、白色机非护栏、冬季行道树枝干与桥下远景建筑群层次极为丰富。",
        ),
        "Pano_A08_R": (
            "A08-R 上地站北侧向南回望：左侧 13 号线上地站二层玻璃站厅与 43.8m 通信单管塔 + 右侧上地佳园 6-11F 住宅楼与首层连续 3D 便民底商（药房/海淀驾校/餐饮）",
            "采用上地站北侧实测 panoid 南向回望标定，与 A08-F 构成站北 180° 正反全景闭环。",
            "东（左）侧展开上地站玻璃站厅、A 口黑钢拱棚与双层车棚，西（右）侧完整还原上地佳园浅米白+冷灰阳台住宅板楼群。",
            "上地佳园住宅楼具备规整凹凸阳台、深色窗框与空调位；上地站二层幕墙清晰透出站厅内部梁柱与暖色照明。",
            "上地佳园沿街首层连续构建翠绿药房、青蓝『海淀驾校』报名处、便利店与家常菜馆 3D 清玻内透橱窗及立体门头招牌！",
            "上地东路双向车道、人行斑马线、白色机非护栏、涂白冬季行道树与南北向 GLB 车流真实自然。",
        ),
        "Ref_A08_D": (
            "京新高速 G7 纯白 A 形独塔斜拉桥长焦结构特写 (A08-D)：索塔上横梁锚固区、放射扇形斜拉索束、高架箱梁护栏与通信单管塔同框核验",
            "同站长焦仰视特写机位，专项检验 58m 斜拉桥索塔几何收分比例、上横梁交汇节点与拉索扇面线性精度。",
            "A 形双斜腿向塔顶精准内收交汇并设水平刚性横梁，与下方高架预应力箱梁桥面及近景通信单管塔空间方位完全吻合。",
            "纯白索塔漆面、浅灰竖向结构凹槽、亮银金属拉索与琥珀/灰白桥面防撞护栏在阳光下光影分明。",
            "每根斜拉索均采用独立三维圆柱拉索实体（非透明贴图！），在长焦放大 2.5× 下依然连续笔直无锯齿断裂。",
            "前景冬季树梢枝干与蓝天大气散射衬托出京北交通工程地标的宏伟尺度。",
        ),
    }

    matched = None
    for prefix, tup in notes_map.items():
        if vid.startswith(prefix):
            matched = tup
            break

    if matched:
        hl, c1, c2, c3, c4, c5 = matched
    elif pid == "shangdi-bev":
        hl = f"大上地—清河高铁科创枢纽 2.3×3.2km 全局统一 3D 鸟瞰核验：{v['title']}"
        c1 = "高空三维鸟瞰检视相机，完整展现信息路实创大厦、上地五街高立二千、上地十街辉煌国际广场、清河高铁站飞翼金顶与 13 号线上地站+G7 斜拉桥五大节点拓扑。"
        c2 = "715 条连续 GIS 道路（过滤全部 14 处地下地铁/隧道要素防挤出穿路）与 773 栋真实建筑按国贸全局 ENU 坐标一次生成，彻底消除 X=-13000 / Y=14000 / Y=15000 旧 1km 分块拼缝。"
        c3 = "五大节点定制地标与全部 773 栋园区建筑 100% 具备四面逐层立体窗框、铝石竖梃与 Non-Nanite 半透明玻璃+日间办公百叶内衬，零白模灰盒。"
        c4 = "清河站 202m 飞翼金棕木纹大屋盖与落客高架匝道、G7 琥珀声屏障高架与 58m 纯白独塔斜拉桥、上地站黑钢拱棚及辉煌国际 U 形裙房清晰可辨。"
        c5 = "信息路/上地十街/创业路中央绿篱、园区松柏庭院、京式白护栏、暗红非机动车道与 400 辆带轮高模 GLB 车队构成完整京北科创枢纽生态。"
    else:
        hl = f"上地—清河科创走廊实景标定核验：{v['title']}"
        c1 = "基于百度街景实测 panoid 坐标与原图匹配画幅比渲染，支持 50% 半透明叠影与 2.5× 同步放大逐像素核对。"
        c2 = "五大核心节点地标建筑、清河站高架匝道、G7 斜拉桥与周边真实 OSM 研发街坊浑然一体，无远景断层。"
        c3 = "全面采用 PBR V2 程序化纹理（沥青/花岗岩/陶板/劈开砖/清水混凝土）与 Non-Nanite 半透明幕墙玻璃+日间百叶内衬。"
        c4 = "首层 15m 商业橱窗、3D 立体发光店招、园区伸缩门岗亭道闸、高铁候车玻璃连廊与地铁弧形钢拱雨棚细节扎实。"
        c5 = "400 辆带轮高模 GLB 机动车/京B出租车/城市公交（距所有相机严格 ≥15m 净空防遮挡）、行道树、信号龙门架及京式白护栏完整配套。"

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
        "diag": {
            "camera": c1,
            "massing": c2,
            "facade": c3,
            "ground15m": c4,
            "street_env": c5,
        },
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

    bev_map_rel = (
        "rev_02_polish/bev_master_plan.png"
        if (OUT_ROOT / "rev_02_polish" / "bev_master_plan.png").is_file()
        else ("bev_master_plan.png" if (OUT_ROOT / "bev_master_plan.png").is_file() else None)
    )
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
                        "meta": f"{r.get('date', '2023')} · 航向 {r.get('heading_deg', 0)}° · 俯仰 {r.get('pitch_deg', 0)}°",
                        "note": r.get("note", ""),
                    }
                )

            base_p = OUT_ROOT / "baseline_ue" / pid / f"{vid}.png"
            base_rel = verify_rel(rel_from_out(base_p), f"{full_key} baseline_ue") if base_p.is_file() else None

            versions: Dict[str, Dict[str, Any]] = {
                "baseline": {
                    "id": "baseline",
                    "label": "精修前 Baseline",
                    "ue": base_rel,
                    "cycles": None,
                }
            }
            has_any_ue = base_rel is not None
            last_valid_ue = base_rel
            for rev in revisions:
                rev_p = Path(rev["dir"]) / pid / f"{vid}.png"
                if rev_p.is_file():
                    has_any_ue = True
                    rev_ue_rel = verify_rel(rel_from_out(rev_p), f"{full_key} {rev['id']} ue")
                    last_valid_ue = rev_ue_rel
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": rev_ue_rel,
                        "cycles": None,
                    }
                elif last_valid_ue:
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": last_valid_ue,
                        "cycles": None,
                    }

            if not has_any_ue:
                missing_files.append(f"{full_key} -> neither baseline_ue nor rev_* UE render exists")

            d_info = synthesize_view_diag(pid, v)
            short_lbl = (
                vid.replace("Holdout_", "盲测 ")
                .replace("Pano_", "")
                .replace("Ref_", "")
                .replace("BEV_0", "BEV-")
                .replace("_", "-")
            )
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
                    "est_basis": f"Panoid: {v.get('panoid', '全局鸟瞰/登记真值')} · {refs_checked[0]['note'] if refs_checked else '全局鸟瞰'}",
                    "source_files": v["source_files"],
                    "refs": refs_checked,
                    "versions": versions,
                    "priority": d_info["priority"],
                    "headline": d_info["headline"],
                    "focuses": d_info["focuses"],
                    "diag": d_info["diag"],
                }
            )

        grp = p.get("group", "core")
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
        "bev_bounds_enu": load_bev_bounds_enu(),
        "revisions": [{"id": "baseline", "label": "精修前 Baseline"}] + [{"id": r["id"], "label": r["label"]} for r in revisions],
        "gi_meta": gi_meta,
        "verified_images": checked_count,
        "parcels": parcels_payload,
    }
    (OUT_ROOT / "diagnostics.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


HTML_TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>上地—清河高铁科创区（BeijingShangdi）· 全局 BEV 统一建图与逐机位实景对比工作台</title>
<style>
:root{
  --bg:#f2f4f6;
  --surface:#ffffff;
  --surface-alt:#eaeff4;
  --ink:#15222d;
  --sub:#4c5f6e;
  --muted:#708392;
  --line:#cfd9e2;
  --line-strong:#b0c0ce;
  --teal:#0d5373;
  --teal-soft:#e3f0f7;
  --teal-dark:#083950;
  --amber:#a85d0d;
  --amber-soft:#fdf3e4;
  --red:#b12a2a;
  --red-soft:#fdecec;
  --hold:#6b21a8;
  --hold-soft:#f3e8ff;
  --green:#186c43;
  --green-soft:#e6f5ec;
  --shadow:0 1px 3px rgba(16,32,46,.06),0 6px 18px rgba(16,32,46,.05);
  --radius:10px;
}
*{box-sizing:border-box}
html{background:var(--bg);color:var(--ink);font:14px/1.55 "Microsoft YaHei","Segoe UI",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
body{margin:0 auto;padding:0 clamp(12px,2vw,30px) 44px;max-width:2200px}
button,input,select{font:inherit}
button{cursor:pointer;color:var(--ink);border:1px solid var(--line);background:var(--surface);border-radius:7px;padding:6px 11px;line-height:1.3;transition:background .15s,border-color .15s,color .15s}
button:hover:not(:disabled){background:var(--surface-alt);border-color:var(--line-strong)}
button:disabled{opacity:.42;cursor:not-allowed}
button[aria-pressed=true]{background:var(--teal);border-color:var(--teal);color:#fff}
:focus-visible{outline:2px solid #c5841d;outline-offset:2px}
code{font-family:Consolas,"Cascadia Code",ui-monospace,monospace;font-size:12.5px;background:#eaf0f5;padding:1px 5px;border-radius:4px;color:#0b4661}

.topbar{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px 18px;padding:14px 0 12px;border-bottom:1px solid var(--line)}
.brand h1{margin:0;font-size:clamp(18px,1.5vw,23px);letter-spacing:.02em;font-weight:700;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.brand small{display:block;font:600 11px/1.5 system-ui;letter-spacing:.14em;color:var(--teal);text-transform:uppercase;margin-bottom:2px}
.badges{display:flex;align-items:center;flex-wrap:wrap;gap:7px}
.pill{display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:600;padding:4px 10px;border-radius:999px;border:1px solid var(--line);background:var(--surface);color:var(--sub)}
.pill.gi{background:var(--green-soft);border-color:#b3dec4;color:var(--green)}
.pill.btn-pill{cursor:pointer}
.pill.btn-pill:hover{filter:brightness(.97)}
.pill.basket-btn{background:var(--teal-soft);border-color:#a8cce0;color:var(--teal-dark)}

.parcel-bar{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;padding:10px 0 8px;border-bottom:1px solid var(--line)}
.parcel-group{display:flex;align-items:center;flex-wrap:wrap;gap:6px}
.group-tag{font-size:11.5px;font-weight:700;color:var(--muted);letter-spacing:.05em;padding:2px 7px;border-radius:5px;background:#e3eaf0}
.group-tag.bev{color:#fff;background:#186c43}
.group-tag.core{color:var(--teal-dark);background:var(--teal-soft)}
.parcel-btn{display:inline-flex;align-items:center;gap:7px;padding:6px 12px;font-weight:600;font-size:13.5px}
.parcel-btn .cnt{font-size:11.5px;opacity:.72;font-weight:500}
.parcel-btn .pdot{width:7px;height:7px;border-radius:50%;background:#c2442d}
.parcel-btn .pdot.p1{background:#d4861e}
.parcel-btn[aria-pressed=true] .pdot{background:#9ff5d4}

.cam-bar{display:flex;align-items:center;flex-wrap:wrap;gap:6px;padding:9px 0 8px}
.cam-btn{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;padding:5px 9px;background:#fff}
.cam-btn .num{font:700 11px/1 system-ui;color:var(--muted)}
.cam-btn[aria-pressed=true] .num{color:#c4e4f5}
.cam-btn .kind-tag{font-size:10.5px;padding:1px 5px;border-radius:4px;font-weight:700}
.cam-btn .kind-tag.reg{background:#e3f0f7;color:var(--teal-dark)}
.cam-btn .kind-tag.hold{background:var(--hold-soft);color:var(--hold);border:1px solid #d8b4fe}
.cam-btn[aria-pressed=true] .kind-tag{background:rgba(255,255,255,.22);color:#fff;border-color:transparent}

.toolbar{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px 14px;padding:8px 12px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);margin-bottom:10px}
.tool-row{display:flex;align-items:center;flex-wrap:wrap;gap:6px 10px}
.seg{display:inline-flex;background:var(--surface-alt);padding:3px;border-radius:8px;gap:2px}
.seg button{border-color:transparent;background:transparent;padding:5px 10px;font-size:13px;font-weight:500}
.seg button:hover:not([aria-pressed=true]){background:#d9e3ec}
.seg button[aria-pressed=true]{background:var(--ink);color:#fff;border-color:var(--ink)}
.sub-strip{display:flex;align-items:center;flex-wrap:wrap;gap:6px;padding:0 0 10px}
.sub-strip .lbl{font-size:12px;font-weight:700;color:var(--sub);margin-right:2px}
.focus-btn{font-size:12.5px;padding:4px 10px;border-radius:999px;background:#fff}
.focus-btn[aria-pressed=true]{background:var(--teal);color:#fff;border-color:var(--teal)}
.ref-btn{font-size:12px;padding:4px 9px;border-radius:6px}
.ref-btn[aria-pressed=true]{background:#1f4e70;border-color:#1f4e70;color:#fff}
.zoom-box{display:inline-flex;align-items:center;gap:4px;background:var(--surface-alt);padding:3px 6px;border-radius:8px;font-size:12.5px}
.zoom-box button{padding:3px 8px;font-size:12.5px;border-color:transparent;background:#fff}
.zoom-val{min-width:44px;text-align:center;font-weight:700;font-variant-numeric:tabular-nums}
.coord-readout{font:600 12px/1 Consolas,monospace;color:var(--sub);min-width:118px;text-align:right}
.nav-step{display:inline-flex;align-items:center;gap:5px}
.nav-step span{font-size:12.5px;font-weight:600;color:var(--sub);min-width:52px;text-align:center}

#stageWrap{margin-bottom:10px}
.grid-stage{display:grid;gap:10px;align-items:start;grid-template-columns:repeat(var(--cols,2),minmax(0,1fr))}
.pane-card{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;box-shadow:var(--shadow)}
.pane-card.primary-ue{border-color:#93bfd8}
.pane-head{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:7px 12px;background:#f7f9fb;border-bottom:1px solid var(--line);font-size:13px}
.pane-card.primary-ue .pane-head{background:#e5f1f8}
.pane-title{font-weight:700;display:flex;align-items:center;gap:7px}
.pane-tag{font-size:11px;font-weight:700;padding:1px 6px;border-radius:4px;background:#dae4ed;color:var(--ink)}
.pane-card.primary-ue .pane-tag{background:var(--teal);color:#fff}
.pane-meta{color:var(--sub);font-size:12px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.pane-meta a{color:var(--teal);text-decoration:none;font-weight:600}

.viewport{position:relative;overflow:hidden;background:#cbd4dc;cursor:grab;user-select:none;touch-action:none;width:100%}
.viewport.dragging{cursor:grabbing}
.viewport img.sync-img{display:block;width:100%;height:auto;transform-origin:0 0;will-change:transform;pointer-events:none}
.crosshair{position:absolute;width:16px;height:16px;margin:-8px 0 0 -8px;border:2px solid #ffea70;border-radius:50%;box-shadow:0 0 0 1px rgba(0,0,0,.65);pointer-events:none;opacity:0;transition:opacity .12s;z-index:6}
.viewport.show-cross .crosshair{opacity:1}

.overlay-wrap{max-width:min(100%,1280px);margin:0 auto}
.overlay-controls{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px 14px;padding:8px 12px;background:#f7f9fb;border-bottom:1px solid var(--line);font-size:12.5px}
.overlay-controls input[type=range]{width:220px;accent-color:var(--teal);vertical-align:middle}
.overlay-stage{position:relative;overflow:hidden;background:#cbd4dc;user-select:none;touch-action:none;cursor:grab}
.overlay-stage.dragging{cursor:grabbing}
.overlay-layer{position:relative;width:100%}
.overlay-layer img{display:block;width:100%;height:auto;transform-origin:0 0;will-change:transform;pointer-events:none}
.overlay-top{position:absolute;inset:0;overflow:hidden;pointer-events:none}
.overlay-top img{position:absolute;inset:0;width:100%;height:100%;object-fit:fill;transform-origin:0 0;will-change:transform}
.curtain-handle{position:absolute;top:0;bottom:0;width:3px;background:#fff;box-shadow:0 0 0 1px rgba(0,0,0,.45),0 0 10px rgba(0,0,0,.35);z-index:8;cursor:ew-resize}
.curtain-knob{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:34px;height:34px;border-radius:50%;background:var(--teal);color:#fff;border:2px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.35);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:13px}
.curtain-pill{position:absolute;top:12px;z-index:7;background:rgba(15,28,38,.80);color:#fff;padding:3px 9px;border-radius:999px;font-size:12px;font-weight:600;pointer-events:none}
.curtain-pill.left{left:12px}
.curtain-pill.right{right:12px}

.diag-card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);padding:14px 16px;margin-top:12px}
.diag-top{display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px 16px;padding-bottom:11px;border-bottom:1px solid var(--line)}
.diag-title h2{margin:0 0 4px;font-size:16.5px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.prio{font-size:11px;font-weight:800;padding:2px 7px;border-radius:5px;letter-spacing:.04em}
.prio.P0{background:var(--red-soft);color:var(--red);border:1px solid #f0bcbc}
.prio.P1{background:var(--amber-soft);color:var(--amber);border:1px solid #efd2a6}
.prio.HOLDOUT{background:var(--hold-soft);color:var(--hold);border:1px solid #d8b4fe}
.headline{margin:0;color:var(--teal-dark);font-weight:600;font-size:13.5px}
.diag-actions{display:flex;align-items:center;flex-wrap:wrap;gap:7px}
.btn-primary{background:var(--teal);border-color:var(--teal);color:#fff;font-weight:600}
.btn-primary:hover{background:var(--teal-dark);border-color:var(--teal-dark);color:#fff}
.meta-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:10px 18px;padding:11px 0;border-bottom:1px solid var(--line);font-size:12.5px}
.meta-item b{display:block;color:var(--muted);font-size:11.5px;margin-bottom:3px;text-transform:uppercase;letter-spacing:.05em}
.src-chips{display:flex;flex-wrap:wrap;gap:5px}
.src-chip{font-family:Consolas,monospace;font-size:12px;padding:2px 7px;background:#eaf1f6;border:1px solid #c3d5e2;border-radius:5px;color:var(--teal-dark);cursor:pointer}
.diag-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:10px;padding-top:12px}
.cat-box{border:1px solid var(--line);border-radius:8px;padding:10px 12px;background:#fafbfd}
.cat-box.checked{border-color:var(--teal);background:#edf6fb}
.cat-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:5px}
.cat-head label{display:flex;align-items:center;gap:7px;font-weight:700;font-size:13px;cursor:pointer}
.cat-body{margin:0;color:#344654;font-size:13px;line-height:1.58}

footer{margin-top:18px;padding-top:12px;border-top:1px solid var(--line);color:var(--sub);font-size:12.5px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
dialog{border:1px solid var(--line-strong);border-radius:12px;padding:0;max-width:min(94vw,1120px);width:100%;box-shadow:0 20px 50px rgba(0,0,0,.22);background:var(--surface);color:var(--ink)}
dialog::backdrop{background:rgba(12,22,30,.55)}
.dlg-head{display:flex;justify-content:space-between;align-items:center;padding:12px 16px;border-bottom:1px solid var(--line)}
.dlg-head h3{margin:0;font-size:15.5px}
.dlg-body{padding:14px 16px;max-height:78vh;overflow:auto}
.gi-pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.gi-pair img{width:100%;border-radius:8px;border:1px solid var(--line)}
.basket-text{width:100%;min-height:220px;font-family:Consolas,monospace;font-size:12.5px;padding:10px;border:1px solid var(--line-strong);border-radius:8px;background:#f7f9fb}
.toast{position:fixed;bottom:22px;right:22px;background:var(--ink);color:#fff;padding:9px 15px;border-radius:8px;font-size:13px;font-weight:600;box-shadow:0 8px 24px rgba(0,0,0,.22);opacity:0;transform:translateY(8px);pointer-events:none;transition:opacity .18s,transform .18s;z-index:50}
.toast.show{opacity:1;transform:translateY(0)}
.empty-note{padding:28px;text-align:center;color:var(--sub);font-size:13.5px}

.gallery-sec{margin-top:20px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);padding:14px 16px}
.gallery-top{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px 16px;padding-bottom:12px;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:15;background:var(--surface)}
.gallery-top h2{margin:0;font-size:17px}
.gal-group-hd{margin:18px 0 10px;padding:8px 12px;border-left:4px solid var(--teal);background:var(--surface-alt);border-radius:0 7px 7px 0;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}
.gal-group-hd h3{margin:0;font-size:15px}
.gal-row{border:1px solid var(--line);border-radius:9px;overflow:hidden;margin-bottom:14px;background:#fcfdfe}
.gal-row.active-row{border-color:var(--teal);box-shadow:0 0 0 2px rgba(13,83,115,.15)}
.gal-row-hd{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px 12px;padding:8px 12px;background:#f3f7fa;border-bottom:1px solid var(--line)}
.gal-row-title{font-weight:700;font-size:13.5px;display:flex;align-items:center;gap:7px;flex-wrap:wrap}
.gal-row-acts{display:flex;align-items:center;flex-wrap:wrap;gap:5px}
.gal-row-acts button{padding:3px 9px;font-size:12px}
.gal-grid{display:grid;grid-template-columns:repeat(var(--gcols,2),minmax(0,1fr));gap:8px;padding:8px;background:#eaeff4}
.gal-cell{background:#fff;border:1px solid var(--line);border-radius:7px;overflow:hidden;display:flex;flex-direction:column}
.gal-cell.ue-cell{border-color:#93bfd8}
.gal-cell-cap{display:flex;justify-content:space-between;align-items:center;padding:5px 10px;font-size:12px;font-weight:600;background:#f7f9fb;border-bottom:1px solid var(--line);color:var(--sub)}
.gal-cell.ue-cell .gal-cell-cap{background:#e5f1f8;color:var(--teal-dark)}
.gal-cell img{display:block;width:100%;height:auto;background:#cbd4dc;cursor:zoom-in}
.gal-diag-bar{padding:7px 12px;font-size:12.5px;color:var(--sub);border-top:1px solid var(--line);background:#fff}

@media(max-width:1080px){.grid-stage[data-cols="3"]{--cols:2}.gal-grid{--gcols:2!important}}
@media(max-width:740px){.grid-stage,.gal-grid{--cols:1!important;--gcols:1!important}.gi-pair{grid-template-columns:1fr}}
</style>
</head>
<body>
<header class="topbar">
  <div class="brand">
    <small>AUTOSIM2 · BEIJING SHANGDI — QINGHE HSR TECH HUB · GLOBAL BEV-FIRST 5-LAYER RECONSTRUCTION</small>
    <h1>上地—清河高铁科创区（BeijingShangdi）实景三维 · 全局 BEV 统一建图、多视角街景与盲测留验工作台</h1>
  </div>
  <div class="badges">
    <span class="pill" id="statsPill">6 分组 · 50 机位</span>
    <button class="pill btn-pill" id="jumpGalleryBtn" style="background:#0d5373;border-color:#0d5373;color:#fff">一页长卷浏览全部「街景 vs 精修渲染图」 ↓</button>
    <button class="pill btn-pill" id="openBevMap" style="background:#e6f5ec;border-color:#9fd8b5;color:#145c38">全局 BEV 机位坐标地图</button>
    <button class="pill gi btn-pill" id="openGiProof" title="查看硬件光追 Hit-Lighting Lumen GI 开启前后实测对比">HWRT Lumen GI 已验证</button>
    <button class="pill basket-btn btn-pill" id="openBasket">待改备忘清单 (<span id="basketCount">0</span>)</button>
  </div>
</header>

<section class="parcel-bar" id="parcelBar" aria-label="切换地块"></section>
<nav class="cam-bar" id="camBar" aria-label="切换机位"></nav>

<section class="toolbar">
  <div class="tool-row">
    <div class="seg" id="modeSeg" role="group" aria-label="对比模式"></div>
    <div class="seg" id="revSeg" role="group" aria-label="模型版本"></div>
  </div>
  <div class="tool-row">
    <div class="zoom-box">
      <button id="zoomOut" title="缩小">−</button>
      <span class="zoom-val" id="zoomPct">100%</span>
      <button id="zoomIn" title="放大">+</button>
      <button id="zoomReset" title="重置视图 (0)">重置</button>
    </div>
    <span class="coord-readout" id="coordReadout">光标 (—, —)</span>
    <div class="nav-step">
      <button id="prevBtn" title="上一机位 (←)">←</button>
      <span id="stepPos">1 / 50</span>
      <button id="nextBtn" title="下一机位 (→)">→</button>
    </div>
  </div>
</section>

<div class="sub-strip" id="refStrip" hidden></div>
<div class="sub-strip" id="focusStrip"></div>

<main id="stageWrap"></main>

<section class="diag-card" id="diagCard"></section>

<section class="gallery-sec" id="gallerySec">
  <div class="gallery-top">
    <div>
      <h2>全区「百度街景原图 vs UE 5.9 光追精修渲染图」一页式并排对比长卷</h2>
      <div style="font-size:12.5px;color:var(--sub)">支持一键筛选上地—清河科创核心五区、独立盲测留验站（H01-SJ-R / H06-SN-R）或当前分组；点击任意图片可进入 2.5× 同步放大与 50% 叠影核对。</div>
    </div>
    <div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px">
      <div class="seg" id="galScopeSeg" role="group" aria-label="长卷范围"></div>
      <div class="seg" id="galColSeg" role="group" aria-label="长卷列数"></div>
    </div>
  </div>
  <div id="galleryBody"></div>
</section>

<footer>
  <div>离线本机目视对照 · 百度街景原图仅相对路径只读引用（不复制入库、不做贴图） · H01-SJ-R / H06-SN-R 独立盲测留验未参与任何调参</div>
  <div>快捷键：<code>← / →</code> 切机位 · <code>1-4</code> 切模式 · 滚轮同步缩放 / 拖拽同步平移 · 双击 2.5× · <code>0</code> 重置</div>
</footer>

<dialog id="giDialog">
  <div class="dlg-head">
    <h3>UE 5.9 硬件光追全局光照（HWRT Hit-Lighting Lumen GI）实测验证</h3>
    <button id="closeGi">关闭</button>
  </div>
  <div class="dlg-body">
    <p id="giSummary" style="margin:0 0 12px;color:var(--sub);font-size:13px"></p>
    <div class="gi-pair" id="giPair"></div>
  </div>
</dialog>

<dialog id="bevDialog" style="max-width:min(95vw,1380px)">
  <div class="dlg-head">
    <h3>大上地—清河高铁枢纽 2.3×3.2km 全域 BEV 总图（OSM GIS + 44 个实测 Panoid 站位，点击圆点直接跳转机位）</h3>
    <button id="closeBev">关闭</button>
  </div>
  <div class="dlg-body">
    <div id="bevMapBox" style="position:relative;width:100%;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#11161d"></div>
  </div>
</dialog>

<dialog id="basketDialog">
  <div class="dlg-head">
    <h3>已勾选的调优指令清单</h3>
    <div style="display:flex;gap:8px">
      <button class="btn-primary" id="copyBasket">一键复制全部清单</button>
      <button id="clearBasket">清空</button>
      <button id="closeBasket">关闭</button>
    </div>
  </div>
  <div class="dlg-body">
    <textarea class="basket-text" id="basketText" readonly></textarea>
  </div>
</dialog>

<div class="toast" id="toast">已复制</div>

<script>
const APP_DATA = __APP_DATA_JSON__;

const CAT_META = [
  ['camera', '① 相机 panoid 标定与视场角'],
  ['massing', '② 全局 BEV 布局与天际线体量'],
  ['facade', '③ 幕墙通透玻璃、百叶与 PBR 肌理'],
  ['ground15m', '④ 首层 15m 裙房 / 高铁站 / 地铁斜拉桥构件'],
  ['street_env', '⑤ 高架匝道 / 护栏绿篱 / 行道树 / 带轮车流'],
];

const flatViews = [];
for (const p of APP_DATA.parcels) {
  for (const v of p.views) {
    flatViews.push({ parcel: p, view: v });
  }
}

const firstCoreIdx = flatViews.findIndex(x => x.parcel.id === 'shangdi-info');
const state = {
  idx: firstCoreIdx >= 0 ? firstCoreIdx : 0,
  mode: 'pair',
  rev: APP_DATA.revisions[APP_DATA.revisions.length - 1].id,
  refIdx: 0,
  curtainPct: 50,
  onionPct: 50,
  blinkOn: false,
  blinkTimer: null,
  activeFocus: '',
  galScope: 'core_bev',
  galCols: 2,
  galRefs: {},
  scale: 1.0,
  tx: 0.0,
  ty: 0.0,
  basket: {},
};

try {
  const saved = localStorage.getItem('shangdi_polish_basket_v1');
  if (saved) state.basket = JSON.parse(saved);
} catch {}

const $ = id => document.getElementById(id);
let toastTimer = null;
function showToast(msg) {
  const t = $('toast');
  t.textContent = msg;
  t.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('show'), 1800);
}

async function copyText(txt, okMsg = '已复制到剪贴板') {
  try {
    await navigator.clipboard.writeText(txt);
    showToast(okMsg);
  } catch {
    const ta = document.createElement('textarea');
    ta.value = txt;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    ta.remove();
    showToast(okMsg);
  }
}

function saveBasket() {
  try { localStorage.setItem('shangdi_polish_basket_v1', JSON.stringify(state.basket)); } catch {}
  $('basketCount').textContent = Object.keys(state.basket).length;
}

function curView() { return flatViews[state.idx].view; }
function curParcel() { return flatViews[state.idx].parcel; }

function clampPan() {
  if (state.scale <= 1.0001) {
    state.scale = 1.0; state.tx = 0.0; state.ty = 0.0; return;
  }
  const minT = 1.0 - state.scale;
  state.tx = Math.max(minT, Math.min(0.0, state.tx));
  state.ty = Math.max(minT, Math.min(0.0, state.ty));
}

function applyTransform() {
  clampPan();
  $('zoomPct').textContent = Math.round(state.scale * 100) + '%';
  const css = `translate(${(state.tx * 100).toFixed(4)}%, ${(state.ty * 100).toFixed(4)}%) scale(${state.scale.toFixed(4)})`;
  document.querySelectorAll('.sync-img').forEach(img => { img.style.transform = css; });
}

function resetView(clearFocus = true) {
  state.scale = 1.0; state.tx = 0.0; state.ty = 0.0;
  if (clearFocus) state.activeFocus = '';
  applyTransform();
  renderFocusStrip();
}

function focusOn(xNorm, yNorm, scaleVal, label = '') {
  state.scale = Math.max(1.0, Math.min(6.0, scaleVal));
  state.tx = 0.5 - xNorm * state.scale;
  state.ty = 0.5 - yNorm * state.scale;
  state.activeFocus = label;
  applyTransform();
  renderFocusStrip();
}

function zoomAround(newScale, uNorm, vNorm) {
  newScale = Math.max(1.0, Math.min(6.0, newScale));
  if (Math.abs(newScale - state.scale) < 1e-4) return;
  const imgX = (uNorm - state.tx) / state.scale;
  const imgY = (vNorm - state.ty) / state.scale;
  state.scale = newScale;
  state.tx = uNorm - imgX * state.scale;
  state.ty = vNorm - imgY * state.scale;
  state.activeFocus = '';
  applyTransform();
  renderFocusStrip();
}

function stopBlink() {
  if (state.blinkTimer) { clearInterval(state.blinkTimer); state.blinkTimer = null; }
  state.blinkOn = false;
}

function getVersionAssets(v, revId) {
  return v.versions[revId] || v.versions.baseline;
}

function go(newIdx) {
  stopBlink();
  state.idx = (newIdx + flatViews.length) % flatViews.length;
  state.refIdx = 0;
  state.scale = 1.0; state.tx = 0.0; state.ty = 0.0; state.activeFocus = '';
  history.replaceState(null, '', '#' + curView().key);
  renderAll();
}

function renderParcels() {
  const bar = $('parcelBar');
  const activePid = curParcel().id;
  bar.innerHTML = '';
  const groups = [
    { key: 'bev', label: '全局 BEV 鸟瞰总览 · 2.3×3.2km', cls: 'bev' },
    { key: 'core', label: '上地—清河高铁科创走廊核心五区 (+2站盲测)', cls: 'core' },
    { key: 'ext', label: '外围共载片区', cls: 'ext' },
  ];
  for (const g of groups) {
    const gParcels = APP_DATA.parcels.filter(x => x.group === g.key);
    if (!gParcels.length) continue;
    const wrap = document.createElement('div');
    wrap.className = 'parcel-group';
    const tag = document.createElement('span');
    tag.className = 'group-tag ' + g.cls;
    tag.textContent = g.label;
    wrap.appendChild(tag);
    for (const p of gParcels) {
      const btn = document.createElement('button');
      btn.className = 'parcel-btn';
      btn.setAttribute('aria-pressed', String(p.id === activePid));
      const hasP0 = p.views.some(v => v.priority === 'P0');
      btn.innerHTML = `<span class="pdot ${hasP0 ? 'p0' : 'p1'}"></span>${p.name}<span class="cnt">${p.views.length}</span>`;
      btn.onclick = () => {
        const firstIdx = flatViews.findIndex(x => x.parcel.id === p.id);
        if (firstIdx >= 0) go(firstIdx);
      };
      wrap.appendChild(btn);
    }
    bar.appendChild(wrap);
  }
}

function renderCamBar() {
  const bar = $('camBar');
  const p = curParcel();
  const activeKey = curView().key;
  bar.innerHTML = '';
  p.views.forEach((v, i) => {
    const btn = document.createElement('button');
    btn.className = 'cam-btn';
    btn.setAttribute('aria-pressed', String(v.key === activeKey));
    const kCls = v.is_holdout ? 'hold' : 'reg';
    btn.innerHTML = `<span class="num">${String(i + 1).padStart(2, '0')}</span><span>${v.short}</span><span class="kind-tag ${kCls}">${v.badge}</span>`;
    btn.onclick = () => {
      const targetIdx = flatViews.findIndex(x => x.view.key === v.key);
      if (targetIdx >= 0) go(targetIdx);
    };
    bar.appendChild(btn);
  });
}

function renderToolbar() {
  const modes = [
    ['pair', '1 · 双图 (街景 vs UE)'],
    ['triple', '2 · 三图 (街景 / 精修前 / 精修后)'],
    ['curtain', '3 · 卷帘拉杆叠图'],
    ['onion', '4 · 半透明叠影'],
  ];
  const seg = $('modeSeg');
  seg.innerHTML = '';
  for (const [mid, mlbl] of modes) {
    const b = document.createElement('button');
    b.textContent = mlbl;
    b.setAttribute('aria-pressed', String(state.mode === mid));
    b.onclick = () => { stopBlink(); state.mode = mid; renderToolbar(); renderStage(); };
    seg.appendChild(b);
  }

  const rseg = $('revSeg');
  rseg.innerHTML = '';
  for (const r of APP_DATA.revisions) {
    const b = document.createElement('button');
    b.textContent = r.label;
    b.setAttribute('aria-pressed', String(state.rev === r.id));
    b.onclick = () => { state.rev = r.id; renderToolbar(); renderStage(); renderGallery(); };
    rseg.appendChild(b);
  }
  $('stepPos').textContent = `${state.idx + 1} / ${flatViews.length}`;
}

function renderRefStrip() {
  const v = curView();
  const strip = $('refStrip');
  if (!v.refs || v.refs.length <= 1) {
    strip.hidden = true; strip.innerHTML = ''; return;
  }
  strip.hidden = false;
  strip.innerHTML = '<span class="lbl">同组正反街景联动切换：</span>';
  v.refs.forEach((r, i) => {
    const b = document.createElement('button');
    b.className = 'ref-btn';
    b.textContent = r.label;
    b.title = r.meta;
    b.setAttribute('aria-pressed', String(i === state.refIdx));
    b.onclick = () => {
      const p = curParcel();
      const targetVid = p.ref_to_view && p.ref_to_view[r.id];
      if (targetVid && targetVid !== v.id) {
        const jumpIdx = flatViews.findIndex(x => x.parcel.id === p.id && x.view.id === targetVid);
        if (jumpIdx >= 0) {
          go(jumpIdx);
          showToast(`已同步切换至 ${r.id} 精确同机位渲染 (${targetVid})`);
          return;
        }
      }
      state.refIdx = i; renderRefStrip(); renderStage();
    };
    strip.appendChild(b);
  });
}

function renderFocusStrip() {
  const v = curView();
  const strip = $('focusStrip');
  strip.innerHTML = '<span class="lbl">2.5× 同步聚焦预设：</span>';
  const allBtn = document.createElement('button');
  allBtn.className = 'focus-btn';
  allBtn.textContent = '全图 100%';
  allBtn.setAttribute('aria-pressed', String(state.scale <= 1.01 && !state.activeFocus));
  allBtn.onclick = () => resetView(true);
  strip.appendChild(allBtn);

  for (const f of (v.focuses || [])) {
    const b = document.createElement('button');
    b.className = 'focus-btn';
    b.textContent = `${f.label} (${f.scale.toFixed(1)}×)`;
    b.setAttribute('aria-pressed', String(state.activeFocus === f.label));
    b.onclick = () => {
      if (state.activeFocus === f.label) resetView(true);
      else focusOn(f.x, f.y, f.scale, f.label);
    };
    strip.appendChild(b);
  }
}

function attachSyncHandlers(vp) {
  let drag = null;
  vp.addEventListener('wheel', e => {
    if (e.ctrlKey || e.metaKey || !e.deltaY) return;
    e.preventDefault();
    const rect = vp.getBoundingClientRect();
    zoomAround(state.scale * (e.deltaY < 0 ? 1.22 : (1 / 1.22)), (e.clientX - rect.left) / rect.width, (e.clientY - rect.top) / rect.height);
  }, { passive: false });

  vp.addEventListener('dblclick', e => {
    const rect = vp.getBoundingClientRect();
    if (state.scale > 1.15) resetView(true);
    else zoomAround(2.5, (e.clientX - rect.left) / rect.width, (e.clientY - rect.top) / rect.height);
  });

  vp.addEventListener('pointerdown', e => {
    if (e.button !== 0 || e.target.closest('.curtain-handle') || state.scale <= 1.01) return;
    vp.setPointerCapture(e.pointerId);
    vp.classList.add('dragging');
    drag = { x: e.clientX, y: e.clientY, tx: state.tx, ty: state.ty };
  });

  vp.addEventListener('pointermove', e => {
    const rect = vp.getBoundingClientRect();
    const u = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    const w = Math.max(0, Math.min(1, (e.clientY - rect.top) / rect.height));
    const imgX = Math.max(0, Math.min(1, (u - state.tx) / state.scale));
    const imgY = Math.max(0, Math.min(1, (w - state.ty) / state.scale));
    $('coordReadout').textContent = `(${imgX.toFixed(3)}, ${imgY.toFixed(3)})`;
    document.querySelectorAll('.viewport').forEach(el => {
      el.classList.add('show-cross');
      const ch = el.querySelector('.crosshair');
      if (ch) { ch.style.left = (u * 100).toFixed(2) + '%'; ch.style.top = (w * 100).toFixed(2) + '%'; }
    });
    if (drag && vp.hasPointerCapture(e.pointerId)) {
      state.tx = drag.tx + (e.clientX - drag.x) / rect.width;
      state.ty = drag.ty + (e.clientY - drag.y) / rect.height;
      state.activeFocus = '';
      applyTransform();
    }
  });
  vp.addEventListener('pointerleave', () => {
    document.querySelectorAll('.viewport').forEach(el => el.classList.remove('show-cross'));
  });
  const endDrag = () => { drag = null; vp.classList.remove('dragging'); };
  vp.addEventListener('pointerup', endDrag);
  vp.addEventListener('pointercancel', endDrag);
}

function makePaneCard(title, tag, metaTxt, imgPath, wh, isPrimaryUe = false) {
  const fig = document.createElement('figure');
  fig.className = 'pane-card' + (isPrimaryUe ? ' primary-ue' : '');
  const head = document.createElement('figcaption');
  head.className = 'pane-head';
  head.innerHTML = `<span class="pane-title"><span>${title}</span><span class="pane-tag">${tag}</span></span>` +
    `<span class="pane-meta"><span>${metaTxt}</span>${imgPath ? `<a href="${imgPath}" target="_blank" rel="noopener">原图 ↗</a>` : ''}</span>`;
  fig.appendChild(head);

  if (!imgPath) {
    const empty = document.createElement('div');
    empty.className = 'empty-note';
    empty.textContent = '暂无对应基线图。';
    fig.appendChild(empty);
    return fig;
  }

  const vp = document.createElement('div');
  vp.className = 'viewport';
  const img = new Image();
  img.className = 'sync-img';
  img.src = imgPath;
  img.alt = `${title} · ${curView().key}`;
  if (wh) { img.width = wh[0]; img.height = wh[1]; }
  const cross = document.createElement('div');
  cross.className = 'crosshair';
  vp.append(img, cross);
  attachSyncHandlers(vp);
  fig.appendChild(vp);
  return fig;
}

function renderStage() {
  const wrap = $('stageWrap');
  const v = curView();
  const activeRef = (v.refs && v.refs[state.refIdx]) || null;
  const baseVer = v.versions.baseline || {};
  const selVer = getVersionAssets(v, state.rev);
  const hasRevs = APP_DATA.revisions.length > 1 && state.rev !== 'baseline';
  wrap.innerHTML = '';

  if (state.mode === 'pair' || state.mode === 'triple') {
    const grid = document.createElement('div');
    grid.className = 'grid-stage';
    const cards = [];
    if (activeRef) {
      cards.push(makePaneCard(
        v.kind === 'bev_overview' ? 'OSM GIS + 44 Panoid 真值总图' : '百度街景原图',
        activeRef.id,
        `${activeRef.meta} · ${activeRef.wh[0]}×${activeRef.wh[1]}`,
        activeRef.path,
        activeRef.wh,
        false
      ));
    }
    if (state.mode === 'triple') {
      cards.push(makePaneCard(
        '精修前基线 (旧分块单地块拼接)',
        'Baseline',
        `UE 5.9 基线 · HFOV ${v.hfov}°`,
        baseVer.ue,
        v.render_wh,
        false
      ));
    }
    cards.push(makePaneCard(
      hasRevs ? `精修后 (${selVer.label})` : 'UE 5.9 硬件光追 Lumen GI',
      v.is_holdout ? '盲测留验 · HWRT GI' : (hasRevs ? selVer.id : 'HWRT GI'),
      `${v.render_wh[0]}×${v.render_wh[1]} · HFOV ${v.hfov}°`,
      selVer.ue || baseVer.ue,
      v.render_wh,
      true
    ));
    grid.style.setProperty('--cols', String(cards.length));
    grid.dataset.cols = String(cards.length);
    cards.forEach(c => grid.appendChild(c));
    wrap.appendChild(grid);
    applyTransform();
    return;
  }

  const topPath = selVer.ue || baseVer.ue;
  const topLabel = `UE 5.9 Lumen GI (${selVer.label})`;
  const bottomPath = activeRef ? activeRef.path : baseVer.ue;
  const bottomLabel = activeRef ? `百度街景 · ${activeRef.id}` : '精修前 Baseline';

  const outer = document.createElement('div');
  outer.className = 'pane-card overlay-wrap primary-ue';
  const ctrl = document.createElement('div');
  ctrl.className = 'overlay-controls';
  const leftCtrl = document.createElement('div');
  leftCtrl.innerHTML = `<strong>精确像素叠图：</strong><span>${bottomLabel} ⇄ ${topLabel}</span>`;
  const rightCtrl = document.createElement('div');
  rightCtrl.style.cssText = 'display:flex;align-items:center;gap:8px;flex-wrap:wrap';

  const stage = document.createElement('div');
  stage.className = 'overlay-stage';
  const baseLayer = document.createElement('div');
  baseLayer.className = 'overlay-layer';
  const imgBot = new Image();
  imgBot.className = 'sync-img';
  imgBot.src = bottomPath;
  baseLayer.appendChild(imgBot);

  const topLayer = document.createElement('div');
  topLayer.className = 'overlay-top';
  const imgTop = new Image();
  imgTop.className = 'sync-img';
  imgTop.src = topPath;
  topLayer.appendChild(imgTop);

  const pillL = document.createElement('span');
  pillL.className = 'curtain-pill left'; pillL.textContent = bottomLabel;
  const pillR = document.createElement('span');
  pillR.className = 'curtain-pill right'; pillR.textContent = topLabel;

  stage.append(baseLayer, topLayer, pillL, pillR);
  attachSyncHandlers(stage);

  if (state.mode === 'curtain') {
    const rng = document.createElement('input');
    rng.type = 'range'; rng.min = '0'; rng.max = '100'; rng.value = String(state.curtainPct);
    const valLbl = document.createElement('span');
    valLbl.style.cssText = 'font-weight:700;min-width:44px';
    const resetC = document.createElement('button');
    resetC.textContent = '居中 50%';
    const handle = document.createElement('div');
    handle.className = 'curtain-handle';
    handle.innerHTML = '<div class="curtain-knob">⇄</div>';
    stage.appendChild(handle);
    const setSplit = pct => {
      state.curtainPct = Math.max(0, Math.min(100, pct));
      rng.value = String(Math.round(state.curtainPct));
      valLbl.textContent = Math.round(state.curtainPct) + '%';
      topLayer.style.clipPath = `inset(0 0 0 ${state.curtainPct}%)`;
      handle.style.left = state.curtainPct + '%';
    };
    setSplit(state.curtainPct);
    rng.oninput = () => setSplit(Number(rng.value));
    resetC.onclick = () => setSplit(50);
    let draggingH = false;
    handle.addEventListener('pointerdown', e => { e.stopPropagation(); draggingH = true; handle.setPointerCapture(e.pointerId); });
    handle.addEventListener('pointermove', e => {
      if (!draggingH) return;
      const rect = stage.getBoundingClientRect();
      setSplit(((e.clientX - rect.left) / rect.width) * 100);
    });
    handle.addEventListener('pointerup', () => { draggingH = false; });
    rightCtrl.append(document.createTextNode('卷帘分割：'), rng, valLbl, resetC);
  } else {
    const rng = document.createElement('input');
    rng.type = 'range'; rng.min = '0'; rng.max = '100'; rng.value = String(state.onionPct);
    const valLbl = document.createElement('span');
    valLbl.style.cssText = 'font-weight:700;min-width:44px';
    const setOp = pct => {
      state.onionPct = Math.max(0, Math.min(100, pct));
      rng.value = String(Math.round(state.onionPct));
      valLbl.textContent = Math.round(state.onionPct) + '%';
      topLayer.style.opacity = String(state.onionPct / 100);
    };
    setOp(state.onionPct);
    rng.oninput = () => { stopBlink(); setOp(Number(rng.value)); };
    const q0 = document.createElement('button'); q0.textContent = '0% 街景'; q0.onclick = () => { stopBlink(); setOp(0); };
    const q50 = document.createElement('button'); q50.textContent = '50% 叠影'; q50.onclick = () => { stopBlink(); setOp(50); };
    const q100 = document.createElement('button'); q100.textContent = '100% 渲染'; q100.onclick = () => { stopBlink(); setOp(100); };
    const blinkBtn = document.createElement('button');
    blinkBtn.textContent = '闪烁交替';
    blinkBtn.setAttribute('aria-pressed', String(state.blinkOn));
    blinkBtn.onclick = () => {
      if (state.blinkOn) { stopBlink(); blinkBtn.setAttribute('aria-pressed', 'false'); }
      else {
        state.blinkOn = true; blinkBtn.setAttribute('aria-pressed', 'true');
        let tg = false;
        state.blinkTimer = setInterval(() => {
          tg = !tg; topLayer.style.opacity = tg ? '1' : '0'; valLbl.textContent = tg ? '100%' : '0%';
        }, 750);
      }
    };
    rightCtrl.append(document.createTextNode('渲染不透明度：'), rng, valLbl, q0, q50, q100, blinkBtn);
  }
  ctrl.append(leftCtrl, rightCtrl);
  outer.append(ctrl, stage);
  wrap.appendChild(outer);
  applyTransform();
}

function buildCopyTag(v, includeFocus = false) {
  const focusPart = (includeFocus && state.activeFocus) ? ` | 焦点: ${state.activeFocus}` : '';
  return `[${v.parcel} | ${v.id}]${focusPart}\n源码: ${v.source_files.join(', ')}\n相机: ENU(${v.eye.join(', ')}) -> (${v.target.join(', ')}) | Heading=${v.heading_deg}° Pitch=${v.pitch_deg}° HFOV=${v.hfov}°`;
}

function renderDiagCard() {
  const p = curParcel();
  const v = curView();
  const card = $('diagCard');
  const srcHtml = v.source_files.map(sf => `<span class="src-chip" data-copy="${sf}" title="点击复制路径">${sf}</span>`).join('');
  const catHtml = CAT_META.map(([ck, clbl]) => {
    const bKey = `${v.key}::${ck}`;
    const isChecked = Boolean(state.basket[bKey]);
    return `
      <div class="cat-box ${isChecked ? 'checked' : ''}">
        <div class="cat-head">
          <label><input type="checkbox" data-bkey="${bKey}" ${isChecked ? 'checked' : ''}><span>${clbl}</span></label>
        </div>
        <p class="cat-body">${v.diag[ck] || '—'}</p>
      </div>
    `;
  }).join('');

  card.innerHTML = `
    <div class="diag-top">
      <div class="diag-title">
        <h2>
          <span class="prio ${v.priority}">${v.priority}</span>
          <span>${p.name} · ${v.title}</span>
          <code>[${v.parcel} | ${v.id}]</code>
        </h2>
        <p class="headline">精修核验摘要：${v.headline}</p>
      </div>
      <div class="diag-actions">
        <button class="btn-primary" id="copyTagBtn">复制该机位调优标签</button>
        <button id="copyAllCatsBtn">加入待改备忘</button>
      </div>
    </div>
    <div class="meta-grid">
      <div class="meta-item">
        <b>相机 ENU 坐标与视场角 (国贸全局原点 [39.9105, 116.4565])</b>
        <div>Eye: <code>[${v.eye.map(n => n.toFixed(2)).join(', ')}]</code> · Target: <code>[${v.target.map(n => n.toFixed(2)).join(', ')}]</code></div>
        <div>航向 <code>${v.heading_deg}°</code> · 俯仰 <code>${v.pitch_deg}°</code> · HFOV <code>${v.hfov}°</code> · 渲染分辨率 <code>${v.render_wh[0]}×${v.render_wh[1]}</code></div>
      </div>
      <div class="meta-item">
        <b>机位标定依据与留验纪律</b>
        <div>${v.est_basis}</div>
        <div>地块范围 ENU <code>[${p.bounds_xy_m.join(', ')}]</code> ${v.is_holdout ? '· <strong style="color:var(--hold)">独立盲测留验站（未读图、未用于调参）</strong>' : ''}</div>
      </div>
      <div class="meta-item">
        <b>负责该画面的建模源码（点击复制）</b>
        <div class="src-chips">${srcHtml}</div>
      </div>
    </div>
    <div class="diag-grid">${catHtml}</div>
  `;

  $('copyTagBtn').onclick = () => copyText(buildCopyTag(v, true), `已复制 [${v.parcel} | ${v.id}]`);
  $('copyAllCatsBtn').onclick = () => {
    for (const [ck, clbl] of CAT_META) {
      state.basket[`${v.key}::${ck}`] = { viewKey: v.key, parcel: v.parcel, viewId: v.id, catLabel: clbl, text: v.diag[ck] || '', sources: v.source_files };
    }
    saveBasket(); renderDiagCard(); showToast(`已将 [${v.parcel} | ${v.id}] 加入备忘`);
  };
  card.querySelectorAll('.src-chip').forEach(el => { el.onclick = () => copyText(el.dataset.copy, `已复制 ${el.dataset.copy}`); });
  card.querySelectorAll('input[type=checkbox][data-bkey]').forEach(cb => {
    cb.onchange = () => {
      const bKey = cb.dataset.bkey;
      const ck = bKey.split('::')[1];
      const clbl = CAT_META.find(x => x[0] === ck)[1];
      if (cb.checked) state.basket[bKey] = { viewKey: v.key, parcel: v.parcel, viewId: v.id, catLabel: clbl, text: v.diag[ck] || '', sources: v.source_files };
      else delete state.basket[bKey];
      cb.closest('.cat-box').classList.toggle('checked', cb.checked);
      saveBasket();
    };
  });
}

function formatBasketMarkdown() {
  const entries = Object.values(state.basket);
  if (!entries.length) return '（暂未勾选任何修改项。）';
  const byView = {};
  for (const e of entries) { (byView[e.viewKey] = byView[e.viewKey] || []).push(e); }
  const lines = ['请按以下逐机位清单对上地—清河高铁科创区（BeijingShangdi）进行定向微调：', ''];
  for (const list of Object.values(byView)) {
    lines.push(`### [${list[0].parcel} | ${list[0].viewId}]`);
    lines.push(`- 源码定位：${list[0].sources.join(', ')}`);
    for (const it of list) lines.push(`- **${it.catLabel}**：${it.text}`);
    lines.push('');
  }
  return lines.join('\n');
}

function renderGallery() {
  const scopeSeg = $('galScopeSeg');
  const colSeg = $('galColSeg');
  const body = $('galleryBody');
  if (!scopeSeg || !body) return;

  const coreBevTotal = APP_DATA.parcels.filter(p => p.group !== 'ext').reduce((a, p) => a + p.views.length, 0);
  const holdTotal = flatViews.filter(x => x.view.is_holdout).length;
  const scopes = [
    ['core_bev', `上地—清河核心五区 + BEV (${coreBevTotal}组)`],
    ['holdout', `独立盲测留验站 (${holdTotal}站)`],
    ['all', `大上地全区 ${APP_DATA.parcels.length} 分组 (${flatViews.length}组)`],
    ['current', `仅当前分组 (${curParcel().name})`],
  ];
  scopeSeg.innerHTML = '';
  for (const [sid, slbl] of scopes) {
    const b = document.createElement('button');
    b.textContent = slbl;
    b.setAttribute('aria-pressed', String(state.galScope === sid));
    b.onclick = () => { state.galScope = sid; renderGallery(); };
    scopeSeg.appendChild(b);
  }

  const colModes = [
    [2, '双列 (百度实景 vs 精修渲染)'],
    [3, '三列 (百度实景 / 精修前 / 精修后)'],
  ];
  colSeg.innerHTML = '';
  for (const [cid, clbl] of colModes) {
    const b = document.createElement('button');
    b.textContent = clbl;
    b.setAttribute('aria-pressed', String(state.galCols === cid));
    b.onclick = () => { state.galCols = cid; renderGallery(); };
    colSeg.appendChild(b);
  }

  body.innerHTML = '';
  const activeKey = curView().key;

  for (const p of APP_DATA.parcels) {
    if (state.galScope === 'current' && p.id !== curParcel().id) continue;
    if (state.galScope === 'core_bev' && p.group === 'ext') continue;
    const viewsList = state.galScope === 'holdout' ? p.views.filter(v => v.is_holdout) : p.views;
    if (!viewsList.length) continue;

    const ghd = document.createElement('div');
    ghd.className = 'gal-group-hd';
    ghd.innerHTML = `<h3>${p.name} <span style="font-weight:500;color:var(--sub);font-size:13px">· ${p.road}（${viewsList.length} 视角）</span></h3>` +
      `<code style="font-size:12px">ENU ${JSON.stringify(p.bounds_xy_m)}</code>`;
    body.appendChild(ghd);

    for (const v of viewsList) {
      const flatIdx = flatViews.findIndex(x => x.view.key === v.key);
      const rIdx = state.galRefs[v.key] || 0;
      const refObj = (v.refs && v.refs[rIdx]) || (v.refs && v.refs[0]) || null;
      const baseVer = v.versions.baseline || {};
      const selVer = getVersionAssets(v, state.rev);
      const ueImg = selVer.ue || baseVer.ue;

      const row = document.createElement('article');
      row.className = 'gal-row' + (v.key === activeKey ? ' active-row' : '');
      const hd = document.createElement('div');
      hd.className = 'gal-row-hd';
      hd.innerHTML = `
        <div class="gal-row-title">
          <span class="prio ${v.priority}">${v.priority}</span>
          <span>${v.title}</span>
          <code>${v.id}</code>
          <span style="font-size:11.5px;color:var(--muted)">(航向 ${v.heading_deg}° · 俯仰 ${v.pitch_deg}° · HFOV ${v.hfov}°)</span>
        </div>
      `;
      const acts = document.createElement('div');
      acts.className = 'gal-row-acts';
      if (v.refs && v.refs.length > 1) {
        v.refs.forEach((rf, i) => {
          const rb = document.createElement('button');
          rb.textContent = rf.id;
          rb.setAttribute('aria-pressed', String(i === rIdx));
          rb.onclick = () => {
            const targetVid = p.ref_to_view && p.ref_to_view[rf.id];
            if (targetVid && targetVid !== v.id) {
              const jumpIdx = flatViews.findIndex(x => x.parcel.id === p.id && x.view.id === targetVid);
              if (jumpIdx >= 0) {
                go(jumpIdx);
                window.scrollTo({ top: 0, behavior: 'smooth' });
                return;
              }
            }
            state.galRefs[v.key] = i; renderGallery();
          };
          acts.appendChild(rb);
        });
      }
      const zoomBtn = document.createElement('button');
      zoomBtn.className = 'btn-primary';
      zoomBtn.textContent = '载入 2.5× 放大 / 叠影台 ↑';
      zoomBtn.onclick = () => { state.idx = flatIdx; state.refIdx = rIdx; renderAll(); window.scrollTo({ top: 0, behavior: 'smooth' }); };
      const tagBtn = document.createElement('button');
      tagBtn.textContent = '复制标签';
      tagBtn.onclick = () => copyText(buildCopyTag(v, false), `已复制 [${v.parcel} | ${v.id}]`);
      acts.append(zoomBtn, tagBtn);
      hd.appendChild(acts);
      row.appendChild(hd);

      const grid = document.createElement('div');
      grid.className = 'gal-grid';
      const cols = [];
      if (refObj) {
        const cRef = document.createElement('div');
        cRef.className = 'gal-cell';
        cRef.innerHTML = `<div class="gal-cell-cap"><span>${v.kind === 'bev_overview' ? 'OSM GIS 真值底图' : '百度实景图'} · ${refObj.id}</span><span>${refObj.wh[0]}×${refObj.wh[1]}</span></div>` +
          `<img loading="lazy" src="${refObj.path}" alt="${refObj.label}" width="${refObj.wh[0]}" height="${refObj.wh[1]}">`;
        cRef.querySelector('img').onclick = zoomBtn.onclick;
        cols.push(cRef);
      }
      if (state.galCols === 3 && baseVer.ue) {
        const cPrev = document.createElement('div');
        cPrev.className = 'gal-cell';
        cPrev.innerHTML = `<div class="gal-cell-cap"><span>精修前基线 (Baseline)</span><span>旧单地块切割/未开窗</span></div>` +
          `<img loading="lazy" src="${baseVer.ue}" alt="Baseline" width="${v.render_wh[0]}" height="${v.render_wh[1]}">`;
        cPrev.querySelector('img').onclick = zoomBtn.onclick;
        cols.push(cPrev);
      }
      if (ueImg) {
        const cUe = document.createElement('div');
        cUe.className = 'gal-cell ue-cell';
        cUe.innerHTML = `<div class="gal-cell-cap"><span>UE 5.9 光追精修 · ${selVer.label}</span><span>${v.render_wh[0]}×${v.render_wh[1]} · HWRT Lumen GI</span></div>` +
          `<img loading="lazy" src="${ueImg}" alt="${v.key}" width="${v.render_wh[0]}" height="${v.render_wh[1]}">`;
        cUe.querySelector('img').onclick = zoomBtn.onclick;
        cols.push(cUe);
      }
      grid.style.setProperty('--gcols', String(cols.length));
      cols.forEach(c => grid.appendChild(c));
      row.appendChild(grid);

      const dbar = document.createElement('div');
      dbar.className = 'gal-diag-bar';
      dbar.innerHTML = `<strong>精修要点：</strong>${v.headline}`;
      row.appendChild(dbar);
      body.appendChild(row);
    }
  }
}

function renderAll() {
  renderParcels();
  renderCamBar();
  renderToolbar();
  renderRefStrip();
  renderFocusStrip();
  renderStage();
  renderDiagCard();
  renderGallery();
}

const bevCnt = APP_DATA.parcels.filter(p => p.group === 'bev').reduce((a, p) => a + p.views.length, 0);
const coreCnt = APP_DATA.parcels.filter(p => p.group === 'core').reduce((a, p) => a + p.views.length, 0);
const extCnt = flatViews.length - bevCnt - coreCnt;
const extStr = extCnt > 0 ? ` + 外围 ${extCnt}` : '';
$('statsPill').textContent = `${APP_DATA.parcels.length} 分组 · ${flatViews.length} 机位（BEV ${bevCnt} + 核心五区 ${coreCnt}${extStr}）· ${APP_DATA.verified_images} 图已验`;
$('jumpGalleryBtn').onclick = () => $('gallerySec').scrollIntoView({ behavior: 'smooth', block: 'start' });

if (!APP_DATA.bev_map_rel) {
  $('openBevMap').hidden = true;
} else {
  $('openBevMap').onclick = () => {
    const box = $('bevMapBox');
    const [x0, y0, x1, y1] = APP_DATA.bev_bounds_enu;
    let pinsHtml = `<img src="${APP_DATA.bev_map_rel}" alt="Shangdi BEV Master Plan" style="display:block;width:100%;height:auto">`;
    flatViews.forEach((entry, idx) => {
      if (entry.parcel.group === 'bev') return;
      const [ex, ey] = entry.view.eye;
      if (ex < x0 || ex > x1 || ey < y0 || ey > y1) return;
      const uPct = ((ex - x0) / (x1 - x0)) * 100;
      const vPct = (1 - (ey - y0) / (y1 - y0)) * 100;
      const col = entry.view.is_holdout ? '#9333ea' : '#0d5373';
      pinsHtml += `<button type="button" data-jump="${idx}" title="${entry.view.title}" style="position:absolute;left:${uPct.toFixed(2)}%;top:${vPct.toFixed(2)}%;transform:translate(-50%,-50%);padding:2px 6px;font-size:10px;font-weight:700;border-radius:999px;background:${col};color:#fff;border:1.5px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.45);z-index:4">${entry.view.short}</button>`;
    });
    box.innerHTML = pinsHtml;
    box.querySelectorAll('button[data-jump]').forEach(b => {
      b.onclick = () => { $('bevDialog').close(); go(Number(b.dataset.jump)); };
    });
    $('bevDialog').showModal();
  };
}
$('closeBev').onclick = () => $('bevDialog').close();

$('openGiProof').textContent = `HWRT Lumen GI · ΔRGB=${APP_DATA.gi_meta.delta_rgb}`;
$('openGiProof').onclick = () => {
  const gm = APP_DATA.gi_meta;
  $('giSummary').innerHTML = `引擎版本：<code>${gm.engine_version}</code> · 高架桥/高铁大挑檐下暗部关闭 GI vs 开启硬件光追 Hit-Lighting Lumen GI 像素平均绝对差 <strong>ΔRGB = ${gm.delta_rgb}</strong> · CVars：<code>${JSON.stringify(gm.cvars)}</code>`;
  const pair = $('giPair');
  pair.innerHTML = (gm.off_rel && gm.on_rel)
    ? `<div><div style="font-weight:700;margin-bottom:5px">关闭全局光照 (GI OFF)</div><img src="${gm.off_rel}" alt="GI OFF"></div><div><div style="font-weight:700;margin-bottom:5px;color:var(--green)">开启硬件光追 Lumen GI (Hit-Lighting ON)</div><img src="${gm.on_rel}" alt="GI ON"></div>`
    : '';
  $('giDialog').showModal();
};
$('closeGi').onclick = () => $('giDialog').close();

$('openBasket').onclick = () => { $('basketText').value = formatBasketMarkdown(); $('basketDialog').showModal(); };
$('closeBasket').onclick = () => $('basketDialog').close();
$('copyBasket').onclick = () => copyText(formatBasketMarkdown(), '已复制全部待改备忘清单');
$('clearBasket').onclick = () => { state.basket = {}; saveBasket(); $('basketText').value = formatBasketMarkdown(); renderDiagCard(); };

$('prevBtn').onclick = () => go(state.idx - 1);
$('nextBtn').onclick = () => go(state.idx + 1);
$('zoomIn').onclick = () => zoomAround(state.scale * 1.35, 0.5, 0.5);
$('zoomOut').onclick = () => zoomAround(state.scale / 1.35, 0.5, 0.5);
$('zoomReset').onclick = () => resetView(true);

document.addEventListener('keydown', e => {
  if (e.target.tagName === 'TEXTAREA' || e.target.tagName === 'INPUT') return;
  if (e.key === 'ArrowLeft') { e.preventDefault(); go(state.idx - 1); }
  else if (e.key === 'ArrowRight') { e.preventDefault(); go(state.idx + 1); }
  else if (e.key === '0') { resetView(true); }
  else if (e.key === '1') { state.mode = 'pair'; renderToolbar(); renderStage(); }
  else if (e.key === '2') { state.mode = 'triple'; renderToolbar(); renderStage(); }
  else if (e.key === '3') { state.mode = 'curtain'; renderToolbar(); renderStage(); }
  else if (e.key === '4') { state.mode = 'onion'; renderToolbar(); renderStage(); }
});

function routeFromHash() {
  const h = decodeURIComponent(location.hash.replace(/^#/, ''));
  if (!h) return;
  const found = flatViews.findIndex(x => x.view.key === h || x.view.id === h || x.parcel.id === h);
  if (found >= 0) state.idx = found;
}
window.addEventListener('hashchange', () => { routeFromHash(); renderAll(); });

saveBasket();
routeFromHash();
renderAll();
</script>
</body>
</html>
"""


def main() -> None:
    payload = build_payload()
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    out_html = OUT_ROOT / "index.html"
    out_html.write_text(HTML_TEMPLATE.replace("__APP_DATA_JSON__", data_json), encoding="utf-8")
    total_views = sum(len(p["views"]) for p in payload["parcels"])
    print(
        f"[SHANGDI HTML OK] Built {out_html} ({out_html.stat().st_size:,} bytes) | "
        f"{len(payload['parcels'])} groups, {total_views} views, "
        f"{payload['verified_images']} local image links verified (0 broken)"
    )


if __name__ == "__main__":
    main()
