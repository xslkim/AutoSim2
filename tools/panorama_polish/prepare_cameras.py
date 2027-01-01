"""Prepare Citywide Beijing 2nd-to-6th Ring Panorama (`BeijingPanorama`) Camera Registry
(`outputs/panorama_polish/cameras.json`) & 2,862 km² GIS BEV Overview Map (`outputs/panorama_polish/bev_master_plan.png`).

Covers 4 groups (24 calibrated Ring 2-6 streetview & BEV views):
  1. `pano-bev` (6 citywide 2nd-to-6th Ring 3D BEV overview cameras)
  2. `ring2-imperial` (6 Ring 2 Imperial Central Axis & East 2nd Ring views: Tiananmen, NCPA, Zhengyangmen, Temple of Heaven, Galaxy SOHO, Sanlitun Taikoo Li)
  3. `ring3-5-hubs` (7 Ring 3-5 megastructure & heritage park views: Guomao CBD Master, Central Radio & TV Tower, Bird's Nest, Wangjing SOHO, Shougang Big Air, Blast Furnace No.3, Summer Palace Foxiangge)
  4. `ring5-6-gateways` (5 Ring 5-6 gateway views: 798 Bauhaus Art Zone, Yizhuang Rongjingdongjie A1 Station, Tongzhou BMC 3 Cultural Icons, Capital Airport T3, Lugou Bridge & Wanping Fortress)
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path
import sqlite3
import sys
from typing import Any, Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont
import shapely as s

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.ue_scene_manager.registry import CUSTOM_PARCELS, OSM_SQLITE

OUT_ROOT = REPO_ROOT / "outputs" / "panorama_polish"
SV_DIR = REPO_ROOT / "refs" / "BJ_CBD" / "streetview"
R6_DIR = REPO_ROOT / "refs" / "BJ_6TH_RING"
BJ_DIR = REPO_ROOT / "refs" / "BJ"


def rel_url(abs_path: Path) -> str:
    return os.path.relpath(str(abs_path), str(OUT_ROOT)).replace("\\", "/")


def focal_to_hfov(focal_mm: float) -> float:
    return round(2.0 * math.degrees(math.atan(18.0 / float(focal_mm))), 1)


def compute_render_wh(ref_wh: List[int], width_px: int = 1920) -> List[int]:
    aspect = float(ref_wh[0]) / max(1.0, float(ref_wh[1]))
    h = int(round(width_px / aspect / 2.0) * 2)
    return [width_px, max(720, min(1850, h))]


def make_city_view(
    vid: str,
    title: str,
    eye: List[float],
    target: List[float],
    hfov: float,
    ref_file: Path,
    ref_id: str,
    note: str,
    source_files: List[str],
    extra_refs: List[Tuple[str, str, Path]] | None = None,
) -> Dict[str, Any]:
    w, h = Image.open(ref_file).size
    dx, dy, dz = target[0] - eye[0], target[1] - eye[1], target[2] - eye[2]
    hdg = round(math.degrees(math.atan2(dx, dy)) % 360.0, 1)
    pit = round(math.degrees(math.atan2(dz, math.hypot(dx, dy))), 1)
    refs = [
        {
            "id": ref_id,
            "label": f"主对照 · {ref_id}",
            "role": "primary",
            "url": rel_url(ref_file),
            "abs_path": str(ref_file),
            "wh": [w, h],
            "date": "2023-2025",
            "heading_deg": hdg,
            "pitch_deg": pit,
            "note": note,
        }
    ]
    ref_to_view = {ref_id: vid}
    for er_id, er_lbl, er_path in extra_refs or []:
        ew, eh = Image.open(er_path).size
        refs.append(
            {
                "id": er_id,
                "label": er_lbl,
                "role": "secondary",
                "url": rel_url(er_path),
                "abs_path": str(er_path),
                "wh": [ew, eh],
                "date": "2023-2025",
                "heading_deg": hdg,
                "pitch_deg": pit,
                "note": note,
            }
        )
        ref_to_view[er_id] = vid

    return {
        "id": vid,
        "title": title,
        "kind": "calibrated_pano",
        "is_holdout": False,
        "badge": "实景标定",
        "eye": eye,
        "target": target,
        "hfov": hfov,
        "heading_deg": hdg,
        "pitch_deg": pit,
        "panoid": ref_id,
        "render_wh": compute_render_wh([w, h], width_px=1920),
        "baseline_wh": compute_render_wh([w, h], width_px=1280),
        "refs": refs,
        "ref_to_view": ref_to_view,
        "source_files": source_files,
        "focus_presets": [
            {"label": "全图 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
            {"label": "标志建筑主体与屋盖 (2.4×)", "zoom": 2.4, "cx": 0.5, "cy": 0.36},
            {"label": "首层基座与广场细节 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.58},
            {"label": "道路护栏与华灯景观 (2.5×)", "zoom": 2.5, "cx": 0.5, "cy": 0.72},
        ],
    }


def render_citywide_bev_map(out_png: Path, cam_points: List[Tuple[str, List[float], List[float]]]) -> List[float]:
    W, H = 1920, 1080
    img = Image.new("RGB", (W, H), (14, 20, 27))
    dr = ImageDraw.Draw(img)
    try:
        font_hd = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16)
        font_sm = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 12)
    except Exception:
        font_hd = font_sm = ImageFont.load_default()

    vx0, vy0, vx1, vy1 = -28500.0, -24500.0, 24500.0, 26500.0
    pad_px = 46.0
    sc = min((W - 2 * pad_px) / (vx1 - vx0), (H - 2 * pad_px) / (vy1 - vy0))
    ox = 0.5 * W - 0.5 * (vx0 + vx1) * sc
    oy = 0.5 * H + 0.5 * (vy0 + vy1) * sc

    def w2p(x: float, y: float) -> Tuple[float, float]:
        return (ox + x * sc, oy - y * sc)

    for gx in range(-25000, 25001, 5000):
        dr.line([w2p(gx, vy0), w2p(gx, vy1)], fill=(26, 35, 45), width=1)
        dr.text((w2p(gx, vy0)[0] + 4, H - 24), f"{gx//1000:+d}km", fill=(86, 108, 130), font=font_sm)
    for gy in range(-20000, 25001, 5000):
        dr.line([w2p(vx0, gy), w2p(vx1, gy)], fill=(26, 35, 45), width=1)
        dr.text((10, w2p(vx0, gy)[1] - 15), f"{gy//1000:+d}km", fill=(86, 108, 130), font=font_sm)

    if OSM_SQLITE.is_file():
        with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
            rows = con.execute(
                """
                SELECT f.subtype, f.geom
                FROM spatial sp JOIN features f USING(id)
                WHERE f.kind='road' AND f.subtype IN ('motorway','trunk')
                  AND sp.x1 >= -28000 AND sp.x0 <= 24000 AND sp.y1 >= -24000 AND sp.y0 <= 26000
                """
            ).fetchall()
        for sub, blob in rows:
            g = s.from_wkb(blob).simplify(35.0)
            col = (94, 114, 136) if sub == "motorway" else (62, 76, 94)
            for part in s.get_parts(g):
                if part.geom_type == "LineString" and len(part.coords) >= 2:
                    dr.line([w2p(x, y) for x, y in part.coords], fill=col, width=2 if sub == "motorway" else 1)

    # Highlight all polished high-detail Master District boxes!
    district_boxes = [
        ("国贸 CBD Master", [-1650, -1850, 2350, 1650]),
        ("望京 Master", [-500, 6900, 3800, 11400]),
        ("和平里 Master", [-4800, 4050, -2700, 6600]),
        ("中关村 Master", [-13350, 6850, -9850, 9250]),
        ("上地·清河 Master", [-14200, 12900, -11900, 16100]),
        ("奥林匹克 Master", [-6980, 7900, -2850, 11150]),
        ("丰台科技园 Master", [-16100, -10350, -13750, -8850]),
        ("新宫·南苑 Master", [-8900, -11600, -4700, -9100]),
    ]
    for dname, b in district_boxes:
        p0 = w2p(b[0], b[3])
        p1 = w2p(b[2], b[1])
        dr.rectangle([p0, p1], fill=(24, 72, 98), outline=(98, 210, 255), width=2)
        dr.text((p0[0] + 3, p0[1] - 15), dname, fill=(172, 232, 255), font=font_sm)

    for lbl, eye, tgt in cam_points:
        px, py = w2p(eye[0], eye[1])
        dx, dy = tgt[0] - eye[0], tgt[1] - eye[1]
        norm = max(1.0, math.hypot(dx, dy))
        qx, qy = w2p(eye[0] + 1100.0 * dx / norm, eye[1] + 1100.0 * dy / norm)
        dr.line([(px, py), (qx, qy)], fill=(255, 198, 76), width=2)
        dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(62, 238, 180), outline=(12, 16, 22))
        dr.text((px + 6, py - 8), lbl, fill=(240, 246, 250), font=font_sm)

    dr.rectangle([(18, 14), (960, 74)], fill=(14, 20, 28), outline=(72, 108, 144))
    dr.text((30, 22), "BEIJING PANORAMA 2ND-6TH RING (2,862 km²) UNIFIED MASTER MAP", fill=(238, 245, 252), font=font_hd)
    dr.text((30, 47), "Cyan Boxes = 8 Polished High-Detail Master Districts | Green Dots = 18 Ring 2-6 Landmark Cameras", fill=(168, 196, 220), font=font_sm)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    # Exact ENU extents mapped to full image pixels (0..W, 0..H)
    x_left = (0.0 - ox) / sc
    x_right = (W - ox) / sc
    y_bot = (oy - H) / sc
    y_top = (oy - 0.0) / sc
    return [round(x_left, 2), round(y_bot, 2), round(x_right, 2), round(y_top, 2)]


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    bev_plan_png = OUT_ROOT / "bev_master_plan.png"

    src_pano = ["tools/ue_scene_manager/build_panorama.py", "configs/ue_projects/BeijingPanorama.yaml"]
    src_r2 = ["tools/beijing_guomao/beijing_ring_landmarks.py", "tools/beijing_guomao/outer_beijing_districts.py"]
    src_r5 = ["tools/beijing_guomao/beijing_fifth_ring_districts.py", "tools/beijing_guomao/integrate_colleague_a1_r46.py"]
    src_r6 = ["tools/beijing_guomao/beijing_sixth_ring_districts.py"]

    ring2_views = [
        make_city_view("CAM_R01_Tiananmen_Rostrum", "SV25 · 二环长安街天安门城楼、汉白玉金水桥华表与十里长街九球玉兰华灯", [-5654.0, -484.5, 1.68], [-5564.0, -358.0, 18.5], focal_to_hfov(24.0), SV_DIR / "sv_25_changan_tiananmen_forbidden_city.png", "SV25_Tiananmen", "东长安街天安门前 · 红墙黄琉璃瓦、金水桥华表与金色莲花护栏", src_r2),
        make_city_view("CAM_R03_NCPA_Titanium_Dome", "SV26 · 西长安街国家大剧院212m拉丝钛金属椭球巨蛋、双曲玻璃帷幕与环绕水池", [-6216.0, -624.0, 1.96], [-6210.0, -796.2, 16.5], focal_to_hfov(19.5), SV_DIR / "sv_26_ncpa_titanium_dome_changan.png", "SV26_NCPA", "西长安街人民大会堂西侧 · 钛金属巨蛋内透中国红歌剧院", src_r2),
        make_city_view("CAM_R04_Qianmen_Zhengyangmen", "SV27 · 二环南中轴前门正阳门城楼与四层白框箭窗箭楼双楼同框", [-5402.0, -1326.0, 1.68], [-5542.0, -1324.0, 18.5], focal_to_hfov(19.5), SV_DIR / "sv_27_qianmen_zhengyangmen_central_axis.png", "SV27_Zhengyangmen", "前门东大街×正阳门箭楼广场 · 绿琉璃剪边重檐歇山顶", src_r2),
        make_city_view("CAM_R05_Tiantan_Qiniandian", "二环南翼 · 天坛丹陛桥仰视祈年殿三层汉白玉圆坛与三重蓝琉璃瓦鎏金宝顶", [-4254.5, -3256.0, 3.92], [-4258.8, -3136.3, 21.5], focal_to_hfov(24.0), SV_DIR / "sv_27_qianmen_zhengyangmen_central_axis.png", "SV27_SouthAxis", "天坛公园祈年殿南丹陛桥中轴仰视", src_r2),
        make_city_view("CAM_M02_GalaxySOHO_Domes", "SV20 · 东二环朝阳门银河SOHO扎哈四座流线白色参数化蛋形穹顶与三层空中连廊", [-2548.0, 976.0, 1.72], [-2494.0, 1032.0, 26.5], focal_to_hfov(19.0), SV_DIR / "sv_20_chaoyangmen_galaxy_soho_domes.png", "SV20_GalaxySOHO", "东二环朝阳门桥西南角 · 四座流线白铝板穹顶峡谷", src_r2),
        make_city_view("CAM_M01_Sanlitun_TaikooLi", "SV17 · 东三环北三里屯太古里南区adidas黑白菱格悬挑旗舰店与潮流商业广场", [-728.0, 2414.5, 1.68], [-664.0, 2492.0, 14.8], focal_to_hfov(23.0), SV_DIR / "sv_17_sanlitun_taikooli_south_village.png", "SV17_TaikooLi", "三里屯路×工体北路太古里南区入口广场", src_r2, [("SV18_SanlitunSOHO", "南侧三里屯SOHO · SV18", SV_DIR / "sv_18_sanlitun_soho_gongti_north_rd.png")]),
    ]

    ring3_5_views = [
        make_city_view("CAM_S01_Guomao_CBD_Master", "SV05 · 东三环国贸CBD高精街区挂载核验（528m中国尊·央视总部·国贸桥·地铁E1口车流）", [-50.5, -88.0, 1.42], [18.0, 195.0, 56.0], focal_to_hfov(24.0), SV_DIR / "sv_05_guomao_subway_e1_cwtc_plaza.png", "SV05_GuomaoCBD", "BeijingPanorama 混合模式挂载 guomao-cbd-master 挖孔去重核验", src_pano),
        make_city_view("CAM_R06_West3rdRing_CCTVTower", "SV28 · 西三环中路仰望405m中央广播电视塔双曲塔身与金色宫灯观景楼", [-12838.5, 536.0, 1.72], [-13185.0, 851.5, 148.0], focal_to_hfov(22.0), SV_DIR / "sv_28_west_3rd_ring_cctv_tower.png", "SV28_CCTVTower", "西三环中路玉渊潭西侧 · 405m中央电视塔与西三环主路", src_r2),
        make_city_view("CAM_R07_Olympic_BirdsNest", "SV29 · 北四环奥林匹克公园草坪与国家体育场“鸟巢”马鞍形编织钢桁架·红内胆", [-5948.0, 8868.0, 2.15], [-5665.0, 8984.3, 29.0], focal_to_hfov(21.5), SV_DIR / "sv_29_olympic_park_birds_nest_water_cube.png", "SV29_BirdsNest", "北四环奥林匹克中心景观大道草坪广场", src_r2),
        make_city_view("CAM_R08_Wangjing_SOHO", "SV30 · 东北四五环阜通东大街平视望京SOHO扎哈三座鹅卵石流线山峰塔", [1762.0, 9248.0, 1.72], [1555.0, 9415.0, 74.0], focal_to_hfov(22.0), SV_DIR / "sv_30_wangjing_soho_pebble_towers.png", "SV30_WangjingSOHO", "阜通东大街×望京街路口 · 200m流线白铝带三塔", src_r2),
        make_city_view("CAM_F01_Shougang_BigAir", "SV32 · 西五环石景山首钢滑雪大跳台“雪飞天”飞天彩带与四座70m双曲冷却塔", [-26512.0, -28.0, 1.72], [-26656.0, 92.0, 31.0], focal_to_hfov(20.0), SV_DIR / "sv_32_shougang_big_air_cooling_towers.png", "SV32_ShougangBigAir", "首钢园群明湖广场 · Y形混凝土巨柱与飞天彩带", src_r5, [("SV32B_CoolingTowers", "冷却塔近景 · SV32B", SV_DIR / "sv_32b_shougang_cooling_towers_closeup.png")]),
        make_city_view("CAM_F02_Shougang_BlastFurnace3", "SV31 · 西五环首钢园秀池北路三号高炉、三座热风炉、天蓝钢桁架与秀池展馆", [-26316.0, 1072.8, 1.72], [-26258.0, 968.0, 22.5], focal_to_hfov(20.0), SV_DIR / "sv_31_shougang_blast_furnace_no3.png", "SV31_BlastFurnace3", "首钢园秀池北路 · 102m深褐锈铁三号高炉与热风炉群", src_r5),
        make_city_view("CAM_F03_SummerPalace_Foxiangge", "SV33 · 西北五环颐和园昆明湖东堤刷白垂柳步道远眺万寿山八角金瓦佛香阁与西山", [-15538.5, 9145.0, 2.08], [-16060.0, 9620.0, 38.0], focal_to_hfov(23.0), SV_DIR / "sv_33_summer_palace_kunming_foxiangge.png", "SV33_SummerPalace", "颐和园昆明湖东堤 · 花岗岩黄线岸堤、刷白垂柳与万寿山佛香阁", src_r5),
    ]

    ring5_6_views = [
        make_city_view("CAM_F04_798_Bauhaus_Factory", "SV34 · 东北五环大山子798艺术区五跨包豪斯抛物线锯齿弧顶红砖厂房与红伞外摆", [2795.0, 8034.0, 1.72], [2795.0, 8086.0, 6.8], focal_to_hfov(21.0), SV_DIR / "sv_34_798_art_zone_bauhaus.png", "SV34_798Bauhaus", "酒仙桥798西街 · 北向采光斜天窗、山墙圆窗与当代雕塑", src_r5),
        make_city_view("CAM_F05_Yizhuang_Rongjing_A1", "BJ92237740 · 东南五环亦庄经开区荣京东街朱红竖百叶高架地铁站、白护栏与大族广场", [4230.05, -13090.68, 1.68], [4318.0, -13103.5, 6.8], focal_to_hfov(21.5), BJ_DIR / "bj_92237740.jpg", "BJ_Yizhuang_R46", "同事R46荣京东街A1全量三维资产空间整合 (+4204m, -13108m)", src_r5, [("BJ_A1_Forecourt", "A1口前广场 · bj_125656430", BJ_DIR / "bj_125656430.jpg")]),
        make_city_view("CAM_C03_Tongzhou_3CulturalIcons", "SV35/SV47 · 东六环北京城市副中心三大文化建筑（运河之舟白帆·森林书苑银杏柱·文化粮仓）", [21518.0, -3382.0, 2.35], [21722.0, -3132.0, 17.5], focal_to_hfov(18.5), SV_DIR / "sv_35_tongzhou_3icons.png", "SV35_TongzhouLibrary", "通州城市绿心镜面水轴广场 · 三大文化建筑同框", src_r6, [("SV47_CanalMuseum", "大运河博物馆白帆 · SV47", SV_DIR / "sv_47_tongzhou_grand_canal_museum_arts.png"), ("BMC_Commons", "实拍运河之舟 · tongzhou_bmc", R6_DIR / "tongzhou_bmc_116912115.jpg")]),
        make_city_view("CAM_C04_CapitalAirport_T3", "SV38 · 东北六环北京首都国际机场T3航站楼金铜巨龙三角天窗屋顶、中国红斜柱与国航机群", [13342.0, 16092.0, 11.8], [13095.0, 16335.0, 20.5], focal_to_hfov(24.0), SV_DIR / "sv_38_capital_airport_t3_departures.png", "SV38_T3_Roof", "首都国际机场T3金铜双曲龙鳞屋顶与宽体客机停机坪", src_r6, [("BCIA_Apron", "T3机坪国航机群 · bcia_t3", R6_DIR / "bcia_t3_62633945.jpg"), ("SV39_T3_GTC", "进场高架GTC穹顶 · SV39", SV_DIR / "sv_39_capital_airport_t3_approach.png")]),
        make_city_view("CAM_C05_LugouBridge_Wanping", "SV42 · 西南五六环永定河十一孔汉白玉卢沟桥280尊石狮望柱、御碑亭与明代宛平城威严门", [-20458.0, -7018.8, 6.45], [-20085.0, -6980.5, 11.0], focal_to_hfov(24.0), SV_DIR / "sv_42_lugou_bridge_wanping.png", "SV42_WanpingLugou", "永定河卢沟桥西桥头东望十一孔古石桥与宛平城瓮城城楼", src_r6, [("Lugou_Commons", "卢沟桥石狮河面 · lugou", R6_DIR / "lugou_modern_150542430.jpg")]),
    ]

    all_street_cams = [(v["id"].replace("CAM_", ""), v["eye"], v["target"]) for v in (ring2_views + ring3_5_views + ring5_6_views)]
    bev_bounds_enu = render_citywide_bev_map(bev_plan_png, all_street_cams)

    bev_raw = [
        ("BEV_01_All6Rings_2862km2", "01 北京二至六环G4501全闭合 2,862 km² 首都全域超级大都会高空总览", [-5500.0, -24500.0, 7600.0], [-3500.0, 3200.0, 60.0], focal_to_hfov(18.0)),
        ("BEV_02_CBD_To_ImperialAxis", "02 国贸CBD摩天群向西俯瞰长安街、故宫紫禁城中轴与二至四环路网", [1750.0, -1450.0, 460.0], [-1800.0, 800.0, 45.0], 74.0),
        ("BEV_03_Jingshan_ForbiddenCity", "03 二环中轴制高点：景山万春亭南瞰故宫紫禁城金瓦殿群、筒子河角楼与胡同海", [-5628.0, 1368.0, 64.0], [-5604.0, 585.0, 10.0], focal_to_hfov(22.0)),
        ("BEV_04_NorthRings_Corridor", "04 北三环至北五环全景鸟瞰（中关村—奥林匹克公园—和平里—望京四大高精区联动）", [-2800.0, 2200.0, 920.0], [-3500.0, 8800.0, 30.0], 78.0),
        ("BEV_05_Rings2to4_400km2", "05 二环·三环·四环全闭合 400 km² 古都中轴与现代商务环带总览鸟瞰", [-6200.0, -9600.0, 2450.0], [-4600.0, 1800.0, 60.0], focal_to_hfov(19.0)),
        ("BEV_06_Rings2to5_1080km2", "06 二至五环 1,080 km² 全域鸟瞰（首钢西山—颐和园—奥森—798—亦庄—南中轴）", [-7200.0, -17200.0, 4450.0], [-5500.0, 2200.0, 80.0], focal_to_hfov(18.5)),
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
                "badge": "全城鸟瞰",
                "eye": eye,
                "target": tgt,
                "hfov": hfov,
                "heading_deg": round(math.degrees(math.atan2(dx, dy)) % 360.0, 1),
                "pitch_deg": round(math.degrees(math.atan2(dz, math.hypot(dx, dy))), 1),
                "render_wh": [1920, 1080],
                "baseline_wh": [1280, 720],
                "refs": [
                    {
                        "id": "BEV_CITYWIDE_GIS",
                        "label": "北京二至六环 2,862 km² 全域 GIS + 八大高精街区分布总图",
                        "role": "bev_map",
                        "url": rel_url(bev_plan_png),
                        "abs_path": str(bev_plan_png),
                        "wh": [1920, 1080],
                        "date": "GIS-2026",
                        "heading_deg": 0.0,
                        "pitch_deg": -90.0,
                        "note": "国贸 ENU 原点二至六环高速主干网、八大精修 Master 街区边界与 18 个全城地标实景机位总图",
                    }
                ],
                "ref_to_view": {"BEV_CITYWIDE_GIS": vid},
                "source_files": src_pano,
                "focus_presets": [
                    {"label": "全景 100%", "zoom": 1.0, "cx": 0.5, "cy": 0.5},
                    {"label": "中心城区天际线 (2.3×)", "zoom": 2.3, "cx": 0.5, "cy": 0.45},
                    {"label": "环路立交与水系绿带 (2.5×)", "zoom": 2.5, "cx": 0.48, "cy": 0.64},
                ],
            }
        )

    parcels = [
        {
            "id": "pano-bev",
            "name": "全城二至六环鸟瞰 (BEV)",
            "subtitle": "北京二环至六环 2,862 km² 全域路网水系、OSM 体块挖孔去重与天际线核验",
            "group": "bev",
            "bounds_xy_m": [-28000.0, -24000.0, 24000.0, 26000.0],
            "views": bev_views,
        },
        {
            "id": "ring2-imperial",
            "name": "二环皇城中轴与核心地标",
            "subtitle": "天安门城楼金水桥 · 故宫景山 · 国家大剧院 · 前门正阳门 · 天坛祈年殿 · 朝阳门银河SOHO · 三里屯太古里",
            "group": "core",
            "bounds_xy_m": [-7500.0, -4500.0, -500.0, 3500.0],
            "views": ring2_views,
        },
        {
            "id": "ring3-5-hubs",
            "name": "三至五环地标与山水遗产",
            "subtitle": "国贸CBD挂载核验 · 405m中央电视塔 · 鸟巢水立方 · 望京SOHO · 首钢大跳台三高炉 · 颐和园佛香阁西山",
            "group": "core",
            "bounds_xy_m": [-27500.0, -2000.0, 4000.0, 11500.0],
            "views": ring3_5_views,
        },
        {
            "id": "ring5-6-gateways",
            "name": "五至六环副中心与国门枢纽",
            "subtitle": "798包豪斯厂房 · 亦庄荣京东街A1整合 · 通州副中心三大文化建筑 · 首都机场T3机群 · 卢沟桥宛平城",
            "group": "core",
            "bounds_xy_m": [-21500.0, -14500.0, 23000.0, 18000.0],
            "views": ring5_6_views,
        },
    ]

    total_views = sum(len(p["views"]) for p in parcels)
    spec_out = {
        "project": "BeijingPanorama",
        "uproject": str(REPO_ROOT / "ue" / "BeijingPanorama" / "BeijingPanorama.uproject"),
        "ue_map": "/Game/CityGen/Maps/Beijing_Panorama_Main",
        "origin_enu_m": [0.0, 0.0, 0.0],
        "origin_wgs84": [39.9105, 116.4565],
        "bev_bounds_enu": bev_bounds_enu,
        "total_parcels": len(parcels),
        "total_views": total_views,
        "parcels": parcels,
        "ext_meshes": {},
    }
    out_p = OUT_ROOT / "cameras.json"
    out_p.write_text(json.dumps(spec_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PANORAMA CAMERAS READY] {len(parcels)} groups, {total_views} views -> {out_p}")
    for p in parcels:
        print(f"  - {p['id']:18s} ({p['group']:5s}): {len(p['views']):2d} views")


if __name__ == "__main__":
    main()
