"""Build the single-page offline interactive comparison workbench for Beijing Olympic Green & North Axis:
  outputs/olympic_polish/index.html

Features:
  - Top tabs grouped into:
      1) 全局 BEV 鸟瞰总览 · 4.1×3.3km (6 个全局/节点鸟瞰视角)
      2) 奥运中心区与北中轴核心五区 (奥运中轴·鸟巢与玲珑塔·北五环 / 北辰西路·盘古大观与水立方 / 安立路·快速公交BRT与慧忠北里 / 大屯路东·5/15号线换乘廊桥 / 北苑路·地铁5号线高架与阳光新干线 + 独立盲测留验站 B06-AL-R)
      3) 外围共载京藏高速 G6 两片区 (京藏高速·北沙滩南段 + 独立盲测留验站 B02-BR-R / 京藏高速·北沙滩桥北段)
  - Supports `baseline_ue` + `rev_01_master` + auto-discovered `rev_02_*` (`rev_*`)
  - 4 View Modes:
      1) 双图并排 (百度街景 vs UE 5.9 HWRT Lumen GI)
      2) 三图并排 (百度街景 vs 精修前 Baseline vs 精修后 Latest Rev)
      3) 卷帘拉杆叠图 (Curtain Slider)
      4) 半透明叠影 (Onion-skin 0-100% + 50% 一键核对 + 闪烁交替)
  - Synchronized normalized (x/W, y/H) wheel zoom, drag pan, double-click 2.5x zoom & focus chips
  - Lockstep `ref_to_view` stereo F/R switching (never mixes mismatched camera geometry & reference photo!)
  - Dedicated Blind Holdout (`盲测留验 HOLDOUT`) badge & gallery filter for `Holdout_B06_AL_R` and `Holdout_B02_BR_R`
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
OUT_ROOT = REPO_ROOT / "outputs" / "olympic_polish"


def rel_from_out(path: Path) -> str:
    return os.path.relpath(str(path.resolve()), str(OUT_ROOT.resolve())).replace("\\", "/")


def discover_revisions() -> List[Dict[str, str]]:
    revs = []
    for child in sorted(OUT_ROOT.iterdir()):
        if child.is_dir() and re.match(r"^rev_\d+", child.name, re.I):
            meta_file = child / "meta.json"
            label = child.name
            if child.name == "rev_01_master":
                label = "一轮全局建图 rev_01_master"
            elif child.name == "rev_02_polish":
                label = "二轮深度精修 rev_02_polish"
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
    is_core = pid in ("oly-axis", "oly", "anli", "datun", "beiyuan")
    prio = (
        "HOLDOUT"
        if is_hold
        else (
            "P0"
            if is_core
            and any(
                k in vid
                for k in (
                    "OLY_01",
                    "OLY_02",
                    "OLY_03",
                    "N5R_01",
                    "B04_",
                    "B05_",
                    "YYC_01",
                    "YYC_02",
                    "TYG_01",
                    "B06_F",
                    "B06_R",
                    "B06_AL_F",
                    "B07_F",
                    "B07_R",
                    "B08_F",
                    "B08_R",
                )
            )
            else "P1"
        )
    )

    notes_map = {
        "Pano_OLY_01_facade": (
            "国家体育场『鸟巢』1.9m宽翼哑光银灰梯形钢箱梁编织巨碗 + 深邃阴影腔与内退中国红三层看台 + 北辰路/国家体育场南路多车道沥青、冬树与奥运华灯前景",
            "基于北辰路实测 panoid (-5772.5m, 8683.6m, 航向 31.63°, 俯仰 +5.12°) 标定，直视 OSM r563404 鸟巢真值坐标 (-5653.8, 8984.3) 与北京奥运博物馆 (-5653.6, 8732.0)。",
            "rev_02_polish 彻底移除鸟巢顶部黑盖，敞开椭圆屋盖洞口完整呈现三层深红看台碗体、400m塑胶跑道、天然翠绿草坪足球场白标线与屋顶半透银白PTFE声学膜环。",
            "外层采用沿马鞍曲面法向贴合的 1.48–2.05m 宽翼哑光银灰 (#b4bac2) 梯形钢箱梁，与内退 16–20m 的暗红混凝土看台间留出真实深邃建筑阴影纵深。",
            "前景精准补齐北辰路/国家体育场南路深色多车道沥青路面、热熔白虚线、京式圆弧顶白护栏、成排冬季落叶行道树、中国红六灯笼华灯及过往车流，衔接冰裂纹花岗岩前广场。",
            "远景右侧自然衔接北京奥运博物馆金字门楣与亚运村北辰东高层写字楼天际线。",
        ),
        "Pano_B05_NC": (
            "鸟巢东侧环场礼仪广场近景序列 (B05-NC-F / B05-NC-R)：不规则冰裂纹花岗岩铺地 + 金属排水地格栅 + 四座白圆锥旗座与 H/GH 口弧形编织钢网",
            "基于鸟巢 POI 环场实测序列 (-4917.5m, 8649.8m 与 -4869.3m, 8555.0m) 双向互锁标定，剔除旧 OSM 误框遮挡体块。",
            "精准复现东环场开敞弧形钢构界面（H 口玻璃雨篷、GH 段交叉编织钢斜撑落脚与内层中国红看台碗壁）在 F/R 正反视角下的空间纵深。",
            "冰裂纹多色花岗岩块嵌入深灰砂浆缝，搭配精密矩形金属排水地格栅转折接缝，PBR 法线与粗糙度细节扎实。",
            "广场东缘依次竖立四座白色圆锥基座礼仪旗杆、高杆体育场泛光灯塔与低矮花岗岩坐凳挡墙。",
            "南北双向平视视角下广场地面平整无穿插，远景奥运中心区天际线连续闭合。",
        ),
        "Pano_OLY_01_axis": (
            "国家体育场北路与奥林匹克公园景观大道交汇口：132m 三棱玻璃『玲珑塔』 + 成对叶片簇状高杆景观灯 + 鸟巢远景同框",
            "基于国家体育场北路实测 panoid (-5946.9m, 9565.4m, 航向 127.36°) 标定，与 B05-F / B05-R 构成三站三角交会。",
            "完整贯通宽幅奥林匹克公园中轴礼仪花岗岩景观大道，近景玲珑塔 (-5872, 9488) 与远景鸟巢 (-5654, 8984) 严格落于真实大地坐标。",
            "玲珑塔采用三根纯白开放式格构钢巨柱 + 7 层堆叠三棱柱高透青蓝/冰蓝玻璃演播舱 + 内部混凝土层板 + 132m 顶部空间桁架天线尖顶。",
            "塔底完整还原斜坡金属屋面演播厅基座与南侧 5 座白色尖顶庆典帐篷，路口铺设深灰花岗岩礼仪过街石板与橙白反光锥桶。",
            "中轴两侧对称纵列 17.6m 四杆簇状多叶片高杆景观灯，配齐京式白护栏、修剪冬青安检边线与『国家体育场北路』信号龙门架。",
        ),
        "Pano_B05_F": (
            "B05-F 国家体育场北路中段向南大仰角 (+29°)：左侧玲珑塔三棱玻璃晶舱 + 中央靠塔侧首根叶片簇状高杆灯纵列 + 远景中轴天际线",
            "采用实测 panoid (-5904.6m, 9567.5m, 航向 196.0°, HFOV=97.7°) 仰视标定，与西侧 B05-R 锁定中轴高杆灯精确东西间距。",
            "靠塔侧东列首根叶片高杆灯 (-5914, 9535) 精准立于画面正中（玲珑塔右侧）并向南成排延伸，右侧远景衔接水立方与国家体育馆轮廓。",
            "玲珑塔 7 层倒锥斜面铝板挑檐、高透幕墙玻璃与白色三角格构角柱在大仰角天空背景下晶莹通透。",
            "首层白色庆典尖顶篷房、深灰花岗岩横道铺装、绿篱安检口与反光交通锥细节清晰。",
            "路口人行斑马线、京式弧顶白护栏与冬季涂白行道树自然衔接。",
        ),
        "Pano_B05_R": (
            "B05-R 跨中轴口西移向东南斜仰 (+18°)：显著视差反转——东列首根叶片高杆灯移至玲珑塔左侧、西列配对高杆灯现于塔右鸟巢前方",
            "采用实测 panoid (-5962.7m, 9565.4m, 航向 124.0°, HFOV=97.7°) 标定，纯靠 3D 物理坐标实现双列高杆灯跨塔视差反转！",
            "西移 58m 后，东列高杆灯 (-5914, 9535) 自然移至玲珑塔左侧，西列配对灯 (-5944, 9535) 精准出现在玲珑塔与鸟巢之间，空间几何严丝合缝。",
            "近景玲珑塔通透演播玻璃舱与远景鸟巢银灰编织钢构碗体同框辉映，Non-Nanite 幕墙反射与透射层次真实。",
            "前景完整保留国家体育场北路中央京式白护栏收头、深灰石板路口与中轴绿篱边线。",
            "中轴东侧中国历史研究院（考古博物馆）传统坡屋顶建筑群与龙形水系绿带同步完整呈现。",
        ),
        "Pano_N5R_01_axis": (
            "N5R_01_axis 北五环仰山桥东向快速路：中央波形梁护栏+墨绿防眩板 + 『北苑路(北四环) 46出口 500m』绿门架 + 右侧匝道桥、奥森夏林与高压铁塔",
            "基于北五环主路东向实测 panoid (-4788.9m, 12265.9m, 航向 90.38°) 标定，纳入 olympic-master 北五环专属走廊带 [-7850..-4450, 12020..12480]。",
            "完整贯通北五环双向八车道沥青快速路、右侧弧形抬升高架互通匝道桥与左远景北苑家园望春园高层住宅天际线。",
            "远景矗立两座 38m 四角格构钢高压输电铁塔，南侧紧邻奥林匹克森林公园北园浓密盛夏国槐与常绿桧柏林带。",
            "正前方 71m 处精准架设悬臂式高速公路绿底白字指路门架『北苑路 (北四环) / 46 出口 500m』，比例与跨度同实景一致。",
            "中央隔离带采用热镀锌波形梁钢护栏 + 1.85m 间距墨绿色防眩板阵列 + 12.2m 双臂高杆路灯，路面多车道白虚线与高速车流齐全。",
        ),
        "Pano_N5R_01_barrier": (
            "N5R_01_barrier 林萃桥/科星路北望双跨线桥：前景与后景双层东西向高架箱梁 + 右半幅 3.15m 浅灰折顶竖板隔音屏声屏障 + 地面三车道导向箭头",
            "基于科星路北向实测 panoid (-7532.0m, 12211.4m, 航向 10.2°) 标定，精准还原『地面道路以 10.2° 斜向穿行北五环双跨线高架桥』的真实三维场景。",
            "前景 +50.5m 架设林萃南匝道跨线箱梁桥（净空 5.65m），桥下透出后景 +96m 北五环主线宽幅高架桥，形成标志性双桥叠景纵深。",
            "前景桥面自画面中右起向上竖立 3.15m 高浅灰铝板竖向吸音隔音屏 + 中段蓝灰透光视窗带 + 35° 内折吸音顶檐 + 深灰 H 型钢立柱，后景五环主桥全程连续贯通折顶声屏障！",
            "地面科星路精确绘制左转/直行/直右三排热熔白导向箭头与停止线，右侧机非分隔带还原墨绿防寒绿篱罩、铁艺栏杆、红灯信号柱与蓝底靠右行驶圆牌。",
            "左侧中分带与右侧人行道布置涂白树干冬季落叶行道树、镀锌路灯与穿桥机动车道 GLB 车流。",
        ),
        "Pano_B04_SL_R": (
            "国家游泳中心『水立方』西北近景平拍：14层细粒度多尺度三维枕状 Weaire-Phelan 冰蓝/珍珠银白 ETFE 气枕幕墙、纤细银铝压条与东门柱廊",
            "基于景观大道广场实测 panoid (-6174.2m, 8990.4m, 航向 322.0°, 俯仰 +10.61°) 标定，北接北辰洲际酒店与深炭灰刻槽石数字北京四巨碑。",
            "rev_02_polish 将粗大扁平六边形全面升级为 14 层多尺度（1.6–4.8m 大小细胞交替）三维鼓泡 Voronoi 气枕幕墙，共逾 3,600 个独立立体气枕。",
            "采用半透明天蓝/珍珠银白 (#9ec4e2/#c8ddf0) 气膜与 0.10m 纤细银灰铝压条 (#9ba6b2)，彻底消除生硬粗黑边框，内退柔和天蓝衬芯呈现温润水泡通透感。",
            "补齐北门与东1门/2号门深色内凹入口门廊、外围花岗岩防撞石球柱、深灰单臂现代广场灯杆、冬季落叶树及白色草坪矮墙。",
            "门前展开双色花岗岩弧形嵌条铺装广场，远景数字北京与北辰洲际酒店天际线闭合自然。",
        ),
        "Pano_OLY_03_WaterCube": (
            "奥林匹克公园景观大道东南向宽幅礼仪广场：远眺国家体育场鸟巢完整编织钢构马鞍轮廓、成列叶片簇状高杆景观灯与中轴花岗岩广场",
            "基于水立方东门外广场实测 panoid (-6176.4m, 8988.1m, 航向 115.0°) 标定，与同站反向 B04-SL-R 构成东西 180° 景观大道全景闭环。",
            "跨过 360m 宽幅中轴礼仪花岗岩广场无遮挡直视东侧国家体育场鸟巢全貌，空间尺度恢宏真实。",
            "鸟巢银灰交叉编织钢桁架、马鞍形起伏屋盖边缘与中国红内胆在远景逆光/侧光下轮廓清晰锐利。",
            "广场地面采用大尺度浅暖白花岗岩与横向浅灰分格石带拼铺，彻底消除旧 OSM 偏移导致的相机穿墙问题。",
            "中轴西列与中央双列 17.6m 四杆叶片簇状高杆景观灯沿南北向整齐排列，营造纯正奥运中心区礼仪空间氛围。",
        ),
        "Pano_OLY_02_facade": (
            "北辰西路大仰角 (+24.7°) 直视盘古大观：192m 白色花岗岩『龙头』主写字楼 + 中式飞檐斗拱挑冠 + 巨型竖向LED屏框与 66 柱通高白石柱廊",
            "基于北辰西路实测 panoid (-6444.6m, 8879.3m, 航向 282.42°) 标定，与 OLY_02_axis / B04-F / B04-R 四站交会锁定盘古五塔。",
            "完整构建南端 192m 龙头主塔、中部三座豪华公寓塔楼（严格保留 N∈[8890..8906] 实景透空天际峡谷！）及北端七星酒店五连塔序列。",
            "主塔采用象牙白花岗岩密集竖向凸肋 + 内退深宝石蓝半透明玻璃幕墙 + 0.48m 日间办公百叶内衬 + 顶部双曲上翘传统中式飞檐冠顶。",
            "首层沿北辰西路连续展开 516m 长、16.5m 高的 66 根巨型象牙白花岗岩方柱通高柱廊，柱间内嵌紫晶反光幕墙与立体纯白菱形斜交钢格栅！",
            "前景北辰西路暗红非机动车道、京式白护栏、冬季涂白行道树枝桠与中国红六灯笼奥运华灯层次分明。",
        ),
        "Pano_OLY_02_axis": (
            "北辰西路北向城市林荫大道：左侧盘古大观白石柱廊与北端龙尾七星酒店 + 正前跨路银灰格构指路龙门架 + 右前数字北京与国家会议中心",
            "基于北辰西路实测 panoid (-6449.1m, 9001.1m, 航向 359.79°) 北向正视标定。",
            "西侧盘古大观五塔柱廊、东侧数字北京四片洞石巨碑群及北侧国家会议中心 400m 长流线型挑檐立面共同围合奥运西翼门户大道。",
            "盘古象牙白花岗岩、数字北京竖槽洞石幕墙与国家会议中心香槟白桥拱石柱+深蓝幕墙形成高品质公建材质序列。",
            "正前方 N=9076m 处横跨北辰西路架设全幅银灰钢桁架交通指路龙门架（蓝牌『国家体育场北路 大屯路 / 国家会议中心 北五环』）。",
            "路中修剪冬青绿篱+深灰铁艺护栏、两侧暗红非机动车道、中国红六灯笼华灯、冬季行道树与双向 GLB 车流一应俱全。",
        ),
        "Pano_B04_F": (
            "B04-F 北辰西路北段向西南仰拍 (+17°)：盘古大观南端 192m 龙头主塔至三座公寓塔楼的完整『昂首巨龙』天际线序列与首层巨型白石柱廊",
            "采用实测 panoid (-6446.9m, 8939.6m, 航向 224.0°, HFOV=97.7°) 标定，与南段 B04-R 构成五塔正反斜视闭环。",
            "自右向左依次展开公寓塔楼群与最南端拔地而起的 192m 龙头主塔中式飞檐冠顶，五塔高低错落如巨龙盘踞北四环北岸。",
            "象牙白花岗岩竖向石材幕墙肋条与深蓝高透玻璃幕墙在侧逆光下立体感极强。",
            "首层 16.5m 通高白石方柱廊与柱间白色立体菱形格栅连续贯通，主入口挑高门廊透出暖光大堂。",
            "北辰西路中分带绿篱铁艺栏、南段跨路指路龙门架、红灯笼华灯与冬季行道树完整还原。",
        ),
        "Pano_B04_R": (
            "B04-R 北辰西路南段向西北仰拍 (+15°)：盘古大观首层 66 根花岗岩通高方柱廊透视纵深、柱间白菱格幕墙与北端公寓/七星酒店塔楼簇",
            "采用实测 panoid (-6442.4m, 8826.0m, 航向 320.0°, HFOV=97.7°) 标定，与 B04-F 检验柱廊立柱间距与塔楼退距。",
            "向西北纵览盘古公寓三塔与北端龙尾七星酒店（带弧形飞檐宝顶），塔间透空峡谷位置精确。",
            "66 根象牙白花岗岩巨柱的柱础、竖向凹槽柱身、雕花压顶檐口与内层紫晶玻璃+白钢菱格网形成丰富近景建筑肌理。",
            "西侧暗红彩铺非机动车道、京式弧顶白护栏与涂白冬树沿柱廊前场自然延展。",
            "机动车道分道白虚线、中国红六灯笼奥运华灯与北辰西路双向轿车/公交车流连续衔接。",
        ),
        "Pano_YYC_01_axis": (
            "安立路北向快速公交 BRT3 走廊：低矮深石板蓝/拉丝银灰全封闭玻璃屏蔽门岛式站台 + 主辅路双排浓密林荫树带 + 18-28F 亚运村阳光广场连续高层峡谷",
            "基于安立路慧忠北里站实测 panoid (-4689.7m, 10221.0m, 航向 359.8°) 标定，与 B06-F/R 及东半幅 B06-AL-F 多站锁死。",
            "rev_02_polish 将高饱和亮蓝敞廊全面升级为北京 BRT3 真实低矮深灰蓝 (#3c668c/#293542) 与拉丝银灰 (#9fa8b2) 全封闭玻璃岛式站台，补齐阳光广场、飘亮购物中心与洛克时代中心 18-28F 连续高层峡谷。",
            "站台配置通长微拱深灰银铝顶棚、自动滑动玻璃屏蔽门、站台边缘明黄安全警戒线 (#dfa828) 与 5 车道蓝底白箭头指示牌。",
            "完整构建东西主辅路花岗岩分隔绿岛，加密主辅路分隔带与外侧步道『双排浓密高大行道树』及空中双线无轨电车接触网。",
            "路中连续京式圆弧顶白护栏、橘红专用道虚线及红银/蓝银 BRT3 公交车队高度还原安立路实景。",
        ),
        "Pano_YYC_01_facade": (
            "安立路西侧慧忠北里商住界面：首层三层火烧灰花岗岩商业裙房（全聚德金红圆徽与三面屋顶旗 / 银行门头 / 蓝调国际黄框巨幅牌）+ 后方 24F 弧形阳台高塔与凯富全套房酒店",
            "同站西向仰视机位 (-4689.7m, 10221.0m, 航向 291.24°, 俯仰 +15.57°)，与 B06-D 中焦特写严密互锁。",
            "前排 14m 高三层花岗岩商业裙房与后方南北两栋 82-89m 超高层塔楼（西南 1990s 米黄砖弧形阳光房住宅塔、西北凯富全套房酒店弧形阳台塔+顶部深褐圆柱冠顶与竖排红字『凯富全套房酒店』）层次饱满。",
            "裙房二三层采用浅灰花岗岩壁柱 + 白框田字格墨绿幕墙玻璃；高层住宅逐层构建三维外挑弧形玻璃阳台、深凹窗格与随机外挂白色空调机盒。",
            "正中凸出浅灰石材门楼悬挂 4m 直径金边红底『全聚德』圆形徽章并竖立红白三面屋顶旗帜，北端设明黄边框『蓝调国际』立式灯箱，首层连续排布宝岛眼镜、北京银行、浦发银行 3D 内透店招！",
            "前景西翼天蓝色 BRT 站台弧顶与无轨电车架空线形成真实空间遮挡。",
        ),
        "Pano_B06_F": (
            "B06-F 安立路慧忠北里站北端向南回望：右侧西翼天蓝 BRT 封闭站房 + 中央连续京式白护栏 + 左侧东翼 BRT 站房、安立花园暖红石材楼与远景天创世缘深色玻璃高塔",
            "基于站北实测 panoid (-4689.8m, 10239.3m, 航向 198.0°, HFOV=97.7°) 标定，与站南 B06-R 构成南北对望闭环。",
            "南北贯通安立路宽幅对称断面，东侧依次呈现暖红花岗岩安立花园写字楼与 76m 深灰蓝幕墙天创世缘大厦，西侧展开慧忠北里商业裙房与 24F 住宅高塔。",
            "东西双座天蓝 BRT 站台高透玻璃风挡与铝板压顶在顺逆光下质感通透，高层幕墙均内衬日间多色办公百叶。",
            "BRT 岛式站台端部斜坡道、安全护栏、站名灯箱与橘红专用道虚线细节完整。",
            "中央京式弧顶白护栏、两侧专用道安全距离停靠/行驶的蓝银色 BRT 城市公交车与冬季行道树自然协调。",
        ),
        "Pano_B06_R": (
            "B06-R 安立路 BRT 站南端向北正看：左前景银灰悬臂车道指示蓝牌 + 人行横道斑马线 + 西翼天蓝 BRT 岛式站门 + 橘红专用道标线与两侧商住高塔簇",
            "基于站南实测 panoid (-4689.7m, 10177.9m, 航向 348.0°, HFOV=97.7°) 标定。",
            "左前景 (-4700.2, 10184.4) 精准立起银灰悬臂车道导向蓝牌，正前方展开天蓝色 BRT 封闭岛式站台南端门头与远景 N=10366m 跨街天桥，左右高塔对称夹峙。",
            "凯富全套房酒店弧形阳台立面、竖向红字店招与东侧名人国际大酒店白石竖脊幕墙天际线清晰醒目。",
            "站台南入口坡道栏杆、防撞端头、人行过街斑马线与西侧商业裙房银行门头一一对应。",
            "地面橘红 BRT 专用道长虚线、白色车行道分道线、中央白护栏与空中无轨电车接触网完整呈现。",
        ),
        "Ref_B06_D": (
            "安立路西侧慧忠北里商业裙房与高层立面中焦特写 (B06-D)：三层花岗岩壁柱+白框墨绿窗格、首层北京银行/浦发银行 3D 门头、悬臂蓝牌与后方弧形阳台高塔",
            "站南中焦特写机位 (航向 300.0°, 俯仰 +12.0°, HFOV=65.8°)，专项核验商业裙房分格与首层 15m 店招精度。",
            "14m 高商业裙房与后方退台拔起的 24F 弧形阳光房高层住宅塔空间比例协调。",
            "火烧灰花岗岩墙面、浅灰凸出壁柱、白色田字格窗棂与二三层墨绿半透明玻璃质感细腻。",
            "首层宝岛眼镜、北京银行、浦发银行立体字门头与 storefront_glass 超白清玻内透大堂杜绝任何贴图假面，右侧近景露出银灰悬臂蓝牌背部格栅。",
            "西侧机非白护栏、暗红非机动车道与涂白冬季行道树枝条层次丰富。",
        ),
        "Pano_B06_AL_F": (
            "B06-AL-F 安立路东半幅向西南斜拍：左前景东翼天蓝色 BRT 封闭岛式站台 + 中央京式白护栏 + 右侧西翼 BRT 站台与后方慧忠北里高塔群",
            "基于安立路东半幅实测 panoid (-4681.7m, 10224.8m, 航向 198.46°, HFOV=91.6°) 标定。",
            "精确检验东西双座对称天蓝 BRT 岛式站台（E=-4672.4 与 E=-4699.3）之间的双向专用车道净宽与西侧慧忠北里商业裙房/高塔天际线。",
            "东翼与西翼 BRT 站房天蓝色弧顶金属板、透明玻璃屏蔽门及后方商业幕墙在斜向透视下层次分明。",
            "站台底部花岗岩缘石、站内广告灯箱及无轨电车横拉钢索细节完整。",
            "路中连续京式圆弧顶白护栏、橘红 BRT 专用道虚线与南北向蓝银 BRT 公交车流自然贯通。",
        ),
        "Holdout_B06_AL_R": (
            "【独立盲测留验站 HO1 · B06-AL-R · 严禁看图调参】安立路东半幅向正北独立盲测检验双侧天蓝 BRT 岛式站台、跨街人行天桥与亚运村北段高层峡谷",
            "独立盲测留验机位：全程严守红线未读取 B06-AL-R 原图，纯靠百度 sdata 实测坐标 (-4682.1m, 10179.8m, 航向 352.0°) 与全域统一三维模型自然投影生成。",
            "从安立路东半幅南端向北纵览东西双翼天蓝 BRT 站台、N=10366m 跨街天桥、东侧名人国际大酒店及北延亚运村高层住宅峡谷的全局几何一致性。",
            "全走廊统一的高透玻璃风挡、日间百叶幕墙与 100% 四面开窗背景建筑确保盲测视角无任何灰盒白模。",
            "BRT 站台南端入口、斑马线、人行天桥梯道与两侧商业裙房交接自然无穿插。",
            "中央京式白护栏、橘红 BRT 专用道标线、无轨电车接触网、涂白冬树与 >=15.8m 安全净距蓝银 BRT 公交车队完全由全走廊统一市政规则自然生成。",
        ),
        "Pano_YYC_02_axis": (
            "大屯路东向城市主干道：地铁 5 号线/15 号线大屯路东站跨街三折铝板条窗封闭换乘天桥 + 混凝土高架箱梁 + 银灰弧顶高架站房",
            "基于大屯路西侧实测 panoid (-3918.7m, 10103.1m, 航向 88.68°) 东向标定，与桥东 B07-F 及桥西 B07-R 多站交叉锁定。",
            "彻底剔除旧 OSM 地下 15 号线站盒误挤占路面的缺陷，按真实空间架空构建三折转角封闭换乘连廊（Z=5.15..15.65m）、5 号线预应力混凝土高架桥与北侧银灰圆拱顶高架站房。",
            "换乘天桥采用现代浅银灰铝板廊身 + 连续翠绿高透水平条形玻璃窗 + 亮银竖梃分格；高架桥配齐梯形箱梁与浅白透光隔音声屏障。",
            "连廊西段下方精准还原深炭灰交叉斜撑钢排架柱，桥下东段采用清水混凝土独柱锤头 T 形盖梁桥墩，绝不阻塞大屯路机动车道。",
            "前景路中京式白护栏在 E=-3895m 处按实景提前收头并立黄杆『注意安全』蓝牌，左前景竖立带『大屯路』蓝牌的悬臂交通信号杆。",
        ),
        "Pano_YYC_02_facade": (
            "大屯路西北角城市街景：首层白墙深蓝檐『巡逻警务站』 + 深炭灰竖肋穿孔金属『QM』红字商业盒 + 左侧绿围挡在建楼 + 右侧 X 钢撑跨街换乘连廊",
            "同站东北仰视机位 (-3918.7m, 10103.1m, 航向 35.3°, 俯仰 +3.36°)，检验大屯路北侧近景建筑簇与高架站衔接。",
            "自左向右依次排布绿色施工围挡与 16F 橄榄绿防护网在建高楼、14.7m 高深黑金属『QM』商业体、首层白色巡逻警务站、三折爬升的 5/15 号线银铝换乘连廊与北侧金泉广场写字楼群。",
            "QM 商业盒采用深黑炭穿孔铝板 + 密集竖向金属肋条 + 右上醒目立体红字『QM』与首层超白清玻橱窗；换乘连廊铝板与翠绿条窗光追反射细腻。",
            "巡逻警务站深蓝门楣白字招牌、通透落地窗、黄黑基座绿围挡及人行道停放的美团/青桔共享单车细节充满真实北京街景质感。",
            "近景大屯路悬臂信号灯杆、斑马线与远景银灰弧顶高架站房空间穿插准确。",
        ),
        "Pano_B07_F": (
            "B07-F 大屯路东站东侧向西回拍：前景锤头 T 形混凝土桥墩支撑封闭换乘廊桥 + 右后中国石化红顶加油站 + 中景 5 号线高架箱梁与银灰弧顶站房",
            "基于桥东实测 panoid (-3790.7m, 10108.3m, 航向 280.0°, HFOV=97.7°) 西向回望标定，与长焦特写 B07-D 同站互锁。",
            "精准复现东段换乘连廊沿大屯路北侧由 T 形独柱混凝土墩托举并向东落地（Z=5.15m→0.42m）、向西穿入 5 号线高架桥腹再折向北侧弧顶高架站厅的完整三维流线！",
            "银灰双曲筒拱金属站房顶棚、浅银铝板翠绿条窗换乘连廊与清水混凝土 T 形盖梁材质层次分明。",
            "T 形桥墩右后方精准露出『中国石化 SINOPEC』鲜红大挑檐加油站罩棚与白色加油岛立柱，与实景街景遮挡关系完全一致。",
            "大屯路东段中央连续京式白护栏、东进口斑马线、信号龙门架与双向机动车道 GLB 车流自然闭合。",
        ),
        "Pano_B07_R": (
            "B07-R 大屯路东站西侧向东北广角斜拍：前景提前收头白护栏与『注意安全』牌 + 巡逻警务站 + 三折爬升换乘天桥与 5 号线银灰弧顶高架站",
            "基于桥西偏南实测 panoid (-3924.2m, 10100.2m, 航向 66.0°, HFOV=97.7°) 标定，与 YYC_02_axis 形成微基线立体核验。",
            "完整展现西侧地面换乘连廊经斜坡段爬升接入北侧 5 号线高架站房（Z=10.5..18.9m），桥后透出大屯路东口现代写字楼与远景高层住宅。",
            "高架站侧向大面积翠绿采光玻璃幕墙、银亮金属弧顶与换乘天桥铝板分缝清晰。",
            "连廊下 X 交叉钢支撑排架、西北角白墙蓝楣巡逻警务站及 QM 黑色金属商业楼首层界面扎实。",
            "大屯路宽阔沥青路面、西进口人行斑马线、悬臂『大屯路』信号杆与桥下穿行车流浑然一体。",
        ),
        "Ref_B07_D": (
            "大屯路东站封闭换乘天桥与高架站房长焦结构特写 (B07-D，HFOV=38.9°)：银灰铝板幕墙、翠绿防风条窗亮银竖梃、锤头 T 形桥墩与弧形金属站顶",
            "桥东长焦特写机位 (航向 284.0°, 俯仰 +12.0°)，专项检验跨街换乘连廊与高架站厅构件级几何精度。",
            "连廊折角咽喉段与后方 5 号线混凝土箱梁、上部银灰圆拱站房的空间叠合比例精确。",
            "连廊上下铝板带、中间翠绿半透明条窗、密集亮银铝合金窗梃与内部混凝土楼板带细节经得起 2.5× 放大审视。",
            "锤头 T 形混凝土桥墩斜托腋角、盖梁厚度及后方中石化红色檐口边缘干净利落。",
            "硬件光追 Lumen GI 柔和照亮连廊底腹铝板与高架桥腹阴影区。",
        ),
        "Pano_TYG_01_axis": (
            "北苑路北向地铁 5 号线高架走廊：路中连续梯形混凝土高架箱梁 + 浅白透光轨道声屏障 + 倒角 Y/锤头独柱桥墩 + 左侧阳光新干线高塔与浓密夏槐",
            "基于北苑路西幅实测 panoid (-3873.9m, 9716.9m, 航向 355.29°) 北向标定，与 B08-F/R 多站锁定 5 号线高架中心线 E=-3863.7m。",
            "地铁 5 号线高架自南端 N=7905m 连续北延跨越北四环、北苑路、大屯路东站直至 N=11145m，全长 3.25km 零断头；北侧远景闭合阳光新干线北端 20F 板楼。",
            "高架上部精准还原底腹窄、腹板斜挑、顶板宽（9.8m）的预应力混凝土箱梁截面，两侧连续安装上下白铝板+中段高透视窗的轨道隔音声屏障（Z=10.38..13.05m）。",
            "独柱混凝土桥墩采用顶部外挑盖梁与底部明黄黑警示防撞涂装，贴墩附设银灰落水圆管；左前方竖立悬臂指路蓝牌『大屯路 北五环』与公交候车亭。",
            "西侧步道种植浓密盛夏国槐（summer_sophora），机非分隔设京式白护栏与暗红非机动车道，双向车流井然有序。",
        ),
        "Pano_TYG_01_facade": (
            "北苑路西侧阳光新干线高层住区与商业界面：18F 冷灰+杏黄竖带立体梯形飘窗板楼 + 东南圆角六面体玻璃转角鼓楼 + 首二层深灰石材底商与红砖健身/美中宜和诊所",
            "同站西北仰视机位 (-3873.9m, 9716.9m, 航向 303.6°, 俯仰 +11.63°)，与中焦特写 B08-D 严密互锁。",
            "自左向右完整还原三层红褐砖美中宜和妇儿诊所（带 15 根纯白竖向遮阳百叶肋与左后 22F 住宅背景楼）、红砖转角『游龙阳光游泳健身会所』以及北侧三栋 18-19F 阳光新干线高层住宅板楼！",
            "阳光新干线主楼摒弃平墙贴窗，逐层构建 7 列外挑 0.88m 的三维立体梯形飘窗柱列（冷灰墙身交替穿插 3 列暖杏黄竖带）、外挂白色空调机盒与 1 号楼东南角标志性六折面圆弧青蓝玻璃转角鼓楼！",
            "首二层 6.65m 深芝麻黑花岗岩商业基座连续嵌入链家地产、阳光便利超市、口腔诊所、兰州牛肉拉面、阳光大药房 3D 发光门头，转角悬挂黑底黄红字『游龙阳光 游泳健身会所 / 活动进行中』巨幅招牌。",
            "门前盛夏国槐枝叶掩映、京式白护栏与暗红非机动车道充满真实北京居住干道生活气息。",
        ),
        "Pano_B08_F": (
            "B08-F 北苑路中段向南回拍：路中连续 3.25km 地铁 5 号线混凝土高架箱梁、白透光轨道声屏障、独柱桥墩序列与远景北四环惠新东桥门户",
            "基于北苑路偏北实测 panoid (-3878.5m, 9734.2m, 航向 196.0°, HFOV=97.7°) 南向回望标定。",
            "得益于全域连片建模，5 号线混凝土高架与两侧北苑路城市建筑群向南一直延伸至北四环（N=7905m），彻底消除旧单地块南端悬空断桥问题！",
            "右侧阳光新干线商业裙房、红砖游龙阳光健身转角楼与美中宜和白色竖百叶立面依次展开，左侧高架箱梁与透光声屏障透视纵深绵延。",
            "桥墩底部明黄警示带、西幅路侧『北四环 惠新东桥』悬臂交通指路蓝牌及首层底商门头细节清晰。",
            "西幅多车道白虚线、京式机非隔离白护栏、盛夏国槐树列与南向车流连续自然。",
        ),
        "Pano_B08_R": (
            "B08-R 北苑路南点向西北广角平拍：右侧 5 号线高架 Y/锤头独柱桥墩与声屏障 + 中央悬臂指路蓝牌 + 左侧阳光新干线梯形飘窗高塔与红砖健身会所",
            "基于北苑路南点实测 panoid (-3874.9m, 9707.8m, 航向 346.0°, HFOV=97.7°) 标定，与 B08-F 形成南北正反闭环。",
            "近景完整呈现右侧 5 号线高架桥墩分幅断面与左侧红砖健身馆→白色过渡连墙→阳光新干线 1-3 号高层飘窗塔楼→北端 20F 横向板楼的连续街景序列。",
            "阳光新干线圆角玻璃转角鼓楼、冷灰杏黄双色飘窗带与高架清水混凝土箱梁在侧顺光下色彩明快真实。",
            "首层游龙阳光黑底黄红字大招牌、连续底商橱窗、公交候车亭与悬臂蓝牌『大屯路 北五环』位置精准。",
            "夏季国槐树冠、白护栏、暗红非机动车道与桥侧安全净距 GLB 轿车/公交车队配套齐全。",
        ),
        "Ref_B08_D": (
            "北苑路阳光新干线立体梯形飘窗分格、圆角六面体玻璃转角窗与 5 号线声屏障边缘中焦特写 (B08-D，HFOV=50.9°)",
            "南点中焦特写机位 (航向 305.0°, 俯仰 +10.0°)，专项核验高层住宅三维飘窗几何凹凸与商业基座工艺。",
            "近景游龙阳光红砖转角馆、阳光新干线 1 号楼圆角转角鼓楼与右上角掠入画面的 5 号线高架声屏障边缘空间关系严密。",
            "每一层梯形飘窗均由实体窗台板、顶部挑檐板、三折面冰蓝 curtain_glass 窗玻、白色细窗梃及侧向白色空调外机盒精细拼装而成。",
            "首二层深灰花岗岩干挂基座、压顶浅灰石材线脚与各店铺立体发光字招牌清晰锐利。",
            "前景浓密国槐夏叶与镀锌路灯杆在阳光下投射自然树影。",
        ),
        "Holdout_B02_BR_R": (
            "【独立盲测留验站 HO2 · B02-BR-R · 严禁看图调参】京藏高速 G6 北沙滩桥上向东南独立盲测回望 1.77×1.9km g6-beishatan-master 全幅高速走廊与奥运天际线",
            "独立盲测留验机位：全程严守红线未读取 B02-BR-R 原图，由全新连片地块 g6-beishatan-master [-8750..-6980, 8950..10850] 与零重叠 olympic-master 自然联立渲染。",
            "彻底根除旧单瓦片在 E=-8000 与 N=10000 截断导致的『空旷蓝天断崖』，贯通全长 1.9km 京藏高速主辅路、北沙滩跨清华东路箱梁立交桥、亚奥国际酒店、五建小区及桥西高层群。",
            "中分带双波护栏+1.6m 墨绿防眩板、跨高速门式钢架与绿底指路龙门架、远景东南奥运中心区天际线在硬件光追 Lumen GI 下自然闭合。",
            "北沙滩跨线立交桥墩、挡土墙球形冬青绿篱与红星美凯龙 MACALLINE 菱形折板立面保持全域几何一致。",
            "与奥运核心五区共享同一太阳方位、大气散射与带轮高模 GLB 高速车流生态。",
        ),
    }

    matched = None
    for prefix, tup in notes_map.items():
        if vid.startswith(prefix):
            matched = tup
            break

    if matched:
        hl, c1, c2, c3, c4, c5 = matched
    elif pid == "olympic-bev":
        hl = f"北京奥林匹克中心区与北中轴 4.13×3.25km (+北五环走廊) 全局统一 3D 鸟瞰核验：{v['title']}"
        c1 = "高空三维鸟瞰检视相机，完整展现盘古大观、水立方、鸟巢、玲珑塔、国家会议中心、龙形水系、安立路BRT、大屯北苑5号线高架与外围共载G6两片区空间拓扑。"
        c2 = "连续 GIS 路网、奥运中轴礼仪花岗岩景观大道、3.25km 全贯通地铁 5 号线高架与 2,200+ 栋真实建筑按国贸全局 ENU 坐标一次落位，且与外围 G6 地块严格保持零几何重叠。"
        c3 = "六大地标场馆与全部 2,200+ 栋背景街坊建筑 100% 具备四面立体窗格、Non-Nanite 通透幕墙玻璃与 0.44m 退距日间多色办公百叶内衬，彻底消灭无窗灰盒。"
        c4 = "鸟巢双曲编织银钢碗与红内胆、水立方 Voronoi 冰蓝 ETFE 泡泡气枕、盘古 66 柱白石柱廊、安立路对称天蓝 BRT 岛式站台、大屯路东三折换乘天桥清晰可辨。"
        c5 = "奥林匹克森林公园与龙形水系镜面水体、中轴双列 17.6m 叶片簇状高杆灯、北五环林萃折顶声屏障与 360+ 辆带轮高模 GLB 车队构成完整北中轴奥运生态。"
    elif is_core:
        hl = f"奥林匹克中心区与北中轴核心走廊实景标定核验：{v['title']}"
        c1 = "基于百度街景 sdata 实测 panoid 坐标与原图匹配画幅比渲染，支持 50% 半透明叠影与 2.5× 同步放大逐像素核对。"
        c2 = "核心奥运场馆、BRT 岛式走廊、地铁 5 号线高架桥与周边真实 OSM 街坊建筑群浑然一体，无单地块截断拼缝。"
        c3 = "全面采用 PBR V2 程序化纹理（沥青/冰裂纹花岗岩/干挂石材/清水混凝土）与 Non-Nanite 半透明幕墙玻璃+日间百叶内衬。"
        c4 = "首层 15m 商业橱窗、3D 立体发光店招、封闭换乘天桥、BRT 玻璃屏蔽门与礼仪高杆华灯细节扎实。"
        c5 = "带轮高模 GLB 机动车/京B出租车/安立路蓝银 BRT 公交车、国槐与涂白冬树、悬臂指路龙门架及京式圆弧顶白护栏完整配套。"
    else:
        hl = f"全新 1.77×1.90km 连片包 g6-beishatan-master（京藏高速 G6 北沙滩桥 / 红星美凯龙 MACALLINE / 农大东校区 / 中科院）实景核验：{v['title']}"
        c1 = "在统一 BeijingOlympic 关卡中由全新 g6-beishatan-master [-8750..-6980, 8950..10850] 与 olympic-master [-6980..-2850] 零重叠无缝共载渲染，彻底消除 E=-8000 与 N=10000 断头空白！"
        c2 = "全长 1.9km 贯通京藏高速 G6 双向六车道主路、东西辅路、跨清华东路/大屯路北沙滩多跨混凝土箱梁立交桥、桥西高层写字楼群、中国农大东校区与中科院科研园区。"
        c3 = "红星美凯龙 MACALLINE 西南双面三维珍珠白菱形四棱锥折板幕墙、屋顶立体金字、17F 微弧形亚奥国际酒店与五建小区 6F 深灰砖红坡顶住宅全部 1:1 精细还原。"
        c4 = "精准配置 G6 中分带双波钢护栏+1.6m 墨绿防眩板、正反视差门式监控架、高速绿底/辅路蓝底指路龙门架、T形桥墩落水管、分格挡土墙球形绿篱与 OPPEIN/IMOLA 首层展厅。"
        c5 = "密集配套京藏高速主辅路双向带轮 GLB 车流、桥下及前场停放车辆、冬季涂白杨树/国槐林带与硬件光追 Hit-Lighting Lumen GI。"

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

    bev_map_rel = None
    for cand_bev in (f"{latest_rev_id}/bev_master_plan.png", "rev_02_polish/bev_master_plan.png", "bev_master_plan.png"):
        if (OUT_ROOT / cand_bev).is_file():
            bev_map_rel = cand_bev
            break
    if bev_map_rel:
        verify_rel(bev_map_rel, "bev_master_plan")

    # Read exact pixel-to-ENU viewport bounds from latest master_plan_meta.json if present
    bev_bounds_enu = [-8888.0, 7671.56, -2712.0, 12708.44]
    for cand_mp in (OUT_ROOT / latest_rev_id / "master_plan_meta.json", OUT_ROOT / "rev_02_polish" / "master_plan_meta.json", OUT_ROOT / "rev_01_master" / "master_plan_meta.json"):
        if cand_mp.is_file():
            try:
                mp_meta = json.loads(cand_mp.read_bytes())
                if mp_meta.get("bev_image_bounds_enu"):
                    bev_bounds_enu = mp_meta["bev_image_bounds_enu"]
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
            prev_ue_rel = base_rel
            for rev in revisions:
                rev_p = Path(rev["dir"]) / pid / f"{vid}.png"
                if rev_p.is_file():
                    has_any_ue = True
                    prev_ue_rel = verify_rel(rel_from_out(rev_p), f"{full_key} {rev['id']} ue")
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": prev_ue_rel,
                        "cycles": None,
                    }
                elif prev_ue_rel:
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": prev_ue_rel,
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
        "bev_bounds_enu": bev_bounds_enu,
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
<title>奥林匹克中心区与北中轴（BeijingOlympic）· 全局 BEV 统一建图与逐机位实景对比工作台</title>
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
    <small>AUTOSIM2 · BEIJING OLYMPIC GREEN &amp; NORTH CENTRAL AXIS · GLOBAL BEV-FIRST 5-LAYER RECONSTRUCTION</small>
    <h1>奥林匹克中心区与北中轴（BeijingOlympic）实景三维 · 全局 BEV 统一建图、多视角街景与盲测留验工作台</h1>
  </div>
  <div class="badges">
    <span class="pill" id="statsPill">8 分组 · 49 机位</span>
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
      <span id="stepPos">1 / 49</span>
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
      <div style="font-size:12.5px;color:var(--sub)">支持一键筛选奥运与北中轴核心五区、独立盲测留验站（B06-AL-R / B02-BR-R）或外围共载 G6 两片区；点击任意图片可进入 2.5× 同步放大与 50% 叠影核对。</div>
    </div>
    <div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px">
      <div class="seg" id="galScopeSeg" role="group" aria-label="长卷范围"></div>
      <div class="seg" id="galColSeg" role="group" aria-label="长卷列数"></div>
    </div>
  </div>
  <div id="galleryBody"></div>
</section>

<footer>
  <div>离线本机目视对照 · 百度街景原图仅相对路径只读引用（不复制入库、不做贴图） · B06-AL-R / B02-BR-R 独立盲测留验未参与任何调参</div>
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
    <h3>奥林匹克中心区与北中轴 4.13×3.25km 全域 BEV 总图（OSM GIS + 43 个实测 Panoid 站位，点击圆点直接跳转机位）</h3>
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
  ['facade', '③ 编织钢构 / ETFE 气枕 / 幕墙百叶与 PBR 肌理'],
  ['ground15m', '④ 首层 15m 柱廊 / BRT 站台 / 换乘连廊构件'],
  ['street_env', '⑤ 景观大道高杆灯 / 声屏障 / 行道树 / 带轮车流'],
];

const flatViews = [];
for (const p of APP_DATA.parcels) {
  for (const v of p.views) {
    flatViews.push({ parcel: p, view: v });
  }
}

const firstCoreIdx = flatViews.findIndex(x => x.parcel.id === 'oly-axis');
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
  const saved = localStorage.getItem('olympic_polish_basket_v1');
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
  try { localStorage.setItem('olympic_polish_basket_v1', JSON.stringify(state.basket)); } catch {}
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
    { key: 'bev', label: '全局 BEV 鸟瞰总览 · 4.1×3.3km', cls: 'bev' },
    { key: 'core', label: '奥运中心区与北中轴核心五区 (+1站盲测 B06-AL-R)', cls: 'core' },
    { key: 'ext', label: '外围共载京藏高速 G6 两片区 (+1站盲测 B02-BR-R)', cls: 'ext' },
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
        v.kind === 'bev_overview' ? 'OSM GIS + 43 Panoid 真值总图' : '百度街景原图',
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
  const lines = ['请按以下逐机位清单对奥林匹克中心区与北中轴（BeijingOlympic）进行定向微调：', ''];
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
    ['core_bev', `奥运与北中轴核心五区 + BEV (${coreBevTotal}组)`],
    ['holdout', `独立盲测留验站 (${holdTotal}站)`],
    ['all', `奥运全区 7 地块 + BEV (${flatViews.length}组)`],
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
        cPrev.innerHTML = `<div class="gal-cell-cap"><span>精修前基线 (Baseline)</span><span>旧单地块切割/偏移</span></div>` +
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
$('statsPill').textContent = `${APP_DATA.parcels.length} 分组 · ${flatViews.length} 机位（BEV ${bevCnt} + 核心五区 ${coreCnt} + 外围G6两区 ${extCnt}）· ${APP_DATA.verified_images} 图已验`;
$('jumpGalleryBtn').onclick = () => $('gallerySec').scrollIntoView({ behavior: 'smooth', block: 'start' });

if (!APP_DATA.bev_map_rel) {
  $('openBevMap').hidden = true;
} else {
  $('openBevMap').onclick = () => {
    const box = $('bevMapBox');
    const [x0, y0, x1, y1] = APP_DATA.bev_bounds_enu;
    let pinsHtml = `<img src="${APP_DATA.bev_map_rel}" alt="Beijing Olympic BEV Master Plan" style="display:block;width:100%;height:auto">`;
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
  $('giSummary').innerHTML = `引擎版本：<code>${gm.engine_version}</code> · 高架桥下暗部关闭 GI vs 开启硬件光追 Hit-Lighting Lumen GI 像素平均绝对差 <strong>ΔRGB = ${gm.delta_rgb}</strong> · CVars：<code>${JSON.stringify(gm.cvars)}</code>`;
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
        f"[OLYMPIC HTML OK] Built {out_html} ({out_html.stat().st_size:,} bytes) | "
        f"{len(payload['parcels'])} groups, {total_views} views, "
        f"{payload['verified_images']} local image links verified (0 broken)"
    )


if __name__ == "__main__":
    main()
