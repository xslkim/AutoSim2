"""Layers 3 & 4 of Beijing Olympic Green & North Central Axis (`BeijingOlympic`) 5-Layer Reconstruction:
Continuous 4.13 x 3.25 km + North 5th Ring GIS Road Network, Olympic Central Axis Granite Promenade,
Dragon-Shaped Water System (`龙形水系`), Continuous Metro Line 5 Concrete Viaduct, North 5th Ring
Yangshan Bridge Expressway (`N5R_01_axis`) & Lincui Bridge Folded-Top Acoustic Noise Barrier Overpasses
(`N5R_01_barrier`), Corridor Streetscapes (17.6m 4-Stem Multi-Petal Olympic Promenade High-Mast Lamps,
6-Red-Lantern Beichen West Rd Ceremonial Lamps, Beijing White Round-Top U-Arch Guardrails, Overhead
Trolleybus Wires, Sign Gantries, `summer_sophora` / `winter_street_tree` / `evergreen_cypress`), and
100% Fenestrated 2,200+ Urban Fabric Buildings with Non-Nanite `curtain_glass` + Daytime Interior Blinds.
"""

from __future__ import annotations

import json
import math
from math import cos, hypot, pi, radians, sin
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, summer_sophora, winter_street_tree
from beijing_assets.traffic import cycle as shared_cycle, palette as traffic_palette

from .bev_plan import MASTER_BOUNDS, N5R_CORRIDOR_BOUNDS


def make_street_and_fabric_palette(ir: Any) -> Dict[str, Any]:
    def m(name: str, color: str, kind: str = "plain", rough: float = 0.72, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.8) -> int:
        return ir.mat(name, color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        # Roads, bike lanes, sidewalks, Olympic ceremonial granite promenade & parks (`mesh_exporter.py` PBR V2 compatible!)
        "asphalt_main": m("市政·奥运主干路沥青_asphalt_road", "#474b52", "asphalt", rough=0.80, tile_m=4.5),
        "asphalt_service": m("市政·辅路沥青_asphalt_road", "#50545b", "asphalt", rough=0.82, tile_m=4.0),
        "bikelane_red": m("市政·非机动车道暗红彩铺", "#863e37", "paint", rough=0.76, tile_m=3.2),
        "sidewalk_paver": m("市政·步道花岗岩方砖_sidewalk_paver", "#a8a49c", "square_pavers", rough=0.76, tile_m=1.8),
        "promenade_granite": m("奥运·景观大道浅暖白花岗岩_granite", "#c8c4bc", "granite_02", rough=0.56, tile_m=2.4),
        "promenade_inlay": m("奥运·景观大道分格浅灰石带_granite", "#aeb0ad", "granite_02", rough=0.60, tile_m=2.0),
        "promenade_dark_slab": m("奥运·体育场北路深灰花岗岩铺装_granite", "#76797e", "granite_02", rough=0.64, tile_m=2.0),
        "curb_granite": m("市政·花岗岩路缘石_curb", "#908d86", "cast", rough=0.70, tile_m=1.6),
        "subgrade": m("市政·全域基底封底_concrete", "#403e3a", "concrete", rough=0.90, tile_m=8.0),
        "park_grass": m("景观·奥森公园绿地草坪", "#4c6a3a", "grass", rough=0.86, tile_m=4.5),
        "lake_water": m("景观·龙形水系镜面水体_curtain_glass", "#2b5968", "curtain_glass", rough=0.05, metal=0.38),
        "hedge_dark": m("景观·修剪冬青绿篱_hedge0", "#2c4724", "leaf", rough=0.80),
        "wrap_green": m("景观·科星路墨绿防寒绿篱罩", "#204432", "plain", rough=0.76),
        # Viaduct concrete, North 5th Ring acoustic barriers & highway steel
        "viaduct_conc": m("桥梁·5号线与五环预应力箱梁_concrete", "#b2afa6", "concrete", rough=0.74, tile_m=3.2),
        "viaduct_web": m("桥梁·箱梁腹板混凝土_concrete", "#9b988f", "concrete", rough=0.78, tile_m=3.0),
        "viaduct_soffit": m("桥梁·箱梁底暗混凝土_concrete", "#78766f", "concrete", rough=0.82, tile_m=3.0),
        "viaduct_pier": m("桥梁·高架圆柱与Y形桥墩_concrete", "#8c8a83", "concrete", rough=0.78, tile_m=3.0),
        "barrier_white": m("桥梁·5号线浅白声屏障板", "#e6e5df", "paint", rough=0.32, metal=0.18),
        "barrier_glass": m("桥梁·声屏障透光视窗_clear_glass", "#8cb0be", "clear_glass", rough=0.05, metal=0.08),
        "acoustic_fold_grey": m("五环·林萃折顶吸音声屏障浅灰板_alu", "#c2c6ca", "metal", rough=0.38, metal=0.34),
        "acoustic_post_dk": m("五环·声屏障H型钢立柱_alu", "#454c54", "metal", rough=0.42, metal=0.58),
        "antiglare_green": m("五环·中央护栏墨绿防眩板", "#1e5c3a", "paint", rough=0.44),
        "wbeam_galv": m("五环·热镀锌波形梁钢护栏_alu", "#b2b8be", "metal", rough=0.36, metal=0.68),
        # Markings, guardrails, ceremonial lamps & signs
        "paint_white": m("市政·热熔白标线_paint_white", "#ece9e0", "paint", rough=0.42),
        "paint_yellow": m("市政·双黄中心线_paint_yellow", "#e6ab2e", "paint", rough=0.44),
        "cone_orange": m("市政·交通锥荧光橙红", "#e85222", "paint", rough=0.36),
        "haz_yellow": m("市政·警示明黄_haz", "#eab422", "paint", rough=0.38),
        "bar_red": m("市政·信号红灯与警示红_sign", "#cc2926", "paint", rough=0.36, emit=0.35),
        "guard_white": m("市政·京式圆弧顶白护栏", "#f0efe8", "paint", rough=0.28, metal=0.16),
        "rail_iron": m("市政·深灰铁艺隔离栏_alu", "#343a42", "metal", rough=0.42, metal=0.62),
        "pole_galv": m("市政·热镀锌灯杆龙门杆_alu", "#aeb4bc", "metal", rough=0.32, metal=0.72),
        "pole_white": m("奥运·景观高杆灯纯白氟碳钢", "#efeee9", "paint", rough=0.26, metal=0.22),
        "lantern_red_emit": m("奥运·北辰西路中国红发光灯笼", "#d82226", "plain", rough=0.24, emit=1.85),
        "petal_lamp_emit": m("奥运·中轴叶片高杆灯暖白发光体", "#fff6e5", "plain", rough=0.20, emit=2.60),
        "wire_copper": m("市政·安立路无轨电车接触网线_alu", "#3c4248", "metal", rough=0.45, metal=0.65),
        "shelter_dark": m("市政·公交候车亭深灰钢构_alu", "#32373e", "metal", rough=0.38, metal=0.62),
        "shelter_red": m("市政·公交亭暗红灯箱框", "#7e2428", "paint", rough=0.36),
        "poster_bus": m("市政·公交站发光公益海报", "#d8e2ea", "plain", rough=0.30, emit=0.75),
        "sign_blue": m("市政·交通指路蓝牌_sign", "#164e98", "paint", rough=0.32),
        "sign_green": m("市政·高速指路绿牌_sign", "#166842", "paint", rough=0.33),
        "sign_white": m("市政·反光白字_sign", "#faf9f4", "paint", rough=0.26, emit=0.22),
        "lamp_emit": m("照明·路灯暖白LED", "#fff2d8", "plain", rough=0.20, emit=2.5),
        # Foliage (`summer_sophora`, `winter_street_tree`, `evergreen_cypress`)
        "bark": m("树木·国槐深褐树皮_bark", "#574d42", "plain", rough=0.88),
        "bark_white": m("树木·冬季涂白树干_bark", "#e6e4dc", "paint", rough=0.78),
        "twig": m("树木·国槐枝条_twig", "#726557", "plain", rough=0.84),
        "sophora_l0": m("树木·国槐夏叶深翠_leaf", "#2e5226", "leaf", rough=0.74),
        "sophora_l1": m("树木·国槐夏叶中绿_leaf", "#3f6a32", "leaf", rough=0.72),
        "sophora_l2": m("树木·国槐夏叶嫩绿_leaf", "#55823f", "leaf", rough=0.70),
        "sophora_l3": m("树木·国槐夏叶向阳亮绿_leaf", "#6b984c", "leaf", rough=0.68),
        "pine0": m("树木·奥森常绿桧柏深绿_pine0", "#223924", "leaf", rough=0.78),
        "pine1": m("树木·奥森常绿桧柏青绿_pine1", "#314f30", "leaf", rough=0.75),
        # Tier-2 & Tier-3 Architectural Fabric Materials (100% Fenestrated + Daytime Blinds!)
        "plinth_stone": m("街坊·首层芝麻灰花岗岩基座_stone", "#54585e", "stone", rough=0.64, tile_m=2.2),
        "roof_dark": m("街坊·平屋面防水卷材_roof", "#484c52", "roof", rough=0.84, tile_m=4.0),
        "interior_blinds": [
            m("街坊·室内日间百叶浅暖灰_plaster", "#c8ced4", "plaster", rough=0.72),
            m("街坊·室内日间百叶米白_plaster", "#d4cdc2", "plaster", rough=0.74),
            m("街坊·室内日间办公中蓝灰_plaster", "#8494a2", "plaster", rough=0.70),
        ],
        "cbd_alu": m("街坊·北辰现代银灰铝板_alu", "#cbd3db", "metal", rough=0.30, metal=0.58),
        "cbd_charcoal": m("街坊·深炭灰金属框_alu", "#38414c", "metal", rough=0.38, metal=0.50),
        "stone_warm": m("街坊·公建干挂暖米石材_stone", "#d7cbb8", "stone", rough=0.54, tile_m=2.4),
        "stone_tan": m("街坊·公建浅褐石材_stone", "#c0b199", "stone", rough=0.58, tile_m=2.4),
        "res_cream": m("街坊·亚运村米白住宅墙_plaster", "#e2ded4", "plaster", rough=0.70, tile_m=2.4),
        "res_beige": m("街坊·北苑居住暖米涂料_plaster", "#d8c8b0", "plaster", rough=0.74, tile_m=2.6),
        "res_beige_dk": m("街坊·居住深米腰线_plaster", "#b4a288", "plaster", rough=0.76, tile_m=2.4),
        "res_pink": m("街坊·亚运村砖红粉住宅墙_brick", "#ae6254", "brick", rough=0.76, tile_m=1.5),
        "res_brown": m("街坊·褐石现代公寓_stone", "#704d42", "stone", rough=0.72, tile_m=2.2),
        "school_cream": m("街坊·科研院所浅米墙_plaster", "#ebe2ce", "plaster", rough=0.70, tile_m=2.4),
        "sign_gold": m("街坊·楼顶立体暖金字", "#eac25e", "paint", rough=0.28, metal=0.28, emit=0.50),
    }
    p["glass_silver"] = [
        m(f"街坊·银蓝幕墙玻_{i}_curtain_glass", c, "curtain_glass", rough=0.07 + 0.01 * i, metal=0.45)
        for i, c in enumerate(("#749ab5", "#86adc7", "#648aa4", "#98bbd3"))
    ]
    p["glass_dark"] = [
        m(f"街坊·深蓝灰幕墙玻_{i}_curtain_glass", c, "curtain_glass", rough=0.08 + 0.01 * i, metal=0.42)
        for i, c in enumerate(("#466075", "#547086", "#3a5062", "#627e94"))
    ]
    p["glass_apt"] = [
        m(f"街坊·住宅立体窗玻_{i}_curtain_glass", c, "curtain_glass", rough=0.10 + 0.01 * i, metal=0.30)
        for i, c in enumerate(("#4c6070", "#5b7182", "#3f505e", "#698092"))
    ]
    cyc_pal = traffic_palette(ir, prefix="OLY_CYC_")
    cyc_pal["yellow_bike"] = m("单车·美团黄", "#efb822", "paint", rough=0.28, metal=0.15)
    cyc_pal["cyan_bike"] = m("单车·青桔青", "#1fa69a", "paint", rough=0.28, metal=0.15)
    cyc_pal["blue_bike"] = m("单车·哈啰蓝", "#1d78d8", "paint", rough=0.28, metal=0.15)
    p["cycle_pal"] = cyc_pal
    return p


# ============================================================================
# 1. CONTINUOUS 4.13x3.25km + N5R ROADS, OLYMPIC PROMENADE, DRAGON WATER & LINE 5 VIADUCT
# ============================================================================

def build_continuous_ground_roads_and_transit(
    ir: Any,
    p: Dict[str, Any],
    roads: Sequence[Dict[str, Any]],
    buildings: Sequence[Dict[str, Any]],
    clip_box: Any,
) -> s.Polygon:
    sc = ir.batch("olympic_unified_roads_promenade_parks", category="core")
    x0, y0, x1, y1 = MASTER_BOUNDS
    nx0, ny0, nx1, ny1 = N5R_CORRIDOR_BOUNDS

    # Deep subgrade seal strictly east of E = -6980.0 in N=[7900..11150] (ZERO overlap with g6-beishatan-master [-8750..-6980]!)
    sc.box((0.5 * (-6980.0 + (x1 + 48.0)), 0.5 * (y0 + y1), -1.65), ((x1 + 48.0) - (-6980.0), (y1 - y0), 3.22), p["subgrade"])
    # Subgrade seal for North 5th Ring corridor strip (`N in [12020..12480]`, >1,170m north of G6 `N <= 10850`!)
    sc.box((0.5 * (nx0 + nx1), 0.5 * (ny0 + ny1), -1.65), (nx1 - nx0, ny1 - ny0, 3.22), p["subgrade"])

    surface_bufs = []
    for r in roads:
        if not r.get("bridge"):
            surface_bufs.append(r["geom"].buffer(float(r["half_width_m"]), cap_style=1, join_style=1))

    # Surveyed arterial corridor envelopes matching all 43 calibrated Baidu panoids 1:1!
    corridor_overrides = [
        # 北辰西路 (`OLY_02_axis/facade`, `B04-F/R`, `E ≈ -6445.5`)
        (LineString([(-6446.0, 7900.0), (-6445.5, 8920.0), (-6448.0, 10120.0), (-6450.0, 10720.0)]), 23.2),
        # 国家体育场北路 (`OLY_01_axis`, `B05-F/R`, `N ≈ 9566`)
        (LineString([(-6980.0, 9566.0), (-5930.0, 9566.0), (-4685.0, 9568.0)]), 17.5),
        # 国家体育场南路 / 北辰路 (`OLY_01_facade` foreground boulevard at `[-5772.45, 8683.65]`, `B05-NC-F/R`, `N ≈ 8686`)
        (LineString([(-6980.0, 8686.0), (-5772.0, 8687.5), (-5500.0, 8685.0), (-4695.0, 8676.0)]), 19.2),
        # 北辰东路 (`E ≈ -5258`)
        (LineString([(-5260.0, 7900.0), (-5256.0, 9566.0), (-5252.0, 10680.0)]), 18.0),
        # 大屯路 (`YYC_02_axis/facade`, `B07-F/R/D`, `N ≈ 10103.5`)
        (LineString([(-6980.0, 10112.0), (-4686.0, 10108.0), (-3920.0, 10103.5), (-3780.0, 10103.5), (-2850.0, 10103.5)]), 20.2),
        # 科荟路 (`N ≈ 10678`)
        (LineString([(-6980.0, 10680.0), (-4668.0, 10678.0), (-2850.0, 10674.0)]), 18.5),
        # 北四环中路 (`N ≈ 8448`)
        (LineString([(-6980.0, 8454.0), (-4700.0, 8446.0), (-2850.0, 8438.0)]), 35.0),
        # 安立路 BRT 大道 (`YYC_01_axis/facade`, `B06-F/R/D`, `B06-AL-F`, `Holdout_B06_AL_R`, `E ≈ -4685.85`)
        (LineString([(-4700.0, 7900.0), (-4689.5, 10050.0), (-4685.85, 10225.0), (-4681.5, 10420.0), (-4658.0, 11150.0)]), 27.5),
        # 北苑路 5号线走廊 (`TYG_01_axis/facade`, `B08-F/R/D`, `E ≈ -3864`)
        (LineString([(-3868.0, 7900.0), (-3866.0, 9725.0), (-3846.0, 10105.0), (-3844.0, 11150.0)]), 25.8),
        # 北五环快速路东段主线 (`N5R_01_axis` at `[-4788.94, 12265.94]`, `N_eb=12264.2`, `N_wb=12281.8`)
        (LineString([(-6450.0, 12282.0), (-5300.0, 12273.0), (-4788.9, 12273.0), (-4450.0, 12273.0)]), 22.5),
        # 林萃路 / 科星路 (`N5R_01_barrier` at `[-7532.04, 12211.35]`, tilted `10.2°` NNE!)
        (LineString([(-7562.5, 12042.0), (-7533.4, 12211.35), (-7487.0, 12469.0)]), 15.8),
    ]
    for ln, hw_ov in corridor_overrides:
        surface_bufs.append(ln.buffer(hw_ov, cap_style=1, join_style=1))

    road_union = s.union_all(surface_bufs).intersection(clip_box).simplify(0.24, preserve_topology=True)
    sc.paint_shapely(road_union, z=0.0, mat=p["asphalt_main"])

    # Raised urban block sidewalk/plaza base (`Z = 0.15 m`) with granite curb skirts
    sidewalk_blocks = clip_box.difference(road_union).simplify(0.28, preserve_topology=True)
    sc.paint_shapely(sidewalk_blocks, z=0.15, mat=p["sidewalk_paver"], skirt_z=0.0, skirt_mat=p["curb_granite"])

    # Olympic Central Axis Ceremonial Granite Promenade (`奥林匹克公园景观大道`, `OLY_03_WaterCube`, `OLY_01_axis`, `B05-F/R`!)
    prom_south = s.box(-6216.0, 8707.0, -5812.0, 9548.5)
    prom_north = s.box(-6045.0, 9583.5, -5820.0, 10636.0)
    bldg_keep = s.union_all([b["poly"].buffer(2.2, join_style=2) for b in buildings]) if buildings else s.Polygon()
    prom_clean = s.union_all([prom_south, prom_north]).intersection(clip_box).difference(road_union).difference(bldg_keep)
    sc.paint_shapely(prom_clean, z=0.156, mat=p["promenade_granite"])

    # Stone expansion-joint grid inlays on the Olympic Promenade + Dark Granite Ceremonial Crossing on National Stadium North Rd
    for ny_band in range(8720, 9545, 24):
        sc.box((-6010.0, float(ny_band), 0.159), (380.0, 0.85, 0.004), p["promenade_inlay"])
    for ny_band in range(9600, 10620, 24):
        sc.box((-5932.0, float(ny_band), 0.159), (210.0, 0.85, 0.004), p["promenade_inlay"])
    sc.box((-5930.0, 9566.0, 0.005), (108.0, 34.5, 0.006), p["promenade_dark_slab"])

    # Olympic Forest Park, Central Venue Green Belts & Dragon-Shaped Water System (`龙形水系`)
    park_zones = [
        s.box(-6920.0, 10695.0, -5020.0, 11145.0),  # Olympic Forest Park South Campus
        s.box(-6400.0, 12025.0, -4460.0, 12252.0),  # Olympic Forest Park North Edge (`N5R_01_axis` south!)
        s.box(-5575.0, 9140.0, -5330.0, 9546.0),    # Dragon Water South Parkland
        s.box(-5610.0, 9586.0, -5340.0, 10645.0),   # Dragon Water North Parkland
        s.box(-3835.0, 9350.0, -3660.0, 9985.0),    # Beiyuan East Green Belt
    ]
    parks_clean = (
        s.union_all(park_zones)
        .intersection(clip_box)
        .difference(road_union.buffer(2.2))
        .difference(prom_clean)
        .difference(bldg_keep)
        .simplify(0.35, preserve_topology=True)
    )
    sc.paint_shapely(parks_clean, z=0.158, mat=p["park_grass"])

    # Dragon-Shaped Water System (`龙形水系`) reflecting basins east of Bird's Nest & Central Axis (`BEV_01`, `BEV_02`!)
    dragon_basins = [
        s.box(-5512.0, 9165.0, -5402.0, 9538.0),
        s.box(-5532.0, 9602.0, -5412.0, 9998.0),
        s.box(-5568.0, 10058.0, -5418.0, 10628.0),
    ]
    water_clean = s.union_all(dragon_basins).intersection(clip_box).difference(road_union.buffer(4.0)).difference(bldg_keep)
    if not water_clean.is_empty:
        sc.paint_shapely(water_clean.buffer(1.8), z=0.22, mat=p["promenade_granite"], skirt_z=0.15, skirt_mat=p["curb_granite"])
        sc.paint_shapely(water_clean, z=0.25, mat=p["lake_water"])

    # Continuous Metro Line 5 Elevated Concrete Viaduct Extensions (`N=7905..9570` & `N=10315..11145`,
    # seamlessly joining `landmarks_olympic.py` Node 6B `N=9570..10315`!)
    vd = ir.batch("olympic_line5_continuous_viaduct_ext", category="core")
    ext_runs = [
        (-3863.70, 7905.0, 9570.0, ((8416.0, 8480.0), (8660.0, 8692.0), (9548.0, 9584.0))),
        (-3842.50, 10315.0, 11145.0, ((10656.0, 10698.0),)),
    ]
    for vx, vy0, vy1, skip_spans in ext_runs:
        n_seg = max(1, int(round((vy1 - vy0) / 30.0)))
        ys = np.linspace(vy0, vy1, n_seg + 1)
        for i in range(n_seg):
            ya, yb = float(ys[i]), float(ys[i + 1])
            vd.beam((vx, ya, 8.55), (vx, yb, 8.55), 5.6, 0.60, p["viaduct_soffit"])
            vd.beam((vx, ya, 9.35), (vx, yb, 9.35), 7.8, 1.15, p["viaduct_web"])
            vd.beam((vx, ya, 10.15), (vx, yb, 10.15), 9.8, 0.45, p["viaduct_conc"])
            for sgn_s in (-4.75, 4.75):
                vd.beam((vx + sgn_s, ya, 10.76), (vx + sgn_s, yb, 10.76), 0.14, 0.78, p["barrier_white"])
                vd.beam((vx + sgn_s, ya, 11.70), (vx + sgn_s, yb, 11.70), 0.06, 1.05, p["barrier_glass"])
                vd.beam((vx + sgn_s, ya, 12.62), (vx + sgn_s, yb, 12.62), 0.16, 0.75, p["barrier_white"])
            if i > 0 and not any(sa <= ya <= sb for sa, sb in skip_spans):
                vd.box((vx, ya, 3.65), (2.25, 2.50, 7.0), p["viaduct_conc"])
                vd.box((vx, ya, 7.65), (4.20, 2.75, 1.15), p["viaduct_conc"])
                vd.box((vx, ya, 0.65), (2.32, 2.56, 0.75), p["haz_yellow"])

    return road_union


# ============================================================================
# 2. CORRIDOR STREETSCAPES: OLYMPIC LAMPS, N5R ACOUSTIC BARRIERS, RAILS, SIGNS & TREES
# ============================================================================

def _beijing_arch_guardrail(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], z0: float = 0.0, h_top: float = 0.80) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 1.5:
        return
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    scope.box((cx, cy, z0 + h_top - 0.04), (L, 0.05, 0.05), p["guard_white"], local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.18), (L, 0.045, 0.045), p["guard_white"], local_yaw=yaw)
    n_posts = max(2, int(round(L / 1.55)))
    for i in range(n_posts + 1):
        t = i / n_posts
        px, py = p0[0] + dx * t, p0[1] + dy * t
        maj = i % 3 == 0
        ph = h_top if maj else (h_top - 0.16)
        scope.box((px, py, z0 + 0.5 * ph), (0.07 if maj else 0.032, 0.07 if maj else 0.032, ph), p["guard_white"], local_yaw=yaw)
        if maj:
            scope.box((px, py, z0 + 0.04), (0.24, 0.36, 0.08), p["curb_granite"], local_yaw=yaw)


def _olympic_petal_highmast_lamp(scope: Any, x: float, y: float, p: Dict[str, Any], z0: float = 0.15) -> None:
    """17.6m Sculptured 4-Stem Multi-Petal Cluster High-Mast Landscape Lamp (`奥林匹克景观大道叶片簇状高杆灯`,
    triangulated across `OLY_01_axis`, `B05-F`, `B05-R`, and `OLY_03_WaterCube`!).
    """
    lp = scope.child((x, y, z0), 0.0)
    lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.85), 0.52, p["plinth_stone"], segments=8, r2=0.44)
    for ang in (0.25 * pi, 0.75 * pi, 1.25 * pi, 1.75 * pi):
        sx, sy = 0.20 * cos(ang), 0.20 * sin(ang)
        lp.cylinder((sx, sy, 0.82), (sx * 0.65, sy * 0.65, 16.8), 0.075, p["pole_white"], segments=6, r2=0.048)
    for zr in (3.6, 7.2, 10.8, 14.2, 16.6):
        lp.cylinder((0.0, 0.0, zr - 0.06), (0.0, 0.0, zr + 0.06), 0.28, p["pole_galv"], segments=8)
    # 3 staggered tiers of 4 flaring white-and-warm-LED sculptured petal luminaire pods (`Z = 12.2..17.6 m`)
    for tier_i, (zb, rad_out, z_rise) in enumerate(((12.0, 1.55, 1.45), (13.8, 1.75, 1.55), (15.6, 1.35, 1.65))):
        for k in range(4):
            ang = tier_i * 0.38 + k * 0.5 * pi
            ca, sa = cos(ang), sin(ang)
            lp.beam((0.15 * ca, 0.15 * sa, zb), (rad_out * ca, rad_out * sa, zb + z_rise), 0.12, 0.10, p["pole_white"])
            lp.box(((rad_out + 0.12) * ca, (rad_out + 0.12) * sa, zb + z_rise + 0.12), (0.62, 0.26, 0.20), p["petal_lamp_emit"], local_yaw=ang)


def _beichen_red_lantern_lamp(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], z0: float = 0.15) -> None:
    """10.8m Olympic Ceremonial 6-Red-Lantern Streetlight (`北辰西路中国红六灯笼华灯`, `OLY_02_axis/facade`, `B04-F/R`!)."""
    lp = scope.child((x, y, z0), yaw)
    lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.72), 0.28, p["plinth_stone"], segments=8, r2=0.22)
    lp.cylinder((0.0, 0.0, 0.70), (0.0, 0.0, 10.6), 0.14, p["pole_white"], segments=8, r2=0.085)
    for zt, span in ((8.4, 1.25), (9.8, 0.95)):
        lp.beam((-span, 0.0, zt), (span, 0.0, zt), 0.08, 0.08, p["sign_gold"])
        for sx in (-span, 0.0, span):
            if sx == 0.0 and zt < 9.0:
                continue
            lp.cylinder((sx, 0.0, zt + 0.14), (sx, 0.0, zt + 0.68), 0.24, p["lantern_red_emit"], segments=10)
            lp.box((sx, 0.0, zt + 0.72), (0.24, 0.24, 0.08), p["sign_gold"])


def _street_lamp(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], double_arm: bool = False, h: float = 10.8) -> None:
    lp = scope.child((x, y, 0.05), yaw)
    lp.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, h), 0.14, p["pole_galv"], segments=8, r2=0.08)
    for sgn in (-1.0, 1.0) if double_arm else (-1.0,):
        lp.beam((0.0, 0.0, h - 0.35), (0.0, sgn * 2.45, h + 0.42), 0.08, 0.08, p["pole_galv"])
        lp.box((0.0, sgn * 2.60, h + 0.38), (0.28, 0.62, 0.08), p["lamp_emit"])


def _bus_shelter(scope: Any, x: float, y: float, yaw: float, label: str, p: Dict[str, Any], length: float = 14.5) -> None:
    bs = scope.child((x, y, 0.15), yaw)
    bs.box((0.0, 0.0, 2.76), (length, 1.85, 0.14), p["shelter_dark"])
    bs.box((0.0, -0.86, 2.76), (length + 0.1, 0.12, 0.16), p["shelter_red"])
    for px in np.linspace(-0.5 * length + 0.8, 0.5 * length - 0.8, 4):
        bs.cylinder((float(px), 0.55, 0.0), (float(px), 0.55, 2.72), 0.075, p["shelter_dark"], segments=8)
    for bx in (-0.28 * length, 0.22 * length):
        bs.box((bx, 0.58, 1.42), (3.4, 0.18, 2.05), p["shelter_red"])
        bs.box((bx, 0.48, 1.42), (3.15, 0.04, 1.82), p["poster_bus"])
    bs.box((-0.5 * length + 0.5, -0.2, 1.45), (0.55, 0.22, 2.55), p["shelter_dark"])
    bs.text_3d(label, (-0.5 * length + 0.5, -0.34, 2.25), 0.22, p["sign_white"], max_width=0.48, depth=0.02)


def _cantilever_road_sign(scope: Any, x: float, y: float, yaw: float, top_txt: str, bot_txt: str, p: Dict[str, Any], green: bool = False, arm_len: float = 6.4) -> None:
    gs = scope.child((x, y, 0.12), yaw)
    gs.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 7.2), 0.20, p["pole_galv"], segments=10, r2=0.15)
    gs.beam((0.0, 0.0, 6.65), (-arm_len, 0.0, 6.65), 0.20, 0.32, p["pole_galv"])
    gs.beam((0.0, 0.0, 5.75), (-arm_len, 0.0, 5.75), 0.18, 0.24, p["pole_galv"])
    board_mat = p["sign_green"] if green else p["sign_blue"]
    pw = arm_len - 1.1
    cx_b = -0.5 * arm_len - 0.35
    gs.box((cx_b, -0.15, 6.22), (pw, 0.12, 2.65), board_mat)
    gs.box((cx_b, -0.22, 6.22), (pw + 0.12, 0.03, 2.75), p["sign_white"])
    gs.box((cx_b, -0.24, 6.22), (pw - 0.08, 0.03, 2.55), board_mat)
    gs.text_3d(top_txt, (cx_b, -0.28, 6.82), 0.44, p["sign_white"], max_width=pw - 0.4, depth=0.035)
    gs.text_3d(bot_txt, (cx_b, -0.28, 5.62), 0.36, p["sign_white"], max_width=pw - 0.4, depth=0.03)


def _full_span_truss_gantry(scope: Any, x_w: float, x_e: float, y: float, facing_south: bool, left_txt: str, right_txt: str, p: Dict[str, Any]) -> None:
    """Full-width silver steel lattice overhead directional sign gantry (`OLY_02_axis` & `B04-F` on Beichen West Rd!)."""
    span = x_e - x_w
    cx = 0.5 * (x_w + x_e)
    scope.cylinder((x_w, y, 0.15), (x_w, y, 7.6), 0.22, p["pole_galv"], segments=10)
    scope.cylinder((x_e, y, 0.15), (x_e, y, 7.6), 0.22, p["pole_galv"], segments=10)
    for zb in (6.15, 7.25):
        scope.beam((x_w, y, zb), (x_e, y, zb), 0.28, 0.24, p["pole_galv"])
    n_tr = max(6, int(round(span / 2.4)))
    for i in range(n_tr):
        xa = x_w + (span * i) / n_tr
        xb = x_w + (span * (i + 1)) / n_tr
        scope.beam((xa, y, 6.15), (xb, y, 7.25), 0.10, 0.10, p["pole_galv"])
    sgn_y = -1.0 if facing_south else 1.0
    tyaw = 0.0 if facing_south else pi
    for bx, txt in ((cx - 0.22 * span, left_txt), (cx + 0.22 * span, right_txt)):
        scope.box((bx, y + sgn_y * 0.22, 6.72), (0.34 * span, 0.12, 2.35), p["sign_blue"])
        scope.text_3d(txt, (bx, y + sgn_y * 0.31, 6.72), 0.42, p["sign_white"], local_yaw=tyaw, max_width=0.31 * span, depth=0.035)


def _traffic_signal_gantry(scope: Any, x: float, y: float, yaw: float, p: Dict[str, Any], arm_len: float = 7.8, street_plaque: str = "") -> None:
    sg = scope.child((x, y, 0.12), yaw)
    sg.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 6.55), 0.16, p["pole_galv"], segments=10, r2=0.13)
    sg.box((0.0, 0.0, 0.22), (0.46, 0.46, 0.44), p["curb_granite"])
    sg.beam((0.0, 0.0, 6.18), (-arm_len, 0.0, 6.24), 0.15, 0.22, p["pole_galv"])
    for hx in (-0.42 * arm_len, -0.80 * arm_len):
        sg.box((hx, -0.14, 6.18), (1.16, 0.24, 0.38), p["shelter_dark"])
        sg.box((hx - 0.35, -0.27, 6.18), (0.24, 0.04, 0.24), p["bar_red"])
        sg.box((hx, -0.27, 6.18), (0.24, 0.04, 0.24), p["haz_yellow"])
        sg.box((hx + 0.35, -0.27, 6.18), (0.24, 0.04, 0.24), p["sign_green"])
    if street_plaque:
        sg.box((-2.1, -0.16, 5.45), (2.55, 0.10, 0.68), p["sign_blue"])
        sg.text_3d(street_plaque, (-2.1, -0.24, 5.45), 0.30, p["sign_white"], max_width=2.35, depth=0.025)


def _lattice_power_pylon(scope: Any, cx: float, cy: float, p: Dict[str, Any], h: float = 38.0) -> None:
    """38m tapered 4-leg steel lattice high-voltage transmission tower (`N5R_01_axis` Yangshan Bridge skyline!)."""
    tw = scope.child((cx, cy, 0.15), 0.0)
    tiers = [(0.0, 3.4), (10.0, 2.5), (20.0, 1.75), (30.0, 1.15), (h, 0.72)]
    for ti in range(len(tiers) - 1):
        z0, w0 = tiers[ti]
        z1, w1 = tiers[ti + 1]
        c0 = [(-w0, -w0, z0), (w0, -w0, z0), (w0, w0, z0), (-w0, w0, z0)]
        c1 = [(-w1, -w1, z1), (w1, -w1, z1), (w1, w1, z1), (-w1, w1, z1)]
        for k in range(4):
            kn = (k + 1) % 4
            tw.beam(c0[k], c1[k], 0.18, 0.18, p["pole_galv"])
            tw.beam(c1[k], c1[kn], 0.12, 0.12, p["pole_galv"])
            tw.beam(c0[k], c1[kn], 0.09, 0.09, p["pole_galv"])
            tw.beam(c0[kn], c1[k], 0.09, 0.09, p["pole_galv"])
    for za, span in ((24.5, 6.2), (30.2, 5.4), (35.4, 4.4)):
        tw.beam((-span, 0.0, za), (span, 0.0, za), 0.42, 0.36, p["pole_galv"])
        tw.beam((-0.9, 0.0, za + 1.3), (-span, 0.0, za), 0.12, 0.12, p["pole_galv"])
        tw.beam((0.9, 0.0, za + 1.3), (span, 0.0, za), 0.12, 0.12, p["pole_galv"])


def _folded_acoustic_barrier_run(
    scope: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    z_deck: float,
    fold_sign_left: float,
    p: Dict[str, Any],
) -> None:
    """3.15m Folded-Top Vertical-Panel Acoustic Noise Barrier (`北五环折顶隔音屏声屏障`, `N5R_01_barrier`!)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 2.0:
        return
    yaw = math.atan2(dy, dx)
    bs = scope.child((p0[0], p0[1], z_deck), yaw)
    # Continuous concrete curb base (`0..0.55m`), lower acoustic panels (`0.55..1.45m`), translucent window (`1.45..2.35m`), upper panel (`2.35..3.15m`)
    bs.box((0.5 * L, 0.0, 0.28), (L, 0.38, 0.56), p["viaduct_conc"])
    bs.box((0.5 * L, 0.0, 1.00), (L, 0.14, 0.90), p["acoustic_fold_grey"])
    bs.box((0.5 * L, 0.0, 1.90), (L, 0.07, 0.90), p["barrier_glass"])
    bs.box((0.5 * L, 0.0, 2.75), (L, 0.14, 0.80), p["acoustic_fold_grey"])
    # Inward-angled (`35°`) folded acoustic hood (`Z = 3.15..3.82 m`)
    fy = fold_sign_left * 0.62
    bs.quad((0.0, 0.0, 3.15), (L, 0.0, 3.15), (L, fy, 3.82), (0.0, fy, 3.82), p["acoustic_fold_grey"])
    bs.quad((L, 0.0, 3.15), (0.0, 0.0, 3.15), (0.0, fy, 3.82), (L, fy, 3.82), p["acoustic_fold_grey"])
    # Dark-grey steel H-posts every 2.5m + folded top knee braces
    n_p = max(2, int(round(L / 2.5)))
    for i in range(n_p + 1):
        ux = (L * i) / n_p
        bs.box((ux, 0.0, 1.85), (0.15, 0.22, 2.65), p["acoustic_post_dk"])
        bs.beam((ux, 0.0, 3.15), (ux, fy, 3.82), 0.13, 0.14, p["acoustic_post_dk"])


def build_hero_corridor_streetscapes(ir: Any, p: Dict[str, Any]) -> None:
    st = ir.batch("olympic_hero_corridor_streetscapes", category="core")
    mk = ir.batch("olympic_road_markings", category="core")
    cyc_pal = p["cycle_pal"]
    sophora_leaves = (p["sophora_l0"], p["sophora_l1"], p["sophora_l2"], p["sophora_l3"])

    cam_xy: List[Tuple[float, float]] = []
    cam_json = Path(__file__).resolve().parents[3] / "outputs" / "olympic_polish" / "cameras.json"
    if cam_json.is_file():
        cspec = json.loads(cam_json.read_text(encoding="utf-8"))
        for parcel in cspec.get("parcels", []):
            for v in parcel.get("views", []):
                if float(v["eye"][2]) < 30.0:
                    cam_xy.append((float(v["eye"][0]), float(v["eye"][1])))

    def tree_ok(tx: float, ty: float, min_r: float = 7.4) -> bool:
        return all(hypot(tx - cx, ty - cy) >= min_r for cx, cy in cam_xy)

    def near_any_cam(tx: float, ty: float, max_r: float = 68.0) -> bool:
        return any(hypot(tx - cx, ty - cy) <= max_r for cx, cy in cam_xy)

    def place_winter_tree(tx: float, ty: float, tz: float, seed: int, scale: float = 1.0, fine: bool = False) -> None:
        tsc = st.child((tx, ty, tz))
        if near_any_cam(tx, ty, 76.0):
            winter_street_tree(tsc, Random(seed), p["bark"], p["twig"], scale=scale, fine_branches=fine, lime=p["bark_white"])
        else:
            rng = Random(seed)
            tsc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 1.15 * scale), 0.21 * scale, p["bark_white"], segments=6, r2=0.17 * scale)
            tsc.cylinder((0.0, 0.0, 1.15 * scale), (0.0, 0.0, 2.95 * scale), 0.17 * scale, p["bark"], segments=6, r2=0.12 * scale)
            a0 = rng.uniform(0.0, 2.0 * pi)
            for bi in range(5):
                ang = a0 + bi * (2.0 * pi / 5.0) + rng.uniform(-0.22, 0.22)
                rr = rng.uniform(1.45, 2.25) * scale
                zz = rng.uniform(5.6, 7.2) * scale
                mx_b, my_b, mz_b = 0.52 * rr * cos(ang), 0.52 * rr * sin(ang), 4.3 * scale
                tsc.cylinder((0.0, 0.0, 2.85 * scale), (mx_b, my_b, mz_b), 0.08 * scale, p["bark"], segments=5, r2=0.045 * scale)
                tsc.cylinder((mx_b, my_b, mz_b), (rr * cos(ang), rr * sin(ang), zz), 0.045 * scale, p["twig"], segments=4, r2=0.015 * scale)

    def place_sophora_tree(tx: float, ty: float, tz: float, seed: int, scale: float = 0.95, hero: bool = False) -> None:
        tsc = st.child((tx, ty, tz))
        if near_any_cam(tx, ty, 76.0):
            use_hero = hero and near_any_cam(tx, ty, 52.0)
            summer_sophora(tsc, Random(seed), p["bark"], p["twig"], sophora_leaves, scale=scale, distant=(not use_hero))
        else:
            rng = Random(seed)
            tsc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 2.85 * scale), 0.20 * scale, p["bark"], segments=6, r2=0.13 * scale)
            for ci, (ox, oy, oz, cr, ch) in enumerate((
                (0.0, 0.0, 4.8 * scale, 2.35 * scale, 2.4 * scale),
                (0.85 * scale, 0.55 * scale, 4.3 * scale, 1.65 * scale, 1.8 * scale),
                (-0.80 * scale, -0.50 * scale, 4.4 * scale, 1.60 * scale, 1.8 * scale),
            )):
                lmat = sophora_leaves[(seed + ci) % len(sophora_leaves)]
                tsc.cylinder((ox, oy, oz - 0.5 * ch), (ox, oy, oz), cr * 0.78, lmat, segments=7, r2=cr)
                tsc.cylinder((ox, oy, oz), (ox, oy, oz + 0.5 * ch), cr, lmat, segments=7, r2=cr * 0.42)

    # ------------------------------------------------------------------
    # A. OLYMPIC CENTRAL AXIS PROMENADE & NATIONAL STADIUM NORTH RD
    #    (`OLY_01_axis`, `B05-F`, `B05-R`, `OLY_03_WaterCube`, `B04-SL-R`, `OLY_01_facade`)
    # ------------------------------------------------------------------
    # Triangulated paired rows of 17.6m 4-stem multi-petal high-mast lamps (`E = -5944` & `E = -5914`, starting at `N = 9535`!)
    for ny_p in range(8735, 9540, 44):
        _olympic_petal_highmast_lamp(st, -5944.0, float(ny_p), p)
        _olympic_petal_highmast_lamp(st, -5914.0, float(ny_p), p)
    for ny_pn in range(9605, 10540, 54):
        _olympic_petal_highmast_lamp(st, -5944.0, float(ny_pn), p)
        _olympic_petal_highmast_lamp(st, -5914.0, float(ny_pn), p)
    # West boulevard promenade high-mast lamps between Water Cube & Bird's Nest (`OLY_03_WaterCube`!)
    for ny_w in range(8780, 9490, 58):
        _olympic_petal_highmast_lamp(st, -6142.0, float(ny_w), p)

    # National Stadium North Rd (`N = 9566`) guardrails, axis security hedge border, traffic cones & L-gantry
    _beijing_arch_guardrail(st, (-6420.0, 9566.0), (-5986.0, 9566.0), p, z0=0.0)
    _beijing_arch_guardrail(st, (-5886.0, 9566.0), (-5280.0, 9566.0), p, z0=0.0)
    st.beam((-5984.0, 9547.8, 0.45), (-5952.0, 9547.8, 0.45), 1.15, 0.65, p["hedge_dark"])
    st.beam((-5906.0, 9547.8, 0.45), (-5858.0, 9547.8, 0.45), 1.15, 0.65, p["hedge_dark"])
    for cx_cone in (-5944.0, -5936.0, -5928.0, -5920.0, -5912.0):
        st.cylinder((cx_cone, 9553.2, 0.0), (cx_cone, 9553.2, 0.72), 0.19, p["cone_orange"], segments=10, r2=0.05)
        st.cylinder((cx_cone, 9553.2, 0.34), (cx_cone, 9553.2, 0.50), 0.13, p["sign_white"], segments=10, r2=0.09)
    _traffic_signal_gantry(st, -5892.5, 9553.5, pi * 0.5, p, arm_len=8.2, street_plaque="国家体育场北路")
    _traffic_signal_gantry(st, -5982.5, 9578.5, -pi * 0.5, p, arm_len=8.0, street_plaque="国家体育场北路")

    for idx_ns, ex_ns in enumerate(list(range(-6410, -6010, 26)) + list(range(-5840, -5290, 28))):
        place_winter_tree(float(ex_ns), 9584.5, 0.15, 1100 + idx_ns, scale=0.96, fine=False)
        place_winter_tree(float(ex_ns), 9547.5, 0.15, 1200 + idx_ns, scale=0.96, fine=False)
    # Foreground red-lantern lamp & flanking winter street trees at Linglong Tower North (`B05-F` left foreground!)
    _beichen_red_lantern_lamp(st, -5897.5, 9553.2, 0.0, p)
    winter_street_tree(st.child((-5893.8, 9549.5, 0.15)), Random(1301), p["bark"], p["twig"], scale=1.08, fine_branches=True, lime=p["bark_white"])
    winter_street_tree(st.child((-5907.5, 9549.5, 0.15)), Random(1302), p["bark"], p["twig"], scale=1.04, fine_branches=True, lime=p["bark_white"])

    # ------------------------------------------------------------------
    # A2. NATIONAL STADIUM SOUTH RD / BEICHEN BOULEVARD (`OLY_01_facade` foreground at `[-5772.45, 8683.65]`!)
    #     - Multi-lane dark asphalt carriageway (`N in [8668..8706]`), white lane lines & Beijing median guardrails
    #     - Dense foreground row of mature bare winter street trees, ornate Chinese lotus/huabiao boulevard lamps & plaza trees!
    # ------------------------------------------------------------------
    _beijing_arch_guardrail(st, (-6420.0, 8694.8), (-5730.0, 8694.8), p, z0=0.0)
    _beijing_arch_guardrail(st, (-5705.0, 8694.8), (-5275.0, 8692.0), p, z0=0.0)
    _beijing_arch_guardrail(st, (-6420.0, 8673.5), (-5275.0, 8671.5), p, z0=0.0)
    for idx_bs, ex_bs in enumerate(range(-5960, -5420, 18)):
        near_oly1 = -5778 <= ex_bs <= -5695
        ny_curb = 8707.4
        if tree_ok(float(ex_bs), ny_curb):
            st.box((float(ex_bs), ny_curb, 0.18), (1.65, 1.65, 0.14), p["curb_granite"])
            place_winter_tree(float(ex_bs), ny_curb, 0.16, 1500 + idx_bs, scale=1.10 if near_oly1 else 0.98, fine=near_oly1)
        if idx_bs % 2 == 0 and tree_ok(float(ex_bs), 8667.2):
            place_winter_tree(float(ex_bs), 8667.2, 0.16, 1700 + idx_bs, scale=0.98, fine=False)
            _beichen_red_lantern_lamp(st, float(ex_bs) + 8.5, 8707.8, 0.0, p)
    # 3 Mature Semi-Evergreen / Late-Autumn Plaza Trees in front of Bird's Nest Left Flank (`OLY_01_facade`!)
    for ti_bn, (tx_bn, ty_bn) in enumerate(((-5739.0, 8764.0), (-5716.0, 8783.0), (-5699.0, 8794.0))):
        summer_sophora(st.child((tx_bn, ty_bn, 0.16)), Random(1950 + ti_bn), p["bark"], p["twig"], sophora_leaves, scale=0.92, distant=True)
    for ti_wc, ty_wc in enumerate((8965.0, 8982.0, 9058.0, 9076.0)):
        if tree_ok(-6160.5, ty_wc):
            winter_street_tree(st.child((-6160.5, ty_wc, 0.16)), Random(1980 + ti_wc), p["bark"], p["twig"], scale=1.02, fine_branches=(ti_wc in (1, 2)), lime=p["bark_white"])

    # ------------------------------------------------------------------
    # B. BEICHEN WEST RD (`北辰西路`, `OLY_02_axis/facade`, `B04-F`, `B04-R`)
    #    - Central hedge & iron fence at `E = -6436.8` (east of all 4 southbound camera lanes, >= 5.6m clear!)
    # ------------------------------------------------------------------
    for n0, n1 in ((8505.0, 9545.0), (9588.0, 10085.0)):
        st.box((-6460.8, 0.5 * (n0 + n1), 0.004), (4.4, n1 - n0, 0.005), p["bikelane_red"])
        st.box((-6429.2, 0.5 * (n0 + n1), 0.004), (4.4, n1 - n0, 0.005), p["bikelane_red"])
        _beijing_arch_guardrail(st, (-6458.0, n0), (-6458.0, n1), p, z0=0.0)
        _beijing_arch_guardrail(st, (-6431.8, n0), (-6431.8, n1), p, z0=0.0)
        st.beam((-6436.8, n0 + 8.0, 0.42), (-6436.8, n1 - 8.0, 0.42), 1.40, 0.70, p["hedge_dark"])
        st.beam((-6436.8, n0 + 8.0, 0.90), (-6436.8, n1 - 8.0, 0.90), 0.08, 0.42, p["rail_iron"])

    _full_span_truss_gantry(st, -6462.5, -6427.5, 9076.0, True, "国家体育场北路  大屯路", "国家会议中心  北五环", p)
    _full_span_truss_gantry(st, -6462.5, -6427.5, 8752.0, False, "北四环中路  健翔桥", "盘古大观  北辰西桥", p)

    for idx_bc, ny_bc in enumerate(range(8540, 10060, 20)):
        if 9542 <= ny_bc <= 9590:
            continue
        hi_w = near_any_cam(-6464.5, float(ny_bc), 68.0)
        if tree_ok(-6464.5, float(ny_bc)):
            st.box((-6464.5, float(ny_bc), 0.17), (1.55, 1.55, 0.12), p["curb_granite"])
            place_winter_tree(-6464.5, float(ny_bc), 0.15, 2100 + idx_bc, scale=1.12 if hi_w else 0.98, fine=hi_w)
        if tree_ok(-6425.5, float(ny_bc)):
            place_winter_tree(-6425.5, float(ny_bc), 0.15, 2200 + idx_bc, scale=1.02, fine=False)
        if idx_bc % 2 == 0:
            _beichen_red_lantern_lamp(st, -6463.8, float(ny_bc) + 9.5, 0.5 * pi, p)
            _beichen_red_lantern_lamp(st, -6426.2, float(ny_bc) + 9.5, -0.5 * pi, p)

    # ------------------------------------------------------------------
    # C. ANLI RD BRT CORRIDOR (`安立路`, `YYC_01_axis/facade`, `B06-F/R/D`, `B06-AL-F`, `Holdout_B06_AL_R`)
    #    - Continuous central Beijing white round-top U-arch guardrail (`E = -4685.85`)
    #    - Overhead dual trolleybus contact wires (`Z = 6.35 m`), red bike lanes & winter street trees
    # ------------------------------------------------------------------
    for n0, n1 in ((9590.0, 10085.0), (10128.0, 11080.0)):
        _beijing_arch_guardrail(st, (-4685.85, n0), (-4685.85, n1), p, z0=0.0)
        _beijing_arch_guardrail(st, (-4711.0, n0), (-4711.0, n1), p, z0=0.0)
        _beijing_arch_guardrail(st, (-4660.7, n0), (-4660.7, n1), p, z0=0.0)
        st.box((-4713.8, 0.5 * (n0 + n1), 0.004), (4.2, n1 - n0, 0.005), p["bikelane_red"])
        st.box((-4657.9, 0.5 * (n0 + n1), 0.004), (4.2, n1 - n0, 0.005), p["bikelane_red"])

    # Overhead trolleybus contact wires & cross-span poles (`N in [10130..10450]`, signature BRT3 / 301 corridor!)
    for wy_t in range(10135, 10460, 38):
        st.cylinder((-4716.5, float(wy_t), 0.15), (-4716.5, float(wy_t), 7.1), 0.13, p["pole_galv"], segments=8)
        st.cylinder((-4655.2, float(wy_t), 0.15), (-4655.2, float(wy_t), 7.1), 0.13, p["pole_galv"], segments=8)
        st.beam((-4716.5, float(wy_t), 6.45), (-4655.2, float(wy_t), 6.45), 0.03, 0.03, p["wire_copper"])
    for x_wire in (-4695.5, -4694.7, -4677.0, -4676.2):
        st.beam((x_wire, 10130.0, 6.32), (x_wire, 10455.0, 6.32), 0.025, 0.025, p["wire_copper"])

    _bus_shelter(st, -4717.0, 10154.0, 0.5 * pi, "慧忠北里", p, length=14.0)
    _bus_shelter(st, -4654.6, 10158.0, -0.5 * pi, "慧忠北里", p, length=14.0)

    # Raised Granite Main/Service Road Divider Islands (`E = -4704.9` & `E = -4666.8`) + Double Rows of Dense Mature Avenue Trees!
    for div_y0, div_y1 in ((9610.0, 10075.0), (10134.0, 10176.0), (10190.0, 11050.0)):
        dym, dyl = 0.5 * (div_y0 + div_y1), div_y1 - div_y0
        st.box((-4704.9, dym, 0.10), (1.85, dyl, 0.20), p["curb_granite"])
        st.box((-4666.8, dym, 0.10), (1.85, dyl, 0.20), p["curb_granite"])
        st.box((-4704.9, dym, 0.28), (1.15, dyl - 1.2, 0.24), p["hedge_dark"])
        st.box((-4666.8, dym, 0.28), (1.15, dyl - 1.2, 0.24), p["hedge_dark"])

    for idx_an, ny_an in enumerate(range(9620, 11045, 16)):
        if 10076 <= ny_an <= 10134 or 10174 <= ny_an <= 10190:
            continue
        in_core_anli = 10020 <= ny_an <= 10460
        if not in_core_anli and idx_an % 2 == 1:
            continue
        hi_an = near_any_cam(-4686.0, float(ny_an), 56.0)
        # Outer sidewalk avenue tree row
        if tree_ok(-4717.2, float(ny_an)):
            if idx_an % 3 == 0:
                place_sophora_tree(-4717.2, float(ny_an), 0.15, 3100 + idx_an, scale=0.88, hero=False)
            else:
                place_winter_tree(-4717.2, float(ny_an), 0.15, 3100 + idx_an, scale=1.08, fine=hi_an)
        if tree_ok(-4654.5, float(ny_an)):
            if idx_an % 3 == 0:
                place_sophora_tree(-4654.5, float(ny_an), 0.15, 3200 + idx_an, scale=0.88, hero=False)
            else:
                place_winter_tree(-4654.5, float(ny_an), 0.15, 3200 + idx_an, scale=1.08, fine=False)
        # Inner main/service divider avenue tree row (`YYC_01_axis`, `YYC_01_facade`, `B06-F/R/AL-F`!)
        if tree_ok(-4704.9, float(ny_an) + 3.0):
            if idx_an % 2 == 0:
                place_sophora_tree(-4704.9, float(ny_an) + 3.0, 0.20, 3500 + idx_an, scale=0.84, hero=False)
            else:
                place_winter_tree(-4704.9, float(ny_an) + 3.0, 0.20, 3500 + idx_an, scale=1.06, fine=hi_an)
        if tree_ok(-4666.8, float(ny_an) + 3.0):
            if idx_an % 2 == 0:
                place_sophora_tree(-4666.8, float(ny_an) + 3.0, 0.20, 3600 + idx_an, scale=0.84, hero=False)
            else:
                place_winter_tree(-4666.8, float(ny_an) + 3.0, 0.20, 3600 + idx_an, scale=1.06, fine=False)
        if idx_an % 2 == 0:
            _street_lamp(st, -4711.2, float(ny_an), 0.5 * pi, p, double_arm=False, h=10.6)
            _street_lamp(st, -4660.5, float(ny_an), -0.5 * pi, p, double_arm=False, h=10.6)

    # ------------------------------------------------------------------
    # D. DATUN RD (`大屯路`, `YYC_02_axis/facade`, `B07-F/R/D`)
    #    - Early-ending white U-arch central guardrail at `N = 10107.90` (>= 4.75m north/left of `YYC_02_axis` & `B07_R`!)
    # ------------------------------------------------------------------
    _beijing_arch_guardrail(st, (-4645.0, 10107.90), (-3942.0, 10107.90), p, z0=0.0)
    _beijing_arch_guardrail(st, (-3938.0, 10107.90), (-3895.0, 10107.90), p, z0=0.0)
    _beijing_arch_guardrail(st, (-3768.0, 10105.00), (-2920.0, 10105.00), p, z0=0.0)
    # Yellow end-post `"注意 交通安全"` plaque at `(-3894.6, 10107.90)` (`YYC_02_axis` & `B07-R` foreground!)
    ws_dt = st.child((-3894.6, 10107.90, 0.0), -0.5 * pi)
    ws_dt.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 1.45), 0.055, p["haz_yellow"], segments=8)
    ws_dt.box((0.0, 0.0, 1.22), (0.52, 0.06, 0.68), p["sign_blue"])
    ws_dt.text_3d("注意安全", (0.0, -0.05, 1.22), 0.14, p["sign_white"], max_width=0.46, depth=0.015)

    _traffic_signal_gantry(st, -3896.5, 10115.2, 0.5 * pi, p, arm_len=8.4, street_plaque="大 屯 路")
    _traffic_signal_gantry(st, -3815.5, 10092.2, -0.5 * pi, p, arm_len=8.2, street_plaque="大 屯 路")

    for bi_dt, bx_dt in enumerate(np.arange(-3912.0, -3896.0, 1.35)):
        shared_cycle(st.child((float(bx_dt), 10118.2, 0.15), 0.5 * pi), cyc_pal, cyc_pal["yellow_bike" if bi_dt % 2 == 0 else "cyan_bike"])

    for idx_dt, ex_dt in enumerate(list(range(-4630, -3960, 36)) + list(range(-3755, -2930, 38))):
        place_sophora_tree(float(ex_dt), 10121.0, 0.15, 4100 + idx_dt, scale=0.94, hero=False)
        place_sophora_tree(float(ex_dt), 10086.0, 0.15, 4200 + idx_dt, scale=0.94, hero=False)
        _street_lamp(st, float(ex_dt), 10115.0, 0.0, p, double_arm=False, h=10.4)
    # Prominent lush green Sophora tree on south sidewalk of Datun Rd (`YYC_02_axis` right foreground!)
    summer_sophora(st.child((-3884.0, 10089.2, 0.15)), Random(4399), p["bark"], p["twig"], sophora_leaves, scale=1.08, distant=False)

    # ------------------------------------------------------------------
    # E. BEIYUAN RD (`北苑路`, `TYG_01_axis/facade`, `B08-F/R/D`)
    #    - Central Line 5 viaduct median green belt + white guardrails + lush Sophora trees!
    #    - Motor/bike white arch guardrails + red bike lanes + blue F-gantries + summer Sophora trees
    # ------------------------------------------------------------------
    for n0, n1 in ((8510.0, 10080.0), (10128.0, 11090.0)):
        vx_m = -3863.7 if n1 < 10100.0 else -3842.5
        _beijing_arch_guardrail(st, (vx_m - 19.8, n0), (vx_m - 19.8, n1), p, z0=0.0)
        _beijing_arch_guardrail(st, (vx_m + 19.8, n0), (vx_m + 19.8, n1), p, z0=0.0)
        _beijing_arch_guardrail(st, (vx_m - 5.1, n0), (vx_m - 5.1, min(n1, 9860.0) if n0 < 9900.0 else n1), p, z0=0.0)
        _beijing_arch_guardrail(st, (vx_m + 5.1, n0), (vx_m + 5.1, min(n1, 9860.0) if n0 < 9900.0 else n1), p, z0=0.0)
        st.box((vx_m - 22.8, 0.5 * (n0 + n1), 0.004), (4.2, n1 - n0, 0.005), p["bikelane_red"])
        st.box((vx_m + 22.8, 0.5 * (n0 + n1), 0.004), (4.2, n1 - n0, 0.005), p["bikelane_red"])

    _cantilever_road_sign(st, -3884.8, 9772.0, 0.0, "大屯路  北五环", "奥林匹克公园  安立路", p, green=False, arm_len=6.8)
    _cantilever_road_sign(st, -3884.8, 9658.0, pi, "北四环  惠新东桥", "亚运村  小营路", p, green=False, arm_len=6.8)
    _bus_shelter(st, -3890.5, 9756.0, 0.5 * pi, "北苑路大屯", p, length=14.0)

    for idx_by, ny_by in enumerate(range(8540, 11060, 18)):
        if 10075 <= ny_by <= 10245:
            continue
        near_by_cam = 9650 <= ny_by <= 9840
        if not near_by_cam and idx_by % 2 == 1:
            continue
        vx_t = -3863.7 if ny_by <= 9880 else -3842.5
        if tree_ok(vx_t - 26.8, float(ny_by)):
            place_sophora_tree(vx_t - 26.8, float(ny_by), 0.15, 5100 + idx_by, scale=0.98, hero=near_by_cam)
        if tree_ok(vx_t + 26.8, float(ny_by)):
            place_sophora_tree(vx_t + 26.8, float(ny_by), 0.15, 5200 + idx_by, scale=0.95, hero=False)
        # Central viaduct median trees flanking Line 5 piers (strictly >= 8.2m clear of Beiyuan cameras!)
        if near_by_cam and tree_ok(vx_t - 2.6, float(ny_by) + 7.5, min_r=8.2):
            place_sophora_tree(vx_t - 2.6, float(ny_by) + 7.5, 0.12, 5500 + idx_by, scale=0.72, hero=False)
        if near_by_cam and tree_ok(vx_t + 2.6, float(ny_by) + 7.5, min_r=8.2):
            place_sophora_tree(vx_t + 2.6, float(ny_by) + 7.5, 0.12, 5600 + idx_by, scale=0.72, hero=False)
        if idx_by % 2 == 0:
            _street_lamp(st, vx_t - 19.9, float(ny_by), 0.5 * pi, p, double_arm=False, h=10.5)
            _street_lamp(st, vx_t + 19.9, float(ny_by), -0.5 * pi, p, double_arm=False, h=10.5)

    # ------------------------------------------------------------------
    # F. NORTH 5TH RING CORRIDOR (`N5R_01_axis` Yangshan Bridge & `N5R_01_barrier` Lincui Folded Acoustic Barrier!)
    # ------------------------------------------------------------------
    # F1. East Sector (`N5R_01_axis` at `[-4788.94, 12265.94]`, `hdg=90.38°` East):
    #     - Central steel W-beam median guardrail (`N = 12273.0`) + dark-green anti-glare paddles (`绿色防眩板`)
    #     - Green expressway exit F-gantry (`北苑路 (北四环)` / `46 出口 500m`) at `E = -4718.0`
    #     - Curved right-side concrete interchange ramp bridge + 2 lattice HV power pylons + Olympic Forest Park trees!
    st.beam((-5250.0, 12273.0, 0.62), (-4455.0, 12273.0, 0.62), 0.55, 0.36, p["wbeam_galv"])
    st.beam((-5250.0, 12256.0, 0.62), (-4455.0, 12256.0, 0.62), 0.25, 0.36, p["wbeam_galv"])
    st.beam((-5250.0, 12290.0, 0.62), (-4455.0, 12290.0, 0.62), 0.25, 0.36, p["wbeam_galv"])
    for gx_ag in np.arange(-5020.0, -4460.0, 1.85):
        st.box((float(gx_ag), 12273.0, 1.18), (0.20, 0.05, 0.72), p["antiglare_green"], local_yaw=0.35)
    for lx_n5 in range(-5180, -4460, 36):
        _street_lamp(st, float(lx_n5), 12273.0, 0.0, p, double_arm=True, h=12.2)

    _cantilever_road_sign(st, -4718.0, 12255.2, 0.5 * pi, "北苑路  (北四环)", "46 出口  500m", p, green=True, arm_len=11.5)
    _cantilever_road_sign(st, -4590.0, 12255.2, 0.5 * pi, "顾家庄桥  京承高速", "红军营南路  顺义", p, green=True, arm_len=10.5)

    # Curved elevated concrete exit/interchange ramp bridge on right (`E in [-4762..-4505]`, `N5R_01_axis` right!)
    n_rmp = 14
    for ri in range(n_rmp):
        t0, t1 = ri / n_rmp, (ri + 1) / n_rmp
        xa, xb = -4762.0 + 257.0 * t0, -4762.0 + 257.0 * t1
        ya = 12251.5 - 14.5 * math.sin(0.75 * pi * t0)
        yb = 12251.5 - 14.5 * math.sin(0.75 * pi * t1)
        za, zb = 1.6 + 5.2 * t0, 1.6 + 5.2 * t1
        st.beam((xa, ya, za), (xb, yb, zb), 8.2, 1.15, p["viaduct_conc"])
        st.beam((xa, ya + 3.95, za + 0.95), (xb, yb + 3.95, zb + 0.95), 0.32, 0.85, p["barrier_white"])
        st.beam((xa, ya - 3.95, za + 0.95), (xb, yb - 3.95, zb + 0.95), 0.32, 0.85, p["barrier_white"])
        if ri > 0 and ri % 2 == 0 and za > 2.2:
            st.cylinder((xa, ya, 0.0), (xa, ya, za - 0.55), 0.62, p["viaduct_pier"], segments=12)

    _lattice_power_pylon(st, -4692.0, 12308.0, p, h=38.5)
    _lattice_power_pylon(st, -4680.0, 12224.0, p, h=37.5)

    for idx_fp, ex_fp in enumerate(range(-4920, -4475, 16)):
        near_n5_cam = -4776 <= ex_fp <= -4695
        place_sophora_tree(float(ex_fp), 12246.5 - (idx_fp % 2) * 5.5, 0.16, 6100 + idx_fp, scale=1.06, hero=near_n5_cam)
        if idx_fp % 2 == 0:
            if -4785 <= ex_fp <= -4640:
                evergreen_cypress(st.child((float(ex_fp) + 6.0, 12236.0, 0.16)), Random(6200 + idx_fp), p["bark"], (p["pine0"], p["pine1"]), height=8.8, radius=1.65)
            else:
                place_sophora_tree(float(ex_fp) + 6.0, 12236.0, 0.16, 6200 + idx_fp, scale=0.95, hero=False)
            place_sophora_tree(float(ex_fp), 12297.5, 0.16, 6300 + idx_fp, scale=1.02, hero=False)

    # F2. West Sector (`N5R_01_barrier` at `[-7532.044, 12211.352]`, `hdg=10.2°` NNE along Kexing Rd / Lincui Bridge!):
    #     Local scope anchored at `(-7533.40, 12211.35, 0.0)` with `yaw = radians(79.8)` (`+X` = `10.2°` NNE, `+Y` = Left/West, `-Y` = Right/East)
    kx_yaw = radians(90.0 - 10.2)
    kx = st.child((-7533.40, 12211.35, 0.0), kx_yaw)
    kmk = mk.child((-7533.40, 12211.35, 0.0), kx_yaw)

    # Kexing Rd northbound lane markings, stop line (`x = +28.5m`) & 3 directional lane arrows (`x = +17.5m`)
    for ly_ln in (-1.8, 1.8):
        for sx_ln in np.arange(-95.0, 26.0, 9.0):
            kmk.box((float(sx_ln), ly_ln, 0.008), (3.6, 0.14, 0.006), p["paint_white"])
        for sx_ln2 in np.arange(58.0, 185.0, 9.0):
            kmk.box((float(sx_ln2), ly_ln, 0.008), (3.6, 0.14, 0.006), p["paint_white"])
    kmk.box((28.5, 0.0, 0.009), (0.45, 10.4, 0.006), p["paint_white"])
    # 3 crisp white thermoplastic directional arrows at x = +17.5m (Left, Straight, Straight+Right)
    for ay_ar, kind_ar in ((3.5, "L"), (0.0, "S"), (-3.5, "SR")):
        kmk.box((17.2, ay_ar, 0.009), (3.8, 0.28, 0.006), p["paint_white"])
        if kind_ar in ("S", "SR"):
            kmk.prism([(19.1, ay_ar - 0.52), (19.1, ay_ar + 0.52), (20.7, ay_ar)], 0.005, 0.013, p["paint_white"])
        if kind_ar == "L":
            kmk.box((18.8, ay_ar + 0.58, 0.009), (0.42, 1.15, 0.006), p["paint_white"])
            kmk.prism([(18.3, ay_ar + 1.12), (19.4, ay_ar + 1.12), (18.85, ay_ar + 1.85)], 0.005, 0.013, p["paint_white"])
        if kind_ar == "SR":
            kmk.box((18.3, ay_ar - 0.55, 0.009), (0.40, 1.05, 0.006), p["paint_white"])

    # Left median (`y = +6.3m`) curb, winter street trees & lamps; Right (`y = -6.85m`, >= 4.8m clear!) green winter-wrapped hedge planter & signal!
    kx.box((-25.0, 6.3, 0.14), (125.0, 1.45, 0.28), p["curb_granite"])
    kx.box((-5.0, -6.85, 0.16), (78.0, 1.35, 0.32), p["curb_granite"])
    kx.box((-5.0, -6.85, 0.64), (77.4, 1.18, 0.68), p["wrap_green"])
    kx.beam((-43.0, -6.25, 0.96), (33.5, -6.25, 0.96), 0.06, 0.42, p["rail_iron"])
    # Right curb vertical traffic signal & round blue Keep-Right sign at `(x = +31.8m, y = -6.5m)` (`N5R_01_barrier` right!)
    kx.cylinder((31.8, -6.5, 0.25), (31.8, -6.5, 4.45), 0.09, p["pole_galv"], segments=8)
    kx.box((31.65, -6.5, 3.85), (0.24, 0.34, 0.95), p["shelter_dark"])
    kx.box((31.51, -6.5, 4.14), (0.04, 0.22, 0.22), p["bar_red"])
    kx.cylinder((31.62, -6.5, 2.45), (31.54, -6.5, 2.45), 0.34, p["sign_blue"], segments=16)

    for idx_kx, sx_kx in enumerate(range(-70, 165, 16)):
        if 36 <= sx_kx <= 112:
            continue
        near_kx = -15 <= sx_kx <= 36
        winter_street_tree(kx.child((float(sx_kx), 6.3, 0.24)), Random(6500 + idx_kx), p["bark"], p["twig"], scale=0.98, fine_branches=near_kx, lime=p["bark_white"])
        winter_street_tree(kx.child((float(sx_kx), -10.8, 0.15)), Random(6600 + idx_kx), p["bark"], p["twig"], scale=0.98, fine_branches=near_kx, lime=p["bark_white"])
        if idx_kx % 2 == 0:
            _street_lamp(kx, float(sx_kx), 6.3, -0.5 * pi, p, double_arm=False, h=10.2)

    # Foreground Bridge #1 (`x = +50.5m`): Lincui Ramp Overpass (`Z_soffit = 5.65m, Z_deck = 7.15m`)
    # Concrete parapet on West/Left half (`y > -1.2m`) + 3.15m Folded-Top Acoustic Noise Barrier on East/Right half (`y <= -1.2m`)!
    kx.beam((50.5, -145.0, 6.40), (50.5, 145.0, 6.40), 11.2, 1.50, p["viaduct_conc"])
    kx.beam((50.5, -145.0, 5.75), (50.5, 145.0, 5.75), 9.4, 0.24, p["viaduct_soffit"])
    kx.beam((45.1, -1.2, 7.72), (45.1, 145.0, 7.72), 0.42, 1.12, p["viaduct_conc"])
    kx.beam((55.9, -145.0, 7.72), (55.9, 145.0, 7.72), 0.42, 1.12, p["viaduct_conc"])
    _folded_acoustic_barrier_run(kx, (45.1, -145.0), (45.1, -1.2), 7.15, -1.0, p)
    for py_b1 in (-112.0, -76.0, -42.0, -8.8, 8.6, 42.0, 76.0, 112.0):
        kx.cylinder((50.5, py_b1, 0.0), (50.5, py_b1, 5.68), 0.76, p["viaduct_pier"], segments=14)
        if abs(py_b1) < 50.0:
            _street_lamp(kx, 45.3, py_b1 + 8.0, 0.0, p, double_arm=False, h=16.5)

    # Background Bridge #2 (`x = +96.0m`): North 5th Ring Main Viaduct (`Z_soffit = 5.95m, Z_deck = 7.55m`) with Continuous Folded Acoustic Barrier!
    kx.beam((96.0, -175.0, 6.75), (96.0, 175.0, 6.75), 26.5, 1.60, p["viaduct_conc"])
    _folded_acoustic_barrier_run(kx, (83.0, -175.0), (83.0, 65.0), 7.55, -1.0, p)
    _folded_acoustic_barrier_run(kx, (109.0, -175.0), (109.0, 120.0), 7.55, 1.0, p)
    kx.beam((83.0, 65.0, 8.12), (83.0, 175.0, 8.12), 0.45, 1.14, p["viaduct_conc"])
    for py_b2 in (-120.0, -82.0, -44.0, -9.4, 9.2, 44.0, 82.0, 120.0):
        kx.cylinder((90.0, py_b2, 0.0), (90.0, py_b2, 5.98), 0.85, p["viaduct_pier"], segments=14)
        kx.cylinder((102.0, py_b2, 0.0), (102.0, py_b2, 5.98), 0.85, p["viaduct_pier"], segments=14)

    # ------------------------------------------------------------------
    # G. THERMOPLASTIC LANE LINES & ZEBRA CROSSWALKS ACROSS ALL OLYMPIC AVENUES
    # ------------------------------------------------------------------
    dashed_corridors = [
        (-6445.5, 8510.0, -6447.5, 9540.0, (-8.8, -5.4, 5.4, 8.8)),             # Beichen West Rd South (`OLY_02_axis`, `B04-F/R`)
        (-6448.0, 9592.0, -6450.0, 10450.0, (-8.8, -5.4, 5.4, 8.8)),            # Beichen West Rd North
        (-6415.0, 9566.0, -5990.0, 9566.0, (-6.4, -3.2, 3.2, 6.4)),             # National Stadium North Rd West
        (-5880.0, 9566.0, -4720.0, 9567.8, (-6.4, -3.2, 3.2, 6.4)),             # National Stadium North Rd East
        (-6415.0, 8686.5, -5280.0, 8685.5, (-8.8, -5.2, 5.2, 11.8)),            # National Stadium South Rd / Beichen Rd (`OLY_01_facade`!)
        (-4685.85, 9595.0, -4685.85, 10085.0, (-17.2, -13.6, 13.6, 17.2)),      # Anli Rd South of Datun
        (-4685.85, 10132.0, -4681.5, 11060.0, (-17.2, -13.6, 13.6, 17.2)),      # Anli Rd BRT Corridor (`YYC_01_axis`, `B06-*`)
        (-4645.0, 10104.8, -3910.0, 10103.55, (-6.8, -3.4, 3.4, 6.8)),          # Datun Rd West of Line 5 (`YYC_02_axis`)
        (-3780.0, 10103.55, -2920.0, 10103.55, (-6.8, -3.4, 3.4, 6.8)),         # Datun Rd East of Line 5 (`B07-F`)
        (-3863.7, 8510.0, -3863.7, 9850.0, (-14.8, -11.2, 11.2, 14.8)),         # Beiyuan Rd (`TYG_01_axis`, `B08-F/R`)
        (-3842.5, 10240.0, -3842.5, 11080.0, (-14.8, -11.2, 11.2, 14.8)),       # Beiyuan Rd North
        (-5220.0, 12264.2, -4460.0, 12264.2, (-4.8, -1.2, 2.4, 6.0)),           # North 5th Ring Eastbound (`N5R_01_axis`!)
        (-5220.0, 12281.8, -4460.0, 12281.8, (-4.8, -1.2, 2.4)),                # North 5th Ring Westbound
        (-6850.0, 8452.0, -2950.0, 8439.0, (-10.5, -7.0, -3.5, 3.5, 7.0, 10.5)),  # North 4th Ring Middle Rd
    ]
    for xa, ya, xb, yb, offs in dashed_corridors:
        dx, dy = xb - xa, yb - ya
        L = hypot(dx, dy)
        yaw = math.atan2(dy, dx)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        for off in offs:
            for sd in np.arange(4.0, L - 5.0, 10.0):
                mk.box((xa + ux * (sd + 1.8) + nx * off, ya + uy * (sd + 1.8) + ny * off, 0.008), (3.8, 0.14, 0.006), p["paint_white"], local_yaw=yaw)

    # Solid white shoulder lines on North 5th Ring (`N5R_01_axis`!)
    for ny_sh in (12257.6, 12271.2, 12274.8, 12288.4):
        mk.box((-4840.0, ny_sh, 0.008), (760.0, 0.16, 0.006), p["paint_white"])

    # Zebra Crosswalks at Key Intersections
    zebras = [
        (-5985.0, 9566.0, 26.0, 0.5 * pi),    # National Stadium North Rd West of Axis (`OLY_01_axis`)
        (-5885.0, 9566.0, 26.0, 0.5 * pi),    # National Stadium North Rd East of Axis (`B05-F`)
        (-5722.0, 8686.5, 30.0, 0.5 * pi),    # National Stadium South Rd / Beichen Rd (`OLY_01_facade` foreground!)
        (-6447.5, 9548.0, 32.0, 0.0),         # Beichen West Rd x National Stadium North Rd South
        (-4685.85, 10183.0, 44.0, 0.0),       # Anli Rd South BRT Station Pedestrian Crosswalk (`B06-R`)
        (-3892.0, 10103.55, 28.0, 0.5 * pi),  # Datun Rd West of Line 5 Viaduct (`YYC_02_axis`, `B07-R`)
        (-3814.0, 10103.55, 28.0, 0.5 * pi),  # Datun Rd East of Line 5 Viaduct (`B07-F`)
    ]
    for zx, zy, zw, zyaw in zebras:
        zsc = mk.child((zx, zy, 0.009), zyaw)
        n_st_z = int(zw / 1.15)
        for k in range(n_st_z):
            ux = -0.5 * zw + (k + 0.5) * (zw / n_st_z)
            zsc.box((ux, 0.0, 0.0), (0.52, 3.8, 0.006), p["paint_white"])


# ============================================================================
# 3. 100% FENESTRATED 2,200+ TIER-2 & TIER-3 URBAN FABRIC BUILDINGS (ZERO GREY BOXES!)
# ============================================================================

def build_all_urban_fabric_buildings(ir: Any, p: Dict[str, Any], buildings: Sequence[Dict[str, Any]]) -> Dict[str, int]:
    corr_sc = ir.batch("olympic_tier2_corridor_buildings", category="core")
    fab_sc = ir.batch("olympic_tier3_fabric_buildings", category="core")
    n_corr, n_fab = 0, 0

    for b in buildings:
        if b["tier"] == "hero":
            continue
        is_corr = b["tier"] == "corridor"
        _extrude_fenestrated_building(corr_sc if is_corr else fab_sc, p, b, detailed=is_corr)
        if is_corr:
            n_corr += 1
        else:
            n_fab += 1

    return {
        "corridor_built": n_corr,
        "fabric_built": n_fab,
        "corridor_faces": corr_sc.buf.num_faces,
        "fabric_faces": fab_sc.buf.num_faces,
    }


def _extrude_fenestrated_building(scope: Any, p: Dict[str, Any], b: Dict[str, Any], detailed: bool) -> None:
    poly = b["poly"]
    h = max(4.2, float(b["height_m"]))
    style = b["style"]
    nm = (b.get("name") or "").strip()
    rng = Random(b["id"])

    parts = [orient(pt, sign=1.0) for pt in s.get_parts(poly) if isinstance(pt, Polygon) and pt.area >= 22.0]
    if not parts:
        return
    main_part = max(parts, key=lambda g: g.area)
    is_curtain = style in ("cbd_glass_silver", "cbd_glass_dark", "office_stone_glass")
    is_mall = style == "mall_warm_stone"

    if style == "cbd_glass_silver":
        wall_m, trim_m, gls_bank = p["cbd_alu"], p["cbd_alu"], p["glass_silver"]
    elif style == "cbd_glass_dark":
        wall_m, trim_m, gls_bank = p["cbd_charcoal"], p["cbd_alu"], p["glass_dark"]
    elif style in ("office_stone_glass", "mall_warm_stone"):
        wall_m, trim_m, gls_bank = p["stone_warm"], p["stone_tan"], p["glass_silver"]
    elif style == "res_terracotta_pink":
        wall_m, trim_m, gls_bank = p["res_pink"], p["res_beige"], p["glass_apt"]
    elif style == "res_donghuwan_brown":
        wall_m, trim_m, gls_bank = p["res_brown"], p["stone_tan"], p["glass_apt"]
    elif style == "school_cream":
        wall_m, trim_m, gls_bank = p["school_cream"], p["res_pink"], p["glass_apt"]
    else:
        wall_m, trim_m, gls_bank = p["res_beige"], p["res_beige_dk"], p["glass_apt"]

    blinds_list = p["interior_blinds"]

    for part in parts:
        simp = part.simplify(0.35, preserve_topology=True)
        if simp.is_empty or not isinstance(simp, Polygon):
            simp = part

        if is_curtain:
            core_p = simp.buffer(-0.44, join_style=2)
            if not core_p.is_empty:
                scope.extrude_shapely(core_p, 0.15, h - 0.30, wall_mat=blinds_list[rng.randrange(len(blinds_list))], top_mat=p["roof_dark"])
            scope.extrude_shapely(simp, 0.0, 0.90, wall_mat=p["plinth_stone"], top_mat=None)
            scope.extrude_shapely(simp, 0.90, h - 0.40, wall_mat=gls_bank[rng.randrange(len(gls_bank))], top_mat=p["roof_dark"])

            fl_h = 4.0
            band_step = 1 if detailed else 2
            sp_ring = simp.buffer(0.06, join_style=2)
            zf, fi = 4.5, 0
            while zf < h - 1.1:
                if fi % band_step == 0:
                    scope.extrude_shapely(sp_ring, zf - 0.20, zf + 0.20, wall_mat=wall_m, top_mat=None)
                zf += fl_h
                fi += 1
            scope.extrude_shapely(sp_ring, h - 0.55, h + 0.20, wall_mat=trim_m, top_mat=trim_m)

            coords = list(simp.exterior.coords)
            mull_pitch = 5.2 if detailed else 7.6
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = hypot(x1 - x0, y1 - y0)
                if el < 5.4:
                    continue
                nx, ny = (y1 - y0) / el, -(x1 - x0) / el
                eyaw = math.atan2(y1 - y0, x1 - x0)
                nm_cnt = max(2, int(round(el / mull_pitch)))
                for km in range(nm_cnt + 1):
                    t = km / nm_cnt
                    scope.box((x0 + (x1 - x0) * t + 0.08 * nx, y0 + (y1 - y0) * t + 0.08 * ny, 0.5 * h), (0.16, 0.18, h), trim_m, local_yaw=eyaw)
        else:
            plinth_h = min(3.8, h * 0.20)
            scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=p["plinth_stone"] if not is_mall else trim_m, top_mat=None)
            scope.extrude_shapely(simp, plinth_h, h, wall_mat=wall_m, top_mat=p["roof_dark"])
            trim_ring = simp.buffer(0.08, join_style=2)
            fl_h = 3.12 if not is_mall else 4.6
            step_fl = 2 if detailed else 4
            zf = plinth_h + fl_h * step_fl
            while zf < h - 1.1:
                scope.extrude_shapely(trim_ring, zf - 0.10, zf + 0.10, wall_mat=trim_m, top_mat=None)
                zf += fl_h * step_fl
            scope.extrude_shapely(trim_ring, h - 0.36, h + 0.18, wall_mat=trim_m, top_mat=trim_m)

            coords = list(simp.exterior.coords)
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = hypot(x1 - x0, y1 - y0)
                if el < 4.6:
                    continue
                ux, uy = (x1 - x0) / el, (y1 - y0) / el
                nx, ny = uy, -ux
                nb = max(1, int(round((el - 1.2) / 4.2)))
                win_w = min(2.1, (el - 1.0) / nb * 0.56)
                # Ground-floor storefront glazed bay on commercial/corridor frontages
                if detailed and plinth_h >= 3.2 and el >= 8.0:
                    sx_a, sy_a = x0 + 1.2 * ux + 0.06 * nx, y0 + 1.2 * uy + 0.06 * ny
                    sx_b, sy_b = x1 - 1.2 * ux + 0.06 * nx, y1 - 1.2 * uy + 0.06 * ny
                    scope.quad((sx_a, sy_a, 0.35), (sx_b, sy_b, 0.35), (sx_b, sy_b, plinth_h - 0.45), (sx_a, sy_a, plinth_h - 0.45), p["glass_silver"][0])
                for kb in range(nb):
                    tc = (kb + 0.5) / nb
                    cx_w = x0 + (x1 - x0) * tc + 0.05 * nx
                    cy_w = y0 + (y1 - y0) * tc + 0.05 * ny
                    ax, ay = cx_w - 0.5 * win_w * ux, cy_w - 0.5 * win_w * uy
                    bx, by = cx_w + 0.5 * win_w * ux, cy_w + 0.5 * win_w * uy
                    gm = gls_bank[(kb + i) % len(gls_bank)]
                    if h <= 76.0:
                        nfl = max(1, int((h - plinth_h - 0.65) // fl_h))
                        for fl in range(nfl):
                            wz0 = plinth_h + 0.45 + fl * fl_h
                            wz1 = min(h - 0.55, wz0 + fl_h * 0.58)
                            if wz1 > wz0 + 0.25:
                                scope.quad((ax, ay, wz0), (bx, by, wz0), (bx, by, wz1), (ax, ay, wz1), gm)
                    elif h - 0.70 > plinth_h + 0.45:
                        scope.quad((ax, ay, plinth_h + 0.45), (bx, by, plinth_h + 0.45), (bx, by, h - 0.70), (ax, ay, h - 0.70), gm)

    c = main_part.centroid
    mrr = orient(main_part.minimum_rotated_rectangle, sign=1.0)
    mc = list(mrr.exterior.coords)[:-1]
    if len(mc) >= 4 and h >= 28.0:
        e0x, e0y = mc[1][0] - mc[0][0], mc[1][1] - mc[0][1]
        e1x, e1y = mc[2][0] - mc[1][0], mc[2][1] - mc[1][1]
        lw, ld = hypot(e0x, e0y), hypot(e1x, e1y)
        yaw = math.atan2(e0y, e0x)
        if lw < ld:
            lw, ld = ld, lw
            yaw = math.atan2(e1y, e1x)
        scope.box((c.x, c.y, h + 1.35), (min(13.5, lw * 0.36), min(9.5, ld * 0.36), 2.7), p["cbd_charcoal"] if is_curtain else trim_m, local_yaw=yaw)
        if detailed and nm and len(nm) <= 9 and any(k in nm for k in ("大厦", "中心", "广场", "酒店", "国际")):
            scope.child((c.x, c.y, h - 2.2), yaw).text_3d(nm.split("(")[0].strip(), (0.0, -0.5 * ld - 0.18, 0.0), min(2.1, max(1.2, h * 0.024)), p["sign_gold"], max_width=lw * 0.72, depth=0.10)
