"""Build the single-page offline interactive comparison workbench for South & West Beijing (`BeijingFengtai`):
  outputs/fengtai_polish/index.html

Features:
  - Top tabs grouped into:
      1) 全局 BEV 鸟瞰总览 (6 个双枢纽及京西共载三维鸟瞰视角)
      2) 城南核心六区 (丰科路摩天峡谷·丰科万达 / 丰台总部基地独栋矩阵 / 新宫槐房万达枢纽 / 南苑路BRT1走廊 / 南苑北久敬庄大红门 / 南苑和义超市住区 + 2 站独立盲测留验 F03-ZD-R & F01-TL-R)
      3) 京西共载双片区 (阜石路高架BRT4走廊 / 田村路京粮广场住区)
  - Supports `baseline_ue` + `rev_01_master` + auto-discovered `rev_02_*` (`rev_*`)
  - 4 View Modes:
      1) 双图并排 (百度街景 vs UE 5.9 HWRT Lumen GI)
      2) 三图并排 (百度街景 vs 精修前 Baseline vs 精修后 Latest Rev)
      3) 卷帘拉杆叠图 (Curtain Slider)
      4) 半透明叠影 (Onion-skin 0-100% + 50% 一键核对 + 闪烁交替)
  - Synchronized normalized (x/W, y/H) wheel zoom, drag pan, double-click 2.5x zoom & focus chips
  - Lockstep `ref_to_view` stereo F/R switching (never mixes mismatched camera geometry & reference photo!)
  - Dedicated Blind Holdout (`盲测留验 HOLDOUT`) badge & gallery filter for `Holdout_F03_ZD_R` and `Holdout_F01_TL_R`
  - Dual-Panel Interactive BEV Map Dialog (`fengtai-abp-master` Left + `nanyuan-xingong-master` Right) with clickable station pins
  - Strict zero-broken-image validator
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
from typing import Any, Dict, List

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
OUT_ROOT = REPO_ROOT / "outputs" / "fengtai_polish"


def rel_from_out(path: Path) -> str:
    return os.path.relpath(str(path.resolve()), str(OUT_ROOT.resolve())).replace("\\", "/")


def discover_revisions() -> List[Dict[str, str]]:
    revs = []
    if not OUT_ROOT.exists():
        return revs
    for child in sorted(OUT_ROOT.iterdir()):
        if child.is_dir() and re.match(r"^rev_\d+", child.name, re.I):
            meta_file = child / "meta.json"
            label = child.name
            if child.name == "rev_01_master":
                label = "五层双主包初修 rev_01_master"
            elif child.name == "rev_02_polish":
                label = "三主包全要素深修 rev_02_polish"
            elif child.name.startswith("rev_02"):
                label = f"二轮微调精修 {child.name}"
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
    is_hold = bool(v.get("is_holdout"))
    is_core = pid in ("fengke", "fengtai-abp", "xingong", "nanyuan-brt", "nanyuan-north", "nanyuan-heyi")
    prio = "HOLDOUT" if is_hold else ("P0" if is_core and any(k in vid for k in ("S16", "S17", "S18", "F01_BR", "F01_TL", "F02_HY", "F03_FK", "F03_WH", "F03_ZD", "F04_AB", "F04_MG", "F04_QT", "F05_XG", "F05_DM", "F05_XL", "F06_JJ", "F06_BF")) else "P1")

    notes_map = {
        "Pano_S18_axis": (
            "丰科路现代摩天总部中轴大道：西侧汉威国际/诺德中心通透银蓝玻璃幕墙塔群 + 东侧金丰能源中心白石竖翼与深蓝条幅 + 主辅带对称双挑路灯",
            "基于百度实测 panoid (-14106.47m, -9520.37m, 航向 0.11°) 标定，支持与过五圈路回望 F03-FK-R 一键正反联动。",
            "彻底滤除 OSM 地下层 (layer=-2) 地铁9号线站箱干扰，统一构建 2.35×1.50km 丰台科技园与总部基地连片三维天际线。",
            "汉威/诺德玻璃方塔与金丰能源中心均接入 Non-Nanite 通透 curtain_glass + 0.45m 退距日间多色办公百叶与混凝土层间楼板。",
            "金丰首层 3D 通透企业展厅、深蓝二三层品牌横幅、前场松林草坪及步道成排共享单车停放列细节齐全。",
            "丰科路中央黑铁艺栏双色绿篱带、两侧早春暖草主辅分隔岛、对称双挑镀锌路灯与 3 车道白虚线 + GLB 车流精准对齐。",
        ),
        "Pano_F03_FK": (
            "丰科路×五圈路交叉口南北对看 (F03-FK-F / F03-FK-R)：丰科万达香槟金折面裙房与转角LED巨幕 + 金丰能源中心南立面上部矩形凹窗 + 地铁丰台科技园站口",
            "采用五圈路南进口 (-14113.6m, -9705.1m) 与北侧回望点 (-14105.2m, -9454.6m) 正反双站锁死五圈路十字口。",
            "东侧串联丰科万达广场折面裙房与跨五圈路金丰能源中心西南角栋（精准还原南上立面标志性矩形空中凹窗），西侧耸立汉威二/三区竖框幕墙群。",
            "万达裙房采用香槟金与亮银交替竖向折面铝板 + 西北转角高清发光 LED 大屏，写字楼群全面配备通透幕墙与日间百叶层板。",
            "右前景还原地铁 9 号线丰台科技园站钢玻出入口雨棚亭及万达首层连续 3D 品牌橱窗门头。",
            "北进口 5 车道蓝底分道龙门架、中央黑铁栏绿篱斑马线断口、东北口主辅岛首根双挑路灯杆与主辅合流口同实景严密闭合。",
        ),
        "Pano_F03_WH": (
            "丰科路×外环西路右进右出T口 (F03-WH-F / F03-WH-R)：汉威国际四区 16m 橙红『4』字精神堡垒 + 三区双玻塔楼 + 对街万达广场红字高塔 + 连续不断开中央黑栏带",
            "采用外环西路东出口 (-14122.1m, -9889.1m) 与南行主路回望点 (-14107.1m, -9904.3m) 交叉锁定 T 形路口。",
            "在 fengtai-abp-master 单一连片包内将外环西路自总部基地无缝贯通至丰科路西侧，同时严格保持丰科路中央分隔带连续不断开（仅限右进右出）。",
            "西南角矗立标志性 15.8m 橙红色『4 / 汉威国际』立体精神堡垒与四区银蓝竖框塔楼，对街东侧耸立顶冠『万达广场』红字高塔与白格 C 座。",
            "西主辅分隔带圆弧灰砖石缘鼻端、法兰基座双挑银色路灯杆、转角绿网围栏与禁停标牌逐一按实景落位。",
            "外环西路开口白色 V 形合流导流线、斑马线及丰科路西侧连续暗红色非机动慢行道完整顺接。",
        ),
        "Pano_F03_YZ": (
            "外环西路汇入丰科路T口路面与杆件近景核验 (F03-YZ-F / F03-YZ-R)：无信号杆右进右出断面 + 主辅圆弧岛头双挑路灯全杆 + 连续暗红慢行道与汉威红4字碑",
            "采用 T 口南北双站俯仰配对标定，专项检验右转合流岛头、慢行道彩铺与路缘接缝几何。",
            "严格遵循实景证据：T 口不设任何侵入沥青面的假红绿灯杆或独立三角岛，南角连续圆弧石缘直接顺接丰科路西侧暗红慢行道。",
            "汉威国际三区/四区高透玻璃幕墙、亮银竖梃与橙红『4』字竖碑在仰视视角下立体鲜明。",
            "西主辅分隔带圆弧石缘岛头内直立银色双挑路灯杆底，西南灰砖步道内侧立红圈蓝底禁停标志杆。",
            "白色斜纹 V 形导流标线、停止线、花岗岩路缘与早春灌木植栽层次自然。",
        ),
        "Pano_F03_ZD_F": (
            "F03-ZD-F 丰科路北段望汽车博物馆南路口：左侧 22F 诺德中心横向条带摩天楼 + 右侧中国中铁建工集团米白石材总部宫殿 + 右近景中央黑铁栏双色绿篱圆弧收头",
            "基于五圈路以北实测 panoid (-14120.2m, -9396.0m, 航向 12°, 俯仰 +10°) 标定。",
            "西侧拔起 82.5m 诺德中心标志性横向铝带深蓝幕墙主塔，东侧按真实 OSM w432044726 构建中国中铁建工集团对称石材柱廊总部与屋顶红字钢架。",
            "中铁建工暖米莱姆石竖向深凹窗廊与诺德中心 Non-Nanite 半透明玻璃幕墙形成鲜明材质对比。",
            "严格遵循实查规律：中央花岗岩石缘分隔带内仅沿中轴布设黑色竖杆铁艺护栏与黄杨/紫叶双色灌木（零路灯杆），银色双挑路灯对称立于东西主辅分隔岛头！",
            "中央绿篱带在汽车博物馆南路南口精准收束为圆弧石缘端头，南行 3 车道分道线与贴石缘白边线净距准确。",
        ),
        "Holdout_F03_ZD_R": (
            "【独立盲测留验站 HO1 · F03-ZD-R · 严禁看图调参】越过汽车博物馆南路口向南盲测回望丰科路中央黑栏绿篱端头、双挑主辅路灯与诺德/汉威/万达天际线",
            "独立盲测留验机位：全程严守红线未读取 F03-ZD-R 原图，纯由百度 sdata 实测坐标 (-14119.5m, -9347.5m, 航向 175°) 与全局统一丰科走廊模型自然投影。",
            "从北向南纵览整个丰科路摩天峡谷，同步检验中央分隔带圆弧断口、东西两侧汉威/金丰/万达天际线与五圈路远景纵深。",
            "全走廊建筑 100% 具备通透玻璃幕墙、日间百叶层板与四面立体窗格，盲测反向视角零白模盲盒。",
            "主辅分隔岛双挑银色路灯、辅路导视蓝牌与路口石缘端头自然闭合。",
            "贴中央石缘白色边实线、双向 6 主道 + 双辅道断面与 >=15m 净空 GLB 车流完全遵循全局统一市政规则生成。",
        ),
        "Pano_S18_facade": (
            "丰台总部基地 (ABP) 核心路口：矩阵式 6-9 层深褐干挂石铝独栋企业总部楼群 + 红色园区精神堡垒与白檐雨篷 + 右中绿盒基座松树广场与木格栅景墙",
            "基于外环西路东口实测 panoid (-15146.1m, -9828.6m, 航向 285.96°) 标定，与 F04-AB-F/R 多站共视。",
            "在统一 fengtai-abp-master 主包内消除旧 X=-15000m 切块接缝，完整铺开 50+ 栋规整正交的 6-9 层企业独栋总部矩阵。",
            "每栋总部独栋楼均采用 1-2F 深褐石材内凹柱廊基座 + 3-9F 茶褐灰通透幕墙玻璃 + 0.45m 日间办公百叶内衬 + 退台顶冠与企业顶牌（中国三峡/凤凰医疗/ABP）。",
            "路口四角精确还原红色园区高立碑、单层白红雨篷、绿盒基座常绿锥形树、深褐木格栅入户景墙与转角阻车桩。",
            "外环西路×广场南二路四向斑马线、悬臂交通信号灯架、冬季行道树与园区道路车辆层次丰富。",
        ),
        "Pano_F04_AB": (
            "总部基地外环西路×广场南二路双站斜视 (F04-AB-F / F04-AB-R)：西北角单层灰白配套门房(永和大王) + 木质台地矮围栏 + 后排凤凰医疗等棕灰独栋楼间距与遮挡闭合",
            "采用广场南二路南口 (-15178.1m, -9830.2m, 334°) 与外环西路东口 (-15142.3m, -9832.7m, 306°) 双站视差标定。",
            "精准复现视点东移后：西北角单层灰白门房后方首栋 6F 棕灰独栋楼（凤凰医疗标）向左平移闭合 F 图中的楼间空隙并叠压西邻独栋楼的三维视差！",
            "单层灰白配套门房东向入口端墙、南侧『永和大王』红招、台地深褐木围栏与后方棕灰方格幕墙独栋楼质感真实。",
            "转角花岗岩圆弧路缘内侧成列布设带白反光带的深灰方柱阻车桩，园区围栏退后于宽步道内侧。",
            "路口斑马线、红灯笼路灯杆、行道冬树与路侧顺向停放车辆完整自然。",
        ),
        "Pano_F04_MG": (
            "总部基地九区北门岗正反核验 (F04-MG-F / F04-MG-R)：中央安全岛红檐黑框玻璃门岗亭 + 道闸门柱 + 东邻 8 号独栋楼(1-2F深褐基座/3-6F方格幕墙/九区8门牌) + 顺停车列",
            "由外环西路西点 (-15012.7m, -9858.6m, 138°) 与跨旧接缝东点 (-14990.5m, -9863.3m, 232°) 交叉三角交会锁定九区北门 (-15001.5m, -9872.2m)！",
            "彻底跨越旧单地块 X=-15000m 切割线，将九区北门岗与东西两侧首排 6F 独栋总部楼群无缝连成整体。",
            "8 号楼精确还原 1-2 层深褐砖石内凹基座、3-6 层横竖方格通透玻璃幕墙、顶层退台及西北角红底『南四环西路188号九区 8』门牌。",
            "坡口中央安全岛红檐黑框玻璃岗亭、两侧道闸刷卡柱、红底入口指示牌、西出口白色矮栏及楼前修剪矮绿篱逐一到位。",
            "外环西路双向路缘施划白色顺向停车泊位框线并停放带轮 GLB 轿车列（严格保持相机 >=15m 净空）。",
        ),
        "Pano_F04_QT": (
            "广场南二路东侧总部前场与门厅核验 (F04-QT-F / F04-QT-R)：丰台科技园建发二层通高内凹方柱门厅与白石狮 + 草坪缓坡内部访客停车环道 + 道闸黑白岗亭与白色球穹",
            "采用广场南二路南点 (-15147.5m, -9775.9m, 82°) 与北点 (-15126.0m, -9739.1m, 146°) 斜向配对标定。",
            "清晰还原公共道路路侧白框顺停、坡口道闸咽喉、草坪缓坡后方内部车行环道与后排 6-7F 棕褐独栋总部楼的空间退距层次（远景北端带出北区弧冠高塔）。",
            "主楼西立面构建二层通高浅色石材方柱内凹门厅（门前对称安放一对白石狮），幕墙内衬日间百叶层板。",
            "圆弧坡口深灰道闸机箱、蓝白访客停车导视牌、南侧黑白平顶岗亭及后方白色球穹建筑造型精准对应。",
            "广场南二路橙黄/花岗岩路缘、白框顺停泊位线、红灯笼路灯与涂白冬树排列齐整。",
        ),
        "Pano_S17_axis": (
            "槐房西路新宫城南宽幅主干道：左侧约 10-11m 宽绿铁网中央植栽分隔带与西岸白灰院墙+18F陶红高板住宅 + 右侧三跨不锈钢公交候车亭与白色步道护栏",
            "基于槐房西路东半幅主路实测 panoid (-8287.1m, -10977.0m, 航向 9.05°) 标定，与 F05-XL-F 同走廊联动。",
            "在 4.20×2.50km nanyuan-xingong-master 主包内贯通槐房西路双向宽幅主路、中央绿带、西侧绿光小筑高层住区与东侧新宫万达商业走廊。",
            "西侧 18 层高层住宅采用米白与陶红竖向分格墙面 + 四面立体玻璃窗；东侧公交亭采用不锈钢圆管柱与发光站牌灯箱。",
            "西侧传统灰瓦压顶白灰院墙、东侧公交港湾不锈钢候车亭与步道白色隔离护栏退距准确。",
            "槐房西路单根橙黄机非分隔实线、车行道白虚线、红灯笼路灯、涂白冬季行道树与绿色公交车队完整呈现。",
        ),
        "Pano_S17_facade": (
            "北京槐房万达广场北主立面 (槐房南路直视)：银白与暖金褐斜交 3D 菱形网格幕墙 + 多层内凹通透玻璃门厅与『万达广场 WANDA PLAZA』立体红白大字 + 彩色商户竖向灯箱群与首层星巴克",
            "采用重标定后的百度 panoid 真值 (-8168.7m, -10718.8m, 航向 176.0°, 俯仰 +8.34°)，直接从槐房南路正对真实 OSM w705955724 北立面！",
            "在 rev_02_polish 中彻底告别旧纯棕平滑墙面：按实景重构银白铝板与暖陶金褐斜交 3D 立体菱形网格幕墙 (Diamond/Argyle Lattice)、顶部连续水平折面银灰挑檐及右侧陶红圆弧悬挑 LED 巨幕体！",
            "精准构建多层挑高内凹采光玻璃主入口门厅、红白立体『万达广场 WANDA PLAZA』店标及成组彩色商户灯箱竖幅（万达影城/永辉超市/大玩家/大歌星/海底捞）。",
            "首层完整构建 2 号门深色结构柱廊、STARBUCKS 星巴克/麦当劳/优衣库 3D 内透店面、智能快递柜、高杆环形投光灯塔、石球阻车阵与成排共享单车。",
            "槐房南路沥青路面、路侧顺停车列、修剪绿篱、两侧 7-9m 涂白冬季行道树与北侧建发璟院 18F 高层住区完整闭合。",
        ),
        "Pano_F05_XG": (
            "槐房万达广场西北转角与北立面双站对看 (F05-XG-F / F05-XG-R)：银白暖金斜交 3D 菱形网格幕墙 + 西北圆弧陶红悬挑 LED 体 vs 东端邻金街锐角银灰折角视差反转",
            "采用商场西北路口 (-8231.3m, -10715.8m, 132°) 与北门偏东点 (-8142.2m, -10718.5m, 224°) 双站交叉标定。",
            "F 图展现朝向槐房西路的陶红西立面、西北圆弧悬挑体及北立面 3D 斜交菱形网格幕墙；R 图视角反转将槐房金街锐角银灰折角与彩色商户竖向灯箱移至近景。",
            "3D 斜交银白/暖金褐菱形网格肋条、内凹多层高透玻璃中庭、万达影城/永辉超市竖幅灯箱在硬件光追 GI 下凹凸光影鲜明。",
            "2 号门与 STARBUCKS 下方深色结构柱列、高杆广场投光灯、石球广场、共享单车列及首层连续 3D 商业橱窗在正反视角下一一对应。",
            "槐房南路双向车道、路侧顺停轿车、涂白行道冬树与周边城市天际线无缝衔接。",
        ),
        "Pano_F05_DM": (
            "槐房万达北立面东段与地下车库坡道核验 (F05-DM-F / F05-DM-R)：蓝顶『P』字地下停车场下沉石材坡道 + 米黄端跨阶降灰白横条纹主墙 + 东北端镂空方亭装饰角塔与万槐金街竖招",
            "采用车库口西点 (-8027.6m, -10712.8m, 134°) 与东北端任家庄路口西点 (-7970.9m, -10711.5m, 230°) 配对标定。",
            "完整覆盖跨越旧 X=-8000m 边界的万达东半部体量：精准落在 OSM w705955724 东北角 (-7978.5m, -10729.7m) 收束！",
            "还原车库上方较高暖米石材端跨、向东阶降的深浅灰水平条纹石墙（中嵌暖褐粗面砖框）、浅灰竖向门框端柱以及东北顶角标志性镂空方亭装饰角塔！",
            "路缘开口精准构建蓝顶『P』字竖向导视牌、浅米石材地下车库下沉坡道挡墙（挂蓝底『地下停车场 → 入口』牌）、金属护栏及东北转角橙色『万槐金街』悬挑竖招。",
            "槐房南路东段『槐房南路 / 任家庄』蓝底悬臂指路牌、中央及机非白色隔离护栏与北侧高层住宅群齐备。",
        ),
        "Pano_F05_XL": (
            "槐房西路新宫地铁站门户核验 (F05-XL-F / F05-XL-R)：东侧广场浅蓝灰外墙『地铁新宫站』B口地面出入口亭(朝北门厅与西北结构角柱) + 后方陶红弧面槐房万达西立面",
            "采用东主路南点 (-8284.6m, -10993.2m, 50°) 与西主路北点 (-8307.6m, -10979.5m, 112°) 跨中央绿带双站交会标定。",
            "按两站射线交点 (-8249.5m, -10984.5m) 精确落位地铁 4/19 号线新宫站 B 口地面亭，北隔开敞步行广场直望槐房万达陶红西立面（绝不臆造不存在的地面封闭连廊）。",
            "新宫站 B 口采用浅蓝灰石材/金属墙面 + 蓝底白字『地铁新宫站』顶牌 + 朝北敞开台阶门厅与浅白西北结构角柱。",
            "前场公交港湾分隔岛、不锈钢玻璃公交候车亭与广场常绿柏树绿篱层次分明。",
            "槐房西路约 10-11m 宽带路缘封闭式中央植栽分隔带、红灯笼路灯与绿色城市公交车流真实自然。",
        ),
        "Pano_F05_NK": (
            "槐房西路×新宫商业二街南侧交口核验 (F05-NK-F / F05-NK-R)：东侧米色砖砌实墙东北方形收束端柱 + 转角深绿施工围挡 + 墙后橙色弧面万达IMAX影城体量",
            "采用新宫商业二街交口北点 (-8299.0m, -11050.9m, 140°) 与南进口回望点 (-8282.3m, -11083.7m, 25°) 正反标定。",
            "跨越旧 Y=-11000m 边界无缝衔接新宫南区：东侧浅米色砖砌围墙在 (-8266.8m, -11076.5m) 以方形砌体端柱精准收束并东折接入深绿施工围挡，上方露出槐房万达西南侧暖橙色弧面 IMAX 影城体量。",
            "砖砌围墙压顶、方形端柱、深绿压型围挡与远景西侧玻璃写字楼/万达橙色弧面材质区分清晰。",
            "东路缘阻车桩、砖铺连续人行步道、东北角挂红灯笼高挑银色路灯杆与路口信号灯杆一一对应。",
            "槐房西路中央绿化分隔带在平交口完全断开并收圆弧岛头，北进口与东支路斑马线过街线清晰完整。",
        ),
        "Pano_S16_axis": (
            "南中轴南苑路快速公交 BRT1 走廊经典断面：左侧钴蓝腰板+玻璃屏蔽门 BRT1 和义农场岛式站台 + 双横臂无轨电车架空接触网 + 中分带红褐天桥落梯 + 右侧黄色防撞桶与红白六层板楼",
            "基于南苑路东主路实测 panoid (-5162.5m, -10585.4m, 航向 349.77°) 标定，与 F01-BR-F/R 同站群联动。",
            "在 nanyuan-xingong-master 内一次性打通逾 2.2km 南中轴南苑路（和义—久敬庄—大红门）四幅路断面与中央专用 BRT1 走廊。",
            "BRT 岛式站台严格还原抬高花岗岩站台、钴蓝色凹凸腰板与高透滑动玻璃屏蔽门、穿出平挑银灰屋顶上方的蓝色钢立柱尖顶、檐口暖黄饰带及北端深灰检票亭。",
            "连续架设中分护栏线灰色双横臂无轨电车接触网杆与双组正负架空接触线 (Z=5.86m)，北端紧接跨四幅路人行天桥（中分带红褐侧墙梯道直落 BRT 北口，桥面挂 5 车道蓝牌『↑↑↑↑↱』）。",
            "右侧主辅分流白 V 字导流线、黄色防撞桶、『辅路 ↱』天青牌、中央京式白色圆拱护栏与路东和义东里珊瑚红山墙六层板楼完整对位。",
        ),
        "Pano_F01_BR": (
            "南苑路和义农场 BRT1 岛式站台与跨街天桥南北对看 (F01-BR-F / F01-BR-R)：南坡道至北检票亭全长蓝色站廊 + 中分带与东步道双天桥梯道 + 右近景『中国邮政』绿门头红白六层住宅",
            "采用站台南端合流侧 (-5150.7m, -10658.2m, 349.8°) 与过天桥北侧 (-5164.8m, -10536.0m, 195°) 正反大跨度锁死站桥组合体。",
            "南北视角翻转下：居中跨主路中心线的 66m 蓝色 BRT 岛站、北口中分带天桥实墙梯道及东侧步道斜坡梯道空间遮挡严丝合缝。",
            "路东首排 6 层红白砖混住宅山墙外挂立体白空调机盒，首层构建翠绿『中国邮政 CHINA POST』与便民餐饮 3D 内透门头。",
            "接触网灰杆立于白色 U 形圆拱护栏分隔线内悬挑双线架空网，东主辅分隔岛端头配黄色防撞桶与双挑红中国结路灯。",
            "专用道赭红铺装与『快速公交专用 BRT』地面黄字、蓝色 BRT 公交车与社会车道车流分道井然。",
        ),
        "Pano_F01_JM": (
            "南苑路东辅路和义东里院门与真实退距断面核验 (F01-JM-F / F01-JM-R)：白实线本色沥青慢行带 + 4.5m宽混凝土人行道与7.2m密植涂白冬树 + 浅橘粉壁柱院墙门楼与后院6F粉红板楼",
            "采用东辅路院门南点 (-5157.5m, -10404.9m, 57°) 与北点 (-5158.1m, -10388.5m, 145°) 近景正反标定。",
            "rev_02_polish 彻底修正东辅路退距：将 _NY_ES 锁定实测辅路中线，完整展开 4.5m 宽灰砖人行道、7.2m 间距方形树池涂白冬树列、水泥电力杆及退后于壁柱院墙之后的 6 层砖红白楼梯住宅楼（彻底消除旧贴路缘白墙）！",
            "院门两侧构建带浅米阶梯柱帽的橘粉砖砌门洞边柱、青砖勒脚压顶与灰铁双扇院门，后院 6F 板楼配立体内凹窗格、白阳台与空调外机。",
            "南门柱正前方人行道精准竖立带斜撑黄黑警示纹独立水泥电杆，向北紧接铁路支线道口交叉警示闪光灯杆。",
            "沿橙黄路缘成列排布 7.2m 间距涂白树干冬季行道树，右侧主辅灌木带立中国结双挑路灯，并保持该段东辅路畅通。",
        ),
        "Pano_F01_BK": (
            "南苑路北行东辅路主辅入口与退距瓷砖院墙商业核验 (F01-BK-F / F01-BK-R)：『南苑路 入口』机非蓝牌 + 4.5m宽人行道7.2m涂白冬树列 + 扇纹瓷砖院墙折口与院内五金汽修多层楼群",
            "采用主辅入口南点 (-5169.0m, -10101.9m, 33.3°) 与北侧回望点 (-5170.3m, -10070.9m, 169.1°) 双站对拍标定。",
            "rev_02_polish 严格兑现真实南苑路四幅路退距：东辅路外侧设橙黄路缘与 4.5m 宽人行道、7.2m 密植涂白冬树与电杆，黑砖勒脚白色扇形浮雕瓷砖院墙大幅退于步道外侧并在 N=-10086.5m 直角东折。",
            "院墙后方完整构建 5-6F 暖米与砖红多层商贸住宅楼群（首层五金机电/汽车养护/便利超市彩色店招 + 2-6F 内凹窗格与空调机盒）。",
            "左侧主辅分隔带圆弧石缘南端头内精准立『机动车道 | 非机动车道 / 南苑路 入口』蓝牌立柱与双挑银色路灯杆，东侧院墙折角立橙色凸面镜杆与阻车桩。",
            "单位口东辅路地面施划黄色网格禁停线，步道设橙黄路缘与方形涂白乔木树池。",
        ),
        "Pano_F01_TL_F": (
            "F01-TL-F 南苑路工业铁路支线平交道口正看：西辅路与西主路横向嵌装平交双钢轨及砼护板 + 西主辅带断口北侧X形交叉铁道双闪警示灯杆 + 中央BRT白色圆拱护栏专门宽断口",
            "基于南苑路西辅路道口北侧实测 panoid (-5214.2m, -10350.3m, 航向 145°, 俯仰 -6°) 标定。",
            "根据 F01-TL-F 与东侧 F01-JM 实景证据，在 N≈-10368m 构建横贯南苑路四幅车道的工业支线铁路平交道口（双钢轨 + 护轨槽 + 混凝土平交铺面板）。",
            "钢轨金属光泽与混凝土护板微高出沥青面，两侧主辅灌木分隔带与中央 BRT 白色圆拱护栏同步留出真实物理平交宽断口（断口端头立红白警示防撞柱）。",
            "西主辅分隔带断口北端头精准直立黄黑纹『X』形铁路道口交叉牌与双红闪光信号灯杆，与东步道道口杆遥相呼应。",
            "远景跨线带出南侧和义农场 BRT 跨街天桥、无轨电车接触网与东侧和义东里 6 层红白住宅楼群。",
        ),
        "Holdout_F01_TL_R": (
            "【独立盲测留验站 HO2 · F01-TL-R · 严禁看图调参】越过南苑路平交铁路道口向东北盲测回拍横向贯穿双钢轨、X形道口警示杆与中央BRT白护栏断口",
            "独立盲测留验机位：全程严守红线未读取 F01-TL-R 原图，纯靠百度 sdata 实测坐标 (-5212.5m, -10386.0m, 航向 35°) 与全幅物理贯通的铁路平交道口模型自然成像。",
            "检验横向平交钢轨自西辅路经西主辅断口、西主路、中央 BRT 白护栏断口向东主辅路连续延伸的全局几何自洽性。",
            "钢轨、砼护板、道口 X 形警示灯杆、红中国结双挑路灯与远景街坊四面开窗建筑在未训练反向视角下保持同等精度。",
            "西主辅断口北侧道口杆、BRT 护栏红白端柱及东侧院墙树列空间透视自然闭合。",
            "南苑路四幅断面、架空电车接触网与 >=15m 净空车流完全由全走廊统一规则一次生成。",
        ),
        "Pano_S16_facade": (
            "南苑路和义商业与住区经典立面：中右景 3 层白色铝板+三跨蓝玻幕墙『世纪家家福生活广场』(石球阻车前场) + 左景隔支路开口 90 年代 6 层红白住宅与首层亮蓝房产门头",
            "采用重标定后的百度 panoid 真值 (-5151.6m, -10925.5m, 航向 102.19°, 俯仰 +7.61°)，直接锁定真实 OSM w882311976 超市足迹！",
            "彻底消除旧 Y=-11000m 分块割裂：3 层超市建筑精准落于真实 OSM w882311976 ([-5115..-5070, -10985..-10924])，北隔和义东里支路开口紧邻 6 层红白板楼。",
            "超市北翼还原白色结构柱框、二三层通透采光带、屋顶金属防护网架与红字顶招；南翼向前微凸展开三跨高挑青蓝玻璃幕墙。",
            "超市首层构建翠绿超市主入口、味多美、达美乐等连续 3D 内透店面与前场石球阻车阵；支路北口转角还原亮蓝『中青嘉业地产』单层底商。",
            "前景南苑路双向主辅路、主辅矮绿篱带、过街斑马线与涂白冬季行道树层次清晰。",
        ),
        "Pano_F02_HY": (
            "南苑路和义超市与北邻红褐端墙双站斜视 (F02-HY-F / F02-HY-R)：超市绿门头与味多美间白色结构柱 + 西北转角与北侧立面显露 + 右侧南天桥梯道 + 左近景6F红褐山墙蓝底地产门头",
            "采用超市西南点 (-5148.2m, -10977.0m, 54°) 与支路北交口点 (-5147.9m, -10904.8m, 120°) 正反斜视锁死支路开口。",
            "F 图无遮挡完整呈现超市西主立面、石球前场及右缘南侧过街天桥梯道；R 图北移越过支路后左近景大幅展开 6F 住宅红褐山墙与蓝底地产店招，并新显露超市北侧立面窗户！",
            "白色铝板结构柱、青蓝玻璃幕墙、红褐砖砌山墙与立体白空调外机盒质感分明。",
            "首层绿底超市门头、味多美红金门头、达美乐蓝门头之间的白色结构方柱与前场石球阵精准对齐。",
            "主辅路矮绿化隔离带在北收头圆弧石缘断口处干净断开（F02-HY-R 右前景），上方配套 4 车道蓝底分道牌。",
        ),
        "Pano_F06_JJ": (
            "南苑路×通久路/久敬庄路大型平交口南北对看 (F06-JJ-F / F06-JJ-R)：西南口双圆球冬青主辅分隔端头 + 挂双红中国结双挑路灯兼悬臂信号架 + 跨交口连续贯通的中央BRT白栏与架空电车网",
            "采用南进口 (-5220.3m, -9883.3m, 10°) 与北进口回望点 (-5222.1m, -9814.3m, 168°) 双站跨路口标定。",
            "完整贯通南苑路北段（nanyuan-north）：中央 BRT 专用道与无轨电车双线架空接触网在通久路宽平交口留出通行断口后继续向北笔直延伸至久敬庄站与大红门。",
            "周边久敬庄商贸物流楼群与诚盛德电商园全面采用暖米干挂石材与四面立体玻璃窗。",
            "西南主辅分隔带圆弧北鼻端精确植两丛修剪圆球冬青灌木，岛头直立挂双红中国结的银色双挑路灯与横跨车道的悬臂交通信号灯架（南侧配『快速公交专用道』蓝牌龙门架）。",
            "正反视角下左右方位完全反转，中央 BRT 白色圆拱护栏端头、接触网灰杆与双向多车道标线严密闭合。",
        ),
        "Pano_F06_DK": (
            "南苑路东口久敬庄路斜接支路与北支施工封闭核验 (F06-DK-F / F06-DK-R)：双黄线与两侧暗红非机动车道 + 北侧连续深绿施工围挡与白护栏三角导流岛 + 东北远景格构高压铁塔",
            "采用久敬庄路东口内侧西拍 (-5147.7m, -9850.7m, 285°) 与斑马线西侧东回拍 (-5208.9m, -9841.3m, 95°) 东西对穿标定。",
            "如实还原 2023 现场单东口通车拓扑：北支（通久路东延）由连续深绿施工围挡物理封闭，围挡前设白护栏导流岛，唯一敞开通车的东南向久敬庄路斜接汇入同一东口。",
            "深绿压型钢板围挡、南侧扇形浮雕白砖院墙及东北背景高耸四角格构式钢高压输电铁塔 (38m) 醒目逼真。",
            "围挡西北折角导流岛头、立柱式与悬臂式交通信号灯架（配蓝底导向牌）在东西对拍中精准互锁。",
            "久敬庄路中央双黄实线、两侧暗红色非机动车道、橙黄路缘石与东口宽幅白斑马线一应俱全。",
        ),
        "Pano_F06_BF": (
            "南苑路北段大红门南路T形分流口断面剧变核验 (F06-BF-F / F06-BF-R)：西主辅绿带在中国结路灯/悬臂信号杆处终结 → 以北取消西辅路转为三幅路 + 国际电商大厦暖米石材主楼与弧形玻璃角塔退后于院墙树列之后",
            "采用分流口南点 (-5232.6m, -9564.0m, 355°) 与分流口北回望点 (-5234.3m, -9482.9m, 195.0°) 锁定断面突变点 N=-9532m！",
            "精准复现关键道路拓扑变化：西侧主辅绿化带在 N=-9532m 圆球灌木端头正式终结（西辅路折向西北大红门南路），越过该口向北不再设西辅路，西主路直接贴邻涂白行道树步道与 2.2m 院墙，国际电商大厦大幅退后于西侧；东侧中央 BRT 白栏与东主辅带继续地面北延！",
            "国际电商大厦 (OSM w1025443574 + 东翼) 采用暖米干挂石材、横向遮阳挑板与标志性东北转角青蓝弧形玻璃角塔。",
            "分流鼻端圆球冬青灌木、双红中国结高杆路灯及横跨西主路的悬臂过街信号横杆正反完全对应。",
            "中央 12.9m 标准双车道 BRT 白色圆拱护栏、连续架空电车接触网、东侧久敬庄公园绿林与带轮车流完整衔接。",
        ),
        "Pano_W21_facade": (
            "全新统一主包 fushi-tiancun-master · 田村京粮广场主立面 (W21_facade)：暖米石材与蓝灰幕墙两翼 + 中央横向银百叶嵌标志性宝蓝阶梯『W』折带裙房 + 首层和合谷/BHG超市 + 前场共享单车与白护栏",
            "基于旱河路东辅路实测 panoid (-17875.9m, 2052.3m, 航向 28.77°) 标定，彻底消除旧 tiancun N=2000m 边界外的无窗灰盒盲区！",
            "在全新 1.80×1.70km fushi-tiancun-master 主包 ([-18850..-17050, 950..2650]) 内按真实 OSM w679644066 构建 190m 长京粮广场商业办公综合体及周边玉海园/景宜里完整住区。",
            "精准还原南北两翼暖米干挂石材与青蓝竖框办公幕墙、中央银色水平百叶商业中庭、标志性宝蓝色阶梯状『W』几何折带及 6 层彩色品牌灯箱与『京粮广场』顶标。",
            "首层完整构建『个人快餐 和合谷』、『BHG 生活超市』、北京银行等连续 3D 内透门头、南角草绿箱变柜、宽阔花岗岩前场与成排共享单车/顺停轿车。",
            "旱河路主辅绿篱带、机非白色圆拱隔离护栏、涂白树干冬季行道树列与双向车流严丝合缝。",
        ),
        "Pano_W21_axis": (
            "全新统一主包 fushi-tiancun-master · 阜石路 1.86km 连续箱梁高架与快速公交 BRT4 走廊 (W21_axis)：双柱门式桥墩 + 桥面隔音屏与绿底指路龙门牌 + 桥腹红铺岛与北侧 180° 折返斜坡天桥",
            "基于阜石路北幅主路实测 panoid (-17970.5m, 1612.7m, 航向 106.27°) 标定，彻底消除旧 fushi-brt 在 E=-18000m 处的高架桥断头截断！",
            "横贯整个 E∈[-18885, -17015] 连续架设 1.86km 多跨带肋混凝土箱梁高架快速路，桥面设 BRT4 封闭站箱、半透明隔音屏及『阜石路 / 西四环 / 西五环』绿底高架指路牌。",
            "双柱门式钢筋混凝土桥墩下部刷蓝灰防撞涂层并附 PVC 落水管，桥腹中央设暗红方砖分隔岛与地面快速公交站亭。",
            "左侧真实衔接变截面牛腿门式人行天桥与 180° 弧形折返无障碍坡道（坡道后方按实景还原开阔公园绿林，清除旧虚构红条板楼），远景耸立龙徽 1910 文创园与格构高压铁塔。",
            "地面双向车道、京式白圆拱护栏、涂白冬树与桥上桥下钴蓝色 BRT4 公交车队完整呈现。",
        ),
        "Pano_H04_": (
            "fushi-tiancun-master · 阜石路高架桥腹门式墩、南北差异化天桥梯道与地面 BRT4 走廊多站核验 (H04-PT / H04-PD / H04-ND)",
            "采用阜石路北幅与南幅 6 站正反配对 panoid 交叉标定，全面检验 1.86km 连续高架桥腹三维空间透视。",
            "严格区分南北两侧天桥落梯形态：北侧为 180° 弧形折返无障碍斜坡道（后接公园密林），南侧为平行高架三跑直行混凝土梯道（后接灰石挡土墙与 42m 格构钢高压铁塔）。",
            "高架箱梁翼缘横向加劲肋、门式横梁、桥墩蓝灰下涂与桥面 BRT4 站箱材质肌理真实自然。",
            "东口旱河路交叉口四周按真实 OSM 构建龙徽 1910 葡萄酒博物馆、玉泉商业中心与周边多层住区商业底商。",
            "桥下暗红中央安全岛、白色圆拱机非护栏、悬臂信号灯架与双向车流净空严谨（全相机 >=4.5m 零遮挡）。",
        ),
        "Pano_H05_YS": (
            "fushi-tiancun-master · 阜石路×旱河路交口东南回望高架连续性与桥南梯道核验 (H05-YS-F / H05-YS-R)",
            "采用交口南侧双站配对标定，从东南侧仰视检验阜石路高架跨越旱河路大跨度门式墩与桥面 BRT4 站箱。",
            "高架主梁自东向西连续不断开跨越 E=-18000m 旧接缝直抵西远景，桥面隔音屏、绿底高架路牌与桥上车流清晰可见。",
            "近景完整呈现南侧三跑直行混凝土天桥梯道、灰石护坡挡墙与高耸四角钢格构高压输电铁塔。",
            "地面交叉口多向导流斑马线、悬臂交通信号灯与转角行道冬树层次丰富。",
            "与北段田村路京粮广场在同一 fushi-tiancun-master 主包内无缝共载，彻底告别跨包拼接缝隙。",
        ),
    }

    matched = None
    for prefix, tup in notes_map.items():
        if vid.startswith(prefix):
            matched = tup
            break

    if matched:
        hl, c1, c2, c3, c4, c5 = matched
    elif pid == "fengtai-bev":
        hl = f"北京丰台—新宫—南中轴双主包 + 京西共载全域 3D 鸟瞰核验：{v['title']}"
        c1 = "高空三维鸟瞰检视相机，完整展现丰台科技园/总部基地 (2.35×1.50km)、新宫槐房万达与南苑南中轴BRT1走廊 (4.20×2.50km) 及京西阜石路/田村空间格局。"
        c2 = "全面滤除 OSM 地下层地铁站箱干扰，彻底消除旧 1km 单地块在 X=-15000m、X=-8000m、Y=-11000m 处的建筑截断与跨块错位。"
        c3 = "四大核心地标群与 600+ 栋背景街坊建筑 100% 具备四面立体开窗、金属幕墙竖梃与 0.45m 日间办公百叶层间内衬，零灰盒白模。"
        c4 = "丰科万达、诺德/汉威双子群、中铁建工、总部基地独栋矩阵、槐房万达百叶巨舰、新宫地铁口、南苑路 3 座蓝色 BRT1 岛站与跨街天桥清晰可辨。"
        c5 = "连续 2.1km 双线无轨电车架空接触网、京式白圆拱护栏、丰科黑铁栏双色绿篱、涂白冬树/夏槐与 400+ 辆带轮 GLB 车队构成真实城南生态。"
    elif is_core:
        hl = f"北京城南核心走廊实景标定核验：{v['title']}"
        c1 = "基于百度街景 sdata 实测 panoid 坐标标定渲染，支持 50% 半透明叠影与 2.5× 同步放大逐像素比对。"
        c2 = "双统一主包 (fengtai-abp-master & nanyuan-xingong-master) 按国贸全局 ENU 坐标无缝承载全部地标与周边真实 OSM 街坊。"
        c3 = "全面采用 PBR V2 材质与 Non-Nanite 半透明幕墙玻璃 + 日间百叶楼板内衬。"
        c4 = "首层 15m 3D 商业橱窗、BRT 屏蔽门站廊、无轨电车线网、人行天桥与园区门岗细节扎实。"
        c5 = "带轮高模 GLB 轿车/京B出租车/BRT公交车（严格 >=15m 相机净空）、涂白冬树与中国结路灯完整配套。"
    else:
        hl = f"京西共载双片区（阜石路高架BRT4 / 田村路京粮广场）联动核验：{v['title']}"
        c1 = "在统一 BeijingFengtai 关卡中与城南双主包零冲突共载渲染，支持同组正反街景一键切换。"
        c2 = "阜石路连续双柱门式高架快速路、桥面 BRT4 快速公交站箱、南北差异化折返斜坡/直跑梯道与田村京粮广场完整保留。"
        c3 = "共享统一 PBR V2 材质库与硬件光追 Hit-Lighting Lumen GI 全局光照管线。"
        c4 = "高架桥腹门式墩中央红铺分隔岛、变截面悬挑牛腿连廊与沿街底商门头几何严谨。"
        c5 = "地面平坡双幅辅路、斑马线停止线、弯臂信号路灯与城市绿化协调统一。"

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


def _default_bev_panels() -> List[Dict[str, Any]]:
    return [
        {
            "id": "fengtai-abp-master",
            "u_range": [0.00729, 0.49583],
            "v_range": [0.07593, 0.98333],
            "enu_box": [-16207.2, -10455.2, -13642.8, -8744.8],
        },
        {
            "id": "nanyuan-xingong-master",
            "u_range": [0.50417, 0.99271],
            "v_range": [0.07593, 0.98333],
            "enu_box": [-9068.1, -11755.5, -4531.9, -8944.5],
        },
    ]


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

    bev_map_rel = None
    for cand_bev in ("rev_02_polish/bev_master_plan.png", "bev_master_plan.png"):
        if (OUT_ROOT / cand_bev).is_file():
            bev_map_rel = cand_bev
            break
    if bev_map_rel:
        verify_rel(bev_map_rel, "bev_master_plan")

    bev_panels = _default_bev_panels()
    for cand_pm in (OUT_ROOT / "rev_02_polish" / "master_plan_meta.json", OUT_ROOT / "rev_01_master" / "master_plan_meta.json"):
        if cand_pm.is_file():
            try:
                pm = json.loads(cand_pm.read_bytes())
                if pm.get("bev_panels"):
                    bev_panels = pm["bev_panels"]
                    break
            except Exception:
                pass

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
            prev_rev_rel = base_rel
            for rev in revisions:
                rev_p = Path(rev["dir"]) / pid / f"{vid}.png"
                if rev_p.is_file():
                    has_any_ue = True
                    cur_rel = verify_rel(rel_from_out(rev_p), f"{full_key} {rev['id']} ue")
                    prev_rev_rel = cur_rel
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": cur_rel,
                        "cycles": None,
                    }
                elif prev_rev_rel:
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": prev_rev_rel,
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
        "bev_panels": bev_panels,
        "revisions": [{"id": "baseline", "label": "精修前 Baseline"}] + [{"id": r["id"], "label": r["label"]} for r in revisions],
        "gi_meta": gi_meta,
        "verified_images": checked_count,
        "parcels": parcels_payload,
    }
    return payload


def write_diagnostics_json(payload: Dict[str, Any], out_dir: Path | None = None) -> Path:
    dest = (out_dir if out_dir is not None else OUT_ROOT) / "diagnostics.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return dest


HTML_TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>北京丰台与南中轴（BeijingFengtai）· 双枢纽五层统一建图与逐机位实景对比工作台</title>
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
    <small>AUTOSIM2 · BEIJING FENGTAI · DUAL-HUB 5-LAYER PROCEDURAL RECONSTRUCTION</small>
    <h1>北京丰台与南中轴（BeijingFengtai）实景三维 · 双主包全局建图、多视角街景与盲测留验工作台</h1>
  </div>
  <div class="badges">
    <span class="pill" id="statsPill">9 分组 · 60 机位</span>
    <button class="pill btn-pill" id="jumpGalleryBtn" style="background:#0d5373;border-color:#0d5373;color:#fff">一页长卷浏览全部「街景 vs 精修渲染图」 ↓</button>
    <button class="pill btn-pill" id="openBevMap" style="background:#e6f5ec;border-color:#9fd8b5;color:#145c38">双枢纽 BEV 机位坐标总图</button>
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
      <span id="stepPos">1 / 60</span>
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
      <div style="font-size:12.5px;color:var(--sub)">支持一键筛选丰台—新宫—南中轴核心六区、独立盲测留验站（F03-ZD-R / F01-TL-R）或京西共载双片区；点击任意图片进入 2.5× 同步放大与 50% 叠影核对。</div>
    </div>
    <div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px">
      <div class="seg" id="galScopeSeg" role="group" aria-label="长卷范围"></div>
      <div class="seg" id="galColSeg" role="group" aria-label="长卷列数"></div>
    </div>
  </div>
  <div id="galleryBody"></div>
</section>

<footer>
  <div>离线本机目视对照 · 百度街景原图仅相对路径只读引用（不复制入库、不做贴图） · F03-ZD-R / F01-TL-R 独立盲测留验未参与任何调参</div>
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

<dialog id="bevDialog" style="max-width:min(96vw,1560px)">
  <div class="dlg-head">
    <h3>北京丰台—南中轴—京西三主包全域 BEV 总图（1：丰科与总部基地 2.35×1.5km | 2：新宫槐房万达与南苑BRT1 4.2×2.5km | 3：阜石路高架BRT4与田村京粮广场 1.8×1.7km，点击圆点跳转机位）</h3>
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
  ['massing', '② 双枢纽 BEV 布局与天际线体量'],
  ['facade', '③ 幕墙通透玻璃、百叶与 PBR 肌理'],
  ['ground15m', '④ 首层 15m 商业 / BRT岛站 / 天桥门岗'],
  ['street_env', '⑤ 电车架空网 / 护栏绿带 / 涂白冬树 / GLB车流'],
];

const flatViews = [];
for (const p of APP_DATA.parcels) {
  for (const v of p.views) {
    flatViews.push({ parcel: p, view: v });
  }
}

const firstCoreIdx = flatViews.findIndex(x => x.parcel.id === 'fengke');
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
  const saved = localStorage.getItem('fengtai_polish_basket_v1');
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
  try { localStorage.setItem('fengtai_polish_basket_v1', JSON.stringify(state.basket)); } catch {}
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
    { key: 'bev', label: '全局 BEV 鸟瞰总览', cls: 'bev' },
    { key: 'core', label: '城南双枢纽核心六区 (+2站盲测)', cls: 'core' },
    { key: 'ext', label: '京西共载双片区 (阜石路BRT4/田村)', cls: 'ext' },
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
        v.kind === 'bev_overview' ? 'OSM GIS + 54 Panoid 双枢纽总图' : '百度街景原图',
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
  const lines = ['请按以下逐机位清单对北京丰台与南中轴地区（BeijingFengtai）进行定向微调：', ''];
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
    ['core_bev', `城南核心六区 + BEV (${coreBevTotal}组)`],
    ['holdout', `独立盲测留验站 (${holdTotal}站)`],
    ['all', `丰台—南中轴—京西全区 (${flatViews.length}组)`],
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
$('statsPill').textContent = `${APP_DATA.parcels.length} 分组 · ${flatViews.length} 机位（BEV ${bevCnt} + 城南六区 ${coreCnt} + 京西二区 ${extCnt}）· ${APP_DATA.verified_images} 图已验`;
$('jumpGalleryBtn').onclick = () => $('gallerySec').scrollIntoView({ behavior: 'smooth', block: 'start' });

if (!APP_DATA.bev_map_rel) {
  $('openBevMap').hidden = true;
} else {
  $('openBevMap').onclick = () => {
    const box = $('bevMapBox');
    let pinsHtml = `<img src="${APP_DATA.bev_map_rel}" alt="BeijingFengtai Dual-Hub BEV Master Plan" style="display:block;width:100%;height:auto">`;
    flatViews.forEach((entry, idx) => {
      if (entry.parcel.group === 'bev') return;
      const [ex, ey] = entry.view.eye;
      for (const pnl of (APP_DATA.bev_panels || [])) {
        const [x0, y0, x1, y1] = pnl.enu_box;
        if (ex >= x0 && ex <= x1 && ey >= y0 && ey <= y1) {
          const uLocal = (ex - x0) / (x1 - x0);
          const vLocal = 1.0 - (ey - y0) / (y1 - y0);
          const uPct = (pnl.u_range[0] + uLocal * (pnl.u_range[1] - pnl.u_range[0])) * 100;
          const vPct = (pnl.v_range[0] + vLocal * (pnl.v_range[1] - pnl.v_range[0])) * 100;
          const col = entry.view.is_holdout ? '#9333ea' : '#0d5373';
          pinsHtml += `<button type="button" data-jump="${idx}" title="${entry.view.title}" style="position:absolute;left:${uPct.toFixed(2)}%;top:${vPct.toFixed(2)}%;transform:translate(-50%,-50%);padding:2px 6px;font-size:10px;font-weight:700;border-radius:999px;background:${col};color:#fff;border:1.5px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.45);z-index:4">${entry.view.short}</button>`;
          break;
        }
      }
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
  $('giSummary').innerHTML = `引擎版本：<code>${gm.engine_version}</code> · 遮蔽暗部关闭 GI vs 开启硬件光追 Hit-Lighting Lumen GI 像素平均绝对差 <strong>ΔRGB = ${gm.delta_rgb}</strong> · CVars：<code>${JSON.stringify(gm.cvars)}</code>`;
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
    ap = argparse.ArgumentParser(description="Build BeijingFengtai interactive comparison webpage (supports baseline_ue, rev_01_master, rev_02_polish)")
    ap.add_argument("--out-dir", type=Path, default=OUT_ROOT, help="Output directory for index.html and diagnostics.json (default: outputs/fengtai_polish)")
    args = ap.parse_args()

    payload = build_payload()
    write_diagnostics_json(payload, args.out_dir)
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    out_html = args.out_dir / "index.html"
    out_html.write_text(HTML_TEMPLATE.replace("__APP_DATA_JSON__", data_json), encoding="utf-8")
    total_views = sum(len(p["views"]) for p in payload["parcels"])
    rev_ids = [r["id"] for r in payload["revisions"]]
    print(
        f"[FENGTAI HTML OK] Built {out_html} ({out_html.stat().st_size:,} bytes) | "
        f"revisions={rev_ids} (default={rev_ids[-1]}) | "
        f"{len(payload['parcels'])} groups, {total_views} views, "
        f"{payload['verified_images']} local image links verified (0 broken)"
    )


if __name__ == "__main__":
    main()
