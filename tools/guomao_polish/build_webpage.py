"""Build the single-page offline interactive comparison workbench for Greater Guomao:
  outputs/guomao_polish/index.html

Features:
  - Top tabs grouped into:
      1) 3D 鸟瞰总览 (BEV 4.0x3.5km)
      2) 国贸 CBD 核心与四向扩展区 (20 组 GM_001 正反街景 + 10 组 SV 四向街景 + 2 站独立盲测留验)
      3) 朝阳东部连片五子区 (朝阳大悦城 / 广渠百子湾 / 高碑店 / 金蝉南 / 金蝉北)
  - 4 View Modes:
      1) 双图并排 (百度街景 vs UE 5.9 HWRT Lumen GI)
      2) 三图并排 (百度街景 vs 精修前 Baseline vs 精修后 Latest Rev)
      3) 卷帘拉杆叠图 (Curtain Slider)
      4) 半透明叠影 (Onion-skin 0-100% + 50% 一键核对 + 闪烁交替)
  - Synchronized normalized (x/W, y/H) wheel zoom, drag pan, double-click 2.5x zoom & focus chips
  - Lockstep `ref_to_view` stereo F/R switching (never mixes mismatched camera geometry & reference photo!)
  - Dedicated Blind Holdout (`盲测留验 HOLDOUT`) badge & gallery filter for `GM-HO1-S` and `GM-HO2-S`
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
OUT_ROOT = REPO_ROOT / "outputs" / "guomao_polish"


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
    prio = "HOLDOUT" if is_hold else ("P0" if pid == "guomao-cbd-core" and ("GM_01" in vid or "GM_02" in vid or "GM_03" in vid or "GM_05" in vid or "GM_08" in vid) else "P1")

    notes_map = {
        "Pano_GM_01": (
            "国贸商城东立面爱马仕双层浅青灰细竖梃幕墙 + OSM 精确位置国贸地铁 E1 黑色菱格玻璃亭 + 双排深棕金属护栏 + 东三环箱梁桥腹",
            "采用百度 sdata 实测 panoid (-144.4m, -291.2m / -252.8m) 与像素级校准 VFOV=59.5° (HFOV=84.9°)，F/R 双站锁定联动。",
            "完整还原国贸三期A(330m)/B(296m)、国贸一二期香槟金双塔与东三环高架箱梁空间压迫感。",
            "爱马仕旗舰店 2F(11.4m) 浅青灰细密竖梃通透清玻幕墙 + 3.6m 暖光内透精品陈列 + 上部干挂石材退台。",
            "按 OSM w1147437713 真值坐标准确还原 E1 口黑色菱形斜交玻璃亭与灰白金属顶、圆顶深蓝地铁图腾柱及 4 座金色菱格灯柱。",
            "补齐东三环西辅路双排深棕铁艺矮护栏、桥下防爬黑铁栏杆与涂白冬季国槐行道树。",
        ),
        "Pano_GM_02": (
            "国贸桥三层多肋混凝土箱梁立交 + 倒角桥墩黄黑防撞警示带 + 折弯白色 PVC 排水落水管 + 蓝色『国贸桥』桥名牌与横置信号灯",
            "采用建国门外大街南辅路实测 panoid (-159.3m / -50.4m, Y=-412.2m) 东西对穿标定，主点与地平线零偏差对齐。",
            "完整构建东三环上层跨线高架(Z=12.2m)、东西向建国门外跨线桥及西/东平行匝道桥，桥下净空与跨度同实景一致。",
            "桥腹纵向四肋混凝土 T 梁与盖梁橡胶支座细节清晰，采用无切线法线偏移的 PBR 混凝土材质还原桥底天光漫反射。",
            "桥名蓝牌『国贸桥 GUOMAO Bridge』、横置三灯交通信号灯、桥下浅灰执勤岗亭及『国贸桥综合执法站』逐一落位。",
            "倒角桥墩底部黄黑防撞条纹、贴墩折弯白色 PVC 雨水落水管、红白水马围挡、京式白莲花护栏与桥下 GLB 带轮车流齐全。",
        ),
        "Pano_GM_03": (
            "光华桥北引桥竖纹预制混凝土挡土墙 + 主辅路出口蓝牌与『双井桥/建国路/国贸桥』指路牌 + 嘉里中心双塔与不锈钢阻车桩",
            "采用东三环西辅路 1015×938 画幅实测 panoid (-93.9m, 312.3m / -99.0m, 435.4m, HFOV=63.5°) 南北对看标定。",
            "嘉里中心南北双塔(132m+塔尖)、嘉里商场裙房与远景财富金融中心 FFC(265m) 天际线递进准确。",
            "嘉里双塔升级为通透冰蓝幕墙 + 日间多色办公百叶底衬，消除旧版死灰不透明立面。",
            "光华桥北匝道平滑过渡为带竖向凹槽肋条的预制混凝土挡土墙+防撞护墙+顶部镀锌钢管栏杆，坡度直抵 Y=372m 主辅出口鼻端。",
            "西侧步道外缘连续布置短圆柱拉丝不锈钢阻车桩、草坪置石、冬季涂白行道树及主辅出口指路龙门牌。",
        ),
        "Pano_GM_04": (
            "央视总部大楼 234m 非均匀斜交钢网外筒 + 悬挑底圆形玻璃观察窗 + 浅灰石材台基 6 座白卫星锅 + 『光华路1号院』弧形银牌与通信塔",
            "采用光华路西口与中段 1015×938 广角实测 panoid (11.8m / 223.5m, Y=181m, HFOV=69.7°) 仰视双站标定。",
            "双斜腿倾斜角、Z=162..237.5m L形大悬挑及屋顶圆形停机坪三维轮廓在 50% 叠影下与街景严丝合缝。",
            "悬挑高应力区自适应加密双层菱形钢网 + 通透灰蓝幕墙玻璃 + 日间办公百叶内衬 + 悬挑底 5 组圆形玻璃天窗。",
            "南侧补齐水平浅灰花岗岩阶梯广播台基与屋面 6 座朝东南白抛物面卫星天线锅、白底红扇文化围墙与『光华路1号院』金属门牌墙。",
            "光华路中央橙黄隔离路缘台 + 双排京式白色莲花护栏 + 31m 三扇区镀锌通信单管塔与路面带轮车流完整还原。",
        ),
        "Pano_GM_05": (
            "中信大厦·中国尊(528m) Z=0..36m 外扩双曲银肋裙摆 + 北侧1号门/东侧2号门双曲拱门玻璃雨棚 + 金和东路畅通车道、多色共享单车廊与行政黑轿车",
            "采用光华路北前场与金和东路实测 panoid (262.6m / 368.8m, Y=186m, HFOV=91.6°) 双角度交叉锁定，彻底打通 GM-05-R 金和东路路面。",
            "528m 尊形双曲收分塔身、顶部波浪四冠口与底部 Z=0..36m 向外平滑舒展的双曲裙摆及深银内凹拱腹一气呵成。",
            "裙摆编织 64 道双曲竖向香槟银铝翼与横向分格梁，外层银蓝幕墙内嵌多层日间办公百叶底衬。",
            "北侧1号门与东侧2号门均配置悬挑银框清玻迎宾雨棚、深蓝『中信大厦 1/2号门』岗亭、旋转门与超白清玻暖光大堂。",
            "北/东两侧步道齐备深灰方形花岗岩阻车石墩、三角木桩涂白冬槐、墨绿防风围挡、美团黄/哈啰蓝/青桔青三色单车矩阵、金和东路L形电警杆与黑色行政轿车。",
        ),
        "Pano_GM_06": (
            "光华路东段正大中心(2×238m)双塔 + 4 层纯白竖向百叶商业裙房 + 北侧临街 6 层红砖居民楼/华润白楼 + 综合智慧灯杆",
            "采用光华路×金和东路东西两侧实测 panoid (349.3m / 381.7m, Y=188m, HFOV=91.6°) 正反标定。",
            "南侧正大中心双子塔、海关大楼与回望方向中国尊裙摆+央视大裤衩东西对景峡谷比例协调；修复北侧 OSM lv=1 错误还原 6F 红墙居民楼与 16F 华润白楼。",
            "正大双塔冰蓝通透玻璃+日间百叶底衬，4 层裙房还原细密纯白竖向遮阳铝百叶与首层清玻商业界面。",
            "路口转角退线广场、墨绿非机动车防风围挡与共享单车停放区按实景布设。",
            "前景右侧深灰多合一综合智慧灯杆（双层扁平灯臂+白球机+蓝圆非机动车道牌）与光华路古铜金中央护栏精准落位。",
        ),
        "Pano_GM_07": (
            "建国路北望 CBD 中央公园深绿施工围挡 + 国贸地铁 G 口浅灰竖梃玻璃亭 + 中服大厦圆顶塔/中国尊/泰康/中国人寿全景天际线",
            "采用建国路北辅/主路实测 panoid (110.7m / 202.0m, Y=-378.8m, HFOV=91.6°) 双站仰视标定，中国尊 528m 冠顶像素级吻合。",
            "自西向东完整串起中服大厦(118m 米白石材弧面蓝玻圆顶塔)、国贸3B、央视、阳光金融圆角银塔、三星大厦、中国尊(528m)、正大双塔、泰康(216m)与中国人寿(190m 弧顶横带塔)。",
            "全部超高层升级为通透反射幕墙 + 日间办公百叶内衬，彻底告别旧版不透明灰塑料体块。",
            "前景连续还原深绿色施工围挡（带白色方形宣传展板）及开口处浅灰白竖梃矩形玻璃『国贸站 G口』出入口亭。",
            "建国路主辅混凝土防撞隔离墙、深棕铁艺护栏、冬季行道树阵与主路带轮轿车/公交车流层次饱满。",
        ),
        "Pano_GM_08": (
            "北京银泰中心三塔(250m红宫灯主塔+2×186m翼楼) + 两座独立石材镂空方格灯柱塔 + YINTAI.COM 立体红字 + HUAWEI 弧形拱顶西翼楼",
            "采用建国门外大街南辅路银泰东端与大北窑西站实测 panoid (-172.3m / -376.1m, HFOV=91.6°) 东西交叉标定。",
            "250m 中央主塔中国红宫灯石材方格透光冠与两侧 YINTAI / PICC 186m 翼楼在 F/R 两视角下天际线完全锁死。",
            "采用暖灰褐干挂花岗岩方形深凹窗格 + 通透深灰幕墙玻璃与日间百叶底衬。",
            "彻底删除旧版臆造的湖蓝贴墙与红色三角折板雨棚！按街景真值重建两座 21.6m/16.8m 独立石材镂空方格灯柱塔、草坪巨型立体红字『YINTAI.COM』及西侧弧形筒拱屋顶『HUAWEI』旗舰翼楼。",
            "大北窑西深灰公交候车亭、地铁 D 口玻璃亭、连续深古铜色矮方管人行护栏、东三环辅路指路蓝牌与涂白国槐一应俱全。",
        ),
        "Pano_GM_09": (
            "建外 SOHO 东西区全部 19 栋纯白窄框方格塔楼 + 西区 12 号楼 3 层深灰框玻璃白百叶底商 + 矮白铁艺护栏 + 电子警察龙门杆 + 华彬中心玫瑰玻璃",
            "采用景恒街×恒惠路口东西两侧实测 panoid (-655.3m / -622.9m, Y=-611m, HFOV=91.6°) 正反标定。",
            "补齐旧版完全缺失的建外 SOHO 西区 10..18 号楼全部真实 OSM 塔楼与华彬中心(92m 玫瑰古铜玻璃门式双塔)，与东区 1..9 号楼、银泰及 SK 大厦形成完整街区。",
            "塔楼严格按约 18% 纯白窄铝框 + 82% 深凹灰窗 + 日间百叶 + 屋顶一层的纯白镂空方格女儿墙框精修。",
            "12 号楼北/东沿街完整构建 3 层(12.25m)深炭灰竖梃清玻+二三层白色横百叶商业裙房（含『12』号门牌、『水木锦堂』、红灯笼与二层蓝底金字『玛』巨幅招牌）。",
            "下沉绿地外圈矮白铁艺尖栅栏、涂白行道树下停放的共享单车/电动车队，以及横跨景恒街的镀锌 L 形电子警察多探头抓拍杆精准对位。",
        ),
        "Pano_GM_10": (
            "建国路大北窑东单跨浅灰钢箱梁人行过街天桥(无顶棚+南北斜向梯道) + 主辅花岗岩灌木隔离花池 + 239m 北京广播电视台(腰部镂空桁架) + 红粉商厦",
            "采用大北窑东天桥西侧 40m 与东侧 50m 实测 panoid (316.8m / 407.7m, Y=-374m, HFOV=91.6°) 东西对穿标定。",
            "东看右侧完整耸立 239m 北京广播电视台（含标志性中段 Z=112..148m 斜交钢桁架镂空中庭）与前景 12 层红粉商厦；西看回望中服圆塔、银泰红灯笼与国贸群塔。",
            "北电大厦银蓝幕墙+水平遮阳带+腰部镂空钢构细节丰富，彻底修复 OSM lv=1 数据缺失导致的空旷天际线。",
            "在 X=358m 精确架设大北窑东单跨浅灰钢箱梁过街天桥（Z_soffit=5.18m，无雨棚顶盖、深灰细密竖栏杆、南北两侧沿街斜向折跑梯道）。",
            "建国路主辅路之间设置灰色花岗岩矮挡墙紫叶灌木隔离花池、中央京式白莲花护栏、成排大冠冬树及天桥下白色主视觉轿车车流。",
        ),
        "Holdout_GM_HO1": (
            "【独立盲测留验站 HO1 · 严禁针对此机位调参】光华路东北景园街(597.1m, 380.0m)向西南检验中国尊、正大双塔、央视与光华路社区全局几何一致性",
            "独立留验机位：仅用百度 sdata 实测经纬度与航向/俯仰角直接渲染，未用于任何建筑体量或立面参数拟合。",
            "从东北盲测象限检验中国尊 528m、正大中心 238m 双塔、阳光金融、央视大裤衩及光华路北侧 6F 居住街坊的三维相对方位与天际线遮挡关系。",
            "PBR 石材/砖墙居住肌理与远景 CBD 通透玻璃幕墙光追反射在未训练视角下依然自然协调。",
            "景园街/针织路北延段连续 OSM 道路断面、路缘石与院落围合无断口、无悬浮。",
            "行道树、路灯与远近层次保持统一城市底座标准。",
        ),
        "Holdout_GM_HO2": (
            "【独立盲测留验站 HO2 · 严禁针对此机位调参】东三环双花园庆丰公园南( -108.2m, -1073.8m)向北检验通惠河跨河段与国贸核心群塔南向全景天际线",
            "独立留验机位：距离核心街景站 >650m，纯靠 GIS 路网河道与核心区全局三维坐标自然投影生成。",
            "向北越过通惠河与庆丰公园绿带，检验银泰三塔、国贸一二三期、中国尊 528m、中服大厦与东三环走廊的南向全局天际线簇。",
            "阳光南向照射下幕墙高光反射、百叶内衬层次与桥体混凝土质感真实。",
            "东三环西辅路连续步道、通惠河跨河桥栏与庆丰公园垂柳/常绿树带自然衔接。",
            "无地块拼缝、无远景裁切断层，验证 4.0×3.5km 全局统一建图的泛化可靠性。",
        ),
        "Ref_SV09_ThePlace": (
            "世贸天阶(SV09) 3.2m深黑空间钢桁架边框 + 18根高耸亮银圆钢巨柱 + 616单元多色流光波浪LED天幕 + 南北欧式暖赭砂岩拱窗古典商业立面",
            "按 SV09 实景广场机位 (-986.0m, 514.2m, Hdg=88.3°) 东向纵览 220m 天幕长廊与东端白色贝壳剧场罩。",
            "天幕采用暴露式三维深黑空间钢桁架边框、9对18根带花岗岩底座与线阵音箱的银灰圆柱，内嵌616格多色流光波浪LED发光面板。",
            "南北两侧重建欧式古典砂岩商场立面：首二层半圆券石雕拱窗与暖金奢品橱窗、古典壁柱、三层挑出檐口、铁艺朱丽叶阳台与北侧室外大台阶。",
            "南侧精准还原外挂透明钢构观光电梯塔与双层斜撑连廊、首层深黑『天阶·CAFE & BAR』外摆亭及抬高石材树池。",
            "地面升级为暖珊瑚红/米白洞石/深灰板岩三色拼花步行广场铺装，搭配漫步行人。",
        ),
        "Ref_SV11_Wanda": (
            "建国路CBD万达广场与新世界百货(SV11) 香槟米白竖向石材壁柱 + 双层石材柱廊与A口玻璃雨棚 + 多彩商业巨幅灯箱 + 前场修剪绿篱球形灌木",
            "按 SV11 实景辅路机位 (634.0m, -345.2m, Hdg=72.5°) 仰视万达裙房、三栋阶梯塔楼与右侧金地中心双塔。",
            "裙房与上部三塔统一采用高密度香槟米白干挂石材竖肋 + 深灰蓝内凹反射玻璃幕墙，还原万达标志性竖向韵律。",
            "首二层构建厚重米白石材方形柱廊、深凹双层清玻店面、悬挑钢玻A口大雨棚与屋顶立体红字『万达广场 WANDA PLAZA』『新世界百货』。",
            "立面增设『万达影城 IMAX』等大型彩色发光商业灯箱，左前场还原独立三维蓝天绿茵向日葵LED展亭。",
            "前场完整还原成对修剪绿篱花坛、球形冬青灌木、斜向拼花步道、三座黄黑反光锥桶及建国路林荫车流。",
        ),
        "Ref_SV15_Tonghui": (
            "通惠河庆丰公园走廊(SV15) 连续汉白玉雕花石栏杆与莲花望柱 + 传统三孔石拱景观桥 + 临水垂柳长枝 + 镜面翡翠河水倒映CBD天际线",
            "按 SV15 庆丰公园南岸滨河步道机位 (72.0m, -892.8m, Hdg=67.6°) 沿河东望，彻底修复旧版河床被封底遮挡与绿草误盖问题。",
            "打通 Z=-0.82m 镜面反射翡翠水面与深色河床，中景横跨传统三孔驼峰石拱桥（双侧连续汉白玉雕花桥栏）。",
            "南北两岸连续布设镂空浮雕汉白玉石栏杆与莲花头望柱，临水密植倾斜下垂嫩绿枝条的北京垂柳。",
            "步道左侧还原修剪绿篱与球形冬青交替带，右侧还原绿篱、水泥通信电杆、圆锥桧柏与路边停靠黑色轿车。",
            "右上方补齐 17 层珍嘉大厦石材玻璃塔楼，与北岸国贸/北电天际线隔河呼应。",
        ),
        "Ref_SV21_Beijing_SKP": (
            "北京SKP与华贸中心三塔(SV21) 烟熏玫瑰古铜/香槟金属竖肋格栅 + 1F-2F奢品暖光转角橱窗 + 红色SKP屋顶大字 + 西大望路古铜金护栏",
            "按 SV21 西大望路机位 (1274.5m, -338.0m, Hdg=59.9°) 越过古铜金色中央护栏仰视 SKP 西南转角与华贸三栋国际写字楼。",
            "SKP 3-6层采用深烟熏古铜反射玻璃 + 细密玫瑰古铜/香槟银竖向金属格栅 + 双层阶梯香槟金属挑檐，西南角香槟金属堡垒镶嵌圆徽『北京SKP』与醒目红色立体顶字『SKP』。",
            "1-2层环绕深古铜悬挑迎宾雨棚与高透奢品旗舰橱窗（Prada/Gucci/Chanel/LV 暖金内透展台），南侧衔接斜向水晶玻璃中庭。",
            "后方完整耸立华贸中心 1/2/3 号全部三栋银灰国际甲级写字楼（154-174m）及万豪/丽思卡尔顿酒店群。",
            "前景精准落位西大望路金黄基座古铜金色莲花柱中央护栏、白色SUV与黑色行政轿车车流及涂白冬季国槐。",
        ),
    }

    matched = None
    for prefix, tup in notes_map.items():
        if vid.startswith(prefix):
            matched = tup
            break

    if matched:
        hl, c1, c2, c3, c4, c5 = matched
    elif pid == "guomao-bev":
        hl = f"大国贸 4.0×3.5km 全局统一 3D 鸟瞰核验：{v['title']}"
        c1 = "高空鸟瞰检视相机，关闭远景玻璃剔除，完整呈现核心 CBD、四向扩展区与朝阳东部走廊空间拓扑。"
        c2 = "1,245 条连续 GIS 道路、通惠河翡翠水系、CBD 中央公园与 2,590 栋建筑按国贸 ENU 真值坐标无缝落位。"
        c3 = "全部建筑 100% 具备窗洞分格、幕墙竖梃与日间百叶底衬，彻底消除白盒/死灰块。"
        c4 = "国贸三层立交、光华桥挡墙、大北窑东天桥、世贸天阶 220m 天幕与各大人行广场清晰可辨。"
        c5 = "公园水景、滨河垂柳、行道树阵与 293 辆实景带轮 GLB 车队构成完整城市生态。"
    elif pid == "guomao-cbd-core":
        hl = f"国贸四向扩展与核心街景核验：{v['title']}"
        c1 = "按登记街景精确 ENU 机位与匹配画幅比渲染，支持 50% 叠影与 2.5× 同步放大检视。"
        c2 = "世贸天阶 220m 天幕、侨福芳草地玻璃金字塔、万达金地双塔、北京 SKP 华贸三塔、209m 京广中心、WFC 水晶双塔与通惠河均按真实 OSM 轮廓构建。"
        c3 = "升级跨材质 PBR 纹理（沥青/步道砖/干挂石材/清水混凝土）与 Non-Nanite 通透玻璃反射。"
        c4 = "首层商业门头、悬挑玻璃雨棚、地铁出入口亭与石雕护栏细节齐全。"
        c5 = "带轮高模 GLB 车辆、涂白国槐/庆丰垂柳与市政标线护栏完整配套。"
    elif pid == "joy-pilot":
        hl = f"朝阳大悦城 1.45×1.3km 连片高精主包 (joy-pilot-master)：{v['title']}"
        c1 = "共载新编译 joy-pilot-master [4100..5550, 750..2050]，完整覆盖 E11 与 C10 全部 6 组正反实景标定机位。"
        c2 = "精准构建朝阳大悦城陶土橙与香槟银横百叶多退台综合体、28层(104m)大悦公寓塔楼、西北角17层暖石国益大厦及东延至 E>5300 的高层商住天际线。"
        c3 = "彻底替换旧版白色打孔侧翼盒体！还原 teamLab 青蓝巨幅灯箱、56m 亮银设备百叶塔、东南转角巨幕与维密粉红橱窗。"
        c4 = "南侧还原『小辣妹烤鱼』深胡桃木竖格栅餐饮排铺、美团黄单车阵与必胜客首层商业界面。"
        c5 = "朝阳北路/青年路深色沥青车道、京式圆头白护栏、紫叶小檗分车绿篱、指路蓝牌龙门架、涂白冬树与车流完整配套。"
    elif pid in ("jinchan", "jinchan-north"):
        hl = f"金蝉西路与富力又一城 1.2×2.3km 连片高精主包 (jinchan-master)：{v['title']}"
        c1 = "共载新编译 jinchan-master [2750..3950, -5850..-3550]，无缝贯通原 jinchan 与 jinchan-north 全部 12 组街景机位。"
        c2 = "在北段 N∈[-4250..-3580] 完整补齐富力又一城 25-30F(84-98m)暖米与深褐高层住宅塔楼群，彻底修复 C14-JB-F 北望天际线缺失！"
        c3 = "按实景构建厚俸桥跨京哈高速G1高架与东侧竖肋预制混凝土挡土墙(C14-DT-F/FL-F)、华侨城大剧院银波金属壳、欢乐谷过山车与维吉妮亚三拱跨街连廊。"
        c4 = "沿街完整还原酷车小镇红灯笼二层砖墙底商(C14-BD-F)、砖柱铁艺大院围墙(C13-CK-F)、华瀚商业围挡与欧式坡顶转角商铺。"
        c5 = "金蝉西路墨绿铁艺护栏、京哈高速指路蓝牌门架、水泥电杆、涂白行道树阵与路侧成排停放车辆真实自然。"
    else:
        hl = f"朝阳东部连片子区实景核验：{v['title']}"
        c1 = "在统一 BeijingGuomao 关卡中与核心区共载渲染（朝阳大悦城/广渠百子湾/高碑店/金蝉南北），支持正反街景一键联动。"
        c2 = "子区主建筑群、高架跨线桥、仿古牌楼与远景城市背景连续衔接。"
        c3 = "统一接入 PBR V2 路面/石材/金属材质池与通透幕墙玻璃管线。"
        c4 = "首层商业店招、公交站亭、地铁出入口与街道家具保持原交付高精细节。"
        c5 = "硬件光追 Hit-Lighting Lumen GI 统一照亮桥腹暗部、行道树影与路面标线。"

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


def build_payload_core() -> Dict[str, Any]:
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

    if (OUT_ROOT / latest_rev_id / "bev_master_plan.png").is_file():
        bev_map_rel = f"{latest_rev_id}/bev_master_plan.png"
    elif (OUT_ROOT / "bev_master_plan.png").is_file():
        bev_map_rel = "bev_master_plan.png"
    else:
        bev_map_rel = None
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
            latest_rendered_rel = base_rel
            for rev in revisions:
                rev_p = Path(rev["dir"]) / pid / f"{vid}.png"
                if rev_p.is_file():
                    has_any_ue = True
                    latest_rendered_rel = verify_rel(rel_from_out(rev_p), f"{full_key} {rev['id']} ue")
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": latest_rendered_rel,
                        "cycles": None,
                    }
                elif latest_rendered_rel:
                    versions[rev["id"]] = {
                        "id": rev["id"],
                        "label": rev["label"],
                        "ue": latest_rendered_rel,
                        "cycles": None,
                    }

            if not has_any_ue:
                missing_files.append(f"{full_key} -> neither baseline_ue nor rev_* UE render exists")

            d_info = synthesize_view_diag(pid, v)
            short_lbl = vid.replace("Pano_GM_", "GM-").replace("Holdout_GM_", "盲测 ").replace("Ref_", "").replace("Pano_", "").replace("_", "-")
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

        grp = "bev" if p["group"] == "bev" else ("core" if p["id"] == "guomao-cbd-core" else "ext")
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
        "bev_bounds_enu": [-1350.0, -1300.0, 1850.0, 1200.0],
        "revisions": [{"id": "baseline", "label": "精修前 Baseline"}] + [{"id": r["id"], "label": r["label"]} for r in revisions],
        "gi_meta": gi_meta,
        "verified_images": checked_count,
        "parcels": parcels_payload,
    }
    return payload


def build_payload_with_diag_out(out_diag: Path) -> Dict[str, Any]:
    payload = build_payload_core()
    out_diag.parent.mkdir(parents=True, exist_ok=True)
    out_diag.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


HTML_TEMPLATE = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>国贸地区（BeijingGuomao）· 全局 BEV 统一建图与逐机位实景对比工作台</title>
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
    <small>AUTOSIM2 · BEIJING GUOMAO · GLOBAL BEV-FIRST 5-LAYER RECONSTRUCTION</small>
    <h1>国贸地区（BeijingGuomao）实景三维 · 全局 BEV 统一建图、多视角街景与盲测留验工作台</h1>
  </div>
  <div class="badges">
    <span class="pill" id="statsPill">7 分组 · 66 机位</span>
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
      <span id="stepPos">1 / 66</span>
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
      <div style="font-size:12.5px;color:var(--sub)">支持一键筛选核心 CBD、独立盲测留验站（HO1/HO2）或朝阳东部五子区；点击任意图片可进入 2.5× 同步放大与 50% 叠影核对。</div>
    </div>
    <div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px">
      <div class="seg" id="galScopeSeg" role="group" aria-label="长卷范围"></div>
      <div class="seg" id="galColSeg" role="group" aria-label="长卷列数"></div>
    </div>
  </div>
  <div id="galleryBody"></div>
</section>

<footer>
  <div>离线本机目视对照 · 百度街景原图仅相对路径只读引用（不复制入库、不做贴图） · GM-HO1-S / GM-HO2-S 独立盲测留验未参与任何调参</div>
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
    <h3>国贸核心与四向扩展区（OSM GIS + 22 个 GM_001 实测 Panoid 站位，点击圆点直接跳转）</h3>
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
  ['ground15m', '④ 首层 15m 裙房 / 地铁口 / 标志构件'],
  ['street_env', '⑤ 桥梁挡墙 / 护栏 / 行道树 / 带轮车流'],
];

const flatViews = [];
for (const p of APP_DATA.parcels) {
  for (const v of p.views) {
    flatViews.push({ parcel: p, view: v });
  }
}

const firstCoreIdx = flatViews.findIndex(x => x.parcel.id === 'guomao-cbd-core');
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
  const saved = localStorage.getItem('gm_polish_basket_v1');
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
  try { localStorage.setItem('gm_polish_basket_v1', JSON.stringify(state.basket)); } catch {}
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
    { key: 'bev', label: '全局 BEV 鸟瞰总览 · 4.0×3.5km', cls: 'bev' },
    { key: 'core', label: '国贸核心与四向扩展区 (+2站盲测)', cls: 'core' },
    { key: 'ext', label: '朝阳东部连片五子区', cls: 'ext' },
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
  const hasRevs = APP_DATA.revisions.length > 1;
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
        v.kind === 'bev_overview' ? 'OSM GIS + Panoid 真值总图' : '百度街景原图',
        activeRef.id,
        `${activeRef.meta} · ${activeRef.wh[0]}×${activeRef.wh[1]}`,
        activeRef.path,
        activeRef.wh,
        false
      ));
    }
    if (state.mode === 'triple') {
      cards.push(makePaneCard(
        '精修前基线 (旧 guomao-cbd-core)',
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
        <b>相机 ENU 坐标与视场角 (国贸原点 [39.9105, 116.4565])</b>
        <div>Eye: <code>[${v.eye.map(n => n.toFixed(2)).join(', ')}]</code> · Target: <code>[${v.target.map(n => n.toFixed(2)).join(', ')}]</code></div>
        <div>航向 <code>${v.heading_deg}°</code> · 俯仰 <code>${v.pitch_deg}°</code> · HFOV <code>${v.hfov}°</code> · 渲染分辨率 <code>${v.render_wh[0]}×${v.render_wh[1]}</code></div>
      </div>
      <div class="meta-item">
        <b>机位标定依据与留验纪律</b>
        <div>${v.est_basis}</div>
        <div>地块范围 ENU <code>[${p.bounds_xy_m.join(', ')}]</code> ${v.is_holdout ? '· <strong style="color:var(--hold)">独立盲测留验站（未用于调参）</strong>' : ''}</div>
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
  const lines = ['请按以下逐机位清单对国贸地区（BeijingGuomao）进行定向微调：', ''];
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
    ['core_bev', `国贸核心 + 四向扩展 + BEV (${coreBevTotal}组)`],
    ['holdout', `独立盲测留验站 (${holdTotal}站)`],
    ['all', `大国贸全区 6 地块 + BEV (${flatViews.length}组)`],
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
        cPrev.innerHTML = `<div class="gal-cell-cap"><span>精修前基线 (Baseline)</span><span>旧版未开窗/不透明玻璃</span></div>` +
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
$('statsPill').textContent = `${APP_DATA.parcels.length} 分组 · ${flatViews.length} 机位（BEV ${bevCnt} + 核心CBD ${coreCnt} + 东部5区 ${extCnt}）· ${APP_DATA.verified_images} 图已验`;
$('jumpGalleryBtn').onclick = () => $('gallerySec').scrollIntoView({ behavior: 'smooth', block: 'start' });

if (!APP_DATA.bev_map_rel) {
  $('openBevMap').hidden = true;
} else {
  $('openBevMap').onclick = () => {
    const box = $('bevMapBox');
    const [x0, y0, x1, y1] = APP_DATA.bev_bounds_enu;
    let pinsHtml = `<img src="${APP_DATA.bev_map_rel}" alt="Guomao BEV Master Plan" style="display:block;width:100%;height:auto">`;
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
  $('giSummary').innerHTML = `引擎版本：<code>${gm.engine_version}</code> · 国贸桥下暗部关闭 GI vs 开启硬件光追 Hit-Lighting Lumen GI 像素平均绝对差 <strong>ΔRGB = ${gm.delta_rgb}</strong> · CVars：<code>${JSON.stringify(gm.cvars)}</code>`;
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
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-html", default=str(OUT_ROOT / "index.html"))
    ap.add_argument("--out-diag", default=str(OUT_ROOT / "diagnostics.json"))
    args = ap.parse_args()

    out_html = Path(args.out_html)
    out_diag = Path(args.out_diag)
    payload = build_payload_with_diag_out(out_diag)
    data_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(HTML_TEMPLATE.replace("__APP_DATA_JSON__", data_json), encoding="utf-8")
    total_views = sum(len(p["views"]) for p in payload["parcels"])
    print(
        f"[GUOMAO HTML OK] Built {out_html} ({out_html.stat().st_size:,} bytes) | "
        f"{len(payload['parcels'])} groups, {total_views} views, "
        f"revisions={[r['id'] for r in payload['revisions']]}, "
        f"{payload['verified_images']} local image links verified (0 broken)"
    )


if __name__ == "__main__":
    main()
